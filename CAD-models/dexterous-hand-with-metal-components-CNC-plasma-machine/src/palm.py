"""CNC plasma-cut palm chassis sub-assembly for PLASMA-HAND H5.

Built 100% from interlocking flat metal sheet components (zero bending, zero
machining):
  - palm_dorsal_plate & palm_palmar_plate (2.0 mm 6061-T6 Al): sculpted
    anthropomorphic palm shells with integrated 4-finger MCP splay clevis ears
    and truss lightening windows revealing the internal actuation bay
  - 3 vertical longitudinal spars (2.0 mm dark anodized Al, X = -21, 0, +21)
  - 3 horizontal transverse bulkheads (2.0 mm dark anodized Al, Z = 34, 54, 76),
    with lower (Z=34) & mid (Z=54) bulkheads extending seamlessly to form the
    monolithic upper & lower Thumb CMC Opposition Clevis Ears at (-37, -10.5)
  - 1 ulnar edge structural rib (2.0 mm dark anodized Al, X = +39.5)
  - 4 stainless actuation bellcrank rockers (1.5 mm 304 SS) + 4 bronze tendon
    tensioner levers (1.2 mm C510 bronze) mounted on 2 keyed cross-shaft bars
    inside the palm bays

Check: cad model dfm "$ID" --process sheet --kerf 0.5 --sheet-size 1219x2438
"""

import build123d as bd
from cad import model

from lib.plasma_parts import apply_finish, extrude_centered
from lib.spec import (
    BORE_LARGE,
    FINGER_SPECS,
    PALM_BULKHEAD_MID_Z,
    PALM_BULKHEAD_TOP_Z,
    PALM_SPAR_XS,
    PALM_ULNAR_RIB_X,
    PALM_Y_INNER,
    PALM_Y_OUTER,
    PALM_Z_BOT,
    SLOT_AL,
    T_AL,
    T_BR,
    T_SS,
    THUMB_CMC_ORIGIN,
    THUMB_EAR_Z_HIGH,
    THUMB_EAR_Z_LOW,
    WRIST_NECK_Z1,
)
from wrist import SPAR_BOT_TAB_W, wrist_assembly

# Bulkhead Z centers
PALM_BULKHEAD_LOW_Z = THUMB_EAR_Z_LOW    # 34.0 mm (carries lower thumb CMC ear)
# PALM_BULKHEAD_MID_Z = 54.0 mm          # carries upper thumb CMC ear
# PALM_BULKHEAD_TOP_Z = 76.0 mm          # metacarpal arch bulkhead

# Actuation shaft Z centers (cleanly centered inside the two palm truss bays)
ACT_LOW_Z = 44.0
ACT_HIGH_Z = 65.0

# Tab widths along X / Z
BH_TAB_W = 8.0      # Bulkhead tab width along X (slot = 8.30 mm)
SPAR_TAB_W = 8.0    # Vertical spar tab height along Z (slot = 8.30 mm)
SPAR_TOP_TAB_W = 8.0  # Vertical spar top tenon width along Y into top bulkhead

# Palm outer shell knuckle splay ear radius
EAR_R = 6.5

# Thumb CMC ear outer radius around THUMB_CMC_ORIGIN (-37.0, -10.5)
THUMB_EAR_R = 7.0


def _palm_outer_profile_sketch(is_palmar: bool):
    """Build 2D XY sketch (X=world X, Y=world Z) for dorsal or palmar palm plate."""
    idx = FINGER_SPECS["index"]
    mid = FINGER_SPECS["middle"]
    rng = FINGER_SPECS["ring"]
    pnk = FINGER_SPECS["pinky"]

    with bd.BuildSketch() as sk:
        # Main anthropomorphic palm polygon (anticlockwise in XZ)
        # Upper edge stays cleanly below the 4 rounded MCP splay ears (no micro-steps!)
        body_pts = [
            (-28.0, PALM_Z_BOT),         # bottom radial carpal base
            (28.0, PALM_Z_BOT),          # bottom ulnar carpal base
            (37.5, 36.0),                # lower ulnar curve
            (42.0, 56.0),                # mid ulnar flank
            (41.5, 76.0),                # upper ulnar flank
            (pnk["x"] + EAR_R, pnk["z_splay"]),
            (pnk["x"] - EAR_R, 81.5),    # valley between pinky & ring
            (rng["x"] + EAR_R, 86.5),
            (rng["x"] - EAR_R, 89.0),
            (mid["x"] + EAR_R, 91.0),
            (mid["x"] - EAR_R, 91.0),
            (idx["x"] + EAR_R, 87.5),
            (idx["x"] - EAR_R, idx["z_splay"]),
            (-42.0, 76.0),               # upper radial index flank
            (-36.5, 64.0),               # transition into thenar scallop
            (-28.5, 56.5),               # upper thenar clearance edge
            (-28.0, 32.0),               # lower thenar clearance edge
        ]
        bd.Polygon(*body_pts)

        # Add the 4 rounded MCP splay clevis ears + generous flush necks
        for spec in (idx, mid, rng, pnk):
            with bd.Locations((spec["x"], spec["z_splay"])):
                bd.Circle(EAR_R)
            # Clean bridge down into palm body (reaches Z = 78.0 well inside polygon)
            neck_h = spec["z_splay"] - 78.0
            with bd.Locations((spec["x"], 78.0 + neck_h / 2.0)):
                bd.Rectangle(2.0 * EAR_R, neck_h)

        # Smooth exterior waist corners AND knuckle valley corners (R >= 2.0 mm
        # so CNC plasma kerf clears every concave knuckle valley cleanly!)
        waist_verts = [
            v for v in sk.vertices()
            if (24.0 < v.Y < 77.0) and (abs(v.X) > 26.0)
        ]
        if waist_verts:
            bd.fillet(waist_verts, radius=3.5)
        valley_verts = [
            v for v in sk.vertices()
            if (78.0 < v.Y < 93.0) and (-36.0 < v.X < 36.0)
        ]
        if valley_verts:
            bd.fillet(valley_verts, radius=2.0)

        # Cut the 4 MCP splay circular pivot bores (Ø6.0 mm)
        for spec in (idx, mid, rng, pnk):
            with bd.Locations((spec["x"], spec["z_splay"])):
                bd.Circle(BORE_LARGE / 2.0, mode=bd.Mode.SUBTRACT)

        # Cut vertical spar interlocking tab slots (X = -21, 0, +21; at Z = 44 & Z = 65)
        for sx in PALM_SPAR_XS:
            for sz in (ACT_LOW_Z, ACT_HIGH_Z):
                with bd.Locations((sx, sz)):
                    bd.Rectangle(SLOT_AL, SPAR_TAB_W + 0.30, mode=bd.Mode.SUBTRACT)

        # Cut ulnar edge rib tab slot at X = +39.5, Z = 65.0
        with bd.Locations((PALM_ULNAR_RIB_X, ACT_HIGH_Z)):
            bd.Rectangle(SLOT_AL, SPAR_TAB_W + 0.30, mode=bd.Mode.SUBTRACT)

        # Cut horizontal bulkhead interlocking tab slots
        # Low bulkhead (Z = 34.0): tabs at X = -10.5, +10.5
        for bx in (-10.5, 10.5):
            with bd.Locations((bx, PALM_BULKHEAD_LOW_Z)):
                bd.Rectangle(BH_TAB_W + 0.30, SLOT_AL, mode=bd.Mode.SUBTRACT)

        # Mid bulkhead (Z = 54.0): tabs at X = -10.5, +10.5, +30.5
        for bx in (-10.5, 10.5, 30.5):
            with bd.Locations((bx, PALM_BULKHEAD_MID_Z)):
                bd.Rectangle(BH_TAB_W + 0.30, SLOT_AL, mode=bd.Mode.SUBTRACT)

        # Top bulkhead (Z = 76.0): tabs at X = -31.0, -10.5, +10.5, +30.5
        for bx in (-31.0, -10.5, 10.5, 30.5):
            with bd.Locations((bx, PALM_BULKHEAD_TOP_Z)):
                bd.Rectangle(BH_TAB_W + 0.30, SLOT_AL, mode=bd.Mode.SUBTRACT)

        # Sculpted truss lightening windows (revealing internal stainless/bronze actuation!)
        # All windows sit cleanly inside bays with >= 4.0 mm solid webs to every slot/edge
        if not is_palmar:
            # Dorsal plate: crisp wide exoskeleton viewing windows in the 4 central bays
            for bx in (-10.5, 10.5):
                with bd.Locations((bx, ACT_LOW_Z)):
                    bd.RectangleRounded(11.0, 9.5, radius=2.2, mode=bd.Mode.SUBTRACT)
                with bd.Locations((bx, ACT_HIGH_Z)):
                    bd.RectangleRounded(11.0, 10.5, radius=2.2, mode=bd.Mode.SUBTRACT)
            # Ulnar & radial upper bay windows (web >= 3.0 mm to every edge & slot)
            with bd.Locations((29.5, ACT_HIGH_Z)):
                bd.RectangleRounded(8.0, 9.5, radius=2.0, mode=bd.Mode.SUBTRACT)
            with bd.Locations((-29.0, 68.0)):
                bd.RectangleRounded(6.5, 6.5, radius=1.8, mode=bd.Mode.SUBTRACT)
            # Lower carpal truss windows (Z = 27.5)
            for bx in (-10.5, 10.5):
                with bd.Locations((bx, 27.5)):
                    bd.SlotOverall(11.0, 4.5, mode=bd.Mode.SUBTRACT)
        else:
            # Palmar plate: distinctive plasma-cut transverse grip traction slots
            # in the palmar pad area + viewing slots for the actuation rockers
            for bx in (-10.5, 10.5):
                for dy in (-3.2, 3.2):
                    with bd.Locations((bx, ACT_LOW_Z + dy)):
                        bd.SlotOverall(11.0, 2.4, mode=bd.Mode.SUBTRACT)
                    with bd.Locations((bx, ACT_HIGH_Z + dy)):
                        bd.SlotOverall(11.0, 2.4, mode=bd.Mode.SUBTRACT)
            with bd.Locations((29.5, ACT_HIGH_Z)):
                bd.SlotOverall(8.0, 3.8, mode=bd.Mode.SUBTRACT)
            for bx in (-10.5, 10.5):
                with bd.Locations((bx, 27.5)):
                    bd.SlotOverall(10.0, 3.5, mode=bd.Mode.SUBTRACT)

    return sk.sketch


@model
def palm_dorsal_plate():
    """2.0 mm 6061-T6 Aluminum dorsal (back-of-hand) structural shell plate."""
    sk = _palm_outer_profile_sketch(is_palmar=False)
    part = extrude_centered(sk, T_AL)
    return apply_finish(part, "al_light", "palm_dorsal_plate")


@model
def palm_palmar_plate():
    """2.0 mm 6061-T6 Aluminum palmar (front-of-hand) structural shell plate."""
    sk = _palm_outer_profile_sketch(is_palmar=True)
    part = extrude_centered(sk, T_AL)
    return apply_finish(part, "al_light", "palm_palmar_plate")


def _make_palm_vertical_spar(has_bot_tab: bool, label: str):
    """Build one 2.0 mm Al vertical longitudinal spar in local XY (X=world Y, Y=world Z).

    Spans:
      Y (world Z): PALM_Z_BOT (21.0) to PALM_BULKHEAD_TOP_Z - T_AL/2 (75.0),
                   with optional bottom tenon down into wrist_collar_plate (19.0..21.0)
                   and top tenon up into palm_bulkhead_top (75.0..77.0).
      X (world Y): -PALM_Y_INNER (-9.0) to +PALM_Y_INNER (+9.0),
                   with tabs at Z=44 & Z=65 protruding to +/-PALM_Y_OUTER (+/-11.0).
      Half-lap notches from -X (world -Y) to X = +0.15 at Z=34 & Z=54 for bulkheads!
      Rectangular slots at (0, 44) & (0, 65) for the two internal actuation crossbars!
    """
    z_top_body = PALM_BULKHEAD_TOP_Z - T_AL / 2.0  # 75.0
    body_h = z_top_body - PALM_Z_BOT               # 54.0
    z_mid = (PALM_Z_BOT + z_top_body) / 2.0        # 48.0

    with bd.BuildSketch() as sk:
        # Main vertical rib rectangle
        with bd.Locations((0.0, z_mid)):
            bd.Rectangle(2.0 * PALM_Y_INNER, body_h)
        # Dorsal & palmar interlocking tabs at Z = 44 and Z = 65
        for sz in (ACT_LOW_Z, ACT_HIGH_Z):
            with bd.Locations((0.0, sz)):
                bd.Rectangle(2.0 * PALM_Y_OUTER, SPAR_TAB_W)
        # Bottom tenon tab into wrist_collar_plate (Z = 19.0 to 21.0)
        if has_bot_tab:
            with bd.Locations((0.0, WRIST_NECK_Z1 + T_AL / 2.0)):
                bd.Rectangle(SPAR_BOT_TAB_W, T_AL)
        # Top tenon tab into palm_bulkhead_top (Z = 75.0 to 77.0)
        with bd.Locations((0.0, PALM_BULKHEAD_TOP_Z)):
            bd.Rectangle(SPAR_TOP_TAB_W, T_AL)

        # Half-lap notches at Z = 34.0 and Z = 54.0 from X = -9.0 to X = +0.15
        # Depth = 9.15 mm, width = 2.30 mm -> aspect = 3.98 <= 5.0 (zero warning!)
        notch_x_min = -PALM_Y_INNER - 0.1
        notch_x_max = 0.15
        notch_w_x = notch_x_max - notch_x_min
        notch_cx = (notch_x_min + notch_x_max) / 2.0
        for bz in (PALM_BULKHEAD_LOW_Z, PALM_BULKHEAD_MID_Z):
            with bd.Locations((notch_cx, bz)):
                bd.Rectangle(notch_w_x, SLOT_AL, mode=bd.Mode.SUBTRACT)

        # Keyed actuation crossbar slots at (0, ACT_LOW_Z) & (0, ACT_HIGH_Z)
        # Crossbar is 2.0 mm thick (along Z) x 5.2 mm wide (along Y)
        for az in (ACT_LOW_Z, ACT_HIGH_Z):
            with bd.Locations((0.0, az)):
                bd.Rectangle(5.5, SLOT_AL, mode=bd.Mode.SUBTRACT)

    part = extrude_centered(sk.sketch, T_AL)
    return apply_finish(part, "al_dark", label)


@model
def palm_spar_outer():
    """2.0 mm Al vertical longitudinal spar for X = -21 and X = +21 (with bottom wrist tenon)."""
    return _make_palm_vertical_spar(has_bot_tab=True, label="palm_spar_outer")


@model
def palm_spar_center():
    """2.0 mm Al central vertical longitudinal spar for X = 0 (bridges wrist conduit bore)."""
    return _make_palm_vertical_spar(has_bot_tab=False, label="palm_spar_center")


@model
def palm_ulnar_rib():
    """2.0 mm Al ulnar side structural closing rib at X = +39.5, Z = 55..75 mm."""
    z0 = PALM_BULKHEAD_MID_Z + T_AL / 2.0  # 55.0
    z1 = PALM_BULKHEAD_TOP_Z - T_AL / 2.0  # 75.0
    zc = (z0 + z1) / 2.0                   # 65.0
    h = z1 - z0                            # 20.0
    with bd.BuildSketch() as sk:
        with bd.Locations((0.0, zc)):
            bd.Rectangle(2.0 * PALM_Y_INNER, h)
        # Tabs into dorsal & palmar plates
        with bd.Locations((0.0, ACT_HIGH_Z)):
            bd.Rectangle(2.0 * PALM_Y_OUTER, SPAR_TAB_W)
        # Bottom & top tenons into mid & top bulkheads
        with bd.Locations((0.0, PALM_BULKHEAD_MID_Z)):
            bd.Rectangle(SPAR_TOP_TAB_W, T_AL)
        with bd.Locations((0.0, PALM_BULKHEAD_TOP_Z)):
            bd.Rectangle(SPAR_TOP_TAB_W, T_AL)
        # Central weight-relief slot
        with bd.Locations((0.0, zc)):
            bd.SlotOverall(8.5, 5.0, mode=bd.Mode.SUBTRACT)
    part = extrude_centered(sk.sketch, T_AL)
    return apply_finish(part, "al_dark", "palm_ulnar_rib")


def _make_thumb_cmc_bulkhead(
    x_min: float,
    x_max: float,
    tab_xs: tuple[float, ...],
    has_ulnar_slot: bool,
    label: str,
):
    """Build a 2.0 mm Al horizontal transverse bulkhead (in XY plane) that
    integrates a monolithic Thumb CMC Opposition Clevis Ear at THUMB_CMC_ORIGIN!

    Half-lap notches from +Y (Y = +9.0) to Y = -0.15 at PALM_SPAR_XS (-21, 0, +21)
    mate with the vertical spars with 0.15 mm clearance per side and 0.30 mm bottom gap.
    """
    tx, ty, _ = THUMB_CMC_ORIGIN  # (-37.0, -10.5)

    with bd.BuildSketch() as sk:
        # Main rectangular bulkhead inside palm cavity (Y in [-9, +9])
        w = x_max - x_min
        cx = (x_min + x_max) / 2.0
        with bd.Locations((cx, 0.0)):
            bd.Rectangle(w, 2.0 * PALM_Y_INNER)

        # Interlocking tabs into palmar (-Y) and dorsal (+Y) plates
        for bx in tab_xs:
            with bd.Locations((bx, 0.0)):
                bd.Rectangle(BH_TAB_W, 2.0 * PALM_Y_OUTER)

        # Monolithic cantilevered Thumb CMC Clevis Ear extending from radial edge to (tx, ty)
        # Neck stays strictly inside Y in [-8.5, +2.0] until X < -29.8 (well outside
        # palm_palmar_plate's radial edge at X = -28.5!), guaranteeing zero interference!
        bd.Polygon(
            (x_min + 2.0, -8.5),
            (-29.8, -8.5),
            (tx, ty - THUMB_EAR_R),
            (tx - THUMB_EAR_R, ty),
            (tx + 1.0, ty + THUMB_EAR_R),
            (-29.8, 2.5),
            (x_min + 2.0, 2.5),
        )
        with bd.Locations((tx, ty)):
            bd.Circle(THUMB_EAR_R)

        # Cut circular Ø6.0 mm vertical Thumb CMC opposition bore
        with bd.Locations((tx, ty)):
            bd.Circle(BORE_LARGE / 2.0, mode=bd.Mode.SUBTRACT)

        # Cut half-lap notches for the 3 vertical spars from +Y (Y = +9.0) to Y = -0.15
        notch_y_min = -0.15
        notch_y_max = PALM_Y_INNER + 0.1
        notch_h_y = notch_y_max - notch_y_min
        notch_cy = (notch_y_min + notch_y_max) / 2.0
        for sx in PALM_SPAR_XS:
            with bd.Locations((sx, notch_cy)):
                bd.Rectangle(SLOT_AL, notch_h_y, mode=bd.Mode.SUBTRACT)

        # Optional mortise slot for ulnar side rib bottom tenon at X = +39.5
        if has_ulnar_slot:
            with bd.Locations((PALM_ULNAR_RIB_X, 0.0)):
                bd.Rectangle(SLOT_AL, SPAR_TOP_TAB_W + 0.30, mode=bd.Mode.SUBTRACT)

        # Tendon routing pass-through holes in the bays (center X = -10.5, +10.5, Y = -4.0)
        for hx in (-10.5, 10.5):
            with bd.Locations((hx, -4.0)):
                bd.SlotOverall(8.5, 4.0, mode=bd.Mode.SUBTRACT)

    part = extrude_centered(sk.sketch, T_AL)
    return apply_finish(part, "al_dark", label)


@model
def palm_bulkhead_low():
    """2.0 mm Al lower palm bulkhead (Z=34) with integrated lower Thumb CMC ear."""
    return _make_thumb_cmc_bulkhead(
        x_min=-27.5,
        x_max=34.0,
        tab_xs=(-10.5, 10.5),
        has_ulnar_slot=False,
        label="palm_bulkhead_low",
    )


@model
def palm_bulkhead_mid():
    """2.0 mm Al mid palm bulkhead (Z=54) with integrated upper Thumb CMC ear."""
    return _make_thumb_cmc_bulkhead(
        x_min=-28.5,
        x_max=41.5,
        tab_xs=(-10.5, 10.5, 30.5),
        has_ulnar_slot=True,
        label="palm_bulkhead_mid",
    )


@model
def palm_bulkhead_top():
    """2.0 mm Al upper metacarpal bulkhead (Z=76) with spar tenon & tendon slots."""
    x_min, x_max = -41.5, 41.5
    with bd.BuildSketch() as sk:
        with bd.Locations(((x_min + x_max) / 2.0, 0.0)):
            bd.Rectangle(x_max - x_min, 2.0 * PALM_Y_INNER)
        # Interlocking tabs into dorsal & palmar plates
        for bx in (-31.0, -10.5, 10.5, 30.5):
            with bd.Locations((bx, 0.0)):
                bd.Rectangle(BH_TAB_W, 2.0 * PALM_Y_OUTER)
        # Closed tenon slots for the 3 vertical spars + ulnar edge rib
        for sx in (*PALM_SPAR_XS, PALM_ULNAR_RIB_X):
            with bd.Locations((sx, 0.0)):
                bd.Rectangle(SLOT_AL, SPAR_TOP_TAB_W + 0.30, mode=bd.Mode.SUBTRACT)
        # 4 sculpted oval tendon-routing pass-through cutouts beneath the 4 fingers
        for fx in (-31.5, -10.5, 10.5, 29.5):
            with bd.Locations((fx, 0.0)):
                bd.SlotOverall(7.4, 5.2, mode=bd.Mode.SUBTRACT)

    part = extrude_centered(sk.sketch, T_AL)
    return apply_finish(part, "al_dark", "palm_bulkhead_top")


@model
def palm_actuation_shaft_bar():
    """2.0 mm 6061-T6 Al flat keyed internal actuation rocker shaft bar (71 x 5.2 x 2.0 mm)."""
    with bd.BuildSketch() as sk:
        bd.RectangleRounded(71.0, 5.2, radius=1.0)
    part = extrude_centered(sk.sketch, T_AL)
    return apply_finish(part, "al_light", "palm_actuation_shaft_bar")


@model
def palm_actuation_rocker():
    """1.5 mm 304 SS internal tendon drive bellcrank rocker (visible through palm windows)."""
    # Local XY -> mapped to world YZ inside each finger bay!
    # Hub R=5.2 at (0,0) + eccentric lever arm to (0, +7.2) with Ø2.1 tendon eye:
    # edge-to-edge bore spacing = 7.2 - 3.1 - 1.05 = 3.05 mm >= 3.0 mm (2t)!
    # eye-to-edge wall = 2.65 - 1.05 = 1.60 mm >= 1.5 mm (t)!
    # total length = 5.2 + 7.2 + 2.65 = 15.05 mm >= 15.0 mm (10t)!
    with bd.BuildSketch() as sk:
        with bd.Locations((0.0, 0.0)):
            bd.Circle(5.2)
        with bd.Locations((0.0, 7.2)):
            bd.Circle(2.65)
        bd.Polygon((-4.8, 0.0), (4.8, 0.0), (2.5, 7.2), (-2.5, 7.2))
        # Central bore clearing the 5.2 x 2.0 mm shaft bar (circ dia = 5.57 mm -> Ø6.2 mm bore)
        with bd.Locations((0.0, 0.0)):
            bd.Circle(6.2 / 2.0, mode=bd.Mode.SUBTRACT)
        # Eccentric tendon clevis eye (Ø2.1 mm)
        with bd.Locations((0.0, 7.2)):
            bd.Circle(1.05, mode=bd.Mode.SUBTRACT)
    part = extrude_centered(sk.sketch, T_SS)
    return apply_finish(part, "ss_bright", "palm_actuation_rocker")


@model
def palm_tensioner_lever():
    """1.2 mm C510 Bronze internal lower-bay tendon tensioner cam plate."""
    # Hub R=4.8 at (0,0) + arm to (0, +6.6) with Ø2.0 eye:
    # bore spacing = 6.6 - 3.1 - 1.0 = 2.50 mm >= 2.4 mm (2t)!
    # wall = 2.4 - 1.0 = 1.40 mm >= 1.2 mm (t)!
    # total length = 4.8 + 6.6 + 2.4 = 13.8 mm >= 12.0 mm (10t)!
    with bd.BuildSketch() as sk:
        with bd.Locations((0.0, 0.0)):
            bd.Circle(4.8)
        with bd.Locations((0.0, 6.6)):
            bd.Circle(2.4)
        bd.Polygon((-4.4, 0.0), (4.4, 0.0), (2.25, 6.6), (-2.25, 6.6))
        with bd.Locations((0.0, 0.0)):
            bd.Circle(6.2 / 2.0, mode=bd.Mode.SUBTRACT)
        with bd.Locations((0.0, 6.6)):
            bd.Circle(1.0, mode=bd.Mode.SUBTRACT)
    part = extrude_centered(sk.sketch, T_BR)
    return apply_finish(part, "bronze", "palm_tensioner_lever")


@model
def palm_chassis():
    """Complete interlocking CNC plasma-cut palm chassis (including wrist adapter)."""
    wrist = wrist_assembly().shape

    # Outer dorsal (+Y = +10) and palmar (-Y = -10) plates
    # Rot(90, 0, 0) maps local (x, y, z) -> (x, -z, y) = (world X, -thickness, world Z)
    dorsal = bd.Pos(0, PALM_Y_OUTER - T_AL / 2.0, 0) * bd.Rot(90, 0, 0) * palm_dorsal_plate().shape
    dorsal.label = "palm_dorsal_plate"

    palmar = bd.Pos(0, -(PALM_Y_OUTER - T_AL / 2.0), 0) * bd.Rot(90, 0, 0) * palm_palmar_plate().shape
    palmar.label = "palm_palmar_plate"

    # 3 vertical longitudinal spars (local X -> world Y, local Y -> world Z, local Z -> world X)
    # Rot(0, 0, 90) * Rot(90, 0, 0) maps (x, y, z) -> (z, x, y)
    spar_rot = bd.Rot(0, 0, 90) * bd.Rot(90, 0, 0)
    spar_outer_proto = palm_spar_outer().shape
    spar_center_proto = palm_spar_center().shape

    spar_rad = bd.Pos(-21.0, 0, 0) * spar_rot * spar_outer_proto
    spar_rad.label = "palm_spar_radial"
    spar_mid = bd.Pos(0.0, 0, 0) * spar_rot * spar_center_proto
    spar_mid.label = "palm_spar_center"
    spar_uln = bd.Pos(21.0, 0, 0) * spar_rot * spar_outer_proto
    spar_uln.label = "palm_spar_ulnar"

    ulnar_rib = bd.Pos(PALM_ULNAR_RIB_X, 0, 0) * spar_rot * palm_ulnar_rib().shape
    ulnar_rib.label = "palm_ulnar_rib"

    # 3 horizontal transverse bulkheads (already in XY, extruded along Z)
    bh_low = bd.Pos(0, 0, PALM_BULKHEAD_LOW_Z) * palm_bulkhead_low().shape
    bh_low.label = "palm_bulkhead_low"
    bh_mid = bd.Pos(0, 0, PALM_BULKHEAD_MID_Z) * palm_bulkhead_mid().shape
    bh_mid.label = "palm_bulkhead_mid"
    bh_top = bd.Pos(0, 0, PALM_BULKHEAD_TOP_Z) * palm_bulkhead_top().shape
    bh_top.label = "palm_bulkhead_top"

    # 2 keyed internal actuation crossbar shafts (X=length, Y=width 5.2, Z=thickness 2.0)
    # Place centered at X=4.0 (spans -33..+41? Make symmetric X=0 spans -37..+37 -> Wait:
    # check palm radial edge at Z=44 is X=-29! So lower bar shifted to X=+4 spans [-33, +41]? No,
    # keep lower shaft bar shorter or shifted cleanly inside [-27, +36]!)
    # Wait: let's keep upper shaft at X=0 (spans -37..+37, well inside [-40, +38.5]!)
    # and lower shaft shifted to X=+4 (Wait: 74 mm spans [-33, +41] -> would poke out at X=-29!).
    # Let's place upper shaft at (0, 0, ACT_HIGH_Z) inside [-37, +37], and for lower bay
    # let's make shaft bar centered cleanly inside the palm [-25, +35] (or trim shaft length to 58 mm
    # so both bars sit cleanly inside [-27, +31]!). Let's check: X=-21, 0, +21 are within [-27, +31]!
    shaft_proto = palm_actuation_shaft_bar().shape
    # Check: palm_actuation_shaft_bar is 74 mm -> let's place upper at X=0 (spans -37..+37; ulnar rib is at 38.5! Clear!)
    # Actually at Z=44, palm radial edge is -29 and ulnar edge is +38 -> [-27, +35] is 62 mm.
    # Let's check both bays: rockers sit at X = -10.5, +10.5, +30.5 (and -30.5 in upper bay)!
    shaft_high = bd.Pos(0.0, 0.0, ACT_HIGH_Z) * shaft_proto
    shaft_high.label = "actuation_shaft_upper"

    rocker_proto = palm_actuation_rocker().shape
    lever_proto = palm_tensioner_lever().shape

    internal_parts = [shaft_high]
    # 4 stainless actuation bellcrank rockers in upper bay (Index, Middle, Ring, Pinky!)
    for name, rx, tilt in (
        ("index", -30.5, -24.0),
        ("middle", -10.5, 22.0),
        ("ring", 10.5, -20.0),
        ("pinky", 29.5, 26.0),
    ):
        r = bd.Pos(rx, 0.0, ACT_HIGH_Z) * bd.Rot(tilt, 0, 0) * spar_rot * rocker_proto
        r.label = f"actuation_rocker_{name}"
        internal_parts.append(r)

    shaft_low = bd.Pos(3.0, 0.0, ACT_LOW_Z) * palm_tensioner_shaft_bar().shape
    shaft_low.label = "actuation_shaft_lower"
    internal_parts.append(shaft_low)

    for name, lx, tilt in (
        ("mid_rad", -10.5, 32.0),
        ("mid_uln", 10.5, -32.0),
        ("ulnar", 28.5, 28.0),
    ):
        lv = bd.Pos(lx, 0.0, ACT_LOW_Z) * bd.Rot(tilt, 0, 0) * spar_rot * lever_proto
        lv.label = f"tensioner_lever_{name}"
        internal_parts.append(lv)

    return bd.Compound(
        children=[
            wrist,
            dorsal,
            palmar,
            spar_rad,
            spar_mid,
            spar_uln,
            ulnar_rib,
            bh_low,
            bh_mid,
            bh_top,
            *internal_parts,
        ],
        label="palm_chassis",
    )


@model
def palm_tensioner_shaft_bar():
    """2.0 mm 6061-T6 Al flat keyed lower-bay tensioner crossbar (56 x 5.2 x 2.0 mm)."""
    with bd.BuildSketch() as sk:
        bd.RectangleRounded(56.0, 5.2, radius=1.0)
    part = extrude_centered(sk.sketch, T_AL)
    return apply_finish(part, "al_light", "palm_tensioner_shaft_bar")


if __name__ == "__main__":
    p = palm_chassis()
    print("PALM_ID:", p.id)
