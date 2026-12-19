"""Nested 2D CNC Plasma Cut Sheets (z=0) derived directly from the 3D plate models.

Packs every structural steel plate of the PLASMA-6R-1350 robotic arm onto
standard 4x8 ft (2440 x 1220 mm) mild steel stock sheets sized for a JD's Garage
XL CNC plasma table:
  - sheet_8mm_01: all 24 plates of 8.0 mm mild steel (fits on one 4x8 ft sheet!)
  - sheet_5mm_01: all 33 plates of 5.0 mm mild steel (fits on one 4x4 ft half-sheet!)

Each model returns a Compound with:
  - CUT layer: 1:1 closed 2D plate outlines & interior cutouts at z=0 (no double kerf;
    CAM applies kerf compensation for the builder's plasma consumables)
  - REF layer: stock sheet boundary outline

Check:
  cad model export "$ID_8MM" tmp/sheet_8mm_01.dxf
  cad dxf dfm tmp/sheet_8mm_01.dxf --thickness 8 --kerf 1.5 --sheet-size 1220x2440
  cad model export "$ID_5MM" tmp/sheet_5mm_01.dxf
  cad dxf dfm tmp/sheet_5mm_01.dxf --thickness 5 --kerf 1.5 --sheet-size 1220x2440
"""

import build123d as bd
from cad import model

from base import (
    base_anchor_plate,
    base_corner_gusset,
    base_j1_motor_cheek,
    base_j1_motor_shelf,
    base_top_ring,
    base_wall_front,
    base_wall_rear,
    base_wall_side,
)
from forearm import (
    forearm_bot_skin,
    forearm_cheek,
    forearm_front_bulkhead,
    forearm_j4_motor_bulkhead,
    forearm_mid_rib,
    forearm_rear_cap,
    forearm_top_skin,
)
from lower_arm import (
    lower_arm_cheek_left,
    lower_arm_cheek_right,
    lower_arm_internal_rib,
    lower_arm_j3_motor_plate,
    lower_arm_j3_standoff,
    lower_arm_skin,
)
from turret import (
    turret_cheek_left,
    turret_cheek_right,
    turret_floor_plate,
    turret_front_tie,
    turret_j2_motor_gusset_front,
    turret_j2_motor_plate,
    turret_rear_bulkhead,
)
from wrist import (
    tool_flange_iso80,
    torch_clamp_collar,
    torch_mount_backplate,
    torch_mount_rail,
    wrist_j5_motor_plate,
    wrist_j5_standoff,
    wrist_pitch_cheek,
    wrist_pitch_front_bulkhead,
    wrist_pitch_skin,
    wrist_yoke_brace,
    wrist_yoke_cheek_left,
    wrist_yoke_cheek_right,
    wrist_yoke_flange,
)

SHEET_W = 2440.0   # 8 ft along +X
SHEET_H = 1220.0   # 4 ft along +Y
MARGIN = 20.0      # Perimeter stock border
GAP = 16.0         # Plasma skeleton web between nested parts (>> 1.5 mm kerf)


def _extract_flat_face(plate_model_fn):
    """Extract the exact top 2D face (+Z normal, CCW winding) of a flat plate at z=0."""
    solid = plate_model_fn().shape
    z_faces = solid.faces().filter_by(bd.Axis.Z).sort_by(bd.Axis.Z)
    face = z_faces[-1]
    z0 = face.center().Z
    if abs(z0) > 1e-6:
        face = bd.Pos(0, 0, -z0) * face
    # Orient elongated plates horizontally (longest side along X) for denser shelf packing
    bb = face.bounding_box()
    if bb.size.Y > bb.size.X * 1.15:
        face = bd.Rot(0, 0, 90) * face
        bb = face.bounding_box()
    # Shift lower-left bounding corner to (0, 0)
    return bd.Pos(-bb.min.X, -bb.min.Y, 0.0) * face


def _nest_shelf_pack(items, sheet_w, sheet_h):
    """Deterministic shelf-packer (sorted by height desc) placing all plates on z=0."""
    expanded = []
    for model_fn, qty in items:
        base_face = _extract_flat_face(model_fn)
        bb = base_face.bounding_box()
        for _ in range(qty):
            expanded.append((bb.size.Y, bb.size.X, base_face))

    # Sort tallest first for compact shelf packing
    expanded.sort(key=lambda item: (-item[0], -item[1]))

    placed = []
    cursor_x = MARGIN
    cursor_y = MARGIN
    row_h = 0.0
    max_x_used = 0.0
    max_y_used = 0.0

    for h, w, face in expanded:
        if cursor_x + w + MARGIN > sheet_w:
            cursor_x = MARGIN
            cursor_y += row_h + GAP
            row_h = 0.0
        assert (
            cursor_y + h + MARGIN <= sheet_h
        ), f"Plate ({w:.1f}x{h:.1f}) overflowed sheet {sheet_w}x{sheet_h} at y={cursor_y:.1f}"
        f = bd.Pos(cursor_x, cursor_y, 0.0) * face
        f.label = "CUT"
        placed.append(f)
        max_x_used = max(max_x_used, cursor_x + w)
        max_y_used = max(max_y_used, cursor_y + h)
        cursor_x += w + GAP
        row_h = max(row_h, h)

    # Stock sheet outline directly on REF layer (so DXF DFM reads it as reference, not a cut!)
    border_wire = bd.Wire.make_rect(sheet_w, sheet_h, bd.Plane.XY.offset(0)).moved(
        bd.Pos(sheet_w / 2.0, sheet_h / 2.0, 0.0)
    )
    border_wire.label = "REF"
    return bd.Compound(children=placed + [border_wire], label="cut_sheet")


BOM_8MM = [
    (base_anchor_plate, 1),
    (base_top_ring, 1),
    (base_wall_front, 1),
    (base_wall_rear, 1),
    (base_wall_side, 2),
    (base_corner_gusset, 4),
    (base_j1_motor_cheek, 2),
    (turret_floor_plate, 1),
    (turret_cheek_right, 1),
    (turret_cheek_left, 1),
    (turret_rear_bulkhead, 1),
    (turret_front_tie, 1),
    (turret_j2_motor_gusset_front, 1),
    (lower_arm_cheek_right, 1),
    (lower_arm_cheek_left, 1),
    (lower_arm_j3_standoff, 2),
    (forearm_cheek, 2),
]

BOM_5MM = [
    (base_j1_motor_shelf, 1),
    (turret_j2_motor_plate, 1),
    (lower_arm_skin, 2),
    (lower_arm_internal_rib, 3),
    (lower_arm_j3_motor_plate, 1),
    (forearm_top_skin, 1),
    (forearm_bot_skin, 1),
    (forearm_front_bulkhead, 1),
    (forearm_j4_motor_bulkhead, 1),
    (forearm_mid_rib, 1),
    (forearm_rear_cap, 1),
    (wrist_yoke_flange, 1),
    (wrist_yoke_cheek_right, 1),
    (wrist_yoke_cheek_left, 1),
    (wrist_yoke_brace, 2),
    (wrist_j5_standoff, 2),
    (wrist_j5_motor_plate, 1),
    (wrist_pitch_cheek, 2),
    (wrist_pitch_skin, 2),
    (wrist_pitch_front_bulkhead, 1),
    (tool_flange_iso80, 1),
    (torch_mount_backplate, 1),
    (torch_mount_rail, 2),
    (torch_clamp_collar, 2),
]


@model
def sheet_8mm_01():
    """Nested CNC plasma cut sheet: all 24 plates of 8.0 mm mild steel (4x8 ft sheet)."""
    return _nest_shelf_pack(BOM_8MM, SHEET_W, SHEET_H)


@model
def sheet_5mm_01():
    """Nested CNC plasma cut sheet: all 33 plates of 5.0 mm mild steel (4x4 ft half-sheet)."""
    return _nest_shelf_pack(BOM_5MM, 1220.0, 1220.0)


if __name__ == "__main__":
    sheet_8mm_01()
    sheet_5mm_01()
