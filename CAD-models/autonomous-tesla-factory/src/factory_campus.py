"""Master 1:1 3D CAD Assembly: Gigafactory Gen-5 Autonomous (Unboxed Multi-Model Campus).

Two synchronized full-campus @model configurations:
1. `tesla_autonomous_factory`: Complete exterior campus with full rooftop solar PV array,
   solar carport canopies, north ground solar farm gateway, 20-Megablock (400 MWh AC) primary
   energy storage yard, HV grid-forming substation & thermal chiller plant, autonomous Tesla
   Semi inbound docks, and autonomous FSD drive-off outbound logistics lot.
2. `tesla_factory_cutaway`: Open-roof interior cutaway of the exact same campus revealing
   every manufacturing zone: Inbound Receiving, 4x 12,000t Giga Presses, Universal Stamping &
   Cybertruck 30X Stainless Air-Bending, 4x 4680 Dry-Cathode Lines, Bypassable Panel Paint/PVD
   Pods, Vertical AS/RS Giga-Matrix Buffer, Factory Cortex Edge AI Core, 4-Lane Unboxed
   Assembly Matrix (Cybercab, Model Y, Model S, Cybertruck), and Autonomous QA/FSD Tunnels.
"""

import build123d as bd
from cad import model
from cad.build123d import memo

from energy import (
    build_ground_solar_tracker_row,
    build_hv_substation_and_chillers,
    build_megablock,
    build_solar_carport_canopy,
    build_v4_supercharger_strip,
)
from equipment import (
    build_asrs_matrix_rack,
    build_cortex_edge_room,
    build_dry_cathode_4680_line,
    build_giga_press_cell,
    build_panel_paint_pod,
    build_qa_calibration_tunnel,
    build_stamping_and_exoskeleton_line,
    build_unboxed_assembly_cell,
)
from lib.dims import (
    COL_BAY_X,
    COL_SIZE,
    FLOOR_SLAB_THICK,
    HALL_CLEAR_Z,
    HALL_LEN_X,
    HALL_WID_Y,
    PARAPET_HEIGHT,
    ROOF_DECK_THICK,
    ROOF_TOP_Z,
    SITE_X_MAX,
    SITE_X_MIN,
    SITE_Y_MAX,
    SITE_Y_MIN,
    TRUSS_DEPTH,
    WALL_THICK,
)
from lib.materials import (
    aluminum_frame,
    concrete_slab,
    curtain_glass,
    floor_epoxy,
    robot_amber,
    safety_lane_paint,
    site_asphalt,
    solar_cell_glass,
    structural_steel,
    tesla_red,
    wall_cladding_dark,
    wall_cladding_white,
)
from robots import build_optimus_gen3, build_tesla_semi_rig, build_unboxed_amr
from vehicles import build_cybercab, build_cybertruck, build_model_s, build_model_y


@memo
def _build_site_and_slabs():
    """Ground tarmac, concrete pads, and finished Main Hall epoxy floor (all tops at Z = 0)."""
    parts = []
    t = FLOOR_SLAB_THICK

    # Main Giga-Hall epoxy floor slab: X = 0 .. 240,000, Y = 0 .. 150,000, Z = -200 .. 0
    hall_floor = floor_epoxy(
        bd.Pos(HALL_LEN_X / 2.0, HALL_WID_Y / 2.0, -t / 2.0) * bd.Box(HALL_LEN_X, HALL_WID_Y, t)
    )
    hall_floor.label = "main_hall_floor_slab"

    # Non-overlapping exterior campus aprons (20 mm expansion joint around hall slab)
    west_w = abs(SITE_X_MIN) - 20.0
    west_apron = site_asphalt(
        bd.Pos(SITE_X_MIN + west_w / 2.0, (SITE_Y_MIN + SITE_Y_MAX) / 2.0, -t / 2.0)
        * bd.Box(west_w, SITE_Y_MAX - SITE_Y_MIN, t)
    )
    west_apron.label = "west_receiving_apron"

    east_w = SITE_X_MAX - (HALL_LEN_X + 20.0)
    east_apron = site_asphalt(
        bd.Pos(HALL_LEN_X + 20.0 + east_w / 2.0, (SITE_Y_MIN + HALL_WID_Y) / 2.0, -t / 2.0)
        * bd.Box(east_w, HALL_WID_Y - SITE_Y_MIN, t)
    )
    east_apron.label = "east_outbound_fsd_lot"

    south_h = abs(SITE_Y_MIN) - 20.0
    south_apron = concrete_slab(
        bd.Pos(HALL_LEN_X / 2.0, SITE_Y_MIN + south_h / 2.0, -t / 2.0)
        * bd.Box(HALL_LEN_X, south_h, t),
        color="#a9b0b8",
    )
    south_apron.label = "south_energy_campus_pad"

    north_h = SITE_Y_MAX - (HALL_WID_Y + 20.0)
    north_apron = concrete_slab(
        bd.Pos(SITE_X_MAX / 2.0, HALL_WID_Y + 20.0 + north_h / 2.0, -t / 2.0)
        * bd.Box(SITE_X_MAX, north_h, t),
        color="#a8b4a4",
    )
    north_apron.label = "north_solar_field_pad"

    # Central AMR Spine Highway floor paint strip along Y = 75,000 (Z = 0 .. 12)
    spine_s = safety_lane_paint(bd.Pos(120_000.0, 72_200.0, 6.0) * bd.Box(224_000.0, 260.0, 12.0))
    spine_n = safety_lane_paint(bd.Pos(120_000.0, 77_800.0, 6.0) * bd.Box(224_000.0, 260.0, 12.0))
    spine_s.label, spine_n.label = "amr_highway_stripe_s", "amr_highway_stripe_n"

    parts.extend([hall_floor, west_apron, east_apron, south_apron, north_apron, spine_s, spine_n])
    return bd.Compound(children=parts, label="site_and_slabs")


@memo
def _build_interior_manufacturing():
    """All 5 internal autonomous manufacturing zones inside the 240 m x 150 m Giga-Hall."""
    parts = []

    # ------------------------------------------------------------------
    # ZONE 1: Inbound Autonomous Receiving & Kitting (X = 4 .. 26 m)
    # ------------------------------------------------------------------
    amr_proto = build_unboxed_amr()
    opt_work = build_optimus_gen3("working")
    for idx, ay in enumerate((15_000.0, 61_000.0, 89_000.0, 135_000.0), start=1):
        a = bd.Pos(13_500.0, ay, 0) * amr_proto
        a.label = f"inbound_amr_{idx}"
        o = bd.Pos(8_200.0, ay + 2_400.0, 0) * opt_work
        o.label = f"inbound_optimus_{idx}"
        parts.extend([a, o])

    # ------------------------------------------------------------------
    # ZONE 2A: Giga Press 12,000t Mega-Casting Foundry (South, Y=5..46m)
    # ------------------------------------------------------------------
    giga_press = build_giga_press_cell()
    for idx, (gx, gy) in enumerate(
        ((44_000.0, 15_500.0), (74_000.0, 15_500.0), (44_000.0, 35_500.0), (74_000.0, 35_500.0)),
        start=1,
    ):
        gp = bd.Pos(gx, gy, 0) * giga_press
        gp.label = f"giga_press_12000t_{idx}"
        parts.append(gp)

    # Overhead 100-ton Bridge Crane spanning Giga Press Foundry (Z = 11,400 .. 12,600)
    crane_girder_w = robot_amber(bd.Pos(56_500.0, 25_500.0, 11_900.0) * bd.Box(1_200.0, 40_000.0, 1_100.0))
    crane_girder_e = robot_amber(bd.Pos(59_500.0, 25_500.0, 11_900.0) * bd.Box(1_200.0, 40_000.0, 1_100.0))
    crane_trolley = structural_steel(bd.Pos(58_000.0, 21_000.0, 12_950.0) * bd.Box(4_400.0, 3_600.0, 950.0))
    crane_girder_w.label = "foundry_crane_girder_w"
    crane_girder_e.label = "foundry_crane_girder_e"
    crane_trolley.label = "foundry_crane_trolley_100t"
    parts.extend([crane_girder_w, crane_girder_e, crane_trolley])

    # ------------------------------------------------------------------
    # ZONE 2B: Universal Stamping & 30X Stainless Exoskeleton (Center)
    # ------------------------------------------------------------------
    stamp_line = build_stamping_and_exoskeleton_line()
    for idx, (sx, sy) in enumerate(
        ((44_000.0, 61_500.0), (75_000.0, 61_500.0), (44_000.0, 88_500.0), (75_000.0, 88_500.0)),
        start=1,
    ):
        sl = bd.Pos(sx, sy, 0) * stamp_line
        sl.label = f"stamping_exoskeleton_line_{idx}"
        parts.append(sl)

    # ------------------------------------------------------------------
    # ZONE 2C: 4680 Dry-Electrode ("Cybercell") & Structural Pack Hall
    # ------------------------------------------------------------------
    cell_line = build_dry_cathode_4680_line()
    for idx, (cx, cy) in enumerate(
        ((46_000.0, 114_000.0), (76_000.0, 114_000.0), (46_000.0, 136_000.0), (76_000.0, 136_000.0)),
        start=1,
    ):
        cl = bd.Pos(cx, cy, 0) * cell_line
        cl.label = f"dry_cathode_4680_line_{idx}"
        parts.append(cl)

    # ------------------------------------------------------------------
    # ZONE 3: Bypassable Panel Paint/PVD Pods, Vertical AS/RS & Cortex AI
    # ------------------------------------------------------------------
    paint_pod = build_panel_paint_pod()
    for idx, (px, py) in enumerate(
        ((104_000.0, 16_000.0), (126_000.0, 16_000.0), (104_000.0, 36_000.0), (126_000.0, 36_000.0)),
        start=1,
    ):
        pp = bd.Pos(px, py, 0) * paint_pod
        pp.label = f"panel_paint_pvd_pod_{idx}"
        parts.append(pp)

    asrs = build_asrs_matrix_rack()
    asrs_1 = bd.Pos(116_000.0, 91_000.0, 0) * asrs
    asrs_2 = bd.Pos(116_000.0, 111_000.0, 0) * asrs
    asrs_1.label, asrs_2.label = "asrs_giga_matrix_south", "asrs_giga_matrix_north"
    parts.extend([asrs_1, asrs_2])

    cortex = bd.Pos(116_000.0, 136_000.0, 0) * build_cortex_edge_room()
    cortex.label = "factory_cortex_edge_ai"
    parts.append(cortex)

    # ------------------------------------------------------------------
    # ZONE 4: 4-Lane Parallel Multi-Model "Unboxed" Assembly Matrix
    # ------------------------------------------------------------------
    lane_specs = [
        ("cybercab", 16_000.0),
        ("model_y", 48_000.0),
        ("model_s", 102_000.0),
        ("cybertruck", 134_000.0),
    ]
    for variant, ly in lane_specs:
        c1 = bd.Pos(156_000.0, ly, 0) * build_unboxed_assembly_cell(variant, "mating")
        c2 = bd.Pos(188_000.0, ly, 0) * build_unboxed_assembly_cell(variant, "finish")
        c1.label = f"unboxed_{variant}_stage1_mating"
        c2.label = f"unboxed_{variant}_stage2_finish"
        parts.extend([c1, c2])

    # Autonomous AMRs actively shuttling modules along the central spine highway (Y = 75,000)
    for idx, ax in enumerate((104_000.0, 134_000.0, 156_000.0, 180_000.0), start=1):
        a = bd.Pos(ax, 75_000.0, 0) * amr_proto
        a.label = f"spine_shuttle_amr_{idx}"
        parts.append(a)

    # ------------------------------------------------------------------
    # ZONE 5: Autonomous QA Metrology, Dyno & FSD Calibration Tunnels
    # ------------------------------------------------------------------
    qa_tunnel = build_qa_calibration_tunnel()
    vehicle_builders = {
        "cybercab": build_cybercab,
        "model_y": build_model_y,
        "model_s": build_model_s,
        "cybertruck": build_cybertruck,
    }
    for variant, ly in lane_specs:
        t = bd.Pos(221_000.0, ly, 0) * qa_tunnel
        t.label = f"qa_fsd_tunnel_{variant}"
        car = bd.Pos(221_000.0, ly, 45.0) * vehicle_builders[variant]()
        car.label = f"qa_vehicle_{variant}"
        parts.extend([t, car])

    return bd.Compound(children=parts, label="interior_manufacturing")


@memo
def _build_building_shell(cutaway=False):
    """Main Giga-Hall structural frame, architectural facade walls, and optional full solar roof."""
    parts = []
    h_col = HALL_CLEAR_Z if not cutaway else 4_800.0
    col_proto = structural_steel(bd.Box(COL_SIZE, COL_SIZE, h_col))

    # Perimeter structural columns along South (Y=350) & North (Y=149,650) every 24 m (11 columns each)
    xs = [i * COL_BAY_X for i in range(11)]
    for i, raw_x in enumerate(xs):
        cx = max(COL_SIZE / 2.0, min(HALL_LEN_X - COL_SIZE / 2.0, raw_x))
        for sy_pos, side in ((COL_SIZE / 2.0, "s"), (HALL_WID_Y - COL_SIZE / 2.0, "n")):
            c = bd.Pos(cx, sy_pos, h_col / 2.0) * col_proto
            c.label = f"col_perim_{side}_{i}"
            parts.append(c)

    # Perimeter end-wall columns along West (X=350) & East (X=239,650) at Y=30k, 60k, 90k, 120k
    for j, cy in enumerate((30_000.0, 60_000.0, 90_000.0, 120_000.0), start=1):
        for sx_pos, side in ((COL_SIZE / 2.0, "w"), (HALL_LEN_X - COL_SIZE / 2.0, "e")):
            c = bd.Pos(sx_pos, cy, h_col / 2.0) * col_proto
            c.label = f"col_end_{side}_{j}"
            parts.append(c)

    # Interior central spine columns along Y = 75,000 (only in full closed mode, or short stubs in cutaway)
    if not cutaway:
        for i in range(1, 10):
            cx = i * COL_BAY_X
            # Skip X = 120,000 if needed? No, Y=75,000 is completely clear across the entire factory!
            # Check spine shuttle AMRs: they sit at X=104k, 134k, 156k, 180k (none at multiples of 24k!)
            # Wait: 24k*5=120k, 24k*6=144k, 24k*7=168k, 24k*8=192k -> ALL clear every AMR!
            c = bd.Pos(cx, 75_000.0, h_col / 2.0) * col_proto
            c.label = f"col_spine_{i}"
            parts.append(c)

    # Exterior Architectural Facade Walls (cleanly segmented between perimeter columns)
    wall_h = HALL_CLEAR_Z + TRUSS_DEPTH + ROOF_DECK_THICK + PARAPET_HEIGHT if not cutaway else 3_400.0
    for i in range(10):
        x0 = max(COL_SIZE, i * COL_BAY_X + COL_SIZE / 2.0) + 10.0
        x1 = min(HALL_LEN_X - COL_SIZE, (i + 1) * COL_BAY_X - COL_SIZE / 2.0) - 10.0
        seg_len = x1 - x0
        xc = (x0 + x1) / 2.0
        if not cutaway:
            # Lower dark architectural plinth (Z = 0 .. 4,500) + upper crisp white cladding + ribbon glass
            for sy_pos, side in ((WALL_THICK / 2.0, "s"), (HALL_WID_Y - WALL_THICK / 2.0, "n")):
                base_w = wall_cladding_dark(bd.Pos(xc, sy_pos, 2_250.0) * bd.Box(seg_len, WALL_THICK, 4_500.0))
                glass_band = curtain_glass(bd.Pos(xc, sy_pos, 6_510.0) * bd.Box(seg_len, 80.0, 3_980.0))
                upper_w = wall_cladding_white(
                    bd.Pos(xc, sy_pos, 8_510.0 + (wall_h - 8_510.0) / 2.0)
                    * bd.Box(seg_len, WALL_THICK, wall_h - 8_510.0)
                )
                base_w.label = f"wall_base_{side}_{i}"
                glass_band.label = f"wall_glass_{side}_{i}"
                upper_w.label = f"wall_upper_{side}_{i}"
                parts.extend([base_w, glass_band, upper_w])
        else:
            # Cutaway mode: sleek low architectural curb wall on North & South so interior is 100% open
            for sy_pos, side in ((WALL_THICK / 2.0, "s"), (HALL_WID_Y - WALL_THICK / 2.0, "n")):
                curb = wall_cladding_white(bd.Pos(xc, sy_pos, 1_700.0) * bd.Box(seg_len, WALL_THICK, 3_400.0))
                curb.label = f"cutaway_curb_{side}_{i}"
                parts.append(curb)

    # Full-mode East & West End Facades (with wide open portal cutouts for Semi docks & FSD Drive-Off!)
    if not cutaway:
        # Upper facade fascia above portals (Z = 6,200 .. wall_h) across West and East walls
        upper_h = wall_h - 6_200.0
        for sx_pos, side in ((WALL_THICK / 2.0, "w"), (HALL_LEN_X - WALL_THICK / 2.0, "e")):
            # Segment cleanly between end-wall columns Y = [0, 30k, 60k, 90k, 120k, 150k]
            ys = [0.0, 30_000.0, 60_000.0, 90_000.0, 120_000.0, 150_000.0]
            for j in range(5):
                y0 = max(COL_SIZE, ys[j] + COL_SIZE / 2.0) + 10.0
                y1 = min(HALL_WID_Y - COL_SIZE, ys[j + 1] - COL_SIZE / 2.0) - 10.0
                seg_w = y1 - y0
                yc = (y0 + y1) / 2.0
                fascia = wall_cladding_white(
                    bd.Pos(sx_pos, yc, 6_200.0 + upper_h / 2.0) * bd.Box(WALL_THICK, seg_w, upper_h)
                )
                fascia.label = f"end_fascia_{side}_{j}"
                parts.append(fascia)

        # Iconic Tesla Red Perimeter Roofline Accent Band on all 4 facades (outside wall plane by 30 mm)
        band_z = wall_h - 520.0
        band_s = tesla_red(bd.Pos(HALL_LEN_X / 2.0, -40.0, band_z) * bd.Box(HALL_LEN_X, 60.0, 480.0))
        band_n = tesla_red(bd.Pos(HALL_LEN_X / 2.0, HALL_WID_Y + 40.0, band_z) * bd.Box(HALL_LEN_X, 60.0, 480.0))
        band_e = tesla_red(bd.Pos(HALL_LEN_X + 40.0, HALL_WID_Y / 2.0, band_z) * bd.Box(60.0, HALL_WID_Y, 480.0))
        band_w = tesla_red(bd.Pos(-40.0, HALL_WID_Y / 2.0, band_z) * bd.Box(60.0, HALL_WID_Y, 480.0))
        band_s.label, band_n.label = "tesla_fascia_stripe_s", "tesla_fascia_stripe_n"
        band_e.label, band_w.label = "tesla_fascia_stripe_e", "tesla_fascia_stripe_w"
        parts.extend([band_s, band_n, band_e, band_w])

        # Structural Steel Roof Trusses (Z = 16,010 .. 17,790) spanning cleanly inside walls
        truss_proto = structural_steel(bd.Box(520.0, HALL_WID_Y - 2 * COL_SIZE - 40.0, TRUSS_DEPTH - 20.0))
        for i in range(1, 10):
            t = bd.Pos(i * COL_BAY_X, HALL_WID_Y / 2.0, HALL_CLEAR_Z + TRUSS_DEPTH / 2.0) * truss_proto
            t.label = f"roof_truss_{i}"
            parts.append(t)

        # Insulated Composite Roof Deck (Z = 17,805 .. 18,100) cleanly inside perimeter parapet walls
        deck = wall_cladding_white(
            bd.Pos(HALL_LEN_X / 2.0, HALL_WID_Y / 2.0, HALL_CLEAR_Z + TRUSS_DEPTH + ROOF_DECK_THICK / 2.0)
            * bd.Box(HALL_LEN_X - 2 * WALL_THICK - 60.0, HALL_WID_Y - 2 * WALL_THICK - 60.0, ROOF_DECK_THICK - 10.0)
        )
        deck.label = "insulated_roof_deck"
        parts.append(deck)

        # ------------------------------------------------------------------
        # FULL ROOFTOP MONOCRYSTALLINE SOLAR PV ARRAY (36,000 m^2 -> ~6.6 MWdc)
        # 8 longitudinal solar array blocks x 6 transverse rows with maintenance catwalks!
        # ------------------------------------------------------------------
        blk_len = 25_600.0
        blk_wid = 19_500.0
        pv_frame_proto = aluminum_frame(bd.Box(blk_len, blk_wid, 160.0))
        pv_glass_proto = solar_cell_glass(bd.Box(blk_len - 500.0, blk_wid - 500.0, 55.0))
        z_frame = ROOF_TOP_Z + 90.0
        z_glass = ROOF_TOP_Z + 205.0
        for ix in range(8):
            bx = 18_500.0 + ix * 29_000.0
            for iy in range(6):
                by = 15_000.0 + iy * 24_000.0
                fr = bd.Pos(bx, by, z_frame) * pv_frame_proto
                gl = bd.Pos(bx, by, z_glass) * pv_glass_proto
                fr.label = f"roof_pv_frame_{ix}_{iy}"
                gl.label = f"roof_pv_array_{ix}_{iy}"
                parts.extend([fr, gl])

    return bd.Compound(children=parts, label="building_shell" if not cutaway else "building_shell_cutaway")


@memo
def _build_exterior_campus():
    """South Megablock Energy Campus (20 Megablocks = 400 MWh AC + Substation/Chillers),
    West Autonomous Tesla Semi Docks, East FSD Outbound Lot + Solar Carports, North Solar Farm.
    """
    parts = []

    # ------------------------------------------------------------------
    # SOUTH ENERGY CAMPUS: 20 Tesla Megablocks (80x Megapack 3 = 400 MWh AC!)
    # ------------------------------------------------------------------
    megablock_proto = build_megablock()
    for ix, mx in enumerate((16_000.0, 43_000.0, 70_000.0, 97_000.0, 124_000.0)):
        for iy, my in enumerate((-18_000.0, -34_000.0, -50_000.0, -66_000.0)):
            mb = bd.Pos(mx, my, 0) * megablock_proto
            mb.label = f"megablock_r{iy}_c{ix}"
            parts.append(mb)

    # MV 34.5 kV Collector Busbar Spine running East from Megablock Yard to Substation (Y = -42,000)
    bus_trench = structural_steel(bd.Pos(74_000.0, -42_000.0, 40.0) * bd.Box(136_000.0, 2_200.0, 80.0))
    bus_trench.label = "campus_34kv_collector_bus"
    parts.append(bus_trench)

    # HV/MV Grid-Forming Substation & Closed-Loop Chiller Plant (X = 155..233 m, Y = -69..-17 m)
    substation = bd.Pos(194_000.0, -43_000.0, 0) * build_hv_substation_and_chillers()
    substation.label = "campus_hv_substation_and_chillers"
    parts.append(substation)

    # ------------------------------------------------------------------
    # WEST INBOUND RECEIVING: 4 Autonomous Tesla Semi Rigs Docked at Portals
    # ------------------------------------------------------------------
    semi_proto = build_tesla_semi_rig()
    for idx, sy in enumerate((15_000.0, 61_000.0, 89_000.0, 135_000.0), start=1):
        # Rotated 180 deg so trailer backs cleanly up to X = -800 mm outside west wall
        s = bd.Pos(-16_600.0, sy, 0) * (bd.Rot(0, 0, 180) * semi_proto)
        s.label = f"inbound_tesla_semi_{idx}"
        parts.append(s)

    # ------------------------------------------------------------------
    # EAST OUTBOUND FSD DRIVE-OFF LOT, V4 SUPERCHARGERS & SOLAR CARPORTS
    # ------------------------------------------------------------------
    sc_strip = build_v4_supercharger_strip(8)
    sc_s = bd.Pos(258_000.0, 36_000.0, 0) * sc_strip
    sc_n = bd.Pos(258_000.0, 114_000.0, 0) * sc_strip
    sc_s.label, sc_n.label = "outbound_supercharger_south", "outbound_supercharger_north"
    parts.extend([sc_s, sc_n])

    # Vehicles autonomously driving out of East FSD portals (X = 247,500) onto test strip!
    c_cab = build_cybercab()
    m_y = build_model_y()
    m_s = build_model_s()
    c_trk = build_cybertruck()

    drive_offs = [
        ("fsd_exit_cybercab", c_cab, 248_000.0, 16_000.0),
        ("fsd_exit_model_y", m_y, 248_000.0, 48_000.0),
        ("fsd_exit_model_s", m_s, 248_000.0, 102_000.0),
        ("fsd_exit_cybertruck", c_trk, 248_000.0, 134_000.0),
    ]
    for cname, proto, cx, cy in drive_offs:
        v = bd.Pos(cx, cy, 0) * proto
        v.label = cname
        parts.append(v)

    # 6 Elevated Bifacial Solar Carport Canopies shading autonomously self-parked delivery fleet!
    canopy_proto = build_solar_carport_canopy(length_x=48_000.0, width_y=16_500.0)
    carport_ys = [18_000.0, 41_000.0, 64_000.0, 86_000.0, 109_000.0, 132_000.0]
    fleet_by_canopy = [c_cab, c_cab, m_y, m_y, m_s, c_trk]

    for row_idx, (cy, v_proto) in enumerate(zip(carport_ys, fleet_by_canopy)):
        canopy = bd.Pos(310_000.0, cy, 0) * canopy_proto
        canopy.label = f"outbound_solar_canopy_{row_idx + 1}"
        parts.append(canopy)
        # Park 2 neat rows of 6 autonomously parked Tesla vehicles underneath each solar canopy
        # (centered at Y = cy +/- 4,600 mm -> clears central support columns by >3.3 m!)
        for side_i, dy in enumerate((-4_600.0, 4_600.0)):
            for slot in range(6):
                vx = 290_500.0 + slot * 7_800.0
                car = bd.Pos(vx, cy + dy, 0) * v_proto
                car.label = f"staged_vehicle_r{row_idx}_{side_i}_{slot}"
                parts.append(car)

    # ------------------------------------------------------------------
    # NORTH GROUND-MOUNT SOLAR FARM GATEWAY (4 rows x 5 tracker strings)
    # ------------------------------------------------------------------
    tracker_proto = build_ground_solar_tracker_row(length_x=60_000.0, width_y=4_600.0)
    for ix in range(5):
        tx = 32_000.0 + ix * 68_000.0
        for iy in range(4):
            ty = 163_000.0 + iy * 11_000.0
            tr = bd.Pos(tx, ty, 0) * tracker_proto
            tr.label = f"north_solar_tracker_r{iy}_c{ix}"
            parts.append(tr)

    return bd.Compound(children=parts, label="exterior_campus")


@model
def tesla_autonomous_factory():
    """Complete 1:1 Gigafactory Gen-5 Autonomous Campus (Full Rooftop Solar + Exterior + Interior)."""
    return bd.Compound(
        children=[
            _build_site_and_slabs(),
            _build_interior_manufacturing(),
            _build_building_shell(cutaway=False),
            _build_exterior_campus(),
        ],
        label="tesla_autonomous_factory",
    )


@model
def tesla_factory_cutaway():
    """Open-Roof Interior Cutaway of the Complete Gigafactory Gen-5 Autonomous Campus."""
    return bd.Compound(
        children=[
            _build_site_and_slabs(),
            _build_interior_manufacturing(),
            _build_building_shell(cutaway=True),
            _build_exterior_campus(),
        ],
        label="tesla_factory_cutaway",
    )


if __name__ == "__main__":
    tesla_autonomous_factory()
    tesla_factory_cutaway()
