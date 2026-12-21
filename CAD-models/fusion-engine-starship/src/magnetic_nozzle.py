"""Stations 1 & 2: Aft Nozzle Structural Ring, Expanding HTS Magnetic Nozzle & M-TVC Coils.

Builds the open-frame space-rated magnetic nozzle (Z = 0..1,660 mm):
- Heavy Ti-6Al-4V Aft Nozzle Structural Ring (Z = 1,260..1,360 mm) with rounded radiator clevises
- 3x Hollow-Cryostat Expanding REBCO HTS Magnetic Nozzle Coils (N1, N2, N3) with internal windings
- 6x Swept Titanium Aero-Truss Legs + Triangulated V-Bracing seated cleanly onto N2 & M-TVC nodes
- Converging-Diverging Carbon-Carbon Radiative Throat & Bell Liner with contoured Al2O3 standoffs
- 6x Hex-Phase Magnetic Thrust-Vector-Control (M-TVC) Trim Pods around N3 exit perimeter.
"""

import build123d as bd
from bd_materials import metals, plastics
from cad import model
from cad.build123d import materials

import spec


def _strut_between(p0: tuple[float, float, float], p1: tuple[float, float, float], radius: float):
    """Build a solid cylinder strictly from 3D point p0 to 3D point p1."""
    v0 = bd.Vector(*p0)
    v1 = bd.Vector(*p1)
    dv = v1 - v0
    length = dv.length
    plane = bd.Plane(origin=v0, z_dir=dv.normalized())
    with bd.BuildPart() as bp:
        with bd.BuildSketch(plane):
            bd.Circle(radius)
        bd.extrude(amount=length)
    return bp.part


def _make_aft_nozzle_ring():
    """Machined Ti-6Al-4V Aft Nozzle Structural Ring with rounded twin-ear radiator clevises."""
    z0 = spec.Z_NOZZLE_RING_BOT      # 1,260 mm
    z1 = spec.Z_NOZZLE_RING_TOP      # 1,360 mm
    h = z1 - z0
    z_mid = (z0 + z1) / 2.0

    with bd.BuildPart() as bp:
        # Primary structural ring (hollowed weight-relief U-channel cross-section on underside)
        with bd.BuildSketch(bd.Plane.XZ):
            pts = [
                (spec.NOZZLE_RING_R_IN, z0),
                (spec.NOZZLE_RING_R_OUT, z0),
                (spec.NOZZLE_RING_R_OUT, z1),
                (spec.NOZZLE_RING_R_IN, z1),
            ]
            bd.Polygon(*pts, align=None)
        bd.revolve(axis=bd.Axis.Z)

        # 6x thickened socket bosses at the primary column / nozzle leg stations
        for ang in spec.COLUMN_ANGLES_DEG:
            cx, cy = spec.polar_xy(spec.COLUMN_PITCH_R, ang)
            with bd.Locations(bd.Pos(cx, cy, z0)):
                bd.Cylinder(
                    spec.COLUMN_OD / 2.0 + 42.0,
                    h,
                    align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
                )

        # 3x Twin-Ear Rounded Aerospace Radiator Hinge Clevises at 0, 120, 240 deg
        # Rounded eye radius 46 mm centered at (R=1750, Z=1310) guarantees >24 mm rotational clearance
        clevis_r_start = spec.NOZZLE_RING_R_OUT - 20.0
        clevis_rect_end = spec.RADIATOR_HINGE_R
        clevis_len = clevis_rect_end - clevis_r_start
        clevis_r_mid = (clevis_r_start + clevis_rect_end) / 2.0
        for ang in spec.RADIATOR_ANGLES_DEG:
            for ear_y in (-115.0, 115.0):
                with bd.Locations(bd.Rot(0, 0, ang) * bd.Pos(clevis_r_mid, ear_y, z_mid)):
                    bd.Box(clevis_len, 44.0, 92.0)
                with bd.Locations(
                    bd.Rot(0, 0, ang)
                    * bd.Pos(spec.RADIATOR_HINGE_R, ear_y, spec.RADIATOR_HINGE_Z)
                    * bd.Rot(90, 0, 0)
                ):
                    bd.Cylinder(46.0, 44.0)
            # Subtract horizontal hinge pin bore along tangential Y-local at R = RADIATOR_HINGE_R
            with bd.Locations(
                bd.Rot(0, 0, ang)
                * bd.Pos(spec.RADIATOR_HINGE_R, 0, spec.RADIATOR_HINGE_Z)
                * bd.Rot(90, 0, 0)
            ):
                bd.Cylinder(22.0, 320.0, mode=bd.Mode.SUBTRACT)

    part = bp.part
    part.material = metals.titanium()
    part.color = spec.COLOR_TITANIUM
    part.label = "aft_nozzle_structural_ring"
    return part


def _make_swept_leg_cutter(extra_r: float = 0.6):
    """Oversized swept leg cylinders used to carve zero-overlap saddle bores in nozzle coils."""
    cutters = []
    for ang in spec.COLUMN_ANGLES_DEG:
        r_top = spec.nozzle_strut_r_at_z(spec.NOZZLE_STRUT_TOP_Z + 40.0)
        r_bot = spec.nozzle_strut_r_at_z(spec.NOZZLE_STRUT_BOT_Z - 90.0)
        p0 = (*spec.polar_xy(r_top, ang), spec.NOZZLE_STRUT_TOP_Z + 40.0)
        p1 = (*spec.polar_xy(r_bot, ang), spec.NOZZLE_STRUT_BOT_Z - 90.0)
        cutters.append(_strut_between(p0, p1, spec.NOZZLE_STRUT_OD / 2.0 + extra_r))
    return cutters


def _make_nozzle_coils(leg_cutters):
    """3x Hollow-Cryostat Expanding REBCO HTS Magnetic Nozzle Coils (N1, N2, N3)."""
    coils = []
    case_solids = []
    chamf = 16.0
    groove_depth = 28.0
    band_half_h = 26.0
    groove_half_h = band_half_h + 2.0
    wall = 20.0

    for name, z_bot, z_top, r_in, r_out in spec.NOZZLE_COILS:
        z_mid = (z_bot + z_top) / 2.0
        h = z_top - z_bot
        leg_r = spec.nozzle_strut_r_at_z(z_mid)

        with bd.BuildPart() as bp_case:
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
                # Hollow vacuum-jacket cryostat cavity
                cav = [
                    (r_in + wall, z_bot + wall),
                    (r_out - groove_depth - wall, z_bot + wall),
                    (r_out - groove_depth - wall, z_top - wall),
                    (r_in + wall, z_top - wall),
                ]
                bd.Polygon(*cav, align=None, mode=bd.Mode.SUBTRACT)
            bd.revolve(axis=bd.Axis.Z)

            # 6x radial clamp arms reaching outward to wrap around the swept nozzle aero-truss legs
            arm_h = h * 0.56
            arm_inner = r_out - 28.0
            arm_outer = leg_r + spec.NOZZLE_STRUT_OD / 2.0 + 34.0
            arm_span = arm_outer - arm_inner
            arm_r_mid = (arm_inner + arm_outer) / 2.0
            for ang in spec.COLUMN_ANGLES_DEG:
                with bd.Locations(bd.Rot(0, 0, ang) * bd.Pos(arm_r_mid, 0, z_mid)):
                    bd.Box(arm_span, 118.0, arm_h)

        # Carve exact zero-overlap saddle bores along the angled leg axes
        case_part = bp_case.part - leg_cutters
        assert case_part.solids(), f"{name} case empty after cutter"
        case_part.material = metals.titanium()
        case_part.color = spec.COLOR_TITANIUM
        case_part.label = f"{name}_cryostat"
        case_solids.append(case_part)

        # Internal REBCO superconducting coil winding ring seated inside cryostat vacuum cavity
        with bd.BuildPart() as bp_w:
            with bd.BuildSketch(bd.Plane.XZ):
                w_pts = [
                    (r_in + wall + 12.0, z_bot + wall + 12.0),
                    (r_out - groove_depth - wall - 12.0, z_bot + wall + 12.0),
                    (r_out - groove_depth - wall - 12.0, z_top - wall - 12.0),
                    (r_in + wall + 12.0, z_top - wall - 12.0),
                ]
                bd.Polygon(*w_pts, align=None)
            bd.revolve(axis=bd.Axis.Z)
        winding = bp_w.part
        winding.material = metals.copper()
        winding.color = spec.COLOR_COPPER_HTS
        winding.label = f"{name}_rebco_winding"

        # 6x copper REBCO quench-protection arc bands centered in the open bays between legs
        bands = []
        arc_span = 38.0 if name == "nozzle_coil_n3" else 44.0
        for seg_i, mid_ang in enumerate(spec.MTVC_ANGLES_DEG, start=1):
            with bd.BuildPart() as bp_seg:
                with bd.BuildSketch(bd.Plane.XZ):
                    b_pts = [
                        (r_out - groove_depth + 1.5, z_mid - band_half_h),
                        (r_out - 1.0, z_mid - band_half_h),
                        (r_out - 1.0, z_mid + band_half_h),
                        (r_out - groove_depth + 1.5, z_mid + band_half_h),
                    ]
                    bd.Polygon(*b_pts, align=None)
                bd.revolve(axis=bd.Axis.Z, revolution_arc=arc_span)
            seg = bd.Rot(0, 0, mid_ang - arc_span / 2.0) * bp_seg.part
            seg.material = metals.copper()
            seg.color = spec.COLOR_COPPER_HTS
            seg.label = f"{name}_hts_bus_{seg_i}"
            bands.append(seg)

        coils.append(bd.Compound(children=[case_part, winding, *bands], label=name))

    return bd.Compound(children=coils, label="magnetic_nozzle_coils"), case_solids


def _make_mtvc_trim_coils():
    """6x Hex-Phase Magnetic Thrust-Vector-Control (M-TVC) Trim Pods around N3 exit ring."""
    pods = []
    housings = []
    z_c = spec.MTVC_Z_CENTER            # 90 mm
    r_n3_out = spec.NOZZLE_COILS[2][4]  # 1,960 mm

    n3_cyl = bd.Pos(0, 0, -20.0) * bd.Cylinder(
        r_n3_out + 0.5,
        400.0,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )

    for idx, ang in enumerate(spec.MTVC_ANGLES_DEG, start=1):
        with bd.BuildPart() as bp_frame:
            with bd.Locations(bd.Rot(0, 0, ang) * bd.Pos(r_n3_out + 60.0, 0, z_c)):
                bd.Box(120.0, 320.0, 148.0)
            with bd.Locations(bd.Rot(0, 0, ang) * bd.Pos(r_n3_out + 98.0, 0, z_c)):
                bd.Box(55.0, 240.0, 92.0, mode=bd.Mode.SUBTRACT)
            # Upper structural clevis boss rising cleanly to Z = 198 mm (exact seat for lower V-brace)
            with bd.Locations(bd.Rot(0, 0, ang) * bd.Pos(r_n3_out + 35.0, 0, z_c + 74.0)):
                bd.Cylinder(28.0, 34.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))

        frame = bp_frame.part - n3_cyl
        assert frame.solids(), f"MTVC frame {idx} empty"
        frame.material = metals.titanium()
        frame.color = spec.COLOR_TITANIUM_DARK
        frame.label = f"mtvc_pod_housing_{idx}"
        housings.append(frame)

        with bd.BuildPart() as bp_core:
            with bd.Locations(bd.Rot(0, 0, ang) * bd.Pos(r_n3_out + 98.0, 0, z_c)):
                bd.Box(46.0, 232.0, 84.0)
        core = bp_core.part
        core.material = metals.copper()
        core.color = spec.COLOR_COPPER_HTS
        core.label = f"mtvc_coil_winding_{idx}"

        pods.append(bd.Compound(children=[frame, core], label=f"mtvc_trim_pod_{idx}"))

    return bd.Compound(children=pods, label="mtvc_trim_array"), housings


def _make_nozzle_truss_frame(leg_cutters, coil_solids, mtvc_housings):
    """6x Swept Titanium Aero-Truss Legs + Triangulated V-Braces seated cleanly on N2 & M-TVC."""
    legs = []
    top_trim = bd.Pos(0, 0, spec.NOZZLE_STRUT_TOP_Z) * bd.Box(
        6000.0, 6000.0, 300.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    bot_trim = bd.Pos(0, 0, 0.0) * bd.Box(
        6000.0, 6000.0, 300.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MAX)
    )

    for idx, ang in enumerate(spec.COLUMN_ANGLES_DEG, start=1):
        r_ext_top = spec.nozzle_strut_r_at_z(spec.NOZZLE_STRUT_TOP_Z + 35.0)
        r_ext_bot = spec.nozzle_strut_r_at_z(20.0)
        p_top = (*spec.polar_xy(r_ext_top, ang), spec.NOZZLE_STRUT_TOP_Z + 35.0)
        p_bot = (*spec.polar_xy(r_ext_bot, ang), 20.0)
        leg = _strut_between(p_top, p_bot, spec.NOZZLE_STRUT_OD / 2.0)

        # Lower end-cap shoe height 34 mm (strictly below N3 clamp arm bottom at Z = 39.6 mm!)
        lx, ly = spec.polar_xy(spec.NOZZLE_STRUT_BOT_R, ang)
        shoe = bd.Pos(lx, ly, 0.0) * bd.Cylinder(
            spec.NOZZLE_STRUT_OD / 2.0 + 18.0,
            34.0,
            align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
        )
        leg = (leg + shoe) - [top_trim, bot_trim]
        assert leg.solids(), f"Nozzle leg {idx} empty"
        leg.material = metals.titanium()
        leg.color = spec.COLOR_TITANIUM_DARK
        leg.label = f"nozzle_truss_leg_{idx}"
        legs.append(leg)

    # Diagonal triangulated V-braces seated cleanly onto N2 top face (Z = 600) and M-TVC boss (Z = 198)
    braces = []
    z_b1_top, z_b1_bot = 855.0, 628.0
    r_b1_top = spec.nozzle_strut_r_at_z(z_b1_top)
    r_b1_apex = 1560.0   # Directly centered over Coil N2 top flat face (R = 1,380..1,640)!

    z_b2_top, z_b2_bot = 405.0, 222.0
    r_b2_top = spec.nozzle_strut_r_at_z(z_b2_top)
    r_b2_apex = 1995.0   # Directly centered over M-TVC upper boss (R = 1,995, Z = 198)!

    n2_cut = coil_solids[1]
    for idx, mid_ang in enumerate(spec.MTVC_ANGLES_DEG, start=1):
        ang_l = mid_ang - 30.0
        ang_r = mid_ang + 30.0

        # Upper bay V-chevron with vertical clevis post seated dead-flush on Coil N2 top (Z = 600)
        p_apex1 = (*spec.polar_xy(r_b1_apex, mid_ang), z_b1_bot)
        p_l1 = (*spec.polar_xy(r_b1_top, ang_l), z_b1_top)
        p_r1 = (*spec.polar_xy(r_b1_top, ang_r), z_b1_top)
        ax1, ay1 = spec.polar_xy(r_b1_apex, mid_ang)
        post1 = bd.Pos(ax1, ay1, 600.0) * bd.Cylinder(
            26.0,
            z_b1_bot - 600.0,
            align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
        )
        chev1 = (
            _strut_between(p_l1, p_apex1, 22.0)
            + _strut_between(p_r1, p_apex1, 22.0)
            + bd.Pos(*p_apex1) * bd.Sphere(32.0)
            + post1
        ) - [*leg_cutters, n2_cut]
        assert chev1.solids(), f"Upper chevron {idx} empty"
        chev1.material = metals.titanium()
        chev1.color = spec.COLOR_TITANIUM
        chev1.label = f"nozzle_v_brace_upper_{idx}"
        braces.append(chev1)

        # Lower bay V-chevron with vertical saddle neck seated dead-flush on M-TVC boss (Z = 198)
        p_apex2 = (*spec.polar_xy(r_b2_apex, mid_ang), z_b2_bot)
        p_l2 = (*spec.polar_xy(r_b2_top, ang_l), z_b2_top)
        p_r2 = (*spec.polar_xy(r_b2_top, ang_r), z_b2_top)
        ax2, ay2 = spec.polar_xy(r_b2_apex, mid_ang)
        post2 = bd.Pos(ax2, ay2, 198.0) * bd.Cylinder(
            26.0,
            z_b2_bot - 198.0,
            align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
        )
        chev2 = (
            _strut_between(p_l2, p_apex2, 24.0)
            + _strut_between(p_r2, p_apex2, 24.0)
            + bd.Pos(*p_apex2) * bd.Sphere(34.0)
            + post2
        ) - [*leg_cutters, mtvc_housings[idx - 1]]
        assert chev2.solids(), f"Lower chevron {idx} empty"
        chev2.material = metals.titanium()
        chev2.color = spec.COLOR_TITANIUM
        chev2.label = f"nozzle_v_brace_lower_{idx}"
        braces.append(chev2)

    return bd.Compound(
        children=[
            bd.Compound(children=legs, label="nozzle_primary_legs"),
            bd.Compound(children=braces, label="nozzle_v_bracing"),
        ],
        label="nozzle_aero_truss",
    )


def _make_cc_radiation_bell():
    """Smooth Carbon-Carbon converging-diverging radiative throat & inner nozzle baffle liner."""
    w = spec.LINER_WALL
    inner_pts = [
        (spec.LINER_R_TOP, spec.Z_LINER_TOP),
        (465.0, 1580.0),
        (spec.LINER_R_THROAT, spec.Z_LINER_THROAT),
        (485.0, 1380.0),
        (615.0, 1180.0),
        (785.0, 900.0),
        (spec.LINER_R_BOT, spec.Z_LINER_BOT),
    ]
    outer_pts = [(r + w, z) for r, z in reversed(inner_pts)]

    with bd.BuildPart() as bp:
        with bd.BuildSketch(bd.Plane.XZ):
            with bd.BuildLine():
                bd.Spline(inner_pts)
                bd.Line(inner_pts[-1], outer_pts[0])
                bd.Spline(outer_pts)
                bd.Line(outer_pts[-1], inner_pts[0])
            bd.make_face()
        bd.revolve(axis=bd.Axis.Z)

        # 3x external C-C stiffening hoop rings along bell exterior
        for rz, rr in ((1310.0, 565.0), (960.0, 770.0), (595.0, 985.0)):
            with bd.BuildSketch(bd.Plane.XZ):
                h_pts = [
                    (rr, rz - 18.0),
                    (rr + 36.0, rz - 14.0),
                    (rr + 36.0, rz + 14.0),
                    (rr, rz + 18.0),
                ]
                bd.Polygon(*h_pts, align=None)
            bd.revolve(axis=bd.Axis.Z)

    bell = bp.part
    bell.material = plastics.cfrp()
    bell.color = spec.COLOR_CARBON_CARBON
    bell.label = "cc_radiation_bell_liner"

    # 6x cylindrically contoured Al2O3 thermal-isolator struts (exact contact on R = 1,220 ring bore!)
    supports = []
    r_start = 601.0
    r_end = spec.NOZZLE_RING_R_IN
    span = (r_end - r_start) + 20.0
    r_mid = (r_start + r_end) / 2.0
    ring_bore_clip = bd.Pos(0, 0, 1250.0) * bd.Cylinder(
        r_end,
        120.0,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    bell_hoop_clip = bd.Pos(0, 0, 1250.0) * bd.Cylinder(
        r_start,
        120.0,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )

    for idx, ang in enumerate(spec.COLUMN_ANGLES_DEG, start=1):
        with bd.BuildPart() as bp_sup:
            with bd.Locations(bd.Rot(0, 0, ang) * bd.Pos(r_mid, 0, 1310.0)):
                bd.Box(span, 38.0, 38.0)
        sup = (bp_sup.part & ring_bore_clip) - bell_hoop_clip
        assert sup.solids(), f"Bell isolator {idx} empty"
        sup.material = materials.ceramic("white")
        sup.color = spec.COLOR_CERAMIC
        sup.label = f"bell_thermal_isolator_{idx}"
        supports.append(sup)

    return bd.Compound(children=[bell, *supports], label="radiation_bell_assembly")


@model
def magnetic_nozzle():
    """Complete Stations 1-2 Expanding Magnetic Nozzle, Aero-Truss, C-C Bell & M-TVC Array."""
    ring = _make_aft_nozzle_ring()
    leg_cutters = _make_swept_leg_cutter(extra_r=0.6)
    coils, coil_solids = _make_nozzle_coils(leg_cutters)
    mtvc, mtvc_housings = _make_mtvc_trim_coils()
    truss = _make_nozzle_truss_frame(leg_cutters, coil_solids, mtvc_housings)
    bell = _make_cc_radiation_bell()

    assy = bd.Compound(
        children=[ring, coils, truss, bell, mtvc],
        label="magnetic_nozzle",
    )
    bb = assy.bounding_box()
    assert abs(bb.min.Z - 0.0) < 1e-3, bb
    assert abs(bb.max.Z - spec.Z_LINER_TOP) < 1e-3, bb
    return assy


if __name__ == "__main__":
    magnetic_nozzle()
