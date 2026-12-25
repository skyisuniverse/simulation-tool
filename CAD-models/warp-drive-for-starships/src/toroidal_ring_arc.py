"""Folding 37.25-deg Superconducting Toroidal Metric-Ring Arc Segment for Aether-9 Warp Drive.

Built in the local +X nacelle deployed frame:
  - Ring center: (0, 0, Z_BAY_MID)
  - Centerline radius: R_RING = 6,300 mm (12.60 m centerline, 13.04 m OD)
  - Hinge pivot axis: parallel to +X passing through (X_hinge, +/-Y_hinge, Z_BAY_MID)
  - Deployed pose (angle = 0 deg): horizontal in XY plane, meeting adjacent arc across 55 mm gap
  - Stowed pose (angle = +90 deg around +X): CCW arc folds UP (+Z), CW arc folds DOWN (-Z)
"""

import math

import build123d as bd
from cad import model

import spec


def _make_arc_sector(r_in: float, r_out: float, a_start: float, a_end: float, z0: float, height: float) -> bd.Solid:
    """Create a swept cylindrical arc solid between radii r_in..r_out and angles a_start..a_end (deg)."""
    span = a_end - a_start
    with bd.BuildPart() as p:
        with bd.BuildSketch(bd.Plane.XY.offset(z0)):
            with bd.BuildLine():
                p0_o = (r_out * math.cos(math.radians(a_start)), r_out * math.sin(math.radians(a_start)))
                p1_o = (r_out * math.cos(math.radians(a_end)), r_out * math.sin(math.radians(a_end)))
                p1_i = (r_in * math.cos(math.radians(a_end)), r_in * math.sin(math.radians(a_end)))
                p0_i = (r_in * math.cos(math.radians(a_start)), r_in * math.sin(math.radians(a_start)))
                bd.CenterArc((0, 0), r_out, a_start, span)
                bd.Line(p1_o, p1_i)
                bd.CenterArc((0, 0), r_in, a_end, -span)
                bd.Line(p0_i, p0_o)
            bd.make_face()
        bd.extrude(amount=height)
    return p.part


def _build_toroidal_arc(side: str, label: str) -> bd.Compound:
    """Build one folding toroidal metric-ring arc segment ('ccw' or 'cw') with zero self-overlap."""
    sgn = 1.0 if side == "ccw" else -1.0
    zm = spec.Z_BAY_MID
    r_c = spec.RING_CENTER_RADIUS            # 6,300 mm
    r_in = r_c - 180.0                       # 6,120 mm
    r_out = r_c + 180.0                      # 6,480 mm
    h_arc = 410.0                            # Z = Z_BAY_MID +/- 205 mm

    phi_piv = spec.RING_HUB_HALF_ANGLE_DEG   # 7.5 deg
    phi_start = 8.9                          # R_in*sin(8.9)=947 mm > hinge shaft Y_max=917 mm (30 mm clear!)
    phi_end = 45.0 - spec.RING_TIP_GAP_DEG   # 44.75 deg (55 mm flux-lock gap between neighbor couplers)

    a0 = min(sgn * phi_start, sgn * phi_end)
    a1 = max(sgn * phi_start, sgn * phi_end)

    parts = []

    # 1. Main Ti-6Al-4V curved toroidal exoskeleton structural duct
    duct = _make_arc_sector(r_in, r_out, a0, a1, zm - h_arc / 2.0, h_arc)
    parts.append(spec.apply_material(duct, spec.mat_titanium_aerospace, "arc_structural_duct"))

    # 2. 5 External Copper/YBCO Superconducting Field-Coil Saddles (bridging cleanly over duct + glow channels)
    # Build saddles first so we can cleanly trim plasma waveguide segments between them (zero overlap!)
    n_coils = 5
    saddle_solids = []
    for i in range(n_coils):
        frac = (i + 0.5) / n_coils
        phi_c = sgn * (phi_start + 2.4 + frac * (phi_end - phi_start - 4.8))
        saddle_span = 2.6
        saddle = _make_arc_sector(
            r_in - 32.0, r_out + 24.0,
            phi_c - saddle_span / 2.0, phi_c + saddle_span / 2.0,
            zm - h_arc / 2.0 - 32.0, h_arc + 64.0,
        ) - _make_arc_sector(
            r_in - 1.0, r_out + 1.0,
            phi_c - saddle_span / 2.0 - 0.1, phi_c + saddle_span / 2.0 + 0.1,
            zm - h_arc / 2.0 - 1.0, h_arc + 2.0,
        )
        saddle_solids.append(saddle)
        parts.append(spec.apply_material(saddle, spec.mat_copper_superconductor, f"ybco_ring_saddle_{i+1}"))

    # 3. Glowing Cherenkov-Cyan Positive-Energy Plasma Waveguide Channels (strictly outside duct & trimmed around saddles)
    glow_in_raw = _make_arc_sector(r_in - 26.0, r_in - 2.0, a0 + 0.6, a1 - 0.6, zm - 100.0, 200.0)
    glow_top_raw = _make_arc_sector(r_c - 75.0, r_c + 75.0, a0 + 0.8, a1 - 0.8, zm + h_arc / 2.0 + 2.0, 24.0)
    glow_bot_raw = _make_arc_sector(r_c - 75.0, r_c + 75.0, a0 + 0.8, a1 - 0.8, zm - h_arc / 2.0 - 26.0, 24.0)

    glow_in = glow_in_raw - saddle_solids
    glow_top = glow_top_raw - saddle_solids
    glow_bot = glow_bot_raw - saddle_solids
    parts.append(
        spec.apply_material(
            bd.Compound(children=[glow_in, glow_top, glow_bot]),
            spec.mat_warp_plasma,
            "toroidal_plasma_channel",
        )
    )

    # 4. Root Radial Hinge Collar (coaxial with +X hinge spindle at Y = sgn*822.3, Z = Z_BAY_MID)
    # Bore radius = 105 mm (10 mm clearance over nacelle's R = 95 mm shaft); X = 6,125..6,460 mm!
    y_piv = sgn * r_c * math.sin(math.radians(phi_piv))
    collar_outer = (
        bd.Pos(6_125.0, y_piv, zm)
        * bd.Rot(0, 90.0, 0)
        * bd.Cylinder(170.0, 335.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    )
    collar_bore = (
        bd.Pos(6_100.0, y_piv, zm)
        * bd.Rot(0, 90.0, 0)
        * bd.Cylinder(105.0, 385.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    )
    y_neck_mid = sgn * (abs(y_piv) + 125.0)
    neck = bd.Pos(6_260.0, y_neck_mid, zm) * bd.Box(250.0, 230.0, 280.0)
    hinge_lug = ((collar_outer + neck) - collar_bore) - duct
    parts.append(spec.apply_material(hinge_lug, spec.mat_titanium_aerospace, "arc_hinge_collar"))

    # 5. Magnetic Phase-Lock Docking Coupler Tip (cleanly flush outside phi_end with 2 mm step)
    phi_c0 = sgn * (phi_end + 0.02)
    phi_c1 = sgn * (phi_end + 0.16)
    ca0, ca1 = min(phi_c0, phi_c1), max(phi_c0, phi_c1)
    coupler = _make_arc_sector(r_in - 20.0, r_out + 20.0, ca0, ca1, zm - h_arc / 2.0 - 20.0, h_arc + 40.0)
    parts.append(spec.apply_material(coupler, spec.mat_copper_superconductor, "phase_lock_coupler"))

    return bd.Compound(children=parts, label=label)


@model
def toroidal_arc_ccw():
    """CCW Folding Toroidal Metric-Ring Arc (+8.4 to +44.75 deg; folds +90 deg upward when stowed)."""
    return _build_toroidal_arc(side="ccw", label="toroidal_arc_ccw")


@model
def toroidal_arc_cw():
    """CW Folding Toroidal Metric-Ring Arc (-8.4 to -44.75 deg; folds +90 deg downward when stowed)."""
    return _build_toroidal_arc(side="cw", label="toroidal_arc_cw")


if __name__ == "__main__":
    toroidal_arc_ccw()
    toroidal_arc_cw()
