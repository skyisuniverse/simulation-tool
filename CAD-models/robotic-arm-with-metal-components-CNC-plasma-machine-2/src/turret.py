"""Link 1: Rotating Turret (100% flat CNC-plasma-cut steel weldment + J2 belt drive).

Carries the J2 shoulder axis at (X_J2=110, Y=0, Z_J2=460) on twin 8 mm cheeks
with external UCF208 4-bolt flanged bearings, driven by a NEMA 34 + PLF090
planetary gearbox via a 3:1 HTD 8M timing belt on an adjustable slotted 5 mm
plasma-cut motor mount plate.

Check (8 mm plates): cad model dfm "$ID" --process sheet --material mild_steel --thickness 8 --kerf 1.5
Check (5 mm plates): cad model dfm "$ID" --process sheet --material mild_steel --thickness 5 --kerf 1.5
"""

import math
import build123d as bd
from cad import model

from cots import (
    bearing_ucf208,
    drive_nema34_plf090,
    make_htd_pulley,
    make_shaft,
    make_timing_belt,
)
from lib.plasma_plate import (
    bolt_circle_points,
    bolt_square_points,
    circle_face,
    extrude_plate,
    polygon_filleted_face,
    rect_face,
    rounded_rect_face,
    slotted_gearbox_cutouts,
    stadium_slot_face,
)
from lib.spec import (
    BASE_CABLE_BORE,
    HOLE_M6,
    HOLE_M10,
    HOLE_M12,
    J1_SLEW_OUT_BCD,
    J2_BELT_W,
    J2_BELT_Y,
    J2_MOTOR_X,
    J2_MOTOR_Z,
    J2_PULLEY_BIG_D,
    J2_PULLEY_SM_D,
    J2_SHAFT_D,
    J2_UCF_BOLT_SQ,
    PLF090_BOLT_SQ,
    PLF090_PILOT_D,
    T_HEAVY,
    T_STD,
    TAB_UNDERCUT,
    TURRET_FLOOR_Z,
    TURRET_IN_W,
    TURRET_OUT_W,
    TURRET_REAR_X,
    X_J2,
    Z_J2,
)

# Turret geometric coordinates
Z_FLOOR_TOP = TURRET_FLOOR_Z + T_HEAVY          # 272.0 mm
CHEEK_IN_Y = TURRET_IN_W / 2.0                  # 90.0 mm
CHEEK_C_Y = CHEEK_IN_Y + T_HEAVY / 2.0          # 94.0 mm
CHEEK_OUT_Y = TURRET_OUT_W / 2.0                # 98.0 mm

CHEEK_TAB_XS = (-158.0, 0.0, 146.0)             # 3 bottom tabs clearing J1 slew bolts!
CHEEK_TAB_W = 30.0
SHOULDER_BOSS_R = 92.0                          # >= 72.1 + 6.5 + 13 mm edge margin for UCF208!

# Rear closing bulkhead (8 mm, X = -228..-220)
REAR_BH_X = -220.0                              # Inner face X=-220, outer X=-228, center X=-224
REAR_BH_H = 152.0                               # Z = 272 .. 424 mm
REAR_BH_Z_TABS = (318.0, 382.0)                 # Side tab Z coords into cheeks

# Front tie plate (8 mm horizontal plate, Z = 300..308, clears Lower Arm at all J2 angles!)
FRONT_TIE_Z = 300.0
FRONT_TIE_X_MIN = 112.0
FRONT_TIE_X_MAX = 186.0

# Outboard J2 motor mount standoff gussets (+Y side, 8 mm thick, Y = +98..+130)
J2_GUSSET_FRONT_X = -58.0                       # Centerline X of front motor standoff
J2_GUSSET_XS = (REAR_BH_X - T_HEAVY / 2.0, J2_GUSSET_FRONT_X)  # -224.0, -58.0
J2_MPLATE_Y_IN = 130.0                          # Inner face of 5 mm J2 motor plate (Y = 130..135)


@model
def turret_floor_plate():
    """8 mm turret floor plate bolted to J1 slewing outer ring (Z = 264..272)."""
    pts = [
        (-242.0, -148.0),
        (80.0, -148.0),
        (198.0, -118.0),
        (198.0, 118.0),
        (80.0, 150.0),
        (-242.0, 150.0),
    ]
    outer = polygon_filleted_face(pts, 18.0)
    holes = [circle_face(0.0, 0.0, BASE_CABLE_BORE)]

    # 12x M10 (11 mm) bolts on J1_SLEW_OUT_BCD (clocked 15 deg)
    for bx, by in bolt_circle_points(0.0, 0.0, J1_SLEW_OUT_BCD, 12, start_angle_deg=15.0):
        holes.append(circle_face(bx, by, HOLE_M10))

    # 3 bottom tab slots per Turret Cheek (at Y = +-CHEEK_C_Y)
    for tx in CHEEK_TAB_XS:
        holes.append(stadium_slot_face(tx, CHEEK_C_Y, CHEEK_TAB_W, T_HEAVY, angle_deg=0.0))
        holes.append(stadium_slot_face(tx, -CHEEK_C_Y, CHEEK_TAB_W, T_HEAVY, angle_deg=0.0))

    # 2 slots for Rear Bulkhead (X = -224, Y = +-46)
    for sy in (-46.0, 46.0):
        holes.append(stadium_slot_face(REAR_BH_X - T_HEAVY / 2.0, sy, 30.0, T_HEAVY, angle_deg=90.0))

    # 2 slots for outboard J2 motor standoff gussets (+Y side, at X = -216 and -64, Y = +116)
    for gx in J2_GUSSET_XS:
        holes.append(stadium_slot_face(gx, 116.0, 22.0, T_HEAVY, angle_deg=90.0))

    return extrude_plate(outer, T_HEAVY, holes=holes, label="turret_floor_plate")


def _turret_cheek_body_clean(is_right=True):
    """8 mm turret cheek ending at X=-220 with rear tabs into the extended rear bulkhead."""
    y_j2 = Z_J2 - Z_FLOOR_TOP               # 188.0 mm
    y_rear = 158.0                          # Z = 430 mm

    # Clean convex hull around base (-220..192, 0), rear top (-220, 158), and circular shoulder boss (110, 188, R=92)
    with bd.BuildSketch() as sk:
        with bd.BuildLine():
            bd.Polyline(
                (REAR_BH_X, 0.0),
                (192.0, 0.0),
                (192.0, y_j2 - 36.0),
                (X_J2, y_j2),
                (REAR_BH_X, y_rear),
                close=True,
            )
        bd.make_face()
        with bd.Locations((X_J2, y_j2)):
            bd.Circle(SHOULDER_BOSS_R)
        # Smooth tangent shoulder bridge from rear top (-220, 158) up onto shoulder boss top
        with bd.BuildLine():
            bd.Polyline(
                (REAR_BH_X, y_rear),
                (X_J2 - 12.0, y_j2 + SHOULDER_BOSS_R - 1.0),
                (X_J2, y_j2),
                close=True,
            )
        bd.make_face()
        # Smooth front tangent bridge from (192, 0) up onto shoulder boss front
        with bd.BuildLine():
            bd.Polyline(
                (192.0, 0.0),
                (X_J2 + SHOULDER_BOSS_R - 1.0, y_j2 - 12.0),
                (X_J2, y_j2),
                close=True,
            )
        bd.make_face()

    outer = sk.face()
    tab_d = T_HEAVY - TAB_UNDERCUT  # 7.5 mm
    tabs = [
        rect_face(tx, -tab_d / 2.0 + 1.0, CHEEK_TAB_W, tab_d + 2.0)
        for tx in CHEEK_TAB_XS
    ]
    # 2 rear tabs (protruding in -X from REAR_BH_X=-220 into turret_rear_bulkhead)
    for tz in REAR_BH_Z_TABS:
        tabs.append(
            rect_face(REAR_BH_X - tab_d / 2.0 + 1.0, tz - Z_FLOOR_TOP, tab_d + 2.0, 28.0)
        )

    holes = [circle_face(X_J2, y_j2, 56.0)]
    for bx, by in bolt_square_points(X_J2, y_j2, J2_UCF_BOLT_SQ):
        holes.append(circle_face(bx, by, HOLE_M12))

    # Front tie plate slot
    holes.append(
        stadium_slot_face(
            (FRONT_TIE_X_MIN + FRONT_TIE_X_MAX) / 2.0,
            FRONT_TIE_Z + T_HEAVY / 2.0 - Z_FLOOR_TOP,
            34.0,
            T_HEAVY,
            angle_deg=0.0,
        )
    )

    if is_right:
        # Motor pass-through window (X = -194..-86, local Y = 35..131)
        holes.append(rounded_rect_face(J2_MOTOR_X, J2_MOTOR_Z - Z_FLOOR_TOP, 108.0, 96.0, 18.0))
        # Front J2 motor standoff gusset slot at X = -58 (28 mm from window right edge -86 -> 23.6 mm web!)
        holes.append(stadium_slot_face(-58.0, J2_MOTOR_Z - Z_FLOOR_TOP, 44.0, T_HEAVY, angle_deg=90.0))
    else:
        holes.append(rounded_rect_face(J2_MOTOR_X, J2_MOTOR_Z - Z_FLOOR_TOP, 96.0, 88.0, 20.0))

    label = "turret_cheek_right" if is_right else "turret_cheek_left"
    return extrude_plate(outer, T_HEAVY, holes=holes, tabs=tabs, label=label)


@model
def turret_cheek_right():
    """8 mm right (+Y) turret shoulder cheek with J2 motor window & UCF208 pattern."""
    return _turret_cheek_body_clean(is_right=True)


@model
def turret_cheek_left():
    """8 mm left (-Y) turret shoulder cheek with UCF208 pattern."""
    return _turret_cheek_body_clean(is_right=False)


@model
def turret_rear_bulkhead():
    """8 mm rear turret closing bulkhead + integrated rear J2 motor mount standoff.

    Spans Y = -104 .. +130 mm (extends outboard on +Y to support the J2 motor plate!)
    and Z = 272 .. 430 mm (local X = world Y, local Y = world Z - Z_FLOOR_TOP).
    """
    h = 158.0  # Z = 272 .. 430 mm
    x_min, x_max = -108.0, J2_MPLATE_Y_IN  # -108 .. +130 mm (238 mm wide, >= 9.65 mm slot margin!)
    outer = rect_face((x_min + x_max) / 2.0, h / 2.0, x_max - x_min, h)

    tab_d_floor = T_HEAVY - TAB_UNDERCUT  # 7.5 mm into 8 mm floor
    tab_d_mplate = T_STD - TAB_UNDERCUT   # 4.5 mm into 5 mm J2 motor plate
    tabs = [
        # Bottom tabs into turret_floor_plate (at Y = -46, +46, +116)
        rect_face(-46.0, -tab_d_floor / 2.0 + 1.0, 30.0, tab_d_floor + 2.0),
        rect_face(46.0, -tab_d_floor / 2.0 + 1.0, 30.0, tab_d_floor + 2.0),
        rect_face(116.0, -tab_d_floor / 2.0 + 1.0, 22.0, tab_d_floor + 2.0),
        # Outboard +Y tab into 5 mm J2 motor plate (at Y = +130, Z_local = 83)
        rect_face(x_max + tab_d_mplate / 2.0 - 1.0, J2_MOTOR_Z - Z_FLOOR_TOP, tab_d_mplate + 2.0, 44.0),
    ]

    holes = [
        # Lightening / umbilical cable entry window in center
        rounded_rect_face(0.0, h / 2.0, 84.0, 76.0, 18.0),
    ]
    # Slots receiving the rear tabs of left & right turret cheeks (at local X = +-CHEEK_C_Y)
    for tz in REAR_BH_Z_TABS:
        holes.append(stadium_slot_face(-CHEEK_C_Y, tz - Z_FLOOR_TOP, 28.0, T_HEAVY, angle_deg=90.0))
        holes.append(stadium_slot_face(CHEEK_C_Y, tz - Z_FLOOR_TOP, 28.0, T_HEAVY, angle_deg=90.0))

    return extrude_plate(outer, T_HEAVY, holes=holes, tabs=tabs, label="turret_rear_bulkhead")


@model
def turret_front_tie():
    """8 mm front cross-tie plate between turret cheeks (Z = 300..308)."""
    w = FRONT_TIE_X_MAX - FRONT_TIE_X_MIN   # 74.0 mm
    h = TURRET_IN_W                         # 180.0 mm
    outer = rect_face(0.0, 0.0, w, h)
    tab_d = T_HEAVY - TAB_UNDERCUT          # 7.5 mm
    tabs = [
        rect_face(0.0, h / 2.0 + tab_d / 2.0 - 1.0, 34.0, tab_d + 2.0),
        rect_face(0.0, -h / 2.0 - tab_d / 2.0 + 1.0, 34.0, tab_d + 2.0),
    ]
    return extrude_plate(outer, T_HEAVY, tabs=tabs, label="turret_front_tie")


@model
def turret_j2_motor_gusset_front():
    """8 mm front standoff gusset supporting the outboard J2 motor plate (+Y, X=-58)."""
    # Local X = Y - CHEEK_OUT_Y (0 .. 32 mm), Local Y = Z - Z_FLOOR_TOP (0 .. 158 mm)
    span = J2_MPLATE_Y_IN - CHEEK_OUT_Y     # 32.0 mm
    h = 158.0                               # Z = 272 .. 430 mm
    outer = rect_face(span / 2.0, h / 2.0, span, h)
    tab_d_cheek = T_HEAVY - TAB_UNDERCUT    # 7.5 mm into +Y cheek & floor
    tab_d_mplate = T_STD - TAB_UNDERCUT     # 4.5 mm into 5 mm motor plate
    tabs = [
        rect_face(span / 2.0, -tab_d_cheek / 2.0 + 1.0, 22.0, tab_d_cheek + 2.0),
        rect_face(-tab_d_cheek / 2.0 + 1.0, J2_MOTOR_Z - Z_FLOOR_TOP, tab_d_cheek + 2.0, 44.0),
        rect_face(span + tab_d_mplate / 2.0 - 1.0, J2_MOTOR_Z - Z_FLOOR_TOP, tab_d_mplate + 2.0, 44.0),
    ]
    return extrude_plate(outer, T_HEAVY, tabs=tabs, label="turret_j2_motor_gusset_front")


@model
def turret_j2_motor_plate():
    """5 mm tension-adjustable J2 belt-drive motor plate (Y = +130..+135)."""
    # Local X = world X (-234 .. -48 -> width 186 mm), Local Y = world Z - Z_FLOOR_TOP (4 .. 162 -> height 158 mm)
    x_min, x_max = -234.0, -48.0
    y_min, y_max = 4.0, 162.0
    cx = (x_min + x_max) / 2.0              # -141.0 mm
    cy = (y_min + y_max) / 2.0              # 83.0 mm
    outer = rounded_rect_face(cx, cy, x_max - x_min, y_max - y_min, 12.0)

    # Slotted PLF090 mount (+-7 mm belt-tension travel along X!)
    holes = slotted_gearbox_cutouts(
        J2_MOTOR_X,
        J2_MOTOR_Z - Z_FLOOR_TOP,
        PLF090_PILOT_D,
        PLF090_BOLT_SQ,
        HOLE_M6,
        travel_mm=14.0,
        slide_angle_deg=0.0,
    )
    # 8.7 mm slots receiving rear bulkhead (X = -224) and front standoff gusset (X = -58)
    holes.append(stadium_slot_face(REAR_BH_X - T_HEAVY / 2.0, J2_MOTOR_Z - Z_FLOOR_TOP, 44.0, T_HEAVY, angle_deg=90.0))
    holes.append(stadium_slot_face(-58.0, J2_MOTOR_Z - Z_FLOOR_TOP, 44.0, T_HEAVY, angle_deg=90.0))

    return extrude_plate(outer, T_STD, holes=holes, label="turret_j2_motor_plate", accent=True)


def _assemble_turret(include_cots=True):
    """Compose Link 1 rotating turret in world coordinates at J1 = 0."""
    # Update turret_floor_plate front gusset slot X to match X=-58 and rear bulkhead X=-224!
    floor = bd.Pos(0, 0, TURRET_FLOOR_Z) * turret_floor_plate().shape
    floor.label = "turret_floor_plate"

    # Right cheek (+Y, spans Y = +90 .. +98): local X -> +X, local Y -> +Z, thickness -> -Y so put at +98
    cr = (
        bd.Pos(0, CHEEK_OUT_Y, Z_FLOOR_TOP)
        * bd.Rot(90, 0, 0)
        * turret_cheek_right().shape
    )
    cr.label = "turret_cheek_right"

    # Left cheek (-Y, spans Y = -98 .. -90): put at Y = -90 with Rot(90,0,0) -> thickness goes -Y to -98
    cl = (
        bd.Pos(0, -CHEEK_IN_Y, Z_FLOOR_TOP)
        * bd.Rot(90, 0, 0)
        * turret_cheek_left().shape
    )
    cl.label = "turret_cheek_left"

    # Rear bulkhead (spans X = -228 .. -220): local X -> +Y, local Y -> +Z, local Z -> +X
    rb = (
        bd.Pos(REAR_BH_X - T_HEAVY, 0, Z_FLOOR_TOP)
        * bd.Rot(0, 90, 0)
        * bd.Rot(0, 0, 90)
        * turret_rear_bulkhead().shape
    )
    rb.label = "turret_rear_bulkhead"

    # Front tie plate (Z = 300..308, X = 112..186)
    ft = (
        bd.Pos((FRONT_TIE_X_MIN + FRONT_TIE_X_MAX) / 2.0, 0, FRONT_TIE_Z)
        * turret_front_tie().shape
    )
    ft.label = "turret_front_tie"

    # Front outboard J2 motor standoff gusset (X = -62 .. -54, Y = +98..+130, Z = 272..430)
    fg = (
        bd.Pos(-58.0 - T_HEAVY / 2.0, CHEEK_OUT_Y, Z_FLOOR_TOP)
        * bd.Rot(0, 90, 0)
        * bd.Rot(0, 0, 90)
        * turret_j2_motor_gusset_front().shape
    )
    fg.label = "turret_j2_motor_gusset_front"

    # 5 mm outboard J2 motor plate (Y = +130..+135): local Z -> -Y so put at Y=+135
    mp = (
        bd.Pos(0, J2_MPLATE_Y_IN + T_STD, Z_FLOOR_TOP)
        * bd.Rot(90, 0, 0)
        * turret_j2_motor_plate().shape
    )
    mp.label = "turret_j2_motor_plate"

    children = [floor, cr, cl, rb, ft, fg, mp]

    if include_cots:
        # Twin UCF208 4-bolt flanged bearings on outer faces of Turret Cheeks (Y = +-98)
        ucf = bearing_ucf208().shape
        # +Y bearing: Z=0 at Y=+98, protrudes +Y to +138 -> Rot(-90, 0, 0) maps +Z to +Y
        b_right = bd.Pos(X_J2, CHEEK_OUT_Y, Z_J2) * bd.Rot(-90, 0, 0) * ucf
        b_right.label = "j2_bearing_right"
        b_left = bd.Pos(X_J2, -CHEEK_OUT_Y, Z_J2) * bd.Rot(90, 0, 0) * ucf
        b_left.label = "j2_bearing_left"
        children.extend([b_right, b_left])

        # J2 NEMA 34 + PLF090 drive mounted on inner face of J2 motor plate (Y = +130, shaft +Y!)
        j2_drv = (
            bd.Pos(J2_MOTOR_X, J2_MPLATE_Y_IN, J2_MOTOR_Z)
            * bd.Rot(-90, 0, 0)
            * drive_nema34_plf090().shape
        )
        j2_drv.label = "j2_drive_motor"
        children.append(j2_drv)

        # J2 driver 20T HTD 8M pulley on motor shaft at Y = J2_BELT_Y (+157)
        p_sm = (
            bd.Pos(J2_MOTOR_X, J2_BELT_Y, J2_MOTOR_Z)
            * bd.Rot(-90, 0, 0)
            * make_htd_pulley(J2_PULLEY_SM_D, J2_BELT_W, 20.0, "j2_pulley_driver_20t")
        )
        children.append(p_sm)

        # J2 HTD 8M timing belt (lies in XZ plane at Y = J2_BELT_Y)
        # Build in XY (X=world X, Y=world Z) then Rot(90, 0, 0) maps +Y -> +Z, +Z -> -Y!
        belt_xy = make_timing_belt(
            (J2_MOTOR_X, J2_MOTOR_Z),
            J2_PULLEY_SM_D / 2.0,
            (X_J2, Z_J2),
            J2_PULLEY_BIG_D / 2.0,
            J2_BELT_W,
            4.5,
            "j2_htd8m_belt",
        )
        belt = bd.Pos(0, J2_BELT_Y, 0) * bd.Rot(90, 0, 0) * belt_xy
        children.append(belt)

    return bd.Compound(children=children, label="turret_assembly")


@model
def turret_structure():
    """Link 1 rotating turret: 100% CNC-plasma-cut steel plates only."""
    return _assemble_turret(include_cots=False)


@model
def turret_assembly():
    """Link 1 rotating turret with UCF208 bearings, J2 drive motor, and HTD 8M belt."""
    return _assemble_turret(include_cots=True)


if __name__ == "__main__":
    turret_structure()
    turret_assembly()
