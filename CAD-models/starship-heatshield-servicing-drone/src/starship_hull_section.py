"""Curved SpaceX Starship 9-Meter Barrel Section with Hexagonal Ceramic TPS Heatshield.

Models an authentic curved R = 4500 mm Starship windward hull patch positioned in
the drone's operational coordinate frame (outer tile glaze face at Y = HULL_WALL_Y
at X = 0, curving back into +Y around cylinder center (0, HULL_WALL_Y + 4500, Z)):
- Brushed 304L stainless-steel primary tank barrel skin with internal ring frames
  and longitudinal stringer stiffeners.
- White ceramic-fiber thermal protection blanket (14 mm thick) bonded over the steel.
- Interlocking hexagonal black silica ceramic TPS tile array conforming to the
  curved 9 m cylinder with 4 mm inter-tile thermal expansion gaps.
- Open target servicing bay at (X = 0, Z = +50 mm) where one damaged tile has been
  removed, cleanly exposing the white thermal blanket and the 3 welded 304L
  stainless-steel tile retention pins on a Ø120 mm pitch circle!
"""

from __future__ import annotations

import math

import build123d as bd
from cad import model

from lib.specs import (
    ARM_SHOULDER_Z,
    HULL_WALL_Y,
    STARSHIP_RADIUS,
    TILE_BLANKET_THICK,
    TILE_CHAMFER,
    TILE_PIN_PCD,
    TILE_PITCH,
    TILE_RADIUS,
    TILE_THICK,
    mat_alu_dark,
    mat_ceramic_tile,
    mat_stainless,
    mat_white_shell,
)


def _curved_arc_shell(
    r_inner: float,
    r_outer: float,
    z_min: float,
    z_max: float,
    half_angle_deg: float,
    y_cyl_center: float,
) -> bd.Shape:
    """Create a smooth true-cylindrical shell sector centered at (0, y_cyl_center, 0) facing -Y."""
    a0 = math.radians(-90.0 - half_angle_deg)
    am = math.radians(-90.0)
    a1 = math.radians(-90.0 + half_angle_deg)

    def _pt(r: float, a: float) -> tuple[float, float]:
        return (r * math.cos(a), y_cyl_center + r * math.sin(a))

    o0, om, o1 = _pt(r_outer, a0), _pt(r_outer, am), _pt(r_outer, a1)
    i0, im, i1 = _pt(r_inner, a0), _pt(r_inner, am), _pt(r_inner, a1)

    wire = bd.Wire(
        [
            bd.Edge.make_three_point_arc(bd.Vector(*o0), bd.Vector(*om), bd.Vector(*o1)),
            bd.Edge.make_line(bd.Vector(*o1), bd.Vector(*i1)),
            bd.Edge.make_three_point_arc(bd.Vector(*i1), bd.Vector(*im), bd.Vector(*i0)),
            bd.Edge.make_line(bd.Vector(*i0), bd.Vector(*o0)),
        ]
    )
    face = bd.Face(wire)
    return bd.Pos(0, 0, z_min) * bd.extrude(face, z_max - z_min)


def _make_hull_tile_proto() -> bd.Shape:
    """Lightweight single-solid Starship hex tile oriented with back face at Z=0
    and chamfered reentry glaze outer face at Z=+TILE_THICK.
    """
    hex_face = bd.RegularPolygon(radius=TILE_RADIUS, side_count=6)
    tile = bd.extrude(hex_face, TILE_THICK)
    top_edges = tile.edges().filter_by_position(bd.Axis.Z, TILE_THICK - 0.1, TILE_THICK + 0.1)
    tile = tile.chamfer(TILE_CHAMFER, None, top_edges)
    tile.material = mat_ceramic_tile()
    tile.color = "#1c1f24"
    tile.label = "hull_tps_tile"
    return tile


def make_starship_hull_section_parts() -> list[bd.Shape]:
    """Build the curved Starship 9 m barrel section with open target tile cavity at (0, +50)."""
    y_cyl = HULL_WALL_Y + STARSHIP_RADIUS  # 5240.0 mm
    r_tile_out = STARSHIP_RADIUS           # 4500.0 mm (outer glaze surface)
    r_tile_back = r_tile_out - TILE_THICK  # 4476.0 mm
    r_blanket_out = r_tile_back - 0.4      # 4475.6 mm (0.4 mm clear behind chordal hex tiles)
    r_blanket_in = r_blanket_out - TILE_BLANKET_THICK  # 4461.6 mm
    r_skin_out = r_blanket_in - 0.2        # 4461.4 mm
    r_skin_in = r_skin_out - 5.0           # 4456.4 mm (5 mm 304L stainless tank skin)

    z_min = -640.0
    z_max = 760.0
    half_ang_hull = 13.5    # ~2120 mm circumferential arc width
    half_ang_blanket = 11.8  # ~1850 mm thermal blanket width (exposes bright steel border!)

    parts: list[bd.Shape] = []

    # 1. Brushed 304L Stainless-Steel Starship Tank Barrel Skin
    skin = _curved_arc_shell(r_skin_in, r_skin_out, z_min, z_max, half_ang_hull, y_cyl)
    skin.material = mat_stainless()
    skin.color = "#c8d0d8"
    skin.label = "starship_304l_skin"
    parts.append(skin)

    # Internal circumferential ring frames & vertical stringer stiffeners on back (+Y) side
    for idx, rz in enumerate((-520.0, -180.0, 160.0, 500.0), start=1):
        ring = _curved_arc_shell(r_skin_in - 42.0, r_skin_in - 1.5, rz - 12.0, rz + 12.0, half_ang_hull, y_cyl)
        ring.material = mat_stainless()
        ring.color = "#aeb7c0"
        ring.label = f"starship_ring_frame_{idx}"
        parts.append(ring)

    # 2. White Fibrous Ceramic Thermal Blanket under the hex tiles
    blanket = _curved_arc_shell(
        r_blanket_in, r_blanket_out, z_min + 75.0, z_max - 75.0, half_ang_blanket, y_cyl
    )
    blanket.material = mat_white_shell()
    blanket.color = "#ebe7df"
    blanket.label = "starship_thermal_blanket"
    parts.append(blanket)

    # 3. Three Welded 304L Stainless-Steel Tile Retention Pins in the open target bay (0, +50)!
    # Positioned on Ø120 mm PCD at 90°, 210°, 330° matching starship_hex_tile's 3 sockets.
    # Base anchored at blanket outer face (Y = y_cyl - r_blanket_out = 764.4), protruding toward
    # drone (-Y) to Y = 750.5 mm (13.9 mm protrusion, snapping into the 10.5 mm deep tile sockets!).
    pcd_r = TILE_PIN_PCD / 2.0
    for k in range(3):
        ang = math.radians(90.0 + 120.0 * k)
        px = pcd_r * math.cos(ang)
        pz = ARM_SHOULDER_Z + pcd_r * math.sin(ang)
        # Local hull blanket surface Y at px
        py_base = y_cyl - math.sqrt(r_blanket_out**2 - px**2)
        # Pin shaft + snap-clip head extending along -Y (0.35 mm clear of curved circular blanket)
        py_start = py_base - 0.35
        shaft = (
            bd.Pos(px, py_start, pz)
            * bd.Rot(90, 0, 0)
            * bd.Cylinder(4.6, 13.5, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
        )
        head = (
            bd.Pos(px, py_start - 12.9, pz)
            * bd.Rot(90, 0, 0)
            * bd.Cone(5.8, 3.6, 4.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
        )
        collar = (
            bd.Pos(px, py_start, pz)
            * bd.Rot(90, 0, 0)
            * bd.Cylinder(10.0, 2.2, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
        )
        pin = shaft + head + collar
        pin.material = mat_stainless()
        pin.color = "#d6dde4"
        pin.label = f"starship_mount_pin_{k + 1}"
        parts.append(pin)

    # 4. Interlocking Curved Hexagonal Ceramic TPS Tile Array (omitting target tile (0, 0)!)
    tile_proto = _make_hull_tile_proto()
    col_step = TILE_PITCH * math.sqrt(3.0) / 2.0  # 211.31 mm circumferential arc pitch
    row_step = TILE_PITCH                         # 244.0 mm vertical Z pitch

    tiles_list: list[bd.Shape] = []
    for col in range(-3, 4):
        s_arc = col * col_step
        theta = s_arc / r_tile_out  # radians around Starship cylinder axis
        theta_deg = math.degrees(theta)
        z_offset = (row_step / 2.0) if (col % 2 != 0) else 0.0

        # Place tile back face on radius r_tile_back + 0.5 (outer face at r_tile_out + 0.5?
        # Keep outer face at r_tile_out = 4500.0 so vacuum cups touch at 0.3 mm clean gap!)
        # Wait: on a curved cylinder of R=4500, chord sagitta across R_hex=138.6 is 2.13 mm;
        # placing tile center back at r_tile_back + 2.2 puts outer face center at r_tile_out + 0.2?
        # Even simpler: place tile outer face center at r_tile_out - 0.3 (Y_outer = 740.3 mm at X=0,
        # and at X=±422, Y_outer = 760.13 mm -> 0.3 mm clean non-penetrating kiss with vacuum pads!).
        r_center_back = r_tile_out - 0.3 - TILE_THICK

        for row in range(-2, 3):
            if col == 0 and row == 0:
                continue  # Leave target servicing bay open!
            zc = ARM_SHOULDER_Z + row * row_step + z_offset
            if zc < z_min + 190.0 or zc > z_max - 190.0:
                continue

            # Position of tile back-center on the curved barrel (facing outward toward -Y)
            tx = r_center_back * math.sin(theta)
            ty = y_cyl - r_center_back * math.cos(theta)

            # Orient tile_proto (+Z outer face, flats along ±Y) so:
            # - local +Z maps to outward hull normal (-sin(theta), -cos(theta), 0)
            # - local +Y maps to vertical +Z
            # - local +X maps to circumferential tangent (cos(theta), -sin(theta), 0)
            # Rot(90, 0, 0) maps +Z -> -Y, +Y -> +Z, +X -> +X!
            # Then Rot(0, 0, -theta_deg) rotates around Z so -Y -> (-sin(theta), -cos(theta), 0)!
            # Check: Rot(0, 0, -theta_deg) * (0, -1, 0) = (-sin(theta), -cos(theta), 0)??
            # Rotation by alpha about Z: (x, y) -> (x cos a - y sin a, x sin a + y cos a).
            # For (0, -1): (+sin a, -cos a). We want (-sin(theta), -cos(theta)) for +theta (+X)!
            # Wait: at +X (theta > 0), cylinder center is at (0, +5240) and point is at (+X, +760),
            # so outward vector from center (0, 5240) to (+X, 760) is (+sin(theta), -cos(theta), 0)!!
            # YES! So alpha = +theta_deg gives (+sin(theta), -cos(theta), 0)!
            t_placed = bd.Pos(tx, ty, zc) * bd.Rot(0, 0, theta_deg) * bd.Rot(90, 0, 0) * tile_proto
            t_placed.label = f"tps_tile_c{col:+d}_r{row:+d}"
            tiles_list.append(t_placed)

    tile_array = bd.Compound(children=tiles_list, label="starship_tps_tiles")
    parts.append(tile_array)
    return parts


@model
def starship_hull_section():
    """Curved 9 m SpaceX Starship barrel section with hexagonal heatshield array & open target bay."""
    parts = make_starship_hull_section_parts()
    return bd.Compound(children=parts, label="starship_hull_section")


if __name__ == "__main__":
    starship_hull_section()
