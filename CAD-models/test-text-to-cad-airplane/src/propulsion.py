"""Twin ultra-slender axial-flux electric propulsion nacelles and 5-blade swept
carbon scimitar propellers for the Aether EV-4 electric airplane.

Each nacelle is trimmed flush against the exact wing airfoil solid so there is
zero gap and zero interference. Propellers are separate models mounted on
counter-rotating RevoluteJoints in the root assembly.
"""

import math

import build123d as bd
from cad import model
from cad.build123d import memo

import spec
import wing as wing_mod


def _revolved_nacelle_solid(x_pts_r: list[tuple[float, float]]):
    """Revolve a smooth spline profile (x, r) 360 deg around the X axis."""
    pts = [bd.Vector(x, 0.0, r) for x, r in x_pts_r]
    curve = bd.Edge.make_spline(pts)
    edges = [curve]
    if x_pts_r[-1][1] > 1e-3:
        edges.append(bd.Edge.make_line(pts[-1], bd.Vector(x_pts_r[-1][0], 0.0, 0.0)))
    edges.append(bd.Edge.make_line(bd.Vector(x_pts_r[-1][0], 0.0, 0.0), bd.Vector(x_pts_r[0][0], 0.0, 0.0)))
    if x_pts_r[0][1] > 1e-3:
        edges.append(bd.Edge.make_line(bd.Vector(x_pts_r[0][0], 0.0, 0.0), pts[0]))
    face = bd.Face(bd.Wire(edges))
    return bd.revolve(face, axis=bd.Axis((0, 0, 0), (1, 0, 0)), revolution_arc=360.0)


def _spinner_solid_local():
    """Smooth parabolic spinner bullet cone centered on X axis (X = 1074..1400 mm)."""
    x0 = spec.NACELLE_FRONT_X + 4.0  # 4 mm crisp running gap in front of nacelle nose
    x_tip = x0 + spec.SPINNER_LEN
    r0 = spec.SPINNER_BASE_R

    pts = []
    n = 10
    for i in range(n):
        t = i / (n - 1)
        x = x0 + (x_tip - x0) * t
        # Smooth tangent-matched parabolic bullet nose (r=0 at tip, vertical tangent at tip)
        r = r0 * math.sqrt(max(1.0 - t ** 1.65, 0.0))
        pts.append((x, r))
    return _revolved_nacelle_solid(pts)


def _single_scimitar_blade_local(spin_sign: float = 1.0):
    """Build one true twisted, swept aerodynamic scimitar propeller blade extending along +Z.

    spin_sign = +1.0 for port propeller, -1.0 for counter-rotating starboard propeller.
    """
    # Radial stations: (r_z, chord, pitch_deg, sweep_y, rake_x, thick)
    # Pitch angle is measured from the rotation plane (YZ) toward the flight axis (+X):
    # higher pitch near hub, flatter near tip for uniform aerodynamic advance ratio.
    stations = [
        ( 88.0,  64.0, 52.0,   0.0,   0.0, 0.22),
        (195.0, 104.0, 43.0,  14.0,   6.0, 0.15),
        (360.0, 118.0, 33.0,  16.0,   8.0, 0.11),
        (535.0, 102.0, 26.0,  -4.0,   4.0, 0.09),
        (695.0,  68.0, 21.0, -34.0,  -4.0, 0.08),
        (780.0,  26.0, 18.0, -56.0, -10.0, 0.07),
    ]
    faces = []
    for rz, ch, pitch_deg, sw_y, rk_x, th in stations:
        # Build airfoil in local (u, v) where u is along chord (+u = LE) and v is thickness normal
        pts_uv = spec.naca_airfoil_xz(0.28 * ch, ch, 0.0, twist_deg=0.0, thickness=th, camber=0.025, n_side=16)
        ang = math.radians(pitch_deg)
        ca = math.cos(ang)
        sa = math.sin(ang)
        # Rotate chord from rotation tangent (+Y * spin_sign) toward flight forward (+X) by pitch_deg
        pts_3d = []
        for u, v in pts_uv:
            # Tangent unit vector = (0, spin_sign, 0), Forward unit vector = (1, 0, 0)
            # LE moves along (+sa, spin_sign * ca), thickness normal is (-ca, spin_sign * sa)
            lx = spec.PROP_HUB_X + rk_x + u * sa - v * ca
            ly = spin_sign * (sw_y + u * ca + v * sa)
            pts_3d.append(bd.Vector(lx, ly, rz))
        curve = bd.Edge.make_spline(pts_3d)
        te_close = bd.Edge.make_line(pts_3d[-1], pts_3d[0])
        faces.append(bd.Face(bd.Wire([curve, te_close])))
    return bd.loft(faces)


@memo
def _build_nacelle_pair():
    """Build port and starboard ultra-slim electric propulsion nacelles trimmed flush to the wings."""
    # Nacelle outer profile along X (X = 1070 front nose ring -> -680 tapered tail cone)
    # Compact, sleek bullet silhouette appropriate for a high-power axial-flux electric motor!
    nac_profile = [
        ( 1070.0, 125.0),
        ( 1020.0, 145.0),
        (  860.0, 163.0),
        (  600.0, 168.0),
        (  280.0, 160.0),
        (  -60.0, 134.0),
        ( -400.0,  86.0),
        ( -620.0,  34.0),
        ( -680.0,   0.0),
    ]
    nac_raw_local = _revolved_nacelle_solid(nac_profile)

    # Recessed annular cooling inlet cavity in the front face (X = 1018..1072, R = 78..112 mm)
    inlet_recess = (
        bd.Pos(1048.0, 0.0, 0.0)
        * bd.Rot(0, 90, 0)
        * (bd.Cylinder(114.0, 56.0) - bd.Cylinder(76.0, 60.0))
    )
    nac_hollow_nose = nac_raw_local - inlet_recess

    # Split sleek Electric Cyan accent collar band (X = 975..1005) & Stealth Carbon lower belly
    collar_cut = bd.Pos(990.0, 0.0, 0.0) * bd.Box(32.0, 400.0, 400.0)
    collar_band = bd.Pos(990.0, 0.0, 0.0) * bd.Box(29.0, 400.0, 400.0)
    lower_cut = bd.Pos(180.0, 0.0, -145.0) * bd.Box(2000.0, 400.0, 210.0)
    upper_cut = bd.Pos(180.0, 0.0,  145.0) * bd.Box(2000.0, 400.0, 366.0)

    # Dark metallic front stator core ring seated cleanly inside the annular cooling recess (X = 1020..1076)
    stator_ring = (
        bd.Pos(1030.0, 0.0, 0.0)
        * bd.Rot(0, 90, 0)
        * (bd.Cylinder(111.0, 10.0) - bd.Cylinder(78.0, 14.0))
    )
    # Subtle glowing cyan electric motor ring right around inner lip of cooling intake
    cyan_lip = (
        bd.Pos(1062.0, 0.0, 0.0)
        * bd.Rot(0, 90, 0)
        * (bd.Cylinder(118.0, 10.0) - bd.Cylinder(113.0, 14.0))
    )
    nac_hollow_nose = nac_hollow_nose - (
        bd.Pos(1062.0, 0.0, 0.0)
        * bd.Rot(0, 90, 0)
        * (bd.Cylinder(119.0, 12.0) - bd.Cylinder(112.0, 14.0))
    )

    nac_body_main = nac_hollow_nose - collar_cut
    nac_upper_local = nac_body_main & upper_cut
    nac_lower_local = nac_body_main & lower_cut
    nac_collar_local = nac_hollow_nose & collar_band

    # Place port nacelle in world frame and trim flush against exact port wing solid (zero overlap!)
    wing_port = wing_mod.build_port_wing_full()
    loc_port = bd.Pos(0.0, spec.NACELLE_Y, spec.NACELLE_Z)

    p_upper = (loc_port * nac_upper_local) - wing_port
    p_lower = (loc_port * nac_lower_local) - wing_port
    p_collar = (loc_port * nac_collar_local) - wing_port
    p_stator = loc_port * stator_ring
    p_lip = loc_port * cyan_lip

    # Mirror cleanly across Plane.XZ for starboard nacelle (automatically matches mirrored starboard wing!)
    s_upper = bd.mirror(p_upper, about=bd.Plane.XZ)
    s_lower = bd.mirror(p_lower, about=bd.Plane.XZ)
    s_collar = bd.mirror(p_collar, about=bd.Plane.XZ)
    s_stator = bd.mirror(p_stator, about=bd.Plane.XZ)
    s_lip = bd.mirror(p_lip, about=bd.Plane.XZ)

    spec.apply_finish(p_upper, spec.mat_airframe_white, "nacelle_upper_port")
    spec.apply_finish(p_lower, spec.mat_carbon_dark, "nacelle_lower_port")
    spec.apply_finish(p_collar, spec.mat_cyan_accent, "nacelle_collar_port")
    spec.apply_finish(p_stator, spec.mat_carbon_matte, "nacelle_stator_port")
    spec.apply_finish(p_lip, spec.mat_cyan_accent, "nacelle_inlet_ring_port")

    spec.apply_finish(s_upper, spec.mat_airframe_white, "nacelle_upper_stbd")
    spec.apply_finish(s_lower, spec.mat_carbon_dark, "nacelle_lower_stbd")
    spec.apply_finish(s_collar, spec.mat_cyan_accent, "nacelle_collar_stbd")
    spec.apply_finish(s_stator, spec.mat_carbon_matte, "nacelle_stator_stbd")
    spec.apply_finish(s_lip, spec.mat_cyan_accent, "nacelle_inlet_ring_stbd")

    return bd.Compound(
        children=[
            p_upper, p_lower, p_collar, p_stator, p_lip,
            s_upper, s_lower, s_collar, s_stator, s_lip,
        ],
        label="nacelles",
    )


@memo
def _build_propeller(side: str):
    """Build a 5-blade swept carbon scimitar propeller + parabolic spinner placed in world coords."""
    is_port = side == "port"
    y_pos = spec.NACELLE_Y if is_port else -spec.NACELLE_Y
    spin_sign = 1.0 if is_port else -1.0

    spinner_full = _spinner_solid_local()
    # Split brushed titanium base ring (X = 1074..1094) from Pearl White parabolic spinner cone
    ring_cut = bd.Pos(1084.0, 0.0, 0.0) * bd.Box(22.0, 300.0, 300.0)
    ring_zone = bd.Pos(1084.0, 0.0, 0.0) * bd.Box(19.0, 300.0, 300.0)
    spinner_cone = spinner_full - ring_cut
    spinner_ring = spinner_full & ring_zone

    # Build one blade and trim cleanly outside the spinner cone (1 mm clearance so zero overlap!)
    blade_raw = _single_scimitar_blade_local(spin_sign=spin_sign)
    blade_trimmed = blade_raw - spinner_full
    # Split outer 42 mm blade tip for Electric Cyan safety accent stripe
    tip_z = spec.PROP_RADIUS - 42.0
    blade_body = blade_trimmed & (bd.Pos(spec.PROP_HUB_X, 0.0, tip_z - 501.0) * bd.Box(400.0, 400.0, 1000.0))
    blade_tip = blade_trimmed & (bd.Pos(spec.PROP_HUB_X, 0.0, tip_z + 501.0) * bd.Box(400.0, 400.0, 1000.0))

    loc = bd.Pos(0.0, y_pos, spec.NACELLE_Z)
    p_cone = loc * spinner_cone
    p_ring = loc * spinner_ring
    spec.apply_finish(p_cone, spec.mat_airframe_white, f"spinner_cone_{side}")
    spec.apply_finish(p_ring, spec.mat_titanium, f"spinner_collar_{side}")

    parts = [p_cone, p_ring]
    for i in range(spec.PROP_BLADE_COUNT):
        deg = i * (360.0 / spec.PROP_BLADE_COUNT) + (18.0 if is_port else -18.0)
        rot = bd.Rot(deg, 0, 0)
        b_main = loc * rot * blade_body
        b_tip = loc * rot * blade_tip
        spec.apply_finish(b_main, spec.mat_carbon_dark, f"prop_blade_{i + 1}_{side}")
        spec.apply_finish(b_tip, spec.mat_cyan_accent, f"prop_tip_{i + 1}_{side}")
        parts.extend([b_main, b_tip])

    return bd.Compound(children=parts, label=f"propeller_{side}")


@model
def nacelles():
    return _build_nacelle_pair()


@model
def propeller_port():
    return _build_propeller("port")


@model
def propeller_stbd():
    return _build_propeller("stbd")


@model
def propulsion():
    return bd.Compound(
        children=[_build_nacelle_pair(), _build_propeller("port"), _build_propeller("stbd")],
        label="propulsion",
    )


if __name__ == "__main__":
    propulsion()
