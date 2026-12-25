"""Rotating Centrifuge Habitation Ring of the Aurelia-1 Orbital Space Habitat.

Models:
- centrifuge_ring: Complete 31.6 m outer diameter pressurized 12-bay habitat torus with
  aluminum-lithium + water-jacket hull, 12 external structural ribs, standoff Whipple MMOD
  armor shields, and 48 recessed panoramic borosilicate observation viewports.
- centrifuge_ring_cutaway: Architectural cutaway removing the +Z pressure hull roof and
  upper Whipple panels across 330 deg (15 deg .. 345 deg) while preserving the structural
  arch ribs and one intact 30 deg exterior bay (-15 deg .. +15 deg) for layered hull clarity.
"""

import math

import build123d as bd
from cad import model

import spec


def _face_from_rz(pts_rz):
    return bd.Face(bd.Wire.make_polygon([bd.Vector(r, 0.0, z) for r, z in pts_rz]))


def _revolve_arc_centered(face, center_deg: float, arc_deg: float):
    """Revolve an XZ-plane face symmetrically by arc_deg around Z, centered at center_deg."""
    start_deg = center_deg - arc_deg / 2.0
    placed_face = bd.Rot(0.0, 0.0, start_deg) * face
    return bd.revolve(placed_face, axis=bd.Axis.Z, revolution_arc=arc_deg)


def _window_angles():
    """Return the 24 panoramic window center angles (2 per 30-deg bay)."""
    angles = []
    for bay in range(spec.RING_BAY_COUNT):
        c = bay * 30.0
        angles.append((c - 7.5) % 360.0)
        angles.append((c + 7.5) % 360.0)
    return sorted(angles)


def _build_ring(cutaway: bool):
    """Build either the complete or cutaway centrifuge habitation ring."""
    children = []

    # 1. Main Pressurized Torus Hull (revolved chamfered octagon shell)
    outer_face = _face_from_rz(spec.ring_outer_profile_pts(0.0, 0.0))
    inner_face = _face_from_rz(spec.ring_inner_profile_pts())
    shell_section = outer_face - inner_face
    hull = bd.revolve(shell_section, axis=bd.Axis.Z, revolution_arc=360.0)

    # Spoke doorway bore cutouts through the inner ceiling wall (r = 12,200 .. 12,380)
    spoke_cutters = []
    for az, bore_r in (
        (0.0, spec.CREW_SPOKE_R_IN),
        (180.0, spec.CREW_SPOKE_R_IN),
        (90.0, spec.UTIL_SPOKE_R_IN),
        (270.0, spec.UTIL_SPOKE_R_IN),
    ):
        bore = (
            bd.Rot(0.0, 0.0, az)
            * bd.Pos(spec.RING_R_INNER - 100.0, 0.0, 0.0)
            * bd.Rot(0.0, 90.0, 0.0)
            * bd.Cylinder(bore_r, spec.RING_WALL_T + 220.0,
                          align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
        )
        spoke_cutters.append(bore)

    # Panoramic viewport cutouts on +Z and -Z hull walls (r = 13,425 .. 14,575, tangential w = 1,550)
    win_angles = _window_angles()
    win_w_tang = 1550.0
    win_r_span = spec.WINDOW_RADIAL_W
    win_cutters_pos_z = []
    win_cutters_neg_z = []

    for ang in win_angles:
        cut_top = (
            bd.Rot(0.0, 0.0, ang)
            * bd.Pos(spec.RING_R_CENTER, 0.0, spec.RING_HALF_Z - spec.RING_WALL_T / 2.0)
            * bd.Box(win_r_span, win_w_tang, spec.RING_WALL_T + 200.0)
        )
        cut_bot = (
            bd.Rot(0.0, 0.0, ang)
            * bd.Pos(spec.RING_R_CENTER, 0.0, -(spec.RING_HALF_Z - spec.RING_WALL_T / 2.0))
            * bd.Box(win_r_span, win_w_tang, spec.RING_WALL_T + 200.0)
        )
        win_cutters_pos_z.append(cut_top)
        win_cutters_neg_z.append(cut_bot)

    all_hull_cutters = spoke_cutters + win_cutters_neg_z + win_cutters_pos_z

    if cutaway:
        # Remove upper +Z hull above Z = +280 mm across 330 deg (15 deg .. 345 deg)
        # keeping bay 0 (-15 deg .. +15 deg) fully intact as an exterior section reference!
        cut_profile = bd.Face(
            bd.Wire.make_polygon([
                bd.Vector(spec.RING_R_INNER - 100.0, 0.0, 280.0),
                bd.Vector(spec.RING_R_OUTER + 100.0, 0.0, 280.0),
                bd.Vector(spec.RING_R_OUTER + 100.0, 0.0, spec.RING_HALF_Z + 150.0),
                bd.Vector(spec.RING_R_INNER - 100.0, 0.0, spec.RING_HALF_Z + 150.0),
            ])
        )
        cutaway_wedge = bd.revolve(
            bd.Rot(0.0, 0.0, 15.0) * cut_profile,
            axis=bd.Axis.Z,
            revolution_arc=330.0,
        )
        all_hull_cutters.append(cutaway_wedge)

    hull = hull - all_hull_cutters
    hull.label = "ring_pressure_hull"
    spec.apply_hull_shell(hull)
    children.append(hull)

    # 2. 12 External Circumferential Structural Rib Frames (exact coaxial revolutions)
    rib_outer_face = _face_from_rz(spec.ring_outer_profile_pts(spec.RING_RIB_DEPTH, spec.RING_RIB_DEPTH))
    rib_section = rib_outer_face - outer_face
    rib_arc_deg = math.degrees(spec.RING_RIB_WIDTH / spec.RING_R_CENTER)  # ~0.90 deg
    rib_proto = _revolve_arc_centered(rib_section, 0.0, rib_arc_deg)
    spec.apply_titanium_dark(rib_proto)

    ribs = []
    for k in range(spec.RING_BAY_COUNT):
        ang = spec.RING_RIB_ANGLE_OFFSET + k * 30.0
        rib = bd.Rot(0.0, 0.0, ang) * rib_proto
        rib.label = f"structural_rib_{k + 1:02d}"
        ribs.append(rib)
    children.append(bd.Compound(children=ribs, label="structural_ribs"))

    # 3. Whipple MMOD Armor Shield Panels (standoff 25 mm outside pressure hull, clear of ribs)
    bay_arc = 28.0  # Clear of 0.90 deg ribs on both ends (0.55 deg = ~135 mm clear gap per side)
    r_w0 = spec.RING_R_OUTER + spec.WHIPPLE_GAP
    r_w1 = r_w0 + spec.WHIPPLE_THICKNESS
    z_w0 = spec.RING_HALF_Z + spec.WHIPPLE_GAP
    z_w1 = z_w0 + spec.WHIPPLE_THICKNESS

    # 3a. Outer radial Whipple bumper panel prototype (one bay centered at 0 deg)
    outer_whipple_face = _face_from_rz([
        (r_w0, -1450.0),
        (r_w1, -1450.0),
        (r_w1, 1450.0),
        (r_w0, 1450.0),
    ])
    outer_whipple_proto = _revolve_arc_centered(outer_whipple_face, 0.0, bay_arc)
    spec.apply_hull_white(outer_whipple_proto)

    # Outer Whipple standoff mounting rails (top & bottom of panel, bridging the 25 mm gap cleanly)
    outer_standoff_face_top = _face_from_rz([
        (spec.RING_R_OUTER, 1280.0),
        (r_w0, 1280.0),
        (r_w0, 1360.0),
        (spec.RING_R_OUTER, 1360.0),
    ])
    outer_standoff_face_bot = _face_from_rz([
        (spec.RING_R_OUTER, -1360.0),
        (r_w0, -1360.0),
        (r_w0, -1280.0),
        (spec.RING_R_OUTER, -1280.0),
    ])
    outer_standoff_proto = _revolve_arc_centered(outer_standoff_face_top, 0.0, bay_arc - 2.0) + _revolve_arc_centered(
        outer_standoff_face_bot, 0.0, bay_arc - 2.0
    )
    spec.apply_titanium_light(outer_standoff_proto)

    # In cutaway mode, trim the outer Whipple panels on open bays at Z = +280 mm to match hull cut
    if cutaway:
        outer_whipple_cut_face = _face_from_rz([
            (r_w0, -1450.0),
            (r_w1, -1450.0),
            (r_w1, 280.0),
            (r_w0, 280.0),
        ])
        outer_whipple_open_proto = _revolve_arc_centered(outer_whipple_cut_face, 0.0, bay_arc)
        spec.apply_hull_white(outer_whipple_open_proto)
        outer_standoff_open_proto = _revolve_arc_centered(outer_standoff_face_bot, 0.0, bay_arc - 2.0)
        spec.apply_titanium_light(outer_standoff_open_proto)

    # 3b. Axial (+Z and -Z) Whipple armor panels with 2 panoramic window cutouts per bay
    def _make_axial_whipple_proto(z_sign: float):
        za = z_sign * z_w0
        zb = z_sign * z_w1
        zlo, zhi = min(za, zb), max(za, zb)
        panel_face = _face_from_rz([
            (12720.0, zlo),
            (15280.0, zlo),
            (15280.0, zhi),
            (12720.0, zhi),
        ])
        panel = _revolve_arc_centered(panel_face, 0.0, bay_arc)
        # Punch the 2 window openings in this bay (-7.5 deg and +7.5 deg)
        local_cuts = []
        for a in (-7.5, 7.5):
            local_cuts.append(
                bd.Rot(0.0, 0.0, a)
                * bd.Pos(spec.RING_R_CENTER, 0.0, z_sign * (z_w0 + spec.WHIPPLE_THICKNESS / 2.0))
                * bd.Box(win_r_span + 60.0, win_w_tang + 60.0, spec.WHIPPLE_THICKNESS + 100.0)
            )
        panel = panel - local_cuts
        spec.apply_hull_white(panel)

        # Standoff rail rings bridging Z = ±2000 to ±2025 along inner & outer edges of axial panel
        sa = z_sign * spec.RING_HALF_Z
        sb = z_sign * z_w0
        slo, shi = min(sa, sb), max(sa, sb)
        rail_in = _revolve_arc_centered(
            _face_from_rz([(12820.0, slo), (12940.0, slo), (12940.0, shi), (12820.0, shi)]),
            0.0, bay_arc - 2.0,
        )
        rail_out = _revolve_arc_centered(
            _face_from_rz([(15060.0, slo), (15180.0, slo), (15180.0, shi), (15060.0, shi)]),
            0.0, bay_arc - 2.0,
        )
        standoff = rail_in + rail_out
        spec.apply_titanium_light(standoff)
        return panel, standoff

    whipple_top_proto, standoff_top_proto = _make_axial_whipple_proto(1.0)
    whipple_bot_proto, standoff_bot_proto = _make_axial_whipple_proto(-1.0)

    # 3c. Inner radial gold-accented MLI strip panels on inner ceiling faces between spokes
    whipple_parts = []
    for k in range(spec.RING_BAY_COUNT):
        ang = k * 30.0
        rot = bd.Rot(0.0, 0.0, ang)

        # Outer radial bumper
        if cutaway and k != 0:
            ow = rot * outer_whipple_open_proto
            os_ = rot * outer_standoff_open_proto
        else:
            ow = rot * outer_whipple_proto
            os_ = rot * outer_standoff_proto
        ow.label = f"whipple_outer_bay_{k + 1:02d}"
        os_.label = f"whipple_outer_standoff_{k + 1:02d}"
        whipple_parts.extend([ow, os_])

        # Nadir (-Z) Whipple panel (always present)
        wb = rot * whipple_bot_proto
        sb = rot * standoff_bot_proto
        wb.label = f"whipple_nadir_bay_{k + 1:02d}"
        sb.label = f"whipple_nadir_standoff_{k + 1:02d}"
        whipple_parts.extend([wb, sb])

        # Zenith (+Z) Whipple panel (omitted on open bays in cutaway)
        if not cutaway or k == 0:
            wt = rot * whipple_top_proto
            st = rot * standoff_top_proto
            wt.label = f"whipple_zenith_bay_{k + 1:02d}"
            st.label = f"whipple_zenith_standoff_{k + 1:02d}"
            whipple_parts.extend([wt, st])

    children.append(bd.Compound(children=whipple_parts, label="whipple_shields"))

    # 4. Recessed Panoramic Viewport Bezels & Borosilicate Glass Panes
    # Bezel sits cleanly inside the cutout (4 mm clearance to hull wall -> 0.0 mm overlap)
    bezel_h = spec.RING_WALL_T + 20.0  # protrudes 20 mm gently above hull into Whipple gap
    bezel_w_r = win_r_span - 8.0
    bezel_w_t = win_w_tang - 8.0
    bezel_frame_t = 75.0
    bezel_proto = (
        bd.Box(bezel_w_r, bezel_w_t, bezel_h)
        - bd.Box(bezel_w_r - 2.0 * bezel_frame_t, bezel_w_t - 2.0 * bezel_frame_t, bezel_h + 10.0)
    )
    spec.apply_titanium_dark(bezel_proto)

    # Glass pane recessed inside bezel with 8 mm perimeter gap -> zero overlap, zero z-fighting
    glass_proto = bd.Box(
        bezel_w_r - 2.0 * bezel_frame_t - 16.0,
        bezel_w_t - 2.0 * bezel_frame_t - 16.0,
        spec.WINDOW_GLASS_T,
    )
    spec.apply_viewport_glass(glass_proto)

    viewports = []
    for idx, ang in enumerate(win_angles, start=1):
        # Nadir viewport (always present)
        loc_bot = bd.Rot(0.0, 0.0, ang) * bd.Pos(
            spec.RING_R_CENTER, 0.0, -(spec.RING_HALF_Z - spec.RING_WALL_T / 2.0 + 10.0)
        )
        bz_b = loc_bot * bezel_proto
        gl_b = loc_bot * glass_proto
        bz_b.label = f"viewport_nadir_bezel_{idx:02d}"
        gl_b.label = f"viewport_nadir_glass_{idx:02d}"
        viewports.extend([bz_b, gl_b])

        # Zenith viewport (present on all bays in full model; only bay 0 [-15..+15 deg] in cutaway)
        in_bay_0 = (ang < 15.0) or (ang > 345.0)
        if not cutaway or in_bay_0:
            loc_top = bd.Rot(0.0, 0.0, ang) * bd.Pos(
                spec.RING_R_CENTER, 0.0, spec.RING_HALF_Z - spec.RING_WALL_T / 2.0 + 10.0
            )
            bz_t = loc_top * bezel_proto
            gl_t = loc_top * glass_proto
            bz_t.label = f"viewport_zenith_bezel_{idx:02d}"
            gl_t.label = f"viewport_zenith_glass_{idx:02d}"
            viewports.extend([bz_t, gl_t])

    children.append(bd.Compound(children=viewports, label="panoramic_viewports"))

    label = "centrifuge_ring_cutaway" if cutaway else "centrifuge_ring"
    result = bd.Compound(children=children, label=label)
    bb = result.bounding_box()
    expected_diam = 2.0 * (spec.RING_R_OUTER + spec.WHIPPLE_GAP + spec.WHIPPLE_THICKNESS)
    assert abs(bb.size.X - expected_diam) < 25.0, f"Unexpected ring diameter: {bb.size}"
    return result


@model
def centrifuge_ring():
    """Complete 31.6 m diameter pressurized centrifuge habitation ring."""
    return _build_ring(cutaway=False)


@model
def centrifuge_ring_cutaway():
    """Architectural cutaway of the centrifuge ring exposing the interior habitat."""
    return _build_ring(cutaway=True)


if __name__ == "__main__":
    centrifuge_ring()
    centrifuge_ring_cutaway()
