#!/usr/bin/env python3
"""
Builds, places, pours, and routes the 4-layer Starship TMR Flight Computer
Voter & Bus Interface PCB (160 x 100 mm, conduction-cooled 3U VPX-class).

Stackup:
  F.Cu   : Primary components, 48V power feeders, matched differential pairs, signals
  In1.Cu : Unbroken solid GND reference plane
  In2.Cu : Solid +3V3 power plane
  B.Cu   : Secondary signal routing & return vias
"""

from __future__ import annotations

import math
import uuid
from pathlib import Path
from cad import kicad_pcb
from cad.kicad import route
from kicode.board_types import BoardArc, BoardSegment, Track, Via, Zone
from kicode.geometry import Angle, PolyLine, PolyLineNode, PolygonWithHoles, Vector2
from kicode.proto.board.board_types_pb2 import BoardLayer, ZoneConnectionStyle

PROJ_DIR = Path(__file__).resolve().parent.parent
BOARD_PATH = PROJ_DIR / "starship_fcu_voter.kicad_pcb"
NETLIST_PATH = PROJ_DIR / "build" / "starship_fcu_voter.net"

W_MM = 160.0
H_MM = 100.0
R_CORNER = 3.0


def seed_4layer_board(path: Path) -> None:
    """Writes a clean minimal KiCad 4-layer board seed so In1.Cu and In2.Cu are enabled from start."""
    content = f"""(kicad_pcb
\t(version 20241229)
\t(generator "pcbnew")
\t(generator_version "9.0")
\t(general
\t\t(thickness 1.6)
\t\t(legacy_teardrops no)
\t)
\t(paper "A4")
\t(title_block
\t\t(title "Starship TMR FCU Voter & Bus Interface")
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
\t\t\t(layer "F.Cu" (type "copper") (thickness 0.035))
\t\t\t(layer "dielectric 1" (type "prepreg") (thickness 0.21) (material "FR4") (epsilon_r 4.4) (loss_tangent 0.02))
\t\t\t(layer "In1.Cu" (type "copper") (thickness 0.035))
\t\t\t(layer "dielectric 2" (type "core") (thickness 1.065) (material "FR4") (epsilon_r 4.5) (loss_tangent 0.02))
\t\t\t(layer "In2.Cu" (type "copper") (thickness 0.035))
\t\t\t(layer "dielectric 3" (type "prepreg") (thickness 0.21) (material "FR4") (epsilon_r 4.4) (loss_tangent 0.02))
\t\t\t(layer "B.Cu" (type "copper") (thickness 0.035))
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
    """Rounded rectangle closed Edge.Cuts outline (0..w, 0..h)."""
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

    # 4 corner quarter-arcs
    k = r * (1.0 - math.sqrt(2.0) / 2.0)
    arcs = [
        ((w - r, 0.0), (w - k, k), (w, r)),             # top-right
        ((w, h - r), (w - k, h - k), (w - r, h)),       # bottom-right
        ((r, h), (k, h - k), (0.0, h - r)),             # bottom-left
        ((0.0, r), (k, k), (r, 0.0)),                   # top-left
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
    """Octolinear (0/45/90 deg) clean path between two points."""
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
        if adx >= ady:
            mid = (x1 - sx * diag, y0)
        else:
            mid = (x0, y1 - sy * diag)
    else:
        if adx >= ady:
            mid = (x0 + sx * diag, y1)
        else:
            mid = (x1, y0 + sy * diag)
    return [(p0, mid), (mid, p1)]


# Deliberate aerospace floorplan placement (x_mm, y_mm, rot_deg) on 160x100 mm board
PLACEMENT: dict[str, tuple[float, float, float]] = {
    # 4x Corner M3 EMI Chassis Ground Mounting Holes
    "H1": (7.0, 7.0, 0),
    "H2": (153.0, 7.0, 0),
    "H3": (7.0, 93.0, 0),
    "H4": (153.0, 93.0, 0),

    # Left Edge Connectors (Power Entry + Staging Interlock/JTAG)
    "J1": (12.0, 28.0, 0),
    "J5": (12.0, 70.0, 0),

    # 48V Input Protection, Ideal-Diode OR-ing & 5V Buck Hot Loop
    "D1": (24.0, 18.0, 0),
    "D2": (24.0, 26.0, 0),
    "R1": (24.0, 34.0, 0),
    "U1": (36.0, 24.0, 0),
    "C1": (36.0, 35.0, 0),
    "R2": (46.0, 35.0, 0),
    "U2": (50.0, 24.0, 0),
    "L1": (65.0, 22.0, 0),
    "C3": (50.0, 13.0, 0),
    "C2": (65.0, 35.0, 0),
    "R3": (56.0, 35.0, 90),
    "R4": (56.0, 42.0, 90),

    # 3.3V & 1.2V POL LDOs (just west of FPGA)
    "U3": (34.0, 52.0, 0),
    "C4": (42.0, 50.0, 0),
    "C5": (42.0, 56.0, 0),
    "U4": (52.0, 52.0, 0),
    "C6": (60.0, 50.0, 0),
    "C7": (60.0, 56.0, 0),

    # PolarFire Voter FPGA Core + Local Decoupling + 25 MHz Clock + Watchdog
    "U5": (86.0, 48.0, 0),
    "C8": (74.0, 40.0, 0),
    "C9": (74.0, 46.0, 0),
    "C10": (74.0, 52.0, 0),
    "C11": (74.0, 58.0, 0),
    "Y1": (64.0, 42.0, 0),
    "C12": (64.0, 48.0, 0),

    # Watchdog Supervisor, Fail-Silent MOSFET & Status LEDs
    "U11": (44.0, 72.0, 0),
    "R5": (54.0, 72.0, 0),
    "Q1": (34.0, 72.0, 0),
    "R6": (34.0, 81.0, 0),
    "R7": (76.0, 82.0, 0),
    "D3": (84.0, 82.0, 0),
    "R8": (76.0, 89.0, 0),
    "D4": (84.0, 89.0, 0),

    # Top-Right: 1 Gbps LVDS CCDL Inter-Lane Mesh -> J2
    "U6": (118.0, 22.0, 0),
    "C13": (108.0, 14.0, 0),
    "R9": (133.0, 18.0, -90),
    "R10": (133.0, 26.0, -90),
    "J2": (146.0, 22.0, 0),

    # Mid-Right: Dual 1000BASE-T1 TTEthernet PHYs -> J3
    "U7": (116.0, 44.0, 0),
    "C14": (106.0, 37.0, 0),
    "C16": (131.0, 41.0, 0),
    "C17": (131.0, 47.0, 0),
    "U8": (116.0, 60.0, 0),
    "C15": (106.0, 66.0, 0),
    "C18": (131.0, 56.0, 0),
    "C19": (131.0, 62.0, 0),
    "J3": (146.0, 51.0, 0),

    # Bottom-Right: Dual Isolated CAN-FD 5 Mbps -> J4
    "U9": (114.0, 76.0, 0),
    "C20": (103.0, 76.0, 0),
    "R11": (131.0, 76.0, -90),
    "U10": (114.0, 89.0, 0),
    "C21": (103.0, 89.0, 0),
    "R12": (131.0, 89.0, -90),
    "J4": (146.0, 81.0, 0),
}


def build() -> None:
    seed_4layer_board(BOARD_PATH)

    # Pass 1: Import netlist, add Edge.Cuts outline, place all footprints cleanly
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

    # Pass 2: Read exact pad coordinates from saved board, add plane pours + plane vias + hand-routed diff pairs + directed router
    rb = kicad_pcb.read(str(BOARD_PATH))
    pad_xy: dict[tuple[str, str], tuple[float, float]] = {}
    pad_net: dict[tuple[str, str], str] = {}
    pad_is_smd: dict[tuple[str, str], bool] = {}
    for p in rb.pads:
        pad_xy[(p.part, p.number)] = (p.at[0], p.at[1])
        pad_net[(p.part, p.number)] = p.net
        pad_is_smd[(p.part, p.number)] = (p.drill is None)

    # Collect all pad centers & true bounding radii to avoid placing plane vias near unrelated pads
    all_pads = [
        (p.at[0], p.at[1], p.net, max((math.hypot(x - p.at[0], y - p.at[1]) for x, y in p.polygon), default=1.0) * 2.0)
        for p in rb.pads
    ]

    def find_safe_via_site(x: float, y: float, net_name: str) -> tuple[float, float] | None:
        # Try clean octolinear offsets around SMD pad for plane fanout via
        for r in (1.35, 1.75, 2.2, 2.7):
            for deg in (0, 90, 180, 270, 45, 135, 225, 315):
                vx = x + r * math.cos(math.radians(deg))
                vy = y + r * math.sin(math.radians(deg))
                if not (2.0 < vx < W_MM - 2.0 and 2.0 < vy < H_MM - 2.0):
                    continue
                ok = True
                for px, py, pnet, psize in all_pads:
                    min_dist = (psize / 2.0) + 0.65 if pnet != net_name else (psize / 2.0) + 0.35
                    if math.hypot(vx - px, vy - py) < min_dist:
                        ok = False
                        break
                if ok:
                    return (round(vx, 3), round(vy, 3))
        return None

    with kicad_pcb.edit(str(BOARD_PATH)) as b:
        net_map = {n.name: n for n in b.get_nets()}

        # 1. Add Solid Unbroken GND Plane on In1.Cu + B.Cu shield pour, and +3V3 Power Plane on In2.Cu
        zones = [
            make_zone(net_map["GND"], BoardLayer.BL_In1_Cu, 1.2, 1.2, W_MM - 1.2, H_MM - 1.2, clearance_mm=0.25),
            make_zone(net_map["+3V3"], BoardLayer.BL_In2_Cu, 1.2, 1.2, W_MM - 1.2, H_MM - 1.2, clearance_mm=0.25),
            make_zone(net_map["GND"], BoardLayer.BL_B_Cu, 1.2, 1.2, W_MM - 1.2, H_MM - 1.2, clearance_mm=0.30),
        ]
        b.create_items(zones)

        # 2. Fan-out vias from every SMD GND and +3V3 pad down into In1.Cu / In2.Cu planes
        plane_copper = []
        used_vias: list[tuple[float, float]] = []
        for (part, pnum), (px, py) in pad_xy.items():
            nname = pad_net[(part, pnum)]
            if nname not in ("GND", "+3V3") or not pad_is_smd[(part, pnum)]:
                continue
            # Check distance from already placed vias too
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

        # Add perimeter ground stitching vias along board edge (EMI Faraday fence)
        for gx in range(20, 145, 18):
            for gy in (4.5, H_MM - 4.5):
                if not any(math.hypot(gx - apx, gy - apy) < 3.5 for apx, apy, _, _ in all_pads):
                    plane_copper.append(make_via(net_map["GND"], (float(gx), gy), 0.7, 0.35))

        b.create_items(plane_copper)

        # 3. Hand-route every Differential Pair on F.Cu over the unbroken In1.Cu GND reference plane!
        # (Explicitly connects each diff pair pad-to-pad with 0.22 mm coupled octolinear traces)
        diff_links = [
            # LVDS CCDL pairs (U6 -> R9/R10 -> J2)
            ("/CCDL_AB_P", ("U6", "11"), ("R9", "1")),
            ("/CCDL_AB_P", ("R9", "1"), ("J2", "1")),
            ("/CCDL_AB_N", ("U6", "10"), ("R9", "2")),
            ("/CCDL_AB_N", ("R9", "2"), ("J2", "2")),
            ("/CCDL_AC_P", ("U6", "9"), ("R10", "1")),
            ("/CCDL_AC_P", ("R10", "1"), ("J2", "4")),
            ("/CCDL_AC_N", ("U6", "8"), ("R10", "2")),
            ("/CCDL_AC_N", ("R10", "2"), ("J2", "5")),
            # 1000BASE-T1 PHY A -> AC Caps -> J3
            ("/ETH_A_PHY_P", ("U7", "11"), ("C16", "1")),
            ("/ETH_A_PHY_N", ("U7", "10"), ("C17", "1")),
            ("/ETH_A_MDI_P", ("C16", "2"), ("J3", "1")),
            ("/ETH_A_MDI_N", ("C17", "2"), ("J3", "2")),
            # 1000BASE-T1 PHY B -> AC Caps -> J3
            ("/ETH_B_PHY_P", ("U8", "11"), ("C18", "1")),
            ("/ETH_B_PHY_N", ("U8", "10"), ("C19", "1")),
            ("/ETH_B_MDI_P", ("C18", "2"), ("J3", "4")),
            ("/ETH_B_MDI_N", ("C19", "2"), ("J3", "5")),
        ]
        diff_tracks = []
        for net_name, p_a, p_b in diff_links:
            if net_name not in net_map:
                # Try without leading slash
                net_name = net_name.lstrip("/")
            xy_a, xy_b = pad_xy[p_a], pad_xy[p_b]
            for s0, s1 in octo_segments(xy_a, xy_b, horiz_first=True):
                diff_tracks.append(make_track(net_map[net_name], BoardLayer.BL_F_Cu, s0, s1, 0.22))
        b.create_items(diff_tracks)

        # 4. Direct cad.kicad.route through all remaining power & single-ended signal nets!
        skip_nets = {
            "", "GND", "+3V3",
            "/CCDL_AB_P", "/CCDL_AB_N", "/CCDL_AC_P", "/CCDL_AC_N",
            "/ETH_A_PHY_P", "/ETH_A_PHY_N", "/ETH_A_MDI_P", "/ETH_A_MDI_N",
            "/ETH_B_PHY_P", "/ETH_B_PHY_N", "/ETH_B_MDI_P", "/ETH_B_MDI_N",
        }
        # Route constrained QFP-32 inner pins first (0.18 mm width for 0.8 mm QFP pitch escape), then 48V, LV, rest
        plan = []
        for qfp_net in (
            "/SEP_VOTE_OUT", "/SEP_ARM_IN", "/JTAG_TCK", "/JTAG_TMS", "/JTAG_TDI", "/JTAG_TDO",
            "/ETH_B_RX", "/ETH_B_TX", "/ETH_A_RX", "/ETH_A_TX",
            "/CCDL_AC_RX", "/CCDL_AC_TX", "/CCDL_AB_RX", "/CCDL_AB_TX",
        ):
            if qfp_net in net_map:
                plan.append({"net": qfp_net, "width": 0.18, "clearance": 0.20})
        for n in b.get_nets():
            if n.name in skip_nets:
                continue
            if "48V" in n.name:
                plan.append({"net": n.name, "width": 0.80, "clearance": 0.30})
        for n in b.get_nets():
            if n.name in ("+5V", "+1V2"):
                plan.append({"net": n.name, "width": 0.50, "clearance": 0.25})
        already = {p["net"] for p in plan}
        for n in b.get_nets():
            if n.name in skip_nets or n.name in already:
                continue
            plan.append({"net": n.name, "width": 0.18, "clearance": 0.20})

        routed = route(b, plan, layers={"F.Cu": 1, "B.Cu": 2}, via_cost=3)
        print("\n".join(routed.human_lines()))
        b.refill_zones()

    print(f"4-layer FCU Voter PCB written to {BOARD_PATH}")


if __name__ == "__main__":
    build()
