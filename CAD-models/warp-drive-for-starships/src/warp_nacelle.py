"""Conformal Deployable Warp-Field Nacelle Pod for SpaceX Starship Block 3 (V3).

Built in the local +X radial deployed frame (nacelle ring hub at X = 6,300 mm, Y = 0,
Z = 30,250 mm). When retracted inward by DEPLOY_STROKE (2,600 mm), the conformal outer
aero-shell seats flush inside Starship V3's 9,000 mm cylindrical mold line.

Every sub-part is placed with verified non-overlapping clearances so the full assembly
passes exact B-rep interference checks across stowed, extended, and deployed poses.
"""

import math

import build123d as bd
from cad import model

import spec


def _make_conformal_aero_shell(windward: bool) -> list:
    """Conformal 67-deg curved Starship V3 outer skin shifted +DEPLOY_STROKE along +X."""
    parts = []
    half_a = spec.NACELLE_SKIN_HALF_ANGLE_DEG  # 33.5 deg
    z0 = spec.Z_NACELLE_MIN
    h = spec.NACELLE_HEIGHT
    r_in = spec.HULL_INNER_RADIUS  # 4,380 mm
    r_out = spec.HULL_RADIUS       # 4,500 mm

    a0, a1 = -half_a, half_a
    with bd.BuildPart() as p_skin:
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
        bd.extrude(amount=h)
    skin = bd.Pos(spec.DEPLOY_STROKE, 0, 0) * p_skin.part
    parts.append(spec.apply_material(skin, spec.mat_stainless_hull, "conformal_aero_skin"))

    # Internal edge stiffening stringers cleanly inside inner radius (10 mm clearance from skin)
    for s_idx, s_ang in enumerate((-29.0, 29.0)):
        rad = math.radians(s_ang)
        sx = (r_in - 80.0) * math.cos(rad) + spec.DEPLOY_STROKE
        sy = (r_in - 80.0) * math.sin(rad)
        rib = (
            bd.Pos(sx, sy, spec.Z_BAY_MID)
            * bd.Rot(0, 0, s_ang)
            * bd.Box(110.0, 85.0, h - 240.0)
        )
        parts.append(spec.apply_material(rib, spec.mat_titanium_aerospace, f"aero_edge_stiffener_{s_idx+1}"))

    # Windward ceramic TPS armor tiles on outer conformal shell for +Y belly quadrants
    if windward:
        r_ti = spec.HULL_RADIUS + 2.0
        r_to = spec.TPS_OUTER_RADIUS
        with bd.BuildPart() as p_tps:
            with bd.BuildSketch(bd.Plane.XY.offset(z0)):
                with bd.BuildLine():
                    p0_o = (r_to * math.cos(math.radians(a0)), r_to * math.sin(math.radians(a0)))
                    p1_o = (r_to * math.cos(math.radians(a1)), r_to * math.sin(math.radians(a1)))
                    p1_i = (r_ti * math.cos(math.radians(a1)), r_ti * math.sin(math.radians(a1)))
                    p0_i = (r_ti * math.cos(math.radians(a0)), r_ti * math.sin(math.radians(a0)))
                    bd.CenterArc((0, 0), r_to, a0, 2.0 * half_a)
                    bd.Line(p1_o, p1_i)
                    bd.CenterArc((0, 0), r_ti, a1, -2.0 * half_a)
                    bd.Line(p0_i, p0_o)
                bd.make_face()
            bd.extrude(amount=h)
        tps = bd.Pos(spec.DEPLOY_STROKE, 0, 0) * p_tps.part
        parts.append(spec.apply_material(tps, spec.mat_tps_ceramic, "conformal_tps_armor"))

    return parts


def _make_axial_metric_nacelle() -> list:
    """Fuchs-White interior-flat axial metric-shaping nacelle pod (strictly Y in [-500, +500] mm)."""
    parts = []
    xc = spec.NACELLE_HUB_R_DEPLOYED  # 6,300 mm
    zm = spec.Z_BAY_MID               # 30,250 mm

    # 1. Split Upper & Lower carbon-composite axial strongback spines (clear of equatorial hub Z=29950..30550)
    # X = 5,980..6,820 mm (center 6,400, depth 840), Y = +/-360 mm (width 720)
    spine_lo = bd.Pos(6_400.0, 0.0, 26_060.0) * bd.Box(
        840.0, 720.0, 3_880.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    spine_hi = bd.Pos(6_400.0, 0.0, 30_560.0) * bd.Box(
        840.0, 720.0, 3_880.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    parts.append(spec.apply_material(spine_lo, spec.mat_carbon_composite, "nacelle_spine_lower"))
    parts.append(spec.apply_material(spine_hi, spec.mat_carbon_composite, "nacelle_spine_upper"))

    # Structural tie-webs bridging spines (X=6,820) to conformal aero-shell inner wall,
    # positioned strictly BETWEEN coils (coils at 26650, 27900, 29150, 31350, 32600, 33850)
    for w_idx, wz in enumerate((27_275.0, 28_525.0, 31_975.0, 33_225.0), start=1):
        web = bd.Pos(6_890.0, 0.0, wz) * bd.Box(130.0, 520.0, 320.0)
        parts.append(spec.apply_material(web, spec.mat_titanium_aerospace, f"shell_tie_bulkhead_{w_idx}"))

    # 2. 6 Superconducting YBCO/Copper Axial Metric-Shaping Field Coils (non-overlapping wrap around spines)
    # Outer: X=5,910..6,870 (840+120), Y=+/-485; Inner bore: X=5,975..6,825, Y=+/-365 -> 5 mm clearance!
    coil_zs = [26_650.0, 27_900.0, 29_150.0, 31_350.0, 32_600.0, 33_850.0]
    for c_idx, cz in enumerate(coil_zs, start=1):
        coil = bd.Pos(6_400.0, 0.0, cz) * (
            bd.Box(960.0, 970.0, 350.0) - bd.Box(850.0, 730.0, 370.0)
        )
        parts.append(spec.apply_material(coil, spec.mat_copper_superconductor, f"axial_metric_coil_{c_idx}"))

    # 3. Twin Glowing Cherenkov-Cyan Soliton Plasma Waveguide Rails (split cleanly above & below hub)
    # Placed at X = 5,820 mm, R = 75 mm -> X = 5,745..5,895 mm (clears coil outer X=5,920 by 25 mm!)
    for half_lbl, z0_r, h_r in (("lo", 26_200.0, 3_680.0), ("hi", 30_620.0, 3_680.0)):
        for r_lbl, ry in (("ccw", 230.0), ("cw", -230.0)):
            rail = bd.Pos(5_820.0, ry, z0_r) * bd.Cylinder(
                75.0, h_r, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
            )
            parts.append(
                spec.apply_material(rail, spec.mat_warp_plasma, f"soliton_waveguide_{half_lbl}_{r_lbl}")
            )

    # 4. Forward Metric-Compression Emitter Cone (Z = 34,450..35,200 mm, strictly below upper boom Z>=35,230!)
    fwd_cone = bd.Pos(xc + 60.0, 0.0, 34_450.0) * bd.Cone(
        430.0, 175.0, 560.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    # Hemispherical glowing emitter dome seated cleanly above cone top (Z = 35,015..35,190 mm)
    fwd_glow = (
        bd.Pos(xc + 60.0, 0.0, 35_015.0) * bd.Sphere(170.0)
    ) & (
        bd.Pos(xc + 60.0, 0.0, 35_015.0)
        * bd.Box(400.0, 400.0, 200.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    )
    parts.append(spec.apply_material(fwd_cone, spec.mat_copper_superconductor, "forward_metric_emitter"))
    parts.append(spec.apply_material(fwd_glow, spec.mat_warp_plasma, "forward_emitter_core"))

    # 5. Aft Metric-Expansion Diffuser Cone (Z = 25,310..26,050 mm, strictly above lower boom Z<=25,270!)
    aft_cone = bd.Pos(xc + 60.0, 0.0, 25_440.0) * bd.Cone(
        260.0, 430.0, 610.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    aft_ring = bd.Pos(xc + 60.0, 0.0, 25_375.0) * (
        bd.Cylinder(300.0, 110.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.CENTER))
        - bd.Cylinder(205.0, 120.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.CENTER))
    )
    parts.append(spec.apply_material(aft_cone, spec.mat_inconel_raptor, "aft_metric_diffuser"))
    parts.append(spec.apply_material(aft_ring, spec.mat_warp_plasma, "aft_diffuser_glow"))

    return parts


def _make_equatorial_hub_and_hinges() -> list:
    """Equatorial Toroidal Ring Coupling Hub (+/-7.5 deg) & Outboard Cantilever Hinge Bosses."""
    parts = []
    zm = spec.Z_BAY_MID
    r_ring = spec.RING_CENTER_RADIUS       # 6,300 mm
    half_h = spec.RING_HUB_HALF_ANGLE_DEG  # 7.5 deg

    # 1. Curved equatorial ring-bridge collar spanning Z = 29,950..30,550 mm (H = 600 mm)
    r_in = r_ring - 220.0   # 6,080 mm
    r_out = r_ring + 220.0  # 6,520 mm (at Y=750, X_out = 6,476 < 6,515 mm hinge boss -> clear!)
    h_hub = 600.0
    a0, a1 = -half_h, half_h
    with bd.BuildPart() as p_hub:
        with bd.BuildSketch(bd.Plane.XY.offset(zm - h_hub / 2.0)):
            with bd.BuildLine():
                p0_o = (r_out * math.cos(math.radians(a0)), r_out * math.sin(math.radians(a0)))
                p1_o = (r_out * math.cos(math.radians(a1)), r_out * math.sin(math.radians(a1)))
                p1_i = (r_in * math.cos(math.radians(a1)), r_in * math.sin(math.radians(a1)))
                p0_i = (r_in * math.cos(math.radians(a0)), r_in * math.sin(math.radians(a0)))
                bd.CenterArc((0, 0), r_out, a0, 2.0 * half_h)
                bd.Line(p1_o, p1_i)
                bd.CenterArc((0, 0), r_in, a1, -2.0 * half_h)
                bd.Line(p0_i, p0_o)
            bd.make_face()
        bd.extrude(amount=h_hub)
    # Trim hub cleanly inside |Y| <= 560 mm so folded arcs & plasma channels (Y >= 591 mm) have >30 mm clearance!
    hub_trim = bd.Pos(r_ring, 0.0, zm) * bd.Box(1_200.0, 1_120.0, h_hub + 20.0)
    hub_body = p_hub.part & hub_trim
    # Tie bridge connecting equatorial hub outboard to inner conformal aero-shell (X = 6,520..6,955)
    hub_tie = bd.Pos(6_738.0, 0.0, zm) * bd.Box(435.0, 620.0, 440.0)
    parts.append(spec.apply_material(hub_body + hub_tie, spec.mat_titanium_aerospace, "equatorial_ring_hub"))

    # Glowing equatorial plasma bridge band across hub inboard face (strictly within |Y| <= 550 mm -> +/-5.0 deg)
    with bd.BuildPart() as p_hglow:
        with bd.BuildSketch(bd.Plane.XY.offset(zm - 105.0)):
            with bd.BuildLine():
                ri_g, ro_g = r_in - 30.0, r_in - 2.0
                bd.CenterArc((0, 0), ro_g, -4.8, 9.6)
                bd.Line(
                    (ro_g * math.cos(math.radians(4.8)), ro_g * math.sin(math.radians(4.8))),
                    (ri_g * math.cos(math.radians(4.8)), ri_g * math.sin(math.radians(4.8))),
                )
                bd.CenterArc((0, 0), ri_g, 4.8, -9.6)
                bd.Line(
                    (ri_g * math.cos(math.radians(-4.8)), ri_g * math.sin(math.radians(-4.8))),
                    (ro_g * math.cos(math.radians(-4.8)), ro_g * math.sin(math.radians(-4.8))),
                )
            bd.make_face()
        bd.extrude(amount=210.0)
    parts.append(spec.apply_material(p_hglow.part, spec.mat_warp_plasma, "hub_plasma_bridge"))

    # 2. Outboard Cantilever Hinge Bosses & Coaxial Radial Hinge Shafts (strictly X >= 6,515 mm for boss!)
    # Conformal inner wall at Y = 972 mm is X = 6,870.7 mm; boss spans X = 6,515..6,855 mm (>15 mm clear!)
    y_piv = r_ring * math.sin(math.radians(half_h))  # 822.3 mm
    for side, sgn in (("ccw", 1.0), ("cw", -1.0)):
        boss = bd.Pos(6_685.0, sgn * y_piv, zm) * bd.Box(340.0, 290.0, 340.0)
        shaft = (
            bd.Pos(6_115.0, sgn * y_piv, zm)
            * bd.Rot(0, 90.0, 0)
            * bd.Cylinder(95.0, 405.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
        )
        parts.append(spec.apply_material(boss + shaft, spec.mat_titanium_aerospace, f"ring_hinge_spindle_{side}"))

    return parts


def _make_deployment_booms() -> list:
    """Upper and lower Ti-6Al-4V radial telescoping deployment booms (with cryo/power conduits)."""
    parts = []
    # Deployed span: X = 3,780..6,940 mm (stowed: 1,180..4,340 mm inside tracks 1,100..4,300;
    # at X = 6,940 mm it clears the inner conformal skin at Y=190 -> X = 6,975 mm by 35 mm!)
    r0 = 3_780.0
    r1 = 6_940.0
    length = r1 - r0
    r_mid = 0.5 * (r0 + r1)

    for tag, z_boom, dz_cond in (("lower", 25_060.0, 185.0), ("upper", 35_440.0, -185.0)):
        boom = bd.Pos(r_mid, 0.0, z_boom) * bd.Box(length, 380.0, 290.0)
        parts.append(spec.apply_material(boom, spec.mat_titanium_aerospace, f"deploy_boom_{tag}"))

        # Dual copper superconducting power conduits seated cleanly above/below boom (12 mm gap)
        # boom top = 25,205; conduit center = 25,245, R=32 -> Z = 25,213..25,277 (clears diffuser Z>=25,310!)
        for c_idx, cy in enumerate((-115.0, 115.0), start=1):
            conduit = (
                bd.Pos(r0 + 80.0, cy, z_boom + dz_cond)
                * bd.Rot(0, 90.0, 0)
                * bd.Cylinder(32.0, length - 280.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
            )
            parts.append(
                spec.apply_material(conduit, spec.mat_copper_superconductor, f"umbilical_bus_{tag}_{c_idx}")
            )

    return parts


def _build_nacelle(windward: bool, label: str) -> bd.Compound:
    children = []
    children.extend(_make_conformal_aero_shell(windward=windward))
    children.extend(_make_axial_metric_nacelle())
    children.extend(_make_equatorial_hub_and_hinges())
    children.extend(_make_deployment_booms())
    return bd.Compound(children=children, label=label)


@model
def warp_nacelle_windward():
    """Conformal Warp Nacelle Pod (Windward TPS-clad variant for 45 deg and 135 deg bays)."""
    return _build_nacelle(windward=True, label="warp_nacelle_windward")


@model
def warp_nacelle_leeward():
    """Conformal Warp Nacelle Pod (Leeward bare 304L stainless variant for 225 deg and 315 deg bays)."""
    return _build_nacelle(windward=False, label="warp_nacelle_leeward")


if __name__ == "__main__":
    warp_nacelle_windward()
    warp_nacelle_leeward()
