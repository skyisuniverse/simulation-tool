"""Base frame, interlocking box-column legs, and twin T-topped Y-rail torsion boxes.

Every structural part in this module is a flat 5 mm (or 3 mm for the cable tray)
mild steel plate cuttable on a 2D CNC plasma cutting machine with zero bends and
zero structural tubing.

Check (5 mm plates): cad model dfm "$ID" --process sheet --material mild_steel --thickness 5 --kerf 1.5
Check (3 mm plates): cad model dfm "$ID" --process sheet --material mild_steel --thickness 3 --kerf 1.5
"""

import build123d as bd
from cad import model

from lib.plate_utils import (
    finish_plate,
    make_flat_plate,
    make_polygon_plate,
    place_in_xz,
    place_in_yz,
    tab_slot_dim,
)
from lib.specs import (
    COL_FRAME,
    COL_RAIL_GUIDE,
    COL_TRAY,
    CROSS_H,
    CROSS_YS,
    CROSS_Z0,
    FOOT_W,
    HOLE_M6,
    HOLE_M8,
    HOLE_M10,
    LEG_H,
    LEG_INNER_W,
    LEG_OUTER_W,
    LEG_YS,
    LEG_Z0,
    LEG_Z1,
    T_SHEET,
    T_STRUCT,
    TIE_H,
    TIE_Z0,
    Y_BOX_BOT_Z,
    Y_BOX_MID_Z0,
    Y_BOX_MID_Z1,
    Y_BOX_PLATE_W,
    Y_BOX_WEB_H,
    Y_BOX_WEB_INNER_HALF,
    Y_BOX_WEB_OUTER_HALF,
    Y_BOX_WEB_Z0,
    Y_NECK_H,
    Y_NECK_OUTER_HALF,
    Y_NECK_Z0,
    Y_RAIL_BULKHEAD_YS,
    Y_RAIL_HALF_LEN,
    Y_RAIL_LEN,
    Y_RAIL_X,
    Y_TOP_FLANGE_W,
    Y_TOP_FLANGE_Z0,
)

# ---------------------------------------------------------------------------
# Tab layout constants shared by mating frame plates
# ---------------------------------------------------------------------------
# Box-web tabs (10 along Y) vs neck-web tabs (11 along Y, staggered by 140 mm)
Y_BOX_TAB_YS = tuple(-1260.0 + i * 280.0 for i in range(10))
Y_NECK_TAB_YS = Y_RAIL_BULKHEAD_YS  # -1400 .. +1400 step 280 (11 stations)
Y_TAB_LEN = 40.0

# Leg box-column finger-joint layout (height 750 mm, centered at local y = 0 -> Z = 380)
# 5 finger tabs on wide plates, 4 complementary tabs on narrow plates (0.2 mm clearance)
LEG_WIDE_FINGER_YS = (-300.0, -150.0, 0.0, 150.0, 300.0)
LEG_WIDE_FINGER_H = 50.0
LEG_NARROW_FINGER_YS = (-225.0, -75.0, 75.0, 225.0)
LEG_NARROW_FINGER_H = 99.6  # leaves 0.2 mm gap against wide fingers (150 - 50 - 0.4)
LEG_DIAPHRAGM_LOCAL_YS = (-60.0, 200.0)  # Z = 320 mm and Z = 580 mm (clear of tie beam!)
LEG_TIE_LOCAL_Y = (TIE_Z0 + TIE_H / 2.0) - (LEG_Z0 + LEG_H / 2.0)  # 215 - 380 = -165 mm
LEG_CROSS_LOCAL_Y = (CROSS_Z0 + CROSS_H / 2.0) - (LEG_Z0 + LEG_H / 2.0)  # 715 - 380 = +335 mm

# Intermediate cross-beam stations (no legs here)
INTER_CROSS_YS = (-880.0, -440.0, 440.0, 880.0)
LEG_CROSS_YS = LEG_YS  # (-1320, 0, +1320)

# Diagonal knee gusset geometry
GUSSET_LEG = 140.0
GUSSET_TAB = 30.0
GUSSET_Y_OFFSETS = (-1320.0 + 40.0 + 70.0, -40.0 - 70.0, 40.0 + 70.0, 1320.0 - 40.0 - 70.0)


# ===========================================================================
# 1. Foot baseplate & Box-Column Leg plates (5 mm mild steel)
# ===========================================================================

@model
def foot_plate():
    """140 x 140 x 5 mm leveling/anchor foot plate with 4 leg-tab sockets."""
    s_w = tab_slot_dim(T_STRUCT)
    s_l = tab_slot_dim(30.0)
    plate_c = LEG_OUTER_W / 2.0 - T_STRUCT / 2.0  # 37.5 mm
    # Slots for leg_side_narrow (at y = +/- 37.5, 30 mm along X) and
    # leg_side_wide (at x = +/- 37.5, 30 mm along Y)
    slots = [
        (0.0, -plate_c, s_l, s_w, 0.0),
        (0.0, plate_c, s_l, s_w, 0.0),
        (-plate_c, 0.0, s_w, s_l, 0.0),
        (plate_c, 0.0, s_w, s_l, 0.0),
    ]
    holes = [
        (-54.0, -54.0, HOLE_M10),
        (54.0, -54.0, HOLE_M10),
        (-54.0, 54.0, HOLE_M10),
        (54.0, 54.0, HOLE_M10),
    ]
    part = make_flat_plate(
        FOOT_W, FOOT_W, T_STRUCT,
        corner_r=10.0,
        holes=holes,
        slots=slots,
    )
    return finish_plate(part, "foot_plate", COL_FRAME)


@model
def leg_side_wide():
    """Interlocking box-column leg wide face (in YZ, 70 mm core + 5 mm finger tabs)."""
    s_w = tab_slot_dim(T_STRUCT)
    s_l = tab_slot_dim(24.0)
    # 5 finger tabs along each vertical edge (local x = +/-35 -> +/-40)
    tabs_lr = [(y, LEG_WIDE_FINGER_H, T_STRUCT) for y in LEG_WIDE_FINGER_YS]
    # Bottom tab enters foot_plate; NO top tab (keeps Y-rail bottom plate edge margin >= 7.9 mm)
    tabs_bot = [(0.0, 30.0, T_STRUCT)]
    # Horizontal slots for internal diaphragms + vertical slots for transverse cross/tie beams
    slots = [
        (0.0, dy, s_l, s_w, 0.0) for dy in LEG_DIAPHRAGM_LOCAL_YS
    ] + [
        (0.0, LEG_TIE_LOCAL_Y, s_w, tab_slot_dim(30.0), 0.0),
        (0.0, LEG_CROSS_LOCAL_Y, s_w, tab_slot_dim(30.0), 0.0),
        (0.0, LEG_CROSS_LOCAL_Y - CROSS_H / 2.0 - GUSSET_LEG / 2.0, s_w, tab_slot_dim(GUSSET_TAB), 0.0),
    ]
    holes = [
        (0.0, -290.0, 26.0),
        (0.0, 40.0, 26.0),
        (0.0, 120.0, 26.0),
    ]
    part = make_flat_plate(
        LEG_INNER_W, LEG_H, T_STRUCT,
        tabs_left=tabs_lr,
        tabs_right=tabs_lr,
        tabs_bot=tabs_bot,
        slots=slots,
        holes=holes,
        center_z=True,
    )
    return finish_plate(part, "leg_side_wide", COL_FRAME)


@model
def leg_side_narrow():
    """Interlocking box-column leg narrow face (in XZ, complementary finger tabs)."""
    s_w = tab_slot_dim(T_STRUCT)
    s_l = tab_slot_dim(24.0)
    tabs_lr = [(y, LEG_NARROW_FINGER_H, T_STRUCT) for y in LEG_NARROW_FINGER_YS]
    # Bottom tab enters foot_plate; Top tab enters y_rail_bot_plate!
    tabs_bot = [(0.0, 30.0, T_STRUCT)]
    tabs_top = [(0.0, 30.0, T_STRUCT)]
    # Internal diaphragm slots + longitudinal tie-beam slot + Y-rail knee gusset slot
    slots = [
        (0.0, dy, s_l, s_w, 0.0) for dy in LEG_DIAPHRAGM_LOCAL_YS
    ] + [
        (0.0, LEG_TIE_LOCAL_Y, s_w, tab_slot_dim(30.0), 0.0),
        (0.0, (LEG_Z1 - GUSSET_LEG / 2.0) - (LEG_Z0 + LEG_H / 2.0), s_w, tab_slot_dim(GUSSET_TAB), 0.0),
    ]
    holes = [
        (0.0, -290.0, 26.0),
        (0.0, 40.0, 26.0),
        (0.0, 120.0, 26.0),
    ]
    part = make_flat_plate(
        LEG_INNER_W, LEG_H, T_STRUCT,
        tabs_left=tabs_lr,
        tabs_right=tabs_lr,
        tabs_bot=tabs_bot,
        tabs_top=tabs_top,
        slots=slots,
        holes=holes,
        center_z=True,
    )
    return finish_plate(part, "leg_side_narrow", COL_FRAME)


@model
def leg_diaphragm():
    """70 x 70 x 5 mm internal box-column stiffening diaphragm with 4 edge tabs."""
    tabs = [(0.0, 24.0, T_STRUCT)]
    part = make_flat_plate(
        LEG_INNER_W, LEG_INNER_W, T_STRUCT,
        tabs_top=tabs,
        tabs_bot=tabs,
        tabs_left=tabs,
        tabs_right=tabs,
        holes=[(0.0, 0.0, 24.0)],
        center_z=True,
    )
    return finish_plate(part, "leg_diaphragm", COL_FRAME)


def build_leg_assembly(label: str):
    """Compose one complete 80 x 80 x 755 mm interlocking plasma-cut box-column leg."""
    foot = foot_plate().shape
    wide = leg_side_wide().shape
    narrow = leg_side_narrow().shape
    diaph = leg_diaphragm().shape

    plate_c = LEG_OUTER_W / 2.0 - T_STRUCT / 2.0  # 37.5 mm
    mid_z = LEG_Z0 + LEG_H / 2.0  # 380.0 mm

    w_neg = place_in_yz(wide, -plate_c, 0.0, mid_z)
    w_pos = place_in_yz(wide, plate_c, 0.0, mid_z)
    n_neg = place_in_xz(narrow, 0.0, -plate_c, mid_z)
    n_pos = place_in_xz(narrow, 0.0, plate_c, mid_z)
    w_neg.label, w_pos.label = "leg_wide_neg", "leg_wide_pos"
    n_neg.label, n_pos.label = "leg_narrow_neg", "leg_narrow_pos"

    children = [foot, w_neg, w_pos, n_neg, n_pos]
    for i, dy in enumerate(LEG_DIAPHRAGM_LOCAL_YS):
        d = bd.Pos(0.0, 0.0, mid_z + dy) * diaph
        d.label = f"leg_diaphragm_{i + 1}"
        children.append(d)
    return bd.Compound(children=children, label=label)


# ===========================================================================
# 2. Lower perimeter tie beams & diagonal knee gussets (5 mm mild steel)
# ===========================================================================

@model
def tie_beam_long_web():
    """Longitudinal lower tie-beam web spanning 1240 mm between adjacent legs."""
    span = 1320.0 - LEG_OUTER_W  # 1240.0 mm
    tabs_top = [(-480.0, 40.0, T_STRUCT), (-160.0, 40.0, T_STRUCT),
                (160.0, 40.0, T_STRUCT), (480.0, 40.0, T_STRUCT)]
    cutouts = [(-440.0, 0.0, 180.0, 32.0, 12.0), (-150.0, 0.0, 180.0, 32.0, 12.0),
               (150.0, 0.0, 180.0, 32.0, 12.0), (440.0, 0.0, 180.0, 32.0, 12.0)]
    part = make_flat_plate(
        span, TIE_H, T_STRUCT,
        tabs_left=[(0.0, 30.0, T_STRUCT)],
        tabs_right=[(0.0, 30.0, T_STRUCT)],
        tabs_top=tabs_top,
        cutouts=cutouts,
        center_z=True,
    )
    return finish_plate(part, "tie_beam_long_web", COL_FRAME)


@model
def tie_beam_long_flange():
    """Top flange plate for longitudinal lower tie beam (60 x 1240 x 5 mm)."""
    span = 1320.0 - LEG_OUTER_W  # 1240.0 mm
    s_w = tab_slot_dim(T_STRUCT)
    s_l = tab_slot_dim(40.0)
    slots = [(y, 0.0, s_l, s_w, 0.0) for y in (-480.0, -160.0, 160.0, 480.0)]
    part = make_flat_plate(span, 60.0, T_STRUCT, slots=slots)
    return finish_plate(part, "tie_beam_long_flange", COL_FRAME)


@model
def tie_beam_cross_web():
    """Transverse lower cross tie-beam web spanning 1570 mm between L & R legs."""
    span = 2.0 * (Y_RAIL_X - LEG_OUTER_W / 2.0)  # 1570.0 mm
    tab_xs = (-600.0, -300.0, 0.0, 300.0, 600.0)
    tabs_top = [(x, 40.0, T_STRUCT) for x in tab_xs]
    cutouts = [(-560.0, 0.0, 200.0, 32.0, 12.0), (-280.0, 0.0, 200.0, 32.0, 12.0),
               (0.0, 0.0, 200.0, 32.0, 12.0), (280.0, 0.0, 200.0, 32.0, 12.0),
               (560.0, 0.0, 200.0, 32.0, 12.0)]
    part = make_flat_plate(
        span, TIE_H, T_STRUCT,
        tabs_left=[(0.0, 30.0, T_STRUCT)],
        tabs_right=[(0.0, 30.0, T_STRUCT)],
        tabs_top=tabs_top,
        cutouts=cutouts,
        center_z=True,
    )
    return finish_plate(part, "tie_beam_cross_web", COL_FRAME)


@model
def tie_beam_cross_flange():
    """Top flange plate for transverse lower cross tie beam (60 x 1570 x 5 mm)."""
    span = 2.0 * (Y_RAIL_X - LEG_OUTER_W / 2.0)  # 1570.0 mm
    s_w = tab_slot_dim(T_STRUCT)
    s_l = tab_slot_dim(40.0)
    slots = [(x, 0.0, s_l, s_w, 0.0) for x in (-600.0, -300.0, 0.0, 300.0, 600.0)]
    part = make_flat_plate(span, 60.0, T_STRUCT, slots=slots)
    return finish_plate(part, "tie_beam_cross_flange", COL_FRAME)


@model
def knee_gusset():
    """140 x 140 x 5 mm triangular plasma-cut knee gusset with interlocking tabs.

    Local frame (XY, centered in Z):
      Vertical leg along x = 0 (y in -140..0), with tab into x < 0 (-5..0).
      Horizontal leg along y = 0 (x in 0..+140), with tab into y > 0 (0..+5).
    """
    L = GUSSET_LEG
    t = T_STRUCT
    tw = GUSSET_TAB
    c = L / 2.0
    # CCW polygon with integrated top tab (x in c-15..c+15, y = 0..5) and
    # left vertical tab (x = -5..0, y in -c-15..-c+15)
    pts = [
        (0.0, 0.0),
        (0.0, -(c - tw / 2.0)),
        (-t, -(c - tw / 2.0)),
        (-t, -(c + tw / 2.0)),
        (0.0, -(c + tw / 2.0)),
        (0.0, -L),
        (24.0, -L),
        (L, -24.0),
        (L, 0.0),
        (c + tw / 2.0, 0.0),
        (c + tw / 2.0, t),
        (c - tw / 2.0, t),
        (c - tw / 2.0, 0.0),
    ]
    part = make_polygon_plate(pts, T_STRUCT, holes=[(44.0, -44.0, 36.0)], center_z=True)
    return finish_plate(part, "knee_gusset", COL_FRAME)


# ===========================================================================
# 3. Transverse water-table support cross-beams (7 beams, 5 mm mild steel)
# ===========================================================================

@model
def cross_beam_leg():
    """1570 x 80 x 5 mm water-table cross-beam at the 3 leg stations (Y = -1320, 0, +1320)."""
    span = 2.0 * (Y_RAIL_X - LEG_OUTER_W / 2.0)  # 1570.0 mm
    # Bottom notches to receive the top tab of the 2 inboard knee gussets
    gusset_x = span / 2.0 - GUSSET_LEG / 2.0  # 715.0 mm
    notches_bot = [
        (-gusset_x, tab_slot_dim(GUSSET_TAB), T_STRUCT),
        (gusset_x, tab_slot_dim(GUSSET_TAB), T_STRUCT),
    ]
    cutouts = [(-500.0, 0.0, 180.0, 38.0, 14.0), (-250.0, 0.0, 180.0, 38.0, 14.0),
               (0.0, 0.0, 180.0, 38.0, 14.0), (250.0, 0.0, 180.0, 38.0, 14.0),
               (500.0, 0.0, 180.0, 38.0, 14.0)]
    part = make_flat_plate(
        span, CROSS_H, T_STRUCT,
        tabs_left=[(0.0, 30.0, T_STRUCT)],
        tabs_right=[(0.0, 30.0, T_STRUCT)],
        notches_bot=notches_bot,
        cutouts=cutouts,
        center_z=True,
    )
    return finish_plate(part, "cross_beam_leg", COL_FRAME)


@model
def cross_beam_mid():
    """1710 x 80 x 5 mm water-table cross-beam at intermediate stations (tabs up into Y-rails)."""
    span = 2.0 * (Y_RAIL_X + 30.0)  # 1710.0 mm (extends under Y-rail bottom plates)
    tabs_top = [(-Y_RAIL_X, 30.0, T_STRUCT), (Y_RAIL_X, 30.0, T_STRUCT)]
    cutouts = [(-600.0, 0.0, 180.0, 38.0, 14.0), (-300.0, 0.0, 180.0, 38.0, 14.0),
               (0.0, 0.0, 180.0, 38.0, 14.0), (300.0, 0.0, 180.0, 38.0, 14.0),
               (600.0, 0.0, 180.0, 38.0, 14.0)]
    part = make_flat_plate(
        span, CROSS_H, T_STRUCT,
        tabs_top=tabs_top,
        cutouts=cutouts,
        center_z=True,
    )
    return finish_plate(part, "cross_beam_mid", COL_FRAME)


# ===========================================================================
# 4. T-Topped Y-Rail Torsion Box Beam plates (5 mm mild steel)
# ===========================================================================

@model
def y_rail_bot_plate():
    """86 x 2920 x 5 mm Y-rail torsion-box bottom plate (local X = rail X, local Y = rail Y)."""
    s_w = tab_slot_dim(T_STRUCT)
    s_l = tab_slot_dim(Y_TAB_LEN)
    web_c = Y_BOX_WEB_OUTER_HALF - T_STRUCT / 2.0  # 32.5 mm

    slots = []
    # Lower box web tab slots (left & right webs, 10 stations each)
    for y in Y_BOX_TAB_YS:
        slots.append((-web_c, y, s_w, s_l, 0.0))
        slots.append((web_c, y, s_w, s_l, 0.0))

    # Leg narrow-plate top tab slots (2 per leg at y = leg_y +/- 37.5)
    plate_c = LEG_OUTER_W / 2.0 - T_STRUCT / 2.0  # 37.5 mm
    for ly in LEG_YS:
        slots.append((0.0, ly - plate_c, tab_slot_dim(30.0), s_w, 0.0))
        slots.append((0.0, ly + plate_c, tab_slot_dim(30.0), s_w, 0.0))

    # Longitudinal knee gusset top tab slots (4 stations at X=0)
    for gy in GUSSET_Y_OFFSETS:
        slots.append((0.0, gy, s_w, tab_slot_dim(GUSSET_TAB), 0.0))

    # Intermediate cross-beam top tab slots (4 stations at X=0)
    for cy in INTER_CROSS_YS:
        slots.append((0.0, cy, tab_slot_dim(30.0), s_w, 0.0))

    part = make_flat_plate(Y_BOX_PLATE_W, Y_RAIL_LEN, T_STRUCT, slots=slots)
    return finish_plate(part, "y_rail_bot_plate", COL_FRAME)


@model
def y_rail_box_web():
    """2920 x 85 x 5 mm Y-rail lower torsion-box vertical web plate (in YZ)."""
    s_w = tab_slot_dim(T_STRUCT)
    s_h = tab_slot_dim(36.0)
    tabs = [(y, Y_TAB_LEN, T_STRUCT) for y in Y_BOX_TAB_YS]
    # Vertical slots for 11 internal torsion-box bulkheads
    slots = [(y, 0.0, s_w, s_h, 0.0) for y in Y_RAIL_BULKHEAD_YS]
    # Lightening windows centered between bulkheads (10 spans)
    cutouts = [(-1260.0 + i * 280.0, 0.0, 140.0, 40.0, 14.0) for i in range(10)]
    # Belt clamp mounting holes at front & rear ends (outside end bulkheads at +/-1400)
    holes = [
        (-1430.0, -20.0, HOLE_M8),
        (-1430.0, 20.0, HOLE_M8),
        (1430.0, -20.0, HOLE_M8),
        (1430.0, 20.0, HOLE_M8),
    ]
    part = make_flat_plate(
        Y_RAIL_LEN, Y_BOX_WEB_H, T_STRUCT,
        tabs_top=tabs,
        tabs_bot=tabs,
        slots=slots,
        cutouts=cutouts,
        holes=holes,
        center_z=True,
    )
    return finish_plate(part, "y_rail_box_web", COL_FRAME)


@model
def y_rail_box_bulkhead():
    """60 x 85 x 5 mm internal torsion-box stiffening diaphragm for Y-rail."""
    inner_w = 2.0 * Y_BOX_WEB_INNER_HALF  # 60.0 mm
    tabs_lr = [(0.0, 36.0, T_STRUCT)]
    part = make_flat_plate(
        inner_w, Y_BOX_WEB_H, T_STRUCT,
        tabs_left=tabs_lr,
        tabs_right=tabs_lr,
        holes=[(0.0, 0.0, 24.0)],
        center_z=True,
    )
    return finish_plate(part, "y_rail_box_bulkhead", COL_FRAME)


@model
def y_rail_mid_plate():
    """86 x 2920 x 5 mm Y-rail mid-deck plate joining lower box to upper roller neck."""
    s_w = tab_slot_dim(T_STRUCT)
    s_l = tab_slot_dim(Y_TAB_LEN)
    box_web_c = Y_BOX_WEB_OUTER_HALF - T_STRUCT / 2.0    # 32.5 mm
    neck_web_c = Y_NECK_OUTER_HALF - T_STRUCT / 2.0      # 17.5 mm

    slots = []
    # Outer slots for lower box webs (10 stations)
    for y in Y_BOX_TAB_YS:
        slots.append((-box_web_c, y, s_w, s_l, 0.0))
        slots.append((box_web_c, y, s_w, s_l, 0.0))
    # Inner slots for upper neck webs (11 staggered stations -> > 100 mm diagonal clearance!)
    for y in Y_NECK_TAB_YS:
        slots.append((-neck_web_c, y, s_w, s_l, 0.0))
        slots.append((neck_web_c, y, s_w, s_l, 0.0))

    part = make_flat_plate(Y_BOX_PLATE_W, Y_RAIL_LEN, T_STRUCT, slots=slots)
    return finish_plate(part, "y_rail_mid_plate", COL_FRAME)


@model
def y_rail_neck_web():
    """2920 x 40 x 5 mm Y-rail vertical guide-neck plate (smooth rolled outer face!)."""
    # Zero holes/slots in the 40 mm rolled track face — 100% continuous bearing surface!
    tabs = [(y, Y_TAB_LEN, T_STRUCT) for y in Y_NECK_TAB_YS]
    part = make_flat_plate(
        Y_RAIL_LEN, Y_NECK_H, T_STRUCT,
        tabs_top=tabs,
        tabs_bot=tabs,
        center_z=True,
    )
    return finish_plate(part, "y_rail_neck_web", COL_RAIL_GUIDE, roughness=0.28, metalness=0.88)


@model
def y_rail_top_flange():
    """104 x 2920 x 5 mm Y-rail top guide flange (rolled top & underside roller tracks!)."""
    s_w = tab_slot_dim(T_STRUCT)
    s_l = tab_slot_dim(Y_TAB_LEN)
    neck_web_c = Y_NECK_OUTER_HALF - T_STRUCT / 2.0  # 17.5 mm
    # Slots sit well inboard (+/- 17.5) of the roller tracks (+/- 36 mm)!
    slots = []
    for y in Y_NECK_TAB_YS:
        slots.append((-neck_web_c, y, s_w, s_l, 0.0))
        slots.append((neck_web_c, y, s_w, s_l, 0.0))
    part = make_flat_plate(Y_TOP_FLANGE_W, Y_RAIL_LEN, T_STRUCT, slots=slots)
    return finish_plate(part, "y_rail_top_flange", COL_RAIL_GUIDE, roughness=0.25, metalness=0.88)


@model
def y_rail_end_cap():
    """T-profile 5 mm end-cap & mechanical hard-stop bulkhead closing Y-rail ends.

    Also extends outboard on one side (+X in local frame) as the Y-axis HTD-5M
    belt anchor / screw-tensioner bracket!
    Local origin: rail centerline X = 0, Z = Y_BOX_BOT_Z (755) -> local Y = 0..140.
    """
    # Rail bottom = 0 (Z=755), mid deck = 95 (Z=850), top flange = 140 (Z=895)
    # Outboard belt tensioner ear extends to +70 mm (Y_BELT_X_CENTER = +49 mm)
    # Inboard box edge = -43 mm, top flange spans -52..+52 mm
    pts = [
        (-43.0, 0.0),
        (68.0, 0.0),     # outboard belt tensioner ear bottom (Z=755)
        (68.0, 56.0),    # belt ear top (Z=811, covers belt run at Z=775)
        (43.0, 56.0),    # step back to box outer edge
        (43.0, 95.0),    # box mid-deck top (Z=850)
        (24.0, 95.0),    # neck contour
        (24.0, 130.0),
        (52.0, 130.0),   # top flange width (+/- 52)
        (52.0, 146.0),   # slight raised mechanical bumper stop (+6 mm above Z=895)
        (-52.0, 146.0),
        (-52.0, 130.0),
        (-24.0, 130.0),
        (-24.0, 95.0),
        (-43.0, 95.0),
    ]
    # Holes: central conduit pass-through + M8 belt tensioner screw hole at X=49, Y=20 (Z=775)
    holes = [
        (0.0, 47.5, 28.0),
        (49.0, 20.0, HOLE_M8),
        (49.0, 40.0, HOLE_M8),
    ]
    part = make_polygon_plate(pts, T_STRUCT, holes=holes, center_z=True)
    return finish_plate(part, "y_rail_end_cap", COL_FRAME)


# ===========================================================================
# 5. Y-Axis Cable Drag-Chain Support Tray (3 mm mild steel) & Console Bracket
# ===========================================================================

@model
def y_cable_tray_floor():
    """90 x 2640 x 3 mm Y-axis drag-chain support tray floor (bolted outboard of left legs)."""
    s_w = tab_slot_dim(T_SHEET)
    s_l = tab_slot_dim(30.0)
    # Tab slots along outer lip (+X in local? Let's put outer wall at X = -40, inner at +40)
    ys = tuple(-1200.0 + i * 300.0 for i in range(9))
    slots = [(-38.0, y, s_w, s_l, 0.0) for y in ys] + [
        (38.0, y, s_w, s_l, 0.0) for y in ys
    ]
    holes = [(0.0, ly, HOLE_M8) for ly in LEG_YS]
    part = make_flat_plate(90.0, 2640.0, T_SHEET, slots=slots, holes=holes)
    return finish_plate(part, "y_cable_tray_floor", COL_TRAY)


@model
def y_cable_tray_wall():
    """2640 x 45 x 3 mm side lip wall for Y-axis cable drag-chain tray."""
    ys = tuple(-1200.0 + i * 300.0 for i in range(9))
    tabs_bot = [(y, 30.0, T_SHEET) for y in ys]
    part = make_flat_plate(2640.0, 45.0, T_SHEET, tabs_bot=tabs_bot, center_z=True)
    return finish_plate(part, "y_cable_tray_wall", COL_TRAY)


@model
def y_cable_tray_bracket():
    """110 x 90 x 5 mm plasma-cut cantilever bracket supporting Y-cable tray on left legs."""
    # Vertical edge at x = 0 (bolts/welds to left leg outboard face X = -865, Z = 610..700)
    # Horizontal top edge at y = 0 (supports tray bottom at Z = 700, X = -865..-975)
    pts = [
        (0.0, 0.0),
        (0.0, -90.0),
        (-22.0, -90.0),
        (-110.0, -24.0),
        (-110.0, 0.0),
    ]
    part = make_polygon_plate(pts, T_STRUCT, holes=[(-35.0, -32.0, 22.0)], center_z=True)
    return finish_plate(part, "y_cable_tray_bracket", COL_TRAY)


@model
def console_arm_plate():
    """Front-left control console mounting arm with 45 deg beveled panel seat (5 mm steel)."""
    # Vertical edge at x = 0 bolts to left leg outboard face (X = -865, Z = 570..700).
    # Top edge at y = 0 supports cable tray; 45-deg front bevel runs (-160, 0) -> (-250, -90).
    pts = [
        (0.0, 0.0),
        (0.0, -130.0),
        (-35.0, -130.0),
        (-215.0, -125.0),
        (-250.0, -90.0),
        (-160.0, 0.0),
    ]
    holes = [(-50.0, -55.0, 28.0), (-135.0, -60.0, 24.0)]
    part = make_polygon_plate(pts, T_STRUCT, holes=holes, center_z=True)
    return finish_plate(part, "console_arm_plate", COL_TRAY)


@model
def console_face_plate():
    """260 x 160 x 5 mm tilted operator control panel (E-stop, power, THC window)."""
    holes = [
        (-75.0, 38.0, 22.5),   # 22 mm industrial E-stop mushroom pushbutton
        (0.0, 38.0, 22.5),     # Main power rotary switch
        (75.0, 38.0, 22.5),    # Torch enable / cycle start button
        (-95.0, -50.0, HOLE_M6),
        (95.0, -50.0, HOLE_M6),
        (-95.0, 55.0, HOLE_M6),
        (95.0, 55.0, HOLE_M6),
    ]
    cutouts = [(0.0, -24.0, 120.0, 50.0, 6.0)]  # THC digital readout / controller window
    part = make_flat_plate(
        260.0, 160.0, T_STRUCT,
        corner_r=10.0,
        holes=holes,
        cutouts=cutouts,
        center_z=False,
    )
    return finish_plate(part, "console_face_plate", COL_TRAY)


# ===========================================================================
# Sub-assemblies: single Y-rail beam and complete base frame
# ===========================================================================

def build_y_rail_beam(side: str):
    """Build one complete 2920 mm T-topped Y-rail torsion box beam centered at X=0.

    side: 'left' (outboard belt ear faces -X) or 'right' (outboard belt ear faces +X).
    """
    bot = y_rail_bot_plate().shape
    web = y_rail_box_web().shape
    bh = y_rail_box_bulkhead().shape
    mid = y_rail_mid_plate().shape
    neck = y_rail_neck_web().shape
    top = y_rail_top_flange().shape
    cap = y_rail_end_cap().shape

    box_web_c = Y_BOX_WEB_OUTER_HALF - T_STRUCT / 2.0   # 32.5 mm
    neck_web_c = Y_NECK_OUTER_HALF - T_STRUCT / 2.0     # 17.5 mm
    box_mid_z = Y_BOX_WEB_Z0 + Y_BOX_WEB_H / 2.0        # 802.5 mm
    neck_mid_z = Y_NECK_Z0 + Y_NECK_H / 2.0             # 870.0 mm

    p_bot = bd.Pos(0.0, 0.0, Y_BOX_BOT_Z) * bot
    p_bot.label = "y_rail_bot_plate"

    p_web_neg = place_in_yz(web, -box_web_c, 0.0, box_mid_z)
    p_web_pos = place_in_yz(web, box_web_c, 0.0, box_mid_z)
    p_web_neg.label, p_web_pos.label = "y_rail_box_web_neg", "y_rail_box_web_pos"

    p_mid = bd.Pos(0.0, 0.0, Y_BOX_MID_Z0) * mid
    p_mid.label = "y_rail_mid_plate"

    p_neck_neg = place_in_yz(neck, -neck_web_c, 0.0, neck_mid_z)
    p_neck_pos = place_in_yz(neck, neck_web_c, 0.0, neck_mid_z)
    p_neck_neg.label, p_neck_pos.label = "y_rail_neck_web_neg", "y_rail_neck_web_pos"

    p_top = bd.Pos(0.0, 0.0, Y_TOP_FLANGE_Z0) * top
    p_top.label = "y_rail_top_flange"

    children = [p_bot, p_web_neg, p_web_pos, p_mid, p_neck_neg, p_neck_pos, p_top]

    # 11 internal torsion-box bulkheads
    for i, y in enumerate(Y_RAIL_BULKHEAD_YS):
        b = place_in_xz(bh, 0.0, y, box_mid_z)
        b.label = f"y_rail_bulkhead_{i + 1:02d}"
        children.append(b)

    # Front and rear T-profile end caps (flip X on left rail so belt ear always points outboard!)
    cap_rot = bd.Rot(0, 0, 180) * bd.Rot(90, 0, 0) if side == "left" else bd.Rot(90, 0, 0)
    for tag, y_end in (("front", -(Y_RAIL_HALF_LEN + T_STRUCT / 2.0)),
                       ("rear", Y_RAIL_HALF_LEN + T_STRUCT / 2.0)):
        c = bd.Pos(0.0, y_end, Y_BOX_BOT_Z) * cap_rot * cap
        c.label = f"y_rail_end_cap_{tag}"
        children.append(c)

    return bd.Compound(children=children, label=f"y_rail_{side}")


@model
def y_rail_right():
    """Standalone right-hand 2920 mm T-topped Y-rail torsion box sub-assembly."""
    return build_y_rail_beam("right")


@model
def base_frame():
    """Complete plasma-cut structural base frame, 6 legs, cross-beams, and twin Y-rails."""
    children = []

    # 1. Six interlocking box-column legs
    for side, sx in (("left", -1.0), ("right", 1.0)):
        for tag, ly in (("front", LEG_YS[0]), ("mid", LEG_YS[1]), ("rear", LEG_YS[2])):
            leg = bd.Pos(sx * Y_RAIL_X, ly, 0.0) * build_leg_assembly(f"leg_{side}_{tag}")
            children.append(leg)

    # 2. Twin T-topped Y-rail torsion box beams
    rail_l = bd.Pos(-Y_RAIL_X, 0.0, 0.0) * build_y_rail_beam("left")
    rail_r = bd.Pos(Y_RAIL_X, 0.0, 0.0) * build_y_rail_beam("right")
    children.extend([rail_l, rail_r])

    # 3. Lower longitudinal tie beams (4 spans: front/rear on left/right)
    tl_web = tie_beam_long_web().shape
    tl_flg = tie_beam_long_flange().shape
    tie_mid_z = TIE_Z0 + TIE_H / 2.0
    for side, sx in (("left", -1.0), ("right", 1.0)):
        for tag, y_mid in (("front", -660.0), ("rear", 660.0)):
            w = place_in_yz(tl_web, sx * Y_RAIL_X, y_mid, tie_mid_z)
            w.label = f"tie_long_web_{side}_{tag}"
            f = bd.Pos(sx * Y_RAIL_X, y_mid, TIE_Z0 + TIE_H) * bd.Rot(0, 0, 90) * tl_flg
            f.label = f"tie_long_flange_{side}_{tag}"
            children.extend([w, f])

    # 4. Lower transverse cross tie beams (3 spans at leg stations)
    tc_web = tie_beam_cross_web().shape
    tc_flg = tie_beam_cross_flange().shape
    for tag, ly in (("front", LEG_YS[0]), ("mid", LEG_YS[1]), ("rear", LEG_YS[2])):
        w = place_in_xz(tc_web, 0.0, ly, tie_mid_z)
        w.label = f"tie_cross_web_{tag}"
        f = bd.Pos(0.0, ly, TIE_Z0 + TIE_H) * tc_flg
        f.label = f"tie_cross_flange_{tag}"
        children.extend([w, f])

    # 5. Seven transverse water-table support cross-beams
    cb_leg = cross_beam_leg().shape
    cb_mid = cross_beam_mid().shape
    cross_mid_z = CROSS_Z0 + CROSS_H / 2.0
    for i, cy in enumerate(CROSS_YS):
        proto = cb_leg if cy in LEG_CROSS_YS else cb_mid
        cb = place_in_xz(proto, 0.0, cy, cross_mid_z)
        cb.label = f"cross_beam_{i + 1:02d}"
        children.append(cb)

    # 6. Diagonal knee gussets (6 transverse inboard + 8 longitudinal under Y-rails)
    gus = knee_gusset().shape
    leg_inboard_x = Y_RAIL_X - LEG_OUTER_W / 2.0  # 785.0 mm
    for tag, ly in (("front", LEG_YS[0]), ("mid", LEG_YS[1]), ("rear", LEG_YS[2])):
        # Left leg inboard gusset: vertical face at X = -785, horizontal extends +X toward 0
        gl = bd.Pos(-leg_inboard_x, ly, CROSS_Z0) * bd.Rot(90, 0, 0) * gus
        gl.label = f"gusset_inboard_left_{tag}"
        # Right leg inboard gusset: flip X so vertical face at X = +785, extends -X toward 0
        gr = bd.Pos(leg_inboard_x, ly, CROSS_Z0) * bd.Rot(0, 0, 180) * bd.Rot(90, 0, 0) * gus
        gr.label = f"gusset_inboard_right_{tag}"
        children.extend([gl, gr])

    # 8 Longitudinal knee gussets under Y-rails (at X = +/- Y_RAIL_X, Z top = 755)
    long_gus_specs = [
        ("front_pos", LEG_YS[0] + LEG_OUTER_W / 2.0, 1.0),
        ("mid_neg", LEG_YS[1] - LEG_OUTER_W / 2.0, -1.0),
        ("mid_pos", LEG_YS[1] + LEG_OUTER_W / 2.0, 1.0),
        ("rear_neg", LEG_YS[2] - LEG_OUTER_W / 2.0, -1.0),
    ]
    for side, sx in (("left", -1.0), ("right", 1.0)):
        for tag, y_face, dir_y in long_gus_specs:
            # Local +X -> +Y (dir_y=+1) or -Y (dir_y=-1); Local +Y -> +Z
            rot = (
                bd.Rot(0, 0, 90) * bd.Rot(90, 0, 0)
                if dir_y > 0
                else bd.Rot(0, 0, -90) * bd.Rot(90, 0, 0)
            )
            g = bd.Pos(sx * Y_RAIL_X, y_face, LEG_Z1) * rot * gus
            g.label = f"gusset_long_{side}_{tag}"
            children.append(g)

    # 7. Left-side Y-axis cable drag-chain tray (below carriage/motor envelope, Z = 700..748)
    tray_x = -(Y_RAIL_X + LEG_OUTER_W / 2.0 + 55.0)  # -920.0 mm (clear of -865 legs!)
    tray_z = 700.0
    t_flr = bd.Pos(tray_x, 0.0, tray_z) * y_cable_tray_floor().shape
    t_flr.label = "y_cable_tray_floor"
    t_wall = y_cable_tray_wall().shape
    tw_out = place_in_yz(t_wall, tray_x - 38.0, 0.0, tray_z + T_SHEET + 22.5)
    tw_in = place_in_yz(t_wall, tray_x + 38.0, 0.0, tray_z + T_SHEET + 22.5)
    tw_out.label, tw_in.label = "y_cable_tray_wall_out", "y_cable_tray_wall_in"
    children.extend([t_flr, tw_out, tw_in])

    brk = y_cable_tray_bracket().shape
    for i, ly in enumerate(LEG_YS):
        b = bd.Pos(-(Y_RAIL_X + LEG_OUTER_W / 2.0), ly, tray_z) * bd.Rot(90, 0, 0) * brk
        b.label = f"y_cable_tray_bracket_{i + 1}"
        children.append(b)

    # 8. Front-left operator control console bracket & panel (flush on 45-deg bevel)
    c_arm = console_arm_plate().shape
    for tag, ay in (("front", LEG_YS[0] - 35.0), ("rear", LEG_YS[0] + 35.0)):
        a = bd.Pos(-(Y_RAIL_X + LEG_OUTER_W / 2.0), ay, 700.0) * bd.Rot(90, 0, 0) * c_arm
        a.label = f"console_arm_{tag}"
        children.append(a)
    # Bevel midpoint on arm is (-205, -45) from (-865, 700) -> X = -1070, Z = 655
    c_face = (
        bd.Pos(-(Y_RAIL_X + LEG_OUTER_W / 2.0 + 205.0), LEG_YS[0], 655.0)
        * bd.Rot(0, -45, 0)
        * bd.Rot(0, 0, -90)
        * console_face_plate().shape
    )
    c_face.label = "console_face_plate"
    children.append(c_face)

    return bd.Compound(children=children, label="base_frame")


if __name__ == "__main__":
    base_frame()
    y_rail_right()
