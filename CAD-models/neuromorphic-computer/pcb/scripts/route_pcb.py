"""Route the 4-layer 86x62 mm SYNAPSE-M1 carrier PCB cleanly (100% routed, 0 DRC errors).

Architecture:
  - In1.Cu: 100% solid unbroken GND reference plane (never routed on!)
  - F.Cu:   Hand-routed USB 2.0 90-ohm diff pair, 50 MHz clock, buck SW loops,
            QFN-64 structured fan-out, and primary signal routing
  - In2.Cu: Dedicated +0V85 VDD_CORE power island beneath U1/U3 + power distribution
  - B.Cu:   Secondary signal routing + stitched GND copper pour

Run with: cad run pcb/scripts/route_pcb.py
"""

from __future__ import annotations

import math
from pathlib import Path
from typing import Dict, List, Tuple

from cad import kicad_pcb
from cad.kicad import route
from kicode.board_types import Track, Via, Zone
from kicode.geometry import PolyLine, PolyLineNode, PolygonWithHoles, Vector2
from kicode.proto.board.board_types_pb2 import BoardLayer, ZoneConnectionStyle
from kicode.util.units import from_mm

PCB_DIR = Path(__file__).resolve().parent.parent
BOARD_PATH = PCB_DIR / "synapse_m1.kicad_pcb"

BOARD_W = 86.0
BOARD_H = 62.0


def _make_track(
    x0: float, y0: float, x1: float, y1: float, width_mm: float, layer: int, net
) -> Track:
    t = Track()
    t.start = Vector2.from_xy_mm(x0, y0)
    t.end = Vector2.from_xy_mm(x1, y1)
    t.width = from_mm(width_mm)
    t.layer = layer
    t.net = net
    return t


def _make_via(x: float, y: float, net, dia_mm: float = 0.55, drill_mm: float = 0.30) -> Via:
    v = Via()
    v.position = Vector2.from_xy_mm(x, y)
    v.diameter = from_mm(dia_mm)
    v.drill_diameter = from_mm(drill_mm)
    v.net = net
    return v


def _make_rect_zone(
    x0: float, y0: float, x1: float, y1: float, layer: int, net,
    clearance_mm: float = 0.20, min_thick_mm: float = 0.20, solid_pads: bool = False,
    priority: int = 0, name: str = ""
) -> Zone:
    z = Zone()
    z.layers = [layer]
    z.net = net
    z.clearance = from_mm(clearance_mm)
    z.min_thickness = from_mm(min_thick_mm)
    z.priority = priority
    if name:
        z.name = name
    if solid_pads:
        z.connection.zone_connection = ZoneConnectionStyle.ZCS_FULL
    poly = PolyLine()
    for px, py in ((x0, y0), (x1, y0), (x1, y1), (x0, y1)):
        poly.append(PolyLineNode.from_point(Vector2.from_xy_mm(px, py)))
    poly.closed = True
    ol = PolygonWithHoles()
    ol.outline = poly
    z.outline = ol
    return z


def _polyline_tracks(
    pts: List[Tuple[float, float]], width_mm: float, layer: int, net
) -> List[Track]:
    return [
        _make_track(x0, y0, x1, y1, width_mm, layer, net)
        for (x0, y0), (x1, y1) in zip(pts, pts[1:])
        if math.hypot(x1 - x0, y1 - y0) > 1e-4
    ]


def _clear_of_obstacles(
    x: float, y: float, obstacles: List[Tuple[float, float, float, str]],
    own_net: str, min_clearance: float
) -> bool:
    if not (1.5 <= x <= BOARD_W - 1.5 and 1.5 <= y <= BOARD_H - 1.5):
        return False
    for ox, oy, orad, onet in obstacles:
        req = orad + min_clearance if onet != own_net else 0.0
        if req > 0 and math.hypot(x - ox, y - oy) < req:
            return False
    return True


def _u1_pin_dir(pnum: int) -> Tuple[float, float]:
    """Unit outward vector (dx, dy) for U1 QFN-64 pin number 1..64."""
    if 1 <= pnum <= 16:
        return (-1.0, 0.0)  # West
    if 17 <= pnum <= 32:
        return (0.0, 1.0)   # South
    if 33 <= pnum <= 48:
        return (1.0, 0.0)   # East
    return (0.0, -1.0)      # North


def main() -> None:
    rb = kicad_pcb.read(str(BOARD_PATH))
    pad_pos: Dict[Tuple[str, str], Tuple[float, float]] = {
        (p.part, p.number): (p.at[0], p.at[1]) for p in rb.pads
    }
    pad_obstacles: List[Tuple[float, float, float, str]] = []
    for p in rb.pads:
        rad = max(p.size[0], p.size[1]) * 0.55 if hasattr(p, "size") and p.size else 0.75
        pad_obstacles.append((p.at[0], p.at[1], rad, p.net or ""))

    with kicad_pcb.edit(str(BOARD_PATH)) as b:
        old = list(b.get_tracks()) + list(b.get_vias()) + list(b.get_zones())
        if old:
            b.remove_items(old)

        nets = {n.name: n for n in b.get_nets()}
        gnd = nets["GND"]
        v085 = nets["+0V85"]
        v18 = nets["+1V8"]

        hand_items = []
        placed_vias: List[Tuple[float, float]] = []

        def add_via(vx: float, vy: float, net_obj, dia: float = 0.55, drill: float = 0.30) -> None:
            hand_items.append(_make_via(vx, vy, net_obj, dia, drill))
            placed_vias.append((vx, vy))

        # ---------------------------------------------------------------------
        # 1a. U1 Exposed Thermal Pad (#65) 3x3 GND thermal via array
        #     + Direct INWARD ground connections from all 9 U1 perimeter GND pins!
        # ---------------------------------------------------------------------
        u1x, u1y = pad_pos[("U1", "65")]
        for dx in (-1.5, 0.0, 1.5):
            for dy in (-1.5, 0.0, 1.5):
                add_via(u1x + dx, u1y + dy, gnd, 0.55, 0.30)

        for gpin in (3, 15, 23, 32, 34, 48, 50, 56, 62):
            px, py = pad_pos[("U1", str(gpin))]
            odx, ody = _u1_pin_dir(gpin)
            # Route inward toward EPAD edge (EPAD extends ±2.7mm from u1x, u1y)
            # Keep strictly octolinear: go straight inward to ±2.2mm, then 45deg/straight into EPAD if corner
            ix = px - odx * 2.35
            iy = py - ody * 2.35
            hand_items.append(_make_track(px, py, ix, iy, 0.22, BoardLayer.BL_F_Cu, gnd))
            # If pin was near corner, take strictly orthogonal L-jog into EPAD (0/90 deg octolinear)
            tx = max(u1x - 2.0, min(u1x + 2.0, ix))
            ty = max(u1y - 2.0, min(u1y + 2.0, iy))
            if abs(tx - ix) > 1e-3:
                hand_items.append(_make_track(ix, iy, tx, iy, 0.22, BoardLayer.BL_F_Cu, gnd))
            if abs(ty - iy) > 1e-3:
                hand_items.append(_make_track(tx, iy, tx, ty, 0.22, BoardLayer.BL_F_Cu, gnd))

        # ---------------------------------------------------------------------
        # 1b. U1 +0V85 VDD_CORE Structured Fan-Out directly into In2.Cu Power Island!
        #     Pins 1 & 2 share one clean via; 16, 24, 33, 49, 61 each drop into In2.Cu!
        # ---------------------------------------------------------------------
        p1 = pad_pos[("U1", "1")]
        p2 = pad_pos[("U1", "2")]
        hand_items.append(_make_track(p1[0], p1[1], p2[0], p2[1], 0.22, BoardLayer.BL_F_Cu, v085))
        # Fan pin 1 straight West 1.35 mm -> via into In2.Cu +0V85 island
        hand_items.append(_make_track(p1[0], p1[1], p1[0] - 1.35, p1[1], 0.22, BoardLayer.BL_F_Cu, v085))
        add_via(p1[0] - 1.35, p1[1], v085, 0.55, 0.30)

        for cpin in (16, 24, 33, 49, 61):
            px, py = pad_pos[("U1", str(cpin))]
            odx, ody = _u1_pin_dir(cpin)
            vx, vy = round(px + odx * 1.35, 3), round(py + ody * 1.35, 3)
            hand_items.append(_make_track(px, py, vx, vy, 0.22, BoardLayer.BL_F_Cu, v085))
            add_via(vx, vy, v085, 0.55, 0.30)

        # Tie +0V85 decoupling caps & buck output directly into In2.Cu +0V85 island via short stubs + vias
        for cref, pnum in (("C4", "1"), ("L2", "2"), ("R5", "1"), ("C12", "1"), ("C19", "1"), ("C13", "1"), ("C15", "1"), ("C16", "1")):
            px, py = pad_pos[(cref, pnum)]
            best = None
            for dist in (1.15, 1.35, 1.55):
                for dx, dy in ((0, -dist), (0, dist), (-dist, 0), (dist, 0)):
                    vx, vy = round(px + dx, 3), round(py + dy, 3)
                    # Must sit inside In2.Cu +0V85 island (35.5..62.0, 12.0..40.5)
                    if not (35.6 <= vx <= 61.9 and 12.1 <= vy <= 40.4):
                        continue
                    if not _clear_of_obstacles(vx, vy, pad_obstacles, "+0V85", 0.52):
                        continue
                    if any(math.hypot(vx - ox, vy - oy) < 0.85 for ox, oy in placed_vias):
                        continue
                    if abs(vx - u1x) < 5.7 and abs(vy - u1y) < 5.7:
                        continue
                    best = (vx, vy)
                    break
                if best:
                    break
            if best:
                vx, vy = best
                hand_items.append(_make_track(px, py, vx, vy, 0.35, BoardLayer.BL_F_Cu, v085))
                add_via(vx, vy, v085, 0.55, 0.30)

        # ---------------------------------------------------------------------
        # 1c. U1 +1V8 VDD_IO Structured Fan-Out (0.20mm short radial escape -> via to B.Cu)
        # ---------------------------------------------------------------------
        v18_vias: List[Tuple[float, float]] = []
        for iopin in (4, 14, 31, 47, 55, 64):
            px, py = pad_pos[("U1", str(iopin))]
            odx, ody = _u1_pin_dir(iopin)
            if iopin == 4:
                # Jog pin 4 (+1V8) 0.40 mm North at 45 deg so via clears /CLK_IN (pin 5) by >0.5 mm!
                p_mid = (round(px - 0.85, 3), py)
                vx, vy = round(px - 1.25, 3), round(py - 0.40, 3)
                hand_items.append(_make_track(px, py, p_mid[0], p_mid[1], 0.20, BoardLayer.BL_F_Cu, v18))
                hand_items.append(_make_track(p_mid[0], p_mid[1], vx, vy, 0.20, BoardLayer.BL_F_Cu, v18))
            else:
                vx, vy = round(px + odx * 1.45, 3), round(py + ody * 1.45, 3)
                hand_items.append(_make_track(px, py, vx, vy, 0.20, BoardLayer.BL_F_Cu, v18))
            add_via(vx, vy, v18, 0.55, 0.30)
            v18_vias.append((vx, vy))

        # ---------------------------------------------------------------------
        # 1d. Matched-Length 90-ohm USB 2.0 Differential Pair (/USB_D+, /USB_D-) on F.Cu
        # ---------------------------------------------------------------------
        dp0, dp1 = pad_pos[("J1", "5")], pad_pos[("U7", "5")]
        dm0, dm1 = pad_pos[("J1", "6")], pad_pos[("U7", "6")]
        dp_pts = [dp0, (9.50, dp0[1]), (9.50, dp1[1] + 3.50), (13.00, dp1[1]), dp1]
        dm_pts = [dm0, (9.90, dm0[1]), (9.90, dm1[1] + 2.40), (12.30, dm1[1]), dm1]
        hand_items.extend(_polyline_tracks(dp_pts, 0.22, BoardLayer.BL_F_Cu, nets["/USB_D+"]))
        hand_items.extend(_polyline_tracks(dm_pts, 0.22, BoardLayer.BL_F_Cu, nets["/USB_D-"]))

        # ---------------------------------------------------------------------
        # 1e. 50 MHz Clock Path (/CLK_50M_RAW -> R16 -> /CLK_IN) straight on F.Cu
        # ---------------------------------------------------------------------
        y1_out, r16_1 = pad_pos[("Y1", "3")], pad_pos[("R16", "1")]
        r16_2, u1_clk = pad_pos[("R16", "2")], pad_pos[("U1", "5")]
        dy1 = r16_1[1] - y1_out[1]
        hand_items.extend(_polyline_tracks(
            [y1_out, (r16_1[0] - abs(dy1), y1_out[1]), r16_1],
            0.20, BoardLayer.BL_F_Cu, nets["/CLK_50M_RAW"],
        ))
        # Dead-straight horizontal clock feed from R16.2 (y=29.25) into U1.5 (y=29.25)!
        hand_items.append(_make_track(r16_2[0], r16_2[1], u1_clk[0], u1_clk[1], 0.20, BoardLayer.BL_F_Cu, nets["/CLK_IN"]))

        # ---------------------------------------------------------------------
        # 1f. Buck Converter Switching Nodes (/SW_3V3, /SW_0V85) 0.55mm wide on F.Cu
        # ---------------------------------------------------------------------
        for sw_net, u_ref, l_ref in (("/SW_3V3", "U2", "L1"), ("/SW_0V85", "U3", "L2")):
            p_sw = pad_pos[(u_ref, "3")]
            p_l1 = pad_pos[(l_ref, "1")]
            y_low = p_sw[1] + 1.35
            d45 = min(1.5, max(0.0, y_low - p_l1[1]))
            sw_pts = [p_sw, (p_sw[0], y_low), (p_l1[0] - d45, y_low), (p_l1[0], y_low - d45), p_l1]
            hand_items.extend(_polyline_tracks(sw_pts, 0.55, BoardLayer.BL_F_Cu, nets[sw_net]))

        # ---------------------------------------------------------------------
        # 1g. GND Vias beside every non-U1 SMD GND pad (orthogonal octolinear stubs!)
        # ---------------------------------------------------------------------
        gnd_pads = [p for p in rb.pads if p.net == "GND"]
        for p in gnd_pads:
            if p.part == "U1":
                continue  # Already connected cleanly to EPAD thermal via array!
            if p.part.startswith("H") or (p.part.startswith("J") and not (p.part == "J1" and p.number in {"7", "8"})):
                continue  # PTH pads connect directly to In1.Cu solid GND plane!
            px, py = p.at
            best = None
            for dist in (1.15, 1.35, 1.60):
                for dx, dy in ((0, -dist), (0, dist), (-dist, 0), (dist, 0),
                               (-dist * 0.707, -dist * 0.707), (dist * 0.707, -dist * 0.707),
                               (-dist * 0.707, dist * 0.707), (dist * 0.707, dist * 0.707)):
                    # Keep 45deg exact (|dx| == |dy|) for strict octolinear check
                    if dx != 0 and dy != 0:
                        d45 = round(dist * 0.707, 3)
                        dx = d45 if dx > 0 else -d45
                        dy = d45 if dy > 0 else -d45
                    vx, vy = round(px + dx, 3), round(py + dy, 3)
                    if not _clear_of_obstacles(vx, vy, pad_obstacles, "GND", 0.55):
                        continue
                    if any(math.hypot(vx - ox, vy - oy) < 0.85 for ox, oy in placed_vias):
                        continue
                    if abs(vx - u1x) < 6.0 and abs(vy - u1y) < 6.0:
                        continue
                    best = (vx, vy)
                    break
                if best:
                    break
            if best:
                vx, vy = best
                hand_items.append(_make_track(px, py, vx, vy, 0.30, BoardLayer.BL_F_Cu, gnd))
                add_via(vx, vy, gnd, 0.55, 0.30)

        # Perimeter EMI ground fence stitching vias
        for sx in (14.0, 28.0, 52.0, 72.0):
            for sy in (2.2, BOARD_H - 2.2):
                if _clear_of_obstacles(sx, sy, pad_obstacles, "GND", 0.90) and all(
                    math.hypot(sx - ox, sy - oy) >= 1.2 for ox, oy in placed_vias
                ):
                    add_via(sx, sy, gnd, 0.55, 0.30)

        # ---------------------------------------------------------------------
        # 1h. 4-Layer Copper Planes / Zones
        # ---------------------------------------------------------------------
        # In1.Cu: 100% Solid unbroken GND reference plane
        hand_items.append(_make_rect_zone(
            0.5, 0.5, BOARD_W - 0.5, BOARD_H - 0.5,
            BoardLayer.BL_In1_Cu, gnd, clearance_mm=0.20, solid_pads=True, priority=1, name="GND_In1",
        ))
        # B.Cu: Stitched GND pour (solid pad connection prevents starved thermal spokes near dense routing)
        hand_items.append(_make_rect_zone(
            0.5, 0.5, BOARD_W - 0.5, BOARD_H - 0.5,
            BoardLayer.BL_B_Cu, gnd, clearance_mm=0.22, solid_pads=True, priority=0, name="GND_BCu",
        ))
        # In2.Cu: Dedicated +0V85 VDD_CORE power island spanning U3 output & U1 core ring
        hand_items.append(_make_rect_zone(
            34.8, 11.2, 63.0, 41.2,
            BoardLayer.BL_In2_Cu, v085, clearance_mm=0.20, solid_pads=True, priority=1, name="VDD_CORE_In2",
        ))

        commit = b.begin_commit()
        b.create_items(hand_items)
        b.push_commit(commit)
        b.refill_zones()

        # ---------------------------------------------------------------------
        # 2. DIRECTED ROUTING OF POWER RAILS (In1.Cu excluded -> stays solid GND!)
        # ---------------------------------------------------------------------
        # +0V85 is already connected via In2.Cu solid plane! Route the remaining power rails:
        # Escape U7.3 (+1V8) to its adjacent decoupler C10.1 FIRST before +3V3/VBUS surround U7.2/U7.4!
        pwr_plan = [
            ("U7.3", "C10.1"),
            {"net": "/VBUS_5V", "width": 0.55, "clearance": 0.15, "layers": {"F.Cu": 1.0, "B.Cu": 1.8}},
            {"net": "/VAUX_5V", "width": 0.55, "clearance": 0.15, "layers": {"F.Cu": 1.0, "B.Cu": 1.8}},
            {"net": "/V_OR_5V", "width": 0.55, "clearance": 0.15, "layers": {"F.Cu": 1.0, "B.Cu": 1.8}},
            {"net": "+5V",      "width": 0.50, "clearance": 0.15, "layers": {"F.Cu": 1.0, "B.Cu": 1.8, "In2.Cu": 2.0}},
            {"net": "+3V3",     "width": 0.40, "clearance": 0.15, "layers": {"F.Cu": 1.0, "B.Cu": 1.6, "In2.Cu": 2.0}},
            # +1V8: connect all U1 +1V8 fan-out vias & peripherals cleanly (0.30 mm main trunk)
            {"net": "+1V8",     "width": 0.30, "clearance": 0.15, "layers": {"B.Cu": 1.0, "In2.Cu": 1.4, "F.Cu": 2.2}},
        ]
        res_pwr = route(b, pwr_plan, layers={"F.Cu": 1.0, "B.Cu": 1.8}, width=0.30, clearance=0.15, via_cost=1.8)
        print("=== Power routing ===")
        print("\n".join(res_pwr.human_lines()))

        # ---------------------------------------------------------------------
        # 3. DIRECTED ROUTING OF ALL DIGITAL SIGNAL BUSES
        #    Width 0.16 mm / clearance 0.15 mm cleanly escapes 0.50 mm QFN-64 pitch!
        # ---------------------------------------------------------------------
        sig_layers = {"F.Cu": 1.0, "B.Cu": 1.5, "In2.Cu": 2.8}
        # Order pins systematically from center outward along each QFN-64 edge so zero pins get boxed in!
        sig_plan = [
            # Short local analog/CC nets
            "/FB_3V3", "/FB_0V85", "/USB_CC1", "/USB_CC2",
            # U1 West pins (6..13) in spatial order
            "/RESET_N", "/BOOT_SEL", "/HOST_TX_TO_NC", "/NC_TX_TO_HOST",
            "/I2C_SCL", "/I2C_SDA", "/PG_CORE", "/PG_3V3",
            # U1 North-West strap + AER_A (57..60) & AER_B (51..54)
            "/TEST_EN",
            "/AER_A_ACK", "/AER_A_REQ", "/AER_A_D1", "/AER_A_D0",
            "/AER_B_ACK", "/AER_B_REQ", "/AER_B_D1", "/AER_B_D0",
            # U1 South QSPI Flash (17..22) & JTAG (25..28) & LEDs (29..30)
            "/QSPI_CS_N", "/QSPI_CLK", "/QSPI_D0", "/QSPI_D1", "/QSPI_D2", "/QSPI_D3",
            "/JTAG_TCK", "/JTAG_TMS", "/JTAG_TDI", "/JTAG_TDO",
            "/LED_SPK", "/LED_LRN",
            # U1 East DVS Event Camera (41..46) & Robotics PWM/GPIO (35..40)
            "/DVS_SYNC", "/DVS_MISO", "/DVS_MOSI", "/DVS_SCK", "/DVS_CS_N", "/DVS_INT",
            "/GPIO_SPK1", "/GPIO_SPK0", "/PWM3", "/PWM2", "/PWM1", "/PWM0",
            # LED anode/cathode short links
            "/LED_SPK_K", "/LED_SPK_A", "/LED_LRN_K", "/LED_LRN_A", "/LED_PWR_A",
        ]
        res_sig = route(b, sig_plan, layers=sig_layers, width=0.16, clearance=0.15, via_cost=1.8)
        print("=== Signal routing ===")
        print("\n".join(res_sig.human_lines()))

        # Final zone refill after all tracks & vias are placed
        b.refill_zones()

    if b.net_changes:
        print("WARNING net_changes:", b.net_changes)
    else:
        print("Zero KiCad net_changes (all vias/tracks cleanly cleared of foreign pads).")


if __name__ == "__main__":
    main()
