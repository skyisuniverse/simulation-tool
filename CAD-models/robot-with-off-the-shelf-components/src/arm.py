"""Full 5-DOF articulated arm sub-assemblies for Forge-H1 (Left and Right).

Kinematic chain (per arm, centerline at X = side * 248.0 mm):
  torso -> shoulder_pitch -> shoulder_carrier (3 mm plasma steel C-yoke)
        -> shoulder_roll  -> upper_arm_cap (3 mm plasma steel yaw turret)
        -> shoulder_yaw   -> upper_arm (Ø28 round CF humerus + 3D-printed PETG-CF lugs + plasma cheeks)
        -> elbow_pitch    -> forearm (twin Ø16 round CF tubes + 3D-printed dual-bore lugs + plasma cheeks)
        -> wrist_pitch    -> hand (3 mm plasma steel utility end-effector gripper hand)
"""

from __future__ import annotations

import math

import build123d as bd
from cad import model

from lib.actuators import build_qdd_output_hubs, build_qdd_stator
from lib.materials import apply_plasma_steel, apply_rubber
from lib.plasma_plate import make_plasma_cheek_plate
from lib.specs import (
    CHEEK_AXIAL_GAP,
    FOREARM_TUBE_OD,
    FOREARM_TUBE_WALL,
    FOREARM_TUBE_Y_OFFSET,
    HOLE_M6,
    HUMERUS_TUBE_OD,
    HUMERUS_TUBE_WALL,
    QDD_56,
    QDD_76,
    T_ALU,
    T_STEEL,
    X_ARM,
    X_SHOULDER_INNER,
    Z_ELBOW,
    Z_SHOULDER,
    Z_SHOULDER_YAW_OUT,
    Z_SHOULDER_YAW_TOP,
    Z_WRIST,
)
from lib.tubes import (
    printed_humerus_top_lug,
    printed_round_tang_lug,
    printed_twin_forearm_lug,
    round_cf_tube,
)


# ---------------------------------------------------------------------------
# Plasma-Cut Flat Plate Factories (in XY plane, Z = 0..t, reused for DXF nesting!)
# ---------------------------------------------------------------------------
def _shoulder_pitch_hub_plate() -> bd.Part:
    """3 mm plasma steel inner vertical flange plate bolted to shoulder_pitch output hub."""
    with bd.BuildSketch() as sk:
        bd.RectangleRounded(58.0, 74.0, 8.0)
        bd.Circle(10.0, mode=bd.Mode.SUBTRACT)
        ring = [(18.0 * math.cos(2 * math.pi * i / 6), 18.0 * math.sin(2 * math.pi * i / 6)) for i in range(6)]
        with bd.Locations(*ring):
            bd.Circle(HOLE_M6 / 2.0, mode=bd.Mode.SUBTRACT)
    solid = bd.extrude(sk.sketch, amount=T_STEEL)
    solid.label = "shoulder_pitch_hub_plate"
    return apply_plasma_steel(solid)


def _shoulder_roll_parent_cheek() -> bd.Part:
    """3 mm plasma steel cheek extending from shoulder inner hub plate (X=204) to shoulder_roll QDD_76 (X=248)."""
    # Local Y runs inward (length = X_ARM - 204 = 44.0 mm)
    return make_plasma_cheek_plate(
        joint_r=42.0,
        arm_len=44.0,
        arm_w=68.0,
        bore_d=QDD_76["bore_od"],
        thickness=T_STEEL,
        bolt_ring_r=33.0,
        bolt_ring_n=6,
        bolt_ring_d=HOLE_M6,
        arm_holes=[],
        material="steel",
        label="shoulder_roll_parent_cheek",
    )


def _shoulder_roll_child_cheek() -> bd.Part:
    """3 mm plasma steel cheek extending downward from shoulder_roll (Z=1355) to yaw deck (Z=1295)."""
    return make_plasma_cheek_plate(
        joint_r=30.0,
        arm_len=Z_SHOULDER - Z_SHOULDER_YAW_TOP,  # 60.0 mm
        arm_w=54.0,
        bore_d=14.0,
        thickness=T_STEEL,
        bolt_ring_r=18.0,
        bolt_ring_n=6,
        bolt_ring_d=HOLE_M6,
        arm_holes=[],
        material="steel",
        label="shoulder_roll_child_cheek",
    )


def _shoulder_yaw_deck() -> bd.Part:
    """3 mm plasma steel horizontal mount plate for shoulder_yaw QDD_56 (fits between ±19 mm cheeks)."""
    with bd.BuildSketch() as sk:
        bd.RectangleRounded(58.0, 38.0, 5.0)
        bd.Circle(10.0, mode=bd.Mode.SUBTRACT)
        ring = [(22.0 * math.cos(2 * math.pi * i / 6), 22.0 * math.sin(2 * math.pi * i / 6)) for i in range(6)]
        # Keep only holes cleanly inside Y = ±19
        valid = [(x, y) for x, y in ring if abs(y) <= 13.0]
        if valid:
            with bd.Locations(*valid):
                bd.Circle(HOLE_M6 / 2.0, mode=bd.Mode.SUBTRACT)
    solid = bd.extrude(sk.sketch, amount=T_STEEL)
    solid.label = "shoulder_yaw_deck"
    return apply_plasma_steel(solid)


def _elbow_parent_cheek() -> bd.Part:
    """3 mm plasma steel elbow_pitch parent cheek (Z=1045 up to humerus lower lug tang Z=1103)."""
    return make_plasma_cheek_plate(
        joint_r=32.0,
        arm_len=58.0,
        arm_w=38.0,
        bore_d=QDD_56["bore_od"],
        thickness=T_STEEL,
        bolt_ring_r=24.0,
        bolt_ring_n=6,
        bolt_ring_d=HOLE_M6,
        arm_holes=[(-11.5, 47.0, HOLE_M6), (11.5, 47.0, HOLE_M6)],
        material="steel",
        label="elbow_parent_cheek",
    )


def _elbow_child_cheek() -> bd.Part:
    """3 mm plasma steel elbow_pitch child cheek (Z=1045 down to forearm upper lug Z=987)."""
    return make_plasma_cheek_plate(
        joint_r=24.0,
        arm_len=58.0,
        arm_w=46.0,
        bore_d=12.0,
        thickness=T_STEEL,
        bolt_ring_r=14.0,
        bolt_ring_n=6,
        bolt_ring_d=HOLE_M6,
        arm_holes=[(-14.0, 47.0, HOLE_M6), (14.0, 47.0, HOLE_M6)],
        material="steel",
        label="elbow_child_cheek",
    )


def _wrist_parent_cheek() -> bd.Part:
    """3 mm plasma steel wrist_pitch parent cheek (Z=785 up to forearm lower lug tang Z=843)."""
    return make_plasma_cheek_plate(
        joint_r=32.0,
        arm_len=58.0,
        arm_w=42.0,
        bore_d=QDD_56["bore_od"],
        thickness=T_STEEL,
        bolt_ring_r=24.0,
        bolt_ring_n=6,
        bolt_ring_d=HOLE_M6,
        arm_holes=[(-14.0, 47.0, HOLE_M6), (14.0, 47.0, HOLE_M6)],
        material="steel",
        label="wrist_parent_cheek",
    )


def _hand_side_plate() -> bd.Part:
    """3 mm plasma steel contoured utility hand / parallel-prong gripper side plate.

    Local X = world Y (-36 front/thumb .. +28 back), Local Y = height downward from Z_WRIST=785 (0 .. 113 -> Z=672).
    """
    pts = [
        (-22.0, -22.0),
        (22.0, -22.0),
        (26.0, 32.0),
        (22.0, 113.0),
        (4.0, 113.0),
        (2.0, 62.0),
        (-10.0, 62.0),
        (-16.0, 96.0),
        (-32.0, 90.0),
        (-26.0, 32.0),
    ]
    with bd.BuildSketch() as sk:
        bd.Polygon(*pts, align=None)
        bd.fillet(sk.vertices(), 5.0)
        # Wrist hub pilot & bolt holes at (0, 0)
        bd.Circle(10.0, mode=bd.Mode.SUBTRACT)
        with bd.Locations((-14.0, 0.0), (14.0, 0.0), (0.0, 14.0), (0.0, -14.0)):
            bd.Circle(HOLE_M6 / 2.0, mode=bd.Mode.SUBTRACT)
        # Palm lightening slot
        with bd.Locations((4.0, 38.0)):
            bd.RectangleRounded(18.0, 22.0, 5.0, mode=bd.Mode.SUBTRACT)
    solid = bd.extrude(sk.sketch, amount=T_STEEL)
    solid.label = "hand_side_plate"
    return apply_plasma_steel(solid)


def _hand_palm_bridge() -> bd.Part:
    """3 mm plasma steel bridge linking left/right hand side plates inside palm (X=-16..+16)."""
    with bd.BuildSketch() as sk:
        bd.RectangleRounded(32.0, 38.0, 4.0)
        bd.Circle(6.0, mode=bd.Mode.SUBTRACT)
    solid = bd.extrude(sk.sketch, amount=T_STEEL)
    solid.label = "hand_palm_bridge"
    return apply_plasma_steel(solid)


# ---------------------------------------------------------------------------
# Arm Link Builder (Placed in World Coordinates for side = +1 Left, -1 Right)
# ---------------------------------------------------------------------------
def build_arm_links(side: int) -> dict[str, list[bd.Part]]:
    """Build all 5 rigid links of one arm in world standing coordinates."""
    tag = "l" if side > 0 else "r"
    s = 1 if side > 0 else -1
    xc = s * X_ARM  # ±248.0

    # --- 1. shoulder_carrier (Child of shoulder_pitch, Parent of shoulder_roll) ---
    sc_parts: list[bd.Part] = []
    # shoulder_pitch output hub (outward along s*X: spans s*194.5 .. s*201.0)
    x_sp_c = s * (X_SHOULDER_INNER + T_ALU + QDD_76["stator_len"] / 2.0)  # s*179.0
    for h in build_qdd_output_hubs(QDD_76, T_ALU, double_shear=False, label=f"{tag}_shoulder_pitch_hub"):
        sc_parts.append(bd.Pos(x_sp_c, 0.0, Z_SHOULDER) * bd.Rot(0, 90 * s, 0) * h)

    # Inner vertical flange plate (X = s*(201.0 .. 204.0), flush against output hub!)
    x_hub_out = X_SHOULDER_INNER + T_ALU + QDD_76["stator_len"] + T_ALU + CHEEK_AXIAL_GAP  # 201.0
    x_plate_0 = x_hub_out if s > 0 else -(x_hub_out + T_STEEL)
    inner_flange = (
        bd.Location(bd.Plane(origin=(x_plate_0, 0.0, Z_SHOULDER), x_dir=(0, 1, 0), z_dir=(1, 0, 0)))
        * _shoulder_pitch_hub_plate()
    )
    inner_flange.label = f"{tag}_shoulder_pitch_hub_plate"
    sc_parts.append(inner_flange)

    # Twin shoulder_roll parent cheeks (Y = -18..-15 and Y = +15..+18, extending from X = s*248 inward to X = s*204)
    # Local Y -> -s*X (inward), Local Z -> +Y:
    # Check right-hand rule:
    #   If x_dir = (0, 0, s) and z_dir = (0, 1, 0) -> y_dir = z_dir x x_dir = (0,1,0)x(0,0,s) = (s,0,0) (outward!)
    #   So x_dir = (0, 0, -s) and z_dir = (0, 1, 0) -> y_dir = (0,1,0)x(0,0,-s) = (-s, 0, 0) (inward toward torso!)
    sr_cheek_proto = _shoulder_roll_parent_cheek()
    y_sr_in = QDD_76["stator_len"] / 2.0  # 15.0
    loc_sr_f = bd.Location(bd.Plane(origin=(xc, -y_sr_in - T_STEEL, Z_SHOULDER), x_dir=(0, 0, -s), z_dir=(0, 1, 0)))
    loc_sr_r = bd.Location(bd.Plane(origin=(xc, y_sr_in, Z_SHOULDER), x_dir=(0, 0, -s), z_dir=(0, 1, 0)))
    sr_f = loc_sr_f * sr_cheek_proto
    sr_f.label = f"{tag}_shoulder_roll_parent_cheek_front"
    sr_r = loc_sr_r * sr_cheek_proto
    sr_r.label = f"{tag}_shoulder_roll_parent_cheek_rear"
    sc_parts.extend([sr_f, sr_r])

    # shoulder_roll QDD-76 stator (axis along -Y, centered at (xc, 0, Z_SHOULDER))
    for p in build_qdd_stator(QDD_76, label=f"{tag}_shoulder_roll_actuator"):
        sc_parts.append(bd.Pos(xc, 0.0, Z_SHOULDER) * bd.Rot(90, 0, 0) * p)

    # --- 2. upper_arm_cap (Child of shoulder_roll, Parent of shoulder_yaw) ---
    cap_parts: list[bd.Part] = []
    # shoulder_roll output (-Y) & idler (+Y) hubs (Y = ±(15.5 .. 19.0))
    for h in build_qdd_output_hubs(QDD_76, T_STEEL, double_shear=True, label=f"{tag}_shoulder_roll_hub"):
        cap_parts.append(bd.Pos(xc, 0.0, Z_SHOULDER) * bd.Rot(90, 0, 0) * h)

    # Twin shoulder_roll child cheeks (Y = -22..-19 and Y = +19..+22, extending down from Z=1355 to Z=1295)
    # Explicit basis: local X -> +X, local Y -> -Z (downward!), local Z -> +Y:
    # Check right-hand rule: x_dir=(1,0,0), z_dir=(0,1,0) -> y_dir = (0,1,0)x(1,0,0) = (0,0,-1) = -Z!! PERFECT!
    y_sr_child = y_sr_in + T_STEEL + CHEEK_AXIAL_GAP  # 19.0
    sr_c_proto = _shoulder_roll_child_cheek()
    c_f = bd.Location(bd.Plane(origin=(xc, -y_sr_child - T_STEEL, Z_SHOULDER), x_dir=(1, 0, 0), z_dir=(0, 1, 0))) * sr_c_proto
    c_f.label = f"{tag}_shoulder_roll_child_cheek_front"
    c_r = bd.Location(bd.Plane(origin=(xc, y_sr_child, Z_SHOULDER), x_dir=(1, 0, 0), z_dir=(0, 1, 0))) * sr_c_proto
    c_r.label = f"{tag}_shoulder_roll_child_cheek_rear"
    cap_parts.extend([c_f, c_r])

    # Horizontal yaw deck plate (Z = 1295 .. 1298, fits cleanly between Y = -19 .. +19)
    yaw_deck = bd.Pos(xc, 0.0, Z_SHOULDER_YAW_TOP) * _shoulder_yaw_deck()
    yaw_deck.label = f"{tag}_shoulder_yaw_deck"
    cap_parts.append(yaw_deck)

    # shoulder_yaw QDD-56 stator mounted beneath yaw deck (Z = 1271 .. 1295)
    z_sy_c = Z_SHOULDER_YAW_TOP - QDD_56["stator_len"] / 2.0  # 1283.0
    for p in build_qdd_stator(QDD_56, label=f"{tag}_shoulder_yaw_actuator"):
        cap_parts.append(bd.Pos(xc, 0.0, z_sy_c) * p)

    # --- 3. upper_arm (Humerus Ø28 Round CF Tube + 3D-Printed PETG-CF Lugs + Elbow Parent Cheeks) ---
    ua_parts: list[bd.Part] = []
    # shoulder_yaw output hub (downward: Z = 1265.0 .. 1270.5)
    for h in build_qdd_output_hubs(QDD_56, parent_cheek_t=5.0, double_shear=False, label=f"{tag}_shoulder_yaw_hub"):
        ua_parts.append(bd.Pos(xc, 0.0, z_sy_c) * bd.Rot(180, 0, 0) * h)

    # 3D-printed PETG-CF upper humerus cap lug (flange flush at Z = 1265.0, socket opens downward Z = 1223..1255)
    h_top_lug = printed_humerus_top_lug(label=f"{tag}_humerus_upper_lug")
    ua_parts.append(bd.Pos(xc, 0.0, Z_SHOULDER_YAW_OUT) * bd.Rot(180, 0, 0) * h_top_lug)

    # 3D-printed PETG-CF lower humerus elbow lug (tang base Z = 1081..1103, flare 1103..1110, socket 1110..1142)
    z_h_lo = Z_ELBOW + 36.0  # 1081.0
    h_lo_lug = printed_round_tang_lug(label=f"{tag}_humerus_lower_lug")
    ua_parts.append(bd.Pos(xc, 0.0, z_h_lo) * h_lo_lug)

    # Off-the-shelf Ø28x2 mm Round Carbon Fiber Humerus Tube (Z = 1110.5 .. 1254.5, L = 144.0 mm)
    z_hum_bot = z_h_lo + 22.0 + 7.0 + 0.5   # 1110.5
    z_hum_top = Z_SHOULDER_YAW_OUT - 10.0 - 0.5  # 1254.5
    ua_parts.append(
        bd.Pos(xc, 0.0, z_hum_bot)
        * round_cf_tube(z_hum_top - z_hum_bot, od=HUMERUS_TUBE_OD, wall=HUMERUS_TUBE_WALL, label=f"{tag}_humerus_cf_tube")
    )

    # Twin 3 mm steel elbow_pitch parent cheeks (X_local = ±(12..15), Z = 1045 up to 1103)
    # Explicit basis: local X -> +Y, local Y -> +Z, local Z -> +X
    x_el_in = QDD_56["stator_len"] / 2.0  # 12.0
    el_p_proto = _elbow_parent_cheek()
    el_p_pos = bd.Location(bd.Plane(origin=(xc + x_el_in, 0.0, Z_ELBOW), x_dir=(0, 1, 0), z_dir=(1, 0, 0))) * el_p_proto
    el_p_pos.label = f"{tag}_elbow_parent_cheek_pos"
    el_p_neg = bd.Location(bd.Plane(origin=(xc - x_el_in - T_STEEL, 0.0, Z_ELBOW), x_dir=(0, 1, 0), z_dir=(1, 0, 0))) * el_p_proto
    el_p_neg.label = f"{tag}_elbow_parent_cheek_neg"
    ua_parts.extend([el_p_pos, el_p_neg])

    # elbow_pitch QDD-56 stator (axis along +X, centered at (xc, 0, Z_ELBOW))
    for p in build_qdd_stator(QDD_56, label=f"{tag}_elbow_pitch_actuator"):
        ua_parts.append(bd.Pos(xc, 0.0, Z_ELBOW) * bd.Rot(0, 90, 0) * p)

    # --- 4. forearm (Twin Ø16 Round CF Tubes + 3D-Printed Dual-Bore Lugs + Plasma Cheeks) ---
    fa_parts: list[bd.Part] = []
    # elbow_pitch output & idler hubs (X_local = ±(12.5 .. 16.0))
    for h in build_qdd_output_hubs(QDD_56, T_STEEL, double_shear=True, label=f"{tag}_elbow_pitch_hub"):
        fa_parts.append(bd.Pos(xc, 0.0, Z_ELBOW) * bd.Rot(0, 90, 0) * h)

    # Twin 3 mm steel elbow_pitch child cheeks (X_local = ±(16..19), Z = 1045 down to 987)
    # Explicit basis: local X -> -Y, local Y -> -Z, local Z -> +X (check: z x x = (1,0,0)x(0,-1,0) = (0,0,-1) = -Z!)
    x_el_child = x_el_in + T_STEEL + CHEEK_AXIAL_GAP  # 16.0
    el_c_proto = _elbow_child_cheek()
    el_c_pos = bd.Location(bd.Plane(origin=(xc + x_el_child, 0.0, Z_ELBOW), x_dir=(0, -1, 0), z_dir=(1, 0, 0))) * el_c_proto
    el_c_pos.label = f"{tag}_elbow_child_cheek_pos"
    el_c_neg = bd.Location(bd.Plane(origin=(xc - x_el_child - T_STEEL, 0.0, Z_ELBOW), x_dir=(0, -1, 0), z_dir=(1, 0, 0))) * el_c_proto
    el_c_neg.label = f"{tag}_elbow_child_cheek_neg"
    fa_parts.extend([el_c_pos, el_c_neg])

    # 3D-printed PETG-CF Forearm Upper Dual-Bore Lug (inverted: base Z = 987..1009, sockets Z = 961..987)
    z_fa_up = Z_ELBOW - 36.0  # 1009.0
    fa_up_lug = printed_twin_forearm_lug(tang_w=32.0, block_w=32.0, base_h=22.0, socket_depth=26.0, label=f"{tag}_forearm_upper_lug")
    fa_parts.append(bd.Pos(xc, 0.0, z_fa_up) * bd.Rot(180, 0, 0) * fa_up_lug)

    # 3D-printed PETG-CF Forearm Lower Dual-Bore Lug (upright: tang 24 mm Z = 821..843, flare 9 mm 843..852, sockets 852..878)
    z_fa_lo = Z_WRIST + 36.0  # 821.0
    fa_lo_lug = printed_twin_forearm_lug(tang_w=24.0, block_w=32.0, base_h=22.0, socket_depth=26.0, label=f"{tag}_forearm_lower_lug")
    fa_parts.append(bd.Pos(xc, 0.0, z_fa_lo) * fa_lo_lug)

    # Twin Off-the-Shelf Ø16x1.5 mm Round CF Forearm Tubes (Y = ±20 mm, Z = 852.5 .. 986.5, L = 134.0 mm)
    z_fa_tbot = z_fa_lo + 22.0 + 9.0 + 0.5   # 852.5
    z_fa_ttop = z_fa_up - 22.0 - 0.5         # 986.5
    for y_tag, yy in (("front", -FOREARM_TUBE_Y_OFFSET), ("rear", FOREARM_TUBE_Y_OFFSET)):
        fa_parts.append(
            bd.Pos(xc, yy, z_fa_tbot)
            * round_cf_tube(
                z_fa_ttop - z_fa_tbot, od=FOREARM_TUBE_OD, wall=FOREARM_TUBE_WALL,
                label=f"{tag}_forearm_cf_tube_{y_tag}",
            )
        )

    # Twin 3 mm steel wrist_pitch parent cheeks (X_local = ±(12..15), Z = 785 up to 843)
    wr_p_proto = _wrist_parent_cheek()
    wr_p_pos = bd.Location(bd.Plane(origin=(xc + x_el_in, 0.0, Z_WRIST), x_dir=(0, 1, 0), z_dir=(1, 0, 0))) * wr_p_proto
    wr_p_pos.label = f"{tag}_wrist_parent_cheek_pos"
    wr_p_neg = bd.Location(bd.Plane(origin=(xc - x_el_in - T_STEEL, 0.0, Z_WRIST), x_dir=(0, 1, 0), z_dir=(1, 0, 0))) * wr_p_proto
    wr_p_neg.label = f"{tag}_wrist_parent_cheek_neg"
    fa_parts.extend([wr_p_pos, wr_p_neg])

    # wrist_pitch QDD-56 stator (axis along +X, centered at (xc, 0, Z_WRIST))
    for p in build_qdd_stator(QDD_56, label=f"{tag}_wrist_pitch_actuator"):
        fa_parts.append(bd.Pos(xc, 0.0, Z_WRIST) * bd.Rot(0, 90, 0) * p)

    # --- 5. hand (3 mm Plasma Steel Utility Gripper Hand, Z = 672 .. 785) ---
    hd_parts: list[bd.Part] = []
    # wrist_pitch output & idler hubs (X_local = ±(12.5 .. 16.0))
    for h in build_qdd_output_hubs(QDD_56, T_STEEL, double_shear=True, label=f"{tag}_wrist_pitch_hub"):
        hd_parts.append(bd.Pos(xc, 0.0, Z_WRIST) * bd.Rot(0, 90, 0) * h)

    # Twin contoured 3 mm plasma steel hand side plates (X_local = ±(16..19), thumb pointing toward -Y front!)
    # Explicit basis: local X -> +Y (so local X=-32 thumb goes to -Y front!), local Y -> -Z (downward!):
    # Check: x_dir=(0,1,0), y_dir=(0,0,-1) -> z_dir = x_dir x y_dir = (-1,0,0)!
    hand_proto = _hand_side_plate()
    h_pos = bd.Location(bd.Plane(origin=(xc + x_el_child + T_STEEL, 0.0, Z_WRIST), x_dir=(0, 1, 0), z_dir=(-1, 0, 0))) * hand_proto
    h_pos.label = f"{tag}_hand_plate_pos"
    h_neg = bd.Location(bd.Plane(origin=(xc - x_el_child, 0.0, Z_WRIST), x_dir=(0, 1, 0), z_dir=(-1, 0, 0))) * hand_proto
    h_neg.label = f"{tag}_hand_plate_neg"
    hd_parts.extend([h_pos, h_neg])

    # Palm bridge plate (Z = Z_WRIST - 42 .. Z_WRIST - 39 = 743..746, clears wrist QDD-56 bottom 757 by 11 mm!)
    palm_b = bd.Pos(xc, 0.0, Z_WRIST - 42.0) * _hand_palm_bridge()
    palm_b.label = f"{tag}_hand_palm_bridge"
    hd_parts.append(palm_b)

    # Anti-slip rubber grip pad between finger tips & thumb tip
    grip_f = bd.Pos(xc, 13.0, Z_WRIST - 92.0) * bd.Box(32.0, 14.0, 32.0)
    grip_f.label = f"{tag}_hand_finger_pad"
    apply_rubber(grip_f)
    grip_t = bd.Pos(xc, -22.0, Z_WRIST - 76.0) * bd.Box(32.0, 10.0, 22.0)
    grip_t.label = f"{tag}_hand_thumb_pad"
    apply_rubber(grip_t)
    hd_parts.extend([grip_f, grip_t])

    return {
        f"{tag}_shoulder_carrier": sc_parts,
        f"{tag}_upper_arm_cap": cap_parts,
        f"{tag}_upper_arm": ua_parts,
        f"{tag}_forearm": fa_parts,
        f"{tag}_hand": hd_parts,
    }


def get_arm_plasma_plates() -> list[tuple[str, str, int, bd.Part]]:
    """Return unique arm plasma-cut plates `(name, stock, qty_both_arms, flat_solid)` for DXF nesting."""
    return [
        ("shoulder_pitch_hub_plate", "steel_3mm", 2, _shoulder_pitch_hub_plate()),
        ("shoulder_roll_parent_cheek", "steel_3mm", 4, _shoulder_roll_parent_cheek()),
        ("shoulder_roll_child_cheek", "steel_3mm", 4, _shoulder_roll_child_cheek()),
        ("shoulder_yaw_deck", "steel_3mm", 2, _shoulder_yaw_deck()),
        ("elbow_parent_cheek", "steel_3mm", 4, _elbow_parent_cheek()),
        ("elbow_child_cheek", "steel_3mm", 4, _elbow_child_cheek()),
        ("wrist_parent_cheek", "steel_3mm", 4, _wrist_parent_cheek()),
        ("hand_side_plate", "steel_3mm", 4, _hand_side_plate()),
        ("hand_palm_bridge", "steel_3mm", 2, _hand_palm_bridge()),
    ]


@model
def arm_left_preview():
    """Standalone Left 5-DOF Arm preview."""
    children = [bd.Compound(children=p, label=k) for k, p in build_arm_links(1).items()]
    return bd.Compound(children=children, label="arm_left")


if __name__ == "__main__":
    arm_left_preview()
