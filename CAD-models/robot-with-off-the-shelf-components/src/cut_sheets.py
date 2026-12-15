"""Nested 2D CNC Plasma Cut Sheets for Forge-H1 (JD's Garage XL CNC Plasma Table).

Every 2D profile is extracted directly from the 3D B-rep topology of the robot's plates
(zero hand-redrawn outlines) and shelf-packed at 1:1 nominal dimensions (mm) with
12 mm part-to-part clearance for 55A-65A plasma kerf (1.6 mm) and pierce lead-ins.

Sheets:
  - `plasma_sheet_3mm_steel`: All 89 flat 3.0 mm (11 ga) A36 mild steel humanoid plates
    nested onto a single 48" x 48" (1219 x 1219 mm) sheet.
  - `plasma_sheet_6mm_alu`: All 27 flat 6.0 mm (1/4" nominal) 6061-T6 aluminum humanoid
    plates nested onto a single 24" x 48" (610 x 1219 mm) quarter-sheet.
  - `plasma_sheet_stand_6mm_steel`: All 5 flat 6.0 mm A36 steel test-stand gusset & hoist
    plates nested onto a compact 400 x 600 mm blank.

Check (on exported DXFs):
  cad dxf dfm DXF/forge_h1_plasma_3mm_a36_steel.dxf --thickness 3 --kerf 1.6 --sheet-size 1219x1219
  cad dxf dfm DXF/forge_h1_plasma_6mm_6061_alu.dxf --thickness 6 --kerf 1.6 --sheet-size 1219x1219
"""

from __future__ import annotations

import build123d as bd
from cad import model

from arm import get_arm_plasma_plates
from head import get_head_plasma_plates
from leg import get_leg_plasma_plates
from lib.plasma_plate import extract_largest_planar_face_xy
from lib.specs import SHEET_H, SHEET_W
from pelvis import get_pelvis_plasma_plates
from test_stand import _base_t_gusset_plate, _heavy_gusset_plate, _hoist_bracket_plate
from torso import get_torso_plasma_plates

PART_GAP = 14.0     # mm clear gap between adjacent nested parts (lead-in + thermal margin)
BORDER_MARGIN = 18.0


def _collect_all_robot_plates() -> list[tuple[str, str, int, bd.Part]]:
    plates: list[tuple[str, str, int, bd.Part]] = []
    plates.extend(get_pelvis_plasma_plates())
    plates.extend(get_leg_plasma_plates())
    plates.extend(get_torso_plasma_plates())
    plates.extend(get_arm_plasma_plates())
    plates.extend(get_head_plasma_plates())
    return plates


def _shelf_nest_faces(
    items: list[tuple[str, int, bd.Part]],
    sheet_w: float,
    sheet_h: float,
    label: str,
) -> bd.Compound:
    """Shelf-pack flat extracted faces into `(sheet_w x sheet_h)` with `CUT` and `REF` layers."""
    # Extract normalized XY faces once per unique part template, oriented wider-than-tall for tight shelf packing
    expanded: list[tuple[str, float, float, bd.Face]] = []
    for name, qty, solid in items:
        face = extract_largest_planar_face_xy(solid)
        bb = face.bounding_box()
        w, h = bb.size.X, bb.size.Y
        # Orient so shorter dimension is along Y (minimizes shelf height waste)
        if h > w:
            face = bd.Rot(0, 0, 90) * face
            bb = face.bounding_box()
            face = bd.Pos(-bb.min.X, -bb.min.Y, -bb.min.Z) * face
            bb = face.bounding_box()
            w, h = bb.size.X, bb.size.Y
        for i in range(qty):
            expanded.append((f"{name}_{i+1}", w, h, face))

    # First-Fit Decreasing Height shelf packing
    expanded.sort(key=lambda t: (-t[2], -t[1]))

    placed_faces: list[bd.Face] = []
    cur_x = BORDER_MARGIN
    cur_y = BORDER_MARGIN
    row_h = 0.0
    max_x_used = 0.0
    max_y_used = 0.0

    for pname, w, h, face in expanded:
        if cur_x + w + BORDER_MARGIN > sheet_w:
            cur_x = BORDER_MARGIN
            cur_y += row_h + PART_GAP
            row_h = 0.0
        if cur_y + h + BORDER_MARGIN > sheet_h:
            raise ValueError(
                f"{label}: part {pname} ({w:.1f}x{h:.1f}) exceeded sheet {sheet_w}x{sheet_h} at Y={cur_y:.1f}"
            )
        placed = bd.Pos(cur_x, cur_y, 0.0) * face
        placed.label = "CUT"
        placed_faces.append(placed)
        cur_x += w + PART_GAP
        row_h = max(row_h, h)
        max_x_used = max(max_x_used, cur_x - PART_GAP)
        max_y_used = max(max_y_used, cur_y + row_h)

    # Sheet stock boundary outline on REF layer (non-cut reference rectangle)
    border_wire = bd.Wire.make_polygon(
        [
            bd.Vector(0.0, 0.0, 0.0),
            bd.Vector(sheet_w, 0.0, 0.0),
            bd.Vector(sheet_w, sheet_h, 0.0),
            bd.Vector(0.0, sheet_h, 0.0),
        ],
        close=True,
    )
    border_wire.label = "REF"

    return bd.Compound(children=placed_faces + [border_wire], label=label)


@model
def plasma_sheet_3mm_steel():
    """Nested 2D cut sheet: all 89 flat 3.0 mm A36 steel humanoid plates on one 48x48 in (1219x1219 mm) sheet."""
    items = [(n, q, s) for n, stock, q, s in _collect_all_robot_plates() if stock == "steel_3mm"]
    return _shelf_nest_faces(items, SHEET_W, SHEET_H, label="plasma_sheet_3mm_steel")


@model
def plasma_sheet_6mm_alu():
    """Nested 2D cut sheet: all 27 flat 6.0 mm 6061-T6 aluminum humanoid plates on one 24x48 in (1219x610 mm) sheet."""
    items = [(n, q, s) for n, stock, q, s in _collect_all_robot_plates() if stock == "alu_6mm"]
    return _shelf_nest_faces(items, SHEET_W, 610.0, label="plasma_sheet_6mm_alu")


@model
def plasma_sheet_stand_6mm_steel():
    """Nested 2D cut sheet: all 5 flat 6.0 mm A36 steel test-stand gussets & hoist tab."""
    items = [
        ("stand_base_t_gusset", 2, _base_t_gusset_plate()),
        ("stand_overhead_gusset", 2, _heavy_gusset_plate()),
        ("stand_hoist_bracket", 1, _hoist_bracket_plate()),
    ]
    return _shelf_nest_faces(items, 700.0, 420.0, label="plasma_sheet_stand_6mm_steel")


if __name__ == "__main__":
    plasma_sheet_3mm_steel()
    plasma_sheet_6mm_alu()
    plasma_sheet_stand_6mm_steel()
