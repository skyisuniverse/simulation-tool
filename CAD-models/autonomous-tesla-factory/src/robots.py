"""Autonomous factory robotics fleet: humanoid (Optimus Gen 3) + specialized non-humanoid robots.

Every robot is grounded cleanly with lowest contact at Z = 0, facing +X by default,
with verified zero internal part overlap.
"""

import build123d as bd
from cad import model
from cad.build123d import memo

from lib.dims import AMR_HEIGHT, AMR_LEN, AMR_WID, OPTIMUS_HEIGHT, ROBOT_ARM_BASE_D, ROBOT_ARM_PEDESTAL_H
from lib.materials import (
    aluminum_frame,
    automotive_glass,
    led_cyan,
    lightbar_glow,
    optimus_gold_visor,
    optimus_joint_black,
    optimus_shell_white,
    robot_amber,
    robot_tesla_red,
    structural_steel,
    tesla_red,
    tire_rubber,
    wall_cladding_white,
)


@memo
def build_optimus_gen3(pose="working"):
    """Tesla Optimus Gen 3 Humanoid Robot (1,730 mm tall, feet flat at Z = 0, facing +X)."""
    parts = []
    hip_y = 105.0

    # Feet & Legs (strict non-overlapping Z intervals: foot 0..55, ankle 57..105,
    # shin 107..444, knee R=42 at Z=490 -> 448..532, thigh 536..866)
    for sy, side in ((1.0, "l"), (-1.0, "r")):
        y = sy * hip_y
        foot = optimus_joint_black(bd.Pos(35.0, y, 27.5) * bd.Box(245.0, 98.0, 55.0))
        foot.label = f"foot_{side}"

        ankle = optimus_joint_black(bd.Pos(0, y, 81.0) * bd.Cylinder(38.0, 48.0))
        ankle.label = f"ankle_{side}"

        shin = optimus_shell_white(bd.Pos(0, y, 275.5) * bd.Cylinder(50.0, 337.0))
        shin.label = f"shin_{side}"

        knee = optimus_joint_black(bd.Pos(0, y, 490.0) * (bd.Rot(90, 0, 0) * bd.Cylinder(42.0, 92.0)))
        knee.label = f"knee_{side}"

        thigh = optimus_shell_white(bd.Pos(0, y, 701.0) * bd.Cylinder(62.0, 330.0))
        thigh.label = f"thigh_{side}"
        parts.extend([foot, ankle, shin, knee, thigh])

    # Pelvis Z = 870 .. 980
    pelvis = optimus_joint_black(bd.Pos(0, 0, 925.0) * bd.Box(190.0, 290.0, 110.0))
    pelvis.label = "pelvis"

    # Waist actuator Z = 984 .. 1,074
    waist = optimus_joint_black(bd.Pos(0, 0, 1_029.0) * bd.Cylinder(88.0, 90.0))
    waist.label = "waist"

    # Upper Torso / Chest Battery Pack Z = 1,078 .. 1,450 (X = -115 .. +115, Y = -170 .. +170)
    torso = optimus_shell_white(bd.Pos(0, 0, 1_264.0) * bd.Box(230.0, 340.0, 372.0))
    torso.label = "torso"

    chest_led = led_cyan(bd.Pos(121.0, 0, 1_360.0) * bd.Box(8.0, 110.0, 16.0))
    chest_led.label = "chest_status_led"

    # Neck Z = 1,454 .. 1,520
    neck = optimus_joint_black(bd.Pos(0, 0, 1_487.0) * bd.Cylinder(46.0, 66.0))
    neck.label = "neck"

    # Head Z = 1,524 .. 1,730 (X = -92.5 .. +102.5)
    head_h = OPTIMUS_HEIGHT - 1_524.0
    head = optimus_shell_white(bd.Pos(5.0, 0, 1_524.0 + head_h / 2.0) * bd.Box(195.0, 158.0, head_h))
    head.label = "head"

    # Glossy vision visor cleanly in front of head (X = 104 .. 114, clears 102.5 by 1.5 mm)
    visor = optimus_gold_visor(bd.Pos(109.0, 0, 1_635.0) * bd.Box(10.0, 142.0, 130.0))
    visor.label = "head_visor"

    parts.extend([pelvis, waist, torso, chest_led, neck, head, visor])

    # Shoulders, Arms & 22-DOF Dexterous Hands (all trimmed cleanly from spheres so 0 overlap!)
    sh_y = 228.0  # torso ends at 170; shoulder sphere R=50 spans 178..278 (8 mm clear!)
    sh_z = 1_385.0
    for sy, side in ((1.0, "l"), (-1.0, "r")):
        y = sy * sh_y
        shoulder = optimus_joint_black(bd.Pos(0, y, sh_z) * bd.Sphere(50.0))
        shoulder.label = f"shoulder_{side}"

        if pose == "working":
            # Elbow at (160, y, sh_z - 285): vector from shoulder is (160, 0, -285), dist = 326.8 mm
            elbow = optimus_joint_black(bd.Pos(160.0, y, sh_z - 285.0) * bd.Sphere(36.0))
            raw_u = bd.Pos(80.0, y, sh_z - 142.5) * (bd.Rot(0, -29.3, 0) * bd.Cylinder(40.0, 265.0))
            u_arm = optimus_shell_white(raw_u - shoulder - elbow)

            raw_f = bd.Pos(310.0, y, sh_z - 285.0) * (bd.Rot(0, 90, 0) * bd.Cylinder(34.0, 250.0))
            f_arm = optimus_shell_white(raw_f - elbow)

            hand = optimus_joint_black(bd.Pos(490.0, y, sh_z - 285.0) * bd.Box(105.0, 76.0, 42.0))
        else:
            # Standing straight down: shoulder bottom Z = 1,335; elbow center Z = 1,045 (R=36 -> 1,009..1,081)
            elbow = optimus_joint_black(bd.Pos(0, y, 1_045.0) * bd.Sphere(36.0))
            u_arm = optimus_shell_white(bd.Pos(0, y, 1_208.0) * bd.Cylinder(40.0, 246.0))
            f_arm = optimus_shell_white(bd.Pos(0, y, 882.0) * bd.Cylinder(34.0, 246.0))
            hand = optimus_joint_black(bd.Pos(0, y, 698.0) * bd.Box(48.0, 76.0, 114.0))

        u_arm.label = f"upper_arm_{side}"
        elbow.label = f"elbow_{side}"
        f_arm.label = f"forearm_{side}"
        hand.label = f"hand_{side}"
        parts.extend([shoulder, u_arm, elbow, f_arm, hand])

    return bd.Compound(children=parts, label=f"optimus_gen3_{pose}")


@memo
def build_heavy_robot_arm(tool="gripper", color_scheme="red"):
    """Heavy 6-Axis Industrial Robot Arm (500-1,000 kg payload, 3.4 m reach, base at Z = 0, reaches +X).

    Clean non-overlapping solid links separated at joint drums via exact boolean trims.
    """
    paint = robot_tesla_red if color_scheme == "red" else robot_amber
    parts = []

    # Base plate Z = 0 .. 80
    base = structural_steel(bd.Pos(0, 0, 40.0) * bd.Box(ROBOT_ARM_BASE_D, ROBOT_ARM_BASE_D, 80.0))
    base.label = "base_plate"

    # Pedestal riser Z = 82 .. 850
    ped_h = ROBOT_ARM_PEDESTAL_H - 82.0
    pedestal = structural_steel(bd.Pos(0, 0, 82.0 + ped_h / 2.0) * bd.Cylinder(430.0, ped_h))
    pedestal.label = "pedestal"

    # Rotating waist turret Z = 854 .. 1,354
    turret = paint(bd.Pos(0, 0, 1_104.0) * bd.Cylinder(460.0, 500.0))
    turret.label = "waist_turret"

    # J2 Shoulder Servo Drum centered at (260, 0, 1,680)
    j2_drum = optimus_joint_black(
        bd.Pos(260.0, 0, 1_680.0) * (bd.Rot(90, 0, 0) * bd.Cylinder(230.0, 620.0))
    )
    j2_drum.label = "j2_servo_drum"

    # J3 Elbow Servo Drum centered at (1,120, 0, 3,240)
    elbow = optimus_joint_black(
        bd.Pos(1_120.0, 0, 3_240.0) * (bd.Rot(90, 0, 0) * bd.Cylinder(210.0, 480.0))
    )
    elbow.label = "j3_elbow_drum"

    # Shoulder housing Z = 1,358 .. 1,860, cleanly pocketed for J2 drum
    raw_shoulder = bd.Pos(-80.0, 0, 1_610.0) * bd.Box(780.0, 540.0, 500.0)
    shoulder_box = paint(raw_shoulder - j2_drum)
    shoulder_box.label = "shoulder_housing"

    # Main Lower Boom Arm spanning cleanly between J2 drum and J3 elbow drum
    raw_boom = bd.Pos(690.0, 0, 2_460.0) * (bd.Rot(0, 28.8, 0) * bd.Box(300.0, 280.0, 1_760.0))
    boom = paint(raw_boom - j2_drum - elbow - shoulder_box)
    boom.label = "lower_boom_arm"

    # 3-Axis Wrist Block at (2,840, 0, 3,080)
    wrist = optimus_joint_black(bd.Pos(2_840.0, 0, 3_080.0) * bd.Box(240.0, 240.0, 260.0))
    wrist.label = "wrist_unit"

    # Upper Forearm spanning cleanly from J3 elbow to wrist
    raw_forearm = bd.Pos(1_980.0, 0, 3_160.0) * (bd.Rot(0, 95.3, 0) * bd.Cylinder(145.0, 1_720.0))
    forearm = paint(raw_forearm - elbow - wrist)
    forearm.label = "upper_forearm"

    # Wrist Flange + Swappable End-of-Arm Tooling (EOAT) cleanly attached to wrist +X face (X=2,960)
    if tool == "gripper":
        flange = bd.Pos(3_025.0, 0, 3_080.0) * bd.Box(125.0, 180.0, 180.0)
        bar = bd.Pos(3_155.0, 0, 3_080.0) * bd.Box(135.0, 1_560.0, 130.0)
        cup_l = bd.Pos(3_250.0, 620.0, 3_080.0) * (bd.Rot(0, 90, 0) * bd.Cylinder(95.0, 55.0))
        cup_r = bd.Pos(3_250.0, -620.0, 3_080.0) * (bd.Rot(0, 90, 0) * bd.Cylinder(95.0, 55.0))
        eoat = aluminum_frame(flange + bar + cup_l + cup_r)
        eoat.label = "eoat_panel_gripper"
        parts.append(eoat)
    else:
        flange = bd.Pos(3_015.0, 0, 3_080.0) * bd.Box(105.0, 160.0, 160.0)
        nozzle = bd.Pos(3_180.0, 0, 2_980.0) * (bd.Rot(0, 125, 0) * bd.Cylinder(85.0, 360.0))
        eoat = aluminum_frame((flange + nozzle) - wrist)
        eoat.label = "eoat_laser_head"
        parts.append(eoat)

    parts.extend([base, pedestal, turret, shoulder_box, j2_drum, boom, elbow, forearm, wrist])
    return bd.Compound(children=parts, label=f"heavy_robot_arm_{tool}")


@memo
def build_unboxed_amr():
    """Universal Autonomous Heavy AMR ('Unboxed Carrier', 5,800 x 2,400 x 420 mm).

    Bottom of wheels sits on Z = 0; load-bearing datum lift pucks top out at Z = 500 mm.
    """
    parts = []
    wheel_r = 140.0
    for sx, fx in ((1.0, "f"), (-1.0, "r")):
        for sy, side in ((1.0, "l"), (-1.0, "r")):
            w = tire_rubber(
                bd.Pos(sx * (AMR_LEN / 2.0 - 650.0), sy * (AMR_WID / 2.0 - 280.0), wheel_r)
                * (bd.Rot(90, 0, 0) * bd.Cylinder(wheel_r, 180.0))
            )
            w.label = f"swerve_wheel_{fx}{side}"
            parts.append(w)

    deck = structural_steel(bd.Pos(0, 0, 352.5) * bd.Box(AMR_LEN, AMR_WID, 135.0))
    deck.label = "amr_chassis_deck"

    belly = optimus_joint_black(bd.Pos(0, 0, 210.0) * bd.Box(AMR_LEN - 1_750.0, AMR_WID - 760.0, 140.0))
    belly.label = "amr_battery_drive_core"

    for sx, end in ((1.0, "front"), (-1.0, "rear")):
        bar = led_cyan(bd.Pos(sx * (AMR_LEN / 2.0 + 12.0), 0, 352.5) * bd.Box(20.0, AMR_WID * 0.72, 46.0))
        bar.label = f"amr_lidar_{end}"
        parts.append(bar)

    for sx, fx in ((1.0, "f"), (-1.0, "r")):
        for sy, side in ((1.0, "l"), (-1.0, "r")):
            puck = robot_amber(
                bd.Pos(sx * 1_250.0, sy * 620.0, AMR_HEIGHT + 40.0) * bd.Cylinder(130.0, 76.0)
            )
            puck.label = f"datum_puck_{fx}{side}"
            parts.append(puck)

    parts.extend([deck, belly])
    return bd.Compound(children=parts, label="unboxed_amr")


@memo
def build_optimus_charge_dock():
    """3-Bay Autonomous Optimus Gen 3 Inductive Charging & Tooling Dock (Z = 0 .. 2,260 mm)."""
    parts = []
    base = structural_steel(bd.Pos(0, 0, 25.0) * bd.Box(1_200.0, 3_600.0, 50.0))
    base.label = "dock_base_pad"

    back_wall = wall_cladding_white(bd.Pos(-480.0, 0, 1_104.0) * bd.Box(220.0, 3_600.0, 2_100.0))
    back_wall.label = "dock_power_wall"

    canopy = structural_steel(bd.Pos(0, 0, 2_209.0) * bd.Box(1_200.0, 3_600.0, 102.0))
    canopy.label = "dock_header"

    for idx, y in enumerate((-1_100.0, 0.0, 1_100.0), start=1):
        beacon = led_cyan(bd.Pos(-362.0, y, 1_550.0) * bd.Box(14.0, 320.0, 42.0))
        beacon.label = f"charge_beacon_{idx}"
        parts.append(beacon)

    parts.extend([base, back_wall, canopy])
    return bd.Compound(children=parts, label="optimus_charge_dock")


@memo
def build_tesla_semi_rig():
    """Autonomous Tesla Semi + 53 ft Logistics Trailer (total length 22.3 m, facing +X, Z >= 0)."""
    parts = []
    wheel_r = 520.0
    wheel_w = 310.0

    tr_len = 15_800.0
    tr_wid = 2_580.0
    tr_x0 = -7_900.0
    trailer_box = wall_cladding_white(bd.Pos(tr_x0, 0, 2_675.0) * bd.Box(tr_len, tr_wid, 2_850.0))
    trailer_box.label = "semi_trailer_box"

    for sy, side in ((1.0, "l"), (-1.0, "r")):
        stripe = tesla_red(bd.Pos(tr_x0, sy * (tr_wid / 2.0 + 12.0), 2_680.0) * bd.Box(tr_len * 0.85, 20.0, 320.0))
        stripe.label = f"trailer_stripe_{side}"
        parts.append(stripe)

    tr_frame = structural_steel(bd.Pos(tr_x0, 0, 1_152.5) * bd.Box(tr_len - 400.0, 1_750.0, 185.0))
    tr_frame.label = "trailer_frame"

    cab_pts = [
        (400.0, 1_060.0),
        (6_050.0, 1_060.0),
        (6_450.0, 1_220.0),
        (6_200.0, 1_750.0),
        (4_350.0, 2_380.0),
        (2_850.0, 3_880.0),
        (400.0, 3_880.0),
    ]
    cab_poly = bd.Plane.XZ * bd.Polygon(*cab_pts, align=None)
    cab_body = wall_cladding_white(bd.extrude(cab_poly, 2_500.0 / 2.0, both=True))
    cab_body.label = "semi_tractor_cab"

    # Tractor lower frame Z = 650 .. 1,055 (narrower than wheel track)
    cab_frame = structural_steel(bd.Pos(3_300.0, 0, 852.5) * bd.Box(5_500.0, 1_450.0, 405.0))
    cab_frame.label = "semi_tractor_frame"

    # Windshield cleanly sitting outside sloped cab nose
    ws = automotive_glass(bd.Pos(3_700.0, 0, 3_190.0) * (bd.Rot(0, -45, 0) * bd.Box(40.0, 2_260.0, 1_050.0)))
    ws.label = "semi_windshield"

    hl = lightbar_glow(bd.Pos(6_470.0, 0, 1_360.0) * bd.Box(24.0, 2_180.0, 95.0))
    hl.label = "semi_headlights"

    axle_xs = [-14_400.0, -13_050.0, 1_100.0, 2_450.0, 5_150.0]
    wheel_proto = tire_rubber(bd.Rot(90, 0, 0) * bd.Cylinder(wheel_r, wheel_w))
    for i, ax in enumerate(axle_xs):
        for sy, side in ((1.0, "l"), (-1.0, "r")):
            w = bd.Pos(ax, sy * (2_500.0 / 2.0 - wheel_w / 2.0 - 20.0), wheel_r) * wheel_proto
            w.label = f"semi_wheel_{i}_{side}"
            parts.append(w)

    parts.extend([trailer_box, tr_frame, cab_body, cab_frame, ws, hl])
    return bd.Compound(children=parts, label="tesla_semi_rig")


@model
def optimus_gen3():
    return build_optimus_gen3("working")


@model
def heavy_robot_arm():
    return build_heavy_robot_arm("gripper", "red")


@model
def unboxed_amr():
    return build_unboxed_amr()


@model
def robotics_suite_showcase():
    """Side-by-side comparison of the optimal hybrid robotic workforce."""
    opt_work = bd.Pos(-2_400, -1_200, 0) * build_optimus_gen3("working")
    opt_stand = bd.Pos(-2_400, 900, 0) * build_optimus_gen3("standing")
    dock = bd.Pos(-3_800, -150, 0) * build_optimus_charge_dock()
    arm_red = bd.Pos(600, -3_200, 0) * build_heavy_robot_arm("gripper", "red")
    arm_amb = bd.Pos(600, 3_200, 0) * build_heavy_robot_arm("laser", "amber")
    amr = bd.Pos(2_600, 0, 0) * build_unboxed_amr()
    return bd.Compound(
        children=[opt_work, opt_stand, dock, arm_red, arm_amb, amr],
        label="robotics_suite_showcase",
    )


if __name__ == "__main__":
    robotics_suite_showcase()
