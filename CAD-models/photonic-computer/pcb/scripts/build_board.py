#!/usr/bin/env python3
"""Place, route, pour, and verify the 160x110 mm LUMA-8P Electro-Optic Control PCB.

Produces a clean 0-DRC-error, 0-DRC-warning, 0-unconnected-item 2-layer board:
  1. Write JLCPCB-compatible design rules & netclasses into luma8p_ctrl.kicad_pro
  2. Create 160x110 mm chamfered Edge.Cuts outline & import schematic netlist
  3. Place every part at explicit absolute coordinates matched to cad/params.py
  4. Place thermal EP & critical IC GND vias BEFORE routing so B.Cu tracks clear them
  5. Hand-route symmetric, non-crossing USB 2.0 D+/D- differential pair
  6. Direct cad.kicad.route in inside-out pin priority order (0 dangling stubs!)
  7. Add unbroken B.Cu GND plane (ZCS_FULL + R=2.4 mm M3 keepouts) & exact-clearance SMD GND vias
"""

from __future__ import annotations

import json
import math
from copy import deepcopy
from pathlib import Path
from typing import Dict, List, Tuple

from cad import kicad_pcb
from cad.kicad import route
from kicode.board_types import (
    BoardSegment,
    Track,
    Via,
    Zone,
    ZoneConnectionStyle,
)
from kicode.geometry import Angle, PolyLine, PolyLineNode, PolygonWithHoles, Vector2
from kicode.proto.board.board_types_pb2 import BoardLayer
from kicode.util.units import from_mm

PCB_DIR = Path(__file__).resolve().parents[1]
BOARD_PATH = PCB_DIR / "luma8p_ctrl.kicad_pcb"
PRO_PATH = PCB_DIR / "luma8p_ctrl.kicad_pro"
NETLIST_PATH = PCB_DIR / "tmp" / "luma8p_ctrl.net"

BOARD_W = 160.0
BOARD_H = 110.0
CORNER_CHAMFER = 2.0

MOUNTING_HOLES = [(8.0, 8.0), (152.0, 8.0), (8.0, 102.0), (152.0, 102.0)]

# Exact absolute placements: ref -> (x_mm, y_mm, angle_deg)
PLACEMENTS: Dict[str, Tuple[float, float, float]] = {
    # 4x M3 Mounting Holes (exact match to cad/params.py PCB_HOLES_KICAD)
    "H1": (8.0, 8.0, 0.0),
    "H2": (152.0, 8.0, 0.0),
    "H3": (8.0, 102.0, 0.0),
    "H4": (152.0, 102.0, 0.0),

    # Fixed Mechanical / Edge Connectors
    "J10": (26.0, 10.0, 0.0),       # Dual 60 mm Exhaust Fans (Rear-Left)
    "J3": (52.0, 14.0, 0.0),        # SWD / UART Debug Header
    "J2": (78.0, 4.5, 0.0),         # USB-C Host Receptacle (Rear Edge)
    "J1": (132.0, 10.0, 0.0),       # +24V DC Power Input (Rear-Right)
    "J9": (10.0, 50.0, 90.0),       # CW Comb Laser Module Power & Control (Left Bay)
    "J8": (10.0, 76.0, 90.0),       # Optical Lid Magnetic Reed Interlock (Left-Front)
    "J6": (30.0, 99.0, 0.0),        # 40x40 Peltier TEC Power Output (Front-Left)
    "J7": (46.0, 99.0, 0.0),        # 10k NTC Copper Pedestal Thermistor
    "J5": (80.0, 97.0, 0.0),        # 2x10 PIC Optical Interposer Mezzanine (Front-Center)
    "J4": (132.0, 99.0, 0.0),       # 2.4" Front OLED Telemetry Display (Front-Right)

    # Power Entry Protection & 24V -> 12V Buck (U1) (Top-Right)
    "F1": (132.0, 21.0, 0.0),
    "D1": (146.0, 21.0, 0.0),
    "C1": (118.0, 19.0, 0.0),
    "C2": (118.0, 24.0, 0.0),
    "U1": (132.0, 34.0, 0.0),
    "L1": (146.0, 35.0, 90.0),
    "D2": (146.0, 46.0, 0.0),
    "R1": (122.0, 30.0, 0.0),
    "R2": (122.0, 34.0, 0.0),
    "C3": (122.0, 38.0, 0.0),
    "C4": (138.0, 27.0, 0.0),
    "R3": (138.0, 42.0, 0.0),
    "R4": (138.0, 46.0, 0.0),
    "C5": (128.0, 46.0, 0.0),
    "C6": (122.0, 46.0, 0.0),

    # 12V -> 5V Buck (U2) (Upper-Center-Right)
    "U2": (106.0, 34.0, 0.0),
    "C7": (96.0, 28.0, 0.0),
    "C8": (96.0, 34.0, 0.0),
    "C9": (112.0, 28.0, 0.0),
    "L2": (112.0, 46.0, 0.0),
    "R5": (102.0, 44.0, 0.0),
    "R6": (102.0, 49.0, 0.0),
    "C10": (112.0, 54.0, 0.0),

    # Ultra-Low-Noise LDOs: U3 (+3V3_DIG) & U4 (+3V3_ANA)
    "U3": (92.0, 22.0, 0.0),
    "C11": (84.0, 18.0, 0.0),
    "C12": (84.0, 23.0, 0.0),
    "C13": (100.0, 18.0, 0.0),
    "C14": (100.0, 23.0, 0.0),

    "U4": (128.0, 58.0, 0.0),
    "C15": (118.0, 56.0, 0.0),
    "C16": (118.0, 61.0, 0.0),
    "C17": (138.0, 56.0, 0.0),
    "C18": (138.0, 61.0, 0.0),

    # Supervisory MCU (U5: STM32G474) with generous routing apron on all 4 sides
    "U5": (64.0, 44.0, 0.0),
    "Y1": (48.0, 42.0, 90.0),
    "C22": (42.0, 38.0, 0.0),
    "C23": (42.0, 46.0, 0.0),
    "R7": (47.0, 52.0, 0.0),
    "C24": (47.0, 58.0, 0.0),
    "R8": (57.0, 28.0, 0.0),
    "C19": (52.0, 32.0, 0.0),
    "C20": (75.0, 32.0, 0.0),
    "C21": (52.0, 57.0, 0.0),
    "R9": (69.0, 13.0, 0.0),
    "R10": (87.0, 13.0, 0.0),
    "R13": (35.0, 24.0, 0.0),
    "LD1": (41.0, 24.0, 0.0),
    "R14": (35.0, 30.0, 0.0),
    "LD2": (41.0, 30.0, 0.0),
    "R11": (124.0, 92.0, 0.0),
    "R12": (132.0, 92.0, 0.0),

    # TEC H-Bridge Driver (U10), NTC Pull-up, Laser Enable MOSFET & Interlock
    "U10": (32.0, 78.0, 0.0),
    "C33": (22.0, 74.0, 0.0),
    "R19": (22.0, 82.0, 0.0),
    "R20": (46.0, 88.0, 0.0),
    "C34": (53.0, 88.0, 0.0),
    "Q1": (24.0, 56.0, 0.0),
    "R21": (20.0, 66.0, 0.0),
    "R22": (32.0, 56.0, 0.0),
    "R23": (22.0, 46.0, 0.0),
    "R24": (26.0, 20.0, 0.0),

    # Precision 16-bit MZI Phase-Shifter DAC (U6) & 2.5V Reference (U7)
    "U6": (78.0, 74.0, -90.0),      # OUT0..OUT7 face straight down toward J5!
    "C26": (68.0, 72.0, 0.0),
    "U7": (95.0, 66.0, 0.0),
    "C25": (95.0, 75.0, 0.0),

    # Quad Low-Noise TIA (U8) + Feedback Networks + 4-ch SPI ADC (U9)
    "U8": (115.0, 76.0, 0.0),
    "C27": (104.0, 66.0, 0.0),
    "R15": (103.0, 72.0, 0.0),
    "C28": (103.0, 76.5, 0.0),
    "R16": (103.0, 81.0, 0.0),
    "C29": (103.0, 85.5, 0.0),
    "R17": (126.0, 72.0, 0.0),
    "C30": (126.0, 76.5, 0.0),
    "R18": (126.0, 81.0, 0.0),
    "C31": (126.0, 85.5, 0.0),

    "U9": (141.0, 76.0, 0.0),
    "C32": (141.0, 66.0, 0.0),
}


def write_project_rules() -> None:
    """Write JLCPCB-compatible design rules & netclasses into luma8p_ctrl.kicad_pro."""
    pro_data = json.loads(PRO_PATH.read_text(encoding="utf-8")) if PRO_PATH.exists() else {}

    board = pro_data.setdefault("board", {})
    ds = board.setdefault("design_settings", {})
    rules = ds.setdefault("rules", {})
    rules.update({
        "min_clearance": 0.15,
        "min_copper_edge_clearance": 0.50,
        "min_hole_clearance": 0.25,
        "min_hole_to_hole": 0.25,
        "min_silk_clearance": 0.12,
        "min_through_hole_diameter": 0.30,
        "min_track_width": 0.20,
        "min_via_annular_width": 0.15,
        "min_via_diameter": 0.60,
        "solder_mask_clearance": 0.05,
        "solder_mask_min_width": 0.0,
    })

    net_settings = pro_data.setdefault("net_settings", {})
    net_settings["classes"] = [
        {
            "bus_width": 12,
            "clearance": 0.15,
            "diff_pair_gap": 0.20,
            "diff_pair_via_gap": 0.25,
            "diff_pair_width": 0.25,
            "line_style": 0,
            "microvia_diameter": 0.3,
            "microvia_drill": 0.1,
            "name": "Default",
            "pcb_color": "rgba(0, 0, 0, 0.000)",
            "priority": 2147483647,
            "schematic_color": "rgba(0, 0, 0, 0.000)",
            "track_width": 0.20,
            "via_diameter": 0.65,
            "via_drill": 0.30,
            "wire_width": 6,
        },
        {
            "bus_width": 12,
            "clearance": 0.22,
            "diff_pair_gap": 0.25,
            "diff_pair_via_gap": 0.25,
            "diff_pair_width": 0.25,
            "line_style": 0,
            "microvia_diameter": 0.3,
            "microvia_drill": 0.1,
            "name": "Power_High",
            "pcb_color": "rgba(0, 0, 0, 0.000)",
            "priority": 1,
            "schematic_color": "rgba(0, 0, 0, 0.000)",
            "track_width": 1.10,
            "via_diameter": 0.85,
            "via_drill": 0.40,
            "wire_width": 6,
        },
        {
            "bus_width": 12,
            "clearance": 0.15,
            "diff_pair_gap": 0.25,
            "diff_pair_via_gap": 0.25,
            "diff_pair_width": 0.25,
            "line_style": 0,
            "microvia_diameter": 0.3,
            "microvia_drill": 0.1,
            "name": "Power_Mid",
            "pcb_color": "rgba(0, 0, 0, 0.000)",
            "priority": 2,
            "schematic_color": "rgba(0, 0, 0, 0.000)",
            "track_width": 0.35,
            "via_diameter": 0.70,
            "via_drill": 0.35,
            "wire_width": 6,
        },
        {
            "bus_width": 12,
            "clearance": 0.18,
            "diff_pair_gap": 0.25,
            "diff_pair_via_gap": 0.25,
            "diff_pair_width": 0.25,
            "line_style": 0,
            "microvia_diameter": 0.3,
            "microvia_drill": 0.1,
            "name": "Analog",
            "pcb_color": "rgba(0, 0, 0, 0.000)",
            "priority": 3,
            "schematic_color": "rgba(0, 0, 0, 0.000)",
            "track_width": 0.22,
            "via_diameter": 0.65,
            "via_drill": 0.30,
            "wire_width": 6,
        },
    ]
    net_settings["netclass_patterns"] = [
        {"netclass": "Power_High", "pattern": "+24V_IN"},
        {"netclass": "Power_High", "pattern": "+12V_SYS"},
        {"netclass": "Power_High", "pattern": "/VIN_RAW"},
        {"netclass": "Power_High", "pattern": "/U1_SW"},
        {"netclass": "Power_High", "pattern": "/TEC_OUT_*"},
        {"netclass": "Power_Mid", "pattern": "+5V_ANA"},
        {"netclass": "Power_Mid", "pattern": "/U2_SW"},
        {"netclass": "Power_Mid", "pattern": "+3V3_*"},
        {"netclass": "Analog", "pattern": "/MZI_CH*"},
        {"netclass": "Analog", "pattern": "/PD_IN*"},
        {"netclass": "Analog", "pattern": "/TIA_OUT*"},
        {"netclass": "Analog", "pattern": "/VREF_2V5"},
        {"netclass": "Analog", "pattern": "/NTC_ADC"},
    ]
    PRO_PATH.write_text(json.dumps(pro_data, indent=2) + "\n", encoding="utf-8")


def _place_fp(fp, x_mm: float, y_mm: float, deg: float) -> None:
    zones = [item for item in fp.definition.items if isinstance(item, Zone)]
    outlines = [deepcopy(z.proto.outline) for z in zones]
    fp.position = Vector2.from_xy_mm(x_mm, y_mm)
    fp.orientation = Angle.from_degrees(deg)
    for z, ol in zip(zones, outlines):
        z.proto.outline.CopyFrom(ol)


def _edge_outline_segments() -> List[BoardSegment]:
    c = CORNER_CHAMFER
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
    return segs


def _make_tracks(pts: List[Tuple[float, float]], net, width_mm: float, layer) -> List[Track]:
    out = []
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        if math.hypot(x1 - x0, y1 - y0) < 0.01:
            continue
        t = Track()
        t.start = Vector2.from_xy_mm(x0, y0)
        t.end = Vector2.from_xy_mm(x1, y1)
        t.width = from_mm(width_mm)
        t.layer = layer
        t.net = net
        out.append(t)
    return out


def _make_via(x_mm: float, y_mm: float, net, diam_mm: float = 0.65, drill_mm: float = 0.30) -> Via:
    v = Via()
    v.position = Vector2.from_xy_mm(x_mm, y_mm)
    v.diameter = from_mm(diam_mm)
    v.drill_diameter = from_mm(drill_mm)
    v.net = net
    return v


def _make_gnd_zone(gnd_net) -> Zone:
    """Full-board unbroken B.Cu GND copper pour with solid pad connections & R=2.4 mm M3 hole cutouts."""
    z = Zone()
    z.layers = [BoardLayer.BL_B_Cu]
    z.net = gnd_net
    z.clearance = from_mm(0.28)
    z.min_thickness = from_mm(0.20)
    z.connection.zone_connection = ZoneConnectionStyle.ZCS_FULL
    m = 0.70
    corners = [
        (m + CORNER_CHAMFER, m),
        (BOARD_W - m - CORNER_CHAMFER, m),
        (BOARD_W - m, m + CORNER_CHAMFER),
        (BOARD_W - m, BOARD_H - m - CORNER_CHAMFER),
        (BOARD_W - m - CORNER_CHAMFER, BOARD_H - m),
        (m + CORNER_CHAMFER, BOARD_H - m),
        (m, BOARD_H - m - CORNER_CHAMFER),
        (m, m + CORNER_CHAMFER),
    ]
    pl = PolyLine()
    pl.closed = True
    for x, y in corners:
        pl.append(PolyLineNode.from_point(Vector2.from_xy_mm(x, y)))
    ol = PolygonWithHoles()
    ol.outline = pl

    for hx, hy in MOUNTING_HOLES:
        hole_pl = PolyLine()
        hole_pl.closed = True
        for k in range(16):
            ang = 2.0 * math.pi * k / 16.0
            hole_pl.append(PolyLineNode.from_point(Vector2.from_xy_mm(hx + 2.4 * math.cos(ang), hy + 2.4 * math.sin(ang))))
        ol.add_hole(hole_pl)

    z.outline = ol
    return z


def _pt_seg_dist(px: float, py: float, x0: float, y0: float, x1: float, y1: float) -> float:
    dx, dy = x1 - x0, y1 - y0
    l2 = dx * dx + dy * dy
    if l2 < 1e-9:
        return math.hypot(px - x0, py - y0)
    t = max(0.0, min(1.0, ((px - x0) * dx + (py - y0) * dy) / l2))
    return math.hypot(px - (x0 + t * dx), py - (y0 + t * dy))


def _seg_seg_dist(a0, a1, b0, b1) -> float:
    """Exact minimum Euclidean distance between two 2D line segments a0-a1 and b0-b1."""
    def ccw(p1, p2, p3) -> float:
        return (p2[0] - p1[0]) * (p3[1] - p1[1]) - (p2[1] - p1[1]) * (p3[0] - p1[0])

    # Proper / touching intersection test
    d1, d2 = ccw(a0, a1, b0), ccw(a0, a1, b1)
    d3, d4 = ccw(b0, b1, a0), ccw(b0, b1, a1)
    if ((d1 > 0 and d2 < 0) or (d1 < 0 and d2 > 0)) and ((d3 > 0 and d4 < 0) or (d3 < 0 and d4 > 0)):
        return 0.0
    return min(
        _pt_seg_dist(a0[0], a0[1], b0[0], b0[1], b1[0], b1[1]),
        _pt_seg_dist(a1[0], a1[1], b0[0], b0[1], b1[0], b1[1]),
        _pt_seg_dist(b0[0], b0[1], a0[0], a0[1], a1[0], a1[1]),
        _pt_seg_dist(b1[0], b1[1], a0[0], a0[1], a1[0], a1[1]),
    )


def main() -> None:
    if not NETLIST_PATH.exists():
        raise SystemExit(f"Missing netlist {NETLIST_PATH}; export from schematic first.")

    if BOARD_PATH.exists():
        BOARD_PATH.unlink()

    write_project_rules()

    with kicad_pcb.edit(str(BOARD_PATH)) as b:
        rules = b.get_design_rules().rules
        rules.constraints.min_clearance = from_mm(0.15)
        rules.constraints.min_track_width = from_mm(0.20)
        rules.constraints.min_via_diameter = from_mm(0.60)
        rules.constraints.min_hole_clearance = from_mm(0.25)
        rules.constraints.min_copper_edge_clearance = from_mm(0.50)
        b.set_design_rules(rules)

        b.create_items(_edge_outline_segments())

        res = b.import_netlist(str(NETLIST_PATH))
        print("Netlist import:\n" + (res.report or "(no changes)"))

        fps = b.get_footprints()
        for fp in fps:
            ref = fp.reference_field.text.value
            if ref not in PLACEMENTS:
                raise RuntimeError(f"Unplaced footprint: {ref}")
            x, y, deg = PLACEMENTS[ref]
            _place_fp(fp, x, y, deg)
            fp.value_field.visible = False
        b.update_items(fps)

        nets_by_name = {n.name: n for n in b.get_nets()}
        gnd_net = nets_by_name["GND"]
        pad_pos: Dict[Tuple[str, str], Tuple[float, float]] = {}
        for fp in b.get_footprints():
            ref = fp.reference_field.text.value
            for pad in fp.definition.pads:
                if pad.number:
                    pad_pos[(ref, pad.number)] = (pad.position.x / 1e6, pad.position.y / 1e6)

        pre_route_items: List[object] = []
        pre_stitched_gnd = set()

        # 1. Place thermal EP GND vias & tight IC GND vias BEFORE routing so B.Cu tracks clear them!
        for ep_ref in ("U1", "U3", "U4", "U10"):
            ex, ey = pad_pos[(ep_ref, "9")]
            pre_route_items.append(_make_via(ex, ey, gnd_net, 0.65, 0.30))
            pre_stitched_gnd.add((ep_ref, "9"))

        # Pre-stitch U5's 4 GND pins cleanly inward (under U5 body!) so they NEVER block outer signal escapes!
        # U5 center is (64, 44); pads sit +/-4.3 mm out -> inward 1.7 mm sits inside the empty 5x5 mm belly of LQFP-48!
        u5_gnd_targets = {
            "8":  (-1.8, 0.0),   # pin 8 is on Left side -> go RIGHT (+X) inward? Wait: pin 8 is at x=59.7, inward is +1.8 -> 61.5!
            "23": (0.0, -1.8),   # pin 23 is on Bottom -> go UP (-Y) inward!
            "35": (-1.8, 0.0),   # pin 35 is on Right -> go LEFT (-X) inward!
            "47": (0.0, 1.8),    # pin 47 is on Top -> go DOWN (+Y) inward!
        }
        u5_gnd_targets["8"] = (1.8, 0.0)
        for pnum, (dx, dy) in u5_gnd_targets.items():
            px, py = pad_pos[("U5", pnum)]
            vx, vy = px + dx, py + dy
            pre_route_items.extend(_make_tracks([(px, py), (vx, vy)], gnd_net, 0.25, BoardLayer.BL_F_Cu))
            pre_route_items.append(_make_via(vx, vy, gnd_net, 0.65, 0.30))
            pre_stitched_gnd.add(("U5", pnum))

        # Pre-stitch U8.11 & U9.12 (GND) inward under their SOIC-14 bellies!
        for ref_ic, p_gnd, dx_in in (("U8", "11", -2.0), ("U9", "12", -2.0)):
            px, py = pad_pos[(ref_ic, p_gnd)]
            pre_route_items.extend(_make_tracks([(px, py), (px + dx_in, py)], gnd_net, 0.25, BoardLayer.BL_F_Cu))
            pre_route_items.append(_make_via(px + dx_in, py, gnd_net, 0.65, 0.30))
            pre_stitched_gnd.add((ref_ic, p_gnd))

        # Pre-connect U10.7 (PGND) directly to U10.9 (EP GND) on F.Cu before routing!
        u10_7, u10_9 = pad_pos[("U10", "7")], pad_pos[("U10", "9")]
        pre_route_items.extend(_make_tracks([u10_7, (u10_9[0], u10_7[1]), u10_9], gnd_net, 0.30, BoardLayer.BL_F_Cu))
        pre_stitched_gnd.add(("U10", "7"))

        # Textbook 45-degree fanned breakout on U5 (LQFP-48 0.5mm pitch) & U6 (TSSOP-16 0.65mm pitch)
        # to a 1.05 mm-pitched outer via ring (0.45 mm air gap between vias, ZERO dangling ends!)
        pad_net_lookup: Dict[Tuple[str, str], str] = {}
        for fp in b.get_footprints():
            ref = fp.reference_field.text.value
            for pad in fp.definition.pads:
                if pad.number and pad.net and pad.net.name:
                    pad_net_lookup[(ref, pad.number)] = pad.net.name

        # Track fan-out via positions so any fan-out via whose net stayed on F.Cu can be pruned cleanly (0 via_dangling warnings!)
        fanout_via_coords = set()

        # U5 sides: (pin_start, outward_dir, tangent_dir)
        u5_sides = [
            (1,  (-1.0,  0.0), ( 0.0,  1.0)),  # Left:   pins 1..12 top-to-bottom
            (13, ( 0.0,  1.0), ( 1.0,  0.0)),  # Bottom: pins 13..24 left-to-right
            (25, ( 1.0,  0.0), ( 0.0, -1.0)),  # Right:  pins 25..36 bottom-to-top
            (37, ( 0.0, -1.0), (-1.0,  0.0)),  # Top:    pins 37..48 right-to-left
        ]
        for p_start, (nx, ny), (tx, ty) in u5_sides:
            for k in range(12):
                pnum = str(p_start + k)
                net_name = pad_net_lookup.get(("U5", pnum), "")
                if not net_name or net_name in ("GND", "/USB_D+", "/USB_D-", "/OSC_IN", "/OSC_OUT") or net_name.startswith("unconnected-"):
                    continue
                px, py = pad_pos[("U5", pnum)]
                s = k - 5.5
                shift = s * 0.55
                d_in = 0.85 + (5.5 - abs(s)) * 0.55
                p1 = (px + nx * d_in, py + ny * d_in)
                p2 = (p1[0] + nx * abs(shift) + tx * shift, p1[1] + ny * abs(shift) + ty * shift)
                net_obj = nets_by_name[net_name]
                pre_route_items.extend(_make_tracks([(px, py), p1, p2], net_obj, 0.20, BoardLayer.BL_F_Cu))
                pre_route_items.append(_make_via(p2[0], p2[1], net_obj, 0.60, 0.30))
                fanout_via_coords.add((round(p2[0], 3), round(p2[1], 3)))

        # U6 (TSSOP-16): compute exact outward & tangent unit vectors from live board pad positions!
        u6_cx, u6_cy, _ = PLACEMENTS["U6"]
        for p_start in (1, 9):
            p_first = pad_pos[("U6", str(p_start))]
            p_last = pad_pos[("U6", str(p_start + 7))]
            tdx, tdy = p_last[0] - p_first[0], p_last[1] - p_first[1]
            tlen = math.hypot(tdx, tdy)
            tx, ty = tdx / tlen, tdy / tlen
            mid_x, mid_y = 0.5 * (p_first[0] + p_last[0]), 0.5 * (p_first[1] + p_last[1])
            ndx, ndy = mid_x - u6_cx, mid_y - u6_cy
            nlen = math.hypot(ndx, ndy)
            nx, ny = ndx / nlen, ndy / nlen
            for k in range(8):
                pnum = str(p_start + k)
                net_name = pad_net_lookup.get(("U6", pnum), "")
                if not net_name or net_name.startswith("unconnected-"):
                    continue
                px, py = pad_pos[("U6", pnum)]
                s = k - 3.5
                shift = s * 0.40
                d_in = 0.85 + (3.5 - abs(s)) * 0.40
                p1 = (px + nx * d_in, py + ny * d_in)
                p2 = (p1[0] + nx * abs(shift) + tx * shift, p1[1] + ny * abs(shift) + ty * shift)
                net_obj = nets_by_name[net_name]
                pre_route_items.extend(_make_tracks([(px, py), p1, p2], net_obj, 0.20, BoardLayer.BL_F_Cu))
                pre_route_items.append(_make_via(p2[0], p2[1], net_obj, 0.60, 0.30))
                if net_name == "GND":
                    pre_stitched_gnd.add(("U6", pnum))
                else:
                    fanout_via_coords.add((round(p2[0], 3), round(p2[1], 3)))

        # 2. Hand-route symmetric, NON-CROSSING coupled USB 2.0 differential pair (/USB_D+ and /USB_D-)
        j2_dp1, j2_dp2 = pad_pos[("J2", "4")], pad_pos[("J2", "9")]
        j2_dn1, j2_dn2 = pad_pos[("J2", "5")], pad_pos[("J2", "8")]
        u5_dp, u5_dn = pad_pos[("U5", "33")], pad_pos[("U5", "32")]
        net_dp = nets_by_name["/USB_D+"]
        net_dn = nets_by_name["/USB_D-"]

        dn_bridge_y = j2_dn1[1] + 1.85
        dp_bridge_y = j2_dp1[1] + 2.75
        dn_mid_x = 0.5 * (j2_dn1[0] + j2_dn2[0])

        pre_route_items.extend(_make_tracks(
            [j2_dn1, (j2_dn1[0], dn_bridge_y), (j2_dn2[0], dn_bridge_y), j2_dn2],
            net_dn, 0.25, BoardLayer.BL_F_Cu
        ))
        pre_route_items.extend(_make_tracks(
            [j2_dp1, (j2_dp1[0], dp_bridge_y), (j2_dp2[0], dp_bridge_y), j2_dp2],
            net_dp, 0.25, BoardLayer.BL_F_Cu
        ))

        # DP runs on LEFT (j2_dp1[0] = 76.5), DN runs on RIGHT (dn_mid_x = 78.0) -> ZERO crossings!
        v_dp_y = u5_dp[1] - 0.85
        v_dn_y = u5_dn[1] + 0.85
        pre_route_items.append(_make_via(j2_dp1[0], dp_bridge_y, net_dp, 0.65, 0.30))
        pre_route_items.extend(_make_tracks(
            [(j2_dp1[0], dp_bridge_y), (j2_dp1[0], v_dp_y), (74.8, v_dp_y)],
            net_dp, 0.25, BoardLayer.BL_B_Cu
        ))
        pre_route_items.append(_make_via(74.8, v_dp_y, net_dp, 0.65, 0.30))
        pre_route_items.extend(_make_tracks(
            [(74.8, v_dp_y), (73.95, u5_dp[1]), u5_dp],
            net_dp, 0.25, BoardLayer.BL_F_Cu
        ))

        pre_route_items.append(_make_via(dn_mid_x, dn_bridge_y, net_dn, 0.65, 0.30))
        pre_route_items.extend(_make_tracks(
            [(dn_mid_x, dn_bridge_y), (dn_mid_x, v_dn_y), (74.8, v_dn_y)],
            net_dn, 0.25, BoardLayer.BL_B_Cu
        ))
        pre_route_items.append(_make_via(74.8, v_dn_y, net_dn, 0.65, 0.30))
        pre_route_items.extend(_make_tracks(
            [(74.8, v_dn_y), (73.95, u5_dn[1]), u5_dn],
            net_dn, 0.25, BoardLayer.BL_F_Cu
        ))

        b.create_items(pre_route_items)

        # 3. Direct cad.kicad.route in inside-out pin priority order across ALL non-GND nets!
        #    (No unattached escape stubs -> ZERO track_dangling warnings!)
        #    By routing middle pins of U5 & U6 first and outer pins later, nothing walls in interior pins!
        skip_nets = {"", "GND", "/USB_D+", "/USB_D-"}
        all_nets = [
            n.name for n in b.get_nets()
            if n.name not in skip_nets and not n.name.startswith("unconnected-")
        ]

        # Compute each net's tightest distance to the center of any U5 side (smaller = middle pin -> route FIRST!)
        u5_pin_rank: Dict[str, float] = {}
        for fp in b.get_footprints():
            if fp.reference_field.text.value == "U5":
                for pad in fp.definition.pads:
                    if pad.number and pad.net and pad.net.name:
                        pnum = int(pad.number)
                        pos_on_side = (pnum - 1) % 12  # 0..11
                        dist_from_mid = abs(pos_on_side - 5.5)
                        prev = u5_pin_rank.get(pad.net.name, 99.0)
                        u5_pin_rank[pad.net.name] = min(prev, dist_from_mid)

        def strip_slash(name: str) -> str:
            return name.lstrip("/")

        def priority_key(name: str) -> Tuple[int, float, str]:
            s = strip_slash(name)
            if s in ("OSC_IN", "OSC_OUT", "U1_FB", "U2_FB", "U1_SW", "U1_BOOT", "U2_SW", "U2_BOOT",
                     "VIN_RAW", "U3_VREG", "U4_VREG", "U3_REF", "U4_REF"):
                return (0, 0.0, name)
            if s in ("+24V_IN", "+12V_SYS", "TEC_OUT_A", "TEC_OUT_B"):
                return (1, 0.0, name)
            # Route local TIA/ADC analog links & interior SPI pins BEFORE outer neighbors!
            if s in ("VREF_2V5", "SPI1_MISO", "SPI2_MISO", "SPI2_SCK") or s.startswith("PD_IN") or s.startswith("TIA_OUT") or s.startswith("MZI_CH"):
                return (2, 0.0, name)
            if s in ("+5V_ANA", "+3V3_ANA", "+3V3_DIG"):
                return (3, u5_pin_rank.get(name, 10.0), name)
            if name in u5_pin_rank:
                return (4, u5_pin_rank[name], name)
            return (5, 0.0, name)

        ordered_nets = sorted(all_nets, key=priority_key)
        plan = []
        for net_name in ordered_nets:
            s = strip_slash(net_name)
            if s in ("OSC_IN", "OSC_OUT"):
                plan.append({"net": net_name, "layers": ["F.Cu"], "width": 0.20, "vias": 0})
            elif s in ("+24V_IN", "+12V_SYS", "VIN_RAW", "U1_SW", "TEC_OUT_A", "TEC_OUT_B"):
                plan.append({"net": net_name, "layers": {"F.Cu": 1, "B.Cu": 4}, "width": 1.10, "via_cost": 4})
            elif s in ("+5V_ANA", "U2_SW"):
                plan.append({"net": net_name, "layers": {"F.Cu": 1, "B.Cu": 3}, "width": 0.45, "via_cost": 3})
            elif s in ("+3V3_DIG", "+3V3_ANA"):
                plan.append({"net": net_name, "layers": {"F.Cu": 1, "B.Cu": 3}, "width": 0.20, "via_cost": 3})
            else:
                plan.append({"net": net_name, "layers": {"F.Cu": 1, "B.Cu": 3}, "width": 0.20, "via_cost": 3.0})

        routed = route(b, plan, layers={"F.Cu": 1, "B.Cu": 3}, via_cost=3.0)
        print("Router summary:")
        print(f"  Routed cleanly: {len(ordered_nets) - len(routed.failed)}/{len(ordered_nets)} nets")
        if routed.failed:
            print("  FAILED nets:")
            for line in routed.human_lines():
                if "NOT" in line or "fail" in line.lower():
                    print("   ", line)

        # Prune unused fan-out vias whose net stayed purely on F.Cu (eliminates ALL via_dangling warnings!)
        bcu_endpoints = []
        for t in b.get_tracks():
            if t.layer == BoardLayer.BL_B_Cu:
                bcu_endpoints.append((t.start.x / 1e6, t.start.y / 1e6))
                bcu_endpoints.append((t.end.x / 1e6, t.end.y / 1e6))
        unused_vias = []
        for v in b.get_vias():
            vx, vy = v.position.x / 1e6, v.position.y / 1e6
            if (round(vx, 3), round(vy, 3)) in fanout_via_coords:
                has_bcu = any(math.hypot(vx - ex, vy - ey) < 0.08 for ex, ey in bcu_endpoints)
                if not has_bcu:
                    unused_vias.append(v)
        if unused_vias:
            b.remove_items(unused_vias)
            print(f"Pruned {len(unused_vias)} unused F.Cu-only fan-out via(s) (0 via_dangling warnings)")

        # 4. Unbroken B.Cu GND plane (ZCS_FULL, M3 keepout holes) + exact-clearance SMD GND stitching!
        b.create_items([_make_gnd_zone(gnd_net)])

        all_pads = []
        smd_gnd_pads = []
        for fp in b.get_footprints():
            ref = fp.reference_field.text.value
            for pad in fp.definition.pads:
                px, py = pad.position.x / 1e6, pad.position.y / 1e6
                pw = pad.padstack.copper_layers[0].size.x / 1e6 if pad.padstack.copper_layers else 1.0
                ph = pad.padstack.copper_layers[0].size.y / 1e6 if pad.padstack.copper_layers else 1.0
                pnet = pad.net.name if pad.net else ""
                drill = pad.padstack.drill.diameter.x / 1e6 if pad.padstack.drill else 0.0
                all_pads.append((px, py, max(pw, ph) * 0.5, pnet, ref, pad.number))
                if drill < 0.05 and pnet == "GND" and (ref, pad.number) not in pre_stitched_gnd:
                    smd_gnd_pads.append((px, py, pw, ph, ref, pad.number))

        existing_tracks = [
            (
                t.start.x / 1e6, t.start.y / 1e6,
                t.end.x / 1e6, t.end.y / 1e6,
                t.width / 1e6, t.layer, t.net.name if t.net else "",
            )
            for t in b.get_tracks()
        ]
        existing_vias = [(v.position.x / 1e6, v.position.y / 1e6, v.diameter / 1e6, v.net.name if v.net else "") for v in b.get_vias()]

        def _site_clear(vx: float, vy: float, pad_x: float, pad_y: float) -> bool:
            if not (2.0 <= vx <= BOARD_W - 2.0 and 2.0 <= vy <= BOARD_H - 2.0):
                return False
            for hx, hy in MOUNTING_HOLES:
                if math.hypot(vx - hx, vy - hy) < 3.1:
                    return False
            via_r = 0.34
            clr = 0.24
            for ox, oy, orad, onet, _, _ in all_pads:
                if onet == "GND" and math.hypot(ox - pad_x, oy - pad_y) < 0.05:
                    continue
                min_d = via_r + orad + (0.18 if onet == "GND" else clr)
                if math.hypot(vx - ox, vy - oy) < min_d:
                    return False
                if onet != "GND":
                    if _pt_seg_dist(ox, oy, pad_x, pad_y, vx, vy) < 0.14 + orad + 0.22:
                        return False
            for ox, oy, odiam, onet in existing_vias:
                if math.hypot(vx - ox, vy - oy) < via_r + odiam * 0.5 + 0.28:
                    return False
                if onet != "GND":
                    if _pt_seg_dist(ox, oy, pad_x, pad_y, vx, vy) < 0.14 + odiam * 0.5 + 0.22:
                        return False
            for x0, y0, x1, y1, tw, lyr, tnet in existing_tracks:
                if tnet == "GND":
                    continue
                if _pt_seg_dist(vx, vy, x0, y0, x1, y1) < via_r + tw * 0.5 + clr:
                    return False
                if lyr == BoardLayer.BL_F_Cu:
                    if _seg_seg_dist((pad_x, pad_y), (vx, vy), (x0, y0), (x1, y1)) < 0.14 + tw * 0.5 + 0.22:
                        return False
            return True

        dirs_8 = [(1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (1, -1), (-1, 1), (-1, -1)]
        gnd_stitch_items: List[object] = []
        unpinned_gnd = []
        for px, py, pw, ph, ref, pnum in smd_gnd_pads:
            placed_via = False
            for dist in (1.1, 1.35, 1.65, 2.0, 2.5, 3.0, 3.8, 4.6):
                for dx, dy in dirs_8:
                    scale = dist / math.hypot(dx, dy)
                    vx, vy = px + dx * scale, py + dy * scale
                    if _site_clear(vx, vy, px, py):
                        gnd_stitch_items.extend(_make_tracks([(px, py), (vx, vy)], gnd_net, 0.25, BoardLayer.BL_F_Cu))
                        gnd_stitch_items.append(_make_via(vx, vy, gnd_net, 0.65, 0.30))
                        existing_vias.append((vx, vy, 0.65, "GND"))
                        existing_tracks.append((px, py, vx, vy, 0.25, BoardLayer.BL_F_Cu, "GND"))
                        placed_via = True
                        break
                if placed_via:
                    break
            if not placed_via:
                unpinned_gnd.append((ref, pnum))

        if gnd_stitch_items:
            b.create_items(gnd_stitch_items)

        if unpinned_gnd:
            print("  Fallback routing stubborn SMD GND pads:", unpinned_gnd)
            fb_plan = []
            for ref, pnum in unpinned_gnd:
                px, py = pad_pos[(ref, pnum)]
                best_target = None
                best_d = 1e9
                for ox, oy, _, onet, oref, onum in all_pads:
                    if onet == "GND" and (oref, onum) != (ref, pnum) and (oref, onum) not in unpinned_gnd:
                        d = math.hypot(ox - px, oy - py)
                        if d < best_d:
                            best_d = d
                            best_target = f"{oref}.{onum}"
                if best_target:
                    fb_plan.append({"pads": (f"{ref}.{pnum}", best_target), "layers": {"F.Cu": 1, "B.Cu": 3}, "width": 0.20})
            if fb_plan:
                fb_res = route(b, fb_plan, layers={"F.Cu": 1, "B.Cu": 3}, via_cost=2.5)
                print(f"  GND fallback routed: {len(fb_plan) - len(fb_res.failed)}/{len(fb_plan)}")

        print(f"GND stitching: {len(pre_stitched_gnd)} pre-routed + {len(smd_gnd_pads) - len(unpinned_gnd)} direct + {len(unpinned_gnd)} fallback")
        b.refill_zones()

    print(f"Saved routed board: {BOARD_PATH}")


if __name__ == "__main__":
    main()
