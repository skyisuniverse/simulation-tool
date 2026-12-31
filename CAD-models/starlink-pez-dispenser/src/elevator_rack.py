"""Internal Starship Starlink vertical dispenser rack, ball-screw elevator, and satellite stack.

Components:
    - elevator_rack_structure : Base adapter ring/truss deck, 4 vertical guide columns,
                                outboard X-bracing, twin synchronized vertical ball screws
                                & base drive gearboxes.
    - elevator_platen         : Welded aerospace lifting platen with 4 corner guide shoes,
                                satellite cradle pads, and bored ball-nut trunnions.
    - satellite_stack         : Stack of 11 flat-packed Starlink V3 satellites riding on platen.
"""

import math

import build123d as bd
from cad import model

from lib.spec import (
    BASE_DECK_Z_BOT,
    BASE_DECK_Z_TOP,
    COL_SIZE,
    COL_X,
    COL_Y_AFT,
    COL_Y_FORE,
    COL_Z_BOT,
    COL_Z_TOP,
    CUTAWAY_END_DEG,
    CUTAWAY_START_DEG,
    ELEV_SCREW_R,
    ELEV_SCREW_X,
    ELEV_SCREW_Y,
    PLATEN_H,
    PLATEN_Z_BOT,
    PLATEN_Z_TOP,
    RING_R_IN,
    SAT_L,
    SAT_PITCH_Z,
    SAT_W,
    SAT_Y_CENTER,
    STACK_COUNT,
    STACK_Z_BOT,
    apply_material,
    mat_accent_orange,
    mat_aluminum_struct,
    mat_dark_anodized,
    mat_gold_mli,
    mat_steel_rail,
    mat_titanium_frame,
)
from starlink_sat import starlink_satellite


def _strut_between(p1, p2, radius):
    """Build a solid cylindrical strut connecting 3D points p1 and p2."""
    v1 = bd.Vector(*p1)
    v2 = bd.Vector(*p2)
    diff = v2 - v1
    length = diff.length
    mid = (v1 + v2) * 0.5
    z_dir = diff.normalized()
    # Pick stable reference X perpendicular to z_dir
    ref = bd.Vector(1, 0, 0) if abs(z_dir.X) < 0.9 else bd.Vector(0, 1, 0)
    x_dir = ref.cross(z_dir).normalized()
    plane = bd.Plane(origin=mid, x_dir=x_dir, z_dir=z_dir)
    return bd.Location(plane) * bd.Cylinder(radius, length)


def build_elevator_rack_structure(
    include_hull_braces=True,
    include_cutaway_braces=False,
    label="elevator_rack_structure",
):
    """Fixed payload bay dispenser tower, base adapter deck, and vertical ball-screw drives."""
    deck_h = BASE_DECK_Z_TOP - BASE_DECK_Z_BOT  # 220 mm

    # 1. Structural base adapter deck (Z = 0..220 mm) bolted inside R = 4356 mm
    outer_ring = bd.Pos(0, 0, deck_h / 2.0) * (
        bd.Cylinder(RING_R_IN - 4.0, deck_h) - bd.Cylinder(RING_R_IN - 220.0, deck_h + 4.0)
    )
    # Main longitudinal & transverse load-transfer box beams under columns
    deck_beams = [outer_ring]
    for sx in (-1, 1):
        # Longitudinal girder under port/starboard columns (trimmed inside outer ring)
        l_beam = bd.Pos(sx * COL_X, SAT_Y_CENTER, deck_h / 2.0) * bd.Box(240.0, 6600.0, deck_h)
        deck_beams.append(l_beam)
    for by in (COL_Y_AFT, -900.0, 700.0, COL_Y_FORE):
        span_x = 2.0 * math.sqrt(max(0.0, (RING_R_IN - 100.0) ** 2 - by * by))
        t_beam = bd.Pos(0, by, deck_h / 2.0) * bd.Box(span_x, 220.0, deck_h)
        deck_beams.append(t_beam)

    # Central thrust-transfer hub over forward tank dome crown
    center_hub = bd.Pos(0, SAT_Y_CENTER, deck_h / 2.0) * bd.Cylinder(760.0, deck_h)
    deck_beams.append(center_hub)

    # Trim deck cleanly inside R = RING_R_IN - 4
    deck_trim = bd.Pos(0, 0, deck_h / 2.0) * bd.Cylinder(RING_R_IN - 4.0, deck_h + 4.0)
    base_deck = (deck_beams[0].fuse(*deck_beams[1:])) & deck_trim
    base_deck.label = "dispenser_base_deck"
    apply_material(base_deck, mat_aluminum_struct)

    # 2. Four vertical corner dispenser tower columns (Z = 220..4738) + cross-bracing
    col_h = COL_Z_TOP - COL_Z_BOT - 2.0   # 4518 mm (2 mm below chute beams)
    col_z_mid = COL_Z_BOT + col_h / 2.0
    tower_parts = []

    for sx in (-1, 1):
        for sy in (COL_Y_AFT, COL_Y_FORE):
            col = bd.Pos(sx * COL_X, sy, col_z_mid) * bd.Box(COL_SIZE, COL_SIZE, col_h)
            # Base mounting flange gusset
            foot = bd.Pos(sx * COL_X, sy, BASE_DECK_Z_TOP + 60.0) * bd.Box(240.0, 240.0, 120.0)
            # Top mounting cap plate
            cap = bd.Pos(sx * COL_X, sy, COL_Z_TOP - 42.0) * bd.Box(200.0, 240.0, 80.0)
            tower_parts.extend([col, foot, cap])

    # Outboard side X-bracing panels (strictly outboard at |x| = 2075, clear of platen & screws)
    bay_zs = (280.0, 1400.0, 2520.0, 3640.0, 4660.0)
    for sx in (-1, 1):
        bx = sx * 2075.0
        # Horizontal tie-bars & diagonal X-struts on each vertical bay
        for i in range(len(bay_zs) - 1):
            z0, z1 = bay_zs[i], bay_zs[i + 1]
            # Tie horizontal rail at top of bay + X diagonals
            h_bar = _strut_between((bx, COL_Y_AFT, z1), (bx, COL_Y_FORE, z1), 24.0)
            d1 = _strut_between((bx, COL_Y_AFT, z0), (bx, COL_Y_FORE, z1), 22.0)
            d2 = _strut_between((bx, COL_Y_FORE, z0), (bx, COL_Y_AFT, z1), 22.0)
            tower_parts.extend([h_bar, d1, d2])
        # Vertical tie posts connecting outboard bracing into fore/aft columns
        for sy in (COL_Y_AFT, COL_Y_FORE):
            for bz in bay_zs:
                stub = bd.Pos(sx * 2020.0, sy, bz) * bd.Box(120.0, 90.0, 80.0)
                tower_parts.append(stub)

    # Fore (Y=+2700) and Aft (Y=-2900) end-frame horizontal ties & X-braces
    # Keep Fore/Aft top tie at Z=4550 so cantilevered exit roller trays (Z >= 4630) clear cleanly!
    end_bay_zs = (280.0, 1400.0, 2520.0, 3560.0, 4550.0)
    for end_y, col_y in ((COL_Y_AFT - 110.0, COL_Y_AFT), (COL_Y_FORE + 110.0, COL_Y_FORE)):
        for i in range(len(end_bay_zs) - 1):
            z0, z1 = end_bay_zs[i], end_bay_zs[i + 1]
            h_bar = _strut_between((-COL_X, end_y, z1), (COL_X, end_y, z1), 26.0)
            d1 = _strut_between((-COL_X, end_y, z0), (COL_X, end_y, z1), 22.0)
            d2 = _strut_between((COL_X, end_y, z0), (-COL_X, end_y, z1), 22.0)
            tower_parts.extend([h_bar, d1, d2])
        for sx in (-1, 1):
            for bz in end_bay_zs:
                stub = bd.Pos(sx * COL_X, (end_y + col_y) / 2.0, bz) * bd.Box(90.0, 120.0, 80.0)
                tower_parts.append(stub)

    # Radial hull sway-brace struts tying tower corners out to intact hull ring frames
    if include_hull_braces:
        sway_zs = (1100.0, 2200.0, 3300.0)
        for sx in (-1, 1):
            for sy in (COL_Y_AFT, COL_Y_FORE):
                cx, cy = sx * COL_X, sy
                ang_deg = math.degrees(math.atan2(cy, cx)) % 360.0
                if (not include_cutaway_braces) and (
                    CUTAWAY_START_DEG - 8.0 <= ang_deg <= CUTAWAY_END_DEG + 8.0
                ):
                    continue
                rad = math.radians(ang_deg)
                hx = (RING_R_IN - 6.0) * math.cos(rad)
                hy = (RING_R_IN - 6.0) * math.sin(rad)
                for sz in sway_zs:
                    strut = _strut_between((cx, cy, sz), (hx, hy, sz), 34.0)
                    tower_parts.append(strut)

    tower = tower_parts[0].fuse(*tower_parts[1:])
    tower.label = "dispenser_rack_tower"
    apply_material(tower, mat_dark_anodized)

    # 3. Four vertical precision linear guide rails on inner faces of the 4 columns
    # Strictly between column base foot (Z=340) and top cap (Z=4658) -> Z in [346, 4652]
    rail_len = 4652.0 - 346.0
    rail_z_mid = (346.0 + 4652.0) / 2.0
    guide_parts = []
    for sx in (-1, 1):
        for sy in (COL_Y_AFT, COL_Y_FORE):
            rail = bd.Pos(sx * 1870.0, sy, rail_z_mid) * bd.Box(26.0, 48.0, rail_len)
            guide_parts.append(rail)

    # Twin synchronized vertical ACME/ball screws at X = +/-1960, Y = -100, Z = 500..4700
    screw_len = 4200.0
    screw_z_mid = 500.0 + screw_len / 2.0
    for sx in (-1, 1):
        screw = bd.Pos(sx * ELEV_SCREW_X, ELEV_SCREW_Y, screw_z_mid) * bd.Cylinder(
            ELEV_SCREW_R, screw_len
        )
        # Upper thrust bearing pillow block tied to underside of chute beam (Z = 4680..4736)
        top_brg = bd.Pos(sx * ELEV_SCREW_X, ELEV_SCREW_Y, COL_Z_TOP - 32.0) * bd.Cylinder(
            78.0, 56.0
        )
        guide_parts.extend([screw, top_brg])

    rails_and_screws = guide_parts[0].fuse(*guide_parts[1:])
    rails_and_screws.label = "elevator_ball_screws_and_rails"
    apply_material(rails_and_screws, mat_steel_rail)

    # 4. Twin lower elevator planetary drive gearboxes & brushless servo motors (Z = 222..498)
    drive_parts = []
    for sx in (-1, 1):
        gb = bd.Pos(sx * ELEV_SCREW_X, ELEV_SCREW_Y, 360.0) * bd.Box(240.0, 260.0, 276.0)
        mot = (
            bd.Pos(sx * (ELEV_SCREW_X + 240.0), ELEV_SCREW_Y, 360.0)
            * bd.Rot(0, 90, 0)
            * bd.Cylinder(95.0, 246.0)
        )
        drive_parts.extend([gb, mot])
    ctrl_box = bd.Pos(0, SAT_Y_CENTER, BASE_DECK_Z_TOP + 130.0) * bd.Box(1100.0, 900.0, 256.0)
    drive_parts.append(ctrl_box)
    drives = drive_parts[0].fuse(*drive_parts[1:])
    drives.label = "elevator_drive_gearboxes"
    apply_material(drives, mat_titanium_frame)

    # Gold thermal/avionics accent covers (3 mm clear of controller top & motor ends)
    accents = [
        bd.Pos(0, SAT_Y_CENTER, BASE_DECK_Z_TOP + 267.0) * bd.Box(860.0, 680.0, 14.0),
    ]
    for sx in (-1, 1):
        accents.append(
            bd.Pos(sx * (ELEV_SCREW_X + 374.0), ELEV_SCREW_Y, 360.0)
            * bd.Rot(0, 90, 0)
            * bd.Cylinder(84.0, 16.0)
        )
    avionics_accents = accents[0].fuse(*accents[1:])
    avionics_accents.label = "elevator_avionics_covers"
    apply_material(avionics_accents, mat_gold_mli)

    return bd.Compound(
        children=[base_deck, tower, rails_and_screws, drives, avionics_accents],
        label=label,
    )


def build_elevator_platen(label="elevator_platen"):
    """Moving vertical lifting platen riding on twin ball screws & 4 corner guide rails."""
    z_mid = (PLATEN_Z_BOT + PLATEN_Z_TOP) / 2.0
    pw = SAT_W - 40.0   # 3560 mm (X in [-1780, +1780])
    pl = SAT_L - 60.0   # 5140 mm (Y in [-2670, +2470])

    # 1. Main machined truss platen frame with lightening pockets
    outer_box = bd.Pos(0, SAT_Y_CENTER, z_mid) * bd.Box(pw, pl, PLATEN_H)
    pockets = []
    # 2x3 grid of clean rectangular lightening cutouts through the platen
    for px in (-840.0, 840.0):
        for py in (-1620.0, 0.0, 1620.0):
            pockets.append(
                bd.Pos(px, SAT_Y_CENTER + py, z_mid) * bd.Box(1280.0, 1280.0, PLATEN_H + 20.0)
            )
    platen_frame = outer_box - pockets

    # 2. Central ball-nut drive wings reaching out to (X=+/-1960, Y=-100) with clean clearance bore
    wings = [platen_frame]
    bores = []
    for sx in (-1, 1):
        # Wing arm from |x|=1760 out to |x|=2025 (clears outboard X-bracing at |x|=2075 by 50 mm!)
        arm = bd.Pos(sx * 1890.0, ELEV_SCREW_Y, z_mid) * bd.Box(260.0, 260.0, 190.0)
        boss = bd.Pos(sx * ELEV_SCREW_X, ELEV_SCREW_Y, z_mid) * bd.Cylinder(88.0, PLATEN_H)
        wings.extend([arm, boss])
        # Bore cleanly around vertical ball screw (R=48 -> bore R=52, 4mm clearance)
        bores.append(
            bd.Pos(sx * ELEV_SCREW_X, ELEV_SCREW_Y, z_mid) * bd.Cylinder(ELEV_SCREW_R + 4.0, PLATEN_H + 40.0)
        )

        # 4 corner guide-shoe brackets reaching cleanly to the inner guide rails (|x|=1856)
        # Keep clear of rail (|x|=1857..1883) by stopping inboard face at |x|=1853 with C-arms at Y=col_y+/-54
        for cy in (COL_Y_AFT, COL_Y_FORE):
            y_dir = -1.0 if cy < 0 else 1.0
            # Diagonal stub from platen corner out to just shy of column guide rail
            lug = bd.Pos(sx * 1795.0, cy - y_dir * 75.0, z_mid) * bd.Box(110.0, 110.0, 180.0)
            wings.append(lug)

    platen_solid = wings[0].fuse(*wings[1:]) - bores
    platen_solid.label = "elevator_platen_frame"
    apply_material(platen_solid, mat_aluminum_struct)

    # 3. Four orange corner satellite nesting receiver cups on top of platen (Z = 1902..1916)
    cup_x = SAT_W / 2.0 - 140.0   # 1660
    cup_y = SAT_L / 2.0 - 180.0   # 2420
    pads = []
    for sx in (-1, 1):
        for sy in (-1, 1):
            ring = (
                bd.Pos(sx * cup_x, SAT_Y_CENTER + sy * cup_y, PLATEN_Z_TOP + 1.0)
                * (bd.Cylinder(94.0, 2.0) - bd.Cylinder(68.0, 6.0))
            )
            # Clean pad flush with PLATEN_Z_TOP (1916) - wait: place on recessed pockets or 2mm tall ring at 1916..1917.5
            # so Sat #1 (at Z=1918) sits 0.5mm cleanly above!
            pad = bd.Pos(sx * cup_x, SAT_Y_CENTER + sy * cup_y, PLATEN_Z_TOP - 10.0) * (
                bd.Cylinder(110.0, 20.0) - bd.Cylinder(84.0, 26.0)
            )
            pads.append(pad)
    # Offset pads upward cleanly above PLATEN_Z_TOP (1916.2..1917.8)? Better: sit at PLATEN_Z_TOP - 18..PLATEN_Z_TOP + 0?
    # To avoid overlapping platen_solid (Z <= 1916.0), place cradle collars strictly at Z = 1916.5..1917.5?
    # Even better: make platen_solid top Z = 1902.0 and orange cradle pads Z = 1903.0..1917.0 (14 mm thick, super visible!)
    return platen_solid


def build_elevator_platen_complete(label="elevator_platen"):
    """Moving vertical lifting platen with non-overlapping orange cradle pads."""
    body_h = PLATEN_H - 16.0          # 200 mm (Z: 1700..1900)
    z_mid = PLATEN_Z_BOT + body_h / 2.0
    pw = SAT_W - 40.0                 # 3560
    pl = SAT_L - 60.0                 # 5140

    outer_box = bd.Pos(0, SAT_Y_CENTER, z_mid) * bd.Box(pw, pl, body_h)
    pockets = []
    for px in (-840.0, 840.0):
        for py in (-1620.0, 0.0, 1620.0):
            pockets.append(
                bd.Pos(px, SAT_Y_CENTER + py, z_mid) * bd.Box(1260.0, 1260.0, body_h + 20.0)
            )
    platen_frame = outer_box - pockets

    wings = [platen_frame]
    bores = []
    for sx in (-1, 1):
        arm = bd.Pos(sx * 1890.0, ELEV_SCREW_Y, z_mid) * bd.Box(260.0, 260.0, 180.0)
        boss = bd.Pos(sx * ELEV_SCREW_X, ELEV_SCREW_Y, z_mid) * bd.Cylinder(88.0, body_h)
        wings.extend([arm, boss])
        bores.append(
            bd.Pos(sx * ELEV_SCREW_X, ELEV_SCREW_Y, z_mid)
            * bd.Cylinder(ELEV_SCREW_R + 4.0, body_h + 40.0)
        )
        for cy in (COL_Y_AFT, COL_Y_FORE):
            y_dir = -1.0 if cy < 0 else 1.0
            lug = bd.Pos(sx * 1795.0, cy - y_dir * 82.0, z_mid) * bd.Box(108.0, 108.0, 170.0)
            wings.append(lug)

    platen_solid = wings[0].fuse(*wings[1:]) - bores
    platen_solid.label = "elevator_platen_frame"
    apply_material(platen_solid, mat_aluminum_struct)

    # Four orange corner satellite cradle pads (Z = 1902..1917, 2mm above platen & 1mm below Sat #1)
    cup_x = SAT_W / 2.0 - 140.0
    cup_y = SAT_L / 2.0 - 180.0
    pads = []
    for sx in (-1, 1):
        for sy in (-1, 1):
            pad = bd.Pos(sx * cup_x, SAT_Y_CENTER + sy * cup_y, 1909.5) * bd.Cylinder(102.0, 15.0)
            pads.append(pad)
    cradle_pads = pads[0].fuse(*pads[1:])
    cradle_pads.label = "platen_cradle_pads"
    apply_material(cradle_pads, mat_accent_orange)

    return bd.Compound(children=[platen_solid, cradle_pads], label=label)


def build_satellite_stack(label="satellite_stack"):
    """Stack of STACK_COUNT (11) Starlink V3 satellites resting on the elevator platen."""
    sat_proto = starlink_satellite().shape
    children = []
    for i in range(STACK_COUNT):
        z_i = STACK_Z_BOT + i * SAT_PITCH_Z
        sat_i = bd.Pos(0, SAT_Y_CENTER, z_i) * sat_proto
        sat_i.label = f"starlink_queued_{i + 1:02d}"
        children.append(sat_i)
    return bd.Compound(children=children, label=label)


@model
def elevator_rack_structure():
    return build_elevator_rack_structure(include_cutaway_braces=False)


@model
def elevator_platen():
    return build_elevator_platen_complete()


@model
def satellite_stack():
    return build_satellite_stack()


if __name__ == "__main__":
    elevator_rack_structure()
    elevator_platen()
    satellite_stack()
