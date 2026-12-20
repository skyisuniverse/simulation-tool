"""Internal electrochemistry, current collection, shock damping, and insulation parts.

Parts:
- build_top_baffle: PP top isolation baffle with gas vent chimney & fill/datum ports.
- build_internal_liner: PET Mylar open-top dielectric cup lining the aluminum can.
- build_bottom_cushion: Silicone footstep-shock damping pad beneath the jelly rolls.
- build_jelly_roll: Flat-wound racetrack NMC811/SiOx electrode jelly roll with wound detail.
- build_collector: High-current Al (+) or Cu (-) current collector bridge + laminated foil tabs.
"""

from __future__ import annotations

import build123d as bd
from bd_materials import metals, plastics
from cad.build123d import paint

from .geometry import CellSpec, cylinder_z, rounded_rect_prism, stadium_prism


def build_top_baffle(spec: CellSpec) -> bd.Solid:
    """Polypropylene top internal isolation baffle beneath the aluminum cover plate."""
    baffle = rounded_rect_prism(
        spec.liner_outer_w,
        spec.liner_outer_t,
        spec.baffle_thickness,
        max(1.0, spec.inner_r - spec.liner_wall_clr),
        z_bottom=spec.z_baffle_bot,
    )

    cuts = [
        # Central unobstructed thermal-runaway vent chimney
        stadium_prism(
            spec.vent_open_x,
            spec.vent_open_y,
            spec.baffle_thickness + 1.0,
            z_bottom=spec.z_baffle_bot - 0.5,
        )
    ]

    # Terminal shaft pass-through bores
    for sign in (-1.0, 1.0):
        cuts.append(
            cylinder_z(
                spec.term_shaft_d,
                spec.baffle_thickness + 1.0,
                z_bottom=spec.z_baffle_bot - 0.5,
                x=sign * spec.term_x,
            )
        )
        # Electrolyte fill injection (-X) and thermal equalization (+X) ports
        cuts.append(
            cylinder_z(
                4.20,
                spec.baffle_thickness + 1.0,
                z_bottom=spec.z_baffle_bot - 0.5,
                x=sign * spec.port_x_offset,
            )
        )

    baffle = baffle - cuts
    baffle.label = "top_isolation_baffle"
    baffle.material = plastics.pp()
    baffle.material.pbr = baffle.material.pbr.override(roughness=0.44)
    baffle.color = "#EAEFF5"
    return baffle


def build_internal_liner(spec: CellSpec) -> bd.Solid:
    """PET Mylar open-top dielectric cup liner protecting the core from the metal can."""
    z0 = spec.z_liner_bot
    h = spec.z_baffle_bot - z0
    outer_r = max(1.0, spec.inner_r - spec.liner_wall_clr)
    inner_r = max(0.8, outer_r - spec.liner_thickness)

    outer = rounded_rect_prism(spec.liner_outer_w, spec.liner_outer_t, h, outer_r, z_bottom=z0)
    # 0.45 mm bottom outer chamfer clears the 0.50 mm internal can floor fillet cleanly
    bot_edges = outer.edges().filter_by_position(bd.Axis.Z, z0 - 0.02, z0 + 0.02)
    if bot_edges:
        outer = outer.chamfer(0.45, None, bot_edges)

    cavity_z0 = spec.z_cushion_bot
    cavity = rounded_rect_prism(
        spec.liner_inner_w,
        spec.liner_inner_t,
        h + 1.0,
        inner_r,
        z_bottom=cavity_z0,
    )
    # Matching inner bottom chamfer maintains uniform wall thickness around bottom bevel
    cav_bot_edges = cavity.edges().filter_by_position(
        bd.Axis.Z, cavity_z0 - 0.02, cavity_z0 + 0.02
    )
    if cav_bot_edges:
        cavity = cavity.chamfer(0.45, None, cav_bot_edges)

    liner = outer - cavity
    liner.label = "internal_mylar_liner"
    liner.material = plastics.petg()
    liner.material.pbr = liner.material.pbr.override(roughness=0.25)
    liner.color = "#8EC5E8"
    return liner


def build_bottom_cushion(spec: CellSpec) -> bd.Solid:
    """Silicone vibration & footstep-shock damping pad beneath the dual jelly rolls."""
    cw = spec.liner_inner_w - 1.60
    ct = spec.liner_inner_t - 1.40
    pad = rounded_rect_prism(cw, ct, spec.cushion_thickness, 2.4, z_bottom=spec.z_cushion_bot)

    # Electrolyte wicking / compression relief perforations along the center gap line (Y = 0)
    holes = []
    for x in (-42.0, -28.0, -14.0, 0.0, 14.0, 28.0, 42.0):
        if abs(x) < cw / 2.0 - 6.0:
            holes.append(
                cylinder_z(
                    3.0,
                    spec.cushion_thickness + 0.6,
                    z_bottom=spec.z_cushion_bot - 0.3,
                    x=x,
                )
            )
    if holes:
        pad = pad - holes

    pad.label = "bottom_shock_cushion"
    pad.material = plastics.rubber()
    pad.material.pbr = pad.material.pbr.override(roughness=0.65)
    pad.color = "#4A5563"
    return pad


def build_jelly_roll(spec: CellSpec, side: str) -> bd.Solid:
    """Flat-wound racetrack NMC811/SiOx electrode jelly roll with visible wound layers."""
    assert side in ("front", "rear")
    cy = -spec.roll_center_y if side == "front" else spec.roll_center_y

    body = stadium_prism(spec.roll_w, spec.roll_t, spec.roll_h, z_bottom=spec.z_roll_bot, y=cy)

    cuts = []
    # 1. Central flat winding mandrel core slot running vertically through the roll
    core_t = 0.70
    core_w = max(10.0, spec.roll_w - spec.roll_t + core_t)
    cuts.append(
        stadium_prism(
            core_w,
            core_t,
            spec.roll_h + 1.0,
            z_bottom=spec.z_roll_bot - 0.5,
            y=cy,
        )
    )

    # 2. Concentric flat-wound layer grooves on top and bottom faces for authentic visual & cutaway detail
    groove_w = 0.22
    groove_d = 0.35
    for frac in (0.34, 0.56, 0.78):
        gt = spec.roll_t * frac
        gw = spec.roll_w - (spec.roll_t - gt)
        if gt - 2.0 * groove_w <= core_t + 0.3:
            continue
        for z_g in (spec.z_roll_top - groove_d, spec.z_roll_bot - 0.1):
            g_h = groove_d + 0.15
            ring_out = stadium_prism(gw, gt, g_h, z_bottom=z_g, y=cy)
            ring_in = stadium_prism(
                gw - 2.0 * groove_w,
                gt - 2.0 * groove_w,
                g_h + 0.2,
                z_bottom=z_g - 0.1,
                y=cy,
            )
            cuts.append(ring_out - ring_in)

    roll = body - cuts
    roll.label = f"jelly_roll_{side}"

    # Assign true physical NMC811/SiOx coated electrode + electrolyte bulk density (~2850 kg/m^3)
    electrode_mat = plastics.custom_plastic(
        "NMC811_SiOx_Electrode_Stack",
        2850.0,
        roughness=0.72,
    )
    roll.material = electrode_mat
    roll.color = "#2D333B"

    # Paint vertical outer perimeter faces white to represent the ceramic-coated microporous separator wrap
    paint_separator_wrap(roll, spec, side)
    return roll


def paint_separator_wrap(roll: bd.Solid, spec: CellSpec, side: str) -> None:
    """Paint the outer vertical perimeter faces of a jelly roll white for the ceramic separator."""
    cy = -spec.roll_center_y if side == "front" else spec.roll_center_y
    outer_wrap_faces = [
        f
        for f in roll.faces()
        if abs(f.normal_at().Z) < 0.2
        and (
            abs(f.bounding_box().max.Y - (cy + spec.roll_t / 2.0)) < 0.08
            or abs(f.bounding_box().min.Y - (cy - spec.roll_t / 2.0)) < 0.08
            or abs(f.bounding_box().max.X - spec.roll_w / 2.0) < 0.08
            or abs(f.bounding_box().min.X + spec.roll_w / 2.0) < 0.08
        )
    ]
    if outer_wrap_faces:
        paint(roll, outer_wrap_faces, "#ECEEE9")


def _build_laminated_tab(
    x_min: float,
    x_max: float,
    y_center: float,
    z_bot: float,
    z_top: float,
    base_y_width: float = 3.2,
    top_y_width: float = 2.4,
) -> bd.Solid:
    """Create a tapered laminated foil tab stack rising from jelly-roll top to collector bridge."""
    h = z_top - z_bot
    w = x_max - x_min
    b = base_y_width / 2.0
    t = top_y_width / 2.0
    # Trapezoidal cross-section in Y-Z plane (wide foil gather at bottom, tight weld foot at top)
    pts = [
        (y_center - b, z_bot),
        (y_center + b, z_bot),
        (y_center + b, z_bot + h * 0.25),
        (y_center + t, z_top - h * 0.15),
        (y_center + t, z_top),
        (y_center - t, z_top),
        (y_center - t, z_top - h * 0.15),
        (y_center - b, z_bot + h * 0.25),
    ]
    poly = bd.Plane.YZ * bd.Polygon(*pts)
    tab = bd.extrude(poly, amount=w, dir=(1, 0, 0))
    return bd.Pos(x_min, 0, 0) * tab


def build_collector(spec: CellSpec, positive: bool) -> bd.Solid:
    """Current collector bus bridge (+Al 1060 / -Cu C11000) with twin straddling foil tab banks."""
    sign = 1.0 if positive else -1.0
    tx = sign * spec.term_x

    # Horizontal collector bus bridge spans inboard of fill/datum port clearance out near roll end
    x_in = max(spec.port_x_offset + 4.0, spec.term_x - 15.0)   # 23.5 mm nominal
    x_out = min(spec.roll_w / 2.0 - 2.0, spec.term_x + 13.5)   # 52.0 mm nominal
    bridge_len = x_out - x_in
    bridge_cx = sign * ((x_in + x_out) / 2.0)
    bridge_y = min(spec.liner_inner_t - 3.0, 16.4)

    bridge = rounded_rect_prism(
        bridge_len,
        bridge_y,
        spec.collector_thickness,
        2.0,
        z_bottom=spec.z_collector_bot,
        x=bridge_cx,
    )

    # Four laminated foil tab banks (front & rear jelly rolls, inboard & outboard of rivet head)
    rivet_half = spec.term_rivet_d / 2.0 + 1.0  # 7.0 mm clear radius around terminal center
    inboard_a = x_in + 0.7
    inboard_b = spec.term_x - rivet_half
    outboard_a = spec.term_x + rivet_half
    outboard_b = min(x_out - 1.6, spec.roll_w / 2.0 - spec.roll_t / 2.0 + 0.85)

    tabs = []
    for y_sign in (-1.0, 1.0):
        yc = y_sign * spec.roll_center_y
        for xa, xb in ((inboard_a, inboard_b), (outboard_a, outboard_b)):
            if xb - xa >= 2.0:
                if sign > 0:
                    xmin, xmax = xa, xb
                else:
                    xmin, xmax = -xb, -xa
                tabs.append(
                    _build_laminated_tab(
                        xmin,
                        xmax,
                        yc,
                        spec.z_roll_top,
                        spec.z_collector_bot,
                    )
                )

    collector = bridge
    for tab in tabs:
        collector = collector + tab

    # Central terminal pass-through bore mating radially around the terminal shaft
    shaft_bore = cylinder_z(
        spec.term_shaft_d,
        spec.collector_thickness + 1.0,
        z_bottom=spec.z_collector_bot - 0.5,
        x=tx,
    )
    collector = collector - shaft_bore

    if positive:
        collector.label = "collector_positive"
        collector.material = metals.aluminum()
        collector.material.pbr = collector.material.pbr.override(roughness=0.22)
        collector.color = "#DCE3EB"
    else:
        collector.label = "collector_negative"
        collector.material = metals.copper()
        collector.material.pbr = collector.material.pbr.override(roughness=0.22)
        collector.color = "#D17643"

    return collector
