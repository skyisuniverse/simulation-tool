"""Stations 3 & 4: Gas-Box Propellant Plenum, FRC Fusion Chamber, Blanket & RMF Antennas.

Houses the Field-Reversed Configuration (FRC) D-He3 fusion plasma core:
- Forward hollow-walled Inconel-718 Gas-Box swirl propellant injection plenum
- Segmented tungsten-armored SiC first wall & hollow helium-cooled blanket jacket
- Dielectric SiC/quartz RF-transparent plasma waist (Z = 2,060..2,580 mm)
- 4x quadrature copper Rotating Magnetic Field (RMF) odd-parity saddle antennas
  with cylindrically contoured Al2O3 HV standoff insulators and coaxial RF risers.
"""

import build123d as bd
from bd_materials import glass, metals
from cad import model
from cad.build123d import materials

import spec


def _annular_sector(r_in: float, r_out: float, z_bot: float, z_top: float, ang_start_deg: float, ang_span_deg: float):
    """Create a clean solid annular sector via 2D XZ revolution around Z."""
    with bd.BuildPart() as bp:
        with bd.BuildSketch(bd.Plane.XZ):
            pts = [
                (r_in, z_bot),
                (r_out, z_bot),
                (r_out, z_top),
                (r_in, z_top),
            ]
            bd.Polygon(*pts, align=None)
        bd.revolve(axis=bd.Axis.Z, revolution_arc=ang_span_deg)
    return bd.Rot(0, 0, ang_start_deg) * bp.part


def _make_gas_box_plenum():
    """Hollow-walled Inconel-718 Gas-Box annular swirl propellant plenum (Z = 3,020..3,340)."""
    z0 = spec.Z_GASBOX_BOT
    z1 = spec.Z_GASBOX_TOP
    with bd.BuildPart() as bp:
        with bd.BuildSketch(bd.Plane.XZ):
            # Contoured outer pressure-vessel profile
            pts = [
                (spec.GASBOX_R_IN, z0),
                (spec.GASBOX_R_OUT - 35.0, z0),
                (spec.GASBOX_R_OUT, z0 + 35.0),
                (spec.GASBOX_R_OUT, z1 - 25.0),
                (spec.GASBOX_R_OUT - 15.0, z1),
                (spec.SPINE_R_OUT, z1),
                (spec.SPINE_R_OUT, z1 - 65.0),
                (spec.GASBOX_R_IN, z1 - 110.0),
            ]
            bd.Polygon(*pts, align=None)
            # Subtract internal annular swirl plenum cavity (24 mm Inconel pressure wall)
            cav_pts = [
                (spec.GASBOX_R_IN + 26.0, z0 + 24.0),
                (spec.GASBOX_R_OUT - 26.0, z0 + 24.0),
                (spec.GASBOX_R_OUT - 26.0, z1 - 26.0),
                (spec.GASBOX_R_IN + 26.0, z1 - 26.0),
            ]
            bd.Polygon(*cav_pts, align=None, mode=bd.Mode.SUBTRACT)
        bd.revolve(axis=bd.Axis.Z)

        # 12x radial propellant swirl-injector valve bosses around perimeter (R_max = 910 < 940)
        for idx in range(12):
            ang = idx * 30.0 + 15.0
            bx, by = spec.polar_xy(spec.GASBOX_R_OUT - 10.0, ang)
            with bd.Locations(bd.Pos(bx, by, (z0 + z1) / 2.0) * bd.Rot(0, 0, ang)):
                bd.Box(55.0, 68.0, 95.0)

    part = bp.part
    part.material = metals.stainless()
    part.color = spec.COLOR_INCONEL
    part.label = "gas_box_plenum"
    return part


def _make_first_wall_and_blanket():
    """Segmented tungsten-armored first wall & hollow ribbed helium energy-harvesting blankets."""
    parts = []

    # Upper & Lower First Wall Tungsten/SiC liners (leaving RF window open at Z = 2060..2580)
    for label, z0, z1 in (
        ("first_wall_upper", spec.Z_RF_WINDOW_TOP, spec.Z_CORE_TOP),
        ("first_wall_lower", spec.Z_CORE_BOT, spec.Z_RF_WINDOW_BOT),
    ):
        with bd.BuildPart() as bp:
            with bd.BuildSketch(bd.Plane.XZ):
                # 28 mm plasma-facing tungsten-SiC armor shell (R = 520..548) + backing ribs to R=580
                pts = [
                    (spec.FIRST_WALL_R_IN, z0),
                    (spec.FIRST_WALL_R_OUT, z0),
                    (spec.FIRST_WALL_R_OUT, z0 + 28.0),
                    (spec.FIRST_WALL_R_IN + 26.0, z0 + 28.0),
                    (spec.FIRST_WALL_R_IN + 26.0, z1 - 28.0),
                    (spec.FIRST_WALL_R_OUT, z1 - 28.0),
                    (spec.FIRST_WALL_R_OUT, z1),
                    (spec.FIRST_WALL_R_IN, z1),
                ]
                bd.Polygon(*pts, align=None)
            bd.revolve(axis=bd.Axis.Z)
        wall = bp.part
        wall.material = metals.tool_steel()
        wall.color = spec.COLOR_TUNGSTEN
        wall.label = label
        parts.append(wall)

    # Upper & Lower Hollow Helium-Cooled Energy-Harvesting Blankets with 24x external cooling ribs
    for label, z0, z1, header_z in (
        ("thermal_blanket_upper", spec.Z_RF_WINDOW_TOP, spec.Z_CORE_TOP, spec.Z_CORE_TOP - 45.0),
        ("thermal_blanket_lower", spec.Z_CORE_BOT, spec.Z_RF_WINDOW_BOT, spec.Z_CORE_BOT + 45.0),
    ):
        with bd.BuildPart() as bp:
            with bd.BuildSketch(bd.Plane.XZ):
                pts = [
                    (spec.BLANKET_R_IN, z0),
                    (spec.BLANKET_R_OUT, z0),
                    (spec.BLANKET_R_OUT, z1),
                    (spec.BLANKET_R_IN, z1),
                ]
                bd.Polygon(*pts, align=None)
                # Internal pressurized helium cooling-channel annulus (18 mm inner/outer jacket walls)
                cav = [
                    (spec.BLANKET_R_IN + 18.0, z0 + 22.0),
                    (spec.BLANKET_R_OUT - 18.0, z0 + 22.0),
                    (spec.BLANKET_R_OUT - 18.0, z1 - 22.0),
                    (spec.BLANKET_R_IN + 18.0, z1 - 22.0),
                ]
                bd.Polygon(*cav, align=None, mode=bd.Mode.SUBTRACT)
            bd.revolve(axis=bd.Axis.Z)

            # Toroidal helium collector header collar
            with bd.BuildSketch(bd.Plane.XZ):
                h_pts = [
                    (spec.BLANKET_R_OUT - 10.0, header_z - 32.0),
                    (spec.BLANKET_R_OUT + 50.0, header_z - 22.0),
                    (spec.BLANKET_R_OUT + 50.0, header_z + 22.0),
                    (spec.BLANKET_R_OUT - 10.0, header_z + 32.0),
                ]
                bd.Polygon(*h_pts, align=None)
            bd.revolve(axis=bd.Axis.Z)

            # 24x axial cooling-manifold fins along blanket exterior
            rib_h = (z1 - z0) - 85.0
            rib_z = (z0 + z1) / 2.0
            for idx in range(24):
                ang = idx * 15.0
                rx, ry = spec.polar_xy(spec.BLANKET_R_OUT + 10.0, ang)
                with bd.Locations(bd.Pos(rx, ry, rib_z) * bd.Rot(0, 0, ang)):
                    bd.Box(38.0, 20.0, rib_h)

        blanket = bp.part
        blanket.material = metals.stainless()
        blanket.color = spec.COLOR_TITANIUM_DARK
        blanket.label = label
        parts.append(blanket)

    return bd.Compound(children=parts, label="frc_vessel_and_blanket")


def _make_rf_window():
    """Dielectric SiC/Quartz RF-transparent waist (Z = 2,060..2,580) permitting RMF penetration."""
    z0 = spec.Z_RF_WINDOW_BOT
    z1 = spec.Z_RF_WINDOW_TOP
    with bd.BuildPart() as bp:
        with bd.BuildSketch(bd.Plane.XZ):
            # Contoured dielectric cylinder wall (55 mm vacuum-rated ceramic/quartz window)
            pts = [
                (spec.RF_WINDOW_R_IN, z0),
                (spec.RF_WINDOW_R_OUT, z0),
                (spec.RF_WINDOW_R_OUT, z0 + 35.0),
                (spec.RF_WINDOW_R_IN + 58.0, z0 + 35.0),
                (spec.RF_WINDOW_R_IN + 58.0, z1 - 35.0),
                (spec.RF_WINDOW_R_OUT, z1 - 35.0),
                (spec.RF_WINDOW_R_OUT, z1),
                (spec.RF_WINDOW_R_IN, z1),
            ]
            bd.Polygon(*pts, align=None)
        bd.revolve(axis=bd.Axis.Z)
    win = bp.part
    win.material = glass.borosilicate()
    win.material.pbr = win.material.pbr.override(transmission=0.72, roughness=0.12)
    win.color = spec.COLOR_RF_QUARTZ
    win.label = "rf_transparent_window"
    return win


def _make_rmf_antennas():
    """4x Quadrature copper RMF odd-parity saddle antennas + contoured Al2O3 HV insulators."""
    antennas = []
    insulators = []
    half_arc = 33.0
    bar_arc = 7.5
    bar_h = 56.0
    z_bot = spec.Z_RMF_BOT
    z_top = spec.Z_RMF_TOP
    r_in = spec.RMF_R_IN
    r_out = spec.RMF_R_OUT

    # Cylindrical clip envelope for zero-overlap curved mating of HV ceramic standoffs
    outer_clip = bd.Pos(0, 0, z_bot - 50.0) * bd.Cylinder(
        r_in,
        (z_top - z_bot) + 100.0,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    inner_clip = bd.Pos(0, 0, z_bot - 50.0) * bd.Cylinder(
        spec.BLANKET_R_OUT,
        (z_top - z_bot) + 100.0,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )

    for idx, ang in enumerate(spec.RMF_ANGLES_DEG, start=1):
        top_arc = _annular_sector(r_in, r_out, z_top - bar_h, z_top, ang - half_arc, 2.0 * half_arc)
        bot_arc = _annular_sector(r_in, r_out, z_bot, z_bot + bar_h, ang - half_arc, 2.0 * half_arc)
        left_bar = _annular_sector(
            r_in, r_out, z_bot + bar_h - 4.0, z_top - bar_h + 4.0, ang - half_arc, bar_arc
        )
        right_bar = _annular_sector(
            r_in,
            r_out,
            z_bot + bar_h - 4.0,
            z_top - bar_h + 4.0,
            ang + half_arc - bar_arc,
            bar_arc,
        )

        # Coaxial RF feed stem jogging cleanly into the R=916 mm gap between Gas-Box & Mirror Coil
        r_mid = (r_in + r_out) / 2.0
        r_feed = 916.0
        z_jog = 2925.0
        fx0, fy0 = spec.polar_xy(r_mid, ang)
        fx1, fy1 = spec.polar_xy(r_feed, ang)
        jx, jy = spec.polar_xy((r_mid + r_feed) / 2.0, ang)

        with bd.BuildPart() as bp_feed:
            with bd.Locations(bd.Pos(fx0, fy0, z_top - 10.0)):
                bd.Cylinder(17.0, z_jog - (z_top - 10.0) + 17.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
            with bd.Locations(bd.Pos(jx, jy, z_jog) * bd.Rot(0, 0, ang)):
                bd.Box(r_feed - r_mid + 34.0, 34.0, 34.0)
            with bd.Locations(bd.Pos(fx1, fy1, z_jog - 17.0)):
                bd.Cylinder(17.0, spec.Z_POWER_BOT_RING_BOT - (z_jog - 17.0), align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))

        saddle = top_arc + bot_arc + left_bar + right_bar + bp_feed.part
        assert saddle.solids(), f"RMF antenna {idx} empty"
        saddle.material = metals.copper()
        saddle.color = spec.COLOR_COPPER_HTS
        saddle.label = f"rmf_saddle_antenna_{idx}"
        antennas.append(saddle)

        # 4x cylindrically contoured Al2O3 HV standoff insulators per antenna (exact contact, zero overlap)
        for j, iz in enumerate((z_bot + 28.0, z_top - 28.0), start=1):
            for k, side in enumerate((-18.0, 18.0), start=1):
                ins_ang = ang + side
                ix, iy = spec.polar_xy((spec.BLANKET_R_OUT + r_in) / 2.0, ins_ang)
                span = (r_in - spec.BLANKET_R_OUT) + 16.0
                with bd.BuildPart() as bp_ins:
                    with bd.Locations(bd.Pos(ix, iy, iz) * bd.Rot(0, 0, ins_ang)):
                        bd.Box(span, 28.0, 28.0)
                ins = (bp_ins.part & outer_clip) - inner_clip
                assert ins.solids(), f"RMF insulator {idx}_{j}_{k} empty"
                ins.material = materials.ceramic("white")
                ins.color = spec.COLOR_CERAMIC
                ins.label = f"rmf_insulator_{idx}_{j}_{k}"
                insulators.append(ins)

    return bd.Compound(
        children=[
            bd.Compound(children=antennas, label="rmf_saddle_coils"),
            bd.Compound(children=insulators, label="rmf_hv_insulators"),
        ],
        label="rmf_antenna_system",
    )


@model
def fusion_chamber():
    """Complete Station 3-4 FRC Fusion Chamber, Gas-Box, Blanket & RMF Antenna Assembly."""
    gas_box = _make_gas_box_plenum()
    vessel = _make_first_wall_and_blanket()
    window = _make_rf_window()
    rmf = _make_rmf_antennas()

    assy = bd.Compound(
        children=[gas_box, vessel, window, rmf],
        label="fusion_chamber",
    )
    bb = assy.bounding_box()
    assert abs(bb.max.Z - spec.Z_GASBOX_TOP) < 1e-3, bb
    assert abs(bb.min.Z - spec.Z_CORE_BOT) < 1e-3, bb
    return assy


if __name__ == "__main__":
    fusion_chamber()
