"""Automated Bulkhead Dome Forming, TPS Heatshield Tile Gantry & Raptor 3 Humanoid Cell.

Models the downstream high-precision autonomous cells inside Starfactory:
  1. 9.0 m Cryogenic Bulkhead Dome Gore Welding Fixture + 3 radial welding robots
  2. Automated TPS Hexagonal Ceramic Heatshield Tile Gantry over a 4-ring Ship barrel
  3. Raptor 3 Automated Dress-Out Station with 3 engine stands & 5 humanoid technicians
"""

import math
import build123d as bd
from cad import model
from cad.build123d import memo

from lib.dims import M, STARSHIP_OD
from lib.materials import apply_material
from robots import build_humanoid, build_welding_robot_6axis
from starship_vehicles import build_barrel_stack, build_dome_bulkhead, build_raptor3_engine


def _box_at(dx, dy, dz, x=0.0, y=0.0, z=0.0, mat="structural_steel", label="part"):
    s = bd.Pos(x, y, z + dz / 2.0) * bd.Box(dx, dy, dz)
    apply_material(s, mat)
    s.label = label
    return s


def _cyl_at(r, h, x=0.0, y=0.0, z=0.0, mat="structural_steel", label="part"):
    s = bd.Pos(x, y, z + h / 2.0) * bd.Cylinder(r, h)
    apply_material(s, mat)
    s.label = label
    return s


@memo
def build_dome_welding_cell():
    """9.0 m cryogenic LOX/CH4 bulkhead dome gore-welding fixture with 3 radial robots."""
    parts = []
    jig_base = _cyl_at(5.2 * M, 0.45 * M, 0.0, 0.0, 0.0, "structural_steel", "dome_jig_base")
    jig_ring = bd.Pos(0, 0, 0.85 * M) * (bd.Cylinder(4.65 * M, 0.8 * M) - bd.Cylinder(4.25 * M, 0.8 * M))
    apply_material(jig_ring, "robot_blue")
    jig_ring.label = "dome_clamp_ring"

    dome = bd.Pos(0, 0, 1.15 * M) * build_dome_bulkhead(inverted=False)
    dome.label = "cryo_bulkhead_dome"
    parts.extend([jig_base, jig_ring, dome])

    w_proto = build_welding_robot_6axis(pedestal_h=1100.0, reach_angle_deg=26.0, forearm_deg=-22.0)
    r_bot = 6.9 * M
    for i, deg in enumerate((30.0, 150.0, 270.0)):
        rad = math.radians(deg)
        bot = bd.Pos(r_bot * math.cos(rad), r_bot * math.sin(rad), 0.0) * bd.Rot(0, 0, deg + 180.0) * w_proto
        bot.label = f"dome_weld_robot_{i + 1}"
        parts.append(bot)

    return bd.Compound(children=parts, label="dome_welding_cell")


@memo
def build_tps_tiling_station():
    """Automated Thermal Protection System (TPS) ceramic hex-tile bonding gantry cell."""
    parts = []
    # Precision rotary indexing table holding a 4-ring Ship barrel
    base = _cyl_at(5.1 * M, 0.45 * M, 0.0, 0.0, 0.0, "structural_steel", "tps_rotary_base")
    barrel = bd.Pos(0, 0, 0.45 * M) * build_barrel_stack(num_rings=4, with_stringers=False)
    barrel.label = "tps_target_barrel"
    parts.extend([base, barrel])

    # Partially applied black ceramic TPS tile bands along the windward (-Y) side
    r_out = STARSHIP_OD / 2.0
    tile_r = r_out + 75.0
    # 5 horizontal rows of visibly discrete ceramic tile blocks wrapping -150 deg to -30 deg
    tile_proto = bd.Box(75.0, 520.0, 540.0)
    apply_material(tile_proto, "tps_ceramic")
    for row in range(8):
        z_row = 0.85 * M + row * 0.60 * M
        # Progressive tiling wave: higher rows are still being applied by the gantry robot
        max_cols = 14 if row < 5 else (10 if row == 5 else (6 if row == 6 else 3))
        for col in range(max_cols):
            ang = -155.0 + col * 9.5 + (4.75 if row % 2 else 0.0)
            rad = math.radians(ang)
            t = bd.Pos(tile_r * math.cos(rad), tile_r * math.sin(rad), z_row) * bd.Rot(0, 0, ang) * tile_proto
            t.label = f"tps_tile_r{row + 1}_c{col + 1}"
            parts.append(t)

    # Automated vertical linear-rail TPS pick-and-place robot towers on -Y flank
    for idx, tx in enumerate((-2.8 * M, 2.8 * M)):
        tower = _box_at(0.75 * M, 0.75 * M, 9.2 * M, tx, -6.9 * M, 0.0, "robot_blue", f"tps_tower_{idx + 1}")
        carriage_z = 4.6 * M + idx * 0.8 * M
        carriage = _box_at(1.1 * M, 1.1 * M, 0.9 * M, tx, -6.5 * M, carriage_z, "robot_yellow", f"tps_lift_carriage_{idx + 1}")
        arm = _box_at(0.32 * M, 2.0 * M, 0.32 * M, tx, -5.5 * M, carriage_z + 0.30 * M, "robot_orange", f"tps_applicator_arm_{idx + 1}")
        suction_head = _box_at(0.45 * M, 0.25 * M, 0.45 * M, tx, -4.45 * M, carriage_z + 0.25 * M, "robot_dark", f"tps_vacuum_gripper_{idx + 1}")
        tile_held = _box_at(0.48 * M, 0.08 * M, 0.48 * M, tx, -4.28 * M, carriage_z + 0.25 * M, "tps_ceramic", f"tps_tile_in_gripper_{idx + 1}")
        parts.extend([tower, carriage, arm, suction_head, tile_held])

    # Overhead crossbeam tying the two TPS towers
    top_beam = _box_at(6.8 * M, 0.8 * M, 0.65 * M, 0.0, -6.9 * M, 9.0 * M, "robot_blue", "tps_gantry_header")
    # Automated ceramic tile kitting magazine rack behind the towers
    kit_rack = _box_at(4.6 * M, 1.2 * M, 2.6 * M, 0.0, -8.8 * M, 0.0, "megapack_trim", "tps_tile_magazine")
    parts.extend([top_beam, kit_rack])

    return bd.Compound(children=parts, label="tps_tiling_station")


@memo
def build_raptor_humanoid_cell():
    """Automated Raptor 3 engine dress-out & inspection bay tended by humanoid robots."""
    parts = []
    raptor_proto = build_raptor3_engine(is_vacuum=False)
    h_work = build_humanoid("working")
    h_stand = build_humanoid("standing")

    # 3 Autonomous Mobile Raptor 3 Assembly Stands in a clean row
    for i, ry in enumerate((-4.2 * M, 0.0, 4.2 * M)):
        stand_base = _box_at(2.1 * M, 2.1 * M, 0.35 * M, 0.0, ry, 0.0, "robot_yellow", f"raptor_stand_base_{i + 1}")
        stand_ring = bd.Pos(0.0, ry, 0.55 * M) * (bd.Cylinder(0.85 * M, 0.40 * M) - bd.Cylinder(0.68 * M, 0.40 * M))
        apply_material(stand_ring, "structural_steel")
        stand_ring.label = f"raptor_cradle_{i + 1}"
        eng = bd.Pos(0.0, ry, 0.35 * M) * raptor_proto
        eng.label = f"raptor3_unit_{i + 1}"
        parts.extend([stand_base, stand_ring, eng])

        # Humanoid robot technician working on each Raptor engine
        h1 = bd.Pos(-1.65 * M, ry, 0.0) * bd.Rot(0, 0, -90.0) * h_work
        h1.label = f"humanoid_raptor_tech_{i + 1}"
        parts.append(h1)

    # Extra humanoid technicians on opposite flank + automated avionics kitting cabinet
    h4 = bd.Pos(1.75 * M, -1.8 * M, 0.0) * bd.Rot(0, 0, 90.0) * h_work
    h4.label = "humanoid_harness_router"
    h5 = bd.Pos(1.75 * M, 2.6 * M, 0.0) * bd.Rot(0, 0, 110.0) * h_stand
    h5.label = "humanoid_qa_inspector"

    tool_rack = _box_at(1.2 * M, 7.6 * M, 2.4 * M, 3.8 * M, 0.0, 0.0, "robot_white", "avionics_tooling_cabinet")
    rack_led = _box_at(0.08 * M, 7.0 * M, 0.14 * M, 3.18 * M, 0.0, 2.15 * M, "status_cyan", "rack_status_strip")
    parts.extend([h4, h5, tool_rack, rack_led])

    return bd.Compound(children=parts, label="raptor_humanoid_cell")


@model
def tps_and_raptor_cell():
    """High-detail standalone model of Dome Welding, TPS Hex-Tiling & Raptor 3 Humanoid Cell."""
    parts = []
    floor = _box_at(44.0 * M, 24.0 * M, 0.35 * M, 0.0, 0.0, -0.35 * M, "factory_floor", "finishing_floor")
    parts.append(floor)

    dome_cell = bd.Pos(-14.0 * M, 1.0 * M, 0.0) * build_dome_welding_cell()
    dome_cell.label = "dome_welding_cell"

    tps_cell = bd.Pos(1.5 * M, 2.0 * M, 0.0) * build_tps_tiling_station()
    tps_cell.label = "tps_tiling_station"

    raptor_cell = bd.Pos(15.5 * M, 0.0, 0.0) * build_raptor_humanoid_cell()
    raptor_cell.label = "raptor_humanoid_cell"

    parts.extend([dome_cell, tps_cell, raptor_cell])
    return bd.Compound(children=parts, label="tps_and_raptor_cell")


if __name__ == "__main__":
    tps_and_raptor_cell()
