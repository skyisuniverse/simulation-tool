"""Massive welded/cast-steel main clamping bed frame, injection bed frame,
floor anchor pads, and hardened precision linear guideways for the Giga Press.
"""

import build123d as bd
from cad import model

import spec


def _box_xyz(x0, x1, y0, y1, z0, z1):
    """Axis-aligned box spanning [x0, x1] x [y0, y1] x [z0, z1]."""
    return bd.Pos((x0 + x1) / 2.0, (y0 + y1) / 2.0, (z0 + z1) / 2.0) * bd.Box(
        x1 - x0, y1 - y0, z1 - z0
    )


@model
def bed_frame():
    """Complete Giga Press foundation: anchor pads, clamping bed, injection bed,
    oil catch basin, and precision linear guideways."""
    mat_bed = spec.mat_bed_anthracite()
    mat_steel = spec.mat_machined_steel()
    mat_yellow = spec.mat_safety_yellow()

    # -------------------------------------------------------------------------
    # 1. Floor Anchor & Leveling Sole Plates (Z = 0 .. 150 mm)
    # -------------------------------------------------------------------------
    pad_solids = []
    # Clamping bed pads along both rails (Y = +/- 1650 mm)
    for x_pad in (-2500, -1400, -100, 1200, 2600, 4000, 5400, 6800, 8000, 8900):
        for sy in (-1, 1):
            pad_solids.append(
                _box_xyz(
                    x_pad - 260, x_pad + 260,
                    sy * 1650 - 300, sy * 1650 + 300,
                    spec.FLOOR_Z, spec.PAD_H,
                )
            )
    # Injection bed pads along Y = +/- 1250 mm
    for x_pad in (-13100, -11600, -10000, -8400, -6800, -5200, -3600):
        for sy in (-1, 1):
            pad_solids.append(
                _box_xyz(
                    x_pad - 240, x_pad + 240,
                    sy * 1250 - 260, sy * 1250 + 260,
                    spec.FLOOR_Z, spec.PAD_H,
                )
            )
    anchor_pads = bd.Compound(children=pad_solids, label="floor_anchor_pads")
    anchor_pads.material = mat_steel

    # -------------------------------------------------------------------------
    # 2. Clamping Side Main Bed Frame (X = -2800 .. +9200, Z = 150 .. 1150 mm)
    # -------------------------------------------------------------------------
    # Twin massive longitudinal box girders under platen guideways
    left_girder = _box_xyz(spec.CLAMP_BED_X0, spec.CLAMP_BED_X1, -2100, -1150, spec.PAD_H, spec.RAIL_BASE_Z)
    right_girder = _box_xyz(spec.CLAMP_BED_X0, spec.CLAMP_BED_X1, 1150, 2100, spec.PAD_H, spec.RAIL_BASE_Z)

    # Heavy structural cross-bulkheads connecting left & right girders
    cross_members = [
        # Under fixed platen
        _box_xyz(-2750, -1050, -1150, 1150, spec.PAD_H, spec.RAIL_BASE_Z),
        # Lower floor of die-zone oil & flash catch basin
        _box_xyz(-1050, 4200, -1150, 1150, spec.PAD_H, 380.0),
        # Crosshead & toggle bay heavy center bed deck (supports inner crosshead rails)
        _box_xyz(4200, 7100, -1150, 1150, spec.PAD_H, spec.RAIL_BASE_Z),
        # Under tail platen
        _box_xyz(7100, 9150, -1150, 1150, spec.PAD_H, spec.RAIL_BASE_Z),
    ]

    # External stiffening side ribs along outer girder walls (Y = +/- 2100 .. 2240)
    ribs = []
    for x_rib in range(-2500, 9100, 1150):
        for sy in (-1, 1):
            y_in = sy * 2100
            y_out = sy * 2240
            ribs.append(_box_xyz(x_rib - 45, x_rib + 45, min(y_in, y_out), max(y_in, y_out), spec.PAD_H, spec.RAIL_BASE_Z - 40))

    # Bottom heavy mounting flange running outside girders
    for sy in (-1, 1):
        y_in = sy * 2100
        y_out = sy * 2280
        ribs.append(_box_xyz(spec.CLAMP_BED_X0, spec.CLAMP_BED_X1, min(y_in, y_out), max(y_in, y_out), spec.PAD_H, spec.PAD_H + 90))

    # End mating flange at X = -2800 to bolt cleanly to injection bed
    end_flange = _box_xyz(-2800, -2680, -1550, 1550, spec.PAD_H, spec.RAIL_BASE_Z)

    clamp_bed = left_girder + right_girder + end_flange
    for part in cross_members + ribs:
        clamp_bed = clamp_bed + part

    # Cut recessed inspection/access lightening pockets along outer side girders
    pockets = []
    for x_p in (-1925, -775, 375, 1525, 2675, 3825, 4975, 6125, 7275, 8425):
        for sy in (-1, 1):
            y0 = sy * 2100 if sy < 0 else 1920
            y1 = -1920 if sy < 0 else sy * 2100
            pockets.append(_box_xyz(x_p - 340, x_p + 340, y0, y1, 420, 880))
    clamp_bed = clamp_bed - pockets
    clamp_bed.label = "clamping_bed_frame"
    clamp_bed.material = mat_bed

    # -------------------------------------------------------------------------
    # 3. Injection Side Bed Frame (X = -13500 .. -2800, Z = 150 .. 1150 mm)
    # -------------------------------------------------------------------------
    inj_left = _box_xyz(spec.INJ_BED_X0, spec.INJ_BED_X1, -1550, -850, spec.PAD_H, spec.RAIL_BASE_Z)
    inj_right = _box_xyz(spec.INJ_BED_X0, spec.INJ_BED_X1, 850, 1550, spec.PAD_H, spec.RAIL_BASE_Z)
    inj_cross = [
        _box_xyz(-13500, -10400, -850, 850, spec.PAD_H, spec.RAIL_BASE_Z),   # Accumulator bay solid deck
        _box_xyz(-10400, -4900, -850, 850, spec.PAD_H, 520.0),               # Hydraulic sump under injection cyl
        _box_xyz(-4900, -2800, -850, 850, spec.PAD_H, spec.RAIL_BASE_Z),     # Front shot-jack support deck
        # Side transverse ribs on injection bed
        *[_box_xyz(xr - 40, xr + 40, -1680, -1550, spec.PAD_H, spec.RAIL_BASE_Z - 40) for xr in range(-13200, -2800, 1300)],
        *[_box_xyz(xr - 40, xr + 40, 1550, 1680, spec.PAD_H, spec.RAIL_BASE_Z - 40) for xr in range(-13200, -2800, 1300)],
        _box_xyz(spec.INJ_BED_X0, spec.INJ_BED_X1, -1700, -1550, spec.PAD_H, spec.PAD_H + 80),
        _box_xyz(spec.INJ_BED_X0, spec.INJ_BED_X1, 1550, 1700, spec.PAD_H, spec.PAD_H + 80),
    ]
    inj_bed = inj_left + inj_right
    for part in inj_cross:
        inj_bed = inj_bed + part
    inj_bed.label = "injection_bed_frame"
    inj_bed.material = mat_bed

    # -------------------------------------------------------------------------
    # 4. Fixed Platen Machined Pedestal Pads (Z = 1150 .. 1300 mm)
    # -------------------------------------------------------------------------
    fp_pad_l = _box_xyz(spec.FIXED_PLATEN_X0, spec.FIXED_PLATEN_X1, -2050, -1150, spec.RAIL_BASE_Z, spec.PLATEN_BOTTOM_Z)
    fp_pad_r = _box_xyz(spec.FIXED_PLATEN_X0, spec.FIXED_PLATEN_X1, 1150, 2050, spec.RAIL_BASE_Z, spec.PLATEN_BOTTOM_Z)
    fp_pad_c = _box_xyz(spec.FIXED_PLATEN_X0 + 150, spec.FIXED_PLATEN_X1 - 150, -1150, 1150, spec.RAIL_BASE_Z, spec.PLATEN_BOTTOM_Z)
    fp_pedestals = fp_pad_l + fp_pad_r + fp_pad_c
    fp_pedestals.label = "fixed_platen_pedestal"
    fp_pedestals.material = mat_steel

    # -------------------------------------------------------------------------
    # 5. Hardened Precision Linear Guide Rails (Z = 1150 .. 1230 mm)
    # -------------------------------------------------------------------------
    # Outer ways for Moving Platen & Tail Platen (Y = +/- 1650 mm, width 360 mm)
    rail_top_z = 1230.0
    outer_rail_l = _box_xyz(600.0, 8950.0, -1650 - 180, -1650 + 180, spec.RAIL_BASE_Z, rail_top_z)
    outer_rail_r = _box_xyz(600.0, 8950.0, 1650 - 180, 1650 + 180, spec.RAIL_BASE_Z, rail_top_z)
    # Inner ways for Toggle Crosshead Saddle (Y = +/- 520 mm, width 220 mm)
    inner_rail_l = _box_xyz(4350.0, 6950.0, -520 - 110, -520 + 110, spec.RAIL_BASE_Z, rail_top_z)
    inner_rail_r = _box_xyz(4350.0, 6950.0, 520 - 110, 520 + 110, spec.RAIL_BASE_Z, rail_top_z)

    linear_rails = bd.Compound(
        children=[outer_rail_l, outer_rail_r, inner_rail_l, inner_rail_r],
        label="hardened_linear_rails",
    )
    linear_rails.material = mat_steel

    # -------------------------------------------------------------------------
    # 6. Heavy Crane-Lift / Jacking Lugs (Safety Yellow Accents on Bed Corners)
    # -------------------------------------------------------------------------
    lug_solids = []
    for x_lug in (-13100, -3200, -2400, 8800):
        for sy in (-1, 1):
            y_base = 1700 if x_lug < -2800 else 2280
            lug_y0 = sy * y_base
            lug_y1 = sy * (y_base + 140)
            lug = _box_xyz(x_lug - 110, x_lug + 110, min(lug_y0, lug_y1), max(lug_y0, lug_y1), 260, 540)
            lug_hole = (
                bd.Pos(x_lug, (lug_y0 + lug_y1) / 2.0, 400)
                * bd.Rot(0, 90, 0)
                * bd.Cylinder(55, 240)
            )
            lug_solids.append(lug - lug_hole)
    bed_lugs = bd.Compound(children=lug_solids, label="bed_jacking_lugs")
    bed_lugs.material = mat_yellow

    result = bd.Compound(
        children=[anchor_pads, clamp_bed, inj_bed, fp_pedestals, linear_rails, bed_lugs],
        label="bed_frame",
    )
    bb = result.bounding_box()
    assert abs(bb.min.Z - spec.FLOOR_Z) < 1e-3, f"Bed frame must sit at Z=0, got {bb.min.Z}"
    return result


if __name__ == "__main__":
    bed_frame()
