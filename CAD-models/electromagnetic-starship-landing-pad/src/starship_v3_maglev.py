"""SpaceX Starship Block 3 (V3) Upper Stage with Electromagnetic Levitation Base Interface.

Includes:
- 52 m tall x 9 m diameter stainless steel 304L monocoque hull with exact C1-tangent ogive nosecone
- Windward ceramic TPS heatshield shell (+35 mm standoff, zero interference)
- Forward & aft aerodynamic flaps (Block 3 leeward-shifted geometry)
- 3x Sea-Level Raptor 3 + 3x Vacuum Raptor 3 (RVac) engines recessed in aft skirt
- Vehicle-side Maglev hardware (+11.2 t flight mass budget):
  * Cryo-chilled 32-segment laminated Al-Cu Aft Reaction Band (engages pad vertical LIM/LSM stators)
  * Base Annular HTS/Eddy-Current Levitation Collar (leaves 7.3 m central clear bore for Raptor plumes)
  * 4x hardened Ti-6Al-4V cradle load-bearing pads at 45/135/225/315 deg
"""

import math

import build123d as bd
from bd_materials import metals, resins
from cad import model
from cad.build123d import materials

from lib.specs import (
    BASE_COLLAR_HEIGHT,
    BASE_COLLAR_INNER_R,
    BASE_COLLAR_OUTER_R,
    CRADLE_ANGLES_DEG,
    RAPTOR_SL_EXIT_DIA,
    RAPTOR_SL_LENGTH,
    RAPTOR_SL_RING_RADIUS,
    RAPTOR_VAC_EXIT_DIA,
    RAPTOR_VAC_LENGTH,
    RAPTOR_VAC_RING_RADIUS,
    REACTION_BAND_HEIGHT,
    REACTION_BAND_OUTER_R,
    REACTION_BAND_SLATS,
    REACTION_BAND_Z_BOTTOM,
    SHIP_BARREL_HEIGHT,
    SHIP_SKIRT_HEIGHT,
    SHIP_TOTAL_HEIGHT,
    STARSHIP_RADIUS,
)


def _ogive_geometry(radius: float, barrel_h: float, total_h: float, nose_cap_r: float):
    """Exact C1-tangent circular ogive joining vertical barrel wall to spherical nosecap."""
    zc_cap = total_h - nose_cap_r
    dz = zc_cap - barrel_h
    # Solve (rho - radius)^2 + dz^2 = (rho - nose_cap_r)^2
    rho = (radius**2 + dz**2 - nose_cap_r**2) / (2.0 * (radius - nose_cap_r))
    xc_ogive = radius - rho
    # Tangent point lies on line from (xc_ogive, barrel_h) through (0, zc_cap)
    dx_c = 0.0 - xc_ogive
    dz_c = zc_cap - barrel_h
    dist = math.hypot(dx_c, dz_c)
    ux, uz = dx_c / dist, dz_c / dist
    xt = xc_ogive + rho * ux
    zt = barrel_h + rho * uz
    # Midpoint on ogive arc for ThreePointArc
    ang0 = 0.0
    ang1 = math.atan2(dz_c, dx_c)
    ang_m = 0.5 * (ang0 + ang1)
    xm = xc_ogive + rho * math.cos(ang_m)
    zm = barrel_h + rho * math.sin(ang_m)
    # Midpoint on nosecap arc from (xt, zt) to (0, total_h)
    ang_cap0 = math.atan2(zt - zc_cap, xt)
    ang_cap1 = math.pi / 2.0
    ang_capm = 0.5 * (ang_cap0 + ang_cap1)
    xcm = nose_cap_r * math.cos(ang_capm)
    zcm = zc_cap + nose_cap_r * math.sin(ang_capm)
    return (xt, zt), (xm, zm), (xcm, zcm)


def _build_raptor_bell(exit_dia: float, length: float, label: str, nozzle_color: str) -> bd.Solid:
    """Single Raptor 3 engine: smooth parabolic bell nozzle + compact integrated powerhead."""
    r_exit = exit_dia / 2.0
    r_throat = r_exit * 0.30
    r_head = r_exit * 0.44
    h_throat = length * 0.76
    wall = max(35.0, r_exit * 0.045)

    bell_outer = [
        (r_exit, 0.0),
        (r_exit * 0.82, h_throat * 0.35),
        (r_exit * 0.54, h_throat * 0.72),
        (r_throat, h_throat),
    ]
    bell_inner = [
        (r_throat - wall, h_throat - 80.0),
        (r_exit * 0.54 - wall, h_throat * 0.72 - 20.0),
        (r_exit * 0.82 - wall, h_throat * 0.35),
        (r_exit - wall, 0.0),
    ]
    with bd.BuildSketch(bd.Plane.XZ) as sk:
        with bd.BuildLine():
            bd.Spline(bell_outer)
            bd.Line((r_throat, h_throat), (r_head, length * 0.86))
            bd.Line((r_head, length * 0.86), (r_head * 0.90, length))
            bd.Line((r_head * 0.90, length), (0.0, length))
            bd.Line((0.0, length), (0.0, h_throat - 80.0))
            bd.Line((0.0, h_throat - 80.0), bell_inner[0])
            bd.Spline(bell_inner)
            bd.Line(bell_inner[-1], bell_outer[0])
        bd.make_face()
    solid = bd.revolve(sk.sketch.face(), axis=bd.Axis.Z, revolution_arc=360)
    solid.label = label
    mat = metals.alloy_steel()
    mat.pbr = mat.pbr.override(roughness=0.32, metalness=0.88)
    solid.material = mat
    solid.color = nozzle_color
    return solid


@model
def raptor3_sl():
    """Raptor 3 Sea-Level engine (~2.75 MN thrust, 1.3 m exit dia, 3.1 m length)."""
    return _build_raptor_bell(RAPTOR_SL_EXIT_DIA, RAPTOR_SL_LENGTH, "raptor3_sl", "#464d56")


@model
def raptor3_vac():
    """Raptor 3 Vacuum (RVac) engine (~2.70 MN thrust, 2.4 m exit dia, 3.8 m length)."""
    return _build_raptor_bell(RAPTOR_VAC_EXIT_DIA, RAPTOR_VAC_LENGTH, "raptor3_vac", "#3b3f47")


def _build_hull() -> bd.Solid:
    """52 m stainless steel 304L Starship V3 monocoque with hollow recessed aft engine bay."""
    r = STARSHIP_RADIUS
    r_inner_skirt = r - 180.0  # 180 mm structural skirt wall / stringer ring envelope
    z_skirt_bot = BASE_COLLAR_HEIGHT
    z_dome = SHIP_SKIRT_HEIGHT
    z_barrel = SHIP_BARREL_HEIGHT
    z_top = SHIP_TOTAL_HEIGHT
    nose_r = 620.0

    (xt, zt), (xm, zm), (xcm, zcm) = _ogive_geometry(r, z_barrel, z_top, nose_r)

    with bd.BuildSketch(bd.Plane.XZ) as sk:
        with bd.BuildLine():
            # Hollow aft engine bay underside up to thrust dome at z_dome
            bd.Line((0.0, z_dome), (r_inner_skirt, z_dome))
            bd.Line((r_inner_skirt, z_dome), (r_inner_skirt, z_skirt_bot))
            bd.Line((r_inner_skirt, z_skirt_bot), (r, z_skirt_bot))
            bd.Line((r, z_skirt_bot), (r, z_barrel))
            bd.ThreePointArc((r, z_barrel), (xm, zm), (xt, zt))
            bd.ThreePointArc((xt, zt), (xcm, zcm), (0.0, z_top))
            bd.Line((0.0, z_top), (0.0, z_dome))
        bd.make_face()

    hull = bd.revolve(sk.sketch.face(), axis=bd.Axis.Z, revolution_arc=360)
    hull.label = "starship_hull"
    mat = metals.stainless()
    mat.pbr = mat.pbr.override(roughness=0.28, metalness=0.72)
    hull.material = mat
    hull.color = "#dce2e8"
    return hull


def _build_tps_heatshield() -> bd.Solid:
    """Windward black hexagonal ceramic TPS heatshield covering -X half (172 deg arc)."""
    gap = 20.0  # 20 mm thermal blanket / tile mounting standoff outside R=4500 hull
    thick = 45.0
    r_in = STARSHIP_RADIUS + gap
    r_out = r_in + thick
    z_bot = REACTION_BAND_Z_BOTTOM + REACTION_BAND_HEIGHT + 40.0  # Starts cleanly above reaction band
    z_barrel = SHIP_BARREL_HEIGHT
    z_top_in = SHIP_TOTAL_HEIGHT + gap
    z_top_out = SHIP_TOTAL_HEIGHT + gap + thick
    nose_in = 620.0 + gap
    nose_out = nose_in + thick

    (xti, zti), (xmi, zmi), _ = _ogive_geometry(r_in, z_barrel, z_top_in, nose_in)
    (xto, zto), (xmo, zmo), _ = _ogive_geometry(r_out, z_barrel, z_top_out, nose_out)

    # Stop cleanly at the ogive-to-nosecap tangent circle (avoids near-pole sliver & chord overlap)
    with bd.BuildSketch(bd.Plane.XZ) as sk:
        with bd.BuildLine():
            bd.Line((r_in, z_bot), (r_out, z_bot))
            bd.Line((r_out, z_bot), (r_out, z_barrel))
            bd.ThreePointArc((r_out, z_barrel), (xmo, zmo), (xto, zto))
            bd.Line((xto, zto), (xti, zti))
            bd.ThreePointArc((xti, zti), (xmi, zmi), (r_in, z_barrel))
            bd.Line((r_in, z_barrel), (r_in, z_bot))
        bd.make_face()

    # Revolve 172 deg centered on -X (azimuth 94 deg to 266 deg)
    tps_raw = bd.revolve(sk.sketch.face(), axis=bd.Axis.Z, revolution_arc=172.0)
    tps = bd.Rot(0, 0, 94.0) * tps_raw
    tps.label = "tps_heatshield"
    mat = resins.ceramic()
    mat.pbr = mat.pbr.override(roughness=0.78, metalness=0.08)
    tps.material = mat
    tps.color = "#1f2226"
    return tps


def _ogive_radius_at_z(z: float, radius: float, barrel_h: float, total_h: float, nose_cap_r: float) -> float:
    """Return exact outer radius of the tangent ogive at elevation z."""
    if z <= barrel_h:
        return radius
    zc_cap = total_h - nose_cap_r
    dz = zc_cap - barrel_h
    rho = (radius**2 + dz**2 - nose_cap_r**2) / (2.0 * (radius - nose_cap_r))
    xc_ogive = radius - rho
    dz_z = z - barrel_h
    return xc_ogive + math.sqrt(max(0.0, rho**2 - dz_z**2))


def _build_flap_pair(
    z_bot: float,
    root_len: float,
    tip_len: float,
    span: float,
    thick: float,
    sweep_z: float,
    r_root_bot: float,
    r_root_top: float,
    leeward_angle_deg: float,
    prefix: str,
) -> list:
    """Build port and starboard aerodynamic flaps following local hull radius outside TPS."""
    with bd.BuildSketch(bd.Plane.YZ) as sk:
        pts = [
            (r_root_bot, z_bot),
            (r_root_bot + span, z_bot + sweep_z),
            (r_root_top + span * 0.85, z_bot + sweep_z + tip_len),
            (r_root_top, z_bot + root_len),
        ]
        bd.Polygon(*pts, align=None)
    flap_raw = bd.extrude(sk.sketch.face(), amount=thick / 2.0, both=True)
    # Tapered hinge fairing bar spanning along root line (centered outward so inner edge clears hull)
    dx_r = r_root_top - r_root_bot
    dz_r = root_len
    hinge_len = math.hypot(dx_r, dz_r) * 0.90
    tilt_deg = math.degrees(math.atan2(dx_r, dz_r))
    hinge_r = 185.0
    mid_r = 0.5 * (r_root_bot + r_root_top) + hinge_r + 15.0
    mid_z = z_bot + 0.5 * root_len
    hinge = bd.Pos(0.0, mid_r, mid_z) * bd.Rot(-tilt_deg, 0.0, 0.0) * bd.Cylinder(
        radius=hinge_r, height=hinge_len
    )
    flap_proto = flap_raw + hinge

    mat = resins.ceramic()
    mat.pbr = mat.pbr.override(roughness=0.68, metalness=0.12)

    parts = []
    for side in ("port", "stbd"):
        rot_deg = -leeward_angle_deg if side == "port" else 180.0 + leeward_angle_deg
        part = bd.Rot(0, 0, rot_deg) * flap_proto
        part.label = f"{prefix}_{side}"
        part.material = mat
        part.color = "#262a30"
        parts.append(part)
    return parts


def _build_maglev_vehicle_hardware() -> bd.Compound:
    """Vehicle-side electromagnetic arrestor & levitation interface (+11.2 t flight budget).

    1. Cryo-chilled Laminated Al-Cu Aft Reaction Band (32 discrete copper-alloy stator bars
       around the lower 5.4 m aft skirt, +8x electrical conductivity when chilled to 80 K by
       closed-loop N2/He heat exchange with the subcooled LOX sump).
    2. Upper & Lower Cryo-Chiller Toroidal Manifolds feeding the reaction band.
    3. Base Annular HTS/Eddy-Current Levitation Collar (Z = 0..750 mm, R = 3,650..4,720 mm)
       with recessed copper-REBCO flux reaction face and 4 Ti-6Al-4V zero-shock cradle load pads.
    """
    children = []

    # 1. Base Annular Levitation Collar Housing (Z = 180..745 mm, leaves 5 mm clearance to hull skirt)
    collar_body = bd.Pos(0, 0, 180.0) * (
        bd.Cylinder(BASE_COLLAR_OUTER_R, BASE_COLLAR_HEIGHT - 185.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
        - bd.Cylinder(BASE_COLLAR_INNER_R, BASE_COLLAR_HEIGHT - 185.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    )
    collar_body.label = "base_collar_shroud"
    ti_mat = metals.titanium()
    ti_mat.pbr = ti_mat.pbr.override(roughness=0.38, metalness=0.82)
    collar_body.material = ti_mat
    collar_body.color = "#5a636e"
    children.append(collar_body)

    # 2. Active Underside HTS/Copper Reaction Ring (Z = 0..176 mm, flush at vehicle Z=0 datum)
    reaction_ring = (
        bd.Cylinder(BASE_COLLAR_OUTER_R - 80.0, 176.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
        - bd.Cylinder(BASE_COLLAR_INNER_R + 80.0, 176.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    )
    reaction_ring.label = "base_hts_reaction_ring"
    cu_mat = metals.copper()
    cu_mat.pbr = cu_mat.pbr.override(roughness=0.25, metalness=0.94)
    reaction_ring.material = cu_mat
    reaction_ring.color = "#c87533"
    children.append(reaction_ring)

    # 3. 4x Hardened Ti-6Al-4V Cradle Load Pads (flush at Z = 0..176 mm outside the reaction ring rim)
    pad_proto = bd.Box(
        340.0, 720.0, 176.0,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    pad_mat = materials.powder_coat("#d96b27", finish="satin")  # High-vis aerospace orange hardpoint marker
    pad_proto.material = pad_mat
    pad_proto.color = "#d96b27"
    for i, ang in enumerate(CRADLE_ANGLES_DEG):
        rad = math.radians(ang)
        r_pad = BASE_COLLAR_OUTER_R + 175.0
        pad = bd.Pos(r_pad * math.cos(rad), r_pad * math.sin(rad), 0.0) * bd.Rot(0, 0, ang) * pad_proto
        pad.label = f"cradle_load_pad_{i + 1}"
        children.append(pad)

    # 4. 32x Laminated Al-Cu Aft Reaction Band Slats (Z = 980..5,920 mm, R = 4,515..4,620 mm)
    slat_r_in = STARSHIP_RADIUS + 15.0
    slat_r_out = REACTION_BAND_OUTER_R
    slat_thick = slat_r_out - slat_r_in
    slat_arc_w = 2.0 * math.pi * slat_r_in / REACTION_BAND_SLATS * 0.72  # 72% copper fill, 28% expansion slot
    slat_h = REACTION_BAND_HEIGHT - 460.0
    slat_z = REACTION_BAND_Z_BOTTOM + 230.0

    slat_proto = bd.Box(
        slat_thick, slat_arc_w, slat_h,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    slat_proto.material = cu_mat
    slat_proto.color = "#b86b35"

    rib_proto = bd.Box(
        slat_thick * 0.72, slat_arc_w * 0.24, slat_h,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    cer_mat = resins.ceramic()
    rib_proto.material = cer_mat
    rib_proto.color = "#32373d"

    r_mid = 0.5 * (slat_r_in + slat_r_out)
    for i in range(REACTION_BAND_SLATS):
        ang = i * (360.0 / REACTION_BAND_SLATS)
        rad = math.radians(ang)
        slat = bd.Pos(r_mid * math.cos(rad), r_mid * math.sin(rad), slat_z) * bd.Rot(0, 0, ang) * slat_proto
        slat.label = f"reaction_slat_{i + 1:02d}"
        children.append(slat)

        ang_rib = ang + 0.5 * (360.0 / REACTION_BAND_SLATS)
        rad_rib = math.radians(ang_rib)
        rib = bd.Pos((slat_r_in + slat_thick * 0.36) * math.cos(rad_rib), (slat_r_in + slat_thick * 0.36) * math.sin(rad_rib), slat_z) * bd.Rot(0, 0, ang_rib) * rib_proto
        rib.label = f"reaction_spacer_{i + 1:02d}"
        children.append(rib)

    # 5. Upper & Lower Cryo-Chiller Toroidal Collector Rings (N2/He secondary loop)
    for tag, z_ring in (("lower", REACTION_BAND_Z_BOTTOM + 20.0), ("upper", REACTION_BAND_Z_BOTTOM + REACTION_BAND_HEIGHT - 200.0)):
        ring = bd.Pos(0, 0, z_ring) * (
            bd.Cylinder(REACTION_BAND_OUTER_R + 30.0, 180.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
            - bd.Cylinder(STARSHIP_RADIUS + 15.0, 180.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
        )
        ring.label = f"cryo_manifold_{tag}"
        al_mat = metals.aluminum()
        al_mat.pbr = al_mat.pbr.override(roughness=0.28, metalness=0.9)
        ring.material = al_mat
        ring.color = "#8fa3b8"
        children.append(ring)

    return bd.Compound(children=children, label="vehicle_maglev_interface")


@model
def starship_v3_maglev():
    """Complete SpaceX Starship Block 3 (V3) with integrated Electromagnetic Levitation hardware."""
    hull = _build_hull()
    tps = _build_tps_heatshield()

    # Aft flaps (Z = 6,800..18,800 mm) and forward flaps (Z = 39,800..46,400 mm)
    aft_flaps = _build_flap_pair(
        z_bot=6_800.0,
        root_len=12_200.0,
        tip_len=6_400.0,
        span=4_300.0,
        thick=520.0,
        sweep_z=2_400.0,
        r_root_bot=STARSHIP_RADIUS + 95.0,
        r_root_top=STARSHIP_RADIUS + 95.0,
        leeward_angle_deg=10.0,
        prefix="aft_flap",
    )
    fwd_z_bot = 39_800.0
    fwd_len = 6_600.0
    # Compute midpoint ogive bulge (sagitta) so straight flap root stays strictly outside convex ogive
    r_o_bot = _ogive_radius_at_z(fwd_z_bot, STARSHIP_RADIUS + 65.0, SHIP_BARREL_HEIGHT, SHIP_TOTAL_HEIGHT + 65.0, 685.0)
    r_o_mid = _ogive_radius_at_z(fwd_z_bot + fwd_len / 2.0, STARSHIP_RADIUS + 65.0, SHIP_BARREL_HEIGHT, SHIP_TOTAL_HEIGHT + 65.0, 685.0)
    r_o_top = _ogive_radius_at_z(fwd_z_bot + fwd_len, STARSHIP_RADIUS + 65.0, SHIP_BARREL_HEIGHT, SHIP_TOTAL_HEIGHT + 65.0, 685.0)
    sagitta = max(0.0, r_o_mid - 0.5 * (r_o_bot + r_o_top))
    r_fwd_bot = r_o_bot + sagitta + 85.0
    r_fwd_top = r_o_top + sagitta + 85.0
    fwd_flaps = _build_flap_pair(
        z_bot=fwd_z_bot,
        root_len=fwd_len,
        tip_len=2_900.0,
        span=2_800.0,
        thick=340.0,
        sweep_z=1_500.0,
        r_root_bot=r_fwd_bot,
        r_root_top=r_fwd_top,
        leeward_angle_deg=16.0,
        prefix="fwd_flap",
    )

    # 3x Raptor 3 Sea-Level + 3x Raptor 3 Vacuum recessed inside aft engine bay
    sl_proto = raptor3_sl().shape
    vac_proto = raptor3_vac().shape
    engines = []
    z_sl = SHIP_SKIRT_HEIGHT - RAPTOR_SL_LENGTH - 150.0  # Gimbal mount 150 mm under thrust dome
    z_vac = SHIP_SKIRT_HEIGHT - RAPTOR_VAC_LENGTH - 150.0
    for i in range(3):
        ang_sl = i * 120.0
        r_sl = math.radians(ang_sl)
        e_sl = bd.Pos(RAPTOR_SL_RING_RADIUS * math.cos(r_sl), RAPTOR_SL_RING_RADIUS * math.sin(r_sl), z_sl) * sl_proto
        e_sl.label = f"raptor3_sl_{i + 1}"
        engines.append(e_sl)

        ang_vac = ang_sl + 60.0
        r_vac = math.radians(ang_vac)
        e_vac = bd.Pos(RAPTOR_VAC_RING_RADIUS * math.cos(r_vac), RAPTOR_VAC_RING_RADIUS * math.sin(r_vac), z_vac) * vac_proto
        e_vac.label = f"raptor3_vac_{i + 1}"
        engines.append(e_vac)

    engine_bay = bd.Compound(children=engines, label="raptor3_cluster")
    maglev_hw = _build_maglev_vehicle_hardware()

    # Exact bounding sanity checks inside body
    ship = bd.Compound(
        children=[hull, tps, *aft_flaps, *fwd_flaps, engine_bay, maglev_hw],
        label="starship_v3_maglev",
    )
    bb = ship.bounding_box()
    assert abs(bb.min.Z) < 1.0, f"Vehicle base datum must be at Z=0, got {bb.min.Z}"
    assert abs(bb.max.Z - (SHIP_TOTAL_HEIGHT + 46.0)) < 100.0, f"Unexpected height {bb.max.Z}"
    return ship


if __name__ == "__main__":
    starship_v3_maglev()
