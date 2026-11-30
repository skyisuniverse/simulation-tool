"""Root assembly for the E-Cryo 120 EV Liquefied Gas Carrier (EV Tanker Ship).

Composes all five verified marine subsystems into one interactive kinematic
vessel assembly (120.0 m LOA x 22.0 m beam, 12,000 m^3 Moss-type battery-electric
LNG/LPG tanker) with 8 articulated marine joints:
  - Twin 360-deg steerable electric Azipod thrusters + rotating 5-blade bronze props
  - Articulated starboard midships cryogenic hose-handling crane (slew + luff)
  - Articulated starboard aft Megawatt Charging System (MCS) shore-power boom
  - Rotating X-band navigation radar scanner on the zero-emission mast
"""

from __future__ import annotations

import build123d as bd
from cad import model
from cad.build123d import configuration_sequence, mechanism_state

from cargo_system import cargo_system
from deck_fittings import deck_fittings
from ev_powertrain import ev_powertrain
from hull import hull
from superstructure import superstructure


@model
def ev_tanker_ship():
    """Complete E-Cryo 120 Battery-Electric Liquefied Gas Carrier assembly."""
    hull_asm = hull().shape
    powertrain_asm = ev_powertrain().shape
    cargo_asm = cargo_system().shape
    super_asm = superstructure().shape
    fittings_asm = deck_fittings().shape

    ship = bd.Compound(
        children=[
            hull_asm,
            powertrain_asm,
            cargo_asm,
            super_asm,
            fittings_asm,
        ],
        label="ev_tanker_ship",
    )

    # Named operational vessel poses
    mechanism_state(
        ship,
        "underway",
        azipod_port_steer=0.0,
        azipod_stbd_steer=0.0,
        azipod_port_prop=0.0,
        azipod_stbd_prop=0.0,
        mcs_boom_slew=0.0,
        crane_slew=0.0,
        crane_luff=18.0,
        radar_main_spin=0.0,
    )
    mechanism_state(
        ship,
        "harbor_crabbing",
        azipod_port_steer=75.0,
        azipod_stbd_steer=75.0,
        azipod_port_prop=180.0,
        azipod_stbd_prop=-180.0,
        mcs_boom_slew=0.0,
        crane_slew=0.0,
        crane_luff=22.0,
        radar_main_spin=180.0,
    )
    mechanism_state(
        ship,
        "cargo_and_charging",
        azipod_port_steer=0.0,
        azipod_stbd_steer=0.0,
        azipod_port_prop=0.0,
        azipod_stbd_prop=0.0,
        mcs_boom_slew=-80.0,
        crane_slew=-82.0,
        crane_luff=36.0,
        radar_main_spin=90.0,
    )

    # Full operational sequence: underway -> harbor crabbing -> berth cargo & MCS recharge -> underway
    configuration_sequence(
        ship,
        "berth_cargo_and_charge",
        [
            (0.0, "underway"),
            (2.5, "harbor_crabbing"),
            (5.5, "cargo_and_charging"),
            (8.0, "cargo_and_charging"),
            (11.0, "underway"),
        ],
    )
    return ship


if __name__ == "__main__":
    ev_tanker_ship()
