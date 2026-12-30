"""Dedicated Vertical Single/Multi-Raptor Engine Test Stand ('McGregor Bay').

Built in local bay coordinates centered at (0, 0, 0) and positioned at (RAPTOR_BAY_X = -21,000, Y = 0)
in the full static fire pad assembly:
  - 4-column battered A-frame structural steel base straddling the 5.0 m Raptor flame trench.
  - Heavy welded steel engine thrust deck (Z = 11.0..12.2 m) with 3.3 m clear exhaust bore.
  - Precision 4-column load-cell thrust measurement frame holding an active Raptor SL engine.
  - Upper run-tank gantry tower (Z = 12.2..26.0 m) carrying twin high-pressure vertical LOX & LCH4 run tanks.
  - Cantilevered overhead bridge crane with an articulated sliding hoist trolley (LinearJoint).

Models:
  - raptor_test_stand: Complete standalone Vertical Raptor Engine Test Stand with articulated hoist.
"""

import build123d as bd
from cad import model
from cad.build123d import configuration_sequence, mechanism_state

from lib import dimensions as D
from lib import materials as M
from lib.geo import box_between, cylinder_between, fuse_many, vertical_cryo_tank
from test_articles import raptor_engine_sl


def _make_lower_aframe():
    """4 battered heavy steel box-columns with plinths and lateral X-bracing (Z = 0..11,000 mm)."""
    z0 = 300.0
    z_deck = D.RAPTOR_STAND_DECK_Z  # 11,000 mm
    dx_bot, dy_bot = D.RAPTOR_STAND_LEG_DX, D.RAPTOR_STAND_LEG_DY  # 3500, 3200
    dx_top, dy_top = 2700.0, 2500.0

    # 4 raised concrete anchor plinths sitting flush on Z = 0..300
    plinths = []
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            plinths.append(
                bd.Pos(sx * dx_bot, sy * dy_bot, 0.0)
                * bd.Box(1500.0, 1500.0, z0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
            )
    plinth_solid = fuse_many(plinths)
    M.apply_look(plinth_solid, M.concrete_trench, label="raptor_stand_plinths")

    # 4 battered heavy steel legs + baseplates + East/West side X-bracing (leaving +Y exhaust trench open)
    parts = []
    leg_pts = []
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            p_bot = (sx * dx_bot, sy * dy_bot, z0)
            p_top = (sx * dx_top, sy * dy_top, z_deck)
            leg_pts.append((p_bot, p_top))
            parts.append(
                bd.Pos(p_bot[0], p_bot[1], z0)
                * bd.Box(1200.0, 1200.0, 100.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
            )
            parts.append(cylinder_between(p_bot, p_top, 420.0, extend_both=600.0))

    # Side bracing on West (indices 0,1) and East (indices 2,3) pairs
    for i0, i1 in ((0, 1), (2, 3)):
        b0, t0 = leg_pts[i0]
        b1, t1 = leg_pts[i1]

        def lerp(a, b, f):
            return (a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f, a[2] + (b[2] - a[2]) * f)

        parts.append(cylinder_between(lerp(b0, t0, 0.48), lerp(b1, t1, 0.48), 180.0))
        parts.append(cylinder_between(lerp(b0, t0, 0.12), lerp(b1, t1, 0.48), 150.0))
        parts.append(cylinder_between(lerp(b1, t1, 0.12), lerp(b0, t0, 0.48), 150.0))
        parts.append(cylinder_between(lerp(b0, t0, 0.48), lerp(b1, t1, 0.90), 150.0))
        parts.append(cylinder_between(lerp(b1, t1, 0.48), lerp(b0, t0, 0.90), 150.0))

    # Rear (-Y) horizontal cross-tie beam well above deflector (Z = 6,500)
    b_wl, t_wl = leg_pts[0]  # (-X, -Y)
    b_el, t_el = leg_pts[2]  # (+X, -Y)
    f_tie = 0.58
    parts.append(
        cylinder_between(
            (b_wl[0] + (t_wl[0] - b_wl[0]) * f_tie, b_wl[1] + (t_wl[1] - b_wl[1]) * f_tie, z0 + (z_deck - z0) * f_tie),
            (b_el[0] + (t_el[0] - b_el[0]) * f_tie, b_el[1] + (t_el[1] - b_el[1]) * f_tie, z0 + (z_deck - z0) * f_tie),
            200.0,
        )
    )

    frame = fuse_many(parts)
    trim = bd.Pos(0, 0, z0) * bd.Box(
        10000.0, 10000.0, z_deck - z0,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    frame = frame & trim
    M.apply_look(frame, M.structural_steel_dark, label="raptor_stand_lower_aframe")
    return plinth_solid, frame


def _make_thrust_deck_and_upper_gantry():
    """Engine thrust deck (Z=11.0..12.2 m), upper run-tank gantry (Z=12.2..26.0 m), and crane girders."""
    z_deck = D.RAPTOR_STAND_DECK_Z  # 11,000
    deck_h = 1200.0
    z_deck_top = z_deck + deck_h    # 12,200
    z_top = D.RAPTOR_STAND_TOP_Z    # 26,000

    # Welded steel engine thrust box-deck with central 3.3 m exhaust bore
    deck_box = bd.Pos(0, 0, z_deck) * bd.Box(
        7200.0, 6400.0, deck_h,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    bore = bd.Pos(0, 0, z_deck - 50.0) * bd.Cylinder(
        D.RAPTOR_STAND_BORE_R, deck_h + 100.0,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    deck = deck_box - bore

    # Upper 4-column run-tank tower rising from Z = 12,200 to Z = 26,000
    gx, gy = 2700.0, 2500.0
    g_parts = [deck]
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            g_parts.append(
                bd.Pos(sx * gx, sy * gy, z_deck_top)
                * bd.Box(480.0, 480.0, z_top - z_deck_top, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
            )

    # Mid-level run-tank support framing at Z = 15,600 and upper tie deck at Z = 22,200 and Z = 25,600
    for z_ring in (15600.0, 22200.0, 25600.0):
        for sy in (-1.0, 1.0):
            g_parts.append(box_between((-gx, sy * gy, z_ring), (gx, sy * gy, z_ring), 320.0, 380.0))
        for sx in (-1.0, 1.0):
            g_parts.append(box_between((sx * gx, -gy, z_ring), (sx * gx, gy, z_ring), 320.0, 380.0))

    # Run-tank cross-bearer saddle beams at Z = 15,600 (support vertical tanks at X = ±1,450, Y = 0)
    for sy_b in (-750.0, 750.0):
        g_parts.append(box_between((-gx, sy_b, 15600.0), (gx, sy_b, 15600.0), 280.0, 340.0))

    # Side X-bracing on West & East upper bays (leave -Y South open for overhead engine crane loading!)
    for sx in (-1.0, 1.0):
        for za, zb in ((12400.0, 15600.0), (15600.0, 22200.0), (22200.0, 25600.0)):
            g_parts.append(cylinder_between((sx * gx, -gy, za), (sx * gx, gy, zb), 115.0))
            g_parts.append(cylinder_between((sx * gx, gy, za), (sx * gx, -gy, zb), 115.0))

    # Cantilevered twin overhead bridge crane runway girders (Z = 25,800..26,320, X = ±1,550, Y = -5,600..+2,700)
    for sx in (-1.0, 1.0):
        g_parts.append(
            bd.Pos(sx * 1550.0, -1450.0, 25800.0)
            * bd.Box(260.0, 8300.0, 520.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
        )
        # Exterior cantilever diagonal knee braces (strictly outside |X| >= 1,680 so trolley glides clear!)
        g_parts.append(cylinder_between((sx * gx, -gy, 22200.0), (sx * 1680.0, -5200.0, 26060.0), 135.0))

    # End stop crossbeam at Y = -5,550
    g_parts.append(
        bd.Pos(0.0, -5550.0, 25800.0)
        * bd.Box(3360.0, 200.0, 520.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    )

    gantry = fuse_many(g_parts)
    M.apply_look(gantry, M.structural_steel_grey, label="raptor_stand_gantry_structure")

    # Yellow safety handrails around the thrust deck perimeter (Z = 12,200..13,300)
    r_parts = []
    hx_r, hy_r = 3500.0, 3100.0
    for zr in (z_deck_top + 550.0, z_deck_top + 1100.0):
        r_parts.append(box_between((-hx_r, -hy_r, zr), (hx_r, -hy_r, zr), 60.0, 60.0))
        r_parts.append(box_between((-hx_r, hy_r, zr), (hx_r, hy_r, zr), 60.0, 60.0))
        r_parts.append(box_between((-hx_r, -hy_r, zr), (-hx_r, hy_r, zr), 60.0, 60.0))
        r_parts.append(box_between((hx_r, -hy_r, zr), (hx_r, hy_r, zr), 60.0, 60.0))
    for px in (-hx_r, -1750.0, 0.0, 1750.0, hx_r):
        for py in (-hy_r, hy_r):
            r_parts.append(bd.Pos(px, py, z_deck_top) * bd.Cylinder(32.0, 1120.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)))
    for py in (-1550.0, 0.0, 1550.0):
        for px in (-hx_r, hx_r):
            r_parts.append(bd.Pos(px, py, z_deck_top) * bd.Cylinder(32.0, 1120.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)))
    railings = fuse_many(r_parts)
    M.apply_look(railings, M.safety_yellow, label="raptor_deck_railings")
    return gantry, railings


def _make_thrust_load_frame_and_raptor():
    """4-column load-cell thrust measurement cage holding a vertical Raptor Sea-Level engine."""
    z_deck_top = D.RAPTOR_STAND_DECK_Z + 1200.0  # 12,200 mm
    z_gimbal = 13600.0                           # Engine gimbal top flange at Z = 13,600 -> nozzle exit at Z = 10,500!

    # 4 inclined load-cell pyramid struts rising from thrust deck bore rim (R = 1,950) to central gimbal crown
    parts = [
        bd.Pos(0, 0, z_gimbal) * bd.Cylinder(680.0, 260.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    ]
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            parts.append(
                bd.Pos(sx * 1550.0, sy * 1550.0, z_deck_top)
                * bd.Cylinder(220.0, 240.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
            )
            parts.append(
                cylinder_between((sx * 1550.0, sy * 1550.0, z_deck_top + 180.0), (sx * 450.0, sy * 450.0, z_gimbal + 130.0), 140.0)
            )
    thrust_frame = fuse_many(parts)
    M.apply_look(thrust_frame, M.stainless_304l, label="raptor_thrust_load_frame")

    # Mounted active Raptor Sea-Level engine test article (gimbal top sits flush against Z = 13,600)
    raptor = bd.Pos(0, 0, z_gimbal) * raptor_engine_sl().shape
    raptor.label = "bay_raptor_test_article"
    return thrust_frame, raptor


def _make_run_tanks():
    """Twin high-pressure close-coupled vertical LOX & LCH4 run tanks (Z = 15,770..23,770 mm)."""
    z_support = 15770.0  # Sits cleanly flush on top of Z = 15,600 bearer beams (half-height 170 mm)
    tank_r = 960.0
    cyl_len = 6600.0     # Total height ~7,940 mm -> top at Z = 23,710 mm (well below crane at 25,200)

    tank_proto = vertical_cryo_tank(tank_r, cyl_len, head_ratio=0.70)
    # Add short cylindrical skirt ring at base so tank rests cleanly on bearer beams
    skirt = bd.Pos(0, 0, 0.0) * bd.Cylinder(
        tank_r * 0.85, 720.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    tank_unit = fuse_many([tank_proto, skirt])

    # East vertical tank: LOX High-Pressure Run Tank (local X = +1,450)
    lox_tank = bd.Pos(1450.0, 0.0, z_support) * tank_unit
    M.apply_look(lox_tank, M.lox_blue, label="raptor_lox_run_tank")

    # West vertical tank: LCH4 High-Pressure Run Tank (local X = -1,450)
    ch4_tank = bd.Pos(-1450.0, 0.0, z_support) * tank_unit
    M.apply_look(ch4_tank, M.lch4_amber, label="raptor_lch4_run_tank")

    return lox_tank, ch4_tank


def _make_hoist_trolley():
    """Overhead engine-installation hoist trolley riding below the twin crane girders (Z = 24,800..25,780)."""
    # Built at local Y = -3,600 (loading overhang position), riding cleanly below Z = 25,800 girder bottoms
    y0 = -3600.0
    bridge = bd.Pos(0.0, y0, 25360.0) * bd.Box(
        2960.0, 900.0, 420.0,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    winch = bd.Pos(0.0, y0, 24860.0) * bd.Box(
        1050.0, 720.0, 520.0,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    hook_stem = bd.Pos(0.0, y0, 24100.0) * bd.Cylinder(
        95.0, 780.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    spreader = bd.Pos(0.0, y0, 23940.0) * bd.Box(
        1200.0, 280.0, 180.0,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    trolley = fuse_many([bridge, winch, hook_stem, spreader])
    M.apply_look(trolley, M.safety_yellow, label="raptor_hoist_trolley")
    return trolley


@model
def raptor_test_stand():
    """Dedicated Vertical Single/Multi-Raptor Engine Test Stand with articulated overhead crane."""
    plinths, aframe = _make_lower_aframe()
    gantry, railings = _make_thrust_deck_and_upper_gantry()
    thrust_frame, raptor = _make_thrust_load_frame_and_raptor()
    lox_tank, ch4_tank = _make_run_tanks()
    trolley = _make_hoist_trolley()

    # LinearJoint sliding along +Y from Y = -3,600 (loading dock) into bay center Y = 0 (+3,600 mm travel)
    # Remember kinematics.md: LinearJoint RigidJoint takes position with NO rotation!
    slide_axis = bd.Axis((0.0, -3600.0, 25570.0), (0, 1, 0))
    hoist_joint = bd.LinearJoint(
        "raptor_hoist",
        gantry,
        axis=slide_axis,
        linear_range=(-1200.0, 3600.0),
    )
    bd.RigidJoint("raptor_hoist", trolley, bd.Location(slide_axis.position))
    hoist_joint.connect_to(trolley.joints["raptor_hoist"], position=0.0)  # As built: at loading overhang

    stand = bd.Compound(
        children=[
            plinths,
            aframe,
            gantry,
            railings,
            thrust_frame,
            raptor,
            lox_tank,
            ch4_tank,
            trolley,
        ],
        label="raptor_test_stand",
    )

    mechanism_state(stand, "hoist_loading", raptor_hoist=-1000.0)
    mechanism_state(stand, "hoist_centered", raptor_hoist=3600.0)
    configuration_sequence(
        stand,
        "engine_hoist_cycle",
        [(0.0, "hoist_loading"), (3.0, "hoist_centered"), (6.0, "hoist_loading")],
    )
    return stand


if __name__ == "__main__":
    raptor_test_stand()
