"""Flat-plate 3 mm mild steel water table pan, slat comb bars, 27 sacrificial slats & shields.

Zero press-brake bends: the water pan is constructed entirely from 5 flat plasma-cut
3 mm steel plates with perimeter tab-and-notch joints for continuous external fillet
welding, plus drop-in 3 mm comb bars and 27 replaceable consumable slats.

Check (3 mm plates): cad model dfm "$ID" --process sheet --material mild_steel --thickness 3 --kerf 1.5
Check (5 mm drain boss): cad model dfm "$ID" --process sheet --material mild_steel --thickness 5 --kerf 1.5
"""

import build123d as bd
from cad import model

from lib.plate_utils import (
    finish_plate,
    make_flat_plate,
    place_in_xz,
    place_in_yz,
    tab_slot_dim,
)
from lib.specs import (
    COL_PAN,
    COL_SLATS,
    HOLE_M8,
    PAN_BOT_Z0,
    PAN_BOT_Z1,
    PAN_HALF_L,
    PAN_HALF_W,
    PAN_L,
    PAN_TOP_Z,
    PAN_W,
    SHIELD_Z0,
    SHIELD_Z1,
    SLAT_COMB_XS,
    SLAT_H,
    SLAT_L,
    SLAT_YS,
    SLAT_Z0,
    T_SHEET,
    T_STRUCT,
)

# Perimeter weld-tab locations around water pan floor (watertight external seam)
PAN_LR_TAB_YS = tuple(-1100.0 + i * 275.0 for i in range(9))
PAN_FB_TAB_XS = (-560.0, -280.0, 0.0, 280.0, 560.0)
PAN_TAB_W = 40.0
PAN_WALL_TOTAL_H = PAN_TOP_Z - PAN_BOT_Z0  # 105.0 mm (Z = 755..860)

# Drain port location (front-right corner, clear of cross-beams at Y=-1320 and -880)
DRAIN_X = 640.0
DRAIN_Y = -1210.0
DRAIN_BORE = 38.0

# Slat comb bar geometry (Z = 758..817 -> 59 mm tall; comb slot 16 mm deep, aspect ratio 4.7 <= 5)
COMB_L = PAN_L - 4.0      # 2656 mm (2 mm clearance each end inside pan walls)
COMB_H = 59.0             # Z = 758..817
COMB_SLOT_DEPTH = 16.0    # Slot spans Z = 801..817 (ratio 16/3.4 = 4.71 <= 5.0)
SLAT_CLEARANCE_SLOT = T_SHEET + 0.4  # 3.4 mm easy drop-in clearance for consumable slats
SLAT_NOTCH_H = (PAN_BOT_Z1 + COMB_H - COMB_SLOT_DEPTH) - SLAT_Z0  # 801 - 785 = 16.0 mm

# Bolt stations along pan long wall & splash shield
SHIELD_BOLT_YS = tuple(-1200.0 + i * 300.0 for i in range(9))


@model
def water_pan_bottom():
    """1480 x 2660 x 3 mm watertight flat pan floor with external perimeter weld tabs."""
    tabs_lr = [(y, PAN_TAB_W, T_SHEET) for y in PAN_LR_TAB_YS]
    tabs_fb = [(x, PAN_TAB_W, T_SHEET) for x in PAN_FB_TAB_XS]
    holes = [
        (DRAIN_X, DRAIN_Y, DRAIN_BORE),
        (DRAIN_X - 30.0, DRAIN_Y - 30.0, HOLE_M8),
        (DRAIN_X + 30.0, DRAIN_Y - 30.0, HOLE_M8),
        (DRAIN_X - 30.0, DRAIN_Y + 30.0, HOLE_M8),
        (DRAIN_X + 30.0, DRAIN_Y + 30.0, HOLE_M8),
    ]
    part = make_flat_plate(
        PAN_W, PAN_L, T_SHEET,
        tabs_left=tabs_lr,
        tabs_right=tabs_lr,
        tabs_top=tabs_fb,
        tabs_bot=tabs_fb,
        holes=holes,
    )
    return finish_plate(part, "water_pan_bottom", COL_PAN)


@model
def drain_flange_boss():
    """90 x 90 x 5 mm bolted/welded drain fitting boss plate under pan floor."""
    holes = [
        (0.0, 0.0, DRAIN_BORE),
        (-30.0, -30.0, HOLE_M8),
        (30.0, -30.0, HOLE_M8),
        (-30.0, 30.0, HOLE_M8),
        (30.0, 30.0, HOLE_M8),
    ]
    part = make_flat_plate(90.0, 90.0, T_STRUCT, corner_r=8.0, holes=holes)
    return finish_plate(part, "drain_flange_boss", COL_PAN)


@model
def water_pan_wall_lr():
    """2660 x 105 x 3 mm left/right water pan perimeter wall (notched for floor tabs)."""
    # Bottom edge notches receive water_pan_bottom tabs (Z = 755..758)
    notches_bot = [(y, tab_slot_dim(PAN_TAB_W), T_SHEET) for y in PAN_LR_TAB_YS]
    # Corner interlocking tabs at front/rear ends (mid-height finger tab)
    tabs_ends = [(0.0, 45.0, T_SHEET)]
    # Upper bolt holes for outboard spark/splash shield (Z = 840 -> local y = 840 - 807.5 = +32.5)
    wall_mid_z = PAN_BOT_Z0 + PAN_WALL_TOTAL_H / 2.0  # 807.5
    bolt_ly = 840.0 - wall_mid_z  # +32.5 mm (20 mm below top rim!)
    holes = [(y, bolt_ly, HOLE_M8) for y in SHIELD_BOLT_YS]
    part = make_flat_plate(
        PAN_L, PAN_WALL_TOTAL_H, T_SHEET,
        notches_bot=notches_bot,
        tabs_left=tabs_ends,
        tabs_right=tabs_ends,
        holes=holes,
        center_z=True,
    )
    return finish_plate(part, "water_pan_wall_lr", COL_PAN)


@model
def water_pan_wall_fb():
    """1480 x 105 x 3 mm front/rear water pan perimeter wall (interlocks with floor & sides)."""
    notches_bot = [(x, tab_slot_dim(PAN_TAB_W), T_SHEET) for x in PAN_FB_TAB_XS]
    # Corner notches on left/right edges receive the 45 mm end tabs of water_pan_wall_lr
    notches_ends = [(0.0, tab_slot_dim(45.0), T_SHEET)]
    # Total width spans PAN_W + 2*T_SHEET so corners close cleanly around side walls!
    part = make_flat_plate(
        PAN_W + 2.0 * T_SHEET, PAN_WALL_TOTAL_H, T_SHEET,
        notches_bot=notches_bot,
        notches_left=notches_ends,
        notches_right=notches_ends,
        center_z=True,
    )
    return finish_plate(part, "water_pan_wall_fb", COL_PAN)


@model
def slat_comb_bar():
    """2656 x 80 x 3 mm longitudinal slat-retainer comb bar with 27 drop-in slots."""
    notches_top = [(y, SLAT_CLEARANCE_SLOT, COMB_SLOT_DEPTH) for y in SLAT_YS]
    # Bottom circulation notches between slats for water drainage & dross washout
    drain_ys = tuple(-1250.0 + i * 200.0 for i in range(13))
    notches_bot = [(y, 50.0, 14.0) for y in drain_ys]
    part = make_flat_plate(
        COMB_L, COMB_H, T_SHEET,
        notches_top=notches_top,
        notches_bot=notches_bot,
        center_z=True,
    )
    return finish_plate(part, "slat_comb_bar", COL_SLATS, roughness=0.5, metalness=0.75)


@model
def sacrificial_slat():
    """1410 x 75 x 3 mm replaceable consumable plasma-cutting support slat (top at Z=860)."""
    # 3 bottom half-lap notches seat flush onto the 3 slat_comb_bar slot floors (Z=798)
    notches_bot = [(x, SLAT_CLEARANCE_SLOT, SLAT_NOTCH_H) for x in SLAT_COMB_XS]
    part = make_flat_plate(
        SLAT_L, SLAT_H, T_SHEET,
        notches_bot=notches_bot,
        center_z=True,
    )
    return finish_plate(part, "sacrificial_slat", COL_SLATS, roughness=0.45, metalness=0.80)


@model
def splash_shield():
    """2660 x 105 x 3 mm vertical spark & water splash shield protecting Y-rails."""
    h = SHIELD_Z1 - SHIELD_Z0  # 105.0 mm (Z = 810..915)
    mid_z = SHIELD_Z0 + h / 2.0  # 862.5 mm
    bolt_ly = 840.0 - mid_z  # -22.5 mm (matches water_pan_wall_lr bolt line at Z=840)
    holes = [(y, bolt_ly, HOLE_M8) for y in SHIELD_BOLT_YS]
    part = make_flat_plate(PAN_L, h, T_SHEET, holes=holes, center_z=True)
    return finish_plate(part, "splash_shield", COL_PAN)


@model
def water_table():
    """Complete plasma-cut water table sub-assembly (pan, drain boss, 3 combs, 27 slats, 2 shields)."""
    children = []

    # 1. Pan bottom & drain flange boss
    bot = bd.Pos(0.0, 0.0, PAN_BOT_Z0) * water_pan_bottom().shape
    bot.label = "water_pan_bottom"
    drain = bd.Pos(DRAIN_X, DRAIN_Y, PAN_BOT_Z0 - T_STRUCT) * drain_flange_boss().shape
    drain.label = "drain_flange_boss"
    children.extend([bot, drain])

    # 2. Four perimeter walls (interlocking tab-and-notch)
    wall_lr = water_pan_wall_lr().shape
    wall_fb = water_pan_wall_fb().shape
    wall_mid_z = PAN_BOT_Z0 + PAN_WALL_TOTAL_H / 2.0  # 807.5 mm
    wl = place_in_yz(wall_lr, -(PAN_HALF_W + T_SHEET / 2.0), 0.0, wall_mid_z)
    wr = place_in_yz(wall_lr, PAN_HALF_W + T_SHEET / 2.0, 0.0, wall_mid_z)
    wf = place_in_xz(wall_fb, 0.0, -(PAN_HALF_L + T_SHEET / 2.0), wall_mid_z)
    wb = place_in_xz(wall_fb, 0.0, PAN_HALF_L + T_SHEET / 2.0, wall_mid_z)
    wl.label, wr.label = "water_pan_wall_left", "water_pan_wall_right"
    wf.label, wb.label = "water_pan_wall_front", "water_pan_wall_rear"
    children.extend([wl, wr, wf, wb])

    # 3. Three longitudinal slat-retainer comb bars
    comb = slat_comb_bar().shape
    comb_mid_z = PAN_BOT_Z1 + COMB_H / 2.0  # 798.0 mm
    for tag, cx in (("left", SLAT_COMB_XS[0]), ("center", SLAT_COMB_XS[1]), ("right", SLAT_COMB_XS[2])):
        c = place_in_yz(comb, cx, 0.0, comb_mid_z)
        c.label = f"slat_comb_{tag}"
        children.append(c)

    # 4. Twenty-seven drop-in sacrificial cutting slats (top edge = Z_BED = 860 mm)
    slat = sacrificial_slat().shape
    slat_mid_z = SLAT_Z0 + SLAT_H / 2.0  # 822.5 mm
    for i, sy in enumerate(SLAT_YS):
        s = place_in_xz(slat, 0.0, sy, slat_mid_z)
        s.label = f"slat_{i + 1:02d}"
        children.append(s)

    # 5. Left & right vertical spark/splash shields outboard of pan long walls
    shd = splash_shield().shape
    shd_mid_z = (SHIELD_Z0 + SHIELD_Z1) / 2.0  # 862.5 mm
    shd_x = PAN_HALF_W + T_SHEET + T_SHEET / 2.0  # 744.5 mm (flush on pan outer wall!)
    sl = place_in_yz(shd, -shd_x, 0.0, shd_mid_z)
    sr = place_in_yz(shd, shd_x, 0.0, shd_mid_z)
    sl.label, sr.label = "splash_shield_left", "splash_shield_right"
    children.extend([sl, sr])

    return bd.Compound(children=children, label="water_table")


if __name__ == "__main__":
    water_table()
