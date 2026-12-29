"""Full 124.3 m SpaceX Starship V3 (Block 3) Propellant Tank System Assembly (Booster + Ship).

Composes the Super Heavy Booster V3 Tank Stack (72.3 m) and Starship Upper Stage Ship V3 Tank Stack
(52.0 m) cleanly at the hot-staging interface with zero inter-stage interference.
"""

from __future__ import annotations

import build123d as bd
from cad import model

from starship_tanks.cad.booster_tanks import booster_tank_stack, booster_tank_stack_cutaway
from starship_tanks.cad.primitives import M_TO_MM
from starship_tanks.cad.ship_tanks import ship_tank_stack, ship_tank_stack_cutaway
from starship_tanks.domain.specs import STARSHIP_V3_STACK


@model
def starship_v3_propellant_system():
    """Complete 124.3 m SpaceX Starship V3 Full-Stack Propellant Tank System."""
    booster = booster_tank_stack().shape
    ship = bd.Pos(0.0, 0.0, STARSHIP_V3_STACK.booster_height_m * M_TO_MM + 5.0) * ship_tank_stack().shape
    ship.label = "ship_v3_stage"
    assy = bd.Compound(children=[booster, ship], label="starship_v3_propellant_system")
    assert abs(assy.bounding_box().size.Z - STARSHIP_V3_STACK.full_stack_height_m * M_TO_MM) < 150.0
    return assy


@model
def starship_v3_propellant_system_cutaway():
    """270-degree cutaway of complete 124.3 m Starship V3 Propellant Tank System."""
    booster = booster_tank_stack_cutaway().shape
    ship = (
        bd.Pos(0.0, 0.0, STARSHIP_V3_STACK.booster_height_m * M_TO_MM + 5.0)
        * ship_tank_stack_cutaway().shape
    )
    ship.label = "ship_v3_stage_cutaway"
    return bd.Compound(children=[booster, ship], label="starship_v3_propellant_system_cutaway")


if __name__ == "__main__":
    starship_v3_propellant_system()
    starship_v3_propellant_system_cutaway()
