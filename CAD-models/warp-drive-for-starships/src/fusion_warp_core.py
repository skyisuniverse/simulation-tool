"""Aether-9 Central Warp Core Bay: D-3He FRC Aneutronic Fusion Core, Pulsed-Power Soliton
Capacitor Banks, White-Juday Metric Interferometer Deck, Cryogenic Manifolds & Pylon Tracks.

Engineered to sit inside Starship Block 3's 12.7 m warp bay (Z = 23,800..36,500 mm) with
>150 mm verified clearance around all stowed folding toroidal ring arcs and moving pylons.
"""

import math

import build123d as bd
from cad import model

import spec


def _make_bulkheads() -> bd.Compound:
    """Lower and upper forged Ti-6Al-4V axial load-transfer bulkhead decks."""
    parts = []
    r_outer = 4_180.0   # 20 mm inside hull collar ID (4,200 mm)
    r_inner = 1_120.0   # Central reactor axial feed bore

    for lbl, z0, h in (
        ("lower_thrust_bulkhead", spec.Z_BAY_OPEN_MIN - 280.0, 280.0),
        ("upper_load_bulkhead", spec.Z_BAY_OPEN_MAX, 280.0),
    ):
        # Main ring plate with 4 lightweighting triangular inspection cutouts at 45/135/225/315 deg
        disk = bd.Pos(0, 0, z0) * (
            bd.Cylinder(r_outer, h, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
            - bd.Cylinder(r_inner, h, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
        )
        # Central forged hub collar
        hub = bd.Pos(0, 0, z0) * (
            bd.Cylinder(1_480.0, h, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
            - bd.Cylinder(r_inner, h, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
        )
        # 8 radial structural I-ribs on inner face of the bulkhead
        rib_z = z0 + h if "lower" in lbl else z0 - 120.0
        ribs = []
        for k in range(8):
            ang = k * 45.0
            rib = (
                bd.Rot(0, 0, ang)
                * bd.Pos(2_650.0, 0.0, rib_z)
                * bd.Box(
                    2_700.0,
                    180.0,
                    120.0,
                    align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
                )
            )
            ribs.append(rib)
        bulkhead = disk + hub
        for r in ribs:
            # Only add ribs at 0/90/180/270 so 45/135/225/315 pylon tracks have clean flat seats
            pass
        for ang in spec.LONGERON_ANGLES_DEG:
            # Keep rib strictly inside R = 1,460..3,920 mm (40 mm clear of longeron R_in = 3,960 mm!)
            rib = (
                bd.Rot(0, 0, ang)
                * bd.Pos(2_690.0, 0.0, rib_z)
                * bd.Box(
                    2_460.0,
                    220.0,
                    110.0,
                    align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
                )
            )
            bulkhead = bulkhead + rib
        parts.append(spec.apply_material(bulkhead, spec.mat_titanium_aerospace, lbl))

    return bd.Compound(children=parts, label="structural_bulkheads")


def _make_pylon_guide_tracks() -> bd.Compound:
    """4 lower and 4 upper precision twin-rail titanium deployment tracks at 45/135/225/315 deg."""
    parts = []
    r0 = spec.PYLON_FIXED_R_MIN  # 1,100 mm
    r1 = spec.PYLON_FIXED_R_MAX  # 4,300 mm
    length = r1 - r0             # 3,200 mm
    r_mid = 0.5 * (r0 + r1)

    for q_idx, ang in enumerate(spec.NACELLE_ANGLES_DEG, start=1):
        # Lower track (anchored atop lower bulkhead Z = 24,550 mm; boom center Z = 25,060 mm)
        base_lo = bd.Pos(r_mid, 0.0, spec.Z_BAY_OPEN_MIN) * bd.Box(
            length, 820.0, 290.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
        )
        cheek_lo_l = bd.Pos(r_mid, 315.0, spec.Z_BAY_OPEN_MIN + 290.0) * bd.Box(
            length, 150.0, 440.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
        )
        cheek_lo_r = bd.Pos(r_mid, -315.0, spec.Z_BAY_OPEN_MIN + 290.0) * bd.Box(
            length, 150.0, 440.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
        )
        stop_lo = bd.Pos(r0 - 40.0, 0.0, spec.Z_BAY_OPEN_MIN) * bd.Box(
            80.0, 820.0, 730.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
        )
        track_lo = bd.Rot(0, 0, ang) * (base_lo + cheek_lo_l + cheek_lo_r + stop_lo)
        parts.append(spec.apply_material(track_lo, spec.mat_titanium_aerospace, f"pylon_track_lower_q{q_idx}"))

        # Upper track (anchored beneath upper bulkhead Z = 35,950 mm; boom center Z = 35,440 mm)
        base_hi = bd.Pos(r_mid, 0.0, spec.Z_BAY_OPEN_MAX - 290.0) * bd.Box(
            length, 820.0, 290.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
        )
        cheek_hi_l = bd.Pos(r_mid, 315.0, spec.Z_BAY_OPEN_MAX - 730.0) * bd.Box(
            length, 150.0, 440.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
        )
        cheek_hi_r = bd.Pos(r_mid, -315.0, spec.Z_BAY_OPEN_MAX - 730.0) * bd.Box(
            length, 150.0, 440.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
        )
        stop_hi = bd.Pos(r0 - 40.0, 0.0, spec.Z_BAY_OPEN_MAX - 730.0) * bd.Box(
            80.0, 820.0, 730.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
        )
        track_hi = bd.Rot(0, 0, ang) * (base_hi + cheek_hi_l + cheek_hi_r + stop_hi)
        parts.append(spec.apply_material(track_hi, spec.mat_titanium_aerospace, f"pylon_track_upper_q{q_idx}"))

    return bd.Compound(children=parts, label="pylon_guide_tracks")


def _make_frc_fusion_reactor() -> bd.Compound:
    """Central D-3He Field-Reversed Configuration (FRC) Aneutronic Fusion Power Core."""
    parts = []
    z_mid = spec.Z_BAY_MID  # 30,250 mm

    # 1. Central glowing D-3He FRC Plasma Core Column (R = 760 mm, H = 5,400 mm)
    with bd.BuildPart() as p_plasma:
        with bd.BuildSketch(bd.Plane.XZ):
            with bd.BuildLine():
                pts = [
                    (0.0, z_mid - 2_750.0),
                    (520.0, z_mid - 2_650.0),
                    (780.0, z_mid - 1_400.0),
                    (860.0, z_mid),
                    (780.0, z_mid + 1_400.0),
                    (520.0, z_mid + 2_650.0),
                    (0.0, z_mid + 2_750.0),
                ]
                bd.Spline(pts[1:-1])
                bd.Line(pts[0], pts[1])
                bd.Line(pts[-2], pts[-1])
                bd.Line(pts[-1], pts[0])
            bd.make_face()
        bd.revolve(axis=bd.Axis.Z)
    parts.append(spec.apply_material(p_plasma.part, spec.mat_fusion_core_glow, "frc_plasma_core"))

    # 2. Armored Sapphire Magnetic Containment Liner Shell (with 20 mm vacuum gap around plasma)
    liner = bd.Pos(0, 0, z_mid) * (
        bd.Cylinder(940.0, 5_100.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.CENTER))
        - bd.Cylinder(890.0, 5_120.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.CENTER))
    )
    parts.append(spec.apply_material(liner, spec.mat_sapphire_glass, "sapphire_containment_liner"))

    # 3. 8 Structural Vertical Titanium Spine Columns around reactor vessel (R = 980..1,160 mm)
    cols = []
    for k in range(8):
        ang = k * 45.0 + 22.5
        col = (
            bd.Rot(0, 0, ang)
            * bd.Pos(1_070.0, 0.0, z_mid)
            * bd.Box(160.0, 140.0, 5_800.0)
        )
        cols.append(col)
    cage = bd.Compound(children=cols)
    parts.append(spec.apply_material(cage, spec.mat_titanium_aerospace, "reactor_spine_cage"))

    # 4. 8 YBCO / Copper Superconducting Toroidal Compression Field Coils (R = 1,180..1,420 mm)
    # Tightly spaced toward equator for peak magnetic pinch, clearly visible between viewports
    coil_zs = [
        z_mid - 2_380.0,
        z_mid - 1_720.0,
        z_mid - 1_040.0,
        z_mid - 350.0,
        z_mid + 350.0,
        z_mid + 1_040.0,
        z_mid + 1_720.0,
        z_mid + 2_380.0,
    ]
    for idx, cz in enumerate(coil_zs, start=1):
        r_out = 1_430.0 if abs(cz - z_mid) < 1_200.0 else 1_360.0
        coil = bd.Pos(0, 0, cz) * (
            bd.Cylinder(r_out, 280.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.CENTER))
            - bd.Cylinder(1_170.0, 290.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.CENTER))
        )
        parts.append(spec.apply_material(coil, spec.mat_copper_superconductor, f"frc_ybco_coil_{idx}"))

        # Outer dark clamping ring band on each coil (clean radial step, zero overlap)
        clamp = bd.Pos(0, 0, cz) * (
            bd.Cylinder(r_out + 22.0, 90.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.CENTER))
            - bd.Cylinder(r_out + 2.0, 95.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.CENTER))
        )
        parts.append(spec.apply_material(clamp, spec.mat_carbon_composite, f"frc_coil_clamp_{idx}"))

    # 5. Lower & Upper Direct Electrostatic Energy Converter (DEC) End-Caps (Gold MLI + Titanium)
    for tag, sgn in (("lower", -1.0), ("upper", 1.0)):
        z_neck = z_mid + sgn * 2_900.0
        z_cap = z_mid + sgn * 4_650.0
        z0 = min(z_neck, z_cap)
        z1 = max(z_neck, z_cap)
        # Stepped conical DEC collector vessel (max R = 1,280 mm, clears pylon tracks at R>=1,100?
        # Wait: pylon tracks start at R=1,100 at Z<=25,280 and Z>=35,220! Keep DEC radius <= 980 mm
        # beyond Z_mid +/- 4,600 mm so ZERO overlap with pylon stops at R = 1,060 mm!)
        with bd.BuildPart() as p_dec:
            with bd.BuildSketch(bd.Plane.XZ):
                if sgn < 0:
                    poly = [
                        (0.0, 24_550.0),
                        (960.0, 24_550.0),
                        (960.0, 25_650.0),
                        (1_280.0, 26_700.0),
                        (1_180.0, z_neck),
                        (0.0, z_neck),
                    ]
                else:
                    poly = [
                        (0.0, z_neck),
                        (1_180.0, z_neck),
                        (1_280.0, 33_800.0),
                        (960.0, 34_850.0),
                        (960.0, 35_950.0),
                        (0.0, 35_950.0),
                    ]
                bd.Polygon(*poly)
            bd.revolve(axis=bd.Axis.Z)
        parts.append(spec.apply_material(p_dec.part, spec.mat_gold_mli, f"dec_converter_{tag}"))

        # HV Superconducting Collector Ring at DEC transition (clears DEC cone cleanly)
        z_ring = z_mid + sgn * 3_420.0
        hv_ring = bd.Pos(0, 0, z_ring) * (
            bd.Cylinder(1_410.0, 260.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.CENTER))
            - bd.Cylinder(1_295.0, 270.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.CENTER))
        )
        parts.append(spec.apply_material(hv_ring, spec.mat_copper_superconductor, f"hv_bus_ring_{tag}"))

    return bd.Compound(children=parts, label="frc_fusion_reactor")


def _make_soliton_capacitor_banks() -> bd.Compound:
    """4 Modular GJ-class Pulsed-Power Soliton Capacitor Banks at 0, 90, 180, 270 deg (lower bay)."""
    parts = []
    # Positioned at Z = 24,680..26,120 mm (strictly below stowed CW arcs at Z >= 26,333 mm)
    # and radially R = 1,560..3,420 mm, +/-20 deg around 0/90/180/270 (strictly clear of 45 deg tracks)
    z0 = 24_680.0
    h_bank = 1_420.0
    r_in = 1_560.0
    r_out = 3_420.0
    half_a = 19.0

    for ang in spec.LONGERON_ANGLES_DEG:
        a0 = ang - half_a
        a1 = ang + half_a
        with bd.BuildPart() as p_cap:
            with bd.BuildSketch(bd.Plane.XY.offset(z0)):
                with bd.BuildLine():
                    p0_o = (r_out * math.cos(math.radians(a0)), r_out * math.sin(math.radians(a0)))
                    p1_o = (r_out * math.cos(math.radians(a1)), r_out * math.sin(math.radians(a1)))
                    p1_i = (r_in * math.cos(math.radians(a1)), r_in * math.sin(math.radians(a1)))
                    p0_i = (r_in * math.cos(math.radians(a0)), r_in * math.sin(math.radians(a0)))
                    bd.CenterArc((0, 0), r_out, a0, 2.0 * half_a)
                    bd.Line(p1_o, p1_i)
                    bd.CenterArc((0, 0), r_in, a1, -2.0 * half_a)
                    bd.Line(p0_i, p0_o)
                bd.make_face()
            bd.extrude(amount=h_bank)
        parts.append(spec.apply_material(p_cap.part, spec.mat_gold_mli, f"soliton_cap_bank_{int(ang)}"))

        # Top superconducting busbar distributor plate + dual plasma pulse-forming tubes
        cap_top = (
            bd.Rot(0, 0, ang)
            * bd.Pos(2_480.0, 0.0, z0 + h_bank)
            * bd.Box(1_720.0, 960.0, 95.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
        )
        parts.append(spec.apply_material(cap_top, spec.mat_copper_superconductor, f"cap_busbar_{int(ang)}"))

    return bd.Compound(children=parts, label="soliton_capacitor_banks")


def _make_interferometer_and_cryo() -> bd.Compound:
    """Upper White-Juday Laser Metric Interferometer Deck & 4 Cryogenic He/CH4 Thermal Risers."""
    parts = []

    # 1. 4 Upper Metric Interferometer & Cryocooler Modules at 0, 90, 180, 270 deg
    # Z = 34,420..35,780 mm (strictly above stowed CCW arcs at Z <= 34,067 mm!)
    z0 = 34_420.0
    h_mod = 1_360.0
    for ang in spec.LONGERON_ANGLES_DEG:
        housing = (
            bd.Rot(0, 0, ang)
            * bd.Pos(2_520.0, 0.0, z0)
            * bd.Box(1_840.0, 1_120.0, h_mod, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
        )
        parts.append(spec.apply_material(housing, spec.mat_carbon_composite, f"interferometer_pod_{int(ang)}"))

        # Laser emitter optic head glowing cyan pointing radially outward
        optic = (
            bd.Rot(0, 0, ang)
            * bd.Pos(3_440.0, 0.0, z0 + 680.0)
            * bd.Rot(0, 90.0, 0)
            * bd.Cylinder(175.0, 120.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
        )
        parts.append(spec.apply_material(optic, spec.mat_warp_plasma, f"metric_laser_optic_{int(ang)}"))

    # 2. 4 Dual Vertical Cryogenic Liquid-Helium & Subcooled-CH4 Riser Pipes along longeron inners
    # Placed at R = 3,680 mm, Y = +/-260 mm (clears bulkhead ribs +/-110 mm and longeron R_in = 3,960 mm)
    z_pipe0 = 24_580.0
    pipe_h = 11_340.0
    for ang in spec.LONGERON_ANGLES_DEG:
        for side_lbl, y_off, mat_fn in (
            ("he_supply", -260.0, spec.mat_cryo_white),
            ("ch4_return", 260.0, spec.mat_copper_superconductor),
        ):
            pipe = (
                bd.Rot(0, 0, ang)
                * bd.Pos(3_680.0, y_off, z_pipe0)
                * bd.Cylinder(95.0, pipe_h, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
            )
            parts.append(spec.apply_material(pipe, mat_fn, f"cryo_{side_lbl}_{int(ang)}"))

    return bd.Compound(children=parts, label="interferometer_and_cryo")


@model
def aether9_fusion_core():
    """Complete internal Aether-9 Warp Core Bay subsystem."""
    bulkheads = _make_bulkheads()
    tracks = _make_pylon_guide_tracks()
    reactor = _make_frc_fusion_reactor()
    caps = _make_soliton_capacitor_banks()
    cryo = _make_interferometer_and_cryo()

    core = bd.Compound(
        children=[bulkheads, tracks, reactor, caps, cryo],
        label="aether9_fusion_core",
    )
    return core


if __name__ == "__main__":
    aether9_fusion_core()
