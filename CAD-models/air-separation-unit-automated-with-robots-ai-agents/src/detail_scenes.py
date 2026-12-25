"""Hero Close-Up Detail Scenes highlighting Design-for-Humanoids (DfH) Service Interfaces.

1. humanoid_filter_swap_scene: Cryo-hardened humanoid standing on the 8-deg ramped Zone 1
   Air Intake Filter House deck removing a 16 kg quick-latch salt-air HEPA cassette.
2. humanoid_cryo_valve_scene: Two cryo-hardened humanoids servicing the Zone 4 Starship 67 K
   LOX Subcooler Valve Manifold (one turning an extended-stem orange D-ring handwheel at Z=1150 mm,
   the second performing FLIR thermal cold-spot imaging beside a UWB/AprilTag localization pylon).
"""

import build123d as bd
from cad import model

from air_compression_skid import air_intake_filter_house
from cryo_humanoid import (
    cryo_humanoid_filter_swap,
    cryo_humanoid_thermal_scan,
    cryo_humanoid_valve_turn,
)
from lib.constants import COL_CONCRETE, Z1_FILTER_DECK_Z
from lib.primitives import box_on_z, localization_pylon, paint_powder
from storage_and_subcooling import lox_subcooler_manifold_unit


@model
def humanoid_filter_swap_scene():
    """Close-up Hero Scene 1: Zone 1 Air Intake Filter House + 8-deg Ramp + Active Cassette Swap."""
    pad = box_on_z(11000.0, 16000.0, 400.0, 0.0, -3500.0, -400.0)
    pad.label = "zone1_local_pad"
    paint_powder(pad, COL_CONCRETE, finish="matte")

    house = air_intake_filter_house().shape
    bot = bd.Pos(-540.0, -3110.0, Z1_FILTER_DECK_Z) * cryo_humanoid_filter_swap().shape
    bot.label = "humanoid_opt01_cassette_swap"
    pylon = localization_pylon(4200.0, -4600.0, 0.0, label="zone1_uwb_pylon")

    return bd.Compound(children=[pad, house, bot, pylon], label="humanoid_filter_swap_scene")


@model
def humanoid_cryo_valve_scene():
    """Close-up Hero Scene 2: Zone 4 LOX Subcooler Manifold + Dual Humanoid Cryo Ops."""
    pad = box_on_z(13000.0, 9500.0, 400.0, 0.0, -600.0, -400.0)
    pad.label = "zone4_local_pad"
    paint_powder(pad, COL_CONCRETE, finish="matte")

    subcooler = lox_subcooler_manifold_unit().shape
    # Humanoid A: Turning extended-stem D-ring valve HV-412 at X = -1000, Y = -2820 (hands clear of rim!)
    bot_valve = bd.Pos(-1000.0, -2820.0, 0.0) * cryo_humanoid_valve_turn().shape
    bot_valve.label = "humanoid_opt04_valve_actuation"

    # Humanoid B: Performing FLIR thermal scan of cryogenic header & vacuum pumps from X = 1800, Y = -3350
    bot_scan = bd.Pos(1800.0, -3350.0, 0.0) * cryo_humanoid_thermal_scan().shape.rotate(bd.Axis.Z, 20.0)
    bot_scan.label = "humanoid_opt03_flir_thermal_scan"

    pylon = localization_pylon(-5200.0, -3600.0, 0.0, label="zone4_uwb_pylon")

    return bd.Compound(children=[pad, subcooler, bot_valve, bot_scan, pylon], label="humanoid_cryo_valve_scene")


if __name__ == "__main__":
    humanoid_filter_swap_scene()
    humanoid_cryo_valve_scene()
