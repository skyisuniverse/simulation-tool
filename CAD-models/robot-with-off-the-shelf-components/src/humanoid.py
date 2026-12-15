"""Forge-H1: Full 25-DOF Articulated Hybrid CNC-Plasma / CF-Tube / T-Slot Humanoid Robot.

Models:
  - `forge_h1`: Standalone 25-DOF articulated humanoid robot standing at Z = 0.0 mm with
                mechanism states (standing, ready_stance, walk_stride, wave_hello, deep_squat),
                live playback sequences (demo_cycle, gait_walk), and actuator effort/velocity limits.
  - `forge_h1_on_stand`: Full humanoid positioned cleanly inside the modular 4040 T-slot
                rolling gantry test stand for assembly and commissioning.
"""

from __future__ import annotations

import build123d as bd
from cad import model
from cad.build123d import configuration_sequence, free, limits, mechanism_state, memo

from arm import build_arm_links
from head import build_head_links
from leg import build_leg_links
from lib.specs import (
    QDD_100,
    QDD_56,
    QDD_76,
    X_ARM,
    X_HIP,
    X_SHOULDER_INNER,
    Y_HIP_ROLL,
    Y_NECK,
    Z_ANKLE_PITCH,
    Z_ANKLE_ROLL,
    Z_ELBOW,
    Z_HIP_PITCH,
    Z_HIP_ROLL,
    Z_KNEE,
    Z_NECK_PITCH,
    Z_NECK_YAW_Z0,
    Z_PELVIS_CORE_Z0,
    Z_PELVIS_TOP,
    Z_SHOULDER,
    Z_SHOULDER_YAW_TOP,
    Z_WRIST,
    T_ALU,
)
from pelvis import build_pelvis_parts
from test_stand import build_test_stand_parts
from torso import build_torso_parts


def _joint_table() -> list[tuple[str, str, str, tuple[float, float, float], tuple[float, float, float], tuple[float, float], dict]]:
    """Return ordered parent->child revolute joint specifications for all 25 DOF.

    Each tuple: (joint_name, parent_link, child_link, origin, direction, angular_range_deg, actuator_spec).
    World axes: -Y Front, +Y Back, +X Robot Left, -X Robot Right, +Z Up.
    """
    z_waist = Z_PELVIS_TOP + QDD_76["stator_len"] / 2.0
    z_hy = Z_PELVIS_CORE_Z0 + QDD_76["stator_len"] / 2.0
    z_ny = Z_NECK_YAW_Z0 + QDD_56["stator_len"] / 2.0
    z_sy = Z_SHOULDER_YAW_TOP - QDD_56["stator_len"] / 2.0

    joints = [
        # Torso & Head (3 DOF)
        ("waist_yaw", "pelvis", "torso", (0.0, 0.0, z_waist), (0.0, 0.0, 1.0), (-45.0, 45.0), QDD_76),
        ("neck_yaw", "torso", "neck_yoke", (0.0, Y_NECK, z_ny), (0.0, 0.0, 1.0), (-65.0, 65.0), QDD_56),
        ("neck_pitch", "neck_yoke", "head", (0.0, Y_NECK, Z_NECK_PITCH), (-1.0, 0.0, 0.0), (-25.0, 28.0), QDD_56),
    ]

    # Left (side=+1) and Right (side=-1) Legs (2 x 6 = 12 DOF)
    for tag, s in (("l", 1), ("r", -1)):
        xc = s * X_HIP
        joints.extend([
            (f"{tag}_hip_yaw", "pelvis", f"{tag}_hip_yaw_clevis", (xc, 0.0, z_hy), (0.0, 0.0, 1.0), (-35.0, 35.0), QDD_76),
            (f"{tag}_hip_roll", f"{tag}_hip_yaw_clevis", f"{tag}_hip_roll_carrier", (xc, Y_HIP_ROLL, Z_HIP_ROLL), (0.0, -float(s), 0.0), (-15.0, 25.0), QDD_76),
            (f"{tag}_hip_pitch", f"{tag}_hip_roll_carrier", f"{tag}_thigh", (xc, 0.0, Z_HIP_PITCH), (-1.0, 0.0, 0.0), (-22.0, 95.0), QDD_100),
            (f"{tag}_knee_pitch", f"{tag}_thigh", f"{tag}_shin", (xc, 0.0, Z_KNEE), (1.0, 0.0, 0.0), (-2.0, 118.0), QDD_100),
            (f"{tag}_ankle_pitch", f"{tag}_shin", f"{tag}_ankle_gimbal", (xc, 0.0, Z_ANKLE_PITCH), (-1.0, 0.0, 0.0), (-35.0, 45.0), QDD_76),
            (f"{tag}_ankle_roll", f"{tag}_ankle_gimbal", f"{tag}_foot", (xc, 0.0, Z_ANKLE_ROLL), (0.0, -float(s), 0.0), (-18.0, 18.0), QDD_56),
        ])

    # Left (side=+1) and Right (side=-1) Arms (2 x 5 = 10 DOF)
    for tag, s in (("l", 1), ("r", -1)):
        x_sp = s * (X_SHOULDER_INNER + T_ALU + QDD_76["stator_len"] / 2.0)
        xc = s * X_ARM
        joints.extend([
            (f"{tag}_shoulder_pitch", "torso", f"{tag}_shoulder_carrier", (x_sp, 0.0, Z_SHOULDER), (-1.0, 0.0, 0.0), (-65.0, 165.0), QDD_76),
            (f"{tag}_shoulder_roll", f"{tag}_shoulder_carrier", f"{tag}_upper_arm_cap", (xc, 0.0, Z_SHOULDER), (0.0, -float(s), 0.0), (-6.0, 110.0), QDD_76),
            (f"{tag}_shoulder_yaw", f"{tag}_upper_arm_cap", f"{tag}_upper_arm", (xc, 0.0, z_sy), (0.0, 0.0, float(s)), (-75.0, 75.0), QDD_56),
            (f"{tag}_elbow_pitch", f"{tag}_upper_arm", f"{tag}_forearm", (xc, 0.0, Z_ELBOW), (-1.0, 0.0, 0.0), (0.0, 110.0), QDD_56),
            (f"{tag}_wrist_pitch", f"{tag}_forearm", f"{tag}_hand", (xc, 0.0, Z_WRIST), (-1.0, 0.0, 0.0), (-50.0, 50.0), QDD_56),
        ])

    return joints


@memo
def _build_all_link_compounds() -> dict[str, bd.Compound]:
    """Memoized stage building all 26 rigid link compounds of Forge-H1."""
    link_parts: dict[str, list[bd.Part]] = {
        "pelvis": build_pelvis_parts(),
        "torso": build_torso_parts(),
    }
    link_parts.update(build_head_links())
    link_parts.update(build_leg_links(1))
    link_parts.update(build_leg_links(-1))
    link_parts.update(build_arm_links(1))
    link_parts.update(build_arm_links(-1))
    return {name: bd.Compound(children=parts, label=name) for name, parts in link_parts.items()}


def _assemble_humanoid(label: str = "forge_h1") -> bd.Compound:
    """Assemble the articulated 25-DOF humanoid with poses, sequences, and drive limits."""
    links = _build_all_link_compounds()
    # Copy each link compound cleanly when attaching joints (fresh joints per model build)
    assemblies = {name: bd.Compound(children=list(comp.children), label=name) for name, comp in links.items()}

    joints = _joint_table()
    for jname, parent, child, origin, direction, rng, _spec in joints:
        hinge = bd.RevoluteJoint(jname, assemblies[parent], axis=bd.Axis(origin, direction), angular_range=rng)
        bd.RigidJoint(jname, assemblies[child], hinge.location)

    # Connect parent -> child in topological tree order (as built at angle = 0)
    for jname, parent, child, *_ in joints:
        assemblies[parent].joints[jname].connect_to(assemblies[child].joints[jname], angle=0.0)

    robot = bd.Compound(children=list(assemblies.values()), label=label)

    # Declare actuator drive limits & floating root for simulator readiness
    for jname, _p, _c, _o, _d, _rng, spec in joints:
        limits(robot, jname, effort=spec["effort"], velocity=spec["velocity"])
    free(robot)

    # Mechanism states (expressive engineering poses)
    mechanism_state(robot, "standing")

    mechanism_state(
        robot,
        "ready_stance",
        l_hip_pitch=24.0, l_knee_pitch=48.0, l_ankle_pitch=24.0, l_hip_roll=5.0, l_ankle_roll=-5.0,
        r_hip_pitch=24.0, r_knee_pitch=48.0, r_ankle_pitch=24.0, r_hip_roll=5.0, r_ankle_roll=-5.0,
        l_shoulder_pitch=20.0, l_shoulder_roll=12.0, l_elbow_pitch=65.0, l_wrist_pitch=-15.0,
        r_shoulder_pitch=20.0, r_shoulder_roll=12.0, r_elbow_pitch=65.0, r_wrist_pitch=-15.0,
        neck_pitch=-6.0,
    )

    mechanism_state(
        robot,
        "walk_stride",
        waist_yaw=-10.0,
        l_hip_pitch=28.0, l_knee_pitch=14.0, l_ankle_pitch=-10.0,
        r_hip_pitch=-18.0, r_knee_pitch=34.0, r_ankle_pitch=-14.0,
        l_shoulder_pitch=-22.0, l_shoulder_roll=8.0, l_elbow_pitch=32.0,
        r_shoulder_pitch=30.0, r_shoulder_roll=8.0, r_elbow_pitch=48.0,
        neck_yaw=8.0, neck_pitch=-4.0,
    )

    mechanism_state(
        robot,
        "wave_hello",
        waist_yaw=-8.0,
        l_hip_roll=4.0, l_ankle_roll=-4.0, r_hip_roll=4.0, r_ankle_roll=-4.0,
        l_shoulder_pitch=10.0, l_shoulder_roll=10.0, l_elbow_pitch=25.0,
        r_shoulder_pitch=45.0, r_shoulder_roll=72.0, r_shoulder_yaw=20.0, r_elbow_pitch=82.0, r_wrist_pitch=15.0,
        neck_yaw=-14.0, neck_pitch=8.0,
    )

    mechanism_state(
        robot,
        "deep_squat",
        l_hip_pitch=44.0, l_knee_pitch=88.0, l_ankle_pitch=44.0, l_hip_roll=6.0, l_ankle_roll=-6.0,
        r_hip_pitch=44.0, r_knee_pitch=88.0, r_ankle_pitch=44.0, r_hip_roll=6.0, r_ankle_roll=-6.0,
        l_shoulder_pitch=55.0, l_shoulder_roll=10.0, l_elbow_pitch=30.0,
        r_shoulder_pitch=55.0, r_shoulder_roll=10.0, r_elbow_pitch=30.0,
        neck_pitch=12.0,
    )

    # Configuration sequences (live playable motions in the CAD viewer!)
    configuration_sequence(
        robot,
        "demo_cycle",
        [
            (0.0, "standing"),
            (1.8, "ready_stance"),
            (3.8, "wave_hello"),
            (6.0, "walk_stride"),
            (8.0, "standing"),
        ],
    )

    stride_mirror = {
        "waist_yaw": 10.0,
        "r_hip_pitch": 28.0, "r_knee_pitch": 14.0, "r_ankle_pitch": -10.0,
        "l_hip_pitch": -18.0, "l_knee_pitch": 34.0, "l_ankle_pitch": -14.0,
        "r_shoulder_pitch": -22.0, "r_shoulder_roll": 8.0, "r_elbow_pitch": 32.0,
        "l_shoulder_pitch": 30.0, "l_shoulder_roll": 8.0, "l_elbow_pitch": 48.0,
        "neck_yaw": -8.0, "neck_pitch": -4.0,
    }
    configuration_sequence(
        robot,
        "gait_walk",
        [
            (0.0, "standing"),
            (1.0, "walk_stride"),
            (2.0, "ready_stance"),
            (3.0, stride_mirror),
            (4.0, "standing"),
        ],
    )

    return robot


@model
def forge_h1():
    """Forge-H1: Full 25-DOF articulated CNC-plasma / CF-tube / T-slot humanoid robot."""
    robot = _assemble_humanoid(label="forge_h1")
    bb = robot.bounding_box()
    assert abs(bb.min.Z) < 0.05, f"Foot sole must rest on Z=0, got {bb.min.Z}"
    assert 1580.0 <= bb.size.Z <= 1650.0, f"Unexpected humanoid height {bb.size.Z}"
    return robot


@model
def forge_h1_on_stand():
    """Forge-H1 humanoid positioned cleanly inside the modular 4040 T-slot assembly test stand."""
    robot = _assemble_humanoid(label="forge_h1")
    stand = bd.Compound(children=build_test_stand_parts(), label="test_stand")
    return bd.Compound(children=[robot, stand], label="forge_h1_on_stand")


if __name__ == "__main__":
    forge_h1()
    forge_h1_on_stand()
