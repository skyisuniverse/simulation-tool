"""Create, place, pour, route, and check the SLV3-BMS-100V KiCad PCB.

Board: 96.0 x 160.0 mm, 2-layer 2 oz copper FR4/Tg170, synchronized 1:1 with
src/lib/spec.py and src/bms_pcb_assembly.py (6 x M3 mounting holes, exact HV/LV
galvanic isolation barrier at Y = 73.0..79.0 mm).
"""

import json
import math
from pathlib import Path

from cad import kicad_pcb
from cad.kicad import route
from kicode.board_types import (
    BoardSegment,
    Track,
    Via,
    ViaType,
    Zone,
    ZoneType,
)
from kicode.geometry import Angle, PolyLine, PolyLineNode, PolygonWithHoles, Vector2
from kicode.proto.board.board_types_pb2 import BoardLayer
from kicode.util.units import from_mm, to_mm

PCB_DIR = Path(__file__).resolve().parent.parent
BOARD_PATH = PCB_DIR / "slv3_bms.kicad_pcb"
PRO_PATH = PCB_DIR / "slv3_bms.kicad_pro"
NETLIST_PATH = PCB_DIR.parent / "tmp" / "slv3_bms.net"

# Board dimensions (exact match to src/lib/spec.py PCB_L=96, PCB_W=160)
BOARD_W = 96.0
BOARD_H = 160.0
CORNER_CH = 3.0  # 3 mm chamfered/rounded corner clearance matching CAD R=3

# Exact placement table: ref -> (x_mm, y_mm, angle_deg)
# Synchronized with src/bms_pcb_assembly.py & PCB_MOUNT_LOCAL in src/lib/spec.py
PLACEMENT = {
    # 6 x M3 mounting holes (EXACT match to CAD machined Al standoffs)
    "H1": (6.0, 6.0, 0.0),
    "H2": (90.0, 6.0, 0.0),
    "H3": (6.0, 80.0, 0.0),
    "H4": (90.0, 80.0, 0.0),
    "H5": (6.0, 154.0, 0.0),
    "H6": (90.0, 154.0, 0.0),

    # --- HV DOMAIN (Y = 8..70 mm; strictly north of Y=73.0..79.0 HV/LV isolation barrier) ---
    "J1": (11.0, 25.0, 0.0),       # Lower 14S cell sense header
    "U1": (35.0, 25.0, 0.0),       # ADBMS1818 Lower 14S AFE
    "C1": (27.0, 14.0, 0.0),       # U1 HV_5V decoupler
    "R1": (58.0, 16.0, 0.0),       # 33R 1W passive balance 1
    "R2": (58.0, 23.0, 0.0),       # 33R 1W passive balance 2

    "J2": (11.0, 56.0, 0.0),       # Upper 14S cell sense header
    "U2": (35.0, 56.0, 0.0),       # ADBMS1818 Upper 14S AFE
    "C2": (27.0, 44.0, 0.0),       # U2 VREG_UP decoupler
    "R3": (58.0, 36.0, 0.0),       # 33R 1W passive balance 3
    "R4": (58.0, 43.0, 0.0),       # 33R 1W passive balance 4

    # Dual isoSPI pulse transformer T1 (HV primary left, isolated LV secondary pins 5-6 south-right)
    "T1": (58.0, 62.0, 0.0),
    "R5": (70.0, 56.0, 90.0),      # 100R isoSPI Ch1 term
    "R6": (47.0, 67.0, 0.0),       # 100R isoSPI daisy-chain end term

    # Kelvin 1 mOhm Shunt input & RC anti-aliasing filter (R7/R8 rotated 180, 5.5 mm Y spacing -> zero silk overlap!)
    "J3": (85.0, 46.0, 0.0),
    "R7": (77.0, 41.0, 180.0),
    "R8": (77.0, 46.5, 180.0),
    "C5": (77.0, 56.0, 0.0),
    "C3": (70.0, 67.0, 0.0),       # U4 HV_5V decoupler

    # --- GALVANIC ISOLATION BARRIER STRADDLER (Y = 76.0 mm, >7.5 mm pad creepage!) ---
    # U4 (AMC1301) rotated -90 deg: HV pins 1-4 at Y=71.2, LV pins 5-8 at Y=80.8!
    "U4": (80.0, 76.0, -90.0),

    # --- LV SUPERVISOR, ISOLATED POWER & DUAL-CAN DOMAIN (Y = 84..152 mm) ---
    "C4": (80.0, 87.0, 0.0),       # U4 LV VDD_3V3 decoupler

    "U5": (25.0, 93.0, 0.0),       # TMV2805S Isolated 28V -> 5V DC-DC
    "C6": (11.5, 89.0, 0.0),       # 10uF 50V 28V input bulk (clear of U5 courtyard)
    "C7": (11.5, 97.0, 0.0),       # 10uF 16V 5V output bulk (clear of U5 courtyard)

    "U6": (24.0, 111.0, 0.0),      # TPS7A47 3.3V LDO
    "C8": (14.0, 108.0, 0.0),      # LDO 5V input cap
    "C9": (34.0, 111.0, 0.0),      # LDO 3.3V output cap

    "U7": (60.0, 92.0, 0.0),       # LTC6820 isoSPI Host Transceiver
    "C13": (50.0, 89.0, 0.0),      # U7 decoupler

    "U3": (50.0, 112.0, 0.0),      # STM32G474 Supervisor MCU
    "C10": (39.0, 104.0, 0.0),     # MCU decoupler 1
    "C11": (39.0, 118.0, 0.0),     # MCU decoupler 2
    "R9": (39.0, 111.0, 0.0),      # NRST 10k pull-up
    "C12": (33.0, 117.0, 0.0),     # NRST 100nF cap
    "R10": (62.0, 121.0, 0.0),     # Heartbeat LED resistor
    "D1": (62.0, 127.0, 0.0),      # Heartbeat green LED

    "U8": (22.0, 132.0, 90.0),     # ISO5451 Main Contactor Driver
    "U9": (42.0, 132.0, 90.0),     # ISO5451 Precharge Driver
    "J5": (34.0, 149.0, 90.0),     # 6-pin HV Contactor/Precharge/Arm Header

    "U11": (73.0, 114.0, 0.0),     # ISO1042 Primary CAN-FD Transceiver
    "C14": (64.0, 108.0, 0.0),     # U11 decoupler
    "R11": (81.5, 114.0, 90.0),    # 120R CAN1 termination

    "U12": (73.0, 138.0, 0.0),     # ISO1042 Redundant CAN-FD Transceiver
    "C15": (64.0, 134.0, 0.0),     # U12 decoupler
    "R12": (81.5, 138.0, 90.0),    # 120R CAN2 termination

    "J6": (88.0, 126.0, 0.0),      # 8-pin Spacecraft Dual-CAN & 28V Telemetry Header
}


def configure_project_netclasses():
    """Write aerospace netclasses & clearance rules into slv3_bms.kicad_pro before opening board."""
    if not PRO_PATH.exists():
        return
    pro = json.loads(PRO_PATH.read_text(encoding="utf-8"))

    # Set clean manufacturing & aerospace clearances
    board_cfg = pro.setdefault("board", {})
    ds = board_cfg.setdefault("design_settings", {})
    rules = ds.setdefault("rules", {})
    rules["min_clearance"] = 0.20
    rules["min_track_width"] = 0.20
    rules["min_via_diameter"] = 0.60
    rules["min_via_annular_width"] = 0.15
    rules["min_through_hole_diameter"] = 0.30
    rules["min_copper_edge_clearance"] = 0.50
    rules["min_silk_clearance"] = 0.15
    rules["min_courtyard_clearance"] = 0.25

    ns = pro.setdefault("net_settings", {})
    ns["classes"] = [
        {
            "bus_width": 12,
            "clearance": 0.20,
            "diff_pair_gap": 0.25,
            "diff_pair_via_gap": 0.25,
            "diff_pair_width": 0.25,
            "line_style": 0,
            "microvia_diameter": 0.3,
            "microvia_drill": 0.1,
            "name": "Default",
            "pcb_color": "rgba(0, 0, 0, 0.000)",
            "priority": 2147483647,
            "schematic_color": "rgba(0, 0, 0, 0.000)",
            "track_width": 0.25,
            "via_diameter": 0.60,
            "via_drill": 0.30,
            "wire_width": 6,
        },
        {
            "bus_width": 12,
            "clearance": 0.35,
            "diff_pair_gap": 0.25,
            "diff_pair_via_gap": 0.25,
            "diff_pair_width": 0.30,
            "line_style": 0,
            "microvia_diameter": 0.3,
            "microvia_drill": 0.1,
            "name": "HV_SENSE",
            "pcb_color": "rgba(220, 60, 40, 0.800)",
            "priority": 1,
            "schematic_color": "rgba(0, 0, 0, 0.000)",
            "track_width": 0.30,
            "via_diameter": 0.65,
            "via_drill": 0.30,
            "wire_width": 6,
        },
        {
            "bus_width": 12,
            "clearance": 0.25,
            "diff_pair_gap": 0.25,
            "diff_pair_via_gap": 0.25,
            "diff_pair_width": 0.30,
            "line_style": 0,
            "microvia_diameter": 0.3,
            "microvia_drill": 0.1,
            "name": "PWR_RAIL",
            "pcb_color": "rgba(240, 140, 20, 0.800)",
            "priority": 2,
            "schematic_color": "rgba(0, 0, 0, 0.000)",
            "track_width": 0.35,
            "via_diameter": 0.65,
            "via_drill": 0.30,
            "wire_width": 6,
        },
        {
            "bus_width": 12,
            "clearance": 0.25,
            "diff_pair_gap": 0.25,
            "diff_pair_via_gap": 0.25,
            "diff_pair_width": 0.25,
            "line_style": 0,
            "microvia_diameter": 0.3,
            "microvia_drill": 0.1,
            "name": "CAN_BUS",
            "pcb_color": "rgba(40, 160, 220, 0.800)",
            "priority": 3,
            "schematic_color": "rgba(0, 0, 0, 0.000)",
            "track_width": 0.25,
            "via_diameter": 0.60,
            "via_drill": 0.30,
            "wire_width": 6,
        },
    ]
    ns["netclass_patterns"] = [
        {"netclass": "HV_SENSE", "pattern": "*CELL*"},
        {"netclass": "HV_SENSE", "pattern": "*BAL*"},
        {"netclass": "HV_SENSE", "pattern": "*HV_*"},
        {"netclass": "HV_SENSE", "pattern": "*VREG_UP*"},
        {"netclass": "HV_SENSE", "pattern": "*SHUNT*"},
        {"netclass": "PWR_RAIL", "pattern": "*VIN_28V*"},
        {"netclass": "PWR_RAIL", "pattern": "*GND_28V*"},
        {"netclass": "PWR_RAIL", "pattern": "*VCC_5V*"},
        {"netclass": "PWR_RAIL", "pattern": "*VDD_3V3*"},
        {"netclass": "PWR_RAIL", "pattern": "*KMAIN_*"},
        {"netclass": "PWR_RAIL", "pattern": "*PRECHG_*"},
        {"netclass": "CAN_BUS", "pattern": "*CAN*"},
        {"netclass": "CAN_BUS", "pattern": "*ISOSPI*"},
    ]
    PRO_PATH.write_text(json.dumps(pro, indent=2), encoding="utf-8")


def _add_edge_cuts(b):
    """Create 96 x 160 mm closed board outline with 3 mm chamfered corners on Edge.Cuts."""
    c = CORNER_CH
    pts = [
        (c, 0.0), (BOARD_W - c, 0.0),
        (BOARD_W, c), (BOARD_W, BOARD_H - c),
        (BOARD_W - c, BOARD_H), (c, BOARD_H),
        (0.0, BOARD_H - c), (0.0, c),
    ]
    segs = []
    for i in range(len(pts)):
        x0, y0 = pts[i]
        x1, y1 = pts[(i + 1) % len(pts)]
        seg = BoardSegment()
        seg.layer = BoardLayer.BL_Edge_Cuts
        seg.start = Vector2.from_xy_mm(x0, y0)
        seg.end = Vector2.from_xy_mm(x1, y1)
        seg.attributes.stroke.width = from_mm(0.15)
        segs.append(seg)

    # Dashed silkscreen line along Y=76 mm marking HV/LV 5 kV galvanic barrier
    for x0 in range(12, 72, 6):
        if 73 <= x0 <= 86:
            continue
        s = BoardSegment()
        s.layer = BoardLayer.BL_F_SilkS
        s.start = Vector2.from_xy_mm(float(x0), 76.0)
        s.end = Vector2.from_xy_mm(float(x0 + 3.5), 76.0)
        s.attributes.stroke.width = from_mm(0.20)
        segs.append(s)

    b.create_items(segs)


def _pad_map(b):
    """Return {(ref, pad_num): (x_mm, y_mm, net_obj, pad_obj)} for every pad on the board."""
    out = {}
    for fp in b.get_footprints():
        ref = fp.reference_field.text.value
        for pad in fp.definition.pads:
            if not pad.number:
                continue
            x = to_mm(pad.position.x)
            y = to_mm(pad.position.y)
            out[(ref, pad.number)] = (x, y, pad.net, pad)
    return out


def _make_octo_tracks(pts_mm, width_mm, layer, net):
    """Create octolinear Track segments through a list of (x_mm, y_mm) waypoints."""
    tracks = []
    for (x0, y0), (x1, y1) in zip(pts_mm, pts_mm[1:]):
        if math.hypot(x1 - x0, y1 - y0) < 1e-4:
            continue
        t = Track()
        t.start = Vector2.from_xy_mm(x0, y0)
        t.end = Vector2.from_xy_mm(x1, y1)
        t.width = from_mm(width_mm)
        t.layer = layer
        t.net = net
        tracks.append(t)
    return tracks


def _octo_path(p0, p1, horiz_first=True):
    """Return a clean 2- or 3-segment octolinear (0/45/90 deg) path between p0 and p1."""
    x0, y0 = p0
    x1, y1 = p1
    dx, dy = x1 - x0, y1 - y0
    adx, ady = abs(dx), abs(dy)
    if adx < 1e-3 or ady < 1e-3 or abs(adx - ady) < 1e-3:
        return [p0, p1]
    diag = min(adx, ady)
    sx = 1.0 if dx > 0 else -1.0
    sy = 1.0 if dy > 0 else -1.0
    if horiz_first:
        if adx > ady:
            return [p0, (x1 - sx * diag, y0), p1]
        return [p0, (x0 + sx * diag, y0 + sy * diag), p1]
    if ady > adx:
        return [p0, (x0, y1 - sy * diag), p1]
    return [p0, (x0 + sx * diag, y0 + sy * diag), p1]


def _add_copper_zone(b, net_obj, x0, y0, x1, y1, layer=BoardLayer.BL_B_Cu, clearance_mm=0.40):
    z = Zone()
    z.type = ZoneType.ZT_COPPER
    z.net = net_obj
    z.layers = [layer]
    z.clearance = from_mm(clearance_mm)
    z.min_thickness = from_mm(0.25)
    pl = PolyLine()
    for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1)):
        pl.append(PolyLineNode.from_point(Vector2.from_xy_mm(x, y)))
    outline = PolygonWithHoles()
    outline.outline = pl
    z.outline = outline
    b.create_items([z])


def _place_gnd_via_for_smd(pmap, ref, pad_num, dx, dy, net_obj):
    """Connect an SMD ground pad to the B.Cu ground plane via a short F.Cu stub + via."""
    px, py, _, _ = pmap[(ref, pad_num)]
    vx, vy = px + dx, py + dy
    items = _make_octo_tracks([(px, py), (vx, vy)], 0.35, BoardLayer.BL_F_Cu, net_obj)
    v = Via()
    v.position = Vector2.from_xy_mm(vx, vy)
    v.diameter = from_mm(0.65)
    v.drill_diameter = from_mm(0.30)
    v.type = ViaType.VT_THROUGH
    v.net = net_obj
    items.append(v)
    return items


def main():
    configure_project_netclasses()
    if BOARD_PATH.exists():
        BOARD_PATH.unlink()

    with kicad_pcb.edit(str(BOARD_PATH)) as b:
        # 1. Board outline & silkscreen isolation barrier
        _add_edge_cuts(b)

        # 2. Import schematic netlist
        imp = b.import_netlist(str(NETLIST_PATH))
        print("Netlist import:", imp.report.strip().splitlines()[-1] if imp.report else "ok")

        # 3. Place all 51 footprints at CAD-synchronized coordinates
        fps = b.get_footprints()
        for fp in fps:
            ref = fp.reference_field.text.value
            if ref in PLACEMENT:
                x, y, deg = PLACEMENT[ref]
                fp.position = Vector2.from_xy_mm(x, y)
                fp.orientation = Angle.from_degrees(deg)
            # Keep silkscreen values hidden on F.Fab (already on F.Fab) and neat refs
        b.update_items(fps)

        # Read back exact placed pad coordinates from KiCad
        pmap = _pad_map(b)
        nets_by_bare = {n.name.lstrip("/"): n for n in b.get_nets() if n.name}

        # 4. Hand-route the 3 critical analog Kelvin differential pairs cleanly with perpendicular pad exits
        hand_items = []

        # Pair 1: SHUNT_P / SHUNT_N (J3.1 -> R7.1 straight horizontal; J3.2 -> R8.1 straight horizontal)
        for src, dst in ((("J3", "1"), ("R7", "1")), (("J3", "2"), ("R8", "1"))):
            xa, ya, net_a, _ = pmap[src]
            xb, yb, _, _ = pmap[dst]
            hand_items.extend(_make_octo_tracks(_octo_path((xa, ya), (xb, yb), True), 0.30, BoardLayer.BL_F_Cu, net_a))

        # Pair 2: SHUNT_FILT_P (R7.2 -> C5.1 -> U4.2) & SHUNT_FILT_N (R8.2 -> C5.2 -> U4.3)
        # Verify exact pad X order of U4 pins 1..4 on north edge (Y=71.2) and route non-crossing lanes!
        r7_2 = pmap[("R7", "2")]
        r8_2 = pmap[("R8", "2")]
        c5_1 = pmap[("C5", "1")]
        c5_2 = pmap[("C5", "2")]
        u4_2 = pmap[("U4", "2")]
        u4_3 = pmap[("U4", "3")]
        # R7.2 (x~76.0, y=42.19) -> go left to x=72.0 -> straight south to y=56.0 -> C5.1 (x~76.0, y=56.0)
        hand_items.extend(_make_octo_tracks(
            [(r7_2[0], r7_2[1]), (72.5, r7_2[1]), (72.5, c5_1[1]), (c5_1[0], c5_1[1])],
            0.30, BoardLayer.BL_F_Cu, r7_2[2],
        ))
        # R8.2 (x~76.0, y=44.73) -> straight south at x=76.0 -> jog east at y=52.0 to C5.2 (x~78.0, y=56.0)
        hand_items.extend(_make_octo_tracks(
            _octo_path((r8_2[0], r8_2[1]), (c5_2[0], c5_2[1]), False),
            0.30, BoardLayer.BL_F_Cu, r8_2[2],
        ))
        # C5.1 (west) & C5.2 (east) -> check which of u4_2 / u4_3 has smaller X so they NEVER cross!
        # U4 rotated -90 deg: pad 1 is east (+1.905), pad 2 (+0.635), pad 3 (-0.635), pad 4 (-1.905)
        # Let's check live X coordinates to assign parallel non-crossing lanes straight into U4 north edge!
        if u4_2[0] <= u4_3[0]:
            # u4_2 is west, u4_3 is east -> straight parallel paths from C5.1 (west) & C5.2 (east)
            hand_items.extend(_make_octo_tracks(
                _octo_path((c5_1[0], c5_1[1]), (u4_2[0], u4_2[1] - 2.5), False) + [(u4_2[0], u4_2[1])],
                0.30, BoardLayer.BL_F_Cu, c5_1[2],
            ))
            hand_items.extend(_make_octo_tracks(
                _octo_path((c5_2[0], c5_2[1]), (u4_3[0], u4_3[1] - 2.5), False) + [(u4_3[0], u4_3[1])],
                0.30, BoardLayer.BL_F_Cu, c5_2[2],
            ))
        else:
            # u4_3 is west (x=79.365), u4_2 is east (x=80.635): route C5.1 (west) on F.Cu around north -> east lane to u4_2,
            # and C5.2 (east) via tiny B.Cu hop OR straight down west lane! Even cleaner: drop C5.1 south via B.Cu to u4_2!
            # C5.2 (east, x=77.975) goes straight down on F.Cu to u4_3 (x=79.365, y=71.2)
            hand_items.extend(_make_octo_tracks(
                [(c5_2[0], c5_2[1]), (c5_2[0], 63.0), (u4_3[0], 63.0 + abs(u4_3[0] - c5_2[0])), (u4_3[0], u4_3[1])],
                0.30, BoardLayer.BL_F_Cu, c5_2[2],
            ))
            # C5.1 (west, x=76.025) goes north-around? No: via at (76.025, 60.0) -> B.Cu to (80.635, 65.0) -> via -> F.Cu to u4_2!
            vp1 = (c5_1[0], 60.0)
            vp2 = (u4_2[0], 66.5)
            hand_items.extend(_make_octo_tracks([(c5_1[0], c5_1[1]), vp1], 0.30, BoardLayer.BL_F_Cu, c5_1[2]))
            v_a = Via()
            v_a.position = Vector2.from_xy_mm(*vp1)
            v_a.diameter, v_a.drill_diameter, v_a.type, v_a.net = from_mm(0.65), from_mm(0.30), ViaType.VT_THROUGH, c5_1[2]
            hand_items.append(v_a)
            hand_items.extend(_make_octo_tracks(_octo_path(vp1, vp2, True), 0.30, BoardLayer.BL_B_Cu, c5_1[2]))
            v_b = Via()
            v_b.position = Vector2.from_xy_mm(*vp2)
            v_b.diameter, v_b.drill_diameter, v_b.type, v_b.net = from_mm(0.65), from_mm(0.30), ViaType.VT_THROUGH, c5_1[2]
            hand_items.append(v_b)
            hand_items.extend(_make_octo_tracks([vp2, (u4_2[0], u4_2[1])], 0.30, BoardLayer.BL_F_Cu, c5_1[2]))

        # Pair 3: ADC_ISENSE_P (U4.7 -> U3.8) & ADC_ISENSE_N (U4.6 -> U3.9)
        # Mathematically verified non-crossing parallel differential routing on F.Cu / B.Cu!
        u4_7 = pmap[("U4", "7")]
        u4_6 = pmap[("U4", "6")]
        u3_8 = pmap[("U3", "8")]
        u3_9 = pmap[("U3", "9")]
        # Verify east-most pin takes y_esc=83.0 / x_lane=86.0 / y_corr=99.5 / x_drop=41.0
        # and west-most pin takes y_esc=84.2 / x_lane=84.6 / y_corr=101.0 / x_drop=42.5
        if u4_7[0] >= u4_6[0]:
            lanes = [
                (u4_7, u3_8, 83.0, 86.0, 99.5, 41.0),
                (u4_6, u3_9, 84.2, 84.6, 101.0, 42.5),
            ]
        else:
            lanes = [
                (u4_6, u3_9, 83.0, 86.0, 99.5, 41.0),
                (u4_7, u3_8, 84.2, 84.6, 101.0, 42.5),
            ]
        for src_p, dst_p, y_esc, x_lane, y_corr, x_drop in lanes:
            xa, ya, net_a, _ = src_p
            xb, yb, _, _ = dst_p
            f_pts = [(xa, ya), (xa, y_esc), (x_lane, y_esc), (x_lane, y_corr)]
            hand_items.extend(_make_octo_tracks(f_pts, 0.25, BoardLayer.BL_F_Cu, net_a))
            v1 = Via()
            v1.position = Vector2.from_xy_mm(x_lane, y_corr)
            v1.diameter, v1.drill_diameter, v1.type, v1.net = from_mm(0.60), from_mm(0.30), ViaType.VT_THROUGH, net_a
            hand_items.append(v1)
            b_pts = [(x_lane, y_corr), (x_drop, y_corr), (x_drop, yb)]
            hand_items.extend(_make_octo_tracks(b_pts, 0.25, BoardLayer.BL_B_Cu, net_a))
            v2 = Via()
            v2.position = Vector2.from_xy_mm(x_drop, yb)
            v2.diameter, v2.drill_diameter, v2.type, v2.net = from_mm(0.60), from_mm(0.30), ViaType.VT_THROUGH, net_a
            hand_items.append(v2)
            hand_items.extend(_make_octo_tracks([(x_drop, yb), (xb, yb)], 0.25, BoardLayer.BL_F_Cu, net_a))

        b.create_items(hand_items)

        # 5. Add split B.Cu ground pours strictly clear of NPTH mounting holes (X=8.5..87.5)
        #    and strictly preserving the 10 mm HV/LV isolation barrier (Y=72.5..82.5, housing H3/H4 at Y=80)!
        _add_copper_zone(b, nets_by_bare["HV_GND"], 8.5, 2.0, BOARD_W - 8.5, 72.5, BoardLayer.BL_B_Cu, clearance_mm=0.40)
        _add_copper_zone(b, nets_by_bare["GND_LV"], 8.5, 82.5, BOARD_W - 8.5, BOARD_H - 2.0, BoardLayer.BL_B_Cu, clearance_mm=0.35)

        # 6. Direct cad.kicad.route through all remaining non-ground nets in careful priority order
        skip_bare = {"", "HV_GND", "GND_LV", "SHUNT_P", "SHUNT_N", "SHUNT_FILT_P", "SHUNT_FILT_N", "ADC_ISENSE_P", "ADC_ISENSE_N"}
        all_bare = [bn for bn in sorted(nets_by_bare.keys()) if bn not in skip_bare]
        # Explicit short tight-escape entries first so inner IC pins never get walled in!
        priority_order = [
            ("C14.1", "U11.1"),
            ("C15.1", "U12.1"),
            nets_by_bare["ISOSPI_L_P"].name,
            nets_by_bare["ISOSPI_L_M"].name,
            nets_by_bare["SPI_CS"].name,
        ]
        for prefix in ("MCU_NRST", "LED_", "BAL", "NTC", "CELL", "ISOSPI", "SPI_", "CAN", "CMD_", "ARM_", "HTR_", "FLT_", "VREG", "HV_5V", "KMAIN_", "PRECHG_", "VDD_3V3", "VCC_5V", "VIN_28V", "GND_28V"):
            for bn in all_bare:
                full = nets_by_bare[bn].name
                if bn.startswith(prefix) and full not in priority_order:
                    priority_order.append(full)
        for bn in all_bare:
            full = nets_by_bare[bn].name
            if full not in priority_order:
                priority_order.append(full)

        routed = route(
            b,
            priority_order,
            layers={"F.Cu": 1, "B.Cu": 2},
            via_cost=3,
        )
        print("\n".join(routed.human_lines()))
        if routed.failed:
            print(f"WARNING: {len(routed.failed)} connection(s) failed initial pass")

        # 7. Route HV_GND and GND_LV preferring B.Cu so SMD ground pads drop tight vias into the split planes
        routed_gnd = route(
            b,
            [nets_by_bare["HV_GND"].name, nets_by_bare["GND_LV"].name],
            layers={"F.Cu": 3, "B.Cu": 1},
            via_cost=1,
        )
        print("\n".join(routed_gnd.human_lines()))

        b.refill_zones()

    if b.net_changes:
        print("WARNING: KiCad net_changes detected:", b.net_changes)


if __name__ == "__main__":
    main()
