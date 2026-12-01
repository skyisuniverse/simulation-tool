"""Pelvis, 2-DoF articulated waist, and upper torso assembly with internal
2.3 kWh battery pack and dual AI compute modules.

Coordinate convention: +Z up, -Y forward, +X left, -X right.
"""

import build123d as bd
from cad import model
from cad.build123d import mechanism_state

from geometry_utils import (
    apply_material,
    connect_revolute,
    loft_shell_stations,
    loft_stations,
)
from specs import (
    ARM_Y,
    HIP_X,
    HIP_YAW_Z,
    NECK_Y,
    RANGES,
    SHOULDER_Z,
    WAIST_PITCH_Z,
    WAIST_YAW_Z,
)


def build_pelvis_parts() -> tuple[bd.Compound, bd.Shape]:
    """Build pelvis link (Z = 862 to 1002). Returns (pelvis_compound, core_part)."""
    parts = []

    # 1. Central narrow pelvic saddle (|X| <= 42 below Z=965 so thighs clear cleanly)
    lower_saddle = loft_stations(
        [
            {"z": 864.0, "rx": 24.0, "ry_front": 36.0, "ry_back": 38.0, "n": 2.3},
            {"z": 898.0, "rx": 35.0, "ry_front": 50.0, "ry_back": 54.0, "n": 2.4},
            {"z": 934.0, "rx": 40.0, "ry_front": 58.0, "ry_back": 62.0, "n": 2.4},
            {"z": 970.0, "rx": 42.0, "ry_front": 62.0, "ry_back": 66.0, "n": 2.4},
        ]
    )

    # 2. Upper hip-arch structural bridge (Z = 966..1000, overhangs hip yaw sockets at X=+-102)
    upper_arch = loft_stations(
        [
            {"z": 966.0, "rx": 132.0, "ry_front": 66.0, "ry_back": 69.0, "n": 2.6},
            {"z": 982.0, "rx": 136.0, "ry_front": 71.0, "ry_back": 74.0, "n": 2.6},
            {"z": 1000.0, "rx": 114.0, "ry_front": 66.0, "ry_back": 69.0, "n": 2.5},
        ]
    )
    pelvis_core = lower_saddle + upper_arch
    apply_material(pelvis_core, "frame_graphite", "pelvis_core")
    parts.append(pelvis_core)

    # 3. Sculpted pearl front hip-belt fairing (clear >= 2.5 mm outside upper_arch)
    front_belt = loft_shell_stations(
        [
            {
                "z": 967.0, "rx_out": 144.0, "ry_front_out": 77.0, "ry_back_out": 77.0,
                "thickness": 6.0, "ang_start_deg": -150.0, "ang_end_deg": -30.0, "n": 2.6,
            },
            {
                "z": 982.5, "rx_out": 148.0, "ry_front_out": 82.0, "ry_back_out": 82.0,
                "thickness": 6.0, "ang_start_deg": -150.0, "ang_end_deg": -30.0, "n": 2.6,
            },
            {
                "z": 998.0, "rx_out": 127.0, "ry_front_out": 76.5, "ry_back_out": 76.5,
                "thickness": 5.5, "ang_start_deg": -148.0, "ang_end_deg": -32.0, "n": 2.5,
            },
        ]
    )
    apply_material(front_belt, "shell_pearl", "pelvis_front_belt")
    parts.append(front_belt)

    # 4. Sculpted pearl rear sacral hip-belt fairing (clear >= 2.5 mm outside upper_arch)
    rear_belt = loft_shell_stations(
        [
            {
                "z": 967.0, "rx_out": 144.0, "ry_front_out": 77.0, "ry_back_out": 80.5,
                "thickness": 6.0, "ang_start_deg": 30.0, "ang_end_deg": 150.0, "n": 2.6,
            },
            {
                "z": 982.5, "rx_out": 148.0, "ry_front_out": 82.0, "ry_back_out": 85.5,
                "thickness": 6.0, "ang_start_deg": 30.0, "ang_end_deg": 150.0, "n": 2.6,
            },
            {
                "z": 998.0, "rx_out": 127.0, "ry_front_out": 76.5, "ry_back_out": 80.0,
                "thickness": 5.5, "ang_start_deg": 32.0, "ang_end_deg": 148.0, "n": 2.5,
            },
        ]
    )
    apply_material(rear_belt, "shell_pearl", "pelvis_rear_belt")
    parts.append(rear_belt)

    # 5. Narrow sculpted front & rear pelvic shields (clear >= 2.0 mm outside lower_saddle, |X| <= 44)
    front_shield = loft_shell_stations(
        [
            {
                "z": 872.0, "rx_out": 36.0, "ry_front_out": 49.0, "ry_back_out": 49.0,
                "thickness": 4.8, "ang_start_deg": -126.0, "ang_end_deg": -54.0, "n": 2.3,
            },
            {
                "z": 918.0, "rx_out": 46.5, "ry_front_out": 64.5, "ry_back_out": 64.5,
                "thickness": 5.0, "ang_start_deg": -128.0, "ang_end_deg": -52.0, "n": 2.4,
            },
            {
                "z": 962.0, "rx_out": 49.0, "ry_front_out": 70.5, "ry_back_out": 70.5,
                "thickness": 5.0, "ang_start_deg": -128.0, "ang_end_deg": -52.0, "n": 2.4,
            },
        ]
    )
    apply_material(front_shield, "shell_pearl", "pelvis_front_shield")
    parts.append(front_shield)

    rear_shield = loft_shell_stations(
        [
            {
                "z": 876.0, "rx_out": 37.0, "ry_front_out": 49.0, "ry_back_out": 52.0,
                "thickness": 4.8, "ang_start_deg": 54.0, "ang_end_deg": 126.0, "n": 2.3,
            },
            {
                "z": 920.0, "rx_out": 46.5, "ry_front_out": 64.5, "ry_back_out": 68.5,
                "thickness": 5.0, "ang_start_deg": 52.0, "ang_end_deg": 128.0, "n": 2.4,
            },
            {
                "z": 962.0, "rx_out": 49.0, "ry_front_out": 70.5, "ry_back_out": 74.5,
                "thickness": 5.0, "ang_start_deg": 52.0, "ang_end_deg": 128.0, "n": 2.4,
            },
        ]
    )
    apply_material(rear_shield, "shell_pearl", "pelvis_rear_shield")
    parts.append(rear_shield)

    # 6. Lateral brushed titanium pelvic accent caps & hip-yaw socket collars
    for side, tag in ((1, "l"), (-1, "r")):
        lat_cap = (
            bd.Pos(side * 141.5, 0.0, 982.5)
            * bd.Rot(0, 90, 0)
            * bd.Cylinder(12.5, 4.5)
        )
        apply_material(lat_cap, "titanium_accent", f"pelvis_side_cap_{tag}")
        parts.append(lat_cap)

        # Recessed hip-yaw interface collar under hip arch (Z = 964.2..965.4)
        yaw_collar = bd.Pos(side * HIP_X, 0.0, HIP_YAW_Z + 0.8) * (
            bd.Cylinder(30.0, 1.2) - bd.Cylinder(20.0, 2.0)
        )
        apply_material(yaw_collar, "titanium_accent", f"pelvis_hip_collar_{tag}")
        parts.append(yaw_collar)

    # 7. Waist-yaw turret flange on top of pelvis (Z = 1000.6..1003.6)
    waist_flange = bd.Pos(0.0, 0.0, 1002.1) * bd.Cylinder(56.0, 3.0)
    apply_material(waist_flange, "titanium_accent", "pelvis_waist_flange")
    parts.append(waist_flange)

    comp = bd.Compound(children=parts, label="pelvis")
    return comp, pelvis_core


def build_waist_gimbal_parts() -> tuple[bd.Compound, bd.Shape]:
    """Build 2-DoF articulated dark bionic midriff gimbal (Z = 1005.5 to 1058)."""
    parts = []

    # Unified dark bionic waist collar + central pitch actuator drum (fused cleanly!)
    # Outer collar stays strictly <= Z=1017 so upper torso clears at +32 deg pitch!
    waist_collar = loft_stations(
        [
            {"z": 1005.8, "rx": 102.0, "ry_front": 63.0, "ry_back": 66.0, "n": 2.5},
            {"z": 1011.5, "rx": 106.0, "ry_front": 65.0, "ry_back": 68.0, "n": 2.5},
            {"z": 1017.0, "rx": 98.0, "ry_front": 60.0, "ry_back": 63.0, "n": 2.5},
        ]
    )
    pedestal = bd.Pos(0.0, 0.0, 1027.0) * bd.Box(68.0, 38.0, 24.0)
    drum_core = (
        bd.Pos(0.0, 0.0, WAIST_PITCH_Z)
        * bd.Rot(0, 90, 0)
        * bd.Cylinder(20.0, 72.0)
    )
    gimbal_core = waist_collar + pedestal + drum_core
    apply_material(gimbal_core, "actuator_dark", "waist_pitch_gimbal")
    parts.append(gimbal_core)

    # Floating brushed titanium accent ring wrapping collar cleanly (1.5 mm radial gap)
    rib = loft_stations(
        [
            {"z": 1009.5, "rx": 110.5, "ry_front": 69.5, "ry_back": 72.5, "n": 2.5},
            {"z": 1013.5, "rx": 110.5, "ry_front": 69.5, "ry_back": 72.5, "n": 2.5},
        ]
    ) - loft_stations(
        [
            {"z": 1008.5, "rx": 107.8, "ry_front": 66.8, "ry_back": 69.8, "n": 2.5},
            {"z": 1014.5, "rx": 107.8, "ry_front": 66.8, "ry_back": 69.8, "n": 2.5},
        ]
    )
    apply_material(rib, "titanium_accent", "waist_accent_rib")
    parts.append(rib)

    # Brushed titanium end rings on waist pitch drum
    for side, tag in ((1, "l"), (-1, "r")):
        cap = (
            bd.Pos(side * 37.8, 0.0, WAIST_PITCH_Z)
            * bd.Rot(0, 90, 0)
            * bd.Cylinder(17.5, 2.2)
        )
        apply_material(cap, "titanium_accent", f"waist_drum_cap_{tag}")
        parts.append(cap)

    comp = bd.Compound(children=parts, label="waist_gimbal")
    return comp, gimbal_core


def build_upper_torso_parts() -> tuple[bd.Compound, bd.Shape]:
    """Build sculpted athletic upper torso, carapace panels, spine, battery & compute."""
    parts = []

    # 1. Torso lower pitch yoke (straddles waist drum at X = +-44..56, Z_min = 1022 -> clears collar Z=1017!)
    yoke_l = (
        bd.Pos(48.0, 0.0, WAIST_PITCH_Z) * bd.Rot(0, 90, 0) * bd.Cylinder(18.0, 12.0)
        + bd.Pos(48.0, 0.0, 1062.0) * bd.Box(12.0, 34.0, 44.0)
    )
    yoke_r = (
        bd.Pos(-48.0, 0.0, WAIST_PITCH_Z) * bd.Rot(0, 90, 0) * bd.Cylinder(18.0, 12.0)
        + bd.Pos(-48.0, 0.0, 1062.0) * bd.Box(12.0, 34.0, 44.0)
    )

    # 2. Main structural athletic dark graphite torso core (Z = 1078..1446)
    core_outer = loft_stations(
        [
            {"z": 1078.0, "rx": 102.0, "ry_front": 63.0, "ry_back": 66.0, "y_shift": 2.0, "n": 2.5},
            {"z": 1140.0, "rx": 126.0, "ry_front": 79.0, "ry_back": 81.0, "y_shift": 0.0, "n": 2.5},
            {"z": 1202.0, "rx": 145.0, "ry_front": 90.0, "ry_back": 90.0, "y_shift": -2.0, "n": 2.5},
            {"z": 1264.0, "rx": 160.0, "ry_front": 98.0, "ry_back": 95.0, "y_shift": -4.0, "n": 2.5},
            {"z": 1326.0, "rx": 170.0, "ry_front": 100.0, "ry_back": 96.0, "y_shift": -2.0, "n": 2.5},
            {"z": 1388.0, "rx": 162.0, "ry_front": 88.0, "ry_back": 88.0, "y_shift": 2.0, "n": 2.5},
            {"z": 1446.0, "rx": 110.0, "ry_front": 61.0, "ry_back": 63.0, "y_shift": 6.0, "n": 2.4},
        ]
    )

    # Shoulder mounting bosses fused cleanly into torso_core (zero overlap!)
    sh_boss_l = (
        bd.Pos(174.0, ARM_Y, SHOULDER_Z) * bd.Rot(0, 90, 0) * bd.Cylinder(38.0, 24.0)
    )
    sh_boss_r = (
        bd.Pos(-174.0, ARM_Y, SHOULDER_Z) * bd.Rot(0, 90, 0) * bd.Cylinder(38.0, 24.0)
    )

    # Hollow internal bay for 2.3 kWh battery & compute core
    bay_cut = bd.Pos(0.0, 0.0, 1262.0) * bd.Box(156.0, 100.0, 224.0)
    torso_core = (core_outer + yoke_l + yoke_r + sh_boss_l + sh_boss_r) - bay_cut
    apply_material(torso_core, "frame_graphite", "torso_core")
    parts.append(torso_core)

    # 3. Internal 2.3 kWh Battery Pack (sits cleanly inside bay with >= 3 mm air gap)
    batt_body = bd.Pos(0.0, 6.0, 1226.0) * bd.Box(144.0, 72.0, 144.0)
    try:
        batt_body = batt_body.chamfer(4.0, None, batt_body.edges())
    except Exception:
        pass
    apply_material(batt_body, "battery_cell", "battery_pack_2p3kwh")
    parts.append(batt_body)

    for side, tag in ((1, "pos"), (-1, "neg")):
        bus = bd.Pos(side * 42.0, 6.0, 1301.0) * bd.Box(16.0, 54.0, 4.0)
        apply_material(bus, "copper_coil", f"battery_busbar_{tag}")
        parts.append(bus)

    # 4. Internal Dual AI Compute Module + Heatsink
    compute_chassis = bd.Pos(0.0, 2.0, 1340.0) * bd.Box(140.0, 80.0, 54.0)
    try:
        compute_chassis = compute_chassis.chamfer(3.0, None, compute_chassis.edges())
    except Exception:
        pass
    apply_material(compute_chassis, "shell_silver", "ai_compute_module")
    parts.append(compute_chassis)

    # 5. UPPER CHEST / PECTORAL CARAPACE (Pearl ceramic, >= 2.5 mm proud of core_outer)
    chest_upper = loft_shell_stations(
        [
            {
                "z": 1236.0, "rx_out": 168.0, "ry_front_out": 108.0, "ry_back_out": 100.0,
                "thickness": 7.5, "ang_start_deg": -146.0, "ang_end_deg": -34.0,
                "y_shift": -4.0, "n": 2.5,
            },
            {
                "z": 1296.0, "rx_out": 181.0, "ry_front_out": 115.0, "ry_back_out": 105.0,
                "thickness": 8.0, "ang_start_deg": -148.0, "ang_end_deg": -32.0,
                "y_shift": -4.0, "n": 2.5,
            },
            {
                "z": 1356.0, "rx_out": 182.0, "ry_front_out": 112.0, "ry_back_out": 102.0,
                "thickness": 8.0, "ang_start_deg": -146.0, "ang_end_deg": -34.0,
                "y_shift": -1.0, "n": 2.5,
            },
            {
                "z": 1412.0, "rx_out": 158.0, "ry_front_out": 95.0, "ry_back_out": 90.0,
                "thickness": 7.0, "ang_start_deg": -142.0, "ang_end_deg": -38.0,
                "y_shift": 3.0, "n": 2.4,
            },
            {
                "z": 1444.0, "rx_out": 123.0, "ry_front_out": 74.0, "ry_back_out": 74.0,
                "thickness": 6.5, "ang_start_deg": -138.0, "ang_end_deg": -42.0,
                "y_shift": 6.0, "n": 2.4,
            },
        ]
    )
    led_slot = bd.Pos(0.0, -109.0, 1368.0) * bd.Box(68.0, 16.0, 8.0)
    chest_upper = chest_upper - led_slot
    apply_material(chest_upper, "shell_pearl", "chest_upper_carapace")
    parts.append(chest_upper)

    chest_led_bezel = bd.Pos(0.0, -107.0, 1368.0) * bd.Box(64.0, 4.0, 6.0)
    apply_material(chest_led_bezel, "actuator_dark", "chest_status_bezel")
    parts.append(chest_led_bezel)

    chest_led = bd.Pos(0.0, -110.2, 1368.0) * bd.Box(56.0, 1.4, 3.0)
    apply_material(chest_led, "led_cyan", "chest_status_led")
    parts.append(chest_led)

    # 6. LOWER ABDOMINAL CARAPACE
    chest_lower = loft_shell_stations(
        [
            {
                "z": 1094.0, "rx_out": 121.0, "ry_front_out": 79.0, "ry_back_out": 79.0,
                "thickness": 6.5, "ang_start_deg": -136.0, "ang_end_deg": -44.0,
                "y_shift": 1.0, "n": 2.5,
            },
            {
                "z": 1162.0, "rx_out": 146.0, "ry_front_out": 95.0, "ry_back_out": 93.0,
                "thickness": 7.0, "ang_start_deg": -140.0, "ang_end_deg": -40.0,
                "y_shift": -1.0, "n": 2.5,
            },
            {
                "z": 1230.0, "rx_out": 165.0, "ry_front_out": 107.0, "ry_back_out": 99.0,
                "thickness": 7.5, "ang_start_deg": -144.0, "ang_end_deg": -36.0,
                "y_shift": -3.5, "n": 2.5,
            },
        ]
    )
    apply_material(chest_lower, "shell_pearl", "chest_lower_carapace")
    parts.append(chest_lower)

    # 7. SPLIT DORSAL BACKPLATES (clear >= 2.5 mm behind core_outer, framing central spine channel)
    for side, tag, a0, a1 in ((1, "l", 34.0, 77.0), (-1, "r", 103.0, 146.0)):
        back_upper = loft_shell_stations(
            [
                {
                    "z": 1236.0, "rx_out": 168.0, "ry_front_out": 100.0, "ry_back_out": 107.0,
                    "thickness": 7.2, "ang_start_deg": a0, "ang_end_deg": a1,
                    "y_shift": -3.0, "n": 2.5,
                },
                {
                    "z": 1296.0, "rx_out": 182.0, "ry_front_out": 104.0, "ry_back_out": 112.0,
                    "thickness": 7.5, "ang_start_deg": a0, "ang_end_deg": a1,
                    "y_shift": -2.0, "n": 2.5,
                },
                {
                    "z": 1356.0, "rx_out": 183.0, "ry_front_out": 100.0, "ry_back_out": 109.0,
                    "thickness": 7.5, "ang_start_deg": a0, "ang_end_deg": a1,
                    "y_shift": 0.5, "n": 2.5,
                },
                {
                    "z": 1412.0, "rx_out": 160.0, "ry_front_out": 88.0, "ry_back_out": 95.0,
                    "thickness": 6.8, "ang_start_deg": a0 + 2.0, "ang_end_deg": a1 - 2.0,
                    "y_shift": 3.5, "n": 2.4,
                },
                {
                    "z": 1444.0, "rx_out": 124.0, "ry_front_out": 72.0, "ry_back_out": 77.0,
                    "thickness": 6.2, "ang_start_deg": a0 + 4.0, "ang_end_deg": a1 - 4.0,
                    "y_shift": 6.0, "n": 2.4,
                },
            ]
        )
        apply_material(back_upper, "shell_pearl", f"back_upper_panel_{tag}")
        parts.append(back_upper)

        back_lower = loft_shell_stations(
            [
                {
                    "z": 1094.0, "rx_out": 122.0, "ry_front_out": 76.0, "ry_back_out": 81.0,
                    "thickness": 6.5, "ang_start_deg": a0 + 6.0, "ang_end_deg": a1 - 2.0,
                    "y_shift": 1.5, "n": 2.5,
                },
                {
                    "z": 1162.0, "rx_out": 146.0, "ry_front_out": 90.0, "ry_back_out": 95.0,
                    "thickness": 7.0, "ang_start_deg": a0 + 3.0, "ang_end_deg": a1 - 1.0,
                    "y_shift": -0.5, "n": 2.5,
                },
                {
                    "z": 1230.0, "rx_out": 165.0, "ry_front_out": 99.0, "ry_back_out": 105.0,
                    "thickness": 7.2, "ang_start_deg": a0, "ang_end_deg": a1,
                    "y_shift": -2.5, "n": 2.5,
                },
            ]
        )
        apply_material(back_lower, "shell_pearl", f"back_lower_panel_{tag}")
        parts.append(back_lower)

    # 8. Sculpted Brushed Titanium Vertebral Spine Segments (clean >= 2 mm behind spine core)
    spine_stations = [
        (1135.0, 88.0, 26.0, 14.0),
        (1178.0, 93.0, 28.0, 14.0),
        (1222.0, 98.0, 30.0, 14.0),
        (1268.0, 100.0, 32.0, 15.0),
        (1316.0, 102.0, 32.0, 15.0),
        (1364.0, 100.0, 30.0, 14.0),
        (1408.0, 93.0, 26.0, 12.0),
    ]
    for idx, (sz, sy, sw, sh) in enumerate(spine_stations):
        seg = bd.Pos(0.0, sy, sz) * bd.Box(sw, 6.0, sh)
        try:
            seg = seg.chamfer(1.4, None, seg.edges())
        except Exception:
            pass
        apply_material(seg, "titanium_accent", f"spine_vertebra_{idx + 1}")
        parts.append(seg)

    # 9. Neck Base Collar Ring (Z = 1447.2..1453.7)
    neck_socket = bd.Pos(0.0, NECK_Y, 1450.5) * (
        bd.Cylinder(45.0, 6.5) - bd.Cylinder(32.0, 8.0)
    )
    apply_material(neck_socket, "titanium_accent", "torso_neck_collar")
    parts.append(neck_socket)

    # 10. Brushed titanium shoulder bezel rings on outer shoulder bosses (|X| = 186.6..189.0)
    for side, tag in ((1, "l"), (-1, "r")):
        sh_ring = (
            bd.Pos(side * 187.8, ARM_Y, SHOULDER_Z)
            * bd.Rot(0, 90, 0)
            * (bd.Cylinder(36.0, 2.4) - bd.Cylinder(26.0, 3.0))
        )
        apply_material(sh_ring, "titanium_accent", f"torso_shoulder_ring_{tag}")
        parts.append(sh_ring)

    comp = bd.Compound(children=parts, label="upper_torso")
    return comp, torso_core


def build_torso_assembly():
    """Assemble Pelvis -> waist_yaw -> Waist Gimbal -> waist_pitch -> Upper Torso.

    Returns (assembly_compound, pelvis_comp, torso_comp).
    """
    pelvis_comp, _ = build_pelvis_parts()
    waist_comp, _ = build_waist_gimbal_parts()
    torso_comp, _ = build_upper_torso_parts()

    connect_revolute(
        "waist_yaw",
        pelvis_comp,
        waist_comp,
        origin=(0.0, 0.0, WAIST_YAW_Z),
        direction=(0.0, 0.0, 1.0),
        angular_range=RANGES["waist_yaw"],
        angle=0.0,
    )
    connect_revolute(
        "waist_pitch",
        waist_comp,
        torso_comp,
        origin=(0.0, 0.0, WAIST_PITCH_Z),
        direction=(1.0, 0.0, 0.0),
        angular_range=RANGES["waist_pitch"],
        angle=0.0,
    )

    asm = bd.Compound(
        children=[pelvis_comp, waist_comp, torso_comp],
        label="torso_assembly",
    )
    return asm, pelvis_comp, torso_comp


@model
def torso():
    asm, _, _ = build_torso_assembly()
    mechanism_state(asm, "neutral", waist_yaw=0.0, waist_pitch=0.0)
    mechanism_state(asm, "bow", waist_yaw=0.0, waist_pitch=28.0)
    mechanism_state(asm, "twist_left", waist_yaw=32.0, waist_pitch=6.0)
    return asm


if __name__ == "__main__":
    torso()
