"""ARES-IV Martian Surface Habitat — Hexapod Self-Leveling Foundation & Landing Gear.

Builds:
  - Heavy machined titanium structural ring platform (Z = 1250..1550, R = 3550..4960)
    with radial shear webs and outer regolith apron flange.
  - 6 self-leveling articulated tripod/A-frame landing leg assemblies at 60-deg intervals
    (30, 90, 150, 210, 270, 330 deg), elevating the habitat 1.25 m above Martian terrain
    for thermal decoupling and boulder clearance.
  - Hydraulic leveling actuators, articulated circular basalt footpads (Z = 0),
    and soil anchor collars.
"""

from __future__ import annotations

import math

import build123d as bd
from cad import model

import spec


def _make_strut(p0: tuple[float, float, float], p1: tuple[float, float, float], radius: float):
    """Build a solid cylinder connecting p0 to p1 in world coordinates."""
    v0 = bd.Vector(*p0)
    v1 = bd.Vector(*p1)
    diff = v1 - v0
    length = diff.length
    direction = diff.normalized()
    plane = bd.Plane(origin=v0, z_dir=direction)
    return plane * bd.Cylinder(
        radius,
        length,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )


def _build_ring_platform():
    """Machined box-section circular foundation ring beam carrying hull & regolith shell."""
    # Main lower flange & upper flange + inner/outer webs as a clean revolved I/box ring
    r_in = spec.R_RING_IN
    r_out = spec.R_RING_OUT
    z0 = spec.Z_RING_BOT
    z1 = spec.Z_RING_TOP
    h = z1 - z0

    outer_cyl = bd.Pos(0, 0, z0) * bd.Cylinder(
        r_out, h, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    inner_bore = bd.Pos(0, 0, z0 - 10) * bd.Cylinder(
        r_in, h + 20, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    ring = outer_cyl - inner_bore

    # Carve weight-saving recessed side channel around the outer rim (Z = 1320..1480)
    groove_out = bd.Pos(0, 0, z0 + 65) * bd.Cylinder(
        r_out + 5, h - 130, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    groove_in = bd.Pos(0, 0, z0 + 60) * bd.Cylinder(
        r_out - 110, h - 120, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    ring = ring - (groove_out - groove_in)

    # Add 24 radial stiffener gussets inside the outer rim channel
    gussets = []
    for i in range(24):
        ang = i * 15.0
        g = bd.Rot(0, 0, ang) * bd.Pos(r_out - 58, 0, z0 + 65) * bd.Box(
            110, 45, h - 130, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
        )
        gussets.append(g)
    ring = ring + gussets
    spec.apply_material(ring, "titanium", "titanium_dark", "foundation_ring")

    # High-visibility aerospace safety orange perimeter trim band (non-overlapping recessed strip)
    # Place 6 curved warning bumper plates at the leg stations on the outer ring rim
    bumpers = []
    for idx, deg in enumerate(spec.LEG_ANGLES_DEG):
        ang = math.radians(deg)
        # Bracket box mounted radially beneath the ring (Z = 1040..1250)
        b_loc = bd.Rot(0, 0, deg) * bd.Pos(r_out - 420, 0, z0)
        bracket = b_loc * bd.Box(
            620, 520, 210, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MAX)
        )
        spec.apply_material(bracket, "titanium", "titanium_dark", f"leg_mount_{idx + 1}")
        bumpers.append(bracket)

        # Orange alignment stripe cap on outer rim at each leg station
        cap = (
            bd.Rot(0, 0, deg)
            * bd.Pos(r_out + 18, 0, z0 + h / 2)
            * bd.Box(36, 440, 110, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.CENTER))
        )
        spec.apply_material(cap, "orange_coat", "safety_orange", f"ring_marker_{idx + 1}")
        bumpers.append(cap)

    return [ring, *bumpers]


def _build_leg_assembly(idx: int, deg: float):
    """Build one heavy self-leveling tripod landing leg assembly at azimuth `deg`."""
    ang = math.radians(deg)
    ca, sa = math.cos(ang), math.sin(ang)
    tx, ty = -sa, ca  # tangential unit vector

    r_pad = spec.R_FOOTPAD_RING
    pad_cx, pad_cy = r_pad * ca, r_pad * sa

    # Footpad assembly resting strictly on Z = 0
    pad_base = bd.Pos(pad_cx, pad_cy, 0) * bd.Cylinder(
        520, 95, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    pad_bevel = bd.Pos(pad_cx, pad_cy, 95) * bd.Cone(
        520, 340, 115, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    pad = pad_base + pad_bevel
    spec.apply_material(pad, "titanium", "titanium_dark", f"footpad_{idx + 1}")

    # Articulated spherical ankle knuckle sitting atop footpad (Z = 210..390)
    ankle = bd.Pos(pad_cx, pad_cy, 300) * bd.Sphere(185)
    # Trim bottom of sphere flat at Z = 210 so it sits cleanly on pad top (no overlap!)
    ankle_cut = bd.Pos(pad_cx, pad_cy, 0) * bd.Box(
        600, 600, 210, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    ankle = ankle - ankle_cut
    spec.apply_material(ankle, "orange_coat", "safety_orange", f"leg_ankle_{idx + 1}")

    # Anchor collar / regolith drill boss on outer toe of footpad
    anchor_x = (r_pad + 420) * ca
    anchor_y = (r_pad + 420) * sa
    anchor = bd.Pos(anchor_x, anchor_y, 0) * bd.Cylinder(
        85, 340, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    # Cut overlap with footpad cleanly
    anchor = anchor - (bd.Pos(pad_cx, pad_cy, -5) * bd.Cylinder(522, 220, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)))
    spec.apply_material(anchor, "steel_polished", "steel_bright", f"ground_anchor_{idx + 1}")

    # Primary telescoping hydraulic leveling cylinder (outer barrel + inner chrome piston)
    # Runs from ankle top (Z = 390) up to leg mount bracket underside (Z = 1040, R = R_RING_OUT - 420)
    r_top = spec.R_RING_OUT - 420.0
    p_bot = (pad_cx - 35 * ca, pad_cy - 35 * sa, 390.0)
    p_top = (r_top * ca, r_top * sa, 1040.0)
    # Split into lower chrome piston rod (55%) and upper titanium hydraulic barrel (45%)
    p_mid = tuple(p_bot[k] + 0.52 * (p_top[k] - p_bot[k]) for k in range(3))

    piston = _make_strut(p_bot, p_mid, 82.0)
    piston = piston - ankle
    spec.apply_material(piston, "steel_polished", "steel_bright", f"leg_piston_{idx + 1}")

    barrel = _make_strut(p_mid, p_top, 128.0)
    # Miter top of tilted barrel cleanly flat at Z = 1039 (1 mm below leg mount underside Z = 1040)
    # Use a wide 1000x1000 box so the entire slanted elliptical cylinder end-cap is trimmed cleanly.
    barrel_top_trim = bd.Pos(p_top[0], p_top[1], 1039.5) * bd.Box(
        1000.0, 1000.0, 600.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    barrel = barrel - barrel_top_trim
    spec.apply_material(barrel, "titanium", "hull_frame", f"leg_cylinder_{idx + 1}")

    # Twin diagonal A-frame stabilizer struts from ankle flanks to underside of ring beam
    r_stab_top = spec.R_RING_OUT - 680.0
    side_span = 580.0
    ring_trim = bd.Pos(0, 0, spec.Z_RING_BOT) * bd.Cylinder(
        spec.R_RING_OUT + 100.0, 500.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    struts = []
    for s_idx, side in enumerate((-1.0, 1.0)):
        ps0 = (
            pad_cx - 120 * ca + side * 155 * tx,
            pad_cy - 120 * sa + side * 155 * ty,
            340.0,
        )
        ps1 = (
            r_stab_top * ca + side * side_span * tx,
            r_stab_top * sa + side * side_span * ty,
            spec.Z_RING_BOT,
        )
        st = _make_strut(ps0, ps1, 58.0)
        # Miter cleanly against ankle sphere and flat ring underside Z = Z_RING_BOT
        st = st - [ankle, ring_trim]
        spec.apply_material(st, "titanium", "titanium_dark", f"leg_brace_{idx + 1}_{s_idx + 1}")
        struts.append(st)

    # Inner tension tie strut connecting footpad heel to inner foundation ring flange
    p_tie0 = ((r_pad - 320) * ca, (r_pad - 320) * sa, 210.0)
    p_tie1 = ((spec.R_RING_IN + 220) * ca, (spec.R_RING_IN + 220) * sa, spec.Z_RING_BOT)
    tie = _make_strut(p_tie0, p_tie1, 52.0)
    tie = tie - [pad, ring_trim]
    spec.apply_material(tie, "aluminum", "hull_frame", f"leg_tie_{idx + 1}")

    return bd.Compound(
        children=[pad, ankle, anchor, piston, barrel, *struts, tie],
        label=f"landing_leg_{idx + 1}",
    )


@model
def foundation():
    """Complete hexapod leveling foundation and landing gear."""
    parts = _build_ring_platform()
    legs = [_build_leg_assembly(i, deg) for i, deg in enumerate(spec.LEG_ANGLES_DEG)]
    asm = bd.Compound(children=[*parts, *legs], label="foundation")
    bb = asm.bounding_box()
    assert abs(bb.min.Z - spec.Z_GROUND) < 1.0, f"Foundation must touch Z=0, got {bb.min.Z}"
    assert abs(bb.max.Z - spec.Z_RING_TOP) < 1.0, f"Foundation top must sit at {spec.Z_RING_TOP}, got {bb.max.Z}"
    return asm


if __name__ == "__main__":
    foundation()
