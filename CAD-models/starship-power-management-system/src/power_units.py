"""Core Starship Power Electronics & Avionics Hardware Units:
- smart_pdu: 800V/48V Solid-State Power Distribution Unit (SSPDU) with solid-state fault isolation
- dcdc_converter: 800V -> 48V Isolated Bi-Directional DC-DC Converter with machined heat sink
- tmr_avionics_rack: Triple-Modular-Redundant (TMR) Flight Computer, Starlink Router & FTS Rack
- payload_mppt_unit: Orbital Solar Array MPPT Charge Controller & Payload Power Interface Unit (PPIU)

Local coordinate convention (all units):
- Bottom mounting surface rests flush on Z = 0.
- Front connector & service face points toward -Y.
"""

import build123d as bd
from bd_materials import metals, plastics
from cad import model

import spec


def _rbox(lx: float, ly: float, lz: float, r: float = 16.0) -> bd.Solid:
    return bd.extrude(bd.RectangleRounded(lx, ly, r), lz)


# ===========================================================================
# 1. Smart Solid-State Power Distribution Unit (SSPDU)
# ===========================================================================
@model
def smart_pdu():
    """800V/48V Solid-State Power Distribution Unit (SSPDU) with pyro-fuse & SSPC channels."""
    lx, ly = 1040.0, 620.0
    base_h = 36.0
    body_h = 364.0
    front_y = -ly / 2.0

    # Base mounting flange plate (Z = 0..36)
    base = _rbox(lx + 70.0, ly + 40.0, base_h, 18.0)
    holes = [
        bd.Pos(sx * (lx / 2.0 + 18.0), sy * (ly / 2.0 - 80.0), 0.0)
        * bd.Cylinder(13.0, base_h + 2.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
        for sx in (-1, 1)
        for sy in (-1, 1)
    ]
    base = base - holes
    base.label = "pdu_mounting_base"
    base.material = metals.aluminum()
    base.color = spec.COLOR_HEATSINK_ALU

    # Main CNC-machined PDU enclosure with top cooling fins (Z = 36..440)
    chassis = bd.Pos(0.0, 0.0, base_h) * _rbox(lx, ly, body_h, 22.0)
    for i in range(-8, 9):
        fin = bd.Pos(i * 56.0, 0.0, base_h + body_h) * bd.Box(
            20.0, ly - 80.0, 42.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
        )
        chassis = chassis + fin
    chassis.label = "pdu_chassis"
    chassis.material = metals.aluminum()
    chassis.color = spec.COLOR_LV_HOUSING

    # Left-Front: 800V HV Contactor & Busbar Manifold (Orange, Y = -310..-415)
    hv_box = bd.Pos(-260.0, front_y - 34.0, base_h + 55.0) * bd.Box(
        400.0, 68.0, 250.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    for ox in (-360.0, -260.0, -160.0):
        port = (
            bd.Pos(ox, front_y - 68.0, base_h + 180.0)
            * bd.Rot(90, 0, 0)
            * bd.Cylinder(34.0, 42.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
        )
        hv_box = hv_box + port
    hv_box.label = "hv_contactor_manifold"
    hv_box.material = plastics.peek()
    hv_box.color = spec.COLOR_HV_ORANGE

    # Copper busbar studs inside HV ports
    hv_studs = []
    for idx, ox in enumerate((-360.0, -260.0, -160.0)):
        stud = (
            bd.Pos(ox, front_y - 110.0, base_h + 180.0)
            * bd.Rot(90, 0, 0)
            * bd.Cylinder(15.0, 26.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
        )
        stud.label = f"hv_bus_stud_{idx + 1}"
        stud.material = metals.copper()
        stud.color = spec.COLOR_MOTOR_COPPER
        hv_studs.append(stud)

    # Right-Front: 6-Channel 48V SSPC Solid-State Switch Bank (Electric Blue)
    lv_panel = bd.Pos(230.0, front_y - 22.0, base_h + 55.0) * bd.Box(
        430.0, 44.0, 250.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    for row_z in (base_h + 125.0, base_h + 230.0):
        for col_x in (110.0, 230.0, 350.0):
            ch = (
                bd.Pos(col_x, front_y - 44.0, row_z)
                * bd.Rot(90, 0, 0)
                * bd.Cylinder(26.0, 34.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
            )
            lv_panel = lv_panel + ch
    lv_panel.label = "sspc_48v_bank"
    lv_panel.material = metals.aluminum()
    lv_panel.color = spec.COLOR_LV_BLUE

    # Center-Top: Telemetry / Fault-Isolation Controller Port (Data Yellow)
    diag_port = bd.Pos(0.0, front_y - 22.0, base_h + 320.0) * bd.Box(
        240.0, 44.0, 36.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    diag_port.label = "fault_telemetry_port"
    diag_port.material = plastics.abs_()
    diag_port.color = spec.COLOR_DATA_YELLOW

    # Green solid-state breaker status strip
    status = bd.Pos(230.0, front_y - 16.0, base_h + 324.0) * bd.Box(
        180.0, 32.0, 24.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    status.label = "pdu_status_bar"
    status.material = plastics.abs_()
    status.color = spec.COLOR_STATUS_GREEN

    return bd.Compound(
        children=[base, chassis, hv_box, *hv_studs, lv_panel, diag_port, status],
        label="smart_pdu",
    )


# ===========================================================================
# 2. Isolated 800V -> 48V Bi-Directional DC-DC Converter
# ===========================================================================
@model
def dcdc_converter():
    """High-efficiency 800V -> 48V isolated DC-DC converter with cold plate and cooling fins."""
    lx, ly = 900.0, 580.0
    base_h = 34.0
    body_h = 266.0
    front_y = -ly / 2.0

    # Cold plate base (Z = 0..34)
    cold_plate = _rbox(lx + 60.0, ly + 36.0, base_h, 16.0)
    cold_plate.label = "dcdc_cold_plate"
    cold_plate.material = metals.aluminum()
    cold_plate.color = spec.COLOR_HEATSINK_ALU

    # Coolant loop stubs on right side (+X face)
    coolant = bd.Pos(lx / 2.0 + 30.0 + 18.0, 0.0, 6.0) * bd.Box(
        36.0, 180.0, 24.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    for sy in (-55.0, 55.0):
        stub = (
            bd.Pos(lx / 2.0 + 66.0, sy, 18.0)
            * bd.Rot(0, 90, 0)
            * bd.Cylinder(11.0, 32.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
        )
        coolant = coolant + stub
    coolant.label = "dcdc_coolant_header"
    coolant.material = metals.aluminum()
    coolant.color = spec.COLOR_THERMAL_TEAL

    # Main converter body (Z = 34..300)
    body = bd.Pos(0.0, 0.0, base_h) * _rbox(lx, ly, body_h, 20.0)
    body.label = "dcdc_enclosure"
    body.material = metals.aluminum()
    body.color = spec.COLOR_HV_HOUSING

    # Dense machined aluminum heatsink fins on top (Z = 300..352)
    fin_plate = bd.Pos(0.0, 0.0, base_h + body_h) * bd.Box(
        lx - 40.0, ly - 40.0, 12.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    for i in range(-9, 10):
        fin = bd.Pos(i * 44.0, 0.0, base_h + body_h + 12.0) * bd.Box(
            16.0, ly - 60.0, 44.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
        )
        fin_plate = fin_plate + fin
    fin_plate.label = "dcdc_heatsink"
    fin_plate.material = metals.aluminum()
    fin_plate.color = spec.COLOR_HEATSINK_ALU

    # Left-Front 800V HV Input Shroud (Orange)
    hv_in = bd.Pos(-220.0, front_y - 30.0, base_h + 50.0) * bd.Box(
        300.0, 60.0, 165.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    for ox in (-290.0, -150.0):
        hv_in = hv_in + (
            bd.Pos(ox, front_y - 60.0, base_h + 132.0)
            * bd.Rot(90, 0, 0)
            * bd.Cylinder(32.0, 38.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
        )
    hv_in.label = "hv_800v_input"
    hv_in.material = plastics.peek()
    hv_in.color = spec.COLOR_HV_ORANGE

    # Right-Front 48V Output Bus Shroud (Electric Blue)
    lv_out = bd.Pos(220.0, front_y - 30.0, base_h + 50.0) * bd.Box(
        300.0, 60.0, 165.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    for ox in (150.0, 290.0):
        lv_out = lv_out + (
            bd.Pos(ox, front_y - 60.0, base_h + 132.0)
            * bd.Rot(90, 0, 0)
            * bd.Cylinder(32.0, 38.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
        )
    lv_out.label = "lv_48v_output"
    lv_out.material = metals.aluminum()
    lv_out.color = spec.COLOR_LV_BLUE

    # Galvanic isolation divider rib at X = 0
    divider = bd.Pos(0.0, front_y - 25.0, base_h + 30.0) * bd.Box(
        28.0, 50.0, 206.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    divider.label = "isolation_barrier"
    divider.material = plastics.ptfe()
    divider.color = "#E0E6EC"

    return bd.Compound(
        children=[cold_plate, coolant, body, fin_plate, hv_in, lv_out, divider],
        label="dcdc_converter",
    )


# ===========================================================================
# 3. Triple-Modular-Redundant (TMR) Flight Computer, Starlink & FTS Rack
# ===========================================================================
@model
def tmr_avionics_rack():
    """Triple-Modular-Redundant Flight Computer Rack, Starlink Router & Independent FTS Power."""
    rx, ry, rz = 1080.0, 660.0, 920.0
    wall_t = 34.0
    base_h = 40.0
    top_h = 36.0

    # Structural aerospace ATR rack frame (bottom, top, left/right side walls, rear backplane wall)
    bottom = _rbox(rx + 60.0, ry + 40.0, base_h, 16.0)
    top = bd.Pos(0.0, 0.0, rz - top_h) * _rbox(rx, ry, top_h, 16.0)
    left_w = bd.Pos(-(rx / 2.0 - wall_t / 2.0), 0.0, base_h) * bd.Box(
        wall_t, ry, rz - base_h - top_h, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    right_w = bd.Pos(rx / 2.0 - wall_t / 2.0, 0.0, base_h) * bd.Box(
        wall_t, ry, rz - base_h - top_h, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    rear_w = bd.Pos(0.0, ry / 2.0 - wall_t / 2.0, base_h) * bd.Box(
        rx - 2 * wall_t, wall_t, rz - base_h - top_h, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    rack_frame = bottom + top + left_w + right_w + rear_w
    rack_frame.label = "avionics_rack_frame"
    rack_frame.material = metals.aluminum()
    rack_frame.color = spec.COLOR_HEATSINK_ALU

    inner_x = rx - 2 * wall_t - 24.0   # 988 mm clear width
    inner_y = ry - wall_t - 26.0       # 600 mm clear depth
    bay_y_center = -wall_t / 2.0       # recessed 13 mm behind front face, clears rear wall by 13 mm

    children = [rack_frame]

    # Lower Bay: Independent FTS (Flight Termination System) Isolated Battery & Safe-Arm (Z = 52..212)
    fts_z = base_h + 12.0
    fts_h = 160.0
    fts_box = bd.Pos(0.0, bay_y_center, fts_z) * bd.Box(
        inner_x, inner_y, fts_h, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    fts_box.label = "fts_isolated_power_unit"
    fts_box.material = metals.aluminum()
    fts_box.color = "#C0392B"  # Distinct Flight Termination System safety crimson
    children.append(fts_box)

    # Middle 3 Bays: TMR Flight Computers FC-A, FC-B, FC-C (Z = 228..696, each 140 mm tall, 16 mm cooling gap)
    for idx, tag in enumerate(("fc_a", "fc_b", "fc_c")):
        fz = 228.0 + idx * 158.0
        blade = bd.Pos(0.0, bay_y_center, fz) * bd.Box(
            inner_x, inner_y, 140.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
        )
        blade.label = f"flight_computer_{tag}"
        blade.material = metals.aluminum()
        blade.color = spec.COLOR_AVIONICS_BODY
        children.append(blade)

        # Front MIL-DTL data & Ethernet bulkhead connectors (Data Yellow)
        face_y = bay_y_center - inner_y / 2.0
        conn_bar = bd.Pos(-180.0, face_y - 16.0, fz + 32.0) * bd.Box(
            420.0, 32.0, 76.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
        )
        for ox in (-310.0, -180.0, -50.0):
            conn_bar = conn_bar + (
                bd.Pos(ox, face_y - 32.0, fz + 70.0)
                * bd.Rot(90, 0, 0)
                * bd.Cylinder(22.0, 24.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
            )
        conn_bar.label = f"data_connectors_{tag}"
        conn_bar.material = metals.aluminum()
        conn_bar.color = spec.COLOR_DATA_YELLOW
        children.append(conn_bar)

        # Right-side 48V dual-redundant power feed plug (Electric Blue)
        pwr_plug = bd.Pos(290.0, face_y - 20.0, fz + 38.0) * bd.Box(
            210.0, 40.0, 64.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
        )
        pwr_plug.label = f"lv_power_input_{tag}"
        pwr_plug.material = metals.aluminum()
        pwr_plug.color = spec.COLOR_LV_BLUE
        children.append(pwr_plug)

    # Upper Bay: Starlink High-Bandwidth Telemetry & Video Modem (Z = 702..868)
    sl_z = 702.0
    sl_box = bd.Pos(0.0, bay_y_center, sl_z) * bd.Box(
        inner_x, inner_y, 164.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    sl_box.label = "starlink_telemetry_router"
    sl_box.material = metals.aluminum()
    sl_box.color = spec.COLOR_AVIONICS_FACE
    children.append(sl_box)

    # Starlink RF & Optical Front Header
    sl_face_y = bay_y_center - inner_y / 2.0
    sl_rf = bd.Pos(0.0, sl_face_y - 22.0, sl_z + 44.0) * bd.Box(
        520.0, 44.0, 76.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    sl_rf.label = "starlink_rf_interface"
    sl_rf.material = plastics.abs_()
    sl_rf.color = spec.COLOR_DATA_YELLOW
    children.append(sl_rf)

    # Side 48V vertical busbar distribution spine on right exterior (+X)
    bus_rail = bd.Pos(rx / 2.0 + 26.0, 0.0, base_h + 30.0) * bd.Box(
        52.0, 140.0, rz - base_h - top_h - 60.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    bus_rail.label = "rack_48v_bus_spine"
    bus_rail.material = metals.aluminum()
    bus_rail.color = spec.COLOR_LV_BLUE
    children.append(bus_rail)

    return bd.Compound(children=children, label="tmr_avionics_rack")


# ===========================================================================
# 4. Payload Power Interface & Orbital Solar MPPT Controller (Upper Stage Ship)
# ===========================================================================
@model
def payload_mppt_unit():
    """Ship Payload Power Interface Unit (PPIU) + Orbital Solar Array MPPT Charge Controller."""
    lx, ly = 1020.0, 620.0
    base_h = 34.0
    body_h = 340.0
    front_y = -ly / 2.0

    base = _rbox(lx + 60.0, ly + 40.0, base_h, 16.0)
    base.label = "mppt_base"
    base.material = metals.aluminum()
    base.color = spec.COLOR_HEATSINK_ALU

    body = bd.Pos(0.0, 0.0, base_h) * _rbox(lx, ly, body_h, 22.0)
    body.label = "mppt_enclosure"
    body.material = metals.aluminum()
    body.color = spec.COLOR_LV_HOUSING

    # Left-Front: Solar Array MPPT High-Voltage DC Input Channels (Solar Blue + Orange HV bezel)
    solar_bezel = bd.Pos(-260.0, front_y - 28.0, base_h + 60.0) * bd.Box(
        380.0, 56.0, 220.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    for ox in (-350.0, -170.0):
        solar_bezel = solar_bezel + (
            bd.Pos(ox, front_y - 56.0, base_h + 170.0)
            * bd.Rot(90, 0, 0)
            * bd.Cylinder(36.0, 38.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
        )
    solar_bezel.label = "solar_mppt_input_stage"
    solar_bezel.material = plastics.peek()
    solar_bezel.color = spec.COLOR_HV_ORANGE

    # Right-Front: Regulated Payload Utility Taps (120V / 48V / 28V)
    payload_taps = bd.Pos(240.0, front_y - 28.0, base_h + 60.0) * bd.Box(
        400.0, 56.0, 220.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    for ox in (120.0, 240.0, 360.0):
        payload_taps = payload_taps + (
            bd.Pos(ox, front_y - 56.0, base_h + 170.0)
            * bd.Rot(90, 0, 0)
            * bd.Cylinder(30.0, 38.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
        )
    payload_taps.label = "payload_utility_taps"
    payload_taps.material = metals.aluminum()
    payload_taps.color = spec.COLOR_LV_BLUE

    # Top thermal cold-plate cap
    top_cap = bd.Pos(0.0, 0.0, base_h + body_h) * _rbox(lx - 80.0, ly - 80.0, 34.0, 14.0)
    top_cap.label = "mppt_thermal_cap"
    top_cap.material = metals.aluminum()
    top_cap.color = spec.COLOR_THERMAL_TEAL

    return bd.Compound(
        children=[base, body, solar_bezel, payload_taps, top_cap],
        label="payload_mppt_unit",
    )


if __name__ == "__main__":
    smart_pdu()
    dcdc_converter()
    tmr_avionics_rack()
    payload_mppt_unit()
