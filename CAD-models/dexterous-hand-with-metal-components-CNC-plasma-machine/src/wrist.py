"""CNC plasma-cut wrist mounting adapter for PLASMA-HAND H5.

Six flat sheet-metal components interlocked via tab-and-slot mortises:
  - wrist_base_flange (1.5 mm 304 SS): circular humanoid wrist bolt interface
  - wrist_collar_plate (2.0 mm 6061-T6 Al): carpal base bulkhead for the palm
  - 4 radial wrist gussets (2.0 mm 6061-T6 Al): load-bearing neck truss

Check: cad model dfm "$ID" --process sheet --kerf 0.5 --sheet-size 1219x2438
"""

import math
import build123d as bd
from cad import model

from lib.plasma_parts import apply_finish, extrude_centered
from lib.spec import (
    PALM_SPAR_XS,
    PALM_Y_INNER,
    PALM_Y_OUTER,
    SLOT_AL,
    T_AL,
    T_SS,
    WRIST_BCD,
    WRIST_BOLT_D,
    WRIST_CONDUIT_D,
    WRIST_FLANGE_OD,
    WRIST_NECK_Z0,
    WRIST_NECK_Z1,
    WRIST_TOP_Z,
)

# Gusset placements (mutually non-intersecting by >= 2 mm, all webs >= 2.15 mm)
GUSSET_FB_Y = 10.2     # Palmar/dorsal gussets centered on Y = +/-10.2 (4.05 mm clear of conduit)
GUSSET_FB_W = 22.0     # X width of palmar/dorsal gussets (X in [-11, +11])
GUSSET_FB_TAB_W = 8.0  # Tab width along X
GUSSET_LR_X = 14.0     # Left/right gussets centered on X = +/-14.0 (clear of [-11, +11])
GUSSET_LR_W = 16.0     # Y width of left/right gussets (Y in [-8, +8])
GUSSET_LR_TAB_W = 8.0  # Tab width along Y

# Palm vertical spar bottom tenon slots in wrist_collar_plate (X = -21, +21)
SPAR_BOT_TAB_W = 8.0   # Tab width along Y in wrist_collar_plate
COLLAR_CONDUIT_D = 10.0  # Ø10 mm central cable/tendon conduit bore


@model
def wrist_base_flange():
    """1.5 mm 304 Stainless Steel humanoid wrist bolt flange (Z = 0.0 to 1.5 mm)."""
    r_od = WRIST_FLANGE_OD / 2.0
    with bd.BuildSketch() as sk:
        # Circular flange with twin +/-X robot-wrist indexing flats (cleanly splits
        # 360-deg seam for plasma lead-in and mechanical wrist orientation keying)
        bd.Circle(r_od)
        with bd.Locations((-r_od - 4.0, 0.0), (r_od + 4.0, 0.0)):
            bd.Rectangle(10.0, 30.0, mode=bd.Mode.SUBTRACT)
        flat_verts = [v for v in sk.vertices() if abs(abs(v.X) - (r_od - 1.0)) < 0.2]
        if flat_verts:
            bd.fillet(flat_verts, radius=3.0)
        # Central tendon/wire conduit bore
        bd.Circle(COLLAR_CONDUIT_D / 2.0, mode=bd.Mode.SUBTRACT)
        # 6x M5 mounting bolt holes on BCD (30, 90, 150, 210, 270, 330 deg)
        for deg in (30, 90, 150, 210, 270, 330):
            rad = math.radians(deg)
            bx = (WRIST_BCD / 2.0) * math.cos(rad)
            by = (WRIST_BCD / 2.0) * math.sin(rad)
            with bd.Locations((bx, by)):
                bd.Circle(WRIST_BOLT_D / 2.0, mode=bd.Mode.SUBTRACT)
        # 2x palmar/dorsal gusset tab slots at Y = +/-10.2, X = 0
        for sy in (-GUSSET_FB_Y, GUSSET_FB_Y):
            with bd.Locations((0.0, sy)):
                bd.Rectangle(GUSSET_FB_TAB_W + 0.30, SLOT_AL, mode=bd.Mode.SUBTRACT)
        # 2x left/right gusset tab slots at X = +/-14.0, Y = 0
        for sx in (-GUSSET_LR_X, GUSSET_LR_X):
            with bd.Locations((sx, 0.0)):
                bd.Rectangle(SLOT_AL, GUSSET_LR_TAB_W + 0.30, mode=bd.Mode.SUBTRACT)

    part = bd.extrude(sk.sketch, T_SS)
    return apply_finish(part, "ss_dark", "wrist_base_flange")


@model
def wrist_collar_plate():
    """2.0 mm 6061-T6 Aluminum carpal base collar / palm floor (Z = 19.0 to 21.0 mm)."""
    with bd.BuildSketch() as sk:
        # Sculpted carpal stadium footprint matching palm base width (60 x 27 mm)
        bd.SlotOverall(60.0, 27.0)
        # Central cable/tendon conduit bore (R = 5.0 mm, web = 4.05 mm to FB slots)
        bd.Circle(COLLAR_CONDUIT_D / 2.0, mode=bd.Mode.SUBTRACT)
        # 2x palmar/dorsal gusset tab slots at Y = +/-10.2, X = 0 (from below)
        for sy in (-GUSSET_FB_Y, GUSSET_FB_Y):
            with bd.Locations((0.0, sy)):
                bd.Rectangle(GUSSET_FB_TAB_W + 0.30, SLOT_AL, mode=bd.Mode.SUBTRACT)
        # 2x left/right gusset tab slots at X = +/-14.0, Y = 0 (from below)
        for sx in (-GUSSET_LR_X, GUSSET_LR_X):
            with bd.Locations((sx, 0.0)):
                bd.Rectangle(SLOT_AL, GUSSET_LR_TAB_W + 0.30, mode=bd.Mode.SUBTRACT)
        # 2x outer palm vertical spar tenon slots at X = +/-21.0 (from palm above!)
        for sx in (-21.0, 21.0):
            with bd.Locations((sx, 0.0)):
                bd.Rectangle(SLOT_AL, SPAR_BOT_TAB_W + 0.30, mode=bd.Mode.SUBTRACT)

    part = bd.Pos(0, 0, WRIST_NECK_Z1) * bd.extrude(sk.sketch, T_AL)
    return apply_finish(part, "al_dark", "wrist_collar_plate")


def _make_gusset(width: float, tab_w: float, has_window: bool = True):
    """Build a 2.0 mm aluminum wrist neck gusset in local XY (X=width, Y=height Z)."""
    body_h = WRIST_NECK_Z1 - WRIST_NECK_Z0  # 17.5 mm
    total_h = WRIST_TOP_Z                   # 21.0 mm (1.5 bottom tab + 17.5 body + 2.0 top tab)
    z_mid = WRIST_NECK_Z0 + body_h / 2.0

    with bd.BuildSketch() as sk:
        # Main tapered waist body between Z0 and Z1
        pts = [
            (-width / 2.0, WRIST_NECK_Z0),
            (width / 2.0, WRIST_NECK_Z0),
            (width * 0.44, WRIST_NECK_Z1),
            (-width * 0.44, WRIST_NECK_Z1),
        ]
        bd.Polygon(*pts)
        # Bottom tab into wrist_base_flange (Z = 0.0 to 1.5 mm)
        with bd.Locations((0.0, WRIST_NECK_Z0 / 2.0)):
            bd.Rectangle(tab_w, WRIST_NECK_Z0)
        # Top tab into wrist_collar_plate (Z = 19.0 to 21.0 mm)
        with bd.Locations((0.0, WRIST_NECK_Z1 + T_AL / 2.0)):
            bd.Rectangle(tab_w, T_AL)
        # Lightening hole in center if wide enough (web >= 3.0 mm)
        if has_window and width >= 20.0:
            with bd.Locations((0.0, z_mid)):
                bd.SlotOverall(width * 0.42, 6.0, mode=bd.Mode.SUBTRACT)
        elif has_window and width >= 15.0:
            with bd.Locations((0.0, z_mid)):
                bd.Circle(3.2, mode=bd.Mode.SUBTRACT)

    return extrude_centered(sk.sketch, T_AL)


@model
def wrist_gusset_fb():
    """2.0 mm 6061-T6 Al front/back (palmar/dorsal) wrist neck gusset."""
    part = _make_gusset(GUSSET_FB_W, GUSSET_FB_TAB_W, has_window=True)
    return apply_finish(part, "al_dark", "wrist_gusset_fb")


@model
def wrist_gusset_lr():
    """2.0 mm 6061-T6 Al left/right (radial/ulnar) wrist neck gusset."""
    part = _make_gusset(GUSSET_LR_W, GUSSET_LR_TAB_W, has_window=True)
    return apply_finish(part, "al_dark", "wrist_gusset_lr")


@model
def wrist_assembly():
    """Complete CNC plasma-cut wrist mounting adapter sub-assembly."""
    flange = wrist_base_flange().shape
    collar = wrist_collar_plate().shape

    fb_proto = wrist_gusset_fb().shape
    # Map local XY -> world XZ (local +X -> +X, local +Y -> +Z, local +Z -> -Y)
    # Rot(90, 0, 0) maps (x, y, z) -> (x, -z, y)
    gusset_palmar = bd.Pos(0, -GUSSET_FB_Y, 0) * bd.Rot(90, 0, 0) * fb_proto
    gusset_palmar.label = "wrist_gusset_palmar"
    gusset_dorsal = bd.Pos(0, GUSSET_FB_Y, 0) * bd.Rot(90, 0, 0) * fb_proto
    gusset_dorsal.label = "wrist_gusset_dorsal"

    lr_proto = wrist_gusset_lr().shape
    # Map local XY -> world YZ (local +X -> +Y, local +Y -> +Z, local +Z -> +X)
    # Rot(0, 0, 90) * Rot(90, 0, 0): (x, y, z) -> (x, -z, y) -> (z, x, y)
    gusset_left = bd.Pos(-GUSSET_LR_X, 0, 0) * bd.Rot(0, 0, 90) * bd.Rot(90, 0, 0) * lr_proto
    gusset_left.label = "wrist_gusset_left"
    gusset_right = bd.Pos(GUSSET_LR_X, 0, 0) * bd.Rot(0, 0, 90) * bd.Rot(90, 0, 0) * lr_proto
    gusset_right.label = "wrist_gusset_right"

    return bd.Compound(
        children=[
            flange,
            collar,
            gusset_palmar,
            gusset_dorsal,
            gusset_left,
            gusset_right,
        ],
        label="wrist",
    )


if __name__ == "__main__":
    w = wrist_assembly()
    print("WRIST_ID:", w.id)
