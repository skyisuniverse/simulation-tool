"""Orbital Launch & Integration Tower 2 (OLIT-B — 146.0 m Mechazilla Gen-2 Tower).

Includes:
- 4 heavy concrete-filled corner columns with modular segment splice flanges
- 9 prefabricated 14 m chevron/diamond structural steel truss segments + internal landings
- Lower blast-zone armored cladding panels (Segments 1-2)
- Twin machined vertical carriage guide rails on front (+X) columns
- Enclosed internal personnel elevator core & 4 rear stainless cryogenic risers
- Rear armored electric drawworks / winch house with tensioned haul cables
- Starboard (-Y) Ship Quick Disconnect (SQD) pivot bracket at Z = 86.5 m
- Crown pulley head module with 4 multi-sheave hoist blocks, beacons & 146 m lightning mast
"""

import build123d as bd
from cad import model

from lib import dims as D
from lib import materials as M
from lib.truss import strut_between


def _build_main_columns():
    """Four 126 m concrete-filled corner columns plus modular segment splice flange collars."""
    parts = []
    col_h = D.TOWER_TRUSS_TOP_Z - D.TOWER_BASEPLATE_TOP_Z  # 126,000 mm
    col_proto = bd.Cylinder(
        radius=D.TOWER_COL_RADIUS,
        height=col_h,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    M.apply_look(col_proto, M.tower_steel())

    # Splice flange collar ring (hollow ring fitting cleanly around column with 0 overlap)
    flange_outer = bd.Cylinder(radius=D.TOWER_COL_RADIUS + 150.0, height=260.0)
    flange_inner = bd.Cylinder(radius=D.TOWER_COL_RADIUS + 2.0, height=300.0)
    flange_proto_rear = flange_outer - flange_inner
    M.apply_look(flange_proto_rear, M.dark_armor_steel())

    # Front columns have the +X face of their splice flanges machined flush at X <= +R
    # so the continuous vertical guide rail AND the carriage roller skates clear all 8 joints!
    rail_notch = bd.Pos(D.TOWER_COL_RADIUS, 0, 0) * bd.Box(
        300.0, 1600.0, 320.0, align=(bd.Align.MIN, bd.Align.CENTER, bd.Align.CENTER)
    )
    flange_proto_front = flange_proto_rear - rail_notch
    M.apply_look(flange_proto_front, M.dark_armor_steel())

    corners = [
        ("fl", D.TOWER_COL_OFFSET, D.TOWER_COL_OFFSET, True),
        ("fr", D.TOWER_COL_OFFSET, -D.TOWER_COL_OFFSET, True),
        ("rl", -D.TOWER_COL_OFFSET, D.TOWER_COL_OFFSET, False),
        ("rr", -D.TOWER_COL_OFFSET, -D.TOWER_COL_OFFSET, False),
    ]
    for tag, cx, cy, is_front in corners:
        col = bd.Pos(cx, cy, D.TOWER_BASEPLATE_TOP_Z) * col_proto
        col.label = f"tower_column_{tag}"
        parts.append(col)

        f_proto = flange_proto_front if is_front else flange_proto_rear
        for seg in range(1, D.TOWER_NUM_SEGMENTS):
            z_joint = D.TOWER_BASEPLATE_TOP_Z + seg * D.TOWER_SEG_HEIGHT
            fl = bd.Pos(cx, cy, z_joint) * f_proto
            fl.label = f"column_splice_flange_{tag}_s{seg}"
            parts.append(fl)

    return bd.Compound(children=parts, label="tower_columns")


def _make_truss_segment_proto():
    """Build ONE canonical 14.0 m modular chevron-braced steel truss segment (local Z in [0, 14000])."""
    parts = []
    c = D.TOWER_COL_OFFSET       # 5450 mm
    r = D.TOWER_COL_RADIUS       # 550 mm
    clear_span = 2.0 * (c - r - 20.0)  # 9760 mm clear between columns
    girder_w = 400.0
    girder_h = 440.0
    diag_r = 165.0

    # Horizontal perimeter ring girders at Z_local = 380 mm and Z_local = 7000 mm
    # (380 mm clears the +/-130 mm splice flange collar at Z=0!)
    x_girder_proto = bd.Box(clear_span, girder_w, girder_h)
    y_girder_proto = bd.Box(girder_w, clear_span, girder_h)
    M.apply_look(x_girder_proto, M.tower_steel())
    M.apply_look(y_girder_proto, M.tower_steel())

    for z_tag, z_val in (("bot", 380.0), ("mid", 7000.0)):
        for side, y_val in (("port", c), ("stbd", -c)):
            g = bd.Pos(0, y_val, z_val) * x_girder_proto
            g.label = f"ring_girder_{z_tag}_{side}"
            parts.append(g)
        for side, x_val in (("front", c), ("rear", -c)):
            g = bd.Pos(x_val, 0, z_val) * y_girder_proto
            g.label = f"ring_girder_{z_tag}_{side}"
            parts.append(g)

    # SpaceX signature Diamond/Chevron diagonal tubular struts on all 4 faces
    # Lower bay: Z from 600 to 6780 (inverted V /\); Upper bay: Z from 7220 to 13840 (upright V \/)
    # Offset apex endpoints by +/-260 mm so the twin diagonals never touch each other or ring beams!
    corner_span = c - r - 120.0  # 4780 mm
    apex_off = 280.0
    z_lo_bot, z_lo_top = 605.0, 6775.0
    z_hi_bot, z_hi_top = 7225.0, 13840.0

    # Build one reusable front/rear bay diagonal set on X = +c, then mirror/rotate for all 4 faces
    face_specs = [
        ("front", lambda u, z: (c, u, z)),
        ("rear", lambda u, z: (-c, u, z)),
        ("port", lambda u, z: (u, c, z)),
        ("stbd", lambda u, z: (u, -c, z)),
    ]
    for f_tag, pt in face_specs:
        # Lower bay inverted V (/\)
        s1 = strut_between(pt(-corner_span, z_lo_bot), pt(-apex_off, z_lo_top), diag_r, trim_start=220.0, trim_end=220.0)
        s2 = strut_between(pt(corner_span, z_lo_bot), pt(apex_off, z_lo_top), diag_r, trim_start=220.0, trim_end=220.0)
        # Upper bay upright V (\/)
        s3 = strut_between(pt(-apex_off, z_hi_bot), pt(-corner_span, z_hi_top), diag_r, trim_start=220.0, trim_end=220.0)
        s4 = strut_between(pt(apex_off, z_hi_bot), pt(corner_span, z_hi_top), diag_r, trim_start=220.0, trim_end=220.0)
        for idx, st in enumerate((s1, s2, s3, s4), start=1):
            st.label = f"diag_strut_{f_tag}_{idx}"
            M.apply_look(st, M.tower_steel())
            parts.append(st)

    # Internal structural steel maintenance landing deck at Z_local = 620..760 mm
    # Clears columns, horizontal girders (Z=160..600) AND leaves cutout for elevator core at (-2700, 0)
    deck_span = 2.0 * (c - r - 80.0)  # 9640 mm
    deck_raw = bd.Pos(0, 0, 620.0) * bd.Box(
        deck_span,
        deck_span,
        140.0,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    # Cutout for personnel elevator shaft (X in [-4000, -1400], Y in [-1300, +1300]) and central hatch
    elev_cut = bd.Pos(-2700.0, 0, 560.0) * bd.Box(
        2600.0,
        2600.0,
        260.0,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    stair_cut = bd.Pos(1600.0, 0, 560.0) * bd.Box(
        3400.0,
        3600.0,
        260.0,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    landing = deck_raw - elev_cut - stair_cut
    landing.label = "segment_landing_deck"
    M.apply_look(landing, M.dark_armor_steel())
    parts.append(landing)

    return bd.Compound(children=parts, label="truss_segment")


def _build_truss_segments():
    """Instance all 9 prefabricated 14.0 m tower truss segments + lower blast-zone cladding."""
    parts = []
    seg_proto = _make_truss_segment_proto()
    for seg_idx in range(D.TOWER_NUM_SEGMENTS):
        z0 = D.TOWER_BASEPLATE_TOP_Z + seg_idx * D.TOWER_SEG_HEIGHT
        seg = bd.Pos(0, 0, z0) * seg_proto
        seg.label = f"tower_segment_{seg_idx + 1}"
        parts.append(seg)

    # Lower blast-zone armored steel cladding shielding front (+X) of Segments 1 & 2 (Z = 4.3m..32.3m)
    # Placed at X in [5700, 5920] -> clears front girders (X<=5650) AND clears carriage skates (X>=6050)!
    clad_h = 2.0 * D.TOWER_SEG_HEIGHT - 600.0
    front_clad = bd.Pos(5700.0, 0, D.TOWER_BASEPLATE_TOP_Z + 300.0) * bd.Box(
        220.0,
        9400.0,
        clad_h,
        align=(bd.Align.MIN, bd.Align.CENTER, bd.Align.MIN),
    )
    front_clad.label = "lower_blast_cladding_front"
    M.apply_look(front_clad, M.dark_armor_steel())
    parts.append(front_clad)

    # Lower side blast shields on Segment 1 (Z = 4.3m..18.0m) along +/-Y
    side_clad_proto = bd.Box(
        9400.0,
        200.0,
        D.TOWER_SEG_HEIGHT - 600.0,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    M.apply_look(side_clad_proto, M.dark_armor_steel())
    for side, y_pos in (("port", 5800.0), ("stbd", -5800.0)):
        sc = bd.Pos(0, y_pos, D.TOWER_BASEPLATE_TOP_Z + 300.0) * side_clad_proto
        sc.label = f"lower_blast_cladding_{side}"
        parts.append(sc)

    return bd.Compound(children=parts, label="tower_truss_segments")


def _build_carriage_guide_rails():
    """Twin continuous machined T-section vertical carriage guide rails on front (+X) columns."""
    parts = []
    rail_h = D.RAIL_Z_MAX - D.RAIL_Z_MIN

    # Standoff web (X = 6000..6200, width 300) fused cleanly with wide rail head (X = 6200..6550, width 520)
    web = bd.Pos(D.RAIL_STANDOFF_X0, 0, D.RAIL_Z_MIN) * bd.Box(
        D.RAIL_HEAD_X0 - D.RAIL_STANDOFF_X0,
        300.0,
        rail_h,
        align=(bd.Align.MIN, bd.Align.CENTER, bd.Align.MIN),
    )
    head = bd.Pos(D.RAIL_HEAD_X0, 0, D.RAIL_Z_MIN) * bd.Box(
        D.RAIL_HEAD_X1 - D.RAIL_HEAD_X0,
        D.RAIL_HEAD_Y_WIDTH,
        rail_h,
        align=(bd.Align.MIN, bd.Align.CENTER, bd.Align.MIN),
    )
    rail_proto = web + head
    M.apply_look(rail_proto, M.machined_rail_steel())

    for side, y_val in (("port", D.TOWER_COL_OFFSET), ("stbd", -D.TOWER_COL_OFFSET)):
        rail = bd.Pos(0, y_val, 0) * rail_proto
        rail.label = f"carriage_guide_rail_{side}"
        parts.append(rail)

    return bd.Compound(children=parts, label="carriage_guide_rails")


def _build_utility_core_and_cryo_risers():
    """Enclosed internal personnel elevator shaft & 4 exterior stainless cryogenic risers."""
    parts = []

    # Personnel elevator shaft centered at (-2700, 0), strictly inside the 2600x2600 deck cutouts
    elev_h = D.TOWER_TRUSS_TOP_Z - D.TOWER_PLINTH_MAT_Z
    elev = bd.Pos(-2700.0, 0, D.TOWER_PLINTH_MAT_Z) * bd.Box(
        2300.0,
        2300.0,
        elev_h,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    elev.label = "personnel_elevator_core"
    M.apply_look(elev, M.arm_structural_steel())
    parts.append(elev)

    # 4 insulated bright stainless cryogenic propellant & purge riser pipes along rear (-X) face
    # Positioned at X = -6480 mm -> clears rear columns (X >= -6000) and splice flanges (X >= -6150)
    riser_specs = [
        ("lox_main", 2100.0, 290.0, 91000.0),
        ("lch4_main", -2100.0, 290.0, 91000.0),
        ("ln2_purge", 880.0, 175.0, 118000.0),
        ("ghe_vent", -880.0, 175.0, 129000.0),
    ]
    for tag, y_pos, rad, z_top in riser_specs:
        pipe = bd.Pos(-6480.0, y_pos, D.TOWER_PLINTH_MAT_Z) * bd.Cylinder(
            radius=rad,
            height=z_top - D.TOWER_PLINTH_MAT_Z,
            align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
        )
        pipe.label = f"cryo_riser_{tag}"
        M.apply_look(pipe, M.cryo_stainless())
        parts.append(pipe)

    # Periodic rear pipe-rack clamp crossbars tying risers cleanly back to rear ring girders
    rack_proto = bd.Box(520.0, 5200.0, 220.0, align=(bd.Align.MIN, bd.Align.CENTER, bd.Align.CENTER))
    M.apply_look(rack_proto, M.dark_armor_steel())
    for seg in range(1, 7):
        z_rack = D.TOWER_BASEPLATE_TOP_Z + seg * D.TOWER_SEG_HEIGHT + 380.0
        # Sits from X = -6180 to -5660 (strictly between risers X_max=-6190 and rear girder X=-5650!)
        rack = bd.Pos(-6180.0, 0, z_rack) * rack_proto
        rack.label = f"cryo_riser_rack_s{seg}"
        parts.append(rack)

    return bd.Compound(children=parts, label="tower_utility_core")


def _build_drawworks_house():
    """Rear armored electric drawworks / hoist winch house and twin tensioned haul cables."""
    parts = []
    x0, x1 = D.DRAWWORKS_X_MIN, D.DRAWWORKS_X_MAX
    w_x = x1 - x0
    w_y = 2.0 * D.DRAWWORKS_Y_HALF
    z0 = D.DRAWWORKS_PAD_Z
    h = D.DRAWWORKS_HEIGHT

    # Main sloped-roof armored drawworks machinery house
    pts = [
        (x0, z0),
        (x1, z0),
        (x1, z0 + h),
        (x0 + 1200.0, z0 + h),
        (x0, z0 + h - 1100.0),
    ]
    face = bd.Plane.XZ * bd.Face(bd.Wire.make_polygon([bd.Vector(x, z, 0) for x, z in pts], close=True))
    house = bd.Pos(0, -D.DRAWWORKS_Y_HALF, 0) * bd.extrude(face, amount=w_y, dir=(0, 1, 0))
    house.label = "drawworks_armored_house"
    M.apply_look(house, M.dark_armor_steel())
    parts.append(house)

    # Exposed upper electric hoist drum housing & drive motor nacelles
    drum_housing = bd.Pos((x0 + x1) / 2.0 + 700.0, 0, z0 + h) * bd.Rot(90, 0, 0) * bd.Cylinder(
        radius=1500.0, height=5800.0
    )
    # Trim bottom half cleanly so it sits flush on roof Z = z0 + h without penetrating house
    roof_clip = bd.Pos((x0 + x1) / 2.0 + 700.0, 0, z0 + h) * bd.Box(
        3400.0,
        6200.0,
        2000.0,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    drum_top = drum_housing & roof_clip
    drum_top.label = "drawworks_hoist_drum_cowling"
    M.apply_look(drum_top, M.actuator_housing())
    parts.append(drum_top)

    # Twin electric hoist motor/gearbox pods mounted on +/-Y flanks of drawworks house
    motor_proto = bd.Box(2600.0, 1300.0, 2200.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    M.apply_look(motor_proto, M.actuator_housing())
    for side, y_pos in (("port", D.DRAWWORKS_Y_HALF + 650.0), ("stbd", -D.DRAWWORKS_Y_HALF - 650.0)):
        mot = bd.Pos((x0 + x1) / 2.0, y_pos, z0 + 600.0) * motor_proto
        mot.label = f"drawworks_drive_motor_{side}"
        parts.append(mot)

    # Twin vertical multi-reeved steel hoist cable bundles rising from drawworks to crown rear sheaves
    # X = -8990 clears rear crown cantilever beam (X_min=-8900) and meets rear sheave tangent cleanly!
    cable_h = (D.TOWER_CROWN_TOP_Z - 2900.0) - (z0 + h)
    cable_proto = bd.Cylinder(
        radius=80.0,
        height=cable_h,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    M.apply_look(cable_proto, M.machined_rail_steel(), "#A0A8B0")
    for side, y_pos in (("port", 3400.0), ("stbd", -3400.0)):
        cab = bd.Pos(-8990.0, y_pos, z0 + h) * cable_proto
        cab.label = f"drawworks_haul_cable_{side}"
        parts.append(cab)

    return bd.Compound(children=parts, label="drawworks_system")


def _build_sqd_pivot_bracket():
    """Heavy steel Ship Quick Disconnect (SQD) hinge bracket on Starboard (-Y) side at Z = 86.5 m.

    Positioned strictly in X in [4200, 5400] (well behind carriage rail corridor X >= 6050)
    and Y in [-7750, -6180] (clearing Segment 6 splice flange at Y >= -6160).
    """
    parts = []
    px, py, pz = D.SQD_PIVOT_X, D.SQD_PIVOT_Y, D.SQD_PIVOT_Z
    gap_half = D.SQD_BRACKET_Z_GAP / 2.0  # 1750 mm
    thk = D.SQD_BRACKET_THICK             # 400 mm

    # Upper & lower cantilevered hinge clevis plates with precision bored pin holes
    lug_len_y = 1540.0
    lug_raw = bd.Box(1200.0, lug_len_y, thk, align=(bd.Align.CENTER, bd.Align.MAX, bd.Align.MIN))
    # Pin center relative to lug origin (px, -6180, z): dy = py - (-6180) = -920 mm
    lug_hole = bd.Pos(0, py - (-6180.0), -20.0) * bd.Cylinder(
        radius=D.SQD_PIN_DIAMETER / 2.0 + 4.0,
        height=thk + 40.0,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    lug_proto = lug_raw - lug_hole
    M.apply_look(lug_proto, M.arm_structural_steel())

    upper_lug = bd.Pos(px, -6180.0, pz + gap_half) * lug_proto
    upper_lug.label = "sqd_bracket_lug_upper"
    parts.append(upper_lug)

    lower_lug = bd.Pos(px, -6180.0, pz - gap_half - thk) * lug_proto
    lower_lug.label = "sqd_bracket_lug_lower"
    parts.append(lower_lug)

    # Vertical mounting spine backing plate tying lugs together (strictly behind SQD knuckle R=520 -> Y >= -6540)
    spine = bd.Pos(px, -6180.0, pz - gap_half) * bd.Box(
        1200.0,
        320.0,
        D.SQD_BRACKET_Z_GAP,
        align=(bd.Align.CENTER, bd.Align.MAX, bd.Align.MIN),
    )
    spine.label = "sqd_bracket_spine"
    M.apply_look(spine, M.arm_structural_steel())
    parts.append(spine)

    # Tie-in web plates connecting spine Y=-6180 cleanly onto front-starboard column (Y=-6000)
    # Kept strictly below Z=88150 so they clear the Segment 6 splice flange (Z=88170..88430)!
    tie = bd.Pos(5050.0, -6000.0, pz - gap_half - thk) * bd.Box(
        700.0,
        180.0,
        (88100.0) - (pz - gap_half - thk),
        align=(bd.Align.CENTER, bd.Align.MAX, bd.Align.MIN),
    )
    tie.label = "sqd_bracket_column_tie"
    M.apply_look(tie, M.dark_armor_steel())
    parts.append(tie)

    # Machined vertical SQD hinge pin centered at (SQD_PIVOT_X, SQD_PIVOT_Y)
    pin_h = D.SQD_BRACKET_Z_GAP + 2.0 * thk + 300.0
    pin = bd.Pos(px, py, pz) * bd.Cylinder(radius=D.SQD_PIN_DIAMETER / 2.0, height=pin_h)
    pin.label = "sqd_pivot_pin"
    M.apply_look(pin, M.machined_rail_steel())
    parts.append(pin)

    return bd.Compound(children=parts, label="sqd_pivot_bracket")


def _build_crown_and_lightning_mast():
    """Tower 2 Crown pulley head frame, 4 multi-sheave blocks, handrails, beacons & 146 m lightning mast."""
    parts = []
    z_base = D.TOWER_TRUSS_TOP_Z  # 130,300 mm
    deck_h = 2200.0               # Crown box deck Z = 130300..132500
    z_deck = z_base + deck_h      # 132,500 mm

    # Heavy steel crown cap frame atop all 4 columns (12.8 m x 12.8 m chamfered box)
    crown_deck = bd.Pos(0, 0, z_base) * bd.Box(
        12800.0,
        12800.0,
        deck_h,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    crown_deck.label = "crown_head_frame"
    M.apply_look(crown_deck, M.tower_steel())
    parts.append(crown_deck)

    # Twin forward cantilever hoist beams supporting front carriage sheave blocks (X = 6400..8750, top flush with z_deck)
    fwd_beam_proto = bd.Box(2350.0, 1200.0, 1800.0, align=(bd.Align.MIN, bd.Align.CENTER, bd.Align.MAX))
    M.apply_look(fwd_beam_proto, M.arm_structural_steel())
    for side, y_pos in (("port", 4200.0), ("stbd", -4200.0)):
        fb = bd.Pos(6400.0, y_pos, z_deck) * fwd_beam_proto
        fb.label = f"crown_hoist_cantilever_fwd_{side}"
        parts.append(fb)

    # Twin rear cantilever idler beams supporting drawworks haul sheaves (X = -8900..-6400, top flush with z_deck)
    rear_beam_proto = bd.Box(2500.0, 1100.0, 1800.0, align=(bd.Align.MAX, bd.Align.CENTER, bd.Align.MAX))
    M.apply_look(rear_beam_proto, M.arm_structural_steel())
    for side, y_pos in (("port", 3400.0), ("stbd", -3400.0)):
        rb = bd.Pos(-6400.0, y_pos, z_deck) * rear_beam_proto
        rb.label = f"crown_hoist_cantilever_rear_{side}"
        parts.append(rb)

    # 4 giant multi-sheave crown pulley blocks seated cleanly on top of the cantilevers (Z_bot = z_deck)
    sheave_r = 1050.0
    sheave_w = 560.0
    sheave_proto = bd.Rot(90, 0, 0) * bd.Cylinder(radius=sheave_r, height=sheave_w)
    M.apply_look(sheave_proto, M.machined_rail_steel(), "#B2BAC2")

    cheek_proto = bd.Box(2150.0, 140.0, 2350.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    M.apply_look(cheek_proto, M.dark_armor_steel())

    pulley_specs = [
        ("fwd_port", 7600.0, 4200.0, z_deck),
        ("fwd_stbd", 7600.0, -4200.0, z_deck),
        ("rear_port", -7750.0, 3400.0, z_deck),
        ("rear_stbd", -7750.0, -3400.0, z_deck),
    ]
    for tag, px, py, pz_bot in pulley_specs:
        wheel = bd.Pos(px, py, pz_bot + sheave_r + 140.0) * sheave_proto
        wheel.label = f"crown_sheave_wheel_{tag}"
        parts.append(wheel)
        for cside, dy in (("l", sheave_w / 2.0 + 100.0), ("r", -(sheave_w / 2.0 + 100.0))):
            ch = bd.Pos(px, py + dy, pz_bot) * cheek_proto
            ch.label = f"crown_sheave_cheek_{tag}_{cside}"
            parts.append(ch)

    # Top crown maintenance deck safety-yellow perimeter handrails
    rail_len = 12200.0
    rail_h = 1150.0
    post_proto = bd.Box(80.0, 80.0, rail_h, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    M.apply_look(post_proto, M.safety_yellow())
    bar_x = bd.Box(rail_len, 80.0, 80.0)
    bar_y = bd.Box(80.0, rail_len - 200.0, 80.0)
    M.apply_look(bar_x, M.safety_yellow())
    M.apply_look(bar_y, M.safety_yellow())

    for side, y_pos in (("port", 6150.0), ("stbd", -6150.0)):
        b = bd.Pos(0, y_pos, z_deck + rail_h + 40.0) * bar_x
        b.label = f"crown_handrail_{side}"
        parts.append(b)
        for i in range(5):
            px = -rail_len / 2.0 + 120.0 + i * ((rail_len - 240.0) / 4.0)
            p = bd.Pos(px, y_pos, z_deck) * post_proto
            p.label = f"crown_handrail_post_{side}_{i}"
            parts.append(p)
    for side, x_pos in (("front", 6150.0), ("rear", -6150.0)):
        b = bd.Pos(x_pos, 0, z_deck + rail_h + 40.0) * bar_y
        b.label = f"crown_handrail_{side}"
        parts.append(b)

    # 4 corner red aviation obstruction warning beacons
    mast_proto = bd.Cylinder(radius=85.0, height=2200.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    M.apply_look(mast_proto, M.tower_steel())
    beacon_proto = bd.Sphere(radius=210.0)
    M.apply_look(beacon_proto, M.aviation_beacon_red())
    for tag, bx, by in (("fl", 5600.0, 5600.0), ("fr", 5600.0, -5600.0), ("rl", -5600.0, 5600.0), ("rr", -5600.0, -5600.0)):
        bm = bd.Pos(bx, by, z_deck) * mast_proto
        bm.label = f"aviation_beacon_mast_{tag}"
        parts.append(bm)
        bl = bd.Pos(bx, by, z_deck + 2200.0 + 210.0) * beacon_proto
        bl.label = f"aviation_beacon_lamp_{tag}"
        parts.append(bl)

    # Central tapered structural Lightning Arrestor Mast topping out at exactly Z = 146,000 mm
    ped_h = 3800.0
    pedestal = bd.Pos(0, 0, z_deck) * bd.Cone(
        bottom_radius=1350.0,
        top_radius=550.0,
        height=ped_h,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    pedestal.label = "lightning_mast_pedestal"
    M.apply_look(pedestal, M.arm_structural_steel())
    parts.append(pedestal)

    spire_z0 = z_deck + ped_h  # 136,300 mm
    spire_h = D.TOWER_TOTAL_HEIGHT - spire_z0  # 9,700 mm -> exact tip at Z = 146,000 mm!
    spire = bd.Pos(0, 0, spire_z0) * bd.Cone(
        bottom_radius=320.0,
        top_radius=45.0,
        height=spire_h,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    spire.label = "lightning_arrestor_spire"
    M.apply_look(spire, M.machined_rail_steel())
    parts.append(spire)

    return bd.Compound(children=parts, label="tower_crown_module")


@model
def tower_structure():
    """146.0 m Orbital Launch & Integration Tower 2 (OLIT-B) complete static structure."""
    columns = _build_main_columns()
    segments = _build_truss_segments()
    rails = _build_carriage_guide_rails()
    utilities = _build_utility_core_and_cryo_risers()
    drawworks = _build_drawworks_house()
    sqd_bracket = _build_sqd_pivot_bracket()
    crown = _build_crown_and_lightning_mast()

    tower = bd.Compound(
        children=[columns, segments, rails, utilities, drawworks, sqd_bracket, crown],
        label="tower_structure",
    )
    bb = tower.bounding_box()
    assert abs(bb.max.Z - D.TOWER_TOTAL_HEIGHT) < 1.0, f"Expected 146000 mm height, got {bb.max.Z}"
    return tower


if __name__ == "__main__":
    tower_structure()
