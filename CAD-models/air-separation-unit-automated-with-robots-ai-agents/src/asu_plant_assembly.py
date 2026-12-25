"""ROOT ASSEMBLY: StarASU-1200 Autonomous Starship Air Separation Unit (All 7 Zones + 8 Active Humanoids).

Run `cad run src/asu_plant_assembly.py` to build and live-view the complete 96 m x 64 m x 41 m facility.
"""

import build123d as bd
from cad import model

from air_compression_skid import air_compression_skid
from cryo_cold_box import cryo_cold_box
from cryo_humanoid import (
    cryo_humanoid_charging,
    cryo_humanoid_filter_swap,
    cryo_humanoid_patrol,
    cryo_humanoid_thermal_scan,
    cryo_humanoid_valve_turn,
)
from lib.constants import (
    Z1_FILTER_DECK_Z,
    Z1_FILTER_X,
    Z1_FILTER_Y,
    Z2_MANIFOLD_Y,
    Z3_PUMP_SKID_X,
    Z3_PUMP_SKID_Y,
    Z4_SUBCOOLER_X,
    Z4_SUBCOOLER_Y,
    Z5_BESS_X,
    Z5_BESS_Y,
    Z6_BOTBAY_X,
    Z6_BOTBAY_Y,
)
from ppu_adsorbers import ppu_adsorbers
from robotics_and_ai_hub import robotics_and_ai_hub
from site_foundation import site_foundation
from storage_and_subcooling import storage_and_subcooling
from utilities_and_power import utilities_and_power


@model
def starship_autonomous_asu():
    """Complete 7-Zone Automated Starship Air Separation Unit with 8 Deployed Humanoids."""
    z0 = site_foundation().shape
    z1 = air_compression_skid().shape
    z2 = ppu_adsorbers().shape
    z3 = cryo_cold_box().shape
    z4 = storage_and_subcooling().shape
    z5 = utilities_and_power().shape
    z67 = robotics_and_ai_hub().shape

    # Reusable Cryo-Hardened Humanoid Robot prototypes (each built once, shared by placement!)
    bot_patrol = cryo_humanoid_patrol().shape
    bot_filter = cryo_humanoid_filter_swap().shape
    bot_valve = cryo_humanoid_valve_turn().shape
    bot_scan = cryo_humanoid_thermal_scan().shape
    bot_charge = cryo_humanoid_charging().shape

    # Deploy 8 Active Humanoid Robots across live ASU operations (2 reserve units inside VLM/maintenance)
    # 1. OPT-01: Swapping pulled salt-air filter cassette #3 on Zone 1 raised deck (Z = 900 mm)
    opt_01 = bd.Pos(Z1_FILTER_X - 540.0, Z1_FILTER_Y - 3110.0, Z1_FILTER_DECK_Z) * bot_filter
    opt_01.label = "humanoid_opt01_filter_swap"

    # 2. OPT-02: Turning/verifying PPU switching valve XV-203 in Zone 2
    opt_02 = bd.Pos(-14400.0, Z2_MANIFOLD_Y - 1070.0, 0.0) * bot_valve
    opt_02.label = "humanoid_opt02_ppu_valve"

    # 3. OPT-03: Thermal-scanning Zone 3 Sealless LOX Pump Skid & Trace Acetylene GC Panel
    opt_03 = bd.Pos(Z3_PUMP_SKID_X - 950.0, Z3_PUMP_SKID_Y - 2300.0, 0.0) * bot_scan
    opt_03.label = "humanoid_opt03_coldbox_gc_scan"

    # 4. OPT-04: Actuating Zone 4 Starship Subcooler extended-stem LOX valve HV-412
    opt_04 = bd.Pos(Z4_SUBCOOLER_X - 1000.0, Z4_SUBCOOLER_Y - 2820.0, 0.0) * bot_valve
    opt_04.label = "humanoid_opt04_subcooler_valve"

    # 5. OPT-05: Autonomous ultrasonic leak patrol Eastbound along Central Robot Highway between LOX spheres
    opt_05 = bd.Pos(19000.0, 0.0, 0.0) * bot_patrol.rotate(bd.Axis.Z, -90.0)
    opt_05.label = "humanoid_opt05_lox_sphere_patrol"

    # 6. OPT-06: Thermal inspection of Zone 5 Grid-Forming BESS Megapack array (facing South -Y)
    opt_06 = bd.Pos(Z5_BESS_X - 2300.0, Z5_BESS_Y + 4900.0, 0.0) * bot_scan.rotate(bd.Axis.Z, 180.0)
    opt_06.label = "humanoid_opt06_bess_inspect"

    # 7 & 8. OPT-07 & OPT-08: Docked inside Zone 6 Bot-Bay Inductive Charging Stalls (floor Z = 220 mm, facing +X)
    bx, by = Z6_BOTBAY_X - 1000.0, Z6_BOTBAY_Y
    opt_07 = bd.Pos(bx - 5600.0, by + 4000.0, 220.0) * bot_charge.rotate(bd.Axis.Z, -90.0)
    opt_07.label = "humanoid_opt07_botbay_dock1"
    opt_08 = bd.Pos(bx - 5600.0, by + 1000.0, 220.0) * bot_charge.rotate(bd.Axis.Z, -90.0)
    opt_08.label = "humanoid_opt08_botbay_dock2"

    fleet = bd.Compound(
        children=[opt_01, opt_02, opt_03, opt_04, opt_05, opt_06, opt_07, opt_08],
        label="humanoid_robotics_fleet",
    )

    return bd.Compound(
        children=[z0, z1, z2, z3, z4, z5, z67, fleet],
        label="starship_autonomous_asu",
    )


if __name__ == "__main__":
    starship_autonomous_asu()
