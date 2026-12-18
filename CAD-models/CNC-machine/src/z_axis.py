"""Z-Axis Powered Slide Spine, Moving Z-Carriage, and Floating Plasma Torch Head (IHS).

100% flat 5 mm mild steel plates cuttable on a 2D CNC plasma cutting machine.
All Z-axis rollers ride on smooth factory-rolled flat steel plate faces.

Check: cad model dfm "$ID" --process sheet --material mild_steel --thickness 5 --kerf 1.5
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
    COL_Z_HEAD,
    FLOAT_H,
    FLOAT_PLATE_Y0,
    FLOAT_PLATE_Y1,
    FLOAT_W,
    HOLE_M5,
    HOLE_M8,
    NEMA23_BOLT_PITCH,
    NEMA23_PILOT_D,
    T_STRUCT,
    TORCH_BODY_D,
    TORCH_Y,
    Z_BACK_BRG_Y,
    Z_CAR_FRONT_Y0,
    Z_CAR_FRONT_Y1,
    Z_CAR_H,
    Z_CAR_SIDE_INNER_X,
    Z_CAR_SIDE_OUTER_X,
    Z_CAR_TOP_MID_Z,
    Z_FB_BRG_DZ,
    Z_FRONT_BRG_Y,
    Z_SCREW_Y,
    Z_SIDE_BRG_X,
    Z_SPINE_H,
    Z_SPINE_RAIL_W,
    Z_SPINE_RAIL_Y0,
    Z_SPINE_RAIL_Y1,
    Z_SPINE_WEB_D,
    Z_SPINE_WEB_OUTER_HALF,
    Z_SPINE_Y_BACK,
    Z_SPINE_Z0,
    Z_SPINE_Z1,
)

# Shared Z-spine tab stations matching x_car_front_plate in gantry.py
Z_SPINE_TAB_Z_LOW = 1013.0
Z_SPINE_TAB_H_LOW = 26.0
Z_SPINE_TAB_Z_HIGH = 1100.0
Z_SPINE_TAB_H_HIGH = 40.0
Z_SPINE_MID_Z = (Z_SPINE_Z0 + Z_SPINE_Z1) / 2.0  # 1100.0 mm
Z_SPINE_FRONT_TAB_ZS = (985.0, 1070.0, 1155.0, 1215.0)

# Z-carriage dimensions (as-built at z_axis = 0 = top retracted, Z_mid = 1150)
Z_CAR_FRONT_W = 166.0        # X = -83..+83 (gives 6.9 mm margin outside side-cheek slots at +/-73.5)
Z_CAR_CHEEK_Y0 = Z_CAR_FRONT_Y1   # -151.0 mm
Z_CAR_CHEEK_Y1 = -84.0            # 4 mm clear of x_car_front_plate (Y = -80)
Z_CAR_CHEEK_D = Z_CAR_CHEEK_Y1 - Z_CAR_CHEEK_Y0  # 67.0 mm
Z_CAR_CHEEK_MID_Y = (Z_CAR_CHEEK_Y0 + Z_CAR_CHEEK_Y1) / 2.0  # -117.5 mm
Z_CAR_NUT_Z0 = 1168.0
Z_CAR_NUT_Z1 = Z_CAR_NUT_Z0 + T_STRUCT  # 1173.0 mm
Z_CAR_SIDE_BRK_Y0 = -95.0    # 1.5 mm washer clear behind side roller at Y = -100 (-103.5..-96.5)
Z_CAR_SIDE_BRK_Y1 = Z_CAR_SIDE_BRK_Y0 + T_STRUCT  # -90.0 mm

# Floating head guide cheeks (between Z-carriage front Y=-156 and float plate Y=-170)
Z_FLOAT_GUIDE_X = 52.0
Z_FLOAT_GUIDE_D = Z_CAR_FRONT_Y0 - FLOAT_PLATE_Y1  # 14.0 mm (-170..-156)
Z_FLOAT_GUIDE_H = 120.0      # Z = 1090..1210

# Torch clamp Z stations (as-built at z_axis = 0, z_float = 0)
TORCH_CLAMP_LOW_Z0 = 1107.5
TORCH_CLAMP_HIGH_Z0 = 1182.5


# ===========================================================================
# 1. Z-Axis Fixed Spine (moves with X-carriage, Y = -125..-80, Z = 955..1245)
# ===========================================================================

@model
def z_spine_web():
    """40 x 280 x 5 mm Z-spine vertical web (smooth rolled outer face at X = +/-35!).

    Local XY (placed in YZ via place_in_yz -> local X = Y, local Y = Z):
      Local X spans -20..+20 (world Y = -120..-80, centered at Y = -100).
      Local Y spans -140..+140 (world Z = 960..1240, centered at Z = 1100).
    """
    # Rear tabs (+X edge = Y=-80) interlock into x_car_front_plate!
    tabs_right = [
        (Z_SPINE_TAB_Z_LOW - Z_SPINE_MID_Z, Z_SPINE_TAB_H_LOW, T_STRUCT),
        (Z_SPINE_TAB_Z_HIGH - Z_SPINE_MID_Z, Z_SPINE_TAB_H_HIGH, T_STRUCT),
    ]
    # Front tabs (-X edge = Y=-120) interlock into z_spine_rail_plate!
    tabs_left = [(z - Z_SPINE_MID_Z, 26.0, T_STRUCT) for z in Z_SPINE_FRONT_TAB_ZS]
    # Top & bottom tabs lock into motor shelf & bottom bearing plate
    tabs_tb = [(0.0, 20.0, T_STRUCT)]
    part = make_flat_plate(
        Z_SPINE_WEB_D, Z_SPINE_H, T_STRUCT,
        tabs_left=tabs_left,
        tabs_right=tabs_right,
        tabs_top=tabs_tb,
        tabs_bot=tabs_tb,
        center_z=True,
    )
    return finish_plate(part, "z_spine_web", COL_RAIL_GUIDE, roughness=0.28, metalness=0.88)


@model
def z_spine_rail_plate():
    """130 x 280 x 5 mm Z-axis front guideway plate (rolled front & back roller tracks!)."""
    s_w = tab_slot_dim(T_STRUCT)
    s_h = tab_slot_dim(26.0)
    web_c = Z_SPINE_WEB_OUTER_HALF - T_STRUCT / 2.0  # 32.5 mm

    slots = []
    for z in Z_SPINE_FRONT_TAB_ZS:
        ly = z - Z_SPINE_MID_Z
        slots.append((-web_c, ly, s_w, s_h, 0.0))
        slots.append((web_c, ly, s_w, s_h, 0.0))

    # Central 24 mm vertical slot lets z_car_nut_plate pass cleanly to the Tr12 leadscrew
    cutouts = [(0.0, 0.0, 24.0, 230.0, 8.0)]
    part = make_flat_plate(
        Z_SPINE_RAIL_W, Z_SPINE_H, T_STRUCT,
        slots=slots,
        cutouts=cutouts,
        center_z=True,
    )
    return finish_plate(part, "z_spine_rail_plate", COL_RAIL_GUIDE, roughness=0.25, metalness=0.88)


@model
def z_spine_motor_plate():
    """80 x 70 x 5 mm top NEMA 23 Z-axis motor mount shelf (centered at X=0, Y=-100)."""
    s_w = tab_slot_dim(T_STRUCT)
    web_c = Z_SPINE_WEB_OUTER_HALF - T_STRUCT / 2.0  # 32.5 mm
    half_bp = NEMA23_BOLT_PITCH / 2.0  # 23.57 mm
    holes = [
        (0.0, 0.0, NEMA23_PILOT_D),
        (-half_bp, -half_bp, HOLE_M5),
        (half_bp, -half_bp, HOLE_M5),
        (-half_bp, half_bp, HOLE_M5),
        (half_bp, half_bp, HOLE_M5),
    ]
    slots = [
        (-web_c, 0.0, s_w, tab_slot_dim(20.0), 0.0),
        (web_c, 0.0, s_w, tab_slot_dim(20.0), 0.0),
    ]
    part = make_flat_plate(86.0, 70.0, T_STRUCT, corner_r=6.0, holes=holes, slots=slots)
    return finish_plate(part, "z_spine_motor_plate", COL_GANTRY)


@model
def z_spine_bot_plate():
    """86 x 52 x 5 mm bottom Z-leadscrew bearing anchor plate (centered at X=0, Y=-100)."""
    s_w = tab_slot_dim(T_STRUCT)
    web_c = Z_SPINE_WEB_OUTER_HALF - T_STRUCT / 2.0  # 32.5 mm
    holes = [(0.0, 0.0, 14.0)]  # Clearance for lower leadscrew bearing journal
    slots = [
        (-web_c, 0.0, s_w, tab_slot_dim(20.0), 0.0),
        (web_c, 0.0, s_w, tab_slot_dim(20.0), 0.0),
    ]
    part = make_flat_plate(86.0, 52.0, T_STRUCT, corner_r=6.0, holes=holes, slots=slots)
    return finish_plate(part, "z_spine_bot_plate", COL_GANTRY)


@model
def z_spine_assembly():
    """Fixed Z-axis spine weldment/boltment (attaches to front of X-carriage)."""
    web = z_spine_web().shape
    web_c = Z_SPINE_WEB_OUTER_HALF - T_STRUCT / 2.0  # 32.5 mm
    wl = place_in_yz(web, -web_c, Z_SCREW_Y, Z_SPINE_MID_Z)
    wr = place_in_yz(web, web_c, Z_SCREW_Y, Z_SPINE_MID_Z)
    wl.label, wr.label = "z_spine_web_left", "z_spine_web_right"

    rail = place_in_xz(
        z_spine_rail_plate().shape, 0.0, Z_SPINE_RAIL_Y0 + T_STRUCT / 2.0, Z_SPINE_MID_Z
    )
    rail.label = "z_spine_rail_plate"

    top = bd.Pos(0.0, Z_SCREW_Y, Z_SPINE_Z1) * z_spine_motor_plate().shape
    bot = bd.Pos(0.0, Z_SCREW_Y, Z_SPINE_Z0 - T_STRUCT) * z_spine_bot_plate().shape
    top.label, bot.label = "z_spine_motor_plate", "z_spine_bot_plate"

    return bd.Compound(children=[wl, wr, rail, top, bot], label="z_spine")


# ===========================================================================
# 2. Z-Axis Moving Carriage (built at z_axis = 0 retracted top, Z = 1080..1220)
# ===========================================================================

@model
def z_car_side_cheek():
    """67 x 140 x 5 mm Z-carriage side cheek carrying front/back Z-roller axles (in YZ).

    Local X maps to world Y (centered at Z_CAR_CHEEK_MID_Y = -117.5).
    Local Y maps to world Z (centered at Z_CAR_TOP_MID_Z = 1150.0).
    """
    s_w = tab_slot_dim(T_STRUCT)
    f_lx = Z_FRONT_BRG_Y - Z_CAR_CHEEK_MID_Y  # -136 - (-117.5) = -18.5 mm
    b_lx = Z_BACK_BRG_Y - Z_CAR_CHEEK_MID_Y   # -109 - (-117.5) = +8.5 mm
    brk_lx = (Z_CAR_SIDE_BRK_Y0 + T_STRUCT / 2.0) - Z_CAR_CHEEK_MID_Y  # -92.5 - (-117.5) = +25.0 mm

    holes = [
        (f_lx, -Z_FB_BRG_DZ, HOLE_M8),
        (f_lx, Z_FB_BRG_DZ, HOLE_M8),
        (b_lx, -Z_FB_BRG_DZ, HOLE_M8),
        (b_lx, Z_FB_BRG_DZ, HOLE_M8),
    ]
    # Vertical slot for side-roller bracket tab (rear half, centered at Z=1150 -> local y=0)
    slots = [(brk_lx, 0.0, s_w, tab_slot_dim(30.0), 0.0)]
    # Front tab (-X edge = Y=-151) locks into z_car_front_plate!
    tabs_left = [(0.0, 80.0, T_STRUCT)]
    part = make_flat_plate(
        Z_CAR_CHEEK_D, Z_CAR_H, T_STRUCT,
        corner_r=6.0,
        tabs_left=tabs_left,
        holes=holes,
        slots=slots,
        center_z=True,
    )
    return finish_plate(part, "z_car_side_cheek", COL_Z_HEAD)


@model
def z_car_side_roller_bracket():
    """35 x 56 x 5 mm rear bracket plate holding Z-axis lateral-guide roller (X = 36..71).

    Local X spans -17.5..+17.5 (maps to X = 36..71, centered at X = 53.5 mm).
    Outer tab on +X edge locks into z_car_side_cheek slot at X = 73.5.
    """
    w = Z_CAR_SIDE_INNER_X - 36.0  # 71 - 36 = 35.0 mm (1.0 mm clear of z_spine_web at 35.0)
    hole_lx = Z_SIDE_BRG_X - (36.0 + w / 2.0)  # 46.0 - 53.5 = -7.5 mm (10 mm from inner edge -> 5.75 mm web!)
    part = make_flat_plate(
        w, 56.0, T_STRUCT,
        tabs_right=[(0.0, 30.0, T_STRUCT)],
        holes=[(hole_lx, 0.0, HOLE_M8)],
        center_z=True,
    )
    return finish_plate(part, "z_car_side_roller_bracket", COL_Z_HEAD)


@model
def z_car_nut_plate():
    """T-shaped 5 mm horizontal leadscrew nut carrier passing through z_spine_rail slot.

    Local origin at (X=0, Y=0) -> placed at (0, 0, Z_CAR_NUT_Z0):
      Front crossbar: X = -55..+55, Y = -151..-133 (tab on -Y at -156..-151 locks into z_car_front_plate!)
      Neck through spine slot: X = -10..+10, Y = -133..-116 (2 mm clear inside 24 mm spine slot)
      Leadscrew nut head: X = -22..+22, Y = -116..-84 (centered on leadscrew at Y = -100)
    """
    pts = [
        (-55.0, -151.0),
        (-25.0, -151.0),
        (-25.0, -156.0),  # Front tab into z_car_front_plate!
        (25.0, -156.0),
        (25.0, -151.0),
        (55.0, -151.0),
        (55.0, -133.0),
        (10.0, -133.0),
        (10.0, -116.0),
        (22.0, -116.0),
        (22.0, -84.0),
        (-22.0, -84.0),
        (-22.0, -116.0),
        (-10.0, -116.0),
        (-10.0, -133.0),
        (-55.0, -133.0),
    ]
    # Central 15 mm leadscrew/nut bore at (0, -100)
    holes = [(0.0, Z_SCREW_Y, 15.0)]
    part = make_polygon_plate(pts, T_STRUCT, holes=holes, center_z=False)
    return finish_plate(part, "z_car_nut_plate", COL_Z_HEAD)


@model
def z_car_front_plate():
    """166 x 140 x 5 mm Z-carriage front plate uniting cheeks, nut carrier & floating guides."""
    s_w = tab_slot_dim(T_STRUCT)
    cheek_c = (Z_CAR_SIDE_INNER_X + Z_CAR_SIDE_OUTER_X) / 2.0  # 73.5 mm
    nut_ly = (Z_CAR_NUT_Z0 + T_STRUCT / 2.0) - Z_CAR_TOP_MID_Z  # +20.5 mm
    slots = [
        # Side cheek front tabs
        (-cheek_c, 0.0, s_w, tab_slot_dim(80.0), 0.0),
        (cheek_c, 0.0, s_w, tab_slot_dim(80.0), 0.0),
        # Leadscrew nut carrier tab
        (0.0, nut_ly, tab_slot_dim(50.0), s_w, 0.0),
        # Floating-head vertical guide cheeks (X = +/-48, Z = 1150 -> local y = 0)
        (-Z_FLOAT_GUIDE_X, 0.0, s_w, tab_slot_dim(50.0), 0.0),
        (Z_FLOAT_GUIDE_X, 0.0, s_w, tab_slot_dim(50.0), 0.0),
    ]
    part = make_flat_plate(
        Z_CAR_FRONT_W, Z_CAR_H, T_STRUCT,
        corner_r=8.0,
        slots=slots,
        center_z=True,
    )
    return finish_plate(part, "z_car_front_plate", COL_Z_HEAD)


@model
def z_float_guide_cheek():
    """14 x 120 x 5 mm vertical guide cheek spacing floating torch plate 14 mm ahead of Z-carriage.

    Rear tab (+X edge = Y=-156) locks into z_car_front_plate.
    Local X spans -7..+7 (world Y = -170..-156).
    """
    # Keep width >= 14 mm (>= 2.8*t) and height 120 mm (>= 24*t) -> clean sheet metal!
    part = make_flat_plate(
        Z_FLOAT_GUIDE_D, Z_FLOAT_GUIDE_H, T_STRUCT,
        tabs_right=[(0.0, 50.0, T_STRUCT)],
        center_z=True,
    )
    return finish_plate(part, "z_float_guide_cheek", COL_Z_HEAD)


@model
def z_carriage_assembly():
    """Moving Z-axis carriage plates (as-built at z_axis = 0 retracted top)."""
    cheek = z_car_side_cheek().shape
    cheek_c = (Z_CAR_SIDE_INNER_X + Z_CAR_SIDE_OUTER_X) / 2.0  # 73.5 mm
    cl = place_in_yz(cheek, -cheek_c, Z_CAR_CHEEK_MID_Y, Z_CAR_TOP_MID_Z)
    cr = place_in_yz(cheek, cheek_c, Z_CAR_CHEEK_MID_Y, Z_CAR_TOP_MID_Z)
    cl.label, cr.label = "z_car_side_cheek_left", "z_car_side_cheek_right"

    front = place_in_xz(
        z_car_front_plate().shape, 0.0, Z_CAR_FRONT_Y0 + T_STRUCT / 2.0, Z_CAR_TOP_MID_Z
    )
    front.label = "z_car_front_plate"

    nut_p = bd.Pos(0.0, 0.0, Z_CAR_NUT_Z0) * z_car_nut_plate().shape
    nut_p.label = "z_car_nut_plate"

    sbrk = z_car_side_roller_bracket().shape
    sbrk_mid_x = 36.0 + (Z_CAR_SIDE_INNER_X - 36.0) / 2.0  # 53.5 mm
    sbrk_y = Z_CAR_SIDE_BRK_Y0 + T_STRUCT / 2.0  # -92.5 mm
    sbr_r = place_in_xz(sbrk, sbrk_mid_x, sbrk_y, Z_CAR_TOP_MID_Z)
    sbr_l = bd.Pos(-sbrk_mid_x, sbrk_y, Z_CAR_TOP_MID_Z) * bd.Rot(0, 0, 180) * bd.Rot(90, 0, 0) * sbrk
    sbr_r.label, sbr_l.label = "z_car_side_roller_brk_right", "z_car_side_roller_brk_left"

    guide = z_float_guide_cheek().shape
    guide_mid_y = (FLOAT_PLATE_Y1 + Z_CAR_FRONT_Y0) / 2.0  # -163.0 mm
    gl = place_in_yz(guide, -Z_FLOAT_GUIDE_X, guide_mid_y, Z_CAR_TOP_MID_Z)
    gr = place_in_yz(guide, Z_FLOAT_GUIDE_X, guide_mid_y, Z_CAR_TOP_MID_Z)
    gl.label, gr.label = "z_float_guide_left", "z_float_guide_right"

    return bd.Compound(
        children=[cl, cr, front, nut_p, sbr_l, sbr_r, gl, gr],
        label="z_carriage",
    )


# ===========================================================================
# 3. Floating Plasma Torch Head (IHS touch-off, slides +20 mm along +Z)
# ===========================================================================

@model
def float_back_plate():
    """110 x 130 x 5 mm floating torch slider plate (slotted for 20 mm IHS travel)."""
    s_w = tab_slot_dim(T_STRUCT)
    mid_z = Z_CAR_TOP_MID_Z  # 1150.0 mm
    slots = [
        # Lower & upper torch clamp horizontal tab slots
        (0.0, (TORCH_CLAMP_LOW_Z0 + T_STRUCT / 2.0) - mid_z, tab_slot_dim(50.0), s_w, 0.0),
        (0.0, (TORCH_CLAMP_HIGH_Z0 + T_STRUCT / 2.0) - mid_z, tab_slot_dim(50.0), s_w, 0.0),
        # 2 Vertical IHS floating guide slots (8.5 x 28 mm oval slots for M8 shoulder pins)
        (-40.0, 0.0, HOLE_M8, 28.0, 4.0),
        (40.0, 0.0, HOLE_M8, 28.0, 4.0),
    ]
    part = make_flat_plate(
        FLOAT_W, FLOAT_H, T_STRUCT,
        corner_r=8.0,
        slots=slots,
        center_z=True,
    )
    return finish_plate(part, "float_back_plate", COL_Z_HEAD)


@model
def torch_clamp_plate():
    """80 x 63 x 5 mm plasma-cut split-ring machine plasma torch clamp plate.

    Local origin at (X=0, Y=0) -> placed at Z = TORCH_CLAMP_LOW/HIGH_Z0:
      Spans X = -40..+40, Y = -238..-175.
      Rear tab (50 x 5 mm on Y = -175..-170) locks into float_back_plate.
      Circular Ø35.2 mm bore centered at (0, TORCH_Y = -205) with 6 mm front pinch split!
    """
    # Build centered on Y_mid = (-238 + -175) / 2 = -206.5, height = 63 mm
    y_min, y_max = -238.0, FLOAT_PLATE_Y0  # -238.0 .. -175.0
    h = y_max - y_min                      # 63.0 mm
    y_mid = (y_min + y_max) / 2.0          # -206.5 mm
    torch_ly = TORCH_Y - y_mid             # -205 - (-206.5) = +1.5 mm
    bore_d = TORCH_BODY_D + 0.2            # 35.2 mm (0.1 mm radial clearance on Ø35 torch)
    # Front C-clamp opening (11 mm wide -> grips 324 deg of Ø35 barrel, ratio 4.6 <= 5.0 DFM!)
    part = make_flat_plate(
        80.0, h, T_STRUCT,
        corner_r=8.0,
        tabs_top=[(0.0, 50.0, T_STRUCT)],
        notches_bot=[(0.0, 11.0, 20.0)],
        holes=[(0.0, torch_ly, bore_d)],
        center_z=False,
    )
    # Shift so local Y aligns directly with world Y!
    part = bd.Pos(0.0, y_mid, 0.0) * part
    return finish_plate(part, "torch_clamp_plate", COL_Z_HEAD)


@model
def z_float_head_assembly():
    """Floating plasma torch head sub-assembly (moves +20 mm along +Z on touch-off)."""
    back = place_in_xz(
        float_back_plate().shape, 0.0, FLOAT_PLATE_Y0 + T_STRUCT / 2.0, Z_CAR_TOP_MID_Z
    )
    back.label = "float_back_plate"

    clamp = torch_clamp_plate().shape
    c_low = bd.Pos(0.0, 0.0, TORCH_CLAMP_LOW_Z0) * clamp
    c_high = bd.Pos(0.0, 0.0, TORCH_CLAMP_HIGH_Z0) * clamp
    c_low.label, c_high.label = "torch_clamp_lower", "torch_clamp_upper"

    return bd.Compound(children=[back, c_low, c_high], label="z_float_head")


@model
def z_axis_preview():
    """Combined Z-spine + Z-carriage + Floating torch head preview for verification."""
    return bd.Compound(
        children=[
            z_spine_assembly().shape,
            z_carriage_assembly().shape,
            z_float_head_assembly().shape,
        ],
        label="z_axis_preview",
    )


if __name__ == "__main__":
    z_spine_assembly()
    z_carriage_assembly()
    z_float_head_assembly()
    z_axis_preview()
