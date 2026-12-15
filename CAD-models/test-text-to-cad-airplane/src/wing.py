"""High-aspect-ratio composite swept wings with blended scimitar winglets, titanium
leading-edge strips, LED wingtip navigation lights, and articulated flaps & ailerons.

Each wing root is trimmed cleanly against the exact fuselage OML + belly pod and
main landing gear bays so every mating seam is flush with zero interference.
"""

import math

import build123d as bd
from cad import model
from cad.build123d import memo

import fuselage as fus
import spec


def _airfoil_face_at_y(
    y: float,
    x_le: float,
    chord: float,
    z_c: float,
    twist: float,
    thick: float,
    camber: float,
    n_side: int = 24,
):
    """Build a closed planar airfoil Face at spanwise coordinate y (parallel to XZ)."""
    pts_xz = spec.naca_airfoil_xz(x_le, chord, z_c, twist, thick, camber, n_side=n_side)
    pts_3d = [bd.Vector(x, y, z) for x, z in pts_xz]
    # Smooth open spline from TE upper -> LE -> TE lower + short crisp TE closing segment
    curve = bd.Edge.make_spline(pts_3d)
    te_close = bd.Edge.make_line(pts_3d[-1], pts_3d[0])
    return bd.Face(bd.Wire([curve, te_close]))


def _canted_airfoil_face(
    origin: tuple[float, float, float],
    chord: float,
    cant_deg: float,
    sweep_pitch_deg: float,
    thick: float,
    camber: float,
    n_side: int = 20,
):
    """Build an airfoil Face tilted around the X axis by cant_deg (0=horizontal, 90=vertical winglet)."""
    pts_xz = spec.naca_airfoil_xz(0.0, chord, 0.0, sweep_pitch_deg, thick, camber, n_side=n_side)
    rad = math.radians(cant_deg)
    c_ang = math.cos(rad)
    s_ang = math.sin(rad)
    ox, oy, oz = origin
    # Local +Z (airfoil thickness normal) rotates toward -Y (inward) as winglet tilts up around +X:
    # For +Y port winglet curving up (+Z), local thickness normal rotates from +Z toward -Y by +cant_deg.
    pts_3d = []
    for lx, lz in pts_xz:
        wy = oy - lz * s_ang
        wz = oz + lz * c_ang
        pts_3d.append(bd.Vector(ox + lx, wy, wz))
    curve = bd.Edge.make_spline(pts_3d)
    te_close = bd.Edge.make_line(pts_3d[-1], pts_3d[0])
    return bd.Face(bd.Wire([curve, te_close]))


def _hinge_line_endpoints(y_in: float, y_out: float, chord_frac: float, sign: float = 1.0):
    """Compute exact 3D aerodynamic hinge line endpoints (p_in, p_out) for a trailing-edge surface."""
    x_le_in, c_in, z_in, _, _, _ = spec.wing_params_at_y(y_in)
    x_le_out, c_out, z_out, _, _, _ = spec.wing_params_at_y(y_out)
    x_h_in = x_le_in - (1.0 - chord_frac) * c_in
    x_h_out = x_le_out - (1.0 - chord_frac) * c_out
    return (x_h_in, sign * y_in, z_in), (x_h_out, sign * y_out, z_out)


def control_surface_hinge_axes():
    """Return dict of exact hinge (origin, direction) tuples in world mm for flaps and ailerons.

    Convention: positive rotation angle deflects the trailing edge DOWNWARD (right-hand rule).
    """
    axes = {}
    for name, y_in, y_out, frac in (
        ("flap", spec.FLAP_Y_IN, spec.FLAP_Y_OUT, spec.FLAP_CHORD_FRAC),
        ("aileron", spec.AILERON_Y_IN, spec.AILERON_Y_OUT, spec.AILERON_CHORD_FRAC),
    ):
        for side, sign in (("port", 1.0), ("stbd", -1.0)):
            p_in, p_out = _hinge_line_endpoints(y_in, y_out, frac, sign)
            # Vector pointing from -Y toward +Y gives: thumb along +Y -> fingers curl +Z to +X,
            # so trailing edge (-X from hinge) moves DOWN (-Z) for POSITIVE angle!
            if sign > 0:
                dx, dy, dz = p_out[0] - p_in[0], p_out[1] - p_in[1], p_out[2] - p_in[2]
            else:
                dx, dy, dz = p_in[0] - p_out[0], p_in[1] - p_out[1], p_in[2] - p_out[2]
            mag = math.sqrt(dx * dx + dy * dy + dz * dz)
            mid = (0.5 * (p_in[0] + p_out[0]), 0.5 * (p_in[1] + p_out[1]), 0.5 * (p_in[2] + p_out[2]))
            axes[f"{name}_{side}"] = (mid, (dx / mag, dy / mag, dz / mag))
    return axes


def _make_surface_cutter_port(y_in: float, y_out: float, chord_frac: float, gap_y: float = 0.0, fwd_ext: float = 0.0):
    """Build a tapered prism enclosing the trailing-edge control surface zone on the port (+Y) wing."""
    yi = y_in - gap_y
    yo = y_out + gap_y
    x_le_i, c_i, z_i, _, _, _ = spec.wing_params_at_y(yi)
    x_le_o, c_o, z_o, _, _, _ = spec.wing_params_at_y(yo)

    x_hi = x_le_i - (1.0 - chord_frac) * c_i + fwd_ext
    x_ho = x_le_o - (1.0 - chord_frac) * c_o + fwd_ext
    x_ti = x_le_i - c_i - 60.0
    x_to = x_le_o - c_o - 60.0

    # Extrude vertically over the full local wing thickness envelope
    z_lo = min(z_i, z_o) - 220.0
    z_hi = max(z_i, z_o) + 220.0

    with bd.BuildSketch(bd.Plane.XY.offset(z_lo)) as sk:
        bd.Polygon(
            (x_hi, yi),
            (x_ho, yo),
            (x_to, yo),
            (x_ti, yi),
            align=None,
        )
    return bd.extrude(sk.sketch.faces()[0], amount=z_hi - z_lo)


def _make_le_strip_cutter_port(le_frac: float = 0.085):
    """Tapered prism slicing the sleek leading-edge titanium erosion strip along the port wing."""
    y_in = 740.0
    y_out = spec.WING_HALF_SPAN - 40.0
    x_le_i, c_i, z_i, _, _, _ = spec.wing_params_at_y(y_in)
    x_le_o, c_o, z_o, _, _, _ = spec.wing_params_at_y(y_out)

    with bd.BuildSketch(bd.Plane.XY.offset(600.0)) as sk:
        bd.Polygon(
            (x_le_i + 40.0, y_in),
            (x_le_o + 40.0, y_out),
            (x_le_o - le_frac * c_o, y_out),
            (x_le_i - le_frac * c_i, y_in),
            align=None,
        )
    return bd.extrude(sk.sketch.faces()[0], amount=950.0)


@memo
def build_port_wing_full():
    """Smooth continuous port (+Y) main wing solid from Y=520 to Y=5350 (used for nacelle trimming too)."""
    # Evenly spaced spanwise stations from inside fuselage flank (Y=520) to winglet root (Y=5350)
    n_st = 9
    faces = []
    for i in range(n_st):
        y = 520.0 + (spec.WING_HALF_SPAN - 520.0) * (i / (n_st - 1))
        x_le, chord, z_c, twist, thick, camber = spec.wing_params_at_y(y)
        faces.append(_airfoil_face_at_y(y, x_le, chord, z_c, twist, thick, camber, n_side=24))
    return bd.loft(faces)


@memo
def _build_port_winglet():
    """Graceful blended curved scimitar winglet sweeping smoothly up and back from the port wingtip."""
    x0, c0, z0, tw0, th0, cam0 = spec.wing_params_at_y(spec.WING_HALF_SPAN)
    y0 = spec.WING_HALF_SPAN

    # 7 smoothly curved stations bending from cant 0 deg (wingtip) up to 74 deg swept scimitar tip
    # (frac, dy, dz, dx_le, chord, cant_deg, twist_deg, thick)
    wl_curve = [
        (0.00,   0.0,   0.0,    0.0, c0,    4.6, tw0,  th0),
        (0.16,  95.0,  28.0,  -38.0, 535.0, 18.0, -1.2, 0.110),
        (0.32, 190.0,  86.0,  -95.0, 465.0, 36.0, -0.8, 0.105),
        (0.50, 280.0, 185.0, -180.0, 390.0, 56.0, -0.4, 0.100),
        (0.70, 365.0, 345.0, -310.0, 315.0, 69.0,  0.0, 0.095),
        (0.88, 445.0, 520.0, -455.0, 240.0, 74.0,  0.0, 0.090),
        (1.00, 505.0, 665.0, -565.0, 165.0, 76.0,  0.0, 0.085),
    ]
    faces = []
    for _, dy, dz, dx_le, ch, cant, tw, th in wl_curve:
        faces.append(
            _canted_airfoil_face(
                (x0 + dx_le, y0 + dy, z0 + dz),
                ch,
                cant,
                tw,
                th,
                cam0 * 0.5,
                n_side=20,
            )
        )
    return bd.loft(faces)


@memo
def _wing_subparts():
    """Build fixed wing structure (port & starboard) + separate articulated flaps & ailerons."""
    wing_raw_port = build_port_wing_full()
    winglet_port = _build_port_winglet()

    # Fuselage OML + belly pod expanded by 1.5 mm creates a crisp aerodynamic seal gap at both wing roots
    fus_hull = fus.build_fuselage_oml(inset=-1.5) + fus._build_belly_pod(inset=-1.5)
    # Main gear wheel well cutout inside wing underside (tall enough to clear retracted tire at Z <= 847!)
    wing_gear_bay_port = bd.Pos(spec.MAIN_GEAR_X, 960.0, 745.0) * bd.Box(540.0, 1020.0, 345.0)
    # Small recessed strut slot extending out to main gear pivot (Y = 1430, Z <= 915)
    strut_bay_port = bd.Pos(spec.MAIN_GEAR_X, 1180.0, 755.0) * bd.Box(240.0, 520.0, 315.0)

    # Leading-edge titanium strip (front 8.5% chord, cleanly separated by 1 mm seam)
    le_cutter_outer = _make_le_strip_cutter_port(0.086)
    le_cutter_strip = _make_le_strip_cutter_port(0.084)

    # Control surface cutouts (generous 28 mm cove clearance ahead of hinge so flaps deflect 35 deg cleanly!)
    flap_bay = _make_surface_cutter_port(spec.FLAP_Y_IN, spec.FLAP_Y_OUT, spec.FLAP_CHORD_FRAC, gap_y=12.0, fwd_ext=28.0)
    ail_bay = _make_surface_cutter_port(spec.AILERON_Y_IN, spec.AILERON_Y_OUT, spec.AILERON_CHORD_FRAC, gap_y=12.0, fwd_ext=24.0)

    # Exact control surface volumes (starting cleanly 4 mm behind hinge axis)
    flap_zone = _make_surface_cutter_port(spec.FLAP_Y_IN, spec.FLAP_Y_OUT, spec.FLAP_CHORD_FRAC, gap_y=0.0, fwd_ext=-4.0)
    ail_zone = _make_surface_cutter_port(spec.AILERON_Y_IN, spec.AILERON_Y_OUT, spec.AILERON_CHORD_FRAC, gap_y=0.0, fwd_ext=-4.0)

    # Carve main port wing
    main_port = wing_raw_port - [fus_hull, wing_gear_bay_port, strut_bay_port, le_cutter_outer, flap_bay, ail_bay]
    le_strip_port = (wing_raw_port & le_cutter_strip) - [fus_hull, wing_gear_bay_port]
    flap_port = wing_raw_port & flap_zone
    aileron_port = wing_raw_port & ail_zone

    # Split winglet cleanly into main Pearl White winglet + Electric Cyan accent tip + LED nav light
    # Start winglet 1.5 mm outboard of Y = WING_HALF_SPAN so zero tangent overlap with main wing
    wl_trim_plane = bd.Pos(0.0, spec.WING_HALF_SPAN + 500.0, 1500.0) * bd.Box(3000.0, 997.0, 2000.0)
    wl_clean = winglet_port & wl_trim_plane
    tip_cut_z = 1765.0
    wl_lower = wl_clean & (bd.Pos(-400.0, 5600.0, tip_cut_z - 602.0) * bd.Box(2000.0, 1200.0, 1200.0))
    wl_tip = wl_clean & (bd.Pos(-400.0, 5600.0, tip_cut_z + 602.0) * bd.Box(2000.0, 1200.0, 1200.0))

    # Recessed LED wingtip navigation light pod on outer winglet elbow
    nav_box_cut = bd.Pos(-260.0, 5580.0, 1410.0) * bd.Rot(0, 0, -24) * bd.Box(145.0, 80.0, 44.0)
    wl_lower = wl_lower - nav_box_cut
    nav_lens_port = (wl_clean & (bd.Pos(-256.0, 5584.0, 1410.0) * bd.Rot(0, 0, -24) * bd.Box(132.0, 74.0, 34.0)))

    # Mirror cleanly across Plane.XZ for starboard (-Y) wing, and re-trim root against exact fus_hull!
    main_stbd = bd.mirror(main_port, about=bd.Plane.XZ) - fus_hull
    le_strip_stbd = bd.mirror(le_strip_port, about=bd.Plane.XZ) - fus_hull
    wl_lower_stbd = bd.mirror(wl_lower, about=bd.Plane.XZ)
    wl_tip_stbd = bd.mirror(wl_tip, about=bd.Plane.XZ)
    nav_lens_stbd = bd.mirror(nav_lens_port, about=bd.Plane.XZ)
    flap_stbd = bd.mirror(flap_port, about=bd.Plane.XZ)
    aileron_stbd = bd.mirror(aileron_port, about=bd.Plane.XZ)

    # Apply finishes
    spec.apply_finish(main_port, spec.mat_airframe_white, "wing_main_port")
    spec.apply_finish(main_stbd, spec.mat_airframe_white, "wing_main_stbd")
    spec.apply_finish(le_strip_port, spec.mat_titanium, "wing_le_strip_port")
    spec.apply_finish(le_strip_stbd, spec.mat_titanium, "wing_le_strip_stbd")
    spec.apply_finish(wl_lower, spec.mat_airframe_white, "winglet_port")
    spec.apply_finish(wl_lower_stbd, spec.mat_airframe_white, "winglet_stbd")
    spec.apply_finish(wl_tip, spec.mat_cyan_accent, "winglet_tip_port")
    spec.apply_finish(wl_tip_stbd, spec.mat_cyan_accent, "winglet_tip_stbd")
    spec.apply_finish(nav_lens_port, lambda: spec.mat_led("nav_red"), "nav_light_port")
    spec.apply_finish(nav_lens_stbd, lambda: spec.mat_led("nav_green"), "nav_light_stbd")

    spec.apply_finish(flap_port, spec.mat_airframe_white, "flap_port")
    spec.apply_finish(flap_stbd, spec.mat_airframe_white, "flap_stbd")
    spec.apply_finish(aileron_port, spec.mat_airframe_white, "aileron_port")
    spec.apply_finish(aileron_stbd, spec.mat_airframe_white, "aileron_stbd")

    fixed = bd.Compound(
        children=[
            main_port,
            main_stbd,
            le_strip_port,
            le_strip_stbd,
            wl_lower,
            wl_lower_stbd,
            wl_tip,
            wl_tip_stbd,
            nav_lens_port,
            nav_lens_stbd,
        ],
        label="wing_structure",
    )
    return {
        "fixed": fixed,
        "flap_port": flap_port,
        "flap_stbd": flap_stbd,
        "aileron_port": aileron_port,
        "aileron_stbd": aileron_stbd,
    }


@model
def wing_structure():
    return _wing_subparts()["fixed"]


@model
def flap_port():
    return _wing_subparts()["flap_port"]


@model
def flap_stbd():
    return _wing_subparts()["flap_stbd"]


@model
def aileron_port():
    return _wing_subparts()["aileron_port"]


@model
def aileron_stbd():
    return _wing_subparts()["aileron_stbd"]


@model
def wings():
    d = _wing_subparts()
    return bd.Compound(
        children=[d["fixed"], d["flap_port"], d["flap_stbd"], d["aileron_port"], d["aileron_stbd"]],
        label="wings",
    )


if __name__ == "__main__":
    wings()
