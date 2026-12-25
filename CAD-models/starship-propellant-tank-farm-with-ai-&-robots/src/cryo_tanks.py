"""Cryogenic propellant storage vessels and ambient vaporizer banks
for the Autonomous Starbase Propellant Tank Farm.

Models (1:1 scale, mm, +Z up, seated at Z = 0):
- vertical_lox_tank / vertical_lch4_tank: 9 m Starship-derived GSE cryo-shell silos
- horizontal_ln2_bullet / horizontal_lch4_bullet: 19 m vacuum-jacketed subcooler bullets
- ambient_vaporizer_bank: 6.4 m finned aluminum cryogenic vaporizer tower bank
"""

import math

import build123d as bd
from bd_materials import metals, plastics
from cad import model
from cad.build123d import materials

from constants import (
    COLORS,
    HBULLET_CENTER_Z,
    HBULLET_CYL_LEN,
    HBULLET_OD,
    VTANK_CYL_H,
    VTANK_DOME_H,
    VTANK_OD,
    VTANK_PEDESTAL_H,
    VTANK_PEDESTAL_OD,
    VTANK_SKIRT_H,
)


def _concrete_mat(hex_color: str):
    mat = plastics.phenolic()
    mat.pbr = mat.pbr.override(roughness=0.88, metalness=0.0)
    return mat, hex_color


def _build_vertical_cryo_tank(fluid: str) -> bd.Compound:
    is_lox = fluid.upper() == "LOX"
    accent_hex = COLORS["lox_blue"] if is_lox else COLORS["lch4_orange"]
    tag = "lox" if is_lox else "lch4"

    r_tank = VTANK_OD / 2.0  # 4500 mm
    r_ped = VTANK_PEDESTAL_OD / 2.0  # 5100 mm
    z_skirt_bot = VTANK_PEDESTAL_H  # 1000 mm
    z_cyl_bot = z_skirt_bot + VTANK_SKIRT_H  # 3400 mm
    z_cyl_top = z_cyl_bot + VTANK_CYL_H  # 22400 mm
    z_dome_top = z_cyl_top + VTANK_DOME_H  # 26400 mm
    r_crown = 1400.0  # flat top mounting crown radius for vent stack & rail

    # 1. Stepped reinforced concrete ring pedestal (Z = 0 .. 1000)
    ped_lower = bd.Cylinder(
        r_ped + 200.0,
        280.0,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    ped_upper = bd.Pos(0, 0, 280.0) * bd.Cylinder(
        r_ped,
        VTANK_PEDESTAL_H - 280.0,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    pedestal = ped_lower + ped_upper
    pedestal.label = f"{tag}_pedestal"
    pedestal.material, pedestal.color = _concrete_mat(COLORS["concrete_dark"])

    # 2. Structural steel base skirt with 12 external radial gussets (Z = 1000 .. 3400)
    skirt_cyl = bd.Pos(0, 0, z_skirt_bot) * bd.Cylinder(
        r_tank,
        VTANK_SKIRT_H,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    gussets = []
    for i in range(12):
        ang = i * 30.0 + 15.0  # offset 15 deg so -Y sensor box & downcomer stay clear
        g = bd.Box(
            480.0,
            180.0,
            VTANK_SKIRT_H - 200.0,
            align=(bd.Align.MIN, bd.Align.CENTER, bd.Align.MIN),
        )
        g = bd.Rot(0, 0, ang) * bd.Pos(r_tank - 40.0, 0, z_skirt_bot) * g
        gussets.append(g)
    skirt = skirt_cyl + gussets
    skirt.label = f"{tag}_support_skirt"
    skirt.material = materials.powder_coat(COLORS["steel_structural"], finish="satin")

    # 3. Main double-wall cryo-shell pressure vessel + smooth elliptical dome (Z = 3400 .. 26400)
    # Build smooth dome arc from (r_tank, z_cyl_top) to (r_crown, z_dome_top) using Bezier/Spline
    n_pts = 12
    dome_pts = []
    for k in range(n_pts + 1):
        t = (math.pi / 2.0) * (k / n_pts)
        rx = r_crown + (r_tank - r_crown) * math.cos(t)
        rz = z_cyl_top + VTANK_DOME_H * math.sin(t)
        dome_pts.append((rx, rz))

    with bd.BuildPart() as vessel_bp:
        with bd.BuildSketch(bd.Plane.XZ):
            with bd.BuildLine():
                bd.Line((0.0, z_cyl_bot), (r_tank, z_cyl_bot))
                bd.Line((r_tank, z_cyl_bot), (r_tank, z_cyl_top))
                bd.Spline(dome_pts)
                bd.Line((r_crown, z_dome_top), (0.0, z_dome_top))
                bd.Line((0.0, z_dome_top), (0.0, z_cyl_bot))
            bd.make_face()
        bd.revolve(axis=bd.Axis.Z, revolution_arc=360.0)
    vessel = vessel_bp.part
    vessel.label = f"{tag}_cryo_shell"
    vessel.material = materials.powder_coat(COLORS["cryo_white"], finish="satin")

    # 4. External stainless structural ring stiffeners (flush at R = r_tank, zero overlap)
    rings = []
    for z_ring in (6_600.0, 10_600.0, 14_600.0, 22_140.0):
        outer = bd.Pos(0, 0, z_ring) * bd.Cylinder(
            r_tank + 130.0,
            240.0,
            align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
        )
        inner = bd.Pos(0, 0, z_ring) * bd.Cylinder(
            r_tank + 2.0,
            240.0,
            align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
        )
        rings.append(outer - inner)
    ring_assembly = bd.Compound(children=rings, label=f"{tag}_ring_stiffeners")
    for r in rings:
        r.label = f"{tag}_ring"
        r.material = metals.stainless()
        r.color = COLORS["stainless_bright"]

    # 5. Fluid identification cryogenic color band (flush outside vessel R = 4502..4590)
    band_z = 18_400.0
    band_h = 1_800.0
    band = (
        bd.Pos(0, 0, band_z)
        * bd.Cylinder(
            r_tank + 90.0,
            band_h,
            align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
        )
        - bd.Pos(0, 0, band_z)
        * bd.Cylinder(
            r_tank + 2.0,
            band_h,
            align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
        )
    )
    band.label = f"{tag}_fluid_band"
    band.material = materials.powder_coat(accent_hex, finish="satin")

    # 6. Top vent / pressure relief valve stack + parapet ring (flush on z_dome_top = 26400)
    vent_flange = bd.Pos(0, 0, z_dome_top) * bd.Cylinder(
        820.0,
        180.0,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    prv_a = bd.Pos(-320.0, 0, z_dome_top + 180.0) * bd.Cylinder(
        180.0,
        1_350.0,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    prv_b = bd.Pos(320.0, 0, z_dome_top + 180.0) * bd.Cylinder(
        180.0,
        1_150.0,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    radar_cap = bd.Pos(0, 380.0, z_dome_top + 180.0) * bd.Cylinder(
        220.0,
        550.0,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    vent_stack = vent_flange + [prv_a, prv_b, radar_cap]
    vent_stack.label = f"{tag}_vent_relief_stack"
    vent_stack.material = metals.stainless()
    vent_stack.color = COLORS["stainless_brushed"]

    # Safety top parapet ring (flush on z_dome_top, outer R = 1360)
    rail_ring = (
        bd.Pos(0, 0, z_dome_top + 950.0)
        * bd.Cylinder(
            1360.0,
            80.0,
            align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
        )
        - bd.Pos(0, 0, z_dome_top + 950.0)
        * bd.Cylinder(
            1280.0,
            80.0,
            align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
        )
    )
    rail_posts = []
    for i in range(8):
        ang = math.radians(i * 45.0)
        px = 1320.0 * math.cos(ang)
        py = 1320.0 * math.sin(ang)
        rail_posts.append(
            bd.Pos(px, py, z_dome_top)
            * bd.Cylinder(
                35.0,
                950.0,
                align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
            )
        )
    parapet = rail_ring + rail_posts
    parapet.label = f"{tag}_top_rail"
    parapet.material = materials.powder_coat(COLORS["safety_yellow"], finish="satin")

    # 7. External vacuum-jacketed transfer downcomer pipe + standoffs (at Y = -4860, clear of rings!)
    pipe_y = -(r_tank + 360.0)  # -4860 mm
    pipe_r = 190.0
    downcomer = bd.Pos(0, pipe_y, 2_200.0) * bd.Cylinder(
        pipe_r,
        19_800.0,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    # Standoff brackets tangent outside r_tank+2 and pipe
    standoffs = []
    for sz in (4_200.0, 8_600.0, 12_600.0, 16_600.0, 21_200.0):
        standoffs.append(
            bd.Pos(0, -(r_tank + 182.0), sz)
            * bd.Box(
                220.0,
                356.0,
                160.0,
                align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.CENTER),
            )
        )
    pipe_sys = downcomer + standoffs
    pipe_sys.label = f"{tag}_downcomer"
    pipe_sys.material = metals.stainless()
    pipe_sys.color = accent_hex

    # 8. Lower robotic telemetry & valve access cabinet sitting flush on pedestal (Z = 1000..2200)
    # Placed at Y = -4780 (completely clear of skirt R = 4500, within pedestal R = 5100!)
    sensor_box = bd.Pos(0, -4_790.0, z_skirt_bot) * bd.Box(
        900.0,
        460.0,
        1_150.0,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    sensor_box.label = f"{tag}_telemetry_box"
    sensor_box.material = materials.powder_coat(COLORS["steel_dark"], finish="satin")

    children = [
        pedestal,
        skirt,
        vessel,
        ring_assembly,
        band,
        vent_stack,
        parapet,
        pipe_sys,
        sensor_box,
    ]
    return bd.Compound(children=children, label=f"vertical_{tag}_tank")


def _build_horizontal_cryo_bullet(fluid: str) -> bd.Compound:
    is_ln2 = fluid.upper() == "LN2"
    accent_hex = COLORS["ln2_teal"] if is_ln2 else COLORS["lch4_orange"]
    tag = "ln2" if is_ln2 else "lch4"

    r_bul = HBULLET_OD / 2.0  # 1900 mm
    half_cyl = HBULLET_CYL_LEN / 2.0  # 7600 mm
    zc = HBULLET_CENTER_Z  # 3200 mm

    # 1. Horizontal pressure vessel (cylinder + twin hemispherical domes along X)
    cyl = bd.Pos(-half_cyl, 0, zc) * bd.Rot(0, 90, 0) * bd.Cylinder(
        r_bul,
        HBULLET_CYL_LEN,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    dome_l = bd.Pos(-half_cyl, 0, zc) * bd.Sphere(r_bul)
    dome_r = bd.Pos(half_cyl, 0, zc) * bd.Sphere(r_bul)
    vessel = cyl + [dome_l, dome_r]
    vessel.label = f"{tag}_bullet_vessel"
    vessel.material = materials.powder_coat(COLORS["cryo_white"], finish="satin")

    # 2. Fluid-code accent collars (flush outside R = r_bul + 2 .. r_bul + 65)
    bands = []
    for bx in (-3_400.0, 3_400.0):
        outer = bd.Pos(bx, 0, zc) * bd.Rot(0, 90, 0) * bd.Cylinder(r_bul + 65.0, 950.0)
        inner = bd.Pos(bx, 0, zc) * bd.Rot(0, 90, 0) * bd.Cylinder(r_bul + 2.0, 950.0)
        b = outer - inner
        b.label = f"{tag}_bullet_band"
        b.material = materials.powder_coat(accent_hex, finish="satin")
        bands.append(b)

    # 3. Twin reinforced concrete saddles at X = +-5200 with curved cradle cutout (R = r_bul + 4)
    cutout_cyl = bd.Pos(-half_cyl, 0, zc) * bd.Rot(0, 90, 0) * bd.Cylinder(
        r_bul + 4.0,
        HBULLET_CYL_LEN,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    saddles = []
    for sx, side in ((-5_200.0, "west"), (5_200.0, "east")):
        block = bd.Pos(sx, 0, 0) * bd.Box(
            900.0,
            4_100.0,
            2_750.0,
            align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
        )
        foot = bd.Pos(sx, 0, 0) * bd.Box(
            1_400.0,
            4_600.0,
            320.0,
            align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
        )
        saddle = (block + foot) - cutout_cyl
        saddle.label = f"{tag}_saddle_{side}"
        saddle.material, saddle.color = _concrete_mat(COLORS["concrete_dark"])
        saddles.append(saddle)

    # 4. Top pressure-relief / instrumentation turret (sits tangent above Z = zc + r_bul = 5100)
    z_top = zc + r_bul + 2.0
    turret_base = bd.Pos(0, 0, z_top) * bd.Box(
        1_800.0,
        700.0,
        550.0,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    vent_1 = bd.Pos(-450.0, 0, z_top + 550.0) * bd.Cylinder(
        130.0,
        850.0,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    vent_2 = bd.Pos(450.0, 0, z_top + 550.0) * bd.Cylinder(
        130.0,
        650.0,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    turret = turret_base + [vent_1, vent_2]
    turret.label = f"{tag}_bullet_relief_turret"
    turret.material = metals.stainless()
    turret.color = COLORS["stainless_bright"]

    # 5. Ground-mounted autonomous cryo-control & purge manifold box at south side (Y = -2350)
    ctrl_box = bd.Pos(0, -2_380.0, 0) * bd.Box(
        1_800.0,
        680.0,
        1_650.0,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    ctrl_box.label = f"{tag}_bullet_control_cabinet"
    ctrl_box.material = materials.powder_coat(COLORS["steel_structural"], finish="satin")

    return bd.Compound(
        children=[vessel, *bands, *saddles, turret, ctrl_box],
        label=f"horizontal_{tag}_bullet",
    )


def _build_ambient_vaporizer_bank() -> bd.Compound:
    """Ambient finned-aluminum cryogenic vaporizer tower bank (3.2 m x 8.0 m x 6.4 m)."""
    # 1. Concrete foundation plinth (Z = 0 .. 350)
    plinth = bd.Box(
        3_200.0,
        8_000.0,
        350.0,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    plinth.label = "vaporizer_plinth"
    plinth.material, plinth.color = _concrete_mat(COLORS["concrete_dark"])

    # 2. Structural steel base skid (Z = 350 .. 750)
    rail_l = bd.Pos(-1_300.0, 0, 350.0) * bd.Box(
        260.0,
        7_600.0,
        400.0,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    rail_r = bd.Pos(1_300.0, 0, 350.0) * bd.Box(
        260.0,
        7_600.0,
        400.0,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    crosses = [
        bd.Pos(0, cy, 350.0)
        * bd.Box(
            2_340.0,
            240.0,
            340.0,
            align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
        )
        for cy in (-3_400.0, -1_700.0, 0.0, 1_700.0, 3_400.0)
    ]
    skid = rail_l + [rail_r, *crosses]
    skid.label = "vaporizer_frame"
    skid.material = materials.powder_coat(COLORS["steel_structural"], finish="satin")

    # 3. 3 x 7 array of extruded star-finned aluminum vaporizer columns (Z = 750 .. 6050)
    # Build one crisp cruciform-finned column, then place cleanly in a Compound (shared B-rep!)
    col_h = 5_300.0
    fin_a = bd.Box(
        460.0,
        110.0,
        col_h,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    fin_b = bd.Box(
        110.0,
        460.0,
        col_h,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    core = bd.Cylinder(
        115.0,
        col_h,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    col_shape = fin_a + [fin_b, core]
    col_shape.material = metals.aluminum()
    col_shape.color = COLORS["stainless_bright"]

    cols = []
    idx = 0
    for cx in (-950.0, 0.0, 950.0):
        for cy in (-3_000.0, -2_000.0, -1_000.0, 0.0, 1_000.0, 2_000.0, 3_000.0):
            idx += 1
            c = bd.Pos(cx, cy, 750.0) * col_shape
            c.label = f"fin_col_{idx:02d}"
            cols.append(c)
    fin_array = bd.Compound(children=cols, label="vaporizer_fin_array")

    # 4. Top cryogenic collector header frame (Z = 6050 .. 6400)
    hdr_pipes = []
    for cx in (-950.0, 0.0, 950.0):
        hdr_pipes.append(
            bd.Pos(cx, 0, 6_210.0)
            * bd.Rot(90, 0, 0)
            * bd.Cylinder(130.0, 6_400.0)
        )
    cross_hdr = bd.Pos(0, 3_200.0, 6_210.0) * bd.Rot(0, 90, 0) * bd.Cylinder(150.0, 2_200.0)
    header = hdr_pipes[0] + [hdr_pipes[1], hdr_pipes[2], cross_hdr]
    header.label = "vaporizer_top_header"
    header.material = metals.aluminum()
    header.color = COLORS["cryo_white"]

    return bd.Compound(
        children=[plinth, skid, fin_array, header],
        label="ambient_vaporizer_bank",
    )


@model
def vertical_lox_tank():
    return _build_vertical_cryo_tank("LOX")


@model
def vertical_lch4_tank():
    return _build_vertical_cryo_tank("LCH4")


@model
def horizontal_ln2_bullet():
    return _build_horizontal_cryo_bullet("LN2")


@model
def horizontal_lch4_bullet():
    return _build_horizontal_cryo_bullet("LCH4")


@model
def ambient_vaporizer_bank():
    return _build_ambient_vaporizer_bank()


if __name__ == "__main__":
    vertical_lox_tank()
    vertical_lch4_tank()
    horizontal_ln2_bullet()
    horizontal_lch4_bullet()
    ambient_vaporizer_bank()
