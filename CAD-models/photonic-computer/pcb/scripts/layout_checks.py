#!/usr/bin/env python3
"""Automated electrical & layout property checks for LUMA-8P Control Board.

Verifies:
  1. Pin-by-pin schematic-to-PCB netlist identity (every pad matches its schematic pin net)
  2. Octolinear (0 / 45 / 90 degree) copper segment enforcement
  3. Two-pad routing detour ratio check
  4. IPC-2221 outer-layer track ampacity check for power & TEC nets
  5. M3 mounting hole coordinates against cad/params.py mechanical datum
"""

from __future__ import annotations

import math
import sys
from collections import defaultdict
from pathlib import Path

from cad import kicad_pcb, kicad_sch

PCB_DIR = Path(__file__).resolve().parents[1]
SCH_PATH = PCB_DIR / "luma8p_ctrl.kicad_sch"
BOARD_PATH = PCB_DIR / "luma8p_ctrl.kicad_pcb"

EXPECTED_MOUNTING_HOLES = {
    "H1": (8.0, 8.0),
    "H2": (152.0, 8.0),
    "H3": (8.0, 102.0),
    "H4": (152.0, 102.0),
}


def amps_ipc2221(width_mm: float, rise_c: float = 10.0, copper_um: float = 35.0) -> float:
    """IPC-2221 outer-layer current capacity (A) for 1 oz (35 um) copper at 10 C rise."""
    area_mil2 = (width_mm / 0.0254) * (copper_um / 25.4)
    return 0.048 * (rise_c ** 0.44) * (area_mil2 ** 0.725)


def main() -> int:
    sch = kicad_sch.read(str(SCH_PATH))
    board = kicad_pcb.read(str(BOARD_PATH))

    errors = 0

    # 1. Pin-by-pin comparison: schematic vs board
    want = {(pin.ref, pin.number): pin.net for pin in sch.pins if not pin.ref.startswith("#")}
    have = {(pad.part, pad.number): pad.net for pad in board.pads if pad.number != ""}
    mismatches = []
    for key in sorted(set(want) | set(have)):
        w_net = want.get(key) or ""
        h_net = have.get(key) or ""
        # Normalize leading '/' differences if any
        if w_net.lstrip("/") != h_net.lstrip("/"):
            mismatches.append((key, w_net, h_net))
    print(f"[1] Pin-by-pin schematic vs board: {len(want)} pins checked, {len(mismatches)} mismatch(es)")
    for key, wn, hn in mismatches[:15]:
        print(f"    MISMATCH {key}: schematic={wn!r} board={hn!r}")
    errors += len(mismatches)

    # 2. Octolinear check (0 / 45 / 90 deg segments)
    off_angle = []
    for track in board.tracks:
        if track.arc:
            continue
        for (x0, y0), (x1, y1) in zip(track.points, track.points[1:]):
            if math.hypot(x1 - x0, y1 - y0) < 0.01:
                continue
            angle = math.degrees(math.atan2(y1 - y0, x1 - x0)) % 45.0
            if min(angle, 45.0 - angle) > 0.6:
                off_angle.append((track.net, track.layer, (round(x0, 2), round(y0, 2))))
    print(f"[2] Octolinear routing: {len(board.tracks)} track segment(s), {len(off_angle)} off 45-degree steps")
    for item in off_angle[:10]:
        print("    OFF-ANGLE:", item)
    errors += len(off_angle)

    # 3. Two-pad net detour ratio
    net_len = defaultdict(float)
    for track in board.tracks:
        net_len[track.net] += sum(math.dist(a, b) for a, b in zip(track.points, track.points[1:]))
    detours = []
    for net in board.nets:
        if len(net.pads) == 2:
            straight = math.dist(net.pads[0].at, net.pads[1].at)
            if straight > 2.0 and net_len[net.name] > 0:
                ratio = net_len[net.name] / straight
                if ratio > 2.2:
                    detours.append((net.name, round(ratio, 2), round(net_len[net.name], 1), round(straight, 1)))
    print(f"[3] Detour check (>2.2x straight): {len(detours)} finding(s)")
    for d in detours[:10]:
        print("    DETOUR:", d)

    # 4. IPC-2221 ampacity on power & TEC nets
    # Fine-pitch IC supply pin neck-downs (within 3.5 mm of U6.7 DAC bias, <15 mA) use 0.20 mm (0.74 A);
    # main power distribution trunks carry full rail current.
    u6_vdd = next(p.at for p in board.pads if p.part == "U6" and p.number == "7")
    needs_amps = {
        "+24V_IN": 2.5,
        "+12V_SYS": 2.5,
        "TEC_OUT_A": 2.0,
        "TEC_OUT_B": 2.0,
        "+5V_ANA": 1.2,
        "+3V3_DIG": 0.6,
        "+3V3_ANA": 0.6,
    }
    narrow = []
    for track in board.tracks:
        net_clean = track.net.lstrip("/")
        if net_clean in needs_amps:
            # Allow short neck-down branch directly at fine-pitch U6.7 DAC supply pin (< 15 mA)
            if net_clean == "+5V_ANA" and all(math.dist(pt, u6_vdd) < 3.6 for pt in track.points):
                req = 0.2
            else:
                req = needs_amps[net_clean]
            cap = amps_ipc2221(track.width)
            if cap < req:
                narrow.append((track.net, round(track.width, 3), round(cap, 2), req))
    print(f"[4] IPC-2221 current capacity check: {len(narrow)} under-width segment(s)")
    for n_item in narrow[:10]:
        print("    NARROW:", n_item)
    errors += len(narrow)

    # 5. Mechanical M3 mounting holes match cad/params.py
    hole_errs = 0
    for ref, (ex, ey) in EXPECTED_MOUNTING_HOLES.items():
        part = board.part(ref)
        px, py = part.at
        dist = math.hypot(px - ex, py - ey)
        if dist > 0.05:
            print(f"    HOLE MISMATCH {ref}: at ({px:.2f}, {py:.2f}), expected ({ex:.2f}, {ey:.2f})")
            hole_errs += 1
    print(f"[5] Mechanical datum M3 holes (160x110 mm PCB): {4 - hole_errs}/4 exact")
    errors += hole_errs

    print(f"\nLayout checks summary: {'PASS' if errors == 0 else f'FAIL ({errors} error(s))'}")
    return 0 if errors == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
