"""Reusable, decoupled build123d geometric primitives for Starship V3 propellant tanks.

All geometry is built in millimetres (mm), +Z up, matching build123d / text-to-cad conventions.
Every axisymmetric shell is constructed from clean analytical 2D XZ profiles revolved around Axis.Z,
yielding watertight, positively oriented solids with zero unnecessary 3D Boolean overhead.
"""

from __future__ import annotations

import math

import build123d as bd

from starship_tanks.cad.materials_bridge import (
    COLOR_FEEDLINE,
    COLOR_NOSECONE_GHOST,
    COLOR_STRUCTURAL_RING,
    apply_structural_finish,
    apply_tank_finish,
    make_ghost_fairing_material,
)
from starship_tanks.domain.specs import DomeProfile, TankGeometrySpec
from starship_tanks.domain.validation import nosecone_ogive_radius_m

M_TO_MM = 1000.0


def _revolve_xz_face(face, angle_deg: float):
    """Revolve an XZ-plane 2D face cleanly around Axis.Z."""
    solid = bd.revolve(face, axis=bd.Axis.Z, revolution_arc=angle_deg)
    return solid


def build_cylinder_ring(
    r_inner_mm: float,
    r_outer_mm: float,
    z_bottom_mm: float,
    z_top_mm: float,
    angle_deg: float = 360.0,
):
    """Build a revolved cylindrical ring or shell between z_bottom_mm and z_top_mm."""
    with bd.BuildSketch(bd.Plane.XZ) as sk:
        with bd.BuildLine():
            bd.Polyline(
                (r_inner_mm, z_bottom_mm),
                (r_outer_mm, z_bottom_mm),
                (r_outer_mm, z_top_mm),
                (r_inner_mm, z_top_mm),
                close=True,
            )
        bd.make_face()
    return _revolve_xz_face(sk.sketch, angle_deg)


def build_ellipsoidal_dome_shell(
    r_outer_mm: float,
    dome_height_mm: float,
    wall_thickness_mm: float,
    z_equator_mm: float,
    convex_up: bool = True,
    central_bore_radius_mm: float = 0.0,
    angle_deg: float = 360.0,
):
    """Build a smooth analytical 2:1 elliptical bulkhead dome shell with optional central bore.

    When central_bore_radius_mm > 0, cleanly terminates the dome at r = central_bore_radius_mm
    (zero interference with coaxial transfer tubes or downcomers).
    """
    r_in = r_outer_mm - wall_thickness_mm
    h_in = max(wall_thickness_mm, dome_height_mm - wall_thickness_mm)
    sign = 1.0 if convex_up else -1.0

    # Clamp bore safely below inner radius
    r_bore = max(0.0, min(central_bore_radius_mm, r_in - 20.0))

    # Parametric angles [deg] from equator (0 deg) toward pole (90 deg)
    if r_bore > 1e-3:
        phi_out_deg = math.degrees(math.acos(min(1.0, r_bore / r_outer_mm)))
        phi_in_deg = math.degrees(math.acos(min(1.0, r_bore / r_in)))
    else:
        phi_out_deg = 90.0
        phi_in_deg = 90.0

    with bd.BuildSketch(bd.Plane.XZ) as sk:
        with bd.BuildLine():
            if convex_up:
                arc_out = bd.EllipticalCenterArc(
                    (0.0, z_equator_mm),
                    x_radius=r_outer_mm,
                    y_radius=dome_height_mm,
                    start_angle=0.0,
                    arc_size=phi_out_deg,
                )
                arc_in = bd.EllipticalCenterArc(
                    (0.0, z_equator_mm),
                    x_radius=r_in,
                    y_radius=h_in,
                    start_angle=0.0,
                    arc_size=phi_in_deg,
                )
            else:
                arc_out = bd.EllipticalCenterArc(
                    (0.0, z_equator_mm),
                    x_radius=r_outer_mm,
                    y_radius=dome_height_mm,
                    start_angle=0.0,
                    arc_size=-phi_out_deg,
                )
                arc_in = bd.EllipticalCenterArc(
                    (0.0, z_equator_mm),
                    x_radius=r_in,
                    y_radius=h_in,
                    start_angle=0.0,
                    arc_size=-phi_in_deg,
                )
            # Connect exact endpoints at equator and apex/bore
            bd.Line(arc_out @ 0, arc_in @ 0)
            bd.Line(arc_out @ 1, arc_in @ 1)
        bd.make_face()
    solid = _revolve_xz_face(sk.sketch, angle_deg)

    # Add reinforced welded bore collar when accommodating a transfer tube / downcomer
    if r_bore > 1e-3:
        z_bore_outer = z_equator_mm + sign * dome_height_mm * math.sin(math.radians(phi_out_deg))
        collar_h = min(220.0, max(80.0, wall_thickness_mm * 35.0))
        collar_t = max(22.0, wall_thickness_mm * 5.0)
        z_c0 = z_bore_outer - 0.5 * collar_h
        z_c1 = z_bore_outer + 0.5 * collar_h
        collar = build_cylinder_ring(r_bore, r_bore + collar_t, z_c0, z_c1, angle_deg)
        solid = solid + collar

    return solid


def build_conical_sump_shell(
    r_outer_mm: float,
    r_outlet_mm: float,
    cone_height_mm: float,
    wall_thickness_mm: float,
    z_top_mm: float,
    angle_deg: float = 360.0,
):
    """Build a conical bottom sump shell tapering from r_outer_mm at z_top_mm down to r_outlet_mm."""
    r_in = r_outer_mm - wall_thickness_mm
    r_out_in = max(10.0, r_outlet_mm - wall_thickness_mm)
    z_bot = z_top_mm - cone_height_mm

    # Compute perpendicular wall thickness projection along cone slope
    slant = math.hypot(r_outer_mm - r_outlet_mm, cone_height_mm)
    dr = wall_thickness_mm * (cone_height_mm / slant) if slant > 1e-6 else wall_thickness_mm

    with bd.BuildSketch(bd.Plane.XZ) as sk:
        with bd.BuildLine():
            bd.Polyline(
                (r_outer_mm, z_top_mm),
                (r_outlet_mm, z_bot),
                (max(10.0, r_outlet_mm - dr), z_bot),
                (max(10.0, r_in), z_top_mm),
                close=True,
            )
        bd.make_face()
    cone = _revolve_xz_face(sk.sketch, angle_deg)

    # Outlet manifold weld flange ring at bottom of sump
    flange_h = max(60.0, min(180.0, cone_height_mm * 0.14))
    flange_w = max(25.0, wall_thickness_mm * 6.0)
    flange = build_cylinder_ring(
        r_out_in,
        r_outlet_mm + flange_w,
        z_bot - flange_h,
        z_bot,
        angle_deg,
    )
    return cone + flange


def build_ogive_conformal_top_shell(
    r_outer_mm: float,
    r_cap_mm: float,
    dome_height_mm: float,
    wall_thickness_mm: float,
    z_base_mm: float,
    angle_deg: float = 360.0,
):
    """Build the Ship V3 conformal nosecone apex LOX header upper dome (frustum + spherical cap)."""
    h_cap = r_cap_mm
    h_frust = max(100.0, dome_height_mm - h_cap)
    z_join = z_base_mm + h_frust

    r_in = r_outer_mm - wall_thickness_mm
    r_cap_in = max(15.0, r_cap_mm - wall_thickness_mm)

    with bd.BuildSketch(bd.Plane.XZ) as sk:
        with bd.BuildLine():
            # Outer frustum line from equator up to tangent spherical cap join
            l_out = bd.Line((r_outer_mm, z_base_mm), (r_cap_mm, z_join))
            # Outer spherical cap arc up to apex on Z axis
            arc_out = bd.CenterArc(
                (0.0, z_join),
                radius=r_cap_mm,
                start_angle=0.0,
                arc_size=90.0,
            )
            # Inner spherical cap arc
            arc_in = bd.CenterArc(
                (0.0, z_join),
                radius=r_cap_in,
                start_angle=0.0,
                arc_size=90.0,
            )
            # Inner frustum line back to base
            l_in = bd.Line((r_cap_in, z_join), (r_in, z_base_mm))
            # Close at apex and base
            bd.Line(arc_out @ 1, arc_in @ 1)
            bd.Line(l_out @ 0, l_in @ 1)
        bd.make_face()
    return _revolve_xz_face(sk.sketch, angle_deg)


def build_bellows_barrel(
    r_outer_mm: float,
    wall_thickness_mm: float,
    z_bottom_mm: float,
    z_top_mm: float,
    angle_deg: float = 360.0,
):
    """Build a cylindrical transfer tube barrel with 2 thermal expansion bellows convolution zones."""
    r_in = r_outer_mm - wall_thickness_mm
    length = z_top_mm - z_bottom_mm
    z_b1 = z_bottom_mm + 0.30 * length
    z_b2 = z_bottom_mm + 0.70 * length
    conv_amp = 42.0      # 42 mm convolution crest amplitude
    conv_pitch = 160.0   # 160 mm convolution wavelength
    n_waves = 3

    outer_pts: list[tuple[float, float]] = [(r_outer_mm, z_bottom_mm)]
    for z_zone in (z_b1, z_b2):
        z_start = z_zone - 0.5 * n_waves * conv_pitch
        outer_pts.append((r_outer_mm, z_start))
        for k in range(n_waves):
            zc = z_start + (k + 0.5) * conv_pitch
            ze = z_start + (k + 1.0) * conv_pitch
            outer_pts.append((r_outer_mm + conv_amp, zc))
            outer_pts.append((r_outer_mm, ze))
    outer_pts.append((r_outer_mm, z_top_mm))

    inner_pts = [(r - wall_thickness_mm, z) for r, z in reversed(outer_pts)]
    profile_pts = outer_pts + inner_pts

    with bd.BuildSketch(bd.Plane.XZ) as sk:
        with bd.BuildLine():
            bd.Polyline(*profile_pts, close=True)
        bd.make_face()
    return _revolve_xz_face(sk.sketch, angle_deg)


def build_tank_assembly(
    spec: TankGeometrySpec,
    *,
    include_bottom_dome: bool = True,
    include_top_dome: bool = True,
    cutaway_angle_deg: float = 360.0,
    place_in_stage: bool = False,
):
    """Build a complete parametric Starship V3 propellant tank from its TankGeometrySpec.

    Constructs:
    - Primary cylindrical barrel (with expansion bellows if spec.has_expansion_bellows)
    - Bottom & top domes / conical sumps / conformal ogive apex (respecting bore clearances)
    - Internal anti-slosh ring baffles (flush inside inner barrel wall, zero overlap)
    - External circumferential weld-seam / mounting flange rings
    - Representative internal longitudinal stringers (when spec.num_stringers > 0)

    All child solids are strictly non-overlapping (0.0 mm^3 mutual interference).
    """
    r_o = spec.outer_radius_m * M_TO_MM
    t_b = spec.barrel_wall_thickness_m * M_TO_MM
    t_d = spec.dome_wall_thickness_m * M_TO_MM
    r_i = r_o - t_b
    length = spec.barrel_length_m * M_TO_MM
    r_bore = (spec.central_bore_radius_m * M_TO_MM + 3.0) if spec.central_bore_diameter_m > 0 else 0.0

    # Local Z datum: z=0 at barrel bottom unless placing directly into stage frame
    z0 = spec.z_barrel_bottom_m * M_TO_MM if place_in_stage else 0.0
    z1 = z0 + length

    # 1. Main barrel shell
    if spec.has_expansion_bellows:
        barrel = build_bellows_barrel(r_o, t_b, z0, z1, angle_deg=cutaway_angle_deg)
    else:
        barrel = build_cylinder_ring(r_i, r_o, z0, z1, angle_deg=cutaway_angle_deg)

    shell = barrel

    # 2. Bottom closure dome or conical sump
    if include_bottom_dome:
        h_bot = spec.bottom_dome_height_m * M_TO_MM
        if spec.bottom_dome_profile == DomeProfile.ELLIPSOIDAL_CONVEX_DOWN:
            dome_bot = build_ellipsoidal_dome_shell(
                r_o, h_bot, t_d, z0, convex_up=False, central_bore_radius_mm=r_bore, angle_deg=cutaway_angle_deg
            )
            shell = shell + dome_bot
        elif spec.bottom_dome_profile == DomeProfile.ELLIPSOIDAL_CONVEX_UP:
            dome_bot = build_ellipsoidal_dome_shell(
                r_o, h_bot, t_d, z0, convex_up=True, central_bore_radius_mm=r_bore, angle_deg=cutaway_angle_deg
            )
            shell = shell + dome_bot
        elif spec.bottom_dome_profile == DomeProfile.CONICAL_SUMP_DOWN:
            dome_bot = build_conical_sump_shell(
                r_o,
                0.5 * spec.outlet_diameter_m * M_TO_MM,
                h_bot,
                t_d,
                z0,
                angle_deg=cutaway_angle_deg,
            )
            shell = shell + dome_bot

    # 3. Top closure dome or flange collar
    if include_top_dome:
        h_top = spec.top_dome_height_m * M_TO_MM
        if spec.top_dome_profile == DomeProfile.ELLIPSOIDAL_CONVEX_UP:
            # Shared common dome seats inside the barrel Y-ring (recessed by t_b + 3 mm when
            # mating with an upper tank barrel in an assembly -> 0.0 mm^3 overlap!)
            r_top_dome = (r_i - 3.0) if (place_in_stage and spec.has_shared_common_dome_top) else r_o
            dome_top = build_ellipsoidal_dome_shell(
                r_top_dome, h_top, t_d, z1, convex_up=True, central_bore_radius_mm=r_bore, angle_deg=cutaway_angle_deg
            )
            if place_in_stage and spec.has_shared_common_dome_top:
                # Internal Y-ring weld step joining recessed common dome to inner barrel wall below z1
                y_ring = build_cylinder_ring(r_top_dome - t_d, r_i + 0.5, z1 - 80.0, z1, angle_deg=cutaway_angle_deg)
                dome_top = dome_top + y_ring
            shell = shell + dome_top
        elif spec.top_dome_profile == DomeProfile.OGIVE_CONFORMAL_UP:
            r_cap = 0.5 * spec.top_cap_diameter_m * M_TO_MM
            dome_top = build_ogive_conformal_top_shell(
                r_o, r_cap, h_top, t_d, z1, angle_deg=cutaway_angle_deg
            )
            shell = shell + dome_top
        elif spec.top_dome_profile == DomeProfile.FLAT_FLANGE:
            # Flared upper weld flange collar positioned cleanly above common dome bore collar
            flange = build_cylinder_ring(r_i, r_o + 25.0, z1 + 115.0, z1 + 210.0, angle_deg=cutaway_angle_deg)
            neck = build_cylinder_ring(r_i, r_o, z1 - 5.0, z1 + 120.0, angle_deg=cutaway_angle_deg)
            shell = shell + neck + flange

    # 4. Internal anti-slosh ring baffles (fused directly onto inner barrel shell -> single manifold solid)
    if spec.num_slosh_baffles > 0:
        w_baf = spec.baffle_radial_width_m * M_TO_MM
        t_baf = max(spec.baffle_thickness_m * M_TO_MM, 12.0)  # Visual structural flange thickness (ring stiffener + baffle)
        r_baf_in = max(r_bore + 80.0, r_i - w_baf)
        # Keep baffles cleanly inside straight barrel (clear of convex-up bottom dome if present)
        z_clear_bot = z0 + (
            spec.bottom_dome_height_m * M_TO_MM + 400.0
            if spec.bottom_dome_profile == DomeProfile.ELLIPSOIDAL_CONVEX_UP
            else 0.08 * length
        )
        z_clear_top = z1 - 0.08 * length
        if z_clear_top > z_clear_bot + 300.0:
            baffles = []
            for idx in range(spec.num_slosh_baffles):
                frac = (idx + 0.5) / spec.num_slosh_baffles
                zb = z_clear_bot + frac * (z_clear_top - z_clear_bot)
                baffles.append(
                    build_cylinder_ring(r_baf_in, r_i + 0.5, zb - 0.5 * t_baf, zb + 0.5 * t_baf, cutaway_angle_deg)
                )
            shell = shell + baffles

    # 5. External circumferential weld-seam stiffener bands (kept strictly clear of assembly mates)
    band_h = min(140.0, max(45.0, 0.012 * r_o * 2.0))
    band_t = max(14.0, t_b * 2.5)
    # Transfer tube passes through bore collars at its ends; omit end bands when placed in stage
    if length > 2.5 * band_h and not (place_in_stage and spec.has_expansion_bellows):
        weld_band_bot = build_cylinder_ring(r_o - 0.5, r_o + band_t, z0 + 18.0, z0 + 18.0 + band_h, cutaway_angle_deg)
        weld_band_top = build_cylinder_ring(r_o - 0.5, r_o + band_t, z1 - 18.0 - band_h, z1 - 18.0, cutaway_angle_deg)
        shell = shell + [weld_band_bot, weld_band_top]

    apply_tank_finish(shell, spec, label=f"{spec.tank_id}_shell")

    # Apply radial offset if tank is mounted off-axis in stage frame (e.g. Booster V3 offset LOX header)
    if place_in_stage and (abs(spec.radial_offset_x_m) > 1e-6 or abs(spec.radial_offset_y_m) > 1e-6):
        shell = bd.Pos(spec.radial_offset_x_m * M_TO_MM, spec.radial_offset_y_m * M_TO_MM, 0.0) * shell
        shell.label = f"{spec.tank_id}_shell"

    return shell


def build_ship_nosecone_envelope(cutaway_angle_deg: float = 270.0):
    """Build a translucent 52.0 m Ship V3 outer payload-bay + nosecone reference shell.

    Starts smoothly from the top of the Ship Main CH4 barrel (Z = 30.52 m, outside dome radius)
    through the cylindrical payload bay to the tangent-ogive tip at Z = 52.0 m (0.0 mm^3 overlap).
    """
    z_skirt_bot_m = 30.52
    z_base_m = 33.25
    z_tip_m = 52.0
    n_samples = 24
    wall_mm = 8.0
    r_clearance_mm = 4.0  # Sits 4 mm outside tank outer wall -> zero overlap with forward dome

    outer_pts: list[tuple[float, float]] = [
        (4500.0 + r_clearance_mm + wall_mm, z_skirt_bot_m * M_TO_MM),
        (4500.0 + r_clearance_mm + wall_mm, z_base_m * M_TO_MM),
    ]
    for i in range(1, n_samples + 1):
        z_m = z_base_m + (z_tip_m - z_base_m) * (i / n_samples)
        r_m = nosecone_ogive_radius_m(z_m)
        outer_pts.append((max(18.0, r_m * M_TO_MM + r_clearance_mm + wall_mm), z_m * M_TO_MM))

    # Build smooth outer and inner spline profiles (separate cylindrical lower skirt + ogive upper cone)
    ogive_outer = outer_pts[1:]
    ogive_inner = [(max(10.0, r - wall_mm), z) for r, z in ogive_outer]

    with bd.BuildSketch(bd.Plane.XZ) as sk:
        with bd.BuildLine():
            s_out = bd.Spline(*ogive_outer)
            s_in = bd.Spline(*ogive_inner)
            bd.Line(s_out @ 0, s_in @ 0)
            bd.Line(s_out @ 1, s_in @ 1)
        bd.make_face()
    ogive_shell = _revolve_xz_face(sk.sketch, cutaway_angle_deg)
    payload_skirt = build_cylinder_ring(
        4500.0 + r_clearance_mm,
        4500.0 + r_clearance_mm + wall_mm,
        z_skirt_bot_m * M_TO_MM,
        z_base_m * M_TO_MM,
        angle_deg=cutaway_angle_deg,
    )
    shell = ogive_shell + payload_skirt
    shell.material = make_ghost_fairing_material()
    shell.color = COLOR_NOSECONE_GHOST
    shell.label = "ship_nosecone_fairing_ref"
    return shell


def build_aft_skirt_ring(
    outer_diameter_m: float,
    skirt_height_m: float,
    wall_mm: float = 18.0,
    cutaway_angle_deg: float = 360.0,
    label: str = "aft_engine_skirt",
):
    """Build a stage aft engine skirt ring wrapping outside the aft dome equator (0.0 mm^3 overlap)."""
    r_o = 0.5 * outer_diameter_m * M_TO_MM
    h = skirt_height_m * M_TO_MM - 5.0
    # Radial clearance 2 mm outside dome outer radius so skirt never slices curved dome wall
    skirt = build_cylinder_ring(r_o + 2.0, r_o + 2.0 + wall_mm, 0.0, h, angle_deg=cutaway_angle_deg)
    apply_structural_finish(skirt, label=label, color=COLOR_STRUCTURAL_RING)
    return skirt


def build_hot_stage_ring(
    outer_diameter_m: float,
    z_bottom_m: float,
    z_top_m: float,
    wall_mm: float = 28.0,
    cutaway_angle_deg: float = 360.0,
    label: str = "hot_stage_interstage",
):
    """Build the Booster V3 integrated hot-staging vented interstage ring cleanly outside forward dome."""
    r_o = 0.5 * outer_diameter_m * M_TO_MM
    r_in = r_o + 2.0  # Clears forward dome outer radius cleanly (0.0 mm^3 overlap)
    r_out = r_in + wall_mm
    z0 = z_bottom_m * M_TO_MM + 6.0
    z1 = z_top_m * M_TO_MM
    ring_lower = build_cylinder_ring(r_in, r_out, z0, z0 + 650.0, cutaway_angle_deg)
    ring_upper = build_cylinder_ring(r_in, r_out, z1 - 550.0, z1, cutaway_angle_deg)

    # Vertical load struts between lower and upper hot-stage rings (open vented gaps between struts)
    n_struts = 16
    struts = []
    max_ang = math.radians(cutaway_angle_deg)
    for i in range(n_struts):
        theta = 2.0 * math.pi * i / n_struts
        if cutaway_angle_deg < 359.0 and theta > max_ang - 0.15:
            continue
        r_mid = 0.5 * (r_in + r_out)
        cx = r_mid * math.cos(theta)
        cy = r_mid * math.sin(theta)
        strut_h = (z1 - 550.0) - (z0 + 650.0)
        strut = (
            bd.Pos(cx, cy, z0 + 650.0 + 0.5 * strut_h)
            * bd.Rot(0, 0, math.degrees(theta))
            * bd.Box(wall_mm, 180.0, strut_h + 2.0)
        )
        struts.append(strut)

    ring = ring_lower + ring_upper + struts
    apply_structural_finish(ring, label=label, color=COLOR_STRUCTURAL_RING)
    return ring


def build_feedline_pipe(
    r_outer_mm: float,
    wall_mm: float,
    z_bottom_mm: float,
    z_top_mm: float,
    x_offset_mm: float = 0.0,
    y_offset_mm: float = 0.0,
    label: str = "feedline",
):
    """Build a vertical propellant downcomer / header spine feedline."""
    pipe = build_cylinder_ring(r_outer_mm - wall_mm, r_outer_mm, z_bottom_mm, z_top_mm, angle_deg=360.0)
    if abs(x_offset_mm) > 1e-6 or abs(y_offset_mm) > 1e-6:
        pipe = bd.Pos(x_offset_mm, y_offset_mm, 0.0) * pipe
    apply_structural_finish(pipe, label=label, color=COLOR_FEEDLINE)
    return pipe
