"""Methalox Cryogenic Tank Farm (LOX silos, LCH4 horizontal bullets, subcoolers, flare stack)
and vacuum-jacketed transfer pipe racks feeding both the Main Stand and Vertical Raptor Bay.

Positioned safely behind the South Cryogenic Blast Wall (Y < -13,000 mm).

Models:
  - cryo_tank_farm: Complete cryogenic storage, subcooling, flare, and piping assembly.
"""

import build123d as bd
from cad import model

from lib import dimensions as D
from lib import materials as M
from lib.geo import (
    cylinder_between,
    fuse_many,
    horizontal_bullet_tank,
    swept_pipe,
    vertical_cryo_tank,
)


def _make_lox_silo_unit():
    """Single gleaming white vacuum-jacketed vertical LOX storage silo (Z = 0..17,800 mm)."""
    r = D.LOX_TANK_RADIUS          # 1,850 mm
    cyl_len = 11600.0              # Domes add ~2,590 mm -> vessel height ~14,190 mm

    # Concrete ring foundation pad (Z = 0..350)
    pad = bd.Pos(0, 0, 0.0) * bd.Cylinder(
        r + 400.0, 350.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    # Heavy steel cylindrical support skirt (Z = 350..1,750)
    skirt = bd.Pos(0, 0, 350.0) * bd.Cylinder(
        r * 0.90, 1400.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    # Main vertical cryo pressure vessel (starts at Z = 1,450 so skirt nests into lower dome cleanly)
    vessel = bd.Pos(0, 0, 1450.0) * vertical_cryo_tank(r, cyl_len, head_ratio=0.70)
    # Top pressure relief vent stack & instrument mast (Z = 15,600..17,600)
    vent = bd.Pos(0, 0, 15450.0) * bd.Cylinder(
        180.0, 2150.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    silo = fuse_many([pad, skirt, vessel, vent])
    M.apply_look(silo, M.cryo_tank_white, label="lox_silo_vessel")
    return silo


def _make_lch4_bullet_unit():
    """Single horizontal Y-aligned LCH4 cryogenic bullet tank on dual concrete saddle piers."""
    r = 1450.0
    cyl_len = 8400.0   # Total length = 10,575 mm (spans Y = ±5,287.5 local)
    z_center = 2650.0  # Bottom of vessel at Z = 1,200 mm

    vessel = bd.Pos(0, 0, z_center) * horizontal_bullet_tank(r, cyl_len, head_ratio=0.75, axis="Y")
    # Top fill dome & relief stack
    dome = bd.Pos(0, 0, z_center + r - 100.0) * bd.Cylinder(
        220.0, 950.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    bullet = fuse_many([vessel, dome])
    M.apply_look(bullet, M.cryo_tank_white, label="lch4_bullet_vessel")

    # Dual reinforced concrete cradle saddles carved to mate vessel underside with zero overlap
    saddles_raw = fuse_many([
        bd.Pos(0.0, sy * 2900.0, 0.0) * bd.Box(
            2600.0, 720.0, 2100.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
        )
        for sy in (-1.0, 1.0)
    ])
    # Subtract cylinder slightly larger (+2 mm) than tank shell so vessel seats cleanly without overlap
    cradle_cut = bd.Pos(0, 0, z_center) * bd.Rot(-90, 0, 0) * bd.Cylinder(
        r + 2.0, cyl_len + 500.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.CENTER)
    )
    saddles = saddles_raw - cradle_cut
    M.apply_look(saddles, M.concrete_trench, label="lch4_bullet_saddles")
    return bullet, saddles


def _make_subcooler_pump_skid():
    """Cryogenic subcooler heat-exchanger & high-pressure transfer pump skid behind blast wall."""
    # Placed cleanly at X = -7,600, Y = -21,200 (550+ mm clear of LOX silo 4 at -9,250 and LCH4 bullet 1 at -5,950)
    cx, cy = -7600.0, -21200.0
    base = bd.Pos(cx, cy, 0.0) * bd.Box(
        2200.0, 7400.0, 320.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    # Two horizontal cylindrical LN2-cooled subcooler heat exchangers
    hx1 = bd.Pos(cx - 520.0, cy, 1300.0) * bd.Rot(-90, 0, 0) * bd.Cylinder(
        420.0, 6200.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.CENTER)
    )
    hx2 = bd.Pos(cx + 520.0, cy, 1300.0) * bd.Rot(-90, 0, 0) * bd.Cylinder(
        420.0, 6200.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.CENTER)
    )
    # Support stanchions down to skid base
    legs = []
    for sx in (-520.0, 520.0):
        for sy in (-2200.0, 0.0, 2200.0):
            legs.append(
                bd.Pos(cx + sx, cy + sy, 320.0)
                * bd.Box(460.0, 240.0, 800.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
            )
    skid = fuse_many([base, hx1, hx2, *legs])
    M.apply_look(skid, M.stainless_304l, label="cryo_subcooler_pump_skid")
    return skid


def _make_methane_flare_stack():
    """18 m tall structural methane flare stack safely positioned at the far West-South corner."""
    fx, fy = D.FLARE_X, D.FLARE_Y
    h = D.FLARE_HEIGHT

    pad = bd.Pos(fx, fy, 0.0) * bd.Cylinder(
        1800.0, 400.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    # Main vertical flare riser pipe + top shrouded burner tip
    stack = bd.Pos(fx, fy, 400.0) * bd.Cylinder(
        300.0, h - 400.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    tip = bd.Pos(fx, fy, h) * bd.Cylinder(
        480.0, 1400.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    # 3 battered tripod structural lattice legs supporting the lower 12 m
    legs = [pad, stack, tip]
    for ang_deg in (0.0, 120.0, 240.0):
        import math
        rad = math.radians(ang_deg)
        p_bot = (fx + 1450.0 * math.cos(rad), fy + 1450.0 * math.sin(rad), 400.0)
        p_top = (fx + 300.0 * math.cos(rad), fy + 300.0 * math.sin(rad), 12000.0)
        legs.append(cylinder_between(p_bot, p_top, 120.0))

    flare = fuse_many(legs)
    M.apply_look(flare, M.structural_steel_dark, label="methane_flare_stack")
    return flare


def _make_cryo_transfer_piping():
    """Vacuum-jacketed LOX (blue) & LCH4 (amber) transfer headers routing through South Blast Wall portals."""
    # 1. Main LOX Transfer Header: runs along the North front corridor (Y = -15,500, Z = 1,900)
    #    strictly clear of all LOX silos (Y <= -19,650), LCH4 bullets (Y <= -15,912.5), and
    #    blast wall buttresses (Y >= -15,000), then turns North through Main Cryo Portal (X = +11,600)
    #    to meet Umbilical Tower LOX Riser at (11,600, -1,750, 2,200)!
    lox_main = swept_pipe(
        [
            (-26500.0, -15500.0, 1900.0),
            ( 11600.0, -15500.0, 1900.0),
            ( 11600.0, -13500.0, 2200.0),
            ( 11600.0,  -1750.0, 2200.0),
        ],
        radius=200.0,
        bend_radius=700.0,
    )
    # Straight horizontal feeder taps from the 4 LOX silos (front tangent Y = -19,650) into LOX header (Y = -15,500)
    lox_taps = [lox_main]
    for tx, _ in D.LOX_TANK_POSITIONS:
        lox_taps.append(
            cylinder_between((tx, -19645.0, 1900.0), (tx, -15500.0, 1900.0), 160.0)
        )
    # Branch North through Raptor Cryo Portal (X = -20,350, Z = 1,900) to Vertical Raptor Stand
    # Turns in cleanly at Z = 16,350 (560 mm above Z = 15,600 gantry ring girder) to meet LOX Run Tank
    lox_raptor_branch = swept_pipe(
        [
            (-20350.0, -15500.0,  1900.0),
            (-20350.0,  -5400.0,  1900.0),
            (-20350.0,  -5400.0, 16350.0),
            (-19550.0,   -970.0, 16350.0),
        ],
        radius=135.0,
        bend_radius=550.0,
    )
    lox_taps.append(lox_raptor_branch)
    lox_piping = fuse_many(lox_taps)
    M.apply_look(lox_piping, M.lox_blue, label="lox_cryo_transfer_piping")

    # 2. Main LCH4 Transfer Header: sits cleanly ABOVE LOX header at (Y = -15,450, Z = 2,650)
    #    (750 mm vertical separation -> zero pipe crossing!), routes through Main Cryo Portal (X = +12,600)
    #    to meet Tower LCH4 Riser at (12,600, -1,750, 2,200)!
    lch4_main = swept_pipe(
        [
            (-4500.0, -15450.0, 2650.0),
            (12600.0, -15450.0, 2650.0),
            (12600.0, -13400.0, 2200.0),
            (12600.0,  -1750.0, 2200.0),
        ],
        radius=200.0,
        bend_radius=700.0,
    )
    lch4_taps = [lch4_main]
    # Purely horizontal taps from front apex of LCH4 bullets (Y = -15,910, Z = 2,650 -> zero tilt overlap!)
    for bx in (-4500.0, -700.0, 3100.0, 6900.0):
        lch4_taps.append(
            cylinder_between((bx, -15910.0, 2650.0), (bx, -15450.0, 2650.0), 150.0)
        )
    # West branch feeding Vertical Raptor Stand LCH4 Run Tank via Raptor Cryo Portal (X = -21,650, Z = 2,650)
    # Turns in cleanly at Z = 16,350 (560 mm above Z = 15,600 gantry ring girder) to meet LCH4 Run Tank
    lch4_raptor_branch = swept_pipe(
        [
            ( -4500.0, -15450.0,  2650.0),
            (-21650.0, -15450.0,  2650.0),
            (-21650.0,  -5400.0,  2650.0),
            (-21650.0,  -5400.0, 16350.0),
            (-22450.0,   -970.0, 16350.0),
        ],
        radius=135.0,
        bend_radius=550.0,
    )
    lch4_taps.append(lch4_raptor_branch)
    lch4_piping = fuse_many(lch4_taps)
    M.apply_look(lch4_piping, M.lch4_amber, label="lch4_cryo_transfer_piping")

    # 3. Structural Steel Pipe-Rack Support Trestles along Main Cryo Run (X = 12,100, Y = -10,000..-4,200)
    trestle_parts = []
    for yt in (-9800.0, -6800.0, -4000.0):
        # Twin vertical stanchions + crossbeam right under pipe underside (Z = 0..1,990)
        trestle_parts.append(
            bd.Pos(11100.0, yt, 0.0) * bd.Box(220.0, 220.0, 1980.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
        )
        trestle_parts.append(
            bd.Pos(13100.0, yt, 0.0) * bd.Box(220.0, 220.0, 1980.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
        )
        trestle_parts.append(
            bd.Pos(12100.0, yt, 1780.0) * bd.Box(2220.0, 220.0, 200.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
        )
    # Trestles along Raptor cryo run (X = -21,000, Y = -9,600, -7,000; top below LOX bottom 1,900-135=1,765!)
    for yt in (-9600.0, -7000.0):
        trestle_parts.append(
            bd.Pos(-22100.0, yt, 0.0) * bd.Box(200.0, 200.0, 1750.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
        )
        trestle_parts.append(
            bd.Pos(-19900.0, yt, 0.0) * bd.Box(200.0, 200.0, 1750.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
        )
        trestle_parts.append(
            bd.Pos(-21000.0, yt, 1550.0) * bd.Box(2400.0, 200.0, 200.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
        )
    trestles = fuse_many(trestle_parts)
    M.apply_look(trestles, M.structural_steel_dark, label="cryo_pipe_rack_trestles")

    return lox_piping, lch4_piping, trestles


@model
def cryo_tank_farm():
    """Complete Methalox Cryogenic Tank Farm (4 LOX silos, 4 LCH4 bullets, subcoolers, flare, piping)."""
    silo_proto = _make_lox_silo_unit()
    lox_tanks = []
    for i, (tx, ty) in enumerate(D.LOX_TANK_POSITIONS, start=1):
        t = bd.Pos(tx, ty, 0.0) * silo_proto
        t.label = f"lox_silo_{i}"
        lox_tanks.append(t)

    bullet_proto, saddle_proto = _make_lch4_bullet_unit()
    lch4_parts = []
    for i, bx in enumerate((-4500.0, -700.0, 3100.0, 6900.0), start=1):
        b = bd.Pos(bx, -21200.0, 0.0) * bullet_proto
        b.label = f"lch4_bullet_{i}"
        s = bd.Pos(bx, -21200.0, 0.0) * saddle_proto
        s.label = f"lch4_saddles_{i}"
        lch4_parts.extend([b, s])

    subcooler = _make_subcooler_pump_skid()
    flare = _make_methane_flare_stack()
    lox_piping, lch4_piping, trestles = _make_cryo_transfer_piping()

    return bd.Compound(
        children=[
            *lox_tanks,
            *lch4_parts,
            subcooler,
            flare,
            lox_piping,
            lch4_piping,
            trestles,
        ],
        label="cryo_tank_farm",
    )


if __name__ == "__main__":
    cryo_tank_farm()
