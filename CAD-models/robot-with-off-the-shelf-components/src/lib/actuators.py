"""Off-the-shelf QDD planetary BLDC actuators & double-shear clevis helpers.

Each actuator consists of:
  1. Stator assembly (belongs to PARENT link): anodized housing with cooling fins & bronze accent band.
  2. Output flange + optional coaxial idler hub (belongs to CHILD link): brushed stainless/aluminum
     rotating faces spaced 0.5 mm axially from stator faces and 3.0 mm radially clear of parent cheek bores.

This clean split guarantees ZERO interference between parent and child links in any pose
and clean mechanical sweep during `cad model ranges`.
"""

from __future__ import annotations

import math

import build123d as bd

from lib.materials import (
    apply_actuator_accent,
    apply_actuator_output,
    apply_actuator_stator,
)
from lib.specs import CHEEK_AXIAL_GAP, HUB_AXIAL_GAP


def build_qdd_stator(spec: dict, label: str = "qdd_stator") -> list[bd.Part]:
    """QDD stator housing centered at Z = 0, axis along +Z, spanning Z = -L/2 .. +L/2."""
    od = spec["od"]
    length = spec["stator_len"]
    half_l = length / 2.0
    r = od / 2.0

    # Main stepped anodized stator barrel with subtle cooling relief groove
    main = bd.Cylinder(r, length, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.CENTER))
    # Subtle outer chamfer on end rims via profile or radial cooling grooves
    groove_r = r - 1.5
    groove = (
        bd.Cylinder(r + 1.0, 3.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.CENTER))
        - bd.Cylinder(groove_r, 3.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.CENTER))
    )
    housing = main - [bd.Pos(0, 0, -5.0) * groove, bd.Pos(0, 0, 5.0) * groove]

    # Small peripheral mounting bolt ears / recesses visually indicated via shallow bolt pockets
    bolt_r = r - 5.0
    n_bolts = 8 if od >= 90 else 6
    pockets = []
    for i in range(n_bolts):
        ang = 2.0 * math.pi * i / n_bolts
        bx, by = bolt_r * math.cos(ang), bolt_r * math.sin(ang)
        pockets.append(
            bd.Pos(bx, by, half_l - 2.0) * bd.Cylinder(2.2, 4.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
        )
        pockets.append(
            bd.Pos(bx, by, -half_l - 2.0) * bd.Cylinder(2.2, 4.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
        )
    housing = housing - pockets
    housing.label = f"{label}_body"
    apply_actuator_stator(housing)

    # Central bronze accent trim ring (sits cleanly in its own radial band, zero overlap with housing)
    ring_w = 2.6
    ring_cut = (
        bd.Cylinder(r + 0.5, ring_w + 0.2, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.CENTER))
        - bd.Cylinder(r - 1.2, ring_w + 0.2, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.CENTER))
    )
    housing = housing - ring_cut
    housing.label = f"{label}_body"
    apply_actuator_stator(housing)

    ring = (
        bd.Cylinder(r - 0.1, ring_w, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.CENTER))
        - bd.Cylinder(r - 1.1, ring_w, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.CENTER))
    )
    ring.label = f"{label}_ring"
    apply_actuator_accent(ring)

    return [housing, ring]


def build_qdd_output_hubs(
    spec: dict,
    parent_cheek_t: float,
    double_shear: bool = True,
    label: str = "qdd_hub",
) -> list[bd.Part]:
    """Rotating output flange (+Z side) and optional coaxial idler hub (-Z side).

    Spans:
      +Z output hub: Z = +(stator_len/2 + 0.5) .. +(stator_len/2 + parent_cheek_t + 1.0)
      -Z idler hub:  Z = -(stator_len/2 + parent_cheek_t + 1.0) .. -(stator_len/2 + 0.5)
    Mates flush against the child cheek inner face at ±(stator_len/2 + parent_cheek_t + 1.0).
    """
    half_l = spec["stator_len"] / 2.0
    z_in = half_l + HUB_AXIAL_GAP
    z_out = half_l + parent_cheek_t + CHEEK_AXIAL_GAP
    hub_h = z_out - z_in

    out_r = spec["output_od"] / 2.0
    out_hub = bd.Pos(0, 0, z_in) * bd.Cylinder(
        out_r, hub_h, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    # Central hollow cable pass-through bore in output hub
    bore_r = max(5.0, out_r * 0.30)
    out_hub = out_hub - (
        bd.Pos(0, 0, z_in - 1.0)
        * bd.Cylinder(bore_r, hub_h + 2.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    )
    out_hub.label = f"{label}_output"
    apply_actuator_output(out_hub)

    parts = [out_hub]
    if double_shear:
        idl_r = spec["idler_od"] / 2.0
        idl_hub = bd.Pos(0, 0, -z_out) * bd.Cylinder(
            idl_r, hub_h, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
        )
        idl_hub = idl_hub - (
            bd.Pos(0, 0, -z_out - 1.0)
            * bd.Cylinder(bore_r * 0.85, hub_h + 2.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
        )
        idl_hub.label = f"{label}_idler"
        apply_actuator_output(idl_hub)
        parts.append(idl_hub)

    return parts
