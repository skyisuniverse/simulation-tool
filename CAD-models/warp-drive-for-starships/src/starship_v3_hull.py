"""SpaceX Starship Block 3 (V3, 2026) upper stage fuselage, hollow tanks/decks, flaps, TPS, and 6x Raptor 3 cluster.

Features:
  - Hollow aft skirt (Z = 0..4,150 mm) with raised thrust dome clearing all 6 Raptor 3 engines
  - Hollow LOX tank (Z = 4,150..14,200 mm), elliptical common bulkhead, and hollow CH4 tank (14,200..23,800 mm)
  - Dedicated 12.7 m open 4-longeron structural warp-drive bay (Z = 23,800..36,500 mm)
  - Hollow G1 tangent-ogive nosecone (Z = 36,500..52,100 mm) with 2 pressurized crew decks,
    central transfer shaft, flush sapphire observation windows, spherical landing header tanks,
    relocated V3 catch pins, and redesigned smaller leeward-canted V3 forward flaps.
"""

import math

import build123d as bd
from cad import model

import spec


def _make_raptor3_sl() -> bd.Solid:
    """Raptor 3 Sea-Level engine: compact regen-cooled nozzle + integrated powerhead."""
    pts_outer = [
        (650.0, 0.0),
        (595.0, 420.0),
        (480.0, 1020.0),
        (330.0, 1620.0),
        (215.0, 1960.0),
        (310.0, 2240.0),
        (320.0, 2560.0),
        (430.0, 2740.0),
        (390.0, 3050.0),
        (220.0, 3150.0),
    ]
    pts_inner = [
        (590.0, 0.0),
        (535.0, 420.0),
        (420.0, 1020.0),
        (270.0, 1620.0),
        (165.0, 1960.0),
        (0.0, 2180.0),
    ]
    with bd.BuildPart() as p:
        with bd.BuildSketch(bd.Plane.XZ):
            with bd.BuildLine():
                bd.Spline(pts_outer)
                bd.Line(pts_outer[-1], (0.0, 3150.0))
                bd.Line((0.0, 3150.0), pts_inner[-1])
                bd.Spline(list(reversed(pts_inner)))
                bd.Line(pts_inner[0], pts_outer[0])
            bd.make_face()
        bd.revolve(axis=bd.Axis.Z)
    return p.part


def _make_raptor3_vac() -> bd.Solid:
    """Raptor 3 Vacuum (RVac) engine: large radiatively/regen-cooled high-expansion bell."""
    pts_outer = [
        (1140.0, 0.0),
        (1060.0, 620.0),
        (895.0, 1380.0),
        (650.0, 2120.0),
        (360.0, 2680.0),
        (230.0, 2940.0),
        (330.0, 3220.0),
        (420.0, 3440.0),
        (350.0, 3720.0),
        (200.0, 3820.0),
    ]
    pts_inner = [
        (1080.0, 0.0),
        (1000.0, 620.0),
        (835.0, 1380.0),
        (590.0, 2120.0),
        (300.0, 2680.0),
        (175.0, 2940.0),
        (0.0, 3160.0),
    ]
    with bd.BuildPart() as p:
        with bd.BuildSketch(bd.Plane.XZ):
            with bd.BuildLine():
                bd.Spline(pts_outer)
                bd.Line(pts_outer[-1], (0.0, 3820.0))
                bd.Line((0.0, 3820.0), pts_inner[-1])
                bd.Spline(list(reversed(pts_inner)))
                bd.Line(pts_inner[0], pts_outer[0])
            bd.make_face()
        bd.revolve(axis=bd.Axis.Z)
    return p.part


def _make_dome_shell(z_edge: float, rise: float, r_outer: float, wall: float = 110.0) -> bd.Solid:
    """Smooth revolved analytic spherical-cap pressure bulkhead dome inside the cylindrical tank."""
    # Exact circular arc passing through (0, z_edge + rise) and (r_outer, z_edge) -> analytic sphere in OCCT!
    r_sph = (r_outer**2 + rise**2) / (2.0 * rise)
    z_ctr = z_edge + rise - r_sph
    # Midpoint on arc at r_mid = 0.55 * r_outer
    r_mid = 0.55 * r_outer
    z_mid = z_ctr + math.sqrt(max(0.0, r_sph**2 - r_mid**2))
    r_sph_top = r_sph + wall
    z_mid_top = z_ctr + math.sqrt(max(0.0, r_sph_top**2 - r_mid**2))
    z_edge_top = z_ctr + math.sqrt(max(0.0, r_sph_top**2 - r_outer**2))

    with bd.BuildPart() as p:
        with bd.BuildSketch(bd.Plane.XZ):
            with bd.BuildLine():
                bd.ThreePointArc((0.0, z_edge + rise + wall), (r_mid, z_mid_top), (r_outer, z_edge_top))
                bd.Line((r_outer, z_edge_top), (r_outer, z_edge))
                bd.ThreePointArc((r_outer, z_edge), (r_mid, z_mid), (0.0, z_edge + rise))
                bd.Line((0.0, z_edge + rise), (0.0, z_edge + rise + wall))
            bd.make_face()
        bd.revolve(axis=bd.Axis.Z)
    return p.part


def _make_lower_hull_and_tanks() -> bd.Compound:
    """Hollow aft skirt, raised thrust dome (clears all 6 Raptor 3s), LOX & CH4 tanks + domes."""
    parts = []
    r_in = spec.HULL_INNER_RADIUS  # 4,380 mm
    r_out = spec.HULL_RADIUS       # 4,500 mm

    # 1. Hollow cylindrical tank barrel skin (Z = 0..23,800 mm, 120 mm structural wall)
    barrel_shell = (
        bd.Cylinder(r_out, spec.Z_TANK_TOP, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
        - bd.Cylinder(r_in, spec.Z_TANK_TOP, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    )
    parts.append(spec.apply_material(barrel_shell, spec.mat_stainless_hull, "tank_barrel_hull"))

    # 2. Internal Elliptical Pressure Bulkhead Domes (10 mm clear inside barrel ID to guarantee zero overlap)
    r_dome = r_in - 8.0
    # Aft thrust dome (edge Z = 4,120 mm, apex Z = 5,320 mm -> clears RVac powerheads at Z <= 3,940 mm!)
    aft_dome = _make_dome_shell(z_edge=4_120.0, rise=1_200.0, r_outer=r_dome, wall=130.0)
    # Common LOX/CH4 elliptical bulkhead (edge Z = 13,900 mm, apex Z = 15,300 mm)
    common_dome = _make_dome_shell(z_edge=13_900.0, rise=1_400.0, r_outer=r_dome, wall=110.0)
    # Forward CH4 dome capping tank below Warp Bay (edge Z = 22,250 mm, apex Z = 23,650 mm)
    fwd_dome = _make_dome_shell(z_edge=22_250.0, rise=1_350.0, r_outer=r_dome, wall=120.0)
    parts.append(spec.apply_material(aft_dome, spec.mat_stainless_dark, "aft_thrust_bulkhead_dome"))
    parts.append(spec.apply_material(common_dome, spec.mat_stainless_dark, "lox_ch4_common_dome"))
    parts.append(spec.apply_material(fwd_dome, spec.mat_stainless_dark, "fwd_ch4_tank_dome"))

    # 3. Circumferential tank weld-ring bands on leeward (-Y) side, trimmed cleanly around raceway
    ring_zs = [250.0, spec.Z_SKIRT_TOP, 9_200.0, spec.Z_LOX_CH4_BULKHEAD, 19_000.0, 23_650.0]
    raceway_cut = bd.Pos(0, -spec.HULL_RADIUS - 110.0, 12_800.0) * bd.Box(660.0, 340.0, 22_000.0)
    rings = []
    for rz in ring_zs:
        ring = bd.Pos(0, 0, rz) * (
            bd.Cylinder(r_out + 18.0, 160.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.CENTER))
            - bd.Cylinder(r_out + 2.0, 180.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.CENTER))
        )
        clip_lee = bd.Pos(0, -r_out - 210.0, rz) * bd.Box(
            spec.HULL_DIAMETER + 400.0, spec.HULL_DIAMETER + 400.0, 240.0
        )
        r_clean = (ring & clip_lee) - raceway_cut
        if r_clean.solids():
            rings.append(r_clean)
    parts.append(
        spec.apply_material(bd.Compound(children=rings), spec.mat_stainless_dark, "barrel_ring_stiffeners")
    )

    # 4. Leeward (-Y) external propellant/avionics raceway spine
    raceway = bd.Pos(0, -r_out - 110.0, 12_800.0) * bd.Box(620.0, 280.0, 21_600.0)
    raceway = raceway - bd.Cylinder(r_out + 2.0, 24_000.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    parts.append(spec.apply_material(raceway, spec.mat_stainless_dark, "leeward_raceway_spine"))

    # 5. Windward (+Y) ceramic TPS heat shield wrapping the lower barrel (Z = 80..23,798 mm)
    with bd.BuildPart() as p_tps:
        with bd.BuildSketch(bd.Plane.XY.offset(80.0)):
            with bd.BuildLine():
                ri, ro = r_out + 2.0, spec.TPS_OUTER_RADIUS
                bd.CenterArc((0, 0), ro, 0.0, 180.0)
                bd.Line((-ro, 0.0), (-ri, 0.0))
                bd.CenterArc((0, 0), ri, 180.0, -180.0)
                bd.Line((ri, 0.0), (ro, 0.0))
            bd.make_face()
        bd.extrude(amount=spec.Z_TANK_TOP - 82.0)
    parts.append(spec.apply_material(p_tps.part, spec.mat_tps_ceramic, "lower_windward_tps"))

    return bd.Compound(children=parts, label="lower_fuselage")


def _make_warp_bay_cage() -> bd.Compound:
    """Open 4-longeron structural cage for the Aether-9 Warp Bay (Z = 23,800..36,500 mm)."""
    parts = []
    r_in_ring = spec.HULL_INNER_RADIUS - 180.0  # 4,200 mm

    for lbl, z0, h in (
        ("bay_lower_collar", spec.Z_BAY_BOTTOM + 2.0, spec.Z_BAY_OPEN_MIN - spec.Z_BAY_BOTTOM - 4.0),
        ("bay_upper_collar", spec.Z_BAY_OPEN_MAX + 2.0, spec.Z_BAY_TOP - spec.Z_BAY_OPEN_MAX - 4.0),
    ):
        collar = bd.Pos(0, 0, z0) * (
            bd.Cylinder(spec.HULL_RADIUS, h, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
            - bd.Cylinder(r_in_ring, h, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
        )
        parts.append(spec.apply_material(collar, spec.mat_stainless_dark, lbl))

        with bd.BuildPart() as p_ctps:
            with bd.BuildSketch(bd.Plane.XY.offset(z0)):
                with bd.BuildLine():
                    ri, ro = spec.HULL_RADIUS + 2.0, spec.TPS_OUTER_RADIUS
                    bd.CenterArc((0, 0), ro, 0.0, 180.0)
                    bd.Line((-ro, 0.0), (-ri, 0.0))
                    bd.CenterArc((0, 0), ri, 180.0, -180.0)
                    bd.Line((ri, 0.0), (ro, 0.0))
                bd.make_face()
            bd.extrude(amount=h)
        parts.append(spec.apply_material(p_ctps.part, spec.mat_tps_ceramic, f"{lbl}_tps"))

    # 4 Continuous Full-Height Structural Box-Beam Longerons at 0, 90, 180, 270 deg
    h_open = spec.Z_BAY_OPEN_MAX - spec.Z_BAY_OPEN_MIN - 4.0
    z_open0 = spec.Z_BAY_OPEN_MIN + 2.0
    half_a = spec.LONGERON_HALF_ANGLE_DEG
    r_long_in = 3_960.0
    for idx, ang in enumerate(spec.LONGERON_ANGLES_DEG):
        a0, a1 = ang - half_a, ang + half_a
        with bd.BuildPart() as p_long:
            with bd.BuildSketch(bd.Plane.XY.offset(z_open0)):
                with bd.BuildLine():
                    p0_o = (spec.HULL_RADIUS * math.cos(math.radians(a0)), spec.HULL_RADIUS * math.sin(math.radians(a0)))
                    p1_o = (spec.HULL_RADIUS * math.cos(math.radians(a1)), spec.HULL_RADIUS * math.sin(math.radians(a1)))
                    p1_i = (r_long_in * math.cos(math.radians(a1)), r_long_in * math.sin(math.radians(a1)))
                    p0_i = (r_long_in * math.cos(math.radians(a0)), r_long_in * math.sin(math.radians(a0)))
                    bd.CenterArc((0, 0), spec.HULL_RADIUS, a0, 2.0 * half_a)
                    bd.Line(p1_o, p1_i)
                    bd.CenterArc((0, 0), r_long_in, a1, -2.0 * half_a)
                    bd.Line(p0_i, p0_o)
                bd.make_face()
            bd.extrude(amount=h_open)
        mat_fn = spec.mat_titanium_aerospace if idx in (0, 2) else spec.mat_stainless_hull
        parts.append(spec.apply_material(p_long.part, mat_fn, f"bay_longeron_{int(ang)}"))

        if ang == 90.0:
            tps_a0, tps_span = ang - half_a, 2.0 * half_a
        elif ang == 0.0:
            tps_a0, tps_span = 0.0, half_a
        elif ang == 180.0:
            tps_a0, tps_span = 180.0 - half_a, half_a
        else:
            tps_span = 0.0

        if tps_span > 0.0:
            with bd.BuildPart() as p_ltps:
                with bd.BuildSketch(bd.Plane.XY.offset(z_open0)):
                    with bd.BuildLine():
                        ri, ro = spec.HULL_RADIUS + 2.0, spec.TPS_OUTER_RADIUS
                        t1 = tps_a0 + tps_span
                        bd.CenterArc((0, 0), ro, tps_a0, tps_span)
                        bd.Line(
                            (ro * math.cos(math.radians(t1)), ro * math.sin(math.radians(t1))),
                            (ri * math.cos(math.radians(t1)), ri * math.sin(math.radians(t1))),
                        )
                        bd.CenterArc((0, 0), ri, t1, -tps_span)
                        bd.Line(
                            (ri * math.cos(math.radians(tps_a0)), ri * math.sin(math.radians(tps_a0))),
                            (ro * math.cos(math.radians(tps_a0)), ro * math.sin(math.radians(tps_a0))),
                        )
                    bd.make_face()
                bd.extrude(amount=h_open)
            parts.append(spec.apply_material(p_ltps.part, spec.mat_tps_ceramic, f"longeron_tps_{int(ang)}"))

    return bd.Compound(children=parts, label="warp_bay_cage")


def _make_ogive_nosecone() -> bd.Compound:
    """Hollow G1 tangent-ogive Starship V3 nosecone with crew decks, header tanks, windows & catch pins."""
    parts = []
    z_base = spec.Z_NOSE_BASE
    r_tip = spec.NOSE_TIP_RADIUS
    rho = spec.NOSE_OGIVE_RADIUS
    z_tip_center = spec.SHIP_HEIGHT - r_tip
    wall = spec.HULL_WALL  # 120 mm structural shell wall

    # Exact outer tangency & midpoints
    dz_t = (spec.NOSE_LENGTH - r_tip) * rho / (rho - r_tip)
    z_t = z_base + dz_t
    r_t = math.sqrt(rho**2 - dz_t**2) - (rho - spec.HULL_RADIUS)
    dz_m = dz_t * 0.5
    z_m = z_base + dz_m
    r_m = math.sqrt(rho**2 - dz_m**2) - (rho - spec.HULL_RADIUS)
    ang_t = math.atan2(z_t - z_tip_center, r_t)
    ang_m = 0.5 * (ang_t + math.pi / 2.0)
    r_cm = r_tip * math.cos(ang_m)
    z_cm = z_tip_center + r_tip * math.sin(ang_m)

    # Exact offset inner nosecone contour (offset inward along normal by `wall`)
    def _off(r_pt, z_pt, d_off):
        if z_pt <= z_t + 1e-3:
            nx = (r_pt + (rho - spec.HULL_RADIUS)) / rho
            nz = (z_pt - z_base) / rho
        else:
            nx = r_pt / r_tip
            nz = (z_pt - z_tip_center) / r_tip
        return (r_pt + d_off * nx, z_pt + d_off * nz)

    r_in_base = spec.HULL_RADIUS - wall
    p_in_m = _off(r_m, z_m, -wall)
    p_in_t = _off(r_t, z_t, -wall)
    p_in_cm = _off(r_cm, z_cm, -wall)

    # 1. Hollow 304L stainless tangent-ogive nosecone shell
    with bd.BuildPart() as p_nose:
        with bd.BuildSketch(bd.Plane.XZ):
            with bd.BuildLine():
                bd.Line((r_in_base, z_base), (spec.HULL_RADIUS, z_base))
                bd.ThreePointArc((spec.HULL_RADIUS, z_base), (r_m, z_m), (r_t, z_t))
                bd.ThreePointArc((r_t, z_t), (r_cm, z_cm), (0.0, spec.SHIP_HEIGHT))
                bd.Line((0.0, spec.SHIP_HEIGHT), (0.0, spec.SHIP_HEIGHT - wall))
                bd.ThreePointArc((0.0, spec.SHIP_HEIGHT - wall), p_in_cm, p_in_t)
                bd.ThreePointArc(p_in_t, p_in_m, (r_in_base, z_base))
            bd.make_face()
        bd.revolve(axis=bd.Axis.Z)
    nose_shell = p_nose.part
    parts.append(spec.apply_material(nose_shell, spec.mat_stainless_hull, "ogive_nosecone"))

    # 2. Internal Pressurized Crew Decks (Engineering Z=39,200 & Flight Bridge Z=42,400) + Transfer Shaft + Header Tanks
    for d_idx, dz in enumerate((39_200.0, 42_400.0), start=1):
        r_deck = spec.ogive_radius_at_z(dz + 140.0) - wall - 30.0
        deck = bd.Pos(0, 0, dz) * (
            bd.Cylinder(r_deck, 140.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
            - bd.Cylinder(720.0, 150.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
        )
        parts.append(spec.apply_material(deck, spec.mat_titanium_aerospace, f"crew_habitat_deck_{d_idx}"))

    # Central crew elevator / avionics core tube connecting nose decks (Z = 36,600..45,400 mm)
    shaft = bd.Pos(0, 0, 36_600.0) * (
        bd.Cylinder(700.0, 8_800.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
        - bd.Cylinder(620.0, 8_800.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    )
    parts.append(spec.apply_material(shaft, spec.mat_stainless_dark, "crew_transfer_shaft"))

    # Authentic SpaceX Starship V3 Spherical Nosecone Landing Header Tanks (LOX tip + CH4 below)
    lox_header = bd.Pos(0, 0, 49_750.0) * bd.Sphere(880.0)
    ch4_header = bd.Pos(0, 0, 47_450.0) * bd.Sphere(1_180.0)
    parts.append(spec.apply_material(lox_header, spec.mat_cryo_white, "nose_lox_header_tank"))
    parts.append(spec.apply_material(ch4_header, spec.mat_gold_mli, "nose_ch4_header_tank"))

    # 3. Windward (+Y) TPS ceramic shell on nosecone (revolved +180 deg on +Y side)
    tps_off = spec.TPS_THICKNESS
    eps = 2.0
    p_to_m = _off(r_m, z_m, tps_off)
    p_to_t = _off(r_t, z_t, tps_off)
    p_to_cm = _off(r_cm, z_cm, tps_off)
    p_ti_m = _off(r_m, z_m, eps)
    p_ti_t = _off(r_t, z_t, eps)
    p_ti_cm = _off(r_cm, z_cm, eps)

    with bd.BuildPart() as p_ntps:
        with bd.BuildSketch(bd.Plane.XZ):
            with bd.BuildLine():
                bd.Line((spec.HULL_RADIUS + eps, z_base), (spec.HULL_RADIUS + tps_off, z_base))
                bd.ThreePointArc((spec.HULL_RADIUS + tps_off, z_base), p_to_m, p_to_t)
                bd.ThreePointArc(p_to_t, p_to_cm, (0.0, spec.SHIP_HEIGHT + tps_off))
                bd.Line((0.0, spec.SHIP_HEIGHT + tps_off), (0.0, spec.SHIP_HEIGHT + eps))
                bd.ThreePointArc((0.0, spec.SHIP_HEIGHT + eps), p_ti_cm, p_ti_t)
                bd.ThreePointArc(p_ti_t, p_ti_m, (spec.HULL_RADIUS + eps, z_base))
            bd.make_face()
        bd.revolve(axis=bd.Axis.Z, revolution_arc=180.0)
    nose_tps = p_ntps.part
    parts.append(spec.apply_material(nose_tps, spec.mat_tps_ceramic, "nosecone_windward_tps"))

    # Solid nosecone outer envelope for trimming exterior fixtures cleanly without leaving inner nubs
    with bd.BuildPart() as p_nsolid:
        with bd.BuildSketch(bd.Plane.XZ):
            with bd.BuildLine():
                bd.Line((0.0, z_base), (spec.HULL_RADIUS + 1.0, z_base))
                bd.ThreePointArc((spec.HULL_RADIUS + 1.0, z_base), _off(r_m, z_m, 1.0), _off(r_t, z_t, 1.0))
                bd.ThreePointArc(_off(r_t, z_t, 1.0), _off(r_cm, z_cm, 1.0), (0.0, spec.SHIP_HEIGHT + 1.0))
                bd.Line((0.0, spec.SHIP_HEIGHT + 1.0), (0.0, z_base))
            bd.make_face()
        bd.revolve(axis=bd.Axis.Z)
    nose_trim_solid = p_nsolid.part

    # 4. Leeward (-Y) Crew Observation Bridge Windows (Z = 43,600 mm, flush & angled to ogive slope)
    vp_z = 43_600.0
    r_vp = spec.ogive_radius_at_z(vp_z)
    dz_vp = vp_z - z_base
    slope_deg = math.degrees(math.atan2(dz_vp, math.sqrt(rho**2 - dz_vp**2)))
    for w_idx, w_ang in enumerate((-20.0, 0.0, 20.0)):
        az = 270.0 + w_ang
        rad = math.radians(az)
        frame_raw = (
            bd.Pos((r_vp - 25.0) * math.cos(rad), (r_vp - 25.0) * math.sin(rad), vp_z)
            * bd.Rot(0, 0, az + 90.0)
            * bd.Rot(-slope_deg, 0, 0)
            * bd.Box(1_050.0, 180.0, 1_520.0)
        )
        pane_raw = (
            bd.Pos((r_vp + 18.0) * math.cos(rad), (r_vp + 18.0) * math.sin(rad), vp_z)
            * bd.Rot(0, 0, az + 90.0)
            * bd.Rot(-slope_deg, 0, 0)
            * bd.Box(860.0, 130.0, 1_300.0)
        )
        pane = pane_raw - nose_trim_solid
        frame = (frame_raw - nose_trim_solid) - pane_raw
        if frame.solids():
            parts.append(spec.apply_material(frame, spec.mat_carbon_composite, f"crew_window_frame_{w_idx+1}"))
        if pane.solids():
            parts.append(spec.apply_material(pane, spec.mat_sapphire_glass, f"crew_window_pane_{w_idx+1}"))

    # 5. Starship Block 3 (V3) Relocated Nosecone Catch Pins (Z = 37,600 mm, strictly on leeward -Y side!)
    z_pin = 37_600.0
    r_pin_base = spec.ogive_radius_at_z(z_pin)
    for side, sgn in (("stbd", 1.0), ("port", -1.0)):
        y_pin = -420.0  # Strictly leeward (-Y), >150 mm clear of windward +Y TPS!
        pin_cyl = (
            bd.Pos(sgn * (r_pin_base - 80.0), y_pin, z_pin)
            * bd.Rot(0, sgn * 90.0, 0)
            * bd.Cylinder(205.0, 740.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
        )
        pin_cap = (
            bd.Pos(sgn * (r_pin_base + 660.0), y_pin, z_pin)
            * bd.Rot(0, sgn * 90.0, 0)
            * bd.Cylinder(260.0, 120.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
        )
        pin_boot = (
            bd.Pos(sgn * (r_pin_base + 50.0), y_pin, z_pin + 120.0)
            * bd.Box(380.0, 520.0, 1_020.0)
        )
        pin_solid = ((pin_cyl + pin_cap + pin_boot) - nose_trim_solid) - nose_tps
        parts.append(spec.apply_material(pin_solid, spec.mat_titanium_aerospace, f"v3_catch_pin_{side}"))

    return bd.Compound(children=parts, label="nosecone_assembly")


def _make_flaps() -> bd.Compound:
    """Starship Block 3 aerodynamic aft flaps and smaller leeward-canted V3 forward flaps."""
    parts = []
    hull_cut = bd.Cylinder(
        spec.HULL_RADIUS + spec.TPS_THICKNESS + 6.0,
        spec.SHIP_HEIGHT,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )

    # 1. Aft Flaps (Z = 750 to 13,900 mm) with clean non-overlapping windward TPS & aero hinge cowling
    aft_pts = [
        (spec.HULL_RADIUS - 20.0, 750.0),
        (spec.HULL_RADIUS + 4_100.0, 1_350.0),
        (spec.HULL_RADIUS + 3_950.0, 7_600.0),
        (spec.HULL_RADIUS + 1_850.0, 12_900.0),
        (spec.HULL_RADIUS - 20.0, 13_900.0),
    ]
    for side, sgn in (("stbd", 1.0), ("port", -1.0)):
        pts = [(sgn * x, z) for x, z in aft_pts]
        if sgn < 0:
            pts = list(reversed(pts))
        with bd.BuildPart() as p_aft:
            with bd.BuildSketch(bd.Plane.XZ):
                bd.Polygon(*pts)
            bd.extrude(amount=340.0, both=True)

        # Taper outer tip thickness cleanly via angled wedge cut on leeward side
        wedge_cut = (
            bd.Pos(sgn * (spec.HULL_RADIUS + 2_200.0), -640.0, 7_300.0)
            * bd.Rot(0, 0, sgn * 3.8)
            * bd.Box(5_000.0, 480.0, 14_500.0)
        )
        hinge_fair = (
            bd.Pos(sgn * (spec.HULL_RADIUS + 120.0), -220.0, 7_300.0)
            * bd.Cylinder(360.0, 12_800.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.CENTER))
        )
        raw_flap = (((bd.Pos(0, -180.0, 0) * p_aft.part) - wedge_cut) + hinge_fair) - hull_cut

        # Separate windward (+Y) TPS slab cleanly BEFORE assigning parts (guaranteed zero overlap!)
        tps_box = bd.Pos(sgn * (spec.HULL_RADIUS + 2_200.0), 170.0, 7_300.0) * bd.Box(
            4_600.0, 110.0, 13_600.0
        )
        flap_tps = raw_flap & tps_box
        flap_metal = raw_flap - tps_box

        parts.append(spec.apply_material(flap_metal, spec.mat_stainless_hull, f"aft_flap_{side}"))
        if flap_tps.solids():
            parts.append(spec.apply_material(flap_tps, spec.mat_tps_ceramic, f"aft_flap_tps_{side}"))

    # 2. Starship Block 3 (V3) Redesigned Forward Flaps: smaller, higher, canted 22 deg leeward (-Y)
    z_f0, z_f1 = 42_500.0, 49_100.0
    r_f0, r_f1 = spec.ogive_radius_at_z(z_f0), spec.ogive_radius_at_z(z_f1)
    nose_trim_pts = [(0.0, spec.Z_NOSE_BASE - 100.0)]
    for i in range(25):
        zi = spec.Z_NOSE_BASE + (spec.SHIP_HEIGHT - spec.Z_NOSE_BASE) * (i / 24.0)
        nose_trim_pts.append((spec.ogive_radius_at_z(zi) + spec.TPS_THICKNESS + 10.0, zi))
    nose_trim_pts.append((0.0, spec.SHIP_HEIGHT + 100.0))
    with bd.BuildPart() as p_ntrim:
        with bd.BuildSketch(bd.Plane.XZ):
            bd.Polygon(*nose_trim_pts)
        bd.revolve(axis=bd.Axis.Z)
    nose_trim = p_ntrim.part

    for side, sgn in (("stbd", 1.0), ("port", -1.0)):
        az_deg = -22.0 if sgn > 0 else 202.0
        fwd_pts = [
            (r_f0 - 400.0, z_f0),
            (r_f0 + 2_250.0, z_f0 + 550.0),
            (r_f1 + 1_950.0, z_f1 - 1_550.0),
            (r_f1 + 900.0, z_f1 - 350.0),
            (r_f1 - 300.0, z_f1),
        ]
        with bd.BuildPart() as p_fwd:
            with bd.BuildSketch(bd.Plane.XZ):
                bd.Polygon(*fwd_pts)
            bd.extrude(amount=230.0, both=True)
        fwd_clean = (bd.Rot(0, 0, az_deg) * p_fwd.part) - nose_trim
        tps_world = bd.Rot(0, 0, az_deg) * (
            bd.Pos(r_f0 + 900.0, 210.0, 0.5 * (z_f0 + z_f1)) * bd.Box(3_800.0, 80.0, 7_200.0)
        )
        fwd_tps = fwd_clean & tps_world
        fwd_metal = fwd_clean - tps_world

        parts.append(spec.apply_material(fwd_metal, spec.mat_stainless_hull, f"v3_fwd_flap_{side}"))
        if fwd_tps.solids():
            parts.append(spec.apply_material(fwd_tps, spec.mat_tps_ceramic, f"v3_fwd_flap_tps_{side}"))

    return bd.Compound(children=parts, label="aero_flaps")


def _make_raptor3_cluster() -> bd.Compound:
    """6x Raptor 3 Propulsion Cluster (3 Sea-Level center + 3 RVac outer) cleanly inside aft skirt."""
    sl_proto = _make_raptor3_sl()
    vac_proto = _make_raptor3_vac()
    parts = []

    for i in range(3):
        ang = math.radians(30.0 + i * 120.0)
        eng = bd.Pos(1_450.0 * math.cos(ang), 1_450.0 * math.sin(ang), 420.0) * sl_proto
        parts.append(spec.apply_material(eng, spec.mat_inconel_raptor, f"raptor3_sl_{i+1}"))

    for i in range(3):
        ang = math.radians(90.0 + i * 120.0)
        eng = bd.Pos(2_920.0 * math.cos(ang), 2_920.0 * math.sin(ang), 120.0) * vac_proto
        parts.append(spec.apply_material(eng, spec.mat_inconel_raptor, f"raptor3_vac_{i+1}"))

    return bd.Compound(children=parts, label="raptor3_cluster")


@model
def starship_v3_hull():
    """Complete SpaceX Starship Block 3 (V3) spacecraft hull prepared for the Aether-9 Warp Drive."""
    lower = _make_lower_hull_and_tanks()
    cage = _make_warp_bay_cage()
    nose = _make_ogive_nosecone()
    flaps = _make_flaps()
    raptors = _make_raptor3_cluster()

    hull = bd.Compound(
        children=[lower, cage, nose, flaps, raptors],
        label="starship_v3_hull",
    )
    bb = hull.bounding_box()
    assert abs(bb.size.Z - (spec.SHIP_HEIGHT + spec.TPS_THICKNESS)) < 20.0, bb.size
    return hull


if __name__ == "__main__":
    starship_v3_hull()
