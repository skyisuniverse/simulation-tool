"""CNC plasma-cut 2-DOF neck assembly and faceted industrial humanoid sensor helmet.

100% flat 3.0 mm mild steel interlocking plates (brushed steel structural frame +
charcoal stereo-vision visor bezel + orange cheek/crown armor plates).
Spans Z = 1503..1724 mm.

Check: cad model dfm "$ID" --process sheet --material steel --kerf 1.5 --sheet-size 1219x2438
"""

import build123d as bd
from cad import model

from lib import dims, plasma


# ============================================================================
# NECK ASSEMBLY (Z_NECK_YAW = 1503 -> Z_NECK_PITCH = 1552)
# ============================================================================

def build_neck_parts():
    """3.0 mm steel neck yaw turntable + twin neck pitch clevis ears at X = ±30."""
    t = dims.T_STRUCT
    z_base = dims.Z_NECK_YAW     # 1503.0 (1.0 mm above torso collar deck Z=1502)
    z_pitch = dims.Z_NECK_PITCH  # 1552.0
    ny = dims.NECK_Y             # -8.0

    # 1. Horizontal Neck Yaw Rotor Plate (Z = 1503..1506) centered at (0, ny)
    rotor_2d = plasma.rect_face(82.0, 82.0, 0.0, ny, fillet_r=14.0)
    # Matching Neck Yaw mount: BORE_SHOULDER=24 + 4x M8 on BCD=58 at 45 deg -> bolts at (±20.5, ny ± 20.5)
    # Neck pitch ear slots at X = ±30 (inner 28.35), Y = ny (length 14 -> Y in [ny-7, ny+7]):
    #   Distance from bolt (20.5, ny+20.5) to slot corner (28.35, ny+7):
    #     hypot(7.85, 13.5) = 15.6 - 4.5 = 11.1 mm >> 6 mm (2*T_STRUCT)!
    #   Outer web X=41 - 31.65 = 9.35 mm >> 3 mm!
    rotor_cutouts = [
        *plasma.actuator_mount_holes(
            dims.BORE_SHOULDER, 4, dims.BCD_SHOULDER, dims.HOLE_M8, 0.0, ny, 45.0
        ),
        plasma.slot_face(dims.SLOT_3_L, dims.SLOT_3_W, -dims.NECK_CLEVIS_X, ny, 90.0),
        plasma.slot_face(dims.SLOT_3_L, dims.SLOT_3_W,  dims.NECK_CLEVIS_X, ny, 90.0),
    ]
    rotor_2d = plasma.cut_features(rotor_2d, rotor_cutouts)
    rotor = plasma.place_in_xy(
        plasma.extrude_plate(rotor_2d, t, "neck_yaw_rotor", "truss", centered_z=True),
        z_base + t / 2.0,
    )

    # 2. Twin Neck Pitch Clevis Ears at X = ±30 (inner ±28.5 -> 1.0 mm outside head spines ±26!)
    # Local X = world Y, local Y = world Z. Centered at Y = ny, Z = 1506..1582 (R=30 top around 1552)
    z_ear_bot = z_base + t  # 1506.0
    ear_pts = [
        (ny - 30.0, z_ear_bot), (ny + 30.0, z_ear_bot),
        (ny + 30.0, z_pitch + 30.0), (ny - 30.0, z_pitch + 30.0),
    ]
    ew = bd.Wire.make_polygon([bd.Vector(x, y, 0.0) for x, y in ear_pts], close=True)
    ear_2d = bd.Face(ew)
    top_v = [v for v in ear_2d.vertices() if v.Y > z_pitch]
    ear_2d = bd.fillet(top_v, radius=29.5)

    # Bottom tab locking down into rotor at Y = ny (Z = 1503..1506)
    ear_2d = plasma.add_tabs(ear_2d, [
        (ny, z_ear_bot - (t - 1.5) / 2.0, dims.TAB_3_L, t + 1.5, 0.0),
    ])
    ear_cutouts = plasma.actuator_mount_holes(
        dims.BORE_WRIST, 6, dims.BCD_WRIST, dims.HOLE_M6, ny, z_pitch, 0.0
    )
    ear_2d = plasma.cut_features(ear_2d, ear_cutouts)
    ear_l = plasma.place_in_yz(
        plasma.extrude_plate(ear_2d, t, "neck_pitch_ear_left", "truss"),
        dims.NECK_CLEVIS_X,
    )
    ear_r = plasma.place_in_yz(
        plasma.extrude_plate(ear_2d, t, "neck_pitch_ear_right", "truss"),
        -dims.NECK_CLEVIS_X,
    )
    return [rotor, ear_l, ear_r]


# ============================================================================
# HEAD / INDUSTRIAL SENSOR HELMET (Z = 1525..1724)
# ============================================================================

def _head_spine(label, x_pos):
    """3.0 mm inner cranium spine plate at X = ±26 (1.0 mm inside neck clevis ears ±30)."""
    t = dims.T_STRUCT
    ny = dims.NECK_Y          # -8.0
    z_p = dims.Z_NECK_PITCH   # 1552.0

    # Local X = world Y (-Y face front, +Y rear occiput), local Y = world Z
    # Faceted humanoid robotic helmet profile with clean chin, flat visor face, sweeping crown!
    pts = [
        (ny - 30.0, z_p - 26.0), (ny + 30.0, z_p - 26.0),  # rounded neck pivot base
        ( 68.0, 1556.0),                                    # rear skull base
        ( 84.0, 1618.0),                                    # occiput bulge
        ( 70.0, 1686.0),                                    # upper rear crown
        ( 26.0, 1714.0),                                    # crown peak
        (-56.0, 1712.0),                                    # forehead crest
        (-86.0, 1676.0),                                    # brow visor overhang
        (-88.0, 1592.0),                                    # face/visor front plane
        (-74.0, 1546.0),                                    # sculpted jaw/chin
    ]
    face = plasma.polygon_face(pts, fillet_r=8.0)

    cutouts = [
        # Neck pitch bearing & 6x M6 bolt circle centered at (ny, z_p)
        *plasma.actuator_mount_holes(
            dims.BORE_WRIST, 6, dims.BCD_WRIST, dims.HOLE_M6, ny, z_p, 0.0
        ),
        # Horizontal slots for inner jaw bulkhead (Z=1596) & upper brow bulkhead (Z=1672)
        # Inner core bulkheads tab at Y = -42 & +36; outer cheek decks tab at Y = -42 & +36 (Wait:
        # keep them offset in Y so inner core and outer cheek tabs never share a slot!)
        # Inner bulkheads: Y = -8; Outer cheek wings: Y = -52 and Y = +36!
        plasma.slot_face(dims.SLOT_3_L,  dims.SLOT_3_W,  -8.0, 1596.0, 0.0),
        plasma.slot_face(dims.SLOT_3S_L, dims.SLOT_3S_W, -54.0, 1596.0, 0.0),
        plasma.slot_face(dims.SLOT_3S_L, dims.SLOT_3S_W,  36.0, 1596.0, 0.0),

        plasma.slot_face(dims.SLOT_3_L,  dims.SLOT_3_W,  -8.0, 1672.0, 0.0),
        plasma.slot_face(dims.SLOT_3S_L, dims.SLOT_3S_W, -54.0, 1672.0, 0.0),
        plasma.slot_face(dims.SLOT_3S_L, dims.SLOT_3S_W,  36.0, 1672.0, 0.0),

        # Central electronics/camera bay lightening window
        plasma.rect_face(110.0, 44.0, -6.0, 1634.0, fillet_r=8.0),
    ]
    face = plasma.cut_features(face, cutouts)
    plate = plasma.extrude_plate(face, t, label, "truss", centered_z=True)
    return plasma.place_in_yz(plate, x_pos)


def _head_core_deck(label, z_pos):
    """3.0 mm inner cranial deck spanning X in [-24.5, +24.5] between twin head spines."""
    t = dims.T_STRUCT
    # Y spans [-88, +72] -> front tab protrudes -3.0 mm into visor bezel at Y = -88..-91!
    face = plasma.rect_face(49.0, 160.0, 0.0, -8.0, fillet_r=3.0)
    tabs = [
        (-(24.5 + (t - 1.5) / 2.0), -8.0, t + 1.5, dims.TAB_3_L, 0.0),
        ( (24.5 + (t - 1.5) / 2.0), -8.0, t + 1.5, dims.TAB_3_L, 0.0),
        # Front tab into visor bezel plate (at Y = -88..-91)
        (0.0, -88.0 - (t - 1.5) / 2.0, dims.TAB_3S_L, t + 1.5, 0.0),
    ]
    face = plasma.add_tabs(face, tabs)
    face = plasma.cut_features(face, [
        plasma.circle_face(22.0, 0.0, -48.0),
        plasma.circle_face(22.0, 0.0,  32.0),
    ])
    return plasma.place_in_xy(plasma.extrude_plate(face, t, label, "truss"), z_pos)


def _head_cheek_wing(label, z_pos, side):
    """3.0 mm left/right cranial wing bridging from head spine (X=±27.5) to cheek armor (X=±70)."""
    t = dims.T_STRUCT
    x_in = dims.HEAD_SPINE_X + t / 2.0  # 27.5
    x_out = 70.0
    raw_pts = [
        (x_in, -84.0), (x_out - 12.0, -80.0), (x_out, -58.0),
        (x_out, 46.0), (x_out - 14.0, 68.0), (x_in, 72.0),
    ]
    pts = [(side * x, y) for x, y in raw_pts]
    face = plasma.polygon_face(pts, fillet_r=5.0)
    tabs = [
        # Inner tabs locking into head spine at Y = -54 and +36
        (side * (x_in - (t - 1.5) / 2.0), -54.0, t + 1.5, dims.TAB_3S_L, 0.0),
        (side * (x_in - (t - 1.5) / 2.0),  36.0, t + 1.5, dims.TAB_3S_L, 0.0),
        # Outer tabs locking into cheek armor plate at X = ±70..±73, Y = -6
        (side * (x_out + (t - 1.5) / 2.0), -6.0, t + 1.5, dims.TAB_3_L, 0.0),
    ]
    face = plasma.add_tabs(face, tabs)
    face = plasma.cut_features(face, [plasma.circle_face(18.0, side * 49.0, -6.0)])
    return plasma.place_in_xy(plasma.extrude_plate(face, t, label, "truss"), z_pos)


def _head_cheek_armor(label, side):
    """3.0 mm orange powder-coated sculpted helmet cheek & ear-pod plate at X = ±71.5."""
    t = dims.T_STRUCT
    # Local X = world Y, local Y = world Z
    pts = [
        (-74.0, 1574.0), ( 48.0, 1574.0),
        ( 68.0, 1612.0), ( 56.0, 1686.0),
        (-58.0, 1694.0), (-80.0, 1664.0),
        (-80.0, 1600.0),
    ]
    face = plasma.polygon_face(pts, fillet_r=8.0)
    cutouts = [
        # Slots receiving cheek wing tabs at Y = -6, Z = 1596 and Z = 1672
        plasma.slot_face(dims.SLOT_3_L, dims.SLOT_3_W, -6.0, 1596.0, 0.0),
        plasma.slot_face(dims.SLOT_3_L, dims.SLOT_3_W, -6.0, 1672.0, 0.0),
        # Signature circular acoustic/LiDAR ear-pod aperture + 4x M6 ring
        *plasma.actuator_mount_holes(22.0, 4, 42.0, dims.HOLE_M6, 12.0, 1634.0, 45.0),
        # Front jaw vent slot
        plasma.slot_face(14.0, 4.5, -52.0, 1634.0, 90.0),
    ]
    face = plasma.cut_features(face, cutouts)
    plate = plasma.extrude_plate(face, t, label, "orange", centered_z=True)
    return plasma.place_in_yz(plate, side * (70.0 + t / 2.0))


def _head_visor_bezel():
    """3.0 mm charcoal powder-coated front stereo-vision visor bezel at Y = -89.5."""
    t = dims.T_STRUCT
    pts = [
        (-56.0, 1576.0), (56.0, 1576.0),
        ( 68.0, 1614.0), (66.0, 1668.0),
        ( 50.0, 1690.0), (-50.0, 1690.0),
        (-66.0, 1668.0), (-68.0, 1614.0),
    ]
    face = plasma.polygon_face(pts, fillet_r=8.0)
    cutouts = [
        # Slots receiving front tabs of jaw & brow core decks at X=0, Z=1596 and 1672
        plasma.slot_face(dims.SLOT_3S_L, dims.SLOT_3S_W, 0.0, 1596.0, 0.0),
        plasma.slot_face(dims.SLOT_3S_L, dims.SLOT_3S_W, 0.0, 1672.0, 0.0),
        # Twin stereo vision optical camera eye ports (Ø26 mm)
        plasma.circle_face(26.0, -34.0, 1636.0),
        plasma.circle_face(26.0,  34.0, 1636.0),
        # Central depth-sensor / LiDAR slot (14 x 8 mm -> aspect 1.75 < 5.0)
        plasma.rect_face(16.0, 12.0, 0.0, 1636.0, fillet_r=3.0),
    ]
    face = plasma.cut_features(face, cutouts)
    plate = plasma.extrude_plate(face, t, "head_visor_bezel", "charcoal", centered_z=True)
    return plasma.place_in_xz(plate, -88.0 - t / 2.0)


def _head_crown_crest():
    """3.0 mm orange powder-coated sagittal crown crest fin sitting flush on brow deck."""
    t = dims.T_STRUCT
    # Sits on X=0 centerline from Z = 1673.5 (top of brow deck Z=1672+1.5) up to Z = 1724!
    # Local X = world Y, local Y = world Z
    z_base = 1672.0 + t / 2.0  # 1673.5
    pts = [
        (-74.0, z_base), (64.0, z_base),
        ( 52.0, 1712.0), (14.0, 1724.0),
        (-48.0, 1722.0), (-74.0, 1702.0),
    ]
    face = plasma.polygon_face(pts, fillet_r=6.0)
    cutouts = [
        plasma.slot_face(14.0, 5.0, -34.0, 1698.0, 0.0),
        plasma.slot_face(14.0, 5.0,   0.0, 1698.0, 0.0),
        plasma.slot_face(14.0, 5.0,  32.0, 1698.0, 0.0),
    ]
    face = plasma.cut_features(face, cutouts)
    plate = plasma.extrude_plate(face, t, "head_crown_crest", "orange", centered_z=True)
    return plasma.place_in_yz(plate, 0.0)


def build_head_parts():
    """Return list of placed flat plasma-cut steel parts forming the head/helmet."""
    return [
        _head_spine("head_spine_left",   dims.HEAD_SPINE_X),
        _head_spine("head_spine_right", -dims.HEAD_SPINE_X),
        _head_core_deck("head_deck_jaw",  1596.0),
        _head_core_deck("head_deck_brow", 1672.0),
        _head_cheek_wing("head_wing_jaw_left",   1596.0,  1.0),
        _head_cheek_wing("head_wing_jaw_right",  1596.0, -1.0),
        _head_cheek_wing("head_wing_brow_left",  1672.0,  1.0),
        _head_cheek_wing("head_wing_brow_right", 1672.0, -1.0),
        _head_cheek_armor("head_cheek_left",   1.0),
        _head_cheek_armor("head_cheek_right", -1.0),
        _head_visor_bezel(),
        _head_crown_crest(),
    ]


@model
def neck_assembly():
    return bd.Compound(children=build_neck_parts(), label="neck_assembly")


@model
def head_assembly():
    return bd.Compound(children=build_head_parts(), label="head_assembly")


@model
def head_and_neck_preview():
    return bd.Compound(
        children=[neck_assembly().shape, head_assembly().shape],
        label="head_and_neck_preview",
    )


if __name__ == "__main__":
    head_and_neck_preview()
