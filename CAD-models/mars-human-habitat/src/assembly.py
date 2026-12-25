"""ARES-IV Martian Surface Habitat — Master Assemblies (Full Articulated & Architectural Cutaway).

Models:
  - `mars_habitat`: Complete sealed, radiation-shielded 4-crew Mars surface habitat with
    7 articulated joints (EVA hatch, boarding ramp, rover docking shutter, twin sun-tracking
    solar wing gimbals, and 2-axis high-gain Earth comms dish), 4 mission poses, and
    3 playable configuration sequences.
  - `mars_habitat_cutaway`: Architectural 94-degree front cutaway exposing the layered
    sintered-regolith carapace, thermal standoff airgap, Al-Li pressure hull, translucent
    water-wall storm shelter, helical staircase, Level 1 hydroponics & science lab, and
    Level 2 command bridge, wardroom, gym, and 4 private crew sleep cabins.
"""

from __future__ import annotations

import build123d as bd
from cad import model
from cad.build123d import configuration_sequence, mechanism_state

import spec
from airlock_module import airlock_module
from comms_mast import comms_mast
from foundation import foundation
from interior_decks import interior_decks
from power_thermal_eclss import power_thermal_eclss
from pressure_hull import pressure_hull, pressure_hull_cutaway
from regolith_shield import regolith_shield, regolith_shield_cutaway


def _attach_mission_kinematics(asm):
    """Attach habitat-wide operational poses and playable mission sequences."""
    mechanism_state(
        asm,
        "operational",
        eva_hatch=0.0,
        eva_ramp=0.0,
        rover_shutter=0.0,
        solar_port=22.0,
        solar_starboard=22.0,
        comms_azimuth=18.0,
        comms_elevation=42.0,
    )
    mechanism_state(
        asm,
        "eva_egress",
        eva_hatch=90.0,
        eva_ramp=0.0,
        rover_shutter=0.0,
        solar_port=22.0,
        solar_starboard=22.0,
        comms_azimuth=18.0,
        comms_elevation=42.0,
    )
    mechanism_state(
        asm,
        "rover_docking",
        eva_hatch=0.0,
        eva_ramp=0.0,
        rover_shutter=92.0,
        solar_port=22.0,
        solar_starboard=22.0,
        comms_azimuth=18.0,
        comms_elevation=42.0,
    )
    mechanism_state(
        asm,
        "dust_storm_safe",
        eva_hatch=0.0,
        eva_ramp=112.0,
        rover_shutter=0.0,
        solar_port=82.0,
        solar_starboard=82.0,
        comms_azimuth=0.0,
        comms_elevation=80.0,
    )

    configuration_sequence(
        asm,
        "eva_sortie",
        [(0.0, "operational"), (2.0, "eva_egress"), (4.0, "eva_egress"), (6.0, "operational")],
    )
    configuration_sequence(
        asm,
        "dust_storm_safing",
        [(0.0, "operational"), (3.5, "dust_storm_safe"), (5.0, "dust_storm_safe"), (8.5, "operational")],
    )
    configuration_sequence(
        asm,
        "full_mission_cycle",
        [
            (0.0, "operational"),
            (2.0, "eva_egress"),
            (4.0, "operational"),
            (6.0, "rover_docking"),
            (8.5, "dust_storm_safe"),
            (11.0, "operational"),
        ],
    )
    return asm


@model
def mars_habitat():
    """Complete articulated ARES-IV 4-crew Martian Surface Habitat."""
    children = [
        foundation().shape,
        pressure_hull().shape,
        regolith_shield().shape,
        airlock_module().shape,
        interior_decks().shape,
        power_thermal_eclss().shape,
        comms_mast().shape,
    ]
    asm = bd.Compound(children=children, label="mars_habitat")
    _attach_mission_kinematics(asm)
    bb = asm.bounding_box()
    assert abs(bb.min.Z - spec.Z_GROUND) < 2.0, f"Habitat must rest on Martian ground Z=0, got {bb.min.Z}"
    return asm


@model
def mars_habitat_cutaway():
    """Architectural cutaway ARES-IV Martian Surface Habitat exposing both interior decks."""
    children = [
        foundation().shape,
        pressure_hull_cutaway().shape,
        regolith_shield_cutaway().shape,
        airlock_module().shape,
        interior_decks().shape,
        power_thermal_eclss().shape,
        comms_mast().shape,
    ]
    asm = bd.Compound(children=children, label="mars_habitat_cutaway")
    _attach_mission_kinematics(asm)
    return asm


if __name__ == "__main__":
    mars_habitat()
    mars_habitat_cutaway()
