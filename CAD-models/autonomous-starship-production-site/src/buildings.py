"""Architectural & Industrial Buildings of the Autonomous Starship Production Site.

Includes:
  - build_starfactory(cutaway): 150 m x 90 m x 24 m automated ring/dome/TPS/Raptor hall
    with 10,800 m^2 rooftop solar canopy and fully populated robotic production lines
  - build_mega_bay_ship(cutaway): 82 m tall Mega Bay 1 (Ship vertical integration tower)
  - build_mega_bay_booster(cutaway): 98 m tall Mega Bay 2 (Super Heavy Booster tower)
  - build_cortex_and_humanoid_hub: AI Digital Twin Cortex bunker + Humanoid Charging Depot
"""

import math
import build123d as bd
from cad import model
from cad.build123d import memo

from lib.dims import (
    CORTEX_CX,
    CORTEX_CY,
    M,
    MEGABAY1_CX,
    MEGABAY1_CY,
    MEGABAY1_HEIGHT_Z,
    MEGABAY1_X_MAX,
    MEGABAY1_X_MIN,
    MEGABAY1_Y_MAX,
    MEGABAY1_Y_MIN,
    MEGABAY2_CX,
    MEGABAY2_CY,
    MEGABAY2_HEIGHT_Z,
    MEGABAY2_X_MAX,
    MEGABAY2_X_MIN,
    MEGABAY2_Y_MAX,
    MEGABAY2_Y_MIN,
    SHIP_NOSE_HEIGHT,
    SHIP_TANK_HEIGHT,
    STARFACTORY_CX,
    STARFACTORY_CY,
    STARFACTORY_HEIGHT_Z,
    STARFACTORY_LENGTH_X,
    STARFACTORY_WIDTH_Y,
    STARFACTORY_X_MAX,
    STARFACTORY_X_MIN,
    STARFACTORY_Y_MAX,
    STARFACTORY_Y_MIN,
    STARSHIP_OD,
)
from lib.materials import apply_material
from ring_production_cell import (
    build_barrel_welding_station,
    build_ring_roller_station,
    build_uncoiler_and_laser_line,
)
from robots import build_humanoid
from starship_vehicles import (
    _ogive_nose_solid,
    build_barrel_stack,
    build_starship_upper_stage,
    build_super_heavy_booster,
)
from tps_and_raptor_cell import (
    build_dome_welding_cell,
    build_raptor_humanoid_cell,
    build_tps_tiling_station,
)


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
def build_starfactory_interior():
    """Populate the entire 150 m x 90 m Starfactory floor with autonomous production lines."""
    parts = []
    # Epoxy clean-factory floor slab (Z: 0 -> 0.20 m)
    floor = _box_at(
        STARFACTORY_LENGTH_X - 1.2 * M,
        STARFACTORY_WIDTH_Y - 1.2 * M,
        0.20 * M,
        STARFACTORY_CX,
        STARFACTORY_CY,
        0.0,
        "factory_floor",
        "starfactory_floor",
    )
    # Central green autonomous AGV & humanoid transit spine running West -> East
    lane_main = _box_at(144.0 * M, 4.0 * M, 0.03 * M, STARFACTORY_CX, 56.0 * M, 0.20 * M, "safety_green", "agv_main_lane")
    lane_south = _box_at(144.0 * M, 3.0 * M, 0.03 * M, STARFACTORY_CX, 20.0 * M, 0.20 * M, "safety_green", "agv_south_lane")
    parts.extend([floor, lane_main, lane_south])

    z0 = 0.20 * M

    # --- BAY A (West, X: -126 to -90 m): Twin Parallel Coil Uncoiler & CNC Laser Blanking Lines ---
    line_proto = build_uncoiler_and_laser_line()
    for idx, ly in enumerate((38.0 * M, 78.0 * M)):
        ln = bd.Pos(-114.0 * M, ly, z0) * line_proto
        ln.label = f"uncoiler_laser_line_{idx + 1}"
        parts.append(ln)

    # Twin 9.0 m Ring Roll-Forming & Vertical Seam Welding Carousels (X: -94 m)
    roller_proto = build_ring_roller_station()
    for idx, ry in enumerate((38.0 * M, 78.0 * M)):
        rl = bd.Pos(-92.0 * M, ry, z0) * roller_proto
        rl.label = f"ring_roller_station_{idx + 1}"
        parts.append(rl)

    # --- BAY B (Center-West, X: -72 to -34 m): 4x Circumferential 4-Ring Barrel Welding Turntables ---
    barrel_hoist = build_barrel_welding_station(with_hoisted_ring=True)
    barrel_plain = build_barrel_welding_station(with_hoisted_ring=False)
    barrel_spots = [
        ("barrel_weld_cell_1", -68.0 * M, 36.0 * M, barrel_hoist),
        ("barrel_weld_cell_2", -68.0 * M, 78.0 * M, barrel_plain),
        ("barrel_weld_cell_3", -44.0 * M, 36.0 * M, barrel_plain),
        ("barrel_weld_cell_4", -44.0 * M, 78.0 * M, barrel_hoist),
    ]
    for lbl, bx, by, proto in barrel_spots:
        st = bd.Pos(bx, by, z0) * proto
        st.label = lbl
        parts.append(st)

    # --- BAY C (Center-East, X: -26 to -4 m): Twin Cryogenic Dome Welding Cells + TPS Tile Cell ---
    dome_proto = build_dome_welding_cell()
    d1 = bd.Pos(-18.0 * M, 80.0 * M, z0) * dome_proto
    d1.label = "dome_welding_cell_north"
    d2 = bd.Pos(-18.0 * M, 36.0 * M, z0) * dome_proto
    d2.label = "dome_welding_cell_south"
    parts.extend([d1, d2])

    # --- BAY D (East, X: -2 to +16 m): TPS Hex-Tile Gantry & Raptor 3 Humanoid Dress-Out ---
    tps = bd.Pos(3.0 * M, 80.0 * M, z0) * build_tps_tiling_station()
    tps.label = "tps_tiling_cell"
    raptor_bay = bd.Pos(8.0 * M, 36.0 * M, z0) * build_raptor_humanoid_cell()
    raptor_bay.label = "raptor3_humanoid_bay"
    parts.extend([tps, raptor_bay])

    # Twin Full-Span Automated Overhead Bridge Cranes riding along Starfactory interior (Z = 18.5 m)
    for k, cx in enumerate((-68.0 * M, -18.0 * M)):
        g1 = _box_at(1.2 * M, STARFACTORY_WIDTH_Y - 4.0 * M, 1.8 * M, cx - 1.2 * M, STARFACTORY_CY, 18.5 * M, "robot_yellow", f"sf_crane_{k + 1}_west")
        g2 = _box_at(1.2 * M, STARFACTORY_WIDTH_Y - 4.0 * M, 1.8 * M, cx + 1.2 * M, STARFACTORY_CY, 18.5 * M, "robot_yellow", f"sf_crane_{k + 1}_east")
        trol = _box_at(3.4 * M, 4.2 * M, 1.4 * M, cx, 36.0 * M + k * 40.0 * M, 19.6 * M, "robot_blue", f"sf_crane_trolley_{k + 1}")
        parts.extend([g1, g2, trol])

    # 8 Additional Autonomous Humanoid Technicians patrolling the central Starfactory spine
    h_work = build_humanoid("working")
    h_stand = build_humanoid("standing")
    for i, (hx, hy, yaw, p) in enumerate((
        (-104.0 * M, 55.0 * M, 90.0, h_work),
        (-82.0 * M, 56.5 * M, -90.0, h_stand),
        (-56.0 * M, 55.0 * M, 0.0, h_work),
        (-32.0 * M, 56.5 * M, 180.0, h_work),
        (-6.0 * M, 55.5 * M, 90.0, h_stand),
        (-58.0 * M, 20.5 * M, 45.0, h_work),
        (-28.0 * M, 20.5 * M, -35.0, h_work),
        (4.0 * M, 54.0 * M, 180.0, h_work),
    )):
        h = bd.Pos(hx, hy, z0) * bd.Rot(0, 0, yaw) * p
        h.label = f"sf_humanoid_tech_{i + 1:02d}"
        parts.append(h)

    return bd.Compound(children=parts, label="starfactory_interior")


@memo
def build_starfactory(cutaway: bool = False):
    """Build the 150 m x 90 m x 24 m SpaceX Starfactory Hall (full enclosed or cutaway).

    Includes full structural steel perimeter frame, architectural cladding, upper glass
    clerestory curtain walls, automated megadoors, and 10,800 m^2 rooftop bifacial solar array.
    In cutaway=True, the roof & south cladding are peeled back to expose all robotic cells!
    """
    parts = [build_starfactory_interior()]

    h = STARFACTORY_HEIGHT_Z
    wall_t = 0.65 * M

    # Structural perimeter steel columns (every 15 m along X, both North & South walls)
    col_proto = bd.Box(0.95 * M, 0.95 * M, h)
    apply_material(col_proto, "structural_steel")
    for ix in range(11):
        cx = STARFACTORY_X_MIN + ix * 15.0 * M
        for side, cy in (("north", STARFACTORY_Y_MAX), ("south", STARFACTORY_Y_MIN)):
            c = bd.Pos(cx, cy, h / 2.0) * col_proto
            c.label = f"sf_col_{side}_{ix + 1:02d}"
            parts.append(c)

    # Crane runway longitudinal girders along North & South walls (Z = 17.6 m)
    for side, cy in (("north", STARFACTORY_Y_MAX - 1.2 * M), ("south", STARFACTORY_Y_MIN + 1.2 * M)):
        runway = _box_at(STARFACTORY_LENGTH_X, 0.95 * M, 1.1 * M, STARFACTORY_CX, cy, 17.4 * M, "structural_steel", f"sf_runway_{side}")
        parts.append(runway)

    # North Wall (always solid architectural cladding + upper glass clerestory ribbon)
    n_lower = _box_at(STARFACTORY_LENGTH_X, wall_t, 16.5 * M, STARFACTORY_CX, STARFACTORY_Y_MAX, 0.0, "building_cladding", "sf_north_wall")
    n_glass = _box_at(STARFACTORY_LENGTH_X - 2.0 * M, 0.35 * M, 5.5 * M, STARFACTORY_CX, STARFACTORY_Y_MAX, 16.5 * M, "architectural_glass", "sf_north_clerestory")
    n_fascia = _box_at(STARFACTORY_LENGTH_X + 0.8 * M, 1.1 * M, 2.4 * M, STARFACTORY_CX, STARFACTORY_Y_MAX, 22.0 * M, "structural_steel", "sf_north_fascia")
    parts.extend([n_lower, n_glass, n_fascia])

    # West Wall (with coil-conveyor intake portal cutouts on North/South coil bays)
    w_mid = _box_at(wall_t, 26.0 * M, h, STARFACTORY_X_MIN, 59.0 * M, 0.0, "building_cladding", "sf_west_center_wall")
    w_top = _box_at(wall_t, STARFACTORY_WIDTH_Y, 12.0 * M, STARFACTORY_X_MIN, STARFACTORY_CY, 12.0 * M, "building_cladding", "sf_west_upper_wall")
    parts.extend([w_mid, w_top])

    # East Wall (facing Mega Bay 1, with wide 22 m x 16 m automated barrel transfer megadoor!)
    e_north = _box_at(wall_t, 34.0 * M, h, STARFACTORY_X_MAX, 87.0 * M, 0.0, "building_cladding", "sf_east_north_wall")
    e_south = _box_at(wall_t, 34.0 * M, h, STARFACTORY_X_MAX, 31.0 * M, 0.0, "building_cladding", "sf_east_south_wall")
    e_header = _box_at(wall_t, 22.0 * M, 8.0 * M, STARFACTORY_X_MAX, 59.0 * M, 16.0 * M, "building_cladding", "sf_east_door_header")
    e_frame = _box_at(1.2 * M, 22.8 * M, 1.0 * M, STARFACTORY_X_MAX, 59.0 * M, 15.5 * M, "robot_yellow", "sf_east_megadoor_lintel")
    parts.extend([e_north, e_south, e_header, e_frame])

    if not cutaway:
        # Full enclosed South Wall with twin 18 m x 14 m SPMT exit megadoors + full glass clerestory!
        # Segments: X in [-130,-94], [-76,-28], [-10,+20]
        for idx, (x0, x1) in enumerate(((-130.0 * M, -94.0 * M), (-76.0 * M, -28.0 * M), (-10.0 * M, 20.0 * M))):
            seg = _box_at(x1 - x0, wall_t, 16.5 * M, 0.5 * (x0 + x1), STARFACTORY_Y_MIN, 0.0, "building_cladding", f"sf_south_wall_{idx + 1}")
            parts.append(seg)
        # Door headers over the two 18 m SPMT exits
        for idx, dx_c in enumerate((-85.0 * M, -19.0 * M)):
            hdr = _box_at(18.0 * M, wall_t, 2.5 * M, dx_c, STARFACTORY_Y_MIN, 14.0 * M, "building_cladding", f"sf_south_door_hdr_{idx + 1}")
            lintel = _box_at(18.6 * M, 1.1 * M, 0.85 * M, dx_c, STARFACTORY_Y_MIN, 13.6 * M, "robot_yellow", f"sf_south_door_lintel_{idx + 1}")
            parts.extend([hdr, lintel])

        s_glass = _box_at(STARFACTORY_LENGTH_X - 2.0 * M, 0.35 * M, 5.5 * M, STARFACTORY_CX, STARFACTORY_Y_MIN, 16.5 * M, "architectural_glass", "sf_south_clerestory")
        s_fascia = _box_at(STARFACTORY_LENGTH_X + 0.8 * M, 1.1 * M, 2.4 * M, STARFACTORY_CX, STARFACTORY_Y_MIN, 22.0 * M, "structural_steel", "sf_south_fascia")
        parts.extend([s_glass, s_fascia])

        # Main Roof Deck (Z = 24.0 -> 24.6 m)
        roof = _box_at(STARFACTORY_LENGTH_X + 0.6 * M, STARFACTORY_WIDTH_Y + 0.6 * M, 0.65 * M, STARFACTORY_CX, STARFACTORY_CY, h, "building_cladding", "sf_roof_deck")
        parts.append(roof)

        # 10,800 m^2 Rooftop Bifacial Solar PV Array covering the Starfactory roof!
        pv_strip_proto = bd.Rot(14, 0, 0) * bd.Box(136.0 * M, 4.6 * M, 0.14 * M)
        apply_material(pv_strip_proto, "solar_pv")
        rail_proto = bd.Box(136.0 * M, 0.35 * M, 0.65 * M)
        apply_material(rail_proto, "aluminum_frame")
        for r in range(11):
            py = STARFACTORY_Y_MIN + 7.5 * M + r * 7.5 * M
            rack = bd.Pos(STARFACTORY_CX, py, h + 0.95 * M) * rail_proto
            rack.label = f"roof_pv_rack_{r + 1:02d}"
            pv = bd.Pos(STARFACTORY_CX, py, h + 1.55 * M) * pv_strip_proto
            pv.label = f"roof_pv_row_{r + 1:02d}"
            parts.extend([rack, pv])
    else:
        # Cutaway architectural view: keep low 1.8 m safety curb along South edge + partial North roof solar strip
        s_curb = _box_at(STARFACTORY_LENGTH_X, wall_t, 1.6 * M, STARFACTORY_CX, STARFACTORY_Y_MIN, 0.0, "building_cladding", "sf_south_cutaway_curb")
        # Leave 24 m strip of roof & rooftop solar along the far North edge so solar integration is still visible!
        roof_strip = _box_at(STARFACTORY_LENGTH_X + 0.6 * M, 22.0 * M, 0.65 * M, STARFACTORY_CX, STARFACTORY_Y_MAX - 11.0 * M, h, "building_cladding", "sf_roof_cutaway_strip")
        pv_strip_proto = bd.Rot(14, 0, 0) * bd.Box(136.0 * M, 4.6 * M, 0.14 * M)
        apply_material(pv_strip_proto, "solar_pv")
        parts.extend([s_curb, roof_strip])
        for r in range(3):
            py = STARFACTORY_Y_MAX - 18.0 * M + r * 6.8 * M
            pv = bd.Pos(STARFACTORY_CX, py, h + 1.35 * M) * pv_strip_proto
            pv.label = f"roof_cutaway_pv_{r + 1}"
            parts.append(pv)

    return bd.Compound(children=parts, label="starfactory_hall")


def _build_megabay_shell(x_min, x_max, y_min, y_max, height_z, door_h, label_prefix, cutaway=False):
    """Build a towering SpaceX Mega Bay structural steel & clad vertical integration tower."""
    parts = []
    w_x = x_max - x_min
    d_y = y_max - y_min
    cx = 0.5 * (x_min + x_max)
    cy = 0.5 * (y_min + y_max)
    wall_t = 0.90 * M

    # Heavy reinforced foundation slab
    floor = _box_at(w_x, d_y, 0.35 * M, cx, cy, 0.0, "factory_floor", f"{label_prefix}_floor")
    parts.append(floor)

    # Heavy perimeter steel columns & horizontal ring girders every 14 m vertically
    col_proto = bd.Box(1.35 * M, 1.35 * M, height_z)
    apply_material(col_proto, "structural_steel")
    for ix, px in enumerate((x_min, cx - w_x * 0.25, cx + w_x * 0.25, x_max)):
        for side, py in (("north", y_max), ("south", y_min)):
            # Skip middle two columns on South megadoor opening!
            if side == "south" and ix in (1, 2):
                continue
            c = bd.Pos(px, py, height_z / 2.0) * col_proto
            c.label = f"{label_prefix}_col_{side}_{ix + 1}"
            parts.append(c)

    for iy, py in enumerate((y_min + d_y * 0.33, y_min + d_y * 0.67)):
        for side, px in (("west", x_min), ("east", x_max)):
            c = bd.Pos(px, py, height_z / 2.0) * col_proto
            c.label = f"{label_prefix}_col_{side}_{iy + 1}"
            parts.append(c)

    # North wall (full height matte gunmetal architectural cladding + vertical glass ribbon)
    n_wall = _box_at(w_x, wall_t, height_z, cx, y_max, 0.0, "megabay_cladding", f"{label_prefix}_north_wall")
    n_glass = _box_at(14.0 * M, 0.45 * M, height_z - 12.0 * M, cx, y_max + 0.35 * M, 6.0 * M, "architectural_glass", f"{label_prefix}_north_glass")
    parts.extend([n_wall, n_glass])

    # East & West side walls (in cutaway mode, peel South half open to expose Starship/Booster inside!)
    if not cutaway:
        for side, px in (("west", x_min), ("east", x_max)):
            sw = _box_at(wall_t, d_y, height_z, px, cy, 0.0, "megabay_cladding", f"{label_prefix}_{side}_wall")
            gl = _box_at(0.45 * M, 18.0 * M, height_z - 16.0 * M, px + (0.35 * M if side == "east" else -0.35 * M), cy, 8.0 * M, "architectural_glass", f"{label_prefix}_{side}_glass")
            parts.extend([sw, gl])
    else:
        # Cutaway: keep North 55% of side walls + expose South 45% structural steel frame
        keep_d = d_y * 0.52
        keep_cy = y_max - keep_d / 2.0
        for side, px in (("west", x_min), ("east", x_max)):
            sw = _box_at(wall_t, keep_d, height_z, px, keep_cy, 0.0, "megabay_cladding", f"{label_prefix}_{side}_wall_cut")
            parts.append(sw)
            # Exposed horizontal steel girt beams across open cutaway flank
            for gz in range(16, int(height_z / M), 16):
                girt = _box_at(0.75 * M, d_y - keep_d, 0.85 * M, px, y_min + (d_y - keep_d) / 2.0, gz * M, "structural_steel", f"{label_prefix}_{side}_girt_{gz}")
                parts.append(girt)

    # South Facade with gigantic open vertical megadoor (34 m wide x door_h tall!)
    door_w = 34.0 * M
    cheek_w = (w_x - door_w) / 2.0
    s_west = _box_at(cheek_w, wall_t, height_z, x_min + cheek_w / 2.0, y_min, 0.0, "megabay_cladding", f"{label_prefix}_south_cheek_w")
    s_east = _box_at(cheek_w, wall_t, height_z, x_max - cheek_w / 2.0, y_min, 0.0, "megabay_cladding", f"{label_prefix}_south_cheek_e")
    s_hdr = _box_at(door_w, wall_t, height_z - door_h, cx, y_min, door_h, "megabay_cladding", f"{label_prefix}_south_door_hdr")
    s_lintel = _box_at(door_w + 1.4 * M, 1.5 * M, 1.2 * M, cx, y_min, door_h - 0.5 * M, "robot_yellow", f"{label_prefix}_megadoor_lintel")
    parts.extend([s_west, s_east, s_hdr, s_lintel])

    # Roof Cap + Rooftop Solar Panels (partially cut back in cutaway mode)
    if not cutaway:
        roof = _box_at(w_x + 1.2 * M, d_y + 1.2 * M, 1.2 * M, cx, cy, height_z, "structural_steel", f"{label_prefix}_roof")
        parts.append(roof)
        pv_proto = bd.Rot(14, 0, 0) * bd.Box(w_x - 8.0 * M, 4.4 * M, 0.14 * M)
        apply_material(pv_proto, "solar_pv")
        for r in range(9):
            py = y_min + 8.0 * M + r * 8.5 * M
            pv = bd.Pos(cx, py, height_z + 1.8 * M) * pv_proto
            pv.label = f"{label_prefix}_roof_pv_{r + 1}"
            parts.append(pv)
    else:
        roof = _box_at(w_x + 1.2 * M, d_y * 0.45, 1.2 * M, cx, y_max - d_y * 0.225, height_z, "structural_steel", f"{label_prefix}_roof_cut")
        parts.append(roof)

    # Overhead 150-ton / 200-ton Yellow Twin-Girder Bridge Crane near roof
    crane_z = height_z - 7.5 * M
    for k, dy in enumerate((-1.4 * M, 1.4 * M)):
        girder = _box_at(w_x - 3.0 * M, 1.3 * M, 2.2 * M, cx, cy + 12.0 * M + dy, crane_z, "robot_yellow", f"{label_prefix}_crane_girder_{k + 1}")
        parts.append(girder)
    trolley = _box_at(4.6 * M, 4.8 * M, 1.8 * M, cx + 11.0 * M, cy + 12.0 * M, crane_z + 1.8 * M, "robot_blue", f"{label_prefix}_crane_trolley")
    parts.append(trolley)

    # Multi-tier Retractable Horseshoe Robotic Work Platforms (open on South & cleared for flaps/fins)
    # 160-deg arc wrapping North side (+20 deg to +160 deg) so +/-X aero flaps and South rollout stay clear!
    with bd.BuildPart() as bp_deck:
        with bd.BuildSketch(bd.Plane.XY):
            with bd.BuildLine():
                bd.CenterArc((0, 0), 7.6 * M, 20.0, 140.0)
                bd.Line(
                    (7.6 * M * math.cos(math.radians(160.0)), 7.6 * M * math.sin(math.radians(160.0))),
                    (5.05 * M * math.cos(math.radians(160.0)), 5.05 * M * math.sin(math.radians(160.0))),
                )
                bd.CenterArc((0, 0), 5.05 * M, 160.0, -140.0)
                bd.Line(
                    (5.05 * M * math.cos(math.radians(20.0)), 5.05 * M * math.sin(math.radians(20.0))),
                    (7.6 * M * math.cos(math.radians(20.0)), 7.6 * M * math.sin(math.radians(20.0))),
                )
            bd.make_face()
        bd.extrude(amount=0.45 * M)
    deck_ring_proto = bp_deck.part
    apply_material(deck_ring_proto, "robot_yellow")
    n_tiers = 4 if height_z < 90.0 * M else 5
    for tier in range(n_tiers):
        tz = 11.0 * M + tier * 11.5 * M
        # Walk bridge spanning East-West across back stands
        catwalk = _box_at(w_x - 4.0 * M, 4.2 * M, 0.45 * M, cx, y_max - 9.0 * M, tz, "structural_steel", f"{label_prefix}_catwalk_t{tier + 1}")
        parts.append(catwalk)
        for sx in (cx - 12.5 * M, cx + 12.5 * M):
            ring_p = bd.Pos(sx, cy + 12.0 * M, tz) * deck_ring_proto
            ring_p.label = f"{label_prefix}_work_deck_{tier + 1}_{1 if sx < cx else 2}"
            parts.append(ring_p)

    return parts


@memo
def build_mega_bay_ship(cutaway: bool = False):
    """Mega Bay 1: 82 m Tall Autonomous Starship Upper Stage Vertical Integration Tower."""
    parts = _build_megabay_shell(
        MEGABAY1_X_MIN, MEGABAY1_X_MAX, MEGABAY1_Y_MIN, MEGABAY1_Y_MAX,
        MEGABAY1_HEIGHT_Z, door_h=62.0 * M, label_prefix="megabay1", cutaway=cutaway,
    )
    z0 = 0.35 * M
    # Vehicle 1 (West stand): Complete 52 m Starship Upper Stage ready for SPMT rollout!
    stand1 = _cyl_at(5.3 * M, 1.4 * M, MEGABAY1_CX - 12.5 * M, MEGABAY1_CY + 12.0 * M, z0, "structural_steel", "mb1_stand_west")
    ship1 = bd.Pos(MEGABAY1_CX - 12.5 * M, MEGABAY1_CY + 12.0 * M, z0 + 1.4 * M) * build_starship_upper_stage(
        with_tps=True, with_flaps=True, with_engines=True
    )
    ship1.label = "mb1_completed_starship"
    parts.extend([stand1, ship1])

    # Vehicle 2 (East stand): Mid-integration Starship tank stack with overhead crane hoisting its 21 m nosecone!
    stand2 = _cyl_at(5.3 * M, 1.4 * M, MEGABAY1_CX + 12.5 * M, MEGABAY1_CY + 12.0 * M, z0, "structural_steel", "mb1_stand_east")
    tank_stack = bd.Pos(MEGABAY1_CX + 12.5 * M, MEGABAY1_CY + 12.0 * M, z0 + 1.4 * M) * build_barrel_stack(num_rings=15, with_stringers=False)
    tank_stack.label = "mb1_ship_tank_stack"
    hoisted_nose = bd.Pos(MEGABAY1_CX + 12.5 * M, MEGABAY1_CY + 12.0 * M, z0 + 1.4 * M + 33.5 * M) * _ogive_nose_solid(STARSHIP_OD / 2.0, SHIP_NOSE_HEIGHT)
    apply_material(hoisted_nose, "steel_304l")
    hoisted_nose.label = "mb1_hoisted_nosecone"
    # Hoist cable from roof crane trolley down to nosecone lifting lug
    cable = _cyl_at(0.14 * M, 19.5 * M, MEGABAY1_CX + 12.5 * M, MEGABAY1_CY + 12.0 * M, z0 + 1.4 * M + 33.5 * M + SHIP_NOSE_HEIGHT, "structural_steel", "mb1_nose_cable")
    parts.extend([stand2, tank_stack, hoisted_nose, cable])

    return bd.Compound(children=parts, label="mega_bay_1_ship")


@memo
def build_mega_bay_booster(cutaway: bool = False):
    """Mega Bay 2: 98 m Tall Autonomous Super Heavy Booster Vertical Integration Tower."""
    parts = _build_megabay_shell(
        MEGABAY2_X_MIN, MEGABAY2_X_MAX, MEGABAY2_Y_MIN, MEGABAY2_Y_MAX,
        MEGABAY2_HEIGHT_Z, door_h=78.0 * M, label_prefix="megabay2", cutaway=cutaway,
    )
    z0 = 0.35 * M
    # Vehicle 1 (West stand): Complete 71 m Super Heavy Booster on elevated 4.5 m Raptor installation stand!
    stand1 = bd.Pos(MEGABAY2_CX - 12.5 * M, MEGABAY2_CY + 12.0 * M, z0 + 2.25 * M) * (
        bd.Cylinder(5.6 * M, 4.5 * M) - bd.Cylinder(4.55 * M, 4.5 * M)
    )
    apply_material(stand1, "robot_yellow")
    stand1.label = "mb2_raptor_install_stand"
    booster1 = bd.Pos(MEGABAY2_CX - 12.5 * M, MEGABAY2_CY + 12.0 * M, z0 + 4.5 * M) * build_super_heavy_booster(with_engines=True)
    booster1.label = "mb2_super_heavy_booster"
    parts.extend([stand1, booster1])

    # Vehicle 2 (East stand): 51 m Super Heavy Booster tank stack under circumferential assembly
    stand2 = _cyl_at(5.5 * M, 1.8 * M, MEGABAY2_CX + 12.5 * M, MEGABAY2_CY + 12.0 * M, z0, "structural_steel", "mb2_stand_east")
    b_stack = bd.Pos(MEGABAY2_CX + 12.5 * M, MEGABAY2_CY + 12.0 * M, z0 + 1.8 * M) * build_barrel_stack(num_rings=24, with_stringers=False)
    b_stack.label = "mb2_booster_tank_stack"
    parts.extend([stand2, b_stack])

    return bd.Compound(children=parts, label="mega_bay_2_booster")


@memo
def build_cortex_and_humanoid_hub():
    """South-West-Center: Autonomous Humanoid Fleet Charging Depot & AI Digital Twin Cortex."""
    parts = []
    # Concrete plaza pad (74 m x 76 m)
    plaza = _box_at(74.0 * M, 76.0 * M, 0.30 * M, CORTEX_CX, CORTEX_CY, 0.0, "concrete_light", "cortex_hub_plaza")
    parts.append(plaza)

    z0 = 0.30 * M

    # 1. AI Operations Cortex & Liquid-Cooled Compute Bunker (West side of plaza)
    ai_x, ai_y = CORTEX_CX - 16.0 * M, CORTEX_CY + 10.0 * M
    ai_bldg = _box_at(28.0 * M, 24.0 * M, 10.5 * M, ai_x, ai_y, z0, "structural_steel", "ai_cortex_bunker")
    ai_glass = _box_at(22.0 * M, 0.45 * M, 6.2 * M, ai_x, ai_y + 12.1 * M, z0 + 2.2 * M, "architectural_glass", "ai_cortex_facade")
    ai_beacon = _box_at(28.4 * M, 24.4 * M, 0.45 * M, ai_x, ai_y, z0 + 9.6 * M, "status_cyan", "ai_cortex_telemetry_ring")
    parts.extend([ai_bldg, ai_glass, ai_beacon])

    # 4 Rooftop Starlink Enterprise Gateway Dishes on the AI Cortex roof
    for k, (dx, dy) in enumerate(((-8.0 * M, -5.0 * M), (8.0 * M, -5.0 * M), (-8.0 * M, 5.0 * M), (8.0 * M, 5.0 * M))):
        mast = _cyl_at(0.35 * M, 1.8 * M, ai_x + dx, ai_y + dy, z0 + 10.5 * M, "aluminum_frame", f"starlink_mast_{k + 1}")
        dish = bd.Pos(ai_x + dx, ai_y + dy, z0 + 12.6 * M) * bd.Rot(25, 0, 35) * bd.Box(2.4 * M, 1.6 * M, 0.14 * M)
        apply_material(dish, "robot_white")
        dish.label = f"starlink_gateway_dish_{k + 1}"
        parts.extend([mast, dish])

    # Liquid-Cooling Dry-Cooler Chiller Bank south of AI Cortex
    for k, cx in enumerate((ai_x - 7.5 * M, ai_x + 7.5 * M)):
        chiller = _box_at(11.0 * M, 4.2 * M, 3.2 * M, cx, ai_y - 18.0 * M, z0, "megapack_white", f"ai_chiller_{k + 1}")
        ch_cap = _box_at(11.1 * M, 4.3 * M, 0.35 * M, cx, ai_y - 18.0 * M, z0 + 3.2 * M, "megapack_trim", f"ai_chiller_fans_{k + 1}")
        parts.extend([chiller, ch_cap])

    # 2. Autonomous Humanoid Fleet Barracks & Inductive Charging Pavilion (East side of plaza)
    hb_x, hb_y = CORTEX_CX + 18.0 * M, CORTEX_CY + 12.0 * M
    hb_body = _box_at(30.0 * M, 24.0 * M, 7.2 * M, hb_x, hb_y, z0, "building_cladding", "humanoid_depot_hall")
    hb_glass = _box_at(26.0 * M, 0.35 * M, 5.2 * M, hb_x, hb_y - 12.1 * M, z0 + 1.0 * M, "architectural_glass", "humanoid_depot_window")
    # Rooftop solar canopy on the Humanoid Depot
    hb_pv = bd.Pos(hb_x, hb_y, z0 + 8.1 * M) * bd.Rot(12, 0, 0) * bd.Box(28.0 * M, 21.0 * M, 0.18 * M)
    apply_material(hb_pv, "solar_pv")
    hb_pv.label = "humanoid_depot_solar_roof"
    parts.extend([hb_body, hb_glass, hb_pv])

    # Outdoor Solar-Shaded Humanoid Quick-Charge & Calibration Plaza (South of Humanoid Depot)
    canopy_y = CORTEX_CY - 18.0 * M
    for px in (hb_x - 11.0 * M, hb_x + 11.0 * M):
        for py in (canopy_y - 6.0 * M, canopy_y + 6.0 * M):
            post = _cyl_at(0.32 * M, 4.6 * M, px, py, z0, "structural_steel", "charge_canopy_post")
            parts.append(post)
    canopy_pv = bd.Pos(hb_x, canopy_y, z0 + 4.9 * M) * bd.Rot(10, 0, 0) * bd.Box(26.0 * M, 15.0 * M, 0.16 * M)
    apply_material(canopy_pv, "solar_pv")
    canopy_pv.label = "humanoid_charging_solar_canopy"
    parts.append(canopy_pv)

    # 2 Rows of 6 Inductive Humanoid Charging Docks + 10 Optimus-class Humanoid Robots docked/deploying!
    h_charge = build_humanoid("charging")
    h_stand = build_humanoid("standing")
    dock_proto = bd.Box(0.95 * M, 0.55 * M, 2.05 * M)
    apply_material(dock_proto, "megapack_trim")
    dock_led_proto = bd.Box(0.65 * M, 0.08 * M, 0.14 * M)
    apply_material(dock_led_proto, "safety_green")

    for row_i, ry in enumerate((canopy_y - 3.0 * M, canopy_y + 3.0 * M)):
        for i in range(6):
            dx = hb_x - 9.0 * M + i * 3.6 * M
            dock = bd.Pos(dx, ry + 0.55 * M, z0 + 1.025 * M) * dock_proto
            dock.label = f"humanoid_dock_r{row_i + 1}_{i + 1}"
            led = bd.Pos(dx, ry + 0.25 * M, z0 + 1.92 * M) * dock_led_proto
            led.label = f"dock_led_r{row_i + 1}_{i + 1}"
            parts.extend([dock, led])
            if not (row_i == 1 and i in (2, 5)):
                h = bd.Pos(dx, ry - 0.15 * M, z0) * bd.Rot(0, 0, 180.0) * (h_charge if i % 2 == 0 else h_stand)
                h.label = f"hub_humanoid_r{row_i + 1}_{i + 1}"
                parts.append(h)

    return bd.Compound(children=parts, label="cortex_and_humanoid_hub")


@model
def megabay_ship_cutaway():
    """Standalone cutaway of 82 m Mega Bay 1 showing two Starships in vertical integration."""
    return build_mega_bay_ship(cutaway=True)


if __name__ == "__main__":
    megabay_ship_cutaway()
