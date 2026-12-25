"""Four-Quadrant Human-Factors Interior of the Aurelia-1 Centrifuge Habitat Ring.

Centrifugal artificial gravity acts radially outward (+r):
- Standing floor surface is at r = DECK_R_SURFACE (15,520 mm), spanning Z = -1,420 .. +1,420 mm
- Ceiling is radially inward at r = RING_R_CEIL (12,380 mm), giving 3.14 m clear headroom
- Unobstructed circumferential promenade corridor runs along the +Z (Zenith window) side

Quadrant Allocation (360 deg around ring):
- Q1 ( 11.. 79 deg): Crew Habitation Wing — 6 Twin-Berth Private Staterooms (12 crew)
- Q2 (101..169 deg): Bioregenerative Hydroponic Greenhouse & Crew Galley / Wardroom
- Q3 (191..259 deg): Artificial-Gravity Countermeasures Gym, Medical Infirmary & Hygiene
- Q4 (281..349 deg): Mission Operations Bridge, ISPR Science Lab, 3D-Fab Workshop & Storm Shelter
"""

import math

import build123d as bd
from cad import model

import spec


def _face_from_rz(pts_rz):
    return bd.Face(bd.Wire.make_polygon([bd.Vector(r, 0.0, z) for r, z in pts_rz]))


def _revolve_arc_centered(face, center_deg: float, arc_deg: float):
    start_deg = center_deg - arc_deg / 2.0
    return bd.revolve(bd.Rot(0.0, 0.0, start_deg) * face, axis=bd.Axis.Z, revolution_arc=arc_deg)


def _floor_loc(theta_deg: float, z_center: float, tangential_span: float, clearance: float = 16.0):
    """Return a world Location seated cleanly on the curved centrifugal floor deck.

    Local frame convention:
    - Local +X: tangential along corridor (-theta direction)
    - Local +Y: across corridor toward Zenith (+Z world)
    - Local +Z: UP toward ceiling (radially inward, -r world)
    """
    r_base = spec.furniture_base_radius(tangential_span, clearance=clearance)
    rad = math.radians(theta_deg)
    c, s = math.cos(rad), math.sin(rad)
    origin = bd.Vector(r_base * c, r_base * s, z_center)
    x_dir = bd.Vector(s, -c, 0.0)
    z_dir = bd.Vector(-c, -s, 0.0)
    return bd.Location(bd.Plane(origin=origin, x_dir=x_dir, z_dir=z_dir))


def _box_min_z(lx: float, ly: float, lz: float):
    """Box centered in X, Y and grounded at local Z = 0 (rising along +Z_local = UP)."""
    return bd.Box(lx, ly, lz, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))


def _build_stateroom_proto():
    """Prototype twin-berth private crew stateroom (2,500 mm along ring × 1,560 mm deep × 2,200 mm tall)."""
    parts = []
    # Side privacy partition walls (warm maple biophilic composite)
    wall_left = bd.Pos(-1210.0, 0.0, 0.0) * _box_min_z(70.0, 1540.0, 2200.0)
    wall_right = bd.Pos(1210.0, 0.0, 0.0) * _box_min_z(70.0, 1540.0, 2200.0)
    wall_back = bd.Pos(0.0, -735.0, 0.0) * _box_min_z(2350.0, 70.0, 2200.0)
    walls = wall_left + wall_right + wall_back
    walls.label = "cabin_partitions"
    spec.apply_warm_wood(walls)
    parts.append(walls)

    # Stacked twin sleep bunk frame (along back wall, x = -1140 .. +780 -> length 1,920, y = -680 .. +120)
    bunk_l = 1900.0
    bunk_w = 780.0
    bunk_x = -200.0
    bunk_y = -280.0
    lower_deck = bd.Pos(bunk_x, bunk_y, 380.0) * _box_min_z(bunk_l, bunk_w, 70.0)
    upper_deck = bd.Pos(bunk_x, bunk_y, 1340.0) * _box_min_z(bunk_l, bunk_w, 70.0)
    # 4 vertical corner posts supporting the bunks (cleanly joined into one metal frame)
    posts = []
    for px in (bunk_x - bunk_l / 2.0 + 35.0, bunk_x + bunk_l / 2.0 - 35.0):
        for py in (bunk_y - bunk_w / 2.0 + 35.0, bunk_y + bunk_w / 2.0 - 35.0):
            posts.append(bd.Pos(px, py, 0.0) * _box_min_z(60.0, 60.0, 1410.0))
    frame = lower_deck + upper_deck
    for p in posts:
        frame = frame + p
    frame.label = "bunk_frame"
    spec.apply_titanium_light(frame)
    parts.append(frame)

    # Two plush navy crew mattresses (seated strictly on top of lower/upper decks with 5 mm clearance from posts)
    m_low = bd.Pos(bunk_x, bunk_y, 450.0) * _box_min_z(bunk_l - 150.0, bunk_w - 150.0, 160.0)
    m_up = bd.Pos(bunk_x, bunk_y, 1410.0) * _box_min_z(bunk_l - 150.0, bunk_w - 150.0, 160.0)
    mattresses = m_low + m_up
    mattresses.label = "bunk_mattresses"
    spec.apply_fabric(mattresses, "#365780")
    parts.append(mattresses)

    # Cream pillows at head end of both berths
    p_low = bd.Pos(bunk_x - 650.0, bunk_y, 610.0) * _box_min_z(320.0, 520.0, 95.0)
    p_up = bd.Pos(bunk_x - 650.0, bunk_y, 1570.0) * _box_min_z(320.0, 520.0, 95.0)
    pillows = p_low + p_up
    pillows.label = "bunk_pillows"
    spec.apply_fabric(pillows, "#E8E2D5")
    parts.append(pillows)

    # Personal wardrobe locker + workstation desk at +X end of cabin (x = +800 .. +1,160)
    locker = bd.Pos(980.0, -320.0, 0.0) * _box_min_z(360.0, 680.0, 1960.0)
    locker.label = "crew_wardrobe"
    spec.apply_hull_white(locker)
    parts.append(locker)

    desk_top = bd.Pos(960.0, 420.0, 740.0) * _box_min_z(400.0, 620.0, 50.0)
    desk_leg = bd.Pos(1120.0, 420.0, 0.0) * _box_min_z(60.0, 580.0, 740.0)
    desk = desk_top + desk_leg
    desk.label = "crew_desk"
    spec.apply_warm_wood(desk)
    parts.append(desk)

    screen = bd.Pos(1050.0, 420.0, 810.0) * _box_min_z(45.0, 420.0, 290.0)
    screen.label = "cabin_display"
    spec.apply_console_screen(screen, "#36A9E1")
    parts.append(screen)

    return bd.Compound(children=parts, label="stateroom")


def _build_hydroponic_rack_proto():
    """Prototype 3-tier bioregenerative hydroponic aero-grow plant rack (1,750 × 1,350 × 2,250 mm)."""
    parts = []
    # Vertical aluminum corner uprights + top header bars
    rack_l, rack_w, rack_h = 1750.0, 1320.0, 2240.0
    frame_solids = []
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            frame_solids.append(
                bd.Pos(sx * (rack_l / 2.0 - 35.0), sy * (rack_w / 2.0 - 35.0), 0.0)
                * _box_min_z(65.0, 65.0, rack_h)
            )
    # Nutrient base reservoir tank (bottom tier z = 0..320)
    frame_solids.append(bd.Pos(0.0, 0.0, 0.0) * _box_min_z(rack_l - 140.0, rack_w - 140.0, 310.0))
    frame = frame_solids[0]
    for s in frame_solids[1:]:
        frame = frame + s
    frame.label = "grow_rack_frame"
    spec.apply_hull_white(frame)
    parts.append(frame)

    # 3 stacked hydroponic trays + lush green foliage canopy beds + overhead LED grow light bars
    tray_solids = []
    canopy_solids = []
    light_solids = []
    for z_tray in (420.0, 1020.0, 1620.0):
        tray_solids.append(bd.Pos(0.0, 0.0, z_tray) * _box_min_z(rack_l - 150.0, rack_w - 150.0, 110.0))
        # Sculpted foliage rows inside each tray (sitting cleanly on z_tray + 110)
        for row_y in (-340.0, 0.0, 340.0):
            canopy_solids.append(
                bd.Pos(0.0, row_y, z_tray + 110.0) * _box_min_z(rack_l - 260.0, 260.0, 230.0)
            )
        # Overhead LED grow light fixture bar
        light_solids.append(
            bd.Pos(0.0, 0.0, z_tray + 500.0) * _box_min_z(rack_l - 220.0, 180.0, 45.0)
        )

    trays = tray_solids[0]
    for t in tray_solids[1:]:
        trays = trays + t
    trays.label = "nutrient_trays"
    spec.apply_titanium_light(trays)
    parts.append(trays)

    canopy = canopy_solids[0]
    for c in canopy_solids[1:]:
        canopy = canopy + c
    canopy.label = "hydroponic_crops"
    spec.apply_foliage(canopy, "#35964C")
    parts.append(canopy)

    lights = light_solids[0]
    for lt in light_solids[1:]:
        lights = lights + lt
    lights.label = "led_grow_lights"
    spec.apply_console_screen(lights, "#C86BF0")
    parts.append(lights)

    return bd.Compound(children=parts, label="hydroponic_rack")


def _build_promenade_planter_proto():
    """Low scenic herb & microgreens planter box along the greenhouse promenade."""
    base = _box_min_z(1650.0, 360.0, 560.0)
    base.label = "planter_box"
    spec.apply_warm_wood(base)
    foliage = bd.Pos(0.0, 0.0, 560.0) * _box_min_z(1520.0, 280.0, 240.0)
    foliage.label = "promenade_greenery"
    spec.apply_foliage(foliage, "#4BB05E")
    return bd.Compound(children=[base, foliage], label="promenade_planter")


def _build_galley_and_wardroom():
    """Crew Galley food-prep station and Panoramic Wardroom dining lounge in Q2."""
    parts = []

    # 1. Galley Food-Prep Counter & Overhead Storage (at theta = 146 deg, Z = -880)
    galley_loc = _floor_loc(146.0, -880.0, 2200.0)
    counter = galley_loc * _box_min_z(2150.0, 860.0, 920.0)
    counter.label = "galley_counter"
    spec.apply_hull_white(counter)
    upper_cab = galley_loc * bd.Pos(0.0, -180.0, 1520.0) * _box_min_z(2150.0, 480.0, 620.0)
    # Two slim vertical rear support posts joining counter (z=920) to overhead lockers (z=1520)
    cab_post_l = galley_loc * bd.Pos(-980.0, -370.0, 920.0) * _box_min_z(90.0, 90.0, 600.0)
    cab_post_r = galley_loc * bd.Pos(980.0, -370.0, 920.0) * _box_min_z(90.0, 90.0, 600.0)
    upper_cab = upper_cab + cab_post_l + cab_post_r
    upper_cab.label = "galley_lockers"
    spec.apply_titanium_light(upper_cab)
    rehydrator = galley_loc * bd.Pos(-650.0, -160.0, 920.0) * _box_min_z(540.0, 420.0, 480.0)
    rehydrator.label = "food_rehydrator"
    spec.apply_titanium_dark(rehydrator)
    parts.extend([counter, upper_cab, rehydrator])

    # 2. Panoramic Communal Dining Table & 6 Crew Seats (at theta = 160.5 deg, Z = -460)
    ward_loc = _floor_loc(160.5, -460.0, 2850.0)
    table_top = ward_loc * bd.Pos(0.0, 0.0, 750.0) * _box_min_z(2750.0, 1080.0, 70.0)
    table_top.label = "wardroom_table_top"
    spec.apply_warm_wood(table_top)
    ped1 = ward_loc * bd.Pos(-820.0, 0.0, 0.0) * _box_min_z(180.0, 560.0, 750.0)
    ped2 = ward_loc * bd.Pos(820.0, 0.0, 0.0) * _box_min_z(180.0, 560.0, 750.0)
    peds = ped1 + ped2
    peds.label = "wardroom_table_pedestals"
    spec.apply_titanium_dark(peds)
    parts.extend([table_top, peds])

    # 6 crew dining chairs/benches (3 on each side of the table, clear of tabletop edge y = ±540)
    for side_sgn, side_name in ((-1.0, "nadir"), (1.0, "zenith")):
        for idx, cx in enumerate((-850.0, 0.0, 850.0), start=1):
            y_seat = side_sgn * 760.0
            base_post = ward_loc * bd.Pos(cx, y_seat, 0.0) * _box_min_z(240.0, 240.0, 440.0)
            cushion = ward_loc * bd.Pos(cx, y_seat, 440.0) * _box_min_z(480.0, 420.0, 80.0)
            backrest = (
                ward_loc
                * bd.Pos(cx, y_seat + side_sgn * 175.0, 520.0)
                * _box_min_z(480.0, 70.0, 390.0)
            )
            seat_metal = base_post
            seat_metal.label = f"wardroom_chair_base_{side_name}_{idx}"
            spec.apply_titanium_light(seat_metal)
            seat_pad = cushion + backrest
            seat_pad.label = f"wardroom_chair_pad_{side_name}_{idx}"
            spec.apply_fabric(seat_pad, "#C86B3C")
            parts.extend([seat_metal, seat_pad])

    return bd.Compound(children=parts, label="galley_and_wardroom")


def _build_gym_med_hygiene():
    """Quadrant 3: Countermeasures Gym, Medical Infirmary with Diagnostic Arch & Hygiene Suite."""
    parts = []

    # 1. Two Space Treadmills (theta = 196 deg & 203 deg, Z = -760)
    for idx, ang in enumerate((196.0, 203.0), start=1):
        loc = _floor_loc(ang, -760.0, 1450.0)
        deck = loc * _box_min_z(1380.0, 740.0, 190.0)
        console_post = loc * bd.Pos(-560.0, 0.0, 190.0) * _box_min_z(150.0, 520.0, 1080.0)
        tm_body = deck + console_post
        tm_body.label = f"treadmill_frame_{idx}"
        spec.apply_titanium_dark(tm_body)
        tm_screen = loc * bd.Pos(-445.0, 0.0, 1060.0) * _box_min_z(60.0, 420.0, 240.0)
        tm_screen.label = f"treadmill_console_{idx}"
        spec.apply_console_screen(tm_screen, "#26B58B")
        parts.extend([tm_body, tm_screen])

    # 2. ARED-Style Resistive Exercise Machine (theta = 211.5 deg, Z = -740)
    ared_loc = _floor_loc(211.5, -740.0, 1550.0)
    plat = ared_loc * _box_min_z(1480.0, 1080.0, 150.0)
    col_l = ared_loc * bd.Pos(-560.0, -340.0, 150.0) * _box_min_z(150.0, 150.0, 1980.0)
    col_r = ared_loc * bd.Pos(560.0, -340.0, 150.0) * _box_min_z(150.0, 150.0, 1980.0)
    beam = ared_loc * bd.Pos(0.0, -340.0, 2010.0) * _box_min_z(1270.0, 150.0, 120.0)
    ared_frame = plat + col_l + col_r + beam
    ared_frame.label = "ared_exercise_frame"
    spec.apply_titanium_dark(ared_frame)
    # Twin pneumatic load canisters
    can1 = ared_loc * bd.Pos(-320.0, -340.0, 150.0) * bd.Cylinder(
        105.0, 1450.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    can2 = ared_loc * bd.Pos(320.0, -340.0, 150.0) * bd.Cylinder(
        105.0, 1450.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    cans = can1 + can2
    cans.label = "ared_pneumatic_cylinders"
    spec.apply_gold_mli(cans)
    parts.extend([ared_frame, cans])

    # 3. Medical Infirmary Bay (theta = 219 .. 244 deg)
    # Clean medical partition dividers
    for idx, ang in enumerate((218.5, 244.5), start=1):
        w_loc = _floor_loc(ang, -620.0, 120.0)
        med_wall = w_loc * _box_min_z(80.0, 1480.0, 2200.0)
        med_wall.label = f"medbay_partition_{idx}"
        spec.apply_hull_white(med_wall)
        parts.append(med_wall)

    # Medical Examination Berth + Overhead Diagnostic Scanner Arch (at theta = 231.5 deg, Z = -680)
    med_loc = _floor_loc(231.5, -680.0, 2150.0)
    bed_base = med_loc * _box_min_z(1650.0, 660.0, 740.0)
    bed_base.label = "medbay_berth_base"
    spec.apply_hull_white(bed_base)
    bed_pad = med_loc * bd.Pos(0.0, 0.0, 740.0) * _box_min_z(2080.0, 820.0, 130.0)
    bed_pad.label = "medbay_berth_mattress"
    spec.apply_fabric(bed_pad, "#2B948F")
    # Overhead MRI/CT diagnostic scanner gantry arching over the head of the berth (x = -450)
    arch_outer = (
        med_loc
        * bd.Pos(-480.0, 0.0, 1180.0)
        * bd.Rot(0.0, 90.0, 0.0)
        * (
            bd.Cylinder(680.0, 420.0)
            - bd.Cylinder(490.0, 440.0)
        )
    )
    # Keep upper arch strictly above z_local = 890 mm (clears 870 mm berth pad!) + twin support legs
    arch_trim = med_loc * bd.Pos(-480.0, 0.0, 0.0) * _box_min_z(600.0, 1500.0, 890.0)
    arch_ring = arch_outer - arch_trim
    leg_l = med_loc * bd.Pos(-480.0, -585.0, 0.0) * _box_min_z(420.0, 190.0, 1180.0)
    leg_r = med_loc * bd.Pos(-480.0, 585.0, 0.0) * _box_min_z(420.0, 190.0, 1180.0)
    scanner = arch_ring + leg_l + leg_r
    scanner.label = "medical_diagnostic_scanner"
    spec.apply_hull_white(scanner)
    parts.extend([bed_base, bed_pad, scanner])

    # Bio-telemetry monitoring cart (theta = 223 deg, Z = -820) & Medical supply cabinet (theta = 240 deg)
    mon_loc = _floor_loc(223.0, -820.0, 780.0)
    mon_cart = mon_loc * _box_min_z(720.0, 560.0, 1150.0)
    mon_cart.label = "medbay_telemetry_cart"
    spec.apply_titanium_light(mon_cart)
    mon_scr = mon_loc * bd.Pos(0.0, 0.0, 1150.0) * _box_min_z(620.0, 110.0, 420.0)
    mon_scr.label = "medbay_vital_monitor"
    spec.apply_console_screen(mon_scr, "#2CD4A7")

    cab_loc = _floor_loc(240.0, -920.0, 950.0)
    med_cab = cab_loc * _box_min_z(920.0, 620.0, 1950.0)
    med_cab.label = "medbay_supply_cabinet"
    spec.apply_hull_white(med_cab)
    parts.extend([mon_cart, mon_scr, med_cab])

    # 4. Crew Zero-Loss Hygiene & Shower Stalls (theta = 249.5 deg & 255.5 deg, Z = -780)
    for idx, ang in enumerate((249.5, 255.5), start=1):
        h_loc = _floor_loc(ang, -780.0, 1280.0)
        stall_box = h_loc * (
            _box_min_z(1220.0, 1120.0, 2180.0)
            - bd.Pos(0.0, 100.0, 80.0) * _box_min_z(1080.0, 1060.0, 2020.0)
        )
        stall_box.label = f"hygiene_stall_{idx}"
        spec.apply_hull_white(stall_box)
        door = h_loc * bd.Pos(0.0, 530.0, 120.0) * _box_min_z(960.0, 45.0, 1920.0)
        door.label = f"hygiene_door_{idx}"
        spec.apply_viewport_glass(door)
        parts.extend([stall_box, door])

    return bd.Compound(children=parts, label="gym_medbay_hygiene")


def _build_ops_lab_workshop():
    """Quadrant 4: Mission Control Bridge, ISPR Science Laboratory, 3D-Fab Workshop & Storm Shelter."""
    parts = []

    # 1. Mission Operations Bridge — 3 Command Consoles + Ergonomic Flight Chairs (285 .. 306 deg)
    for idx, ang in enumerate((286.5, 295.5, 304.5), start=1):
        c_loc = _floor_loc(ang, -840.0, 1750.0)
        desk = c_loc * _box_min_z(1680.0, 860.0, 820.0)
        desk.label = f"ops_console_desk_{idx}"
        spec.apply_titanium_dark(desk)
        # Triple angled telemetry screens mounted cleanly on top of console desk
        scr_l = c_loc * bd.Pos(-500.0, -240.0, 820.0) * _box_min_z(460.0, 75.0, 420.0)
        scr_c = c_loc * bd.Pos(0.0, -260.0, 820.0) * _box_min_z(480.0, 75.0, 440.0)
        scr_r = c_loc * bd.Pos(500.0, -240.0, 820.0) * _box_min_z(460.0, 75.0, 420.0)
        screens = scr_l + scr_c + scr_r
        screens.label = f"ops_console_screens_{idx}"
        spec.apply_console_screen(screens, "#2196F3")

        # Operator flight chair positioned cleanly in front of console (Z = -120 -> y_local = +720)
        ch_base = c_loc * bd.Pos(0.0, 720.0, 0.0) * _box_min_z(340.0, 340.0, 450.0)
        ch_base.label = f"ops_chair_base_{idx}"
        spec.apply_titanium_light(ch_base)
        ch_pad = (
            c_loc * bd.Pos(0.0, 720.0, 450.0) * _box_min_z(540.0, 500.0, 90.0)
            + c_loc * bd.Pos(0.0, 940.0, 540.0) * _box_min_z(520.0, 90.0, 580.0)
        )
        ch_pad.label = f"ops_chair_seat_{idx}"
        spec.apply_fabric(ch_pad, "#2B3A4D")
        parts.extend([desk, screens, ch_base, ch_pad])

    # Central Tactical Orbital Status Display Table on promenade overlook (theta = 295.5 deg, Z = +920)
    tac_loc = _floor_loc(295.5, 920.0, 1450.0)
    tac_base = tac_loc * _box_min_z(980.0, 580.0, 820.0)
    tac_base.label = "tactical_table_base"
    spec.apply_titanium_dark(tac_base)
    tac_top = tac_loc * bd.Pos(0.0, 0.0, 820.0) * _box_min_z(1380.0, 780.0, 70.0)
    tac_top.label = "tactical_orbital_display"
    spec.apply_console_screen(tac_top, "#1CC5DC")
    parts.extend([tac_base, tac_top])

    # 2. Science & Life-Support Laboratory — 4 ISPR Payload Racks + Biological Glovebox (312 .. 334 deg)
    for idx, ang in enumerate((313.5, 319.5, 325.5, 331.5), start=1):
        r_loc = _floor_loc(ang, -940.0, 1180.0)
        rack_body = r_loc * _box_min_z(1120.0, 820.0, 2060.0)
        rack_body.label = f"ispr_science_rack_{idx}"
        spec.apply_hull_white(rack_body)
        # Front instrument face panels (sitting flush on +Y face of rack, y = +410..+450)
        face_p = r_loc * bd.Pos(0.0, 430.0, 320.0) * _box_min_z(960.0, 40.0, 1520.0)
        face_p.label = f"ispr_rack_panel_{idx}"
        spec.apply_titanium_dark(face_p)
        parts.extend([rack_body, face_p])

    # Enclosed Biological Research Glovebox Workbench (theta = 322.5 deg, Z = +10)
    gb_loc = _floor_loc(322.5, 10.0, 1580.0)
    gb_table = gb_loc * _box_min_z(1520.0, 680.0, 880.0)
    gb_table.label = "lab_glovebox_bench"
    spec.apply_titanium_light(gb_table)
    gb_hood = gb_loc * bd.Pos(0.0, 0.0, 880.0) * _box_min_z(1380.0, 600.0, 720.0)
    gb_hood.label = "lab_glovebox_hood"
    spec.apply_viewport_glass(gb_hood)
    parts.extend([gb_table, gb_hood])

    # 3. Additive Manufacturing Workshop & SPE Radiation Storm Shelter (337 .. 349 deg)
    fab_loc = _floor_loc(338.5, -860.0, 1380.0)
    fab_bench = fab_loc * _box_min_z(1320.0, 840.0, 900.0)
    fab_bench.label = "fab_workbench"
    spec.apply_titanium_dark(fab_bench)
    printer_cab = fab_loc * bd.Pos(-260.0, -80.0, 900.0) * _box_min_z(680.0, 620.0, 840.0)
    printer_cab.label = "in_space_3d_printer"
    spec.apply_gold_mli(printer_cab)
    parts.extend([fab_bench, printer_cab])

    # Thick-walled Polyethylene / Water-Shielded SPE Solar Storm Shelter Alcove (theta = 345.5 deg)
    sh_loc = _floor_loc(345.5, -720.0, 1520.0)
    shelter = sh_loc * (
        _box_min_z(1460.0, 1240.0, 2180.0)
        - bd.Pos(0.0, 180.0, 160.0) * _box_min_z(1040.0, 1060.0, 1860.0)
    )
    shelter.label = "radiation_storm_shelter"
    spec.apply_titanium_light(shelter)
    # Amber radiation safety stripe around shelter top rim
    stripe = sh_loc * bd.Pos(0.0, 0.0, 2180.0) * _box_min_z(1460.0, 1240.0, 65.0)
    stripe.label = "storm_shelter_beacon_trim"
    spec.apply_gold_mli(stripe)
    parts.extend([shelter, stripe])

    return bd.Compound(children=parts, label="ops_lab_workshop")


@model
def habitat_interior():
    """Build the complete 4-quadrant human-factors interior inside the centrifuge ring."""
    children = []

    # 1. Continuous 360-deg Composite Floor Deck + Slate-Blue Zenith Promenade Walkway
    # Three flush non-overlapping annular zones spanning Z = -1,420 .. +1,420 at r = 15,520 .. 15,620
    deck_main = bd.revolve(
        _face_from_rz([
            (spec.DECK_R_SURFACE, -spec.DECK_HALF_Z),
            (spec.RING_R_FLOOR, -spec.DECK_HALF_Z),
            (spec.RING_R_FLOOR, 440.0),
            (spec.DECK_R_SURFACE, 440.0),
        ]),
        axis=bd.Axis.Z,
        revolution_arc=360.0,
    )
    deck_main.label = "floor_deck_nadir"
    spec.apply_interior_deck(deck_main)

    walkway = bd.revolve(
        _face_from_rz([
            (spec.DECK_R_SURFACE, 440.0),
            (spec.RING_R_FLOOR, 440.0),
            (spec.RING_R_FLOOR, 1220.0),
            (spec.DECK_R_SURFACE, 1220.0),
        ]),
        axis=bd.Axis.Z,
        revolution_arc=360.0,
    )
    walkway.label = "promenade_walkway_strip"
    spec.apply_interior_walkway(walkway)

    deck_border = bd.revolve(
        _face_from_rz([
            (spec.DECK_R_SURFACE, 1220.0),
            (spec.RING_R_FLOOR, 1220.0),
            (spec.RING_R_FLOOR, spec.DECK_HALF_Z),
            (spec.DECK_R_SURFACE, spec.DECK_HALF_Z),
        ]),
        axis=bd.Axis.Z,
        revolution_arc=360.0,
    )
    deck_border.label = "floor_deck_zenith_border"
    spec.apply_interior_deck(deck_border)
    children.extend([deck_main, walkway, deck_border])

    # 2. 8 Radial Pressure-Isolation Bulkhead Walls flanking the 4 Spoke Vestibules
    # Height capped cleanly inside ring cavity (r = 12,420 .. 15,515) with open promenade archway doorway
    bh_full = _face_from_rz([
        (12420.0, -1380.0),
        (spec.DECK_R_SURFACE - 5.0, -1380.0),
        (spec.DECK_R_SURFACE - 5.0, 1380.0),
        (12420.0, 1380.0),
    ])
    door_cut = _face_from_rz([
        (13350.0, 380.0),
        (spec.DECK_R_SURFACE, 380.0),
        (spec.DECK_R_SURFACE, 1280.0),
        (13350.0, 1280.0),
    ])
    bh_face = bh_full - door_cut
    bh_proto = _revolve_arc_centered(bh_face, 0.0, 0.42)  # ~102 mm thick bulkhead
    spec.apply_titanium_light(bh_proto)

    bulkheads = []
    for idx, ang in enumerate((8.0, 82.0, 98.0, 172.0, 188.0, 262.0, 278.0, 352.0), start=1):
        bh = bd.Rot(0.0, 0.0, ang) * bh_proto
        bh.label = f"pressure_bulkhead_{idx}"
        bulkheads.append(bh)
    children.append(bd.Compound(children=bulkheads, label="isolation_bulkheads"))

    # 3. Quadrant 1 (11 .. 79 deg): 6 Twin-Berth Private Crew Staterooms (12 Crew Capacity)
    stateroom_proto = _build_stateroom_proto()
    q1_cabins = []
    for idx, ang in enumerate((16.5, 28.0, 39.5, 51.0, 62.5, 74.0), start=1):
        loc = _floor_loc(ang, -560.0, 2550.0)
        cabin = loc * stateroom_proto
        cabin.label = f"crew_stateroom_{idx}"
        q1_cabins.append(cabin)
    children.append(bd.Compound(children=q1_cabins, label="q1_crew_quarters"))

    # 4. Quadrant 2 (101 .. 169 deg): Hydroponic Greenhouse + Galley & Panoramic Wardroom
    rack_proto = _build_hydroponic_rack_proto()
    planter_proto = _build_promenade_planter_proto()
    q2_greenhouse = []
    for idx, ang in enumerate((106.5, 115.5, 124.5, 133.5), start=1):
        rack = _floor_loc(ang, -660.0, 1800.0) * rack_proto
        rack.label = f"hydroponic_rack_{idx}"
        q2_greenhouse.append(rack)
    for idx, ang in enumerate((108.0, 120.0, 132.0), start=1):
        pl = _floor_loc(ang, 1140.0, 1700.0) * planter_proto
        pl.label = f"promenade_planter_{idx}"
        q2_greenhouse.append(pl)
    children.append(bd.Compound(children=q2_greenhouse, label="q2_hydroponic_greenhouse"))
    children.append(_build_galley_and_wardroom())

    # 5. Quadrant 3 (191 .. 259 deg): Fitness Gym, Medical Infirmary & Hygiene Stalls
    children.append(_build_gym_med_hygiene())

    # 6. Quadrant 4 (281 .. 349 deg): Operations Bridge, ISPR Science Lab, Workshop & Storm Shelter
    children.append(_build_ops_lab_workshop())

    result = bd.Compound(children=children, label="habitat_interior")
    bb = result.bounding_box()
    assert bb.max.X <= spec.RING_R_FLOOR + 1.0, f"Interior exceeds hull floor radius: {bb}"
    assert abs(bb.max.Z) <= spec.DECK_HALF_Z + 1.0, f"Interior exceeds deck Z bounds: {bb}"
    return result


if __name__ == "__main__":
    habitat_interior()
