"""5-DOF Precision Tile-Servicing Robotic Manipulator Arm.

Mounted to the drone's front CNC aluminum bulkhead at (0, +205, +50):
- Joint 1 (`arm_yaw`): Waist pan turret at (0, 220, 50), ±45° about +Z.
- Joint 2 (`arm_shoulder`): Harmonic shoulder pitch drive at (0, 220, 50), -35°..+80° about +X.
- Joint 3 (`arm_elbow`): Harmonic elbow pitch drive (L1 = 230 mm), -145°..+45° about +X.
  Upper arm features open-underside twin carbon/aluminum cheek spars so the forearm
  folds cleanly down to -140° for picking fresh tiles from the handover shuttle.
- Joint 4 (`arm_wrist_pitch`): Wrist pitch clevis (L2 = 225 mm), -110°..+95° about +X.
- Joint 5 (`arm_wrist_roll`): Wrist roll drive (L3 = 95 mm to suction platen), ±180° about tool normal.
- Tip: Multi-mode hexagonal tile end-effector (`tile_end_effector`) with 3 coupled extraction claws.
"""

from __future__ import annotations

import build123d as bd
from cad import model
from cad.build123d import mechanism_state

from end_effector import make_end_effector_assembly
from lib.specs import (
    ARM_BASE_Y,
    ARM_BASE_Z,
    ARM_L1,
    ARM_L2,
    ARM_SHOULDER_Y,
    ARM_SHOULDER_Z,
    HULL_WALL_Y,
    MAG_TILE_TOP_Z,
    MAG_Y_PICK,
    mat_alu_dark,
    mat_alu_machined,
    mat_carbon,
    mat_safety_orange,
    mat_titanium,
    solve_arm_ik,
)


def make_manipulator_assembly(
    *,
    as_built_pose: dict[str, float] | None = None,
    label: str = "servicing_manipulator",
) -> bd.Compound:
    """Build the 5-DOF manipulator arm + multi-mode hex end-effector in world coordinates.

    Parts are constructed cleanly in the straight zero-angle configuration along +Y,
    then connected via build123d RevoluteJoints at `as_built_pose` (default: `wall_install`).
    """
    sy = ARM_SHOULDER_Y  # 220.0
    sz = ARM_SHOULDER_Z  # 50.0
    ey = sy + ARM_L1     # 450.0
    wy = ey + ARM_L2     # 675.0

    if as_built_pose is None:
        s1, s2, s3 = solve_arm_ik(HULL_WALL_Y, sz, 0.0)
        as_built_pose = {
            "arm_yaw": 0.0,
            "arm_shoulder": s1,
            "arm_elbow": s2,
            "arm_wrist_pitch": s3,
            "arm_wrist_roll": 0.0,
        }

    # ------------------------------------------------------------------
    # Link 0: Fixed Bulkhead Pedestal Bracket (bolted to front_bulkhead at Y=205)
    # Kept strictly below Z = sz - 26.2 so shoulder drum (R=25) & upper arm (R=22) clear cleanly!
    # ------------------------------------------------------------------
    ped_plate = bd.Pos(0, ARM_BASE_Y + 3.2, sz - 42.0) * bd.Box(78.0, 6.0, 32.0)
    ped_shelf = bd.Pos(0, ARM_BASE_Y + 26.0, sz - 42.0) * bd.Box(64.0, 50.0, 14.0)
    ped_boss = bd.Pos(0, sy, sz - 35.0) * bd.Cylinder(
        24.0, 8.2, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    pedestal = ped_plate + ped_shelf + ped_boss
    pedestal.material = mat_alu_machined()
    pedestal.color = "#a2acb8"
    pedestal.label = "arm_pedestal"

    # ------------------------------------------------------------------
    # Link 1: Waist Yaw Turret & Harmonic Shoulder Drive Housing
    # Rotates about Z at (0, sy, sz). Starts at Z = sz - 26.4 (0.4 mm clear of pedestal).
    # ------------------------------------------------------------------
    turret_base = bd.Pos(0, sy, sz - 26.4) * bd.Cylinder(
        23.0, 12.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    # Harmonic shoulder drive cylinder along X: |X| <= 29.0 mm (clears upper-arm cheeks at |X|>=31.5!)
    shoulder_drum = bd.Pos(0, sy, sz) * bd.Rot(0, 90, 0) * bd.Cylinder(24.0, 58.0)
    turret_neck = bd.Pos(0, sy, sz - 13.0) * bd.Box(42.0, 34.0, 22.0)
    turret = turret_base + turret_neck + shoulder_drum
    turret.material = mat_alu_dark()
    turret.color = "#2d343e"
    turret.label = "arm_waist_turret"

    # ------------------------------------------------------------------
    # Link 2: Open-Underside Twin-Spar Carbon/Aluminum Upper Arm (Y: sy -> ey)
    # Twin side cheek spars at |X| in [31.5, 45.5] leave X in [-31.5, +31.5]
    # completely open underneath so the forearm folds cleanly to -140 deg!
    # ------------------------------------------------------------------
    upper_parts: list[bd.Shape] = []
    for side, sx in (("port", -1.0), ("stbd", 1.0)):
        cx = sx * 38.5
        # Cheek spar bridging shoulder boss (sy) to elbow boss (ey)
        bar = bd.Pos(cx, (sy + ey) / 2.0, sz) * bd.Box(13.5, ARM_L1, 34.0)
        boss_s = bd.Pos(cx, sy, sz) * bd.Rot(0, 90, 0) * bd.Cylinder(22.0, 13.5)
        boss_e = bd.Pos(cx, ey, sz) * bd.Rot(0, 90, 0) * bd.Cylinder(22.0, 13.5)
        # Weight-saving slot cut through cheek spar web
        slot = bd.Pos(cx, (sy + ey) / 2.0, sz) * bd.Box(18.0, 132.0, 14.0)
        cheek = (bar + boss_s + boss_e) - slot
        cheek.material = mat_carbon()
        cheek.color = "#242830"
        cheek.label = f"upper_arm_spar_{side}"
        upper_parts.append(cheek)

    # Stiffening cross-bridge along the UPPER edge (+Z, Z in [sz+17.2, sz+29.0])
    # Well clear of both turret (|Z - sz| <= 25 at Y=sy) and forearm folding downward (-Z)!
    bridge = bd.Pos(0, (sy + ey) / 2.0, sz + 23.0) * bd.Box(63.4, 140.0, 11.6)
    bridge.material = mat_alu_machined()
    bridge.color = "#a8b2bd"
    bridge.label = "upper_arm_top_bridge"
    upper_parts.append(bridge)

    # Shoulder & elbow outboard anodized trim caps on the twin cheeks (|X| in [45.4, 49.4])
    for jtag, jy in (("shoulder", sy), ("elbow", ey)):
        for side, sx in (("port", -1.0), ("stbd", 1.0)):
            cap = bd.Pos(sx * 47.4, jy, sz) * bd.Rot(0, 90, 0) * bd.Cylinder(17.0, 3.8)
            cap.material = mat_safety_orange()
            cap.color = "#e05a1e"
            cap.label = f"upper_arm_{jtag}_cap_{side}"
            upper_parts.append(cap)

    upper_arm = bd.Compound(children=upper_parts, label="arm_upper_link")

    # ------------------------------------------------------------------
    # Link 3: Compact Truss Forearm (Y: ey -> wy, width |X| <= 27.5 mm)
    # Fits cleanly inside upper-arm cheeks (|X| >= 31.5 -> 4 mm clearance each side!)
    # ------------------------------------------------------------------
    fore_parts: list[bd.Shape] = []
    # Elbow harmonic drive drum (|X| <= 27.5 mm)
    elbow_drum = bd.Pos(0, ey, sz) * bd.Rot(0, 90, 0) * bd.Cylinder(22.0, 55.0)
    # Main tapered carbon/aluminum forearm tube from ey to wy - 26
    fore_beam = bd.Pos(0, (ey + wy - 24.0) / 2.0, sz) * bd.Box(38.0, ARM_L2 - 24.0, 30.0)
    # Twin wrist clevis ears flanking wrist pitch housing (|X| in [20.5, 29.5], Y in [wy-28, wy+12])
    clevis_ears = []
    for sx in (-1.0, 1.0):
        ear = bd.Pos(sx * 24.5, wy - 10.0, sz) * bd.Box(9.0, 38.0, 32.0)
        ear_end = bd.Pos(sx * 24.5, wy, sz) * bd.Rot(0, 90, 0) * bd.Cylinder(16.0, 9.0)
        clevis_ears.extend([ear, ear_end])

    # Cable conduit ridge along top of forearm
    conduit = bd.Pos(0, (ey + wy - 30.0) / 2.0, sz + 18.0) * bd.Box(16.0, ARM_L2 - 70.0, 8.0)
    fore_body = elbow_drum + fore_beam + clevis_ears + conduit
    # Hollow pocket between wrist clevis ears (|X| <= 19.8, Y in [wy - 22, wy + 20])
    clevis_cut = bd.Pos(0, wy, sz) * bd.Box(39.6, 44.0, 42.0)
    fore_body = fore_body - clevis_cut
    fore_body.material = mat_alu_machined()
    fore_body.color = "#aeb7c2"
    fore_body.label = "forearm_structure"
    fore_parts.append(fore_body)

    forearm = bd.Compound(children=fore_parts, label="arm_forearm_link")

    # ------------------------------------------------------------------
    # Link 4: Wrist Pitch & Roll Actuator Housing (Y: wy -> wy + 38.0)
    # Rear clevis knuckle (|X| <= 18.0) pivots cleanly inside forearm ears (|X| >= 20.0);
    # roll_barrel starts at Y = wy + 17.5 (clear of clevis ear radius 16.0!).
    # ------------------------------------------------------------------
    pitch_knuckle = bd.Pos(0, wy, sz) * bd.Rot(0, 90, 0) * bd.Cylinder(14.5, 36.0)
    wrist_neck = bd.Pos(0, wy + 10.5, sz) * bd.Box(28.0, 21.0, 22.0)
    roll_barrel = (
        bd.Pos(0, wy + 19.5, sz)
        * bd.Rot(-90, 0, 0)
        * bd.Cylinder(23.0, 18.5, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    )
    wrist_housing = pitch_knuckle + wrist_neck + roll_barrel
    wrist_housing.material = mat_titanium()
    wrist_housing.color = "#6b737d"
    wrist_housing.label = "arm_wrist_housing"

    # ------------------------------------------------------------------
    # Link 5: Multi-Mode Hex Tile End-Effector (placed at wrist pivot (0, wy, sz))
    # Its force/torque collar starts at local Y=38.2 -> world Y = wy + 38.2!
    # ------------------------------------------------------------------
    ee_raw = make_end_effector_assembly("tile_end_effector")
    ee_placed = bd.Pos(0, wy, sz) * ee_raw

    # ------------------------------------------------------------------
    # Connect 5-DOF Kinematic Chain in order from base to tip
    # ------------------------------------------------------------------
    j_yaw = bd.RevoluteJoint(
        "arm_yaw",
        pedestal,
        axis=bd.Axis((0.0, sy, sz), (0.0, 0.0, 1.0)),
        angular_range=(-45.0, 45.0),
    )
    bd.RigidJoint("arm_yaw", turret, j_yaw.location)

    j_shoulder = bd.RevoluteJoint(
        "arm_shoulder",
        turret,
        axis=bd.Axis((0.0, sy, sz), (1.0, 0.0, 0.0)),
        angular_range=(-35.0, 80.0),
    )
    bd.RigidJoint("arm_shoulder", upper_arm, j_shoulder.location)

    j_elbow = bd.RevoluteJoint(
        "arm_elbow",
        upper_arm,
        axis=bd.Axis((0.0, ey, sz), (1.0, 0.0, 0.0)),
        angular_range=(-145.0, 45.0),
    )
    bd.RigidJoint("arm_elbow", forearm, j_elbow.location)

    j_wpitch = bd.RevoluteJoint(
        "arm_wrist_pitch",
        forearm,
        axis=bd.Axis((0.0, wy, sz), (1.0, 0.0, 0.0)),
        angular_range=(-110.0, 95.0),
    )
    bd.RigidJoint("arm_wrist_pitch", wrist_housing, j_wpitch.location)

    j_wroll = bd.RevoluteJoint(
        "arm_wrist_roll",
        wrist_housing,
        axis=bd.Axis((0.0, wy + 38.0, sz), (0.0, 1.0, 0.0)),
        angular_range=(-180.0, 180.0),
    )
    bd.RigidJoint("arm_wrist_roll", ee_placed, j_wroll.location)

    # Connect from tip back OR from base forward?
    # Note: in build123d connect_to moves the child (not downstream children unless already connected).
    # So connect parent->child from BASE -> TIP? Wait: if you connect base->turret first, turret moves,
    # and turret's j_shoulder moves with turret! Then connecting j_shoulder->upper_arm places upper_arm
    # onto turret's MOVED j_shoulder! That works sequentially from base -> tip!
    j_yaw.connect_to(turret.joints["arm_yaw"], angle=as_built_pose["arm_yaw"])
    j_shoulder.connect_to(upper_arm.joints["arm_shoulder"], angle=as_built_pose["arm_shoulder"])
    j_elbow.connect_to(forearm.joints["arm_elbow"], angle=as_built_pose["arm_elbow"])
    j_wpitch.connect_to(wrist_housing.joints["arm_wrist_pitch"], angle=as_built_pose["arm_wrist_pitch"])
    j_wroll.connect_to(ee_placed.joints["arm_wrist_roll"], angle=as_built_pose["arm_wrist_roll"])

    asm = bd.Compound(
        children=[pedestal, turret, upper_arm, forearm, wrist_housing, ee_placed],
        label=label,
    )

    # Register key standalone poses
    s_inst = solve_arm_ik(HULL_WALL_Y - 0.3, sz, 0.0)
    s_retr = solve_arm_ik(HULL_WALL_Y - 140.0, sz, 0.0)
    s_pick = solve_arm_ik(MAG_Y_PICK, MAG_TILE_TOP_Z + 0.4, -90.0)

    mechanism_state(
        asm,
        "wall_install",
        arm_yaw=0.0,
        arm_shoulder=s_inst[0],
        arm_elbow=s_inst[1],
        arm_wrist_pitch=s_inst[2],
        arm_wrist_roll=0.0,
        gripper_claws=0.0,
    )
    mechanism_state(
        asm,
        "wall_retract",
        arm_yaw=0.0,
        arm_shoulder=s_retr[0],
        arm_elbow=s_retr[1],
        arm_wrist_pitch=s_retr[2],
        arm_wrist_roll=0.0,
        gripper_claws=1.0,
    )
    mechanism_state(
        asm,
        "tile_pick",
        arm_yaw=0.0,
        arm_shoulder=s_pick[0],
        arm_elbow=s_pick[1],
        arm_wrist_pitch=s_pick[2],
        arm_wrist_roll=0.0,
        gripper_claws=1.0,
    )
    mechanism_state(
        asm,
        "stowed",
        arm_yaw=0.0,
        arm_shoulder=62.0,
        arm_elbow=-130.0,
        arm_wrist_pitch=68.0,
        arm_wrist_roll=0.0,
        gripper_claws=0.0,
    )

    return asm


@model
def servicing_manipulator():
    """Complete 5-DOF Starship TPS servicing manipulator arm + multi-mode hex end-effector."""
    return make_manipulator_assembly()


if __name__ == "__main__":
    servicing_manipulator()
