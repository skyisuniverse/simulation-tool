"""Autonomous Site Power Architecture: Tesla Megablocks (Megapack 3) & Utility Solar Arrays.

Models:
  - megablock_unit: Detailed 20 MWh / 5 MW modular Tesla Megablock
    (4x Megapack 3 enclosures + integrated central 34.5 kV MV transformer & switchgear)
  - solar_tracker_table: Single-axis tracking bifacial PV solar table (20 panels)
  - energy_campus_yard: Complete 18-Megablock (360 MWh / 90 MW) energy yard +
    138/34.5 kV microgrid substation + 65-table utility solar PV farm
"""

import build123d as bd
from cad import model
from cad.build123d import memo

from lib.dims import (
    M,
    MEGABLOCK_COLS,
    MEGABLOCK_GAP_X,
    MEGABLOCK_GAP_Y,
    MEGABLOCK_PAD_L,
    MEGABLOCK_PAD_W,
    MEGABLOCK_PITCH_X,
    MEGABLOCK_PITCH_Y,
    MEGABLOCK_ROWS,
    MEGAPACK_H,
    MEGAPACK_L,
    MEGAPACK_W,
    SOLAR_TABLE_L,
    SOLAR_TABLE_W,
    SOLAR_TILT_DEG,
)
from lib.materials import apply_material
from robots import build_humanoid


def _box_at(dx, dy, dz, x=0.0, y=0.0, z=0.0, mat="megapack_white", label="part"):
    s = bd.Pos(x, y, z + dz / 2.0) * bd.Box(dx, dy, dz)
    apply_material(s, mat)
    s.label = label
    return s


def _cyl_at(r, h, x=0.0, y=0.0, z=0.0, mat="structural_steel", label="part"):
    s = bd.Pos(x, y, z + h / 2.0) * bd.Cylinder(r, h)
    apply_material(s, mat)
    s.label = label
    return s


@memo
def build_megapack3_unit(detailed: bool = True):
    """Build one Tesla Megapack 3 enclosure (~5 MWh, 7.2 m x 1.65 m x 2.80 m, grounded at Z=0)."""
    parts = []
    # Dark steel shipping/mounting base skid (Z: 0 -> 0.22 m)
    skid = _box_at(MEGAPACK_L, MEGAPACK_W, 0.22 * M, 0.0, 0.0, 0.0, "megapack_trim", "mp_base_skid")
    # Main matte-white vertical battery cabinet (Z: 0.22 -> 2.40 m)
    body_h = 2.18 * M
    body = _box_at(MEGAPACK_L, MEGAPACK_W, body_h, 0.0, 0.0, 0.22 * M, "megapack_white", "mp_cabinet")
    # Top thermal management shroud & dark louvers (Z: 2.40 -> 2.80 m)
    roof = _box_at(MEGAPACK_L - 0.16 * M, MEGAPACK_W - 0.12 * M, 0.40 * M, 0.0, 0.0, 2.40 * M, "megapack_trim", "mp_thermal_cap")
    parts.extend([skid, body, roof])

    if detailed:
        # 4 vertical door seam strips flush on both exterior long flanks (zero overlap)
        seam_proto = bd.Box(0.05 * M, 0.02 * M, body_h - 0.16 * M)
        apply_material(seam_proto, "megapack_trim")
        for i in range(4):
            sx = -MEGAPACK_L / 2.0 + (i + 1) * (MEGAPACK_L / 5.0)
            for side, sy in (("n", 1.0), ("s", -1.0)):
                s = bd.Pos(sx, sy * (MEGAPACK_W / 2.0 + 0.01 * M), 0.22 * M + body_h / 2.0) * seam_proto
                s.label = f"door_seam_{side}_{i + 1}"
                parts.append(s)

        # Twin circular roof condenser fan cowls resting cleanly on roof cap
        fan_proto = bd.Cylinder(0.48 * M, 0.12 * M)
        apply_material(fan_proto, "structural_steel")
        for k, fx in enumerate((-1.8 * M, 1.8 * M)):
            f = bd.Pos(fx, 0.0, 2.80 * M + 0.06 * M) * fan_proto
            f.label = f"hvac_fan_{k + 1}"
            parts.append(f)

        # Inverter-end safety disconnect handles flush on ±Y flanks & green LED flush on +X end
        for side, sy in (("n", 1.0), ("s", -1.0)):
            e_stop = _box_at(
                0.18 * M, 0.03 * M, 0.42 * M,
                MEGAPACK_L / 2.0 - 0.35 * M, sy * (MEGAPACK_W / 2.0 + 0.015 * M), 1.25 * M,
                "megapack_red", f"e_stop_handle_{side}",
            )
            parts.append(e_stop)
        led = _box_at(0.04 * M, 0.45 * M, 0.12 * M, MEGAPACK_L / 2.0 + 0.02 * M, 0.0, 2.05 * M, "safety_green", "status_led")
        parts.append(led)

    return bd.Compound(children=parts, label="megapack3_unit")


@memo
def build_megablock(detailed: bool = True):
    """Build one modular 20 MWh / 5 MW Tesla Megablock (grounded at Z = 0).

    Comprises 4x Megapack 3 units paired symmetrically around a central integrated
    34.5 kV MV step-up transformer & switchgear bay on a pre-engineered skid pad.
    Footprint: 18.6 m (X) x 6.8 m (Y) x 3.5 m (Z).
    """
    parts = []
    pad_h = 0.28 * M
    pad = _box_at(MEGABLOCK_PAD_L, MEGABLOCK_PAD_W, pad_h, 0.0, 0.0, 0.0, "concrete_light", "megablock_pad")
    parts.append(pad)

    mp_proto = build_megapack3_unit(detailed=detailed)
    dx = MEGABLOCK_GAP_X / 2.0 + MEGAPACK_L / 2.0  # 5.2 m from center
    dy = MEGABLOCK_GAP_Y / 2.0 + MEGAPACK_W / 2.0  # 1.925 m from center

    idx = 1
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            yaw = 0.0 if sx < 0 else 180.0
            mp = bd.Pos(sx * dx, sy * dy, pad_h) * bd.Rot(0, 0, yaw) * mp_proto
            mp.label = f"megapack_{idx}"
            parts.append(mp)
            idx += 1

    # Central integrated MV Transformer & Switchgear Pod (clear maintenance aisle between them)
    xfmr_tank = _box_at(2.0 * M, 2.9 * M, 2.35 * M, 0.0, -0.75 * M, pad_h, "transformer_grey", "mv_transformer_tank")
    sw_cab = _box_at(2.2 * M, 1.3 * M, 2.42 * M, 0.0, 1.85 * M, pad_h, "megapack_white", "mv_switchgear_cabinet")
    parts.extend([xfmr_tank, sw_cab])

    # Overhead MV busway conduit bridges cleanly above switchgear/transformer tying all 4 Megapacks
    bus_n = _box_at(3.16 * M, 0.36 * M, 0.24 * M, 0.0, dy, pad_h + 2.46 * M, "megapack_trim", "busway_north")
    bus_s = _box_at(3.16 * M, 0.36 * M, 0.24 * M, 0.0, -dy, pad_h + 2.46 * M, "megapack_trim", "busway_south")
    parts.extend([bus_n, bus_s])

    if detailed:
        # Transformer vertical cooling radiator fins flush on ±X sides of xfmr_tank (X = ±1.0 m)
        fin_proto = bd.Box(0.24 * M, 0.09 * M, 1.85 * M)
        apply_material(fin_proto, "structural_steel")
        for sx in (-1.0, 1.0):
            for k in range(5):
                fy = -1.75 * M + k * 0.50 * M
                fin = bd.Pos(sx * 1.12 * M, fy, pad_h + 1.18 * M) * fin_proto
                fin.label = f"xfmr_fin_{'e' if sx > 0 else 'w'}_{k + 1}"
                parts.append(fin)

        # 3 High-Voltage ceramic bushings atop transformer
        bush_proto = bd.Cylinder(0.11 * M, 0.72 * M)
        apply_material(bush_proto, "megapack_red")
        for k, by in enumerate((-1.45 * M, -0.75 * M, -0.05 * M)):
            b = bd.Pos(0.0, by, pad_h + 2.35 * M + 0.36 * M) * bush_proto
            b.label = f"mv_bushing_{k + 1}"
            parts.append(b)

        # 4 Safety yellow corner crash bollards
        bollard_proto = bd.Cylinder(0.11 * M, 1.15 * M)
        apply_material(bollard_proto, "robot_yellow")
        for k, (bx, by) in enumerate((
            (-MEGABLOCK_PAD_L / 2.0 + 0.35 * M, -MEGABLOCK_PAD_W / 2.0 + 0.35 * M),
            (MEGABLOCK_PAD_L / 2.0 - 0.35 * M, -MEGABLOCK_PAD_W / 2.0 + 0.35 * M),
            (-MEGABLOCK_PAD_L / 2.0 + 0.35 * M, MEGABLOCK_PAD_W / 2.0 - 0.35 * M),
            (MEGABLOCK_PAD_L / 2.0 - 0.35 * M, MEGABLOCK_PAD_W / 2.0 - 0.35 * M),
        )):
            bol = bd.Pos(bx, by, pad_h + 0.575 * M) * bollard_proto
            bol.label = f"safety_bollard_{k + 1}"
            parts.append(bol)

    return bd.Compound(children=parts, label="megablock_unit")


@memo
def build_solar_tracker_table(length_y: float = SOLAR_TABLE_L, width_x: float = SOLAR_TABLE_W, tilt_deg: float = SOLAR_TILT_DEG, detailed: bool = True):
    """Build a single-axis tracking bifacial PV solar table (grounded at Z = 0, zero interference).

    Torque tube runs along Y; panels tilt about the Y axis by tilt_deg.
    """
    parts = []
    center_pier_h = 1.90 * M
    slew_h = 0.26 * M
    outer_pier_h = center_pier_h + slew_h  # 2.16 m exact tangent contact with torque tube underside
    pivot_z = outer_pier_h + 0.10 * M      # 2.26 m torque tube centerline (r = 0.10 m)

    # 3 Galvanized driven steel foundation piers along Y
    for i, (py, ph) in enumerate(((-length_y * 0.38, outer_pier_h), (0.0, center_pier_h), (length_y * 0.38, outer_pier_h))):
        p = _box_at(0.18 * M, 0.22 * M, ph, 0.0, py, 0.0, "aluminum_frame", f"tracker_pier_{i + 1}")
        parts.append(p)

    # Central slew-drive tracker motor box seated flush between center pier and torque tube
    slew = _box_at(0.46 * M, 0.55 * M, slew_h, 0.0, 0.0, center_pier_h, "robot_dark", "slew_drive")
    parts.append(slew)

    # Horizontal aluminum torque tube (r = 0.10 m, centered at pivot_z)
    tube = bd.Pos(0.0, 0.0, pivot_z) * bd.Rot(90, 0, 0) * bd.Cylinder(0.10 * M, length_y)
    apply_material(tube, "aluminum_frame")
    tube.label = "torque_tube"
    parts.append(tube)

    # Aluminum backing frame (local z: +0.10 .. +0.19 m, tangent to torque tube top)
    frame_box = bd.Pos(0.0, 0.0, 0.145 * M) * bd.Box(width_x, length_y, 0.09 * M)
    apply_material(frame_box, "aluminum_frame")
    frame_tilted = bd.Pos(0.0, 0.0, pivot_z) * bd.Rot(0, tilt_deg, 0) * frame_box
    frame_tilted.label = "pv_module_frame"
    parts.append(frame_tilted)

    if detailed:
        # 2 x 8 discrete bifacial PV modules seated flush atop module frame (local z: +0.19 .. +0.26 m)
        n_cols = 2
        n_rows = 8
        gap = 0.07 * M
        mod_w = (width_x - (n_cols + 1) * gap) / n_cols
        mod_l = (length_y - (n_rows + 1) * gap) / n_rows
        mod_proto = bd.Box(mod_w, mod_l, 0.07 * M)
        apply_material(mod_proto, "solar_pv")
        for ic in range(n_cols):
            mx = -width_x / 2.0 + gap + mod_w / 2.0 + ic * (mod_w + gap)
            for ir in range(n_rows):
                my = -length_y / 2.0 + gap + mod_l / 2.0 + ir * (mod_l + gap)
                m_local = bd.Pos(mx, my, 0.225 * M) * mod_proto
                m_world = bd.Pos(0.0, 0.0, pivot_z) * bd.Rot(0, tilt_deg, 0) * m_local
                m_world.label = f"pv_panel_{ic + 1}_{ir + 1}"
                parts.append(m_world)
    else:
        for ic, sx in enumerate((-1.0, 1.0)):
            half_w = width_x * 0.47
            pv_local = bd.Pos(sx * (width_x * 0.245), 0.0, 0.225 * M) * bd.Box(half_w, length_y - 0.16 * M, 0.07 * M)
            apply_material(pv_local, "solar_pv")
            pv_world = bd.Pos(0.0, 0.0, pivot_z) * bd.Rot(0, tilt_deg, 0) * pv_local
            pv_world.label = f"pv_bank_{ic + 1}"
            parts.append(pv_world)

    return bd.Compound(children=parts, label="solar_tracker_table")


@memo
def build_microgrid_substation():
    """Main 138/34.5 kV Microgrid Substation, Harmonic Filters & Busbar Gantry (22 m x 30 m)."""
    parts = []
    slab = _box_at(22.0 * M, 30.0 * M, 0.30 * M, 0.0, 0.0, 0.0, "concrete_light", "substation_slab")
    parts.append(slab)

    # Twin 60 MVA Main Power Transformers
    for idx, ty in enumerate((-7.5 * M, 1.5 * M)):
        tank = _box_at(5.2 * M, 4.2 * M, 4.2 * M, -3.5 * M, ty, 0.30 * M, "transformer_grey", f"main_xfmr_{idx + 1}")
        conservator = bd.Pos(-3.5 * M, ty, 5.1 * M) * bd.Rot(0, 90, 0) * bd.Cylinder(0.65 * M, 4.4 * M)
        apply_material(conservator, "transformer_grey")
        conservator.label = f"xfmr_conservator_{idx + 1}"
        parts.extend([tank, conservator])
        for k, bx in enumerate((-4.8 * M, -3.5 * M, -2.2 * M)):
            bush = _cyl_at(0.18 * M, 2.2 * M, bx, ty + 1.1 * M, 4.5 * M, "megapack_red", f"hv_bushing_{idx + 1}_{k + 1}")
            parts.append(bush)

    # Steel H-Frame HV Busbar Gantry Portal
    for gx in (-8.5 * M, 2.0 * M):
        for gy in (-12.5 * M, 7.0 * M):
            col = _box_at(0.60 * M, 0.60 * M, 11.5 * M, gx, gy, 0.30 * M, "structural_steel", "gantry_column")
            parts.append(col)
        beam = _box_at(0.65 * M, 20.5 * M, 0.70 * M, gx, -2.75 * M, 10.6 * M, "structural_steel", "gantry_beam")
        parts.append(beam)

    # Active Harmonic Filter & Microgrid Controls Building (North end of substation)
    ctrl_bldg = _box_at(16.0 * M, 6.2 * M, 4.6 * M, 1.5 * M, 11.0 * M, 0.30 * M, "megapack_white", "switchgear_control_house")
    ctrl_trim = _box_at(16.3 * M, 6.5 * M, 0.45 * M, 1.5 * M, 11.0 * M, 4.7 * M, "megapack_trim", "switchgear_roof_trim")
    # Harmonic filter banks on East flank
    harm1 = _box_at(5.5 * M, 10.5 * M, 3.2 * M, 6.2 * M, -4.5 * M, 0.30 * M, "megapack_trim", "harmonic_filter_bank")
    parts.extend([ctrl_bldg, ctrl_trim, harm1])

    return bd.Compound(children=parts, label="microgrid_substation")


@memo
def build_energy_yard_zone(detailed_megablocks: bool = False, detailed_solar: bool = False):
    """Build the complete South-East Power Quadrant in Site World Coordinates.

    Covers:
      - 18x Tesla Megablocks (360 MWh / 90 MW) at X in [-30, +42 m], Y in [-120, -24 m]
      - Main 138/34.5 kV Substation at X = +58 m, Y = -42 m
      - 65x Single-Axis Tracker Solar PV Tables at X in [+76, +182 m], Y in [-118, -22 m]
      - Elevated MV collector busway spine & patrolling humanoid energy-yard inspectors
    """
    parts = []

    # 1. 18x Tesla Megablocks (3 columns x 6 rows = 360 MWh / 90 MW)
    mb_proto = build_megablock(detailed=detailed_megablocks)
    mb_idx = 1
    for c in range(MEGABLOCK_COLS):
        mx = -16.0 * M + c * MEGABLOCK_PITCH_X  # -16 m, +6 m, +28 m
        for r in range(MEGABLOCK_ROWS):
            my = -110.0 * M + r * MEGABLOCK_PITCH_Y  # -110 m .. -37.5 m
            mb = bd.Pos(mx, my, 0.0) * mb_proto
            mb.label = f"megablock_{mb_idx:02d}"
            parts.append(mb)
            mb_idx += 1

    # Collector MV cable tray busway along north edge of Megablock yard leading to substation
    bus_trunk = _box_at(68.0 * M, 1.4 * M, 0.65 * M, 16.0 * M, -26.5 * M, 0.0, "megapack_trim", "mv_collector_ductbank")
    parts.append(bus_trunk)

    # 2. Main 138/34.5 kV Substation (East of Megablocks)
    sub = bd.Pos(56.0 * M, -46.0 * M, 0.0) * build_microgrid_substation()
    sub.label = "microgrid_substation"
    parts.append(sub)

    # Inverter & combiner skids south of substation
    for k, iy in enumerate((-74.0 * M, -90.0 * M, -106.0 * M)):
        inv = _box_at(9.5 * M, 4.2 * M, 2.9 * M, 56.0 * M, iy, 0.0, "megapack_white", f"solar_inverter_skid_{k + 1}")
        inv_cap = _box_at(9.6 * M, 4.3 * M, 0.35 * M, 56.0 * M, iy, 2.9 * M, "megapack_trim", f"solar_inverter_cap_{k + 1}")
        parts.extend([inv, inv_cap])

    # 3. Utility Single-Axis Tracker Solar PV Array (13 columns E-W x 5 tables N-S = 65 tracker tables)
    tracker_proto = build_solar_tracker_table(detailed=detailed_solar)
    n_cols = 13
    n_rows = 5
    pitch_x = 8.2 * M
    pitch_y = 17.5 * M
    t_idx = 1
    for ix in range(n_cols):
        tx = 76.0 * M + ix * pitch_x
        for iy in range(n_rows):
            ty = -108.0 * M + iy * pitch_y
            tbl = bd.Pos(tx, ty, 0.0) * tracker_proto
            tbl.label = f"solar_tracker_{t_idx:02d}"
            parts.append(tbl)
            t_idx += 1

    # 2 Autonomous Humanoid Technicians inspecting the Megablock Energy Yard
    h_work = build_humanoid("working")
    h1 = bd.Pos(-5.0 * M, -31.0 * M, 0.0) * bd.Rot(0, 0, -90.0) * h_work
    h1.label = "humanoid_megablock_inspector_1"
    h2 = bd.Pos(41.0 * M, -52.0 * M, 0.0) * bd.Rot(0, 0, 180.0) * h_work
    h2.label = "humanoid_substation_inspector_2"
    parts.extend([h1, h2])

    return bd.Compound(children=parts, label="energy_yard_zone")


@model
def megablock_unit():
    """High-detail standalone 20 MWh / 5 MW Tesla Megablock (4x Megapack 3 + MV Transformer)."""
    return build_megablock(detailed=True)


@model
def solar_tracker_table():
    """High-detail standalone single-axis tracking bifacial PV solar table (20 panels)."""
    return build_solar_tracker_table(detailed=True)


@model
def energy_campus_yard():
    """Standalone full Energy Campus: 18x Tesla Megablocks (360 MWh), Substation & Solar Farm."""
    pad = _box_at(220.0 * M, 108.0 * M, 0.40 * M, 76.0 * M, -70.0 * M, -0.40 * M, "concrete_dark", "energy_yard_apron")
    yard = build_energy_yard_zone(detailed_megablocks=False, detailed_solar=False)
    return bd.Compound(children=[pad, yard], label="energy_campus_yard")


if __name__ == "__main__":
    megablock_unit()
    solar_tracker_table()
    energy_campus_yard()
