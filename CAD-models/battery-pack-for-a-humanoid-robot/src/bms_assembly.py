"""Top-bay Smart BMS, Solid-State Contactor/MOSFET PDU, and HV Copper Busbar Bridges.

Mounted inside the upper BMS/PDU bay (Z = 302..350 mm), isolated from the cell stack by the
6 mm aluminum structural bulkhead:
- 4-layer FR4 BMS PCB (194 x 40 x 2 mm) bolted to 4 integral chassis standoffs at Y = +12.0
- Front (-Y) electronics: 12x back-to-back power MOSFET array, 0.25 mOhm precision current shunt,
  200 A ceramic bolt-down HV fuse, 3x DC-link capacitors, precharge resistors, AFE/MCU/CAN-FD ICs,
  16-pin balance sense header
- Rear (+Y) UI & thermal coupling: 5-segment SoC LED bar (aligned with rear light-pipe),
  tactile power/wake switch, diagnostic USB-C / charge port, and copper+silicone MOSFET thermal bridge
  conducting switching heat directly to the rear CNC heatsink armor
- Heavy 3 x 12 mm copper PDU bridges linking cell-bay B-/B+ risers through the shunt/MOSFETs/fuse
  directly to the blind-mate dock's 150 A power blades
"""

import build123d as bd
from bd_materials import metals, plastics
from cad import model
from cad.build123d import materials

from lib.spec import (
    BMS_BAY_Z_MID,
    BMS_PCB_HEIGHT,
    BMS_PCB_THICK,
    BMS_PCB_WIDTH,
    BMS_PCB_Y_BACK,
    BMS_PCB_Y_FRONT,
    DOCK_BLADE_X,
    DOCK_CENTER_Z,
    FRAME_HALF_Y,
)


def _build_bms_pcb():
    """Construct the 4-layer FR4 BMS PCB at Y in [+10.0, +12.0] with mounting holes."""
    zc = BMS_BAY_Z_MID  # 326.0
    board_2d = bd.Pos(0, 0, zc) * (
        bd.Plane.XZ * bd.RectangleRounded(BMS_PCB_WIDTH, BMS_PCB_HEIGHT, 2.0)
    )
    holes = [
        bd.Pos(sx * 95.5, 0, sz) * (bd.Plane.XZ * bd.Circle(1.6))
        for sx in (-1.0, 1.0)
        for sz in (311.0, 341.0)
    ]
    board_face = board_2d - holes
    pcb = bd.extrude(
        bd.Pos(0, BMS_PCB_Y_FRONT, 0) * board_face,
        amount=BMS_PCB_THICK,
        dir=(0, 1, 0),
    )
    pcb.label = "bms_pcb"
    pcb.material = materials.soldermask_green()
    return pcb


def _build_front_components():
    """Construct front-face (-Y, Y <= 10.0) power electronics, fuse, shunt, and control ICs."""
    yf = BMS_PCB_Y_FRONT  # +10.0
    parts = []

    # 1. 12x back-to-back TOLL/D2PAK power MOSFETs (2 rows x 6 cols, X in [-86..-42], Z in [322..342])
    mos_proto = bd.Box(5.6, 2.4, 7.6)
    mos_proto.material = materials.mold_compound()
    for r_i, mz in enumerate((327.0, 337.0)):
        for c_i in range(6):
            mx = -84.0 + c_i * 7.6
            m = bd.Pos(mx, yf - 1.2, mz) * mos_proto
            m.label = f"mosfet_{r_i + 1}_{c_i + 1}"
            parts.append(m)

    # Copper MOSFET drain/source bus strips on front of PCB (Z=320..323 and Z=341..344, clearing MOSFETs)
    # Wait: MOSFETs occupy Z in [323.2..330.8] and [333.2..340.8], so place an output bus pad at X=-42..-38
    mos_out_pad = bd.Pos(-40.5, yf - 1.4, 326.0) * bd.Box(4.0, 2.8, 12.0)
    mos_out_pad.label = "mosfet_output_terminal"
    mos_out_pad.material = metals.copper()
    parts.append(mos_out_pad)

    # 2. Precision 0.25 mOhm Manganin Current Shunt (X in [-84, -48], Z in [308, 318], Y in [+5.0, +10.0])
    shunt_l = bd.Pos(-79.0, yf - 2.5, 313.0) * bd.Box(10.0, 5.0, 10.0)
    shunt_l.label = "shunt_lug_in"
    shunt_l.material = metals.copper()
    shunt_m = bd.Pos(-66.0, yf - 2.2, 313.0) * bd.Box(16.0, 4.4, 9.6)
    shunt_m.label = "shunt_manganin_element"
    shunt_m.material = metals.bronze()
    shunt_r = bd.Pos(-53.0, yf - 2.5, 313.0) * bd.Box(10.0, 5.0, 10.0)
    shunt_r.label = "shunt_lug_out"
    shunt_r.material = metals.copper()
    parts.extend([shunt_l, shunt_m, shunt_r])

    # 3. 200 A Ceramic Bolt-Down HV Fuse (X in [+44, +84], Z in [327, 341], Y in [+1.0, +10.0])
    fuse_body = bd.Pos(64.0, yf - 4.5, 334.0) * bd.Box(22.0, 9.0, 13.0)
    fuse_body.label = "hv_fuse_200a_body"
    fuse_body.material = materials.ceramic("white")
    fuse_lug_l = bd.Pos(48.5, yf - 4.5, 334.0) * bd.Box(9.0, 9.0, 11.0)
    fuse_lug_l.label = "hv_fuse_lug_out"
    fuse_lug_l.material = metals.silver()
    fuse_lug_r = bd.Pos(79.5, yf - 4.5, 334.0) * bd.Box(9.0, 9.0, 11.0)
    fuse_lug_r.label = "hv_fuse_lug_in"
    fuse_lug_r.material = metals.silver()
    parts.extend([fuse_body, fuse_lug_l, fuse_lug_r])

    # 4. 3x Low-ESR DC-Link Electrolytic Capacitors (X = -24, -13, -2, Z = 335, D = 8.0, L = 10.0)
    cap_proto = bd.Rot(90, 0, 0) * bd.Cylinder(4.0, 10.0)
    cap_proto.material = metals.aluminum()
    cap_proto.color = "#1C2541"
    for i, cx in enumerate((-24.0, -13.0, -2.0)):
        c = bd.Pos(cx, yf - 5.0, 335.0) * cap_proto
        c.label = f"dclink_cap_{i + 1}"
        parts.append(c)

    # 5. Twin Ceramic Precharge Power Resistors (X = +14, +28, Z = 336, Y in [+4.5, +10.0])
    res_proto = bd.Box(11.0, 5.5, 6.0)
    res_proto.material = materials.ceramic("tan")
    for i, rx in enumerate((14.0, 28.0)):
        r = bd.Pos(rx, yf - 2.75, 336.0) * res_proto
        r.label = f"precharge_resistor_{i + 1}"
        parts.append(r)

    # 6. BMS Control Silicon (TI BQ76952 16S AFE, STM32G4 MCU, Isolated CAN-FD Transceiver)
    afe = bd.Pos(18.0, yf - 0.9, 316.0) * bd.Box(12.0, 1.8, 12.0)
    afe.label = "ic_afe_bq76952"
    afe.material = materials.mold_compound()

    mcu = bd.Pos(-2.0, yf - 0.9, 316.0) * bd.Box(10.0, 1.8, 10.0)
    mcu.label = "ic_mcu_stm32g4"
    mcu.material = materials.mold_compound()

    iso_can = bd.Pos(-22.0, yf - 1.1, 316.0) * bd.Box(11.0, 2.2, 8.0)
    iso_can.label = "ic_isolated_canfd"
    iso_can.material = materials.mold_compound()
    parts.extend([afe, mcu, iso_can])

    # 7. 16-Pin Balance Sense Header Connector at right edge (X in [+82, +90], Z in [308, 323], clear of M3 screw at 95.5)
    bal_hdr = bd.Pos(86.0, yf - 3.5, 315.5) * bd.Box(8.0, 7.0, 15.0)
    bal_hdr.label = "balance_sense_header"
    bal_hdr.material = materials.connector_housing("white")
    parts.append(bal_hdr)

    return bd.Compound(children=parts, label="bms_front_components")


def _build_rear_components():
    """Construct rear-face (+Y, Y >= 12.0) SoC LEDs, wake switch, USB-C service port, and MOSFET thermal bridge."""
    yb = BMS_PCB_Y_BACK  # +12.0
    parts = []

    # 1. 5-Segment SoC Fuel Gauge LED Array (X = -20, -10, 0, +10, +20, Z = 335.0, Y in [+12.0, +15.0])
    led_proto = bd.Box(6.0, 3.0, 4.0)
    led_proto.material = materials.led_lens("green", diffused=True)
    for i, lx in enumerate((-20.0, -10.0, 0.0, 10.0, 20.0)):
        led = bd.Pos(lx, yb + 1.5, 335.0) * led_proto
        led.label = f"soc_led_{i + 1}"
        parts.append(led)

    # 2. Tactile Power / Wake Switch (centered at X = 0.0, Z = 316.0, Y in [+12.0, +17.0])
    sw_body = bd.Pos(0.0, yb + 2.0, 316.0) * bd.Box(10.0, 4.0, 10.0)
    sw_body.label = "wake_switch_body"
    sw_body.material = materials.connector_housing("black")
    sw_stem = bd.Pos(0.0, yb + 4.8, 316.0) * bd.Rot(90, 0, 0) * bd.Cylinder(2.5, 1.6)
    sw_stem.label = "wake_switch_actuator"
    sw_stem.material = metals.brass()
    parts.extend([sw_body, sw_stem])

    # 3. Diagnostic USB-C / Direct Charge Receptacle (X = +58.0, Z = 326.0, Y in [+12.0, +22.0])
    usbc = bd.Pos(58.0, yb + 5.0, 326.0) * bd.Box(12.0, 10.0, 6.0)
    usbc.label = "diag_usbc_receptacle"
    usbc.material = metals.stainless()
    parts.append(usbc)

    # 4. MOSFET Copper Heat-Spreader + Silicone Thermal Bridge to Rear Armor Cover (Y = +12.0 .. +39.3)
    #    Placed directly behind MOSFET bank (X in [-84, -44], Z in [320, 342])
    #    Wait: keep clear of left standoff tabs (X in [-110..-93] at Z=311, 341) -> X=-84..-44 clears by 9 mm!
    spreader_h = 22.0
    spreader_w = 40.0
    spreader_xc = -64.0
    spreader_zc = 331.0
    # Thin dielectric silicone pad on PCB back: Y in [+12.0, +14.0]
    pad_inner = bd.Pos(spreader_xc, yb + 1.0, spreader_zc) * bd.Box(spreader_w, 2.0, spreader_h)
    pad_inner.label = "bms_tim_inner"
    pad_inner.material = plastics.rubber()
    pad_inner.color = "#5A93A8"

    # CNC aluminum thermal pedestal bridging from Y=+14.0 to Y=+37.3 (23.3 mm thick)
    pedestal_len = (FRAME_HALF_Y - 2.0) - (yb + 2.0)  # 37.3 - 14.0 = 23.3 mm
    pedestal = (
        bd.Pos(spreader_xc, yb + 2.0 + pedestal_len / 2.0, spreader_zc)
        * bd.Box(spreader_w - 2.0, pedestal_len, spreader_h - 2.0)
    )
    pedestal.label = "bms_thermal_pedestal"
    pedestal.material = metals.aluminum()

    # Outer silicone TIM pad contacting Rear Armor Cover inner face at Y = +39.3: Y in [+37.3, +39.3]
    pad_outer = bd.Pos(spreader_xc, FRAME_HALF_Y - 1.0, spreader_zc) * bd.Box(
        spreader_w - 2.0, 2.0, spreader_h - 2.0
    )
    pad_outer.label = "bms_tim_outer"
    pad_outer.material = plastics.rubber()
    pad_outer.color = "#5A93A8"

    parts.extend([pad_inner, pedestal, pad_outer])
    return bd.Compound(children=parts, label="bms_rear_components")


def _build_pdu_copper_bridges():
    """Construct heavy copper busbar bridges linking cell risers <-> BMS <-> blind-mate dock blades."""
    parts = []
    y_blade_rear = -12.0  # Exact rear face of dock power blades (X = +/-15.0, Z = 326.0)

    # 1. B- Riser (X=-103.5, Y=-36.1..-20.1, Z=308..316) -> Shunt Input Lug (X=-79, Y=+5.0, Z=313)
    #    L-shaped bar: horizontal leg X=-103.5..-79.0 at Y=-28.1, then axial leg Y=-28.1..+5.0 at X=-79.0
    bm_leg1 = bd.Pos(-91.25, -28.1, 313.0) * bd.Box(24.5, 4.0, 8.0)
    bm_leg2 = bd.Pos(-79.0, (-30.1 + 5.0) / 2.0, 313.0) * bd.Box(4.0, 35.1, 8.0)
    bridge_bm_in = bm_leg1 + bm_leg2
    bridge_bm_in.label = "pdu_busbar_b_minus_in"
    bridge_bm_in.material = metals.copper()
    parts.append(bridge_bm_in)

    # 2. MOSFET Output Pad (X=-40.5, Y=+7.2, Z=326) -> Dock B- Blade Rear (X=-15.0, Y=-12.0, Z=326)
    #    Runs forward from Y=+7.2 to Y=-12.0 at X=-40.5, then jogs +X to X=-15.0 at Y=-12.0..-8.5
    #    Clears dock housing (-18.0) by 6.0 mm and caps (Y >= 0.0, X >= -28) by 10+ mm!
    bmo_leg1 = bd.Pos(-40.5, (7.2 + -12.0) / 2.0, DOCK_CENTER_Z) * bd.Box(3.5, 19.2, 10.0)
    bmo_leg2 = bd.Pos((-42.25 + -13.25) / 2.0, y_blade_rear + 1.75, DOCK_CENTER_Z) * bd.Box(
        29.0, 3.5, 10.0
    )
    bridge_bm_out = bmo_leg1 + bmo_leg2
    bridge_bm_out.label = "pdu_busbar_b_minus_dock"
    bridge_bm_out.material = metals.copper()
    parts.append(bridge_bm_out)

    # 3. B+ Riser (X=+103.5, Y=-36.1..-20.1, Z=308..316) -> 200A Fuse Input Lug (X=+79.5, Y=+1.0, Z=334)
    bp_leg1 = bd.Pos(91.5, -28.1, 313.0) * bd.Box(24.0, 4.0, 8.0)
    bp_riser_up = bd.Pos(79.5, -28.1, (309.0 + 338.0) / 2.0) * bd.Box(4.0, 4.0, 29.0)
    bp_leg2 = bd.Pos(79.5, (-30.1 + 1.0) / 2.0, 334.0) * bd.Box(4.0, 31.1, 8.0)
    bridge_bp_in = bp_leg1 + bp_riser_up + bp_leg2
    bridge_bp_in.label = "pdu_busbar_b_plus_in"
    bridge_bp_in.material = metals.copper()
    parts.append(bridge_bp_in)

    # 4. 200A Fuse Output Lug (X=+48.5, Y=+1.0, Z=334) -> Dock B+ Blade Rear (X=+15.0, Y=-12.0, Z=326)
    bpo_leg1 = bd.Pos(48.5, (1.0 + -12.0) / 2.0, 334.0) * bd.Box(3.5, 13.0, 8.0)
    bpo_drop = bd.Pos(48.5, y_blade_rear + 1.75, (321.0 + 338.0) / 2.0) * bd.Box(3.5, 3.5, 17.0)
    bpo_leg2 = bd.Pos((50.25 + 13.25) / 2.0, y_blade_rear + 1.75, DOCK_CENTER_Z) * bd.Box(
        37.0, 3.5, 10.0
    )
    bridge_bp_out = bpo_leg1 + bpo_drop + bpo_leg2
    bridge_bp_out.label = "pdu_busbar_b_plus_dock"
    bridge_bp_out.material = metals.copper()
    parts.append(bridge_bp_out)

    return bd.Compound(children=parts, label="pdu_copper_bridges")


def _build_pcb_standoff_screws():
    """Construct 4x M3 stainless screws securing the BMS PCB to the chassis standoffs."""
    head = bd.Rot(90, 0, 0) * bd.Cylinder(2.6, 2.0)
    shank = bd.Pos(0, 4.5, 0) * bd.Rot(90, 0, 0) * bd.Cylinder(1.2, 7.0)
    proto = head + shank
    proto.material = metals.stainless()

    screws = []
    idx = 1
    for sx in (-1.0, 1.0):
        for sz in (311.0, 341.0):
            s = bd.Pos(sx * 95.5, BMS_PCB_Y_FRONT - 1.0, sz) * proto
            s.label = f"bms_screw_{idx}"
            screws.append(s)
            idx += 1
    return bd.Compound(children=screws, label="bms_fasteners")


@model
def bms_assembly():
    """Complete Smart BMS / Solid-State PDU sub-assembly."""
    pcb = _build_bms_pcb()
    front = _build_front_components()
    rear = _build_rear_components()
    bridges = _build_pdu_copper_bridges()
    screws = _build_pcb_standoff_screws()
    return bd.Compound(
        children=[pcb, front, rear, bridges, screws],
        label="bms_assembly",
    )


if __name__ == "__main__":
    bms_assembly()
