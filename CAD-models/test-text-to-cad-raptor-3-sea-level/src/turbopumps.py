"""SpaceX Raptor 3 Full-Flow Staged Combustion (FFSC) Powerhead: Turbopumps, Preburners & Manifolds.

Authentic Raptor shaft-stack architecture:
  - Central Axis (X=0, Y=0):
      * ox_preburner_housing (Z = 2290..2560 mm): Oxidizer-rich preburner & turbine stator casing
      * lox_turbopump_volute (Z = 2560..2770 mm): Centrifugal LOX scroll volute + flat thrust load
        seat at Z=2740 mm + integrated Main Oxidizer Valve (MOV) turret
      * lox_inlet_duct (Z = 2770..2942 mm): Coaxial stainless LOX inducer inlet & 7-convolution
        metallic gimbal flex bellows straddling Z_GIMBAL_CENTER (2875 mm)
  - Side Axis (X=445, Y=0):
      * fuel_preburner_housing (Z = 2165..2535 mm): Fuel-rich preburner & turbine casing with
        flat -X hot-gas exhaust boss at X=315 mm
      * ch4_turbopump_volute (Z = 2535..2745 mm): Centrifugal CH4 scroll volute + integrated
        Main Fuel Valve (MFV) actuator turret
      * ch4_inlet_duct (Z = 2745..2942 mm): Vertical stainless CH4 inlet with gimbal flex bellows
  - Sculpted Raptor 3 Monolithic Interconnects (zero spaghetti clutter):
      * fuel_hot_gas_duct: Heavy regen-cooled Inconel crossover elbow (X=315 -> X=250)
      * ch4_regen_feed_duct: Sculpted stainless high-pressure CH4 discharge line to MCC regen ring
      * fpov_crossover_manifold: Compact rigid LOX-to-fuel-preburner duct + inline FPOV actuator
      * opfv_crossover_manifold: Compact rigid CH4-to-ox-preburner duct + inline OPFV actuator
      * engine_controller_pod: Armored CNC-ribbed titanium avionics controller tucked on -X flank
"""

from __future__ import annotations

import math

import build123d as bd
from cad import model

import specs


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


def _build_ox_preburner_housing() -> bd.Part:
    """Central vertical oxidizer-rich preburner & turbine casing (Z = 2290..2560 mm)."""
    z0 = specs.Z_HOT_GAS_TOP       # 2290.0
    z1 = specs.Z_OX_PREBURNER_TOP  # 2560.0

    n = 20
    out_pts, in_pts = [], []
    for i in range(n):
        frac = i / (n - 1)
        z = z0 + (z1 - z0) * frac
        r_out = specs.OX_PB_R_BASE * (1.0 - frac) + specs.OX_PB_R_TOP * frac - 20.0 * math.sin(math.pi * frac) ** 2
        r_in = 114.0 * (1.0 - frac) + 106.0 * frac - 12.0 * math.sin(math.pi * frac) ** 2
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

    casing = bp.part

    bot_band = _revolved_chamfer_ring(130.0, 190.0, z0, z0 + 26.0, 5.0)
    mid_band = _revolved_chamfer_ring(130.0, 180.0, 2400.0, 2448.0, 6.0)
    top_band = _revolved_chamfer_ring(130.0, 184.0, z1 - 26.0, z1, 5.0)

    # 5 contoured axial stiffening ribs (clear of -X controller pad & +X/-Y OPFV boss)
    ribs = []
    with bd.BuildPart() as rbp:
        with bd.BuildSketch(bd.Plane.XZ):
            bd.Polygon(
                (148.0, z0 + 26.0),
                (180.0, z0 + 38.0),
                (176.0, z1 - 38.0),
                (148.0, z1 - 26.0),
                align=None,
            )
        bd.extrude(amount=7.5, both=True)
    rib_proto = rbp.part
    for ang in (35.0, 80.0, 130.0, -130.0, -85.0):
        ribs.append(bd.Rot(0, 0, ang) * rib_proto)

    # Flat -X mounting pad for armored engine_controller_pod (ends cleanly at flat plane X = -194.0)
    ctrl_pad = bd.Pos(-172.0, 0.0, 2425.0) * bd.Box(44.0, 118.0, 185.0)

    # Flat +X OPFV fuel-inlet receiver boss at Y = -62, Z = 2475 (ends cleanly at flat plane X = 192.0)
    opfv_boss = (
        bd.Pos(130.0, -62.0, 2475.0)
        * bd.Rot(0, 90, 0)
        * bd.Cylinder(30.0, 62.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    )

    casing = casing + [bot_band, mid_band, top_band, ctrl_pad, opfv_boss] + ribs

    inner_clear = bd.Pos(0, 0, z0 - 2.0) * bd.Cylinder(
        94.0, (z1 - z0) + 4.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    casing = casing - inner_clear

    assert casing.volume > 1e6, f"ox_preburner_housing invalid volume: {casing.volume}"
    casing.label = "ox_preburner_housing"
    specs.apply_look(casing, specs.mat_inconel_sx500)
    return casing


def _build_lox_turbopump_volute() -> bd.Part:
    """Central LOX centrifugal turbopump scroll volute (Z = 2560..2770 mm).

    Two exact flat upper mating seats:
      - Outer forged thrust-takeout saddle seat: Z = 2740.0 mm, R in [130, 192] mm
      - Inner coaxial LOX inlet flange seat:     Z = 2770.0 mm, R in [78, 116] mm
    """
    z0 = specs.Z_OX_PREBURNER_TOP  # 2560.0
    z_seat = 2740.0                # Exact seat plane for engine_thrust_saddle
    z1 = specs.Z_LOX_VOLUTE_TOP    # 2770.0 (exact seat plane for lox_inlet_duct)

    pts = [
        (98.0, z0),
        (184.0, z0),
        (188.0, z0 + 22.0),
        (216.0, z0 + 58.0),
        (222.0, 2655.0),
        (216.0, 2698.0),
        (192.0, 2722.0),
        (192.0, z_seat),
        (124.0, z_seat),
        (116.0, z_seat + 8.0),
        (116.0, z1),
        (78.0, z1),
        (78.0, 2705.0),
        (98.0, 2650.0),
    ]
    with bd.BuildPart() as bp:
        with bd.BuildSketch(bd.Plane.XZ):
            bd.Polygon(*pts, align=None)
        bd.revolve(axis=bd.Axis.Z, revolution_arc=360)

    volute = bp.part

    # Sculpted eccentric scroll collector wrapping smoothly from -120 deg around -X/+Y to +55 deg
    # (stops before X=222 at Y=+118 so fpov_boss flat plane X=228.0 stands strictly proud!)
    scroll_pts = []
    n_s = 18
    for i in range(n_s):
        ang = math.radians(-145.0 - 160.0 * (i / (n_s - 1)))  # -145 -> -305 (= +55 deg) around -X & +Y
        r_c = 172.0 + 34.0 * (i / (n_s - 1))
        scroll_pts.append(bd.Vector(r_c * math.cos(ang), r_c * math.sin(ang), specs.LOX_VOLUTE_Z_MID))
    scroll_path = bd.Edge.make_spline(scroll_pts)
    s_plane = bd.Plane(origin=scroll_path.position_at(0.0), z_dir=scroll_path.tangent_at(0.0))
    scroll_tube = bd.sweep(s_plane * bd.Face(bd.Wire.make_circle(40.0)), path=scroll_path)
    scroll_end_cap = bd.Pos(scroll_pts[-1]) * bd.Sphere(40.0)

    # Flat +X FPOV LOX-bleed discharge boss on +Y side (ends cleanly at flat plane X = 228.0 mm)
    fpov_boss = (
        bd.Pos(120.0, 118.0, 2655.0)
        * bd.Rot(0, 90, 0)
        * bd.Cylinder(32.0, 108.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    )

    # Integrated Main Oxidizer Valve (MOV) compact rotary actuator dome on -Y flank
    mov_body = bd.Pos(0.0, -210.0, 2655.0) * bd.Rot(90, 0, 0) * bd.Cylinder(44.0, 56.0)
    mov_cap = bd.Pos(0.0, -246.0, 2655.0) * bd.Rot(90, 0, 0) * bd.Cylinder(32.0, 22.0)

    volute = volute + [scroll_tube, scroll_end_cap, fpov_boss, mov_body, mov_cap]

    # Trim strictly flat above z_seat outside R=122 & keep suction bore cleanly open
    seat_trim = bd.Pos(0, 0, z_seat) * (
        bd.Cylinder(280.0, 80.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
        - bd.Cylinder(122.0, 82.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    )
    bore = bd.Pos(0, 0, z0 - 2.0) * bd.Cylinder(
        76.0, (z1 - z0) + 4.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    volute = volute - [seat_trim, bore]

    assert volute.volume > 1e6, f"lox_turbopump_volute invalid volume: {volute.volume}"
    volute.label = "lox_turbopump_volute"
    specs.apply_look(volute, specs.mat_inconel_cast)
    return volute


def _build_bellows_inlet_duct(
    label: str,
    x_c: float,
    y_c: float,
    z_bot: float,
    z_top: float,
    r_in: float,
    r_out: float,
    r_flange: float,
    z_bellows_bot: float,
    z_bellows_top: float,
    n_conv: int = 7,
) -> bd.Part:
    """Build a vertical cryogenic inlet duct with bolted base flange & multi-convolution gimbal bellows."""
    h = z_top - z_bot
    tube = bd.Pos(x_c, y_c, z_bot) * bd.Cylinder(
        r_out, h, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )

    flange_h = 18.0
    bot_flange = bd.Pos(x_c, y_c, z_bot) * bd.Cylinder(
        r_flange, flange_h, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    bolts = []
    r_bc = (r_out + r_flange) / 2.0
    for i in range(12):
        ang = 2.0 * math.pi * i / 12.0
        bx, by = x_c + r_bc * math.cos(ang), y_c + r_bc * math.sin(ang)
        bolts.append(
            bd.Pos(bx, by, z_bot + flange_h)
            * bd.Cylinder(5.5, 9.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
        )

    top_collar = bd.Pos(x_c, y_c, z_top - 16.0) * bd.Cylinder(
        r_out + 14.0, 16.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )

    pitch = (z_bellows_top - z_bellows_bot) / n_conv
    conv_r_minor = pitch * 0.36
    bellows = [
        bd.Pos(x_c, y_c, z_bellows_bot + (i + 0.5) * pitch) * bd.Torus(r_out + 4.5, conv_r_minor)
        for i in range(n_conv)
    ]

    ret_bot = bd.Pos(x_c, y_c, z_bellows_bot - 8.0) * bd.Cylinder(
        r_out + 10.0, 8.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    ret_top = bd.Pos(x_c, y_c, z_bellows_top) * bd.Cylinder(
        r_out + 10.0, 8.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )

    bore = bd.Pos(x_c, y_c, z_bot - 2.0) * bd.Cylinder(
        r_in, h + 4.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )

    duct = (tube + [bot_flange, top_collar, ret_bot, ret_top] + bolts + bellows) - bore
    assert duct.volume > 1e5, f"{label} invalid volume: {duct.volume}"
    duct.label = label
    specs.apply_look(duct, specs.mat_stainless_304l)
    return duct


def _build_fuel_preburner_housing() -> bd.Part:
    """Side-mounted fuel-rich preburner & turbine casing (X=445, Z=2165..2535 mm).

    Flat mating bosses:
      - Hot-Gas Exhaust Boss: flat vertical plane at X = 315.0, Y = 0.0, Z = 2235.0
      - FPOV LOX-Inlet Boss:  flat vertical plane at X = 324.0, Y = +72.0, Z = 2475.0
    """
    cx, cy = specs.CH4_PUMP_X, specs.CH4_PUMP_Y  # (445.0, 0.0)
    z0 = specs.CH4_TURBINE_Z_BOT                  # 2165.0
    z1 = specs.CH4_TURBINE_Z_TOP                  # 2535.0

    # Revolved monolithic pressure vessel with smoothly beveled bottom exhaust dome
    pts = [
        (0.0, z0),
        (78.0, z0),
        (110.0, z0 + 26.0),
        (124.0, z0 + 68.0),
        (124.0, z0 + 165.0),
        (116.0, z0 + 225.0),
        (128.0, z1 - 32.0),
        (134.0, z1 - 24.0),
        (134.0, z1),
        (74.0, z1),
        (74.0, z0 + 95.0),
        (0.0, z0 + 48.0),
    ]
    with bd.BuildPart() as bp:
        with bd.BuildSketch(bd.Plane.XZ):
            bd.Polygon(*pts, align=None)
        bd.revolve(axis=bd.Axis.Z, revolution_arc=360)

    casing = bd.Pos(cx, cy, 0.0) * bp.part

    # Mid stator weld band
    mid_ring = bd.Pos(cx, cy, 0.0) * _revolved_chamfer_ring(95.0, 134.0, 2365.0, 2410.0, 5.0)

    # Flat -X Fuel Hot-Gas Discharge Boss ending cleanly at flat plane X = 315.0 mm, Z = 2235.0 mm
    hgd_x = specs.FUEL_HGD_START[0]  # 315.0
    hgd_z = specs.FUEL_HGD_START[2]  # 2235.0
    hgd_boss = (
        bd.Pos(hgd_x, cy, hgd_z)
        * bd.Rot(0, 90, 0)
        * bd.Cylinder(76.0, (cx - hgd_x), align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    )
    hgd_flange = (
        bd.Pos(hgd_x, cy, hgd_z)
        * bd.Rot(0, 90, 0)
        * bd.Cylinder(82.0, 16.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    )

    # Flat -X FPOV LOX-inlet boss at Y = +72, Z = 2475 ending cleanly at flat plane X = 324.0 mm
    # (At Y=72, outer cylinder wall is at X = 445 - sqrt(128^2 - 72^2) = 339.2, so 324.0 sits 15 mm proud!)
    fpov_in_boss = (
        bd.Pos(324.0, 72.0, 2475.0)
        * bd.Rot(0, 90, 0)
        * bd.Cylinder(28.0, 100.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    )

    # 5 sleek external axial stiffening ribs on outer half
    ribs = []
    with bd.BuildPart() as rbp:
        with bd.BuildSketch(bd.Plane.XZ):
            bd.Polygon(
                (108.0, z0 + 75.0),
                (133.0, z0 + 90.0),
                (133.0, z1 - 40.0),
                (108.0, z1 - 28.0),
                align=None,
            )
        bd.extrude(amount=7.0, both=True)
    r_proto = rbp.part
    for ang in (-90.0, -45.0, 0.0, 45.0, 90.0):
        ribs.append(bd.Pos(cx, cy, 0.0) * bd.Rot(0, 0, ang) * r_proto)

    casing = casing + [mid_ring, hgd_boss, hgd_flange, fpov_in_boss] + ribs

    # Re-bore hot-gas discharge passage cleanly
    hgd_bore = (
        bd.Pos(hgd_x - 2.0, cy, hgd_z)
        * bd.Rot(0, 90, 0)
        * bd.Cylinder(specs.FUEL_HGD_R_IN, 130.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    )
    casing = casing - hgd_bore
    assert casing.volume > 1e6, f"fuel_preburner_housing invalid volume: {casing.volume}"
    casing.label = "fuel_preburner_housing"
    specs.apply_look(casing, specs.mat_inconel_sx500)
    return casing


def _build_ch4_turbopump_volute() -> bd.Part:
    """Side-mounted CH4 centrifugal turbopump scroll volute (X=445, Z=2535..2745 mm).

    Flat mating bosses:
      - Bottom Regen Discharge Flange: flat horizontal plane at Z = 2535.0, centered at (445, -176)
      - OPFV CH4-Bleed Boss:           flat vertical plane at X = 276.0, Y = -62, Z = 2620.0
    """
    cx, cy = specs.CH4_PUMP_X, specs.CH4_PUMP_Y  # (445.0, 0.0)
    z0 = specs.CH4_VOLUTE_Z_BOT                  # 2535.0
    z1 = specs.CH4_VOLUTE_Z_TOP                  # 2745.0

    # Clean revolved volute hub (non-degenerate polygon, no repeated start vertex!)
    pts = [
        (74.0, z0),
        (134.0, z0),
        (140.0, z0 + 22.0),
        (160.0, z0 + 58.0),
        (164.0, specs.CH4_VOLUTE_Z_MID),
        (158.0, z1 - 55.0),
        (134.0, z1 - 22.0),
        (98.0, z1 - 12.0),
        (98.0, z1),
        (64.0, z1),
        (64.0, z0 + 70.0),
    ]
    with bd.BuildPart() as bp:
        with bd.BuildSketch(bd.Plane.XZ):
            bd.Polygon(*pts, align=None)
        bd.revolve(axis=bd.Axis.Z, revolution_arc=360)

    volute = bd.Pos(cx, cy, 0.0) * bp.part

    # Sculpted eccentric scroll collector strictly on outer +Y/+X/-Y arc (ang = +95 deg -> -90 deg),
    # cleanly overlapping the volute hub radially (no tangent grazing!) & strictly inside Z in [2595, 2685]
    scroll_pts = []
    n_s = 16
    for i in range(n_s):
        ang = math.radians(95.0 - 185.0 * (i / (n_s - 1)))
        r_c = 134.0 + 42.0 * (i / (n_s - 1))  # 134 -> 176 mm at -90 deg (Y = -176.0!)
        scroll_pts.append(bd.Vector(cx + r_c * math.cos(ang), cy + r_c * math.sin(ang), specs.CH4_VOLUTE_Z_MID))
    scroll_path = bd.Edge.make_spline(scroll_pts)
    s_plane = bd.Plane(origin=scroll_path.position_at(0.0), z_dir=scroll_path.tangent_at(0.0))
    scroll_tube = bd.sweep(s_plane * bd.Face(bd.Wire.make_circle(34.0)), path=scroll_path)
    scroll_cap = bd.Pos(scroll_pts[-1]) * bd.Sphere(34.0)

    # Downward discharge boss at (445, -176, 2535..2640) — well clear of fuel_preburner_housing (R=134)!
    disch_boss = bd.Pos(cx, -176.0, z0) * bd.Cylinder(
        30.0, specs.CH4_VOLUTE_Z_MID - z0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    disch_flange = bd.Pos(cx, -176.0, z0) * bd.Cylinder(
        39.0, 14.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )

    # Flat -X OPFV high-pressure CH4 bleed boss (at Y=-62, Z=2620, ends cleanly at flat plane X=276.0)
    # At Y=-62, volute outer X is 445 - sqrt(164^2 - 62^2) = 293.2, so X=276.0 stands 17 mm proud!
    opfv_bleed = (
        bd.Pos(276.0, -62.0, 2620.0)
        * bd.Rot(0, 90, 0)
        * bd.Cylinder(26.0, 120.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    )

    # Integrated Main Fuel Valve (MFV) compact rotary actuator dome tucked cleanly inside R=650 mm envelope
    mfv_body = bd.Pos(cx + 150.0, 0.0, specs.CH4_VOLUTE_Z_MID) * bd.Rot(0, 90, 0) * bd.Cylinder(36.0, 48.0)
    mfv_cap = bd.Pos(cx + 180.0, 0.0, specs.CH4_VOLUTE_Z_MID) * bd.Rot(0, 90, 0) * bd.Cylinder(26.0, 18.0)

    volute = volute + [scroll_tube, scroll_cap, disch_boss, disch_flange, opfv_bleed, mfv_body, mfv_cap]

    # Open central suction bore
    bore = bd.Pos(cx, cy, z0 - 2.0) * bd.Cylinder(
        specs.CH4_INLET_R_IN, (z1 - z0) + 4.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    volute = volute - bore

    assert volute.volume > 1e6, f"ch4_turbopump_volute invalid volume: {volute.volume}"
    volute.label = "ch4_turbopump_volute"
    specs.apply_look(volute, specs.mat_inconel_cast)
    return volute


def _build_fuel_hot_gas_duct() -> bd.Part:
    """Iconic Raptor 3 thick-walled regeneratively-cooled Fuel-Rich Hot-Gas Crossover Duct.

    Clean multi-section ruled/smooth loft strictly between exact flat vertical mating planes
    X = 250.0 (Z=2205) and X = 315.0 (Z=2235). Guaranteed positive volume & zero self-intersection.
    """
    x0, y0, z0 = specs.FUEL_HGD_END    # (250.0, 0.0, 2205.0)
    x1, y1, z1 = specs.FUEL_HGD_START  # (315.0, 0.0, 2235.0)
    r_out = specs.FUEL_HGD_R_OUT       # 74.0
    r_in = specs.FUEL_HGD_R_IN         # 56.0

    # Smooth 5-section vertical-circle loft bridging (250, 2205) -> (315, 2235)
    outer_faces = []
    inner_faces = []
    n_sec = 5
    for i in range(n_sec):
        t = i / (n_sec - 1)
        x = x0 + (x1 - x0) * t
        s = 0.5 * (1.0 - math.cos(math.pi * t))
        z = z0 + (z1 - z0) * s
        pl = bd.Plane(origin=(x, 0.0, z), z_dir=(1, 0, 0))
        outer_faces.append(pl * bd.Face(bd.Wire.make_circle(r_out)))
        inner_faces.append(pl * bd.Face(bd.Wire.make_circle(r_in)))

    outer_body = bd.loft(outer_faces)
    inner_bore = bd.loft(inner_faces)

    # Crisp end weld collars strictly inside X in [250.0, 315.0]
    flange_lo = (
        bd.Pos(x0, 0.0, z0)
        * bd.Rot(0, 90, 0)
        * bd.Cylinder(r_out + 8.0, 12.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    )
    flange_hi = (
        bd.Pos(x1 - 12.0, 0.0, z1)
        * bd.Rot(0, 90, 0)
        * bd.Cylinder(r_out + 8.0, 12.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    )

    # Slightly extend inner bore ends by 2 mm for clean open through-cut
    ext_lo = (
        bd.Pos(x0 - 2.0, 0.0, z0)
        * bd.Rot(0, 90, 0)
        * bd.Cylinder(r_in, 16.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    )
    ext_hi = (
        bd.Pos(x1 - 14.0, 0.0, z1)
        * bd.Rot(0, 90, 0)
        * bd.Cylinder(r_in, 16.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    )

    duct = (outer_body + [flange_lo, flange_hi]) - (inner_bore + [ext_lo, ext_hi])
    assert duct.volume > 1e5, f"fuel_hot_gas_duct invalid volume: {duct.volume}"
    duct.label = "fuel_hot_gas_duct"
    specs.apply_look(duct, specs.mat_inconel_cast)
    return duct


def _build_ch4_regen_feed_duct() -> bd.Part:
    """High-pressure CH4 discharge pipe from CH4 volute down into MCC upper regen manifold.

    Starts flush on flat horizontal flange at (445, -176, 2535.0) — well outside fuel_preburner_housing
    (R=134 -> 14 mm radial air gap!) — and sweeps cleanly into MCC upper regen collar (R=272, Z=2064).
    """
    pipe_r = 26.0
    r_mcc_m = specs.R_MCC_UPPER_MANIFOLD  # 272.0 mm
    az_t = math.radians(-35.0)
    ca, sa = math.cos(az_t), math.sin(az_t)
    p_mcc_elbow = bd.Vector((r_mcc_m + 42.0) * ca, (r_mcc_m + 42.0) * sa, 2064.0)

    p0 = bd.Vector(specs.CH4_PUMP_X, -176.0, specs.CH4_VOLUTE_Z_BOT)  # (445, -176, 2535)
    p1 = bd.Vector(specs.CH4_PUMP_X, -184.0, 2410.0)
    p2 = bd.Vector(425.0, -210.0, 2235.0)
    p3 = bd.Vector(348.0, -205.0, 2100.0)

    path = bd.Edge.make_spline([p0, p1, p2, p3, p_mcc_elbow])
    s_plane = bd.Plane(origin=p0, z_dir=bd.Vector(0, 0, -1))
    tube = bd.sweep(s_plane * bd.Face(bd.Wire.make_circle(pipe_r)), path=path)

    # Top mating flange strictly below Z = 2535.0
    top_flange = bd.Pos(p0.X, p0.Y, p0.Z - 14.0) * bd.Cylinder(
        pipe_r + 12.0, 14.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    elbow_ball = bd.Pos(p_mcc_elbow) * bd.Sphere(pipe_r)
    stub_len = 48.0
    stub = (
        bd.Rot(0, 0, math.degrees(az_t))
        * bd.Pos(r_mcc_m + stub_len / 2.0 - 4.0, 0.0, 2064.0)
        * bd.Rot(0, 90, 0)
        * bd.Cylinder(pipe_r, stub_len)
    )

    mid_pt = path.position_at(0.50)
    mid_tan = path.tangent_at(0.50)
    mid_ring = bd.extrude(
        bd.Plane(origin=mid_pt, z_dir=mid_tan) * bd.Face(bd.Wire.make_circle(pipe_r + 6.5)),
        amount=14.0,
        both=True,
    )

    trim_mcc = bd.Pos(0, 0, 2064.0) * bd.Cylinder(r_mcc_m, 140.0)
    trim_top = bd.Pos(p0.X, p0.Y, p0.Z) * bd.Cylinder(70.0, 30.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))

    duct = (tube + [top_flange, elbow_ball, stub, mid_ring]) - [trim_mcc, trim_top]
    assert duct.volume > 1e5, f"ch4_regen_feed_duct invalid volume: {duct.volume}"
    duct.label = "ch4_regen_feed_duct"
    specs.apply_look(duct, specs.mat_stainless_304l)
    return duct


def _build_crossover_valve_manifold(
    label: str,
    p_start: tuple[float, float, float],
    p_end: tuple[float, float, float],
    pipe_r: float,
    valve_up: bool,
) -> bd.Part:
    """Compact rigid Raptor 3 inter-pump crossover duct with inline rotary control valve turret.

    Strictly bounded inside X in [p_start[0], p_end[0]] between exact flat vertical mating planes.
    """
    # Leave a realistic 0.5 mm cryogenic C-seal flange gap at both ends (avoids coplanar OCCT grazing)
    gap = 0.5
    x0, y0, z0 = p_start[0] + gap, p_start[1], p_start[2]
    x1, y1, z1 = p_end[0] - gap, p_end[1], p_end[2]
    # Keep the Bezier sweep strictly inside the analytical end flanges
    xs0 = x0 + 5.0
    xs1 = x1 - 5.0
    dx = xs1 - xs0
    p0 = bd.Vector(xs0, y0, z0)
    p1 = bd.Vector(xs0 + dx * 0.35, y0 + (y1 - y0) * 0.25, z0)
    p2 = bd.Vector(xs0 + dx * 0.65, y0 + (y1 - y0) * 0.75, z1)
    p3 = bd.Vector(xs1, y1, z1)

    path = bd.Edge.make_bezier(p0, p1, p2, p3)
    sec = bd.Plane(origin=p0, z_dir=bd.Vector(1, 0, 0)) * bd.Face(bd.Wire.make_circle(pipe_r))
    tube = bd.sweep(sec, path=path)

    fl_0 = bd.Pos(x0, y0, z0) * bd.Rot(0, 90, 0) * bd.Cylinder(
        pipe_r + 7.5, 11.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    fl_1 = bd.Pos(x1 - 11.0, y1, z1) * bd.Rot(0, 90, 0) * bd.Cylinder(
        pipe_r + 7.5, 11.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )

    vm = path.position_at(0.5)
    v_dir = 1.0 if valve_up else -1.0
    v_body = bd.Pos(vm) * bd.Cylinder(pipe_r + 10.0, 52.0)
    v_cap = bd.Pos(vm.X, vm.Y, vm.Z + v_dir * 38.0) * bd.Cylinder(pipe_r + 3.0, 30.0)

    part = tube + [fl_0, fl_1, v_body, v_cap]

    assert part.volume > 1e4, f"{label} invalid volume: {part.volume}"
    part.label = label
    specs.apply_look(part, specs.mat_thermal_gold)
    return part


def _build_engine_controller_pod() -> bd.Part:
    """Compact armored CNC-ribbed titanium avionics & engine controller pod on -X powerhead flank."""
    x_mount = -194.0
    depth = 74.0
    width = 114.0
    height = 186.0
    zc = 2425.0

    body = bd.Pos(x_mount - depth / 2.0, 0.0, zc) * bd.Box(depth, width, height)
    lid = bd.Pos(x_mount - depth - 6.0, 0.0, zc) * bd.Box(12.0, width - 12.0, height - 14.0)

    fins = [
        bd.Pos(x_mount - depth - 15.0, 0.0, zc - 64.0 + i * 32.0) * bd.Box(8.0, width - 22.0, 8.0)
        for i in range(5)
    ]

    conns = [
        bd.Pos(x_mount - depth / 2.0, sy, zc + height / 2.0)
        * bd.Cylinder(13.0, 24.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
        for sy in (-28.0, 28.0)
    ]

    pod = body + [lid] + fins + conns
    pod.label = "engine_controller_pod"
    specs.apply_look(pod, specs.mat_actuator_dark)
    return pod


@model
def turbopumps():
    """Complete SpaceX Raptor 3 FFSC Powerhead: LOX & CH4 Turbopumps, Preburners & Manifolds."""
    ox_pb = _build_ox_preburner_housing()
    lox_vol = _build_lox_turbopump_volute()
    lox_inlet = _build_bellows_inlet_duct(
        label="lox_inlet_duct",
        x_c=0.0,
        y_c=0.0,
        z_bot=specs.Z_LOX_VOLUTE_TOP,
        z_top=2942.0,
        r_in=specs.LOX_INLET_R_IN,
        r_out=specs.LOX_INLET_R_OUT,
        r_flange=115.0,
        z_bellows_bot=2814.0,
        z_bellows_top=2920.0,
        n_conv=7,
    )

    fuel_pb = _build_fuel_preburner_housing()
    ch4_vol = _build_ch4_turbopump_volute()
    ch4_inlet = _build_bellows_inlet_duct(
        label="ch4_inlet_duct",
        x_c=specs.CH4_INLET_X,
        y_c=0.0,
        z_bot=specs.CH4_VOLUTE_Z_TOP,
        z_top=2942.0,
        r_in=specs.CH4_INLET_R_IN,
        r_out=specs.CH4_INLET_R_OUT,
        r_flange=96.0,
        z_bellows_bot=2814.0,
        z_bellows_top=2920.0,
        n_conv=7,
    )

    fuel_hgd = _build_fuel_hot_gas_duct()
    ch4_regen = _build_ch4_regen_feed_duct()

    # Exact flat vertical mating planes:
    #   FPOV: X=228.0 (lox_vol boss) -> X=324.0 (fuel_pb boss)
    #   OPFV: X=192.0 (ox_pb boss)   -> X=276.0 (ch4_vol bleed boss)
    fpov_duct = _build_crossover_valve_manifold(
        label="fpov_crossover_manifold",
        p_start=(228.0, 118.0, 2655.0),
        p_end=(324.0, 72.0, 2475.0),
        pipe_r=19.0,
        valve_up=True,
    )
    opfv_duct = _build_crossover_valve_manifold(
        label="opfv_crossover_manifold",
        p_start=(192.0, -62.0, 2475.0),
        p_end=(276.0, -62.0, 2620.0),
        pipe_r=17.0,
        valve_up=False,
    )

    ctrl_pod = _build_engine_controller_pod()

    return bd.Compound(
        children=[
            ox_pb,
            lox_vol,
            lox_inlet,
            fuel_pb,
            ch4_vol,
            ch4_inlet,
            fuel_hgd,
            ch4_regen,
            fpov_duct,
            opfv_duct,
            ctrl_pod,
        ],
        label="turbopumps",
    )


if __name__ == "__main__":
    turbopumps()
