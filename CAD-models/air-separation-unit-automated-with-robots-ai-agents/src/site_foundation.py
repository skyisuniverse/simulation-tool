"""Zone 0: Site Foundation Slab, LOX Containment Bund, Ramped Robot Highway & UWB Pylons."""

import build123d as bd
from cad import model

from lib.constants import (
    COL_CONCRETE,
    COL_CONCRETE_DARK,
    COL_SAFETY_LANE,
    CURB_WALL_H,
    CURB_WALL_W,
    CURB_X_MAX,
    CURB_X_MIN,
    CURB_Y_MAX,
    CURB_Y_MIN,
    MAIN_SPINE_W,
    MAIN_SPINE_Y,
    SITE_LENGTH_X,
    SITE_WIDTH_Y,
    SLAB_THICKNESS_Z,
)
from lib.primitives import box_on_z, localization_pylon, paint_powder, robot_ramp


@model
def site_foundation():
    # Main reinforced concrete plant pad: top surface is Z = 0.0
    slab = box_on_z(SITE_LENGTH_X, SITE_WIDTH_Y, SLAB_THICKNESS_Z, 0.0, 0.0, -SLAB_THICKNESS_Z)
    slab.label = "main_concrete_pad"
    paint_powder(slab, COL_CONCRETE, finish="matte")

    # Zone 4 Cryogenic LOX Spill Containment Bund Wall (with 4.2 m ramped robot gap at Y = 0)
    gap_half = MAIN_SPINE_W / 2.0 + 300.0
    curb_len_x = CURB_X_MAX - CURB_X_MIN
    curb_mid_x = (CURB_X_MIN + CURB_X_MAX) / 2.0
    curb_n = box_on_z(curb_len_x, CURB_WALL_W, CURB_WALL_H, curb_mid_x, CURB_Y_MAX - CURB_WALL_W / 2.0, 0.0)
    curb_s = box_on_z(curb_len_x, CURB_WALL_W, CURB_WALL_H, curb_mid_x, CURB_Y_MIN + CURB_WALL_W / 2.0, 0.0)
    curb_e = box_on_z(
        CURB_WALL_W,
        (CURB_Y_MAX - CURB_Y_MIN) - 2.0 * CURB_WALL_W,
        CURB_WALL_H,
        CURB_X_MAX - CURB_WALL_W / 2.0,
        0.0,
        0.0,
    )
    # West bund wall split into North and South halves flanking the central robot crossover bridge
    west_seg_len = (CURB_Y_MAX - CURB_WALL_W) - gap_half
    curb_w_n = box_on_z(
        CURB_WALL_W,
        west_seg_len,
        CURB_WALL_H,
        CURB_X_MIN + CURB_WALL_W / 2.0,
        gap_half + west_seg_len / 2.0,
        0.0,
    )
    curb_w_s = box_on_z(
        CURB_WALL_W,
        west_seg_len,
        CURB_WALL_H,
        CURB_X_MIN + CURB_WALL_W / 2.0,
        -(gap_half + west_seg_len / 2.0),
        0.0,
    )
    # Continuous low sill across gap (260 mm high) topped with twin 8-deg crossover ramps!
    sill_h = 260.0
    sill = box_on_z(CURB_WALL_W, 2.0 * gap_half, sill_h, CURB_X_MIN + CURB_WALL_W / 2.0, 0.0, 0.0)

    bund = curb_n + curb_s + curb_e + curb_w_n + curb_w_s + sill
    bund.label = "lox_containment_bund"
    paint_powder(bund, COL_CONCRETE_DARK, finish="matte")

    # Twin 8-degree humanoid crossover ramps flanking the containment sill at Y=0
    ramp_run = 1900.0  # atan(260/1900) = 7.79 deg <= 8 deg
    ramp_west = robot_ramp(
        CURB_X_MIN - ramp_run,
        0.0,
        0.0,
        ramp_run,
        MAIN_SPINE_W,
        sill_h,
        direction="+X",
        label="bund_ramp_west",
    )
    ramp_east = robot_ramp(
        CURB_X_MIN + CURB_WALL_W + ramp_run,
        0.0,
        0.0,
        ramp_run,
        MAIN_SPINE_W,
        sill_h,
        direction="-X",
        label="bund_ramp_east",
    )

    # Robot transit highway guide stripes (flush 12 mm raised yellow strips along corridors)
    stripes = []
    # Main E-W spine borders (West side of containment ramp & East side)
    for sy in (-MAIN_SPINE_W / 2.0, MAIN_SPINE_W / 2.0):
        stripes.append(box_on_z(54500.0, 160.0, 12.0, -18000.0, MAIN_SPINE_Y + sy, 0.0))
        stripes.append(box_on_z(28000.0, 160.0, 12.0, 28500.0, MAIN_SPINE_Y + sy, 0.0))
    # Cross lane markings at X = -21500 (Zone 1/2/5) and X = +9600 (Zone 3/4/7)
    for sx in (-21500.0, 9600.0):
        stripes.append(box_on_z(160.0, 22000.0, 12.0, sx, 14500.0, 0.0))
        stripes.append(box_on_z(160.0, 22000.0, 12.0, sx, -14500.0, 0.0))
    lane_markings = stripes[0]
    for s in stripes[1:]:
        lane_markings = lane_markings + s
    lane_markings.label = "robot_highway_markings"
    paint_powder(lane_markings, COL_SAFETY_LANE, finish="matte")

    # 8 UWB + AprilTag localization beacons at key corridor intersections
    pylon_coords = [
        (-45500.0, 3200.0),
        (-21500.0, 3200.0),
        (-4500.0, 3200.0),
        (9800.0, 3200.0),
        (15800.0, -3200.0),
        (33500.0, -3200.0),
        (-16500.0, -3200.0),
        (10200.0, -3200.0),
    ]
    pylons = [
        localization_pylon(px, py, 0.0, label=f"uwb_pylon_{i + 1}")
        for i, (px, py) in enumerate(pylon_coords)
    ]

    return bd.Compound(
        children=[slab, bund, ramp_west, ramp_east, lane_markings] + pylons,
        label="site_foundation",
    )


if __name__ == "__main__":
    site_foundation()
