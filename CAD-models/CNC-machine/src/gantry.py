"""Y-Axis Carriages & Gantry Risers, X-Gantry Torsion Box Beam, X-Cable Tray & X-Carriage.

100% flat plasma-cut mild steel plates (5 mm structural, 3 mm X-cable tray).
All roller tracks ride exclusively on smooth factory-rolled flat steel faces.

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
    COL_GANTRY,
    COL_RAIL_GUIDE,
    COL_TRAY,
    HOLE_M5,
    HOLE_M8,
    NEMA23_BOLT_PITCH,
    NEMA23_PILOT_D,
    T_SHEET,
    T_STRUCT,
    X_BEAM_BOT_Z1,
    X_BEAM_BULKHEAD_XS,
    X_BEAM_FLANGE_D,
    X_BEAM_HALF_LEN,
    X_BEAM_LEN,
    X_BEAM_TOP_Z0,
    X_BEAM_WEB_H,
    X_BEAM_WEB_INNER_HALF,
    X_BEAM_WEB_OUTER_HALF,
    X_BEAM_Z0,
    X_BELT_IDLER_DX,
    X_BELT_IDLER_Z,
    X_BELT_PULLEY_Z,
    X_BOT_BRG_Z,
    X_CAR_BOT_TIE_Z0,
    X_CAR_BOT_TIE_Z1,
    X_CAR_CHEEK_GAP,
    X_CAR_FRONT_Y0,
    X_CAR_FRONT_Y1,
    X_CAR_REAR_Y0,
    X_CAR_TOP_TIE_Z0,
    X_CAR_TOP_TIE_Z1,
    X_CAR_W,
    X_TB_BRG_DX,
    X_THRUST_BRG_DX,
    X_THRUST_BRG_DY,
    X_THRUST_SHELF_Z0,
    X_THRUST_SHELF_Z1,
    X_TOP_BRG_Z,
    Y_BELT_IDLER_DY,
    Y_BELT_IDLER_Z,
    Y_BELT_PULLEY_Z,
    Y_BOT_BRG_Z,
    Y_CAR_CHEEK_GAP,
    Y_CAR_HALF_LEN,
    Y_CAR_IN_INNER,
    Y_CAR_IN_OUTER,
    Y_CAR_IN_Z0,
    Y_CAR_OUT_INNER,
    Y_CAR_OUT_OUTER,
    Y_CAR_OUT_Z0,
    Y_CAR_TOP_BRIDGE_Z0,
    Y_CAR_TOP_BRIDGE_Z1,
    Y_CAR_Y_OFFSET,
    Y_RAIL_X,
    Y_RISER_TOP_Z,
    Y_SIDE_BRG_DX,
    Y_SIDE_BRG_DY,
    Y_SIDE_SHELF_Z0,
    Y_SIDE_SHELF_Z1,
    Y_TB_BRG_DY,
    Y_TOP_BRG_Z,
    Z_SPINE_WEB_OUTER_HALF,
)

# Shared gantry tab / slot datums
Y_RISER_WEB_DY = 56.0     # Inside X-beam +/-70 flange with 11.4 mm margin
X_WEB_TAB_XS = (-600.0, -400.0, -200.0, 0.0, 200.0, 400.0, 600.0)
X_TAB_LEN = 40.0
X_BH_Z = 1095.0           # Bulkhead tab & lightening window Z (well above thrust roller Z=1048)

# X-carriage cheek vertical envelope (7.9 mm solid margin past tie slots at 985.5 and 1164.5)
X_CAR_PLATE_Z0 = 975.0
X_CAR_PLATE_Z1 = 1175.0
X_CAR_PLATE_H = X_CAR_PLATE_Z1 - X_CAR_PLATE_Z0   # 200.0 mm
X_CAR_PLATE_MID_Z = (X_CAR_PLATE_Z0 + X_CAR_PLATE_Z1) / 2.0  # 1075.0 mm

# Z-spine interlocking tab Z stations on x_car_front_plate
Z_SPINE_TAB_Z_LOW = 1013.0   # 26 mm tall (1000..1026 -> >11.9 mm clear of tie & shelf!)
Z_SPINE_TAB_H_LOW = 26.0
Z_SPINE_TAB_Z_HIGH = 1100.0  # 40 mm tall (1080..1120 -> >37 mm clear of shelf & top tie!)
Z_SPINE_TAB_H_HIGH = 40.0


# ===========================================================================
# 1. Y-Axis Carriage & Gantry Riser plates (5 mm mild steel, identical L & R!)
# ===========================================================================

@model
def y_car_outboard_cheek():
    """Outboard Y-carriage cheek & swept-back gantry riser end-plate (5 mm steel).

    Lower roller base is centered at Y = Y_CAR_Y_OFFSET (-80 mm, spanning -250..+90)
    while the upper riser cradles the X-gantry beam centered at Y = 0 (-88..+88),
    placing the plasma torch cleanly inside the roller wheelbase!
    Same flat 2D profile cuts for both left & right (flipped face-down for left).
    """
    s_w = tab_slot_dim(T_STRUCT)
    half_bp = NEMA23_BOLT_PITCH / 2.0  # 23.57 mm
    y0 = Y_CAR_Y_OFFSET                # -80.0 mm
    y_min = y0 - Y_CAR_HALF_LEN        # -250.0 mm
    y_max = y0 + Y_CAR_HALF_LEN        # +90.0 mm

    # Swept-back industrial gantry riser silhouette (CCW, local X = Y, local Y = Z)
    pts = [
        (y_min, Y_CAR_OUT_Z0),         # (-250, 765)
        (y_max, Y_CAR_OUT_Z0),         # (+90, 765)
        (y_max, Y_CAR_TOP_BRIDGE_Z1),  # (+90, 927)
        (88.0, X_BEAM_Z0),             # (+88, 1015) — crisp near-vertical rear spine
        (88.0, Y_RISER_TOP_Z),         # (+88, 1145)
        (-88.0, Y_RISER_TOP_Z),        # (-88, 1145)
        (-88.0, X_BEAM_Z0),            # (-88, 1015) — sweeping forward brace to (-250, 927)
        (y_min, Y_CAR_TOP_BRIDGE_Z1),
    ]
    holes = [
        # 4 Top/Bottom rail roller axles (608-2RS, M8, centered on y0 = -80)
        (y0 - Y_TB_BRG_DY, Y_TOP_BRG_Z, HOLE_M8),
        (y0 + Y_TB_BRG_DY, Y_TOP_BRG_Z, HOLE_M8),
        (y0 - Y_TB_BRG_DY, Y_BOT_BRG_Z, HOLE_M8),
        (y0 + Y_TB_BRG_DY, Y_BOT_BRG_Z, HOLE_M8),
        # NEMA 23 Y-axis stepper motor (pilot + 4 M5 bolt holes at y0 = -80)
        (y0, Y_BELT_PULLEY_Z, NEMA23_PILOT_D),
        (y0 - half_bp, Y_BELT_PULLEY_Z - half_bp, HOLE_M5),
        (y0 + half_bp, Y_BELT_PULLEY_Z - half_bp, HOLE_M5),
        (y0 - half_bp, Y_BELT_PULLEY_Z + half_bp, HOLE_M5),
        (y0 + half_bp, Y_BELT_PULLEY_Z + half_bp, HOLE_M5),
        # 2 Omega belt idler axles (M8)
        (y0 - Y_BELT_IDLER_DY, Y_BELT_IDLER_Z, HOLE_M8),
        (y0 + Y_BELT_IDLER_DY, Y_BELT_IDLER_Z, HOLE_M8),
        # Center weight-relief / wire-pass hole inside X-gantry cavity (Y=0)
        (0.0, 1075.0, 42.0),
    ]
    riser_mid_z = (Y_CAR_TOP_BRIDGE_Z1 + X_BEAM_Z0) / 2.0  # 971.0 mm
    web_c = X_BEAM_WEB_OUTER_HALF - T_STRUCT / 2.0         # 37.5 mm
    slots = [
        # Side-roller shelf tab slot (centered at y0 = -80)
        (y0, Y_SIDE_SHELF_Z0 + T_STRUCT / 2.0, tab_slot_dim(100.0), s_w, 0.0),
        # Top bridge cap plate tab slot (centered at y0 = -80)
        (y0, Y_CAR_TOP_BRIDGE_Z0 + T_STRUCT / 2.0, tab_slot_dim(120.0), s_w, 0.0),
        # Front & rear riser web slots (under X-beam at Y = +/-56, Z = 971)
        (-Y_RISER_WEB_DY, riser_mid_z, s_w, tab_slot_dim(40.0), 0.0),
        (Y_RISER_WEB_DY, riser_mid_z, s_w, tab_slot_dim(40.0), 0.0),
        # X-gantry torsion-box end-tab interlocking slots (centered at Y = 0!)
        (0.0, X_BEAM_Z0 + T_STRUCT / 2.0, tab_slot_dim(40.0), s_w, 0.0),
        (0.0, X_BEAM_TOP_Z0 + T_STRUCT / 2.0, tab_slot_dim(40.0), s_w, 0.0),
        (-web_c, 1075.0, s_w, tab_slot_dim(40.0), 0.0),
        (web_c, 1075.0, s_w, tab_slot_dim(40.0), 0.0),
    ]
    part = make_polygon_plate(pts, T_STRUCT, holes=holes, slots=slots, center_z=True)
    return finish_plate(part, "y_car_outboard_cheek", COL_GANTRY)


@model
def y_car_inboard_cheek():
    """Inboard Y-carriage cheek & swept-back gantry support pier (Z = 860..1015)."""
    s_w = tab_slot_dim(T_STRUCT)
    y0 = Y_CAR_Y_OFFSET
    y_min = y0 - Y_CAR_HALF_LEN  # -250.0 mm
    y_max = y0 + Y_CAR_HALF_LEN  # +90.0 mm
    pts = [
        (y_min, Y_CAR_IN_Z0),          # (-250, 860)
        (y_max, Y_CAR_IN_Z0),          # (+90, 860)
        (y_max, Y_CAR_TOP_BRIDGE_Z1),  # (+90, 927)
        (80.0, X_BEAM_Z0),             # (+80, 1015)
        (20.0, X_BEAM_Z0),
        (20.0, X_BEAM_Z0 + T_STRUCT),  # Top interlocking tab into X-beam at Y=0!
        (-20.0, X_BEAM_Z0 + T_STRUCT),
        (-20.0, X_BEAM_Z0),
        (-80.0, X_BEAM_Z0),
        (y_min, Y_CAR_TOP_BRIDGE_Z1),
    ]
    holes = [
        (y0 - Y_TB_BRG_DY, Y_TOP_BRG_Z, HOLE_M8),
        (y0 + Y_TB_BRG_DY, Y_TOP_BRG_Z, HOLE_M8),
        (y0 - Y_TB_BRG_DY, Y_BOT_BRG_Z, HOLE_M8),
        (y0 + Y_TB_BRG_DY, Y_BOT_BRG_Z, HOLE_M8),
        (0.0, 971.0, 34.0),
    ]
    riser_mid_z = (Y_CAR_TOP_BRIDGE_Z1 + X_BEAM_Z0) / 2.0  # 971.0 mm
    slots = [
        (y0, Y_SIDE_SHELF_Z0 + T_STRUCT / 2.0, tab_slot_dim(100.0), s_w, 0.0),
        (y0, Y_CAR_TOP_BRIDGE_Z0 + T_STRUCT / 2.0, tab_slot_dim(120.0), s_w, 0.0),
        (-Y_RISER_WEB_DY, riser_mid_z, s_w, tab_slot_dim(40.0), 0.0),
        (Y_RISER_WEB_DY, riser_mid_z, s_w, tab_slot_dim(40.0), 0.0),
    ]
    part = make_polygon_plate(pts, T_STRUCT, holes=holes, slots=slots, center_z=True)
    return finish_plate(part, "y_car_inboard_cheek", COL_GANTRY)


@model
def y_car_side_shelf():
    """37 x 200 x 5 mm horizontal side-roller mounting shelf plate (1 mm clear of rail neck).

    Local X in -18.5..+18.5 (maps to rail offset +21..+58 mm when placed at +39.5 mm).
    Outer tab on +X edge (+18.5..+23.5) enters cheek plate slot.
    """
    # Hole at rail offset +31 mm -> local x = 31.0 - 39.5 = -8.5 mm (10 mm from inner edge -18.5 -> 5.75 mm web!)
    shelf_w = Y_CAR_CHEEK_GAP - 21.0  # 58 - 21 = 37.0 mm
    hole_lx = Y_SIDE_BRG_DX - (21.0 + shelf_w / 2.0)  # 31.0 - 39.5 = -8.5 mm
    holes = [
        (hole_lx, -Y_SIDE_BRG_DY, HOLE_M8),
        (hole_lx, Y_SIDE_BRG_DY, HOLE_M8),
    ]
    part = make_flat_plate(
        shelf_w, 200.0, T_STRUCT,
        tabs_right=[(0.0, 100.0, T_STRUCT)],
        holes=holes,
    )
    return finish_plate(part, "y_car_side_shelf", COL_GANTRY)


@model
def y_car_top_bridge():
    """116 x 320 x 5 mm horizontal bridge cap tying Y-carriage cheeks above top rollers.

    Centered at Y = Y_CAR_Y_OFFSET (-80 mm -> spans -240..+80 mm), with riser web
    slots at world Y = +/-56 mm (local Y = +24 and +136 mm -> >= 21 mm margin!).
    """
    span_x = 2.0 * Y_CAR_CHEEK_GAP  # 116.0 mm
    s_w = tab_slot_dim(T_STRUCT)
    slots = [
        (0.0, -Y_RISER_WEB_DY - Y_CAR_Y_OFFSET, tab_slot_dim(60.0), s_w, 0.0),
        (0.0, Y_RISER_WEB_DY - Y_CAR_Y_OFFSET, tab_slot_dim(60.0), s_w, 0.0),
    ]
    part = make_flat_plate(
        span_x, 320.0, T_STRUCT,
        tabs_left=[(0.0, 120.0, T_STRUCT)],
        tabs_right=[(0.0, 120.0, T_STRUCT)],
        slots=slots,
        cutouts=[(0.0, -55.0, 60.0, 70.0, 10.0)],
    )
    return finish_plate(part, "y_car_top_bridge", COL_GANTRY)


@model
def y_car_riser_web():
    """116 x 88 x 5 mm vertical gantry-riser pedestal web (Z = 927..1015)."""
    span_x = 2.0 * Y_CAR_CHEEK_GAP  # 116.0 mm
    h = X_BEAM_Z0 - Y_CAR_TOP_BRIDGE_Z1  # 1015 - 927 = 88.0 mm
    part = make_flat_plate(
        span_x, h, T_STRUCT,
        tabs_left=[(0.0, 40.0, T_STRUCT)],
        tabs_right=[(0.0, 40.0, T_STRUCT)],
        tabs_bot=[(0.0, 60.0, T_STRUCT)],
        tabs_top=[(0.0, 40.0, T_STRUCT)],
        holes=[(0.0, 0.0, 34.0)],
        center_z=True,
    )
    return finish_plate(part, "y_car_riser_web", COL_GANTRY)


# ===========================================================================
# 2. X-Axis Gantry Torsion-Box Beam plates (5 mm mild steel, 1766 mm span)
# ===========================================================================

@model
def x_beam_bot_plate():
    """1766 x 140 x 5 mm X-gantry bottom guide flange (rolled underside roller track!)."""
    s_w = tab_slot_dim(T_STRUCT)
    s_l = tab_slot_dim(X_TAB_LEN)
    web_c = X_BEAM_WEB_OUTER_HALF - T_STRUCT / 2.0  # 37.5 mm

    slots = []
    # Front & rear box web tab slots (7 stations each)
    for x in X_WEB_TAB_XS:
        slots.append((x, -web_c, s_l, s_w, 0.0))
        slots.append((x, web_c, s_l, s_w, 0.0))

    # Gantry pedestal locking slots at Left & Right Y-carriages!
    inboard_x = (Y_CAR_IN_INNER + Y_CAR_IN_OUTER) / 2.0  # 764.5 mm
    for sx in (-1.0, 1.0):
        # Slot for y_car_inboard_cheek top tab (at X = +/-764.5, Y = 0)
        slots.append((sx * inboard_x, 0.0, s_w, tab_slot_dim(40.0), 0.0))
        # Slots for y_car_riser_web top tabs (at X = +/-825, Y = +/-56)
        slots.append((sx * Y_RAIL_X, -Y_RISER_WEB_DY, tab_slot_dim(40.0), s_w, 0.0))
        slots.append((sx * Y_RAIL_X, Y_RISER_WEB_DY, tab_slot_dim(40.0), s_w, 0.0))

    part = make_flat_plate(
        X_BEAM_LEN, X_BEAM_FLANGE_D, T_STRUCT,
        tabs_left=[(0.0, 40.0, T_STRUCT)],
        tabs_right=[(0.0, 40.0, T_STRUCT)],
        slots=slots,
    )
    return finish_plate(part, "x_beam_bot_plate", COL_RAIL_GUIDE, roughness=0.25, metalness=0.88)


@model
def x_beam_top_plate():
    """1766 x 140 x 5 mm X-gantry top guide flange (rolled top roller track!)."""
    s_w = tab_slot_dim(T_STRUCT)
    s_l = tab_slot_dim(X_TAB_LEN)
    web_c = X_BEAM_WEB_OUTER_HALF - T_STRUCT / 2.0  # 37.5 mm
    slots = []
    for x in X_WEB_TAB_XS:
        slots.append((x, -web_c, s_l, s_w, 0.0))
        slots.append((x, web_c, s_l, s_w, 0.0))
    part = make_flat_plate(
        X_BEAM_LEN, X_BEAM_FLANGE_D, T_STRUCT,
        tabs_left=[(0.0, 40.0, T_STRUCT)],
        tabs_right=[(0.0, 40.0, T_STRUCT)],
        slots=slots,
    )
    return finish_plate(part, "x_beam_top_plate", COL_RAIL_GUIDE, roughness=0.25, metalness=0.88)


@model
def x_beam_web():
    """1766 x 110 x 5 mm X-gantry vertical web (smooth lower thrust-roller track!)."""
    s_w = tab_slot_dim(T_STRUCT)
    mid_z = X_BEAM_BOT_Z1 + X_BEAM_WEB_H / 2.0  # 1075.0 mm
    bh_ly = X_BH_Z - mid_z  # +20.0 mm (well above thrust roller at Z=1048 -> local y = -27!)

    tabs_tb = [(x, X_TAB_LEN, T_STRUCT) for x in X_WEB_TAB_XS]
    tabs_lr = [(0.0, 40.0, T_STRUCT)]
    slots = [(x, bh_ly, s_w, tab_slot_dim(36.0), 0.0) for x in X_BEAM_BULKHEAD_XS]
    # Lightening holes & belt anchor bolt holes in upper band (Z=1095) — thrust track stays solid!
    holes = [(x, bh_ly, 34.0) for x in X_WEB_TAB_XS] + [
        (-745.0, bh_ly, HOLE_M8),
        (745.0, bh_ly, HOLE_M8),
    ]
    part = make_flat_plate(
        X_BEAM_LEN, X_BEAM_WEB_H, T_STRUCT,
        tabs_top=tabs_tb,
        tabs_bot=tabs_tb,
        tabs_left=tabs_lr,
        tabs_right=tabs_lr,
        slots=slots,
        holes=holes,
        center_z=True,
    )
    return finish_plate(part, "x_beam_web", COL_GANTRY)


@model
def x_beam_bulkhead():
    """70 x 110 x 5 mm internal torsion-box diaphragm for X-gantry beam."""
    inner_d = 2.0 * X_BEAM_WEB_INNER_HALF  # 70.0 mm
    mid_z = X_BEAM_BOT_Z1 + X_BEAM_WEB_H / 2.0  # 1075.0 mm
    bh_ly = X_BH_Z - mid_z  # +20.0 mm
    part = make_flat_plate(
        inner_d, X_BEAM_WEB_H, T_STRUCT,
        tabs_left=[(bh_ly, 36.0, T_STRUCT)],
        tabs_right=[(bh_ly, 36.0, T_STRUCT)],
        holes=[(0.0, -10.0, 28.0)],
        center_z=True,
    )
    return finish_plate(part, "x_beam_bulkhead", COL_GANTRY)


# ===========================================================================
# 3. X-Axis Belt Anchor Brackets & Rear X-Cable Drag-Chain Tray
# ===========================================================================

@model
def x_belt_anchor_bracket():
    """60 x 55 x 5 mm plasma-cut X-belt clamp & tensioner ear bolted to rear gantry web."""
    # Stands in YZ at X = +/-745, Y = +40..+95? Keep within Y = +40..+70 (inside rear cheek +75!)
    # Wait: make it 55 mm tall (Z=1068..1123) x 32 mm deep? Wait: DFM min length is 50 mm, width >= 10!
    # 30 mm deep (Y = +40..+70, clears rear cheek at +75!) x 58 mm tall (Z = 1066..1124)!
    part = make_flat_plate(
        30.0, 58.0, T_STRUCT,
        holes=[(3.0, -10.0, HOLE_M8), (3.0, 10.0, HOLE_M8)],
        center_z=True,
    )
    return finish_plate(part, "x_belt_anchor_bracket", COL_TRAY)


@model
def x_cable_tray_bracket():
    """150 x 80 x 5 mm rear cantilever bracket holding X-axis drag-chain tray behind X-motor."""
    # Attaches to rear edge of y_car_outboard_cheek (Y = +88, Z = 1020..1100) and reaches to Y = +238
    pts = [
        (0.0, 0.0),
        (150.0, 0.0),
        (150.0, -24.0),
        (24.0, -80.0),
        (0.0, -80.0),
    ]
    part = make_polygon_plate(pts, T_STRUCT, holes=[(45.0, -32.0, 24.0)], center_z=True)
    return finish_plate(part, "x_cable_tray_bracket", COL_TRAY)


@model
def x_cable_tray_floor():
    """1766 x 70 x 3 mm rear X-axis drag-chain support tray floor (Y = +168..+238, Z = 1100)."""
    s_w = tab_slot_dim(T_SHEET)
    s_l = tab_slot_dim(30.0)
    xs = (-700.0, -420.0, -140.0, 140.0, 420.0, 700.0)
    slots = [(x, -28.0, s_l, s_w, 0.0) for x in xs] + [(x, 28.0, s_l, s_w, 0.0) for x in xs]
    part = make_flat_plate(X_BEAM_LEN, 70.0, T_SHEET, slots=slots)
    return finish_plate(part, "x_cable_tray_floor", COL_TRAY)


@model
def x_cable_tray_wall():
    """1766 x 35 x 3 mm rear X-axis drag-chain tray side lip wall."""
    xs = (-700.0, -420.0, -140.0, 140.0, 420.0, 700.0)
    tabs_bot = [(x, 30.0, T_SHEET) for x in xs]
    part = make_flat_plate(X_BEAM_LEN, 35.0, T_SHEET, tabs_bot=tabs_bot, center_z=True)
    return finish_plate(part, "x_cable_tray_wall", COL_TRAY)


# ===========================================================================
# 4. X-Axis Carriage Housing plates (5 mm mild steel, centered at X=0, Y=0)
# ===========================================================================

@model
def x_car_front_plate():
    """220 x 200 x 5 mm X-carriage front plate carrying rollers & Z-spine interlocking slots."""
    s_w = tab_slot_dim(T_STRUCT)
    mid_z = X_CAR_PLATE_MID_Z  # 1075.0 mm
    spine_web_c = Z_SPINE_WEB_OUTER_HALF - T_STRUCT / 2.0  # 32.5 mm

    holes = [
        (-X_TB_BRG_DX, X_TOP_BRG_Z - mid_z, HOLE_M8),
        (X_TB_BRG_DX, X_TOP_BRG_Z - mid_z, HOLE_M8),
        (-X_TB_BRG_DX, X_BOT_BRG_Z - mid_z, HOLE_M8),
        (X_TB_BRG_DX, X_BOT_BRG_Z - mid_z, HOLE_M8),
    ]
    slots = [
        # Top & bottom tie-plate slots
        (0.0, (X_CAR_TOP_TIE_Z0 + T_STRUCT / 2.0) - mid_z, tab_slot_dim(120.0), s_w, 0.0),
        (0.0, (X_CAR_BOT_TIE_Z0 + T_STRUCT / 2.0) - mid_z, tab_slot_dim(120.0), s_w, 0.0),
        # Front thrust-roller shelf slot
        (0.0, (X_THRUST_SHELF_Z0 + T_STRUCT / 2.0) - mid_z, tab_slot_dim(100.0), s_w, 0.0),
        # Z-axis spine vertical interlocking tab slots (upper & lower pairs)
        (-spine_web_c, Z_SPINE_TAB_Z_LOW - mid_z, s_w, tab_slot_dim(Z_SPINE_TAB_H_LOW), 0.0),
        (spine_web_c, Z_SPINE_TAB_Z_LOW - mid_z, s_w, tab_slot_dim(Z_SPINE_TAB_H_LOW), 0.0),
        (-spine_web_c, Z_SPINE_TAB_Z_HIGH - mid_z, s_w, tab_slot_dim(Z_SPINE_TAB_H_HIGH), 0.0),
        (spine_web_c, Z_SPINE_TAB_Z_HIGH - mid_z, s_w, tab_slot_dim(Z_SPINE_TAB_H_HIGH), 0.0),
    ]
    part = make_flat_plate(
        X_CAR_W, X_CAR_PLATE_H, T_STRUCT,
        corner_r=10.0,
        holes=holes,
        slots=slots,
        center_z=True,
    )
    return finish_plate(part, "x_car_front_plate", COL_GANTRY)


@model
def x_car_rear_plate():
    """220 x 200 x 5 mm X-carriage rear plate carrying rollers, NEMA 23 X-motor & belt idlers."""
    s_w = tab_slot_dim(T_STRUCT)
    mid_z = X_CAR_PLATE_MID_Z  # 1075.0 mm
    half_bp = NEMA23_BOLT_PITCH / 2.0  # 23.57 mm
    pulley_ly = X_BELT_PULLEY_Z - mid_z  # +31.0 mm
    idler_ly = X_BELT_IDLER_Z - mid_z    # +9.0 mm

    holes = [
        # 4 Top/Bottom gantry roller axles (M8)
        (-X_TB_BRG_DX, X_TOP_BRG_Z - mid_z, HOLE_M8),
        (X_TB_BRG_DX, X_TOP_BRG_Z - mid_z, HOLE_M8),
        (-X_TB_BRG_DX, X_BOT_BRG_Z - mid_z, HOLE_M8),
        (X_TB_BRG_DX, X_BOT_BRG_Z - mid_z, HOLE_M8),
        # NEMA 23 X-axis stepper motor
        (0.0, pulley_ly, NEMA23_PILOT_D),
        (-half_bp, pulley_ly - half_bp, HOLE_M5),
        (half_bp, pulley_ly - half_bp, HOLE_M5),
        (-half_bp, pulley_ly + half_bp, HOLE_M5),
        (half_bp, pulley_ly + half_bp, HOLE_M5),
        # 2 Omega belt idlers
        (-X_BELT_IDLER_DX, idler_ly, HOLE_M8),
        (X_BELT_IDLER_DX, idler_ly, HOLE_M8),
    ]
    slots = [
        (0.0, (X_CAR_TOP_TIE_Z0 + T_STRUCT / 2.0) - mid_z, tab_slot_dim(120.0), s_w, 0.0),
        (0.0, (X_CAR_BOT_TIE_Z0 + T_STRUCT / 2.0) - mid_z, tab_slot_dim(120.0), s_w, 0.0),
        (0.0, (X_THRUST_SHELF_Z0 + T_STRUCT / 2.0) - mid_z, tab_slot_dim(100.0), s_w, 0.0),
    ]
    part = make_flat_plate(
        X_CAR_W, X_CAR_PLATE_H, T_STRUCT,
        corner_r=10.0,
        holes=holes,
        slots=slots,
        center_z=True,
    )
    return finish_plate(part, "x_car_rear_plate", COL_GANTRY)


@model
def x_car_tie_plate():
    """220 x 150 x 5 mm top & bottom tie plate binding front & rear X-carriage plates."""
    depth_y = 2.0 * X_CAR_CHEEK_GAP  # 150.0 mm (Y = -75..+75)
    part = make_flat_plate(
        X_CAR_W, depth_y, T_STRUCT,
        tabs_top=[(0.0, 120.0, T_STRUCT)],
        tabs_bot=[(0.0, 120.0, T_STRUCT)],
        cutouts=[(0.0, 0.0, 96.0, 76.0, 14.0)],
    )
    return finish_plate(part, "x_car_tie_plate", COL_GANTRY)


@model
def x_car_thrust_shelf():
    """190 x 34 x 5 mm horizontal shelf plate carrying lateral thrust rollers on X-gantry webs.

    Local Y in -17..+17 (maps to |Y| = 41..75 mm -> 1 mm air gap to gantry web at |Y|=40).
    Outer tab on +Y edge enters rear/front carriage plate slot.
    """
    shelf_d = X_CAR_CHEEK_GAP - 41.0  # 75 - 41 = 34.0 mm
    # Hole at |Y| = 51 mm -> local y = 51 - (41 + 17) = -7.0 mm (10 mm from inner edge -> 5.75 mm web!)
    hole_ly = X_THRUST_BRG_DY - (41.0 + shelf_d / 2.0)  # 51.0 - 58.0 = -7.0 mm
    holes = [
        (-X_THRUST_BRG_DX, hole_ly, HOLE_M8),
        (X_THRUST_BRG_DX, hole_ly, HOLE_M8),
    ]
    part = make_flat_plate(
        190.0, shelf_d, T_STRUCT,
        tabs_top=[(0.0, 100.0, T_STRUCT)],
        holes=holes,
    )
    return finish_plate(part, "x_car_thrust_shelf", COL_GANTRY)


# ===========================================================================
# Sub-assemblies: Y-Gantry Bridge (moves along Y) & X-Carriage (moves along X)
# ===========================================================================

def build_y_carriage(side: str):
    """Build one Y-carriage & swept-back gantry riser at X = +/- Y_RAIL_X, X-beam centered at Y=0.

    Left carriage is the exact face-down flip (mirror across YZ) of the right carriage —
    100% identical flat plasma-cut DXF profiles!
    """
    out_ck = y_car_outboard_cheek().shape
    in_ck = y_car_inboard_cheek().shape
    shelf = y_car_side_shelf().shape
    bridge = y_car_top_bridge().shape
    rweb = y_car_riser_web().shape

    sx = 1.0 if side == "right" else -1.0
    out_x = sx * (Y_CAR_CHEEK_GAP + T_STRUCT / 2.0)
    in_x = -sx * (Y_CAR_CHEEK_GAP + T_STRUCT / 2.0)

    # Note: place_in_yz maps local +X -> +Y, local +Y -> +Z, local +Z -> +X.
    # For both left and right sides, local +X stays +Y (swept-back stays aft!),
    # only X position flips across rail centerline!
    p_out = place_in_yz(out_ck, out_x, 0.0, 0.0)
    p_in = place_in_yz(in_ck, in_x, 0.0, 0.0)
    p_out.label, p_in.label = "y_car_outboard_cheek", "y_car_inboard_cheek"

    shelf_mid_x = 21.0 + (Y_CAR_CHEEK_GAP - 21.0) / 2.0  # 39.5 mm
    p_sh_pos = bd.Pos(shelf_mid_x, Y_CAR_Y_OFFSET, Y_SIDE_SHELF_Z0) * shelf
    p_sh_neg = bd.Pos(-shelf_mid_x, Y_CAR_Y_OFFSET, Y_SIDE_SHELF_Z0) * bd.Rot(0, 0, 180) * shelf
    if side == "right":
        p_sh_pos.label, p_sh_neg.label = "y_car_side_shelf_out", "y_car_side_shelf_in"
    else:
        p_sh_neg.label, p_sh_pos.label = "y_car_side_shelf_out", "y_car_side_shelf_in"

    p_br = bd.Pos(0.0, Y_CAR_Y_OFFSET, Y_CAR_TOP_BRIDGE_Z0) * bridge
    p_br.label = "y_car_top_bridge"

    riser_mid_z = (Y_CAR_TOP_BRIDGE_Z1 + X_BEAM_Z0) / 2.0  # 971.0 mm
    p_rw_f = place_in_xz(rweb, 0.0, -Y_RISER_WEB_DY, riser_mid_z)
    p_rw_r = place_in_xz(rweb, 0.0, Y_RISER_WEB_DY, riser_mid_z)
    p_rw_f.label, p_rw_r.label = "y_car_riser_web_front", "y_car_riser_web_rear"

    comp = bd.Compound(
        children=[p_out, p_in, p_sh_pos, p_sh_neg, p_br, p_rw_f, p_rw_r],
        label=f"y_carriage_{side}",
    )
    return bd.Pos(sx * Y_RAIL_X, 0.0, 0.0) * comp


@model
def gantry_bridge():
    """Complete moving Y-gantry bridge structure (twin Y-carriages + X-gantry box + X-tray)."""
    children = [
        build_y_carriage("left"),
        build_y_carriage("right"),
    ]

    # X-gantry torsion-box beam (X = -883..+883, Z = 1015..1135)
    xb_bot = bd.Pos(0.0, 0.0, X_BEAM_Z0) * x_beam_bot_plate().shape
    xb_top = bd.Pos(0.0, 0.0, X_BEAM_TOP_Z0) * x_beam_top_plate().shape
    xb_bot.label, xb_top.label = "x_beam_bot_plate", "x_beam_top_plate"

    web = x_beam_web().shape
    web_c = X_BEAM_WEB_OUTER_HALF - T_STRUCT / 2.0  # 37.5 mm
    web_mid_z = X_BEAM_BOT_Z1 + X_BEAM_WEB_H / 2.0  # 1075.0 mm
    xb_wf = place_in_xz(web, 0.0, -web_c, web_mid_z)
    xb_wr = place_in_xz(web, 0.0, web_c, web_mid_z)
    xb_wf.label, xb_wr.label = "x_beam_web_front", "x_beam_web_rear"
    children.extend([xb_bot, xb_top, xb_wf, xb_wr])

    # 8 internal torsion-box bulkheads
    bh = x_beam_bulkhead().shape
    for i, x in enumerate(X_BEAM_BULKHEAD_XS):
        b = place_in_yz(bh, x, 0.0, web_mid_z)
        b.label = f"x_beam_bulkhead_{i + 1:02d}"
        children.append(b)

    # X-axis belt anchor brackets at X = +/-745 (on rear gantry web, clear of X-carriage)
    b_anc = x_belt_anchor_bracket().shape
    for tag, sx in (("left", -1.0), ("right", 1.0)):
        a = place_in_yz(b_anc, sx * 745.0, X_BEAM_WEB_OUTER_HALF + 15.0, X_BH_Z)
        a.label = f"x_belt_anchor_{tag}"
        children.append(a)

    # Rear X-axis cable drag-chain tray (Y = +168..+238, Z = 1100..1138, behind X-motor!)
    tray_brk = x_cable_tray_bracket().shape
    for tag, sx in (("left", -1.0), ("right", 1.0)):
        tb = (
            bd.Pos(sx * (Y_CAR_OUT_INNER + T_STRUCT / 2.0), 88.0, 1100.0)
            * bd.Rot(0, 0, 90)
            * bd.Rot(90, 0, 0)
            * tray_brk
        )
        tb.label = f"x_cable_tray_bracket_{tag}"
        children.append(tb)

    tray_y_mid = 203.0  # spans Y = +168 .. +238 (12 mm clear behind NEMA 23 X-motor at +156!)
    tf = bd.Pos(0.0, tray_y_mid, 1100.0) * x_cable_tray_floor().shape
    tf.label = "x_cable_tray_floor"
    tw = x_cable_tray_wall().shape
    tw_f = place_in_xz(tw, 0.0, tray_y_mid - 28.0, 1100.0 + T_SHEET + 17.5)
    tw_r = place_in_xz(tw, 0.0, tray_y_mid + 28.0, 1100.0 + T_SHEET + 17.5)
    tw_f.label, tw_r.label = "x_cable_tray_wall_front", "x_cable_tray_wall_rear"
    children.extend([tf, tw_f, tw_r])

    return bd.Compound(children=children, label="gantry_bridge")


@model
def x_carriage_frame():
    """Complete plasma-cut X-axis carriage housing (wraps X-gantry beam at X=0, Y=0)."""
    front = place_in_xz(
        x_car_front_plate().shape, 0.0, X_CAR_FRONT_Y0 + T_STRUCT / 2.0, X_CAR_PLATE_MID_Z
    )
    rear = place_in_xz(
        x_car_rear_plate().shape, 0.0, X_CAR_REAR_Y0 + T_STRUCT / 2.0, X_CAR_PLATE_MID_Z
    )
    front.label, rear.label = "x_car_front_plate", "x_car_rear_plate"

    tie = x_car_tie_plate().shape
    top_tie = bd.Pos(0.0, 0.0, X_CAR_TOP_TIE_Z0) * tie
    bot_tie = bd.Pos(0.0, 0.0, X_CAR_BOT_TIE_Z0) * tie
    top_tie.label, bot_tie.label = "x_car_top_tie", "x_car_bot_tie"

    shelf = x_car_thrust_shelf().shape
    shelf_mid_y = 41.0 + (X_CAR_CHEEK_GAP - 41.0) / 2.0  # 58.0 mm
    sh_rear = bd.Pos(0.0, shelf_mid_y, X_THRUST_SHELF_Z0) * shelf
    sh_front = bd.Pos(0.0, -shelf_mid_y, X_THRUST_SHELF_Z0) * bd.Rot(0, 0, 180) * shelf
    sh_rear.label, sh_front.label = "x_car_thrust_shelf_rear", "x_car_thrust_shelf_front"

    return bd.Compound(
        children=[front, rear, top_tie, bot_tie, sh_front, sh_rear],
        label="x_carriage_frame",
    )


@model
def gantry_preview():
    """Combined gantry bridge + X-carriage preview for verification."""
    return bd.Compound(
        children=[gantry_bridge().shape, x_carriage_frame().shape],
        label="gantry_preview",
    )


if __name__ == "__main__":
    gantry_bridge()
    x_carriage_frame()
    gantry_preview()
