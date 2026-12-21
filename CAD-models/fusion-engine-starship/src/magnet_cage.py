"""HTS REBCO Confinement Magnet Stack, 6x Axial Load Columns & 20 K Cryo Bus Lines.

Builds the hollow-cryostat superconducting magnetic confinement architecture:
- 1x Forward 14 T Magnetic Mirror Plug Coil (M0, Z = 2,980..3,280 mm)
- 4x Central 7 T FRC Confinement Solenoids (C1-C4, Z = 1,780..2,860 mm)
- 1x Aft 12 T Magnetic Nozzle Throat Mirror Coil (M1, Z = 1,360..1,640 mm)
- 6x Continuous Hollow Ti-6Al-4V Axial Thrust Load Columns (Z = 1,360..4,700 mm)
- 3x Vertical 20 K Supercritical-He Cryo Manifolds with contoured coil tap jumpers.
"""

import build123d as bd
from bd_materials import metals
from cad import model

import spec


def _make_hts_solenoid(
    label: str,
    z_bot: float,
    z_top: float,
    r_in: float,
    r_out: float,
    band_half_h: float = 34.0,
):
    """Build a hollow-wall Ti-6Al-4V HTS cryostat + internal REBCO coil pack + outer copper bus bands."""
    h = z_top - z_bot
    z_mid = (z_bot + z_top) / 2.0
    chamf = 18.0
    groove_depth = 30.0
    groove_half_h = band_half_h + 2.0
    wall = 22.0

    with bd.BuildPart() as bp_case:
        # Hollow chamfered Ti-6Al-4V vacuum cryostat jacket (22 mm aerospace cryo wall)
        with bd.BuildSketch(bd.Plane.XZ):
            pts = [
                (r_in + chamf, z_bot),
                (r_out - chamf, z_bot),
                (r_out, z_bot + chamf),
                (r_out, z_mid - groove_half_h),
                (r_out - groove_depth, z_mid - groove_half_h),
                (r_out - groove_depth, z_mid + groove_half_h),
                (r_out, z_mid + groove_half_h),
                (r_out, z_top - chamf),
                (r_out - chamf, z_top),
                (r_in + chamf, z_top),
                (r_in, z_top - chamf),
                (r_in, z_bot + chamf),
            ]
            bd.Polygon(*pts, align=None)
            # Internal vacuum-insulated MLI & superconducting coil bay cavity
            cav_r_in = r_in + wall
            cav_r_out = r_out - groove_depth - wall
            cav_z0 = z_bot + wall
            cav_z1 = z_top - wall
            if cav_r_out > cav_r_in + 20.0 and cav_z1 > cav_z0 + 20.0:
                cav = [
                    (cav_r_in, cav_z0),
                    (cav_r_out, cav_z0),
                    (cav_r_out, cav_z1),
                    (cav_r_in, cav_z1),
                ]
                bd.Polygon(*cav, align=None, mode=bd.Mode.SUBTRACT)
        bd.revolve(axis=bd.Axis.Z)

        # 6x radial structural titanium clamp arms extending out to embrace the 6 axial load columns
        arm_h = min(h * 0.52, 110.0)
        arm_span = spec.COLUMN_PITCH_R - (r_out - 30.0)
        arm_r_mid = (r_out - 30.0 + spec.COLUMN_PITCH_R) / 2.0
        for ang in spec.COLUMN_ANGLES_DEG:
            cx, cy = spec.polar_xy(spec.COLUMN_PITCH_R, ang)
            with bd.Locations(bd.Rot(0, 0, ang) * bd.Pos(arm_r_mid, 0, z_mid)):
                bd.Box(arm_span, 112.0, arm_h)
            with bd.Locations(bd.Pos(cx, cy, z_mid)):
                bd.Cylinder(spec.COLUMN_OD / 2.0 + 36.0, arm_h)

        # Subtract precision column bores (OD + 1.0 mm clearance) so continuous columns clear cleanly
        for ang in spec.COLUMN_ANGLES_DEG:
            cx, cy = spec.polar_xy(spec.COLUMN_PITCH_R, ang)
            with bd.Locations(bd.Pos(cx, cy, z_mid)):
                bd.Cylinder(spec.COLUMN_OD / 2.0 + 0.5, arm_h + 20.0, mode=bd.Mode.SUBTRACT)

    case_part = bp_case.part
    case_part.material = metals.titanium()
    case_part.color = spec.COLOR_TITANIUM
    case_part.label = f"{label}_cryostat"

    # Internal compact REBCO HTS superconducting pancake winding core (10 mm vacuum gap inside cryostat!)
    core_r_in = r_in + wall + 12.0
    core_r_out = min(r_out - groove_depth - wall - 12.0, core_r_in + 95.0)
    core_z0 = z_bot + wall + 12.0
    core_z1 = z_top - wall - 12.0
    with bd.BuildPart() as bp_winding:
        with bd.BuildSketch(bd.Plane.XZ):
            w_pts = [
                (core_r_in, core_z0),
                (core_r_out, core_z0),
                (core_r_out, core_z1),
                (core_r_in, core_z1),
            ]
            bd.Polygon(*w_pts, align=None)
        bd.revolve(axis=bd.Axis.Z)
    winding_part = bp_winding.part
    winding_part.material = metals.copper()
    winding_part.color = spec.COLOR_COPPER_HTS
    winding_part.label = f"{label}_rebco_winding"

    # Recessed REBCO Copper Quench-Protection & Current Bus Band (6 segments between clamp arms)
    band_segs = []
    for seg_i, mid_ang in enumerate((0.0, 60.0, 120.0, 180.0, 240.0, 300.0), start=1):
        with bd.BuildPart() as bp_seg:
            with bd.BuildSketch(bd.Plane.XZ):
                b_pts = [
                    (r_out - groove_depth + 1.5, z_mid - band_half_h),
                    (r_out - 1.0, z_mid - band_half_h),
                    (r_out - 1.0, z_mid + band_half_h),
                    (r_out - groove_depth + 1.5, z_mid + band_half_h),
                ]
                bd.Polygon(*b_pts, align=None)
            bd.revolve(axis=bd.Axis.Z, revolution_arc=44.0)
        seg = bd.Rot(0, 0, mid_ang - 22.0) * bp_seg.part
        seg.material = metals.copper()
        seg.color = spec.COLOR_COPPER_HTS
        seg.label = f"{label}_hts_bus_{seg_i}"
        band_segs.append(seg)

    return bd.Compound(children=[case_part, winding_part, *band_segs], label=label)


def _make_axial_load_columns():
    """6x continuous hollow Ti-6Al-4V axial load columns (Z = 1,360..4,700 mm)."""
    z0 = spec.COLUMN_Z_BOT
    z1 = spec.COLUMN_Z_TOP
    h = z1 - z0
    r_out = spec.COLUMN_OD / 2.0
    r_in = r_out - spec.COLUMN_WALL
    cols = []

    for idx, ang in enumerate(spec.COLUMN_ANGLES_DEG, start=1):
        cx, cy = spec.polar_xy(spec.COLUMN_PITCH_R, ang)
        with bd.BuildPart() as bp:
            with bd.Locations(bd.Pos(cx, cy, z0)):
                bd.Cylinder(r_out, h, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
                bd.Cylinder(r_out + 24.0, 36.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
            with bd.Locations(bd.Pos(cx, cy, z1 - 36.0)):
                bd.Cylinder(r_out + 24.0, 36.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
            with bd.Locations(bd.Pos(cx, cy, z0)):
                bd.Cylinder(
                    r_in,
                    h + 10.0,
                    align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
                    mode=bd.Mode.SUBTRACT,
                )

        col = bp.part
        col.material = metals.titanium()
        col.color = spec.COLOR_TITANIUM_DARK
        col.label = f"axial_load_column_{idx}"
        cols.append(col)

    return bd.Compound(children=cols, label="axial_load_columns")


def _make_cryo_he_buses():
    """3x vertical 20 K supercritical-He cryo bus manifolds with radial coil tap jumpers."""
    z0 = spec.Z_NOZZLE_RING_TOP      # 1,360 mm
    z1 = spec.Z_POWER_BOT_RING_BOT   # 3,340 mm
    h = z1 - z0
    r_bus = spec.CRYO_BUS_R          # 1,425 mm (20 mm radial clearance outside R=1,360 mirror coils)
    r_pipe = spec.CRYO_BUS_OD / 2.0

    # Coil stations to feed: (z_mid, coil_r_out, tap_z_offset)
    coil_taps = [
        ((spec.Z_MIRROR_FWD_BOT + spec.Z_MIRROR_FWD_TOP) / 2.0, spec.MIRROR_FWD_R_OUT, 86.0),
        *((zc, spec.CONFINEMENT_COIL_R_OUT, 56.0) for zc in spec.CONFINEMENT_COIL_Z_CENTERS),
        ((spec.Z_MIRROR_AFT_BOT + spec.Z_MIRROR_AFT_TOP) / 2.0, spec.MIRROR_AFT_R_OUT, 82.0),
    ]

    buses = []
    for idx, ang in enumerate(spec.CRYO_BUS_ANGLES_DEG, start=1):
        bx, by = spec.polar_xy(r_bus, ang)
        with bd.BuildPart() as bp:
            # Main vertical cryo manifold pipe + top/bottom bulkhead flanges
            with bd.Locations(bd.Pos(bx, by, z0)):
                bd.Cylinder(r_pipe, h, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
                bd.Cylinder(r_pipe + 16.0, 26.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
            with bd.Locations(bd.Pos(bx, by, z1 - 26.0)):
                bd.Cylinder(r_pipe + 16.0, 26.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))

            # Radial cryo tap jumpers terminating cleanly tangent to each coil outer wall (zero overlap)
            for zc, coil_r, dz in coil_taps:
                tap_z = zc + dz
                # Start strictly at R = coil_r + 0.5 so flat tip never intersects curved coil OD
                r_start = coil_r + 0.5
                span = r_bus - r_start
                mid_r = (r_bus + r_start) / 2.0
                tx, ty = spec.polar_xy(mid_r, ang)
                with bd.Locations(bd.Pos(tx, ty, tap_z) * bd.Rot(0, 0, ang)):
                    bd.Box(span, 28.0, 28.0)

        bus = bp.part
        bus.material = metals.stainless()
        bus.color = spec.COLOR_STAINLESS
        bus.label = f"cryo_he_bus_{idx}"
        buses.append(bus)

    return bd.Compound(children=buses, label="cryo_he_distribution")


@model
def magnet_cage():
    """Complete HTS REBCO Solenoid Stack, Axial Load Columns & 20 K Cryo Bus Assembly."""
    mirror_fwd = _make_hts_solenoid(
        "mirror_coil_fwd",
        spec.Z_MIRROR_FWD_BOT,
        spec.Z_MIRROR_FWD_TOP,
        spec.MIRROR_FWD_R_IN,
        spec.MIRROR_FWD_R_OUT,
        band_half_h=48.0,
    )
    confinement_coils = [
        _make_hts_solenoid(
            f"confinement_coil_{i}",
            zc - spec.CONFINEMENT_COIL_H / 2.0,
            zc + spec.CONFINEMENT_COIL_H / 2.0,
            spec.CONFINEMENT_COIL_R_IN,
            spec.CONFINEMENT_COIL_R_OUT,
            band_half_h=30.0,
        )
        for i, zc in enumerate(spec.CONFINEMENT_COIL_Z_CENTERS, start=1)
    ]
    mirror_aft = _make_hts_solenoid(
        "mirror_coil_aft",
        spec.Z_MIRROR_AFT_BOT,
        spec.Z_MIRROR_AFT_TOP,
        spec.MIRROR_AFT_R_IN,
        spec.MIRROR_AFT_R_OUT,
        band_half_h=44.0,
    )
    columns = _make_axial_load_columns()
    cryo_buses = _make_cryo_he_buses()

    assy = bd.Compound(
        children=[
            mirror_fwd,
            bd.Compound(children=confinement_coils, label="confinement_solenoids"),
            mirror_aft,
            columns,
            cryo_buses,
        ],
        label="magnet_cage",
    )
    bb = assy.bounding_box()
    assert abs(bb.max.Z - spec.COLUMN_Z_TOP) < 1e-3, bb
    assert abs(bb.min.Z - spec.COLUMN_Z_BOT) < 1e-3, bb
    return assy


if __name__ == "__main__":
    magnet_cage()
