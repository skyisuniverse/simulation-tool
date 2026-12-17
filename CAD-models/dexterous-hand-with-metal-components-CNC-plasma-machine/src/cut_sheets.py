"""Nested 2D CNC Plasma Cut-Sheet DXF layouts for PLASMA-HAND H5.

Derives EVERY SINGLE 2D cut contour directly from the real 3D B-rep topology of
all 149 components of plasma_hand_h5 (zero redrawn silhouettes), grouped strictly
into the three shop stock metal sheets:
  1. sheet_20mm_aluminum  : 16 parts — 2.0 mm 6061-T6 Aluminum sheet
  2. sheet_15mm_stainless : 70 parts — 1.5 mm 304 Stainless Steel sheet
  3. sheet_12mm_bronze    : 63 parts — 1.2 mm C510 Phosphor Bronze sheet

All profiles are drawn at 1:1 nominal finished dimensions in millimetres on z=0
(un-offset, ready for standard CNC plasma CAM kerf compensation in SheetCAM /
Hypertherm ProNest / Fusion 360).

Layers:
  CUT     : closed exterior & interior plasma cut contours
  ENGRAVE : outlined sheet title & part count callout (plasma scribe / mark)
  REF     : stock sheet outer bounding box reference frame

Check:
  cad dxf dfm DXF/sheet_20mm_aluminum.dxf  --thickness 2.0 --kerf 0.5 --sheet-size 1219x2438
  cad dxf dfm DXF/sheet_15mm_stainless.dxf --thickness 1.5 --kerf 0.5 --sheet-size 1219x2438
  cad dxf dfm DXF/sheet_12mm_bronze.dxf    --thickness 1.2 --kerf 0.5 --sheet-size 1219x2438
"""

import build123d as bd
from cad import model
from cad.build123d import leaves

from hand import plasma_hand_h5
from lib.spec import T_AL, T_BR, T_SS

PART_GAP = 6.0      # Thermal / plasma lead-in spacing between nested parts (mm)
SHEET_MARGIN = 10.0 # Margin around nested parts to stock sheet border (mm)
TITLE_BAND = 16.0   # Extra bottom band for ENGRAVE sheet title callout (mm)


def _extract_flat_face_and_thickness(leaf):
    """Extract the largest planar skin face (projected onto z=0) and exact thickness."""
    solids = leaf.solids()
    assert len(solids) == 1, f"{leaf.label}: expected 1 solid, got {len(solids)}"
    solid = solids[0]
    planes = [f for f in solid.faces() if f.geom_type == bd.GeomType.PLANE]
    planes.sort(key=lambda f: f.area, reverse=True)
    assert len(planes) >= 2, f"{leaf.label}: expected >= 2 planar skin faces"

    f0 = planes[0]
    n0 = f0.normal_at()
    # Find the opposing parallel skin face (nearly equal area, anti-parallel normal)
    thickness = None
    for f1 in planes[1:]:
        if abs(f1.area - f0.area) / max(f0.area, 1e-6) < 0.02:
            if abs(f1.normal_at().dot(n0)) > 0.999:
                thickness = abs((f1.center() - f0.center()).dot(n0))
                break
    assert thickness is not None, f"{leaf.label}: could not measure sheet thickness"

    # Transform face onto world XY (z=0) using its own planar coordinate system
    flat = bd.Plane(f0).to_local_coords(f0)
    bb = flat.bounding_box()
    # Orient longer dimension along X for compact row-shelf nesting
    if bb.size.Y > bb.size.X + 0.5:
        flat = bd.Rot(0, 0, 90) * flat
        bb = flat.bounding_box()
    # Normalize bottom-left corner to (0, 0, 0)
    flat = bd.Pos(-bb.min.X, -bb.min.Y, -bb.center().Z) * flat
    bb2 = flat.bounding_box()
    return flat, round(thickness, 2), bb2.size.X, bb2.size.Y


def _build_nested_sheet(target_thickness: float, max_row_w: float, title: str, expected_count: int):
    """Nest every leaf solid matching target_thickness onto a 2D z=0 cut sheet."""
    tree = plasma_hand_h5().shape
    items = []
    for part in leaves(tree):
        flat, t, w, h = _extract_flat_face_and_thickness(part)
        if abs(t - target_thickness) < 0.05:
            items.append((part.label, flat, w, h))

    assert len(items) == expected_count, (
        f"{title}: expected {expected_count} parts of thickness {target_thickness} mm, "
        f"found {len(items)}"
    )

    # Shelf-pack tallest-first (BFD-like row packing) for high material utilization
    items.sort(key=lambda it: (-it[3], -it[2], it[0]))

    placed_faces = []
    cur_x = SHEET_MARGIN
    cur_y = SHEET_MARGIN + TITLE_BAND
    row_h = 0.0
    max_x_used = SHEET_MARGIN

    for _label, face, w, h in items:
        if cur_x > SHEET_MARGIN and (cur_x + w + SHEET_MARGIN > max_row_w):
            cur_x = SHEET_MARGIN
            cur_y += row_h + PART_GAP
            row_h = 0.0
        placed = bd.Pos(cur_x, cur_y, 0.0) * face
        placed.label = "CUT"
        placed_faces.append(placed)
        cur_x += w + PART_GAP
        max_x_used = max(max_x_used, cur_x - PART_GAP)
        row_h = max(row_h, h)

    sheet_w = round(max_x_used + SHEET_MARGIN, 1)
    sheet_h = round(cur_y + row_h + SHEET_MARGIN, 1)

    # Stock sheet reference boundary on REF layer (single closed wire, never cut)
    with bd.BuildSketch() as sk_ref:
        with bd.Locations((sheet_w / 2.0, sheet_h / 2.0)):
            bd.Rectangle(sheet_w, sheet_h)
    ref_wire = sk_ref.sketch.wires()[0]
    ref_wire.label = "REF"

    # Outlined title callout on ENGRAVE layer (sized cleanly inside sheet width)
    with bd.BuildSketch() as sk_txt:
        with bd.Locations((SHEET_MARGIN, SHEET_MARGIN + 2.0)):
            bd.Text(
                f"{title}  |  {len(items)} PARTS  |  SHEET {sheet_w:.0f}x{sheet_h:.0f} MM  |  1:1 NOMINAL",
                font_size=4.6,
                align=(bd.Align.MIN, bd.Align.MIN),
            )
    engrave_shapes = []
    for f in sk_txt.sketch.faces():
        f.label = "ENGRAVE"
        engrave_shapes.append(f)

    return bd.Compound(
        children=[*placed_faces, ref_wire, *engrave_shapes],
        label=title.lower().replace(" ", "_"),
    )


@model
def sheet_20mm_aluminum():
    """Nested 2D CNC plasma cut sheet: 2.0 mm 6061-T6 Aluminum (16 parts)."""
    return _build_nested_sheet(
        target_thickness=T_AL,
        max_row_w=360.0,
        title="PLASMA-HAND H5 - 2.0MM 6061-T6 ALUMINUM",
        expected_count=16,
    )


@model
def sheet_15mm_stainless():
    """Nested 2D CNC plasma cut sheet: 1.5 mm 304 Stainless Steel (70 parts)."""
    return _build_nested_sheet(
        target_thickness=T_SS,
        max_row_w=360.0,
        title="PLASMA-HAND H5 - 1.5MM 304 STAINLESS STEEL",
        expected_count=70,
    )


@model
def sheet_12mm_bronze():
    """Nested 2D CNC plasma cut sheet: 1.2 mm C510 Phosphor Bronze (63 parts)."""
    return _build_nested_sheet(
        target_thickness=T_BR,
        max_row_w=310.0,
        title="PLASMA-HAND H5 - 1.2MM C510 PHOSPHOR BRONZE",
        expected_count=63,
    )


if __name__ == "__main__":
    s1 = sheet_20mm_aluminum()
    s2 = sheet_15mm_stainless()
    s3 = sheet_12mm_bronze()
    print("SHEET_20_AL_ID:", s1.id)
    print("SHEET_15_SS_ID:", s2.id)
    print("SHEET_12_BR_ID:", s3.id)
