"""PV laminate stackup: tempered AR glass, 108 half-cut cells, busbars, backsheet, nameplate."""

import build123d as bd
from bd_materials import glass, metals, plastics, resins
from cad import model
from cad.build123d import materials

import spec


def _chamfered_rect_solid(length_x: float, width_y: float, height_z: float, ch: float, z0: float) -> bd.Solid:
    """Extrude a rectangle with 45-deg corner chamfers along +Z starting at z0."""
    hx = length_x / 2.0
    hy = width_y / 2.0
    pts = [
        (-hx + ch, -hy),
        (hx - ch, -hy),
        (hx, -hy + ch),
        (hx, hy - ch),
        (hx - ch, hy),
        (-hx + ch, hy),
        (-hx, hy - ch),
        (-hx, -hy + ch),
    ]
    wire = bd.Wire.make_polygon([bd.Vector(x, y, z0) for x, y in pts], close=True)
    return bd.extrude(bd.Face(wire), amount=height_z, dir=(0, 0, 1))


@model
def tempered_glass():
    """3.2 mm low-iron anti-reflective tempered solar glass with arris-seamed corners."""
    pane = _chamfered_rect_solid(
        spec.LAMINATE_LENGTH,
        spec.LAMINATE_WIDTH,
        spec.GLASS_T,
        ch=0.8,
        z0=spec.Z_GLASS_BOT,
    )
    pane.material = glass.soda_lime()
    pane.material.pbr = pane.material.pbr.override(
        transmission=0.98,
        opacity=0.14,
        roughness=0.03,
        ior=1.46,
    )
    pane.color = spec.COLOR_GLASS
    pane.label = "tempered_glass"
    bb = pane.bounding_box()
    assert abs(bb.size.X - spec.LAMINATE_LENGTH) < 1e-3, bb.size
    assert abs(bb.size.Y - spec.LAMINATE_WIDTH) < 1e-3, bb.size
    assert abs(bb.size.Z - spec.GLASS_T) < 1e-3, bb.size
    return pane


@model
def backsheet():
    """Composite black PVF/PET weatherproof backsheet + rear EVA encapsulation slab."""
    sheet = _chamfered_rect_solid(
        spec.LAMINATE_LENGTH,
        spec.LAMINATE_WIDTH,
        spec.BACKSHEET_T,
        ch=0.8,
        z0=spec.Z_BACKSHEET_BOT,
    )
    sheet.material = plastics.pe()
    sheet.material.pbr = sheet.material.pbr.override(roughness=0.78)
    sheet.color = spec.COLOR_BACKSHEET
    sheet.label = "backsheet"
    return sheet


@model
def pv_cells():
    """108 half-cut M10 monocrystalline silicon cells (6 x 18 matrix, twin 54-cell halves)."""
    proto = _chamfered_rect_solid(
        spec.CELL_L,
        spec.CELL_W,
        spec.CELL_T,
        ch=spec.CELL_CHAMFER,
        z0=0.0,
    )
    proto.material = plastics.pp()
    proto.material.pbr = proto.material.pbr.override(
        metalness=0.15,
        roughness=0.26,
        clearcoat=0.35,
        clearcoat_roughness=0.14,
    )
    proto.color = spec.COLOR_CELL_SILICON

    pitch_x = spec.CELL_L + spec.CELL_GAP_X       # 93.0 mm
    pitch_y = spec.CELL_W + spec.CELL_GAP_Y       # 184.0 mm
    y_start = -spec.TOTAL_ARRAY_W / 2.0 + spec.CELL_W / 2.0  # -460.0 mm
    x_first = spec.CENTER_SPLIT_GAP / 2.0 + spec.CELL_L / 2.0  # 51.5 mm

    cells = []
    for side in (-1.0, 1.0):
        for r in range(spec.CELL_HALF_ROWS):
            cx = side * (x_first + r * pitch_x)
            for c in range(spec.CELL_COLS):
                cy = y_start + c * pitch_y
                cells.append(bd.Pos(cx, cy, spec.Z_CELL_BOT) * proto)

    assert len(cells) == 108, len(cells)
    matrix = bd.Compound(children=cells, label="pv_cells")
    bb = matrix.bounding_box()
    assert abs(bb.size.X - spec.TOTAL_ARRAY_L) < 1e-3, bb.size
    assert abs(bb.size.Y - spec.TOTAL_ARRAY_W) < 1e-3, bb.size
    return matrix


@model
def busbar_ribbons():
    """60 longitudinal MBB cell ribbons + 12 transverse 3-substring collector busbars."""
    ribbon_mat = metals.silver()
    ribbon_mat.pbr = ribbon_mat.pbr.override(roughness=0.22)

    # Center collector bars span X in [-4.6, -1.4] and [+1.4, +4.6] (width 3.2 mm)
    center_bar_w = 3.2
    center_bar_x = 3.0
    center_outer_x = center_bar_x + center_bar_w / 2.0       # 4.6 mm

    # Outer end collector bars span X in [+/-843.5, +/-847.5] (width 4.0 mm)
    end_bar_w = spec.COLLECTOR_BAR_W                         # 4.0 mm
    end_bar_x = spec.COLLECTOR_END_X                         # 845.5 mm
    end_inner_x = end_bar_x - end_bar_w / 2.0                # 843.5 mm

    # Longitudinal MBB ribbons bridge cleanly from center_outer_x to end_inner_x (zero overlap!)
    mbb_len = end_inner_x - center_outer_x                   # 838.9 mm
    mbb_cx = (center_outer_x + end_inner_x) / 2.0            # 424.05 mm

    mbb_proto = bd.Box(
        mbb_len,
        spec.MBB_RIBBON_W,
        spec.RIBBON_T,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    mbb_proto.material = ribbon_mat
    mbb_proto.color = spec.COLOR_BUSBAR_SILVER

    pitch_y = spec.CELL_W + spec.CELL_GAP_Y                  # 184.0 mm
    y_start = -spec.TOTAL_ARRAY_W / 2.0 + spec.CELL_W / 2.0  # -460.0 mm
    mbb_dy_offsets = (-64.0, -32.0, 0.0, 32.0, 64.0)

    parts = []
    for side in (-1.0, 1.0):
        for c in range(spec.CELL_COLS):
            col_y = y_start + c * pitch_y
            for dy in mbb_dy_offsets:
                parts.append(bd.Pos(side * mbb_cx, col_y + dy, spec.Z_RIBBON_BOT) * mbb_proto)

    # Transverse collector busbars for the 3 paired-column substrings (Col 0+1, Col 2+3, Col 4+5)
    # Each pair spans 184 mm + 2*64 mm = 312 mm ribbon-to-ribbon -> 324 mm collector bar
    substring_centers_y = spec.JBOX_Y_OFFSETS                # (-368.0, 0.0, +368.0)
    collector_len_y = 324.0

    end_bar_proto = bd.Box(
        end_bar_w,
        collector_len_y,
        spec.RIBBON_T,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    end_bar_proto.material = ribbon_mat
    end_bar_proto.color = spec.COLOR_BUSBAR_SILVER

    center_bar_proto = bd.Box(
        center_bar_w,
        collector_len_y,
        spec.RIBBON_T,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    center_bar_proto.material = ribbon_mat
    center_bar_proto.color = spec.COLOR_BUSBAR_SILVER

    for side in (-1.0, 1.0):
        for sy in substring_centers_y:
            parts.append(bd.Pos(side * end_bar_x, sy, spec.Z_RIBBON_BOT) * end_bar_proto)
            parts.append(bd.Pos(side * center_bar_x, sy, spec.Z_RIBBON_BOT) * center_bar_proto)

    return bd.Compound(children=parts, label="busbar_ribbons")


@model
def nameplate():
    """Rear product specification & certification rating plate flush on backsheet underside."""
    nx, ny = spec.NAMEPLATE_POS
    z0 = spec.Z_BACKSHEET_BOT - spec.NAMEPLATE_T
    plate = _chamfered_rect_solid(
        spec.NAMEPLATE_L,
        spec.NAMEPLATE_W,
        spec.NAMEPLATE_T,
        ch=2.5,
        z0=0.0,
    )
    # Recessed border groove on exposed rear face (Z=0 face of plate)
    groove_outer = bd.Pos(0, 0, -0.05) * bd.Box(
        spec.NAMEPLATE_L - 8.0,
        spec.NAMEPLATE_W - 8.0,
        0.2,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    groove_inner = bd.Pos(0, 0, -0.05) * bd.Box(
        spec.NAMEPLATE_L - 11.0,
        spec.NAMEPLATE_W - 11.0,
        0.25,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    plate = plate - (groove_outer - groove_inner)
    plate = bd.Pos(nx, ny, z0) * plate.solids()[0]
    plate.material = materials.brushed()
    plate.color = spec.COLOR_NAMEPLATE
    plate.label = "nameplate"
    return plate


@model
def laminate_assembly():
    """Complete glass-cells-busbars-backsheet-nameplate PV laminate stackup."""
    g = tempered_glass().shape
    cells = pv_cells().shape
    ribbons = busbar_ribbons().shape
    back = backsheet().shape
    plate = nameplate().shape
    return bd.Compound(
        children=[g, cells, ribbons, back, plate],
        label="laminate_assembly",
    )


if __name__ == "__main__":
    laminate_assembly()
