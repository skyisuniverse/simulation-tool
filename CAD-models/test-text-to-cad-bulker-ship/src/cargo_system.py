"""Dry-bulk cargo hatch coamings and articulated end-folding hatch covers for the EV-140 Bulker.

Each of the 4 cargo holds has:
  - A heavy welded marine steel hatch coaming with external vertical stiffener brackets,
    horizontal top flange rail, and end hinge clevises.
  - A pair of box-girder end-folding watertight hatch cover leaves (aft & forward), hinged
    at the outer-bottom coaming rim so they swing cleanly 0..84 deg with zero coaming or
    crane-pedestal collision.
"""

from __future__ import annotations

import build123d as bd
from bd_materials import metals
from cad import model
from cad.build123d import configuration_sequence, gear_pair, materials, mechanism_state, paint

import spec


def _steel_mat(hex_color: str, roughness: float = 0.48):
    mat = materials.powder_coat(hex_color, finish="satin", substrate=metals.mild_steel())
    mat.pbr = mat.pbr.override(roughness=roughness)
    return mat


def build_coaming(hold_spec: tuple[float, ...]) -> bd.Solid:
    """Build one welded hatch coaming with external vertical stiffener stays and hinge lugs."""
    num, xc, coam_l, coam_w, *_ = hold_spec
    t = spec.COAMING_WALL
    h = spec.COAMING_H
    z0 = spec.DECK_Z

    outer = bd.Pos(xc, 0.0, z0) * bd.Box(
        coam_l,
        coam_w,
        h,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    inner = bd.Pos(xc, 0.0, z0 - 50.0) * bd.Box(
        coam_l - 2.0 * t,
        coam_w - 2.0 * t,
        h + 150.0,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    coaming = outer - inner

    # Top coaming compression rim / stay rail projecting 180 mm outward
    rim_h = 160.0
    rim_out = bd.Pos(xc, 0.0, z0 + h - rim_h) * bd.Box(
        coam_l + 320.0,
        coam_w + 320.0,
        rim_h,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    rim_in = bd.Pos(xc, 0.0, z0 + h - rim_h - 40.0) * bd.Box(
        coam_l - 2.0 * t,
        coam_w - 2.0 * t,
        rim_h + 100.0,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    coaming = coaming + (rim_out - rim_in)

    # External vertical stiffener gusset brackets along port & starboard coaming walls
    stays: list[bd.Solid] = []
    n_side = 7
    for i in range(n_side):
        xi = xc - coam_l * 0.43 + coam_l * 0.86 * i / (n_side - 1)
        for sign in (-1.0, 1.0):
            y_wall = sign * (coam_w / 2.0)
            stay = bd.Pos(xi, y_wall + sign * 130.0, z0) * bd.Box(
                120.0,
                320.0,
                h - rim_h + 40.0,
                align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
            )
            stays.append(stay)

    # End stiffener brackets along fore & aft coaming walls
    n_end = 6
    for i in range(n_end):
        yi = -coam_w * 0.40 + coam_w * 0.80 * i / (n_end - 1)
        for sign in (-1.0, 1.0):
            x_wall = xc + sign * (coam_l / 2.0)
            stay = bd.Pos(x_wall + sign * 130.0, yi, z0) * bd.Box(
                320.0,
                120.0,
                h - rim_h + 40.0,
                align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
            )
            stays.append(stay)

    coaming = coaming + stays
    sol = coaming.solids()[0]
    sol.label = f"coaming_hold_{num}"
    sol.material = _steel_mat(spec.COLOR_COAMING, roughness=0.50)
    return sol


def build_hatch_leaf(hold_spec: tuple[float, ...], side: str) -> bd.Solid:
    """Build one corrugated/ribbed marine box-girder hatch cover leaf ('aft' or 'fwd').

    Placed in its closed (as-built, 0 deg) world position with 10 mm gasket clearance above coaming.
    """
    num, xc, coam_l, coam_w, *_ = hold_spec
    cover_l = coam_l + 2.0 * spec.HATCH_OVERHANG
    cover_w = coam_w + 2.0 * spec.HATCH_OVERHANG
    leaf_l = (cover_l - spec.HATCH_GAP) / 2.0
    t = spec.HATCH_COVER_T
    z_base = spec.COAMING_TOP_Z + 10.0  # 10 mm rubber gasket clearance -> zero overlap

    if side == "aft":
        x0 = xc - cover_l / 2.0
    else:
        x0 = xc + spec.HATCH_GAP / 2.0

    # Main box-girder panel (with sloped weather-shedding chamfered top deck!)
    base_plate = bd.Pos(x0, 0.0, z_base) * bd.Box(
        leaf_l,
        cover_w,
        t - 110.0,
        align=(bd.Align.MIN, bd.Align.CENTER, bd.Align.MIN),
    )
    top_crown = bd.Pos(x0 + 180.0, 0.0, z_base + t - 120.0) * bd.Box(
        leaf_l - 360.0,
        cover_w - 360.0,
        120.0,
        align=(bd.Align.MIN, bd.Align.CENTER, bd.Align.MIN),
    )

    # Transverse structural deck stiffening ribs on top of hatch cover (classic bulk carrier look)
    ribs: list[bd.Solid] = [top_crown]
    n_ribs = 5
    for i in range(n_ribs):
        rx = x0 + 700.0 + (leaf_l - 1_400.0) * i / (n_ribs - 1)
        rib = bd.Pos(rx, 0.0, z_base + t - 40.0) * bd.Box(
            200.0,
            cover_w - 600.0,
            95.0,
            align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
        )
        ribs.append(rib)

    # Longitudinal center spine & twin inspection/grain-loading mini-hatches
    spine = bd.Pos(x0 + 300.0, 0.0, z_base + t - 40.0) * bd.Box(
        leaf_l - 600.0,
        360.0,
        105.0,
        align=(bd.Align.MIN, bd.Align.CENTER, bd.Align.MIN),
    )
    ribs.append(spine)

    for y_sign in (-1.0, 1.0):
        manhole = bd.Pos(x0 + leaf_l * 0.5, y_sign * cover_w * 0.28, z_base + t - 20.0) * bd.Cylinder(
            radius=420.0,
            height=130.0,
            align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
        )
        ribs.append(manhole)

    leaf = base_plate + ribs
    sol = leaf.solids()[0]
    sol.label = f"hatch_{num}_{side}"
    sol.material = _steel_mat(spec.COLOR_HATCH, roughness=0.44)

    # Paint inspection hatches & ribs subtly darker trim for crisp CAD readability
    trim_mat = _steel_mat(spec.COLOR_COAMING, roughness=0.48)
    high_faces = [f for f in sol.faces() if f.bounding_box().min.Z >= z_base + t + 30.0]
    if high_faces:
        paint(sol, high_faces, trim_mat)

    return sol


def build_cargo_hold_assemblies() -> tuple[list[bd.Shape], list[tuple[str, str, str]]]:
    """Build all 4 coamings & 8 hinged hatch leaves with connected RevoluteJoints.

    Returns (parts_list, coupling_specs) where each coupling spec is
    (coupling_name, aft_joint_name, fwd_joint_name).
    """
    parts: list[bd.Shape] = []
    couplings: list[tuple[str, str, str]] = []

    for hold_spec in spec.HOLDS:
        num, xc, coam_l, _coam_w, *_ = hold_spec
        cover_l = coam_l + 2.0 * spec.HATCH_OVERHANG
        z_hinge = spec.COAMING_TOP_Z + 10.0

        coaming = build_coaming(hold_spec)
        aft_leaf = build_hatch_leaf(hold_spec, "aft")
        fwd_leaf = build_hatch_leaf(hold_spec, "fwd")

        # Aft leaf hinges at aft outer-bottom edge; +angle around (0,-1,0) lifts leaf UP & AFT
        aft_name = f"hold_{num}_aft"
        aft_axis = bd.Axis((xc - cover_l / 2.0, 0.0, z_hinge), (0.0, -1.0, 0.0))
        j_aft = bd.RevoluteJoint(aft_name, coaming, axis=aft_axis, angular_range=(0.0, 84.0))
        bd.RigidJoint(aft_name, aft_leaf, j_aft.location)
        j_aft.connect_to(aft_leaf.joints[aft_name], angle=0.0)

        # Forward leaf hinges at fwd outer-bottom edge; +angle around (0,+1,0) lifts leaf UP & FWD
        fwd_name = f"hold_{num}_fwd"
        fwd_axis = bd.Axis((xc + cover_l / 2.0, 0.0, z_hinge), (0.0, 1.0, 0.0))
        j_fwd = bd.RevoluteJoint(fwd_name, coaming, axis=fwd_axis, angular_range=(0.0, 84.0))
        bd.RigidJoint(fwd_name, fwd_leaf, j_fwd.location)
        j_fwd.connect_to(fwd_leaf.joints[fwd_name], angle=0.0)

        hold_group = bd.Compound(
            children=[coaming, aft_leaf, fwd_leaf],
            label=f"cargo_hold_{num}",
        )
        parts.append(hold_group)
        couplings.append((f"hold_{num}_hatch", aft_name, fwd_name))

    return parts, couplings


@model
def cargo_system() -> bd.Compound:
    """Standalone cargo coamings & articulated folding hatch covers subsystem."""
    parts, couplings = build_cargo_hold_assemblies()
    asm = bd.Compound(children=parts, label="cargo_system")

    for cname, aft_j, fwd_j in couplings:
        gear_pair(asm, cname, **{aft_j: 82.0, fwd_j: 82.0})

    mechanism_state(
        asm,
        "closed",
        hold_1_hatch=0.0,
        hold_2_hatch=0.0,
        hold_3_hatch=0.0,
        hold_4_hatch=0.0,
    )
    mechanism_state(
        asm,
        "open",
        hold_1_hatch=1.0,
        hold_2_hatch=1.0,
        hold_3_hatch=1.0,
        hold_4_hatch=1.0,
    )
    return configuration_sequence(
        asm,
        "hatch_cycle",
        [(0.0, "closed"), (2.5, "open"), (4.5, "open"), (7.0, "closed")],
    )


if __name__ == "__main__":
    cargo_system()
