"""Automated Starship Ring Forming & Circumferential Barrel Welding Production Cell.

Models the end-to-end lights-out stainless steel ring manufacturing pipeline:
  1. 304L steel coil uncoiler & hydraulic straightening leveler
  2. CNC fiber-laser blanking & aperture-cutting gantry
  3. 9.0 m ring roll-forming carousel + vertical butt-seam welding robots
  4. 4-ring stacking rotary turntable with 4 external 6-axis welding robots,
     1 internal orbital boom welder, overhead ring-hoist gantry, and humanoid technicians.
"""

import math
import build123d as bd
from cad import model
from cad.build123d import memo

from lib.dims import COIL_ID, COIL_OD, COIL_W, M, RING_HEIGHT, STARSHIP_OD
from lib.materials import apply_material
from robots import build_humanoid, build_orbital_boom_welder, build_welding_robot_6axis
from starship_vehicles import build_barrel_stack, build_steel_ring_9m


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
def build_steel_coil(horizontal: bool = True):
    """Build a 25-ton AISI 304L cold-rolled stainless steel coil (2.1 m OD x 1.83 m wide)."""
    coil = bd.Cylinder(COIL_OD / 2.0, COIL_W) - bd.Cylinder(COIL_ID / 2.0, COIL_W)
    if horizontal:
        # Axis along Y, resting on Z = 0
        coil = bd.Pos(0, 0, COIL_OD / 2.0) * bd.Rot(90, 0, 0) * coil
    else:
        coil = bd.Pos(0, 0, COIL_W / 2.0) * coil
    apply_material(coil, "steel_304l_coil")
    coil.label = "coil_304l"
    return coil


@memo
def build_uncoiler_and_laser_line():
    """Station 1 & 2: 304L steel coil uncoiler, straightening leveler & CNC fiber-laser cutter.

    Centered around X in [-8.0 m, +8.0 m], Y in [-3.5 m, +3.5 m], grounded at Z = 0.
    Material flows along +X.
    """
    parts = []

    # Heavy cast uncoiler A-frame stands at X = -6.2 m
    uncoil_x = -6.2 * M
    for side, sy in (("south", -1.0), ("north", 1.0)):
        pillar = _box_at(1.8 * M, 0.55 * M, 2.5 * M, uncoil_x, sy * 1.35 * M, 0.0, "robot_blue", f"uncoiler_frame_{side}")
        parts.append(pillar)
    mandrel = bd.Pos(uncoil_x, 0.0, 1.45 * M) * bd.Rot(90, 0, 0) * bd.Cylinder(0.35 * M, 2.8 * M)
    apply_material(mandrel, "structural_steel")
    mandrel.label = "uncoiler_mandrel"
    coil = bd.Pos(uncoil_x, 0.0, 1.45 * M - COIL_OD / 2.0) * build_steel_coil(horizontal=True)
    coil.label = "active_steel_coil"
    parts.extend([mandrel, coil])

    # Multi-roller tension leveler unit (X = -3.4 m)
    lev_base = _box_at(3.0 * M, 2.8 * M, 1.0 * M, -3.4 * M, 0.0, 0.0, "structural_steel", "leveler_base")
    lev_top = _box_at(2.6 * M, 2.6 * M, 0.9 * M, -3.4 * M, 0.0, 1.35 * M, "robot_blue", "leveler_housing")
    parts.extend([lev_base, lev_top])
    for i in range(4):
        rx = -4.3 * M + i * 0.6 * M
        roller = bd.Pos(rx, 0.0, 1.18 * M) * bd.Rot(90, 0, 0) * bd.Cylinder(0.14 * M, 2.2 * M)
        apply_material(roller, "steel_304l")
        roller.label = f"leveler_roller_{i + 1}"
        parts.append(roller)

    # Continuous uncoiled stainless sheet strip flowing from uncoiler through laser bed (Z = 1.15 m)
    sheet_strip = _box_at(12.2 * M, COIL_W, 0.05 * M, 0.4 * M, 0.0, 1.12 * M, "steel_304l_coil", "stainless_sheet_web")
    parts.append(sheet_strip)

    # CNC Fiber-Laser Blanking Conveyor Bed (X = -1.2 to +6.8 m)
    conv_bed = _box_at(8.2 * M, 2.6 * M, 1.08 * M, 2.8 * M, 0.0, 0.0, "structural_steel", "laser_conveyor_bed")
    parts.append(conv_bed)

    # CNC Laser Cutting Gantry Portal spanning the sheet (X = +2.4 m)
    for side, sy in (("south", -1.0), ("north", 1.0)):
        leg = _box_at(1.2 * M, 0.45 * M, 3.2 * M, 2.4 * M, sy * 1.65 * M, 0.0, "robot_yellow", f"laser_gantry_leg_{side}")
        parts.append(leg)
    bridge = _box_at(1.1 * M, 3.8 * M, 0.55 * M, 2.4 * M, 0.0, 2.95 * M, "robot_yellow", "laser_gantry_bridge")
    laser_carriage = _box_at(0.75 * M, 1.1 * M, 0.75 * M, 2.4 * M, 0.25 * M, 2.2 * M, "robot_blue", "fiber_laser_carriage")
    laser_nozzle = bd.Pos(2.4 * M, 0.25 * M, 1.68 * M) * bd.Cone(0.18 * M, 0.04 * M, 0.95 * M)
    apply_material(laser_nozzle, "raptor_copper")
    laser_nozzle.label = "fiber_laser_head"
    laser_spot = bd.Pos(2.4 * M, 0.25 * M, 1.18 * M) * bd.Sphere(0.08 * M)
    apply_material(laser_spot, "status_cyan")
    laser_spot.label = "laser_cut_beam"
    # Side fume extraction collector box
    fume_unit = _box_at(2.0 * M, 1.3 * M, 2.8 * M, 2.4 * M, 2.9 * M, 0.0, "megapack_trim", "laser_fume_extractor")
    parts.extend([bridge, laser_carriage, laser_nozzle, laser_spot, fume_unit])

    return bd.Compound(children=parts, label="uncoiler_and_laser_line")


@memo
def build_ring_roller_station():
    """Station 3: Automated 9.0 m ring vertical roll-forming carousel + vertical seam welding robots.

    Centered at (0, 0, 0), footprint ~13.5 m x 13.5 m.
    """
    parts = []
    # Precision circular floor turntable / roll-forming ring track (10.6 m OD)
    table_base = _cyl_at(5.3 * M, 0.35 * M, 0.0, 0.0, 0.0, "structural_steel", "roll_form_table")
    table_ring = bd.Pos(0, 0, 0.42 * M) * (bd.Cylinder(4.85 * M, 0.14 * M) - bd.Cylinder(4.15 * M, 0.14 * M))
    apply_material(table_ring, "robot_yellow")
    table_ring.label = "precision_ring_track"
    parts.extend([table_base, table_ring])

    # Active 9.0 m stainless steel ring seated on precision track (Z = 0.49 m)
    ring = bd.Pos(0, 0, 0.49 * M) * build_steel_ring_9m(with_stringers=True)
    ring.label = "forming_ring_9m"
    parts.append(ring)

    # 3-roll vertical pinch-bending roller tower on the West edge (-X)
    bend_frame = _box_at(1.8 * M, 2.4 * M, 2.9 * M, -4.55 * M, 0.0, 0.35 * M, "robot_blue", "roll_bender_tower")
    parts.append(bend_frame)
    for k, (rx, ry) in enumerate(((-4.2 * M, -0.55 * M), (-4.2 * M, 0.55 * M), (-4.82 * M, 0.0))):
        r_cyl = _cyl_at(0.22 * M, 2.15 * M, rx, ry, 0.42 * M, "steel_304l", f"pinch_roller_{k + 1}")
        parts.append(r_cyl)

    # External 6-axis laser-hybrid vertical seam welding robot on +X side aiming at ring vertical butt weld
    seam_bot = (
        bd.Pos(7.35 * M, 0.0, 0.0)
        * bd.Rot(0, 0, 180)
        * build_welding_robot_6axis(pedestal_h=550.0, reach_angle_deg=18.0, forearm_deg=-18.0)
    )
    seam_bot.label = "vertical_seam_welder"
    parts.append(seam_bot)

    # Internal stringer tack-welding robot seated on central pedestal inside the 9 m ring
    stringer_bot = (
        bd.Pos(1.55 * M, 0.0, 0.35 * M)
        * build_welding_robot_6axis(pedestal_h=500.0, reach_angle_deg=16.0, forearm_deg=-15.0)
    )
    stringer_bot.label = "internal_stringer_welder"
    parts.append(stringer_bot)

    return bd.Compound(children=parts, label="ring_roller_station")


@memo
def build_barrel_welding_station(with_hoisted_ring: bool = True):
    """Station 4: Automated 4-ring circumferential stacking & dual-sided welding turntable.

    Features:
      - 10.8 m motorized rotary welding turntable
      - 3-ring welded barrel section (5.49 m) + optional 4th ring hovering via crane spider
      - 4 radially positioned 6-axis heavy welding robots on raised platforms (90 deg apart)
      - 1 central internal orbital boom welder inside the barrel
    """
    parts = []
    # Motorized heavy rotary turntable (10.8 m OD, Z: 0 -> 0.50 m)
    tt_base = _cyl_at(5.4 * M, 0.34 * M, 0.0, 0.0, 0.0, "structural_steel", "turntable_base")
    tt_platen = _cyl_at(5.1 * M, 0.16 * M, 0.0, 0.0, 0.34 * M, "robot_yellow", "turntable_platen")
    parts.extend([tt_base, tt_platen])

    # 3-ring stainless barrel section seated on turntable (Z: 0.50 -> 5.99 m)
    barrel = bd.Pos(0, 0, 0.50 * M) * build_barrel_stack(num_rings=3, with_stringers=False)
    barrel.label = "active_barrel_3ring"
    parts.append(barrel)

    # Central internal orbital boom welder operating at the ring 2-3 circumferential seam (Z = 4.16 m)
    orbital = bd.Pos(0, 0, 0.50 * M) * build_orbital_boom_welder(
        mast_height=7600.0, boom_z=3660.0, boom_radius=4150.0
    )
    orbital.label = "internal_orbital_welder"
    parts.append(orbital)

    # 4 Radially mounted 6-axis laser-hybrid circumferential welding robots on raised gantries
    w_bot_proto = build_welding_robot_6axis(pedestal_h=2200.0, reach_angle_deg=24.0, forearm_deg=-6.0)
    plat_proto = _box_at(2.1 * M, 2.1 * M, 0.35 * M, 0.0, 0.0, 0.0, "structural_steel", "robot_plinth")
    r_bot = 7.45 * M
    for i, deg in enumerate((45.0, 135.0, 225.0, 315.0)):
        rad = math.radians(deg)
        bx = r_bot * math.cos(rad)
        by = r_bot * math.sin(rad)
        # Rotate robot so its +X welding torch points directly inward toward (0,0)
        plinth = bd.Pos(bx, by, 0.0) * bd.Rot(0, 0, deg) * plat_proto
        plinth.label = f"welder_plinth_{i + 1}"
        bot = bd.Pos(bx, by, 0.35 * M) * bd.Rot(0, 0, deg + 180.0) * w_bot_proto
        bot.label = f"circ_weld_robot_{i + 1}"
        parts.extend([plinth, bot])

    # Optional 4th 9 m ring suspended above barrel by robotic vacuum/clamp lifting spider
    if with_hoisted_ring:
        z_ring4 = 7.8 * M
        ring4 = bd.Pos(0, 0, z_ring4) * build_steel_ring_9m(with_stringers=False)
        ring4.label = "hoisted_ring_4"
        # Lifting spider crossbeam & 4 vertical clamps
        hub = _cyl_at(0.95 * M, 0.55 * M, 0.0, 0.0, z_ring4 + RING_HEIGHT + 1.2 * M, "robot_yellow", "spider_hub")
        arm_x = _box_at(9.3 * M, 0.42 * M, 0.42 * M, 0.0, 0.0, z_ring4 + RING_HEIGHT + 1.25 * M, "robot_yellow", "spider_beam_x")
        arm_y = _box_at(0.42 * M, 9.3 * M, 0.42 * M, 0.0, 0.0, z_ring4 + RING_HEIGHT + 1.25 * M, "robot_yellow", "spider_beam_y")
        parts.extend([ring4, hub, arm_x, arm_y])
        for k, (cx, cy) in enumerate(((4.43 * M, 0), (-4.43 * M, 0), (0, 4.43 * M), (0, -4.43 * M))):
            clamp = _box_at(0.35 * M, 0.35 * M, 1.35 * M, cx, cy, z_ring4 + RING_HEIGHT - 0.05 * M, "robot_dark", f"spider_clamp_{k + 1}")
            parts.append(clamp)

    return bd.Compound(children=parts, label="barrel_welding_station")


@model
def ring_production_cell():
    """High-detail standalone model of the Autonomous Starship Ring & Barrel Welding Cell.

    46 m x 24 m automated production bay showing the full coil-to-4-ring-barrel pipeline,
    overhead robotic bridge crane, autonomous tooling AGV, and humanoid technicians.
    """
    parts = []

    # Epoxy clean-factory floor slab + green autonomous robot transit lane
    floor = _box_at(48.0 * M, 24.0 * M, 0.35 * M, 0.0, 0.0, -0.35 * M, "factory_floor", "cell_floor")
    lane = _box_at(46.0 * M, 2.2 * M, 0.02 * M, 0.0, -9.8 * M, 0.0, "safety_green", "autonomous_transit_lane")
    parts.extend([floor, lane])

    # Station 1 & 2: Uncoiler + Laser Cutter (West)
    line = bd.Pos(-14.5 * M, 4.5 * M, 0.0) * build_uncoiler_and_laser_line()
    line.label = "uncoiler_and_laser_line"
    parts.append(line)

    # Station 3: 9 m Ring Roll-Forming & Vertical Seam Welding Carousel (Center-West)
    roller = bd.Pos(-2.5 * M, -1.5 * M, 0.0) * build_ring_roller_station()
    roller.label = "ring_roller_station"
    parts.append(roller)

    # Station 4: 4-Ring Circumferential Stacking & Dual-Sided Welding Turntable (East)
    barrel_cell = bd.Pos(13.5 * M, 1.0 * M, 0.0) * build_barrel_welding_station(with_hoisted_ring=True)
    barrel_cell.label = "barrel_welding_station"
    parts.append(barrel_cell)

    # Overhead Automated Bridge Crane spanning the entire cell (Z = 13.5 m)
    for sy_i, sy in enumerate((-10.8 * M, 10.8 * M)):
        rail = _box_at(46.0 * M, 0.55 * M, 0.75 * M, 0.0, sy, 12.6 * M, "structural_steel", f"crane_runway_rail_{sy_i + 1}")
        parts.append(rail)
        for ix, cx in enumerate((-21.0 * M, -7.0 * M, 7.0 * M, 21.0 * M)):
            col = _box_at(0.65 * M, 0.65 * M, 12.6 * M, cx, sy, 0.0, "structural_steel", f"crane_col_{sy_i + 1}_{ix + 1}")
            parts.append(col)

    # Bridge girder positioned directly over Station 4 hoisting ring 4
    crane_x = 13.5 * M
    girder1 = _box_at(0.75 * M, 22.4 * M, 1.15 * M, crane_x - 0.85 * M, 0.0, 13.35 * M, "robot_yellow", "bridge_girder_west")
    girder2 = _box_at(0.75 * M, 22.4 * M, 1.15 * M, crane_x + 0.85 * M, 0.0, 13.35 * M, "robot_yellow", "bridge_girder_east")
    trolley = _box_at(2.3 * M, 2.6 * M, 0.85 * M, crane_x, 1.0 * M, 13.9 * M, "robot_blue", "hoist_trolley")
    # Hoist cables connecting trolley down to spider hub (Z = 11.4 to 13.9 m)
    for k, dy in enumerate((-0.45 * M, 0.45 * M)):
        cable = _cyl_at(0.06 * M, 2.6 * M, crane_x, 1.0 * M + dy, 11.35 * M, "structural_steel", f"hoist_cable_{k + 1}")
        parts.append(cable)
    parts.extend([girder1, girder2, trolley])

    # Autonomous Tooling / Weld-Spool AGV traveling along the South green lane
    agv_body = _box_at(3.4 * M, 1.65 * M, 0.55 * M, -9.0 * M, -9.8 * M, 0.12 * M, "robot_white", "tooling_agv_chassis")
    agv_trim = _box_at(3.5 * M, 1.70 * M, 0.12 * M, -9.0 * M, -9.8 * M, 0.15 * M, "status_cyan", "agv_lidar_bumper")
    agv_load = _cyl_at(0.55 * M, 0.95 * M, -9.0 * M, -9.8 * M, 0.67 * M, "robot_orange", "agv_wire_drum")
    parts.extend([agv_body, agv_trim, agv_load])

    # Autonomous Humanoid Robot Technicians (4 working around laser, roller & barrel cells)
    h_work = build_humanoid("working")
    h_stand = build_humanoid("standing")
    humanoid_spots = [
        ("humanoid_laser_tech", -11.5 * M, 1.2 * M, 0.0, h_work),
        ("humanoid_roller_inspector", 3.5 * M, -6.2 * M, 145.0, h_work),
        ("humanoid_barrel_ndt", 7.8 * M, -6.4 * M, 45.0, h_work),
        ("humanoid_logistics_coord", -6.2 * M, -8.3 * M, -160.0, h_stand),
    ]
    for label, hx, hy, yaw, proto in humanoid_spots:
        h = bd.Pos(hx, hy, 0.0) * bd.Rot(0, 0, yaw) * proto
        h.label = label
        parts.append(h)

    return bd.Compound(children=parts, label="ring_production_cell")


if __name__ == "__main__":
    ring_production_cell()
