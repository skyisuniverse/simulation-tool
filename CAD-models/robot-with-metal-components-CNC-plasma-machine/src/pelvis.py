"""CNC plasma-cut structural steel pelvis chassis and waist turntable.

100% flat 6.0 mm structural mild steel interlocking plates + 3.0 mm powder-coated
steel pelvic armor guards. Spans Z = 996..1096 mm (pelvis) and Z = 1097..1190 mm
(waist yaw/pitch turntable).

Check: cad model dfm "$ID" --process sheet --material steel --kerf 1.5 --sheet-size 1219x2438
"""

import build123d as bd
from cad import model

from lib import dims, plasma
from leg import full_leg_preview


def _pelvis_deck(label, z_center, is_top=False):
    """6.0 mm horizontal pelvis bottom or top deck plate (352 x 154 mm)."""
    t = dims.T_HEAVY
    # Sculpted hexagonal-chamfered pelvis outline (outer X=±176 gives >= 7.8 mm web outside ±164 ribs)
    pts = [
        (-156.0, -76.0), ( 156.0, -76.0),
        ( 176.0, -48.0), ( 176.0,  48.0),
        ( 156.0,  76.0), (-156.0,  76.0),
        (-176.0,  48.0), (-176.0, -48.0),
    ]
    face = plasma.polygon_face(pts, fillet_r=12.0)

    # Interlocking bulkhead slots:
    #   Front & rear walls at Y = ±58 (three slots per wall at X = -105, 0, +105)
    #   4 vertical longitudinal cross-ribs at X = ±54 and X = ±164 (at Y = 0)
    cutouts = [
        plasma.slot_face(dims.SLOT_6_L, dims.SLOT_6_W, -105.0, -58.0, 0.0),
        plasma.slot_face(dims.SLOT_6_L, dims.SLOT_6_W,    0.0, -58.0, 0.0),
        plasma.slot_face(dims.SLOT_6_L, dims.SLOT_6_W,  105.0, -58.0, 0.0),
        plasma.slot_face(dims.SLOT_6_L, dims.SLOT_6_W, -105.0,  58.0, 0.0),
        plasma.slot_face(dims.SLOT_6_L, dims.SLOT_6_W,    0.0,  58.0, 0.0),
        plasma.slot_face(dims.SLOT_6_L, dims.SLOT_6_W,  105.0,  58.0, 0.0),
        plasma.slot_face(dims.SLOT_6_L, dims.SLOT_6_W,  -54.0, 0.0, 90.0),
        plasma.slot_face(dims.SLOT_6_L, dims.SLOT_6_W,   54.0, 0.0, 90.0),
        plasma.slot_face(dims.SLOT_6_L, dims.SLOT_6_W, -164.0, 0.0, 90.0),
        plasma.slot_face(dims.SLOT_6_L, dims.SLOT_6_W,  164.0, 0.0, 90.0),
    ]

    if not is_top:
        # Bottom deck: Left & Right Hip Yaw actuator/bearing mounts at X = ±LEG_X (±115)
        # start_angle_deg=30 -> bolt max X = 115 + 25.98 + 4.5 = 145.48 -> web to X=164 slot (160.85) = 15.37 mm!
        cutouts.extend(plasma.actuator_mount_holes(
            dims.BORE_HIP, 6, dims.BCD_HIP, dims.HOLE_M8, -dims.LEG_X, 0.0, 30.0
        ))
        cutouts.extend(plasma.actuator_mount_holes(
            dims.BORE_HIP, 6, dims.BCD_HIP, dims.HOLE_M8,  dims.LEG_X, 0.0, 30.0
        ))
        cutouts.append(plasma.circle_face(36.0, 0.0, 0.0))
    else:
        cutouts.extend(plasma.actuator_mount_holes(
            dims.BORE_WAIST, 6, dims.BCD_WAIST, dims.HOLE_M8, 0.0, 0.0, start_angle_deg=30.0
        ))
        cutouts.append(plasma.circle_face(44.0, -dims.LEG_X, 0.0))
        cutouts.append(plasma.circle_face(44.0,  dims.LEG_X, 0.0))

    face = plasma.cut_features(face, cutouts)
    return plasma.place_in_xy(plasma.extrude_plate(face, t, label, "heavy"), z_center)


def _pelvis_wall(label, y_pos):
    """6.0 mm front or rear pelvic bulkhead wall spanning Z=1002..1090, X=-161..+161."""
    t = dims.T_HEAVY
    z_in_bot = dims.Z_PELVIS_BOT + t
    z_in_top = dims.Z_PELVIS_TOP - t
    zm = 0.5 * (z_in_bot + z_in_top)
    h = z_in_top - z_in_bot

    face = plasma.rect_face(322.0, h, 0.0, zm, fillet_r=3.0)
    tabs = []
    for x_tab in (-105.0, 0.0, 105.0):
        tabs.append((x_tab, z_in_bot - (t - 2.0) / 2.0, dims.TAB_6_L, t + 2.0, 0.0))
        tabs.append((x_tab, z_in_top + (t - 2.0) / 2.0, dims.TAB_6_L, t + 2.0, 0.0))
    tabs.append((-(161.0 + (t - 2.0) / 2.0), zm, t + 2.0, dims.TAB_6_L, 0.0))
    tabs.append(( (161.0 + (t - 2.0) / 2.0), zm, t + 2.0, dims.TAB_6_L, 0.0))
    face = plasma.add_tabs(face, tabs)

    cutouts = [
        plasma.slot_face(dims.SLOT_6_L, dims.SLOT_6_W, -54.0, zm, 90.0),
        plasma.slot_face(dims.SLOT_6_L, dims.SLOT_6_W,  54.0, zm, 90.0),
        plasma.truss_trapezoid(-140.0, -76.0, zm - 22.0, zm + 22.0, zm - 22.0, zm + 22.0, fillet_r=6.0),
        plasma.truss_trapezoid(  76.0, 140.0, zm - 22.0, zm + 22.0, zm - 22.0, zm + 22.0, fillet_r=6.0),
        plasma.rect_face(56.0, 44.0, 0.0, zm, fillet_r=7.0),
    ]
    face = plasma.cut_features(face, cutouts)
    plate = plasma.extrude_plate(face, t, label, "heavy", centered_z=True)
    return plasma.place_in_xz(plate, y_pos)


def _pelvis_rib(label, x_pos, is_outer=False):
    """6.0 mm vertical fore-aft pelvic stiffening rib at X = ±54 (inner) or X = ±164 (outer)."""
    t = dims.T_HEAVY
    z_in_bot = dims.Z_PELVIS_BOT + t
    z_in_top = dims.Z_PELVIS_TOP - t
    zm = 0.5 * (z_in_bot + z_in_top)
    h = z_in_top - z_in_bot

    if is_outer:
        # Depth 136 mm (Y in [-68, +68]) gives 68 - (58 + 3.15) = 6.85 mm >= 6 mm outer web!
        face = plasma.rect_face(136.0, h, 0.0, zm, fillet_r=4.0)
        tabs = [
            (0.0, z_in_bot - (t - 2.0) / 2.0, dims.TAB_6_L, t + 2.0, 0.0),
            (0.0, z_in_top + (t - 2.0) / 2.0, dims.TAB_6_L, t + 2.0, 0.0),
        ]
        face = plasma.add_tabs(face, tabs)
        cutouts = [
            plasma.slot_face(dims.SLOT_6_L, dims.SLOT_6_W, -58.0, zm, 90.0),
            plasma.slot_face(dims.SLOT_6_L, dims.SLOT_6_W,  58.0, zm, 90.0),
            plasma.rect_face(64.0, 42.0, 0.0, zm, fillet_r=8.0),
        ]
    else:
        face = plasma.rect_face(110.0, h, 0.0, zm, fillet_r=3.0)
        tabs = [
            (0.0, z_in_bot - (t - 2.0) / 2.0, dims.TAB_6_L, t + 2.0, 0.0),
            (0.0, z_in_top + (t - 2.0) / 2.0, dims.TAB_6_L, t + 2.0, 0.0),
            (-(55.0 + (t - 2.0) / 2.0), zm, t + 2.0, dims.TAB_6_L, 0.0),
            ( (55.0 + (t - 2.0) / 2.0), zm, t + 2.0, dims.TAB_6_L, 0.0),
        ]
        face = plasma.add_tabs(face, tabs)
        cutouts = [plasma.rect_face(58.0, 44.0, 0.0, zm, fillet_r=8.0)]

    face = plasma.cut_features(face, cutouts)
    plate = plasma.extrude_plate(face, t, label, "heavy", centered_z=True)
    return plasma.place_in_yz(plate, x_pos)


def _pelvis_front_armor():
    """3.0 mm orange powder-coated front pelvic armor shield mounted flush on front deck edge."""
    t = dims.T_STRUCT
    # Front deck edge is at Y = -76.0 -> armor sits at Y = -77.5 (spans [-79, -76])
    # Sculpted heroic V-chevron codpiece / waist belt plate
    pts = [
        (-138.0, 1086.0), (138.0, 1086.0),
        ( 126.0, 1018.0), ( 42.0,  972.0),
        ( -42.0,  972.0), (-126.0, 1018.0),
    ]
    face = plasma.polygon_face(pts, fillet_r=8.0)
    cutouts = [
        plasma.circle_face(dims.HOLE_M6, -98.0, 1054.0),
        plasma.circle_face(dims.HOLE_M6,  98.0, 1054.0),
        plasma.circle_face(dims.HOLE_M6, -24.0,  996.0),
        plasma.circle_face(dims.HOLE_M6,  24.0,  996.0),
        plasma.slot_face(14.0, 4.5, -52.0, 1048.0, 0.0),
        plasma.slot_face(14.0, 4.5,   0.0, 1048.0, 0.0),
        plasma.slot_face(14.0, 4.5,  52.0, 1048.0, 0.0),
    ]
    face = plasma.cut_features(face, cutouts)
    plate = plasma.extrude_plate(face, t, "pelvis_front_shield", "orange", centered_z=True)
    return plasma.place_in_xz(plate, -76.0 - t / 2.0)


def _pelvis_side_armor(label, x_side):
    """3.0 mm charcoal powder-coated hip skirt guard mounted flush on outer pelvis deck edge."""
    t = dims.T_STRUCT
    # Outer pelvis deck edge is at X = ±170 -> armor sits at ±(170 + 1.5) = ±171.5
    pts = [
        (-48.0, 1094.0), (48.0, 1094.0),
        ( 56.0, 1042.0), (38.0,  984.0),
        (-38.0,  984.0), (-56.0, 1042.0),
    ]
    face = plasma.polygon_face(pts, fillet_r=8.0)
    cutouts = [
        plasma.circle_face(dims.HOLE_M6, -24.0, 1068.0),
        plasma.circle_face(dims.HOLE_M6,  24.0, 1068.0),
        plasma.slot_face(14.0, 4.5, 0.0, 1034.0, 0.0),
    ]
    face = plasma.cut_features(face, cutouts)
    plate = plasma.extrude_plate(face, t, label, "charcoal", centered_z=True)
    return plasma.place_in_yz(plate, x_side * (176.0 + t / 2.0))


def build_pelvis_parts():
    """Return list of placed flat plasma-cut steel parts forming the pelvis chassis."""
    t = dims.T_HEAVY
    return [
        _pelvis_deck("pelvis_deck_bottom", dims.Z_PELVIS_BOT + t / 2.0, is_top=False),
        _pelvis_deck("pelvis_deck_top",    dims.Z_PELVIS_TOP - t / 2.0, is_top=True),
        _pelvis_wall("pelvis_wall_front", -58.0),
        _pelvis_wall("pelvis_wall_rear",   58.0),
        _pelvis_rib("pelvis_rib_inner_left",    54.0, is_outer=False),
        _pelvis_rib("pelvis_rib_inner_right",  -54.0, is_outer=False),
        _pelvis_rib("pelvis_rib_outer_left",   164.0, is_outer=True),
        _pelvis_rib("pelvis_rib_outer_right", -164.0, is_outer=True),
        _pelvis_front_armor(),
        _pelvis_side_armor("pelvis_guard_left",   1.0),
        _pelvis_side_armor("pelvis_guard_right", -1.0),
    ]


# ============================================================================
# WAIST TURNTABLE (Z_WAIST_YAW = 1097 -> Z_WAIST_PITCH = 1146)
# ============================================================================

def build_waist_turntable_parts():
    """6.0 mm steel waist yaw turntable + twin rising waist pitch clevis ears (X=±53)."""
    t = dims.T_HEAVY
    z_base = dims.Z_WAIST_YAW     # 1097.0 (1.0 mm clearance above pelvis top Z=1096)
    z_pitch = dims.Z_WAIST_PITCH  # 1146.0

    # 1. Horizontal Waist Turntable Plate (Z = 1097..1103)
    # Width 130 mm (X in [-65, +65]) so X=±53 slots have 65 - 56.15 = 8.85 mm outer web!
    # Depth 110 mm (Y in [-55, +55])
    base_2d = plasma.rect_face(132.0, 112.0, 0.0, 0.0, fillet_r=16.0)
    # Slots for left & right waist pitch clevis ears at X = ±53, Y = ±24
    # Check distance to BCD_WAIST=68 (R=34, bolt R=4.5 -> outer X = 38.5):
    #   slot inner X = 53 - 3.15 = 49.85 -> web at Y=0 is 11.35? Wait: at Y = ±24,
    #   bolt at 30 deg is (34*cos30=29.44, 17.0) -> dist to (49.85, 16.0) = 20.4 - 4.5 = 15.9 mm!!
    #   Use start_angle_deg=30.0 so bolts are at 30, 90, 150, 210, 270, 330 deg -> max X is 29.44 + 4.5 = 33.94!
    #   Web to X=53 slot (49.85) is 15.91 mm >= 12.0 mm!!
    base_cutouts = [
        *plasma.actuator_mount_holes(
            dims.BORE_WAIST, 6, dims.BCD_WAIST, dims.HOLE_M8, 0.0, 0.0, start_angle_deg=30.0
        ),
        plasma.slot_face(dims.SLOT_6S_L, dims.SLOT_6S_W, -dims.WAIST_PITCH_EAR_X, -24.0, 90.0),
        plasma.slot_face(dims.SLOT_6S_L, dims.SLOT_6S_W, -dims.WAIST_PITCH_EAR_X,  24.0, 90.0),
        plasma.slot_face(dims.SLOT_6S_L, dims.SLOT_6S_W,  dims.WAIST_PITCH_EAR_X, -24.0, 90.0),
        plasma.slot_face(dims.SLOT_6S_L, dims.SLOT_6S_W,  dims.WAIST_PITCH_EAR_X,  24.0, 90.0),
    ]
    base_2d = plasma.cut_features(base_2d, base_cutouts)
    turntable = plasma.place_in_xy(
        plasma.extrude_plate(base_2d, t, "waist_yaw_turntable", "heavy", centered_z=True),
        z_base + t / 2.0,
    )

    # 2. Left & right waist pitch clevis ears at X = ±53 (inner ±50 -> 1.0 mm outside spine X=±46!)
    # Local X = world Y, local Y = world Z. Spans Y in [-46, +46], Z in [1103, 1192]
    # Semicircular top R = 45.5 centered at Z = 1146.5!
    z_ear_bot = z_base + t  # 1103.0
    ear_pts = [
        (-46.0, z_ear_bot), (46.0, z_ear_bot),
        ( 46.0, z_pitch + 46.0), (-46.0, z_pitch + 46.0),
    ]
    ew = bd.Wire.make_polygon([bd.Vector(x, y, 0.0) for x, y in ear_pts], close=True)
    ear_2d = bd.Face(ew)
    top_v = [v for v in ear_2d.vertices() if v.Y > z_pitch]
    ear_2d = bd.fillet(top_v, radius=45.5)

    # Bottom tabs locking down into turntable at Y = ±24 (Z = 1097..1103)
    ear_tabs = [
        (-24.0, z_ear_bot - (t - 2.0) / 2.0, dims.TAB_6S_L, t + 2.0, 0.0),
        ( 24.0, z_ear_bot - (t - 2.0) / 2.0, dims.TAB_6S_L, t + 2.0, 0.0),
    ]
    ear_2d = plasma.add_tabs(ear_2d, ear_tabs)
    ear_cutouts = plasma.actuator_mount_holes(
        dims.BORE_WAIST, 6, dims.BCD_WAIST, dims.HOLE_M8, 0.0, z_pitch, start_angle_deg=0.0
    )
    ear_2d = plasma.cut_features(ear_2d, ear_cutouts)
    ear_l = plasma.place_in_yz(
        plasma.extrude_plate(ear_2d, t, "waist_pitch_ear_left", "heavy"),
        dims.WAIST_PITCH_EAR_X,
    )
    ear_r = plasma.place_in_yz(
        plasma.extrude_plate(ear_2d, t, "waist_pitch_ear_right", "heavy"),
        -dims.WAIST_PITCH_EAR_X,
    )
    return [turntable, ear_l, ear_r]


@model
def pelvis_assembly():
    return bd.Compound(children=build_pelvis_parts(), label="pelvis_assembly")


@model
def waist_turntable():
    return bd.Compound(children=build_waist_turntable_parts(), label="waist_turntable")


@model
def lower_body_preview():
    """Complete lower body (left + right legs + pelvis + waist turntable)."""
    leg = full_leg_preview().shape
    left_leg = bd.Pos(dims.LEG_X, 0.0, 0.0) * leg
    left_leg.label = "leg_left"
    right_leg = bd.Pos(-dims.LEG_X, 0.0, 0.0) * leg
    right_leg.label = "leg_right"
    return bd.Compound(
        children=[left_leg, right_leg, pelvis_assembly().shape, waist_turntable().shape],
        label="lower_body_preview",
    )


if __name__ == "__main__":
    lower_body_preview()
