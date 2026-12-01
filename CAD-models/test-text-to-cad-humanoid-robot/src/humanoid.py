"""Full next-generation humanoid robot assembly (Optimus Gen 2/3 & Figure 02/03 class).

Specifications:
- Height: 1730 mm (5'8"), soles flat at Z = 0.0 mm, facing -Y (--camera front)
- Kinematics: 58 revolute joints (30 independent body DoFs + 2 coupled 14-joint
  5-finger dexterous hands via `l_hand_grip` and `r_hand_grip`)
- Features:
  * Sculpted satin pearl-ceramic automotive outer fairings over dark graphite frame
  * Smoked obsidian curved visor with recessed stereo RGB vision suite & status bar
  * Internal 2.3 kWh battery pack & dual AI compute modules inside torso bay
  * Exposed brushed titanium harmonic-drive rings & vertebral spine accents
  * Embedded palm cameras & soft elastomer tactile fingertip pads
  * Twin rear chrome linear ankle actuators & split-toe feet with inductive charge coils

Run: cad run src/humanoid.py
"""

import build123d as bd
from cad import model
from cad.build123d import (
    configuration_sequence,
    frame,
    free,
    limits,
    mechanism_state,
)

from arm import build_arm_assembly
from geometry_utils import connect_revolute
from head import build_head_neck_assembly
from leg import build_leg_assembly
from specs import (
    ARM_Y,
    FOOT_SOLE_Z,
    HEAD_TOP_Z,
    HIP_X,
    HIP_YAW_Z,
    NECK_Y,
    NECK_YAW_Z,
    RANGES,
    SHOULDER_PITCH_X,
    SHOULDER_Z,
)
from torso import build_torso_assembly


def _apply_joint_limits(root: bd.Compound):
    """Declare realistic electric actuator torque (N*m) and speed (rad/s) limits."""
    drive_specs = {
        "neck_yaw": (12.0, 5.0),
        "neck_pitch": (12.0, 5.0),
        "waist_yaw": (120.0, 4.0),
        "waist_pitch": (160.0, 3.5),
        "shoulder_pitch": (90.0, 6.0),
        "shoulder_roll": (90.0, 6.0),
        "shoulder_yaw": (45.0, 7.0),
        "elbow_pitch": (65.0, 7.5),
        "forearm_roll": (25.0, 9.0),
        "wrist_pitch": (20.0, 9.0),
        "hip_yaw": (120.0, 5.5),
        "hip_roll": (160.0, 5.5),
        "hip_pitch": (220.0, 6.5),
        "knee_pitch": (240.0, 7.0),
        "ankle_pitch": (110.0, 6.5),
        "ankle_roll": (60.0, 6.0),
        "toe_pitch": (25.0, 8.0),
    }
    for base_name, (effort, vel) in drive_specs.items():
        if base_name in ("neck_yaw", "neck_pitch", "waist_yaw", "waist_pitch"):
            limits(root, base_name, effort=effort, velocity=vel)
        else:
            for pfx in ("l_", "r_"):
                limits(root, f"{pfx}{base_name}", effort=effort, velocity=vel)


def _add_poses_and_motions(robot: bd.Compound):
    """Define expressive named mechanism states and smooth viewer motions."""
    # 1. Named Mechanism States
    mechanism_state(robot, "stand")

    ready = dict(
        neck_yaw=6.0,
        neck_pitch=2.0,
        l_shoulder_roll=5.0,
        r_shoulder_roll=5.0,
        l_elbow_pitch=12.0,
        r_elbow_pitch=12.0,
        l_hand_grip=0.22,
        r_hand_grip=0.22,
    )
    mechanism_state(robot, "ready", **ready)

    wave_mid = dict(
        neck_yaw=-10.0,
        neck_pitch=-4.0,
        waist_yaw=-6.0,
        r_shoulder_pitch=118.0,
        r_shoulder_roll=26.0,
        r_shoulder_yaw=-12.0,
        r_elbow_pitch=92.0,
        r_forearm_roll=85.0,
        r_wrist_pitch=0.0,
        r_hand_grip=0.06,
        l_shoulder_roll=8.0,
        l_elbow_pitch=18.0,
        l_hand_grip=0.28,
    )
    mechanism_state(robot, "wave", **wave_mid)

    walk_left = dict(
        neck_yaw=4.0,
        waist_yaw=-7.0,
        waist_pitch=4.0,
        l_hip_pitch=24.0,
        l_knee_pitch=20.0,
        l_ankle_pitch=6.0,
        r_hip_pitch=-16.0,
        r_knee_pitch=30.0,
        r_ankle_pitch=-14.0,
        r_toe_pitch=22.0,
        r_shoulder_pitch=22.0,
        r_shoulder_roll=6.0,
        r_elbow_pitch=26.0,
        l_shoulder_pitch=-14.0,
        l_shoulder_roll=6.0,
        l_elbow_pitch=16.0,
        l_hand_grip=0.28,
        r_hand_grip=0.28,
    )
    mechanism_state(robot, "walk_stride", **walk_left)

    walk_right = dict(
        neck_yaw=-4.0,
        waist_yaw=7.0,
        waist_pitch=4.0,
        r_hip_pitch=24.0,
        r_knee_pitch=20.0,
        r_ankle_pitch=6.0,
        l_hip_pitch=-16.0,
        l_knee_pitch=30.0,
        l_ankle_pitch=-14.0,
        l_toe_pitch=22.0,
        l_shoulder_pitch=22.0,
        l_shoulder_roll=6.0,
        l_elbow_pitch=26.0,
        r_shoulder_pitch=-14.0,
        r_shoulder_roll=6.0,
        r_elbow_pitch=16.0,
        l_hand_grip=0.28,
        r_hand_grip=0.28,
    )

    inspect_pose = dict(
        neck_pitch=16.0,
        waist_pitch=6.0,
        l_shoulder_pitch=42.0,
        r_shoulder_pitch=42.0,
        l_shoulder_roll=12.0,
        r_shoulder_roll=12.0,
        l_shoulder_yaw=-14.0,
        r_shoulder_yaw=-14.0,
        l_elbow_pitch=72.0,
        r_elbow_pitch=72.0,
        l_forearm_roll=35.0,
        r_forearm_roll=35.0,
        l_wrist_pitch=-8.0,
        r_wrist_pitch=-8.0,
        l_hand_grip=0.82,
        r_hand_grip=0.82,
        l_hip_pitch=12.0,
        r_hip_pitch=12.0,
        l_knee_pitch=24.0,
        r_knee_pitch=24.0,
        l_ankle_pitch=12.0,
        r_ankle_pitch=12.0,
    )
    mechanism_state(robot, "inspect_object", **inspect_pose)

    crouch_pose = dict(
        neck_pitch=-10.0,
        waist_pitch=14.0,
        l_hip_pitch=54.0,
        r_hip_pitch=54.0,
        l_knee_pitch=92.0,
        r_knee_pitch=92.0,
        l_ankle_pitch=28.0,
        r_ankle_pitch=28.0,
        l_shoulder_pitch=28.0,
        r_shoulder_pitch=28.0,
        l_shoulder_roll=10.0,
        r_shoulder_roll=10.0,
        l_elbow_pitch=48.0,
        r_elbow_pitch=48.0,
        l_hand_grip=0.45,
        r_hand_grip=0.45,
    )
    mechanism_state(robot, "crouch", **crouch_pose)

    # 2. Configuration Sequences (live motions in the CAD Viewer)
    wave_left_tilt = dict(wave_mid, r_wrist_pitch=-18.0, r_elbow_pitch=100.0)
    wave_right_tilt = dict(wave_mid, r_wrist_pitch=18.0, r_elbow_pitch=84.0)
    configuration_sequence(
        robot,
        "greet_wave",
        [
            (0.0, "ready"),
            (1.1, wave_mid),
            (1.8, wave_left_tilt),
            (2.5, wave_right_tilt),
            (3.2, wave_left_tilt),
            (3.9, wave_mid),
            (5.0, "ready"),
        ],
    )

    configuration_sequence(
        robot,
        "walk_cycle",
        [
            (0.0, "ready"),
            (0.8, walk_left),
            (1.6, "ready"),
            (2.4, walk_right),
            (3.2, "ready"),
        ],
    )

    inspect_open = dict(inspect_pose, neck_yaw=14.0, l_hand_grip=0.10, r_hand_grip=0.10)
    inspect_close = dict(inspect_pose, neck_yaw=-10.0, l_hand_grip=0.95, r_hand_grip=0.95)
    configuration_sequence(
        robot,
        "dexterous_inspect",
        [
            (0.0, "ready"),
            (1.2, "inspect_object"),
            (2.3, inspect_open),
            (3.5, inspect_close),
            (4.8, "ready"),
        ],
    )


@model
def humanoid():
    """Build the complete articulated humanoid robot assembly."""
    torso_asm, pelvis_comp, torso_comp = build_torso_assembly()
    head_asm, neck_comp, head_comp = build_head_neck_assembly()
    arm_l_asm, sp_l_comp, _ = build_arm_assembly(side=1)
    arm_r_asm, sp_r_comp, _ = build_arm_assembly(side=-1)
    leg_l_asm, hy_l_comp = build_leg_assembly(side=1)
    leg_r_asm, hy_r_comp = build_leg_assembly(side=-1)

    # Connect sub-assemblies into the unified kinematic tree via nested label pairing!
    connect_revolute(
        "neck_yaw",
        torso_comp,
        neck_comp,
        origin=(0.0, NECK_Y, NECK_YAW_Z),
        direction=(0.0, 0.0, 1.0),
        angular_range=RANGES["neck_yaw"],
        nested=True,
    )
    connect_revolute(
        "l_shoulder_pitch",
        torso_comp,
        sp_l_comp,
        origin=(SHOULDER_PITCH_X, ARM_Y, SHOULDER_Z),
        direction=(-1.0, 0.0, 0.0),
        angular_range=RANGES["shoulder_pitch"],
        nested=True,
    )
    connect_revolute(
        "r_shoulder_pitch",
        torso_comp,
        sp_r_comp,
        origin=(-SHOULDER_PITCH_X, ARM_Y, SHOULDER_Z),
        direction=(-1.0, 0.0, 0.0),
        angular_range=RANGES["shoulder_pitch"],
        nested=True,
    )
    connect_revolute(
        "l_hip_yaw",
        pelvis_comp,
        hy_l_comp,
        origin=(HIP_X, 0.0, HIP_YAW_Z),
        direction=(0.0, 0.0, 1.0),
        angular_range=RANGES["hip_yaw"],
        nested=True,
    )
    connect_revolute(
        "r_hip_yaw",
        pelvis_comp,
        hy_r_comp,
        origin=(-HIP_X, 0.0, HIP_YAW_Z),
        direction=(0.0, 0.0, -1.0),
        angular_range=RANGES["hip_yaw"],
        nested=True,
    )

    # Declare key optical sensor frames on head (for simulator/downstream inspection)
    head_bulkhead = head_comp.children[0]
    frame(head_bulkhead, "stereo_cam_left", bd.Pos(25.0, -80.0, 1620.0))
    frame(head_bulkhead, "stereo_cam_right", bd.Pos(-25.0, -80.0, 1620.0))

    robot = bd.Compound(
        children=[torso_asm, head_asm, arm_l_asm, arm_r_asm, leg_l_asm, leg_r_asm],
        label="humanoid",
    )

    # Floating mobile-robot base + actuator torque/velocity declarations
    free(robot)
    _apply_joint_limits(robot)
    _add_poses_and_motions(robot)

    # Geometric envelope assertions (exact 1730 mm height, flat on Z=0, symmetric X)
    bb = robot.bounding_box()
    assert abs(bb.min.Z - FOOT_SOLE_Z) < 0.2, f"Foot sole off ground: Z_min={bb.min.Z}"
    assert abs(bb.max.Z - HEAD_TOP_Z) < 0.5, f"Height mismatch: Z_max={bb.max.Z}"
    assert abs(bb.min.X + bb.max.X) < 1.0, f"Lateral asymmetry: X=({bb.min.X}, {bb.max.X})"

    return robot


if __name__ == "__main__":
    humanoid()
