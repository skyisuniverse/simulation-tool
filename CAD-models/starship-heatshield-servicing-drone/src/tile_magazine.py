"""Underslung 4-Tile Hexagonal TPS Cassette Magazine & Telescoping Handover Shuttle.

Mounted beneath the drone's central chassis deck (between the landing skids),
the magazine stores 4 spare SpaceX Starship ceramic heatshield tiles near the
aircraft's center of gravity:
- 3 reserve tiles stacked inside an open skeletonized CNC aluminum hex cassette
  with a spring-indexed bottom elevator platen and quick-release swap latches.
- 1 active fresh tile carried on a slotted carbon/aluminum handover shuttle tray
  riding on twin linear guide rails (`tile_shuttle` LinearJoint, 0..360 mm along +Y).
  Extending the shuttle presents the fresh tile face-up at (0, +375, -155) right
  under the 5-DOF manipulator's pick envelope, with 3 perimeter cutouts at
  90°, 210°, 330° clearing the end-effector's 3 edge-pry claws.
"""

from __future__ import annotations

import math

import build123d as bd
from cad import model

from lib.specs import (
    CHASSIS_Z_MIN,
    MAG_SHUTTLE_STROKE,
    MAG_TILE_TOP_Z,
    MAG_Y_HOME,
    TILE_RADIUS,
    TILE_THICK,
    mat_alu_dark,
    mat_alu_machined,
    mat_carbon,
    mat_safety_orange,
    mat_stainless,
    mat_titanium,
)
from tile import make_hex_tile_parts


def make_magazine_fixed_parts() -> list[bd.Shape]:
    """Fixed underslung rail chassis, 6-post skeletonized hex cassette cage,
    3 stacked reserve ceramic tiles, bottom elevator platen, and swap latches.
    """
    parts: list[bd.Shape] = []

    # 1. Twin longitudinal machined aluminum linear rail housings bolted under chassis deck
    # Chassis bottom is Z = -80.0 mm; rails span Z in [-114, -80.2], Y in [-255, +205], X = ±164
    rail_y_min = -255.0
    rail_y_max = 205.0
    rail_len = rail_y_max - rail_y_min
    rail_y_mid = (rail_y_min + rail_y_max) / 2.0

    for side, sx in (("port", -1.0), ("stbd", 1.0)):
        # Open-bottom inverted-L rail channel (outer wall |X| in [168, 177], top flange Z in [-86, -80.2])
        rx = sx * 166.0
        rail = bd.Pos(rx, rail_y_mid, -97.1) * bd.Box(22.0, rail_len, 33.8)
        # Carve open-bottom track pocket (|X| in [154, 168], Z in [-116, -86]) so drop arm clears cleanly
        groove = bd.Pos(sx * 161.0, rail_y_mid, -101.0) * bd.Box(14.0, rail_len + 2.0, 30.0)
        rail = rail - groove
        rail.material = mat_alu_machined()
        rail.color = "#9aa4b0"
        rail.label = f"mag_linear_rail_{side}"
        parts.append(rail)

        # Hardened stainless guide rod suspended cleanly inside upper pocket (Z = -90.0)
        rod = (
            bd.Pos(sx * 161.0, rail_y_mid, -90.0)
            * bd.Rot(90, 0, 0)
            * bd.Cylinder(3.2, rail_len - 8.0)
        )
        rod.material = mat_stainless()
        rod.color = "#cdd4dc"
        rod.label = f"mag_guide_rod_{side}"
        parts.append(rod)

    # Rear & front upper cross-braces tying left/right rails (Z in [-94, -80.2])
    for tag, cy in (("aft", -245.0), ("mid", -150.0), ("fore", 195.0)):
        brace = bd.Pos(0, cy, -87.1) * bd.Box(309.0, 16.0, 13.8)
        brace.material = mat_alu_dark()
        brace.color = "#2e353f"
        brace.label = f"mag_cross_brace_{tag}"
        parts.append(brace)

    # 2. Cassette Suspension Side Hangers (bolted flush to outer wall of linear rails at |X|=177)
    for side, sx in (("port", -1.0), ("stbd", 1.0)):
        for htag, hy in (("aft", MAG_Y_HOME - 68.0), ("fore", MAG_Y_HOME + 68.0)):
            hanger = bd.Pos(sx * 181.6, hy, -193.0) * bd.Box(8.8, 22.0, 217.5)
            hanger.material = mat_alu_dark()
            hanger.color = "#2d343e"
            hanger.label = f"cassette_hanger_{side}_{htag}"
            parts.append(hanger)

    # 3. Open 6-Post Hexagonal Reserve Tile Cassette Cage (Z in [-302, -193], below shuttle!)
    # Bottom structural hex base ring & elevator platen at Z in [-302, -288]
    base_outer = bd.RegularPolygon(radius=TILE_RADIUS + 18.0, side_count=6)
    base_inner = bd.RegularPolygon(radius=TILE_RADIUS - 32.0, side_count=6)
    base_plate = bd.Pos(0, MAG_Y_HOME, -302.0) * bd.extrude(base_outer - base_inner, 13.5)
    # Side wings tying base plate cleanly to the 4 outer hanger posts at |X| = 177..186
    wings = [
        bd.Pos(sx * 155.0, MAG_Y_HOME + sy * 68.0, -295.25) * bd.Box(44.0, 22.0, 13.5)
        for sx in (-1.0, 1.0)
        for sy in (-1.0, 1.0)
    ]
    base_frame = base_plate + wings
    base_frame.material = mat_alu_machined()
    base_frame.color = "#a2acb8"
    base_frame.label = "cassette_base_frame"
    parts.append(base_frame)

    # Spring-indexed central elevator lift platen supporting the 3 reserve tiles (Z in [-294, -286])
    lift_hex = bd.RegularPolygon(radius=TILE_RADIUS - 35.0, side_count=6)
    lift_platen = bd.Pos(0, MAG_Y_HOME, -294.0) * bd.extrude(lift_hex, 8.0)
    lift_platen.material = mat_titanium()
    lift_platen.color = "#707882"
    lift_platen.label = "cassette_elevator_platen"
    parts.append(lift_platen)

    # 6 vertical hex-vertex retention corner guide posts (Z in [-288.2, -194.0])
    for k in range(6):
        ang = math.radians(60.0 * k)
        px = (TILE_RADIUS + 9.0) * math.cos(ang)
        py = MAG_Y_HOME + (TILE_RADIUS + 9.0) * math.sin(ang)
        post = bd.Pos(px, py, -288.2) * bd.Cylinder(
            6.5, 94.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
        )
        post.material = mat_carbon()
        post.color = "#242830"
        post.label = f"cassette_corner_post_{k + 1}"
        parts.append(post)

    # Quick-swap safety-orange cassette release latches seated cleanly at port/stbd hex vertices
    for side, sx in (("port", -1.0), ("stbd", 1.0)):
        latch = bd.Pos(sx * 168.8, MAG_Y_HOME, -295.25) * bd.Box(24.0, 44.0, 11.0)
        latch.material = mat_safety_orange()
        latch.color = "#e05a1e"
        latch.label = f"cassette_swap_latch_{side}"
        parts.append(latch)

    # 4. Three Reserve Starship Hex Tiles stacked cleanly inside the cassette
    # Top of stack at Z = -202.0 (leaving 10.8 mm clear below shuttle cradle bottom at Z = -191.2!)
    tile_z_bottoms = (-285.5, -255.5, -225.5)  # 24 mm tile + 6 mm vertical spacing
    for idx, tz in enumerate(tile_z_bottoms, start=1):
        tile_parts = make_hex_tile_parts(prefix=f"mag_reserve_tile_{idx}")
        tile_grp = bd.Compound(
            children=[bd.Pos(0, MAG_Y_HOME, tz) * p for p in tile_parts],
            label=f"reserve_tile_{idx}",
        )
        parts.append(tile_grp)

    return parts


def make_magazine_shuttle_parts(include_tile: bool = True) -> list[bd.Shape]:
    """Moving Handover Shuttle Assembly (slides along +Y from 0 to +360 mm).

    Built in stowed home position (centered at Y = MAG_Y_HOME = +15.0 mm).
    Carries the active fresh Starship hex tile with its outer face at Z = MAG_TILE_TOP_Z (-155 mm).
    """
    parts: list[bd.Shape] = []
    tile_z_bot = MAG_TILE_TOP_Z - TILE_THICK  # -179.0 mm
    tray_z_top = tile_z_bot - 0.2             # -179.2 mm
    tray_z_bot = tray_z_top - 11.0            # -190.2 mm

    # 1. Slotted Carbon/Aluminum Hex Shuttle Cradle supporting the active fresh tile
    tray_outer = bd.RegularPolygon(radius=TILE_RADIUS + 8.0, side_count=6)
    tray_inner = bd.RegularPolygon(radius=TILE_RADIUS - 34.0, side_count=6)
    tray = bd.Pos(0, MAG_Y_HOME, tray_z_bot) * bd.extrude(tray_outer - tray_inner, 11.0)

    # Carve 3 generous radial cutouts at 90°, 210°, 330° so end-effector extraction claws
    # never touch the shuttle cradle when picking up a fresh tile!
    claw_cutouts = []
    for deg in (90.0, 210.0, 330.0):
        rad = math.radians(deg)
        cx = 128.0 * math.cos(rad)
        cy = MAG_Y_HOME + 128.0 * math.sin(rad)
        cut = (
            bd.Pos(cx, cy, tray_z_bot - 1.0)
            * bd.Rot(0, 0, deg)
            * bd.Box(46.0, 56.0, 14.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
        )
        claw_cutouts.append(cut)

    # Add small raised corner alignment bumpers at the 6 hex vertices (outside tile perimeter!)
    bumpers = []
    for k in range(6):
        ang = math.radians(60.0 * k)
        bx = (TILE_RADIUS + 4.5) * math.cos(ang)
        by = MAG_Y_HOME + (TILE_RADIUS + 4.5) * math.sin(ang)
        bumpers.append(
            bd.Pos(bx, by, tray_z_top - 1.0)
            * bd.Cylinder(3.8, 12.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
        )

    # Add lateral bridge lugs reaching out to X = ±160 mm to meet the twin slide carriages
    side_lugs = [
        bd.Pos(sx * 149.0, MAG_Y_HOME, tray_z_bot + 5.5) * bd.Box(24.0, 38.0, 11.0)
        for sx in (-1.0, 1.0)
    ]
    tray = (tray - claw_cutouts) + bumpers + side_lugs
    tray.material = mat_carbon()
    tray.color = "#262b33"
    tray.label = "shuttle_hex_cradle"
    parts.append(tray)

    # 2. Twin Vertical Drop-Arms + Long Cantilevered Linear Slide Bars (engage chassis rails
    # throughout the entire 360 mm stroke: bar Y in [MAG_Y_HOME - 265, MAG_Y_HOME + 18])
    bar_y0 = MAG_Y_HOME - 265.0  # -250.0 mm (at stroke +360 -> +110.0, still 95 mm inside rail!)
    bar_y1 = MAG_Y_HOME + 18.0   # +33.0 mm
    bar_len = bar_y1 - bar_y0
    bar_y_mid = (bar_y0 + bar_y1) / 2.0

    for side, sx in (("port", -1.0), ("stbd", 1.0)):
        # Slide bar rides inside rail groove: |X| in [155.5, 166.5], Z in [-109.5, -94.5]
        slide_bar = bd.Pos(sx * 161.0, bar_y_mid, -102.0) * bd.Box(11.0, bar_len, 15.0)
        # Vertical drop cheek from slide bar down to shuttle cradle lug (Z in [-189.5, -109.5])
        drop_arm = bd.Pos(sx * 161.0, MAG_Y_HOME, -149.5) * bd.Box(11.0, 36.0, 80.0)
        # Trim lower 11 mm where cradle lug meets drop arm cleanly by fusing or stopping above lug
        runner = slide_bar + (bd.Pos(sx * 161.0, MAG_Y_HOME, -144.3) * bd.Box(11.0, 36.0, 69.6))
        runner.material = mat_titanium()
        runner.color = "#7a838e"
        runner.label = f"shuttle_slide_arm_{side}"
        parts.append(runner)

    # 3. Active Fresh Starship Hex Tile resting on the handover shuttle cradle!
    if include_tile:
        fresh_parts = make_hex_tile_parts(prefix="shuttle_fresh_tile")
        fresh_tile = bd.Compound(
            children=[bd.Pos(0, MAG_Y_HOME, tile_z_bot) * p for p in fresh_parts],
            label="shuttle_fresh_tile",
        )
        parts.append(fresh_tile)

    return parts


@model
def tile_magazine():
    """Underslung 4-tile hexagonal TPS cassette magazine with motorized handover shuttle."""
    fixed = bd.Compound(children=make_magazine_fixed_parts(), label="magazine_fixed")
    shuttle = bd.Compound(children=make_magazine_shuttle_parts(include_tile=True), label="magazine_shuttle")

    slide_origin = (0.0, MAG_Y_HOME, -102.0)
    slide = bd.LinearJoint(
        "tile_shuttle",
        fixed,
        axis=bd.Axis(slide_origin, (0, 1, 0)),
        linear_range=(0.0, MAG_SHUTTLE_STROKE),
    )
    bd.RigidJoint("tile_shuttle", shuttle, bd.Location(slide_origin))
    slide.connect_to(shuttle.joints["tile_shuttle"], position=0.0)

    asm = bd.Compound(children=[fixed, shuttle], label="tile_magazine")
    return asm


if __name__ == "__main__":
    tile_magazine()
