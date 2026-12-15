"""Full 6-DOF bipedal leg sub-assemblies for Forge-H1 (Left and Right).

Kinematic chain (per leg, centered at X = side * 115.0 mm):
  pelvis -> hip_yaw -> hip_yaw_clevis
         -> hip_roll -> hip_roll_carrier
         -> hip_pitch -> thigh (40x40 square CF tube + CNC 6061 lugs + 6 mm plasma Al cheeks)
         -> knee_pitch -> shin (Ø36 round CF tube + CNC 6061 lugs + plasma cheeks)
         -> ankle_pitch -> ankle_gimbal (3 mm plasma steel universal gimbal)
         -> ankle_roll -> foot (3 mm plasma steel arch/sole + vulcanized rubber tread)
"""

from __future__ import annotations

import math

import build123d as bd
from cad import model

from lib.actuators import build_qdd_output_hubs, build_qdd_stator
from lib.materials import apply_plasma_aluminum, apply_plasma_steel, apply_rubber
from lib.plasma_plate import make_plasma_cheek_plate
from lib.specs import (
    CHEEK_AXIAL_GAP,
    FEMUR_TUBE_OD,
    FEMUR_TUBE_R,
    FEMUR_TUBE_WALL,
    FOOT_LEN_BACK,
    FOOT_LEN_FRONT,
    FOOT_PAD_T,
    FOOT_SOLE_Z0,
    FOOT_SOLE_Z1,
    FOOT_WIDTH,
    HOLE_M6,
    HOLE_M8,
    HUB_AXIAL_GAP,
    QDD_100,
    QDD_56,
    QDD_76,
    T_ALU,
    T_STEEL,
    TIBIA_TUBE_OD,
    TIBIA_TUBE_WALL,
    X_HIP,
    Y_HIP_ROLL,
    Z_ANKLE_PITCH,
    Z_ANKLE_ROLL,
    Z_HIP_PITCH,
    Z_HIP_ROLL,
    Z_KNEE,
    Z_PELVIS_BOT,
    Z_PELVIS_CORE_Z0,
)
from lib.tubes import cnc_round_tube_lug, cnc_square_tube_lug, round_cf_tube, square_cf_tube


# ---------------------------------------------------------------------------
# Plasma-Cut Flat Plate Factories (in XY plane, Z = 0..t, reused for DXF nesting!)
# ---------------------------------------------------------------------------
def _hip_yaw_bridge_plate() -> bd.Part:
    """3 mm steel horizontal bridge connecting hip_yaw output hub (Y=0) to hip_roll clevis (Y=76)."""
    # Spans X = -34..+34, Y = -32..+96
    pts = [
        (-30.0, -30.0),
        (30.0, -30.0),
        (34.0, 56.0),
        (34.0, 96.0),
        (-34.0, 96.0),
        (-34.0, 56.0),
    ]
    with bd.BuildSketch() as sk:
        bd.Polygon(*pts, align=None)
        bd.fillet(sk.vertices(), 8.0)
        # Hip yaw output bolt ring at (0, 0)
        bd.Circle(10.0, mode=bd.Mode.SUBTRACT)
        ring = [(18.0 * math.cos(2 * math.pi * i / 6), 18.0 * math.sin(2 * math.pi * i / 6)) for i in range(6)]
        with bd.Locations(*ring):
            bd.Circle(HOLE_M6 / 2.0, mode=bd.Mode.SUBTRACT)
        # Weight relief slot in mid-bridge
        with bd.Locations((0.0, 35.0)):
            bd.RectangleRounded(30.0, 22.0, 6.0, mode=bd.Mode.SUBTRACT)
        # Aft tab holes over hip_roll cheeks
        with bd.Locations((-20.0, 76.0), (20.0, 76.0)):
            bd.Circle(HOLE_M8 / 2.0, mode=bd.Mode.SUBTRACT)
    solid = bd.extrude(sk.sketch, amount=T_STEEL)
    solid.label = "hip_yaw_bridge_plate"
    return apply_plasma_steel(solid)


def _hip_roll_parent_cheek() -> bd.Part:
    """3 mm steel vertical cheek hanging from bridge (Z=911) to hip_roll QDD_76 (Z=855)."""
    # Local Y = upward (+Z in world), eye at (0, 0) -> Z=855, arm extends to Y = 911 - 855 = 56 mm
    return make_plasma_cheek_plate(
        joint_r=42.0,
        arm_len=56.0,
        arm_w=64.0,
        bore_d=QDD_76["bore_od"],
        thickness=T_STEEL,
        bolt_ring_r=33.0,
        bolt_ring_n=6,
        bolt_ring_d=HOLE_M6,
        arm_holes=[(-20.0, 48.0, HOLE_M6), (20.0, 48.0, HOLE_M6)],
        material="steel",
        label="hip_roll_parent_cheek",
    )


def _hip_roll_child_cheek() -> bd.Part:
    """3 mm steel transverse plate bolted to hip_roll output/idler hub & hip_pitch carrier."""
    # Local X = world X (-24..+24), Local Y = world Z relative to Z_HIP_ROLL=855 (-47..+40)
    with bd.BuildSketch() as sk:
        pts = [
            (-24.0, -47.0),
            (24.0, -47.0),
            (24.0, 40.0),
            (-24.0, 40.0),
        ]
        bd.Polygon(*pts, align=None)
        bd.fillet(sk.vertices(), 6.0)
        # Central hub pilot & 6-bolt ring
        bd.Circle(10.0, mode=bd.Mode.SUBTRACT)
        ring = [(17.5 * math.cos(2 * math.pi * i / 6), 17.5 * math.sin(2 * math.pi * i / 6)) for i in range(6)]
        with bd.Locations(*ring):
            bd.Circle(HOLE_M6 / 2.0, mode=bd.Mode.SUBTRACT)
    solid = bd.extrude(sk.sketch, amount=T_STEEL)
    solid.label = "hip_roll_child_cheek"
    return apply_plasma_steel(solid)


def _hip_roll_lower_strap() -> bd.Part:
    """3 mm steel bottom tie strap linking front & rear hip_roll child cheeks below QDD_76."""
    # X = -24..+24 (48 mm), Y = +51..+101 (50 mm)
    with bd.BuildSketch() as sk:
        bd.RectangleRounded(48.0, 50.0, 5.0)
        bd.RectangleRounded(22.0, 24.0, 5.0, mode=bd.Mode.SUBTRACT)
    solid = bd.extrude(sk.sketch, amount=T_STEEL)
    solid.label = "hip_roll_lower_strap"
    return apply_plasma_steel(solid)


def _hip_pitch_parent_cheek() -> bd.Part:
    """6 mm plasma Al cheek plate extending forward from hip_roll front cheek (Y=+51) to hip_pitch (Y=0)."""
    # Local Y runs along +Y (aft from hip_pitch center at (0,0) to Y = +51.0 mm)
    return make_plasma_cheek_plate(
        joint_r=53.0,
        arm_len=51.0,
        arm_w=76.0,
        bore_d=QDD_100["bore_od"],
        thickness=T_ALU,
        bolt_ring_r=43.5,
        bolt_ring_n=6,
        bolt_ring_d=HOLE_M6,
        arm_holes=[],
        material="aluminum",
        label="hip_pitch_parent_cheek",
    )


def _thigh_upper_cheek() -> bd.Part:
    """6 mm plasma Al double-shear hip_pitch child cheek (Z=855 down to lug Z=771)."""
    # Eye at (0,0) -> arm extends 84 mm along +Y (mapped to -Z in world)
    return make_plasma_cheek_plate(
        joint_r=42.0,
        arm_len=84.0,
        arm_w=50.0,
        bore_d=20.0,
        thickness=T_ALU,
        bolt_ring_r=24.0,
        bolt_ring_n=6,
        bolt_ring_d=HOLE_M6,
        arm_holes=[(-14.0, 62.0, HOLE_M8), (14.0, 62.0, HOLE_M8), (-14.0, 76.0, HOLE_M8), (14.0, 76.0, HOLE_M8)],
        material="aluminum",
        label="thigh_upper_cheek",
    )


def _thigh_lower_cheek() -> bd.Part:
    """6 mm plasma Al double-shear knee_pitch parent cheek (Z=472 up to lug Z=556)."""
    return make_plasma_cheek_plate(
        joint_r=54.0,
        arm_len=84.0,
        arm_w=50.0,
        bore_d=QDD_100["bore_od"],
        thickness=T_ALU,
        bolt_ring_r=44.0,
        bolt_ring_n=6,
        bolt_ring_d=HOLE_M6,
        arm_holes=[(-14.0, 62.0, HOLE_M8), (14.0, 62.0, HOLE_M8), (-14.0, 76.0, HOLE_M8), (14.0, 76.0, HOLE_M8)],
        material="aluminum",
        label="thigh_lower_cheek",
    )


def _shin_upper_cheek() -> bd.Part:
    """6 mm plasma Al double-shear knee_pitch child cheek (Z=472 down to tibia upper lug Z=388)."""
    return make_plasma_cheek_plate(
        joint_r=42.0,
        arm_len=84.0,
        arm_w=50.0,
        bore_d=20.0,
        thickness=T_ALU,
        bolt_ring_r=24.0,
        bolt_ring_n=6,
        bolt_ring_d=HOLE_M6,
        arm_holes=[(-14.0, 62.0, HOLE_M8), (14.0, 62.0, HOLE_M8), (-14.0, 76.0, HOLE_M8), (14.0, 76.0, HOLE_M8)],
        material="aluminum",
        label="shin_upper_cheek",
    )


def _shin_lower_cheek() -> bd.Part:
    """3 mm plasma steel double-shear ankle_pitch parent cheek (Z=116 up to tibia lower lug Z=188)."""
    return make_plasma_cheek_plate(
        joint_r=42.0,
        arm_len=72.0,
        arm_w=50.0,
        bore_d=QDD_76["bore_od"],
        thickness=T_STEEL,
        bolt_ring_r=33.0,
        bolt_ring_n=6,
        bolt_ring_d=HOLE_M6,
        arm_holes=[(-14.0, 50.0, HOLE_M8), (14.0, 50.0, HOLE_M8), (-14.0, 64.0, HOLE_M8), (14.0, 64.0, HOLE_M8)],
        material="steel",
        label="shin_lower_cheek",
    )


def _ankle_gimbal_side_cheek() -> bd.Part:
    """3 mm plasma steel ankle_pitch child cheek connecting ankle_pitch (Z=120) to gimbal deck (Z=72.5)."""
    return make_plasma_cheek_plate(
        joint_r=30.0,
        arm_len=47.5,
        arm_w=34.0,
        bore_d=14.0,
        thickness=T_STEEL,
        bolt_ring_r=17.5,
        bolt_ring_n=6,
        bolt_ring_d=HOLE_M6,
        arm_holes=[],
        material="steel",
        label="ankle_gimbal_side_cheek",
    )


def _ankle_gimbal_deck() -> bd.Part:
    """3 mm plasma steel horizontal bridge inside ankle_gimbal (X=-19..+19, Y=-15..+15)."""
    with bd.BuildSketch() as sk:
        bd.RectangleRounded(38.0, 30.0, 4.0)
        bd.Circle(6.0, mode=bd.Mode.SUBTRACT)
    solid = bd.extrude(sk.sketch, amount=T_STEEL)
    solid.label = "ankle_gimbal_deck"
    return apply_plasma_steel(solid)


def _ankle_roll_parent_cheek() -> bd.Part:
    """3 mm plasma steel cheek hanging from gimbal deck (Z=72.5) around ankle_roll QDD_56 (Z=42)."""
    return make_plasma_cheek_plate(
        joint_r=30.0,
        arm_len=30.5,
        arm_w=38.0,
        bore_d=QDD_56["bore_od"],
        thickness=T_STEEL,
        bolt_ring_r=24.0,
        bolt_ring_n=6,
        bolt_ring_d=HOLE_M6,
        arm_holes=[],
        material="steel",
        label="ankle_roll_parent_cheek",
    )


def _foot_sole_plate() -> bd.Part:
    """3 mm plasma steel foot sole plate (Y = -140..+90, X = -52..+52)."""
    # Tapered ergonomic humanoid foot profile (wider forefoot, slightly narrower heel)
    pts = [
        (-52.0, -140.0),
        (52.0, -140.0),
        (52.0, -25.0),
        (46.0, 90.0),
        (-46.0, 90.0),
        (-52.0, -25.0),
    ]
    with bd.BuildSketch() as sk:
        bd.Polygon(*pts, align=None)
        bd.fillet(sk.vertices(), 18.0)
        # Lightening windows in toe & heel (keeping wide perimeter load ring)
        with bd.Locations((0.0, -82.0)):
            bd.RectangleRounded(42.0, 52.0, 10.0, mode=bd.Mode.SUBTRACT)
        with bd.Locations((0.0, 52.0)):
            bd.RectangleRounded(38.0, 30.0, 8.0, mode=bd.Mode.SUBTRACT)
        # Sole tread mounting bolt holes (M6)
        bolts = [(-34.0, -118.0), (34.0, -118.0), (-36.0, -40.0), (36.0, -40.0), (-30.0, 74.0), (30.0, 74.0)]
        with bd.Locations(*bolts):
            bd.Circle(HOLE_M6 / 2.0, mode=bd.Mode.SUBTRACT)
    solid = bd.extrude(sk.sketch, amount=T_STEEL)
    solid.label = "foot_sole_plate"
    return apply_plasma_steel(solid)


def _foot_rubber_pad() -> bd.Part:
    """6 mm vulcanized anti-slip rubber sole tread beneath steel sole (Z = 0 .. 6)."""
    pts = [
        (-51.0, -139.0),
        (51.0, -139.0),
        (51.0, -25.0),
        (45.0, 89.0),
        (-45.0, 89.0),
        (-51.0, -25.0),
    ]
    with bd.BuildSketch() as sk:
        bd.Polygon(*pts, align=None)
        bd.fillet(sk.vertices(), 17.0)
        # Transverse grip tread grooves
        for gy in (-110.0, -80.0, -50.0, -20.0, 15.0, 45.0):
            with bd.Locations((0.0, gy)):
                bd.RectangleRounded(76.0, 5.0, 2.0, mode=bd.Mode.SUBTRACT)
    solid = bd.extrude(sk.sketch, amount=FOOT_PAD_T)
    solid.label = "foot_rubber_pad"
    return apply_rubber(solid)


def _foot_ankle_bulkhead() -> bd.Part:
    """3 mm plasma steel transverse ankle clevis bulkhead welded/bolted on foot sole (Z = 9 .. 66)."""
    # Local X = world X (-41..+41), Local Y = world Z relative to Z_SOLE_Z1=9 (0 .. 54, axle at Y=33 -> Z=42)
    # 90° vertical base feet (8 mm tall) eliminate acute tips for clean CNC plasma piercing!
    pts = [
        (-41.0, 0.0),
        (41.0, 0.0),
        (41.0, 10.0),
        (24.0, 54.0),
        (-24.0, 54.0),
        (-41.0, 10.0),
    ]
    with bd.BuildSketch() as sk:
        bd.Polygon(*pts, align=None)
        top_v = [v for v in sk.vertices() if v.Y > 40.0]
        bd.fillet(top_v, 10.0)
        # Ankle roll output hub pilot & bolt pattern centered at (0, 33.0)
        with bd.Locations((0.0, 33.0)):
            bd.Circle(6.0, mode=bd.Mode.SUBTRACT)
        ring = [
            (13.5 * math.cos(2 * math.pi * i / 6), 33.0 + 13.5 * math.sin(2 * math.pi * i / 6))
            for i in range(6)
        ]
        with bd.Locations(*ring):
            bd.Circle(HOLE_M6 / 2.0, mode=bd.Mode.SUBTRACT)
    solid = bd.extrude(sk.sketch, amount=T_STEEL)
    solid.label = "foot_ankle_bulkhead"
    return apply_plasma_steel(solid)


def _foot_arch_rib() -> bd.Part:
    """3 mm plasma steel longitudinal foot arch stiffening rib (Y = -112..+72, height 18..28 mm)."""
    # Local X = world Y (-112..+72), Local Y = height above sole Z=9 (0..28)
    # 90° vertical 8 mm toe/heel lips eliminate acute plasma corners!
    pts = [
        (-112.0, 0.0),
        (72.0, 0.0),
        (72.0, 8.0),
        (60.0, 22.0),
        (20.0, 28.0),
        (-20.0, 28.0),
        (-96.0, 18.0),
        (-112.0, 8.0),
    ]
    with bd.BuildSketch() as sk:
        bd.Polygon(*pts, align=None)
        top_v = [v for v in sk.vertices() if v.Y > 12.0]
        bd.fillet(top_v, 5.0)
        # Weight relief cutouts with generous >= 5 mm plasma webs
        with bd.Locations((-56.0, 11.0)):
            bd.RectangleRounded(32.0, 9.0, 3.5, mode=bd.Mode.SUBTRACT)
        with bd.Locations((36.0, 11.0)):
            bd.RectangleRounded(22.0, 9.0, 3.5, mode=bd.Mode.SUBTRACT)
    solid = bd.extrude(sk.sketch, amount=T_STEEL)
    solid.label = "foot_arch_rib"
    return apply_plasma_steel(solid)


# ---------------------------------------------------------------------------
# Link Builders (Placed in World Coordinates for side = +1 Left, -1 Right)
# ---------------------------------------------------------------------------
def build_leg_links(side: int) -> dict[str, list[bd.Part]]:
    """Build all 6 rigid links of one leg in world standing coordinates.

    `side = +1` -> Left leg (`X = +115`), `side = -1` -> Right leg (`X = -115`).
    Returns dict mapping short link names to lists of placed Parts.
    """
    tag = "l" if side > 0 else "r"
    xc = side * X_HIP

    # --- 1. hip_yaw_clevis ---
    hy_parts: list[bd.Part] = []
    # hip_yaw output hub (extends DOWN from Z = 920.5 to 914.0 -> flip QDD_76 output hub!)
    z_hy_c = Z_PELVIS_CORE_Z0 + QDD_76["stator_len"] / 2.0  # 936.0
    for h in build_qdd_output_hubs(QDD_76, T_STEEL, double_shear=False, label=f"{tag}_hip_yaw_hub"):
        hy_parts.append(bd.Pos(xc, 0.0, z_hy_c) * bd.Rot(180, 0, 0) * h)

    # Horizontal bridge plate (Z = 911.0 .. 914.0)
    z_bridge = Z_PELVIS_BOT - CHEEK_AXIAL_GAP - T_STEEL - T_STEEL  # wait: check exact flush with hub!
    # Hub bottom is at z_hy_c - (stator_len/2 + T_STEEL + CHEEK_AXIAL_GAP) = 936 - (15 + 3 + 1) = 917.0!
    # WAIT: Pelvis bottom plate is Z = 918..921! So hub bottom at 917.0 is 1.0 mm below pelvis bottom plate!
    z_hub_bot = z_hy_c - (QDD_76["stator_len"] / 2.0 + T_STEEL + CHEEK_AXIAL_GAP)  # 917.0
    z_bridge_bot = z_hub_bot - T_STEEL  # 914.0 (plate spans 914.0 .. 917.0!)
    bridge = bd.Pos(xc, 0.0, z_bridge_bot) * _hip_yaw_bridge_plate()
    bridge.label = f"{tag}_hip_yaw_bridge"
    hy_parts.append(bridge)

    # Twin hip_roll parent cheeks (Y = +58..+61 and Y = +91..+94, top flush with z_bridge_bot = 914.0)
    # _hip_roll_parent_cheek has arm_len=56 (855+56 = 911 -> let's make arm_len = z_bridge_bot - Z_HIP_ROLL = 59.0!)
    hr_cheek_proto = make_plasma_cheek_plate(
        joint_r=42.0,
        arm_len=z_bridge_bot - Z_HIP_ROLL,
        arm_w=64.0,
        bore_d=QDD_76["bore_od"],
        thickness=T_STEEL,
        bolt_ring_r=33.0,
        bolt_ring_n=6,
        bolt_ring_d=HOLE_M6,
        arm_holes=[(-20.0, 50.0, HOLE_M6), (20.0, 50.0, HOLE_M6)],
        material="steel",
        label=f"{tag}_hip_roll_parent_cheek",
    )
    # Rotate XY -> XZ with local Z going along +Y: Rot(-90, 0, 0) maps (x,y,z) -> (x, z, -y) -> wrong sign on y!
    # Rot(90, 0, 0) maps (x, y, z) -> (x, -z, y): local Y -> +Z, local Z -> -Y!
    hr_cheek_rot = bd.Rot(90, 0, 0) * hr_cheek_proto
    # Front cheek spans Y = Y_HIP_ROLL - 18 .. Y_HIP_ROLL - 15 (58..61) -> place local z=0 at Y = 61
    c_front = bd.Pos(xc, Y_HIP_ROLL - QDD_76["stator_len"] / 2.0, Z_HIP_ROLL) * hr_cheek_rot
    c_front.label = f"{tag}_hip_roll_parent_cheek_front"
    # Rear cheek spans Y = Y_HIP_ROLL + 15 .. Y_HIP_ROLL + 18 (91..94) -> place local z=0 at Y = 94
    c_rear = bd.Pos(xc, Y_HIP_ROLL + QDD_76["stator_len"] / 2.0 + T_STEEL, Z_HIP_ROLL) * hr_cheek_rot
    c_rear.label = f"{tag}_hip_roll_parent_cheek_rear"
    hy_parts.extend([c_front, c_rear])

    # hip_roll QDD-76 stator (axis along -Y, centered at (xc, Y_HIP_ROLL, Z_HIP_ROLL))
    for p in build_qdd_stator(QDD_76, label=f"{tag}_hip_roll_actuator"):
        hy_parts.append(bd.Pos(xc, Y_HIP_ROLL, Z_HIP_ROLL) * bd.Rot(90, 0, 0) * p)

    # --- 2. hip_roll_carrier ---
    hr_parts: list[bd.Part] = []
    # hip_roll output (-Y front) & idler (+Y rear) hubs
    for h in build_qdd_output_hubs(QDD_76, T_STEEL, double_shear=True, label=f"{tag}_hip_roll_hub"):
        hr_parts.append(bd.Pos(xc, Y_HIP_ROLL, Z_HIP_ROLL) * bd.Rot(90, 0, 0) * h)

    # Front & rear hip_roll child cheeks (Y = +54..+57 and Y = +95..+98)
    # Wait: check hub outer faces! Y_HIP_ROLL ± (15 + 3 + 1) = 76 ± 19 = +57.0 (front) and +95.0 (rear)!
    # Front child cheek sits at Y = +54.0 .. +57.0 (3.0 mm behind QDD_100 rear at +48 -> 6.0 mm clear!)
    # Rear child cheek sits at Y = +95.0 .. +98.0!
    y_hr_front_out = Y_HIP_ROLL - (QDD_76["stator_len"] / 2.0 + T_STEEL + CHEEK_AXIAL_GAP)  # 57.0
    y_hr_rear_out = Y_HIP_ROLL + (QDD_76["stator_len"] / 2.0 + T_STEEL + CHEEK_AXIAL_GAP)   # 95.0
    hr_child_rot = bd.Rot(90, 0, 0) * _hip_roll_child_cheek()
    hr_c_f = bd.Pos(xc, y_hr_front_out, Z_HIP_ROLL) * hr_child_rot  # spans 54..57
    hr_c_f.label = f"{tag}_hip_roll_child_cheek_front"
    hr_c_r = bd.Pos(xc, y_hr_rear_out + T_STEEL, Z_HIP_ROLL) * hr_child_rot  # spans 95..98
    hr_c_r.label = f"{tag}_hip_roll_child_cheek_rear"
    hr_parts.extend([hr_c_f, hr_c_r])

    # Bottom tie strap bridging Y = +54..+98 (length 44 mm) at Z = Z_HIP_ROLL - 50 .. -47 (805..808)
    strap = bd.Pos(xc, Y_HIP_ROLL, Z_HIP_ROLL - 50.0) * _hip_roll_lower_strap()
    strap.label = f"{tag}_hip_roll_lower_strap"
    hr_parts.append(strap)

    # Twin 6 mm plasma Al hip_pitch parent cheeks (X_local = ±(18..24), Y = 0..+54.0)
    hp_cheek_proto = make_plasma_cheek_plate(
        joint_r=53.0,
        arm_len=y_hr_front_out - T_STEEL,  # 54.0 mm -> touches front face of front child cheek flush!
        arm_w=76.0,
        bore_d=QDD_100["bore_od"],
        thickness=T_ALU,
        bolt_ring_r=43.5,
        bolt_ring_n=6,
        bolt_ring_d=HOLE_M6,
        arm_holes=[],
        material="aluminum",
        label=f"{tag}_hip_pitch_parent_cheek",
    )
    # Map local XY -> YZ with local Y -> +Y and local Z -> +X: Rot(0, 90, 0) maps (x,y,z) -> (z, y, -x)!
    hp_cheek_rot = bd.Rot(0, 90, 0) * hp_cheek_proto
    x_hp_in = QDD_100["stator_len"] / 2.0  # 18.0
    hp_p_pos = bd.Pos(xc + x_hp_in, 0.0, Z_HIP_PITCH) * hp_cheek_rot
    hp_p_pos.label = f"{tag}_hip_pitch_parent_cheek_pos"
    hp_p_neg = bd.Pos(xc - x_hp_in - T_ALU, 0.0, Z_HIP_PITCH) * hp_cheek_rot
    hp_p_neg.label = f"{tag}_hip_pitch_parent_cheek_neg"
    hr_parts.extend([hp_p_pos, hp_p_neg])

    # hip_pitch QDD-100 stator (axis along +X, centered at (xc, 0, Z_HIP_PITCH))
    for p in build_qdd_stator(QDD_100, label=f"{tag}_hip_pitch_actuator"):
        hr_parts.append(bd.Pos(xc, 0.0, Z_HIP_PITCH) * bd.Rot(0, 90, 0) * p)

    # --- 3. thigh (40x40 Square CF Tube + CNC 6061 Aluminum Lugs + 6 mm Plasma Al Cheeks) ---
    th_parts: list[bd.Part] = []
    # hip_pitch output (+X) & idler (-X) hubs
    for h in build_qdd_output_hubs(QDD_100, T_ALU, double_shear=True, label=f"{tag}_hip_pitch_hub"):
        th_parts.append(bd.Pos(xc, 0.0, Z_HIP_PITCH) * bd.Rot(0, 90, 0) * h)

    # Upper thigh cheeks (hip_pitch child cheeks at X_local = ±(25..31), Z = 855 down to 771)
    # Map local Y -> -Z, local X -> Y, local Z -> +X:
    # Rot(0, 90, 0) maps (x,y,z)->(z, y, -x); add Rot(0, 0, 90) before: (x,y,z)->(-y, x, z)->(z, x, y) -> wait!
    # Let's compose explicitly: Rot(90, 0, 0) * Rot(0, 90, 0):
    # First Rot(0,90,0): (x,y,z) -> (z, y, -x)
    # Wait: Rot(0,90,0) * Rot(0,0,-90): first (x,y,z)->(y,-x,z), then (z, -x, -y)!
    # Check! Local +Y -> -Z (downward!), Local +X -> -Y, Local +Z -> +X! PERFECT!
    th_up_rot = bd.Rot(0, 90, 0) * bd.Rot(0, 0, -90) * _thigh_upper_cheek()
    x_hp_child_in = x_hp_in + T_ALU + CHEEK_AXIAL_GAP  # 25.0
    th_u_pos = bd.Pos(xc + x_hp_child_in, 0.0, Z_HIP_PITCH) * th_up_rot
    th_u_pos.label = f"{tag}_thigh_upper_cheek_pos"
    th_u_neg = bd.Pos(xc - x_hp_child_in - T_ALU, 0.0, Z_HIP_PITCH) * th_up_rot
    th_u_neg.label = f"{tag}_thigh_upper_cheek_neg"
    th_parts.extend([th_u_pos, th_u_neg])

    # CNC-machined 6061 Femur Upper Lug (inverted: base Z = 771..801, socket Z = 739..771)
    femur_up_lug = cnc_square_tube_lug(
        outer_w=50.0, outer_d=50.0, socket_depth=32.0, base_h=30.0, tang_w=50.0, bolt_d=9.0,
        label=f"{tag}_femur_upper_lug",
    )
    th_parts.append(bd.Pos(xc, 0.0, Z_HIP_PITCH - 54.0) * bd.Rot(180, 0, 0) * femur_up_lug)

    # CNC-machined 6061 Femur Lower Lug (upright: stepped tang 36 mm Z = 526..556, socket Z = 556..588)
    femur_lo_lug = cnc_square_tube_lug(
        outer_w=50.0, outer_d=50.0, socket_depth=32.0, base_h=30.0, tang_w=36.0, bolt_d=9.0,
        label=f"{tag}_femur_lower_lug",
    )
    th_parts.append(bd.Pos(xc, 0.0, Z_KNEE + 54.0) * femur_lo_lug)

    # Off-the-shelf 40x40x3 mm Square Carbon Fiber Femur Tube (Z = 556.5 .. 770.5, L = 214.0 mm)
    z_fem_bot = Z_KNEE + 54.0 + 30.0 + 0.5       # 556.5
    z_fem_top = Z_HIP_PITCH - 54.0 - 30.0 - 0.5  # 770.5
    femur_tube = bd.Pos(xc, 0.0, z_fem_bot) * square_cf_tube(
        z_fem_top - z_fem_bot,
        outer=FEMUR_TUBE_OD,
        wall=FEMUR_TUBE_WALL,
        corner_r=FEMUR_TUBE_R,
        label=f"{tag}_femur_cf_tube",
    )
    th_parts.append(femur_tube)

    # Lower thigh cheeks (knee_pitch parent cheeks at X_local = ±(18..24), Z = 472 up to 556)
    # Local +Y -> +Z, Local +Z -> +X: Rot(0, 90, 0) * Rot(0, 0, 90): (x,y,z)->(-y,x,z)->(z, x, y) -> Local +Y -> +Z!
    th_lo_rot = bd.Rot(0, 90, 0) * bd.Rot(0, 0, 90) * _thigh_lower_cheek()
    th_l_pos = bd.Pos(xc + x_hp_in, 0.0, Z_KNEE) * th_lo_rot
    th_l_pos.label = f"{tag}_thigh_lower_cheek_pos"
    th_l_neg = bd.Pos(xc - x_hp_in - T_ALU, 0.0, Z_KNEE) * th_lo_rot
    th_l_neg.label = f"{tag}_thigh_lower_cheek_neg"
    th_parts.extend([th_l_pos, th_l_neg])

    # knee_pitch QDD-100 stator (axis along +X, centered at (xc, 0, Z_KNEE))
    for p in build_qdd_stator(QDD_100, label=f"{tag}_knee_pitch_actuator"):
        th_parts.append(bd.Pos(xc, 0.0, Z_KNEE) * bd.Rot(0, 90, 0) * p)

    # --- 4. shin (Ø36 Round CF Tube + CNC 6061 Aluminum Lugs + Plasma Cheeks) ---
    sh_parts: list[bd.Part] = []
    # knee_pitch output & idler hubs
    for h in build_qdd_output_hubs(QDD_100, T_ALU, double_shear=True, label=f"{tag}_knee_pitch_hub"):
        sh_parts.append(bd.Pos(xc, 0.0, Z_KNEE) * bd.Rot(0, 90, 0) * h)

    # Upper shin cheeks (knee_pitch child cheeks at X_local = ±(25..31), Z = 472 down to 388)
    sh_up_rot = bd.Rot(0, 90, 0) * bd.Rot(0, 0, -90) * _shin_upper_cheek()
    sh_u_pos = bd.Pos(xc + x_hp_child_in, 0.0, Z_KNEE) * sh_up_rot
    sh_u_pos.label = f"{tag}_shin_upper_cheek_pos"
    sh_u_neg = bd.Pos(xc - x_hp_child_in - T_ALU, 0.0, Z_KNEE) * sh_up_rot
    sh_u_neg.label = f"{tag}_shin_upper_cheek_neg"
    sh_parts.extend([sh_u_pos, sh_u_neg])

    # CNC-machined 6061 Tibia Upper Lug (inverted: base Z = 388..418, socket Z = 352..388)
    tibia_up_lug = cnc_round_tube_lug(
        tube_od=TIBIA_TUBE_OD, collar_od=46.0, tang_w=50.0, tang_d=50.0,
        socket_depth=36.0, base_h=30.0, bolt_d=9.0, label=f"{tag}_tibia_upper_lug",
    )
    sh_parts.append(bd.Pos(xc, 0.0, Z_KNEE - 54.0) * bd.Rot(180, 0, 0) * tibia_up_lug)

    # CNC-machined 6061 Tibia Lower Lug (upright: stepped tang 30 mm Z = 158..188, socket Z = 188..224)
    tibia_lo_lug = cnc_round_tube_lug(
        tube_od=TIBIA_TUBE_OD, collar_od=46.0, tang_w=30.0, tang_d=50.0,
        socket_depth=36.0, base_h=30.0, bolt_d=9.0, label=f"{tag}_tibia_lower_lug",
    )
    sh_parts.append(bd.Pos(xc, 0.0, Z_ANKLE_PITCH + 42.0) * tibia_lo_lug)

    # Off-the-shelf Ø36x2 mm Round Carbon Fiber Tibia Tube (Z = 188.5 .. 387.5, L = 199.0 mm)
    z_tib_bot = Z_ANKLE_PITCH + 42.0 + 30.0 + 0.5  # 188.5
    z_tib_top = Z_KNEE - 54.0 - 30.0 - 0.5         # 387.5
    tibia_tube = bd.Pos(xc, 0.0, z_tib_bot) * round_cf_tube(
        z_tib_top - z_tib_bot, od=TIBIA_TUBE_OD, wall=TIBIA_TUBE_WALL, label=f"{tag}_tibia_cf_tube",
    )
    sh_parts.append(tibia_tube)

    # Lower shin cheeks (ankle_pitch parent cheeks, 3 mm steel at X_local = ±(15..18), Z = 116 up to 188)
    x_ap_in = QDD_76["stator_len"] / 2.0  # 15.0
    sh_lo_rot = bd.Rot(0, 90, 0) * bd.Rot(0, 0, 90) * _shin_lower_cheek()
    sh_l_pos = bd.Pos(xc + x_ap_in, 0.0, Z_ANKLE_PITCH) * sh_lo_rot
    sh_l_pos.label = f"{tag}_shin_lower_cheek_pos"
    sh_l_neg = bd.Pos(xc - x_ap_in - T_STEEL, 0.0, Z_ANKLE_PITCH) * sh_lo_rot
    sh_l_neg.label = f"{tag}_shin_lower_cheek_neg"
    sh_parts.extend([sh_l_pos, sh_l_neg])

    # ankle_pitch QDD-76 stator (axis along +X, centered at (xc, 0, Z_ANKLE_PITCH))
    for p in build_qdd_stator(QDD_76, label=f"{tag}_ankle_pitch_actuator"):
        sh_parts.append(bd.Pos(xc, 0.0, Z_ANKLE_PITCH) * bd.Rot(0, 90, 0) * p)

    # --- 5. ankle_gimbal (Universal 2-DOF Plasma Steel Gimbal) ---
    ag_parts: list[bd.Part] = []
    # ankle_pitch output & idler hubs (X_local = ±(15.5..19.0))
    for h in build_qdd_output_hubs(QDD_76, T_STEEL, double_shear=True, label=f"{tag}_ankle_pitch_hub"):
        ag_parts.append(bd.Pos(xc, 0.0, Z_ANKLE_PITCH) * bd.Rot(0, 90, 0) * h)

    # Side cheeks (X_local = ±(19..22), extending down from Z = 116 to Z = 71.5)
    x_ap_child_in = x_ap_in + T_STEEL + CHEEK_AXIAL_GAP  # 19.0
    ag_side_rot = bd.Rot(0, 90, 0) * bd.Rot(0, 0, -90) * _ankle_gimbal_side_cheek()
    ag_s_pos = bd.Pos(xc + x_ap_child_in, 0.0, Z_ANKLE_PITCH) * ag_side_rot
    ag_s_pos.label = f"{tag}_ankle_gimbal_cheek_pos"
    ag_s_neg = bd.Pos(xc - x_ap_child_in - T_STEEL, 0.0, Z_ANKLE_PITCH) * ag_side_rot
    ag_s_neg.label = f"{tag}_ankle_gimbal_cheek_neg"
    ag_parts.extend([ag_s_pos, ag_s_neg])

    # Horizontal gimbal deck plate (Z = 72.5 .. 75.5, X_local = -19..+19, Y = -15..+15)
    z_deck_bot = 72.5
    deck = bd.Pos(xc, 0.0, z_deck_bot) * _ankle_gimbal_deck()
    deck.label = f"{tag}_ankle_gimbal_deck"
    ag_parts.append(deck)

    # Twin ankle_roll parent cheeks (Y = -15..-12 and Y = +12..+15, hanging from Z = 71.5 down around Z = 42)
    y_ar_in = QDD_56["stator_len"] / 2.0  # 12.0
    ar_p_rot = bd.Rot(90, 0, 0) * _ankle_roll_parent_cheek()
    ar_p_f = bd.Pos(xc, -y_ar_in, Z_ANKLE_ROLL) * ar_p_rot  # Y = -15..-12
    ar_p_f.label = f"{tag}_ankle_roll_parent_cheek_front"
    ar_p_r = bd.Pos(xc, y_ar_in + T_STEEL, Z_ANKLE_ROLL) * ar_p_rot  # Y = +12..+15
    ar_p_r.label = f"{tag}_ankle_roll_parent_cheek_rear"
    ag_parts.extend([ar_p_f, ar_p_r])

    # ankle_roll QDD-56 stator (axis along -Y, centered at (xc, 0, Z_ANKLE_ROLL))
    for p in build_qdd_stator(QDD_56, label=f"{tag}_ankle_roll_actuator"):
        ag_parts.append(bd.Pos(xc, 0.0, Z_ANKLE_ROLL) * bd.Rot(90, 0, 0) * p)

    # --- 6. foot (3 mm Plasma Steel Sole & Arch + Rubber Sole Tread, bottom at Z = 0.0) ---
    ft_parts: list[bd.Part] = []
    # ankle_roll output (-Y) & idler (+Y) hubs (Y = ±(12.5..16.0))
    for h in build_qdd_output_hubs(QDD_56, T_STEEL, double_shear=True, label=f"{tag}_ankle_roll_hub"):
        ft_parts.append(bd.Pos(xc, 0.0, Z_ANKLE_ROLL) * bd.Rot(90, 0, 0) * h)

    # Rubber tread pad (Z = 0 .. 6) & 3 mm steel sole plate (Z = 6 .. 9)
    pad = bd.Pos(xc, 0.0, 0.0) * _foot_rubber_pad()
    pad.label = f"{tag}_foot_rubber_pad"
    sole = bd.Pos(xc, 0.0, FOOT_SOLE_Z0) * _foot_sole_plate()
    sole.label = f"{tag}_foot_sole_plate"
    ft_parts.extend([pad, sole])

    # Twin transverse ankle clevis bulkheads (Y = -19..-16 and Y = +16..+19, seated on Z = 9.0)
    y_ar_child_in = y_ar_in + T_STEEL + CHEEK_AXIAL_GAP  # 16.0
    blk_rot = bd.Rot(90, 0, 0) * _foot_ankle_bulkhead()
    blk_f = bd.Pos(xc, -y_ar_child_in, FOOT_SOLE_Z1) * blk_rot  # Y = -19..-16
    blk_f.label = f"{tag}_foot_ankle_bulkhead_front"
    blk_r = bd.Pos(xc, y_ar_child_in + T_STEEL, FOOT_SOLE_Z1) * blk_rot  # Y = +16..+19
    blk_r.label = f"{tag}_foot_ankle_bulkhead_rear"
    ft_parts.extend([blk_f, blk_r])

    # Twin longitudinal plasma steel arch ribs (X_local = ±(41..44), outside bulkhead ±41 and ankle_gimbal ±31!)
    # Explicit basis: local X -> +Y, local Y -> +Z, local Z -> +X
    rib_proto = _foot_arch_rib()
    rib_pos = bd.Location(bd.Plane(origin=(xc + 41.0, 0.0, FOOT_SOLE_Z1), x_dir=(0, 1, 0), z_dir=(1, 0, 0))) * rib_proto
    rib_pos.label = f"{tag}_foot_arch_rib_outer"
    rib_neg = bd.Location(bd.Plane(origin=(xc - 41.0 - T_STEEL, 0.0, FOOT_SOLE_Z1), x_dir=(0, 1, 0), z_dir=(1, 0, 0))) * rib_proto
    rib_neg.label = f"{tag}_foot_arch_rib_inner"
    ft_parts.extend([rib_pos, rib_neg])

    return {
        f"{tag}_hip_yaw_clevis": hy_parts,
        f"{tag}_hip_roll_carrier": hr_parts,
        f"{tag}_thigh": th_parts,
        f"{tag}_shin": sh_parts,
        f"{tag}_ankle_gimbal": ag_parts,
        f"{tag}_foot": ft_parts,
    }


def get_leg_plasma_plates() -> list[tuple[str, str, int, bd.Part]]:
    """Return unique plasma-cut plate templates `(name, stock, qty_both_legs, flat_solid)` for DXF nesting."""
    z_hub_bot = Z_PELVIS_CORE_Z0 + QDD_76["stator_len"] / 2.0 - (QDD_76["stator_len"] / 2.0 + T_STEEL + CHEEK_AXIAL_GAP)
    z_bridge_bot = z_hub_bot - T_STEEL
    hr_parent = make_plasma_cheek_plate(
        joint_r=42.0, arm_len=z_bridge_bot - Z_HIP_ROLL, arm_w=64.0,
        bore_d=QDD_76["bore_od"], thickness=T_STEEL, bolt_ring_r=33.0, bolt_ring_n=6, bolt_ring_d=HOLE_M6,
        arm_holes=[(-20.0, 50.0, HOLE_M6), (20.0, 50.0, HOLE_M6)], material="steel", label="hip_roll_parent_cheek",
    )
    y_hr_front_out = Y_HIP_ROLL - (QDD_76["stator_len"] / 2.0 + T_STEEL + CHEEK_AXIAL_GAP)
    hp_parent = make_plasma_cheek_plate(
        joint_r=53.0, arm_len=y_hr_front_out - T_STEEL, arm_w=76.0,
        bore_d=QDD_100["bore_od"], thickness=T_ALU, bolt_ring_r=43.5, bolt_ring_n=6, bolt_ring_d=HOLE_M6,
        arm_holes=[], material="aluminum", label="hip_pitch_parent_cheek",
    )
    return [
        # 3 mm steel leg plates (qty covers BOTH legs!)
        ("hip_yaw_bridge_plate", "steel_3mm", 2, _hip_yaw_bridge_plate()),
        ("hip_roll_parent_cheek", "steel_3mm", 4, hr_parent),
        ("hip_roll_child_cheek", "steel_3mm", 4, _hip_roll_child_cheek()),
        ("hip_roll_lower_strap", "steel_3mm", 2, _hip_roll_lower_strap()),
        ("shin_lower_cheek", "steel_3mm", 4, _shin_lower_cheek()),
        ("ankle_gimbal_side_cheek", "steel_3mm", 4, _ankle_gimbal_side_cheek()),
        ("ankle_gimbal_deck", "steel_3mm", 2, _ankle_gimbal_deck()),
        ("ankle_roll_parent_cheek", "steel_3mm", 4, _ankle_roll_parent_cheek()),
        ("foot_sole_plate", "steel_3mm", 2, _foot_sole_plate()),
        ("foot_ankle_bulkhead", "steel_3mm", 4, _foot_ankle_bulkhead()),
        ("foot_arch_rib", "steel_3mm", 4, _foot_arch_rib()),
        # 6 mm aluminum leg plates (qty covers BOTH legs!)
        ("hip_pitch_parent_cheek", "alu_6mm", 4, hp_parent),
        ("thigh_upper_cheek", "alu_6mm", 4, _thigh_upper_cheek()),
        ("thigh_lower_cheek", "alu_6mm", 4, _thigh_lower_cheek()),
        ("shin_upper_cheek", "alu_6mm", 4, _shin_upper_cheek()),
    ]


@model
def lower_body_preview():
    """Pelvis + both 6-DOF legs preview model for component inspection."""
    from pelvis import build_pelvis_parts

    children = [bd.Compound(children=build_pelvis_parts(), label="pelvis")]
    for side in (1, -1):
        for lname, lparts in build_leg_links(side).items():
            children.append(bd.Compound(children=lparts, label=lname))
    return bd.Compound(children=children, label="lower_body")


if __name__ == "__main__":
    lower_body_preview()
