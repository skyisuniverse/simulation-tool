"""SpaceX Starship 9m 304L stainless-steel 2-ring barrel stack workpiece.

Models two stacked 9,000 mm OD x 1,829 mm tall x 4.0 mm wall stainless steel
rings resting at Z = Z_RING_BOT (820 mm), meeting at the circumferential weld
seam Z = Z_SEAM (2,649 mm), with internal circumferential T-ring stiffeners,
longitudinal seam weld strip, and circumferential weld joint band.
"""

import math

import build123d as bd
from cad import model

from lib import spec


def _segmented_circle_wire(radius: float, segments: int = 24):
    """Exact circular wire split into N smooth ThreePointArcs so OCCT tessellates
    9,000 mm diameter cylinders with < 0.4 mm chord sagitta (zero thin-wall poke-through!)."""
    edges = []
    step = 360.0 / segments
    for i in range(segments):
        a0 = math.radians(i * step)
        am = math.radians((i + 0.5) * step)
        a1 = math.radians((i + 1) * step)
        p0 = (radius * math.cos(a0), radius * math.sin(a0))
        pm = (radius * math.cos(am), radius * math.sin(am))
        p1 = (radius * math.cos(a1), radius * math.sin(a1))
        edges.append(bd.ThreePointArc(p0, pm, p1))
    return bd.Wire(edges)


def _ring_shell(z_bot: float, height: float, label: str, tint: str):
    """Create one thin-walled 9m Starship stainless cylinder shell (high-resolution analytic arcs)."""
    outer_w = _segmented_circle_wire(spec.RING_R_OUT, 24)
    inner_w = _segmented_circle_wire(spec.RING_R_IN, 24)
    face = bd.Face(outer_w, inner_wires=[inner_w])
    shell = bd.Pos(0, 0, z_bot) * bd.extrude(face, height, dir=(0, 0, 1))
    return spec.apply_look(shell, spec.mat_starship_stainless(), color=tint, label=label)


def _internal_stringers(z_bot: float, height: float, count: int, label: str):
    """Subtle internal vertical hat/L-stringer ribs welded along the inside wall
    (stopped 260 mm clear of top and bottom circumferential weld zones so the
    internal copper backing shoes seat cleanly against bare 4mm skin!)."""
    margin = 260.0
    rib_h = height - 2.0 * margin
    rib_w = 24.0
    rib_d = 32.0
    r_mid = spec.RING_R_IN - rib_d / 2.0 - 1.5
    ribs = []
    for i in range(count):
        ang = 360.0 * i / count + 22.5
        rad = math.radians(ang)
        x = r_mid * math.cos(rad)
        y = r_mid * math.sin(rad)
        rib = (
            bd.Pos(x, y, z_bot + margin)
            * bd.Rot(0, 0, ang)
            * bd.Box(
                rib_d,
                rib_w,
                rib_h,
                align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
            )
        )
        spec.apply_look(rib, spec.mat_starship_stainless(), color="#C4CCD4", label=f"stringer_{i}")
        ribs.append(rib)
    return bd.Compound(children=ribs, label=label)


def _circumferential_seam_band():
    """Visible laser-hybrid weld bead crown band on the exterior at Z = Z_SEAM."""
    band_h = 22.0
    bead_thk = 1.6
    outer_w = _segmented_circle_wire(spec.RING_R_OUT + bead_thk, 24)
    inner_w = _segmented_circle_wire(spec.RING_R_OUT + 0.2, 24)
    face = bd.Face(outer_w, inner_wires=[inner_w])
    bead = bd.Pos(0, 0, spec.Z_SEAM - band_h / 2.0) * bd.extrude(face, band_h, dir=(0, 0, 1))
    return spec.apply_look(bead, spec.mat_weld_bead(), color="#C7B28E", label="circ_weld_bead")


def _longitudinal_seam_strip(z_bot: float, height: float, angle_deg: float, label: str):
    """Thin exterior longitudinal seam indicator along one generator of a ring."""
    rad = math.radians(angle_deg)
    r_mid = spec.RING_R_OUT + 0.85
    strip = (
        bd.Pos(r_mid * math.cos(rad), r_mid * math.sin(rad), z_bot + 12.0)
        * bd.Rot(0, 0, angle_deg)
        * bd.Box(
            1.4,
            14.0,
            height - 24.0,
            align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
        )
    )
    return spec.apply_look(strip, spec.mat_weld_bead(), color="#C4B08C", label=label)


@model
def starship_ring_stack():
    """Two stacked 9m Starship 304L stainless steel barrel rings."""
    # Leave 0.4 mm micro-gap between upper and lower ring solids at Z_SEAM so
    # interference check sees two crisp, non-overlapping rings joined by the weld bead.
    lower = _ring_shell(spec.Z_RING_BOT, spec.RING_HEIGHT - 0.2, "lower_starship_ring", "#D6DCE2")
    upper = _ring_shell(spec.Z_SEAM + 0.2, spec.RING_HEIGHT - 0.2, "upper_starship_ring", "#DCE2E8")

    # Internal longitudinal tank stiffener stringers (24 per ring, clear of weld seam zone)
    lower_stringers = _internal_stringers(spec.Z_RING_BOT, spec.RING_HEIGHT, 24, "lower_stringers")
    upper_stringers = _internal_stringers(spec.Z_SEAM, spec.RING_HEIGHT, 24, "upper_stringers")

    # Circumferential weld bead + longitudinal weld seams (staggered 180 deg as on real Starship)
    circ_bead = _circumferential_seam_band()
    long_lower = _longitudinal_seam_strip(spec.Z_RING_BOT, spec.RING_HEIGHT, 180.0, "lower_long_seam")
    long_upper = _longitudinal_seam_strip(spec.Z_SEAM, spec.RING_HEIGHT, 0.0, "upper_long_seam")

    stack = bd.Compound(
        children=[
            lower,
            upper,
            lower_stringers,
            upper_stringers,
            circ_bead,
            long_lower,
            long_upper,
        ],
        label="starship_ring_stack",
    )

    bb = stack.bounding_box()
    assert abs(bb.size.X - (spec.RING_OD + 3.0)) < 2.0, bb.size
    assert abs((bb.max.Z - bb.min.Z) - 2.0 * spec.RING_HEIGHT) < 2.0, bb.size
    return stack


if __name__ == "__main__":
    starship_ring_stack()
