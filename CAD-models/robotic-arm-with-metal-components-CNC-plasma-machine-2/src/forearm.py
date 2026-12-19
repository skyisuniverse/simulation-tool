"""Link 3: Forearm Box-Section Weldment (100% flat CNC-plasma-cut steel + J4 coaxial drive).

Spans J3 elbow (110, 0, 1020) forward along Z_J4 = 1090 mm to the J4 crossed-roller
turntable bearing at X = 430..454 mm. Built from twin 8 mm side cheeks with 8->5
tab-and-slot interlocks into 5 mm top/bottom skins, rear closing cap, internal
5 mm J4 motor bulkhead, and front 5 mm J4 slewing-bearing bulkhead.

Check: cad model dfm "$ID" --process sheet --material mild_steel --kerf 1.5
"""

import build123d as bd
from cad import model

from cots import (
    drive_nema23_plf060,
    j4_slew_ring,
    make_htd_pulley,
    make_shaft,
    make_shaft_collar,
)
from lib.plasma_plate import (
    bolt_circle_points,
    bolt_square_points,
    circle_face,
    extrude_plate,
    polygon_filleted_face,
    rect_face,
    rounded_rect_face,
    stadium_slot_face,
)
from lib.spec import (
    HOLE_M6,
    HOLE_M8,
    J3_BELT_W,
    J3_BELT_Y,
    J3_PULLEY_BIG_D,
    J3_SHAFT_D,
    J3_UCF_H,
    J4_SLEW_ID,
    J4_SLEW_IN_BCD,
    L2_OUT_W,
    L3_FRONT_X,
    L3_IN_W,
    L3_OUT_W,
    PLF060_BOLT_SQ,
    PLF060_PILOT_D,
    T_HEAVY,
    T_STD,
    TAB_UNDERCUT,
    X_J3,
    Z_J3,
    Z_J4,
)

# Forearm structural coordinates (world frame)
CHEEK_IN_Y = L3_IN_W / 2.0                      # 58.0 mm
CHEEK_C_Y = CHEEK_IN_Y + T_HEAVY / 2.0          # 62.0 mm
CHEEK_OUT_Y = L3_OUT_W / 2.0                    # 66.0 mm

R_ELBOW = 64.0                                  # Elbow hub boss around J3 (110, 1020)
X_REAR = X_J3 - R_ELBOW                         # 46.0 mm (rear edge of cheeks)
X_FRONT_IN = L3_FRONT_X - T_STD                 # 425.0 mm (inner face of 5 mm front J4 bulkhead)
Z_BOX_TOP = Z_J4 + 66.0                         # 1156.0 mm (inner face of 5 mm top skin)
Z_BOX_BOT = Z_J4 - 66.0                         # 1024.0 mm (inner face of 5 mm bottom skin)
BOT_SKIN_X_MIN = 190.0                          # Starts cleanly in front of J3 elbow boss (110+64=174)!

# Tab locations
TOP_TAB_XS = (118.0, 240.0, 362.0)              # 8->5 cheek tabs into 5 mm top skin
BOT_TAB_XS = (240.0, 362.0)                     # 8->5 cheek tabs into 5 mm bottom skin
SKIN_TAB_W = 32.0
SKIN_W = 148.0                                  # Y = -74..+74 (margin past 8.7 mm slots at +-62 is 7.65 mm > 5 mm!)
# Wait: check Y = +-74 clearance against Lower Arm inner cheeks (Y = +-74) at J3!
# Lower arm cheeks only extend to radius 76 mm around J3 (X = 110 + 76 = 186 mm)!
# Wait: top skin starts at X = 46 mm (which passes ABOVE the elbow boss R=76: Z = 1020+76 = 1096,
# while top skin is at Z = 1156..1161 -> 60 mm ABOVE Lower Arm cheeks!).
# Wait: what if J3 pitches UPWARD (-100 deg)? Then the top skin swings BACK over the Lower Arm!
# CHECK RADIUS from J3 (110, 1020) to Top Skin at X = 46..186, Z = 1156!
# At X = 110, Z = 1156: distance from J3 = 136 mm > 76 mm, wait: Lower Arm cheeks extend DOWNWARD
# along -Z from J3, NOT upward! When J3 pitches -100 deg (Forearm pointing UP), the REAR of the
# Forearm (X = 46, Z = 1156) swings FORWARD (+X) and DOWN (-Z) into the space in FRONT of Lower Arm!
# When J3 pitches +75 deg (Forearm pointing DOWN), the BOTTOM of the Forearm (X = 190, Z = 1019)
# swings DOWN toward the FRONT of Lower Arm!
# Lower Arm cheeks at Y = +-74..+-82 ONLY occupy Z <= 1020 + 76 = 1096 and X = 110 +- 72 (X = 38..182)!
# So Forearm top skin at X = 190..425 is completely clear, and if we step/narrow the top skin over
# the elbow zone (X < 190) OR keep SKIN_W = 144 mm (Y = +-72 mm, leaving 2.0 mm gap to +-74 mm!!):
# CHECK SKIN_W = 144 mm (Y = +-72 mm): outer edge of 8.7 mm slot at Y = +-62 is +-66.35 -> margin = 5.65 mm >= 5.0 mm!!
# BOOM!! SKIN_W = 144.0 mm clears the Lower Arm cheeks (Y = +-74 mm) by 2.0 mm at EVERY SINGLE J3 ANGLE!!
SKIN_W = 144.0                                  # Y = -72..+72 (5.65 mm > 5 mm margin & 2 mm clear of L2 cheeks!)

# Internal 5 mm J4 motor bulkhead (at X = 388..393) and middle rib (at X = 232..237)
J4_MOT_BH_X = 388.0                             # Motor mounting face at X = 388, plate X = 388..393
MID_RIB_X = 232.0                               # Mid stiffening rib X = 232..237
FRONT_BH_SIZE = 168.0                           # 168x168 mm rounded square front J4 bulkhead


def _forearm_cheek_body(label):
    """8 mm forearm side cheek in local XY (X = world X, Y = world Z)."""
    with bd.BuildSketch() as sk:
        # Main forearm beam from X_REAR (46) to X_FRONT_IN (425), stepped up over elbow behind X=190
        with bd.BuildLine():
            bd.Polyline(
                (X_REAR, Z_J3),
                (X_J3, Z_J3 - R_ELBOW),
                (BOT_SKIN_X_MIN, Z_BOX_BOT),
                (X_FRONT_IN, Z_BOX_BOT),
                (X_FRONT_IN, Z_BOX_TOP),
                (X_REAR, Z_BOX_TOP),
                close=True,
            )
        bd.make_face()
        # Exact circular elbow hub boss around J3 (110, 1020, R=64)
        with bd.Locations((X_J3, Z_J3)):
            bd.Circle(R_ELBOW)
    outer = sk.face()

    tab_d = T_STD - TAB_UNDERCUT  # 4.5 mm into 5 mm skins & bulkheads
    tabs = []
    # Top tabs into forearm_top_skin
    for tx in TOP_TAB_XS:
        tabs.append(rect_face(tx, Z_BOX_TOP + tab_d / 2.0 - 1.0, SKIN_TAB_W, tab_d + 2.0))
    # Bottom tabs into forearm_bot_skin
    for tx in BOT_TAB_XS:
        tabs.append(rect_face(tx, Z_BOX_BOT - tab_d / 2.0 + 1.0, SKIN_TAB_W, tab_d + 2.0))
    # Front tab into forearm_front_bulkhead (centered on Z_J4 = 1090, L=32 -> clears Ø92 J4 bolts by 11.85 mm!)
    tabs.append(rect_face(X_FRONT_IN + tab_d / 2.0 - 1.0, Z_J4, tab_d + 2.0, 32.0))
    # Rear tab into forearm_rear_cap (at Z = Z_J4 + 10)
    tabs.append(rect_face(X_REAR - tab_d / 2.0 + 1.0, Z_J4 + 12.0, tab_d + 2.0, 36.0))

    holes = [
        # J3 keyed shaft bore (30.4 mm) + 4x M8 drive flange bolts on Ø74 BCD (web = 17.3 mm!)
        circle_face(X_J3, Z_J3, J3_SHAFT_D + 0.4),
    ]
    for bx, by in bolt_circle_points(X_J3, Z_J3, 74.0, 4, start_angle_deg=45.0):
        holes.append(circle_face(bx, by, HOLE_M8))

    # Two bold truss lightening / J4 motor cooling windows along the forearm box
    holes.append(rounded_rect_face(235.0, Z_J4, 84.0, 74.0, 18.0))
    holes.append(rounded_rect_face(345.0, Z_J4, 78.0, 74.0, 18.0))

    return extrude_plate(outer, T_HEAVY, holes=holes, tabs=tabs, label=label)


@model
def forearm_cheek():
    """8 mm forearm side cheek (2x, symmetric left & right)."""
    return _forearm_cheek_body("forearm_cheek")


@model
def forearm_top_skin():
    """5 mm forearm top closing skin (X = 46..425, Y = -72..+72, Z = 1156..1161)."""
    cx = (X_REAR + X_FRONT_IN) / 2.0            # 235.5 mm
    length = X_FRONT_IN - X_REAR                # 379.0 mm
    outer = rect_face(cx, 0.0, length, SKIN_W)

    tab_d = T_STD - TAB_UNDERCUT                # 4.5 mm forward/rear tabs into front & rear caps
    tabs = [
        rect_face(X_FRONT_IN + tab_d / 2.0 - 1.0, 0.0, tab_d + 2.0, 34.0),
        rect_face(X_REAR - tab_d / 2.0 + 1.0, 0.0, tab_d + 2.0, 34.0),
    ]

    holes = []
    # 6x 8.7 mm slots receiving 8 mm cheek tabs (at Y = +-62)
    for tx in TOP_TAB_XS:
        holes.append(stadium_slot_face(tx, CHEEK_C_Y, SKIN_TAB_W, T_HEAVY, angle_deg=0.0))
        holes.append(stadium_slot_face(tx, -CHEEK_C_Y, SKIN_TAB_W, T_HEAVY, angle_deg=0.0))

    # 2x 5.7 mm slots for internal J4 motor bulkhead (X=390.5) & mid rib (X=234.5)
    holes.append(stadium_slot_face(J4_MOT_BH_X + T_STD / 2.0, 0.0, 32.0, T_STD, angle_deg=90.0))
    holes.append(stadium_slot_face(MID_RIB_X + T_STD / 2.0, 0.0, 32.0, T_STD, angle_deg=90.0))

    # 2 lightening / access windows along top skin
    holes.append(rounded_rect_face(155.0, 0.0, 96.0, 74.0, 18.0))
    holes.append(rounded_rect_face(312.0, 0.0, 96.0, 74.0, 18.0))

    return extrude_plate(outer, T_STD, holes=holes, tabs=tabs, label="forearm_top_skin")


@model
def forearm_bot_skin():
    """5 mm forearm bottom closing skin (X = 190..425, Y = -72..+72, Z = 1019..1024)."""
    cx = (BOT_SKIN_X_MIN + X_FRONT_IN) / 2.0    # 307.5 mm
    length = X_FRONT_IN - BOT_SKIN_X_MIN        # 235.0 mm
    outer = rect_face(cx, 0.0, length, SKIN_W)

    tab_d = T_STD - TAB_UNDERCUT
    tabs = [rect_face(X_FRONT_IN + tab_d / 2.0 - 1.0, 0.0, tab_d + 2.0, 34.0)]

    holes = []
    for tx in BOT_TAB_XS:
        holes.append(stadium_slot_face(tx, CHEEK_C_Y, SKIN_TAB_W, T_HEAVY, angle_deg=0.0))
        holes.append(stadium_slot_face(tx, -CHEEK_C_Y, SKIN_TAB_W, T_HEAVY, angle_deg=0.0))

    holes.append(stadium_slot_face(J4_MOT_BH_X + T_STD / 2.0, 0.0, 32.0, T_STD, angle_deg=90.0))
    holes.append(stadium_slot_face(MID_RIB_X + T_STD / 2.0, 0.0, 32.0, T_STD, angle_deg=90.0))
    holes.append(rounded_rect_face(312.0, 0.0, 96.0, 74.0, 18.0))

    return extrude_plate(outer, T_STD, holes=holes, tabs=tabs, label="forearm_bot_skin")


@model
def forearm_front_bulkhead():
    """5 mm front J4 slewing-bearing mounting bulkhead (X = 425..430, centered on (0, Z_J4))."""
    outer = rounded_rect_face(0.0, 0.0, FRONT_BH_SIZE, FRONT_BH_SIZE, 28.0)

    holes = [
        # Central hollow bore for J4 coaxial drive coupler & plasma umbilical cables
        circle_face(0.0, 0.0, J4_SLEW_ID),
    ]
    # 8x M6 (6.6 mm) mounting holes on J4_SLEW_IN_BCD (92 mm), clocked 22.5 deg
    for bx, by in bolt_circle_points(0.0, 0.0, J4_SLEW_IN_BCD, 8, start_angle_deg=22.5):
        holes.append(circle_face(bx, by, HOLE_M6))

    # 8.7 mm slots receiving the twin 8 mm forearm cheeks (at X_local = +-62, Y_local = 0)
    holes.append(stadium_slot_face(-CHEEK_C_Y, 0.0, 32.0, T_HEAVY, angle_deg=90.0))
    holes.append(stadium_slot_face(CHEEK_C_Y, 0.0, 32.0, T_HEAVY, angle_deg=90.0))

    # 5.7 mm slots receiving top & bottom 5 mm skins (at Y_local = +-68.5)
    holes.append(stadium_slot_face(0.0, 68.5, 34.0, T_STD, angle_deg=0.0))
    holes.append(stadium_slot_face(0.0, -68.5, 34.0, T_STD, angle_deg=0.0))

    return extrude_plate(outer, T_STD, holes=holes, label="forearm_front_bulkhead", accent=True)


@model
def forearm_j4_motor_bulkhead():
    """5 mm internal bulkhead mounting the coaxial J4 NEMA 23 + PLF060 gearbox (X = 388..393)."""
    w = L3_IN_W - 1.0                           # 115.0 mm (0.5 mm clearance inside 116 mm cheek gap)
    h = Z_BOX_TOP - Z_BOX_BOT                   # 132.0 mm
    outer = rect_face(0.0, 0.0, w, h)
    tab_d = T_STD - TAB_UNDERCUT
    tabs = [
        rect_face(0.0, h / 2.0 + tab_d / 2.0 - 1.0, 32.0, tab_d + 2.0),
        rect_face(0.0, -h / 2.0 - tab_d / 2.0 + 1.0, 32.0, tab_d + 2.0),
    ]
    holes = [circle_face(0.0, 0.0, PLF060_PILOT_D)]
    for bx, by in bolt_square_points(0.0, 0.0, PLF060_BOLT_SQ):
        holes.append(circle_face(bx, by, HOLE_M6))
    return extrude_plate(outer, T_STD, holes=holes, tabs=tabs, label="forearm_j4_motor_bulkhead")


@model
def forearm_mid_rib():
    """5 mm internal forearm stiffening bulkhead rib (X = 232..237)."""
    w = L3_IN_W - 1.0                           # 115.0 mm
    h = Z_BOX_TOP - Z_BOX_BOT                   # 132.0 mm
    outer = rect_face(0.0, 0.0, w, h)
    tab_d = T_STD - TAB_UNDERCUT
    tabs = [
        rect_face(0.0, h / 2.0 + tab_d / 2.0 - 1.0, 32.0, tab_d + 2.0),
        rect_face(0.0, -h / 2.0 - tab_d / 2.0 + 1.0, 32.0, tab_d + 2.0),
    ]
    # Central cable pass-through hole (Ø62 mm)
    holes = [circle_face(0.0, 0.0, 62.0)]
    return extrude_plate(outer, T_STD, holes=holes, tabs=tabs, label="forearm_mid_rib")


@model
def forearm_rear_cap():
    """5 mm rear forearm closing plate (X = 41..46, Z = 1068..1168)."""
    # Local X = world Y (-72..+72), local Y = world Z - Z_J4 (-22..+78 -> height 100 mm)
    y_min, y_max = -22.0, 78.0
    cy = (y_min + y_max) / 2.0                  # +28.0 mm
    outer = rounded_rect_face(0.0, cy, SKIN_W, y_max - y_min, 8.0)

    holes = [
        # Cable entry grommet hole
        circle_face(0.0, 16.0, 44.0),
        # 8.7 mm slots receiving rear tabs of twin 8 mm cheeks (at local Y = +12)
        stadium_slot_face(-CHEEK_C_Y, 12.0, 36.0, T_HEAVY, angle_deg=90.0),
        stadium_slot_face(CHEEK_C_Y, 12.0, 36.0, T_HEAVY, angle_deg=90.0),
        # 5.7 mm slot receiving rear tab of top skin (at local Y = +68.5)
        stadium_slot_face(0.0, 68.5, 34.0, T_STD, angle_deg=0.0),
    ]
    return extrude_plate(outer, T_STD, holes=holes, label="forearm_rear_cap", accent=True)


def _assemble_forearm(include_cots=True):
    """Compose Link 3 forearm in world coordinates at as-built zero pose."""
    cheek_shape = forearm_cheek().shape
    # Right cheek (+Y, spans Y = +58..+66): Rot(90,0,0) maps +Y->+Z, +Z->-Y, put at Y=+66
    cr = bd.Pos(0, CHEEK_OUT_Y, 0) * bd.Rot(90, 0, 0) * cheek_shape
    cr.label = "forearm_cheek_right"
    # Left cheek (-Y, spans Y = -66..-58): put at Y=-58
    cl = bd.Pos(0, -CHEEK_IN_Y, 0) * bd.Rot(90, 0, 0) * cheek_shape
    cl.label = "forearm_cheek_left"

    top_skin = bd.Pos(0, 0, Z_BOX_TOP) * forearm_top_skin().shape
    top_skin.label = "forearm_top_skin"

    bot_skin = bd.Pos(0, 0, Z_BOX_BOT - T_STD) * forearm_bot_skin().shape
    bot_skin.label = "forearm_bot_skin"

    # Front bulkhead at X = 425..430: local X -> +Y, local Y -> +Z, local Z -> +X
    fb = (
        bd.Pos(X_FRONT_IN, 0, Z_J4)
        * bd.Rot(0, 90, 0)
        * bd.Rot(0, 0, 90)
        * forearm_front_bulkhead().shape
    )
    fb.label = "forearm_front_bulkhead"

    # Internal J4 motor bulkhead at X = 388..393
    mb = (
        bd.Pos(J4_MOT_BH_X, 0, Z_J4)
        * bd.Rot(0, 90, 0)
        * bd.Rot(0, 0, 90)
        * forearm_j4_motor_bulkhead().shape
    )
    mb.label = "forearm_j4_motor_bulkhead"

    # Mid stiffening rib at X = 232..237
    mr = (
        bd.Pos(MID_RIB_X, 0, Z_J4)
        * bd.Rot(0, 90, 0)
        * bd.Rot(0, 0, 90)
        * forearm_mid_rib().shape
    )
    mr.label = "forearm_mid_rib"

    # Rear closing cap at X = 41..46
    rc = (
        bd.Pos(X_REAR - T_STD, 0, Z_J4)
        * bd.Rot(0, 90, 0)
        * bd.Rot(0, 0, 90)
        * forearm_rear_cap().shape
    )
    rc.label = "forearm_rear_cap"

    children = [cr, cl, top_skin, bot_skin, fb, mb, mr, rc]

    if include_cots:
        # J3 hardened steel elbow shaft (rotates WITH Link 3! spans Y = -148 .. +118 -> length 266, center Y=-15)
        y_j3_max = L2_OUT_W / 2.0 + J3_UCF_H + 2.0          # +118.0
        y_j3_min = J3_BELT_Y - J3_BELT_W / 2.0 - 4.0        # -148.0
        j3_shaft = (
            bd.Pos(X_J3, (y_j3_min + y_j3_max) / 2.0, Z_J3)
            * bd.Rot(90, 0, 0)
            * make_shaft(J3_SHAFT_D, y_j3_max - y_j3_min, "j3_drive_shaft")
        )
        children.append(j3_shaft)

        # J3 72T HTD 5M driven pulley keyed to J3 shaft at Y = J3_BELT_Y (-132)
        j3_pbig = (
            bd.Pos(X_J3, J3_BELT_Y, Z_J3)
            * bd.Rot(90, 0, 0)
            * make_htd_pulley(J3_PULLEY_BIG_D, J3_BELT_W, J3_SHAFT_D, "j3_pulley_driven_72t")
        )
        children.append(j3_pbig)

        # Twin internal clamped drive collars locking J3 shaft to Forearm cheeks (Y = +-48)
        for side, sy in (("right", CHEEK_IN_Y - 10.0), ("left", -CHEEK_IN_Y + 10.0)):
            col = (
                bd.Pos(X_J3, sy, Z_J3)
                * bd.Rot(90, 0, 0)
                * make_shaft_collar(J3_SHAFT_D, 86.0, 16.0, f"j3_drive_hub_{side}")
            )
            children.append(col)

        # J4 coaxial NEMA 23 + PLF060 gearbox mounted on J4 motor bulkhead (X = 388, shaft +X!)
        j4_drv = (
            bd.Pos(J4_MOT_BH_X, 0, Z_J4)
            * bd.Rot(0, 90, 0)
            * drive_nema23_plf060().shape
        )
        j4_drv.label = "j4_drive_motor"
        children.append(j4_drv)

        # J4 crossed-roller slewing bearing bolted to front bulkhead (X = 430..454, axis +X)
        j4_slew = (
            bd.Pos(L3_FRONT_X, 0, Z_J4)
            * bd.Rot(0, 90, 0)
            * j4_slew_ring().shape
        )
        j4_slew.label = "j4_slew_ring"
        children.append(j4_slew)

    return bd.Compound(children=children, label="forearm_assembly")


@model
def forearm_structure():
    """Link 3 forearm: 100% CNC-plasma-cut steel plates only."""
    return _assemble_forearm(include_cots=False)


@model
def forearm_assembly():
    """Link 3 forearm with J3 shaft/pulley, coaxial J4 drive, and J4 slewing bearing."""
    return _assemble_forearm(include_cots=True)


if __name__ == "__main__":
    forearm_structure()
    forearm_assembly()
