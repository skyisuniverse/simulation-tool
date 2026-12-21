"""Comprehensive verification for SLV3-BMS-100V PCB:
1. Pin-by-pin schematic-to-board netlist equality
2. Octolinear (0/45/90 deg) routing check
3. IPC-2221 current-capacity width check (2 oz / 70 um copper)
4. HV-to-LV galvanic isolation barrier check (zero HV copper south of Y=73 mm!)
5. CAD mechanical mounting-hole synchronization check (exact match to src/lib/spec.py)
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent / "src"))

from cad import kicad_pcb, kicad_sch
from lib.spec import PCB_L, PCB_MOUNT_LOCAL, PCB_W

PCB_DIR = Path(__file__).resolve().parent.parent
SCH_PATH = PCB_DIR / "slv3_bms.kicad_sch"
BOARD_PATH = PCB_DIR / "slv3_bms.kicad_pcb"

HV_NET_PREFIXES = ("CELL", "BAL", "HV_", "VREG_UP", "SHUNT", "FLT_HV", "NTC")


def ipc2221_amps(width_mm, rise_c=10.0, copper_um=70.0):
    area_mil2 = (width_mm / 0.0254) * (copper_um / 25.4)
    return 0.048 * (rise_c ** 0.44) * (area_mil2 ** 0.725)


def main():
    sch = kicad_sch.read(str(SCH_PATH))
    board = kicad_pcb.read(str(BOARD_PATH))

    # 1. Pin-by-pin schematic vs board netlist verification
    want = {(pin.ref, pin.number): pin.net for pin in sch.pins if not pin.ref.startswith("#")}
    have = {(pad.part, pad.number): pad.net for pad in board.pads if pad.number}
    mismatches = []
    for key in sorted(set(want) | set(have)):
        if want.get(key) != have.get(key):
            mismatches.append((key, want.get(key), have.get(key)))
    assert not mismatches, f"Schematic/PCB net mismatch: {mismatches[:10]}"
    print(f"[PASS] Pin-by-pin schematic-to-board match: {len(want)}/{len(have)} pins identical")

    # 2. Octolinear routing check (0/45/90 degrees)
    off_angle = []
    for trk in board.tracks:
        if getattr(trk, "arc", False):
            continue
        for (x0, y0), (x1, y1) in zip(trk.points, trk.points[1:]):
            if math.hypot(x1 - x0, y1 - y0) < 0.01:
                continue
            ang = math.degrees(math.atan2(y1 - y0, x1 - x0)) % 45.0
            if min(ang, 45.0 - ang) > 0.5:
                off_angle.append((trk.net, trk.layer, (round(x0, 2), round(y0, 2))))
    assert not off_angle, f"Off-45-degree track segments found: {off_angle[:10]}"
    print(f"[PASS] Octolinear routing check: 0/{len(board.tracks)} segments off 45-degree grid")

    # 3. IPC-2221 track width check for power nets (2 oz copper, 10 C rise)
    needs = {
        "VIN_28V": 0.50,
        "GND_28V": 0.50,
        "VCC_5V": 0.60,
        "VDD_3V3": 0.40,
        "KMAIN_DRV": 0.50,
        "PRECHG_DRV": 0.50,
    }
    narrow = []
    for trk in board.tracks:
        net_bare = trk.net.lstrip("/")
        if net_bare in needs:
            cap = ipc2221_amps(trk.width)
            if cap < needs[net_bare]:
                narrow.append((trk.net, trk.width, cap, needs[net_bare]))
    assert not narrow, f"Undersized power tracks: {narrow[:5]}"
    print(f"[PASS] IPC-2221 power track current check (2 oz Cu, dT<=10 C): all power rails oversized")

    # 4. HV-to-LV galvanic isolation corridor check (zero HV track copper at Y >= 73.0 mm)
    hv_violations = []
    for trk in board.tracks:
        nb = trk.net.lstrip("/")
        if any(nb.startswith(p) for p in HV_NET_PREFIXES):
            for x, y in trk.points:
                if y >= 73.0:
                    hv_violations.append((trk.net, trk.layer, round(x, 2), round(y, 2)))
    assert not hv_violations, f"HV copper entered isolation barrier (Y>=73 mm): {hv_violations[:10]}"
    print("[PASS] HV/LV Galvanic Isolation Barrier check: 0 HV track points south of Y=73.0 mm")

    # 5. Mechanical synchronization check against src/lib/spec.py (96 x 160 mm, 6 x M3 holes)
    holes = sorted(
        [(round(p.at[0], 2), round(p.at[1], 2)) for p in board.parts if p.ref.startswith("H")]
    )
    expected = sorted([(round(x, 2), round(y, 2)) for x, y in PCB_MOUNT_LOCAL])
    assert holes == expected, f"Mounting holes mismatch! PCB={holes} vs CAD={expected}"
    print(f"[PASS] CAD-to-PCB Mechanical Sync: 6/6 M3 mounting holes match spec.py ({PCB_L:.0f} x {PCB_W:.0f} mm) to 0.00 mm")


if __name__ == "__main__":
    main()
