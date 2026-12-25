"""Zone 1: Humanoid-Serviceable Air Intake Filter House, MAC/BAC/N2 Compressors & DCAC."""

import build123d as bd
from cad import model

from lib.constants import (
    COL_COMPRESSOR_BLUE,
    COL_CRYO_SILVER,
    COL_HSI_ORANGE,
    COL_SPACEX_WHITE,
    COL_STEEL_DARK,
    COL_STEEL_MID,
    Z1_BAC_X,
    Z1_BAC_Y,
    Z1_DCAC_X,
    Z1_DCAC_Y,
    Z1_FILTER_DECK_Z,
    Z1_FILTER_X,
    Z1_FILTER_Y,
    Z1_MAC_X,
    Z1_MAC_Y,
)
from lib.primitives import (
    box_on_z,
    cyl_on_z,
    horizontal_vessel,
    paint_powder,
    paint_stainless,
    pipe_run,
    robot_ramp,
)


def make_filter_cassette(pulled_out_mm: float = 0.0, label: str = "filter_cassette"):
    """Modular 16 kg coastal HEPA/salt-coalescer cassette sized for humanoid two-hand swap."""
    frame = bd.Box(920.0, 360.0, 1180.0)
    frame.label = f"{label}_frame"
    paint_powder(frame, COL_SPACEX_WHITE)

    # Front HSI orange ergonomic dual grab-bar handles & quarter-turn latches
    handle_l = bd.Pos(-320.0, -215.0, 0.0) * bd.Box(45.0, 70.0, 420.0)
    handle_r = bd.Pos(320.0, -215.0, 0.0) * bd.Box(45.0, 70.0, 420.0)
    latch_t = bd.Pos(0.0, -205.0, 480.0) * bd.Box(160.0, 50.0, 60.0)
    latch_b = bd.Pos(0.0, -205.0, -480.0) * bd.Box(160.0, 50.0, 60.0)
    handles = handle_l + handle_r + latch_t + latch_b
    handles.label = f"{label}_hsi_handles"
    paint_powder(handles, COL_HSI_ORANGE, finish="gloss")

    return bd.Pos(0.0, -pulled_out_mm, 0.0) * bd.Compound(children=[frame, handles], label=label)


@model
def air_intake_filter_house():
    """Modular Air Intake Filter House with 12 quick-latch cassettes & 8-deg robot ramp."""
    parts = []
    # Main plenum housing sitting on structural legs from Z=0 to Z=Z1_FILTER_DECK_Z
    plenum_w, plenum_d, plenum_h = 6800.0, 3600.0, 4600.0
    plenum = box_on_z(plenum_w, plenum_d, plenum_h, 0.0, 0.0, Z1_FILTER_DECK_Z)
    # Top weather hood / rain louver roof
    roof = box_on_z(plenum_w + 500.0, plenum_d + 700.0, 380.0, 0.0, -100.0, Z1_FILTER_DECK_Z + plenum_h)
    # 6 structural steel legs under plenum
    legs = None
    for lx in (-3100.0, 0.0, 3100.0):
        for ly in (-1500.0, 1500.0):
            leg = box_on_z(260.0, 260.0, Z1_FILTER_DECK_Z, lx, ly, 0.0)
            legs = leg if legs is None else (legs + leg)
    # Front raised humanoid service platform (Y in [-4100, -1800], Z = Z1_FILTER_DECK_Z)
    deck_d = 2300.0
    deck = box_on_z(plenum_w, deck_d, 140.0, 0.0, -plenum_d / 2.0 - deck_d / 2.0, Z1_FILTER_DECK_Z - 140.0)
    for lx in (-3100.0, 0.0, 3100.0):
        legs = legs + box_on_z(220.0, 220.0, Z1_FILTER_DECK_Z - 140.0, lx, -plenum_d / 2.0 - deck_d + 160.0, 0.0)

    housing = plenum + roof + legs + deck
    housing.label = "filter_house_structure"
    paint_powder(housing, COL_STEEL_MID)
    parts.append(housing)

    # 2 rows x 6 columns of quick-latch filter cassettes mounted on the South service face (Y = -1800)
    # Cassette index (row=0, col=2) is pulled 260 mm forward for active humanoid swap demonstration!
    col_xs = [-2700.0, -1620.0, -540.0, 540.0, 1620.0, 2700.0]
    row_zs = [Z1_FILTER_DECK_Z + 950.0, Z1_FILTER_DECK_Z + 2350.0]
    idx = 0
    for r_i, rz in enumerate(row_zs):
        for c_i, cx in enumerate(col_xs):
            idx += 1
            pull = 280.0 if (r_i == 0 and c_i == 2) else 0.0
            cass = bd.Pos(cx, -plenum_d / 2.0 - 190.0, rz) * make_filter_cassette(
                pulled_out_mm=pull, label=f"cassette_{idx:02d}"
            )
            parts.append(cass)

    # 8-degree humanoid access ramp approaching front deck from South (-Y -> +Y)
    # Rise = 900 mm, Run = 6500 mm (atan(900/6500) = 7.88 deg <= 8 deg!)
    ramp = robot_ramp(
        x0=-1800.0,
        y0=-plenum_d / 2.0 - deck_d - 6500.0,
        z0=0.0,
        run_len=6500.0,
        width=2200.0,
        rise_h=Z1_FILTER_DECK_Z,
        direction="+Y",
        label="filter_house_robot_ramp",
    )
    parts.append(ramp)

    return bd.Compound(children=parts, label="air_intake_filter_house")


def _compressor_train_skid(
    label: str,
    motor_len: float,
    motor_dia: float,
    gearbox_w: float,
    num_intercoolers: int,
    color_hex: str,
):
    """Integrally geared centrifugal compressor skid (MAC / BAC / N2 Liquefier)."""
    skid_w, skid_d, skid_h = 5600.0, 8600.0, 520.0
    base = box_on_z(skid_w, skid_d, skid_h, 0.0, 0.0, 0.0)
    base.label = f"{label}_base_skid"
    paint_powder(base, COL_STEEL_DARK)

    # High-voltage synchronous drive motor inside acoustic hood
    motor_box = box_on_z(motor_dia + 400.0, motor_len, motor_dia + 450.0, -900.0, -1800.0, skid_h)
    motor_fin_top = box_on_z(motor_dia, motor_len - 400.0, 480.0, -900.0, -1800.0, skid_h + motor_dia + 450.0)
    motor = motor_box + motor_fin_top
    motor.label = f"{label}_drive_motor"
    paint_powder(motor, color_hex)

    # Bull-gear casing + centrifugal volute scroll housings
    gearbox = box_on_z(gearbox_w, 2200.0, 2100.0, -900.0, 1700.0, skid_h)
    volute_1 = bd.Pos(-900.0, 2850.0, skid_h + 1250.0) * bd.Cylinder(950.0, 620.0).rotate(bd.Axis.X, 90.0)
    volute_2 = bd.Pos(450.0, 1700.0, skid_h + 1250.0) * bd.Cylinder(780.0, 540.0).rotate(bd.Axis.Y, 90.0)
    comp_body = gearbox + volute_1 + volute_2
    comp_body.label = f"{label}_centrifugal_stages"
    paint_stainless(comp_body)

    # Skid-mounted cylindrical shell-and-tube intercoolers along +X side
    coolers = []
    spacing = 6800.0 / max(1, num_intercoolers)
    for i in range(num_intercoolers):
        cy = -2500.0 + i * spacing
        saddle = box_on_z(1100.0, 1100.0, 820.0, 1650.0, cy, skid_h)
        drum = bd.Pos(1650.0, cy, skid_h + 1300.0) * horizontal_vessel(520.0, 2200.0, axis="Y")
        c_part = saddle + drum
        c_part.label = f"{label}_intercooler_{i + 1}"
        paint_powder(c_part, COL_CRYO_SILVER)
        coolers.append(c_part)

    # Humanoid-accessible local telemetry & lube-oil service console at South-West corner (-X, -Y)
    console = box_on_z(1300.0, 480.0, 1550.0, -1850.0, -4020.0, skid_h)
    console.label = f"{label}_hsi_console"
    paint_powder(console, COL_HSI_ORANGE)

    return bd.Compound(children=[base, motor, comp_body, console] + coolers, label=label)


@model
def air_compression_skid():
    """Complete Zone 1: Filter House + MAC + BAC/N2-Liquefier + DCAC & Mechanical Chiller."""
    filter_house = bd.Pos(Z1_FILTER_X, Z1_FILTER_Y, 0.0) * air_intake_filter_house().shape
    filter_house.label = "air_intake_filter_house"

    mac = bd.Pos(Z1_MAC_X, Z1_MAC_Y, 0.0) * _compressor_train_skid(
        "mac_13mw_skid", motor_len=3600.0, motor_dia=2100.0, gearbox_w=2300.0, num_intercoolers=3, color_hex=COL_COMPRESSOR_BLUE
    )
    bac_n2 = bd.Pos(Z1_BAC_X, Z1_BAC_Y, 0.0) * _compressor_train_skid(
        "bac_n2_liquefier_skid", motor_len=3800.0, motor_dia=2200.0, gearbox_w=2300.0, num_intercoolers=3, color_hex="#1F4E78"
    )

    # Direct Contact Aftercooler (DCAC) vertical column + mechanical chiller skid
    dcac_plinth = cyl_on_z(1850.0, 650.0, Z1_DCAC_X, Z1_DCAC_Y, 0.0)
    dcac_tower = cyl_on_z(1550.0, 13200.0, Z1_DCAC_X, Z1_DCAC_Y, 650.0)
    dcac_dome = bd.Pos(Z1_DCAC_X, Z1_DCAC_Y, 13850.0) * bd.Sphere(1550.0)
    dcac = dcac_plinth + dcac_tower + dcac_dome
    dcac.label = "dcac_cooling_tower"
    paint_stainless(dcac)

    chiller_base = box_on_z(4400.0, 3000.0, 350.0, Z1_DCAC_X + 4600.0, Z1_DCAC_Y, 0.0)
    chiller_evap = bd.Pos(Z1_DCAC_X + 4600.0, Z1_DCAC_Y - 500.0, 1350.0) * horizontal_vessel(620.0, 3800.0, axis="X")
    chiller_comp = box_on_z(2400.0, 1200.0, 1650.0, Z1_DCAC_X + 4600.0, Z1_DCAC_Y + 750.0, 350.0)
    chiller = chiller_base + chiller_evap + chiller_comp
    chiller.label = "mechanical_chiller_skid"
    paint_powder(chiller, COL_SPACEX_WHITE)

    # Overhead air intake duct from Filter House (+X face) to MAC suction (stops cleanly atop volute Z=2725)
    intake_duct = pipe_run(
        [
            (Z1_FILTER_X + 3405.0, Z1_FILTER_Y, 4400.0),
            (Z1_MAC_X - 900.0, Z1_FILTER_Y, 4400.0),
            (Z1_MAC_X - 900.0, Z1_MAC_Y + 2850.0, 4400.0),
            (Z1_MAC_X - 900.0, Z1_MAC_Y + 2850.0, 2730.0),
        ],
        radius=720.0,
        label="mac_air_intake_duct",
        color_hex=COL_CRYO_SILVER,
    )

    # Discharge air line from MAC intercooler 3 (+Y exit) to DCAC South nozzle face (-Y)
    mac_to_dcac = pipe_run(
        [
            (Z1_MAC_X + 1650.0, Z1_MAC_Y + 3160.0, 1820.0),
            (Z1_MAC_X + 1650.0, Z1_DCAC_Y - 2300.0, 1820.0),
            (Z1_DCAC_X, Z1_DCAC_Y - 2300.0, 1820.0),
            (Z1_DCAC_X, Z1_DCAC_Y - 1560.0, 1820.0),
        ],
        radius=360.0,
        label="mac_to_dcac_pipe",
        color_hex=COL_COMPRESSOR_BLUE,
    )

    return bd.Compound(
        children=[filter_house, mac, bac_n2, dcac, chiller, intake_duct, mac_to_dcac],
        label="zone1_air_compression",
    )


if __name__ == "__main__":
    air_compression_skid()
