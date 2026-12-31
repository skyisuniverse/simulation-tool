"""100% Off-Grid Renewable Energy Campus: Tesla Megablocks (Megapack 3) & Solar PV Array.

Models:
1. `tesla_megablock`: Full-scale 20 MWh AC / 9.6 MW pre-engineered Tesla Megablock
   (4x Megapack 3 units @ 8.1m x 1.65m x 2.8m + integrated central MV transformer,
   switchgear skid, and overhead factory busbar bridge).
2. `solar_tracker_table`: Full-scale 14 m x 4.4 m single-axis tracking bifacial PV table
   (H-piles, slew drive, torque tube, tilted anodized frame, bifacial silicon cells).
3. `energy_microgrid`: Complete off-grid utility campus featuring:
   - All 4x Tesla Megablocks (80 MWh AC / 38.4 MW continuous = 16x Megapack 3 units)
   - Central 34.5 kV Microgrid Collector Substation & Power Quality House
   - 24x Single-Axis Bifacial Solar Tracker Tables (representative front collector sector
     of the 10 MW_DC / 23.5-acre off-grid solar field) + 2x PV Inverter/Combiner Skids
"""

import build123d as bd
from bd_materials import metals, resins
from cad import model
from cad.build123d import materials

from lib.specs import (
    MEGABLOCK_PAD_THICK,
    MEGABLOCK_YARD_ORIGIN,
    MEGAPACK3_HEIGHT,
    MEGAPACK3_LENGTH,
    MEGAPACK3_WIDTH,
    SOLAR_ARRAY_ORIGIN,
    SOLAR_COL_PITCH_Y,
    SOLAR_ROW_PITCH_X,
    SOLAR_TABLE_CHORD,
    SOLAR_TABLE_HEIGHT,
    SOLAR_TABLE_LENGTH,
    SOLAR_TILT_DEG,
)


def _build_megapack3_unit(bay_on_pos_x: bool = True) -> bd.Compound:
    """Single Tesla Megapack 3 (5 MWh, 8.1 m x 1.65 m x 2.8 m) centered in X/Y, base at Z=0."""
    white_mat = materials.powder_coat("RAL9016", finish="satin")
    slate_mat = materials.powder_coat("RAL7016", finish="satin")
    fan_mat = metals.aluminum()

    total_l = MEGAPACK3_LENGTH
    w = MEGAPACK3_WIDTH
    h = MEGAPACK3_HEIGHT
    bay_l = 1_250.0
    main_l = total_l - bay_l - 8.0

    # Place thermal/inverter bay on +X or -X end so it always faces the central MV transformer
    sign = 1.0 if bay_on_pos_x else -1.0
    x_main = -sign * (bay_l / 2.0 + 4.0)
    x_bay = sign * (main_l / 2.0 + 4.0)

    main_cab = bd.Pos(x_main, 0.0, 0.0) * bd.Box(
        main_l, w, h,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    main_cab.label = "megapack3_lfp_cabinet"
    main_cab.material = white_mat
    main_cab.color = "#f2f4f7"

    thermal_bay = bd.Pos(x_bay, 0.0, 0.0) * bd.Box(
        bay_l, w, h,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    thermal_bay.label = "megapack3_thermal_inverter_bay"
    thermal_bay.material = slate_mat
    thermal_bay.color = "#2f353d"

    # Top exhaust fan cowls (3x along cabinet roof)
    fans = []
    for i in range(3):
        xf = x_main - main_l * 0.30 + i * (main_l * 0.30)
        fan = bd.Pos(xf, 0.0, h + 6.0) * bd.Cylinder(
            radius=480.0, height=220.0,
            align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
        )
        fan.label = f"top_thermal_fan_{i + 1}"
        fan.material = fan_mat
        fan.color = "#545d68"
        fans.append(fan)

    return bd.Compound(children=[main_cab, thermal_bay, *fans], label="megapack3_unit")


@model
def tesla_megablock():
    """Full-scale 20 MWh AC / 9.6 MW Tesla Megablock (4x Megapack 3 + integrated MV transformer)."""
    conc_mat = resins.ceramic()
    conc_mat.pbr = conc_mat.pbr.override(roughness=0.88, metalness=0.02)
    slate_mat = materials.powder_coat("RAL7016", finish="satin")
    grey_mat = materials.powder_coat("RAL7035", finish="satin")
    orange_mat = materials.powder_coat("#d96b27", finish="satin")

    pad_l = 21_200.0
    pad_w = 7_800.0
    pad_h = MEGABLOCK_PAD_THICK

    children = []

    # 1. Pre-engineered concrete Megablock skid foundation pad (Z = 0..400 mm)
    pad = bd.Box(pad_l, pad_w, pad_h, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    pad.label = "megablock_concrete_pad"
    pad.material = conc_mat
    pad.color = "#8f9499"
    children.append(pad)

    # 2. 4x Tesla Megapack 3 units (West pair faces +X inward; East pair faces -X inward)
    pack_west = _build_megapack3_unit(bay_on_pos_x=True)
    pack_east = _build_megapack3_unit(bay_on_pos_x=False)
    x_off = 5_950.0  # Spans 1,900..10,000 mm on each side, leaving 3,800 mm central MV bay
    y_off = 1_900.0  # Leaves 2,150 mm central thermal access corridor between rows
    placements = [
        ("megapack3_nw", -x_off, y_off, pack_west),
        ("megapack3_sw", -x_off, -y_off, pack_west),
        ("megapack3_ne", x_off, y_off, pack_east),
        ("megapack3_se", x_off, -y_off, pack_east),
    ]
    for lbl, px, py, proto in placements:
        p = bd.Pos(px, py, pad_h + 6.0) * proto
        p.label = lbl
        children.append(p)

    # 3. Integrated Central 10 MVA Medium-Voltage Transformer & Switchgear Assembly (X = -1,450..+1,450)
    xfmr = bd.Pos(0.0, 1_150.0, pad_h + 6.0) * bd.Box(
        2_600.0, 2_700.0, 2_900.0,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    xfmr.label = "integrated_mv_transformer"
    xfmr.material = grey_mat
    xfmr.color = "#7c858f"
    children.append(xfmr)

    # Transformer radiator cooling fin banks (2x on sides along Y)
    for idx, side_y in enumerate((2_620.0, -320.0)):
        fins = bd.Pos(0.0, side_y, pad_h + 300.0) * bd.Box(
            2_100.0, 200.0, 2_200.0,
            align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
        )
        fins.label = f"xfmr_radiator_bank_{idx + 1}"
        fins.material = slate_mat
        fins.color = "#434b54"
        children.append(fins)

    swgear = bd.Pos(0.0, -1_750.0, pad_h + 6.0) * bd.Box(
        2_400.0, 2_100.0, 2_650.0,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    swgear.label = "mv_switchgear_cabinet"
    swgear.material = slate_mat
    swgear.color = "#343b44"
    children.append(swgear)

    # 4. Factory Pre-Assembled Overhead Busbar Interconnect Canopy (replaces field trench cabling)
    z_bus = pad_h + MEGAPACK3_HEIGHT + 340.0
    bus_spine = bd.Pos(0.0, 0.0, z_bus) * bd.Box(
        5_600.0, 5_100.0, 210.0,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    bus_spine.label = "factory_busbar_bridge"
    bus_spine.material = slate_mat
    bus_spine.color = "#3b424d"
    children.append(bus_spine)

    # High-voltage accent trim strip along center of overhead busbar canopy
    bus_trim = bd.Pos(0.0, 0.0, z_bus + 214.0) * bd.Box(
        5_200.0, 720.0, 65.0,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    bus_trim.label = "busbar_hv_conduit_bar"
    bus_trim.material = orange_mat
    bus_trim.color = "#d47128"
    children.append(bus_trim)

    # 4 vertical riser drops from overhead busbar bridge down into thermal/inverter bays (Z = 3212..3540)
    for idx, (rx, ry) in enumerate(((-2_200.0, y_off), (-2_200.0, -y_off), (2_200.0, y_off), (2_200.0, -y_off))):
        drop = bd.Pos(rx, ry, pad_h + MEGAPACK3_HEIGHT + 12.0) * bd.Box(
            420.0, 420.0, 322.0,
            align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
        )
        drop.label = f"busbar_drop_{idx + 1}"
        drop.material = slate_mat
        drop.color = "#2e333b"
        children.append(drop)

    return bd.Compound(children=children, label="tesla_megablock")


@model
def solar_tracker_table():
    """Full-scale 14 m x 4.4 m Single-Axis Tracking Bifacial Solar PV Table (2-in-portrait)."""
    steel_mat = metals.mild_steel()
    steel_mat.pbr = steel_mat.pbr.override(roughness=0.45, metalness=0.78)
    al_mat = metals.aluminum()
    al_mat.pbr = al_mat.pbr.override(roughness=0.30, metalness=0.88)
    pv_mat = resins.ceramic()
    pv_mat.pbr = pv_mat.pbr.override(roughness=0.14, metalness=0.22)

    length = SOLAR_TABLE_LENGTH
    chord = SOLAR_TABLE_CHORD
    h_pivot = SOLAR_TABLE_HEIGHT

    children = []

    # 1. 3x Galvanized Steel Ground H-Pile Posts (Z = 0..h_pivot - 140)
    for idx, y_post in enumerate((-length * 0.36, 0.0, length * 0.36)):
        post = bd.Pos(0.0, y_post, 0.0) * bd.Box(
            180.0, 220.0, h_pivot - 140.0,
            align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
        )
        post.label = f"tracker_pile_{idx + 1}"
        post.material = steel_mat
        post.color = "#8b949e"
        children.append(post)

    # 2. Central Slew-Drive Tracker Actuator Housing (Y = 0, Z = h_pivot - 135..h_pivot + 95)
    drive = bd.Pos(0.0, 0.0, h_pivot - 135.0) * bd.Box(
        340.0, 420.0, 230.0,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    drive.label = "slew_drive_actuator"
    drive.material = steel_mat
    drive.color = "#4b545e"
    children.append(drive)

    # 3. Horizontal Steel Torque Tube running along Y (split cleanly outside slew drive housing)
    for tag, y0, y1 in (("north", 220.0, length / 2.0 - 150.0), ("south", -(length / 2.0 - 150.0), -220.0)):
        seg_l = y1 - y0
        ym = 0.5 * (y0 + y1)
        tube = bd.Pos(0.0, ym, h_pivot) * bd.Rot(90, 0, 0) * bd.Cylinder(radius=75.0, height=seg_l)
        tube.label = f"torque_tube_{tag}"
        tube.material = steel_mat
        tube.color = "#7c858f"
        children.append(tube)

    # 4. Tilted Bifacial Photovoltaic Deck (rotated by SOLAR_TILT_DEG around Y-axis at pivot Z = h_pivot)
    tilt_tf = bd.Pos(0.0, 0.0, h_pivot) * bd.Rot(0.0, SOLAR_TILT_DEG, 0.0)

    # Anodized Aluminum Perimeter Frame Rails (sits 195..247 mm above torque tube, clear of slew drive at 22 deg)
    frame_outer = bd.Pos(0.0, 0.0, 195.0) * bd.Box(
        chord, length, 52.0,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    frame_inner = bd.Pos(0.0, 0.0, 195.0) * bd.Box(
        chord - 140.0, length - 140.0, 56.0,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    frame = tilt_tf * (frame_outer - frame_inner)
    frame.label = "pv_aluminum_frame"
    frame.material = al_mat
    frame.color = "#cfd6de"
    children.append(frame)

    # 2-in-Portrait Split Bifacial Silicon PV Glass Sub-Arrays (2 continuous crisp dark photovoltaic plates)
    half_chord = (chord - 220.0) / 2.0
    for tag, x_c in (("west_wing", -(half_chord / 2.0 + 40.0)), ("east_wing", half_chord / 2.0 + 40.0)):
        panel = tilt_tf * (
            bd.Pos(x_c, 0.0, 202.0)
            * bd.Box(
                half_chord, length - 160.0, 38.0,
                align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
            )
        )
        panel.label = f"pv_bifacial_glass_{tag}"
        panel.material = pv_mat
        panel.color = "#13294b"
        children.append(panel)

    return bd.Compound(children=children, label="solar_tracker_table")


@model
def energy_microgrid():
    """Complete 100% Off-Grid Solar PV + 4x Tesla Megablock (80 MWh AC) Energy Campus."""
    conc_mat = resins.ceramic()
    conc_mat.pbr = conc_mat.pbr.override(roughness=0.88, metalness=0.02)
    steel_mat = materials.powder_coat("RAL7035", finish="satin")
    dark_mat = materials.powder_coat("RAL7016", finish="satin")
    orange_mat = materials.powder_coat("#d96b27", finish="satin")

    children = []

    # -------------------------------------------------------------------------
    # A. TESLA MEGABLOCK BESS YARD (4 x 20 MWh = 80 MWh AC / 38.4 MW continuous)
    # -------------------------------------------------------------------------
    mx, my, _ = MEGABLOCK_YARD_ORIGIN
    megablock_proto = tesla_megablock().shape

    # Yard gravel/concrete equipment apron (Z = 0..160 mm)
    yard_pad = bd.Pos(mx + 3_500.0, my, 0.0) * bd.Box(
        59_000.0, 30_000.0, 160.0,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    yard_pad.label = "megablock_yard_apron"
    yard_pad.material = conc_mat
    yard_pad.color = "#9ea3a8"
    children.append(yard_pad)

    # Place 4 Megablocks in 2x2 utility array with clean 1.5 m service aisle east of substation
    mb_dx = 25_000.0
    mb_dy = 12_200.0
    mb_grid = [
        ("tesla_megablock_1_20mwh", mx - mb_dx / 2.0 + 6_300.0, my + mb_dy / 2.0),
        ("tesla_megablock_2_20mwh", mx + mb_dx / 2.0 + 6_300.0, my + mb_dy / 2.0),
        ("tesla_megablock_3_20mwh", mx - mb_dx / 2.0 + 6_300.0, my - mb_dy / 2.0),
        ("tesla_megablock_4_20mwh", mx + mb_dx / 2.0 + 6_300.0, my - mb_dy / 2.0),
    ]
    mb_parts = []
    for lbl, bx, by in mb_grid:
        b = bd.Pos(bx, by, 166.0) * megablock_proto
        b.label = lbl
        mb_parts.append(b)
    children.append(bd.Compound(children=mb_parts, label="tesla_megablock_array_80mwh"))

    # Central 34.5 kV Microgrid Collector Substation & Control House on West edge of BESS yard
    sub_x = mx - 21_500.0
    sub = bd.Pos(sub_x, my, 166.0) * bd.Box(
        6_400.0, 14_000.0, 4_200.0,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    sub.label = "mv_collector_substation_house"
    sub.material = steel_mat
    sub.color = "#d6dce2"
    children.append(sub)

    sub_roof = bd.Pos(sub_x, my, 4_372.0) * bd.Box(
        5_600.0, 12_800.0, 580.0,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    sub_roof.label = "substation_hvac_unit"
    sub_roof.material = dark_mat
    sub_roof.color = "#3b424c"
    children.append(sub_roof)

    # Armored Surface MV Feeder Junction Box just west of Collector Substation
    feeder = bd.Pos(sub_x - 4_500.0, my, 166.0) * bd.Box(
        1_800.0, 2_400.0, 1_400.0,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    feeder.label = "mv_pad_feeder_junction"
    feeder.material = orange_mat
    feeder.color = "#d96b27"
    children.append(feeder)

    # -------------------------------------------------------------------------
    # B. SINGLE-AXIS TRACKING BIFACIAL SOLAR PV ARRAY SECTOR (24 full-scale tables)
    # -------------------------------------------------------------------------
    sx, sy, _ = SOLAR_ARRAY_ORIGIN
    tracker_proto = solar_tracker_table().shape
    n_rows_x = 6   # 6 E-W rows
    n_cols_y = 4   # 4 N-S tables per row = 24 tables (representative front sector of 10 MW_DC field)

    solar_tables = []
    x_start = sx - (n_rows_x - 1) * SOLAR_ROW_PITCH_X / 2.0 + 4_000.0
    y_start = sy - (n_cols_y - 1) * SOLAR_COL_PITCH_Y / 2.0
    for ix in range(n_rows_x):
        for iy in range(n_cols_y):
            tx = x_start + ix * SOLAR_ROW_PITCH_X
            ty = y_start + iy * SOLAR_COL_PITCH_Y
            t = bd.Pos(tx, ty, 0.0) * tracker_proto
            t.label = f"solar_tracker_r{ix + 1}_c{iy + 1}"
            solar_tables.append(t)
    children.append(bd.Compound(children=solar_tables, label="solar_pv_tracker_sector"))

    # 2x Solar DC-to-MV Central Inverter / Combiner Skids in the clear corridor between Solar & Megablocks (Y = +5,500)
    for idx, ix_skid in enumerate((sx - 6_000.0, sx + 18_000.0)):
        skid = bd.Pos(ix_skid, 5_500.0, 0.0) * bd.Box(
            6_200.0, 2_800.0, 2_900.0,
            align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
        )
        skid.label = f"solar_mv_inverter_skid_{idx + 1}"
        skid.material = steel_mat
        skid.color = "#c7cfd8"
        children.append(skid)

    return bd.Compound(children=children, label="energy_microgrid")


if __name__ == "__main__":
    tesla_megablock()
    solar_tracker_table()
    energy_microgrid()
