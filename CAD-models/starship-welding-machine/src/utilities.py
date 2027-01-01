"""Workcell Support Equipment: 20 kW Fiber-Laser Power Rack, Chiller & Fume HEPA
Collector, Argon Shielding Gas Manifold & Bulk Wire Drum Skid, Operator HMI
Control Console, and Front Loading-Bay Laser-Safety Interlock Bollards.
"""

import build123d as bd
from cad import model

from lib import spec


def _fiber_laser_rack():
    """20 kW IPG/Trumpf-class industrial fiber-laser source & power distribution cabinet."""
    x0, y0, z0 = spec.LASER_RACK_POS
    parts = []

    # Heavy steel plinth skid (Z = 0..110)
    plinth = bd.Pos(x0, y0, 0.0) * bd.Box(
        1260.0, 2260.0, 110.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    parts.append(spec.apply_look(plinth, spec.mat_frame_dark(), label="laser_rack_plinth"))

    # Double-bay NEMA-12 industrial cabinet body (Z = 111..2240)
    cabinet = bd.Pos(x0, y0, 111.0) * bd.Box(
        1180.0, 2180.0, 2129.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    parts.append(spec.apply_look(cabinet, spec.mat_carriage_light(), label="laser_rack_cabinet"))

    # Front accent fascia doors (facing -X toward machine, stop at Z = 2050 below header stripe)
    for tag, dy in (("bay1", -520.0), ("bay2", 520.0)):
        door = bd.Pos(x0 - 598.0, y0 + dy, 1130.0) * bd.Box(
            14.0, 960.0, 1840.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.CENTER)
        )
        parts.append(spec.apply_look(door, spec.mat_frame_mid(), label=f"laser_door_{tag}"))

    # Orange Class-4 Laser Header Stripe (Z = 2085..2205)
    header = bd.Pos(x0 - 600.0, y0, 2145.0) * bd.Box(
        18.0, 2120.0, 120.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.CENTER)
    )
    parts.append(spec.apply_look(header, spec.mat_laser_orange(), label="laser_class4_stripe"))

    # Industrial 3-tier status stack light tower atop cabinet
    pole = bd.Pos(x0 - 420.0, y0 - 850.0, 2241.0) * bd.Cylinder(
        22.0, 320.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    parts.append(spec.apply_look(pole, spec.mat_chrome_rod(), label="stack_light_pole"))

    for idx, (mat_fn, dz) in enumerate(
        (
            (spec.mat_argon_green, 2562.0),
            (spec.mat_safety_yellow, 2654.0),
            (spec.mat_laser_orange, 2746.0),
        )
    ):
        tier = bd.Pos(x0 - 420.0, y0 - 850.0, dz) * bd.Cylinder(
            48.0, 88.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
        )
        parts.append(spec.apply_look(tier, mat_fn(), label=f"stack_light_tier_{idx}"))

    # Floor armored fiber-optic & power cable tray bridging laser rack plinth to +X gantry column rear
    tray_x = bd.Pos(6635.0, 1360.0, 0.0) * bd.Box(
        760.0, 220.0, 75.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    parts.append(spec.apply_look(tray_x, spec.mat_safety_yellow(), label="fiber_cable_tray"))

    return bd.Compound(children=parts, label="fiber_laser_rack")


def _chiller_and_fume_unit():
    """Industrial closed-loop laser/mandrel water chiller & HEPA weld-fume extractor."""
    x0, y0, z0 = spec.CHILLER_POS
    parts = []

    skid = bd.Pos(x0, y0, 0.0) * bd.Box(
        1420.0, 2320.0, 120.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    parts.append(spec.apply_look(skid, spec.mat_frame_dark(), label="chiller_skid"))

    body = bd.Pos(x0, y0, 121.0) * bd.Box(
        1340.0, 2240.0, 2180.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    parts.append(spec.apply_look(body, spec.mat_frame_mid(), label="chiller_enclosure"))

    # Twin top axial cooling fan shrouds
    for tag, dy in (("fan1", -560.0), ("fan2", 560.0)):
        shroud = bd.Pos(x0, y0 + dy, 2302.0) * bd.Cylinder(
            440.0, 210.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
        )
        parts.append(spec.apply_look(shroud, spec.mat_servo_teal(), label=f"chiller_{tag}"))

    # Side radiator louver grille facing +X
    grille = bd.Pos(x0 + 678.0, y0, 1220.0) * bd.Box(
        14.0, 1850.0, 1550.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.CENTER)
    )
    parts.append(spec.apply_look(grille, spec.mat_anodized_black(), label="chiller_radiator_grille"))

    return bd.Compound(children=parts, label="chiller_and_fume_collector")


def _argon_gas_and_wire_skid():
    """4-Cylinder Argon/Helium Shielding Gas Rack + 250 kg Stainless Wire Payoff Drum."""
    x0, y0, z0 = spec.GAS_SKID_POS
    parts = []

    pallet = bd.Pos(x0, y0, 0.0) * bd.Box(
        1300.0, 2100.0, 110.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    parts.append(spec.apply_look(pallet, spec.mat_frame_dark(), label="gas_wire_pallet"))

    # 4 Tall High-Pressure Argon Gas Cylinders (rear half of skid, Y = y0 + 250..+850)
    for idx, (dx, dy) in enumerate(
        ((-260.0, 320.0), (260.0, 320.0), (-260.0, 740.0), (260.0, 740.0))
    ):
        cx, cy = x0 + dx, y0 + dy
        tank = bd.Pos(cx, cy, 111.0) * bd.Cylinder(
            135.0, 1480.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
        )
        parts.append(spec.apply_look(tank, spec.mat_argon_green(), label=f"argon_bottle_{idx}"))

        neck = bd.Pos(cx, cy, 1592.0) * bd.Cone(
            135.0, 42.0, 165.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
        )
        parts.append(spec.apply_look(neck, spec.mat_argon_green(), label=f"argon_neck_{idx}"))

        valve = bd.Pos(cx, cy, 1758.0) * bd.Cylinder(
            32.0, 115.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
        )
        parts.append(spec.apply_look(valve, spec.mat_brass(), label=f"argon_valve_{idx}"))

    # Steel cylinder retaining guard frame (safety yellow)
    guard_back = bd.Pos(x0, y0 + 960.0, 111.0) * bd.Box(
        1180.0, 45.0, 1320.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    parts.append(spec.apply_look(guard_back, spec.mat_safety_yellow(), label="gas_rack_backstop"))

    # 250 kg Bulk 304L Stainless Welding Wire Payoff Drum (front half of skid, Y = y0 - 520)
    drum = bd.Pos(x0, y0 - 520.0, 111.0) * bd.Cylinder(
        330.0, 920.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    parts.append(spec.apply_look(drum, spec.mat_carriage_light(), label="wire_payoff_drum"))

    drum_hood = bd.Pos(x0, y0 - 520.0, 1032.0) * bd.Cone(
        335.0, 58.0, 420.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    parts.append(spec.apply_look(drum_hood, spec.mat_servo_teal(), label="wire_payoff_hood"))

    return bd.Compound(children=parts, label="argon_gas_and_wire_skid")


def _operator_hmi_console():
    """Ergonomic Industrial Operator HMI Control Station angled toward the Starship seam."""
    x0, y0, z0 = spec.HMI_CONSOLE_POS
    parts = []

    # Build in local console coordinates then rotate toward ring center (~135 deg)
    base = bd.Box(680.0, 920.0, 60.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    parts.append(spec.apply_look(base, spec.mat_frame_dark(), label="hmi_base"))

    pedestal = bd.Pos(0.0, 0.0, 61.0) * bd.Box(
        460.0, 640.0, 920.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    parts.append(spec.apply_look(pedestal, spec.mat_frame_mid(), label="hmi_pedestal"))

    # Sloped keyboard & joystick control desk (Z = 982..1110)
    desk = bd.Pos(55.0, 0.0, 982.0) * bd.Box(
        640.0, 1180.0, 125.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    parts.append(spec.apply_look(desk, spec.mat_carriage_light(), label="hmi_desk"))

    # Prominent E-Stop Mushroom Button on Yellow Safety Collar
    estop_collar = bd.Pos(290.0, -440.0, 1108.0) * bd.Cylinder(
        42.0, 26.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    estop_btn = bd.Pos(290.0, -440.0, 1135.0) * bd.Cylinder(
        34.0, 32.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    parts.append(spec.apply_look(estop_collar, spec.mat_safety_yellow(), label="estop_collar"))
    parts.append(spec.apply_look(estop_btn, spec.mat_laser_orange(), label="estop_button"))

    # Dual 27-inch Industrial HMI Displays mounted above desk (Z = 1170..1650)
    display_post = bd.Pos(-140.0, 0.0, 1108.0) * bd.Box(
        90.0, 160.0, 390.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    parts.append(spec.apply_look(display_post, spec.mat_frame_dark(), label="hmi_monitor_post"))

    for tag, dy in (("left", -330.0), ("right", 330.0)):
        bezel = bd.Pos(-65.0, dy, 1460.0) * bd.Box(
            48.0, 620.0, 390.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.CENTER)
        )
        screen = bd.Pos(-38.0, dy, 1460.0) * bd.Box(
            6.0, 575.0, 345.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.CENTER)
        )
        parts.append(spec.apply_look(bezel, spec.mat_anodized_black(), label=f"hmi_bezel_{tag}"))
        parts.append(spec.apply_look(screen, spec.mat_screen_glass(), label=f"hmi_screen_{tag}"))

    console = bd.Compound(children=parts, label="operator_hmi_console")
    return bd.Pos(x0, y0, z0) * bd.Rot(0, 0, -45.0) * console


def _safety_bollards():
    """4 Laser-Interlock Light-Curtain Safety Bollards flanking the open -Y loading corridor."""
    parts = []
    # Positioned outside +/- 5350 mm so a full 9,000 mm Starship ring enters freely along -Y!
    coords = [
        ("fl_out", -5380.0, -5400.0),
        ("fr_out", 5380.0, -5400.0),
        ("fl_in", -5380.0, -3200.0),
        ("fr_in", 5380.0, -3200.0),
    ]
    for tag, bx, by in coords:
        base = bd.Pos(bx, by, 0.0) * bd.Box(
            260.0, 260.0, 28.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
        )
        post = bd.Pos(bx, by, 29.0) * bd.Box(
            130.0, 130.0, 1680.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
        )
        strip = bd.Pos(bx, by, 1710.0) * bd.Box(
            136.0, 136.0, 110.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
        )
        parts.append(spec.apply_look(base, spec.mat_frame_dark(), label=f"bollard_base_{tag}"))
        parts.append(spec.apply_look(post, spec.mat_safety_yellow(), label=f"bollard_post_{tag}"))
        parts.append(spec.apply_look(strip, spec.mat_laser_orange(), label=f"bollard_beacon_{tag}"))

    return bd.Compound(children=parts, label="safety_interlock_bollards")


@model
def workcell_utilities():
    """Complete Workcell Support Equipment: Laser Rack, Chiller, Gas/Wire Skid, HMI, Bollards."""
    return bd.Compound(
        children=[
            _fiber_laser_rack(),
            _chiller_and_fume_unit(),
            _argon_gas_and_wire_skid(),
            _operator_hmi_console(),
            _safety_bollards(),
        ],
        label="workcell_utilities",
    )


if __name__ == "__main__":
    workcell_utilities()
