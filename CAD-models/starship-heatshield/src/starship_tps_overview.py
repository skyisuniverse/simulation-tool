"""SpaceX Starship Block 2 Upper-Stage — Full-Vehicle Thermal Protection System (TPS) Coverage.

Full-scale (9.0 m diameter x 52.1 m tall) architectural envelope showing how the heatshield
wraps the vehicle's windward side (+X facing reentry plasma, -X leeward bare 304L steel):
- 304L brushed stainless steel barrel + C1-tangent ogive nosecone with blunt stagnation dome.
- 180-deg windward black RCG ceramic TPS blanket & tile shell (+X hemisphere across barrel
  and ogive nosecone, wrapping over the nose stagnation cap).
- 180-deg opposed aft aerodynamic flaps (17 m total tip-to-tip span) with windward RCG
  tile armor, leeward bare 304L steel backs, and hull-mounted hinge thermal plasma shields.
- Block 2 swept forward aerodynamic flaps shifted leeward at 140-deg separation (reduced
  reentry heating) with windward RCG armor and hinge thermal deflector shields.
- Live RevoluteJoint articulation on all 4 flaps with named flight poses ("belly_flop_reentry",
  "ascent_stowed", "landing_flip") and a "reentry_to_flip" motion sequence.
"""

import math

import build123d as bd
from cad import model
from cad.build123d import configuration_sequence, mechanism_state

import spec

# ---------------------------------------------------------------------------
# Starship Block 2 Vehicle Dimensions (mm, true 1:1 scale, +Z up, +X windward)
# ---------------------------------------------------------------------------
SHIP_R = spec.HULL_OUTER_R  # 4500.0 mm (9.0 m diameter)
NOSE_CAP_R = 480.0  # Blunt hemispherical stagnation nose dome
OGIVE_R = 23410.0  # Tangent ogive arc radius
# Exact tangent transition from ogive arc to nose cap sphere
_OGIVE_XC = SHIP_R - OGIVE_R  # -18910.0 mm
_TIP_DZ = math.sqrt((OGIVE_R - NOSE_CAP_R) ** 2 - _OGIVE_XC**2)  # ~12961.9 mm
BARREL_H = 52100.0 - (_TIP_DZ + NOSE_CAP_R)  # ~38658.1 mm -> exact 52,100 mm total height
SHIP_H = BARREL_H + _TIP_DZ + NOSE_CAP_R  # 52,100.0 mm

TPS_CLEARANCE = 15.0  # Radial air gap in overview model so zero mesh/B-rep overlap with hull
TPS_THICKNESS = 48.0  # Combined ablative + ceramic blanket + 33 mm RCG tile shell envelope


def _ogive_radius_at_z(z: float, radial_offset: float = 0.0) -> float:
    """Outer radius of Starship hull (+ radial_offset) at axial height z."""
    if z <= BARREL_H:
        return SHIP_R + radial_offset
    dz = z - BARREL_H
    r_eff = OGIVE_R + radial_offset
    if dz <= _TIP_DZ * (r_eff / OGIVE_R):
        val = r_eff * r_eff - dz * dz
        if val > 0.0:
            r = _OGIVE_XC + math.sqrt(val)
            if r > 0.0:
                return r
    return 0.0


def _make_hull_profile_wire(radial_offset: float, z_bot: float, include_cap: bool = True):
    """Build smooth C1-tangent outer profile curve from z_bot up to nose apex on Plane.XZ."""
    r_barrel = SHIP_R + radial_offset
    r_og = OGIVE_R + radial_offset
    r_cap = NOSE_CAP_R + radial_offset

    # Exact tangent join point between ogive arc and spherical nose dome
    # Vector from ogive center (_OGIVE_XC, BARREL_H) to cap center (0, BARREL_H + _TIP_DZ)
    # has exact length (OGIVE_R - NOSE_CAP_R), invariant under radial offset!
    ux = (0.0 - _OGIVE_XC) / (OGIVE_R - NOSE_CAP_R)
    uz = _TIP_DZ / (OGIVE_R - NOSE_CAP_R)
    x_join = _OGIVE_XC + r_og * ux
    z_join = BARREL_H + r_og * uz
    z_apex = BARREL_H + _TIP_DZ + r_cap

    # Midpoint on the ogive arc for ThreePointArc
    ang_start = 0.0
    ang_end = math.atan2(uz, ux)
    ang_mid = 0.5 * (ang_start + ang_end)
    x_mid = _OGIVE_XC + r_og * math.cos(ang_mid)
    z_mid = BARREL_H + r_og * math.sin(ang_mid)

    # Midpoint on the nose dome cap arc
    cap_ang_mid = 0.5 * (ang_end + math.pi / 2.0)
    xc_mid = r_cap * math.cos(cap_ang_mid)
    zc_mid = BARREL_H + _TIP_DZ + r_cap * math.sin(cap_ang_mid)

    edges = [
        bd.Edge.make_line((r_barrel, 0.0, z_bot), (r_barrel, 0.0, BARREL_H)),
        bd.Edge.make_three_point_arc(
            (r_barrel, 0.0, BARREL_H),
            (x_mid, 0.0, z_mid),
            (x_join, 0.0, z_join),
        ),
    ]
    if include_cap:
        edges.append(
            bd.Edge.make_three_point_arc(
                (x_join, 0.0, z_join),
                (xc_mid, 0.0, zc_mid),
                (0.0, 0.0, z_apex),
            )
        )
    return edges, (x_join, z_join, z_apex)


def _make_starship_hull():
    """Smooth revolved hollow 304L stainless steel Starship Block 2 hull with aft engine skirt."""
    outer_edges, (_, _, z_apex) = _make_hull_profile_wire(0.0, 0.0, include_cap=True)
    # Hollow tank/payload shell (wall thickness 65 mm representative shell for overview mass)
    wall = 65.0
    in_edges, (_, _, z_in_apex) = _make_hull_profile_wire(-wall, 0.0, include_cap=True)
    bot_edge = bd.Edge.make_line((SHIP_R - wall, 0.0, 0.0), (SHIP_R, 0.0, 0.0))
    top_edge = bd.Edge.make_line((0.0, 0.0, z_apex), (0.0, 0.0, z_in_apex))
    wire = bd.Wire([bot_edge] + outer_edges + [top_edge] + list(reversed(in_edges)))
    face = bd.Face(wire)
    hull = bd.revolve(face, axis=bd.Axis.Z, revolution_arc=360.0).solid()
    hull.label = "starship_hull_304l"
    hull.material = spec.mat_stainless_304l()
    return hull


def _make_windward_tps_shell():
    """180-deg windward (+X hemisphere) black RCG ceramic heatshield shell + full nose cap dome."""
    r_in_off = TPS_CLEARANCE
    r_out_off = TPS_CLEARANCE + TPS_THICKNESS
    z_tps_bot = 350.0  # Starts cleanly above aft engine skirt lip

    in_edges, (x_in_j, z_in_j, z_in_apex) = _make_hull_profile_wire(r_in_off, z_tps_bot, include_cap=True)
    out_edges, (x_out_j, z_out_j, z_out_apex) = _make_hull_profile_wire(r_out_off, z_tps_bot, include_cap=True)

    # Close radial profile at bottom (z_tps_bot) and top (nose apex)
    bot_edge = bd.Edge.make_line(
        (SHIP_R + r_in_off, 0.0, z_tps_bot), (SHIP_R + r_out_off, 0.0, z_tps_bot)
    )
    top_edge = bd.Edge.make_line((0.0, 0.0, z_out_apex), (0.0, 0.0, z_in_apex))

    profile_face = bd.Face(bd.Wire([bot_edge] + out_edges + [top_edge] + list(reversed(in_edges))))

    # Revolve 180 deg across the windward (+X) hemisphere: azimuth -90 deg to +90 deg
    windward_half = (
        bd.Rot(0.0, 0.0, -90.0)
        * bd.revolve(profile_face, axis=bd.Axis.Z, revolution_arc=180.0)
    ).solid()

    # Full 360-deg thermal dome cap over the stagnation nose tip (Z >= BARREL_H + _TIP_DZ + 80)
    cap_in_r = NOSE_CAP_R + r_in_off
    cap_out_r = NOSE_CAP_R + r_out_off
    z_cap_c = BARREL_H + _TIP_DZ
    # Revolve a 42-deg polar dome cap over the leeward side too so nose stagnation tip is fully wrapped
    cap_ang = math.radians(42.0)
    p_i0 = (0.0, 0.0, z_cap_c + cap_in_r)
    p_i1 = (cap_in_r * math.sin(cap_ang), 0.0, z_cap_c + cap_in_r * math.cos(cap_ang))
    p_im = (cap_in_r * math.sin(cap_ang / 2), 0.0, z_cap_c + cap_in_r * math.cos(cap_ang / 2))
    p_o0 = (0.0, 0.0, z_cap_c + cap_out_r)
    p_o1 = (cap_out_r * math.sin(cap_ang), 0.0, z_cap_c + cap_out_r * math.cos(cap_ang))
    p_om = (cap_out_r * math.sin(cap_ang / 2), 0.0, z_cap_c + cap_out_r * math.cos(cap_ang / 2))

    dome_face = bd.Face(
        bd.Wire(
            [
                bd.Edge.make_line(p_i0, p_o0),
                bd.Edge.make_three_point_arc(p_o0, p_om, p_o1),
                bd.Edge.make_line(p_o1, p_i1),
                bd.Edge.make_three_point_arc(p_i1, p_im, p_i0),
            ]
        )
    )
    nose_dome = bd.revolve(dome_face, axis=bd.Axis.Z, revolution_arc=360.0).solid()

    tps = (windward_half + nose_dome).solid()
    tps.label = "windward_tps_shell"
    tps.material = spec.mat_rcg_black()
    return tps


def _make_flap_pair(
    name: str,
    root_z0: float,
    root_z1: float,
    tip_z0: float,
    tip_z1: float,
    span: float,
    thick_steel: float,
    thick_tps: float,
    side_sign: float = 1.0,
):
    """Build a trapezoidal swept aerodynamic flap as two non-overlapping solids in local flap coords.

    Local frame:
    - Origin on hinge axis at Z = root_z0, Y = 0 (hinge line runs along +Z, flap extends along side_sign * +Y)
    - +X is windward (black RCG ceramic TPS face)
    - -X is leeward (bare 304L brushed stainless steel back)
    """
    gap = 12.0  # Clean non-overlapping bondline separation between steel structure and TPS face
    s = side_sign
    # Planform polygon in YZ plane (y = s * span outward, z = axial)
    pts_yz = [
        (0.0, root_z0),
        (s * span, tip_z0),
        (s * span, tip_z1),
        (0.0, root_z1),
    ]
    if s < 0.0:
        pts_yz = list(reversed(pts_yz))

    face_mid = bd.Face(bd.Wire.make_polygon([bd.Vector(0.0, y, z) for y, z in pts_yz], close=True))
    inset = 180.0
    pts_bevel = [
        (0.0, root_z0 + inset * 0.5),
        (s * (span - inset), tip_z0 + inset * 0.7),
        (s * (span - inset), tip_z1 - inset * 0.7),
        (0.0, root_z1 - inset * 0.5),
    ]
    if s < 0.0:
        pts_bevel = list(reversed(pts_bevel))

    face_lee = bd.Face(
        bd.Wire.make_polygon([bd.Vector(-thick_steel, y, z) for y, z in pts_bevel], close=True)
    )
    steel_wing = bd.loft([face_mid, face_lee], ruled=True).solid()
    steel_wing.label = f"{name}_structure_304l"
    steel_wing.material = spec.mat_stainless_304l()

    # Windward RCG black heatshield armor: X from +gap to +(gap + thick_tps)
    face_tps_in = bd.Pos(gap, 0.0, 0.0) * face_mid
    face_tps_out = bd.Face(
        bd.Wire.make_polygon([bd.Vector(gap + thick_tps, y, z) for y, z in pts_bevel], close=True)
    )
    tps_armor = bd.loft([face_tps_in, face_tps_out], ruled=True).solid()
    tps_armor.label = f"{name}_windward_tps"
    tps_armor.material = spec.mat_rcg_black()

    return bd.Compound(children=[steel_wing, tps_armor], label=name)


def _make_aft_hinge_shield(side_sign: float):
    """Curved windward plasma shield fairing guarding the aft flap hinge gap against reentry gas."""
    # Starts strictly outside windward_tps_shell (R = 4563 mm) and clears the aft flap sweep
    r_tps_out = SHIP_R + TPS_CLEARANCE + TPS_THICKNESS  # 4563.0 mm
    y_in = r_tps_out + 18.0  # 4581 mm -> strictly outside TPS barrel
    y_out = r_tps_out + 420.0
    z0, z1 = 1100.0, 15200.0
    pts = [
        (80.0, side_sign * y_in),
        (420.0, side_sign * y_in),
        (360.0, side_sign * y_out),
        (120.0, side_sign * y_out),
    ]
    if side_sign < 0:
        pts = list(reversed(pts))
    face = bd.Face(bd.Wire.make_polygon([bd.Vector(x, y, z0) for x, y in pts], close=True))
    shield = bd.extrude(face, amount=z1 - z0, dir=(0, 0, 1)).solid()
    shield.label = "aft_hinge_shield_stbd" if side_sign > 0 else "aft_hinge_shield_port"
    shield.material = spec.mat_rcg_black()
    return shield


def _make_panel_reference_marker():
    """Subtle terracotta reference frame on the windward/leeward barrel seam locating starship_heatshield."""
    # Highlights the 1.42 m x 1.30 m curved barrel region detailed at 1:1 in starship_heatshield.py
    r_in = SHIP_R + TPS_CLEARANCE + TPS_THICKNESS + 12.0
    r_out = r_in + 35.0
    z_mid = 22000.0
    # Outer frame minus inner window along the -Y windward-to-leeward seam (theta = -90 deg)
    dtheta = 0.32  # ~1.45 m circumferential
    theta0 = -math.pi / 2.0 - 0.08
    theta1 = theta0 + dtheta

    def _arc_box(th_a, th_b, za, zb):
        arc_deg = math.degrees(th_b - th_a)
        rm = 0.5 * (r_in + r_out)
        zm = 0.5 * (za + zb)
        pl = bd.Plane(
            origin=(rm * math.cos(th_a), rm * math.sin(th_a), zm),
            x_dir=(math.cos(th_a), math.sin(th_a), 0.0),
            z_dir=(math.sin(th_a), -math.cos(th_a), 0.0),
        )
        rect = pl * bd.Rectangle(r_out - r_in, zb - za).face()
        return bd.revolve(rect, axis=bd.Axis.Z, revolution_arc=arc_deg).solid()

    outer = _arc_box(theta0, theta1, z_mid - 650.0, z_mid + 650.0)
    inner = _arc_box(theta0 + 0.025, theta1 - 0.025, z_mid - 540.0, z_mid + 540.0)
    frame = (outer - inner).solid()
    frame.label = "detail_panel_zone_callout"
    frame.material = spec.mat_ablative_layer()
    return frame


@model
def starship_tps_coverage():
    """Full-scale Starship Block 2 vehicle TPS coverage envelope with articulated flaps."""
    hull = _make_starship_hull()
    windward_tps = _make_windward_tps_shell()
    callout = _make_panel_reference_marker()

    # ------------------------------------------------------------------
    # Aft Flaps: 180-deg opposed along ±Y at base (17 m total tip-to-tip span)
    # ------------------------------------------------------------------
    aft_hinge_r = SHIP_R + 480.0  # Clears barrel, TPS shell & hinge shield across full 80-deg fold
    aft_hinge_x = -280.0  # Leeward of barrel centerline so windward plasma shield covers hinge gap
    aft_stbd_proto = _make_flap_pair(
        name="aft_flap_stbd",
        root_z0=1200.0,
        root_z1=15000.0,
        tip_z0=1900.0,
        tip_z1=10800.0,
        span=3520.0,
        thick_steel=320.0,
        thick_tps=110.0,
        side_sign=+1.0,
    )
    aft_port_proto = _make_flap_pair(
        name="aft_flap_port",
        root_z0=1200.0,
        root_z1=15000.0,
        tip_z0=1900.0,
        tip_z1=10800.0,
        span=3520.0,
        thick_steel=320.0,
        thick_tps=110.0,
        side_sign=-1.0,
    )

    # Starboard (+Y) aft flap
    aft_stbd_pos = (aft_hinge_x, aft_hinge_r, 0.0)
    aft_stbd = bd.Pos(*aft_stbd_pos) * aft_stbd_proto
    aft_stbd.label = "aft_flap_stbd"
    j_aft_stbd = bd.RevoluteJoint(
        "aft_flap_stbd", hull, axis=bd.Axis((aft_hinge_x, aft_hinge_r, 8000.0), (0.0, 0.0, 1.0)), angular_range=(-10.0, 80.0)
    )
    bd.RigidJoint("aft_flap_stbd", aft_stbd, j_aft_stbd.location)
    j_aft_stbd.connect_to(aft_stbd.joints["aft_flap_stbd"], angle=0.0)

    # Port (-Y) aft flap
    aft_port_pos = (aft_hinge_x, -aft_hinge_r, 0.0)
    aft_port = bd.Pos(*aft_port_pos) * aft_port_proto
    aft_port.label = "aft_flap_port"
    j_aft_port = bd.RevoluteJoint(
        "aft_flap_port", hull, axis=bd.Axis((aft_hinge_x, -aft_hinge_r, 8000.0), (0.0, 0.0, -1.0)), angular_range=(-10.0, 80.0)
    )
    bd.RigidJoint("aft_flap_port", aft_port, j_aft_port.location)
    j_aft_port.connect_to(aft_port.joints["aft_flap_port"], angle=0.0)

    aft_shield_stbd = _make_aft_hinge_shield(+1.0)
    aft_shield_port = _make_aft_hinge_shield(-1.0)

    # ------------------------------------------------------------------
    # Block 2 Forward Flaps: shifted leeward at 140-deg separation (±70 deg from -X)
    # ------------------------------------------------------------------
    fwd_z0, fwd_z1 = 39800.0, 47600.0
    # +580 mm radial pad clears the convex ogive midpoint bulge (~323 mm) plus 200 mm flap fold
    r_fwd_bot = _ogive_radius_at_z(fwd_z0, TPS_CLEARANCE + TPS_THICKNESS + 580.0)
    r_fwd_top = _ogive_radius_at_z(fwd_z1, TPS_CLEARANCE + TPS_THICKNESS + 580.0)
    fwd_hinge_len = math.hypot(r_fwd_bot - r_fwd_top, fwd_z1 - fwd_z0)

    # Leeward shift: azimuth ±110 deg from +X (which is ±70 deg from -X -> 140 deg leeward separation!)
    fwd_flaps = []
    for side_label, az_deg, side_sign in (
        ("fwd_flap_stbd", 110.0, +1.0),
        ("fwd_flap_port", -110.0, -1.0),
    ):
        az = math.radians(az_deg)
        p_bot = (r_fwd_bot * math.cos(az), r_fwd_bot * math.sin(az), fwd_z0)
        p_top = (r_fwd_top * math.cos(az), r_fwd_top * math.sin(az), fwd_z1)
        h_vec = (p_top[0] - p_bot[0], p_top[1] - p_bot[1], p_top[2] - p_bot[2])
        h_len = math.sqrt(h_vec[0] ** 2 + h_vec[1] ** 2 + h_vec[2] ** 2)
        h_dir = (h_vec[0] / h_len, h_vec[1] / h_len, h_vec[2] / h_len)

        fwd_proto = _make_flap_pair(
            name=side_label,
            root_z0=0.0,
            root_z1=fwd_hinge_len,
            tip_z0=1200.0,
            tip_z1=fwd_hinge_len - 2600.0,
            span=2200.0,
            thick_steel=200.0,
            thick_tps=85.0,
            side_sign=side_sign,
        )

        # Build right-handed frame at p_bot where local +Z = h_dir, local (side_sign * +Y) = outward radial,
        # and local +X faces windward (+X component > 0)
        y_dir = (side_sign * math.cos(az), side_sign * math.sin(az), 0.0)
        dot = y_dir[0] * h_dir[0] + y_dir[1] * h_dir[1] + y_dir[2] * h_dir[2]
        y_orth = (y_dir[0] - dot * h_dir[0], y_dir[1] - dot * h_dir[1], y_dir[2] - dot * h_dir[2])
        yl = math.sqrt(y_orth[0] ** 2 + y_orth[1] ** 2 + y_orth[2] ** 2)
        y_orth = (y_orth[0] / yl, y_orth[1] / yl, y_orth[2] / yl)
        x_dir = (
            y_orth[1] * h_dir[2] - y_orth[2] * h_dir[1],
            y_orth[2] * h_dir[0] - y_orth[0] * h_dir[2],
            y_orth[0] * h_dir[1] - y_orth[1] * h_dir[0],
        )
        flap_plane = bd.Plane(origin=p_bot, x_dir=x_dir, z_dir=h_dir)
        flap = bd.Location(flap_plane) * fwd_proto

        flap.label = side_label
        j_axis_dir = (side_sign * h_dir[0], side_sign * h_dir[1], side_sign * h_dir[2])
        j_fwd = bd.RevoluteJoint(
            side_label, hull, axis=bd.Axis(p_bot, j_axis_dir), angular_range=(-10.0, 75.0)
        )
        bd.RigidJoint(side_label, flap, j_fwd.location)
        j_fwd.connect_to(flap.joints[side_label], angle=0.0)
        fwd_flaps.append(flap)

    assembly = bd.Compound(
        children=[
            hull,
            windward_tps,
            callout,
            aft_stbd,
            aft_port,
            aft_shield_stbd,
            aft_shield_port,
            *fwd_flaps,
        ],
        label="starship_tps_coverage",
    )

    mechanism_state(
        assembly,
        "belly_flop_reentry",
        aft_flap_stbd=0.0,
        aft_flap_port=0.0,
        fwd_flap_stbd=0.0,
        fwd_flap_port=0.0,
    )
    mechanism_state(
        assembly,
        "ascent_stowed",
        aft_flap_stbd=68.0,
        aft_flap_port=68.0,
        fwd_flap_stbd=62.0,
        fwd_flap_port=62.0,
    )
    mechanism_state(
        assembly,
        "landing_flip",
        aft_flap_stbd=65.0,
        aft_flap_port=65.0,
        fwd_flap_stbd=15.0,
        fwd_flap_port=15.0,
    )
    return configuration_sequence(
        assembly,
        "reentry_to_flip",
        [
            (0.0, "ascent_stowed"),
            (2.0, "belly_flop_reentry"),
            (4.0, "belly_flop_reentry"),
            (6.0, "landing_flip"),
            (7.5, "ascent_stowed"),
        ],
    )


if __name__ == "__main__":
    starship_tps_coverage()
