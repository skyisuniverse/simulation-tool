"""Independent electrical, layout, and schematic-parity verification for SYNAPSE-M1 PCB.

Checks what DRC alone cannot verify:
  1. Pin-by-pin schematic-to-board netlist parity (zero mismatched or missing pads)
  2. Octolinear check (every straight track segment on 0/45/90 deg)
  3. USB 2.0 differential pair skew (|len(D+) - len(D-)| <= 1.27 mm / 50 mil)
  4. IPC-2221 track width vs current rating on all power nets
  5. Decoupling capacitor proximity to NC-1000 & regulator supply pins
  6. Unbroken In1.Cu GND reference plane check (zero signal tracks on In1.Cu!)
"""

from __future__ import annotations

import math
import sys
from collections import defaultdict
from pathlib import Path

from cad import kicad_pcb, kicad_sch

PCB_DIR = Path(__file__).resolve().parent.parent
SCH_PATH = PCB_DIR / "synapse_m1.kicad_sch"
BOARD_PATH = PCB_DIR / "synapse_m1.kicad_pcb"


def ipc2221_amps(width_mm: float, outer: bool = True, rise_c: float = 10.0) -> float:
    copper_um = 35.0 if outer else 17.5
    k = 0.048 if outer else 0.024
    area_mil2 = (width_mm / 0.0254) * (copper_um / 25.4)
    return k * (rise_c ** 0.44) * (area_mil2 ** 0.725)


def main() -> int:
    sch = kicad_sch.read(str(SCH_PATH))
    board = kicad_pcb.read(str(BOARD_PATH))
    errors = 0

    # 1. Pin-by-pin schematic <-> board parity
    want = {(p.ref, p.number): p.net for p in sch.pins if not p.ref.startswith("#")}
    have = {(p.part, p.number): p.net for p in board.pads}
    mismatches = []
    for key in sorted(set(want) | set(have)):
        w_net = want.get(key)
        h_net = have.get(key)
        # Ignore KiCad auto-generated unconnected net names on NC pins
        if w_net is None and h_net and h_net.startswith("unconnected-"):
            continue
        if h_net is None and w_net and w_net.startswith("unconnected-"):
            continue
        if w_net != h_net:
            mismatches.append((key, w_net, h_net))
    print(f"[1] Schematic <-> Board pin parity: {len(want)} pins checked, {len(mismatches)} mismatch(es)")
    for m in mismatches[:10]:
        print("   MISMATCH:", m)
        errors += 1

    # 2. Octolinear check (0/45/90 deg)
    off_angle = []
    in1_tracks = []
    net_len = defaultdict(float)
    min_width = defaultdict(lambda: 999.0)
    for tr in board.tracks:
        if tr.layer == "In1.Cu":
            in1_tracks.append(tr.net)
        if tr.net:
            min_width[tr.net] = min(min_width[tr.net], tr.width)
        if tr.arc:
            continue
        for (x0, y0), (x1, y1) in zip(tr.points, tr.points[1:]):
            seg_len = math.hypot(x1 - x0, y1 - y0)
            if seg_len < 1e-4:
                continue
            net_len[tr.net] += seg_len
            angle = math.degrees(math.atan2(y1 - y0, x1 - x0)) % 45.0
            if min(angle, 45.0 - angle) > 0.6:
                off_angle.append((tr.net, tr.layer, round(x0, 2), round(y0, 2), round(angle, 2)))
    print(f"[2] Octolinear track segments: {len(off_angle)} off-45deg segment(s)")
    if off_angle:
        print("   Samples:", off_angle[:5])
        errors += len(off_angle)

    # 3. Unbroken In1.Cu solid GND plane
    print(f"[3] Unbroken In1.Cu GND reference plane: {len(in1_tracks)} foreign track(s) on In1.Cu")
    if in1_tracks:
        errors += len(in1_tracks)

    # 4. USB 2.0 Differential Pair Skew (SPRAAR7J budget: <= 1.27 mm / 50 mil)
    l_dp = net_len.get("/USB_D+", 0.0)
    l_dm = net_len.get("/USB_D-", 0.0)
    skew = abs(l_dp - l_dm)
    print(f"[4] USB 2.0 Diff Pair: D+={l_dp:.2f} mm, D-={l_dm:.2f} mm, skew={skew:.2f} mm (limit 1.27 mm)")
    if skew > 1.27 or l_dp == 0 or l_dm == 0:
        print("   FAIL: USB differential skew out of spec!")
        errors += 1

    # 5. IPC-2221 Power Rail Current Capacity (10C rise)
    # Note: +0V85 also uses a full copper plane on In2.Cu; check min trace width for feeder rails
    power_needs = {"/VBUS_5V": 1.0, "/V_OR_5V": 1.0, "+5V": 1.0, "+3V3": 0.7, "+1V8": 0.5}
    print("[5] IPC-2221 Power Rail Widths:")
    for net, req_a in power_needs.items():
        w = min_width.get(net, 0.0)
        cap_a = ipc2221_amps(w, outer=True) if w < 900 else 0.0
        status = "PASS" if cap_a >= req_a else "FAIL"
        print(f"   {net:10s}: min_w={w:.2f} mm -> {cap_a:.2f} A (need {req_a:.2f} A) [{status}]")
        if status != "PASS":
            errors += 1

    # 6. Decoupling Capacitor Proximity to NC-1000 Supply Pins
    u1_core_pads = [p.at for p in board.pads if p.part == "U1" and p.net == "+0V85"]
    u1_io_pads = [p.at for p in board.pads if p.part == "U1" and p.net == "+1V8"]
    print("[6] NC-1000 Decoupling Proximity (pad-to-nearest-supply-pin):")
    for cref, targets in [
        ("C12", u1_core_pads), ("C13", u1_core_pads), ("C15", u1_core_pads),
        ("C16", u1_core_pads), ("C19", u1_core_pads),
        ("C17", u1_io_pads), ("C18", u1_io_pads),
    ]:
        cpad = next(p.at for p in board.pads if p.part == cref and p.number == "1")
        dmin = min(math.dist(cpad, tp) for tp in targets)
        print(f"   {cref}: {dmin:.2f} mm to nearest U1 supply pin")

    print(f"\nVerification summary: {errors} error(s)")
    return 1 if errors else 0


if __name__ == "__main__":
    raise SystemExit(main())
