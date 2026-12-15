"""CNC plasma-cut bipedal leg subassemblies: shin, thigh, hip roll carrier, hip yaw clevis.

100% flat 6.0 mm structural mild steel plates (truss spars, bulkheads, clevises) and
3.0 mm powder-coated steel armor plates. All local coordinates have X=0, Y=0 on the leg
centerline (shifted to ±LEG_X in humanoid.py) and world Z heights from dims.py.

Check: cad model dfm "$ID" --process sheet --material steel --kerf 1.5 --sheet-size 1219x2438
"""

import build123d as bd
from cad import model

from lib import dims, plasma
from foot import ankle_gimbal, foot_assembly


# ============================================================================
# SHIN (Z_ANKLE_PITCH = 104 -> Z_KNEE = 490)
# ============================================================================

def _shin_spar(label, x_pos):
    """6.0 mm tapered Warren-truss shin side spar at local X = ±28."""
    t = dims.T_HEAVY
    z_a = dims.Z_ANKLE_PITCH  # 104
    z_k = dims.Z_KNEE         # 490

    # Local X = world Y (-Y front, +Y rear), local Y = world Z
    # Build clean smooth rounded ends at ankle (R=42) and knee (R=42) united with sculpted shaft
    pts = [
        (-42.0, z_a - 42.0), (42.0, z_a - 42.0),   # bottom (filleted R=41.5 -> semicircular ankle ear)
        (42.0,  z_a + 30.0),
        (36.0,  195.0),                             # tapered Achilles curve
        (56.0,  355.0),                             # muscular upper calf bulge
        (42.0,  z_k - 32.0),
        (42.0,  z_k + 42.0), (-42.0, z_k + 42.0),  # top (filleted R=41.5 -> semicircular knee ear)
        (-42.0, z_k - 32.0),
        (-40.0, 340.0),                             # crisp anterior tibial edge
        (-38.0, 195.0),
        (-42.0, z_a + 30.0),
    ]
    wire = bd.Wire.make_polygon([bd.Vector(x, y, 0.0) for x, y in pts], close=True)
    face = bd.Face(wire)
    end_verts = [v for v in face.vertices() if v.Y < z_a - 20.0 or v.Y > z_k + 20.0]
    face = bd.fillet(end_verts, radius=41.5)
    mid_verts = [v for v in face.vertices() if (z_a + 45.0) < v.Y < (z_k - 45.0)]
    if mid_verts:
        face = bd.fillet(mid_verts, radius=14.0)

    cutouts = [
        # Ankle pitch and knee pitch actuator/bearing mounts
        *plasma.actuator_mount_holes(dims.BORE_HIP, 6, dims.BCD_HIP, dims.HOLE_M8, 0.0, z_a, 0.0),
        *plasma.actuator_mount_holes(dims.BORE_HIP, 6, dims.BCD_HIP, dims.HOLE_M8, 0.0, z_k, 0.0),
        # Three bulkhead tab slots at Z = 205, 300, 395 (horizontal 22 x 6.3 mm)
        plasma.slot_face(dims.SLOT_6_L, dims.SLOT_6_W, 0.0, 205.0, 0.0),
        plasma.slot_face(dims.SLOT_6_L, dims.SLOT_6_W, 0.0, 300.0, 0.0),
        plasma.slot_face(dims.SLOT_6_L, dims.SLOT_6_W, 0.0, 395.0, 0.0),
        # Sculpted Warren-truss lightening pockets between bulkheads (webs >= 12 mm)
        plasma.truss_trapezoid(-22.0, 22.0, 224.0, 281.0, 224.0, 281.0, fillet_r=6.0),
        plasma.truss_trapezoid(-22.0, 34.0, 319.0, 376.0, 319.0, 376.0, fillet_r=6.0),
        plasma.truss_triangle((-20.0, 186.0), (18.0, 186.0), (0.0, 164.0), fillet_r=4.0),
        plasma.truss_triangle((-20.0, 414.0), (24.0, 414.0), (0.0, 438.0), fillet_r=4.0),
    ]
    face = plasma.cut_features(face, cutouts)
    plate = plasma.extrude_plate(face, t, label, "heavy", centered_z=True)
    return plasma.place_in_yz(plate, x_pos)


def _shin_bulkhead(label, z_pos, y_front, y_rear):
    """6.0 mm horizontal interlocking shin bulkhead spanning X in [-25, +25] with tabs to ±31."""
    t = dims.T_HEAVY
    depth = y_rear - y_front
    ym = 0.5 * (y_front + y_rear)
    face = plasma.rect_face(50.0, depth, 0.0, ym, fillet_r=3.0)
    # Tabs into left & right shin spars at Y=0, protruding from ±25 to ±31
    # Plus front tab at Y = y_front protruding -3.0 mm into 3 mm shin armor plate!
    tabs = [
        (-(25.0 + (t - 2.0) / 2.0), 0.0, t + 2.0, dims.TAB_6_L, 0.0),
        ( (25.0 + (t - 2.0) / 2.0), 0.0, t + 2.0, dims.TAB_6_L, 0.0),
        (0.0, y_front - (dims.T_STRUCT - 2.0) / 2.0, dims.TAB_6S_L, dims.T_STRUCT + 2.0, 0.0),
    ]
    face = plasma.add_tabs(face, tabs)
    # Center cable routing bore
    face = plasma.cut_features(face, [plasma.circle_face(20.0, 0.0, ym)])
    return plasma.place_in_xy(plasma.extrude_plate(face, t, label, "heavy"), z_pos)


def _shin_front_armor():
    """3.0 mm charcoal powder-coated shin guard slotting onto front bulkhead tabs."""
    t = dims.T_STRUCT
    # Front face of shin bulkheads is at Y = -43.0 (clears R=42 knee ear) -> armor sits at Y = -44.5
    pts = [
        (-28.0, 180.0), (28.0, 180.0),
        (36.0,  265.0), (38.0, 415.0),
        (26.0,  456.0), (-26.0, 456.0),
        (-38.0, 415.0), (-36.0, 265.0),
    ]
    face = plasma.polygon_face(pts, fillet_r=6.0)
    cutouts = [
        plasma.slot_face(dims.SLOT_6S_L, dims.SLOT_6S_W, 0.0, 205.0, 0.0),
        plasma.slot_face(dims.SLOT_6S_L, dims.SLOT_6S_W, 0.0, 300.0, 0.0),
        plasma.slot_face(dims.SLOT_6S_L, dims.SLOT_6S_W, 0.0, 395.0, 0.0),
        plasma.rect_face(26.0, 36.0, 0.0, 252.0, fillet_r=5.0),
        plasma.rect_face(28.0, 38.0, 0.0, 348.0, fillet_r=5.0),
    ]
    face = plasma.cut_features(face, cutouts)
    plate = plasma.extrude_plate(face, t, "shin_front_armor", "charcoal", centered_z=True)
    return plasma.place_in_xz(plate, -43.0 - t / 2.0)


def _shin_knee_accent():
    """3.0 mm orange powder-coated upper-shin knee patella guard mounted ahead of shin guard."""
    t = dims.T_STRUCT
    # Clean hexagonal patella plate sitting flush on top of shin_front_armor (Y = -46..-49)
    pts = [
        (-22.0, 408.0), (22.0, 408.0),
        (34.0,  438.0), (24.0, 476.0),
        (-24.0, 476.0), (-34.0, 438.0),
    ]
    face = plasma.polygon_face(pts, fillet_r=5.0)
    cutouts = [
        plasma.circle_face(dims.HOLE_M6, -18.0, 442.0),
        plasma.circle_face(dims.HOLE_M6,  18.0, 442.0),
        plasma.slot_face(14.0, 4.5, 0.0, 442.0, 0.0),
    ]
    face = plasma.cut_features(face, cutouts)
    plate = plasma.extrude_plate(face, t, "shin_knee_shield", "orange", centered_z=True)
    return plasma.place_in_xz(plate, -46.0 - t / 2.0)


def build_shin_parts():
    """Return list of placed flat plasma-cut steel parts forming one complete shin."""
    return [
        _shin_spar("shin_spar_left",   dims.SHIN_SPAR_X),
        _shin_spar("shin_spar_right", -dims.SHIN_SPAR_X),
        _shin_bulkhead("shin_bh_low",  205.0, -43.0, 32.0),
        _shin_bulkhead("shin_bh_mid",  300.0, -43.0, 42.0),
        _shin_bulkhead("shin_bh_high", 395.0, -43.0, 44.0),
        _shin_front_armor(),
        _shin_knee_accent(),
    ]


# ============================================================================
# THIGH (Z_KNEE = 490 -> Z_HIP_PITCH = 876)
# ============================================================================

def _thigh_spar(label, x_pos):
    """6.0 mm muscular tapered Warren-truss thigh side spar at local X = ±35."""
    t = dims.T_HEAVY
    z_k = dims.Z_KNEE       # 490
    z_h = dims.Z_HIP_PITCH  # 876

    # Local X = world Y, local Y = world Z
    # Semicircular ends R=43 at knee (490) and R=42 at hip (868 -> Z_max=910 < Z_HIP_ROLL=944!)
    # Upper taper stays within ±42 above Z=790 so hip pitches freely past hip_roll_front/rear!
    pts = [
        (-43.0, z_k - 43.0), (43.0, z_k - 43.0),
        (43.0,  z_k + 35.0),
        (54.0,  660.0),                           # rear hamstring flare
        (48.0,  755.0),
        (42.0,  810.0),
        (42.0,  z_h + 42.0), (-42.0, z_h + 42.0),
        (-42.0, 810.0),
        (-50.0, 755.0),                           # front quadriceps flare
        (-52.0, 620.0),
        (-43.0, z_k + 35.0),
    ]
    wire = bd.Wire.make_polygon([bd.Vector(x, y, 0.0) for x, y in pts], close=True)
    face = bd.Face(wire)
    bot_v = [v for v in face.vertices() if v.Y < z_k - 20.0]
    face = bd.fillet(bot_v, radius=42.5)
    top_v = [v for v in face.vertices() if v.Y > z_h + 20.0]
    face = bd.fillet(top_v, radius=41.5)
    mid_v = [v for v in face.vertices() if (z_k + 45.0) < v.Y < (z_h - 45.0)]
    if mid_v:
        face = bd.fillet(mid_v, radius=16.0)

    cutouts = [
        *plasma.actuator_mount_holes(dims.BORE_HIP, 6, dims.BCD_HIP, dims.HOLE_M8, 0.0, z_k, 0.0),
        *plasma.actuator_mount_holes(dims.BORE_HIP, 6, dims.BCD_HIP, dims.HOLE_M8, 0.0, z_h, 0.0),
        # Three horizontal bulkhead slots at Z = 582, 678, 774
        plasma.slot_face(dims.SLOT_6_L, dims.SLOT_6_W, 0.0, 582.0, 0.0),
        plasma.slot_face(dims.SLOT_6_L, dims.SLOT_6_W, 0.0, 678.0, 0.0),
        plasma.slot_face(dims.SLOT_6_L, dims.SLOT_6_W, 0.0, 774.0, 0.0),
        # Large Warren-truss lightening bays
        plasma.truss_trapezoid(-30.0, 30.0, 601.0, 659.0, 601.0, 659.0, fillet_r=6.0),
        plasma.truss_trapezoid(-30.0, 30.0, 697.0, 755.0, 697.0, 755.0, fillet_r=6.0),
        plasma.truss_triangle((-24.0, 563.0), (24.0, 563.0), (0.0, 538.0), fillet_r=4.0),
        plasma.truss_triangle((-22.0, 793.0), (22.0, 793.0), (0.0, 818.0), fillet_r=4.0),
    ]
    face = plasma.cut_features(face, cutouts)
    plate = plasma.extrude_plate(face, t, label, "heavy", centered_z=True)
    return plasma.place_in_yz(plate, x_pos)


def _thigh_bulkhead(label, z_pos, y_front, y_rear):
    """6.0 mm horizontal thigh bulkhead spanning X in [-32, +32] with tabs into ±38 spars."""
    t = dims.T_HEAVY
    depth = y_rear - y_front
    ym = 0.5 * (y_front + y_rear)
    face = plasma.rect_face(64.0, depth, 0.0, ym, fillet_r=3.0)
    tabs = [
        (-(32.0 + (t - 2.0) / 2.0), 0.0, t + 2.0, dims.TAB_6_L, 0.0),
        ( (32.0 + (t - 2.0) / 2.0), 0.0, t + 2.0, dims.TAB_6_L, 0.0),
        # Front tab protruding -3.0 mm into 3 mm thigh front armor
        (0.0, y_front - (dims.T_STRUCT - 2.0) / 2.0, dims.TAB_6S_L, dims.T_STRUCT + 2.0, 0.0),
        # Rear tab protruding +3.0 mm into 3 mm thigh rear armor
        (0.0, y_rear  + (dims.T_STRUCT - 2.0) / 2.0, dims.TAB_6S_L, dims.T_STRUCT + 2.0, 0.0),
    ]
    face = plasma.add_tabs(face, tabs)
    face = plasma.cut_features(face, [plasma.circle_face(26.0, 0.0, ym)])
    return plasma.place_in_xy(plasma.extrude_plate(face, t, label, "heavy"), z_pos)


def _thigh_front_armor():
    """3.0 mm orange powder-coated quadriceps exoskeleton plate slotting onto front bulkheads."""
    t = dims.T_STRUCT
    # Front bulkhead face at Y = -54.0 -> armor sits at Y = -55.5 (spans [-57, -54])
    pts = [
        (-34.0, 548.0), (34.0, 548.0),
        (44.0,  640.0), (46.0, 780.0),
        (34.0,  806.0), (-34.0, 806.0),
        (-46.0, 780.0), (-44.0, 640.0),
    ]
    face = plasma.polygon_face(pts, fillet_r=7.0)
    cutouts = [
        plasma.slot_face(dims.SLOT_6S_L, dims.SLOT_6S_W, 0.0, 582.0, 0.0),
        plasma.slot_face(dims.SLOT_6S_L, dims.SLOT_6S_W, 0.0, 678.0, 0.0),
        plasma.slot_face(dims.SLOT_6S_L, dims.SLOT_6S_W, 0.0, 774.0, 0.0),
        plasma.rect_face(32.0, 40.0, 0.0, 630.0, fillet_r=6.0),
        plasma.rect_face(34.0, 40.0, 0.0, 726.0, fillet_r=6.0),
    ]
    face = plasma.cut_features(face, cutouts)
    plate = plasma.extrude_plate(face, t, "thigh_front_armor", "orange", centered_z=True)
    return plasma.place_in_xz(plate, -54.0 - t / 2.0)


def _thigh_rear_armor():
    """3.0 mm charcoal powder-coated hamstring structural cover slotting onto rear bulkheads."""
    t = dims.T_STRUCT
    pts = [
        (-32.0, 558.0), (32.0, 558.0),
        (40.0,  655.0), (40.0, 780.0),
        (32.0,  804.0), (-32.0, 804.0),
        (-40.0, 780.0), (-40.0, 655.0),
    ]
    face = plasma.polygon_face(pts, fillet_r=7.0)
    cutouts = [
        plasma.slot_face(dims.SLOT_6S_L, dims.SLOT_6S_W, 0.0, 582.0, 0.0),
        plasma.slot_face(dims.SLOT_6S_L, dims.SLOT_6S_W, 0.0, 678.0, 0.0),
        plasma.slot_face(dims.SLOT_6S_L, dims.SLOT_6S_W, 0.0, 774.0, 0.0),
        plasma.circle_face(28.0, 0.0, 630.0),
        plasma.circle_face(28.0, 0.0, 726.0),
    ]
    face = plasma.cut_features(face, cutouts)
    plate = plasma.extrude_plate(face, t, "thigh_rear_armor", "charcoal", centered_z=True)
    return plasma.place_in_xz(plate, 54.0 + t / 2.0)


def build_thigh_parts():
    """Return list of placed flat plasma-cut steel parts forming one complete thigh."""
    return [
        _thigh_spar("thigh_spar_left",   dims.THIGH_SPAR_X),
        _thigh_spar("thigh_spar_right", -dims.THIGH_SPAR_X),
        _thigh_bulkhead("thigh_bh_low",  582.0, -54.0, 54.0),
        _thigh_bulkhead("thigh_bh_mid",  678.0, -54.0, 54.0),
        _thigh_bulkhead("thigh_bh_high", 774.0, -54.0, 54.0),
        _thigh_front_armor(),
        _thigh_rear_armor(),
    ]


# ============================================================================
# HIP ROLL CARRIER (Z_HIP_PITCH = 876 -> Z_HIP_ROLL = 942)
# ============================================================================

def build_hip_roll_carrier_parts():
    """6.0 mm steel 2-axis hip carrier bridging Hip Pitch (X=±42) to Hip Roll (Y=±54)."""
    t = dims.T_HEAVY
    z_p = dims.Z_HIP_PITCH  # 868
    z_r = dims.Z_HIP_ROLL   # 944

    # 1. Front & rear roll plates at Y = ±54 (inner ±51 -> full clearance for thigh at 48 deg crouch & march!)
    # Hanging side ears stop at Z = 881 (slot at Z=897 -> 8 mm bottom rim != 6.0 mm thickness)
    roll_pts = [
        (-52.0, 881.0), (-32.0, 881.0),
        (-32.0, 906.0), ( 32.0, 906.0),
        ( 32.0, 881.0), ( 52.0, 881.0),
        ( 52.0, 985.0), (-52.0, 985.0),
    ]
    wire = bd.Wire.make_polygon([bd.Vector(x, y, 0.0) for x, y in roll_pts], close=True)
    roll_2d = bd.Face(wire)
    top_v = [v for v in roll_2d.vertices() if v.Y > 960.0]
    roll_2d = bd.fillet(top_v, radius=41.5)
    other_v = [v for v in roll_2d.vertices() if v.Y < 915.0]
    roll_2d = bd.fillet(other_v, radius=4.0)

    roll_cutouts = [
        *plasma.actuator_mount_holes(
            dims.BORE_HIP, 4, dims.BCD_HIP, dims.HOLE_M8, 0.0, z_r, start_angle_deg=45.0
        ),
        plasma.slot_face(dims.SLOT_6S_L, dims.SLOT_6S_W, -dims.HIP_PITCH_EAR_X, 897.0, 90.0),
        plasma.slot_face(dims.SLOT_6S_L, dims.SLOT_6S_W,  dims.HIP_PITCH_EAR_X, 897.0, 90.0),
    ]
    roll_2d = plasma.cut_features(roll_2d, roll_cutouts)
    roll_f = plasma.place_in_xz(
        plasma.extrude_plate(roll_2d, t, "hip_roll_front", "heavy"),
        -dims.HIP_ROLL_CARRIER_Y,
    )
    roll_r = plasma.place_in_xz(
        plasma.extrude_plate(roll_2d, t, "hip_roll_rear", "heavy"),
        dims.HIP_ROLL_CARRIER_Y,
    )

    # 2. Left & right hip pitch clevis ears at X = ±42 (in YZ plane: local X = Y, local Y = Z)
    # Span Y in [-51, +51] (between roll plates inner faces ±51), Z in [823, 932]
    y_in = dims.HIP_ROLL_CARRIER_Y - t / 2.0  # 51.0
    pitch_pts = [
        (-y_in, z_p - 45.0), ( y_in, z_p - 45.0),
        ( y_in, 932.0), (-y_in, 932.0),
    ]
    pw = bd.Wire.make_polygon([bd.Vector(x, y, 0.0) for x, y in pitch_pts], close=True)
    pitch_2d = bd.Face(pw)
    bot_v = [v for v in pitch_2d.vertices() if v.Y < z_p - 20.0]
    pitch_2d = bd.fillet(bot_v, radius=44.5)
    top_v = [v for v in pitch_2d.vertices() if v.Y > 910.0]
    pitch_2d = bd.fillet(top_v, radius=8.0)

    # Tabs protruding into roll plates at Y = ±51..±57, Z = 897
    pitch_tabs = [
        (-(y_in + (t - 2.0) / 2.0), 897.0, t + 2.0, dims.TAB_6S_L, 0.0),
        ( (y_in + (t - 2.0) / 2.0), 897.0, t + 2.0, dims.TAB_6S_L, 0.0),
    ]
    pitch_2d = plasma.add_tabs(pitch_2d, pitch_tabs)
    pitch_cutouts = plasma.actuator_mount_holes(
        dims.BORE_HIP, 6, dims.BCD_HIP, dims.HOLE_M8, 0.0, z_p, start_angle_deg=0.0
    )
    pitch_2d = plasma.cut_features(pitch_2d, pitch_cutouts)
    pitch_l = plasma.place_in_yz(
        plasma.extrude_plate(pitch_2d, t, "hip_pitch_ear_left", "heavy"),
        dims.HIP_PITCH_EAR_X,
    )
    pitch_r = plasma.place_in_yz(
        plasma.extrude_plate(pitch_2d, t, "hip_pitch_ear_right", "heavy"),
        -dims.HIP_PITCH_EAR_X,
    )
    return [roll_f, roll_r, pitch_l, pitch_r]


# ============================================================================
# HIP YAW CLEVIS (Z_HIP_ROLL = 942 -> Z = 995, 1.0 mm below pelvis deck Z=996)
# ============================================================================

def build_hip_yaw_clevis_parts():
    """6.0 mm steel hip yaw turntable + twin front/rear roll clevis ears."""
    t = dims.T_HEAVY
    z_r = dims.Z_HIP_ROLL        # 942
    z_top = dims.Z_PELVIS_BOT - dims.JOINT_CLR  # 995.0
    z_plate_bot = z_top - t      # 989.0

    # 1. Horizontal Hip Yaw Rotor Plate (Z = 989..995)
    # Depth 146 mm (Y in [-73, +73]) gives 73 - (61 + 3.15) = 8.85 mm >= 6 mm outer web!
    rotor_2d = plasma.rect_face(106.0, 146.0, 0.0, 0.0, fillet_r=18.0)
    rotor_cutouts = [
        *plasma.actuator_mount_holes(dims.BORE_HIP, 6, dims.BCD_HIP, dims.HOLE_M8, 0.0, 0.0, 30.0),
        # Front & rear clevis ear tab slots at Y = ±55, X = ±24 (2 slots per ear)
        plasma.slot_face(dims.SLOT_6S_L, dims.SLOT_6S_W, -24.0, -dims.HIP_YAW_CLEVIS_Y, 0.0),
        plasma.slot_face(dims.SLOT_6S_L, dims.SLOT_6S_W,  24.0, -dims.HIP_YAW_CLEVIS_Y, 0.0),
        plasma.slot_face(dims.SLOT_6S_L, dims.SLOT_6S_W, -24.0,  dims.HIP_YAW_CLEVIS_Y, 0.0),
        plasma.slot_face(dims.SLOT_6S_L, dims.SLOT_6S_W,  24.0,  dims.HIP_YAW_CLEVIS_Y, 0.0),
    ]
    rotor_2d = plasma.cut_features(rotor_2d, rotor_cutouts)
    rotor = plasma.place_in_xy(
        plasma.extrude_plate(rotor_2d, t, "hip_yaw_rotor", "heavy", centered_z=True),
        z_plate_bot + t / 2.0,
    )

    # 2. Front & rear hanging roll clevis ears at Y = ±55 (inner ±52 -> 1.0 mm outside roll carrier!)
    # Span X in [-46, +46], Z in [896, 989], semicircular bottom R=45.5 centered at Z=942!
    ear_pts = [
        (-46.0, z_r - 46.0), (46.0, z_r - 46.0),
        ( 46.0, z_plate_bot), (-46.0, z_plate_bot),
    ]
    ew = bd.Wire.make_polygon([bd.Vector(x, y, 0.0) for x, y in ear_pts], close=True)
    ear_2d = bd.Face(ew)
    bot_v = [v for v in ear_2d.vertices() if v.Y < z_r]
    ear_2d = bd.fillet(bot_v, radius=45.5)

    # Top tabs protruding +6.0 mm up into rotor plate (Z = 989..995) at X = ±24
    ear_tabs = [
        (-24.0, z_plate_bot + (t - 2.0) / 2.0, dims.TAB_6S_L, t + 2.0, 0.0),
        ( 24.0, z_plate_bot + (t - 2.0) / 2.0, dims.TAB_6S_L, t + 2.0, 0.0),
    ]
    ear_2d = plasma.add_tabs(ear_2d, ear_tabs)
    ear_cutouts = plasma.actuator_mount_holes(
        dims.BORE_HIP, 4, dims.BCD_HIP, dims.HOLE_M8, 0.0, z_r, start_angle_deg=45.0
    )
    ear_2d = plasma.cut_features(ear_2d, ear_cutouts)
    ear_f = plasma.place_in_xz(
        plasma.extrude_plate(ear_2d, t, "hip_yaw_clevis_front", "heavy"),
        -dims.HIP_YAW_CLEVIS_Y,
    )
    ear_r = plasma.place_in_xz(
        plasma.extrude_plate(ear_2d, t, "hip_yaw_clevis_rear", "heavy"),
        dims.HIP_YAW_CLEVIS_Y,
    )
    return [rotor, ear_f, ear_r]


@model
def shin_assembly():
    return bd.Compound(children=build_shin_parts(), label="shin_assembly")


@model
def thigh_assembly():
    return bd.Compound(children=build_thigh_parts(), label="thigh_assembly")


@model
def hip_roll_carrier():
    return bd.Compound(children=build_hip_roll_carrier_parts(), label="hip_roll_carrier")


@model
def hip_yaw_clevis():
    return bd.Compound(children=build_hip_yaw_clevis_parts(), label="hip_yaw_clevis")


@model
def full_leg_preview():
    """Full stacked leg preview (foot -> ankle -> shin -> thigh -> hip roll -> hip yaw)."""
    return bd.Compound(
        children=[
            foot_assembly().shape,
            ankle_gimbal().shape,
            shin_assembly().shape,
            thigh_assembly().shape,
            hip_roll_carrier().shape,
            hip_yaw_clevis().shape,
        ],
        label="full_leg_preview",
    )


if __name__ == "__main__":
    full_leg_preview()
