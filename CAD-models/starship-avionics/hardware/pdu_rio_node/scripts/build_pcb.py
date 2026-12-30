#!/usr/bin/env python3
"""
Builds, places, pours, and routes the 4-layer 2 oz Copper Starship 48V Smart
Power Distribution Unit & Remote I/O Concentrator PCB (140 x 100 mm).

Stackup:
  F.Cu   : High-current 48V busbars/eFuses/shunts, Cortex-R52 RIO, ADC, CAN-FD
  In1.Cu : Unbroken solid GND reference plane
  In2.Cu : Solid +3V3 / telemetry plane
  B.Cu   : Secondary signal & power routing
"""

from __future__ import annotations

import math
from pathlib import Path
from cad import kicad_pcb
from cad.kicad import route
from kicode.board_types import BoardArc, BoardSegment, Track, Via, Zone
from kicode.geometry import Angle, PolyLine, PolyLineNode, PolygonWithHoles, Vector2
from kicode.proto.board.board_types_pb2 import BoardLayer, ZoneConnectionStyle

PROJ_DIR = Path(__file__).resolve().parent.parent
BOARD_PATH = PROJ_DIR / "starship_pdu_rio.kicad_pcb"
NETLIST_PATH = PROJ_DIR / "build" / "starship_pdu_rio.net"

W_MM = 140.0
H_MM = 100.0
R_CORNER = 3.0


def seed_4layer_board(path: Path) -> None:
    content = """(kicad_pcb
\t(version 20241229)
\t(generator "pcbnew")
\t(generator_version "9.0")
\t(general
\t\t(thickness 1.6)
\t\t(legacy_teardrops no)
\t)
\t(paper "A4")
\t(title_block
\t\t(title "Starship 48V Smart PDU & Remote I/O Concentrator")
\t\t(date "2026-12-30")
\t\t(rev "1.0")
\t\t(company "SpaceX Starship Avionics")
\t)
\t(layers
\t\t(0 "F.Cu" signal)
\t\t(1 "In1.Cu" power)
\t\t(2 "In2.Cu" power)
\t\t(31 "B.Cu" signal)
\t\t(32 "B.Adhes" user "B.Adhesive")
\t\t(33 "F.Adhes" user "F.Adhesive")
\t\t(34 "B.Paste" user)
\t\t(35 "F.Paste" user)
\t\t(36 "B.SilkS" user "B.Silkscreen")
\t\t(37 "F.SilkS" user "F.Silkscreen")
\t\t(38 "B.Mask" user)
\t\t(39 "F.Mask" user)
\t\t(40 "Dwgs.User" user "User.Drawings")
\t\t(41 "Cmts.User" user "User.Comments")
\t\t(42 "Eco1.User" user "User.Eco1")
\t\t(43 "Eco2.User" user "User.Eco2")
\t\t(44 "Edge.Cuts" user)
\t\t(45 "Margin" user)
\t\t(46 "B.CrtYd" user "B.Courtyard")
\t\t(47 "F.CrtYd" user "F.Courtyard")
\t\t(48 "B.Fab" user)
\t\t(49 "F.Fab" user)
\t)
\t(setup
\t\t(stackup
\t\t\t(layer "F.SilkS" (type "Top Silk Screen"))
\t\t\t(layer "F.Paste" (type "Top Solder Paste"))
\t\t\t(layer "F.Mask" (type "Top Solder Mask") (thickness 0.01))
\t\t\t(layer "F.Cu" (type "copper") (thickness 0.07))
\t\t\t(layer "dielectric 1" (type "prepreg") (thickness 0.21) (material "FR4") (epsilon_r 4.4) (loss_tangent 0.02))
\t\t\t(layer "In1.Cu" (type "copper") (thickness 0.035))
\t\t\t(layer "dielectric 2" (type "core") (thickness 1.0) (material "FR4") (epsilon_r 4.5) (loss_tangent 0.02))
\t\t\t(layer "In2.Cu" (type "copper") (thickness 0.035))
\t\t\t(layer "dielectric 3" (type "prepreg") (thickness 0.21) (material "FR4") (epsilon_r 4.4) (loss_tangent 0.02))
\t\t\t(layer "B.Cu" (type "copper") (thickness 0.07))
\t\t\t(layer "B.Mask" (type "Bottom Solder Mask") (thickness 0.01))
\t\t\t(layer "B.Paste" (type "Bottom Solder Paste"))
\t\t\t(layer "B.SilkS" (type "Bottom Silk Screen"))
\t\t\t(copper_finish "ENIG")
\t\t\t(dielectric_constraints yes)
\t\t)
\t\t(pad_to_mask_clearance 0.05)
\t\t(allow_soldermask_bridges_in_footprints no)
\t)
\t(net 0 "")
)
"""
    path.write_text(content)


def make_outline_items(w: float, h: float, r: float) -> list:
    segs = [
        ((r, 0.0), (w - r, 0.0)),
        ((w, r), (w, h - r)),
        ((w - r, h), (r, h)),
        ((0.0, h - r), (0.0, r)),
    ]
    items = []
    for (x0, y0), (x1, y1) in segs:
        s = BoardSegment()
        s.layer = BoardLayer.BL_Edge_Cuts
        s.start = Vector2.from_xy_mm(x0, y0)
        s.end = Vector2.from_xy_mm(x1, y1)
        items.append(s)
    k = r * (1.0 - math.sqrt(2.0) / 2.0)
    arcs = [
        ((w - r, 0.0), (w - k, k), (w, r)),
        ((w, h - r), (w - k, h - k), (w - r, h)),
        ((r, h), (k, h - k), (0.0, h - r)),
        ((0.0, r), (k, k), (r, 0.0)),
    ]
    for p0, pm, p1 in arcs:
        a = BoardArc()
        a.layer = BoardLayer.BL_Edge_Cuts
        a.start = Vector2.from_xy_mm(*p0)
        a.mid = Vector2.from_xy_mm(*pm)
        a.end = Vector2.from_xy_mm(*p1)
        items.append(a)
    return items


def make_zone(net_obj, layer_enum, x0: float, y0: float, x1: float, y1: float, clearance_mm: float = 0.25) -> Zone:
    z = Zone()
    z.net = net_obj
    z.layers = [layer_enum]
    z.clearance = int(clearance_mm * 1e6)
    z.min_thickness = int(0.2 * 1e6)
    z.connection.zone_connection = ZoneConnectionStyle.ZCS_FULL
    line = PolyLine()
    line.closed = True
    for px, py in [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]:
        line.append(PolyLineNode.from_point(Vector2.from_xy_mm(px, py)))
    poly = PolygonWithHoles()
    poly.outline = line
    z.outline = poly
    return z


def make_track(net_obj, layer_enum, p1: tuple[float, float], p2: tuple[float, float], width_mm: float) -> Track:
    t = Track()
    t.net = net_obj
    t.layer = layer_enum
    t.start = Vector2.from_xy_mm(*p1)
    t.end = Vector2.from_xy_mm(*p2)
    t.width = int(round(width_mm * 1e6))
    return t


def make_via(net_obj, pos: tuple[float, float], diam_mm: float = 0.6, drill_mm: float = 0.3) -> Via:
    v = Via()
    v.net = net_obj
    v.position = Vector2.from_xy_mm(*pos)
    v.diameter = int(round(diam_mm * 1e6))
    v.drill_diameter = int(round(drill_mm * 1e6))
    return v


def octo_segments(p0: tuple[float, float], p1: tuple[float, float], horiz_first: bool = True) -> list[tuple[tuple[float, float], tuple[float, float]]]:
    x0, y0 = p0
    x1, y1 = p1
    dx, dy = x1 - x0, y1 - y0
    adx, ady = abs(dx), abs(dy)
    if adx < 0.01 or ady < 0.01 or abs(adx - ady) < 0.01:
        return [(p0, p1)]
    diag = min(adx, ady)
    sx = 1.0 if dx > 0 else -1.0
    sy = 1.0 if dy > 0 else -1.0
    if horiz_first:
        mid = (x1 - sx * diag, y0) if adx >= ady else (x0, y1 - sy * diag)
    else:
        mid = (x0 + sx * diag, y1) if adx >= ady else (x1, y0 + sy * diag)
    return [(p0, mid), (mid, p1)]


PLACEMENT: dict[str, tuple[float, float, float]] = {
    # 4x M3 Chassis Mounting Holes
    "H1": (7.0, 7.0, 0),
    "H2": (133.0, 7.0, 0),
    "H3": (7.0, 93.0, 0),
    "H4": (133.0, 93.0, 0),

    # Left Edge: 48V Dual Battery Input (J1) & 4-Ch Switched eFuse Output (J3)
    "J1": (12.0, 26.0, 0),
    "J3": (12.0, 68.0, 0),

    # Input TVS, Ideal-Diode OR-ing
    "D1": (24.0, 17.0, 0),
    "D2": (24.0, 25.0, 0),
    "R5": (24.0, 33.0, 0),
    "U1": (36.0, 23.0, 0),
    "C1": (48.0, 29.0, 0),

    # 4-Ch 48V Smart eFuses (U2..U5) + 2512 Shunts (R1..R4) aligned cleanly toward J3
    "U2": (44.0, 46.0, 0),
    "R1": (29.0, 46.0, 0),
    "U3": (44.0, 58.0, 0),
    "R2": (29.0, 58.0, 0),
    "U4": (44.0, 70.0, 0),
    "R3": (29.0, 70.0, 0),
    "U5": (44.0, 82.0, 0),
    "R4": (29.0, 82.0, 0),

    # Local Telemetry POL (48V -> 5V -> 3.3V) along Top Zone
    "R6": (52.0, 14.0, 0),
    "U6": (62.0, 20.0, 0),
    "C3": (62.0, 11.0, 0),
    "L1": (77.0, 18.0, 0),
    "C2": (77.0, 30.0, 0),
    "R7": (66.0, 30.0, 90),
    "R8": (66.0, 36.0, 90),
    "U7": (91.0, 20.0, 0),
    "C4": (91.0, 12.0, 0),
    "C5": (99.0, 20.0, 0),

    # Center-Right: Cortex-R52 Lockstep RIO MCU + Clock + Reset + LEDs
    "U8": (76.0, 58.0, 0),
    "C6": (64.0, 52.0, 0),
    "C7": (64.0, 58.0, 0),
    "Y1": (64.0, 68.0, 0),
    "C8": (57.0, 68.0, 0),
    "U12": (64.0, 80.0, 0),
    "R13": (56.0, 80.0, 0),
    "R9": (76.0, 84.0, 0),
    "D3": (84.0, 84.0, 0),
    "R10": (76.0, 90.0, 0),
    "D4": (84.0, 90.0, 0),

    # Top-Right: 24-Bit Cryo PT/RTD ADC -> J5
    "U9": (111.0, 28.0, 0),
    "C9": (102.0, 36.0, 0),
    "J5": (128.0, 28.0, 0),

    # Bottom-Right: Dual Isolated CAN-FD -> J4
    "U10": (105.0, 64.0, 0),
    "C10": (95.0, 64.0, 0),
    "R11": (118.0, 64.0, -90),
    "U11": (105.0, 80.0, 0),
    "C11": (95.0, 80.0, 0),
    "R12": (118.0, 80.0, -90),
    "J4": (128.0, 72.0, 0),
}


def build() -> None:
    seed_4layer_board(BOARD_PATH)

    with kicad_pcb.edit(str(BOARD_PATH)) as b:
        res = b.import_netlist(str(NETLIST_PATH))
        print("Netlist import:", res.report.strip().splitlines()[:5])
        b.create_items(make_outline_items(W_MM, H_MM, R_CORNER))

        fps = b.get_footprints()
        updated = []
        for fp in fps:
            ref = fp.reference_field.text.value
            if ref in PLACEMENT:
                x, y, rot = PLACEMENT[ref]
                fp.position = Vector2.from_xy_mm(x, y)
                fp.orientation = Angle.from_degrees(rot)
                updated.append(fp)
            else:
                print(f"WARNING: Unplaced footprint {ref}")
        b.update_items(updated)

    rb = kicad_pcb.read(str(BOARD_PATH))
    pad_xy = {(p.part, p.number): (p.at[0], p.at[1]) for p in rb.pads}
    pad_net = {(p.part, p.number): p.net for p in rb.pads}
    pad_is_smd = {(p.part, p.number): (p.drill is None) for p in rb.pads}
    all_pads = [
        (p.at[0], p.at[1], p.net, max((math.hypot(x - p.at[0], y - p.at[1]) for x, y in p.polygon), default=1.0) * 2.0)
        for p in rb.pads
    ]

    with kicad_pcb.edit(str(BOARD_PATH)) as b:
        net_map = {n.name: n for n in b.get_nets()}

        # Solid GND (In1.Cu + B.Cu shield) and +3V3 (In2.Cu) internal planes
        b.create_items([
            make_zone(net_map["GND"], BoardLayer.BL_In1_Cu, 1.2, 1.2, W_MM - 1.2, H_MM - 1.2, clearance_mm=0.25),
            make_zone(net_map["+3V3"], BoardLayer.BL_In2_Cu, 1.2, 1.2, W_MM - 1.2, H_MM - 1.2, clearance_mm=0.25),
            make_zone(net_map["GND"], BoardLayer.BL_B_Cu, 1.2, 1.2, W_MM - 1.2, H_MM - 1.2, clearance_mm=0.30),
        ])

        # Plane fan-out vias for SMD GND and +3V3 pads
        plane_copper = []
        used_vias: list[tuple[float, float]] = []
        for (part, pnum), (px, py) in pad_xy.items():
            nname = pad_net[(part, pnum)]
            if nname not in ("GND", "+3V3") or not pad_is_smd[(part, pnum)]:
                continue
            site = None
            for r in (1.35, 1.75, 2.25, 2.75):
                for deg in (0, 90, 180, 270, 45, 135, 225, 315):
                    vx = round(px + r * math.cos(math.radians(deg)), 3)
                    vy = round(py + r * math.sin(math.radians(deg)), 3)
                    if not (2.5 < vx < W_MM - 2.5 and 2.5 < vy < H_MM - 2.5):
                        continue
                    if any(math.hypot(vx - ux, vy - uy) < 1.05 for ux, uy in used_vias):
                        continue
                    ok = True
                    for apx, apy, apnet, apsize in all_pads:
                        min_d = (apsize / 2.0) + 0.72 if apnet != nname else (apsize / 2.0) + 0.30
                        if math.hypot(vx - apx, vy - apy) < min_d:
                            ok = False
                            break
                    if ok:
                        site = (vx, vy)
                        break
                if site:
                    break
            if site:
                used_vias.append(site)
                plane_copper.append(make_via(net_map[nname], site, diam_mm=0.6, drill_mm=0.3))
                for s0, s1 in octo_segments((px, py), site):
                    plane_copper.append(make_track(net_map[nname], BoardLayer.BL_F_Cu, s0, s1, 0.30))

        # Perimeter EMI stitching vias
        for gx in range(20, 125, 18):
            for gy in (4.5, H_MM - 4.5):
                if not any(math.hypot(gx - apx, gy - apy) < 3.5 for apx, apy, _, _ in all_pads):
                    plane_copper.append(make_via(net_map["GND"], (float(gx), gy), 0.7, 0.35))
        b.create_items(plane_copper)

        # Hand-route precision differential Cryo PT/RTD analog sensor pairs (U9 <-> J5) with nested non-crossing L-lanes
        diff_links = [
            ("/CRYO_PT_P", ("U9", "2"), ("J5", "1"), -2.7, -6.35),   # Outer left + exact Y of J5.1 (21.65 mm)
            ("/CRYO_PT_N", ("U9", "3"), ("J5", "2"), -1.4, -3.81),   # Inner left + exact Y of J5.2 (24.19 mm)
            ("/CRYO_RTD_P", ("U9", "4"), ("J5", "4"), -4.0, 4.2),
            ("/CRYO_RTD_N", ("U9", "10"), ("J5", "5"), 0.0, 0.0),
        ]
        diff_tracks = []
        for net_name, p_a, p_b, x_off, y_detour in diff_links:
            if net_name not in net_map:
                net_name = net_name.lstrip("/")
            xy_a, xy_b = pad_xy[p_a], pad_xy[p_b]
            if x_off != 0.0:
                vx, vy = round(xy_a[0] + x_off, 3), round(xy_a[1], 3)
                diff_tracks.append(make_track(net_map[net_name], BoardLayer.BL_F_Cu, xy_a, (vx, vy), 0.20))
                diff_tracks.append(make_via(net_map[net_name], (vx, vy), 0.6, 0.3))
                # Step clear of U9 GND/VDD vias on B.Cu along a clean horizontal bus lane, then into THT J5 pad
                y_lane = round(28.0 + y_detour, 3)
                mid1 = (vx, y_lane)
                mid2 = (round(xy_b[0] - 2.5, 3), y_lane)
                for s0, s1 in octo_segments((vx, vy), mid1) + octo_segments(mid1, mid2) + octo_segments(mid2, xy_b):
                    if math.dist(s0, s1) > 0.02:
                        diff_tracks.append(make_track(net_map[net_name], BoardLayer.BL_B_Cu, s0, s1, 0.20))
            else:
                for s0, s1 in octo_segments(xy_a, xy_b, horiz_first=True):
                    diff_tracks.append(make_track(net_map[net_name], BoardLayer.BL_F_Cu, s0, s1, 0.20))
        b.create_items(diff_tracks)

        # Direct cad.kicad.route: constrained QFP/SOIC pins FIRST (0.18 mm for 0.8 mm QFP escape), then 48V, shunts, +5V, rest!
        skip_nets = {"", "GND", "+3V3", "/CRYO_PT_P", "/CRYO_PT_N", "/CRYO_RTD_P", "/CRYO_RTD_N"}
        first_nets = ["/EF1_EN", "/EF2_EN", "/EF3_EN", "/EF4_EN", "/RST_N", "/EF3_FLT", "/EF4_FLT", "/PG_IN"]
        plan = []
        for fn in first_nets:
            if fn in net_map:
                plan.append({"net": fn, "width": 0.18, "clearance": 0.20})
        # 1. High-current 48V & eFuse switched outputs (0.9 mm on 2 oz copper)
        for n in b.get_nets():
            if n.name in skip_nets or n.name in first_nets:
                continue
            if "48V" in n.name or "_OUT" in n.name:
                plan.append({"net": n.name, "width": 0.90, "clearance": 0.30})
            elif "SHUNT_P" in n.name:
                plan.append({"net": n.name, "width": 0.55, "clearance": 0.20})
        # 2. +5V rail
        if "+5V" in net_map:
            plan.append({"net": "+5V", "width": 0.50, "clearance": 0.25})
        # 3. Signals, SPI, CAN-FD, eFuse monitors (0.18 mm for clean QFP-32 fan-out)
        already = {p["net"] for p in plan}
        for n in b.get_nets():
            if n.name in skip_nets or n.name in already:
                continue
            plan.append({"net": n.name, "width": 0.18, "clearance": 0.20})

        routed = route(b, plan, layers={"F.Cu": 1, "B.Cu": 2}, via_cost=3)
        print("\n".join(routed.human_lines()))
        b.refill_zones()

    print(f"4-layer Smart PDU/RIO PCB written to {BOARD_PATH}")


if __name__ == "__main__":
    build()
