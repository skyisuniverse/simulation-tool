"""ARES-IV Martian Surface Habitat — Al-Li 2195 Pressure Hull & Observation Cupola.

Builds:
  - Analytical revolved pressure vessel shell (lower ellipsoidal dished bulkhead,
    cylindrical barrel, upper ellipsoidal pressure dome, lower thrust mounting skirt
    seated flush on foundation ring Z = 1550).
  - External machined titanium circumferential ring frames and vertical stringers.
  - Framed openings for +X EVA Airlock, -X Rover Docking Tunnel, -Y Level 1 & Level 2
    panoramic armored observation viewports, and flanking Level 2 crew portholes.
  - Crown-mounted armored 8-facet trapezoidal Observation Cupola with multi-pane
    fused silica glazing (with explicit mesh air gap to prevent z-fighting).
  - Full sealed model (`pressure_hull`) and architectural cutaway (`pressure_hull_cutaway`).
"""

from __future__ import annotations

import math

import build123d as bd
from cad import model

import spec


def _make_wedge_solid(
    start_deg: float, end_deg: float, r_max: float, z_bot: float, z_top: float
):
    """Build an angular wedge sector solid centered on the Z-axis for cutaway trimming."""
    pts = [(0.0, 0.0)]
    steps = 16
    for i in range(steps + 1):
        a = math.radians(start_deg + (end_deg - start_deg) * i / steps)
        pts.append((r_max * math.cos(a), r_max * math.sin(a)))
    face = bd.Face(bd.Wire.make_polygon([bd.Vector(x, y, z_bot) for x, y in pts]))
    return bd.extrude(face, z_top - z_bot, dir=(0, 0, 1))


def _make_pressure_vessel_shell():
    """Smooth revolved Al-Li 2195 pressure vessel with lower thrust skirt."""
    r_in = spec.R_HULL_IN
    r_out = spec.R_HULL_OUT
    z_bot = spec.Z_HULL_BOT
    z_cb = spec.Z_HULL_CYL_BOT
    z_ct = spec.Z_HULL_CYL_TOP
    z_top = spec.Z_HULL_DOME_TOP
    r_cup = spec.R_CUPOLA_IN

    # Compute exact Z height where upper ellipse meets cupola opening radius r_cup
    h_dome = z_top - z_ct
    h_dish = z_cb - z_bot

    # Outer & inner elliptical arc endpoints at r = r_cup (top) and r = 0 (bottom)
    # Build in XZ plane (X = radius, Y = Z-height when using Plane.XZ? Careful:
    # Plane.XZ has x_dir=(1,0,0), y_dir=(0,0,1), normal=(0,-1,0), so 2D (x, y) -> 3D (x, 0, y)!)
    theta_cup_out = math.degrees(math.acos(r_cup / r_out))
    theta_cup_in = math.degrees(math.acos(r_cup / r_in))

    z_cup_out = z_ct + h_dome * math.sin(math.radians(theta_cup_out))
    z_cup_in = z_ct + (h_dome - 150.0) * math.sin(math.radians(theta_cup_in))

    # Build outer closed solid by revolving outer contour, subtract inner cavity solid
    # This avoids thin-wire self-intersection headaches and guarantees clean positive volume!
    with bd.BuildSketch(bd.Plane.XZ) as sk_out:
        with bd.BuildLine():
            # Bottom center (0, z_bot) -> lower ellipse -> (r_out, z_cb)
            bd.EllipticalCenterArc(
                center=(0.0, z_cb),
                x_radius=r_out,
                y_radius=h_dish,
                start_angle=-90.0,
                arc_size=90.0,
            )
            # Vertical cylinder wall (r_out, z_cb) -> (r_out, z_ct)
            bd.Line((r_out, z_cb), (r_out, z_ct))
            # Upper dome ellipse (r_out, z_ct) -> cupola opening
            bd.EllipticalCenterArc(
                center=(0.0, z_ct),
                x_radius=r_out,
                y_radius=h_dome,
                start_angle=0.0,
                arc_size=theta_cup_out,
            )
            # Top flat closure to Z-axis
            bd.Line((r_cup, z_cup_out), (0.0, z_cup_out))
            # Down Z-axis back to bottom center
            bd.Line((0.0, z_cup_out), (0.0, z_bot))
        bd.make_face()
    outer_solid = bd.revolve(sk_out.sketch.face(), axis=bd.Axis.Z, revolution_arc=360.0)

    with bd.BuildSketch(bd.Plane.XZ) as sk_in:
        with bd.BuildLine():
            bd.EllipticalCenterArc(
                center=(0.0, z_cb),
                x_radius=r_in,
                y_radius=h_dish - 140.0,
                start_angle=-90.0,
                arc_size=90.0,
            )
            bd.Line((r_in, z_cb), (r_in, z_ct))
            bd.EllipticalCenterArc(
                center=(0.0, z_ct),
                x_radius=r_in,
                y_radius=h_dome - 150.0,
                start_angle=0.0,
                arc_size=theta_cup_in,
            )
            # Extend bore straight up past outer top so cupola throat opens cleanly
            bd.Line((r_cup, z_cup_in), (r_cup, z_top + 200.0))
            bd.Line((r_cup, z_top + 200.0), (0.0, z_top + 200.0))
            bd.Line((0.0, z_top + 200.0), (0.0, z_bot + 140.0))
        bd.make_face()
    inner_cavity = bd.revolve(sk_in.sketch.face(), axis=bd.Axis.Z, revolution_arc=360.0)

    shell = outer_solid - inner_cavity

    # Lower cylindrical thrust skirt seated flush on foundation ring (Z = 1550 .. 2050)
    skirt_out = bd.Pos(0, 0, spec.Z_RING_TOP) * bd.Cylinder(
        r_out,
        z_cb - spec.Z_RING_TOP + 60.0,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    skirt_in = bd.Pos(0, 0, spec.Z_RING_TOP - 10.0) * bd.Cylinder(
        r_out - 120.0,
        z_cb - spec.Z_RING_TOP + 80.0,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    skirt = (skirt_out - skirt_in) - inner_cavity
    # Carve 12 oval access/lightening portals through the lower thrust skirt
    portals = []
    for i in range(12):
        ang = i * 30.0 + 15.0
        p = (
            bd.Rot(0, 0, ang)
            * bd.Pos(r_out - 60.0, 0, spec.Z_RING_TOP + 160.0)
            * bd.Rot(0, 90, 0)
            * bd.Cylinder(95.0, 320.0)
        )
        portals.append(p)
    skirt = skirt - portals

    return shell + skirt


def _hull_cutouts():
    """All portal & viewport punch solids for the pressure hull."""
    # +X EVA Airlock passage bore
    airlock_cut = (
        bd.Pos(spec.X_AIRLOCK_START - 250.0, 0, spec.Z_AIRLOCK_AXIS)
        * bd.Rot(0, 90, 0)
        * bd.Cylinder(
            spec.R_AIRLOCK_IN,
            900.0,
            align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
        )
    )
    # -X Rover Docking tunnel bore
    dock_cut = (
        bd.Pos(spec.X_DOCK_START + 250.0, 0, spec.Z_DOCK_AXIS)
        * bd.Rot(0, -90, 0)
        * bd.Cylinder(
            spec.R_DOCK_IN,
            900.0,
            align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
        )
    )
    # -Y Level 1 panoramic viewport opening (Z = 3420, width 1760, height 880)
    vp1_cut = bd.Pos(0, -spec.R_HULL_OUT + 40.0, 3420.0) * bd.Box(1760.0, 900.0, 880.0)
    # -Y Level 2 panoramic viewport opening (Z = 6020, width 2120, height 1020)
    vp2_cut = bd.Pos(0, -spec.R_HULL_OUT + 40.0, 6020.0) * bd.Box(2120.0, 900.0, 1020.0)

    # Flanking Level 2 crew cabin portholes at -150 deg and -30 deg (radius 340 mm, Z = 6020)
    portholes = []
    for deg in (-150.0, -30.0):
        ph = (
            bd.Rot(0, 0, deg)
            * bd.Pos(spec.R_HULL_OUT - 40.0, 0, 6020.0)
            * bd.Rot(0, 90, 0)
            * bd.Cylinder(340.0, 900.0)
        )
        portholes.append(ph)

    return [airlock_cut, dock_cut, vp1_cut, vp2_cut, *portholes]


def _build_external_frames(cutouts, cutaway: bool):
    """External titanium ring frames & vertical stringers outside pressure hull."""
    r_in = spec.R_HULL_OUT + 2.0  # 2 mm thermal pad clearance / tangent seat -> zero overlap
    r_out = spec.R_HULL_RIB_OUT

    rings = []
    for z_ring in (2060.0, 3420.0, 4775.0, 6020.0, 7140.0):
        ro = bd.Pos(0, 0, z_ring) * bd.Cylinder(r_out, 110.0)
        ri = bd.Pos(0, 0, z_ring) * bd.Cylinder(r_in, 130.0)
        rings.append(ro - ri)

    # 12 vertical stringer ribs between Z = 2060 and Z = 7140 (avoiding airlock/docking axes)
    stringers = []
    for i in range(12):
        deg = i * 30.0 + 15.0  # 15, 45, 75, 105, ... avoids 0, 180, +/-90 centerlines
        st = (
            bd.Rot(0, 0, deg)
            * bd.Pos((r_in + r_out) / 2.0, 0, 4600.0)
            * bd.Box(r_out - r_in, 95.0, 5080.0)
        )
        stringers.append(st)

    frame_solid = rings[0] + rings[1:] + stringers
    # Trim frames cleanly around all portals & viewports (plus wider margin for bezels)
    airlock_margin = (
        bd.Pos(spec.X_AIRLOCK_START - 250.0, 0, spec.Z_AIRLOCK_AXIS)
        * bd.Rot(0, 90, 0)
        * bd.Cylinder(spec.R_AIRLOCK_OUT + 40.0, 1100.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    )
    dock_margin = (
        bd.Pos(spec.X_DOCK_START + 250.0, 0, spec.Z_DOCK_AXIS)
        * bd.Rot(0, -90, 0)
        * bd.Cylinder(spec.R_DOCK_OUT + 40.0, 1100.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    )
    vp1_margin = bd.Pos(0, -spec.R_HULL_OUT, 3420.0) * bd.Box(1980.0, 1100.0, 1100.0)
    vp2_margin = bd.Pos(0, -spec.R_HULL_OUT, 6020.0) * bd.Box(2340.0, 1100.0, 1240.0)
    ph_margins = [
        bd.Rot(0, 0, deg)
        * bd.Pos(spec.R_HULL_OUT, 0, 6020.0)
        * bd.Rot(0, 90, 0)
        * bd.Cylinder(430.0, 1100.0)
        for deg in (-150.0, -30.0)
    ]
    cuts = [*cutouts, airlock_margin, dock_margin, vp1_margin, vp2_margin, *ph_margins]
    if cutaway:
        cuts.append(
            _make_wedge_solid(
                spec.CUTAWAY_START_DEG,
                spec.CUTAWAY_END_DEG,
                spec.R_HULL_RIB_OUT + 200.0,
                spec.CUTAWAY_Z_BOT,
                spec.CUTAWAY_Z_TOP,
            )
        )
    frame_solid = frame_solid - cuts
    spec.apply_material(frame_solid, "titanium", "hull_frame", "hull_external_frames")
    return frame_solid


def _build_viewports(cutaway: bool):
    """Panoramic armored viewports (-Y, omitted in cutaway) and flanking portholes."""
    parts = []
    # Flanking Level 2 circular crew portholes (at -150 and -30 deg, outside cutaway)
    for idx, deg in enumerate((-150.0, -30.0)):
        rot = bd.Rot(0, 0, deg)
        # Titanium bezel collar embedded in hull opening (R = 3840..4180)
        bez_out = rot * bd.Pos(3990.0, 0, 6020.0) * bd.Rot(0, 90, 0) * bd.Cylinder(415.0, 320.0)
        bez_in = rot * bd.Pos(3990.0, 0, 6020.0) * bd.Rot(0, 90, 0) * bd.Cylinder(345.0, 360.0)
        bezel = bez_out - bez_in
        spec.apply_material(bezel, "titanium", "titanium_dark", f"porthole_bezel_{idx + 1}")
        parts.append(bezel)

        # Dual-pane fused silica glass with 12 mm radial clearance inside bezel & 35 mm air gap
        glass_outer = rot * bd.Pos(4045.0, 0, 6020.0) * bd.Rot(0, 90, 0) * bd.Cylinder(333.0, 28.0)
        glass_inner = rot * bd.Pos(3975.0, 0, 6020.0) * bd.Rot(0, 90, 0) * bd.Cylinder(333.0, 24.0)
        pane = glass_outer + glass_inner
        spec.apply_material(pane, "glass", "glass_silica", f"porthole_glass_{idx + 1}")
        parts.append(pane)

    if not cutaway:
        # Front (-Y) Level 1 & Level 2 armored panoramic viewports
        for tag, z_c, w, h in (("vp_level1", 3420.0, 1760.0, 880.0), ("vp_level2", 6020.0, 2120.0, 1020.0)):
            # Bezel extends smoothly from inner hull chord out toward regolith window hood
            y_mid = -spec.R_HULL_OUT - 35.0
            depth = 420.0
            outer_box = bd.Pos(0, y_mid, z_c) * bd.Box(w + 180.0, depth, h + 180.0)
            inner_box = bd.Pos(0, y_mid, z_c) * bd.Box(w, depth + 40.0, h)
            bezel = outer_box - inner_box
            # Trim inside hull cavity cleanly so bezel fits inside wall envelope
            inner_trim = bd.Pos(0, 0, z_c) * bd.Cylinder(spec.R_HULL_IN - 30.0, h + 300.0)
            bezel = bezel - inner_trim
            # Add central vertical mullion bar
            mullion = bd.Pos(0, y_mid - 20.0, z_c) * bd.Box(70.0, 160.0, h - 10.0)
            bezel = bezel + mullion
            spec.apply_material(bezel, "titanium", "titanium_dark", f"{tag}_bezel")
            parts.append(bezel)

            # Dual panes left & right of central mullion with 10 mm frame air gap
            half_w = (w - 90.0) / 2.0
            panes = []
            for side in (-1.0, 1.0):
                px = side * (45.0 + half_w / 2.0)
                panes.append(bd.Pos(px, y_mid - 45.0, z_c) * bd.Box(half_w - 16.0, 32.0, h - 18.0))
                panes.append(bd.Pos(px, y_mid + 20.0, z_c) * bd.Box(half_w - 16.0, 26.0, h - 18.0))
            glazing = panes[0] + panes[1:]
            spec.apply_material(glazing, "glass", "glass_silica", f"{tag}_glass")
            parts.append(glazing)

    return parts


def _build_cupola():
    """Crown-mounted 8-facet armored panoramic observation cupola skylight."""
    z_base = spec.Z_CUPOLA_BASE
    z_ring = spec.Z_CUPOLA_RING_TOP
    z_top = spec.Z_CUPOLA_TOP
    r_in = spec.R_CUPOLA_IN
    r_out = spec.R_CUPOLA_OUT
    r_top_out = spec.R_CUPOLA_TOP_OUT
    r_top_in = r_top_out - 240.0

    # Base titanium mounting ring seated onto the pressure dome crown
    base_ring = (
        bd.Pos(0, 0, z_base)
        * bd.Cylinder(r_out, z_ring - z_base, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
        - bd.Pos(0, 0, z_base - 10.0)
        * bd.Cylinder(r_in, z_ring - z_base + 20.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    )

    # Top crown ring cap (Z = z_top - 110 .. z_top)
    crown_ring = (
        bd.Pos(0, 0, z_top - 110.0)
        * bd.Cylinder(r_top_out, 110.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
        - bd.Pos(0, 0, z_top - 120.0)
        * bd.Cylinder(r_top_in, 130.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    )

    # 8 sloped trapezoidal structural mullions connecting base_ring to crown_ring
    h_win = (z_top - 110.0) - z_ring
    mullions = []
    for i in range(8):
        ang = math.radians(i * 45.0 + 22.5)
        ca, sa = math.cos(ang), math.sin(ang)
        p0 = bd.Vector((r_out - 85.0) * ca, (r_out - 85.0) * sa, z_ring)
        p1 = bd.Vector((r_top_out - 70.0) * ca, (r_top_out - 70.0) * sa, z_top - 110.0)
        dv = p1 - p0
        pl = bd.Plane(origin=p0, z_dir=dv.normalized(), x_dir=bd.Vector(ca, sa, 0))
        m = pl * bd.Box(150.0, 115.0, dv.length, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
        mullions.append(m)

    cupola_frame = base_ring + crown_ring + mullions
    spec.apply_material(cupola_frame, "titanium", "titanium_dark", "cupola_frame")

    # 8 sloped armored fused-silica window panes inset cleanly between mullions (with air gap)
    panes = []
    for i in range(8):
        ang = math.radians(i * 45.0)
        ca, sa = math.cos(ang), math.sin(ang)
        tx, ty = -sa, ca
        r_mid_bot = (r_out - 95.0) * math.cos(math.radians(22.5))
        r_mid_top = (r_top_out - 80.0) * math.cos(math.radians(22.5))
        p0 = bd.Vector(r_mid_bot * ca, r_mid_bot * sa, z_ring + 18.0)
        p1 = bd.Vector(r_mid_top * ca, r_mid_top * sa, z_top - 128.0)
        dv = p1 - p0
        pl = bd.Plane(origin=p0, z_dir=dv.normalized(), x_dir=bd.Vector(tx, ty, 0))
        # Tapered trapezoid via loft or conservative inset rectangle (guaranteed zero clash with mullions)
        w_top = 2.0 * r_mid_top * math.tan(math.radians(22.5)) - 175.0
        pane = pl * bd.Box(w_top, 38.0, dv.length, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
        panes.append(pane)

    # Circular top zenith skylight window (with 12 mm radial gap inside crown_ring)
    zenith_glass = bd.Pos(0, 0, z_top - 72.0) * bd.Cylinder(
        r_top_in - 12.0, 36.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    cupola_glass = panes[0] + panes[1:] + zenith_glass
    spec.apply_material(cupola_glass, "glass", "glass_silica", "cupola_glazing")

    # 4 Aerospace gold MLI thermal collar plates around cupola base flange
    mli_collar = (
        bd.Pos(0, 0, z_base + 5.0)
        * bd.Cylinder(r_out + 45.0, 120.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
        - bd.Pos(0, 0, z_base)
        * bd.Cylinder(r_out + 3.0, 130.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    )
    spec.apply_material(mli_collar, "gold_mli", "mli_gold", "cupola_mli_collar")

    return bd.Compound(
        children=[cupola_frame, cupola_glass, mli_collar],
        label="observation_cupola",
    )


def build_pressure_hull(cutaway: bool = False):
    """Build full or architectural cutaway Al-Li pressure hull assembly."""
    shell = _make_pressure_vessel_shell()
    cutouts = _hull_cutouts()

    # In cutaway mode, remove the front -Y architectural wedge sector
    all_cuts = list(cutouts)
    if cutaway:
        all_cuts.append(
            _make_wedge_solid(
                spec.CUTAWAY_START_DEG,
                spec.CUTAWAY_END_DEG,
                spec.R_HULL_OUT + 200.0,
                spec.CUTAWAY_Z_BOT,
                spec.CUTAWAY_Z_TOP,
            )
        )
    # Trim hull cleanly above cupola base ring + MLI collar footprint so zero overlap
    cupola_seat_cut = bd.Pos(0, 0, spec.Z_CUPOLA_BASE) * bd.Cylinder(
        spec.R_CUPOLA_OUT + 50.0, 400.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    all_cuts.append(cupola_seat_cut)

    viewports = _build_viewports(cutaway=cutaway)
    # Subtract bezel seats from pressure vessel shell so bezels inset flush with 0 overlap
    bezel_cuts = [p for p in viewports if "bezel" in (p.label or "")]
    shell = shell - [*all_cuts, *bezel_cuts]
    spec.apply_material(shell, "hull_white", "hull_white", "pressure_vessel_shell")

    frames = _build_external_frames(cutouts, cutaway=cutaway)
    cupola = _build_cupola()

    label = "pressure_hull_cutaway" if cutaway else "pressure_hull"
    return bd.Compound(
        children=[shell, frames, *viewports, cupola],
        label=label,
    )


@model
def pressure_hull():
    """Complete sealed Al-Li 2195 pressure hull with cupola and viewports."""
    hull = build_pressure_hull(cutaway=False)
    bb = hull.bounding_box()
    assert abs(bb.max.Z - spec.Z_CUPOLA_TOP) < 2.0, f"Cupola top mismatch: {bb.max.Z}"
    return hull


@model
def pressure_hull_cutaway():
    """Architectural cutaway Al-Li pressure hull exposing interior decks."""
    return build_pressure_hull(cutaway=True)


if __name__ == "__main__":
    pressure_hull()
    pressure_hull_cutaway()
