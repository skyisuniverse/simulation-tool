"""Production 2D CNC-plasma cut sheets (DXF) for all 219 structural steel plates.

Every contour is extracted directly from the real 3D @model solid's top planar
face on Z = 0 at 1:1 nominal finished dimensions in millimetres (no pre-applied
kerf offset; apply nozzle-specific kerf compensation in SheetCam / FireControl).

Stock plate size: standard 5 x 10 ft (1524 x 3048 mm) A36 / HRPO mild steel
in TWO gauges only:
  - 5 mm (3/16" nominal): 176 structural parts (48 unique profiles)
  - 3 mm (11 ga nominal):  43 water table, slat & tray parts (10 unique profiles)

Layers:
  - CUT: closed plasma cutting contours (outer profiles, slots, holes, cutouts)
  - REF_SHEET: 1524 x 3048 mm stock plate boundary (reference only, not cut)

Check each exported DXF:
  cad dxf dfm DXF/sheet_5mm_01.dxf --thickness 5 --kerf 1.5 --sheet-size 1524x3048
  cad dxf dfm DXF/sheet_3mm_01.dxf --thickness 3 --kerf 1.5 --sheet-size 1524x3048
"""

from pathlib import Path

import build123d as bd
from cad import model

import frame as m_frame
import gantry as m_gantry
import water_table as m_water
import z_axis as m_z

SHEET_W = 3048.0   # 10 ft along X (long axis)
SHEET_H = 1524.0   # 5 ft along Y (short axis)
MARGIN = 15.0      # Edge margin around stock sheet perimeter
GAP = 14.0         # Plasma web spacing between nested parts (lead-in/thermal margin)

# Complete manifest of all 58 unique plasma-cut flat plate models (219 total parts!)
PARTS_5MM = [
    # Base frame, legs, Y-rails, cross-beams, gussets & console (21 unique, 123 parts)
    ("y_rail_top_flange", m_frame.y_rail_top_flange, 2),
    ("y_rail_bot_plate", m_frame.y_rail_bot_plate, 2),
    ("y_rail_mid_plate", m_frame.y_rail_mid_plate, 2),
    ("y_rail_box_web", m_frame.y_rail_box_web, 4),
    ("y_rail_neck_web", m_frame.y_rail_neck_web, 4),
    ("cross_beam_mid", m_frame.cross_beam_mid, 4),
    ("cross_beam_leg", m_frame.cross_beam_leg, 3),
    ("tie_beam_cross_web", m_frame.tie_beam_cross_web, 3),
    ("tie_beam_cross_flange", m_frame.tie_beam_cross_flange, 3),
    ("tie_beam_long_web", m_frame.tie_beam_long_web, 4),
    ("tie_beam_long_flange", m_frame.tie_beam_long_flange, 4),
    ("leg_side_wide", m_frame.leg_side_wide, 12),
    ("leg_side_narrow", m_frame.leg_side_narrow, 12),
    ("console_face_plate", m_frame.console_face_plate, 1),
    ("console_arm_plate", m_frame.console_arm_plate, 2),
    ("foot_plate", m_frame.foot_plate, 6),
    ("knee_gusset", m_frame.knee_gusset, 14),
    ("y_rail_end_cap", m_frame.y_rail_end_cap, 4),
    ("y_cable_tray_bracket", m_frame.y_cable_tray_bracket, 3),
    ("y_rail_box_bulkhead", m_frame.y_rail_box_bulkhead, 22),
    ("leg_diaphragm", m_frame.leg_diaphragm, 12),
    # Water table drain boss (1 unique, 1 part)
    ("drain_flange_boss", m_water.drain_flange_boss, 1),
    # Gantry bridge & X-carriage (15 unique, 36 parts)
    ("x_beam_bot_plate", m_gantry.x_beam_bot_plate, 1),
    ("x_beam_top_plate", m_gantry.x_beam_top_plate, 1),
    ("x_beam_web", m_gantry.x_beam_web, 2),
    ("y_car_outboard_cheek", m_gantry.y_car_outboard_cheek, 2),
    ("y_car_inboard_cheek", m_gantry.y_car_inboard_cheek, 2),
    ("y_car_top_bridge", m_gantry.y_car_top_bridge, 2),
    ("x_car_front_plate", m_gantry.x_car_front_plate, 1),
    ("x_car_rear_plate", m_gantry.x_car_rear_plate, 1),
    ("x_car_tie_plate", m_gantry.x_car_tie_plate, 2),
    ("y_car_side_shelf", m_gantry.y_car_side_shelf, 4),
    ("x_car_thrust_shelf", m_gantry.x_car_thrust_shelf, 2),
    ("x_cable_tray_bracket", m_gantry.x_cable_tray_bracket, 2),
    ("y_car_riser_web", m_gantry.y_car_riser_web, 4),
    ("x_beam_bulkhead", m_gantry.x_beam_bulkhead, 8),
    ("x_belt_anchor_bracket", m_gantry.x_belt_anchor_bracket, 2),
    # Z-axis spine, Z-carriage & floating torch head (11 unique, 16 parts)
    ("z_spine_rail_plate", m_z.z_spine_rail_plate, 1),
    ("z_spine_web", m_z.z_spine_web, 2),
    ("z_car_front_plate", m_z.z_car_front_plate, 1),
    ("z_car_side_cheek", m_z.z_car_side_cheek, 2),
    ("float_back_plate", m_z.float_back_plate, 1),
    ("z_car_nut_plate", m_z.z_car_nut_plate, 1),
    ("z_float_guide_cheek", m_z.z_float_guide_cheek, 2),
    ("z_spine_motor_plate", m_z.z_spine_motor_plate, 1),
    ("z_spine_bot_plate", m_z.z_spine_bot_plate, 1),
    ("torch_clamp_plate", m_z.torch_clamp_plate, 2),
    ("z_car_side_roller_bracket", m_z.z_car_side_roller_bracket, 2),
]

PARTS_3MM = [
    # Water table pan, combs, slats & splash shields (6 unique, 37 parts)
    ("water_pan_bottom", m_water.water_pan_bottom, 1),
    ("water_pan_wall_lr", m_water.water_pan_wall_lr, 2),
    ("slat_comb_bar", m_water.slat_comb_bar, 3),
    ("splash_shield", m_water.splash_shield, 2),
    ("water_pan_wall_fb", m_water.water_pan_wall_fb, 2),
    ("sacrificial_slat", m_water.sacrificial_slat, 27),
    # Cable drag-chain trays (4 unique, 6 parts)
    ("y_cable_tray_floor", m_frame.y_cable_tray_floor, 1),
    ("y_cable_tray_wall", m_frame.y_cable_tray_wall, 2),
    ("x_cable_tray_floor", m_gantry.x_cable_tray_floor, 1),
    ("x_cable_tray_wall", m_gantry.x_cable_tray_wall, 2),
]


def _extract_flat_face(part_model):
    """Extract the top planar Z-normal face from a flat plate @model and lay it on Z=0.

    Rotates 90 deg if Y-extent > X-extent so long parts always lie horizontally along
    the 3048 mm sheet X-axis for dense shelf nesting.
    """
    solid = part_model().shape
    top = solid.faces().filter_by(bd.Axis.Z).sort_by(bd.Axis.Z)[-1]
    z = top.center().Z
    face = bd.Pos(0.0, 0.0, -z) * top
    bb = face.bounding_box()
    if bb.size.Y > bb.size.X:
        face = bd.Rot(0.0, 0.0, 90.0) * face
        bb = face.bounding_box()
    # Normalize bottom-left corner to (0, 0, 0)
    face = bd.Pos(-bb.min.X, -bb.min.Y, 0.0) * face
    bb = face.bounding_box()
    return face, bb.size.X, bb.size.Y


def _nest_parts_onto_sheets(part_specs):
    """Deterministic multi-sheet shelf packer onto 3048 x 1524 mm steel plates.

    Returns a list of sheets, where each sheet is a list of placed (name, face) pairs.
    """
    # Extract each unique face once and expand by quantity
    items = []
    for name, fn, qty in part_specs:
        face, w, h = _extract_flat_face(fn)
        assert w <= SHEET_W - 2 * MARGIN and h <= SHEET_H - 2 * MARGIN, (
            f"Part {name} ({w:.1f} x {h:.1f} mm) exceeds sheet usable area!"
        )
        for idx in range(qty):
            items.append((f"{name}_{idx + 1:02d}", face, w, h))

    # Sort descending by height, then width (Next-Fit Decreasing Height / Best-Shelf)
    items.sort(key=lambda it: (-it[3], -it[2]))

    # Each sheet holds shelves: [{"y": y0, "h": shelf_h, "x": cursor_x}, ...]
    sheets = []
    sheet_shelves = []

    for label, face, w, h in items:
        placed = False
        # Try existing shelves across existing sheets (Best-Fit shelf)
        for s_idx, shelves in enumerate(sheet_shelves):
            for sh in shelves:
                if h <= sh["h"] and sh["x"] + w <= SHEET_W - MARGIN:
                    pf = bd.Pos(sh["x"], sh["y"], 0.0) * face
                    sheets[s_idx].append((label, pf))
                    sh["x"] += w + GAP
                    placed = True
                    break
            if placed:
                break
            # Try starting a new shelf on this sheet
            used_y = sum(sh["h"] + GAP for sh in shelves) + MARGIN
            if used_y + h <= SHEET_H - MARGIN:
                shelves.append({"y": used_y, "h": h, "x": MARGIN + w + GAP})
                pf = bd.Pos(MARGIN, used_y, 0.0) * face
                sheets[s_idx].append((label, pf))
                placed = True
                break
        if not placed:
            # Open a new 3048 x 1524 mm steel sheet
            sheet_shelves.append([{"y": MARGIN, "h": h, "x": MARGIN + w + GAP}])
            pf = bd.Pos(MARGIN, MARGIN, 0.0) * face
            sheets.append([(label, pf)])

    return sheets


def _make_sheet_drawing(part_specs, sheet_index: int, name_prefix: str):
    """Build one 2D DXF-exportable Compound (CUT + REFERENCE layers) for sheet_index."""
    sheets = _nest_parts_onto_sheets(part_specs)
    assert sheet_index < len(sheets), (
        f"Requested sheet {sheet_index + 1}, only {len(sheets)} sheets needed."
    )
    children = []
    for _, f in sheets[sheet_index]:
        f.label = "CUT"
        children.append(f)

    # 3048 x 1524 mm stock sheet outline on REFERENCE layer (not cut!)
    border = bd.Wire.make_rect(
        SHEET_W,
        SHEET_H,
        bd.Plane(origin=(SHEET_W / 2.0, SHEET_H / 2.0, 0.0)),
    )
    border.label = "REFERENCE"
    children.append(border)
    return bd.Compound(children=children, label=f"{name_prefix}_{sheet_index + 1:02d}")


# Determine sheet counts cleanly via dedicated @model drawings:
# 5 mm plates (176 parts) fit on 3 sheets (3048 x 1524 mm)
@model
def sheet_5mm_01():
    return _make_sheet_drawing(PARTS_5MM, 0, "sheet_5mm")


@model
def sheet_5mm_02():
    return _make_sheet_drawing(PARTS_5MM, 1, "sheet_5mm")


@model
def sheet_5mm_03():
    return _make_sheet_drawing(PARTS_5MM, 2, "sheet_5mm")


# 3 mm plates (43 parts) fit on 3 sheets (3048 x 1524 mm: sheet 1 = water pan floor, sheets 2-3 = slats/walls/trays)
@model
def sheet_3mm_01():
    return _make_sheet_drawing(PARTS_3MM, 0, "sheet_3mm")


@model
def sheet_3mm_02():
    return _make_sheet_drawing(PARTS_3MM, 1, "sheet_3mm")


@model
def sheet_3mm_03():
    return _make_sheet_drawing(PARTS_3MM, 2, "sheet_3mm")


if __name__ == "__main__":
    # First inspect exact sheet counts so nothing is ever silently dropped!
    s5 = _nest_parts_onto_sheets(PARTS_5MM)
    s3 = _nest_parts_onto_sheets(PARTS_3MM)
    total_5 = sum(len(sh) for sh in s5)
    total_3 = sum(len(sh) for sh in s3)
    print(f"5 mm mild steel nesting: {total_5} parts across {len(s5)} sheets (3048 x 1524 mm)")
    for i, sh in enumerate(s5):
        print(f"  sheet_5mm_{i + 1:02d}: {len(sh)} parts")
    print(f"3 mm mild steel nesting: {total_3} parts across {len(s3)} sheets (3048 x 1524 mm)")
    for i, sh in enumerate(s3):
        print(f"  sheet_3mm_{i + 1:02d}: {len(sh)} parts")
    assert total_5 == 176, f"Expected 176 5mm parts, got {total_5}"
    assert total_3 == 43, f"Expected 43 3mm parts, got {total_3}"
    assert len(s5) <= 3 and len(s3) <= 3, f"Need more @model slots: 5mm={len(s5)}, 3mm={len(s3)}"

    out_dir = Path(__file__).resolve().parent.parent / "DXF"
    out_dir.mkdir(exist_ok=True)
    for idx, fn in enumerate((sheet_5mm_01, sheet_5mm_02, sheet_5mm_03)):
        if idx < len(s5):
            h = fn()
            dest = out_dir / f"sheet_5mm_{idx + 1:02d}.dxf"
            model.export(h, str(dest))
            print(f"Exported {dest}")
    for idx, fn in enumerate((sheet_3mm_01, sheet_3mm_02, sheet_3mm_03)):
        if idx < len(s3):
            h = fn()
            dest = out_dir / f"sheet_3mm_{idx + 1:02d}.dxf"
            model.export(h, str(dest))
            print(f"Exported {dest}")
