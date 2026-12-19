"""PLASMA-6R-1350: Complete 6-DOF CNC-Plasma-Cut Structural Metal Robotic Arm.

Root articulated assembly composing all 7 links (Base Pedestal, Rotating Turret,
Lower Arm, Forearm, Wrist Roll Yoke, Wrist Pitch Box, and ISO-80 Tool Flange +
CNC Machine Plasma Torch Mount) with live 6-axis revolute kinematics, named CNC
working poses, and a live animated CNC cutting sweep.

Every structural metal part in the entire robot is a flat 2D-profiled mild steel
plate (8 mm heavy / 5 mm standard) producible directly on a DIY/shop CNC plasma
cutting table (such as a JD's Garage XL CNC Plasma Table) and assembled via
self-jigging tab-and-slot weldments + bolted flange bearings and drives.

Check (structural weldment): cad model dfm "$STRUCT_ID" --process sheet --material mild_steel --kerf 1.5
Check (full interference):   cad model interference "$FULL_ID" --pose cnc_cut_center --pose cnc_cut_far --pose cnc_cut_left --pose bevel_cut_45 --pose parked
"""

import build123d as bd
from cad import model
from cad.build123d import configuration_sequence, limits, mechanism_state

from base import base_assembly, base_structure
from forearm import forearm_assembly, forearm_structure
from lib.spec import (
    J1_RANGE,
    J2_RANGE,
    J3_RANGE,
    J4_RANGE,
    J5_RANGE,
    J6_RANGE,
    X_J2,
    X_J3,
    X_J4_FACE,
    X_J5,
    X_J6_FLANGE,
    Z_BASE_TOP,
    Z_J2,
    Z_J3,
    Z_J4,
    Z_J5,
)
from lower_arm import lower_arm_assembly, lower_arm_structure
from turret import turret_assembly, turret_structure
from wrist import (
    tool_head_assembly,
    tool_head_structure,
    wrist_pitch_assembly,
    wrist_pitch_structure,
    wrist_yoke_assembly,
    wrist_yoke_structure,
)


def _wire_kinematics(links, label):
    """Attach all 6 revolute joints, drive limits, named poses, and motion clip."""
    base, turret, lower_arm, forearm, wrist_yoke, wrist_pitch, tool_head = links

    # 1. J1 Waist Yaw (about +Z at base slewing center)
    j1 = bd.RevoluteJoint(
        "j1_waist",
        base,
        axis=bd.Axis((0.0, 0.0, Z_BASE_TOP), (0.0, 0.0, 1.0)),
        angular_range=J1_RANGE,
    )
    bd.RigidJoint("j1_waist", turret, j1.location)
    j1.connect_to(turret.joints["j1_waist"], angle=0.0)

    # 2. J2 Shoulder Pitch (about +Y at shoulder shaft: +angle pitches arm forward +X)
    j2 = bd.RevoluteJoint(
        "j2_shoulder",
        turret,
        axis=bd.Axis((X_J2, 0.0, Z_J2), (0.0, 1.0, 0.0)),
        angular_range=J2_RANGE,
    )
    bd.RigidJoint("j2_shoulder", lower_arm, j2.location)
    j2.connect_to(lower_arm.joints["j2_shoulder"], angle=0.0)

    # 3. J3 Elbow Pitch (about +Y at elbow shaft: +angle pitches forearm down -Z)
    j3 = bd.RevoluteJoint(
        "j3_elbow",
        lower_arm,
        axis=bd.Axis((X_J3, 0.0, Z_J3), (0.0, 1.0, 0.0)),
        angular_range=J3_RANGE,
    )
    bd.RigidJoint("j3_elbow", forearm, j3.location)
    j3.connect_to(forearm.joints["j3_elbow"], angle=0.0)

    # 4. J4 Forearm Roll (about +X along forearm roll centerline)
    j4 = bd.RevoluteJoint(
        "j4_roll",
        forearm,
        axis=bd.Axis((X_J4_FACE, 0.0, Z_J4), (1.0, 0.0, 0.0)),
        angular_range=J4_RANGE,
    )
    bd.RigidJoint("j4_roll", wrist_yoke, j4.location)
    j4.connect_to(wrist_yoke.joints["j4_roll"], angle=0.0)

    # 5. J5 Wrist Pitch (about +Y at wrist pitch shaft: +90 deg points torch straight down -Z)
    j5 = bd.RevoluteJoint(
        "j5_pitch",
        wrist_yoke,
        axis=bd.Axis((X_J5, 0.0, Z_J5), (0.0, 1.0, 0.0)),
        angular_range=J5_RANGE,
    )
    bd.RigidJoint("j5_pitch", wrist_pitch, j5.location)
    j5.connect_to(wrist_pitch.joints["j5_pitch"], angle=0.0)

    # 6. J6 Tool Flange Roll (about +X coaxial with ISO-80 flange & CNC plasma torch)
    j6 = bd.RevoluteJoint(
        "j6_tool",
        wrist_pitch,
        axis=bd.Axis((X_J6_FLANGE, 0.0, Z_J5), (1.0, 0.0, 0.0)),
        angular_range=J6_RANGE,
    )
    bd.RigidJoint("j6_tool", tool_head, j6.location)
    j6.connect_to(tool_head.joints["j6_tool"], angle=0.0)

    arm = bd.Compound(children=list(links), label=label)

    # Realistic drive limits (N*m, rad/s) from NEMA 34/23 + PLF090/PLF060 + belt/gear reductions
    limits(arm, "j1_waist", effort=240.0, velocity=1.8)
    limits(arm, "j2_shoulder", effort=320.0, velocity=1.4)
    limits(arm, "j3_elbow", effort=180.0, velocity=2.0)
    limits(arm, "j4_roll", effort=32.0, velocity=3.5)
    limits(arm, "j5_pitch", effort=48.0, velocity=3.0)
    limits(arm, "j6_tool", effort=24.0, velocity=4.5)

    # Named CNC working & service poses
    mechanism_state(arm, "home")
    mechanism_state(
        arm,
        "cnc_cut_center",
        j1_waist=0.0,
        j2_shoulder=22.0,
        j3_elbow=28.0,
        j4_roll=0.0,
        j5_pitch=40.0,
        j6_tool=0.0,
    )
    mechanism_state(
        arm,
        "cnc_cut_far",
        j1_waist=24.0,
        j2_shoulder=50.0,
        j3_elbow=-6.0,
        j4_roll=0.0,
        j5_pitch=46.0,
        j6_tool=30.0,
    )
    mechanism_state(
        arm,
        "cnc_cut_left",
        j1_waist=-45.0,
        j2_shoulder=28.0,
        j3_elbow=17.0,
        j4_roll=0.0,
        j5_pitch=45.0,
        j6_tool=-45.0,
    )
    mechanism_state(
        arm,
        "bevel_cut_45",
        j1_waist=15.0,
        j2_shoulder=24.0,
        j3_elbow=21.0,
        j4_roll=35.0,
        j5_pitch=0.0,
        j6_tool=90.0,
    )
    mechanism_state(
        arm,
        "parked",
        j1_waist=0.0,
        j2_shoulder=-38.0,
        j3_elbow=44.0,
        j4_roll=0.0,
        j5_pitch=84.0,
        j6_tool=0.0,
    )

    # Live animated CNC cutting sweep sequence
    configuration_sequence(
        arm,
        "cnc_plasma_cycle",
        [
            (0.0, "home"),
            (2.0, "cnc_cut_center"),
            (4.0, "cnc_cut_left"),
            (6.0, "cnc_cut_far"),
            (8.0, "bevel_cut_45"),
            (10.0, "parked"),
            (12.0, "home"),
        ],
        ease="cubic",
    )
    return arm


@model
def plasma_arm_structure():
    """PLASMA-6R-1350: 100% CNC-plasma-cut structural steel weldment (all 7 links, 0 COTS)."""
    links = [
        base_structure().shape,
        turret_structure().shape,
        lower_arm_structure().shape,
        forearm_structure().shape,
        wrist_yoke_structure().shape,
        wrist_pitch_structure().shape,
        tool_head_structure().shape,
    ]
    return _wire_kinematics(links, label="plasma_arm_structure")


@model
def plasma_arm_full():
    """PLASMA-6R-1350: Complete 6-DOF CNC robotic arm (plasma-cut steel + COTS drives & torch)."""
    links = [
        base_assembly().shape,
        turret_assembly().shape,
        lower_arm_assembly().shape,
        forearm_assembly().shape,
        wrist_yoke_assembly().shape,
        wrist_pitch_assembly().shape,
        tool_head_assembly().shape,
    ]
    return _wire_kinematics(links, label="plasma_arm_full")


if __name__ == "__main__":
    plasma_arm_structure()
    plasma_arm_full()
