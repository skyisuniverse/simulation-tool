"""Zone 4: Twin 2,000 t LOX Spheres, 500 t LN2 Sphere, Starship 67 K Subcooler & Pad Cryo Pipe Rack."""

import math
import build123d as bd
from cad import model

from lib.constants import (
    COL_CONCRETE_DARK,
    COL_CRYO_SILVER,
    COL_HSI_ORANGE,
    COL_LN2_TEAL,
    COL_LOX_BLUE,
    COL_SPACEX_WHITE,
    COL_STEEL_DARK,
    COL_STEEL_MID,
    HUMANOID_VALVE_Z,
    PIPE_RACK_Z,
    Z3_PUMP_SKID_X,
    Z3_PUMP_SKID_Y,
    Z4_LN2_SPHERE_DIA,
    Z4_LN2_SPHERE_X,
    Z4_LN2_SPHERE_Y,
    Z4_LN2_SPHERE_Z,
    Z4_LOX_SPHERE_1_X,
    Z4_LOX_SPHERE_1_Y,
    Z4_LOX_SPHERE_2_X,
    Z4_LOX_SPHERE_2_Y,
    Z4_LOX_SPHERE_DIA,
    Z4_LOX_SPHERE_Z,
    Z4_SUBCOOLER_X,
    Z4_SUBCOOLER_Y,
    Z4_VAPORIZER_X,
    Z4_VAPORIZER_Y,
)
from lib.primitives import (
    box_on_z,
    cryo_valve_unit,
    cyl_on_z,
    horizontal_vessel,
    paint_aluminum,
    paint_powder,
    paint_stainless,
    pipe_run,
)


def _cryo_sphere(
    cx: float,
    cy: float,
    cz: float,
    diameter: float,
    num_legs: int,
    band_color: str,
    label: str,
):
    """Vacuum-perlite insulated cryogenic Horton sphere supported on equatorial tubular columns."""
    r = diameter / 2.0
    sphere = bd.Pos(cx, cy, cz) * bd.Sphere(r)
    # Top relief crown & instrumentation nozzle
    crown = cyl_on_z(750.0, 1200.0, cx, cy, cz + r - 120.0)
    shell = sphere + crown
    shell.label = f"{label}_shell"
    paint_powder(shell, COL_SPACEX_WHITE, finish="gloss")

    # Color-coded cryogenic fluid identification equatorial band ring (clear of sphere surface by 5 mm)
    band = bd.Pos(cx, cy, cz) * (bd.Cylinder(r + 75.0, 950.0) - bd.Cylinder(r + 5.0, 1000.0))
    band.label = f"{label}_fluid_band"
    paint_powder(band, band_color)

    # Equatorial support columns tangent to sphere outer radius descending cleanly to footings on Z=0
    # Zero Boolean subtraction needed -> tangent at r + leg_r + 80 mm (clears equatorial band!)
    leg_r = 380.0 if diameter > 15000.0 else 300.0
    bolt_r = r + leg_r + 85.0
    legs = None
    for i in range(num_legs):
        ang = 2.0 * math.pi * i / num_legs
        lx = cx + bolt_r * math.cos(ang)
        ly = cy + bolt_r * math.sin(ang)
        foot = cyl_on_z(leg_r + 220.0, 420.0, lx, ly, 0.0)
        col = cyl_on_z(leg_r, cz - 420.0 + 350.0, lx, ly, 420.0)
        cap = bd.Pos(lx, ly, cz + 350.0) * bd.Sphere(leg_r)
        leg_i = foot + col + cap
        legs = leg_i if legs is None else (legs + leg_i)
    legs.label = f"{label}_support_columns"
    paint_powder(legs, COL_STEEL_MID)

    # Bottom drain/fill sump nozzle column stopping cleanly 5 mm below sphere bottom
    sump = cyl_on_z(420.0, cz - r - 605.0, cx, cy, 600.0)
    sump.label = f"{label}_bottom_sump"
    paint_stainless(sump)

    return bd.Compound(children=[shell, band, legs, sump], label=label)


@model
def lox_subcooler_manifold_unit():
    """Standalone Starship 91 K -> 67 K LN2-Bath LOX Subcooler & Humanoid Valve Manifold.

    Reusable both in Zone 4 of the full plant and in the close-up detail scene!
    Centered at local (0, 0, 0) with valve manifold along the South face (Y = -2200).
    """
    parts = []
    # Heavy cryo steel skid frame
    skid = box_on_z(8800.0, 4400.0, 380.0, 0.0, 0.0, 0.0)
    skid.label = "subcooler_base_skid"
    paint_powder(skid, COL_STEEL_DARK)
    parts.append(skid)

    # Main vacuum-jacketed subatmospheric LN2-bath heat exchanger drum (0.22 bar / 65.5 K bath)
    # Shifted to X = -950 so right cap (+2650) clears the vacuum pumps (left face +2775) by 125 mm!
    bath = bd.Pos(-950.0, 650.0, 2350.0) * horizontal_vessel(1450.0, 7200.0, axis="X")
    # Saddles under bath drum (trimmed cleanly to bath OD)
    s_l = box_on_z(550.0, 2100.0, 1200.0, -2750.0, 650.0, 380.0) - (
        bd.Pos(-950.0, 650.0, 2350.0) * horizontal_vessel(1452.0, 7200.0, axis="X")
    )
    s_r = box_on_z(550.0, 2100.0, 1200.0, 850.0, 650.0, 380.0) - (
        bd.Pos(-950.0, 650.0, 2350.0) * horizontal_vessel(1452.0, 7200.0, axis="X")
    )
    bath.label = "ln2_bath_subcooler_vessel"
    paint_powder(bath, COL_SPACEX_WHITE)
    saddles = s_l + s_r
    saddles.label = "subcooler_saddles"
    paint_powder(saddles, COL_STEEL_MID)
    parts.extend([bath, saddles])

    # Twin dry-screw subatmospheric LN2 vacuum pumps (East end of skid)
    vac1 = box_on_z(1350.0, 1100.0, 1550.0, 3450.0, 1200.0, 380.0)
    vac2 = box_on_z(1350.0, 1100.0, 1550.0, 3450.0, -250.0, 380.0)
    vacs = vac1 + vac2
    vacs.label = "subatmospheric_ln2_vacuum_pumps"
    paint_powder(vacs, COL_LN2_TEAL)
    parts.append(vacs)

    # Front Humanoid-Accessible Cryogenic Valve Manifold (Y = -1750, Z = HUMANOID_VALVE_Z = 1150 mm!)
    # Flanged spool pipe segments cleanly terminating at each valve flange (vx +/- 253 mm -> zero overlap!)
    valve_xs = [-2600.0, -1000.0, 600.0, 2000.0]
    spool_spans = [
        (-3800.0, -2854.0),
        (-2346.0, -1254.0),
        (-746.0, 346.0),
        (854.0, 1746.0),
        (2254.0, 2800.0),
    ]
    for s_i, (x1, x2) in enumerate(spool_spans):
        parts.append(
            pipe_run(
                [(x1, -1750.0, HUMANOID_VALVE_Z), (x2, -1750.0, HUMANOID_VALVE_Z)],
                radius=135.0,
                label=f"subcooler_lox_spool_{s_i + 1}",
                color_hex=COL_LOX_BLUE,
            )
        )

    # 4 extended-stem cryogenic valves with HSI orange D-ring handwheels facing -Y
    for i, vx in enumerate(valve_xs):
        stanch = box_on_z(180.0, 220.0, HUMANOID_VALVE_Z - 135.0 - 380.0, vx, -1750.0, 380.0)
        stanch.label = f"subcooler_valve_stanchion_{i + 1}"
        paint_powder(stanch, COL_STEEL_MID)
        parts.append(stanch)
        parts.append(
            cryo_valve_unit(vx, -1750.0, z_pipe=HUMANOID_VALVE_Z, facing="-Y", label=f"subcooler_hv41{i + 1}")
        )

    # Local cryogenic pressure / temperature / O2-enrichment beacon tower on NW corner of manifold
    mon_post = box_on_z(320.0, 320.0, 2200.0, -4050.0, -1750.0, 380.0)
    mon_post.label = "subcooler_o2_safety_panel"
    paint_powder(mon_post, COL_HSI_ORANGE)
    parts.append(mon_post)

    return bd.Compound(children=parts, label="lox_subcooler_manifold_unit")


@model
def storage_and_subcooling():
    """Complete Zone 4: Twin 2,000 t LOX Spheres, 500 t LN2 Sphere, Subcooler, Vaporizers & Pad Rack."""
    lox_1 = _cryo_sphere(
        Z4_LOX_SPHERE_1_X, Z4_LOX_SPHERE_1_Y, Z4_LOX_SPHERE_Z, Z4_LOX_SPHERE_DIA, 8, COL_LOX_BLUE, "lox_sphere_2000t_north"
    )
    lox_2 = _cryo_sphere(
        Z4_LOX_SPHERE_2_X, Z4_LOX_SPHERE_2_Y, Z4_LOX_SPHERE_Z, Z4_LOX_SPHERE_DIA, 8, COL_LOX_BLUE, "lox_sphere_2000t_south"
    )
    ln2_s = _cryo_sphere(
        Z4_LN2_SPHERE_X, Z4_LN2_SPHERE_Y, Z4_LN2_SPHERE_Z, Z4_LN2_SPHERE_DIA, 6, COL_LN2_TEAL, "ln2_sphere_500t"
    )

    subcooler = bd.Pos(Z4_SUBCOOLER_X, Z4_SUBCOOLER_Y, 0.0) * lox_subcooler_manifold_unit().shape
    subcooler.label = "starship_lox_subcooler_skid"

    # Ambient Star-Fin Aluminum Vaporizer Bank (pressure-building + pad GN2 purge; wide perimeter for humanoid de-icing)
    vap_base = box_on_z(9400.0, 4800.0, 360.0, Z4_VAPORIZER_X, Z4_VAPORIZER_Y, 0.0)
    vap_base.label = "vaporizer_pad"
    paint_powder(vap_base, COL_CONCRETE_DARK, finish="matte")
    fins = None
    for ix in range(6):
        for iy in range(3):
            fx = Z4_VAPORIZER_X - 3750.0 + ix * 1500.0
            fy = Z4_VAPORIZER_Y - 1500.0 + iy * 1500.0
            col = cyl_on_z(240.0, 5600.0, fx, fy, 360.0)
            fin_x = box_on_z(720.0, 50.0, 5400.0, fx, fy, 460.0)
            fin_y = box_on_z(50.0, 720.0, 5400.0, fx, fy, 460.0)
            unit = col + fin_x + fin_y
            fins = unit if fins is None else (fins + unit)
    fins.label = "ambient_star_fin_vaporizers"
    paint_aluminum(fins, "#DCE3EA")

    # Overhead Vacuum-Jacketed Cryogenic Transfer Pipe Rack along Y = 2600 (North edge of Central Robot Spine)
    # Carries subcooled LOX (blue) & LN2 (teal) East off the pad to Starbase Orbital Tank Farm!
    rack_bents = None
    for rx in [14500.0, 21000.0, 27500.0, 34000.0, 40500.0, 46500.0]:
        p_n = box_on_z(240.0, 240.0, PIPE_RACK_Z + 400.0, rx, 3600.0, 0.0)
        p_s = box_on_z(240.0, 240.0, PIPE_RACK_Z + 400.0, rx, 2200.0, 0.0)
        beam = box_on_z(260.0, 1700.0, 240.0, rx, 2900.0, PIPE_RACK_Z - 240.0)
        bent = p_n + p_s + beam
        rack_bents = bent if rack_bents is None else (rack_bents + bent)
    rack_bents.label = "cryo_pipe_rack_supports"
    paint_powder(rack_bents, COL_STEEL_MID)

    # Main subcooled LOX export pipeline (from Zone 3 LOX Pump 1 -> Pipe Rack -> East Launch Pad Header)
    lox_main_pipe = pipe_run(
        [
            (Z3_PUMP_SKID_X - 1150.0, Z3_PUMP_SKID_Y + 500.0, 2785.0),
            (Z3_PUMP_SKID_X - 1150.0, 2600.0, 2785.0),
            (Z3_PUMP_SKID_X - 1150.0, 2600.0, PIPE_RACK_Z + 220.0),
            (47800.0, 2600.0, PIPE_RACK_Z + 220.0),
        ],
        radius=210.0,
        label="subcooled_lox_pad_export_header",
        color_hex=COL_LOX_BLUE,
    )

    # LN2 subcooling & pad purge export pipeline (from Zone 3 LN2 Pump -> Pipe Rack)
    ln2_main_pipe = pipe_run(
        [
            (Z3_PUMP_SKID_X + 1150.0, Z3_PUMP_SKID_Y + 500.0, 2585.0),
            (Z3_PUMP_SKID_X + 1150.0, 3200.0, 2585.0),
            (Z3_PUMP_SKID_X + 1150.0, 3200.0, PIPE_RACK_Z + 200.0),
            (47800.0, 3200.0, PIPE_RACK_Z + 200.0),
        ],
        radius=170.0,
        label="ln2_subcool_pad_export_header",
        color_hex=COL_LN2_TEAL,
    )

    # Branch line dropping into shifted LOX Subcooler bath (X = 38250)
    subcooler_branch = pipe_run(
        [
            (38250.0, 2600.0, PIPE_RACK_Z + 220.0),
            (38250.0, Z4_SUBCOOLER_Y + 650.0, PIPE_RACK_Z + 220.0),
            (38250.0, Z4_SUBCOOLER_Y + 650.0, 3810.0),
        ],
        radius=190.0,
        label="subcooler_lox_drop_line",
        color_hex=COL_LOX_BLUE,
    )

    return bd.Compound(
        children=[lox_1, lox_2, ln2_s, subcooler, vap_base, fins, rack_bents, lox_main_pipe, ln2_main_pipe, subcooler_branch],
        label="zone4_storage_and_subcooling",
    )


if __name__ == "__main__":
    storage_and_subcooling()
