"""Master 1:1 3D CAD Assembly of the Autonomous SpaceX Starship Production Site.

Two top-level campus configurations:
  - starship_production_site: Complete enclosed architectural campus (380 m x 260 m)
    with full rooftop solar canopies, 18 Tesla Megablocks (360 MWh), utility solar farm,
    twin Mega Bays (82 m Ship & 98 m Booster), Starfactory, Cryo Proof Pad, AI Cortex,
    and active autonomous SPMT vehicle rollouts.
  - starship_production_site_cutaway: Architectural cutaway with Starfactory roof/south wall
    and Mega Bay south-flank cladding peeled open to showcase the entire lights-out robotic
    production line inside (coil uncoilers, ring rollers, 6-axis welding robots, internal
    orbital welders, dome cells, TPS tiling gantry, Raptor 3 humanoids, and vertical stacks).
"""

import build123d as bd
from cad import model
from cad.build123d import memo

from buildings import (
    build_cortex_and_humanoid_hub,
    build_mega_bay_booster,
    build_mega_bay_ship,
    build_starfactory,
)
from energy_systems import build_energy_yard_zone
from lib.dims import M, SITE_LENGTH_X, SITE_SLAB_THICKNESS, SITE_WIDTH_Y
from lib.materials import apply_material
from spmt_logistics import (
    build_autonomous_spmt,
    build_coil_receiving_yard,
    build_cryo_proof_pad,
)


def _box_at(dx, dy, dz, x=0.0, y=0.0, z=0.0, mat="concrete_light", label="part"):
    s = bd.Pos(x, y, z + dz / 2.0) * bd.Box(dx, dy, dz)
    apply_material(s, mat)
    s.label = label
    return s


@memo
def build_site_ground_and_spine():
    """Site-wide reinforced concrete apron (380 m x 260 m), heavy SPMT Spine & live transporters."""
    parts = []

    # Master site concrete foundation pad (Z: -0.60 m -> 0.0 m)
    ground = _box_at(SITE_LENGTH_X, SITE_WIDTH_Y, SITE_SLAB_THICKNESS, 0.0, 0.0, -SITE_SLAB_THICKNESS, "concrete_light", "site_master_pad")
    parts.append(ground)

    # Central East-West Autonomous SPMT Heavy-Haul Spine (370 m x 24 m)
    spine = _box_at(370.0 * M, 24.0 * M, 0.05 * M, 0.0, 0.0, 0.0, "concrete_dark", "spmt_heavy_haul_spine")
    # Autonomous lane safety markings along Spine edges
    stripe_n = _box_at(368.0 * M, 0.55 * M, 0.07 * M, 0.0, 11.4 * M, 0.0, "robot_yellow", "spine_lane_north")
    stripe_s = _box_at(368.0 * M, 0.55 * M, 0.07 * M, 0.0, -11.4 * M, 0.0, "robot_yellow", "spine_lane_south")
    # Green autonomous humanoid & AGV pedestrian/robot corridor along South edge of Spine
    robo_path = _box_at(290.0 * M, 2.2 * M, 0.07 * M, -15.0 * M, -13.0 * M, 0.0, "safety_green", "campus_humanoid_corridor")
    parts.extend([spine, stripe_n, stripe_s, robo_path])

    # Cross-aprons feeding Mega Bay 1, Mega Bay 2, and Cryo Proof Pad (flush edge-to-edge with Spine)
    apron_mb1 = _box_at(36.0 * M, 4.0 * M, 0.05 * M, 67.0 * M, 14.0 * M, 0.0, "concrete_dark", "mb1_rollout_apron")
    apron_mb2 = _box_at(36.0 * M, 4.0 * M, 0.05 * M, 137.0 * M, 14.0 * M, 0.0, "concrete_dark", "mb2_rollout_apron")
    apron_cryo = _box_at(22.0 * M, 20.0 * M, 0.05 * M, -152.0 * M, -24.1 * M, 0.0, "concrete_dark", "cryo_access_road")
    parts.extend([apron_mb1, apron_mb2, apron_cryo])

    # --- Active Autonomous SPMT Fleet Operating on the Spine ---
    # 1. SPMT rolling a fresh 4-ring barrel section from Starfactory East door toward Mega Bay 1
    spmt_barrel = bd.Pos(27.0 * M, 4.0 * M, 0.05 * M) * build_autonomous_spmt(payload="barrel")
    spmt_barrel.label = "spmt_barrel_to_megabay"

    # 2. SPMT rolling out a finished 52 m Starship Upper Stage from Mega Bay 1 onto the central Spine!
    spmt_ship = bd.Pos(67.0 * M, -1.5 * M, 0.05 * M) * bd.Rot(0, 0, -90.0) * build_autonomous_spmt(payload="ship")
    spmt_ship.label = "spmt_starship_rollout"

    # 3. SPMT transferring a 4-ring cryo proof barrel West toward the Cryo Proof Pad
    spmt_cryo = bd.Pos(-102.0 * M, -2.0 * M, 0.05 * M) * bd.Rot(0, 0, 180.0) * build_autonomous_spmt(payload="barrel")
    spmt_cryo.label = "spmt_barrel_to_cryo"

    parts.extend([spmt_barrel, spmt_ship, spmt_cryo])
    return bd.Compound(children=parts, label="site_ground_and_spine")


def _assemble_site(cutaway: bool):
    ground = build_site_ground_and_spine()
    coil_yard = build_coil_receiving_yard()
    starfactory = build_starfactory(cutaway=cutaway)
    mb_ship = build_mega_bay_ship(cutaway=cutaway)
    mb_booster = build_mega_bay_booster(cutaway=cutaway)
    cryo_pad = build_cryo_proof_pad()
    cortex_hub = build_cortex_and_humanoid_hub()
    energy_yard = build_energy_yard_zone(detailed_megablocks=False, detailed_solar=False)

    tag = "starship_production_site_cutaway" if cutaway else "starship_production_site"
    return bd.Compound(
        children=[ground, coil_yard, starfactory, mb_ship, mb_booster, cryo_pad, cortex_hub, energy_yard],
        label=tag,
    )


@model
def starship_production_site():
    """Full 1:1 Autonomous SpaceX Starship Production Site (380 m x 260 m x 99 m)."""
    return _assemble_site(cutaway=False)


@model
def starship_production_site_cutaway():
    """Architectural cutaway of the Autonomous Starship Production Site showing full robotic interiors."""
    return _assemble_site(cutaway=True)


if __name__ == "__main__":
    starship_production_site()
    starship_production_site_cutaway()
