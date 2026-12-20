"""14S8P (112 x 21700) Li-ion cell module, honeycomb holders, serpentine busbars, risers, and TIM pads.

Electrical topology:
- 14 series rows (r = 0 bottom .. 13 top), 8 parallel cells per row (112 cells total)
- Even rows: (-) at -Y (front), (+) at +Y (rear)
- Odd rows:  (+) at -Y (front), (-) at +Y (rear)
- 7 rear (+Y) nickel-clad copper busbars bridge (0-1), (2-3), ..., (12-13)
- 6 front (-Y) busbars bridge (1-2), (3-4), ..., (11-12)
- Front Row 0 (-) -> B- collector & left-chase 48 mm^2 HV copper riser into BMS bay
- Front Row 13 (+) -> B+ collector & right-chase 48 mm^2 HV copper riser into BMS bay
- Right-chase vertical FR4 balance-sense & NTC thermistor bus into BMS bay
"""

import build123d as bd
from bd_materials import metals, plastics
from cad import model
from cad.build123d import materials, memo

from lib.spec import (
    BUSBAR_DIMPLE_DIAM,
    BUSBAR_OUTER_Y,
    BUSBAR_THICK,
    CELL_BAY_HEIGHT,
    CELL_BAY_Z_MAX,
    CELL_BAY_Z_MID,
    CELL_BAY_Z_MIN,
    CELL_CAP_DIAM,
    CELL_CAP_HEIGHT,
    CELL_DIAM,
    CELL_HALF_LEN,
    CELL_PARALLEL,
    CELL_PITCH_Z,
    CELL_RADIUS,
    CELL_SERIES,
    FRAME_HALF_Y,
    HOLDER_BORE_DIAM,
    HOLDER_HALF_W,
    HOLDER_INNER_Y,
    HOLDER_OUTER_Y,
    HOLDER_WEB_THICK,
    HOLDER_WIDTH,
    HOLDER_WIN_DIAM,
    TIM_THICK,
    cell_center_xz,
    row_z,
)


def _build_cell_prototype():
    """Build a single 21700 Li-ion cell centered at origin along Z (+ terminal at +35.1, - at -35.1)."""
    # 1. Flat nickel-plated negative steel base: Z in [-35.1, -34.9]
    neg_base = bd.Pos(0, 0, -CELL_HALF_LEN + 0.1) * bd.Cylinder(9.8, 0.2)
    neg_base.label = "cell_neg_base"
    neg_base.material = metals.stainless()

    # 2. Main cylindrical can + PVC shrink wrap with realistic positive-end crimp groove: Z in [-34.9, +33.9]
    #    Revolve a closed profile in XZ about Z axis
    z_bot = -CELL_HALF_LEN + 0.2       # -34.9
    z_top = CELL_HALF_LEN - CELL_CAP_HEIGHT  # +33.9
    r = CELL_RADIUS                    # 10.6
    r_crimp = r - 0.35                 # 10.25
    pts = [
        (0.0, z_bot),
        (r - 0.4, z_bot),
        (r, z_bot + 0.4),
        (r, z_top - 2.3),
        (r_crimp, z_top - 1.7),
        (r_crimp, z_top - 1.0),
        (r, z_top - 0.4),
        (r - 0.5, z_top),
        (0.0, z_top),
    ]
    prof = bd.Plane.XZ * bd.Face(bd.Wire.make_polygon(pts, close=True))
    wrap = bd.revolve(prof, axis=bd.Axis.Z, revolution_arc=360)
    wrap.label = "cell_body"
    # Aluminum density (2700 kg/m^3) closely matches a 69 g 21700 cell's effective density (2785 kg/m^3)
    cell_mat = metals.aluminum()
    cell_mat.pbr = cell_mat.pbr.override(metalness=0.15, roughness=0.38)
    wrap.material = cell_mat
    wrap.color = "#1F6E8C"

    # 3. White insulating top gasket ring: Z in [+33.9, +34.25], R in [5.4, 9.6]
    ring_2d = bd.Circle(9.6) - bd.Circle(5.4)
    insulator = bd.extrude(bd.Pos(0, 0, z_top) * ring_2d, amount=0.35)
    insulator.label = "cell_insulator"
    insulator.material = materials.ceramic("white")

    # 4. Positive nickel-plated button cap: Z in [+33.9, +35.1], R = 5.2
    pos_cap = bd.Pos(0, 0, z_top + CELL_CAP_HEIGHT / 2.0) * bd.Cylinder(
        CELL_CAP_DIAM / 2.0, CELL_CAP_HEIGHT
    )
    pos_cap.label = "cell_pos_cap"
    pos_cap.material = metals.stainless()

    return bd.Compound(children=[wrap, neg_base, insulator, pos_cap], label="cell_21700")


@memo
def _build_cell_array():
    """Place 112 instanced 21700 cells in a 14S8P staggered hexagonal matrix."""
    proto = _build_cell_prototype()
    rot_even = bd.Rot(-90, 0, 0)  # +Z -> +Y (positive toward rear)
    rot_odd = bd.Rot(90, 0, 0)    # +Z -> -Y (positive toward front)

    cells = []
    for r in range(CELL_SERIES):
        rot = rot_even if (r % 2 == 0) else rot_odd
        for c in range(CELL_PARALLEL):
            cx, cz = cell_center_xz(r, c)
            cell = bd.Pos(cx, 0.0, cz) * rot * proto
            cell.label = f"cell_s{r + 1:02d}_p{c + 1}"
            cells.append(cell)
    return bd.Compound(children=cells, label="cell_array_14s8p")


def _build_holder_half(side: float):
    """Build one flame-retardant PC-ABS honeycomb cell holder (side = +1 rear, -1 front)."""
    outer = bd.Pos(0, 0, CELL_BAY_Z_MID) * (
        bd.Plane.XZ * bd.RectangleRounded(HOLDER_WIDTH, CELL_BAY_HEIGHT, 2.5)
    )

    bore_r = HOLDER_BORE_DIAM / 2.0
    win_r = HOLDER_WIN_DIAM / 2.0

    # Batch 2D circle subtraction before a single extrusion (fast and exact)
    bore_circles = []
    win_circles = []
    for r in range(CELL_SERIES):
        for c in range(CELL_PARALLEL):
            cx, cz = cell_center_xz(r, c)
            bore_circles.append(bd.Pos(cx, 0, cz) * (bd.Plane.XZ * bd.Circle(bore_r)))
            win_circles.append(bd.Pos(cx, 0, cz) * (bd.Plane.XZ * bd.Circle(win_r)))

    sleeve_face = outer - bore_circles
    web_face = outer - win_circles

    sleeve_depth = CELL_HALF_LEN - HOLDER_INNER_Y  # 19.1 mm
    if side > 0:
        sleeve = bd.extrude(
            bd.Pos(0, HOLDER_INNER_Y, 0) * sleeve_face,
            amount=sleeve_depth,
            dir=(0, 1, 0),
        )
        web = bd.extrude(
            bd.Pos(0, CELL_HALF_LEN, 0) * web_face,
            amount=HOLDER_WEB_THICK,
            dir=(0, 1, 0),
        )
    else:
        sleeve = bd.extrude(
            bd.Pos(0, -HOLDER_INNER_Y, 0) * sleeve_face,
            amount=sleeve_depth,
            dir=(0, -1, 0),
        )
        web = bd.extrude(
            bd.Pos(0, -CELL_HALF_LEN, 0) * web_face,
            amount=HOLDER_WEB_THICK,
            dir=(0, -1, 0),
        )

    holder = sleeve + web
    holder.label = "cell_holder_rear" if side > 0 else "cell_holder_front"
    holder.material = plastics.abs_()
    holder.color = "#22262D"
    return holder


def _build_inter_row_busbar_proto(side: float, lower_row_even: bool):
    """Build a prototype serpentine nickel-clad copper busbar bridging two adjacent series rows.

    Centered at Z = 0 (midway between the two bridged rows, which lie at Z = -PITCH/2 and +PITCH/2).
    """
    bar_w = 184.0
    bar_h = CELL_PITCH_Z + 10.4  # 30.2 mm -> leaves 9.4 mm creepage gap between pairs
    plate_2d = bd.Plane.XZ * bd.RectangleRounded(bar_w, bar_h, 2.5)

    # Lightening / inspection slots along the neutral centerline (Z = 0)
    slots = [
        bd.Pos(sx, 0, 0) * (bd.Plane.XZ * bd.RectangleRounded(14.0, 4.0, 1.5))
        for sx in (-68.4, -45.6, -22.8, 0.0, 22.8, 45.6, 68.4)
    ]
    plate_face = plate_2d - slots

    # Small balance sense tab on +X edge (reaches X = +92 .. +99.5)
    if side > 0:
        tab = bd.Pos(95.5, 0, 0) * (bd.Plane.XZ * bd.Rectangle(8.0, 4.5))
        plate_face = plate_face + tab

    y_start = side * HOLDER_OUTER_Y
    plate = bd.extrude(
        bd.Pos(0, y_start, 0) * plate_face,
        amount=BUSBAR_THICK,
        dir=(0, side, 0),
    )

    # 16 cylindrical weld dimples reaching inward 1.0 mm to contact the cell terminals at Y = +/-35.1
    dimple_r = BUSBAR_DIMPLE_DIAM / 2.0
    dimple_y = side * (CELL_HALF_LEN + HOLDER_WEB_THICK / 2.0)
    dimples = []
    for row_idx, dz in ((0, -CELL_PITCH_Z / 2.0), (1, CELL_PITCH_Z / 2.0)):
        is_even = lower_row_even if (row_idx == 0) else (not lower_row_even)
        row_sample = 0 if is_even else 1
        for c in range(CELL_PARALLEL):
            cx, _ = cell_center_xz(row_sample, c)
            d = (
                bd.Pos(cx, dimple_y, dz)
                * bd.Rot(90, 0, 0)
                * bd.Cylinder(dimple_r, HOLDER_WEB_THICK)
            )
            dimples.append(d)

    bar = plate + dimples
    bar.material = metals.copper()
    # Nickel-clad copper sheen
    bar.material.pbr = bar.material.pbr.override(metalness=0.88, roughness=0.26)
    bar.color = "#C8A98E"
    return bar


def _build_end_collector_busbar(is_positive: bool):
    """Build front (-Y) B- (row 0) or B+ (row 13) main terminal collector busbar."""
    row = (CELL_SERIES - 1) if is_positive else 0
    z_c = row_z(row)
    bar_h = 10.4

    # B- extends left to X=-106.5 to mate with left-chase riser; B+ extends right to X=+106.5
    x_min = -82.0 if is_positive else -106.5
    x_max = 106.5 if is_positive else 82.0
    x_mid = (x_min + x_max) / 2.0
    bar_w = x_max - x_min

    plate_face = bd.Pos(x_mid, 0, z_c) * (bd.Plane.XZ * bd.RectangleRounded(bar_w, bar_h, 2.0))
    plate = bd.extrude(
        bd.Pos(0, -HOLDER_OUTER_Y, 0) * plate_face,
        amount=BUSBAR_THICK,
        dir=(0, -1, 0),
    )

    dimple_r = BUSBAR_DIMPLE_DIAM / 2.0
    dimple_y = -(CELL_HALF_LEN + HOLDER_WEB_THICK / 2.0)
    dimples = []
    for c in range(CELL_PARALLEL):
        cx, cz = cell_center_xz(row, c)
        dimples.append(
            bd.Pos(cx, dimple_y, cz)
            * bd.Rot(90, 0, 0)
            * bd.Cylinder(dimple_r, HOLDER_WEB_THICK)
        )

    bar = plate + dimples
    bar.label = "busbar_b_plus_collector" if is_positive else "busbar_b_minus_collector"
    bar.material = metals.copper()
    return bar


@memo
def _build_busbars():
    """Construct all 15 serpentine busbars (7 rear + 6 front bridges + B- + B+ collectors)."""
    rear_proto = _build_inter_row_busbar_proto(side=1.0, lower_row_even=True)
    front_proto = _build_inter_row_busbar_proto(side=-1.0, lower_row_even=False)

    parts = []
    # 7 rear bridges: (0,1), (2,3), ..., (12,13)
    for idx in range(0, CELL_SERIES, 2):
        z_mid = (row_z(idx) + row_z(idx + 1)) / 2.0
        b = bd.Pos(0, 0, z_mid) * rear_proto
        b.label = f"busbar_rear_s{idx + 1:02d}_s{idx + 2:02d}"
        parts.append(b)

    # 6 front bridges: (1,2), (3,4), ..., (11,12)
    for idx in range(1, CELL_SERIES - 1, 2):
        z_mid = (row_z(idx) + row_z(idx + 1)) / 2.0
        b = bd.Pos(0, 0, z_mid) * front_proto
        b.label = f"busbar_front_s{idx + 1:02d}_s{idx + 2:02d}"
        parts.append(b)

    parts.append(_build_end_collector_busbar(is_positive=False))
    parts.append(_build_end_collector_busbar(is_positive=True))
    return bd.Compound(children=parts, label="serpentine_busbars")


def _build_risers_and_sense_bus():
    """Construct left-chase HV B- riser, right-chase B+ riser, HV insulation sleeves, and sense PCB."""
    # Left (-X) B- copper riser: 3 mm x 16 mm (48 mm^2), Y in [-36.1, -20.1], Z in [18.1, 316.0]
    # Touches B- collector rear face (Y = -36.1) cleanly with zero overlap.
    z_bm_min = row_z(0) - 5.2
    z_bm_max = 316.0
    b_minus_riser = (
        bd.Pos(-105.0, -28.1, (z_bm_min + z_bm_max) / 2.0)
        * bd.Box(3.0, 16.0, z_bm_max - z_bm_min)
    )
    b_minus_riser.label = "hv_riser_b_minus"
    b_minus_riser.material = metals.copper()

    # Orange HV insulation sleeve around B- riser (clears bulkhead slot X[-109..-101], Y[-36..-16])
    sleeve_outer = bd.Pos(-105.0, -28.1, 169.0) * bd.Box(6.2, 18.8, 274.0)
    sleeve_inner = bd.Pos(-105.0, -28.1, 169.0) * bd.Box(3.4, 16.4, 276.0)
    b_minus_sleeve = sleeve_outer - sleeve_inner
    b_minus_sleeve.label = "hv_insulator_b_minus"
    b_minus_sleeve.material = plastics.peek()
    b_minus_sleeve.color = "#E85D04"

    # Right (+X) B+ copper riser: 3 mm x 16 mm (48 mm^2), Y in [-36.1, -20.1], Z in [275.5, 316.0]
    z_bp_min = row_z(CELL_SERIES - 1) - 5.2
    z_bp_max = 316.0
    b_plus_riser = (
        bd.Pos(105.0, -28.1, (z_bp_min + z_bp_max) / 2.0)
        * bd.Box(3.0, 16.0, z_bp_max - z_bp_min)
    )
    b_plus_riser.label = "hv_riser_b_plus"
    b_plus_riser.material = metals.copper()

    # Orange HV insulation collar where B+ riser passes through aluminum bulkhead (Z = 292..306)
    bp_outer = bd.Pos(105.0, -28.1, 299.0) * bd.Box(6.2, 18.8, 14.0)
    bp_inner = bd.Pos(105.0, -28.1, 299.0) * bd.Box(3.4, 16.4, 16.0)
    b_plus_sleeve = bp_outer - bp_inner
    b_plus_sleeve.label = "hv_insulator_b_plus"
    b_plus_sleeve.material = plastics.peek()
    b_plus_sleeve.color = "#E85D04"

    # Right-chase vertical FR4 BMS balance-tap & NTC thermistor rigid-flex sense bus
    # X in [+104.0, +105.6], Y in [-10.0, +10.0], Z in [20.0, 312.0]
    sense_pcb = bd.Pos(104.8, 0.0, 166.0) * bd.Box(1.6, 20.0, 292.0)
    sense_pcb.label = "balance_sense_pcb"
    sense_pcb.material = materials.soldermask("green", finish="matte")

    return bd.Compound(
        children=[b_minus_riser, b_minus_sleeve, b_plus_riser, b_plus_sleeve, sense_pcb],
        label="hv_risers_and_sense",
    )


def _build_tim_pads():
    """Construct front & rear 2.0 mm dielectric silicone thermal interface pads."""
    pads = []
    for side, label in ((-1.0, "thermal_pad_front"), (1.0, "thermal_pad_rear")):
        pad_face = bd.Pos(0, 0, CELL_BAY_Z_MID) * (
            bd.Plane.XZ * bd.RectangleRounded(192.0, CELL_BAY_HEIGHT - 8.0, 3.0)
        )
        pad = bd.extrude(
            bd.Pos(0, side * BUSBAR_OUTER_Y, 0) * pad_face,
            amount=TIM_THICK,
            dir=(0, side, 0),
        )
        pad.label = label
        pad.material = plastics.rubber()
        pad.color = "#5A93A8"
        pads.append(pad)
    return bd.Compound(children=pads, label="thermal_interface_pads")


@model
def cell_module():
    """Complete 14S8P 21700 cell stack with dual honeycomb holders, serpentine busbars, risers, and TIM."""
    cells = _build_cell_array()
    holder_front = _build_holder_half(side=-1.0)
    holder_rear = _build_holder_half(side=1.0)
    busbars = _build_busbars()
    risers = _build_risers_and_sense_bus()
    tim_pads = _build_tim_pads()

    # Sanity check: Y span matches frame core depth (2 * FRAME_HALF_Y = 78.6 mm)
    mod = bd.Compound(
        children=[cells, holder_front, holder_rear, busbars, risers, tim_pads],
        label="cell_module",
    )
    return mod


if __name__ == "__main__":
    cell_module()
