"""Curved 9-Meter SpaceX Starship Windward Structural Hull & TPS Sub-Layers.

Models the curved barrel section (R = 4500 mm, ~18.1 deg arc x 1300 mm tall) containing:
- steel_hull_section: 4 mm 304L cryogenic stainless steel barrel skin + 3 internal
  circumferential ring frames (with weight-relief lightening holes & stringer mouseholes)
  + 6 longitudinal T-section stringers + windward-to-leeward stainless steel edge fairing.
- ablative_layer: 2 mm Flight 5+ silicon-based secondary ablative protective sheet with
  stepped lower-right diagnostic cutaway and precision stud pass-through cutouts.
- thermal_blanket: 5 mm alumina-silica ceramic fiber felt thermal blanket with progressive
  stepped cutaway and precision stud/collar clearance holes.
"""

import math

import build123d as bd
from cad import model

import spec

# ---------------------------------------------------------------------------
# Curved Panel Envelope & Tile Grid Layout Constants
# ---------------------------------------------------------------------------
# Vertical seam separating bare leeward stainless steel (theta < THETA_BORDER)
# from the 180-deg windward black hexagonal heatshield (theta >= THETA_BORDER).
THETA_BORDER = -0.1050  # -6.02 deg

PANEL_THETA_MIN = THETA_BORDER - 0.0467  # ~210 mm bare leeward stainless steel strip
PANEL_THETA_MAX = THETA_BORDER + 5.0 * spec.TILE_COL_DTHETA + 0.0344  # +0.1640 rad (+9.40 deg)
PANEL_Z_MIN = -650.0
PANEL_Z_MAX = 650.0

# Stepped architectural cutaway boundaries (lower-right corner cleanly separates each layer by station)
BLANKET_CUT_THETA = THETA_BORDER + 3.55 * spec.TILE_COL_DTHETA
BLANKET_CUT_Z = -288.0

ABLATIVE_CUT_THETA = THETA_BORDER + 4.50 * spec.TILE_COL_DTHETA
ABLATIVE_CUT_Z = -288.0

# Tile stations intentionally left open in the lower-right cutaway zone
CUTAWAY_OPEN_STATIONS = frozenset(
    {
        (3, -2),  # Exposes ceramic blanket + 3 protruding studs
        (4, -1),  # Exposes ceramic blanket + 3 protruding studs
        (5, -1),  # Exposes ceramic blanket + 3 protruding studs
        (4, -2),  # Exposes Flight 5+ terracotta ablative layer + 3 studs
        (5, -2),  # Exposes bare 304L stainless steel hull skin + welded stud flanges
    }
)

# Articulated hero tile station (mounted on a live LinearJoint for service inspection)
HERO_TILE_STATION = (3, 0)

# Internal structural frame coordinates
RING_FRAME_ZS = (-460.0, 0.0, 460.0)
STRINGER_THETAS = (
    PANEL_THETA_MIN + 0.024,
    PANEL_THETA_MIN + 0.078,
    PANEL_THETA_MIN + 0.132,
    PANEL_THETA_MIN + 0.186,
    PANEL_THETA_MIN + 0.240,
    PANEL_THETA_MIN + 0.292,
)


def tile_stations():
    """Return list of (col, row, theta, z, is_half) for every tile position on the curved panel."""
    stations = []
    for col in range(6):
        theta = THETA_BORDER + col * spec.TILE_COL_DTHETA
        is_half = col == 0
        if col % 2 == 0:
            rows = (-2, -1, 0, 1, 2)
            z_offset = 0.0
        else:
            rows = (-2, -1, 0, 1)
            z_offset = 0.5 * spec.TILE_PITCH_Z
        for row in rows:
            z = row * spec.TILE_PITCH_Z + z_offset
            stations.append((col, row, theta, z, is_half))
    return stations


def _pin_hole_cutters_for_region(cut_theta_min: float, cut_z_max: float):
    """Build coaxial Ø17.2 mm cylindrical hole cutters for every stud inside the active layer region."""
    hole_r = spec.LAYER_STUD_HOLE_DIA / 2.0
    cutter_proto = bd.Pos(0.0, 0.0, -4.0) * bd.Cylinder(
        hole_r, 18.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    tools = []
    for _col, _row, theta, z, is_half in tile_stations():
        pins = spec.HALF_TILE_PINS if is_half else spec.FULL_TILE_PINS
        base_loc = spec.tile_frame_location(bd, spec.HULL_OUTER_R, theta, z)
        for px, py in pins:
            # Estimate pin angular/axial position to skip pins fully inside the stepped cutaway void
            pin_theta = theta + px / spec.HULL_OUTER_R
            pin_z = z + py
            if pin_theta > cut_theta_min + 0.005 and pin_z < cut_z_max - 20.0:
                continue
            tools.append(base_loc * bd.Pos(px, py, 0.0) * cutter_proto)
    return tools


def _make_leeward_edge_fairing():
    """Beveled 304L stainless steel aerodynamic edge-closeout trim strip along THETA_BORDER.

    Protects the exposed vertical edges of the ablative layer and ceramic fiber thermal blanket
    at the 180-deg windward-to-leeward TPS transition boundary.
    """
    # Strip runs along the leeward side immediately adjacent to THETA_BORDER - 0.0018 rad
    # Radial profile ramps smoothly from bare hull R=4500.0 up to R=4507.2 mm (covering the 7 mm sub-layers)
    theta_edge = THETA_BORDER - 0.00055  # 0.5 mm leeward clearance to half-tile crunchwrap at x = -1.53 mm
    width_arc = 28.0 / spec.HULL_OUTER_R
    theta_start = theta_edge - width_arc
    z_bot = -614.0
    z_top = 614.0

    # Build exact circular-arc inner boundary (R = HULL_OUTER_R) + tapered outer ramp on XY
    r0 = spec.HULL_OUTER_R
    r_high = spec.BLANKET_OUTER_R + 0.2  # 4507.2 mm
    r_step = r0 + 1.2
    theta_flat = theta_edge - 6.0 / spec.HULL_OUTER_R

    p_in_start = (r0 * math.cos(theta_start), r0 * math.sin(theta_start))
    p_in_end = (r0 * math.cos(theta_edge), r0 * math.sin(theta_edge))
    p_out_end = (r_high * math.cos(theta_edge), r_high * math.sin(theta_edge))
    p_out_flat = (r_high * math.cos(theta_flat), r_high * math.sin(theta_flat))
    p_out_start = (r_step * math.cos(theta_start), r_step * math.sin(theta_start))

    with bd.BuildSketch(bd.Plane.XY) as sk:
        with bd.BuildLine():
            bd.CenterArc(
                (0.0, 0.0),
                r0,
                math.degrees(theta_start),
                math.degrees(theta_edge - theta_start),
            )
            bd.Line(p_in_end, p_out_end)
            bd.Line(p_out_end, p_out_flat)
            bd.Line(p_out_flat, p_out_start)
            bd.Line(p_out_start, p_in_start)
        bd.make_face()

    fairing = bd.extrude(
        bd.Pos(-spec.HULL_OUTER_R, 0.0, z_bot) * sk.sketch.face(),
        amount=z_top - z_bot,
        dir=(0, 0, 1),
    ).solid()

    # Recessed flush fastener dimples along the strip for crisp aerospace detail
    dimple_proto = bd.Pos(0.0, 0.0, -1.0) * bd.Cylinder(
        3.2, 12.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    dimples = []
    theta_bolt = theta_edge - 10.0 / spec.HULL_OUTER_R
    for k in range(-5, 6):
        zb = k * 112.0
        loc = spec.tile_frame_location(bd, spec.HULL_OUTER_R + 3.2, theta_bolt, zb)
        dimples.append(loc * dimple_proto)
    fairing = (fairing - dimples).solid()
    fairing.label = "leeward_edge_fairing"
    fairing.material = spec.mat_stainless_304l()
    return fairing


@model
def steel_hull_section():
    """Curved 4 mm 304L stainless steel Starship barrel hull with internal ring frames & stringers."""
    # 1. Curved 4 mm 304L barrel outer tank skin (R = 4496..4500 mm)
    skin = spec.make_cyl_sector(
        bd,
        spec.HULL_INNER_R,
        spec.HULL_OUTER_R,
        PANEL_THETA_MIN,
        PANEL_THETA_MAX,
        PANEL_Z_MIN,
        PANEL_Z_MAX,
    )
    skin.label = "hull_skin_304l"
    skin.material = spec.mat_stainless_304l()

    # 2. Internal circumferential barrel-ring weld backing land at z = 0 (sits strictly inside R <= 4496)
    r_in = spec.HULL_INNER_R  # 4496.0
    r_str_web = r_in - 23.0  # 4473.0
    r_str_cap = r_str_web - 3.0  # 4470.0
    r_ring_web = r_in - 40.0  # 4456.0
    r_ring_cap = r_ring_web - 4.0  # 4452.0

    # 3. 3 internal circumferential T-section ring frames with stringer mouseholes & lightening holes
    ring_frames = []
    mousehole_dtheta = 22.0 / r_in  # Clears 18 mm stringer cap by 2 mm per side
    for idx, z_ring in enumerate(RING_FRAME_ZS, start=1):
        web = spec.make_cyl_sector(
            bd, r_ring_web, r_in, PANEL_THETA_MIN, PANEL_THETA_MAX, z_ring - 1.75, z_ring + 1.75
        )
        cap = spec.make_cyl_sector(
            bd, r_ring_cap, r_ring_web, PANEL_THETA_MIN, PANEL_THETA_MAX, z_ring - 11.0, z_ring + 11.0
        )
        ring = (web + cap).solid()

        # Cut stringer pass-through mouseholes (leaving continuous deep inner web & cap!)
        cutouts = []
        for th_s in STRINGER_THETAS:
            cutouts.append(
                spec.make_cyl_sector(
                    bd,
                    r_str_cap - 2.0,
                    r_in + 1.0,
                    th_s - mousehole_dtheta / 2.0,
                    th_s + mousehole_dtheta / 2.0,
                    z_ring - 16.0,
                    z_ring + 16.0,
                )
            )

        # Cut circular weight-relief lightening holes in the ring web midway between stringers
        r_hole_center = 0.5 * (r_ring_web + r_in)
        hole_cyl = bd.Cylinder(11.0, 20.0)  # Along Z through the horizontal ring web
        for i in range(len(STRINGER_THETAS) - 1):
            th_mid = 0.5 * (STRINGER_THETAS[i] + STRINGER_THETAS[i + 1])
            hx, hy, _ = spec.cyl_point(r_hole_center, th_mid, z_ring)
            cutouts.append(bd.Pos(hx, hy, z_ring) * hole_cyl)

        ring = (ring - cutouts).solid()
        ring.label = f"ring_frame_{idx}"
        ring.material = spec.mat_stainless_304l()
        ring_frames.append(ring)

    # 4. 6 internal longitudinal T-section stringers running full axial height through mouseholes
    stringers = []
    web_dtheta = 3.0 / r_in
    cap_dtheta = 18.0 / r_in
    for idx, th_s in enumerate(STRINGER_THETAS, start=1):
        s_web = spec.make_cyl_sector(
            bd, r_str_web, r_in, th_s - web_dtheta / 2.0, th_s + web_dtheta / 2.0, PANEL_Z_MIN, PANEL_Z_MAX
        )
        s_cap = spec.make_cyl_sector(
            bd, r_str_cap, r_str_web, th_s - cap_dtheta / 2.0, th_s + cap_dtheta / 2.0, PANEL_Z_MIN, PANEL_Z_MAX
        )
        st = (s_web + s_cap).solid()
        st.label = f"stringer_{idx}"
        st.material = spec.mat_stainless_304l()
        stringers.append(st)

    # 5. Leeward-to-windward stainless steel TPS edge fairing strip
    fairing = _make_leeward_edge_fairing()

    return bd.Compound(
        children=[skin, *ring_frames, *stringers, fairing],
        label="steel_hull_section",
    )


@model
def ablative_layer():
    """Flight 5+ 2 mm silicon-based secondary ablative protective layer with stepped cutaway."""
    # Starts right at THETA_BORDER - 0.0004 (flush behind leeward fairing, zero overlap)
    theta_min = THETA_BORDER - 0.0004
    sheet = spec.make_cyl_sector(
        bd,
        spec.HULL_OUTER_R,
        spec.ABLATIVE_OUTER_R,
        theta_min,
        PANEL_THETA_MAX,
        PANEL_Z_MIN,
        PANEL_Z_MAX,
    )

    # Cut stepped lower-right corner exposing bare 304L stainless steel skin & welded stud flanges
    cutaway_box = spec.make_cyl_sector(
        bd,
        spec.HULL_OUTER_R - 2.0,
        spec.ABLATIVE_OUTER_R + 2.0,
        ABLATIVE_CUT_THETA,
        PANEL_THETA_MAX + 0.02,
        PANEL_Z_MIN - 10.0,
        ABLATIVE_CUT_Z,
    )
    sheet = (sheet - cutaway_box).solid()

    # Cut coaxial Ø17.2 mm stud pass-through clearance holes
    hole_tools = _pin_hole_cutters_for_region(ABLATIVE_CUT_THETA, ABLATIVE_CUT_Z)
    sheet = (sheet - hole_tools).solid()
    sheet.label = "ablative_layer"
    sheet.material = spec.mat_ablative_layer()
    return sheet


@model
def thermal_blanket():
    """5 mm alumina-silica ceramic fiber felt thermal blanket with progressive cutaway."""
    theta_min = THETA_BORDER - 0.0004
    blanket = spec.make_cyl_sector(
        bd,
        spec.ABLATIVE_OUTER_R,
        spec.BLANKET_OUTER_R,
        theta_min,
        PANEL_THETA_MAX,
        PANEL_Z_MIN,
        PANEL_Z_MAX,
    )

    # Cut progressive lower-right cutaway exposing the Flight 5+ terracotta ablative layer below
    cutaway_box = spec.make_cyl_sector(
        bd,
        spec.ABLATIVE_OUTER_R - 2.0,
        spec.BLANKET_OUTER_R + 2.0,
        BLANKET_CUT_THETA,
        PANEL_THETA_MAX + 0.02,
        PANEL_Z_MIN - 10.0,
        BLANKET_CUT_Z,
    )
    blanket = (blanket - cutaway_box).solid()

    # Cut coaxial Ø17.2 mm stud & ceramic isolation collar pass-through holes
    hole_tools = _pin_hole_cutters_for_region(BLANKET_CUT_THETA, BLANKET_CUT_Z)
    blanket = (blanket - hole_tools).solid()
    blanket.label = "thermal_blanket"
    blanket.material = spec.mat_ceramic_felt()
    return blanket


if __name__ == "__main__":
    steel_hull_section()
    ablative_layer()
    thermal_blanket()
