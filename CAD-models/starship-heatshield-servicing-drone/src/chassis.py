"""Central Airframe Chassis, Avionics Canopy, Hot-Swap Batteries, Vacuum Core,
Thruster Outrigger Booms, Landing Skids, and Top Inspection Sensor Mast for the
Starship Heatshield Servicing Drone (SHSD-01).
"""

from __future__ import annotations

import math

import build123d as bd
from cad import model
from cad.build123d import mass

from lib.specs import (
    ARM_BASE_Y,
    ARM_BASE_Z,
    CHASSIS_W,
    CHASSIS_Y_MAX,
    CHASSIS_Y_MIN,
    CHASSIS_Z_MAX,
    CHASSIS_Z_MIN,
    POD_X,
    POD_Y_AFT,
    POD_Y_FORE,
    POD_Z,
    SKID_TUBE_R,
    SKID_X,
    SKID_Y_MAX,
    SKID_Y_MIN,
    SKID_Z_BOTTOM,
    mat_alu_dark,
    mat_alu_machined,
    mat_carbon,
    mat_optic_lens,
    mat_pneumatic_blue,
    mat_safety_orange,
    mat_silicone_pad,
    mat_stainless,
    mat_titanium,
    mat_white_shell,
)


def _deck_plate(z_min: float, thick: float, label: str) -> bd.Shape:
    """Octagonal-chamfered carbon-fiber structural deck plate."""
    hw = CHASSIS_W / 2.0 - 5.0  # 225 mm
    y0 = CHASSIS_Y_MIN + 20.0   # -340 mm
    y1 = CHASSIS_Y_MAX - 5.0    # +205 mm
    c = 36.0
    pts = [
        (-hw + c, y0),
        (hw - c, y0),
        (hw, y0 + c),
        (hw, y1 - c),
        (hw - c, y1),
        (-hw + c, y1),
        (-hw, y1 - c),
        (-hw, y0 + c),
    ]
    face = bd.make_face(bd.Polyline(*pts, close=True))
    plate = bd.Pos(0, 0, z_min) * bd.extrude(face, thick)
    # Weight-relief cutouts (symmetric internal pockets)
    cutouts = []
    for sx in (-105.0, 105.0):
        for sy in (-210.0, -40.0, 110.0):
            cutouts.append(
                bd.Pos(sx, sy, z_min - 1.0)
                * bd.Box(74.0, 72.0, thick + 2.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
            )
    plate = plate - cutouts
    plate.material = mat_carbon()
    plate.color = "#22262d"
    plate.label = label
    mass(plate, 950.0)  # carbon-honeycomb sandwich structural deck plate
    return plate


def _build_structural_spine() -> list[bd.Shape]:
    """Main twin-deck carbon frame + CNC 7075 aluminum bulkheads and side stringers."""
    lower_deck = _deck_plate(CHASSIS_Z_MIN, 12.0, "chassis_lower_deck")  # Z: -80..-68
    upper_deck = _deck_plate(CHASSIS_Z_MAX - 12.0, 12.0, "chassis_upper_deck")  # Z: 108..120

    inner_h = (CHASSIS_Z_MAX - 12.2) - (CHASSIS_Z_MIN + 12.2)  # 175.6 mm
    inner_z0 = CHASSIS_Z_MIN + 12.2  # -67.8 mm

    # Front CNC 7075 manipulator & perch bulkhead (Y in [190, 205])
    front_bh = bd.Pos(0, 197.5, inner_z0) * bd.Box(
        396.0,
        15.0,
        inner_h,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    # Lightening cutouts on front bulkhead leaving strong arm-mount center & corner bosses
    front_cuts = [
        bd.Pos(sx * 115.0, 197.5, inner_z0 + inner_h / 2.0) * bd.Box(68.0, 20.0, 82.0)
        for sx in (-1.0, 1.0)
    ]
    # Waist turret mounting boss flush on front bulkhead (Y <= 205.0, mates to arm_pedestal at Y=205.2)
    arm_flange = (
        bd.Pos(0, 202.0, ARM_BASE_Z - 42.0)
        * bd.Rot(90, 0, 0)
        * bd.Cylinder(30.0, 3.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MAX))
    )
    front_bh = (front_bh - front_cuts) + arm_flange
    front_bh.material = mat_alu_machined()
    front_bh.color = "#a8b1bc"
    front_bh.label = "front_bulkhead"

    # Mid & rear CNC aluminum cross bulkheads
    mid_bh = bd.Pos(0, -55.0, inner_z0) * bd.Box(
        420.0, 12.0, inner_h, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    mid_cuts = [
        bd.Pos(sx * 110.0, -55.0, inner_z0 + inner_h / 2.0) * bd.Box(110.0, 16.0, 110.0)
        for sx in (-1.0, 1.0)
    ]
    mid_bh = mid_bh - mid_cuts
    mid_bh.material = mat_alu_machined()
    mid_bh.color = "#9aa4b0"
    mid_bh.label = "mid_bulkhead"

    rear_bh = bd.Pos(0, -330.0, inner_z0) * bd.Box(
        396.0, 14.0, inner_h, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    rear_cuts = [
        bd.Pos(sx * 100.0, -330.0, inner_z0 + inner_h / 2.0) * bd.Box(90.0, 18.0, 100.0)
        for sx in (-1.0, 1.0)
    ]
    rear_bh = rear_bh - rear_cuts
    rear_bh.material = mat_alu_machined()
    rear_bh.color = "#9aa4b0"
    rear_bh.label = "rear_bulkhead"

    # Port & starboard CNC structural side stringers with truss windows
    stringers = []
    for side, sx in (("port", -1.0), ("stbd", 1.0)):
        rail = bd.Pos(sx * 217.0, -68.0, inner_z0) * bd.Box(
            12.0,
            510.0,
            inner_h,
            align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
        )
        windows = []
        for wy in (-255.0, -145.0, 35.0, 130.0):
            windows.append(
                bd.Pos(sx * 217.0, wy, inner_z0 + inner_h / 2.0) * bd.Box(18.0, 74.0, 102.0)
            )
        rail = rail - windows
        rail.material = mat_alu_dark()
        rail.color = "#2f3640"
        rail.label = f"side_stringer_{side}"
        stringers.append(rail)

    # Internal flight-controller / power-distribution avionics bay box
    avionics = bd.Pos(0, -185.0, inner_z0 + 8.0) * bd.Box(
        290.0,
        220.0,
        140.0,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    avionics.material = mat_alu_dark()
    avionics.color = "#262c34"
    avionics.label = "avionics_core_box"
    mass(avionics, 3200.0)  # dual flight controllers, vision AI compute, ESCs, PDB

    return [lower_deck, upper_deck, front_bh, mid_bh, rear_bh, *stringers, avionics]


def _build_canopy_and_sensors() -> list[bd.Shape]:
    """SpaceX-white faceted avionics canopy, forward TPS stereo vision bar,
    360-deg LiDAR dome, and dual RTK-GNSS/UWB tower-localization antennas.
    """
    z0 = CHASSIS_Z_MAX + 0.2   # 120.2 mm
    z1 = z0 + 96.0             # 216.2 mm

    def _oct_face(hw: float, y_min: float, y_max: float, c: float, z: float) -> bd.Face:
        pts = [
            (-hw + c, y_min),
            (hw - c, y_min),
            (hw, y_min + c),
            (hw, y_max - c),
            (hw - c, y_max),
            (-hw + c, y_max),
            (-hw, y_max - c),
            (-hw, y_min + c),
        ]
        return bd.Pos(0, 0, z) * bd.make_face(bd.Polyline(*pts, close=True))

    f_bot = _oct_face(198.0, -308.0, 166.0, 42.0, z0)
    f_mid = _oct_face(184.0, -294.0, 152.0, 40.0, z0 + 52.0)
    f_top = _oct_face(132.0, -242.0, 118.0, 32.0, z1)
    canopy = bd.loft([f_bot, f_mid, f_top], ruled=True)
    canopy.material = mat_white_shell()
    canopy.color = "#e9edf2"
    canopy.label = "avionics_canopy"
    mass(canopy, 1400.0)  # thin-walled composite aerodynamic canopy shell

    # Recessed dark spine trim & heat-dissipation grille on canopy roof
    spine = bd.Pos(0, -64.0, z1 + 0.2) * bd.Box(
        76.0,
        280.0,
        6.0,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    spine.material = mat_alu_dark()
    spine.color = "#282e36"
    spine.label = "canopy_cooling_spine"

    # Forward TPS Vision & Defect-Inspection Sensor Bar (mounted ahead of canopy brow)
    bar_y = 178.0
    bar_z = 166.0
    # Mounting stalk connecting canopy front to vision bar
    bar_mount = bd.Pos(0, 156.0, 158.0) * bd.Box(110.0, 26.0, 22.0)
    bar_housing = bd.Pos(0, bar_y, bar_z) * bd.Box(248.0, 32.0, 38.0)
    bar_housing = bar_housing.chamfer(3.0, None, bar_housing.edges().filter_by(bd.Axis.X))
    # Subtract canopy envelope so mount sits flush without overlapping
    bar_body = (bar_housing + bar_mount) - canopy
    bar_body.material = mat_alu_dark()
    bar_body.color = "#252a32"
    bar_body.label = "tps_vision_bar"

    optics = []
    # Stereo inspection camera lenses (port/stbd) + central thermal IR camera
    for tag, ox, rad in (("cam_port", -88.0, 11.5), ("cam_thermal", 0.0, 13.0), ("cam_stbd", 88.0, 11.5)):
        bezel = (
            bd.Pos(ox, bar_y + 16.2, bar_z)
            * bd.Rot(-90, 0, 0)
            * bd.Cylinder(rad + 3.0, 7.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
        )
        bezel.material = mat_titanium()
        bezel.color = "#6b737c"
        bezel.label = f"{tag}_bezel"
        lens = (
            bd.Pos(ox, bar_y + 23.4, bar_z)
            * bd.Rot(-90, 0, 0)
            * bd.Cylinder(rad, 3.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
        )
        lens.material = mat_optic_lens()
        lens.color = "#3b82a6"
        lens.label = f"{tag}_lens"
        optics.extend([bezel, lens])

    # High-CRI forward worklight LED strips
    for tag, ox in (("worklight_port", -45.0), ("worklight_stbd", 45.0)):
        led = bd.Pos(ox, bar_y + 16.2, bar_z) * bd.Box(
            38.0, 4.0, 12.0, align=(bd.Align.CENTER, bd.Align.MIN, bd.Align.CENTER)
        )
        led.material = mat_white_shell()
        led.color = "#fff8dc"
        led.label = tag
        optics.append(led)

    # Top 360° Solid-State LiDAR Mast (for Starship hull mapping & obstacle avoidance)
    mast_y = 42.0
    mast_z0 = z1 + 6.4  # sits cleanly atop canopy_cooling_spine
    mast_pylon = bd.Pos(0, mast_y, mast_z0) * bd.Cylinder(
        22.0, 48.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    mast_pylon.material = mat_alu_dark()
    mast_pylon.color = "#2e343d"
    mast_pylon.label = "lidar_mast_pylon"

    lidar_base = bd.Pos(0, mast_y, mast_z0 + 48.2) * bd.Cylinder(
        46.0, 14.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    lidar_base.material = mat_alu_machined()
    lidar_base.color = "#9ea7b2"
    lidar_base.label = "lidar_base"

    lidar_window = bd.Pos(0, mast_y, mast_z0 + 62.4) * bd.Cylinder(
        44.5, 28.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    lidar_window.material = mat_alu_dark()
    lidar_window.color = "#14181f"
    lidar_window.label = "lidar_optic_band"

    lidar_cap = bd.Pos(0, mast_y, mast_z0 + 90.6) * bd.Cone(
        46.0, 38.0, 11.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    lidar_cap.material = mat_safety_orange()
    lidar_cap.color = "#e05a1e"
    lidar_cap.label = "lidar_top_cap"

    # Twin Rear RTK-GNSS / UWB Tower-Localization Antennas
    antennas = []
    for side, sx in (("port", -1.0), ("stbd", 1.0)):
        ax, ay = sx * 96.0, -210.0
        stalk = bd.Pos(ax, ay, z1 + 0.2) * bd.Cylinder(
            7.0, 62.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
        )
        stalk.material = mat_carbon()
        stalk.color = "#22262d"
        stalk.label = f"rtk_stalk_{side}"

        radome = bd.Pos(ax, ay, z1 + 62.4) * bd.Cylinder(
            32.0, 16.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
        )
        radome = radome.chamfer(3.0, None, radome.edges().filter_by_position(bd.Axis.Z, z1 + 78.0, z1 + 79.0))
        radome.material = mat_white_shell()
        radome.color = "#eef2f6"
        radome.label = f"rtk_antenna_{side}"
        antennas.extend([stalk, radome])

    return [
        canopy,
        spine,
        bar_body,
        *optics,
        mast_pylon,
        lidar_base,
        lidar_window,
        lidar_cap,
        *antennas,
    ]


def _build_batteries() -> list[bd.Shape]:
    """Twin hot-swappable high-discharge flight battery modules (port & starboard)."""
    parts = []
    for side, sx in (("port", -1.0), ("stbd", 1.0)):
        # Main finned aluminum/carbon battery case: |X| in [226, 322], Y in [-235, 25], Z in [-58, 92]
        x_center = sx * 274.0
        y_center = -105.0
        z_center = 17.0
        pack = bd.Pos(x_center, y_center, z_center) * bd.Box(96.0, 260.0, 150.0)
        pack = pack.chamfer(5.0, None, pack.edges().filter_by(bd.Axis.Y))
        # Cooling grooves along outboard vertical wall
        grooves = []
        for gz in (-45.0, -20.0, 5.0, 30.0, 55.0):
            grooves.append(
                bd.Pos(sx * 320.0, y_center, z_center + gz) * bd.Box(8.0, 224.0, 7.0)
            )
        pack = pack - grooves
        pack.material = mat_alu_dark()
        pack.color = "#2b313a"
        pack.label = f"battery_pack_{side}"
        mass(pack, 6200.0)  # 6.2 kg hot-swap high-discharge Li-Ion pack (12.4 kg pair)

        # Quick-release safety-orange bail handle on aft face (Y in [-252, -235.2])
        handle_outer = bd.Pos(x_center, -244.0, z_center) * bd.Box(58.0, 17.0, 74.0)
        handle_cut = bd.Pos(x_center, -241.0, z_center) * bd.Box(40.0, 14.0, 54.0)
        handle = handle_outer - handle_cut
        handle.material = mat_safety_orange()
        handle.color = "#e05a1e"
        handle.label = f"battery_handle_{side}"

        # State-of-charge LED indicator bar on top bevel
        soc = bd.Pos(x_center, y_center + 50.0, z_center + 75.2) * bd.Box(
            26.0, 70.0, 3.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
        )
        soc.material = mat_pneumatic_blue()
        soc.color = "#22d3ee"
        soc.label = f"battery_soc_led_{side}"

        parts.extend([pack, handle, soc])
    return parts


def _build_vacuum_core() -> list[bd.Shape]:
    """Aft utility module: brushless vacuum scroll pump, twin carbon-wrapped
    vacuum accumulator tanks, and blue anodized 5-port pneumatic solenoid manifold.
    Sits cleanly aft of rear bulkhead (Y in [-410, -341]).
    """
    parts = []

    # Machined aft utility mounting plate bolted behind rear deck (Y in [-349, -341])
    mount = bd.Pos(0, -345.0, 12.0) * bd.Box(316.0, 8.0, 138.0)
    mount.material = mat_alu_machined()
    mount.color = "#9aa4b0"
    mount.label = "vacuum_transom_plate"
    parts.append(mount)

    # Twin vertical carbon-wrapped vacuum accumulator tanks (port & stbd)
    for side, sx in (("port", -1.0), ("stbd", 1.0)):
        tx, ty = sx * 114.0, -384.0
        tank_cyl = bd.Pos(tx, ty, 12.0) * bd.Cylinder(33.0, 114.0)
        tank_cyl.material = mat_carbon()
        tank_cyl.color = "#242830"
        tank_cyl.label = f"vacuum_tank_{side}"
        mass(tank_cyl, 550.0)  # hollow filament-wound carbon vacuum accumulator tank

        cap_top = bd.Pos(tx, ty, 69.2) * bd.Cone(
            33.0, 18.0, 14.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
        )
        cap_bot = bd.Pos(tx, ty, -45.2) * bd.Cone(
            18.0, 33.0, 14.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MAX)
        )
        caps = cap_top + cap_bot
        caps.material = mat_alu_machined()
        caps.color = "#b8c0ca"
        caps.label = f"vacuum_tank_caps_{side}"

        # Tank mounting bracket straps connecting to transom plate
        strap = bd.Pos(tx, -356.0, 12.0) * bd.Box(54.0, 12.0, 74.0)
        strap = strap - (bd.Pos(tx, ty, 12.0) * bd.Cylinder(33.2, 120.0))
        strap.material = mat_alu_dark()
        strap.color = "#323842"
        strap.label = f"vacuum_tank_clamp_{side}"

        parts.extend([tank_cyl, caps, strap])

    # Central brushless vacuum pump body (lower center, Y in [-408, -350], Z in [-48, 16])
    pump = bd.Pos(0, -379.0, -16.0) * bd.Box(118.0, 58.0, 62.0)
    pump = pump.chamfer(4.0, None, pump.edges().filter_by(bd.Axis.Y))
    pump.material = mat_titanium()
    pump.color = "#68707a"
    pump.label = "vacuum_scroll_pump"
    mass(pump, 1900.0)  # compact brushless electric vacuum scroll pump

    # Anodized blue 5-port pneumatic solenoid manifold (upper center, Z in [24, 68])
    manifold = bd.Pos(0, -376.0, 46.0) * bd.Box(132.0, 48.0, 40.0)
    manifold.material = mat_pneumatic_blue()
    manifold.color = "#1e6bb8"
    manifold.label = "pneumatic_manifold"

    # 4 stainless solenoid actuator caps on top of manifold
    solenoids = []
    for i, ox in enumerate((-45.0, -15.0, 15.0, 45.0)):
        sol = bd.Pos(ox, -376.0, 66.2) * bd.Cylinder(
            9.0, 16.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
        )
        sol.material = mat_stainless()
        sol.color = "#c4ccd4"
        sol.label = f"solenoid_valve_{i + 1}"
        solenoids.append(sol)

    parts.extend([pump, manifold, *solenoids])
    return parts


def _build_thruster_booms() -> list[bd.Shape]:
    """Four swept carbon-fiber/aluminum propulsion outrigger booms ending in CNC
    harmonic tilt-actuator housings & hollow titanium tilt shafts for the 4 ducts.
    """
    parts = []
    boom_configs = [
        ("fore_port", -1.0, 125.0, POD_Y_FORE),
        ("fore_stbd", 1.0, 125.0, POD_Y_FORE),
        ("aft_port", -1.0, -275.0, POD_Y_AFT),
        ("aft_stbd", 1.0, -275.0, POD_Y_AFT),
    ]

    for tag, sx, y_root, y_pod in boom_configs:
        # Root bulkhead socket sits cleanly on chassis side stringer outer face (|X| = 223.2..246)
        x_root = sx * 225.2
        x_act_in = sx * 308.0     # Inboard face of tilt actuator housing
        x_act_out = sx * 367.2    # Outboard face (0.8 mm shy of nacelle trunnion at 368.0)

        # Swept twin-spar / octagonal-loft carbon boom from (x_root, y_root, POD_Z)
        # to (x_act_in, y_pod, POD_Z)
        p0 = bd.Vector(x_root, y_root, POD_Z)
        p1 = bd.Vector(x_act_in, y_pod, POD_Z)
        # Build boom via ruled loft between two YZ rounded-rect sections
        s0 = bd.Pos(x_root, y_root, POD_Z) * bd.Rot(0, 90, 0) * bd.RectangleRounded(48.0, 56.0, 8.0)
        s1 = bd.Pos(x_act_in, y_pod, POD_Z) * bd.Rot(0, 90, 0) * bd.RectangleRounded(44.0, 52.0, 8.0)
        boom = bd.loft([s0, s1], ruled=True)
        boom.material = mat_carbon()
        boom.color = "#262b33"
        boom.label = f"boom_{tag}"
        mass(boom, 420.0)  # hollow carbon-fiber structural outrigger boom

        # CNC Aluminum Harmonic Tilt-Actuator Housing (|X| in [308.2, 367.2])
        act_len = abs(x_act_out - x_act_in) - 0.4
        act_x_mid = sx * (308.2 + act_len / 2.0)
        actuator = (
            bd.Pos(act_x_mid, y_pod, POD_Z)
            * bd.Rot(0, 90, 0)
            * bd.Cylinder(32.0, act_len)
        )
        # End flange collar
        flange = (
            bd.Pos(sx * 362.0, y_pod, POD_Z)
            * bd.Rot(0, 90, 0)
            * bd.Cylinder(36.0, 9.0)
        )
        actuator = actuator + flange
        actuator.material = mat_alu_machined()
        actuator.color = "#a8b2bd"
        actuator.label = f"tilt_actuator_{tag}"
        mass(actuator, 780.0)  # hollow-shaft harmonic-drive nacelle tilt actuator

        # Hollow Titanium Tilt Drive Shaft (Ø25.0 mm, fits inside Ø26.0 mm nacelle trunnion bore)
        # Spans |X| in [367.4, 398.0]
        shaft_len = 30.6
        shaft_x_mid = sx * (367.4 + shaft_len / 2.0)
        shaft = (
            bd.Pos(shaft_x_mid, y_pod, POD_Z)
            * bd.Rot(0, 90, 0)
            * (bd.Cylinder(12.5, shaft_len) - bd.Cylinder(6.5, shaft_len + 2.0))
        )
        shaft.material = mat_titanium()
        shaft.color = "#7c848e"
        shaft.label = f"tilt_shaft_{tag}"

        parts.extend([boom, actuator, shaft])

    return parts


def _build_landing_gear() -> list[bd.Shape]:
    """Twin carbon-fiber landing skids and A-frame struts providing stable ground
    stance and 40+ mm ground clearance beneath the underslung tile magazine.
    """
    parts = []
    skid_z = SKID_Z_BOTTOM + SKID_TUBE_R  # -341.0 mm
    skid_len = SKID_Y_MAX - SKID_Y_MIN - 60.0  # straight central tube length = 660 mm
    skid_y_mid = (SKID_Y_MAX + SKID_Y_MIN) / 2.0  # -50.0 mm

    for side, sx in (("port", -1.0), ("stbd", 1.0)):
        x_skid = sx * SKID_X

        # Main horizontal carbon skid rail along Y
        tube = (
            bd.Pos(x_skid, skid_y_mid, skid_z)
            * bd.Rot(90, 0, 0)
            * bd.Cylinder(SKID_TUBE_R, skid_len)
        )
        # Upturned ski tips fore and aft with seamless spherical knuckle joints
        y_f = skid_y_mid + skid_len / 2.0
        y_r = skid_y_mid - skid_len / 2.0
        knuckle_f = bd.Pos(x_skid, y_f, skid_z) * bd.Sphere(SKID_TUBE_R)
        knuckle_r = bd.Pos(x_skid, y_r, skid_z) * bd.Sphere(SKID_TUBE_R)
        tip_f = (
            bd.Pos(x_skid, y_f, skid_z)
            * bd.Rot(-62, 0, 0)
            * bd.Cone(
                SKID_TUBE_R,
                SKID_TUBE_R * 0.65,
                38.0,
                align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
            )
        )
        tip_r = (
            bd.Pos(x_skid, y_r, skid_z)
            * bd.Rot(62, 0, 0)
            * bd.Cone(
                SKID_TUBE_R,
                SKID_TUBE_R * 0.65,
                38.0,
                align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
            )
        )
        skid = tube + knuckle_f + knuckle_r + tip_f + tip_r
        skid.material = mat_carbon()
        skid.color = "#23272e"
        skid.label = f"landing_skid_{side}"
        parts.append(skid)

        # Two rubber anti-slip deck contact pads underneath each skid (clear of strut clamps)
        for ptag, py in (("fore", 222.0), ("aft", -322.0)):
            pad = bd.Pos(x_skid, py, SKID_Z_BOTTOM - 0.1) * bd.Box(
                32.0, 74.0, 6.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
            )
            # Carve upper groove matching skid cylinder so pad hugs tube cleanly
            pad = pad - (
                bd.Pos(x_skid, py, skid_z) * bd.Rot(90, 0, 0) * bd.Cylinder(SKID_TUBE_R + 0.15, 84.0)
            )
            pad.material = mat_silicone_pad()
            pad.color = "#1b1e23"
            pad.label = f"skid_pad_{side}_{ptag}"
            parts.append(pad)

        # Two angled carbon landing struts from lower deck (|X|=195, Z=-80.2) to skid (|X|=365, Z=-341)
        for stag, sy in (("fore", 150.0), ("aft", -255.0)):
            p_top = bd.Vector(sx * 192.0, sy, CHASSIS_Z_MIN - 0.2)
            p_bot = bd.Vector(x_skid, sy, skid_z + SKID_TUBE_R + 0.2)
            v = p_bot - p_top
            length = v.length
            # Loft clean elliptical strut tube between top and bottom horizontal sections
            sec_top = bd.Pos(p_top.X, p_top.Y, p_top.Z) * bd.Ellipse(13.0, 20.0)
            sec_bot = bd.Pos(p_bot.X, p_bot.Y, p_bot.Z) * bd.Ellipse(13.0, 18.0)
            strut = bd.loft([sec_top, sec_bot], ruled=True)
            strut.material = mat_carbon()
            strut.color = "#282c34"
            strut.label = f"landing_strut_{side}_{stag}"

            # CNC aluminum T-collar clamp on skid rail (sits cleanly outside skid tube)
            clamp = (
                bd.Pos(x_skid, sy, skid_z)
                * bd.Rot(90, 0, 0)
                * (bd.Cylinder(SKID_TUBE_R + 5.0, 44.0) - bd.Cylinder(SKID_TUBE_R + 0.15, 48.0))
            )
            # Trim top of clamp where strut lands so zero overlap with strut
            clamp = clamp - bd.Pos(p_bot.X, p_bot.Y, p_bot.Z + 12.0) * bd.Box(40.0, 46.0, 24.0)
            clamp.material = mat_alu_machined()
            clamp.color = "#a8b1bc"
            clamp.label = f"skid_clamp_{side}_{stag}"

            parts.extend([strut, clamp])

    return parts


def make_drone_chassis_parts() -> list[bd.Shape]:
    """Assemble all rigid airframe, avionics, battery, vacuum, boom, and skid parts."""
    return [
        *_build_structural_spine(),
        *_build_canopy_and_sensors(),
        *_build_batteries(),
        *_build_vacuum_core(),
        *_build_thruster_booms(),
        *_build_landing_gear(),
    ]


@model
def drone_chassis():
    """Complete central airframe, avionics, batteries, vacuum core, booms, and skids."""
    parts = make_drone_chassis_parts()
    asm = bd.Compound(children=parts, label="drone_chassis")
    bb = asm.bounding_box()
    assert bb.size.X > 750.0, f"Booms span too narrow: {bb.size.X}"
    assert bb.min.Z <= SKID_Z_BOTTOM + 1.0, f"Landing skids missing: min Z={bb.min.Z}"
    return asm


if __name__ == "__main__":
    drone_chassis()
