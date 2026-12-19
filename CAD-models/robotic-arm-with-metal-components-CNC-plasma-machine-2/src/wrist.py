"""Links 4, 5, and 6: 3-Axis Wrist & CNC Machine Plasma Torch Split-Clamp Weldment.

Every single structural metal component across all 3 wrist links is a flat 5 mm
CNC-plasma-cut mild steel plate interlocked with self-jigging 5->5 tab-and-slot
joints:
  - Link 4 (Wrist Roll Yoke, J4): bolted to J4 slewing ring, twin 5 mm cheeks
    with UCFL204 flanged bearings & slotted 5 mm J5 belt-drive motor mount.
  - Link 5 (Wrist Pitch Box, J5): compact 5 mm tab-and-slot welded housing
    carrying the coaxial J6 NEMA 23 + PLF060 planetary drive.
  - Link 6 (Tool Flange & CNC Torch Mount, J6): 5 mm ISO 9409-1-80-6-M8 tool
    flange + bolted 5 mm plasma-cut split-clamp weldment holding a CNC machine
    plasma torch dead-coaxial with the J6 tool axis.

Check: cad model dfm "$ID" --process sheet --material mild_steel --kerf 1.5
"""

import build123d as bd
from cad import model

from cots import (
    bearing_ucfl204,
    cnc_plasma_torch,
    drive_nema23_plf060,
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
    polygon_filleted_face,
    rect_face,
    rounded_rect_face,
    slotted_gearbox_cutouts,
    stadium_slot_face,
)
from lib.spec import (
    FLANGE_HUB_BCD,
    FLANGE_ISO_BCD,
    FLANGE_OD,
    FLANGE_T,
    HOLE_M5,
    HOLE_M6,
    HOLE_M8,
    HOLE_M10,
    J4_SLEW_OUT_BCD,
    J5_BELT_W,
    J5_BELT_Y,
    J5_MOTOR_X,
    J5_MOTOR_Z,
    J5_PULLEY_BIG_D,
    J5_PULLEY_SM_D,
    J5_SHAFT_D,
    J5_UCFL_H,
    J5_UCFL_PITCH,
    L3_FRONT_X,
    L5_FRONT_X,
    PLF060_BOLT_SQ,
    PLF060_PILOT_D,
    T_STD,
    TAB_UNDERCUT,
    TORCH_BARREL_D,
    X_J4_FACE,
    X_J5,
    X_J6_FLANGE,
    YOKE_IN_W,
    YOKE_OUT_W,
    Z_J4,
    Z_J5,
)

# ==============================================================================
# Link 4 (Wrist Roll Yoke) coordinates
# ==============================================================================
YOKE_FLANGE_X0 = X_J4_FACE                      # 454.0 mm (bolted to J4 slew outer ring)
YOKE_FLANGE_X1 = YOKE_FLANGE_X0 + T_STD         # 459.0 mm
YOKE_IN_Y = YOKE_IN_W / 2.0                     # 48.0 mm
YOKE_C_Y = YOKE_IN_Y + T_STD / 2.0              # 50.5 mm
YOKE_OUT_Y = YOKE_OUT_W / 2.0                   # 53.0 mm
YOKE_HALF_H = 62.0                              # Z = Z_J4 +- 62 (1028 .. 1152 mm -> >= 11.5 mm UCFL margin!)
YOKE_BRACE_X0 = 462.0                           # Clears wrist_yoke_flange (ends at 459)
YOKE_BRACE_X1 = 562.0                           # Clears Link 5 swing (min X = 579.5 -> 17.5 mm clearance!)
YOKE_BRACE_W = 120.0                            # Y = -60..+60 (6.65 mm > 5 mm margin past 5.7 mm slots!)

# J5 outboard belt-drive motor mount (+Y side of Wrist Yoke)
J5_SO_DZ = 49.5                                 # Z = Z_J5 +- 49.5 (1040.5 and 1139.5; 12.65 mm clear of window!)
J5_MPLATE_Y_IN = 72.0                           # 5 mm J5 motor plate at Y = 72..77 mm

# ==============================================================================
# Link 5 (Wrist Pitch Housing) coordinates
# ==============================================================================
L5_CHEEK_IN_Y = 32.0                            # Inner clear width 64 mm (2 mm/side clear of 60 mm PLF060!)
L5_CHEEK_C_Y = 34.5
L5_CHEEK_OUT_Y = 37.0
L5_SKIN_HALF_Y = 43.0                           # 86 mm outer width inside 96 mm Yoke (5 mm gap per side!)
L5_HALF_H = 37.0                                # Cheek height 74 mm (Z = 1053..1127); skins at +-37..+-42!
L5_FRONT_IN_X = L5_FRONT_X - T_STD              # 765.0 mm (front bulkhead at X = 765..770)
L5_SKIN_X0 = 640.0                              # Top/bottom skins start behind J5 shaft boss (630+10)
L5_TAB_XS = (675.0, 735.0)                      # 5->5 tabs along Link 5 cheeks into top/bottom skins

# ==============================================================================
# Link 6 (ISO-80 Tool Flange & Plasma-Cut CNC Torch Split-Clamp) coordinates
# ==============================================================================
RAIL_DZ = 53.0                                  # Horizontal torch clamp rails at Z = Z_J5 +- 53 mm
BACKPLATE_X0 = X_J6_FLANGE + FLANGE_T           # 801.0 mm (bolted flush onto ISO-80 tool flange)
BACKPLATE_X1 = BACKPLATE_X0 + T_STD             # 806.0 mm
RAIL_X1 = BACKPLATE_X1 + 110.0                  # 916.0 mm (rail length = 110 mm)
COLLAR_XS = (BACKPLATE_X1 + 30.0, BACKPLATE_X1 + 90.0)  # 836.0 and 896.0 mm


# ==============================================================================
# Link 4 Plates (100% 5 mm flat mild steel)
# ==============================================================================
@model
def wrist_yoke_flange():
    """5 mm circular rear flange (with 4 indexing flats) bolted to J4 slewing outer ring."""
    outer = rounded_rect_face(0.0, 0.0, 168.0, 168.0, 78.0)
    holes = [circle_face(0.0, 0.0, 44.0)]
    # 8x M8 (9.0 mm) bolts on J4_SLEW_OUT_BCD (136 mm), clocked 0 deg (10.15 mm web to cheek slots!)
    for bx, by in bolt_circle_points(0.0, 0.0, J4_SLEW_OUT_BCD, 8, start_angle_deg=0.0):
        holes.append(circle_face(bx, by, HOLE_M8))
    # 2x 5.7 mm slots receiving rear tabs of twin 5 mm Yoke cheeks (at Y = +-50.5, dZ = 0)
    holes.append(stadium_slot_face(-YOKE_C_Y, 0.0, 28.0, T_STD, angle_deg=90.0))
    holes.append(stadium_slot_face(YOKE_C_Y, 0.0, 28.0, T_STD, angle_deg=90.0))
    return extrude_plate(outer, T_STD, holes=holes, label="wrist_yoke_flange")


def _wrist_yoke_cheek_body(is_right=True):
    """5 mm wrist yoke side cheek in local XY (X = world X, Y = world Z - Z_J4)."""
    # Rear straight edge at YOKE_FLANGE_X1 (459), height +-62, tapering cleanly to J5 UCFL boss at X_J5 (630)
    pts = [
        (YOKE_FLANGE_X1, -YOKE_HALF_H),
        (X_J5 + 10.0, -YOKE_HALF_H),
        (X_J5 + 36.0, -32.0),
        (X_J5 + 36.0, 32.0),
        (X_J5 + 10.0, YOKE_HALF_H),
        (YOKE_FLANGE_X1, YOKE_HALF_H),
    ]
    outer = polygon_filleted_face(pts, 14.0)

    tab_d = T_STD - TAB_UNDERCUT  # 4.5 mm
    brace_mid_x = (YOKE_BRACE_X0 + YOKE_BRACE_X1) / 2.0  # 512.0 mm
    tabs = [
        # Rear tab into wrist_yoke_flange
        rect_face(YOKE_FLANGE_X1 - tab_d / 2.0 + 1.0, 0.0, tab_d + 2.0, 28.0),
        # Top & bottom tabs into yoke top/bottom cross-brace plates
        rect_face(brace_mid_x, YOKE_HALF_H + tab_d / 2.0 - 1.0, 34.0, tab_d + 2.0),
        rect_face(brace_mid_x, -YOKE_HALF_H - tab_d / 2.0 + 1.0, 34.0, tab_d + 2.0),
    ]

    holes = [
        # J5 shaft clearance bore (32 mm) + vertical UCFL204 2-bolt pattern (M10 = 11 mm at +-45 mm Z)
        circle_face(X_J5, 0.0, 32.0),
        circle_face(X_J5, J5_UCFL_PITCH / 2.0, HOLE_M10),
        circle_face(X_J5, -J5_UCFL_PITCH / 2.0, HOLE_M10),
    ]

    if is_right:
        # J5 PLF060 pass-through window centered at (520, 0): 74 mm wide x 66 mm tall (+-5 mm X travel)
        holes.append(rounded_rect_face(J5_MOTOR_X, 0.0, 74.0, 66.0, 14.0))
        # Top & bottom 5.7 mm slots for outboard 5 mm J5 motor standoff shelves (at local Y = +-J5_SO_DZ)
        holes.append(stadium_slot_face(J5_MOTOR_X, J5_SO_DZ, 36.0, T_STD, angle_deg=0.0))
        holes.append(stadium_slot_face(J5_MOTOR_X, -J5_SO_DZ, 36.0, T_STD, angle_deg=0.0))
    else:
        # Matching cooling/lightening window on -Y cheek
        holes.append(rounded_rect_face(J5_MOTOR_X, 0.0, 70.0, 62.0, 14.0))

    label = "wrist_yoke_cheek_right" if is_right else "wrist_yoke_cheek_left"
    return extrude_plate(outer, T_STD, holes=holes, tabs=tabs, label=label)


@model
def wrist_yoke_cheek_right():
    """5 mm right (+Y) wrist yoke cheek with J5 motor window and UCFL204 pattern."""
    return _wrist_yoke_cheek_body(is_right=True)


@model
def wrist_yoke_cheek_left():
    """5 mm left (-Y) wrist yoke cheek with UCFL204 pattern."""
    return _wrist_yoke_cheek_body(is_right=False)


@model
def wrist_yoke_brace():
    """5 mm top/bottom yoke stiffening cross-brace plate (2x, X = 462..562)."""
    cx = (YOKE_BRACE_X0 + YOKE_BRACE_X1) / 2.0  # 512.0 mm
    length = YOKE_BRACE_X1 - YOKE_BRACE_X0      # 100.0 mm
    outer = rounded_rect_face(cx, 0.0, length, YOKE_BRACE_W, 8.0)
    holes = [
        stadium_slot_face(cx, YOKE_C_Y, 34.0, T_STD, angle_deg=0.0),
        stadium_slot_face(cx, -YOKE_C_Y, 34.0, T_STD, angle_deg=0.0),
        rounded_rect_face(cx, 0.0, 56.0, 56.0, 14.0),
    ]
    return extrude_plate(outer, T_STD, holes=holes, label="wrist_yoke_brace")


@model
def wrist_j5_standoff():
    """5 mm horizontal standoff shelf (2x) holding the outboard +Y J5 motor plate."""
    # Local XY: X = world X - J5_MOTOR_X (-38..+38 -> 76 mm), Y = outboard span (0..19 mm from Y=53 to 72)
    w = 76.0
    span = J5_MPLATE_Y_IN - YOKE_OUT_Y          # 72 - 53 = 19.0 mm
    outer = rect_face(0.0, span / 2.0, w, span)
    tab_d = T_STD - TAB_UNDERCUT
    tabs = [
        rect_face(0.0, -tab_d / 2.0 + 1.0, 36.0, tab_d + 2.0),
        rect_face(0.0, span + tab_d / 2.0 - 1.0, 36.0, tab_d + 2.0),
    ]
    return extrude_plate(outer, T_STD, tabs=tabs, label="wrist_j5_standoff")


@model
def wrist_j5_motor_plate():
    """5 mm tension-adjustable J5 belt-drive motor plate (Y = +72..+77)."""
    # Local XY: X = world X, Y = world Z - Z_J5
    outer = rounded_rect_face(J5_MOTOR_X, 0.0, 96.0, 122.0, 10.0)
    # Slotted PLF060 gearbox mount (+-5 mm X belt-tension travel!)
    holes = slotted_gearbox_cutouts(
        J5_MOTOR_X,
        0.0,
        PLF060_PILOT_D,
        PLF060_BOLT_SQ,
        HOLE_M6,
        travel_mm=10.0,
        slide_angle_deg=0.0,
    )
    holes.append(stadium_slot_face(J5_MOTOR_X, J5_SO_DZ, 36.0, T_STD, angle_deg=0.0))
    holes.append(stadium_slot_face(J5_MOTOR_X, -J5_SO_DZ, 36.0, T_STD, angle_deg=0.0))
    return extrude_plate(outer, T_STD, holes=holes, label="wrist_j5_motor_plate", accent=True)


# ==============================================================================
# Link 5 Plates (100% 5 mm flat mild steel)
# ==============================================================================
@model
def wrist_pitch_cheek():
    """5 mm wrist pitch housing side cheek (2x, X = 593..765, Z = Z_J5 +- 37)."""
    with bd.BuildSketch() as sk:
        with bd.Locations(((X_J5 + L5_FRONT_IN_X) / 2.0, 0.0)):
            bd.Rectangle(L5_FRONT_IN_X - X_J5, 2.0 * L5_HALF_H)
        with bd.Locations((X_J5, 0.0)):
            bd.Circle(L5_HALF_H)
    outer = sk.face()

    tab_d = T_STD - TAB_UNDERCUT
    tabs = [
        # Front tab into wrist_pitch_front_bulkhead (L = 20 mm -> clears PLF060 bolts by 11 mm!)
        rect_face(L5_FRONT_IN_X + tab_d / 2.0 - 1.0, 0.0, tab_d + 2.0, 20.0),
    ]
    for tx in L5_TAB_XS:
        tabs.append(rect_face(tx, L5_HALF_H + tab_d / 2.0 - 1.0, 24.0, tab_d + 2.0))
        tabs.append(rect_face(tx, -L5_HALF_H - tab_d / 2.0 + 1.0, 24.0, tab_d + 2.0))

    holes = [
        # J5 keyed shaft bore (20.3 mm) + 4x M5 clamp hub bolts on Ø50 BCD (web = 12.1 mm!)
        circle_face(X_J5, 0.0, J5_SHAFT_D + 0.3),
        # Motor cooling/lightening window
        rounded_rect_face(708.0, 0.0, 62.0, 40.0, 12.0),
    ]
    for bx, by in bolt_circle_points(X_J5, 0.0, 50.0, 4, start_angle_deg=45.0):
        holes.append(circle_face(bx, by, HOLE_M5))

    return extrude_plate(outer, T_STD, holes=holes, tabs=tabs, label="wrist_pitch_cheek")


@model
def wrist_pitch_skin():
    """5 mm top/bottom closing skin of Link 5 pitch box (2x, X = 640..765, Y = +-43)."""
    cx = (L5_SKIN_X0 + L5_FRONT_IN_X) / 2.0     # 702.5 mm
    length = L5_FRONT_IN_X - L5_SKIN_X0         # 125.0 mm
    outer = rect_face(cx, 0.0, length, 2.0 * L5_SKIN_HALF_Y)

    tab_d = T_STD - TAB_UNDERCUT
    tabs = [rect_face(L5_FRONT_IN_X + tab_d / 2.0 - 1.0, 0.0, tab_d + 2.0, 24.0)]

    holes = [rounded_rect_face(705.0, 0.0, 62.0, 38.0, 10.0)]
    for tx in L5_TAB_XS:
        holes.append(stadium_slot_face(tx, L5_CHEEK_C_Y, 24.0, T_STD, angle_deg=0.0))
        holes.append(stadium_slot_face(tx, -L5_CHEEK_C_Y, 24.0, T_STD, angle_deg=0.0))

    return extrude_plate(outer, T_STD, holes=holes, tabs=tabs, label="wrist_pitch_skin")


@model
def wrist_pitch_front_bulkhead():
    """5 mm front J6 PLF060 motor mounting bulkhead (X = 765..770, 98x98 mm)."""
    outer = rounded_rect_face(0.0, 0.0, 98.0, 98.0, 12.0)
    holes = [circle_face(0.0, 0.0, PLF060_PILOT_D)]
    for bx, by in bolt_square_points(0.0, 0.0, PLF060_BOLT_SQ):
        holes.append(circle_face(bx, by, HOLE_M6))
    # Cheek tabs (at Y = +-34.5, dZ = 0) and top/bottom skin tabs (at Y = 0, dZ = +-39.5)
    holes.append(stadium_slot_face(-L5_CHEEK_C_Y, 0.0, 20.0, T_STD, angle_deg=90.0))
    holes.append(stadium_slot_face(L5_CHEEK_C_Y, 0.0, 20.0, T_STD, angle_deg=90.0))
    holes.append(stadium_slot_face(0.0, L5_HALF_H + T_STD / 2.0, 24.0, T_STD, angle_deg=0.0))
    holes.append(stadium_slot_face(0.0, -(L5_HALF_H + T_STD / 2.0), 24.0, T_STD, angle_deg=0.0))
    return extrude_plate(outer, T_STD, holes=holes, label="wrist_pitch_front_bulkhead", accent=True)


# ==============================================================================
# Link 6 Plates: ISO-80 Tool Flange & Plasma-Cut CNC Torch Split-Clamp Weldment
# ==============================================================================
@model
def tool_flange_iso80():
    """5 mm ISO 9409-1-80-6-M8 robotic tool flange (Ø116 mm with 4 indexing flats)."""
    outer = rounded_rect_face(0.0, 0.0, FLANGE_OD, FLANGE_OD, FLANGE_OD / 2.0 - 4.0)
    holes = []
    # 6x M8 (9.0 mm) ISO-80 mounting holes
    for bx, by in bolt_circle_points(0.0, 0.0, FLANGE_ISO_BCD, 6, start_angle_deg=0.0):
        holes.append(circle_face(bx, by, HOLE_M8))
    # 4x M6 (6.6 mm) hub drive bolts on Ø40 BCD clocked 45 deg (13.5 mm web to ISO-80 bolts!)
    for bx, by in bolt_circle_points(0.0, 0.0, FLANGE_HUB_BCD, 4, start_angle_deg=45.0):
        holes.append(circle_face(bx, by, HOLE_M6))
    return extrude_plate(outer, FLANGE_T, holes=holes, label="tool_flange_iso80")


@model
def torch_mount_backplate():
    """5 mm plasma-cut tool-mount adapter plate bolting onto ISO-80 flange (X = 785..790)."""
    # Stadium/oval 116 mm wide x 134 mm tall so top/bottom clamp rails sit cleanly outside ISO-80 BCD!
    outer = rounded_rect_face(0.0, 0.0, FLANGE_OD, 134.0, 32.0)
    holes = []
    # 6x M8 (9.0 mm) matching ISO-80 pattern
    for bx, by in bolt_circle_points(0.0, 0.0, FLANGE_ISO_BCD, 6, start_angle_deg=0.0):
        holes.append(circle_face(bx, by, HOLE_M8))
    # Central bore (Ø34 mm) clearing the rear plasma torch cable strain-relief boot (<= Ø30 mm)
    holes.append(circle_face(0.0, 0.0, 34.0))
    # Top & bottom 5.7 mm slots receiving the twin plasma-cut torch clamp rails (at dZ = +-RAIL_DZ)
    holes.append(stadium_slot_face(0.0, RAIL_DZ, 24.0, T_STD, angle_deg=0.0))
    holes.append(stadium_slot_face(0.0, -RAIL_DZ, 24.0, T_STD, angle_deg=0.0))
    return extrude_plate(outer, T_STD, holes=holes, label="torch_mount_backplate", accent=True)


@model
def torch_mount_rail():
    """5 mm horizontal spine rail (2x) tying the backplate to twin split-clamp torch collars."""
    # Local XY: X = world X (790..900 -> 110 mm), Y = world Y (-24..+24 -> 48 mm)
    cx = (BACKPLATE_X1 + RAIL_X1) / 2.0         # 845.0 mm
    length = RAIL_X1 - BACKPLATE_X1             # 110.0 mm
    outer = rounded_rect_face(cx, 0.0, length, 48.0, 6.0)
    tab_d = T_STD - TAB_UNDERCUT
    tabs = [rect_face(BACKPLATE_X1 - tab_d / 2.0 + 1.0, 0.0, tab_d + 2.0, 24.0)]
    holes = [
        stadium_slot_face(COLLAR_XS[0] + T_STD / 2.0, 0.0, 24.0, T_STD, angle_deg=90.0),
        stadium_slot_face(COLLAR_XS[1] + T_STD / 2.0, 0.0, 24.0, T_STD, angle_deg=90.0),
    ]
    return extrude_plate(outer, T_STD, holes=holes, tabs=tabs, label="torch_mount_rail")


@model
def torch_clamp_collar():
    """5 mm plasma-cut split-clamp collar (2x) clamping the Ø35 mm CNC machine plasma torch."""
    # Local XY: X = world Y, Y = world Z - Z_J5. Compact +X pinch ear keeps split notch <= 4.3:1.
    pts = [
        (-34.0, -50.5),
        (34.0, -50.5),
        (42.0, -22.0),
        (42.0, 22.0),
        (34.0, 50.5),
        (-34.0, 50.5),
    ]
    outer = polygon_filleted_face(pts, 8.0)

    tab_d = T_STD - TAB_UNDERCUT
    # Top & bottom tabs into torch_mount_rail at local Y = +-50.5 (rail inner faces at Z = +-50.5!)
    tabs = [
        rect_face(0.0, 50.5 + tab_d / 2.0 - 1.0, 24.0, tab_d + 2.0),
        rect_face(0.0, -50.5 - tab_d / 2.0 + 1.0, 24.0, tab_d + 2.0),
    ]

    # Central Ø35.6 mm torch bore merged with a 14.0 mm pinch split to +X edge (ratio 4.27 <= 5.0!)
    bore = circle_face(0.0, 0.0, TORCH_BARREL_D + 0.6)
    split = rect_face(28.0, 0.0, 36.0, 14.0)
    holes = [bore + split]
    return extrude_plate(outer, T_STD, holes=holes, tabs=tabs, label="torch_clamp_collar")


# ==============================================================================
# Link Sub-Assemblies (each link cleanly separated for J4, J5, J6 kinematics!)
# ==============================================================================
def _assemble_wrist_yoke(include_cots=True):
    """Compose Link 4 (Wrist Roll Yoke) in world coordinates at as-built zero pose."""
    flange = (
        bd.Pos(YOKE_FLANGE_X0, 0, Z_J4)
        * bd.Rot(0, 90, 0)
        * bd.Rot(0, 0, 90)
        * wrist_yoke_flange().shape
    )
    flange.label = "wrist_yoke_flange"

    # Right cheek (+Y, spans Y = +48..+53): Rot(90, 0, 0) maps +Z -> -Y, put at Y = +53
    cr = bd.Pos(0, YOKE_OUT_Y, Z_J4) * bd.Rot(90, 0, 0) * wrist_yoke_cheek_right().shape
    cr.label = "wrist_yoke_cheek_right"
    # Left cheek (-Y, spans Y = -53..-48): put at Y = -48
    cl = bd.Pos(0, -YOKE_IN_Y, Z_J4) * bd.Rot(90, 0, 0) * wrist_yoke_cheek_left().shape
    cl.label = "wrist_yoke_cheek_left"

    brace_shape = wrist_yoke_brace().shape
    bt = bd.Pos(0, 0, Z_J4 + YOKE_HALF_H) * brace_shape
    bt.label = "wrist_yoke_brace_top"
    bb = bd.Pos(0, 0, Z_J4 - YOKE_HALF_H - T_STD) * brace_shape
    bb.label = "wrist_yoke_brace_bot"

    so_shape = wrist_j5_standoff().shape
    so_t = bd.Pos(J5_MOTOR_X, YOKE_OUT_Y, Z_J5 + J5_SO_DZ - T_STD / 2.0) * so_shape
    so_t.label = "wrist_j5_standoff_top"
    so_b = bd.Pos(J5_MOTOR_X, YOKE_OUT_Y, Z_J5 - J5_SO_DZ - T_STD / 2.0) * so_shape
    so_b.label = "wrist_j5_standoff_bot"

    mp = bd.Pos(0, J5_MPLATE_Y_IN + T_STD, Z_J5) * bd.Rot(90, 0, 0) * wrist_j5_motor_plate().shape
    mp.label = "wrist_j5_motor_plate"

    children = [flange, cr, cl, bt, bb, so_t, so_b, mp]

    if include_cots:
        # J4 internal drive coupler hub tying J4 motor shaft (X=418.5) to wrist_yoke_flange (X=454)
        j4_hub = (
            bd.Pos(436.0, 0, Z_J4)
            * bd.Rot(0, 90, 0)
            * make_shaft_collar(14.0, 38.0, 34.0, "j4_drive_coupler")
        )
        children.append(j4_hub)

        # Twin UCFL204 2-bolt oval flanged bearings (long axis vertical along Z!)
        # Local X of UCFL204 has the 2 bolts at +-45 mm; rotate 90 deg about Z before pointing +Z along +-Y!
        ucfl = bearing_ucfl204().shape
        b5_r = bd.Pos(X_J5, YOKE_OUT_Y, Z_J5) * bd.Rot(-90, 0, 0) * bd.Rot(0, 0, 90) * ucfl
        b5_r.label = "j5_bearing_right"
        b5_l = bd.Pos(X_J5, -YOKE_OUT_Y, Z_J5) * bd.Rot(90, 0, 0) * bd.Rot(0, 0, 90) * ucfl
        b5_l.label = "j5_bearing_left"
        children.extend([b5_r, b5_l])

        # J5 NEMA 23 + PLF060 mounted on inner (-Y) face of J5 motor plate (Y = +72, shaft +Y!)
        j5_drv = (
            bd.Pos(J5_MOTOR_X, J5_MPLATE_Y_IN, J5_MOTOR_Z)
            * bd.Rot(-90, 0, 0)
            * drive_nema23_plf060().shape
        )
        j5_drv.label = "j5_drive_motor"
        children.append(j5_drv)

        # J5 driver 20T HTD 5M pulley on motor shaft at Y = J5_BELT_Y (+91)
        p5_sm = (
            bd.Pos(J5_MOTOR_X, J5_BELT_Y, J5_MOTOR_Z)
            * bd.Rot(-90, 0, 0)
            * make_htd_pulley(J5_PULLEY_SM_D, J5_BELT_W, 14.0, "j5_pulley_driver_20t")
        )
        children.append(p5_sm)

        # J5 HTD 5M timing belt (XZ plane at Y = J5_BELT_Y)
        belt5_xy = make_timing_belt(
            (J5_MOTOR_X, J5_MOTOR_Z),
            J5_PULLEY_SM_D / 2.0,
            (X_J5, Z_J5),
            J5_PULLEY_BIG_D / 2.0,
            J5_BELT_W,
            3.0,
            "j5_htd5m_belt",
        )
        belt5 = bd.Pos(0, J5_BELT_Y, 0) * bd.Rot(90, 0, 0) * belt5_xy
        children.append(belt5)

    return bd.Compound(children=children, label="wrist_yoke_assembly")


def _assemble_wrist_pitch(include_cots=True):
    """Compose Link 5 (Wrist Pitch Housing) in world coordinates at as-built zero pose."""
    cheek_shape = wrist_pitch_cheek().shape
    cr = bd.Pos(0, L5_CHEEK_OUT_Y, Z_J5) * bd.Rot(90, 0, 0) * cheek_shape
    cr.label = "wrist_pitch_cheek_right"
    cl = bd.Pos(0, -L5_CHEEK_IN_Y, Z_J5) * bd.Rot(90, 0, 0) * cheek_shape
    cl.label = "wrist_pitch_cheek_left"

    skin_shape = wrist_pitch_skin().shape
    st = bd.Pos(0, 0, Z_J5 + L5_HALF_H) * skin_shape
    st.label = "wrist_pitch_skin_top"
    sb = bd.Pos(0, 0, Z_J5 - L5_HALF_H - T_STD) * skin_shape
    sb.label = "wrist_pitch_skin_bot"

    fb = (
        bd.Pos(L5_FRONT_IN_X, 0, Z_J5)
        * bd.Rot(0, 90, 0)
        * bd.Rot(0, 0, 90)
        * wrist_pitch_front_bulkhead().shape
    )
    fb.label = "wrist_pitch_front_bulkhead"

    children = [cr, cl, st, sb, fb]

    if include_cots:
        # J5 hardened steel shaft (rotates WITH Link 5! spans Y = -81 .. +102 -> length 183, center Y=+10.5)
        y5_min = -(YOKE_OUT_Y + J5_UCFL_H + 2.0)       # -81.0
        y5_max = J5_BELT_Y + J5_BELT_W / 2.0 + 3.0     # +102.0
        j5_shaft = (
            bd.Pos(X_J5, (y5_min + y5_max) / 2.0, Z_J5)
            * bd.Rot(90, 0, 0)
            * make_shaft(J5_SHAFT_D, y5_max - y5_min, "j5_drive_shaft")
        )
        children.append(j5_shaft)

        # J5 40T HTD 5M driven pulley keyed to J5 shaft at Y = J5_BELT_Y (+91)
        p5_big = (
            bd.Pos(X_J5, J5_BELT_Y, Z_J5)
            * bd.Rot(-90, 0, 0)
            * make_htd_pulley(J5_PULLEY_BIG_D, J5_BELT_W, J5_SHAFT_D, "j5_pulley_driven_40t")
        )
        children.append(p5_big)

        # Twin internal clamp hubs locking Link 5 cheeks to J5 shaft (Y = +-25)
        for side, sy in (("right", L5_CHEEK_IN_Y - 7.0), ("left", -L5_CHEEK_IN_Y + 7.0)):
            hub = (
                bd.Pos(X_J5, sy, Z_J5)
                * bd.Rot(90, 0, 0)
                * make_shaft_collar(J5_SHAFT_D, 58.0, 12.0, f"j5_drive_hub_{side}")
            )
            children.append(hub)

        # J6 coaxial NEMA 23 + PLF060 mounted inside Link 5 front bulkhead (X = 765, shaft +X!)
        j6_drv = (
            bd.Pos(L5_FRONT_IN_X, 0, Z_J5)
            * bd.Rot(0, 90, 0)
            * drive_nema23_plf060().shape
        )
        j6_drv.label = "j6_drive_motor"
        children.append(j6_drv)

    return bd.Compound(children=children, label="wrist_pitch_assembly")


def _assemble_tool_head(include_cots=True):
    """Compose Link 6 (ISO-80 Tool Flange + CNC Plasma Torch Mount) at as-built zero pose."""
    flange = (
        bd.Pos(X_J6_FLANGE, 0, Z_J5)
        * bd.Rot(0, 90, 0)
        * bd.Rot(0, 0, 90)
        * tool_flange_iso80().shape
    )
    flange.label = "tool_flange_iso80"

    bp = (
        bd.Pos(BACKPLATE_X0, 0, Z_J5)
        * bd.Rot(0, 90, 0)
        * bd.Rot(0, 0, 90)
        * torch_mount_backplate().shape
    )
    bp.label = "torch_mount_backplate"

    rail_shape = torch_mount_rail().shape
    rt = bd.Pos(0, 0, Z_J5 + RAIL_DZ - T_STD / 2.0) * rail_shape
    rt.label = "torch_mount_rail_top"
    rb = bd.Pos(0, 0, Z_J5 - RAIL_DZ - T_STD / 2.0) * rail_shape
    rb.label = "torch_mount_rail_bot"

    collar_shape = torch_clamp_collar().shape
    c1 = (
        bd.Pos(COLLAR_XS[0], 0, Z_J5)
        * bd.Rot(0, 90, 0)
        * bd.Rot(0, 0, 90)
        * collar_shape
    )
    c1.label = "torch_clamp_collar_rear"
    c2 = (
        bd.Pos(COLLAR_XS[1], 0, Z_J5)
        * bd.Rot(0, 90, 0)
        * bd.Rot(0, 0, 90)
        * collar_shape
    )
    c2.label = "torch_clamp_collar_front"

    children = [flange, bp, rt, rb, c1, c2]

    if include_cots:
        # J6 clamped drive flange hub connecting J6 gearbox shaft (X=769.5..795.5) to tool flange (X=796)
        j6_hub = (
            bd.Pos(X_J6_FLANGE - 12.0, 0, Z_J5)
            * bd.Rot(0, 90, 0)
            * make_shaft_collar(14.0, 52.0, 24.0, "j6_flange_drive_hub")
        )
        children.append(j6_hub)

        # CNC Machine Plasma Torch clamped coaxially through both split-clamp collars
        # Barrel starts at X = 836 mm -> rear strain boot spans 804..836 (3 mm clear of tool flange!)
        torch = bd.Pos(COLLAR_XS[0], 0, Z_J5) * cnc_plasma_torch().shape
        torch.label = "cnc_plasma_torch"
        children.append(torch)

    return bd.Compound(children=children, label="tool_head_assembly")


@model
def wrist_yoke_structure():
    """Link 4 wrist roll yoke: 100% CNC-plasma-cut 5 mm steel plates only."""
    return _assemble_wrist_yoke(include_cots=False)


@model
def wrist_yoke_assembly():
    """Link 4 wrist roll yoke with UCFL204 bearings and J5 belt drive."""
    return _assemble_wrist_yoke(include_cots=True)


@model
def wrist_pitch_structure():
    """Link 5 wrist pitch box: 100% CNC-plasma-cut 5 mm steel plates only."""
    return _assemble_wrist_pitch(include_cots=False)


@model
def wrist_pitch_assembly():
    """Link 5 wrist pitch box with J5 shaft/pulley and coaxial J6 planetary drive."""
    return _assemble_wrist_pitch(include_cots=True)


@model
def tool_head_structure():
    """Link 6 ISO-80 flange + CNC torch split-clamp: 100% CNC-plasma-cut 5 mm steel only."""
    return _assemble_tool_head(include_cots=False)


@model
def tool_head_assembly():
    """Link 6 ISO-80 flange + split-clamp + CNC machine plasma torch."""
    return _assemble_tool_head(include_cots=True)


@model
def wrist_preview_structure():
    """All 3 wrist links (Links 4, 5, 6): 100% CNC-plasma-cut 5 mm steel plates only."""
    return bd.Compound(
        children=[
            wrist_yoke_structure().shape,
            wrist_pitch_structure().shape,
            tool_head_structure().shape,
        ],
        label="wrist_preview_structure",
    )


@model
def wrist_preview_assembly():
    """All 3 wrist links (Links 4, 5, 6) with COTS drives, bearings, and plasma torch."""
    return bd.Compound(
        children=[
            wrist_yoke_assembly().shape,
            wrist_pitch_assembly().shape,
            tool_head_assembly().shape,
        ],
        label="wrist_preview_assembly",
    )


if __name__ == "__main__":
    wrist_preview_structure()
    wrist_preview_assembly()
