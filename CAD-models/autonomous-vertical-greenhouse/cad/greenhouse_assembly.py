"""HELIOS-V600 Autonomous Vertical Greenhouse — Master Parametric 3D CAD Assemblies.

Models provided:
  1. helios_v600_cutaway  — Museum-grade architectural cutaway showing all 4 climate zones,
                            vertical aeroponic towers, 5-tier strawberry racks, high-wire vines,
                            Zone 0 fertigation/AI core, and the deployed humanoid robot fleet.
  2. helios_v600_full     — Complete enclosed 30 m x 20 m x 8 m hybrid ETFE/glass facility.
  3. growing_bay_closeup  — High-detail single-aisle showcase: AGRO-H1 humanoid on a SkyLift-V5
                            tending Zone A aeroponic towers opposite Zone B strawberry tiers,
                            with CrateBot-C2 AMR.
"""

import build123d as bd
from cad import model

import spec
from structure import greenhouse_structure_cutaway, greenhouse_structure_full
from growing_systems import all_growing_zones, zone_a_aeroponic_row, zone_b_strawberry_row
from headhouse_mep import zone_0_headhouse
from robotics import build_humanoid_robot, build_skylift_v5, cratebot_amr, robot_fleet_deployed

# Tunable viewer parameters for the close-up showcase
CLOSEUP_LIFT_HEIGHT_MM = model.param("lift_elevation", 1950.0, min=350.0, max=3800.0, step=50.0, unit="mm")


@model
def helios_v600_cutaway():
    """Complete 600 m^2 autonomous vertical greenhouse with front/south architectural cutaway."""
    return bd.Compound(
        children=[
            greenhouse_structure_cutaway().shape,
            all_growing_zones().shape,
            zone_0_headhouse().shape,
            robot_fleet_deployed().shape,
        ],
        label="helios_v600_cutaway",
    )


@model
def helios_v600_full():
    """Complete enclosed 30 m x 20 m x 8 m HELIOS-V600 Autonomous Vertical Greenhouse."""
    return bd.Compound(
        children=[
            greenhouse_structure_full().shape,
            all_growing_zones().shape,
            zone_0_headhouse().shape,
            robot_fleet_deployed().shape,
        ],
        label="helios_v600_full",
    )


@model
def growing_bay_closeup():
    """Single-aisle robotic showcase: aeroponic tower row + strawberry rack + SkyLift-V5 + AGRO-H1 + AMR."""
    # Floor deck segment
    floor = bd.Pos(0.0, 0.0, -100.0) * bd.Box(7200.0, 6200.0, 200.0)
    spec.apply_look(floor, "aisle_floor_slab", spec.COL_EPOXY_FLOOR)

    # Floor tracks along Y=0 aisle
    track_s = bd.Pos(0.0, -spec.LIFT_TRACK_HALF_GAUGE, spec.LIFT_TRACK_HEIGHT / 2.0) * bd.Box(7000.0, 44.0, spec.LIFT_TRACK_HEIGHT)
    track_n = bd.Pos(0.0, spec.LIFT_TRACK_HALF_GAUGE, spec.LIFT_TRACK_HEIGHT / 2.0) * bd.Box(7000.0, 44.0, spec.LIFT_TRACK_HEIGHT)
    spec.apply_look(track_s, "lift_track_s", spec.COL_STAINLESS)
    spec.apply_look(track_n, "lift_track_n", spec.COL_STAINLESS)

    # Overhead stabilizer rails at Z = 5880
    oh_s = bd.Pos(0.0, -220.0, spec.OVERHEAD_RAIL_Z + 45.0) * bd.Box(7000.0, 70.0, 90.0)
    oh_n = bd.Pos(0.0, 220.0, spec.OVERHEAD_RAIL_Z + 45.0) * bd.Box(7000.0, 70.0, 90.0)
    spec.apply_look(oh_s, "overhead_rail_s", spec.COL_ALUM_LIGHT)
    spec.apply_look(oh_n, "overhead_rail_n", spec.COL_ALUM_LIGHT)

    # North side (Y = +1900): Aeroponic vertical tower row
    row_a = bd.Pos(0.0, 1900.0, 0.0) * zone_a_aeroponic_row().shape
    row_a.label = "aeroponic_row_demo"

    # South side (Y = -1900): 5-Tier Strawberry NFT rack
    row_b = bd.Pos(0.0, -1900.0, 0.0) * zone_b_strawberry_row().shape
    row_b.label = "strawberry_rack_demo"

    # SkyLift-V5 + elevated AGRO-H1 tending North aeroponic tower
    lift = bd.Pos(-700.0, 0.0, 0.0) * build_skylift_v5(deck_elevation_z=CLOSEUP_LIFT_HEIGHT_MM)
    lift.label = "skylift_v5_active"

    humanoid_elev = bd.Pos(-720.0, 180.0, CLOSEUP_LIFT_HEIGHT_MM) * build_humanoid_robot(pose="tending")
    humanoid_elev.label = "agro_h1_elevated"

    # Ground-level AGRO-H1 picking lower strawberries on South rack + waiting CrateBot AMR
    humanoid_gnd = bd.Pos(1350.0, -550.0, 0.0) * bd.Rot(0, 0, 180.0) * build_humanoid_robot(pose="tending")
    humanoid_gnd.label = "agro_h1_ground"

    amr = bd.Pos(2150.0, 320.0, 0.0) * cratebot_amr().shape
    amr.label = "cratebot_amr_active"

    return bd.Compound(
        children=[
            floor, track_s, track_n, oh_s, oh_n,
            row_a, row_b,
            lift, humanoid_elev, humanoid_gnd, amr,
        ],
        label="growing_bay_closeup",
    )


if __name__ == "__main__":
    growing_bay_closeup()
    helios_v600_cutaway()
    helios_v600_full()
