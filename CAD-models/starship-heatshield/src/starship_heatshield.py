"""SpaceX Starship Windward Heatshield (TPS) — Full-Scale Curved Barrel Section Assembly.

Flagship engineering CAD assembly of a representative 1.42 m x 1.30 m curved section of
Starship's 9-meter-diameter windward thermal protection system (TPS), featuring:
- Curved 4 mm 304L cryogenic stainless steel barrel hull (R = 4500 mm) with internal
  circumferential ring frames (with lightening holes & stringer mouseholes), 6 longitudinal
  T-section stringers, and a beveled windward-to-leeward edge transition fairing.
- Flight 5+ 2 mm silicon-based secondary ablative protective under-layer.
- 5 mm alumina-silica ceramic fiber thermal insulation blanket.
- 27 welded pin-mounting clusters (76 capacitor-discharge welded Inconel/316L locking studs
  with sintered alumina thermal isolation collars).
- 23 full-scale hexagonal & leeward-boundary half-hex silica-ceramic TPS tiles ("Bestagons",
  240 mm flat-to-flat x 33 mm thick) coated in black RCG glaze with waffle-pocketed white
  silica undersides, 3 Inconel 4-finger spring-clip retainer sockets + RTV collars, and
  folded ceramic-felt "crunchwrap" perimeter gap seals.
- Progressive lower-right architectural cutaway revealing every TPS layer cleanly by station.
- Live articulated hero inspection tile ("hero_tile_pull" LinearJoint) with named poses
  ("flight_ready", "tile_inspection") and a "service_check" motion sequence.
"""

import math

import build123d as bd
from cad import model
from cad.build123d import animation, configuration_sequence, mechanism_state

import hull_panel
import spec
from fastener import half_stud_cluster, mounting_stud, stud_cluster
from tile import half_tile_assembly, tile_assembly


def _make_bare_stud_cluster():
    """3-pin stud cluster without ceramic collars for the bare-steel cutaway inspection station."""
    stud_proto = mounting_stud().shape
    children = []
    for idx, (px, py) in enumerate(spec.FULL_TILE_PINS, start=1):
        dz = spec.stud_seat_z_offset(px)
        s = bd.Pos(px, py, dz) * stud_proto
        s.label = f"bare_stud_{idx}"
        children.append(s)
    return bd.Compound(children=children, label="bare_stud_cluster")


@model
def starship_heatshield():
    """Full-scale curved 9 m SpaceX Starship windward heatshield section assembly."""
    # 1. Curved structural hull + internal stiffening frames + leeward edge fairing
    hull = hull_panel.steel_hull_section().shape
    hull_skin = hull.children[0]  # hull_skin_304l (identity Location for clean LinearJoint)

    # 2. Stepped Flight 5+ secondary ablative layer & ceramic fiber thermal blanket
    ablative = hull_panel.ablative_layer().shape
    blanket = hull_panel.thermal_blanket().shape

    # 3. Shared component prototypes (instanced across the barrel via Location * proto)
    full_tile_proto = tile_assembly().shape
    half_tile_proto = half_tile_assembly().shape
    full_pins_proto = stud_cluster().shape
    half_pins_proto = half_stud_cluster().shape
    bare_pins_proto = _make_bare_stud_cluster()

    stud_groups = []
    fixed_tiles = []
    hero_tile = None
    hero_theta = 0.0
    hero_z = 0.0

    for col, row, theta, z, is_half in hull_panel.tile_stations():
        tag = f"c{col}_r{row:+d}".replace("+", "p").replace("-", "m")

        # Place welded pin cluster seated on HULL_OUTER_R (R = 4500 mm)
        hull_loc = spec.tile_frame_location(bd, spec.HULL_OUTER_R, theta, z)
        if (col, row) == (5, -2):
            # Bare 304L steel cutaway corner: show bare welded studs without blanket collars
            pins = hull_loc * bare_pins_proto
        elif is_half:
            pins = hull_loc * half_pins_proto
        else:
            pins = hull_loc * full_pins_proto
        pins.label = f"pins_{tag}"
        stud_groups.append(pins)

        # Skip tiles in the lower-right progressive cutaway stations
        if (col, row) in hull_panel.CUTAWAY_OPEN_STATIONS:
            continue

        # Place hexagonal (or leeward half-hex) TPS tile assembly on TILE_BACK_R (R = 4509 mm)
        tile_loc = spec.tile_frame_location(bd, spec.TILE_BACK_R, theta, z)
        tile_inst = tile_loc * (half_tile_proto if is_half else full_tile_proto)

        if (col, row) == hull_panel.HERO_TILE_STATION:
            tile_inst.label = "hero_inspection_tile"
            hero_tile = tile_inst
            hero_theta = theta
            hero_z = z
        else:
            tile_inst.label = f"tile_{tag}"
            fixed_tiles.append(tile_inst)

    assert hero_tile is not None, "Hero inspection tile station was not found in tile_stations()"

    # 4. Articulate the hero inspection tile along its exact radial normal on the 9 m barrel
    hero_origin = spec.cyl_point(spec.TILE_BACK_R, hero_theta, hero_z)
    hero_normal = (math.cos(hero_theta), math.sin(hero_theta), 0.0)
    hero_axis = bd.Axis(hero_origin, hero_normal)

    pull_joint = bd.LinearJoint(
        "hero_tile_pull", hull_skin, axis=hero_axis, linear_range=(0.0, 150.0)
    )
    bd.RigidJoint("hero_tile_pull", hero_tile, bd.Location(hero_origin))
    pull_joint.connect_to(hero_tile.joints["hero_tile_pull"], position=0.0)

    studs_group = bd.Compound(children=stud_groups, label="stud_array")
    tiles_group = bd.Compound(children=fixed_tiles, label="heatshield_tiles")

    assembly = bd.Compound(
        children=[hull, ablative, blanket, studs_group, tiles_group, hero_tile],
        label="starship_heatshield",
    )

    # Named mechanism states & inspection cycle
    mechanism_state(assembly, "flight_ready", hero_tile_pull=0.0)
    mechanism_state(assembly, "tile_inspection", hero_tile_pull=125.0)
    configuration_sequence(
        assembly,
        "service_check",
        [(0.0, "flight_ready"), (2.0, "tile_inspection"), (3.5, "tile_inspection"), (5.5, "flight_ready")],
    )

    # Optional GLB layer-stackup reveal animation (exported when a GLB is requested)
    reveal = animation(assembly, "tps_layer_reveal", duration=7.0)
    reveal.translation("heatshield_tiles", by=(160.0, 0.0, 0.0), start=0.5, end=2.5)
    reveal.translation("hero_inspection_tile", by=(230.0, 0.0, 0.0), start=0.5, end=2.5)
    reveal.translation("thermal_blanket", by=(85.0, 0.0, 0.0), start=1.0, end=2.8)
    reveal.translation("ablative_layer", by=(40.0, 0.0, 0.0), start=1.3, end=3.0)
    reveal.translation("ablative_layer", by=(-40.0, 0.0, 0.0), start=4.2, end=6.0)
    reveal.translation("thermal_blanket", by=(-85.0, 0.0, 0.0), start=4.4, end=6.2)
    reveal.translation("heatshield_tiles", by=(-160.0, 0.0, 0.0), start=4.6, end=6.5)
    reveal.translation("hero_inspection_tile", by=(-230.0, 0.0, 0.0), start=4.6, end=6.5)

    return assembly


if __name__ == "__main__":
    starship_heatshield()
