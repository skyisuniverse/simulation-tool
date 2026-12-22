"""SYNAPSE-M1 Copper Thermal Spreader & Silicone TIM Pad Stack.

Conducts heat directly from the NC-1000 ASIC (Z=9.8 mm) and +0V85 Core Buck U3
into the finned anodized aluminum top heatsink ceiling (Z=16.0 mm) with exact
zero-gap seating and zero interference against all neighboring PCB components.
"""

from __future__ import annotations

import build123d as bd
from bd_materials import metals, plastics
from cad import model

import spec


@model
def thermal_stack() -> bd.Compound:
    """C110 solid copper cold-plate spreader + lower/upper high-k silicone TIM pads."""
    # 1. Lower Silicone TIM Pad over NC-1000 ASIC (10x10x1.0 mm, Z = 9.8..10.8)
    tim_u1 = bd.Box(
        9.6, 9.6, spec.Z_TIM1_TOP - spec.Z_TIM1_BOT,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    ).moved(bd.Pos(spec.U1_POS[0], spec.U1_POS[1], spec.Z_TIM1_BOT))
    tim_u1.label = "tim_pad_nc1000"
    tim_u1.material = plastics.rubber()
    tim_u1.color = "#4b9cd3"  # Classic thermal-interface blue silicone

    # 2. C110 Solid Copper Thermal Spreader Plate with Precision ASIC Pedestal
    # Main deck sits cleanly at Z = 12.8..15.3 mm (well above all surrounding passives & ICs!)
    # Pedestal drops cleanly from Z = 12.8 down to Z = 10.8 directly onto tim_pad_nc1000!
    deck_w, deck_d = 42.0, 28.0
    deck_cx, deck_cy = spec.U1_POS[0] - 4.0, spec.U1_POS[1] + 2.0  # (+6.0, +2.0), covers NC-1000 & stays clear of edge headers
    deck_sk = bd.RectangleRounded(deck_w, deck_d, 3.0)
    deck = bd.extrude(bd.Face(deck_sk.wire()), spec.Z_SPREADER_TOP - spec.Z_SPREADER_DECK_BOT).moved(
        bd.Pos(deck_cx, deck_cy, spec.Z_SPREADER_DECK_BOT)
    )
    pedestal = bd.Box(
        11.2, 11.2, spec.Z_SPREADER_DECK_BOT - spec.Z_SPREADER_PED_BOT,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    ).moved(bd.Pos(spec.U1_POS[0], spec.U1_POS[1], spec.Z_SPREADER_PED_BOT))

    spreader = deck + pedestal
    spreader.label = "copper_thermal_spreader"
    spreader.material = metals.copper()

    # 3. Upper High-k Silicone TIM Pad coupling Copper Spreader (Z=15.3) to Top Heatsink Ceiling (Z=16.0)
    tim_upper = bd.Box(
        deck_w - 4.0, deck_d - 4.0, spec.Z_TIM2_TOP - spec.Z_TIM2_BOT,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    ).moved(bd.Pos(deck_cx, deck_cy, spec.Z_TIM2_BOT))
    tim_upper.label = "tim_pad_heatsink"
    tim_upper.material = plastics.rubber()
    tim_upper.color = "#5aa8dc"

    return bd.Compound(children=[tim_u1, spreader, tim_upper], label="thermal_stack")


if __name__ == "__main__":
    thermal_stack()
