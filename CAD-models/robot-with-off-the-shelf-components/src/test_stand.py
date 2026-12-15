"""Modular 4040 T-Slot Aluminum Assembly & Calibration Test Stand for Forge-H1.

Showcases off-the-shelf 4040 T-slot aluminum extrusions joined by flat CNC plasma-cut
6 mm mild steel corner gusset plates and lockable industrial swivel casters.
Provides an open-front rolling gantry with an overhead safety-tether hoist bracket and
a rear benchtop electronics/PSU shelf rail, completely clearing the humanoid in standing pose.
"""

from __future__ import annotations

import build123d as bd
from cad import model

from lib.extrusions import extrusion_4040
from lib.materials import apply_plasma_steel, apply_rubber, apply_steel_hardware
from lib.specs import EXT_4040, HOLE_M8, T_ALU

CASTER_H = 70.0         # Z = 0 .. 70
BASE_Z0 = CASTER_H      # Z = 70 .. 110 (4040 H-frame runners)
BASE_Z1 = BASE_Z0 + EXT_4040  # 110.0
COL_X = 430.0           # ±430 mm (820 mm inner clear span -> >110 mm clear outside arms!)
COL_Y = 100.0           # gantry column plane slightly aft of robot centerline
REAR_Y = 350.0          # rear crossbar & power-supply shelf plane
GANTRY_Z0 = 1860.0      # overhead 4040 beam Z = 1860 .. 1900 (245 mm above robot head!)
SHELF_Z0 = 920.0        # rear PSU / laptop rail Z = 920 .. 960
GUSSET_T = 6.0          # 6 mm plasma-cut steel heavy gantry gussets


def _base_t_gusset_plate(half_span: float = 135.0, height: float = 140.0, label: str = "stand_base_t_gusset_6mm") -> bd.Part:
    """Flat CNC plasma-cut 6 mm steel symmetrical inverted-T base gusset plate for 4040 gantry column."""
    pts = [
        (-half_span, 0.0),
        (half_span, 0.0),
        (half_span, 40.0),
        (20.0, height),
        (-20.0, height),
        (-half_span, 40.0),
    ]
    with bd.BuildSketch() as sk_out:
        bd.Polygon(*pts, align=None)
        bd.fillet(sk_out.vertices(), 6.0)
    cutouts = []
    for sx in (-1.0, 1.0):
        with bd.BuildSketch() as sk_c:
            bd.Polygon((sx * 36.0, 42.0), (sx * (half_span - 36.0), 42.0), (sx * 36.0, height - 38.0), align=None)
            bd.fillet(sk_c.vertices(), 6.0)
        cutouts.append(sk_c.sketch.face())
    with bd.BuildSketch() as sk_h:
        holes = [
            (-half_span + 22.0, 20.0), (-60.0, 20.0), (0.0, 20.0), (60.0, 20.0), (half_span - 22.0, 20.0),
            (0.0, 72.0), (0.0, height - 22.0),
        ]
        with bd.Locations(*holes):
            bd.Circle(HOLE_M8 / 2.0)
    face = sk_out.sketch.face() - (cutouts + list(sk_h.sketch.faces()))
    solid = bd.extrude(face, amount=GUSSET_T)
    solid.label = label
    return apply_plasma_steel(solid)


def _heavy_gusset_plate(leg: float = 130.0, label: str = "stand_gusset_6mm") -> bd.Part:
    """Flat CNC plasma-cut 6 mm steel heavy right-angle T-slot corner gusset plate."""
    arm_w = 40.0
    pts = [
        (0.0, 0.0),
        (leg, 0.0),
        (leg, arm_w),
        (arm_w, leg),
        (0.0, leg),
    ]
    with bd.BuildSketch() as sk:
        bd.Polygon(*pts, align=None)
        bd.fillet(sk.vertices(), 6.0)
        # Triangular plasma weight-relief cutout
        tri = [(34.0, 34.0), (leg - 32.0, 34.0), (34.0, leg - 32.0)]
        bd.Polygon(*tri, align=None, mode=bd.Mode.SUBTRACT)
    # Build clean filleted pocket
    with bd.BuildSketch() as sk_out:
        bd.Polygon(*pts, align=None)
        bd.fillet(sk_out.vertices(), 6.0)
    with bd.BuildSketch() as sk_in:
        bd.Polygon((38.0, 38.0), (leg - 34.0, 38.0), (38.0, leg - 34.0), align=None)
        bd.fillet(sk_in.vertices(), 6.0)
    with bd.BuildSketch() as sk_holes:
        for hx, hy in ((20.0, 20.0), (65.0, 20.0), (leg - 20.0, 20.0), (20.0, 65.0), (20.0, leg - 20.0)):
            with bd.Locations((hx, hy)):
                bd.Circle(HOLE_M8 / 2.0)
    face = sk_out.sketch.face() - ([sk_in.sketch.face()] + list(sk_holes.sketch.faces()))
    solid = bd.extrude(face, amount=GUSSET_T)
    solid.label = label
    return apply_plasma_steel(solid)


def _hoist_bracket_plate() -> bd.Part:
    """6 mm plasma-cut steel overhead safety-tether hoist tab bolted to gantry crossbar."""
    pts = [
        (-55.0, 0.0),
        (55.0, 0.0),
        (36.0, -68.0),
        (-36.0, -68.0),
    ]
    with bd.BuildSketch() as sk:
        bd.Polygon(*pts, align=None)
        bd.fillet(sk.vertices(), 10.0)
        # Central carabiner / tether eye (Ø26 mm)
        with bd.Locations((0.0, -40.0)):
            bd.Circle(13.0, mode=bd.Mode.SUBTRACT)
        # M8 mounting holes into bottom 4040 T-slot
        with bd.Locations((-35.0, -14.0), (35.0, -14.0)):
            bd.Circle(HOLE_M8 / 2.0, mode=bd.Mode.SUBTRACT)
    solid = bd.extrude(sk.sketch, amount=GUSSET_T)
    solid.label = "stand_hoist_bracket"
    return apply_plasma_steel(solid)


def _caster_assembly(x: float, y: float, label: str) -> list[bd.Part]:
    """Industrial 50 mm wheel swivel caster resting cleanly on Z = 0.0 up to Z = 70.0."""
    # Top steel mounting plate (Z = 64..70)
    plate = bd.Pos(x, y, 67.0) * bd.Box(48.0, 48.0, 6.0)
    plate.label = f"{label}_plate"
    apply_steel_hardware(plate)
    # Swivel stem (Z = 48..64)
    stem = bd.Pos(x, y, 48.0) * bd.Cylinder(12.0, 16.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    stem.label = f"{label}_stem"
    apply_steel_hardware(stem)
    # Rubber wheel (Ø48 mm, center Z = 24.0 -> bottom at exact Z = 0.0!)
    wheel = (
        bd.Pos(x, y, 24.0)
        * bd.Rot(0, 90, 0)
        * bd.Cylinder(24.0, 22.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.CENTER))
    )
    wheel.label = f"{label}_wheel"
    apply_rubber(wheel)
    return [plate, stem, wheel]


def build_test_stand_parts() -> list[bd.Part]:
    """Build all placed parts of the modular 4040 T-slot test stand."""
    parts: list[bd.Part] = []
    z_base_mid = BASE_Z0 + EXT_4040 / 2.0  # 90.0

    # 1. Left & Right 4040 Base Runners (Y = -360 .. +410, L = 770 mm, centered at X = ±430, Z = 70..110)
    runner_proto = extrusion_4040(770.0, label="stand_runner")
    for tag, sx in (("l", COL_X), ("r", -COL_X)):
        # Map local Z -> +Y: Plane(origin=(sx, -360, z_base_mid), x_dir=(1, 0, 0), z_dir=(0, 1, 0))
        r = bd.Location(bd.Plane(origin=(sx, -360.0, z_base_mid), x_dir=(1, 0, 0), z_dir=(0, 1, 0))) * runner_proto
        r.label = f"stand_base_runner_{tag}"
        parts.append(r)

    # 2. Rear Base 4040 Crossbar (X = -410 .. +410, L = 820 mm, Y = REAR_Y = 350, Z = 70..110)
    cross_proto = extrusion_4040(820.0, label="stand_crossbar")
    rear_bot = (
        bd.Location(bd.Plane(origin=(-410.0, REAR_Y, z_base_mid), x_dir=(0, 1, 0), z_dir=(1, 0, 0))) * cross_proto
    )
    rear_bot.label = "stand_rear_base_crossbar"
    parts.append(rear_bot)

    # 3. Four Swivel Casters under runner ends (Z = 0 .. 70)
    for c_tag, cx, cy in (
        ("fl", COL_X, -320.0),
        ("fr", -COL_X, -320.0),
        ("rl", COL_X, 370.0),
        ("rr", -COL_X, 370.0),
    ):
        parts.extend(_caster_assembly(cx, cy, f"caster_{c_tag}"))

    # 4. Dual Main Vertical 4040 Gantry Columns (X = ±430, Y = COL_Y = 100, Z = 110 .. 1860, L = 1750 mm)
    col_proto = extrusion_4040(GANTRY_Z0 - BASE_Z1, label="stand_gantry_col")
    for tag, sx in (("l", COL_X), ("r", -COL_X)):
        c = bd.Pos(sx, COL_Y, BASE_Z1) * col_proto
        c.label = f"stand_gantry_col_{tag}"
        parts.append(c)

    # 5. Overhead 4040 Gantry Beam (X = -450 .. +450, L = 900 mm, Y = COL_Y = 100, Z = 1860 .. 1900)
    top_beam = (
        bd.Location(bd.Plane(origin=(-450.0, COL_Y, GANTRY_Z0 + EXT_4040 / 2.0), x_dir=(0, 1, 0), z_dir=(1, 0, 0)))
        * extrusion_4040(900.0, label="stand_overhead_beam")
    )
    parts.append(top_beam)

    # 6. Rear Equipment / PSU Shelf Posts & Crossbar (Y = REAR_Y = 350, Z = 110 .. 960)
    post_proto = extrusion_4040(SHELF_Z0 - BASE_Z1, label="stand_rear_post")
    for tag, sx in (("l", COL_X), ("r", -COL_X)):
        p = bd.Pos(sx, REAR_Y, BASE_Z1) * post_proto
        p.label = f"stand_rear_post_{tag}"
        parts.append(p)
        # Horizontal tie-bar linking main column (Y=120) to rear post (Y=330) at Z = SHELF_Z0..SHELF_Z0+40
        tie = (
            bd.Location(bd.Plane(origin=(sx, COL_Y + 20.0, SHELF_Z0 + EXT_4040 / 2.0), x_dir=(1, 0, 0), z_dir=(0, 1, 0)))
            * extrusion_4040(REAR_Y - COL_Y - 40.0, label=f"stand_side_tie_{tag}")
        )
        parts.append(tie)

    rear_shelf_rail = (
        bd.Location(bd.Plane(origin=(-450.0, REAR_Y, SHELF_Z0 + EXT_4040 / 2.0), x_dir=(0, 1, 0), z_dir=(1, 0, 0)))
        * extrusion_4040(900.0, label="stand_psu_shelf_rail")
    )
    parts.append(rear_shelf_rail)

    # 7. CNC Plasma-Cut 6 mm Steel Heavy Corner Gusset Plates (outer column faces & overhead corners)
    t_proto = _base_t_gusset_plate()
    g_proto = _heavy_gusset_plate()
    for tag, sx in (("l", COL_X), ("r", -COL_X)):
        # Symmetrical inverted-T gusset on outer face of base-to-column joint (X = +450..+456 or -456..-450)
        x_out = sx + 20.0 if sx > 0 else sx - 20.0 - GUSSET_T
        g_base = bd.Location(bd.Plane(origin=(x_out, COL_Y, BASE_Z0), x_dir=(0, 1, 0), z_dir=(1, 0, 0))) * t_proto
        g_base.label = f"stand_base_t_gusset_{tag}"
        parts.append(g_base)

        # Overhead corner gusset on front face of gantry (Y = COL_Y - 20 - GUSSET_T .. COL_Y - 20)
        if sx > 0:
            g_top = (
                bd.Location(bd.Plane(origin=(sx + 20.0, COL_Y - 20.0, GANTRY_Z0 + 40.0), x_dir=(-1, 0, 0), z_dir=(0, -1, 0)))
                * g_proto
            )
        else:
            g_top = (
                bd.Location(bd.Plane(origin=(sx - 20.0, COL_Y - 20.0 - GUSSET_T, GANTRY_Z0 + 40.0), x_dir=(1, 0, 0), z_dir=(0, 1, 0)))
                * g_proto
            )
        g_top.label = f"stand_overhead_gusset_{tag}"
        parts.append(g_top)

    # 8. Overhead Safety-Tether Hoist Bracket (hanging downward below overhead beam Z = 1792 .. 1860!)
    # x_dir=(1,0,0), z_dir=(0,-1,0) -> y_dir = (0,-1,0)x(1,0,0) = (0,0,+1), so local Y in [-68..0] hangs DOWN!
    hoist = (
        bd.Location(bd.Plane(origin=(0.0, COL_Y + GUSSET_T / 2.0, GANTRY_Z0), x_dir=(1, 0, 0), z_dir=(0, -1, 0)))
        * _hoist_bracket_plate()
    )
    parts.append(hoist)

    return parts


@model
def test_stand():
    """Standalone modular 4040 T-slot assembly & calibration test stand."""
    return bd.Compound(children=build_test_stand_parts(), label="test_stand")


if __name__ == "__main__":
    test_stand()
