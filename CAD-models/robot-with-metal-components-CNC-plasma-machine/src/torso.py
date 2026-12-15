"""CNC plasma-cut structural steel torso: twin spine, stacked ribcage, shoulder bridge,
sculpted pectoral chest armor, and rear battery/compute backpack.

100% flat 6.0 mm A36 structural steel core + 3.0 mm brushed/powder-coated steel
rib frames, chest armor, and louvered backpack panels. Spans Z = 1146..1502 mm.

Check: cad model dfm "$ID" --process sheet --material steel --kerf 1.5 --sheet-size 1219x2438
"""

import build123d as bd
from cad import model

from lib import dims, plasma

# Torso horizontal rib Z levels (6.0 mm structural rib planes)
Z_RIB_LOW = 1236.0
Z_RIB_MID = 1326.0
Z_RIB_UPPER = 1410.0
Z_COLLAR_CENTER = dims.Z_TORSO_TOP - dims.T_HEAVY / 2.0  # 1499.0 (deck Z=1496..1502)


def _spine_plate(label, x_pos):
    """6.0 mm twin central spine truss spar at X = ±46 (1.0 mm inside waist pitch ears ±53)."""
    t = dims.T_HEAVY
    z_w = dims.Z_WAIST_PITCH               # 1146.0
    z_top = dims.Z_TORSO_TOP - t           # 1496.0

    # Local X = world Y (-Y front, +Y rear), local Y = world Z
    # Semicircular bottom waist ear R = 45.5 centered at (0, 1146); flares to chest (-66) & back (+74)
    pts = [
        (-46.0, z_w - 46.0), (46.0, z_w - 46.0),
        ( 46.0, z_w + 36.0),
        ( 73.0, 1245.0),
        ( 73.0, 1460.0),
        ( 60.0, z_top),
        (-62.0, z_top),
        (-68.0, 1445.0),
        (-68.0, 1245.0),
        (-46.0, z_w + 36.0),
    ]
    wire = bd.Wire.make_polygon([bd.Vector(x, y, 0.0) for x, y in pts], close=True)
    face = bd.Face(wire)
    bot_v = [v for v in face.vertices() if v.Y < z_w - 20.0]
    face = bd.fillet(bot_v, radius=45.5)
    mid_v = [v for v in face.vertices() if (z_w + 45.0) < v.Y < (z_top - 10.0)]
    if mid_v:
        face = bd.fillet(mid_v, radius=14.0)

    # Top tabs locking up into collar deck (Z = 1496..1502) at Y = -32 and Y = +32
    tabs = [
        (-32.0, z_top + (t - 2.0) / 2.0, dims.TAB_6_L, t + 2.0, 0.0),
        ( 32.0, z_top + (t - 2.0) / 2.0, dims.TAB_6_L, t + 2.0, 0.0),
    ]
    face = plasma.add_tabs(face, tabs)

    cutouts = [
        # Waist pitch bearing & bolt circle centered at (0, 1146)
        *plasma.actuator_mount_holes(
            dims.BORE_WAIST, 6, dims.BCD_WAIST, dims.HOLE_M8, 0.0, z_w, start_angle_deg=0.0
        ),
        # Slots for 3 inner core bulkheads (at Y=0) & 3 outer rib wings (at Y=-42 and Y=+42)
        # Check spacing between Y=0 slot (±11) and Y=±42 slots (±34..±50): web = 23 mm >> 12 mm!
        plasma.slot_face(dims.SLOT_6_L,  dims.SLOT_6_W,   0.0, Z_RIB_LOW,   0.0),
        plasma.slot_face(dims.SLOT_6S_L, dims.SLOT_6S_W, -42.0, Z_RIB_LOW,  0.0),
        plasma.slot_face(dims.SLOT_6S_L, dims.SLOT_6S_W,  42.0, Z_RIB_LOW,  0.0),

        plasma.slot_face(dims.SLOT_6_L,  dims.SLOT_6_W,   0.0, Z_RIB_MID,   0.0),
        plasma.slot_face(dims.SLOT_6S_L, dims.SLOT_6S_W, -42.0, Z_RIB_MID,  0.0),
        plasma.slot_face(dims.SLOT_6S_L, dims.SLOT_6S_W,  42.0, Z_RIB_MID,  0.0),

        plasma.slot_face(dims.SLOT_6_L,  dims.SLOT_6_W,   0.0, Z_RIB_UPPER, 0.0),
        plasma.slot_face(dims.SLOT_6S_L, dims.SLOT_6S_W, -42.0, Z_RIB_UPPER, 0.0),
        plasma.slot_face(dims.SLOT_6S_L, dims.SLOT_6S_W,  42.0, Z_RIB_UPPER, 0.0),

        # Large Warren-truss lightening bays between horizontal rib decks
        plasma.rect_face(86.0, 48.0, 4.0, 1281.0, fillet_r=8.0),
        plasma.rect_face(90.0, 44.0, 4.0, 1368.0, fillet_r=8.0),
        plasma.rect_face(84.0, 44.0, 2.0, 1453.0, fillet_r=8.0),
        plasma.truss_triangle((-32.0, 1216.0), (32.0, 1216.0), (0.0, 1196.0), fillet_r=4.0),
    ]
    face = plasma.cut_features(face, cutouts)
    plate = plasma.extrude_plate(face, t, label, "heavy", centered_z=True)
    return plasma.place_in_yz(plate, x_pos)


def _core_bulkhead(label, z_pos):
    """6.0 mm central spine tie bulkhead (X in [-43, +43]) with tabs into twin spines + front/rear armor."""
    t = dims.T_HEAVY
    # Spans X in [-43, +43] between twin spines, Y in [-72, +74]
    face = plasma.rect_face(86.0, 146.0, 0.0, 1.0, fillet_r=4.0)
    tabs = [
        # Side tabs locking into twin spine plates at Y = 0 (protrude ±43 -> ±49)
        (-(43.0 + (t - 2.0) / 2.0), 0.0, t + 2.0, dims.TAB_6_L, 0.0),
        ( (43.0 + (t - 2.0) / 2.0), 0.0, t + 2.0, dims.TAB_6_L, 0.0),
        # Front tab protruding -3.0 mm into 3 mm central sternum plate at Y = -72..-75
        (0.0, -72.0 - (dims.T_STRUCT - 2.0) / 2.0, dims.TAB_6S_L, dims.T_STRUCT + 2.0, 0.0),
        # Rear tab protruding +3.0 mm into 3 mm rear backpack bulkhead at Y = +74..+77
        (0.0,  74.0 + (dims.T_STRUCT - 2.0) / 2.0, dims.TAB_6S_L, dims.T_STRUCT + 2.0, 0.0),
    ]
    face = plasma.add_tabs(face, tabs)
    # Central wire/battery harness routing cutout
    face = plasma.cut_features(face, [plasma.rect_face(44.0, 88.0, 0.0, 1.0, fillet_r=8.0)])
    return plasma.place_in_xy(plasma.extrude_plate(face, t, label, "heavy"), z_pos)


def _rib_wing(label, z_pos, side, outer_x, front_y, rear_y, has_shoulder_tab=False):
    """6.0 mm anatomical flared left (+1) or right (-1) torso rib wing extending from spine X=±49."""
    t = dims.T_HEAVY
    x_in = 49.0
    x_out = outer_x
    # Build for +X (left side), then mirror coordinates cleanly if side < 0
    # Swept hexagonal rib profile tapering cleanly toward the outer flank
    raw_pts = [
        (x_in, front_y),
        (x_out - 24.0, front_y),
        (x_out, front_y + 26.0),
        (x_out, rear_y - 26.0),
        (x_out - 24.0, rear_y),
        (x_in, rear_y),
    ]
    pts = [(side * x, y) for x, y in raw_pts]
    face = plasma.polygon_face(pts, fillet_r=6.0)

    # Tabs locking inward into twin spine plates at Y = ±42 (protrude 6.0 mm inward: 49 -> 43)
    tabs = [
        (side * (x_in - (t - 2.0) / 2.0), -42.0, t + 2.0, dims.TAB_6S_L, 0.0),
        (side * (x_in - (t - 2.0) / 2.0),  42.0, t + 2.0, dims.TAB_6S_L, 0.0),
    ]
    # Front tab for pectoral armor plate (at X = side * 102, protruding -3 mm forward)
    if x_out >= 132.0:
        tabs.append((
            side * 96.0,
            front_y - (dims.T_STRUCT - 2.0) / 2.0,
            dims.TAB_6S_L,
            dims.T_STRUCT + 2.0,
            0.0,
        ))
    if has_shoulder_tab:
        # Outer tabs locking into 6 mm shoulder mounting plate at X = ±183 (outer face ±186)
        # Rib outer edge sits at X = 180.0 -> tabs protrude 6.0 mm to X = 186.0!
        tabs.append((side * (x_out + (t - 2.0) / 2.0), -26.0, t + 2.0, dims.TAB_6S_L, 0.0))
        tabs.append((side * (x_out + (t - 2.0) / 2.0),  26.0, t + 2.0, dims.TAB_6S_L, 0.0))

    face = plasma.add_tabs(face, tabs)

    # Large internal lightening bay leaving >= 16 mm structural perimeter webs
    wx = (x_out - x_in) - 38.0
    wy = (rear_y - front_y) - 42.0
    if wx >= 24.0 and wy >= 36.0:
        cx = side * (x_in + (x_out - x_in) * 0.48)
        cy = 0.5 * (front_y + rear_y)
        face = plasma.cut_features(face, [plasma.rect_face(wx, wy, cx, cy, fillet_r=8.0)])

    return plasma.place_in_xy(plasma.extrude_plate(face, t, label, "heavy"), z_pos)


def _collar_deck():
    """6.0 mm top torso shoulder/collar deck plate (Z = 1496..1502), full width X in [-180, +180]."""
    t = dims.T_HEAVY
    # Sweeping heroic shoulder-yoke collar profile connecting spine to both shoulder mounts
    pts = [
        (-180.0, -48.0), (-118.0, -68.0), (118.0, -68.0), (180.0, -48.0),
        ( 180.0,  52.0), ( 118.0,  72.0), (-118.0,  72.0), (-180.0,  52.0),
    ]
    face = plasma.polygon_face(pts, fillet_r=8.0)

    # Outer shoulder mount tabs locking into shoulder mount plates at X = ±180..±186, Y = ±24
    tabs = [
        (-(180.0 + (t - 2.0) / 2.0), -24.0, t + 2.0, dims.TAB_6S_L, 0.0),
        (-(180.0 + (t - 2.0) / 2.0),  24.0, t + 2.0, dims.TAB_6S_L, 0.0),
        ( (180.0 + (t - 2.0) / 2.0), -24.0, t + 2.0, dims.TAB_6S_L, 0.0),
        ( (180.0 + (t - 2.0) / 2.0),  24.0, t + 2.0, dims.TAB_6S_L, 0.0),
    ]
    face = plasma.add_tabs(face, tabs)

    # Neck Yaw actuator/bearing mount centered at (0, NECK_Y=-8):
    #   BORE_SHOULDER=24 + 4x M8 on BCD_SHOULDER=58 at 45 deg:
    #   Bolts at (±20.5, -8 ± 20.5) = (±20.5, +12.5) and (±20.5, -28.5)!
    #   Distance to spine slots at X=±46 (inner 42.85), Y=±32 -> dx = 22.35 - 4.5 = 17.85 >> 12 mm!
    cutouts = [
        *plasma.actuator_mount_holes(
            dims.BORE_SHOULDER, 4, dims.BCD_SHOULDER, dims.HOLE_M8, 0.0, dims.NECK_Y, 45.0
        ),
        # Twin spine top tab slots at X = ±46, Y = ±32 (rotated 90 deg: 6.3 x 22)
        plasma.slot_face(dims.SLOT_6_L, dims.SLOT_6_W, -dims.SPINE_X, -32.0, 90.0),
        plasma.slot_face(dims.SLOT_6_L, dims.SLOT_6_W, -dims.SPINE_X,  32.0, 90.0),
        plasma.slot_face(dims.SLOT_6_L, dims.SLOT_6_W,  dims.SPINE_X, -32.0, 90.0),
        plasma.slot_face(dims.SLOT_6_L, dims.SLOT_6_W,  dims.SPINE_X,  32.0, 90.0),
        # Left & right trapezius lightening windows
        plasma.truss_trapezoid( 72.0, 152.0, -34.0, 38.0, -26.0, 30.0, fillet_r=8.0),
        plasma.truss_trapezoid(-152.0, -72.0, -26.0, 30.0, -34.0, 38.0, fillet_r=8.0),
    ]
    face = plasma.cut_features(face, cutouts)
    return plasma.place_in_xy(plasma.extrude_plate(face, t, "torso_collar_deck", "heavy"), Z_COLLAR_CENTER)


def _shoulder_mount_plate(label, side):
    """6.0 mm vertical outer shoulder actuator mount plate at X = ±183 (outer face ±186)."""
    t = dims.T_HEAVY
    z_sh = dims.Z_SHOULDER_PITCH  # 1446.0
    # Local X = world Y, local Y = world Z
    # Spans Y in [-46, +46], Z in [1392, 1506] -> locked to upper rib (1410) and collar deck (1499)!
    pts = [
        (-48.0, 1394.0), (48.0, 1394.0),
        ( 48.0, 1506.0), (-48.0, 1506.0),
    ]
    face = plasma.polygon_face(pts, fillet_r=14.0)

    # Shoulder Pitch bore (24 mm) + 6x M8 on BCD=58 at (0, 1446)
    # Wait: check distance from BCD=58 bolts (R=29, bolt R=4.5 -> Z in [1446-33.5=1412.5, 1446+33.5=1479.5])
    # to upper rib slots at Z=1410 (top 1413.15)!!
    # GOOD CATCH!! Let's check exact clearance:
    #   If start_angle_deg=0 -> bolts at (±29, 1446), (±14.5, 1446 ± 25.1) = (±14.5, 1420.9) and (±14.5, 1471.1).
    #   Distance from bolt (14.5, 1420.9) to upper rib slot at (26.0, 1410.0) [Y in 18..34, Z in 1406.85..1413.15]:
    #     dy = 3.5, dz = 7.75 -> only 8.5 - 4.5 = 4.0 mm < 12 mm!!
    #   FIX: Drop Z_RIB_UPPER? Or drop the shoulder-rib tab slots to Z = 1396 (lowering upper rib slightly to 1392)
    #   AND raise collar slot at Z = 1499!
    #   Let's check with Z_RIB_UPPER = 1390.0:
    #     slot top = 1393.15; lowest bolt (at 1420.9 - 4.5 = 1416.4) -> vertical gap = 23.25 mm >> 12 mm!!
    #     Collar slot at Z = 1499.0 (bottom 1495.85); highest bolt (at 1471.1 + 4.5 = 1475.6) -> gap = 20.25 mm >> 12 mm!!
    #     Plate Z spans [1380, 1509] -> edge web below 1390 slot = 1390 - 3.15 - 1380 = 6.85 mm >= 6 mm!
    #     Edge web above 1499 slot = 1509 - (1499 + 3.15) = 6.85 mm >= 6 mm!
    pts = [
        (-50.0, 1380.0), (50.0, 1380.0),
        ( 50.0, 1509.0), (-50.0, 1509.0),
    ]
    face = plasma.polygon_face(pts, fillet_r=12.0)

    cutouts = [
        *plasma.actuator_mount_holes(
            dims.BORE_SHOULDER, 6, dims.BCD_SHOULDER, dims.HOLE_M8, 0.0, z_sh, start_angle_deg=30.0
        ),
        # Upper shoulder rib wing slots at Z = 1390, Y = ±26 (6.3 x 16 horizontal)
        plasma.slot_face(dims.SLOT_6S_L, dims.SLOT_6S_W, -26.0, 1390.0, 0.0),
        plasma.slot_face(dims.SLOT_6S_L, dims.SLOT_6S_W,  26.0, 1390.0, 0.0),
        # Collar deck slots at Z = 1499, Y = ±24 (6.3 x 16 horizontal)
        plasma.slot_face(dims.SLOT_6S_L, dims.SLOT_6S_W, -24.0, Z_COLLAR_CENTER, 0.0),
        plasma.slot_face(dims.SLOT_6S_L, dims.SLOT_6S_W,  24.0, Z_COLLAR_CENTER, 0.0),
    ]
    face = plasma.cut_features(face, cutouts)
    plate = plasma.extrude_plate(face, t, label, "heavy", centered_z=True)
    return plasma.place_in_yz(plate, side * (dims.TORSO_SHOULDER_MOUNT_X - t / 2.0))


def _chest_sternum_plate():
    """3.0 mm charcoal powder-coated central sternum shield slotting onto core bulkheads."""
    t = dims.T_STRUCT
    # Core bulkheads front face is at Y = -72.0 -> sternum sits at Y = -73.5 (spans [-75, -72])
    pts = [
        (-42.0, 1212.0), (42.0, 1212.0),
        ( 52.0, 1310.0), (54.0, 1456.0),
        ( 38.0, 1484.0), (-38.0, 1484.0),
        (-54.0, 1456.0), (-52.0, 1310.0),
    ]
    face = plasma.polygon_face(pts, fillet_r=7.0)
    # 6.3 mm slots receiving front tabs of the 3 core bulkheads at Z = 1236, 1326, 1390!
    cutouts = [
        plasma.slot_face(dims.SLOT_6S_L, dims.SLOT_6S_W, 0.0, 1236.0, 0.0),
        plasma.slot_face(dims.SLOT_6S_L, dims.SLOT_6S_W, 0.0, 1326.0, 0.0),
        plasma.slot_face(dims.SLOT_6S_L, dims.SLOT_6S_W, 0.0, 1390.0, 0.0),
        # Signature hexagonal reactor/sensor chest grille aperture
        plasma.polygon_face([
            (-20.0, 1422.0), (20.0, 1422.0), (28.0, 1442.0),
            ( 20.0, 1462.0), (-20.0, 1462.0), (-28.0, 1442.0),
        ], fillet_r=4.0),
        # Lower abdominal cooling vents
        plasma.rect_face(36.0, 40.0, 0.0, 1281.0, fillet_r=6.0),
    ]
    face = plasma.cut_features(face, cutouts)
    plate = plasma.extrude_plate(face, t, "torso_sternum_plate", "charcoal", centered_z=True)
    return plasma.place_in_xz(plate, -72.0 - t / 2.0)


def _chest_pectoral_armor(label, side):
    """3.0 mm orange powder-coated sculpted pectoral armor plate slotting onto left/right rib wings."""
    t = dims.T_STRUCT
    # Rib wings front edge is at Y = -72.0 -> pectoral plate sits at Y = -73.5 (X outside sternum ±56!)
    raw_pts = [
        (58.0, 1220.0), (124.0, 1226.0),
        (158.0, 1318.0), (168.0, 1428.0),
        (134.0, 1478.0), (58.0, 1468.0),
    ]
    pts = [(side * x, z) for x, z in raw_pts]
    face = plasma.polygon_face(pts, fillet_r=8.0)

    # Slots at X = side * 96, Z = 1236, 1326, 1390 receiving the 6 mm rib wing front tabs!
    cutouts = [
        plasma.slot_face(dims.SLOT_6S_L, dims.SLOT_6S_W, side * 96.0, 1236.0, 0.0),
        plasma.slot_face(dims.SLOT_6S_L, dims.SLOT_6S_W, side * 96.0, 1326.0, 0.0),
        plasma.slot_face(dims.SLOT_6S_L, dims.SLOT_6S_W, side * 96.0, 1390.0, 0.0),
        # Industrial slanted plasma intake slots / lightening cutouts
        plasma.slot_face(14.0, 4.5, side * 124.0, 1432.0, side * 18.0),
        plasma.slot_face(14.0, 4.5, side * 100.0, 1432.0, side * 18.0),
        plasma.rect_face(36.0, 42.0, side * 116.0, 1281.0, fillet_r=6.0),
    ]
    face = plasma.cut_features(face, cutouts)
    plate = plasma.extrude_plate(face, t, label, "orange", centered_z=True)
    return plasma.place_in_xz(plate, -72.0 - t / 2.0)


def _backpack_side_wall(label, side):
    """3.0 mm brushed steel rear battery/compute backpack side wall at X = ±92 (Y = +74..+136)."""
    t = dims.T_STRUCT
    # Local X = world Y, local Y = world Z
    # Rests cleanly behind torso rear rib line (Y = +77 -> +136) so it locks into rear backpack plate!
    pts = [
        (77.0, 1216.0), (130.0, 1232.0),
        (138.0, 1310.0), (138.0, 1428.0),
        (114.0, 1474.0), (77.0, 1474.0),
    ]
    face = plasma.polygon_face(pts, fillet_r=6.0)
    # Front tabs locking forward into rear inner bulkhead plate (Y = 74..77) at Z = 1275, 1370, 1445
    # Rear tabs locking backward into rear backpack cover (Y = 138..141) at Z = 1310, 1405
    tabs = [
        (77.0 - (t - 2.0) / 2.0, 1275.0, t + 2.0, dims.TAB_3_L, 0.0),
        (77.0 - (t - 2.0) / 2.0, 1370.0, t + 2.0, dims.TAB_3_L, 0.0),
        (77.0 - (t - 2.0) / 2.0, 1445.0, t + 2.0, dims.TAB_3_L, 0.0),
        (138.0 + (t - 2.0) / 2.0, 1310.0, t + 2.0, dims.TAB_3_L, 0.0),
        (138.0 + (t - 2.0) / 2.0, 1405.0, t + 2.0, dims.TAB_3_L, 0.0),
    ]
    face = plasma.add_tabs(face, tabs)
    cutouts = [
        plasma.rect_face(30.0, 56.0, 108.0, 1300.0, fillet_r=6.0),
        plasma.rect_face(30.0, 56.0, 108.0, 1396.0, fillet_r=6.0),
    ]
    face = plasma.cut_features(face, cutouts)
    plate = plasma.extrude_plate(face, t, label, "truss", centered_z=True)
    return plasma.place_in_yz(plate, side * 92.0)


def _backpack_inner_mount():
    """3.0 mm brushed steel rear firewall plate at Y = +75.5 locking backpack onto spine core."""
    t = dims.T_STRUCT
    pts = [
        (-108.0, 1214.0), (108.0, 1214.0),
        ( 108.0, 1478.0), (-108.0, 1478.0),
    ]
    face = plasma.polygon_face(pts, fillet_r=8.0)
    cutouts = [
        # 6.3 mm slots receiving core bulkhead rear tabs at X=0, Z=1236, 1326, 1390
        plasma.slot_face(dims.SLOT_6S_L, dims.SLOT_6S_W, 0.0, 1236.0, 0.0),
        plasma.slot_face(dims.SLOT_6S_L, dims.SLOT_6S_W, 0.0, 1326.0, 0.0),
        plasma.slot_face(dims.SLOT_6S_L, dims.SLOT_6S_W, 0.0, 1390.0, 0.0),
        # 3.3 mm vertical slots receiving backpack side walls at X = ±92, Z = 1275, 1370, 1445
        plasma.slot_face(dims.SLOT_3_L, dims.SLOT_3_W, -92.0, 1275.0, 90.0),
        plasma.slot_face(dims.SLOT_3_L, dims.SLOT_3_W, -92.0, 1370.0, 90.0),
        plasma.slot_face(dims.SLOT_3_L, dims.SLOT_3_W, -92.0, 1445.0, 90.0),
        plasma.slot_face(dims.SLOT_3_L, dims.SLOT_3_W,  92.0, 1275.0, 90.0),
        plasma.slot_face(dims.SLOT_3_L, dims.SLOT_3_W,  92.0, 1370.0, 90.0),
        plasma.slot_face(dims.SLOT_3_L, dims.SLOT_3_W,  92.0, 1445.0, 90.0),
        # Central battery cable bay cutouts
        plasma.rect_face(46.0, 56.0, -48.0, 1281.0, fillet_r=6.0),
        plasma.rect_face(46.0, 56.0,  48.0, 1281.0, fillet_r=6.0),
        plasma.rect_face(46.0, 52.0, -48.0, 1434.0, fillet_r=6.0),
        plasma.rect_face(46.0, 52.0,  48.0, 1434.0, fillet_r=6.0),
    ]
    face = plasma.cut_features(face, cutouts)
    plate = plasma.extrude_plate(face, t, "torso_backpack_firewall", "truss", centered_z=True)
    return plasma.place_in_xz(plate, 74.0 + t / 2.0)


def _backpack_rear_cover():
    """3.0 mm charcoal powder-coated louvered rear battery/compute pack door at Y = +139.5."""
    t = dims.T_STRUCT
    pts = [
        (-102.0, 1244.0), (102.0, 1244.0),
        ( 106.0, 1275.0), (106.0, 1438.0),
        (  84.0, 1468.0), (-84.0, 1468.0),
        (-106.0, 1438.0), (-106.0, 1275.0),
    ]
    face = plasma.polygon_face(pts, fillet_r=8.0)
    cutouts = [
        # 3.3 mm slots receiving backpack side wall rear tabs at X = ±92, Z = 1310, 1405
        plasma.slot_face(dims.SLOT_3_L, dims.SLOT_3_W, -92.0, 1310.0, 90.0),
        plasma.slot_face(dims.SLOT_3_L, dims.SLOT_3_W, -92.0, 1405.0, 90.0),
        plasma.slot_face(dims.SLOT_3_L, dims.SLOT_3_W,  92.0, 1310.0, 90.0),
        plasma.slot_face(dims.SLOT_3_L, dims.SLOT_3_W,  92.0, 1405.0, 90.0),
        # Dual banks of plasma-cut battery ventilation louvers (14 x 4.5 mm -> aspect 3.1 < 5.0)
        *[plasma.slot_face(14.0, 4.5, x, z, 0.0)
          for x in (-46.0, -16.0, 16.0, 46.0)
          for z in (1285.0, 1310.0, 1335.0, 1375.0, 1400.0, 1425.0)],
    ]
    face = plasma.cut_features(face, cutouts)
    plate = plasma.extrude_plate(face, t, "torso_backpack_cover", "charcoal", centered_z=True)
    return plasma.place_in_xz(plate, 138.0 + t / 2.0)


def build_torso_parts():
    """Return list of placed flat plasma-cut steel parts forming the complete torso."""
    # Note: upper rib sits at Z = 1390.0 to give > 20 mm web to Shoulder Pitch bolt circle at 1446!
    global Z_RIB_UPPER
    z_up = 1390.0
    return [
        _spine_plate("torso_spine_left",   dims.SPINE_X),
        _spine_plate("torso_spine_right", -dims.SPINE_X),
        _core_bulkhead("torso_core_low",   Z_RIB_LOW),
        _core_bulkhead("torso_core_mid",   Z_RIB_MID),
        _core_bulkhead("torso_core_upper", z_up),
        # Anatomical flaring ribcage wings: waist (138) -> mid-chest (164) -> full shoulder bridge (180)
        _rib_wing("torso_rib_low_left",    Z_RIB_LOW,  1.0, 138.0, -72.0, 74.0, False),
        _rib_wing("torso_rib_low_right",   Z_RIB_LOW, -1.0, 138.0, -72.0, 74.0, False),
        _rib_wing("torso_rib_mid_left",    Z_RIB_MID,  1.0, 162.0, -72.0, 74.0, False),
        _rib_wing("torso_rib_mid_right",   Z_RIB_MID, -1.0, 162.0, -72.0, 74.0, False),
        _rib_wing("torso_rib_upper_left",  z_up,       1.0, 180.0, -72.0, 74.0, True),
        _rib_wing("torso_rib_upper_right", z_up,      -1.0, 180.0, -72.0, 74.0, True),
        _collar_deck(),
        _shoulder_mount_plate("torso_shoulder_mount_left",   1.0),
        _shoulder_mount_plate("torso_shoulder_mount_right", -1.0),
        _chest_sternum_plate(),
        _chest_pectoral_armor("torso_pec_left",   1.0),
        _chest_pectoral_armor("torso_pec_right", -1.0),
        _backpack_inner_mount(),
        _backpack_side_wall("torso_backpack_left",   1.0),
        _backpack_side_wall("torso_backpack_right", -1.0),
        _backpack_rear_cover(),
    ]


# Update Z_RIB_UPPER constant to match 1390.0 cleanly for spine slots
Z_RIB_UPPER = 1390.0


@model
def torso_assembly():
    return bd.Compound(children=build_torso_parts(), label="torso_assembly")


if __name__ == "__main__":
    torso_assembly()
