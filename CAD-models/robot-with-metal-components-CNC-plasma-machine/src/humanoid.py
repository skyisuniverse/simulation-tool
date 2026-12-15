"""VULCAN-P1: Full-scale humanoid robot built 100% from CNC plasma-cut structural steel plates.

Every single modeled component is a flat 2D profile extruded to constant mild-steel gauge
(6.0 mm / 1/4" A36 heavy structural steel or 3.0 mm / 11 ga mild steel truss & armor),
assembled purely via self-fixturing tab-and-slot weldments and double-shear actuator-ready
clevis joints — zero milling, turning, 3D printing, castings, or press-brake bends.
Every plate fits within the compact 24"x48" (610x1219 mm) JD's Garage XL CNC Plasma Table.

Kinematics: 30 revolute joints (24 body DOF + 2 coupled 3-finger interdigitating steel grippers),
5 named mechanism states (stand, wave, march, crouch, reach), and 2 motion sequences.

Check: cad model dfm "$ID" --process sheet --material steel --kerf 1.5 --sheet-size 1219x2438
"""

import build123d as bd
from cad import model
from cad.build123d import (
    configuration_sequence,
    free,
    gear_pair,
    link,
    mechanism_state,
)

from arm import (
    X_FINGER_OUTER,
    Z_FINGER_PIVOT,
    build_hand_finger_parts,
    forearm_left,
    forearm_right,
    palm_left,
    palm_right,
    shoulder_yoke_left,
    shoulder_yoke_right,
    upper_arm_left,
    upper_arm_right,
)
from foot import ankle_gimbal, foot_assembly
from head import head_assembly, neck_assembly
from leg import hip_roll_carrier, hip_yaw_clevis, shin_assembly, thigh_assembly
from lib import dims
from pelvis import pelvis_assembly, waist_turntable
from torso import torso_assembly


def _rev(name, parent, child, origin, direction, rng):
    """Attach a revolute joint at world `origin` along `direction` with zero-offset as-built fit."""
    axis = bd.Axis(origin, direction)
    j = bd.RevoluteJoint(name, parent, axis=axis, angular_range=rng)
    bd.RigidJoint(name, child, j.location)
    j.connect_to(child.joints[name], angle=0.0)
    return j


def _assemble_leg(pelvis, prefix, side):
    """Place and kinematically chain one 6-DOF leg under the pelvis."""
    x = side * dims.LEG_X
    shift = bd.Pos(x, 0.0, 0.0)

    hip_yaw = shift * hip_yaw_clevis().shape
    hip_yaw.label = f"{prefix}_hip_yaw_link"
    link(hip_yaw, f"{prefix}_hip_yaw_link")

    hip_roll = shift * hip_roll_carrier().shape
    hip_roll.label = f"{prefix}_hip_roll_link"
    link(hip_roll, f"{prefix}_hip_roll_link")

    thigh = shift * thigh_assembly().shape
    thigh.label = f"{prefix}_thigh_link"
    link(thigh, f"{prefix}_thigh_link")

    shin = shift * shin_assembly().shape
    shin.label = f"{prefix}_shin_link"
    link(shin, f"{prefix}_shin_link")

    ankle = shift * ankle_gimbal().shape
    ankle.label = f"{prefix}_ankle_link"
    link(ankle, f"{prefix}_ankle_link")

    foot = shift * foot_assembly().shape
    foot.label = f"{prefix}_foot_link"
    link(foot, f"{prefix}_foot_link")

    # Right-hand rule axes:
    #   roll_dir: +angle abducts leg outward (+X for left, -X for right)
    roll_dir = (0.0, -side, 0.0)
    _rev(f"{prefix}_hip_yaw",     pelvis,   hip_yaw,  (x, 0.0, dims.Z_HIP_YAW_FACE), (0.0, 0.0, 1.0),  (-30.0, 30.0))
    _rev(f"{prefix}_hip_roll",    hip_yaw,  hip_roll, (x, 0.0, dims.Z_HIP_ROLL),     roll_dir,         (-12.0, 28.0))
    _rev(f"{prefix}_hip_pitch",   hip_roll, thigh,    (x, 0.0, dims.Z_HIP_PITCH),    (-1.0, 0.0, 0.0), (-35.0, 90.0))
    _rev(f"{prefix}_knee",        thigh,    shin,     (x, 0.0, dims.Z_KNEE),         (1.0, 0.0, 0.0),  (0.0, 115.0))
    _rev(f"{prefix}_ankle_pitch", shin,     ankle,    (x, 0.0, dims.Z_ANKLE_PITCH),  (-1.0, 0.0, 0.0), (-35.0, 35.0))
    _rev(f"{prefix}_ankle_roll",  ankle,    foot,     (x, 0.0, dims.Z_ANKLE_ROLL),   roll_dir,         (-18.0, 18.0))

    return [hip_yaw, hip_roll, thigh, shin, ankle, foot]


def _assemble_arm(torso, prefix, side):
    """Place and kinematically chain one 4-DOF arm + 3-finger coupled steel gripper under torso."""
    x = side * dims.SHOULDER_X
    shift = bd.Pos(x, 0.0, 0.0)

    if side > 0:
        sh_shape = shoulder_yoke_left().shape
        ua_shape = upper_arm_left().shape
        fa_shape = forearm_left().shape
        pm_shape = palm_left().shape
    else:
        sh_shape = shoulder_yoke_right().shape
        ua_shape = upper_arm_right().shape
        fa_shape = forearm_right().shape
        pm_shape = palm_right().shape

    sh_yoke = shift * sh_shape
    sh_yoke.label = f"{prefix}_shoulder_yoke_link"
    link(sh_yoke, f"{prefix}_shoulder_yoke_link")

    upper_arm = shift * ua_shape
    upper_arm.label = f"{prefix}_upper_arm_link"
    link(upper_arm, f"{prefix}_upper_arm_link")

    forearm = shift * fa_shape
    forearm.label = f"{prefix}_forearm_link"
    link(forearm, f"{prefix}_forearm_link")

    palm = shift * pm_shape
    palm.label = f"{prefix}_palm_link"
    link(palm, f"{prefix}_palm_link")

    ff_raw, fr_raw, th_raw = build_hand_finger_parts(side)
    f_front = shift * ff_raw
    f_front.label = f"{prefix}_finger_front_link"
    link(f_front, f"{prefix}_finger_front_link")

    f_rear = shift * fr_raw
    f_rear.label = f"{prefix}_finger_rear_link"
    link(f_rear, f"{prefix}_finger_rear_link")

    thumb = shift * th_raw
    thumb.label = f"{prefix}_thumb_link"
    link(thumb, f"{prefix}_thumb_link")

    roll_dir = (0.0, -side, 0.0)
    x_sh_pitch = side * dims.TORSO_SHOULDER_MOUNT_X
    _rev(f"{prefix}_shoulder_pitch", torso,     sh_yoke,   (x_sh_pitch, 0.0, dims.Z_SHOULDER_PITCH), (-1.0, 0.0, 0.0), (-55.0, 170.0))
    _rev(f"{prefix}_shoulder_roll",  sh_yoke,   upper_arm, (x,          0.0, dims.Z_SHOULDER_ROLL),  roll_dir,         (0.0, 130.0))
    _rev(f"{prefix}_elbow",          upper_arm, forearm,   (x,          0.0, dims.Z_ELBOW),          (-1.0, 0.0, 0.0), (0.0, 125.0))
    _rev(f"{prefix}_wrist_roll",     forearm,   palm,      (x,          0.0, dims.Z_WRIST),          (0.0, 0.0, 1.0),  (-180.0, 180.0))

    # 3 interdigitating steel gripper fingers: +angle curls inward toward palm center
    xf = x + side * X_FINGER_OUTER
    xt = x - side * X_FINGER_OUTER
    _rev(f"{prefix}_finger_front", palm, f_front, (xf, -7.0, Z_FINGER_PIVOT), (0.0,  side, 0.0), (-25.0, 32.0))
    _rev(f"{prefix}_finger_rear",  palm, f_rear,  (xf,  7.0, Z_FINGER_PIVOT), (0.0,  side, 0.0), (-25.0, 32.0))
    _rev(f"{prefix}_thumb",        palm, thumb,   (xt,  0.0, Z_FINGER_PIVOT), (0.0, -side, 0.0), (-25.0, 32.0))

    return [sh_yoke, upper_arm, forearm, palm, f_front, f_rear, thumb]


@model
def vulcan_p1_humanoid():
    """Complete articulated VULCAN-P1 CNC plasma-cut steel humanoid robot."""
    # Root link: pelvis chassis (floating base for bipedal simulation)
    pelvis = pelvis_assembly().shape
    pelvis.label = "pelvis_link"
    link(pelvis, "pelvis_link")

    # Upper core chain: pelvis -> waist -> torso -> neck -> head
    waist = waist_turntable().shape
    waist.label = "waist_link"
    link(waist, "waist_link")

    torso = torso_assembly().shape
    torso.label = "torso_link"
    link(torso, "torso_link")

    neck = neck_assembly().shape
    neck.label = "neck_link"
    link(neck, "neck_link")

    head = head_assembly().shape
    head.label = "head_link"
    link(head, "head_link")

    _rev("waist_yaw",   pelvis, waist, (0.0, 0.0,         dims.Z_WAIST_YAW),   (0.0, 0.0, 1.0), (-45.0, 45.0))
    _rev("waist_pitch", waist,  torso, (0.0, 0.0,         dims.Z_WAIST_PITCH), (1.0, 0.0, 0.0), (-15.0, 40.0))
    _rev("neck_yaw",    torso,  neck,  (0.0, dims.NECK_Y, dims.Z_NECK_YAW),    (0.0, 0.0, 1.0), (-60.0, 60.0))
    _rev("neck_pitch",  neck,   head,  (0.0, dims.NECK_Y, dims.Z_NECK_PITCH),  (1.0, 0.0, 0.0), (-20.0, 30.0))

    # Limbs (left = +X, right = -X)
    left_leg_links = _assemble_leg(pelvis, "l", 1.0)
    right_leg_links = _assemble_leg(pelvis, "r", -1.0)
    left_arm_links = _assemble_arm(torso, "l", 1.0)
    right_arm_links = _assemble_arm(torso, "r", -1.0)

    all_links = [
        pelvis,
        waist,
        torso,
        neck,
        head,
        *left_leg_links,
        *right_leg_links,
        *left_arm_links,
        *right_arm_links,
    ]
    robot = bd.Compound(children=all_links, label="vulcan_p1_humanoid")
    free(robot)

    # Couple each 3-finger hand into one smooth gripper control (-0.8 open -> 0 neutral -> +1.0 pinch)
    gear_pair(robot, "l_grip", l_finger_front=30.0, l_finger_rear=30.0, l_thumb=30.0)
    gear_pair(robot, "r_grip", r_finger_front=30.0, r_finger_rear=30.0, r_thumb=30.0)

    # --- Named Mechanism States ---
    mechanism_state(robot, "stand")
    mechanism_state(
        robot,
        "wave",
        waist_yaw=-10.0,
        neck_yaw=-12.0,
        neck_pitch=-6.0,
        r_shoulder_pitch=125.0,
        r_shoulder_roll=35.0,
        r_elbow=70.0,
        r_wrist_roll=25.0,
        r_grip=-0.65,
        l_shoulder_pitch=12.0,
        l_shoulder_roll=8.0,
        l_elbow=25.0,
        l_grip=0.3,
    )
    mechanism_state(
        robot,
        "march",
        waist_yaw=10.0,
        waist_pitch=6.0,
        l_hip_pitch=34.0,
        l_knee=42.0,
        l_ankle_pitch=8.0,
        r_hip_pitch=-22.0,
        r_knee=28.0,
        r_ankle_pitch=-6.0,
        r_shoulder_pitch=38.0,
        r_shoulder_roll=10.0,
        r_elbow=55.0,
        l_shoulder_pitch=-24.0,
        l_shoulder_roll=10.0,
        l_elbow=30.0,
    )
    mechanism_state(
        robot,
        "crouch",
        waist_pitch=16.0,
        neck_pitch=-12.0,
        l_hip_pitch=48.0,
        l_knee=84.0,
        l_ankle_pitch=32.0,
        r_hip_pitch=48.0,
        r_knee=84.0,
        r_ankle_pitch=32.0,
        l_shoulder_pitch=45.0,
        l_shoulder_roll=12.0,
        l_elbow=65.0,
        r_shoulder_pitch=45.0,
        r_shoulder_roll=12.0,
        r_elbow=65.0,
        l_grip=0.5,
        r_grip=0.5,
    )
    mechanism_state(
        robot,
        "reach",
        waist_pitch=10.0,
        neck_pitch=8.0,
        l_shoulder_pitch=78.0,
        l_shoulder_roll=6.0,
        l_elbow=22.0,
        l_grip=-0.75,
        r_shoulder_pitch=78.0,
        r_shoulder_roll=6.0,
        r_elbow=22.0,
        r_grip=-0.75,
    )

    # --- Configuration Sequences (playable motions in CAD Viewer & GLB) ---
    configuration_sequence(
        robot,
        "greet_wave",
        [
            (0.0, "stand"),
            (1.4, "wave"),
            (2.0, {
                "waist_yaw": -10.0, "neck_yaw": -12.0, "neck_pitch": -6.0,
                "r_shoulder_pitch": 125.0, "r_shoulder_roll": 48.0, "r_elbow": 88.0,
                "r_wrist_roll": -15.0, "r_grip": -0.65,
                "l_shoulder_pitch": 12.0, "l_shoulder_roll": 8.0, "l_elbow": 25.0, "l_grip": 0.3,
            }),
            (2.6, "wave"),
            (3.2, {
                "waist_yaw": -10.0, "neck_yaw": -12.0, "neck_pitch": -6.0,
                "r_shoulder_pitch": 125.0, "r_shoulder_roll": 48.0, "r_elbow": 88.0,
                "r_wrist_roll": -15.0, "r_grip": -0.65,
                "l_shoulder_pitch": 12.0, "l_shoulder_roll": 8.0, "l_elbow": 25.0, "l_grip": 0.3,
            }),
            (4.6, "stand"),
        ],
    )
    configuration_sequence(
        robot,
        "stride_cycle",
        [
            (0.0, "stand"),
            (1.2, "march"),
            (2.4, {
                "waist_yaw": -10.0, "waist_pitch": 6.0,
                "r_hip_pitch": 34.0, "r_knee": 42.0, "r_ankle_pitch": 8.0,
                "l_hip_pitch": -22.0, "l_knee": 28.0, "l_ankle_pitch": -6.0,
                "l_shoulder_pitch": 38.0, "l_shoulder_roll": 10.0, "l_elbow": 55.0,
                "r_shoulder_pitch": -24.0, "r_shoulder_roll": 10.0, "r_elbow": 30.0,
            }),
            (3.6, "crouch"),
            (5.0, "stand"),
        ],
    )

    return robot


if __name__ == "__main__":
    vulcan_p1_humanoid()
