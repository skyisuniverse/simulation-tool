"""Autonomous Humanoid Robot Fleet (AGRO-H1), Overhead-Stabilized Vertical Servicing Lifts
(SkyLift-V5), and Cold-Chain Produce Tote AMRs (CrateBot-C2).
"""

import build123d as bd
from bd_materials import plastics
from cad import model
from cad.build123d import materials as cad_mat

import spec


def _box_between(x0, x1, y0, y1, z0, z1):
    return bd.Pos((x0 + x1) / 2.0, (y0 + y1) / 2.0, (z0 + z1) / 2.0) * bd.Box(
        x1 - x0, y1 - y0, z1 - z0
    )


def build_humanoid_robot(pose="tending"):
    """AGRO-H1 IP66 Agricultural Humanoid Robot (1,720 mm tall, facing +Y by default).

    Local frame: Z=0 is bottom of feet; robot faces +Y (forward), +X is robot's right.
    Poses:
      - 'tending': arms raised forward toward crop canopy (~1,280 mm height)
      - 'docked':  arms neatly at sides in charging stance
    """
    parts = []
    white_shell = plastics.abs_()
    teal_trim = cad_mat.anodized("teal")
    joint_mat = cad_mat.powder_coat("RAL7016", finish="satin")
    visor_mat = plastics.pc()
    visor_mat.pbr = visor_mat.pbr.override(roughness=0.06, metalness=0.2)
    cyan_mat = plastics.pc()
    cyan_mat.pbr = cyan_mat.pbr.override(emissive=spec.COL_CYAN_ACCENT, emissive_intensity=1.6)

    # Legs & Feet (centered at X = +-135 mm, clean 2 mm mechanical joint clearances)
    for tag, lx in (("l", -135.0), ("r", 135.0)):
        foot = _box_between(lx - 55.0, lx + 55.0, -70.0, 145.0, 0.0, 62.0)
        ankle = bd.Pos(lx, 0.0, 105.0) * bd.Sphere(radius=40.0)
        shin = bd.Pos(lx, 0.0, 300.0) * bd.Cylinder(radius=52.0, height=304.0)
        knee = bd.Pos(lx, 6.0, 505.0) * bd.Sphere(radius=50.0)
        thigh = bd.Pos(lx, 0.0, 725.0) * bd.Cylinder(radius=64.0, height=334.0)

        spec.apply_look(foot, f"foot_{tag}", spec.COL_ROBOT_JOINT, joint_mat)
        spec.apply_look(ankle, f"ankle_{tag}", spec.COL_ROBOT_JOINT, joint_mat)
        spec.apply_look(shin, f"shin_{tag}", spec.COL_ROBOT_WHITE, white_shell)
        spec.apply_look(knee, f"knee_{tag}", spec.COL_ROBOT_TEAL, teal_trim)
        spec.apply_look(thigh, f"thigh_{tag}", spec.COL_ROBOT_WHITE, white_shell)
        parts.extend([foot, ankle, shin, knee, thigh])

    # Pelvis & Waist Actuator
    pelvis = _box_between(-195.0, 195.0, -105.0, 105.0, 895.0, 1020.0)
    waist = bd.Pos(0.0, 0.0, 1065.0) * bd.Cylinder(radius=95.0, height=90.0)
    spec.apply_look(pelvis, "pelvis", spec.COL_ROBOT_JOINT, joint_mat)
    spec.apply_look(waist, "waist_actuator", spec.COL_ROBOT_TEAL, teal_trim)
    parts.extend([pelvis, waist])

    # Sculpted Chest Torso & Hot-Swap Rear Solid-State Battery Pack
    torso = _box_between(-215.0, 215.0, -120.0, 125.0, 1110.0, 1465.0)
    chest_plate = _box_between(-150.0, 150.0, 125.0, 148.0, 1210.0, 1410.0)
    battery_pack = _box_between(-155.0, 155.0, -230.0, -120.0, 1140.0, 1430.0)
    spec.apply_look(torso, "torso_chassis", spec.COL_ROBOT_WHITE, white_shell)
    spec.apply_look(chest_plate, "chest_teal_badge", spec.COL_ROBOT_TEAL, teal_trim)
    spec.apply_look(battery_pack, "hotswap_battery_pack", spec.COL_ROBOT_JOINT, joint_mat)
    parts.extend([torso, chest_plate, battery_pack])

    # Neck & Curved Sensor Visor Head (Z = 1465 .. 1720)
    neck = bd.Pos(0.0, 0.0, 1505.0) * bd.Cylinder(radius=48.0, height=80.0)
    head = _box_between(-92.0, 92.0, -105.0, 95.0, 1545.0, 1720.0)
    visor = _box_between(-86.0, 86.0, 95.0, 118.0, 1585.0, 1690.0)
    sensor_bar = _box_between(-62.0, 62.0, 118.0, 126.0, 1628.0, 1648.0)

    spec.apply_look(neck, "neck", spec.COL_ROBOT_JOINT, joint_mat)
    spec.apply_look(head, "head_shell", spec.COL_ROBOT_WHITE, white_shell)
    spec.apply_look(visor, "sensor_visor", spec.COL_ROBOT_VISOR, visor_mat)
    spec.apply_look(sensor_bar, "multispectral_bar", spec.COL_CYAN_ACCENT, cyan_mat)
    parts.extend([neck, head, visor, sensor_bar])

    # Dual 7-DOF Dexterous Arms + Tactile Hands (clean mechanical joint spacing)
    for tag, sx in (("l", -274.0), ("r", 274.0)):
        shoulder = bd.Pos(sx, 0.0, 1410.0) * bd.Sphere(radius=54.0)
        spec.apply_look(shoulder, f"shoulder_{tag}", spec.COL_ROBOT_TEAL, teal_trim)
        parts.append(shoulder)

        if pose == "tending":
            # Upper arm axis from shoulder (0, 1410) -> elbow (+168, 1180): dist=284.8mm, rotX=+36.1 deg
            upper_arm = (
                bd.Pos(sx, 84.0, 1295.0)
                * bd.Rot(36.1, 0, 0)
                * bd.Cylinder(radius=40.0, height=176.0)
            )
            elbow = bd.Pos(sx, 168.0, 1180.0) * bd.Sphere(radius=40.0)
            # Forearm axis from elbow (+168, 1180) -> wrist (+466, 1255): dist=307.3mm, rotX=-75.9 deg
            forearm = (
                bd.Pos(sx, 317.0, 1217.5)
                * bd.Rot(-75.9, 0, 0)
                * bd.Cylinder(radius=34.0, height=206.0)
            )
            hand = _box_between(sx - 34.0, sx + 34.0, 466.0, 586.0, 1215.0, 1295.0)
        else:
            # Docked neutral stance
            upper_arm = bd.Pos(sx, 0.0, 1245.0) * bd.Cylinder(radius=42.0, height=216.0)
            elbow = bd.Pos(sx, 0.0, 1090.0) * bd.Sphere(radius=40.0)
            forearm = bd.Pos(sx, 10.0, 935.0) * bd.Cylinder(radius=36.0, height=224.0)
            hand = _box_between(sx - 32.0, sx + 32.0, -25.0, 55.0, 710.0, 815.0)

        spec.apply_look(upper_arm, f"upper_arm_{tag}", spec.COL_ROBOT_WHITE, white_shell)
        spec.apply_look(elbow, f"elbow_{tag}", spec.COL_ROBOT_JOINT, joint_mat)
        spec.apply_look(forearm, f"forearm_{tag}", spec.COL_ROBOT_WHITE, white_shell)
        spec.apply_look(hand, f"tactile_hand_{tag}", spec.COL_ROBOT_TEAL, teal_trim)
        parts.extend([upper_arm, elbow, forearm, hand])

    return bd.Compound(children=parts, label=f"agro_h1_{pose}")


def build_skylift_v5(deck_elevation_z=1800.0):
    """SkyLift-V5 Rail-Guided & Overhead-Stabilized Vertical Servicing Lift for Humanoids.

    Rides on floor guide tracks (Z = 25 mm) and engages overhead aisle rails (Z = 5880 mm).
    Local frame: X along aisle travel, Y across aisle (fits inside 2,300 mm aisle with wide clearance).
    """
    parts = []
    slate_mat = cad_mat.powder_coat("RAL7016", finish="satin")
    yellow_mat = cad_mat.powder_coat("yellow", finish="satin")
    alum = cad_mat.anodized("silver")

    # Mobile rail bogie chassis cleanly above wheels (Z in [128, 255])
    bogie = _box_between(-600.0, 600.0, -520.0, 520.0, 128.0, 255.0)
    spec.apply_look(bogie, "lift_bogie_chassis", spec.COL_LIFT_SLATE, slate_mat)
    parts.append(bogie)

    # 4 flanged steel guide wheels sitting on top of floor track (Z = 25..125 mm)
    for wx in (-420.0, 420.0):
        for wy in (-spec.LIFT_TRACK_HALF_GAUGE, spec.LIFT_TRACK_HALF_GAUGE):
            wheel = bd.Pos(wx, wy, 75.0) * bd.Rot(90, 0, 0) * bd.Cylinder(radius=50.0, height=48.0)
            spec.apply_look(wheel, f"lift_wheel_{int(wx)}_{int(wy)}", spec.COL_STEEL_DARK)
            parts.append(wheel)

    # Twin vertical mast columns at X = -470 mm cleanly between bogie (255) and overhead guide (5788)
    for tag, my in (("s", -220.0), ("n", 220.0)):
        mast = _box_between(-530.0, -410.0, my - 45.0, my + 45.0, 257.0, spec.OVERHEAD_RAIL_Z - 92.0)
        spec.apply_look(mast, f"lift_mast_{tag}", spec.COL_ALUM_FRAME, alum)
        parts.append(mast)

    # Overhead rail engagement stabilizer carriage at Z = 5790 .. 5880
    top_truck = _box_between(-580.0, -360.0, -290.0, 290.0, spec.OVERHEAD_RAIL_Z - 90.0, spec.OVERHEAD_RAIL_Z)
    spec.apply_look(top_truck, "lift_overhead_guide", spec.COL_LIFT_YELLOW, yellow_mat)
    parts.append(top_truck)

    # Elevating humanoid standing deck at Z = deck_elevation_z (thickness 80 mm: [z-80, z])
    deck = _box_between(-400.0, 560.0, -480.0, 480.0, deck_elevation_z - 80.0, deck_elevation_z)
    spec.apply_look(deck, "lift_work_deck", spec.COL_LIFT_SLATE, slate_mat)
    parts.append(deck)

    # High-visibility safety edge rail & front chilled harvest tote cradle
    rear_rail = _box_between(-400.0, -355.0, -480.0, 480.0, deck_elevation_z + 2.0, deck_elevation_z + 920.0)
    side_bumper_s = _box_between(-352.0, 560.0, -480.0, -445.0, deck_elevation_z + 2.0, deck_elevation_z + 110.0)
    side_bumper_n = _box_between(-352.0, 560.0, 445.0, 480.0, deck_elevation_z + 2.0, deck_elevation_z + 110.0)
    cradle_tote = _box_between(260.0, 540.0, -280.0, 280.0, deck_elevation_z + 2.0, deck_elevation_z + 290.0)

    spec.apply_look(rear_rail, "lift_safety_guard", spec.COL_LIFT_YELLOW, yellow_mat)
    spec.apply_look(side_bumper_s, "lift_toe_guard_s", spec.COL_LIFT_YELLOW, yellow_mat)
    spec.apply_look(side_bumper_n, "lift_toe_guard_n", spec.COL_LIFT_YELLOW, yellow_mat)
    spec.apply_look(cradle_tote, "lift_harvest_tote", spec.COL_TOTE_GREEN)
    parts.extend([rear_rail, side_bumper_s, side_bumper_n, cradle_tote])

    return bd.Compound(children=parts, label="skylift_v5")


@model
def agro_h1_humanoid():
    """Standalone AGRO-H1 Agricultural Humanoid Robot."""
    return build_humanoid_robot(pose="tending")


@model
def cratebot_amr():
    """CrateBot-C2 Autonomous Cold-Chain Produce Tote Shuttle AMR."""
    parts = []
    white_mat = plastics.abs_()
    dark_mat = cad_mat.powder_coat("RAL7016", finish="satin")
    cyan_mat = plastics.pc()
    cyan_mat.pbr = cyan_mat.pbr.override(emissive=spec.COL_CYAN_ACCENT, emissive_intensity=1.5)

    # Low-profile omnidirectional AMR chassis cleanly above wheels (Z in [114, 290])
    base = _box_between(-460.0, 460.0, -320.0, 320.0, 114.0, 290.0)
    spec.apply_look(base, "amr_chassis", spec.COL_ROBOT_WHITE, white_mat)
    parts.append(base)

    # 4 slim external cyan LiDAR bezel strips cleanly mounted outside chassis walls
    lidar_bars = [
        ("amr_lidar_f", _box_between(462.0, 476.0, -310.0, 310.0, 165.0, 200.0)),
        ("amr_lidar_b", _box_between(-476.0, -462.0, -310.0, 310.0, 165.0, 200.0)),
        ("amr_lidar_s", _box_between(-455.0, 455.0, -334.0, -322.0, 165.0, 200.0)),
        ("amr_lidar_n", _box_between(-455.0, 455.0, 322.0, 334.0, 165.0, 200.0)),
    ]
    for lname, lbar in lidar_bars:
        spec.apply_look(lbar, lname, spec.COL_CYAN_ACCENT, cyan_mat)
        parts.append(lbar)

    # 4 omnidirectional drive wheels (Z = 0..110 mm)
    for wx in (-320.0, 320.0):
        for wy in (-260.0, 260.0):
            wheel = bd.Pos(wx, wy, 55.0) * bd.Rot(90, 0, 0) * bd.Cylinder(radius=55.0, height=52.0)
            spec.apply_look(wheel, f"amr_wheel_{int(wx)}_{int(wy)}", spec.COL_STEEL_DARK, dark_mat)
            parts.append(wheel)

    # Two stacked insulated smart harvest crates filled with produce
    crate1 = _box_between(-380.0, 380.0, -250.0, 250.0, 290.0, 560.0)
    crate2 = _box_between(-380.0, 380.0, -250.0, 250.0, 565.0, 835.0)
    produce_top = _box_between(-340.0, 340.0, -210.0, 210.0, 835.0, 885.0)
    spec.apply_look(crate1, "harvest_crate_lower", spec.COL_TOTE_GREEN)
    spec.apply_look(crate2, "harvest_crate_upper", spec.COL_TOTE_GREEN)
    spec.apply_look(produce_top, "harvested_produce", spec.COL_LEAF_FRESH)
    parts.extend([crate1, crate2, produce_top])

    return bd.Compound(children=parts, label="cratebot_amr")


@model
def robot_fleet_deployed():
    """All 4 AGRO-H1 humanoids, 4 SkyLift-V5 lifts, and 2 CrateBot-C2 AMRs positioned across the facility."""
    h_tend = build_humanoid_robot(pose="tending")
    h_dock = build_humanoid_robot(pose="docked")
    amr = cratebot_amr().shape

    children = []

    # 1. Aisle 1 (Y = -5700), Zone A (X = -5500): SkyLift-V5 elevated to Z=2100 with Humanoid #1 tending South towers
    lift1 = bd.Pos(-5500.0, spec.Y_AISLES[0], 0.0) * build_skylift_v5(deck_elevation_z=2100.0)
    lift1.label = "skylift_aisle_1"
    r1 = bd.Pos(-5550.0, spec.Y_AISLES[0] - 40.0, 2100.0) * bd.Rot(0, 0, 180.0) * h_tend
    r1.label = "agro_h1_01_zone_a"
    children.extend([lift1, r1])

    # 2. Aisle 2 (Y = -1900), Zone B (X = +2200): SkyLift-V5 elevated to Z=1350 with Humanoid #2 picking strawberries
    lift2 = bd.Pos(2200.0, spec.Y_AISLES[1], 0.0) * build_skylift_v5(deck_elevation_z=1350.0)
    lift2.label = "skylift_aisle_2"
    r2 = bd.Pos(2150.0, spec.Y_AISLES[1] + 40.0, 1350.0) * h_tend
    r2.label = "agro_h1_02_zone_b"
    children.extend([lift2, r2])

    # 3. Aisle 3 (Y = +1900), Zone C (X = +10600): Ground-level Humanoid #3 tending tomato vines + parked lift + AMR
    lift3 = bd.Pos(13600.0, spec.Y_AISLES[2], 0.0) * build_skylift_v5(deck_elevation_z=380.0)
    lift3.label = "skylift_aisle_3"
    r3 = bd.Pos(10600.0, spec.Y_AISLES[2] - 180.0, 0.0) * bd.Rot(0, 0, 180.0) * h_tend
    r3.label = "agro_h1_03_zone_c"
    amr1 = bd.Pos(9200.0, spec.Y_AISLES[2] + 350.0, 0.0) * amr
    amr1.label = "cratebot_amr_01"
    children.extend([lift3, r3, amr1])

    # 4. Aisle 4 (Y = +5700): Standby SkyLift-V5 + CrateBot AMR ferrying harvest toward Zone 0
    lift4 = bd.Pos(-2800.0, spec.Y_AISLES[3], 0.0) * build_skylift_v5(deck_elevation_z=380.0)
    lift4.label = "skylift_aisle_4"
    amr2 = bd.Pos(-8600.0, spec.Y_AISLES[3], 0.0) * amr
    amr2.label = "cratebot_amr_02"
    children.extend([lift4, amr2])

    # 5. Zone 0 Docking Bay 1 (X = -12800, Y = +8250): Humanoid #4 charging & battery-swapping
    r4 = bd.Pos(-12800.0, 8250.0, 45.0) * bd.Rot(0, 0, 180.0) * h_dock
    r4.label = "agro_h1_04_docked"
    children.append(r4)

    return bd.Compound(children=children, label="robot_fleet_deployed")


if __name__ == "__main__":
    agro_h1_humanoid()
    cratebot_amr()
    robot_fleet_deployed()
