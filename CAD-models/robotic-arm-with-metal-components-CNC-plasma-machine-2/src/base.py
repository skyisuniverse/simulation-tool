"""Link 0: Stationary CNC-Plasma-Cut Base Pedestal (100% flat steel weldment).

All structural plates are flat CNC-plasma-cut mild steel (8 mm primary + 5 mm J1
slotted motor shelf) joined via self-jigging tab-and-slot joints.

Check (8 mm plates): cad model dfm "$ID" --process sheet --material mild_steel --thickness 8 --kerf 1.5
Check (5 mm plates): cad model dfm "$ID" --process sheet --material mild_steel --thickness 5 --kerf 1.5
"""

import math
import build123d as bd
from cad import model

from cots import drive_nema34_plf090, j1_slew_ring, j1_spur_pinion
from lib.plasma_plate import (
    bolt_circle_points,
    circle_face,
    extrude_plate,
    polygon_filleted_face,
    rect_face,
    rounded_rect_face,
    slotted_gearbox_cutouts,
    stadium_slot_face,
)
from lib.spec import (
    BASE_CABLE_BORE,
    BASE_COL_W,
    BASE_FOOT_CHAMFER,
    BASE_FOOT_W,
    BASE_TOP_RING_OD,
    HOLE_M6,
    HOLE_M10,
    HOLE_M14,
    J1_PINION_X,
    J1_SLEW_IN_BCD,
    PLF090_BOLT_SQ,
    PLF090_PILOT_D,
    T_HEAVY,
    T_STD,
    TAB_UNDERCUT,
    Z_BASE_TOP,
)

# Pedestal box centerline half-span (wall thickness 8 mm centered at +-116 mm -> inner +-112, outer +-120)
WALL_C = BASE_COL_W / 2.0 + T_HEAVY / 2.0        # 116.0 mm
WALL_IN = BASE_COL_W / 2.0                       # 112.0 mm
WALL_OUT = BASE_COL_W / 2.0 + T_HEAVY            # 120.0 mm
COL_H = Z_BASE_TOP - 2.0 * T_HEAVY               # 204.0 mm (Z = 8 .. 212)
TAB_W = 28.0                                     # >= 3 * T_HEAVY
TAB_POS = (-52.0, 52.0)                          # X/Y centers of column wall tabs
WALL_SIDE_TABS_Z = (56.0, 148.0)                 # Z centers (local 0..204) for wall-to-wall interlock
GUSSET_R_IN = 175.0                              # Clears corner weld flanges of pedestal walls
GUSSET_R_OUT = 252.0                             # Radial toe of diagonal corner gusset
GUSSET_TAB_R = 213.5                             # Midpoint of gusset foot tab
GUSSET_H = 186.0                                 # Z = 8 .. 194 mm (below base top ring)

# Rear J1 motor mount bracket (X = -234..-120, shelf Z = 207..212)
J1_CHEEK_Y = 58.0                                # Centerline Y of twin 8 mm rear motor support cheeks
J1_SHELF_Z = Z_BASE_TOP - T_HEAVY - T_STD        # 207.0 mm (shelf top at Z = 212.0, flush under top ring!)
J1_CHEEK_BOT_Z = 128.0                           # Bottom of rear motor cheeks
J1_CHEEK_REAR_X = -230.0                         # Rear edge of cheeks (within base footprint X=-230)
J1_SHELF_X_MIN = -236.0
J1_SHELF_X_MAX = -124.0
J1_SHELF_HALF_Y = 72.0


@model
def base_anchor_plate():
    """8 mm octagonal floor/table anchor plate (Z = 0..8)."""
    hw = BASE_FOOT_W / 2.0
    c = BASE_FOOT_CHAMFER
    pts = [
        (-hw + c, -hw),
        (hw - c, -hw),
        (hw, -hw + c),
        (hw, hw - c),
        (hw - c, hw),
        (-hw + c, hw),
        (-hw, hw - c),
        (-hw, -hw + c),
    ]
    outer = polygon_filleted_face(pts, 12.0)
    holes = [circle_face(0.0, 0.0, BASE_CABLE_BORE)]

    # 8 perimeter anchor bolt holes (M14 = 15 mm clearance)
    anchor_pts = [
        (-190, -110), (190, -110), (190, 110), (-190, 110),
        (-110, -190), (110, -190), (110, 190), (-110, 190),
    ]
    for ax, ay in anchor_pts:
        holes.append(circle_face(ax, ay, HOLE_M14))

    # 8 stadium slots for the 4 pedestal column walls
    for p in TAB_POS:
        holes.append(stadium_slot_face(WALL_C, p, TAB_W, T_HEAVY, angle_deg=90.0))
        holes.append(stadium_slot_face(-WALL_C, p, TAB_W, T_HEAVY, angle_deg=90.0))
        holes.append(stadium_slot_face(p, WALL_C, TAB_W, T_HEAVY, angle_deg=0.0))
        holes.append(stadium_slot_face(p, -WALL_C, TAB_W, T_HEAVY, angle_deg=0.0))

    # 4 diagonal slots for the 4 corner gussets
    for ang in (45.0, 135.0, 225.0, 315.0):
        rad = math.radians(ang)
        gx = GUSSET_TAB_R * math.cos(rad)
        gy = GUSSET_TAB_R * math.sin(rad)
        holes.append(stadium_slot_face(gx, gy, 30.0, T_HEAVY, angle_deg=ang))

    return extrude_plate(outer, T_HEAVY, holes=holes, label="base_anchor_plate")


@model
def base_top_ring():
    """8 mm top slewing-bearing mounting ring (Z = 212..220), clipped at X=-136 for J1 pinion."""
    r = BASE_TOP_RING_OD / 2.0
    # Circle intersected with X >= -136.0 half-plane so J1 gearbox pilot clears cleanly
    ring_raw = circle_face(0.0, 0.0, BASE_TOP_RING_OD)
    clip_box = rect_face(-136.0 + 200.0, 0.0, 400.0, BASE_TOP_RING_OD + 20.0)
    outer = ring_raw & clip_box

    holes = [circle_face(0.0, 0.0, BASE_CABLE_BORE)]
    # 12x M10 (11 mm) bolts on J1_SLEW_IN_BCD (clocked 0 deg -> >= 21 mm web to wall slots!)
    for bx, by in bolt_circle_points(0.0, 0.0, J1_SLEW_IN_BCD, 12, start_angle_deg=0.0):
        holes.append(circle_face(bx, by, HOLE_M10))

    # 8 stadium slots for the 4 pedestal column walls
    for p in TAB_POS:
        holes.append(stadium_slot_face(WALL_C, p, TAB_W, T_HEAVY, angle_deg=90.0))
        holes.append(stadium_slot_face(-WALL_C, p, TAB_W, T_HEAVY, angle_deg=90.0))
        holes.append(stadium_slot_face(p, WALL_C, TAB_W, T_HEAVY, angle_deg=0.0))
        holes.append(stadium_slot_face(p, -WALL_C, TAB_W, T_HEAVY, angle_deg=0.0))

    return extrude_plate(outer, T_HEAVY, holes=holes, label="base_top_ring")


def _base_wall_x_body(with_motor_slots=False, label="base_wall_front"):
    """8 mm front/rear column wall in local XY (X = -130..+130, Y = 0..COL_H).

    Extended 10 mm past the side walls on each end so the 8.7 mm corner interlock
    slots retain 9.65 mm (> t) solid edge margin and form clean outside weld ledges.
    """
    w = 2.0 * (WALL_OUT + 10.0)  # 260 mm
    outer = rect_face(0.0, COL_H / 2.0, w, COL_H)
    tab_d = T_HEAVY - TAB_UNDERCUT  # 7.5 mm
    tabs = []
    # Top and bottom tabs
    for p in TAB_POS:
        tabs.append(rect_face(p, -tab_d / 2.0 + 1.0, TAB_W, tab_d + 2.0))
        tabs.append(rect_face(p, COL_H + tab_d / 2.0 - 1.0, TAB_W, tab_d + 2.0))

    holes = []
    # Side vertical slots receiving base_wall_y tabs (at X = +-WALL_C)
    for tz in WALL_SIDE_TABS_Z:
        holes.append(stadium_slot_face(-WALL_C, tz, TAB_W, T_HEAVY, angle_deg=90.0))
        holes.append(stadium_slot_face(WALL_C, tz, TAB_W, T_HEAVY, angle_deg=90.0))

    if with_motor_slots:
        # Vertical slots for the twin 8 mm J1 rear motor support cheeks at X = +-J1_CHEEK_Y
        cheek_tab_z = (J1_CHEEK_BOT_Z - T_HEAVY + J1_SHELF_Z - T_HEAVY) / 2.0  # local Z = 159.5
        holes.append(stadium_slot_face(-J1_CHEEK_Y, cheek_tab_z, 32.0, T_HEAVY, angle_deg=90.0))
        holes.append(stadium_slot_face(J1_CHEEK_Y, cheek_tab_z, 32.0, T_HEAVY, angle_deg=90.0))
        # Lower cable port window below the motor cheek tabs (Z_local = 26..96)
        holes.append(rounded_rect_face(0.0, 62.0, 76.0, 62.0, 16.0))
    else:
        # Generous rounded access window for cable routing & wrench access
        holes.append(rounded_rect_face(0.0, COL_H / 2.0, 96.0, 96.0, 22.0))

    return extrude_plate(outer, T_HEAVY, holes=holes, tabs=tabs, label=label)


@model
def base_wall_front():
    """8 mm front pedestal column wall (+X)."""
    return _base_wall_x_body(with_motor_slots=False, label="base_wall_front")


@model
def base_wall_rear():
    """8 mm rear pedestal column wall (-X), slotted for J1 motor support cheeks."""
    return _base_wall_x_body(with_motor_slots=True, label="base_wall_rear")


@model
def base_wall_side():
    """8 mm left/right pedestal column wall (+-Y), tabs into base, top ring, and X walls."""
    w = 2.0 * WALL_IN  # 224 mm
    outer = rect_face(0.0, COL_H / 2.0, w, COL_H)
    tab_d = T_HEAVY - TAB_UNDERCUT  # 7.5 mm
    tabs = []
    # Top and bottom tabs
    for p in TAB_POS:
        tabs.append(rect_face(p, -tab_d / 2.0 + 1.0, TAB_W, tab_d + 2.0))
        tabs.append(rect_face(p, COL_H + tab_d / 2.0 - 1.0, TAB_W, tab_d + 2.0))
    # Left and right tabs into front/rear walls
    for tz in WALL_SIDE_TABS_Z:
        tabs.append(rect_face(-WALL_IN - tab_d / 2.0 + 1.0, tz, tab_d + 2.0, TAB_W))
        tabs.append(rect_face(WALL_IN + tab_d / 2.0 - 1.0, tz, tab_d + 2.0, TAB_W))

    holes = [rounded_rect_face(0.0, COL_H / 2.0, 92.0, 96.0, 22.0)]
    return extrude_plate(outer, T_HEAVY, holes=holes, tabs=tabs, label="base_wall_side")


@model
def base_corner_gusset():
    """8 mm diagonal pedestal stiffening gusset (4x around corners)."""
    # Local XY: X = radial distance from column corner (0 .. 79), Y = height above anchor (0 .. 186)
    span = GUSSET_R_OUT - GUSSET_R_IN  # 79.0 mm
    pts = [
        (0.0, 0.0),
        (span, 0.0),
        (span, 26.0),
        (24.0, GUSSET_H),
        (0.0, GUSSET_H),
    ]
    outer = polygon_filleted_face(pts, 4.0)
    tab_d = T_HEAVY - TAB_UNDERCUT  # 7.5 mm
    tab_x = GUSSET_TAB_R - GUSSET_R_IN  # 39.5 mm
    tabs = [rect_face(tab_x, -tab_d / 2.0 + 1.0, 30.0, tab_d + 2.0)]
    return extrude_plate(outer, T_HEAVY, tabs=tabs, label="base_corner_gusset", accent=True)


@model
def base_j1_motor_cheek():
    """8 mm rear bracket cheek supporting the J1 planetary motor shelf (2x)."""
    # Local XY: X = 0 (at X=-230) to X = 110 (at X=-120), Y = 0 (at Z=128) to Y = 79 (at Z=207)
    length = -WALL_OUT - J1_CHEEK_REAR_X         # 110.0 mm
    height = J1_SHELF_Z - J1_CHEEK_BOT_Z         # 79.0 mm
    pts = [
        (0.0, height - 28.0),
        (length, 0.0),
        (length, height),
        (0.0, height),
    ]
    outer = polygon_filleted_face(pts, 4.0)
    # Forward tab (8->8) into base_wall_rear at X = length, Y = height / 2
    tab_d_wall = T_HEAVY - TAB_UNDERCUT          # 7.5 mm
    tab_d_shelf = T_STD - TAB_UNDERCUT           # 4.5 mm into 5 mm shelf
    tabs = [
        rect_face(length + tab_d_wall / 2.0 - 1.0, height / 2.0, tab_d_wall + 2.0, 32.0),
        rect_face(length / 2.0, height + tab_d_shelf / 2.0 - 1.0, 42.0, tab_d_shelf + 2.0),
    ]
    return extrude_plate(outer, T_HEAVY, tabs=tabs, label="base_j1_motor_cheek")


@model
def base_j1_motor_shelf():
    """5 mm tension/backlash-adjustable J1 motor mounting plate (Z = 207..212)."""
    cx = (J1_SHELF_X_MIN + J1_SHELF_X_MAX) / 2.0   # -180.0 mm
    w = J1_SHELF_X_MAX - J1_SHELF_X_MIN            # 112.0 mm
    h = 2.0 * J1_SHELF_HALF_Y                      # 144.0 mm
    outer = rounded_rect_face(0.0, 0.0, w, h, 10.0)

    # Local X offset of J1 pinion center (-176) relative to shelf center (-180) -> +4.0 mm
    pinion_lx = J1_PINION_X - cx                   # +4.0 mm
    # Slotted PLF090 gearbox mount (+-5 mm travel along X to dial out J1 gear backlash!)
    holes = slotted_gearbox_cutouts(
        pinion_lx, 0.0, PLF090_PILOT_D, PLF090_BOLT_SQ, HOLE_M6, travel_mm=10.0, slide_angle_deg=0.0
    )
    # Two 8.7 mm slots receiving tabs from the twin 8 mm J1 motor cheeks (at Y = +-J1_CHEEK_Y)
    cheek_mid_lx = ((J1_CHEEK_REAR_X - WALL_OUT) / 2.0) - cx   # -175 - (-180) = +5.0 mm
    holes.append(stadium_slot_face(cheek_mid_lx, J1_CHEEK_Y, 42.0, T_HEAVY, angle_deg=0.0))
    holes.append(stadium_slot_face(cheek_mid_lx, -J1_CHEEK_Y, 42.0, T_HEAVY, angle_deg=0.0))

    return extrude_plate(outer, T_STD, holes=holes, label="base_j1_motor_shelf", accent=True)


def _assemble_base(include_cots=True):
    """Compose the stationary Link 0 base pedestal in world coordinates."""
    anchor = base_anchor_plate().shape
    anchor.label = "base_anchor_plate"

    top_ring = bd.Pos(0, 0, Z_BASE_TOP - T_HEAVY) * base_top_ring().shape
    top_ring.label = "base_top_ring"

    # Front wall (+X): local X -> +Y, local Y -> +Z, thickness -> +X (at X = +112..+120)
    wf = (
        bd.Pos(WALL_IN, 0, T_HEAVY)
        * bd.Rot(0, 90, 0)
        * bd.Rot(0, 0, 90)
        * base_wall_front().shape
    )
    wf.label = "base_wall_front"

    # Rear wall (-X): local Z (+thickness) points -X -> put at X = -112 pointing -X (spans -120..-112)
    wr = (
        bd.Pos(-WALL_IN, 0, T_HEAVY)
        * bd.Rot(0, -90, 0)
        * bd.Rot(0, 0, -90)
        * base_wall_rear().shape
    )
    wr.label = "base_wall_rear"

    # Side walls (+Y and -Y): local X -> +X, local Y -> +Z, thickness along +-Y
    ws_shape = base_wall_side().shape
    ws_pos = bd.Pos(0, WALL_OUT, T_HEAVY) * bd.Rot(90, 0, 0) * ws_shape
    ws_pos.label = "base_wall_right"
    ws_neg = bd.Pos(0, -WALL_IN, T_HEAVY) * bd.Rot(90, 0, 0) * ws_shape
    ws_neg.label = "base_wall_left"

    children = [anchor, top_ring, wf, wr, ws_pos, ws_neg]

    # 4 diagonal corner gussets
    g_shape = base_corner_gusset().shape
    for idx, ang in enumerate((45.0, 135.0, 225.0, 315.0), start=1):
        # Local X runs radially outward from R=GUSSET_R_IN, local Y runs +Z from Z=T_HEAVY, thickness centered on radial plane
        g = (
            bd.Rot(0, 0, ang)
            * bd.Pos(GUSSET_R_IN, T_HEAVY / 2.0, T_HEAVY)
            * bd.Rot(90, 0, 0)
            * g_shape
        )
        g.label = f"base_corner_gusset_{idx}"
        children.append(g)

    # Rear J1 motor support cheeks (2x at Y = +-J1_CHEEK_Y, thickness centered on Y)
    mc_shape = base_j1_motor_cheek().shape
    for side, sy in (("right", J1_CHEEK_Y), ("left", -J1_CHEEK_Y)):
        mc = (
            bd.Pos(J1_CHEEK_REAR_X, sy + T_HEAVY / 2.0, J1_CHEEK_BOT_Z)
            * bd.Rot(90, 0, 0)
            * mc_shape
        )
        mc.label = f"base_j1_motor_cheek_{side}"
        children.append(mc)

    # J1 adjustable motor shelf (5 mm, Z = 207..212)
    shelf_cx = (J1_SHELF_X_MIN + J1_SHELF_X_MAX) / 2.0
    shelf = bd.Pos(shelf_cx, 0, J1_SHELF_Z) * base_j1_motor_shelf().shape
    shelf.label = "base_j1_motor_shelf"
    children.append(shelf)

    if include_cots:
        # J1 slewing bearing sits on Base Top Ring at Z = 220..264
        slew = bd.Pos(0, 0, Z_BASE_TOP) * j1_slew_ring().shape
        slew.label = "j1_slew_ring"
        children.append(slew)

        # J1 NEMA 34 + PLF090 hangs below motor shelf (flange at Z = J1_SHELF_Z = 207, shaft goes +Z!)
        j1_drv = bd.Pos(J1_PINION_X, 0, J1_SHELF_Z) * drive_nema34_plf090().shape
        j1_drv.label = "j1_drive_motor"
        children.append(j1_drv)

        # J1 spur pinion on output shaft (Z = 224..258, meshing with J1 slew external gear!)
        pinion = bd.Pos(J1_PINION_X, 0, Z_BASE_TOP + 4.0) * j1_spur_pinion().shape
        pinion.label = "j1_spur_pinion"
        children.append(pinion)

    return bd.Compound(children=children, label="base_assembly")


@model
def base_structure():
    """Link 0 base pedestal: 100% CNC-plasma-cut steel plates only."""
    return _assemble_base(include_cots=False)


@model
def base_assembly():
    """Link 0 base pedestal with J1 slewing bearing and pinion drive."""
    return _assemble_base(include_cots=True)


if __name__ == "__main__":
    base_structure()
    base_assembly()
