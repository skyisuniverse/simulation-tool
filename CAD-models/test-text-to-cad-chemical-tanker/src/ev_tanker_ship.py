"""Master assembly for the "e-Chem 5000" All-Electric IMO Type II Chemical Tanker (1:100 scale).

Composes all five independent naval subsystems into one watertight, interference-free,
articulated vessel document:
  1. hull           — Sculpted double-hull, bulbous bow, bow thruster tunnel, 3-tone EV livery
  2. ev_powertrain  — Internal aft LFP battery room, deck MCS shore-charging bay, twin articulated
                      360-deg electric Azipods (4 RevoluteJoints), electric bow tunnel thruster
  3. cargo_system   — 12 internal duplex stainless-steel cargo tanks, 7 external transverse deck
                      girders, 12 tank domes & electric deepwell pumps, 14-line longitudinal pipe
                      rack & crew catwalk, 8-line midships manifold, articulated hose crane (2 joints)
  4. superstructure — 4-tier aft accommodation & forward-raked panoramic EV bridge, bridge wings,
                      zero-emission thermal fin, solar roof array, radomes, rotating radar (1 joint),
                      and stern SOLAS enclosed free-fall lifeboat on launch skid
  5. deck_fittings  — Forecastle electric windlasses, stowed bow anchors, fire-fighting foam monitors,
                      SOLAS liferafts, aft electric mooring winches, bollards, contoured railings

Scale: 1:100 (1 mm = 0.1 m full-scale; LOA 960 mm = 96.0 m, Beam 160 mm = 16.0 m).
"""

import build123d as bd
from cad import model
from cad.build123d import animation, configuration_sequence, mechanism_state

from cargo_system import cargo_system
from deck_fittings import deck_fittings
from ev_powertrain import ev_powertrain
from hull import hull
from lib import spec
from superstructure import superstructure


@model
def ev_tanker_ship():
    """Complete articulated "e-Chem 5000" All-Electric Chemical Tanker assembly."""
    hull_shape = hull().shape
    power_shape = ev_powertrain().shape
    cargo_shape = cargo_system().shape
    super_shape = superstructure().shape
    fittings_shape = deck_fittings().shape

    vessel = bd.Compound(
        children=[
            hull_shape,
            power_shape,
            cargo_shape,
            super_shape,
            fittings_shape,
        ],
        label="ev_tanker_ship",
    )

    # Named operational mechanism states (7 inherited RevoluteJoints)
    mechanism_state(
        vessel,
        "underway",
        azipod_port_steer=0.0,
        azipod_stbd_steer=0.0,
        prop_port_spin=0.0,
        prop_stbd_spin=0.0,
        crane_slew=0.0,
        crane_luff=14.0,
        radar_spin=0.0,
    )
    mechanism_state(
        vessel,
        "port_maneuver",
        azipod_port_steer=45.0,
        azipod_stbd_steer=45.0,
        prop_port_spin=120.0,
        prop_stbd_spin=120.0,
        crane_slew=0.0,
        crane_luff=14.0,
        radar_spin=90.0,
    )
    mechanism_state(
        vessel,
        "cargo_transfer_port",
        azipod_port_steer=0.0,
        azipod_stbd_steer=0.0,
        prop_port_spin=0.0,
        prop_stbd_spin=0.0,
        crane_slew=90.0,
        crane_luff=36.0,
        radar_spin=180.0,
    )
    mechanism_state(
        vessel,
        "cargo_transfer_stbd",
        azipod_port_steer=0.0,
        azipod_stbd_steer=0.0,
        prop_port_spin=0.0,
        prop_stbd_spin=0.0,
        crane_slew=-90.0,
        crane_luff=36.0,
        radar_spin=270.0,
    )

    # Interactive harbor operations motion sequence (playable in the viewer)
    configuration_sequence(
        vessel,
        "harbor_ops",
        [
            (0.0, "underway"),
            (2.0, "port_maneuver"),
            (4.5, "cargo_transfer_port"),
            (6.5, "cargo_transfer_stbd"),
            (8.0, "underway"),
        ],
    )

    # GLB showcase animation: reveals the 12 internal duplex stainless cargo tanks & aft LFP battery room
    reveal = animation(vessel, "interior_reveal", duration=6.0)
    reveal.translation("hull/main_cargo_deck", by=(0, 0, 120), start=0.5, end=2.0)
    reveal.translation("cargo_system/deck_transverse_girders", by=(0, 0, 130), start=0.5, end=2.0)
    reveal.translation("cargo_system/cargo_tank_domes", by=(0, 0, 145), start=0.5, end=2.0)
    reveal.translation("cargo_system/pipe_rack_and_catwalk", by=(0, 0, 165), start=0.5, end=2.0)
    reveal.translation("cargo_system/cargo_manifold", by=(0, 0, 165), start=0.5, end=2.0)
    reveal.translation("cargo_system/hose_crane", by=(0, 0, 185), start=0.5, end=2.0)
    reveal.translation("ev_powertrain/mcs_charging_station", by=(0, 0, 135), start=0.5, end=2.0)
    reveal.translation("superstructure", by=(0, 0, 140), start=0.5, end=2.0)
    reveal.translation("deck_fittings", by=(0, 0, 140), start=0.5, end=2.0)
    # Reassemble cleanly back to cruising trim
    reveal.translation("hull/main_cargo_deck", by=(0, 0, -120), start=4.0, end=5.5)
    reveal.translation("cargo_system/deck_transverse_girders", by=(0, 0, -130), start=4.0, end=5.5)
    reveal.translation("cargo_system/cargo_tank_domes", by=(0, 0, -145), start=4.0, end=5.5)
    reveal.translation("cargo_system/pipe_rack_and_catwalk", by=(0, 0, -165), start=4.0, end=5.5)
    reveal.translation("cargo_system/cargo_manifold", by=(0, 0, -165), start=4.0, end=5.5)
    reveal.translation("cargo_system/hose_crane", by=(0, 0, -185), start=4.0, end=5.5)
    reveal.translation("ev_powertrain/mcs_charging_station", by=(0, 0, -135), start=4.0, end=5.5)
    reveal.translation("superstructure", by=(0, 0, -140), start=4.0, end=5.5)
    reveal.translation("deck_fittings", by=(0, 0, -140), start=4.0, end=5.5)

    # Top-level vessel envelope verification assertions
    bb = vessel.bounding_box()
    assert abs(bb.size.X - spec.LOA) < 2.0, f"Expected LOA ~ {spec.LOA}, got {bb.size.X}"
    assert bb.min.Z >= -0.1, f"Expected keel at Z >= 0, got {bb.min.Z}"
    assert bb.max.Z > 250.0, f"Expected radar mast height > 250 mm, got {bb.max.Z}"
    return vessel


if __name__ == "__main__":
    ev_tanker_ship()
