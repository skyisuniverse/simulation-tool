"""Next-generation autonomous Tesla manufacturing equipment & Unboxed assembly cells.

All machines sit cleanly on Z = 0 with zero internal part overlap.
"""

import build123d as bd
from cad import model
from cad.build123d import memo

from lib.dims import AMR_HEIGHT
from lib.materials import (
    aluminum_frame,
    battery_pack_slate,
    chrome_tiebar,
    concrete_slab,
    cortex_server_black,
    curtain_glass,
    dry_cell_silver,
    furnace_orange,
    giga_press_body,
    gigacasting_raw_alu,
    led_cyan,
    model_y_red,
    optimus_joint_black,
    robot_amber,
    robot_tesla_red,
    safety_lane_paint,
    structural_steel,
    tesla_red,
    wall_cladding_dark,
    wall_cladding_white,
)
from robots import build_heavy_robot_arm, build_optimus_charge_dock, build_optimus_gen3, build_unboxed_amr
from vehicles import (
    build_cybercab,
    build_cybertruck,
    build_model_s,
    build_model_y,
    build_unboxed_subassembly,
)


@memo
def build_giga_press_cell():
    """12,000-ton Giga Press Mega-Casting Cell (~21 m x 10.5 m x 6.8 m, centered on X=0, Y=0, Z>=0).

    Includes heavy bedplate, 3 giant platens, 4 chrome tie-bars, shot-sleeve injection unit,
    electric induction aluminum melting furnace, and dedicated extraction 6-axis robot.
    """
    parts = []

    # Heavy steel bedplate Z = 0 .. 700
    bed = structural_steel(bd.Pos(0, 0, 350.0) * bd.Box(18_500.0, 5_400.0, 700.0))
    bed.label = "press_bedplate"

    # Stationary Rear Toggle Platen (X = -6,400), Moving Platen (X = -600), Fixed Die Platen (X = +3,000)
    platen_specs = [
        ("platen_rear_toggle", -6_400.0, 1_500.0, 4_600.0, 5_200.0),
        ("platen_moving", -800.0, 1_300.0, 4_400.0, 4_900.0),
        ("platen_fixed_die", 3_100.0, 1_600.0, 4_600.0, 5_200.0),
    ]
    for pname, px, p_len, p_wid, p_hgt in platen_specs:
        p = giga_press_body(bd.Pos(px, 0, 705.0 + p_hgt / 2.0) * bd.Box(p_len, p_wid, p_hgt))
        p.label = pname
        parts.append(p)

    # Die halves mounted between moving & fixed platens (cleanly gapped in open cycle)
    die_a = gigacasting_raw_alu(bd.Pos(350.0, 0, 3_150.0) * bd.Box(920.0, 2_700.0, 2_600.0))
    die_a.label = "die_half_moving"
    die_b = gigacasting_raw_alu(bd.Pos(1_840.0, 0, 3_150.0) * bd.Box(920.0, 2_700.0, 2_600.0))
    die_b.label = "die_half_fixed"

    # 4 massive chrome tie-bars spanning between platens (cleanly segmented so zero platen overlap)
    tie_spans = [(-5_640.0, -1_460.0, "a"), (-140.0, 2_290.0, "b")]
    for sy, yname in ((1.0, "n"), (-1.0, "s")):
        for tz, zname in ((1_450.0, "bot"), (5_050.0, "top")):
            for x0, x1, seg in tie_spans:
                span = x1 - x0
                bar = chrome_tiebar(
                    bd.Pos((x0 + x1) / 2.0, sy * 1_850.0, tz) * (bd.Rot(0, 90, 0) * bd.Cylinder(235.0, span))
                )
                bar.label = f"tiebar_{yname}_{zname}_{seg}"
                parts.append(bar)

    # Toggle clamping hydraulic cylinder behind rear platen
    clamp_cyl = robot_tesla_red(
        bd.Pos(-8_150.0, 0, 3_150.0) * (bd.Rot(0, 90, 0) * bd.Cylinder(680.0, 1_900.0))
    )
    clamp_cyl.label = "clamp_cylinder"

    # Shot-sleeve injection unit & accumulator cabinet (+X end, X = +3,920 .. +7,420)
    shot_sleeve = chrome_tiebar(
        bd.Pos(5_680.0, 0, 2_400.0) * (bd.Rot(0, 90, 0) * bd.Cylinder(380.0, 3_500.0))
    )
    shot_sleeve.label = "shot_injection_cylinder"

    accum_tank = tesla_red(bd.Pos(8_250.0, 0, 2_900.0) * bd.Cylinder(620.0, 4_200.0))
    accum_tank.label = "hydraulic_accumulator"

    # Electric Induction Aluminum Melting & Holding Furnace beside shot-sleeve (Y = +4,800)
    furnace = furnace_orange(bd.Pos(5_600.0, 4_600.0, 2_250.0) * bd.Box(4_400.0, 3_400.0, 4_500.0))
    furnace.label = "electric_induction_furnace"

    hood = wall_cladding_dark(bd.Pos(5_600.0, 4_600.0, 5_650.0) * bd.Box(3_800.0, 2_800.0, 2_200.0))
    hood.label = "furnace_fume_hood"

    # Dedicated heavy extraction robot arm facing die opening from South side (Y = -4,600)
    ext_arm = bd.Pos(1_050.0, -4_650.0, 0) * (bd.Rot(0, 0, 90) * build_heavy_robot_arm("gripper", "amber"))
    ext_arm.label = "casting_extraction_robot"

    parts.extend([bed, die_a, die_b, clamp_cyl, shot_sleeve, accum_tank, furnace, hood, ext_arm])
    return bd.Compound(children=parts, label="giga_press_cell")


@memo
def build_stamping_and_exoskeleton_line():
    """Universal Servo Stamping + Cybertruck 30X Stainless Air-Bending Cell (~20 m x 9 m x 7.4 m)."""
    parts = []

    # Steel Coil Feeder / Decoiler at X = -8,400
    decoiler_base = structural_steel(bd.Pos(-8_400.0, 0, 900.0) * bd.Box(2_600.0, 3_400.0, 1_800.0))
    decoiler_base.label = "decoiler_stand"
    coil = chrome_tiebar(bd.Pos(-8_400.0, 0, 2_850.0) * (bd.Rot(90, 0, 0) * bd.Cylinder(980.0, 2_200.0)))
    coil.label = "stainless_30x_coil"

    # Main 4-Column Servo Stamping Press (X = -4,200 .. +2,200)
    bolster = structural_steel(bd.Pos(-1_000.0, 0, 750.0) * bd.Box(6_400.0, 4_800.0, 1_500.0))
    bolster.label = "press_bolster"

    crown = wall_cladding_white(bd.Pos(-1_000.0, 0, 6_450.0) * bd.Box(6_400.0, 4_800.0, 1_900.0))
    crown.label = "press_servo_crown"

    crown_stripe = tesla_red(bd.Pos(-1_000.0, -2_420.0, 6_450.0) * bd.Box(5_800.0, 30.0, 320.0))
    crown_stripe.label = "press_branding_stripe"

    for sx, xname in ((-1.0, "w"), (1.0, "e")):
        for sy, yname in ((-1.0, "s"), (1.0, "n")):
            col = giga_press_body(
                bd.Pos(-1_000.0 + sx * 2_650.0, sy * 1_950.0, 3_500.0) * bd.Box(780.0, 780.0, 3_980.0)
            )
            col.label = f"press_column_{xname}{yname}"
            parts.append(col)

    ram = robot_tesla_red(bd.Pos(-1_000.0, 0, 4_450.0) * bd.Box(4_200.0, 2_800.0, 1_450.0))
    ram.label = "press_servo_ram"

    # CNC Air-Bending & Laser-Blanking Table for Cybertruck 30X Exoskeleton Panels (X = +3,800 .. +9,600)
    bend_table = structural_steel(bd.Pos(6_700.0, 0, 550.0) * bd.Box(5_600.0, 3_800.0, 1_100.0))
    bend_table.label = "air_bending_table"

    bend_beam = giga_press_body(bd.Pos(6_700.0, 0, 2_400.0) * bd.Box(5_400.0, 750.0, 1_650.0))
    bend_beam.label = "air_bending_beam"

    # 2 Transfer robots flanking the exit (Y = +/- 4,300 clears air_bending_beam cleanly)
    r_south = bd.Pos(6_700.0, -4_300.0, 0) * (bd.Rot(0, 0, 90) * build_heavy_robot_arm("gripper", "red"))
    r_south.label = "panel_transfer_robot_s"
    r_north = bd.Pos(6_700.0, 4_300.0, 0) * (bd.Rot(0, 0, -90) * build_heavy_robot_arm("gripper", "red"))
    r_north.label = "panel_transfer_robot_n"

    parts.extend([decoiler_base, coil, bolster, crown, crown_stripe, ram, bend_table, bend_beam, r_south, r_north])
    return bd.Compound(children=parts, label="stamping_exoskeleton_line")


@memo
def build_dry_cathode_4680_line():
    """Compact 4680 Dry-Electrode ('Cybercell') & Structural Pack Line (~24 m x 11 m x 5.2 m).

    Zero wet-slurry NMP drying ovens: dry powder mixing silos -> high-pressure calendering mills
    -> laser cell winding enclosures -> structural battery pack potting & Optimus cell-kitting bay.
    """
    parts = []

    # 3 Stainless Dry-Cathode & Anode Powder Silos (X = -10,000)
    for idx, sy in enumerate((-2_600.0, 0.0, 2_600.0), start=1):
        silo = dry_cell_silver(bd.Pos(-10_000.0, sy, 2_550.0) * bd.Cylinder(920.0, 5_100.0))
        silo.label = f"dry_powder_silo_{idx}"
        parts.append(silo)

    # Dry-Electrode Fibrillation & High-Pressure Roll-to-Roll Calendering Mill (X = -7,500 .. -1,500)
    cal_base = structural_steel(bd.Pos(-4_500.0, 0, 450.0) * bd.Box(5_800.0, 4_200.0, 900.0))
    cal_base.label = "calender_mill_base"
    for idx, cx in enumerate((-6_400.0, -4_500.0, -2_600.0), start=1):
        frame_l = wall_cladding_white(bd.Pos(cx, 1_750.0, 2_150.0) * bd.Box(780.0, 520.0, 2_480.0))
        frame_r = wall_cladding_white(bd.Pos(cx, -1_750.0, 2_150.0) * bd.Box(780.0, 520.0, 2_480.0))
        roll_bot = chrome_tiebar(bd.Pos(cx, 0, 1_550.0) * (bd.Rot(90, 0, 0) * bd.Cylinder(380.0, 2_900.0)))
        roll_top = chrome_tiebar(bd.Pos(cx, 0, 2_380.0) * (bd.Rot(90, 0, 0) * bd.Cylinder(380.0, 2_900.0)))
        frame_l.label = f"calender_stand_{idx}_l"
        frame_r.label = f"calender_stand_{idx}_r"
        roll_bot.label = f"calender_roller_{idx}_bot"
        roll_top.label = f"calender_roller_{idx}_top"
        parts.extend([frame_l, frame_r, roll_bot, roll_top])

    # High-Speed 4680 Jelly-Roll Winder & Laser Tab-Welding Cleanroom Hood (X = +200 .. +6,400)
    winder_base = wall_cladding_white(bd.Pos(3_300.0, 0, 750.0) * bd.Box(6_000.0, 4_400.0, 1_500.0))
    winder_base.label = "cell_winder_base"
    winder_hood = curtain_glass(bd.Pos(3_300.0, 0, 2_450.0) * bd.Box(5_800.0, 4_200.0, 1_880.0))
    winder_hood.label = "cell_winder_cleanroom_hood"
    winder_top = wall_cladding_dark(bd.Pos(3_300.0, 0, 3_620.0) * bd.Box(6_000.0, 4_400.0, 440.0))
    winder_top.label = "cell_winder_hepa_plenum"

    # Structural Pack Potting Table & Optimus Gen 3 Kitting Station (X = +8,000 .. +11,800)
    pack_table = structural_steel(bd.Pos(9_900.0, 0, 420.0) * bd.Box(3_600.0, 2_200.0, 840.0))
    pack_table.label = "structural_pack_table"
    pack_wip = battery_pack_slate(bd.Pos(9_900.0, 0, 925.0) * bd.Box(2_850.0, 1_550.0, 160.0))
    pack_wip.label = "structural_pack_4680_wip"

    # 2 Optimus Gen 3 Humanoids performing 4680 cell-tray kitting & BMS busbar checks
    opt_s = bd.Pos(9_900.0, -1_750.0, 0) * (bd.Rot(0, 0, 90) * build_optimus_gen3("working"))
    opt_s.label = "optimus_cell_kitter_s"
    opt_n = bd.Pos(9_900.0, 1_750.0, 0) * (bd.Rot(0, 0, -90) * build_optimus_gen3("working"))
    opt_n.label = "optimus_cell_kitter_n"

    parts.extend([cal_base, winder_base, winder_hood, winder_top, pack_table, pack_wip, opt_s, opt_n])
    return bd.Compound(children=parts, label="dry_cathode_4680_line")


@memo
def build_panel_paint_pod():
    """Compact Modular Panel-Only Paint / PVD Coating Pod (~14 m x 6.5 m x 4.8 m).

    Paints only discrete exterior body panels (Model Y, Model S, Cybercab PVD), cutting
    thermal energy by 65% and allowing bare stainless Cybertruck panels to bypass completely.
    """
    parts = []
    # Side walls (open pass-through along X)
    for sy, side in ((1.0, "n"), (-1.0, "s")):
        wall = wall_cladding_white(bd.Pos(0, sy * 2_950.0, 1_850.0) * bd.Box(13_600.0, 420.0, 3_700.0))
        wall.label = f"paint_pod_wall_{side}"
        win = curtain_glass(bd.Pos(0, sy * 3_180.0, 2_000.0) * bd.Box(9_200.0, 30.0, 1_650.0))
        win.label = f"paint_pod_window_{side}"
        parts.extend([wall, win])

    # Overhead HEPA downdraft & electric IR curing plenum Z = 3,710 .. 4,800
    plenum = wall_cladding_dark(bd.Pos(0, 0, 4_255.0) * bd.Box(13_800.0, 6_400.0, 1_090.0))
    plenum.label = "paint_pod_hepa_plenum"

    # Tesla Red accent header strips front & back
    for sx, end in ((-1.0, "in"), (1.0, "out")):
        hdr = tesla_red(bd.Pos(sx * 6_915.0, 0, 4_255.0) * bd.Box(25.0, 6_000.0, 240.0))
        hdr.label = f"paint_pod_header_{end}"
        parts.append(hdr)

    # Interior floor track & panel rack
    track = structural_steel(bd.Pos(0, 0, 45.0) * bd.Box(13_400.0, 1_800.0, 90.0))
    track.label = "paint_panel_conveyor"
    panel = model_y_red(bd.Pos(0, 0, 1_450.0) * bd.Box(3_800.0, 140.0, 1_450.0))
    panel.label = "painted_body_side_panel"

    parts.extend([plenum, track, panel])
    return bd.Compound(children=parts, label="panel_paint_pod")


@memo
def build_asrs_matrix_rack():
    """High-Density Vertical AS/RS ('Giga-Matrix') Multi-Model Buffer Cube (~28 m x 14 m x 12.6 m).

    Stores pre-assembled structural battery packs, front/rear castings, seat cockpits, and body panels
    to feed any mix of Cybercab, Model Y, Model S, and Cybertruck in batch-size-of-1.
    """
    parts = []
    # Two parallel 5-tier rack banks flanking a central autonomous stacker aisle (Y = -4,400 and +4,400)
    upright_proto = structural_steel(bd.Box(260.0, 260.0, 12_400.0))
    beam_proto = robot_amber(bd.Box(27_400.0, 180.0, 220.0))
    tote_pack = battery_pack_slate(bd.Box(2_800.0, 2_200.0, 480.0))
    tote_cast = gigacasting_raw_alu(bd.Box(2_600.0, 2_100.0, 720.0))

    for sy, bank in ((-1.0, "south"), (1.0, "north")):
        yc = sy * 4_500.0
        # 8 pairs of vertical uprights along X = -13,500 .. +13,500
        for ix in range(8):
            ux = -13_500.0 + ix * (27_000.0 / 7.0)
            for dy, dname in ((-1_350.0, "in"), (1_350.0, "out")):
                u = bd.Pos(ux, yc + dy, 6_200.0) * upright_proto
                u.label = f"rack_upright_{bank}_{ix}_{dname}"
                parts.append(u)

        # 5 horizontal shelf rails & stored module totes
        for tier in range(5):
            tz = 1_800.0 + tier * 2_250.0
            for dy, dname in ((-1_100.0, "in"), (1_100.0, "out")):
                b = bd.Pos(0, yc + dy, tz) * beam_proto
                b.label = f"rack_beam_{bank}_t{tier}_{dname}"
                parts.append(b)
            # Populate alternating modules along the tier (6 bays)
            for bx in range(6):
                tx = -11_250.0 + bx * 4_500.0
                if (bx + tier) % 2 == 0:
                    m = bd.Pos(tx, yc, tz + 360.0) * tote_pack
                    m.label = f"stored_pack_{bank}_t{tier}_{bx}"
                else:
                    m = bd.Pos(tx, yc, tz + 480.0) * tote_cast
                    m.label = f"stored_casting_{bank}_t{tier}_{bx}"
                parts.append(m)

    # Central high-speed autonomous stacker crane mast in aisle Y = 0
    rail = structural_steel(bd.Pos(0, 0, 75.0) * bd.Box(27_600.0, 900.0, 150.0))
    rail.label = "asrs_crane_floor_rail"
    mast = tesla_red(bd.Pos(-2_400.0, 0, 6_250.0) * bd.Box(550.0, 550.0, 12_150.0))
    mast.label = "asrs_stacker_mast"
    carriage = aluminum_frame(bd.Pos(-2_400.0, 0, 5_600.0) * bd.Box(1_800.0, 2_100.0, 360.0))
    carriage.label = "asrs_shuttle_carriage"
    # Avoid overlap between mast and carriage by splitting carriage cleanly beside mast or placing ahead
    carriage = aluminum_frame(bd.Pos(-1_180.0, 0, 5_600.0) * bd.Box(1_800.0, 2_100.0, 360.0))
    carriage.label = "asrs_shuttle_carriage"

    parts.extend([rail, mast, carriage])
    return bd.Compound(children=parts, label="asrs_matrix_rack")


@memo
def build_cortex_edge_room():
    """Factory Cortex Edge AI Compute Core & Optimus Maintenance Hub (~18 m x 10 m x 4.5 m)."""
    parts = []
    # Raised cooling plenum floor Z = 0 .. 300
    floor = structural_steel(bd.Pos(0, 0, 150.0) * bd.Box(18_000.0, 10_000.0, 300.0))
    floor.label = "cortex_raised_floor"

    # 2 rows of 6 liquid-cooled AI inference server racks (X = -6,500 .. +6,500, Y = +/- 2,400)
    rack_proto = cortex_server_black(bd.Box(1_200.0, 1_100.0, 2_600.0))
    led_proto = led_cyan(bd.Box(900.0, 16.0, 42.0))
    for sy, row in ((-1.0, "s"), (1.0, "n")):
        for idx in range(6):
            rx = -6_250.0 + idx * 2_500.0
            r = bd.Pos(rx, sy * 2_300.0, 305.0 + 1_300.0) * rack_proto
            r.label = f"cortex_rack_{row}_{idx}"
            l = bd.Pos(rx, sy * 1_735.0, 2_550.0) * led_proto
            l.label = f"cortex_led_{row}_{idx}"
            parts.extend([r, l])

    # Overhead liquid-cooling manifold headers Z = 3,250
    for sy, row in ((-1.0, "s"), (1.0, "n")):
        pipe = aluminum_frame(bd.Pos(0, sy * 2_300.0, 3_350.0) * (bd.Rot(0, 90, 0) * bd.Cylinder(140.0, 15_500.0)))
        pipe.label = f"cortex_cooling_header_{row}"
        parts.append(pipe)

    # Glazed perimeter curtain enclosure on South & West/East ends (open top for cutaway visibility)
    south_glass = curtain_glass(bd.Pos(0, -4_880.0, 2_250.0) * bd.Box(17_600.0, 60.0, 3_880.0))
    south_glass.label = "cortex_glass_wall_s"

    # Optimus charging dock right beside Cortex compute racks
    dock = bd.Pos(7_800.0, 0, 305.0) * (bd.Rot(0, 0, 180) * build_optimus_charge_dock())
    dock.label = "cortex_optimus_dock"

    parts.extend([floor, south_glass, dock])
    return bd.Compound(children=parts, label="cortex_edge_room")


@memo
def build_unboxed_assembly_cell(variant="model_y", stage="mating"):
    """Multi-Model Reconfigurable 'Unboxed' Parallel Assembly Giga-Cell (16 m x 12 m x 6.0 m).

    Identical cell hardware dynamically builds Cybercab, Model Y, Model S, or Cybertruck via:
    - 1 Universal Unboxed AMR Carrier docked centrally on precision datum locks
    - 4 Heavy 6-Axis Industrial Arms (heavy megacasting, body-side & roof-glass mating + laser welding)
    - 2 Optimus Gen 3 Humanoids (dexterous 48V harness routing, interior trim, micro-fasteners)
    - 1 Quick-Swap EOAT Tool Magazine + Overhead Vision-Metrology Portal Gantry
    """
    parts = []

    # Cell floor boundary marking frame (thin 18 mm painted perimeter strips on Z = 0..18)
    strip_s = safety_lane_paint(bd.Pos(0, -5_850.0, 9.0) * bd.Box(15_800.0, 220.0, 18.0))
    strip_n = safety_lane_paint(bd.Pos(0, 5_850.0, 9.0) * bd.Box(15_800.0, 220.0, 18.0))
    strip_s.label, strip_n.label = "cell_lane_stripe_s", "cell_lane_stripe_n"
    parts.extend([strip_s, strip_n])

    # Overhead Steel Portal Gantry Frame (4 corner columns + 2 overhead longitudinal rails + metrology arch)
    col_proto = structural_steel(bd.Box(380.0, 380.0, 5_600.0))
    for sx, xname in ((-1.0, "w"), (1.0, "e")):
        for sy, yname in ((-1.0, "s"), (1.0, "n")):
            c = bd.Pos(sx * 7_400.0, sy * 5_200.0, 2_800.0) * col_proto
            c.label = f"gantry_col_{xname}{yname}"
            parts.append(c)

    # Overhead longitudinal beams Z = 5,610 .. 5,990
    for sy, yname in ((-1.0, "s"), (1.0, "n")):
        beam = structural_steel(bd.Pos(0, sy * 5_200.0, 5_800.0) * bd.Box(15_200.0, 360.0, 380.0))
        beam.label = f"gantry_rail_{yname}"
        parts.append(beam)

    # Cross portal bridges with cyan 3D laser-vision QA sensor strip at X = -7,400, 0, +7,400
    for bx, bname in ((-7_400.0, "in"), (0.0, "mid"), (7_400.0, "out")):
        cross = structural_steel(bd.Pos(bx, 0, 5_800.0) * bd.Box(360.0, 10_020.0, 360.0))
        cross.label = f"gantry_cross_{bname}"
        parts.append(cross)

    vision_bar = led_cyan(bd.Pos(0, 0, 5_590.0) * bd.Box(240.0, 4_200.0, 40.0))
    vision_bar.label = "vision_metrology_scanner"
    parts.append(vision_bar)

    # Central Universal Unboxed AMR Carrier (Z = 0 .. 500)
    amr = build_unboxed_amr()
    amr.label = "cell_amr_carrier"
    parts.append(amr)

    # Vehicle payload sitting cleanly on top of AMR lift pucks (Z = 505 mm)
    if stage == "mating":
        payload = bd.Pos(0, 0, AMR_HEIGHT + 85.0) * build_unboxed_subassembly(variant)
        payload.label = f"wip_unboxed_{variant}"
    else:
        builders = {
            "cybercab": build_cybercab,
            "model_y": build_model_y,
            "model_s": build_model_s,
            "cybertruck": build_cybertruck,
        }
        payload = bd.Pos(0, 0, AMR_HEIGHT + 85.0) * builders[variant]()
        payload.label = f"wip_finished_{variant}"
    parts.append(payload)

    # 4 Heavy 6-Axis Industrial Arms at the 4 corners, angled cleanly inward without hitting vehicle
    arm_placements = [
        ("arm_sw_gripper", -3_600.0, -4_200.0, 62.0, "gripper", "red"),
        ("arm_se_laser", 3_600.0, -4_200.0, 118.0, "laser", "amber"),
        ("arm_nw_gripper", -3_600.0, 4_200.0, -62.0, "gripper", "red"),
        ("arm_ne_laser", 3_600.0, 4_200.0, -118.0, "laser", "amber"),
    ]
    for aname, ax, ay, yaw, tool, col in arm_placements:
        a = bd.Pos(ax, ay, 0) * (bd.Rot(0, 0, yaw) * build_heavy_robot_arm(tool, col))
        a.label = aname
        parts.append(a)

    # 2 Optimus Gen 3 Humanoids performing dexterous cabin/harness mating at mid-cell (X = 0, Y = +/- 2,150)
    opt_s = bd.Pos(150.0, -2_100.0, 0) * (bd.Rot(0, 0, 90) * build_optimus_gen3("working"))
    opt_s.label = "optimus_trim_south"
    opt_n = bd.Pos(-150.0, 2_100.0, 0) * (bd.Rot(0, 0, -90) * build_optimus_gen3("working"))
    opt_n.label = "optimus_trim_north"
    parts.extend([opt_s, opt_n])

    # Quick-Swap EOAT Tool Magazine Rack at (-6,400, -3,200) for rapid multi-model changeover
    rack = structural_steel(bd.Pos(-6_400.0, -3_200.0, 900.0) * bd.Box(800.0, 2_200.0, 1_800.0))
    rack.label = "eoat_tool_magazine"
    spare_tool = aluminum_frame(bd.Pos(-5_880.0, -3_200.0, 1_250.0) * bd.Box(160.0, 1_650.0, 220.0))
    spare_tool.label = "spare_eoat_gripper"
    parts.extend([rack, spare_tool])

    return bd.Compound(children=parts, label=f"unboxed_cell_{variant}_{stage}")


@memo
def build_qa_calibration_tunnel():
    """Autonomous End-of-Line Laser Metrology, Roller Dyno & FSD Calibration Tunnel (~16 m x 6.5 m x 4.6 m)."""
    parts = []
    # Dyno roller pit plates on floor Z = 0 .. 40
    dyno = structural_steel(bd.Pos(-2_000.0, 0, 20.0) * bd.Box(5_800.0, 2_600.0, 40.0))
    dyno.label = "dyno_roller_deck"

    # 3 Illuminated Optical Metrology & Camera Calibration Arches along X = -5,500, 0, +5,500
    for idx, ax in enumerate((-5_500.0, 0.0, 5_500.0), start=1):
        post_s = wall_cladding_white(bd.Pos(ax, -2_850.0, 2_150.0) * bd.Box(520.0, 460.0, 4_300.0))
        post_n = wall_cladding_white(bd.Pos(ax, 2_850.0, 2_150.0) * bd.Box(520.0, 460.0, 4_300.0))
        lintel = wall_cladding_dark(bd.Pos(ax, 0, 4_460.0) * bd.Box(560.0, 6_200.0, 310.0))
        glow = led_cyan(bd.Pos(ax, 0, 4_285.0) * bd.Box(180.0, 5_100.0, 30.0))
        post_s.label = f"qa_arch_{idx}_s"
        post_n.label = f"qa_arch_{idx}_n"
        lintel.label = f"qa_arch_{idx}_top"
        glow.label = f"qa_arch_{idx}_laser"
        parts.extend([post_s, post_n, lintel, glow])

    parts.append(dyno)
    return bd.Compound(children=parts, label="qa_calibration_tunnel")


@model
def unboxed_cell_closeup():
    """Hero 1:1 close-up of a single Multi-Model Unboxed Assembly Giga-Cell (Model Y mating)."""
    return build_unboxed_assembly_cell(variant="model_y", stage="mating")


@model
def giga_press_closeup():
    """Hero 1:1 close-up of the 12,000-ton Giga Press Die-Casting Cell."""
    return build_giga_press_cell()


if __name__ == "__main__":
    unboxed_cell_closeup()
    giga_press_closeup()
