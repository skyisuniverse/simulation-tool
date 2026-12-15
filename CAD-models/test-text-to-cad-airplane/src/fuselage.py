"""Sculpted laminar-flow composite fuselage for the Aether EV-4 electric airplane.

Constructs the master Outer Mold Line (OML) loft, hollow cabin and wheel-bay
cavities, athletic two-tone Pearl White / Stealth Carbon split, Electric Cyan
chine pinstripe, smooth nose radome with LED landing light, wing-root belly
fairing, and flush EV fast-charging port.
"""

import math

import build123d as bd
from cad import model
from cad.build123d import memo

import spec


# ---------------------------------------------------------------------------
# Shared OML / cavity / window-cutout builders (reused by canopy.py & wing.py)
# ---------------------------------------------------------------------------
@memo
def build_fuselage_oml(inset: float = 0.0, x_front: float = 3300.0, x_aft: float = -4700.0, n_stations: int = 21):
    """Smooth lofted fuselage body between x_front and x_aft with evenly spaced stations."""
    faces = []
    for i in range(n_stations):
        t = i / (n_stations - 1)
        x = x_front + (x_aft - x_front) * t
        half_w, z_top, z_bot, z_bias, n_top, n_bot = spec.interp_fuselage(x)
        pts_yz = spec.superellipse_points_yz(
            half_w, z_top, z_bot, z_bias, n_top, n_bot, num_pts=48, inset=inset
        )
        pts_3d = [bd.Vector(x, y, z) for (y, z) in pts_yz]
        edge = bd.Edge.make_spline(pts_3d, periodic=True)
        wire = bd.Wire([edge])
        faces.append(bd.Face(wire))
    return bd.loft(faces)


def _make_elliptical_cap(x_base: float, x_tip: float, inset: float = 0.0, n_rings: int = 8):
    """C1-tangent rounded aerodynamic dome cap matching fuselage position & slope at x_base.

    Uses r(t) = sqrt(1 - t) * (r0 + (0.5*r0 + dr_dx * L) * t) for half_w, h_top, and h_bot so
    the nose radome and tailcone tip blend tangentially with zero ridge and a smooth rounded tip.
    """
    dx_fd = -25.0 if x_tip > x_base else 25.0  # step inward along the body to read exact tangent
    hw0, zt0, zb0, bias0, nt0, nb0 = spec.interp_fuselage(x_base)
    hw1, zt1, zb1, bias1, _, _ = spec.interp_fuselage(x_base + dx_fd)

    def section_dims(hw, zt, zb, bias):
        hw_i = max(10.0, hw - inset)
        zt_i = zt - inset
        zb_i = zb + inset
        zm = 0.5 * (zt_i + zb_i) + bias
        return hw_i, max(10.0, zt_i - zm), max(10.0, zm - zb_i), zm

    r_w0, r_t0, r_b0, zm0 = section_dims(hw0, zt0, zb0, bias0)
    r_w1, r_t1, r_b1, zm1 = section_dims(hw1, zt1, zb1, bias1)

    # Derivatives with respect to t in [0, 1] where x(t) = x_base + L * t
    L = x_tip - x_base
    scale_t = L / (-dx_fd)  # dx_fd is inward (-L direction), so outward slope * L = (v0 - v1) * scale_t
    dw_dt = (r_w0 - r_w1) * scale_t
    dt_dt = (r_t0 - r_t1) * scale_t
    db_dt = (r_b0 - r_b1) * scale_t
    dzm_dt = (zm0 - zm1) * scale_t

    cw = max(-0.45 * r_w0, 0.5 * r_w0 + dw_dt)
    ct = max(-0.45 * r_t0, 0.5 * r_t0 + dt_dt)
    cb = max(-0.45 * r_b0, 0.5 * r_b0 + db_dt)

    faces = []
    # Smoothly sampled t from 0 up to 0.992 (blunt micro-elliptical tip, zero cone point)
    ts = [0.0, 0.16, 0.34, 0.52, 0.70, 0.84, 0.94, 0.992][:n_rings]
    for t in ts:
        x = x_base + L * t
        s = math.sqrt(max(1.0 - t, 1e-4))
        rw = max(5.0, s * (r_w0 + cw * t))
        rt = max(5.0, s * (r_t0 + ct * t))
        rb = max(5.0, s * (r_b0 + cb * t))
        # Centerline eases smoothly along tangent
        zm = zm0 + dzm_dt * t * (1.0 - 0.5 * t)
        nt = spec.lerp(nt0, 2.0, t)
        nb = spec.lerp(nb0, 2.0, t)
        pts_yz = spec.superellipse_points_yz(rw, zm + rt, zm - rb, 0.0, nt, nb, num_pts=48)
        edge = bd.Edge.make_spline([bd.Vector(x, y, z) for y, z in pts_yz], periodic=True)
        faces.append(bd.Face(bd.Wire([edge])))
    return bd.loft(faces)


def _chine_band_solid(z_low_offset: float, z_high_offset: float, y_half: float = 1200.0):
    """Extruded solid swept along the athletic chine curve in XZ, offset vertically."""
    xs = [3680.0 - i * (8600.0 / 28.0) for i in range(29)]
    top_pts = [(x, spec.chine_z_at(x) + z_high_offset) for x in xs]
    bot_pts = [(x, spec.chine_z_at(x) + z_low_offset) for x in reversed(xs)]

    e_top = bd.Edge.make_spline([bd.Vector(x, 0.0, z) for x, z in top_pts])
    e_bot = bd.Edge.make_spline([bd.Vector(x, 0.0, z) for x, z in bot_pts])
    e_aft = bd.Edge.make_line(bd.Vector(top_pts[-1][0], 0.0, top_pts[-1][1]), bd.Vector(bot_pts[0][0], 0.0, bot_pts[0][1]))
    e_fwd = bd.Edge.make_line(bd.Vector(bot_pts[-1][0], 0.0, bot_pts[-1][1]), bd.Vector(top_pts[0][0], 0.0, top_pts[0][1]))
    face = bd.Face(bd.Wire([e_top, e_aft, e_bot, e_fwd]))
    return bd.extrude(face, amount=y_half, both=True)


def window_cutout_solids(shrink: float = 0.0):
    """Return dict of clean 3D cutter solids (windshield, side_front, side_rear, skylight).

    Used identically by fuselage.py (shrink=0 to open the hull) and canopy.py
    (shrink=3.0 mm to produce flush glazing with crisp black gasket clearance).
    """
    y_span = 1100.0

    def xz_rounded_poly(pts_xz: list[tuple[float, float]], fillet_r: float, inset: float = 0.0):
        # Build planar face on XZ (Plane.XZ has +X right, +Z up, normal -Y)
        with bd.BuildSketch(bd.Plane.XZ) as sk:
            bd.Polygon(*pts_xz, align=None)
            bd.fillet(sk.vertices(), fillet_r)
            if inset > 0.0:
                bd.offset(amount=-inset, kind=bd.Kind.ARC)
        return bd.extrude(sk.sketch.faces()[0], amount=y_span, both=True)

    # 1. Sweeping wrap-around panoramic windshield (blends flush down into sloping nose cowl)
    ws_pts = [
        (1940.0, 1585.0),
        (1720.0, 1495.0),
        (1085.0, 1395.0),
        ( 930.0, 2060.0),
        (1980.0, 2060.0),
    ]
    windshield = xz_rounded_poly(ws_pts, fillet_r=70.0, inset=shrink)

    # 2. Front cabin gullwing side window (sleek tapered parallelogram)
    sf_pts = [
        (1000.0, 1380.0),
        ( 150.0, 1365.0),
        ( 120.0, 1790.0),
        ( 860.0, 1825.0),
    ]
    side_front = xz_rounded_poly(sf_pts, fillet_r=65.0, inset=shrink)

    # 3. Rear passenger teardrop panoramic side window
    sr_pts = [
        (  55.0, 1365.0),
        (-950.0, 1435.0),
        (-860.0, 1655.0),
        (  35.0, 1785.0),
    ]
    side_rear = xz_rounded_poly(sr_pts, fillet_r=60.0, inset=shrink)

    # 4. Overhead panoramic glass skylight in the cabin roof
    with bd.BuildSketch(bd.Plane.XY.offset(1620.0)) as sk_sky:
        bd.Polygon(
            ( 830.0,  290.0),
            (-360.0,  245.0),
            (-360.0, -245.0),
            ( 830.0, -290.0),
            align=None,
        )
        bd.fillet(sk_sky.vertices(), 75.0)
        if shrink > 0.0:
            bd.offset(amount=-shrink, kind=bd.Kind.ARC)
    skylight = bd.extrude(sk_sky.sketch.faces()[0], amount=480.0)

    return {
        "windshield": windshield,
        "side_front": side_front,
        "side_rear": side_rear,
        "skylight": skylight,
    }


def build_gear_bay_cutters():
    """Return clean underside recess cavities for nose gear bay and port/starboard main gear bays."""
    # Nose bay: encloses nose strut & tire retracted aft (X = 1620..2680, Y = -145..+145, Z = 520..1150)
    nose_bay = bd.Pos(2150.0, 0.0, 835.0) * bd.Box(1080.0, 290.0, 630.0)

    # Main gear bays: recessed into the underside belly/wing root (stays below Z = 855 so side skin stays clean!)
    # When main gear retracts inward at 84 deg around (X=-220, Y=±1380, Z=870), wheel lies flat at Z = 720..860.
    main_bay_port = bd.Pos(-220.0, 960.0, 710.0) * bd.Box(520.0, 1020.0, 310.0)
    main_bay_stbd = bd.Pos(-220.0, -960.0, 710.0) * bd.Box(520.0, 1020.0, 310.0)
    return nose_bay, main_bay_port, main_bay_stbd


def _build_belly_pod(inset: float = 0.0):
    """Sculpted wing-root Karman belly fairing pod housing the structural battery & gear roots."""
    stations = [
        ( 1380.0, 560.0, 935.0, 650.0),
        (  900.0, 715.0, 955.0, 622.0),
        (  250.0, 765.0, 965.0, 618.0),
        ( -420.0, 750.0, 960.0, 630.0),
        (-1020.0, 630.0, 955.0, 682.0),
        (-1520.0, 420.0, 980.0, 795.0),
    ]
    faces = []
    for x, hw, zt, zb in stations:
        pts_yz = spec.superellipse_points_yz(hw, zt, zb, z_mid_bias=-10.0, n_top=2.2, n_bot=2.7, num_pts=40, inset=inset)
        edge = bd.Edge.make_spline([bd.Vector(x, y, z) for y, z in pts_yz], periodic=True)
        faces.append(bd.Face(bd.Wire([edge])))
    return bd.loft(faces)


def _charging_port_frame():
    """Return local Location for the flush EV fast-charging port on port aft flank."""
    x_port = -1260.0
    hw, z_top, z_bot, z_bias, n_top, n_bot = spec.interp_fuselage(x_port)
    z_port = spec.chine_z_at(x_port) + 125.0
    z_mid = 0.5 * (z_top + z_bot) + z_bias
    h_top = max(10.0, z_top - z_mid)
    s = max(-0.95, min(0.95, (z_port - z_mid) / h_top))
    y_surf = hw * ((1.0 - abs(s) ** n_top) ** (1.0 / n_top))
    return bd.Pos(x_port, y_surf - 2.0, z_port) * bd.Rot(0, 0, -11) * bd.Rot(-90, 0, 0)


def _build_charging_port():
    """Flush NACS/Aero high-voltage fast-charging port bezel + glowing cyan charge ring + recess cutter."""
    loc = _charging_port_frame()
    bezel = loc * (bd.Cylinder(44.0, 14.0) - bd.Cylinder(32.0, 16.0))
    ring = loc * bd.Pos(0, 0, 4.0) * (bd.Cylinder(31.0, 8.0) - bd.Cylinder(23.0, 10.0))
    core = loc * bd.Pos(0, 0, 1.0) * bd.Cylinder(22.0, 8.0)
    recess_cut = loc * bd.Cylinder(45.5, 42.0)

    spec.apply_finish(bezel, spec.mat_carbon_dark, "charging_port_bezel")
    spec.apply_finish(ring, spec.mat_cyan_accent, "charging_port_led_ring")
    spec.apply_finish(core, spec.mat_carbon_matte, "charging_port_socket")
    return [bezel, ring, core], recess_cut


@memo
def _fuselage_parts():
    """Build all fuselage structural & aesthetic solid parts with exact zero-overlap splits."""
    oml = build_fuselage_oml(inset=0.0)
    belly_pod = _build_belly_pod()

    # Combine main OML with sculpted wing-root belly pod
    hull_solid = oml + belly_pod

    # Hollow interior cavity (cabin + underfloor battery bay)
    cabin_cavity = build_fuselage_oml(inset=36.0, x_front=2150.0, x_aft=-1480.0, n_stations=14)
    # Extra lower cavity inside the belly pod so battery pack and wing carry-through sit with generous air
    belly_cavity = bd.Pos(160.0, 0.0, 775.0) * bd.Box(2180.0, 880.0, 210.0)

    # Landing gear wheel-well cutouts
    nose_bay, main_bay_port, main_bay_stbd = build_gear_bay_cutters()

    # Hollowed outer shell
    hollow_hull = hull_solid - [cabin_cavity, belly_cavity, nose_bay, main_bay_port, main_bay_stbd]

    # Cut canopy & cabin window openings cleanly from the upper shell
    cutters = window_cutout_solids(shrink=0.0)
    window_cut_list = list(cutters.values())

    # Athletic two-tone split: Pearl White upper, Electric Cyan chine pinstripe, Stealth Carbon belly
    upper_zone = _chine_band_solid(12.0, 1500.0)
    stripe_zone = _chine_band_solid(-10.0, 10.0)
    lower_zone = _chine_band_solid(-1200.0, -12.0)

    # Flush EV charging port on port aft fuselage flank + recess cutout in hull skin
    port_parts, port_recess = _build_charging_port()

    upper_raw = (hollow_hull & upper_zone) - [*window_cut_list, port_recess]
    stripe_raw = (hollow_hull & stripe_zone) - port_recess
    lower_raw = hollow_hull & lower_zone

    # Smooth elliptical nose radome (X = 3300 -> 3600) with subtle 1.5 mm panel seam
    nose_dome = _make_elliptical_cap(3301.5, spec.FUSELAGE_NOSE_X, inset=0.0, n_rings=8)
    # Split nose dome cleanly by the same chine plane so two-tone flows right to the nose tip!
    nose_upper = nose_dome & _chine_band_solid(12.0, 800.0)
    nose_stripe = nose_dome & _chine_band_solid(-10.0, 10.0)
    nose_lower = nose_dome & _chine_band_solid(-800.0, -12.0)

    # Sculpted nose LED landing/taxi light bar recessed into lower nose radome tip
    light_cut = bd.Pos(3535.0, 0.0, 985.0) * bd.Box(110.0, 140.0, 34.0)
    nose_lower = nose_lower - light_cut
    nose_light = (nose_dome & (bd.Pos(3530.0, 0.0, 985.0) * bd.Box(90.0, 130.0, 26.0)))

    # Smooth tailcone tip cap (X = -4701.5 -> -4800)
    tail_cap = _make_elliptical_cap(-4701.5, spec.FUSELAGE_TAIL_X, inset=0.0, n_rings=6)

    # Apply premium finishes
    spec.apply_finish(upper_raw, spec.mat_airframe_white, "fuselage_upper_shell")
    spec.apply_finish(lower_raw, spec.mat_carbon_dark, "fuselage_belly_fairing")
    spec.apply_finish(stripe_raw, spec.mat_cyan_accent, "fuselage_chine_stripe")

    spec.apply_finish(nose_upper, spec.mat_airframe_white, "nose_radome_upper")
    spec.apply_finish(nose_lower, spec.mat_carbon_dark, "nose_radome_lower")
    spec.apply_finish(nose_stripe, spec.mat_cyan_accent, "nose_radome_stripe")
    spec.apply_finish(nose_light, lambda: spec.mat_led("nav_white"), "nose_landing_light")
    spec.apply_finish(tail_cap, spec.mat_carbon_dark, "tailcone_cap")

    parts = [
        upper_raw,
        lower_raw,
        stripe_raw,
        nose_upper,
        nose_lower,
        nose_stripe,
        nose_light,
        tail_cap,
        *port_parts,
    ]
    return bd.Compound(children=parts, label="fuselage")


@model
def fuselage():
    return _fuselage_parts()


if __name__ == "__main__":
    fuselage()
