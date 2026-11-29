"""Root Assembly: VOLTA FEEDER 700 — Zero-Emission All-Electric Intermodal Container Ship.

Model Scale: 1:100 naval architectural model scale (10.0 mm CAD = 1.0 m full-scale prototype).
Full-scale prototype: 122.6 m LOA x 21.6 m Beam x 10.0 m Depth (~650 TEU cargo + 44 MWh LFP).
CAD model envelope: 1,226.0 mm LOA x 216.0 mm Beam x ~349 mm Mast Height.

Composes 5 independent child models (each with its own document & viewer page):
  1. hull           : Faired hydrodynamic hull, bulbous bow, raked stem, bilge keels, coamings
  2. ev_powertrain  : Twin articulated electric azipods (5-blade bronze props), bow tunnel
                      thrusters, 22 swappable 20-ft LFP battery containers (~44 MWh), below-deck
                      SiC inverter machinery room, and articulated MCS shore-charging boom
  3. cargo_system   : 3-panel pontoon hatch covers, outboard container stools, 4 multi-level
                      lashing bridges, and corrugated 40-ft FEU / 20-ft TEU / Reefer containers
  4. superstructure : 5-tier aerodynamic aft deckhouse, SOLAS orange enclosed lifeboats,
                      full-beam cantilevered navigation bridge, zero-exhaust EV thermal cooling
                      fin, PV solar arrays, and swept radar mast with rotating S-band scanner
  5. deck_fittings  : Aerodynamic bow windbreak with solar array, housed Hall anchors, twin
                      anchor windlasses, mooring winches, safety-yellow bollards, and bow mast
"""

import build123d as bd
from cad import model
from cad.build123d import animation, configuration_sequence, mechanism_state

from cargo_system import cargo_system
from deck_fittings import deck_fittings
from ev_powertrain import ev_powertrain
from hull import hull
from ship_spec import BEAM, LOA
from superstructure import superstructure


@model
def ev_container_ship():
    """Complete VOLTA FEEDER 700 Zero-Emission All-Electric Intermodal Container Ship."""
    ship_hull = hull().shape
    ship_powertrain = ev_powertrain().shape
    ship_cargo = cargo_system().shape
    ship_super = superstructure().shape
    ship_fittings = deck_fittings().shape

    ship = bd.Compound(
        children=[
            ship_hull,
            ship_powertrain,
            ship_cargo,
            ship_super,
            ship_fittings,
        ],
        label="ev_container_ship",
    )

    bb = ship.bounding_box()
    assert abs(bb.size.X - LOA) < 5.0, f"Unexpected ship LOA: {bb.size.X} (expected {LOA})"
    assert abs(bb.size.Y - BEAM) < 3.0, f"Unexpected ship Beam: {bb.size.Y} (expected {BEAM})"

    # Mechanism states combining joints across ev_powertrain and superstructure children
    mechanism_state(
        ship,
        "underway",
        azipod_steer_port=0.0,
        azipod_steer_stbd=0.0,
        shore_charge_slew=0.0,
        radar_spin=0.0,
    )
    mechanism_state(
        ship,
        "harbor_maneuver",
        azipod_steer_port=35.0,
        azipod_steer_stbd=35.0,
        shore_charge_slew=0.0,
        radar_spin=90.0,
    )
    mechanism_state(
        ship,
        "dock_charging",
        azipod_steer_port=0.0,
        azipod_steer_stbd=0.0,
        shore_charge_slew=165.0,
        radar_spin=0.0,
    )

    # Configuration sequence (playable in the CAD Viewer's Motions panel!)
    configuration_sequence(
        ship,
        "port_arrival_and_charge",
        [
            (0.0, "underway"),
            (2.5, "harbor_maneuver"),
            (5.0, "dock_charging"),
            (7.5, "underway"),
        ],
    )

    # GLB showcase animation driving the kinematic port arrival & megawatt charging cycle
    show = animation(ship, "ev_operations_showcase", duration=7.5)
    show.pose(at={0.0: "underway", 2.5: "harbor_maneuver", 5.0: "dock_charging", 7.5: "underway"})

    return ship


if __name__ == "__main__":
    ev_container_ship()
