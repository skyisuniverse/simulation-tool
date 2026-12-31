"""Parametric 1:1 Starship vehicle hardware models (304L rings, 4-ring barrels,
Raptor 3 engine, Starship Upper Stage 52 m, and Super Heavy Booster 71 m).

All models are grounded at Z = 0.0 mm in local coordinates (1 m = 1000 mm).
"""

import math
import build123d as bd
from cad import model
from cad.build123d import memo

from lib.dims import (
    BARREL_4RING_HEIGHT,
    BOOSTER_TOTAL_HEIGHT,
    HOT_STAGE_HEIGHT,
    M,
    RAPTOR3_HEIGHT,
    RAPTOR3_NOZZLE_OD,
    RING_HEIGHT,
    SHIP_NOSE_HEIGHT,
    SHIP_TANK_HEIGHT,
    SHIP_TOTAL_HEIGHT,
    STARSHIP_OD,
    STARSHIP_WALL,
)
from lib.materials import apply_material


@memo
def build_raptor3_engine(is_vacuum: bool = False):
    """Build a compact SpaceX Raptor 3 rocket engine (grounded at nozzle exit Z = 0).

    Sea-level variant: 1.3 m exit OD, 3.1 m tall.
    Vacuum variant:    2.2 m exit OD, 3.9 m tall.
    """
    parts = []
    exit_r = (2.15 * M / 2.0) if is_vacuum else (RAPTOR3_NOZZLE_OD / 2.0)
    throat_r = 0.24 * M
    bell_h = (2.6 * M) if is_vacuum else (1.85 * M)
    chamber_h = 0.65 * M
    pump_h = 0.60 * M

    # Lower bell frustum + upper bell frustum (clean fast cones, hollow visual feel via inner plug)
    mid_r = throat_r + 0.62 * (exit_r - throat_r)
    mid_h = bell_h * 0.52

    bell_lower = bd.Pos(0, 0, mid_h / 2.0) * bd.Cone(exit_r, mid_r, mid_h)
    apply_material(bell_lower, "raptor_inconel")
    bell_lower.label = "nozzle_bell_lower"

    bell_upper = bd.Pos(0, 0, mid_h + (bell_h - mid_h) / 2.0) * bd.Cone(mid_r, throat_r, bell_h - mid_h)
    apply_material(bell_upper, "raptor_inconel")
    bell_upper.label = "nozzle_bell_upper"

    # Regenerative stiffening ring at nozzle exit
    lip_ring = bd.Pos(0, 0, 45.0) * (bd.Cylinder(exit_r + 28.0, 90.0) - bd.Cylinder(exit_r - 35.0, 90.0))
    apply_material(lip_ring, "raptor_copper")
    lip_ring.label = "nozzle_cooling_manifold"

    # Combustion chamber & integrated Raptor 3 powerhead
    chamber = bd.Pos(0, 0, bell_h + chamber_h / 2.0) * bd.Cylinder(0.36 * M, chamber_h)
    apply_material(chamber, "raptor_inconel")
    chamber.label = "combustion_chamber"

    # Twin side turbopump housings (LOX + CH4 preburners)
    lox_pump = bd.Pos(-0.34 * M, 0, bell_h + chamber_h + 0.15 * M) * bd.Cylinder(0.20 * M, 0.55 * M)
    ch4_pump = bd.Pos(0.34 * M, 0, bell_h + chamber_h + 0.15 * M) * bd.Cylinder(0.20 * M, 0.55 * M)
    apply_material(lox_pump, "steel_304l")
    apply_material(ch4_pump, "steel_304l")
    lox_pump.label = "lox_turbopump"
    ch4_pump.label = "ch4_turbopump"

    # Top gimbal mount dome & manifold flange
    gimbal_z = bell_h + chamber_h + pump_h / 2.0
    gimbal = bd.Pos(0, 0, gimbal_z) * bd.Cylinder(0.42 * M, pump_h)
    apply_material(gimbal, "robot_dark")
    gimbal.label = "gimbal_mount"

    parts.extend([bell_lower, bell_upper, lip_ring, chamber, lox_pump, ch4_pump, gimbal])
    tag = "raptor3_rvac" if is_vacuum else "raptor3_sl"
    return bd.Compound(children=parts, label=tag)


@memo
def build_steel_ring_9m(with_stringers: bool = True, height: float = RING_HEIGHT):
    """Build a single 9.0 m OD AISI 304L stainless steel Starship ring (1.83 m tall).

    Grounded at Z = 0.0 mm. Includes vertical weld seam bead and optional 24 internal
    vertical stiffening stringers.
    """
    r_out = STARSHIP_OD / 2.0
    r_in = r_out - STARSHIP_WALL

    shell = bd.Pos(0, 0, height / 2.0) * (bd.Cylinder(r_out, height) - bd.Cylinder(r_in, height))
    apply_material(shell, "steel_304l")
    shell.label = "ring_shell_304l"

    # Single longitudinal laser-hybrid butt weld bead along +X
    seam = bd.Pos(r_out + 8.0, 0.0, height / 2.0) * bd.Box(22.0, 48.0, height - 20.0)
    apply_material(seam, "weld_seam")
    seam.label = "vertical_weld_seam"

    children = [shell, seam]

    if with_stringers:
        # 24 evenly spaced internal stiffening stringers
        st_proto = bd.Box(90.0, 55.0, height - 100.0)
        apply_material(st_proto, "steel_304l")
        r_st = r_in - 46.0
        for i in range(24):
            ang = i * (360.0 / 24.0)
            rad = math.radians(ang)
            st = bd.Pos(r_st * math.cos(rad), r_st * math.sin(rad), height / 2.0) * bd.Rot(0, 0, ang) * st_proto
            st.label = f"stringer_{i + 1:02d}"
            children.append(st)

    return bd.Compound(children=children, label="steel_ring_9m")


@memo
def build_barrel_stack(num_rings: int = 4, with_stringers: bool = False):
    """Build an N-ring welded Starship barrel stack (default 4 rings = 7.32 m tall)."""
    r_out = STARSHIP_OD / 2.0
    r_in = r_out - STARSHIP_WALL
    children = []

    ring_proto = build_steel_ring_9m(with_stringers=with_stringers, height=RING_HEIGHT - 16.0)
    seam_proto = bd.Cylinder(r_out + 16.0, 16.0) - bd.Cylinder(r_in, 16.0)
    apply_material(seam_proto, "weld_seam")

    for i in range(num_rings):
        z0 = i * RING_HEIGHT
        r = bd.Pos(0, 0, z0) * ring_proto
        r.label = f"ring_{i + 1}"
        children.append(r)
        if i < num_rings - 1:
            band = bd.Pos(0, 0, z0 + RING_HEIGHT - 8.0) * seam_proto
            band.label = f"circ_weld_{i + 1}"
            children.append(band)

    return bd.Compound(children=children, label=f"barrel_stack_{num_rings}ring")


@memo
def build_dome_bulkhead(inverted: bool = False):
    """Build a 9.0 m ellipsoidal cryogenic bulkhead dome (LOX/CH4 tank dome)."""
    r_out = STARSHIP_OD / 2.0 - 40.0
    dome_h = 2.6 * M
    # Smooth revolved quarter-ellipse outer dome shell
    pts = []
    n = 16
    for i in range(n + 1):
        t = (math.pi / 2.0) * (i / n)
        x = r_out * math.cos(t)
        z = dome_h * math.sin(t)
        pts.append((x, z))
    with bd.BuildPart() as bp:
        with bd.BuildSketch(bd.Plane.XZ):
            with bd.BuildLine():
                bd.Spline(*pts)
                bd.Line(pts[-1], (0.0, 0.0))
                bd.Line((0.0, 0.0), pts[0])
            bd.make_face()
        bd.revolve(axis=bd.Axis.Z, revolution_arc=360.0)
    dome = bp.part
    if inverted:
        dome = bd.Pos(0, 0, dome_h) * bd.Rot(180, 0, 0) * dome
    apply_material(dome, "steel_304l")
    dome.label = "cryo_dome_bulkhead"
    return dome


def _nose_radius_at(z_above_cyl: float, radius: float, height: float) -> float:
    """Smooth super-elliptical tangent-ogive Starship nosecone radius profile.

    Vertical tangent at z = 0 (r = radius), smooth rounded spherical dome at z = height (r = 0).
    """
    u = max(0.0, min(1.0, z_above_cyl / height))
    # Smooth tangent-ogive super-ellipse: (r/R)^2 + u^2.15 = 1
    return radius * math.sqrt(max(0.0, 1.0 - (u ** 2.15)))


def _ogive_nose_solid(radius: float, height: float, arc_deg: float = 360.0, start_rot_z: float = 0.0):
    """Build a smooth rounded Starship nosecone solid from Z=0 to Z=height."""
    pts = []
    n = 20
    for i in range(n + 1):
        # Cosine spacing near the tip for super smooth nose dome curvature
        u = math.sin((math.pi / 2.0) * (i / n))
        z = u * height
        r_val = _nose_radius_at(z, radius, height)
        pts.append((r_val, z))
    pts[-1] = (0.0, height)

    with bd.BuildPart() as bp:
        with bd.BuildSketch(bd.Plane.XZ):
            with bd.BuildLine():
                bd.Spline(*pts)
                bd.Line((0.0, height), (0.0, 0.0))
                bd.Line((0.0, 0.0), pts[0])
            bd.make_face()
        bd.revolve(axis=bd.Axis.Z, revolution_arc=arc_deg)

    part = bp.part
    if start_rot_z != 0.0:
        part = bd.Rot(0, 0, start_rot_z) * part
    return part


def _make_flap(
    root_z0: float,
    root_z1: float,
    r_root_bot: float,
    r_root_top: float,
    tip_z0: float,
    tip_z1: float,
    span_bot: float,
    span_top: float,
    thick: float,
    side_sign: float,
):
    """Build a swept Starship aerodynamic flap hugging the hull contour on ±X."""
    x_rb = side_sign * (r_root_bot - 0.18 * M)
    x_rt = side_sign * (r_root_top - 0.18 * M)
    x_tb = side_sign * (r_root_bot + span_bot)
    x_tt = side_sign * (r_root_top + span_top)
    pts = [
        (x_rb, root_z0),
        (x_tb, tip_z0),
        (x_tt, tip_z1),
        (x_rt, root_z1),
    ]
    if side_sign < 0:
        pts = list(reversed(pts))

    with bd.BuildPart() as bp_steel:
        with bd.BuildSketch(bd.Plane.XZ):
            bd.Polygon(*pts, align=None)
        bd.extrude(amount=thick * 0.65)
    steel_flap = bd.Pos(0, -thick * 0.15, 0) * bp_steel.part
    apply_material(steel_flap, "steel_304l")

    with bd.BuildPart() as bp_tps:
        with bd.BuildSketch(bd.Plane.XZ):
            bd.Polygon(*pts, align=None)
        bd.extrude(amount=thick * 0.35)
    tps_flap = bd.Pos(0, thick * 0.50, 0) * bp_tps.part
    apply_material(tps_flap, "tps_ceramic")

    # Tapered aero hinge fairing tilted along root edge
    dx = x_rt - x_rb
    dz = root_z1 - root_z0
    hinge_len = math.hypot(dx, dz) * 0.94
    tilt_deg = math.degrees(math.atan2(dx, dz))
    hinge = (
        bd.Pos(0.5 * (x_rb + x_rt), 0.0, 0.5 * (root_z0 + root_z1))
        * bd.Rot(0, tilt_deg, 0)
        * bd.Cylinder(0.42 * M, hinge_len)
    )
    apply_material(hinge, "steel_304l")
    return steel_flap, tps_flap, hinge


@memo
def build_starship_upper_stage(with_tps: bool = True, with_flaps: bool = True, with_engines: bool = True):
    """Build a complete 52 m tall × 9.0 m OD Starship Upper Stage (grounded at Z = 0).

    Windward TPS black ceramic heatshield faces -Y (standard build orientation).
    """
    r_out = STARSHIP_OD / 2.0
    parts = []

    # 1. Main cylindrical stainless hull (Z: 0 -> 31 m)
    hull = bd.Pos(0, 0, SHIP_TANK_HEIGHT / 2.0) * bd.Cylinder(r_out, SHIP_TANK_HEIGHT)
    apply_material(hull, "steel_304l")
    hull.label = "ship_cylindrical_hull"
    parts.append(hull)

    # Ring weld bands along cylindrical hull (every 1.83 m)
    band_proto = bd.Cylinder(r_out + 18.0, 26.0) - bd.Cylinder(r_out - 5.0, 26.0)
    apply_material(band_proto, "weld_seam")
    for i in range(1, 17):
        z_band = i * RING_HEIGHT
        if z_band < SHIP_TANK_HEIGHT - 0.3 * M:
            b = bd.Pos(0, 0, z_band) * band_proto
            b.label = f"ring_weld_{i:02d}"
            parts.append(b)

    # 2. Smooth tangent-ogive nosecone (Z: 31 -> 52 m)
    nose = bd.Pos(0, 0, SHIP_TANK_HEIGHT) * _ogive_nose_solid(r_out, SHIP_NOSE_HEIGHT)
    apply_material(nose, "steel_304l")
    nose.label = "ship_nosecone"
    parts.append(nose)

    # 3. Windward Thermal Protection System (black ceramic tile blanket covering -Y hemisphere)
    if with_tps:
        tps_r_out = r_out + 65.0
        tps_r_in = r_out + 4.0
        # 180-deg arc centered on -Y: angles 180 to 360 deg (revolve 180 deg from +X -> -Y via rot 180)
        with bd.BuildPart() as bp_cyl_tps:
            with bd.BuildSketch(bd.Plane.XY):
                with bd.BuildLine():
                    bd.CenterArc((0, 0), tps_r_out, 180, 180)
                    bd.Line((tps_r_out, 0), (tps_r_in, 0))
                    bd.CenterArc((0, 0), tps_r_in, 0, -180)
                    bd.Line((-tps_r_in, 0), (-tps_r_out, 0))
                bd.make_face()
            bd.extrude(amount=SHIP_TANK_HEIGHT - 0.6 * M)
        cyl_tps = bd.Pos(0, 0, 0.3 * M) * bp_cyl_tps.part
        apply_material(cyl_tps, "tps_ceramic")
        cyl_tps.label = "tps_barrel_heatshield"
        parts.append(cyl_tps)

        # Nosecone windward TPS half-shell
        nose_tps_outer = _ogive_nose_solid(tps_r_out, SHIP_NOSE_HEIGHT + 55.0, arc_deg=180.0, start_rot_z=180.0)
        nose_tps_inner = _ogive_nose_solid(r_out + 8.0, SHIP_NOSE_HEIGHT - 10.0, arc_deg=180.0, start_rot_z=180.0)
        nose_tps = bd.Pos(0, 0, SHIP_TANK_HEIGHT) * (nose_tps_outer - nose_tps_inner)
        apply_material(nose_tps, "tps_ceramic")
        nose_tps.label = "tps_nosecone_heatshield"
        parts.append(nose_tps)

    # 4. Forward & Aft Aerodynamic Flaps
    if with_flaps:
        ff_z0, ff_z1 = 38.5 * M, 46.8 * M
        r_ff_bot = _nose_radius_at(ff_z0 - SHIP_TANK_HEIGHT, r_out, SHIP_NOSE_HEIGHT)
        r_ff_top = _nose_radius_at(ff_z1 - SHIP_TANK_HEIGHT, r_out, SHIP_NOSE_HEIGHT)
        for side, sx in (("port", -1.0), ("stbd", 1.0)):
            # Aft flap (large delta wing near engine skirt)
            af_s, af_t, af_h = _make_flap(
                1.2 * M, 16.4 * M, r_out, r_out, 1.8 * M, 10.8 * M, 4.3 * M, 4.3 * M, 0.55 * M, sx
            )
            af_s.label = f"aft_flap_steel_{side}"
            af_t.label = f"aft_flap_tps_{side}"
            af_h.label = f"aft_flap_hinge_{side}"
            parts.extend([af_s, af_t, af_h])

            # Forward flap hugging nosecone contour smoothly
            ff_s, ff_t, ff_h = _make_flap(
                ff_z0, ff_z1, r_ff_bot, r_ff_top, 39.2 * M, 43.8 * M, 2.7 * M, 2.3 * M, 0.40 * M, sx
            )
            ff_s.label = f"fwd_flap_steel_{side}"
            ff_t.label = f"fwd_flap_tps_{side}"
            ff_h.label = f"fwd_flap_hinge_{side}"
            parts.extend([ff_s, ff_t, ff_h])

    # 5. Aft Engine Bay (3 Sea-Level Raptor 3 + 3 Raptor Vacuum engines)
    if with_engines:
        r_sl = build_raptor3_engine(is_vacuum=False)
        r_vac = build_raptor3_engine(is_vacuum=True)
        for i in range(3):
            ang = math.radians(i * 120.0 + 30.0)
            sl = bd.Pos(1.05 * M * math.cos(ang), 1.05 * M * math.sin(ang), 0.15 * M) * r_sl
            sl.label = f"raptor3_sl_{i + 1}"
            parts.append(sl)

            ang_v = math.radians(i * 120.0 + 90.0)
            vac = bd.Pos(2.75 * M * math.cos(ang_v), 2.75 * M * math.sin(ang_v), 0.10 * M) * r_vac
            vac.label = f"raptor3_vac_{i + 1}"
            parts.append(vac)

    return bd.Compound(children=parts, label="starship_upper_stage")


@memo
def build_super_heavy_booster(with_engines: bool = True):
    """Build a complete 71 m tall × 9.0 m OD Super Heavy Booster (grounded at Z = 0).

    Includes 304L ring fuselage, external chines, 4 waffle grid fins, Mechazilla
    catch pins, vented hot-staging interstage ring, and 33 Raptor 3 engine cluster.
    """
    r_out = STARSHIP_OD / 2.0
    body_h = BOOSTER_TOTAL_HEIGHT - HOT_STAGE_HEIGHT  # 68.6 m
    parts = []

    # Main 304L stainless tank fuselage
    fuselage = bd.Pos(0, 0, body_h / 2.0) * bd.Cylinder(r_out, body_h)
    apply_material(fuselage, "steel_304l")
    fuselage.label = "booster_fuselage"
    parts.append(fuselage)

    # Ring weld seam rings (every 2 rings = 3.66 m for crisp visual rhythm)
    band_proto = bd.Cylinder(r_out + 18.0, 28.0) - bd.Cylinder(r_out - 5.0, 28.0)
    apply_material(band_proto, "weld_seam")
    for i in range(1, 19):
        z_b = i * 3.66 * M
        if z_b < body_h - 0.5 * M:
            b = bd.Pos(0, 0, z_b) * band_proto
            b.label = f"booster_seam_{i:02d}"
            parts.append(b)

    # External aerodynamic COPV / propellant chines on ±X flanks
    chine_proto = bd.Box(0.55 * M, 1.35 * M, 34.0 * M)
    apply_material(chine_proto, "steel_304l")
    for side, sx in (("port", -1.0), ("stbd", 1.0)):
        c = bd.Pos(sx * (r_out + 0.18 * M), 0.0, 20.0 * M) * chine_proto
        c.label = f"booster_chine_{side}"
        parts.append(c)

    # Vented Hot-Staging Interstage Ring (Z: 68.6 -> 71.0 m)
    hs_bot = bd.Pos(0, 0, body_h + 0.18 * M) * (bd.Cylinder(r_out, 0.36 * M) - bd.Cylinder(r_out - 0.25 * M, 0.36 * M))
    hs_top = bd.Pos(0, 0, BOOSTER_TOTAL_HEIGHT - 0.18 * M) * (
        bd.Cylinder(r_out, 0.36 * M) - bd.Cylinder(r_out - 0.25 * M, 0.36 * M)
    )
    apply_material(hs_bot, "grid_fin_steel")
    apply_material(hs_top, "grid_fin_steel")
    hs_bot.label = "hot_stage_base_ring"
    hs_top.label = "hot_stage_top_ring"
    parts.extend([hs_bot, hs_top])

    strut_proto = bd.Box(0.24 * M, 0.24 * M, HOT_STAGE_HEIGHT - 0.68 * M)
    apply_material(strut_proto, "grid_fin_steel")
    for i in range(16):
        ang = i * (360.0 / 16.0)
        rad = math.radians(ang)
        st = (
            bd.Pos((r_out - 0.14 * M) * math.cos(rad), (r_out - 0.14 * M) * math.sin(rad), body_h + HOT_STAGE_HEIGHT / 2.0)
            * bd.Rot(0, 0, ang)
            * strut_proto
        )
        st.label = f"hot_stage_strut_{i + 1:02d}"
        parts.append(st)

    # 4 Heavy Waffle Grid Fins (at Z = 63.5 m, 90 deg spacing)
    fin_l = 3.8 * M
    fin_w = 2.9 * M
    fin_t = 0.36 * M
    # Build one perforated waffle grid fin frame
    outer_box = bd.Box(fin_l, fin_w, fin_t)
    cut_w = (fin_w - 4 * 0.18 * M) / 3.0
    cut_l = (fin_l - 5 * 0.18 * M) / 4.0
    cutters = []
    for ix in range(4):
        cx = -fin_l / 2.0 + 0.18 * M + cut_l / 2.0 + ix * (cut_l + 0.18 * M)
        for iy in range(3):
            cy = -fin_w / 2.0 + 0.18 * M + cut_w / 2.0 + iy * (cut_w + 0.18 * M)
            cutters.append(bd.Pos(cx, cy, 0) * bd.Box(cut_l, cut_w, fin_t + 0.1 * M))
    fin_frame = outer_box - bd.Compound(children=cutters)
    apply_material(fin_frame, "grid_fin_steel")

    actuator_proto = bd.Cylinder(0.45 * M, 1.4 * M)
    apply_material(actuator_proto, "robot_dark")

    for i, deg in enumerate((45.0, 135.0, 225.0, 315.0)):
        rad = math.radians(deg)
        dist = r_out + fin_l / 2.0 + 0.25 * M
        fin = bd.Pos(dist * math.cos(rad), dist * math.sin(rad), 63.5 * M) * bd.Rot(0, 0, deg) * fin_frame
        fin.label = f"grid_fin_{i + 1}"
        act = (
            bd.Pos((r_out + 0.10 * M) * math.cos(rad), (r_out + 0.10 * M) * math.sin(rad), 63.5 * M)
            * bd.Rot(0, 0, deg)
            * bd.Rot(0, 90, 0)
            * actuator_proto
        )
        act.label = f"grid_fin_actuator_{i + 1}"
        parts.extend([fin, act])

    # Mechazilla Catch Pins (on ±Y at Z = 66.2 m)
    pin_proto = bd.Cylinder(0.32 * M, 1.1 * M)
    apply_material(pin_proto, "grid_fin_steel")
    for side, sy in (("north", 1.0), ("south", -1.0)):
        pin = bd.Pos(0, sy * (r_out + 0.45 * M), 66.2 * M) * bd.Rot(90, 0, 0) * pin_proto
        pin.label = f"catch_pin_{side}"
        parts.append(pin)

    # 33 Raptor 3 Engines under aft thrust skirt (3 inner + 10 mid + 20 outer)
    if with_engines:
        r_sl = build_raptor3_engine(is_vacuum=False)
        rings_cfg = [
            ("inner", 3, 0.85 * M),
            ("mid", 10, 2.25 * M),
            ("outer", 20, 3.72 * M),
        ]
        for ring_name, count, rad_r in rings_cfg:
            for k in range(count):
                ang = 2.0 * math.pi * k / count
                eng = bd.Pos(rad_r * math.cos(ang), rad_r * math.sin(ang), 0.05 * M) * r_sl
                eng.label = f"raptor3_{ring_name}_{k + 1:02d}"
                parts.append(eng)

    return bd.Compound(children=parts, label="super_heavy_booster")


@model
def raptor3_engine():
    """Standalone SpaceX Raptor 3 sea-level rocket engine."""
    return build_raptor3_engine(is_vacuum=False)


@model
def steel_ring_9m():
    """Standalone 9.0 m OD AISI 304L stainless steel Starship ring with 24 stringers."""
    return build_steel_ring_9m(with_stringers=True)


@model
def barrel_stack_4ring():
    """Standalone 4-ring welded Starship barrel section (9.0 m OD x 7.32 m tall)."""
    return build_barrel_stack(num_rings=4, with_stringers=True)


@model
def starship_upper_stage():
    """Complete 52 m tall Starship Upper Stage with TPS heatshield, flaps & 6 Raptor 3s."""
    return build_starship_upper_stage(with_tps=True, with_flaps=True, with_engines=True)


@model
def super_heavy_booster():
    """Complete 71 m tall Super Heavy Booster with grid fins, hot-stage ring & 33 Raptor 3s."""
    return build_super_heavy_booster(with_engines=True)


if __name__ == "__main__":
    raptor3_engine()
    steel_ring_9m()
    barrel_stack_4ring()
    starship_upper_stage()
    super_heavy_booster()
