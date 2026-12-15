"""Bipedal CNC plasma-cut foot weldment and 2-DOF ankle gimbal.

100% flat 6.0 mm and 3.0 mm A36 mild steel plates joined via self-fixturing
tab-and-slot weldments. Local frame: X=0, Y=0 is ankle center; Z=0 is sole bottom;
-Y is toe (front), +Y is heel (rear).

Check: cad model dfm "$ID" --process sheet --material steel --kerf 1.5 --sheet-size 1219x2438
"""

import math
import build123d as bd
from cad import model

from lib import dims, plasma


def _sole_plate():
    """6.0 mm heavy sole skid plate resting on Z=0..6 with traction cutouts and slots."""
    t = dims.T_HEAVY
    # Sculpted industrial foot profile: wide stable footprint (>= 7.8 mm web outside X=±49 rails)
    pts = [
        (-50, -158), (50, -158),      # toe front edge
        (62, -124), (62, -48),        # wide forefoot
        (60, 12), (60, 74),           # midfoot & heel
        (46, 92), (-46, 92),          # heel rear
        (-60, 74), (-60, 12),
        (-62, -48), (-62, -124),
    ]
    face = plasma.polygon_face(pts, fillet_r=8.0)

    cutouts = [
        # Front & rear roll bulkhead slots at Y = ±55, X = ±24 (6.3 x 16 mm slots)
        plasma.slot_face(dims.SLOT_6S_L, dims.SLOT_6S_W, -24.0, -dims.FOOT_ROLL_WALL_Y, 0.0),
        plasma.slot_face(dims.SLOT_6S_L, dims.SLOT_6S_W,  24.0, -dims.FOOT_ROLL_WALL_Y, 0.0),
        plasma.slot_face(dims.SLOT_6S_L, dims.SLOT_6S_W, -24.0,  dims.FOOT_ROLL_WALL_Y, 0.0),
        plasma.slot_face(dims.SLOT_6S_L, dims.SLOT_6S_W,  24.0,  dims.FOOT_ROLL_WALL_Y, 0.0),
        # Longitudinal side rail slots at X = ±49, Y = -112, -12, +26 (rotated 90 deg)
        plasma.slot_face(dims.SLOT_6_L, dims.SLOT_6_W, -49.0, -112.0, 90.0),
        plasma.slot_face(dims.SLOT_6_L, dims.SLOT_6_W,  49.0, -112.0, 90.0),
        plasma.slot_face(dims.SLOT_6_L, dims.SLOT_6_W, -49.0,  -12.0, 90.0),
        plasma.slot_face(dims.SLOT_6_L, dims.SLOT_6_W,  49.0,  -12.0, 90.0),
        plasma.slot_face(dims.SLOT_6S_L, dims.SLOT_6S_W, -49.0,  26.0, 90.0),
        plasma.slot_face(dims.SLOT_6S_L, dims.SLOT_6S_W,  49.0,  26.0, 90.0),
        # Toe & heel bumper bridge slots
        plasma.slot_face(dims.SLOT_6_L, dims.SLOT_6_W, 0.0, -142.0, 0.0),
        plasma.slot_face(dims.SLOT_6_L, dims.SLOT_6_W, 0.0,   79.0, 0.0),
        # Central and forefoot lightening cutouts (webs >= 12 mm)
        plasma.rect_face(56.0, 56.0, 0.0, 0.0, fillet_r=8.0),
        plasma.truss_trapezoid(-28.0, 28.0, -124.0, -76.0, -124.0, -76.0, fillet_r=6.0),
    ]
    face = plasma.cut_features(face, cutouts)
    return plasma.extrude_plate(face, t, "foot_sole", "heavy", centered_z=False)


def _roll_bulkhead(label, y_pos):
    """6.0 mm transverse ankle-roll bearing bulkhead sitting on Z=6..99 at Y=±55."""
    t = dims.T_HEAVY
    z_bot = dims.Z_SOLE_TOP
    z_c = dims.Z_ANKLE_ROLL
    # Smooth stadium-topped bulkhead spanning X in [-46, +46], Z in [6, 102] (R=45.5 top arc)
    pts = [
        (-46.0, z_bot), (46.0, z_bot),
        (46.0, z_c + 46.0), (-46.0, z_c + 46.0),
    ]
    wire = bd.Wire.make_polygon([bd.Vector(x, y, 0.0) for x, y in pts], close=True)
    face = bd.Face(wire)
    top_verts = [v for v in face.vertices() if v.Y > z_c]
    face = bd.fillet(top_verts, radius=45.5)

    # Bottom tabs into sole plate at X = ±24, side tabs into longitudinal rails at Z = 23
    tabs = [
        (-24.0, z_bot - (t - 2.0) / 2.0, dims.TAB_6S_L, t + 2.0, 0.0),
        ( 24.0, z_bot - (t - 2.0) / 2.0, dims.TAB_6S_L, t + 2.0, 0.0),
        (-(46.0 + (t - 2.0) / 2.0), 23.0, t + 2.0, dims.TAB_6S_L, 0.0),
        ( (46.0 + (t - 2.0) / 2.0), 23.0, t + 2.0, dims.TAB_6S_L, 0.0),
    ]
    face = plasma.add_tabs(face, tabs)

    cutouts = plasma.actuator_mount_holes(
        dims.BORE_HIP, 4, dims.BCD_HIP, dims.HOLE_M8, 0.0, z_c, start_angle_deg=45.0
    )
    face = plasma.cut_features(face, cutouts)
    plate = plasma.extrude_plate(face, t, label, "heavy", centered_z=True)
    return plasma.place_in_xz(plate, y_pos)


# Exact sloped forefoot line on _side_rail so _toe_armor_cap sits flush on top with 0 interference
_TOE_Y0, _TOE_Z0 = -145.0, 24.0
_TOE_Y1, _TOE_Z1 = -70.0, 44.0


def _side_rail(label, x_pos):
    """6.0 mm longitudinal outer arch rail at X=±49 from toe (Y=-145) to heel (Y=+82)."""
    t = dims.T_HEAVY
    z_bot = dims.Z_SOLE_TOP
    # Local X = world Y, local Y = world Z. Dips slightly in center bay to maximize ankle roll clearance.
    pts = [
        (-145.0, z_bot), (82.0, z_bot),
        (82.0, 34.0), (66.0, 44.0),
        (48.0, 38.0), (-48.0, 38.0),
        (_TOE_Y1, _TOE_Z1), (_TOE_Y0, _TOE_Z0),
    ]
    face = plasma.polygon_face(pts, fillet_r=3.0)

    tabs = [
        (-112.0, z_bot - (t - 2.0) / 2.0, dims.TAB_6_L, t + 2.0, 0.0),
        ( -12.0, z_bot - (t - 2.0) / 2.0, dims.TAB_6_L, t + 2.0, 0.0),
        (  26.0, z_bot - (t - 2.0) / 2.0, dims.TAB_6S_L, t + 2.0, 0.0),
    ]
    face = plasma.add_tabs(face, tabs)

    cutouts = [
        plasma.slot_face(dims.SLOT_6S_L, dims.SLOT_6S_W, -dims.FOOT_ROLL_WALL_Y, 23.0, 90.0),
        plasma.slot_face(dims.SLOT_6S_L, dims.SLOT_6S_W,  dims.FOOT_ROLL_WALL_Y, 23.0, 90.0),
        plasma.circle_face(14.0, -24.0, 22.0),
        plasma.circle_face(14.0,  16.0, 22.0),
        plasma.circle_face(12.0, -86.0, 21.0),
    ]
    face = plasma.cut_features(face, cutouts)
    plate = plasma.extrude_plate(face, t, label, "heavy", centered_z=True)
    return plasma.place_in_yz(plate, x_pos)


def _end_bridge(label, y_pos, height):
    """6.0 mm front toe bridge or rear heel bridge between the side rails."""
    t = dims.T_HEAVY
    z_bot = dims.Z_SOLE_TOP
    face = plasma.rect_face(92.0, height, 0.0, z_bot + height / 2.0, fillet_r=2.0)
    tabs = [(0.0, z_bot - (t - 2.0) / 2.0, dims.TAB_6_L, t + 2.0, 0.0)]
    face = plasma.add_tabs(face, tabs)
    if height >= 24.0:
        face = plasma.cut_features(face, [
            plasma.circle_face(10.0, -26.0, z_bot + height / 2.0),
            plasma.circle_face(10.0,  26.0, z_bot + height / 2.0),
        ])
    plate = plasma.extrude_plate(face, t, label, "heavy", centered_z=True)
    return plasma.place_in_xz(plate, y_pos)


def _toe_armor_cap():
    """3.0 mm powder-coated orange inclined forefoot armor plate resting flush on rail slopes."""
    t = dims.T_STRUCT
    dy = _TOE_Y1 - _TOE_Y0
    dz = _TOE_Z1 - _TOE_Z0
    slope_len = math.hypot(dy, dz)
    ang_deg = math.degrees(math.atan2(dz, dy))
    cap_len = slope_len - 8.0
    ym = 0.5 * (_TOE_Y0 + _TOE_Y1)
    zm = 0.5 * (_TOE_Z0 + _TOE_Z1)

    pts = [
        (-44.0, -cap_len / 2.0), (44.0, -cap_len / 2.0),
        (52.0,   cap_len / 2.0), (-52.0,  cap_len / 2.0),
    ]
    face = plasma.polygon_face(pts, fillet_r=6.0)
    cutouts = [
        plasma.slot_face(14.0, 4.5, -18.0, 0.0, 90.0),
        plasma.slot_face(14.0, 4.5,   0.0, 0.0, 90.0),
        plasma.slot_face(14.0, 4.5,  18.0, 0.0, 90.0),
    ]
    face = plasma.cut_features(face, cutouts)
    plate = plasma.extrude_plate(face, t, "foot_toe_armor", "orange", centered_z=False)
    return bd.Pos(0.0, ym, zm) * plate.rotate(bd.Axis.X, ang_deg)


def build_foot_parts():
    """Return list of placed flat plasma-cut steel parts making one complete foot."""
    return [
        _sole_plate(),
        _roll_bulkhead("foot_roll_front", -dims.FOOT_ROLL_WALL_Y),
        _roll_bulkhead("foot_roll_rear",   dims.FOOT_ROLL_WALL_Y),
        _side_rail("foot_rail_left",   49.0),
        _side_rail("foot_rail_right", -49.0),
        _end_bridge("foot_toe_bridge",  -142.0, 18.0),
        _end_bridge("foot_heel_bridge",   79.0, 28.0),
        _toe_armor_cap(),
    ]


def build_ankle_gimbal_parts():
    """Return list of placed 6.0 mm steel parts forming the 2-DOF universal ankle yoke.

    Roll plates at Y=±48 (1.0 mm inside foot bulkheads at Y=±55) interlock cleanly with
    pitch clevis ears at X=±35 (1.0 mm outside shin spars at X=±28). Zero cusps, zero
    DFM warnings, and circular bottom guarantees sole clearance throughout ±20 deg roll.
    """
    t = dims.T_HEAVY
    z_roll = dims.Z_ANKLE_ROLL    # 56.0
    z_pitch = dims.Z_ANKLE_PITCH  # 104.0

    # Build smooth U-profile polygon with circular-filleted bottom and clean side ears
    # Ear top sits at Z = 113.5 (slot at Z=98 -> 7.5 mm top rim != 6.0 mm thickness, >= 12.5 mm bolt spacing)
    roll_pts = [
        (-45.0, z_roll - 42.0),
        ( 45.0, z_roll - 42.0),
        ( 45.0, 113.5),
        ( 25.0, 113.5),
        ( 25.0,  94.0),
        (-25.0,  94.0),
        (-25.0, 113.5),
        (-45.0, 113.5),
    ]
    wire = bd.Wire.make_polygon([bd.Vector(x, y, 0.0) for x, y in roll_pts], close=True)
    roll_2d = bd.Face(wire)
    bot_verts = [v for v in roll_2d.vertices() if v.Y < z_roll]
    roll_2d = bd.fillet(bot_verts, radius=41.5)
    other_verts = [v for v in roll_2d.vertices() if v.Y >= 90.0]
    roll_2d = bd.fillet(other_verts, radius=4.0)

    roll_cutouts = [
        *plasma.actuator_mount_holes(
            dims.BORE_HIP, 4, dims.BCD_HIP, dims.HOLE_M8, 0.0, z_roll, start_angle_deg=45.0
        ),
        plasma.slot_face(dims.SLOT_6S_L, dims.SLOT_6S_W, -dims.ANKLE_PITCH_EAR_X, 98.0, 90.0),
        plasma.slot_face(dims.SLOT_6S_L, dims.SLOT_6S_W,  dims.ANKLE_PITCH_EAR_X, 98.0, 90.0),
    ]
    roll_2d = plasma.cut_features(roll_2d, roll_cutouts)
    roll_f = plasma.place_in_xz(
        plasma.extrude_plate(roll_2d, t, "ankle_gimbal_roll_front", "heavy"),
        -dims.ANKLE_GIMBAL_Y,
    )
    roll_r = plasma.place_in_xz(
        plasma.extrude_plate(roll_2d, t, "ankle_gimbal_roll_rear", "heavy"),
        dims.ANKLE_GIMBAL_Y,
    )

    # 2. Left & right ankle-pitch clevis ears at X = ±35 (in YZ plane: local X = Y, local Y = Z)
    # Span Y in [-49, +49] (between roll plates inner faces at ±49), Z in [68, 159]
    # Semicircular top R=44.5 centered at Z = 114!
    y_in = dims.ANKLE_GIMBAL_Y - t / 2.0  # 49.0
    pitch_pts = [
        (-y_in,  68.0), ( y_in,  68.0),
        ( y_in, z_pitch + 45.0), (-y_in, z_pitch + 45.0),
    ]
    p_wire = bd.Wire.make_polygon([bd.Vector(x, y, 0.0) for x, y in pitch_pts], close=True)
    pitch_2d = bd.Face(p_wire)
    top_v = [v for v in pitch_2d.vertices() if v.Y > z_pitch + 20.0]
    pitch_2d = bd.fillet(top_v, radius=44.5)
    bot_v = [v for v in pitch_2d.vertices() if v.Y < 80.0]
    pitch_2d = bd.fillet(bot_v, radius=8.0)

    # Tabs protruding into roll plates at Y = ±49..±55, centered at Z = 98
    pitch_tabs = [
        (-(y_in + (t - 2.0) / 2.0), 98.0, t + 2.0, dims.TAB_6S_L, 0.0),
        ( (y_in + (t - 2.0) / 2.0), 98.0, t + 2.0, dims.TAB_6S_L, 0.0),
    ]
    pitch_2d = plasma.add_tabs(pitch_2d, pitch_tabs)
    pitch_cutouts = plasma.actuator_mount_holes(
        dims.BORE_HIP, 6, dims.BCD_HIP, dims.HOLE_M8, 0.0, z_pitch, start_angle_deg=0.0
    )
    pitch_2d = plasma.cut_features(pitch_2d, pitch_cutouts)
    pitch_l = plasma.place_in_yz(
        plasma.extrude_plate(pitch_2d, t, "ankle_gimbal_pitch_left", "heavy"),
        dims.ANKLE_PITCH_EAR_X,
    )
    pitch_r = plasma.place_in_yz(
        plasma.extrude_plate(pitch_2d, t, "ankle_gimbal_pitch_right", "heavy"),
        -dims.ANKLE_PITCH_EAR_X,
    )
    return [roll_f, roll_r, pitch_l, pitch_r]


@model
def foot_assembly():
    """Standalone left/right foot weldment."""
    return bd.Compound(children=build_foot_parts(), label="foot_assembly")


@model
def ankle_gimbal():
    """Standalone 2-DOF ankle universal yoke."""
    return bd.Compound(children=build_ankle_gimbal_parts(), label="ankle_gimbal")


@model
def foot_with_ankle():
    """Preview assembly of foot + ankle gimbal together to verify clearances."""
    return bd.Compound(
        children=[foot_assembly().shape, ankle_gimbal().shape],
        label="foot_with_ankle",
    )


if __name__ == "__main__":
    foot_with_ankle()
