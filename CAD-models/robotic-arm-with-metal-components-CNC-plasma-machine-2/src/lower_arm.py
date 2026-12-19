"""Link 2: Lower Arm Closed Box-Section Weldment (100% flat CNC-plasma-cut steel).

Spans J2 shoulder (110, 0, 460) to J3 elbow (110, 0, 1020) (L2 = 560 mm).
Built from twin 8 mm side cheeks with 8->5 tab-and-slot interlocks into 5 mm
front/rear truss-windowed skins, internal 5 mm stiffening ribs, twin 8 mm
outboard J3 motor standoffs, and an adjustable slotted 5 mm J3 motor mount
driving a 3:1 HTD 5M belt on the -Y side.

Check: cad model dfm "$ID" --process sheet --material mild_steel --kerf 1.5
"""

import build123d as bd
from cad import model

from cots import (
    bearing_ucf206,
    drive_nema34_plf090,
    make_htd_pulley,
    make_shaft,
    make_shaft_collar,
    make_timing_belt,
)
from lib.plasma_plate import (
    bolt_circle_points,
    bolt_square_points,
    circle_face,
    extrude_plate,
    rect_face,
    rounded_rect_face,
    slotted_gearbox_cutouts,
    stadium_slot_face,
)
from lib.spec import (
    HOLE_M6,
    HOLE_M10,
    J2_BELT_W,
    J2_BELT_Y,
    J2_PULLEY_BIG_D,
    J2_SHAFT_D,
    J2_UCF_H,
    J3_BELT_W,
    J3_BELT_Y,
    J3_MOTOR_X,
    J3_MOTOR_Z,
    J3_PULLEY_BIG_D,
    J3_PULLEY_SM_D,
    J3_UCF_BOLT_SQ,
    L2,
    L2_IN_W,
    L2_OUT_W,
    PLF090_BOLT_SQ,
    PLF090_PILOT_D,
    T_HEAVY,
    T_STD,
    TAB_UNDERCUT,
    TURRET_OUT_W,
    X_J2,
    X_J3,
    Z_J2,
    Z_J3,
)

# Local cheek frame: origin at J2 (X_J2, Z_J2), local X = world X - X_J2, local Y = world Z - Z_J2
CHEEK_IN_Y = L2_IN_W / 2.0                      # 74.0 mm
CHEEK_C_Y = CHEEK_IN_Y + T_HEAVY / 2.0          # 78.0 mm
CHEEK_OUT_Y = L2_OUT_W / 2.0                    # 82.0 mm

R_BOT = 84.0                                    # Shoulder hub boss radius
R_TOP = 76.0                                    # Elbow hub boss radius (>= 11.8 mm margin around UCF206)
BEAM_HALF_X = 72.0                              # Parallel main box X = +-72 mm (144 mm deep!)
SKIN_Y_MIN = 104.0                              # Skin starts well above turret cheek boss (R=92)!
SKIN_Y_MAX = 468.0                              # Skin ends cleanly below elbow boss (560 - 76 = 484)
SKIN_TAB_YS = (152.0, 286.0, 420.0)             # 3x 8->5 tabs along front/rear edges into skins
SKIN_TAB_W = 34.0
SKIN_W = 180.0                                  # Y = -90 .. +90 (7.65 mm > 5 mm margin past 8.7 mm slots!)

# Internal 5 mm stiffening ribs (tab 5->5 into front/rear skins at local Y)
INT_RIB_YS = (118.0, 344.0, 452.0)

# Outboard -Y J3 motor mount (centered on J3_MOTOR_Z - Z_J2 = 210 mm)
J3_MOT_LY = J3_MOTOR_Z - Z_J2                   # 210.0 mm
J3_STANDOFF_YS = (134.0, 286.0)                 # 8 mm horizontal standoff shelves (>=17.6 mm web to window!)
J3_MPLATE_Y_IN = -110.0                         # Inner face of 5 mm J3 motor plate (Y = -115..-110)
J3_MPLATE_H = 186.0                             # Local Y = 117 .. 303 mm
J3_MPLATE_W = 136.0                             # Local X = -68 .. +68 mm


def _lower_arm_cheek_body(is_left=True):
    """8 mm lower arm side cheek in local XY (origin at J2, J3 at (0, 560))."""
    with bd.BuildSketch() as sk:
        # Parallel beam column X = +-72 from Y = 0..560 fused with shoulder & elbow circular bosses
        with bd.Locations((0.0, L2 / 2.0)):
            bd.Rectangle(2.0 * BEAM_HALF_X, L2)
        with bd.Locations((0.0, 0.0)):
            bd.Circle(R_BOT)
        with bd.Locations((0.0, L2)):
            bd.Circle(R_TOP)
    outer = sk.face()

    # 8->5 tabs protruding along front (+X) and rear (-X) beam walls into the 5 mm skins
    tab_d = T_STD - TAB_UNDERCUT  # 4.5 mm
    tabs = []
    for ty in SKIN_TAB_YS:
        tabs.append(rect_face(BEAM_HALF_X + tab_d / 2.0 - 1.0, ty, tab_d + 2.0, SKIN_TAB_W))
        tabs.append(rect_face(-BEAM_HALF_X - tab_d / 2.0 + 1.0, ty, tab_d + 2.0, SKIN_TAB_W))

    holes = [
        # J2 keyed shaft bore (40.4 mm) + 4x M10 drive flange bolts on Ø86 BCD (web = 17.3 mm!)
        circle_face(0.0, 0.0, J2_SHAFT_D + 0.4),
        # J3 UCF206 shaft clearance bore (44 mm)
        circle_face(0.0, L2, 44.0),
    ]
    for bx, by in bolt_circle_points(0.0, 0.0, 86.0, 4, start_angle_deg=45.0):
        holes.append(circle_face(bx, by, HOLE_M10))
    for bx, by in bolt_square_points(0.0, L2, J3_UCF_BOLT_SQ):
        holes.append(circle_face(bx, by, HOLE_M10))

    # Upper truss lightening window (Y = 330 .. 446, width 84, height 110 -> >= 24 mm webs!)
    holes.append(rounded_rect_face(0.0, 392.0, 84.0, 108.0, 20.0))

    if is_left:
        # J3 motor pass-through window centered at (0, 210): 96 mm wide x 106 mm tall (+-7 mm Z travel)
        holes.append(rounded_rect_face(0.0, J3_MOT_LY, 96.0, 106.0, 18.0))
        # Two horizontal 8.7 mm slots for the twin 8 mm J3 motor standoff shelves
        for sy in J3_STANDOFF_YS:
            holes.append(stadium_slot_face(0.0, sy, 48.0, T_HEAVY, angle_deg=0.0))
    else:
        # Matching lower truss lightening window on +Y cheek (Y = 148 .. 272)
        holes.append(rounded_rect_face(0.0, J3_MOT_LY, 84.0, 118.0, 20.0))

    label = "lower_arm_cheek_left" if is_left else "lower_arm_cheek_right"
    return extrude_plate(outer, T_HEAVY, holes=holes, tabs=tabs, label=label)


@model
def lower_arm_cheek_left():
    """8 mm left (-Y) lower arm cheek with J3 motor window & belt standoff slots."""
    return _lower_arm_cheek_body(is_left=True)


@model
def lower_arm_cheek_right():
    """8 mm right (+Y) lower arm cheek with truss lightening windows."""
    return _lower_arm_cheek_body(is_left=False)


@model
def lower_arm_skin():
    """5 mm front/rear closing skin plate (2x) with 8->5 cheek slots & truss windows.

    Local XY: X = world Y (-90..+90), Y = local arm Z (SKIN_Y_MIN..SKIN_Y_MAX).
    """
    h = SKIN_Y_MAX - SKIN_Y_MIN                 # 364.0 mm
    cy = (SKIN_Y_MIN + SKIN_Y_MAX) / 2.0        # 286.0 mm
    outer = rounded_rect_face(0.0, cy, SKIN_W, h, 8.0)

    holes = []
    # 6x 8.7 mm slots receiving the 8 mm cheek tabs (at X = +-CHEEK_C_Y = +-78)
    for ty in SKIN_TAB_YS:
        holes.append(stadium_slot_face(-CHEEK_C_Y, ty, SKIN_TAB_W, T_HEAVY, angle_deg=90.0))
        holes.append(stadium_slot_face(CHEEK_C_Y, ty, SKIN_TAB_W, T_HEAVY, angle_deg=90.0))

    # 3x 5.7 mm slots receiving internal 5 mm bulkhead ribs (at X = 0)
    for ry in INT_RIB_YS:
        holes.append(stadium_slot_face(0.0, ry, 36.0, T_STD, angle_deg=0.0))

    # 2 generous truss lightening windows between ribs (at Y = 228 and Y = 398)
    holes.append(rounded_rect_face(0.0, 228.0, 96.0, 140.0, 20.0))
    holes.append(rounded_rect_face(0.0, 398.0, 96.0, 62.0, 16.0))

    return extrude_plate(outer, T_STD, holes=holes, label="lower_arm_skin")


@model
def lower_arm_internal_rib():
    """5 mm internal box stiffening bulkhead rib (3x, tabs 5->5 into front/rear skins)."""
    # Local XY: X = world X (-72..+72 -> 144 mm), Y = world Y (-73.5..+73.5 -> 147 mm, 0.5 mm clearance inside cheeks!)
    w = 2.0 * BEAM_HALF_X                       # 144.0 mm
    h = L2_IN_W - 1.0                           # 147.0 mm (clean slip-fit inside 148 mm cheek gap)
    outer = rect_face(0.0, 0.0, w, h)
    tab_d = T_STD - TAB_UNDERCUT                # 4.5 mm
    tabs = [
        rect_face(BEAM_HALF_X + tab_d / 2.0 - 1.0, 0.0, tab_d + 2.0, 36.0),
        rect_face(-BEAM_HALF_X - tab_d / 2.0 + 1.0, 0.0, tab_d + 2.0, 36.0),
    ]
    # Central cable pass-through & lightening bore (Ø64 mm)
    holes = [circle_face(0.0, 0.0, 64.0)]
    return extrude_plate(outer, T_STD, holes=holes, tabs=tabs, label="lower_arm_internal_rib")


@model
def lower_arm_j3_standoff():
    """8 mm horizontal standoff bracket (2x) holding the outboard -Y J3 motor plate."""
    # Local XY: X = world X (-64..+64 -> 128 mm), Y = outboard span (0..28 mm from cheek outer Y=-82 to plate inner Y=-110)
    w = 128.0
    span = abs(J3_MPLATE_Y_IN) - CHEEK_OUT_Y    # 110 - 82 = 28.0 mm
    outer = rect_face(0.0, span / 2.0, w, span)
    tab_d_cheek = T_HEAVY - TAB_UNDERCUT        # 7.5 mm into 8 mm -Y cheek
    tab_d_mplate = T_STD - TAB_UNDERCUT         # 4.5 mm into 5 mm J3 motor plate
    tabs = [
        rect_face(0.0, -tab_d_cheek / 2.0 + 1.0, 48.0, tab_d_cheek + 2.0),
        rect_face(0.0, span + tab_d_mplate / 2.0 - 1.0, 48.0, tab_d_mplate + 2.0),
    ]
    return extrude_plate(outer, T_HEAVY, tabs=tabs, label="lower_arm_j3_standoff")


@model
def lower_arm_j3_motor_plate():
    """5 mm tension-adjustable J3 belt-drive motor plate (Y = -115..-110)."""
    # Local XY: X = world X - X_J2 (-68..+68), Y = world Z - Z_J2 (117..303)
    outer = rounded_rect_face(0.0, J3_MOT_LY, J3_MPLATE_W, J3_MPLATE_H, 12.0)

    # Slotted PLF090 gearbox mount (+-6 mm vertical Z belt-tension travel along 90 deg!)
    holes = slotted_gearbox_cutouts(
        0.0,
        J3_MOT_LY,
        PLF090_PILOT_D,
        PLF090_BOLT_SQ,
        HOLE_M6,
        travel_mm=12.0,
        slide_angle_deg=90.0,
    )
    # Two 8.7 mm slots receiving the twin 8 mm J3 standoff brackets
    for sy in J3_STANDOFF_YS:
        holes.append(stadium_slot_face(0.0, sy, 48.0, T_HEAVY, angle_deg=0.0))

    return extrude_plate(outer, T_STD, holes=holes, label="lower_arm_j3_motor_plate", accent=True)


def _assemble_lower_arm(include_cots=True):
    """Compose Link 2 lower arm in world coordinates at as-built zero pose."""
    # Right cheek (+Y, spans Y = +74 .. +82): Rot(90, 0, 0) maps +Y->+Z, +Z->-Y, so put at Y=+82
    cr = (
        bd.Pos(X_J2, CHEEK_OUT_Y, Z_J2)
        * bd.Rot(90, 0, 0)
        * lower_arm_cheek_right().shape
    )
    cr.label = "lower_arm_cheek_right"

    # Left cheek (-Y, spans Y = -82 .. -74): put at Y=-74 with Rot(90,0,0) -> spans -82..-74
    cl = (
        bd.Pos(X_J2, -CHEEK_IN_Y, Z_J2)
        * bd.Rot(90, 0, 0)
        * lower_arm_cheek_left().shape
    )
    cl.label = "lower_arm_cheek_left"

    # Front (+X) and Rear (-X) 5 mm closing skins (sit flush against X = +-72 -> X = +72..+77 and -77..-72)
    skin_shape = lower_arm_skin().shape
    # Local X -> +Y, local Y -> +Z, local Z (+thickness) -> +X
    sf = (
        bd.Pos(X_J2 + BEAM_HALF_X, 0, Z_J2)
        * bd.Rot(0, 90, 0)
        * bd.Rot(0, 0, 90)
        * skin_shape
    )
    sf.label = "lower_arm_skin_front"

    sr = (
        bd.Pos(X_J2 - BEAM_HALF_X, 0, Z_J2)
        * bd.Rot(0, -90, 0)
        * bd.Rot(0, 0, -90)
        * skin_shape
    )
    sr.label = "lower_arm_skin_rear"

    children = [cr, cl, sf, sr]

    # 3 internal 5 mm stiffening bulkhead ribs
    rib_shape = lower_arm_internal_rib().shape
    for idx, ry in enumerate(INT_RIB_YS, start=1):
        rib = bd.Pos(X_J2, 0, Z_J2 + ry - T_STD / 2.0) * rib_shape
        rib.label = f"lower_arm_internal_rib_{idx}"
        children.append(rib)

    # 2 outboard 8 mm J3 motor standoff brackets (-Y side, Y = -110..-82)
    so_shape = lower_arm_j3_standoff().shape
    for side, sy in (("lower", J3_STANDOFF_YS[0]), ("upper", J3_STANDOFF_YS[1])):
        # Local Y goes 0..28 -> map local +Y to world -Y with Rot(0, 0, 180)
        so = (
            bd.Pos(X_J2, -CHEEK_OUT_Y, Z_J2 + sy - T_HEAVY / 2.0)
            * bd.Rot(0, 0, 180)
            * so_shape
        )
        so.label = f"lower_arm_j3_standoff_{side}"
        children.append(so)

    # 5 mm outboard J3 adjustable motor plate (Y = -115..-110): Rot(90, 0, 0) maps +Z->-Y, put at Y=-110
    mp = (
        bd.Pos(X_J2, J3_MPLATE_Y_IN, Z_J2)
        * bd.Rot(90, 0, 0)
        * lower_arm_j3_motor_plate().shape
    )
    mp.label = "lower_arm_j3_motor_plate"
    children.append(mp)

    if include_cots:
        # J2 hardened steel drive shaft (rotates WITH Link 2! spans Y = -140 .. +174 -> length 314, center Y=+17)
        y_j2_min = -(TURRET_OUT_W / 2.0 + J2_UCF_H + 2.0)   # -140.0
        y_j2_max = J2_BELT_Y + J2_BELT_W / 2.0 + 4.0        # +176.0
        j2_shaft_len = y_j2_max - y_j2_min
        j2_shaft = (
            bd.Pos(X_J2, (y_j2_min + y_j2_max) / 2.0, Z_J2)
            * bd.Rot(90, 0, 0)
            * make_shaft(J2_SHAFT_D, j2_shaft_len, "j2_drive_shaft")
        )
        children.append(j2_shaft)

        # J2 60T HTD 8M driven pulley keyed to J2 shaft at Y = J2_BELT_Y (+157)
        j2_pbig = (
            bd.Pos(X_J2, J2_BELT_Y, Z_J2)
            * bd.Rot(-90, 0, 0)
            * make_htd_pulley(J2_PULLEY_BIG_D, J2_BELT_W, J2_SHAFT_D, "j2_pulley_driven_60t")
        )
        children.append(j2_pbig)

        # Twin internal clamped drive collars locking J2 shaft to Lower Arm cheeks (Y = +-62)
        for side, sy in (("right", CHEEK_IN_Y - 12.0), ("left", -CHEEK_IN_Y + 12.0)):
            col = (
                bd.Pos(X_J2, sy, Z_J2)
                * bd.Rot(90, 0, 0)
                * make_shaft_collar(J2_SHAFT_D, 102.0, 20.0, f"j2_drive_hub_{side}")
            )
            children.append(col)

        # Twin UCF206 4-bolt flanged bearings on outer faces of Lower Arm cheeks at J3 (Y = +-82)
        ucf6 = bearing_ucf206().shape
        b3_r = bd.Pos(X_J3, CHEEK_OUT_Y, Z_J3) * bd.Rot(-90, 0, 0) * ucf6
        b3_r.label = "j3_bearing_right"
        b3_l = bd.Pos(X_J3, -CHEEK_OUT_Y, Z_J3) * bd.Rot(90, 0, 0) * ucf6
        b3_l.label = "j3_bearing_left"
        children.extend([b3_r, b3_l])

        # J3 NEMA 34 + PLF090 drive mounted on inner (+Y) face of J3 motor plate (Y = -110, shaft -Y!)
        j3_drv = (
            bd.Pos(J3_MOTOR_X, J3_MPLATE_Y_IN, J3_MOTOR_Z)
            * bd.Rot(90, 0, 0)
            * drive_nema34_plf090().shape
        )
        j3_drv.label = "j3_drive_motor"
        children.append(j3_drv)

        # J3 driver 24T HTD 5M pulley on motor shaft at Y = J3_BELT_Y (-132)
        p3_sm = (
            bd.Pos(J3_MOTOR_X, J3_BELT_Y, J3_MOTOR_Z)
            * bd.Rot(90, 0, 0)
            * make_htd_pulley(J3_PULLEY_SM_D, J3_BELT_W, 20.0, "j3_pulley_driver_24t")
        )
        children.append(p3_sm)

        # J3 HTD 5M timing belt (vertical run in XZ plane at Y = J3_BELT_Y)
        belt3_xy = make_timing_belt(
            (J3_MOTOR_X, J3_MOTOR_Z),
            J3_PULLEY_SM_D / 2.0,
            (X_J3, Z_J3),
            J3_PULLEY_BIG_D / 2.0,
            J3_BELT_W,
            3.5,
            "j3_htd5m_belt",
        )
        belt3 = bd.Pos(0, J3_BELT_Y, 0) * bd.Rot(90, 0, 0) * belt3_xy
        children.append(belt3)

    return bd.Compound(children=children, label="lower_arm_assembly")


@model
def lower_arm_structure():
    """Link 2 lower arm: 100% CNC-plasma-cut steel plates only."""
    return _assemble_lower_arm(include_cots=False)


@model
def lower_arm_assembly():
    """Link 2 lower arm with J2 shaft/pulley, UCF206 elbow bearings, and J3 belt drive."""
    return _assemble_lower_arm(include_cots=True)


if __name__ == "__main__":
    lower_arm_structure()
    lower_arm_assembly()
