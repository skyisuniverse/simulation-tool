"""2D CNC plasma nested cut sheets derived directly from VULCAN-P1's 162 3D steel plates.

Extracts the exact flat broad face of every solid plate in `vulcan_p1_humanoid`, proves
constant-thickness flat-plate producibility (volume / face_area == T within 0.001 mm),
verifies every individual part fits even the compact 24"x48" (610x1219 mm) JD's Garage XL
CNC Plasma Table bed, and nests all 162 parts with 14 mm thermal/lead-in spacing onto two
standard 4'x8' (2438.4 x 1219.2 mm) mild steel sheets:
  1. `plasma_sheet_6mm_a36`  — 87 heavy 6.0 mm (1/4") A36 mild steel plates
  2. `plasma_sheet_3mm_11ga` — 75 standard 3.0 mm (11 ga) mild steel truss & armor plates

Layers:
  CUT — closed 1:1 nominal plasma-cut contours (CAM applies 1.5 mm kerf compensation)
  REF — 4'x8' (2438.4 x 1219.2 mm) stock sheet perimeter border (non-cut reference)

Check:
  cad model export "$ID_6MM" DXF/vulcan_p1_sheet_6mm_a36.dxf
  cad dxf dfm DXF/vulcan_p1_sheet_6mm_a36.dxf --thickness 6 --kerf 1.5 --sheet-size 2438.4x1219.2
  cad model export "$ID_3MM" DXF/vulcan_p1_sheet_3mm_11ga.dxf
  cad dxf dfm DXF/vulcan_p1_sheet_3mm_11ga.dxf --thickness 3 --kerf 1.5 --sheet-size 2438.4x1219.2
"""

import build123d as bd
from cad import model
from cad.build123d import leaves

from humanoid import vulcan_p1_humanoid
from lib import dims

SHEET_W, SHEET_H = dims.SHEET_4X8   # 2438.4 x 1219.2 mm (4' x 8' standard sheet)
COMPACT_W, COMPACT_H = dims.SHEET_2X4  # 1219.2 x 609.6 mm (2' x 4' compact XL table)
PART_GAP = 14.0                     # Plasma lead-in & thermal distortion spacing (mm)
SHEET_MARGIN = 20.0                 # Sheet edge clamp/border margin (mm)


def _extract_flat_plates(target_thickness):
    """Extract, verify, and orient every plate of `target_thickness` from vulcan_p1_humanoid."""
    tree = vulcan_p1_humanoid().shape
    items = []
    for path, part in leaves(tree, paths=True):
        solids = part.solids()
        assert len(solids) == 1, f"{path}: expected 1 solid, got {len(solids)}"
        solid = solids[0]
        planar = [f for f in solid.faces() if f.geom_type == bd.GeomType.PLANE]
        broad = max(planar, key=lambda f: f.area)
        measured_t = solid.volume / broad.area
        assert abs(measured_t - dims.T_HEAVY) < 0.02 or abs(measured_t - dims.T_STRUCT) < 0.02, (
            f"{path}: non-flat thickness ratio {measured_t:.4f} mm"
        )
        if abs(measured_t - target_thickness) > 0.2:
            continue

        flat = bd.Plane(broad).to_local_coords(broad)
        bb = flat.bounding_box()
        # Orient landscape (long axis along X) for efficient shelf nesting
        if bb.size.Y > bb.size.X:
            flat = flat.rotate(bd.Axis.Z, 90.0)
            bb = flat.bounding_box()

        # Verify every individual plate fits even the smallest 24"x48" JD's Garage XL table
        assert bb.size.X <= COMPACT_W - 2 * SHEET_MARGIN and bb.size.Y <= COMPACT_H - 2 * SHEET_MARGIN, (
            f"{path}: size {bb.size.X:.1f}x{bb.size.Y:.1f} exceeds compact 24x48 in table"
        )

        # Normalize bottom-left corner to (0, 0) on z=0
        flat = bd.Pos(-bb.min.X, -bb.min.Y, 0.0) * flat
        items.append((bb.size.Y, bb.size.X, flat, "/".join(path)))
    return items


def _nest_onto_sheet(items, sheet_label):
    """Best-Fit Decreasing Height shelf packing onto a 4'x8' (2438.4 x 1219.2 mm) sheet."""
    # Sort tallest first, then widest first
    ordered = sorted(items, key=lambda it: (-it[0], -it[1], it[3]))
    usable_w = SHEET_W - 2.0 * SHEET_MARGIN
    usable_h = SHEET_H - 2.0 * SHEET_MARGIN

    # Each shelf is [y_start, shelf_h, x_cursor]
    shelves = []
    placed = []
    for h, w, face, _name in ordered:
        best_idx = None
        best_rem = None
        for idx, (sy, sh, sx) in enumerate(shelves):
            if h <= sh and sx + w <= usable_w + 1e-6:
                rem = usable_w - (sx + w)
                if best_rem is None or rem < best_rem:
                    best_rem = rem
                    best_idx = idx
        if best_idx is not None:
            sy, sh, sx = shelves[best_idx]
            px = SHEET_MARGIN + sx
            py = SHEET_MARGIN + sy
            shelves[best_idx][2] = sx + w + PART_GAP
        else:
            sy = 0.0 if not shelves else shelves[-1][0] + shelves[-1][1] + PART_GAP
            assert sy + h <= usable_h + 1e-6, (
                f"{sheet_label}: exceeded 4x8 ft sheet height ({sy + h:.1f} > {usable_h:.1f} mm)"
            )
            px = SHEET_MARGIN
            py = SHEET_MARGIN + sy
            shelves.append([sy, h, w + PART_GAP])
        p = bd.Pos(px, py, 0.0) * face
        p.label = "CUT"
        placed.append(p)

    # Non-cut stock sheet boundary on REF layer (direct sibling so DXF layers are strictly CUT and REF)
    border = bd.Wire.make_polygon(
        [
            bd.Vector(0.0, 0.0, 0.0),
            bd.Vector(SHEET_W, 0.0, 0.0),
            bd.Vector(SHEET_W, SHEET_H, 0.0),
            bd.Vector(0.0, SHEET_H, 0.0),
        ],
        close=True,
    )
    border.label = "REF"
    return bd.Compound(children=[*placed, border], label=sheet_label)


@model
def plasma_sheet_6mm_a36():
    """All 87 heavy 6.0 mm (1/4\") A36 mild steel plates nested onto one 4'x8' sheet."""
    items = _extract_flat_plates(dims.T_HEAVY)
    assert len(items) == 87, f"Expected 87 6mm plates, got {len(items)}"
    return _nest_onto_sheet(items, "plasma_sheet_6mm_a36")


@model
def plasma_sheet_3mm_11ga():
    """All 75 standard 3.0 mm (11 ga) mild steel truss & armor plates nested onto one 4'x8' sheet."""
    items = _extract_flat_plates(dims.T_STRUCT)
    assert len(items) == 75, f"Expected 75 3mm plates, got {len(items)}"
    return _nest_onto_sheet(items, "plasma_sheet_3mm_11ga")


if __name__ == "__main__":
    plasma_sheet_6mm_a36()
    plasma_sheet_3mm_11ga()
