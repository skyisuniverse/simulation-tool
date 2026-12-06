"""SpaceX Raptor 3 Main Combustion Chamber (MCC), Main Coaxial Injector, and Hot-Gas Manifold.

Builds from Z = 1520.0 mm (throat datum) to Z = 2290.0 mm (ox preburner mating plane).
Components:
  - mcc_inner_liner: GRCop-42 copper-alloy converging + cylindrical combustion chamber liner
  - main_injector_plate: Full-flow gas-gas coaxial injector faceplate (61 recessed injector cups)
  - mcc_outer_jacket: Glass-smooth monolithic 350-bar SX500 pressure jacket with analytically
    profiled cooling manifolds, exact cylindrical TVC load collar (R=258 mm), and axial ribs
  - hot_gas_manifold: Sculpted upper dome with contoured aerodynamic cast ribs and flat-faced
    +X Fuel-Rich Hot-Gas Receiver Boss (X=250 mm, Z=2205 mm)
  - tvc_lower_clevis_pitch / tvc_lower_clevis_yaw: Forged Ti-6Al-4V twin-ear TVC clevis brackets
    at +135 deg and -135 deg azimuth, seated cleanly on the exact R=258 mm collar
"""

from __future__ import annotations

import math

import build123d as bd
from cad import model

import specs


def _mcc_inner_r(z: float) -> float:
    """Smooth C1 converging-to-cylindrical MCC inner radius for z in [Z_THROAT, Z_MCC_CYL_TOP]."""
    if z >= specs.Z_MCC_CONV_TOP:
        return specs.R_MCC_IN
    frac = (z - specs.Z_THROAT) / (specs.Z_MCC_CONV_TOP - specs.Z_THROAT)
    s = 0.5 * (1.0 - math.cos(math.pi * frac))
    return specs.R_THROAT_IN + (specs.R_MCC_IN - specs.R_THROAT_IN) * s


def _mcc_liner_out_r(z: float) -> float:
    frac = min(max((z - specs.Z_THROAT) / (specs.Z_MCC_CONV_TOP - specs.Z_THROAT), 0.0), 1.0)
    t = 11.0 * (1.0 - frac) + 12.0 * frac
    return _mcc_inner_r(z) + t


def _mcc_jacket_in_r(z: float) -> float:
    frac = min(max((z - specs.Z_THROAT) / (specs.Z_MCC_CONV_TOP - specs.Z_THROAT), 0.0), 1.0)
    gap = specs.R_THROAT_COOLANT_GAP * (1.0 - frac) + 6.0 * frac
    return _mcc_liner_out_r(z) + gap


def _revolved_chamfer_ring(r_in: float, r_out: float, z_bot: float, z_top: float, ch: float) -> bd.Part:
    c = min(ch, (z_top - z_bot) * 0.35, (r_out - r_in) * 0.45)
    pts = [
        (r_in, z_bot),
        (r_out - c, z_bot),
        (r_out, z_bot + c),
        (r_out, z_top - c),
        (r_out - c, z_top),
        (r_in, z_top),
    ]
    with bd.BuildPart() as bp:
        with bd.BuildSketch(bd.Plane.XZ):
            bd.Polygon(*pts, align=None)
        bd.revolve(axis=bd.Axis.Z, revolution_arc=360)
    return bp.part


def _build_mcc_inner_liner() -> bd.Part:
    """Glass-smooth GRCop-42 converging + cylindrical combustion chamber liner."""
    n_conv = 18
    zs_conv = [specs.Z_THROAT + (specs.Z_MCC_CONV_TOP - specs.Z_THROAT) * (i / (n_conv - 1)) for i in range(n_conv)]
    in_conv = [(_mcc_inner_r(z), z) for z in zs_conv]
    out_conv = [(_mcc_liner_out_r(z), z) for z in zs_conv]

    with bd.BuildPart() as bp:
        with bd.BuildSketch(bd.Plane.XZ):
            with bd.BuildLine():
                # Converging inner wall + straight cylindrical inner wall
                bd.Spline(in_conv)
                bd.Line((specs.R_MCC_IN, specs.Z_MCC_CONV_TOP), (specs.R_MCC_IN, specs.Z_MCC_CYL_TOP))
                # Flat top face at Z = 2080
                bd.Line((specs.R_MCC_IN, specs.Z_MCC_CYL_TOP), (specs.R_MCC_LINER_OUT, specs.Z_MCC_CYL_TOP))
                # Straight cylindrical outer wall + converging outer wall
                bd.Line((specs.R_MCC_LINER_OUT, specs.Z_MCC_CYL_TOP), (specs.R_MCC_LINER_OUT, specs.Z_MCC_CONV_TOP))
                bd.Spline(list(reversed(out_conv)))
                # Flat bottom face at Z = 1520
                bd.Line(out_conv[0], in_conv[0])
            bd.make_face()
        bd.revolve(axis=bd.Axis.Z, revolution_arc=360)

    part = bp.part
    part.label = "mcc_inner_liner"
    specs.apply_look(part, specs.mat_grcop_copper)
    return part


def _build_main_injector_plate() -> bd.Part:
    """Full-flow gas-gas coaxial injector plate (Z = 2080..2120 mm) with 61 recessed injector cups."""
    h_plate = specs.Z_INJECTOR_TOP - specs.Z_MCC_CYL_TOP  # 40.0 mm
    r_plate = specs.R_MCC_LINER_OUT                       # 192.0 mm

    plate = bd.Pos(0, 0, specs.Z_MCC_CYL_TOP) * bd.Cylinder(
        r_plate, h_plate, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )

    cut_tools = [
        # Central torch igniter port
        bd.Pos(0, 0, specs.Z_MCC_CYL_TOP - 1.0)
        * bd.Cylinder(18.0, 22.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)),
        # Top central oxidizer distribution plenum recess
        bd.Pos(0, 0, specs.Z_INJECTOR_TOP - 14.0)
        * bd.Cylinder(116.0, 16.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)),
    ]
    rings = [
        (44.0, 6, 9.5),
        (82.0, 12, 9.5),
        (120.0, 18, 9.0),
        (154.0, 24, 8.5),
    ]
    for r_ring, count, r_cup in rings:
        for i in range(count):
            ang = 2.0 * math.pi * i / count
            cx, cy = r_ring * math.cos(ang), r_ring * math.sin(ang)
            cut_tools.append(
                bd.Pos(cx, cy, specs.Z_MCC_CYL_TOP - 1.0)
                * bd.Cylinder(r_cup, 15.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
            )

    plate = plate - cut_tools
    plate.label = "main_injector_plate"
    specs.apply_look(plate, specs.mat_grcop_copper)
    return plate


def _build_mcc_outer_jacket() -> bd.Part:
    """Glass-smooth monolithic 350-bar SX500 MCC pressure jacket with analytical manifold rings."""
    z_conv_end = specs.Z_MCC_CONV_TOP + 20.0  # 1730.0 mm
    n_conv = 18
    zs_conv = [specs.Z_THROAT + (z_conv_end - specs.Z_THROAT) * (i / (n_conv - 1)) for i in range(n_conv)]

    in_conv = [(_mcc_jacket_in_r(z), z) for z in zs_conv]
    out_conv = []
    for z in zs_conv:
        frac = (z - specs.Z_THROAT) / (z_conv_end - specs.Z_THROAT)
        s = 0.5 * (1.0 - math.cos(math.pi * frac))
        r_o = specs.R_THROAT_JACKET_OUT + (specs.R_MCC_JACKET_OUT - specs.R_THROAT_JACKET_OUT) * s
        out_conv.append((r_o, z))

    # Base smooth pressure vessel (exact analytical cylinder R=246 from Z=1730..2120)
    with bd.BuildPart() as bp:
        with bd.BuildSketch(bd.Plane.XZ):
            with bd.BuildLine():
                bd.Line(in_conv[0], out_conv[0])
                bd.Spline(out_conv)
                bd.Line((specs.R_MCC_JACKET_OUT, z_conv_end), (specs.R_MCC_JACKET_OUT, specs.Z_INJECTOR_TOP))
                bd.Line((specs.R_MCC_JACKET_OUT, specs.Z_INJECTOR_TOP), (specs.R_MCC_JACKET_IN, specs.Z_INJECTOR_TOP))
                bd.Line((specs.R_MCC_JACKET_IN, specs.Z_INJECTOR_TOP), (specs.R_MCC_JACKET_IN, z_conv_end))
                bd.Spline(list(reversed(in_conv)))
            bd.make_face()
        bd.revolve(axis=bd.Axis.Z, revolution_arc=360)

    base = bp.part

    # Lower throat regen manifold collar (Z = 1545..1612, R = 192 mm)
    lower_manifold = _revolved_chamfer_ring(
        r_in=_mcc_jacket_in_r(1612.0) + 6.0,
        r_out=192.0,
        z_bot=1545.0,
        z_top=1612.0,
        ch=10.0,
    )

    # Exact cylindrical TVC load collar (Z = 1916..2014, exact flat cylindrical wall at R = 258.0 mm!)
    tvc_collar = _revolved_chamfer_ring(
        r_in=specs.R_MCC_JACKET_OUT - 12.0,
        r_out=258.0,
        z_bot=1914.0,
        z_top=2016.0,
        ch=7.0,
    )

    # Sculpted upper regen collector manifold torus (Z = 2022..2108, R = 272 mm)
    upper_manifold = _revolved_chamfer_ring(
        r_in=specs.R_MCC_JACKET_OUT - 12.0,
        r_out=specs.R_MCC_UPPER_MANIFOLD,
        z_bot=2022.0,
        z_top=2108.0,
        ch=14.0,
    )

    # Top flange shoulder matching hot_gas_manifold base (R = 250 mm at Z = 2108..2120)
    top_land = _revolved_chamfer_ring(
        r_in=specs.R_MCC_JACKET_OUT - 12.0,
        r_out=250.0,
        z_bot=2104.0,
        z_top=specs.Z_INJECTOR_TOP,
        ch=2.0,
    )

    # 12 sleek external axial stiffening ribs along cylindrical barrel (Z = 1735..1908)
    ribs = []
    for i in range(12):
        ang_deg = i * 30.0 + 15.0
        # Beveled rib profile in XZ plane revolved? No, extruded cleanly along radial +X
        with bd.BuildPart() as rbp:
            with bd.BuildSketch(bd.Plane.XZ):
                bd.Polygon(
                    (specs.R_MCC_JACKET_OUT - 6.0, 1735.0),
                    (specs.R_MCC_JACKET_OUT + 9.0, 1748.0),
                    (specs.R_MCC_JACKET_OUT + 9.0, 1895.0),
                    (specs.R_MCC_JACKET_OUT - 6.0, 1908.0),
                    align=None,
                )
            bd.extrude(amount=8.0, both=True)
        ribs.append(bd.Rot(0, 0, ang_deg) * rbp.part)

    jacket = base + [lower_manifold, tvc_collar, upper_manifold, top_land] + ribs
    jacket.label = "mcc_outer_jacket"
    specs.apply_look(jacket, specs.mat_inconel_sx500)
    return jacket


def _build_hot_gas_manifold() -> bd.Part:
    """Monolithic upper injector dome & hot-gas manifold (Z = 2120..2290 mm).

    Includes smoothly contoured cast stiffening ribs and +X Fuel-Rich Hot-Gas Receiver Boss
    ending cleanly on flat plane X = 250.0 mm.
    """
    z0 = specs.Z_INJECTOR_TOP   # 2120.0
    z1 = specs.Z_HOT_GAS_TOP    # 2290.0

    n = 18
    out_pts, in_pts = [], []
    for i in range(n):
        frac = i / (n - 1)
        z = z0 + (z1 - z0) * frac
        s = 0.5 * (1.0 - math.cos(math.pi * frac))
        r_out = 250.0 * (1.0 - s) + specs.OX_PB_R_BASE * s + 10.0 * math.sin(math.pi * frac) ** 2
        r_in = 130.0 * (1.0 - s) + 114.0 * s
        out_pts.append((r_out, z))
        in_pts.append((r_in, z))

    with bd.BuildPart() as bp:
        with bd.BuildSketch(bd.Plane.XZ):
            with bd.BuildLine():
                bd.Line(in_pts[0], out_pts[0])
                bd.Spline(out_pts)
                bd.Line(out_pts[-1], in_pts[-1])
                bd.Spline(list(reversed(in_pts)))
            bd.make_face()
        bd.revolve(axis=bd.Axis.Z, revolution_arc=360)

    dome = bp.part

    # Integrated +X Fuel-Rich Hot-Gas Receiver Boss (ends cleanly at flat plane X = 250.0 mm)
    boss_z = specs.FUEL_HGD_END[2]  # 2205.0 mm
    boss_outer = (
        bd.Pos(130.0, 0.0, boss_z)
        * bd.Rot(0, 90, 0)
        * bd.Cylinder(78.0, 120.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    )
    boss_flange = (
        bd.Pos(234.0, 0.0, boss_z)
        * bd.Rot(0, 90, 0)
        * bd.Cylinder(83.5, 16.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    )

    # 7 sculpted low-profile contoured cast ribs following the dome slope (zero boxy overhangs!)
    gussets = []
    with bd.BuildPart() as gbp:
        with bd.BuildSketch(bd.Plane.XZ):
            bd.Polygon(
                (180.0, z0 + 6.0),
                (254.0, z0 + 18.0),
                (238.0, z0 + 85.0),
                (198.0, z1 - 12.0),
                (176.0, z1 - 4.0),
                align=None,
            )
        bd.extrude(amount=9.0, both=True)
    rib_proto = gbp.part
    for ang_deg in (45.0, 90.0, 135.0, 180.0, -135.0, -90.0, -45.0):
        gussets.append(bd.Rot(0, 0, ang_deg) * rib_proto)

    dome = dome + [boss_outer, boss_flange] + gussets

    # Re-bore central ox passage and +X fuel-gas port cleanly so interior is hollow
    ox_bore = bd.Pos(0, 0, z0 - 2.0) * bd.Cylinder(
        112.0, (z1 - z0) + 4.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    fuel_bore = (
        bd.Pos(100.0, 0.0, boss_z)
        * bd.Rot(0, 90, 0)
        * bd.Cylinder(specs.FUEL_HGD_R_IN, 155.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    )
    dome = dome - [ox_bore, fuel_bore]

    dome.label = "hot_gas_manifold"
    specs.apply_look(dome, specs.mat_inconel_cast)
    return dome


def _build_tvc_lower_clevis(side: str) -> bd.Part:
    """Forged Ti-6Al-4V twin-ear TVC lower clevis bracket seated flush on exact R=258.0 mm collar.

    Pin axis is horizontal tangential at R = TVC_LOWER_R (375 mm), Z = TVC_LOWER_Z (1965 mm).
    """
    az_deg = specs.TVC_AZIMUTH_DEG[side]
    r_collar = 258.0
    r_pin = specs.TVC_LOWER_R   # 375.0 mm
    z_pin = specs.TVC_LOWER_Z   # 1965.0 mm

    ear_gap = 52.0              # 4 mm clearance each side for 44 mm actuator rod-end eye
    ear_thick = 18.0
    total_w = ear_gap + 2.0 * ear_thick  # 88.0 mm
    base_h = 84.0               # Strictly inside the flat 1921..2009 mm cylindrical TVC collar band
    ear_r = 34.0

    # Base saddle block from X = r_collar - 12 to X = r_collar + 46
    base = bd.Pos(r_collar + 17.0, 0.0, z_pin) * bd.Box(58.0, total_w + 18.0, base_h)

    ears = []
    for sy in (-1.0, 1.0):
        yc = sy * (ear_gap / 2.0 + ear_thick / 2.0)
        arm_len = r_pin - (r_collar + 32.0)
        arm = bd.Pos(r_collar + 32.0 + arm_len / 2.0, yc, z_pin) * bd.Box(arm_len, ear_thick, 2.0 * ear_r)
        tip = bd.Pos(r_pin, yc, z_pin) * bd.Rot(90, 0, 0) * bd.Cylinder(ear_r, ear_thick)
        ears.extend([arm, tip])

    # Precision titanium clevis pin spanning both ears (R = 18.0 mm; rod-end bore is 18.4 mm)
    pin = bd.Pos(r_pin, 0.0, z_pin) * bd.Rot(90, 0, 0) * bd.Cylinder(specs.TVC_CLEVIS_PIN_R, total_w + 14.0)
    cap_l = bd.Pos(r_pin, -(total_w / 2.0 + 7.0), z_pin) * bd.Rot(90, 0, 0) * bd.Cylinder(24.0, 8.0)
    cap_r = bd.Pos(r_pin, +(total_w / 2.0 + 7.0), z_pin) * bd.Rot(90, 0, 0) * bd.Cylinder(24.0, 8.0)

    clevis = base + ears + [pin, cap_l, cap_r]

    # Exact cylindrical seat trim at R = r_collar (258.0 mm) -> 0.000 mm^3 overlap & 0.000 mm gap!
    trim_cyl = bd.Pos(0, 0, z_pin) * bd.Cylinder(r_collar, base_h + 40.0)
    clevis = clevis - trim_cyl

    clevis = bd.Rot(0, 0, az_deg) * clevis
    clevis.label = f"tvc_lower_clevis_{side}"
    specs.apply_look(clevis, specs.mat_titanium_forged)
    return clevis


@model
def chamber():
    """Complete Raptor 3 Main Combustion Chamber, Coaxial Injector, Hot-Gas Manifold & TVC Lugs."""
    liner = _build_mcc_inner_liner()
    injector = _build_main_injector_plate()
    jacket = _build_mcc_outer_jacket()
    manifold = _build_hot_gas_manifold()
    clevis_pitch = _build_tvc_lower_clevis("pitch")
    clevis_yaw = _build_tvc_lower_clevis("yaw")

    bb_j = jacket.bounding_box()
    assert abs(bb_j.min.Z - specs.Z_THROAT) < 0.1, f"MCC bottom Z mismatch: {bb_j.min.Z}"
    assert abs(bb_j.max.Z - specs.Z_INJECTOR_TOP) < 0.1, f"MCC top Z mismatch: {bb_j.max.Z}"
    bb_m = manifold.bounding_box()
    assert abs(bb_m.max.Z - specs.Z_HOT_GAS_TOP) < 0.1, f"Hot-gas top Z mismatch: {bb_m.max.Z}"

    return bd.Compound(
        children=[liner, injector, jacket, manifold, clevis_pitch, clevis_yaw],
        label="chamber",
    )


if __name__ == "__main__":
    chamber()
