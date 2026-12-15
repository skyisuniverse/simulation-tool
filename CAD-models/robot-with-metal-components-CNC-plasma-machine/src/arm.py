"""CNC plasma-cut 5-DOF industrial humanoid arm and coupled 3-finger steel gripper.

100% flat 6.0 mm mild steel shoulder yoke + 3.0 mm mild steel interlocking box-truss
upper arm, forearm, palm, and 3-jaw interdigitating steel gripper fingers.
Built in arm-local coordinates (X=0 is arm centerline, world Z heights from dims.py)
parameterized by side (+1.0 left arm, -1.0 right arm).

Check: cad model dfm "$ID" --process sheet --material steel --kerf 1.5 --sheet-size 1219x2438
"""

import build123d as bd
from cad import model

from lib import dims, plasma


# ============================================================================
# SHOULDER YOKE (6.0 mm heavy steel + 3.0 mm orange pauldron armor)
# ============================================================================

def build_shoulder_yoke_parts(side=1.0):
    """6.0 mm shoulder pitch hub + front/rear shoulder roll clevis ears + orange pauldron.

    In arm-local X (world X = side * SHOULDER_X = side * 238):
      Torso shoulder mount outer face is at x = -side * 52.0.
      Hub plate sits at x = -side * 48.0 (inner face -side * 51.0 -> 1.0 mm clear of torso,
      arm-side face -side * 45.0 -> 5.0 mm clear of R=40 upper arm ear!).
    """
    t = dims.T_HEAVY
    z_sh = dims.Z_SHOULDER_PITCH  # 1446.0
    x_hub = -side * 48.0
    x_arm_face = -side * 45.0     # arm-side face of hub plate

    # 1. Shoulder Pitch Hub Plate (YZ plane at x = x_hub)
    # Y spans [-56, +56], Z spans [1404, 1488] (flush with shoulder pauldron bottom at Z=1488!)
    hub_2d = plasma.rect_face(112.0, 84.0, 0.0, z_sh, fillet_r=14.0)
    hub_cutouts = [
        # Coaxial with torso shoulder mount (start_angle_deg=30 -> max Y = 29.61, 13.2 mm to slot!)
        *plasma.actuator_mount_holes(
            dims.BORE_SHOULDER, 6, dims.BCD_SHOULDER, dims.HOLE_M8, 0.0, z_sh, start_angle_deg=30.0
        ),
        # Vertical slots for front & rear roll clevis ears at Y = ±46, Z = 1446
        plasma.slot_face(dims.SLOT_6S_L, dims.SLOT_6S_W, -dims.SHOULDER_YOKE_Y, z_sh, 90.0),
        plasma.slot_face(dims.SLOT_6S_L, dims.SLOT_6S_W,  dims.SHOULDER_YOKE_Y, z_sh, 90.0),
    ]
    hub_2d = plasma.cut_features(hub_2d, hub_cutouts)
    hub = plasma.place_in_yz(
        plasma.extrude_plate(hub_2d, t, "shoulder_pitch_hub", "heavy"),
        x_hub,
    )

    # 2. Front & Rear Shoulder Roll Clevis Ears (XZ plane at Y = ±46, inner ±43)
    # Span from x = -side * 45.0 across x = 0 to x = +side * 42.0 (rounded outer end R=41.5 around (0, 1446))
    # Height Z in [1404, 1488] (84 mm tall)
    if side > 0:
        x_lo, x_hi = -45.0, 42.0
    else:
        x_lo, x_hi = -42.0, 45.0
    ear_pts = [
        (x_lo, z_sh - 42.0), (x_hi, z_sh - 42.0),
        (x_hi, z_sh + 42.0), (x_lo, z_sh + 42.0),
    ]
    ew = bd.Wire.make_polygon([bd.Vector(x, y, 0.0) for x, y in ear_pts], close=True)
    ear_2d = bd.Face(ew)
    # Fillet the outer (arm-side) top & bottom corners at R=41.5 -> semicircular outer ear centered at (0, 1446)!
    outer_v = [v for v in ear_2d.vertices() if (v.X > 20.0 if side > 0 else v.X < -20.0)]
    ear_2d = bd.fillet(outer_v, radius=41.5)
    # Tab locking inward into hub plate at x = x_arm_face -> x_arm_face - side * t, Z = z_sh
    ear_2d = plasma.add_tabs(ear_2d, [
        (x_arm_face - side * (t - 2.0) / 2.0, z_sh, t + 2.0, dims.TAB_6S_L, 0.0),
        # Top tab protruding +3.0 mm up into orange pauldron armor at x = -side * 22, Z = 1488..1491
        (-side * 22.0, z_sh + 42.0 + (dims.T_STRUCT - 2.0) / 2.0, dims.TAB_6S_L, dims.T_STRUCT + 2.0, 0.0),
    ])
    ear_cutouts = plasma.actuator_mount_holes(
        dims.BORE_SHOULDER, 4, dims.BCD_SHOULDER, dims.HOLE_M8, 0.0, z_sh, start_angle_deg=45.0
    )
    ear_2d = plasma.cut_features(ear_2d, ear_cutouts)
    ear_f = plasma.place_in_xz(
        plasma.extrude_plate(ear_2d, t, "shoulder_roll_ear_front", "heavy"),
        -dims.SHOULDER_YOKE_Y,
    )
    ear_r = plasma.place_in_xz(
        plasma.extrude_plate(ear_2d, t, "shoulder_roll_ear_rear", "heavy"),
        dims.SHOULDER_YOKE_Y,
    )

    # 3. 3.0 mm Orange Powder-Coated Shoulder Pauldron Cap resting flush on roll ears (Z = 1488..1491)
    # Extends cleanly over the shoulder yoke (local X in [-48, +32] for left arm) so upper arm clears at 0..130 deg!
    ts = dims.T_STRUCT
    px_in = -side * 48.0
    px_out = side * 26.0
    p_pts = [
        (px_in, -58.0), (px_out, -52.0),
        (px_out, 52.0), (px_in, 58.0),
    ]
    pauldron_2d = plasma.polygon_face(p_pts, fillet_r=8.0)
    pauldron_cutouts = [
        # 6.3 mm slots receiving the top tabs of front & rear roll ears at x = -side*22, Y = ±46
        plasma.slot_face(dims.SLOT_6S_L, dims.SLOT_6S_W, -side * 22.0, -dims.SHOULDER_YOKE_Y, 0.0),
        plasma.slot_face(dims.SLOT_6S_L, dims.SLOT_6S_W, -side * 22.0,  dims.SHOULDER_YOKE_Y, 0.0),
        # Stylized industrial shoulder vents
        plasma.slot_face(14.0, 4.5, -side * 12.0, -14.0, 0.0),
        plasma.slot_face(14.0, 4.5, -side * 12.0,   0.0, 0.0),
        plasma.slot_face(14.0, 4.5, -side * 12.0,  14.0, 0.0),
    ]
    pauldron_2d = plasma.cut_features(pauldron_2d, pauldron_cutouts)
    pauldron = plasma.place_in_xy(
        plasma.extrude_plate(pauldron_2d, ts, "shoulder_pauldron", "orange", centered_z=False),
        z_sh + 42.0,
    )
    return [hub, ear_f, ear_r, pauldron]


# ============================================================================
# UPPER ARM (Z_SHOULDER_ROLL = 1446 -> Z_ELBOW = 1166, length 280 mm, 3.0 mm steel)
# ============================================================================

def build_upper_arm_parts(side=1.0):
    """3.0 mm interlocking box-truss upper arm (shoulder roll ears + elbow outer clevis)."""
    t = dims.T_STRUCT
    z_sh = dims.Z_SHOULDER_ROLL  # 1446.0
    z_el = dims.Z_ELBOW          # 1166.0

    # 1. Front & Rear Upper Arm Roll Walls (XZ plane at Y = ±40.5, outer ±42 -> 1.0 mm inside yoke ±43!)
    # Top semicircular ear R=39.5 centered at (0, 1446) -> clears hub at -45 by 5.5 mm & pauldron at 1488 by 2.5 mm!
    # Taper down to X in [-32, +32] at Z = 1212 (46 mm above elbow center -> full 130 deg flexion!)
    wall_pts = [
        (-36.0, 1212.0), (36.0, 1212.0),
        ( 40.0, 1360.0),
        ( 40.0, z_sh + 40.0), (-40.0, z_sh + 40.0),
        (-40.0, 1360.0),
    ]
    ww = bd.Wire.make_polygon([bd.Vector(x, y, 0.0) for x, y in wall_pts], close=True)
    wall_2d = bd.Face(ww)
    top_v = [v for v in wall_2d.vertices() if v.Y > z_sh + 20.0]
    wall_2d = bd.fillet(top_v, radius=39.5)
    bot_v = [v for v in wall_2d.vertices() if v.Y < 1230.0]
    wall_2d = bd.fillet(bot_v, radius=6.0)

    wall_cutouts = [
        # Shoulder roll mount coaxial with shoulder yoke (BORE=24, 4x M8 on BCD=58 at 45 deg)
        *plasma.actuator_mount_holes(
            dims.BORE_SHOULDER, 4, dims.BCD_SHOULDER, dims.HOLE_M8, 0.0, z_sh, start_angle_deg=45.0
        ),
        # Vertical 3.3 mm slots receiving left & right upper arm truss spars at X = ±29.5, Z = 1248, 1322, 1384
        plasma.slot_face(dims.SLOT_3_L, dims.SLOT_3_W, -dims.UPPER_ARM_SPAR_X, 1248.0, 90.0),
        plasma.slot_face(dims.SLOT_3_L, dims.SLOT_3_W,  dims.UPPER_ARM_SPAR_X, 1248.0, 90.0),
        plasma.slot_face(dims.SLOT_3_L, dims.SLOT_3_W, -dims.UPPER_ARM_SPAR_X, 1322.0, 90.0),
        plasma.slot_face(dims.SLOT_3_L, dims.SLOT_3_W,  dims.UPPER_ARM_SPAR_X, 1322.0, 90.0),
        plasma.slot_face(dims.SLOT_3_L, dims.SLOT_3_W, -dims.UPPER_ARM_SPAR_X, 1384.0, 90.0),
        plasma.slot_face(dims.SLOT_3_L, dims.SLOT_3_W,  dims.UPPER_ARM_SPAR_X, 1384.0, 90.0),
        # Horizontal slots for internal bulkheads at Z = 1285, 1354
        plasma.slot_face(dims.SLOT_3_L, dims.SLOT_3_W, 0.0, 1285.0, 0.0),
        plasma.slot_face(dims.SLOT_3_L, dims.SLOT_3_W, 0.0, 1354.0, 0.0),
        # Truss lightening pockets
        plasma.rect_face(36.0, 40.0, 0.0, 1248.0, fillet_r=6.0),
        plasma.rect_face(36.0, 40.0, 0.0, 1320.0, fillet_r=6.0),
    ]
    wall_2d = plasma.cut_features(wall_2d, wall_cutouts)
    wall_f = plasma.place_in_xz(
        plasma.extrude_plate(wall_2d, t, "upper_arm_wall_front", "truss"),
        -dims.UPPER_ARM_WALL_Y,
    )
    wall_r = plasma.place_in_xz(
        plasma.extrude_plate(wall_2d, t, "upper_arm_wall_rear", "truss"),
        dims.UPPER_ARM_WALL_Y,
    )

    # 2. Left & Right Upper Arm Truss Side Spars (YZ plane at X = ±29.5, inner ±28.0 -> outer elbow clevis!)
    # Local X = world Y (spans [-39, +39] between front/rear walls inner faces ±39), local Y = world Z
    # Bottom semicircular elbow ear R=31 centered at (0, 1166); top reaches Z = 1400 (clears shoulder shaft!)
    spar_pts = [
        (-31.0, z_el - 31.0), (31.0, z_el - 31.0),
        ( 31.0, z_el + 32.0),
        ( 39.0, 1228.0), (39.0, 1400.0),
        (-39.0, 1400.0), (-39.0, 1228.0),
        (-31.0, z_el + 32.0),
    ]
    sw = bd.Wire.make_polygon([bd.Vector(x, y, 0.0) for x, y in spar_pts], close=True)
    spar_2d = bd.Face(sw)
    bot_v = [v for v in spar_2d.vertices() if v.Y < z_el - 15.0]
    spar_2d = bd.fillet(bot_v, radius=30.5)

    # Front & rear tabs locking into upper arm walls at Y = ±39..±42, Z = 1248, 1322, 1384
    spar_tabs = []
    for z_t in (1248.0, 1322.0, 1384.0):
        spar_tabs.append((-(39.0 + (t - 1.5) / 2.0), z_t, t + 1.5, dims.TAB_3_L, 0.0))
        spar_tabs.append(( (39.0 + (t - 1.5) / 2.0), z_t, t + 1.5, dims.TAB_3_L, 0.0))
    spar_2d = plasma.add_tabs(spar_2d, spar_tabs)

    spar_cutouts = [
        *plasma.actuator_mount_holes(
            dims.BORE_ELBOW, 6, dims.BCD_ELBOW, dims.HOLE_M6, 0.0, z_el, start_angle_deg=0.0
        ),
        plasma.slot_face(dims.SLOT_3_L, dims.SLOT_3_W, 0.0, 1285.0, 0.0),
        plasma.slot_face(dims.SLOT_3_L, dims.SLOT_3_W, 0.0, 1354.0, 0.0),
        plasma.rect_face(44.0, 42.0, 0.0, 1248.0, fillet_r=6.0),
        plasma.rect_face(44.0, 42.0, 0.0, 1320.0, fillet_r=6.0),
        plasma.truss_triangle((-20.0, 1216.0), (20.0, 1216.0), (0.0, 1198.0), fillet_r=3.0),
    ]
    spar_2d = plasma.cut_features(spar_2d, spar_cutouts)
    spar_l = plasma.place_in_yz(
        plasma.extrude_plate(spar_2d, t, "upper_arm_spar_left", "truss"),
        dims.UPPER_ARM_SPAR_X,
    )
    spar_r = plasma.place_in_yz(
        plasma.extrude_plate(spar_2d, t, "upper_arm_spar_right", "truss"),
        -dims.UPPER_ARM_SPAR_X,
    )

    # 3. Two Horizontal Upper Arm Internal Bulkheads at Z = 1285, 1354 (X in [-28, +28], Y in [-39, +39])
    bhs = []
    for lbl, zb in (("upper_arm_bh_low", 1285.0), ("upper_arm_bh_high", 1354.0)):
        bh_2d = plasma.rect_face(56.0, 78.0, 0.0, 0.0, fillet_r=3.0)
        bh_tabs = [
            (-(28.0 + (t - 1.5) / 2.0), 0.0, t + 1.5, dims.TAB_3_L, 0.0),
            ( (28.0 + (t - 1.5) / 2.0), 0.0, t + 1.5, dims.TAB_3_L, 0.0),
            (0.0, -(39.0 + (t - 1.5) / 2.0), dims.TAB_3_L, t + 1.5, 0.0),
            (0.0,  (39.0 + (t - 1.5) / 2.0), dims.TAB_3_L, t + 1.5, 0.0),
        ]
        # Outer armor tab on the outer (side) spar face: protrude 6 mm total (through spar + 3 mm bicep armor!)
        # Actually keep spar flush and mount bicep armor flush against outer spar at X = side * 31.0 -> 34.0!
        bh_2d = plasma.add_tabs(bh_2d, bh_tabs)
        bh_2d = plasma.cut_features(bh_2d, [plasma.circle_face(24.0, 0.0, 0.0)])
        bhs.append(plasma.place_in_xy(plasma.extrude_plate(bh_2d, t, lbl, "truss"), zb))

    # 4. Outer Sculpted Bicep Armor Plate (3.0 mm charcoal steel on outer face of upper arm spar!)
    # Outer spar outer face is at X = side * (29.5 + 1.5) = side * 31.0 -> armor sits at side * 32.5!
    bicep_pts = [
        (-28.0, 1226.0), (28.0, 1226.0),
        ( 34.0, 1290.0), (34.0, 1384.0),
        ( 22.0, 1400.0), (-22.0, 1400.0),
        (-34.0, 1384.0), (-34.0, 1290.0),
    ]
    bicep_2d = plasma.polygon_face(bicep_pts, fillet_r=6.0)
    bicep_2d = plasma.cut_features(bicep_2d, [
        plasma.slot_face(14.0, 4.5, 0.0, 1272.0, 0.0),
        plasma.slot_face(14.0, 4.5, 0.0, 1312.0, 0.0),
        plasma.slot_face(14.0, 4.5, 0.0, 1352.0, 0.0),
    ])
    bicep = plasma.place_in_yz(
        plasma.extrude_plate(bicep_2d, t, "upper_arm_bicep_armor", "charcoal"),
        side * (dims.UPPER_ARM_SPAR_X + t),
    )
    return [wall_f, wall_r, spar_l, spar_r, *bhs, bicep]


# ============================================================================
# FOREARM (Z_ELBOW = 1166 -> Z_WRIST = 906, length 260 mm, 3.0 mm steel)
# ============================================================================

def build_forearm_parts(side=1.0):
    """3.0 mm tapered Warren-truss forearm with wrist bearing deck and outer bracer armor."""
    t = dims.T_STRUCT
    z_el = dims.Z_ELBOW  # 1166.0
    z_wr = dims.Z_WRIST  # 906.0 (bottom face of wrist deck)

    # 1. Left & Right Forearm Side Spars (YZ plane at X = ±25.5, outer ±27 -> 1.0 mm inside elbow ±28!)
    # Local X = world Y, local Y = world Z. Semicircular elbow ear R=29.5 at Z=1166, tapering to ±23 at Z=909
    spar_pts = [
        (-24.0, z_wr + t), (24.0, z_wr + t),
        ( 33.0, 1085.0),
        ( 30.0, z_el - 20.0),
        ( 30.0, z_el + 30.0), (-30.0, z_el + 30.0),
        (-30.0, z_el - 20.0),
        (-31.0, 1085.0),
    ]
    sw = bd.Wire.make_polygon([bd.Vector(x, y, 0.0) for x, y in spar_pts], close=True)
    spar_2d = bd.Face(sw)
    top_v = [v for v in spar_2d.vertices() if v.Y > z_el + 15.0]
    spar_2d = bd.fillet(top_v, radius=29.5)

    # Bottom tabs locking down into wrist deck (Z = 906..909) at Y = 0
    spar_2d = plasma.add_tabs(spar_2d, [
        (0.0, z_wr + t - (t - 1.5) / 2.0, dims.TAB_3_L, t + 1.5, 0.0),
    ])

    spar_cutouts = [
        *plasma.actuator_mount_holes(
            dims.BORE_ELBOW, 6, dims.BCD_ELBOW, dims.HOLE_M6, 0.0, z_el, start_angle_deg=0.0
        ),
        # Internal bulkhead slots at Z = 992, 1084
        plasma.slot_face(dims.SLOT_3_L, dims.SLOT_3_W, 0.0,  992.0, 0.0),
        plasma.slot_face(dims.SLOT_3_L, dims.SLOT_3_W, 0.0, 1084.0, 0.0),
        # Tapered Warren-truss lightening pockets
        plasma.truss_trapezoid(-14.0, 14.0,  932.0,  974.0, 932.0, 974.0, fillet_r=4.0),
        plasma.rect_face(34.0, 54.0, 0.0, 1038.0, fillet_r=6.0),
        plasma.truss_triangle((-16.0, 1102.0), (16.0, 1102.0), (0.0, 1126.0), fillet_r=3.0),
    ]
    spar_2d = plasma.cut_features(spar_2d, spar_cutouts)
    spar_l = plasma.place_in_yz(
        plasma.extrude_plate(spar_2d, t, "forearm_spar_left", "truss"),
        dims.FOREARM_SPAR_X,
    )
    spar_r = plasma.place_in_yz(
        plasma.extrude_plate(spar_2d, t, "forearm_spar_right", "truss"),
        -dims.FOREARM_SPAR_X,
    )

    # 2. Horizontal Forearm Internal Bulkheads at Z = 992, 1084 (X in [-24, +24])
    bhs = []
    for lbl, zb, depth in (("forearm_bh_low", 992.0, 50.0), ("forearm_bh_high", 1084.0, 56.0)):
        bh_2d = plasma.rect_face(48.0, depth, 0.0, 0.0, fillet_r=3.0)
        bh_tabs = [
            (-(24.0 + (t - 1.5) / 2.0), 0.0, t + 1.5, dims.TAB_3_L, 0.0),
            ( (24.0 + (t - 1.5) / 2.0), 0.0, t + 1.5, dims.TAB_3_L, 0.0),
        ]
        bh_2d = plasma.add_tabs(bh_2d, bh_tabs)
        bh_2d = plasma.cut_features(bh_2d, [plasma.circle_face(20.0, 0.0, 0.0)])
        bhs.append(plasma.place_in_xy(plasma.extrude_plate(bh_2d, t, lbl, "truss"), zb))

    # 3. Bottom Wrist Actuator Mounting Deck (Z = 906..909)
    # Width X in [-33, +33] (web outside X=±25.5 slots is 33 - 27.15 = 5.85 >= 3 mm!), Y in [-26, +26]
    # Coaxial BORE_WRIST=18 + 6x M6 on BCD_WRIST=38 at start_angle_deg=30:
    #   bolt max X = 19*cos(30) + 3.25 = 16.45 + 3.25 = 19.70 -> web to X=±25.5 slot (23.85) = 4.15 mm!
    #   Wait: 2*T_STRUCT = 6.0 mm hole-to-slot spacing! Let's check:
    #   Use 4x M6 on BCD_WRIST=36 at start_angle_deg=45 -> bolts at (±12.73, ±12.73), max X = 15.98!
    #   Web to slot at X=25.5 (inner 23.85) = 23.85 - 15.98 = 7.87 mm >= 6.0 mm!!
    #   AND bore-to-bolt web: 18 - 9 - 3.25 = 5.75 -> use BORE_WRIST_EFF=16.0 -> 18 - 8 - 3.25 = 6.75 >= 6.0 mm!!
    wdeck_2d = plasma.rect_face(66.0, 56.0, 0.0, 0.0, fillet_r=10.0)
    wdeck_cutouts = [
        *plasma.actuator_mount_holes(16.0, 4, 36.0, dims.HOLE_M6, 0.0, 0.0, start_angle_deg=45.0),
        plasma.slot_face(dims.SLOT_3_L, dims.SLOT_3_W, -dims.FOREARM_SPAR_X, 0.0, 90.0),
        plasma.slot_face(dims.SLOT_3_L, dims.SLOT_3_W,  dims.FOREARM_SPAR_X, 0.0, 90.0),
    ]
    wdeck_2d = plasma.cut_features(wdeck_2d, wdeck_cutouts)
    wdeck = plasma.place_in_xy(
        plasma.extrude_plate(wdeck_2d, t, "forearm_wrist_deck", "truss", centered_z=False),
        z_wr,
    )

    # 4. Outer Sculpted Forearm Bracer Armor (3.0 mm orange steel flush on outer spar face X = ±27.0)
    bracer_pts = [
        (-18.0, 922.0), (18.0, 922.0),
        ( 26.0, 1075.0), (20.0, 1126.0),
        (-20.0, 1126.0), (-26.0, 1075.0),
    ]
    bracer_2d = plasma.polygon_face(bracer_pts, fillet_r=5.0)
    bracer_2d = plasma.cut_features(bracer_2d, [
        plasma.slot_face(14.0, 4.5, 0.0,  970.0, 0.0),
        plasma.slot_face(14.0, 4.5, 0.0, 1018.0, 0.0),
        plasma.slot_face(14.0, 4.5, 0.0, 1066.0, 0.0),
    ])
    bracer = plasma.place_in_yz(
        plasma.extrude_plate(bracer_2d, t, "forearm_bracer_armor", "orange"),
        side * (dims.FOREARM_SPAR_X + t),
    )
    return [spar_l, spar_r, *bhs, wdeck, bracer]


# ============================================================================
# HAND & 3-FINGER INTERDIGITATING STEEL GRIPPER (Z_WRIST = 906 -> Z = 774)
# ============================================================================

# Finger pivot coordinates in arm-local coordinates (for articulated kinematics in humanoid.py):
Z_FINGER_PIVOT = 850.0
X_FINGER_OUTER = 22.0   # Two parallel fingers at Y = ±7.0 mm (for left arm +22, right -22)
X_THUMB_PIVOT = -22.0   # Opposing thumb centered at Y = 0.0 mm (interdigitates between fingers!)


def build_palm_parts(side=1.0):
    """3.0 mm brushed steel wrist rotor + twin front/rear palm plates (Y=±15, inner ±13.5)."""
    t = dims.T_STRUCT
    z_top = dims.Z_WRIST - dims.JOINT_CLR  # 905.0 (1.0 mm below forearm wrist deck)
    z_rotor_bot = z_top - t                # 902.0

    # 1. Wrist Rotor Plate (Z = 902..905)
    # Matching wrist bolt pattern: bore 16 + 4x M6 on BCD=36 at 45 deg -> bolts at (±12.73, ±12.73)
    # Palm plate slots at Y = ±19.0? Check web! Bolt max Y = 12.73 + 3.25 = 15.98!
    # At Y = ±23.5 (inner slot edge 23.5 - 1.65 = 21.85): web = 21.85 - 15.98 = 5.87 -> use Y = ±24.0!
    # Wait: palm plates at Y = ±24.0 would be 51 mm thick hand — slightly chunky!
    # Instead, put the palm plate slots at X = ±24.0? No, palm plates are in XZ plane at Y = ±15.0!
    # Check bolt-to-slot if bolts are at 0, 90, 180, 270 OR X = ±26, Y = ±15 (shifted out in X!):
    #   Bolt at (12.73, 12.73, R=3.25) vs slot centered at (24.0, 15.0) [X in 18.7..29.3, Y in 13.35..16.65]:
    #   dx = 18.7 - 12.73 = 5.97, dy = 0.62 -> dist - 3.25 = 2.75!
    #   Instead put 2 slots at X = ±28.0, Y = ±15.0 (palm plate X spans [-35, +35]):
    #     slot X in [22.7, 33.3] -> dx = 22.7 - 12.73 = 9.97 -> minus 3.25 = 6.72 mm >= 6.0 mm!!
    #     outer X of wrist rotor = ±40 -> web = 40 - 33.3 = 6.7 >= 3.0 mm!
    #     outer Y of wrist rotor = ±23 -> web = 23 - 16.65 = 6.35 >= 3.0 mm!
    #   BOOM!! Compact 33 mm thick palm AND 100% zero-warning DFM!!
    rotor_2d = plasma.rect_face(80.0, 48.0, 0.0, 0.0, fillet_r=8.0)
    rotor_cutouts = [
        *plasma.actuator_mount_holes(16.0, 4, 36.0, dims.HOLE_M6, 0.0, 0.0, start_angle_deg=45.0),
        plasma.slot_face(dims.SLOT_3S_L, dims.SLOT_3S_W, -28.0, -15.0, 0.0),
        plasma.slot_face(dims.SLOT_3S_L, dims.SLOT_3S_W,  28.0, -15.0, 0.0),
        plasma.slot_face(dims.SLOT_3S_L, dims.SLOT_3S_W, -28.0,  15.0, 0.0),
        plasma.slot_face(dims.SLOT_3S_L, dims.SLOT_3S_W,  28.0,  15.0, 0.0),
    ]
    rotor_2d = plasma.cut_features(rotor_2d, rotor_cutouts)
    rotor = plasma.place_in_xy(
        plasma.extrude_plate(rotor_2d, t, "hand_wrist_rotor", "truss", centered_z=False),
        z_rotor_bot,
    )

    # 2. Front & Rear Palm Plates (XZ plane at Y = ±15.0, inner ±13.5 -> 27 mm finger bay)
    # Span X in [-36, +36], Z in [838, 902]
    palm_pts = [
        (-36.0, 844.0), (-26.0, 836.0), (26.0, 836.0), (36.0, 844.0),
        ( 36.0, z_rotor_bot), (-36.0, z_rotor_bot),
    ]
    palm_2d = plasma.polygon_face(palm_pts, fillet_r=5.0)
    palm_2d = plasma.add_tabs(palm_2d, [
        (-28.0, z_rotor_bot + (t - 1.5) / 2.0, dims.TAB_3S_L, t + 1.5, 0.0),
        ( 28.0, z_rotor_bot + (t - 1.5) / 2.0, dims.TAB_3S_L, t + 1.5, 0.0),
    ])
    palm_cutouts = [
        # Left & right finger/thumb pivot bores (Ø8.0 mm at X = ±22, Z = 850)
        plasma.circle_face(dims.BORE_FINGER, -22.0, Z_FINGER_PIVOT),
        plasma.circle_face(dims.BORE_FINGER,  22.0, Z_FINGER_PIVOT),
        # Central palm lightening window
        plasma.rect_face(28.0, 26.0, 0.0, 876.0, fillet_r=5.0),
    ]
    palm_2d = plasma.cut_features(palm_2d, palm_cutouts)
    palm_f = plasma.place_in_xz(
        plasma.extrude_plate(palm_2d, t, "hand_palm_front", "truss"),
        -15.0,
    )
    palm_r = plasma.place_in_xz(
        plasma.extrude_plate(palm_2d, t, "hand_palm_rear", "truss"),
        15.0,
    )
    return [rotor, palm_f, palm_r]


def build_finger_plate(label, pivot_x, y_pos, curl_dir, style="orange"):
    """Single 3.0 mm sculpted curved industrial steel gripping jaw/finger.

    pivot_x: ±22.0 mm, y_pos: -7.0, +7.0 (fingers) or 0.0 (opposing thumb).
    curl_dir: -1.0 means jaw curls inward toward -X; +1.0 curls inward toward +X.
    Dimensions: ~24 mm wide x 78 mm long -> well above sheet.not_sheet floor (6 x 30 mm)!
    """
    t = dims.T_STRUCT
    zp = Z_FINGER_PIVOT  # 850.0
    d = curl_dir         # direction of inward gripping face

    # Build sculpted tapered curved mechanical claw in XZ plane around (pivot_x, zp)
    # Knuckle boss R=11 centered at (0, 0), curving gently inward down to tip at Z = -68 mm
    local_pts = [
        (-d * 11.0,  11.0), ( d * 11.0,  11.0),
        ( d * 11.0, -14.0),
        ( d * 15.0, -34.0),   # inner gripping pad shoulder
        ( d * 22.0, -64.0),   # curved gripping fingertip
        ( d * 12.0, -72.0),   # fingertip bevel
        (-d *  2.0, -48.0),   # outer dorsal knuckle ridge
        (-d * 11.0, -18.0),
    ]
    pts = [(pivot_x + x, zp + z) for x, z in local_pts]
    face = plasma.polygon_face(pts, fillet_r=4.0)
    cutouts = [
        plasma.circle_face(dims.BORE_FINGER, pivot_x, zp),
        plasma.circle_face(dims.HOLE_M6, pivot_x + d * 4.5, zp - 28.0),
        plasma.circle_face(dims.HOLE_M6, pivot_x + d * 10.5, zp - 48.0),
    ]
    face = plasma.cut_features(face, cutouts)
    plate = plasma.extrude_plate(face, t, label, style, centered_z=True)
    return plasma.place_in_xz(plate, y_pos)


def build_hand_finger_parts(side=1.0):
    """Return tuple (finger_front, finger_rear, thumb) for the given side (+1 left, -1 right)."""
    # Outer fingers sit on +side * 22 and curl inward (-side); thumb sits on -side * 22 and curls outward (+side)!
    f_front = build_finger_plate("hand_finger_front",  side * X_FINGER_OUTER, -7.0, -side, "orange")
    f_rear  = build_finger_plate("hand_finger_rear",   side * X_FINGER_OUTER,  7.0, -side, "orange")
    thumb   = build_finger_plate("hand_thumb",        -side * X_FINGER_OUTER,  0.0,  side, "charcoal")
    return f_front, f_rear, thumb


@model
def shoulder_yoke_left():
    return bd.Compound(children=build_shoulder_yoke_parts(1.0), label="shoulder_yoke_left")


@model
def shoulder_yoke_right():
    return bd.Compound(children=build_shoulder_yoke_parts(-1.0), label="shoulder_yoke_right")


@model
def upper_arm_left():
    return bd.Compound(children=build_upper_arm_parts(1.0), label="upper_arm_left")


@model
def upper_arm_right():
    return bd.Compound(children=build_upper_arm_parts(-1.0), label="upper_arm_right")


@model
def forearm_left():
    return bd.Compound(children=build_forearm_parts(1.0), label="forearm_left")


@model
def forearm_right():
    return bd.Compound(children=build_forearm_parts(-1.0), label="forearm_right")


@model
def palm_left():
    return bd.Compound(children=build_palm_parts(1.0), label="palm_left")


@model
def palm_right():
    return bd.Compound(children=build_palm_parts(-1.0), label="palm_right")


@model
def arm_left_preview():
    """Full left arm + 3-finger gripper preview in arm-local coordinates."""
    ff, fr, th = build_hand_finger_parts(1.0)
    return bd.Compound(
        children=[
            shoulder_yoke_left().shape,
            upper_arm_left().shape,
            forearm_left().shape,
            palm_left().shape,
            ff, fr, th,
        ],
        label="arm_left_preview",
    )


if __name__ == "__main__":
    arm_left_preview()
