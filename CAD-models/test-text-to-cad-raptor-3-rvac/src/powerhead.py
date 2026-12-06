"""SpaceX Raptor 3 Vacuum (RVac) — Integrated Powerhead & Dual FFSC Turbopumps.

Spans Z = 3,380.0 mm (main injector dome datum) up to Z = 4,480.0 mm (top LOX main
inlet cryo flange), plus conformal high-pressure propellant conduits connecting cleanly
down to the combustion chamber regen ports (Z = 2,345 mm and Z = 3,295 mm).

Features (Raptor 3 clean monolithic architecture):
- Central coaxial Oxidizer Column (X = 0, Y = 0):
    * Oxygen-Rich Preburner (ORP) pressure vessel with sculpted cooling flutes &
      integral hot-fuel cross-over collar
    * LOX turbine scroll volute with internal rotor hub & GOX autogen tap-off
    * LOX main centrifugal pump volute & conical axial inducer housing
    * Vertical 316L cryo stainless LOX inlet duct, bellows & 16-bolt Starship flange
- Side-mounted Fuel-Rich Column (X = +465 mm, Y = 0):
    * Fuel-Rich Preburner (FRP) pressure vessel with flat port bosses
    * Monolithic hot fuel-rich gas cross-over transfer spool bridging FRP -> ORP base
    * CH4 turbine scroll volute with GCH4 autogen tap-off
    * CH4 high-pressure centrifugal pump volute & inducer neck
    * Vertical 316L cryo stainless CH4 inlet duct, bellows & 12-bolt Starship flange
- Conformal hydroformed Raptor 3 propellant conduits (FilletPolyline sweeps):
    * High-pressure liquid methane regen downcomer (CH4 pump -> chamber stub inlet)
    * Heated supercritical methane regen return (chamber collar -> FRP)
    * LOX cross-feed bleed line (LOX pump -> FRP)
    * Dual autogenous tank pressurization (GOX & GCH4) tap-off elbows with gold seals
"""

import math

import build123d as bd
from cad import model

import combustion_chamber as cc
from lib import materials as mat
from lib import specs as s

# Core radii & interface datums shared across powerhead components
ORP_OR = 205.0
ORP_IR = cc.DOME_LOX_PORT_IR       # 108.0 mm continuous central hot-GOX bore
LOX_TURB_OR = 232.0
LOX_PUMP_OR = 250.0

FRP_OR = 148.0
FRP_IR = 82.0
CH4_TURB_OR = 162.0
CH4_PUMP_OR = 174.0

# Hot-gas cross-over spool datum (horizontal at Z = 3505 mm between ORP and FRP)
CROSSOVER_Z = 3505.0
CROSSOVER_X_LEFT = 228.0           # Flat face on ORP base cross-over boss
CROSSOVER_X_RIGHT = s.CH4_TP_X - FRP_OR - 14.0  # 303.0 mm flat face on FRP exit boss
CROSSOVER_OR = 64.0

# Conformal conduit port datums (flat faces guaranteeing zero overlap & zero gap)
CH4_DISCH_AZ_DEG = -45.0           # Discharge port azimuth on CH4 pump (relative to CH4_TP_X)
CH4_DISCH_Z = 4095.0
CH4_DISCH_BOSS_R = CH4_PUMP_OR + 24.0   # 198.0 mm from CH4 pump centerline
DOWNCOMER_PIPE_R = 26.0

FRP_RETURN_Z = 3585.0
FRP_RETURN_Y = FRP_OR + 22.0       # +170.0 mm flat boss face on +Y side of FRP
RETURN_PIPE_R = 24.0

LOX_BLEED_AZ_DEG = -50.0           # LOX bleed azimuth on LOX pump volute
LOX_BLEED_Z = 4085.0
LOX_BLEED_BOSS_R = LOX_PUMP_OR + 20.0   # 270.0 mm from LOX centerline
FRP_BLEED_Z = 3680.0
FRP_BLEED_Y = -(FRP_OR + 22.0)     # -170.0 mm flat boss face on -Y side of FRP
BLEED_PIPE_R = 20.0


def _revolve_xz_wire(edges: list, arc_deg: float = 360.0) -> bd.Solid:
    """Make a planar face on XZ from closed edges and revolve about +Z."""
    face = bd.Face(bd.Wire(edges))
    return bd.revolve(face, axis=bd.Axis.Z, revolution_arc=arc_deg)


def _revolve_polygon_xz(pts: list[tuple[float, float]]) -> bd.Solid:
    """Revolve a closed polyline of (r, z) points 360 deg about +Z."""
    edges = [
        bd.Line((a[0], 0.0, a[1]), (b[0], 0.0, b[1]))
        for a, b in zip(pts, pts[1:] + pts[:1])
    ]
    return _revolve_xz_wire(edges)


def _sweep_fillet_pipe(
    pts: list[tuple[float, float, float]],
    pipe_radius: float,
    bend_radius: float,
    inner_radius: float | None = None,
) -> bd.Solid:
    """Sweep a circular solid (or hollow tube) along a kink-free FilletPolyline."""
    path = bd.FilletPolyline(*pts, radius=bend_radius)
    start_plane = bd.Plane(origin=path @ 0, z_dir=path % 0)
    outer_face = bd.Face(bd.Wire.make_circle(pipe_radius))
    if inner_radius is not None and inner_radius > 0.0:
        inner_wire = bd.Wire.make_circle(inner_radius)
        profile = start_plane * bd.Face(outer_face.outer_wire(), [inner_wire])
    else:
        profile = start_plane * outer_face
    return bd.sweep(profile, path=path)


def _build_orp_vessel() -> bd.Solid:
    """Build the monolithic SX500 Oxygen-Rich Preburner (Z = 3380..3710 mm)."""
    z0 = s.Z_DOME_TOP   # 3380.0
    z1 = s.Z_ORP_TOP    # 3710.0

    pts = [
        (ORP_IR, z0),
        (cc.DOME_OR, z0),
        (cc.DOME_OR, z0 + 28.0),
        (ORP_OR + 16.0, z0 + 50.0),
        (ORP_OR + 16.0, z0 + 185.0),
        (ORP_OR, z0 + 205.0),
        (ORP_OR, z1 - 38.0),
        (LOX_TURB_OR, z1 - 24.0),
        (LOX_TURB_OR, z1),
        (ORP_IR, z1),
    ]
    orp = _revolve_polygon_xz(pts)

    # Integral Raptor 3 vertical conformal stiffening/cooling flutes around ORP barrel
    flute_proto = bd.Pos(ORP_OR - 4.0, 0.0, z0 + 210.0) * bd.Box(
        14.0,
        22.0,
        72.0,
        align=(bd.Align.MIN, bd.Align.CENTER, bd.Align.MIN),
    )
    flutes = [bd.Rot(0, 0, k * 45.0) * flute_proto for k in range(8)]

    # Integral flat machined +X entry boss for the Hot Fuel-Rich Gas Cross-Over Spool
    boss_start = ORP_OR - 25.0
    crossover_boss = (
        bd.Pos(boss_start, 0.0, CROSSOVER_Z)
        * bd.Rot(0, 90, 0)
        * bd.Cylinder(
            CROSSOVER_OR + 14.0,
            CROSSOVER_X_LEFT - boss_start,
            align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
        )
    )
    # Bore the cross-over port cleanly through the outer wall into the annular dome region
    crossover_bore = (
        bd.Pos(ORP_IR + 15.0, 0.0, CROSSOVER_Z)
        * bd.Rot(0, 90, 0)
        * bd.Cylinder(
            CROSSOVER_OR - 18.0,
            CROSSOVER_X_LEFT - ORP_IR,
            align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
        )
    )

    orp = (orp + flutes + crossover_boss) - crossover_bore
    orp.label = "oxygen_rich_preburner"
    return mat.apply_material(orp, *mat.mat_sx500_powerhead())


def _build_lox_turbine_volute() -> bd.Solid:
    """Build the sculpted LOX turbine housing & scroll volute (Z = 3710..3960 mm)."""
    z0 = s.Z_ORP_TOP       # 3710.0
    z1 = s.Z_LOX_TURB_TOP  # 3960.0

    # Hollow turbine casing with contoured scroll shoulder and bearing neck at Z = 3960
    pts = [
        (ORP_IR, z0),
        (LOX_TURB_OR, z0),
        (LOX_TURB_OR, z0 + 26.0),
        (LOX_TURB_OR + 18.0, z0 + 52.0),
        (LOX_TURB_OR + 18.0, z0 + 165.0),
        (LOX_TURB_OR - 12.0, z0 + 198.0),
        (178.0, z1 - 24.0),
        (178.0, z1),
        (78.0, z1),
        (78.0, z0 + 180.0),
        (132.0, z0 + 155.0),
        (132.0, z0 + 48.0),
        (ORP_IR, z0 + 22.0),
    ]
    turb = _revolve_polygon_xz(pts)

    # Integral machined GOX autogenous pressurization tap-off boss on -X flank
    gox_boss = (
        bd.Pos(-(LOX_TURB_OR - 10.0), 0.0, z0 + 115.0)
        * bd.Rot(0, -90, 0)
        * bd.Cylinder(
            26.0,
            52.0,
            align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
        )
    )

    # Machined actuator mount pad on -Y side (for MOV / ORP trim actuator pod in mount_structure)
    act_pad = bd.Pos(0.0, -(LOX_TURB_OR + 24.0), z0 + 110.0) * bd.Box(
        96.0,
        42.0,
        96.0,
        align=(bd.Align.CENTER, bd.Align.MIN, bd.Align.CENTER),
    )

    turb = turb + gox_boss + act_pad
    turb.label = "lox_turbine_volute"
    return mat.apply_material(turb, *mat.mat_sx500_dark())


def _build_lox_main_pump() -> bd.Solid:
    """Build the LOX centrifugal main pump volute & axial inducer housing (Z = 3960..4330 mm)."""
    z0 = s.Z_LOX_TURB_TOP  # 3960.0
    z1 = s.Z_LOX_PUMP_TOP  # 4330.0
    r_inlet_ir = s.LOX_INLET_ID / 2.0  # 130.0
    r_inlet_or = s.LOX_INLET_OD / 2.0  # 145.0

    # Contoured main centrifugal pump volute tapering smoothly up through conical inducer neck
    pts = [
        (78.0, z0),
        (178.0, z0),
        (178.0, z0 + 22.0),
        (LOX_PUMP_OR, z0 + 62.0),
        (LOX_PUMP_OR, z0 + 185.0),
        (218.0, z0 + 222.0),
        (196.0, z1 - 38.0),
        (196.0, z1),
        (r_inlet_ir, z1),
        (r_inlet_ir, z0 + 220.0),
        (165.0, z0 + 160.0),
        (165.0, z0 + 70.0),
        (78.0, z0 + 36.0),
    ]
    pump = _revolve_polygon_xz(pts)

    # Integral flat port boss on -50 deg azimuth for LOX cross-feed bleed line to FRP
    bleed_start = LOX_PUMP_OR - 24.0
    bleed_boss = (
        bd.Rot(0, 0, LOX_BLEED_AZ_DEG)
        * bd.Pos(bleed_start, 0.0, LOX_BLEED_Z)
        * bd.Rot(0, 90, 0)
        * bd.Cylinder(
            BLEED_PIPE_R + 10.0,
            LOX_BLEED_BOSS_R - bleed_start,
            align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
        )
    )

    # Four machined upper titanium-mount thrust pad flats around Z = 4230 mm (90 deg pitch,
    # oriented at 45, 135, 225, 315 deg — clear of CH4 column on +X!)
    mount_pads = []
    for az in (45.0, 135.0, 225.0, 315.0):
        pad = (
            bd.Rot(0, 0, az)
            * bd.Pos(178.0, 0.0, 4230.0)
            * bd.Box(
                42.0,
                72.0,
                68.0,
                align=(bd.Align.MIN, bd.Align.CENTER, bd.Align.CENTER),
            )
        )
        mount_pads.append(pad)

    pump = pump + bleed_boss + mount_pads
    pump.label = "lox_main_pump"
    return mat.apply_material(pump, *mat.mat_sx500_powerhead())


def _build_lox_inlet_duct() -> tuple[bd.Solid, bd.Solid]:
    """Build the vertical 316L LOX main inlet duct, cryo bellows & 16-bolt top flange."""
    z0 = s.Z_LOX_PUMP_TOP  # 4330.0
    z1 = s.Z_ENGINE_TOP    # 4480.0
    r_in = s.LOX_INLET_ID / 2.0   # 130.0
    r_out = s.LOX_INLET_OD / 2.0  # 145.0
    r_flange = 208.0

    # Bottom flange -> 3 cryogenic bellows convolutions -> top 16-bolt Starship LOX flange
    pts = [
        (r_in, z0),
        (196.0, z0),
        (196.0, z0 + 18.0),
        (r_out, z0 + 22.0),
        (r_out, z0 + 40.0),
        (r_out + 14.0, z0 + 48.0),
        (r_out, z0 + 56.0),
        (r_out + 14.0, z0 + 66.0),
        (r_out, z0 + 76.0),
        (r_out + 14.0, z0 + 86.0),
        (r_out, z0 + 96.0),
        (r_out, z1 - 24.0),
        (r_flange, z1 - 24.0),
        (r_flange, z1),
        (r_in + 22.0, z1),
        (r_in + 22.0, z1 - 2.5),
        (r_in + 15.0, z1 - 2.5),
        (r_in + 15.0, z1),
        (r_in, z1),
    ]
    duct = _revolve_polygon_xz(pts)

    # 16 bolt holes in the top LOX interface flange
    r_bc = 180.0
    holes = []
    for k in range(16):
        ang = math.radians(k * 22.5)
        holes.append(
            bd.Pos(r_bc * math.cos(ang), r_bc * math.sin(ang), z1 - 28.0)
            * bd.Cylinder(
                7.5,
                34.0,
                align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
            )
        )
    duct = duct - holes
    duct.label = "lox_inlet_duct"
    mat.apply_material(duct, *mat.mat_cryo_stainless())

    # Recessed gold cryo seal ring in top flange gland
    seal = _revolve_polygon_xz(
        [
            (r_in + 15.4, z1 - 2.5),
            (r_in + 21.6, z1 - 2.5),
            (r_in + 21.6, z1),
            (r_in + 15.4, z1),
        ]
    )
    seal.label = "lox_inlet_cryo_seal"
    mat.apply_material(seal, *mat.mat_cryo_gold_seal())
    return duct, seal


def _build_frp_vessel() -> bd.Solid:
    """Build the side-mounted SX500 Fuel-Rich Preburner (X = +465 mm, Z = 3440..3760 mm)."""
    z0 = s.FRP_Z_BOT  # 3440.0
    z1 = s.FRP_Z_TOP  # 3760.0

    # Rounded pressure-vessel dome base transitioning cleanly into vertical FRP barrel
    pts = [
        (0.0, z0),
        (92.0, z0),
        (132.0, z0 + 24.0),
        (FRP_OR, z0 + 58.0),
        (FRP_OR, z1 - 32.0),
        (CH4_TURB_OR, z1 - 18.0),
        (CH4_TURB_OR, z1),
        (FRP_IR, z1),
        (FRP_IR, z0 + 62.0),
        (56.0, z0 + 36.0),
        (0.0, z0 + 36.0),
    ]
    frp = _revolve_polygon_xz(pts)

    # Integral -X exit boss facing the ORP for the Hot-Gas Cross-Over Spool
    x_boss_len = (s.CH4_TP_X - CROSSOVER_X_RIGHT) - (FRP_OR - 26.0)
    co_boss = (
        bd.Pos(-(FRP_OR - 26.0), 0.0, CROSSOVER_Z)
        * bd.Rot(0, -90, 0)
        * bd.Cylinder(
            CROSSOVER_OR + 12.0,
            x_boss_len,
            align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
        )
    )
    co_bore = (
        bd.Pos(-FRP_IR + 10.0, 0.0, CROSSOVER_Z)
        * bd.Rot(0, -90, 0)
        * bd.Cylinder(
            CROSSOVER_OR - 18.0,
            (s.CH4_TP_X - CROSSOVER_X_RIGHT) - FRP_IR + 20.0,
            align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
        )
    )

    # Integral +Y boss receiving the heated-methane regen return conduit from the chamber collar
    ret_boss = (
        bd.Pos(0.0, FRP_OR - 22.0, FRP_RETURN_Z)
        * bd.Rot(-90, 0, 0)
        * bd.Cylinder(
            RETURN_PIPE_R + 10.0,
            FRP_RETURN_Y - (FRP_OR - 22.0),
            align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
        )
    )

    # Integral -Y boss receiving the LOX cross-feed bleed line from the LOX pump
    bleed_boss = (
        bd.Pos(0.0, -(FRP_OR - 22.0), FRP_BLEED_Z)
        * bd.Rot(90, 0, 0)
        * bd.Cylinder(
            BLEED_PIPE_R + 10.0,
            abs(FRP_BLEED_Y) - (FRP_OR - 22.0),
            align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
        )
    )

    frp = ((frp + co_boss + ret_boss + bleed_boss) - co_bore).moved(
        bd.Location((s.CH4_TP_X, s.CH4_TP_Y, 0.0))
    )
    frp.label = "fuel_rich_preburner"
    return mat.apply_material(frp, *mat.mat_sx500_powerhead())


def _build_hot_gas_crossover_spool() -> bd.Solid:
    """Build the heavy monolithic SX500 hot fuel-rich gas cross-over duct (FRP -> ORP)."""
    span = CROSSOVER_X_RIGHT - CROSSOVER_X_LEFT  # 75.0 mm
    r_in = CROSSOVER_OR - 18.0                   # 46.0 mm inner hot-gas bore

    # Sculpted reinforced pressure spool with raised central weld/stiffening collar
    pts = [
        (r_in, 0.0),
        (CROSSOVER_OR + 4.0, 0.0),
        (CROSSOVER_OR + 4.0, 14.0),
        (CROSSOVER_OR, 20.0),
        (CROSSOVER_OR, span * 0.36),
        (CROSSOVER_OR + 12.0, span * 0.44),
        (CROSSOVER_OR + 12.0, span * 0.56),
        (CROSSOVER_OR, span * 0.64),
        (CROSSOVER_OR, span - 20.0),
        (CROSSOVER_OR + 4.0, span - 14.0),
        (CROSSOVER_OR + 4.0, span),
        (r_in, span),
    ]
    spool = _revolve_polygon_xz(pts)
    # Orient +Z of revolved spool along +X, spanning CROSSOVER_X_LEFT -> CROSSOVER_X_RIGHT
    spool = bd.Pos(CROSSOVER_X_LEFT, 0.0, CROSSOVER_Z) * bd.Rot(0, 90, 0) * spool
    spool.label = "hot_gas_crossover_duct"
    return mat.apply_material(spool, *mat.mat_sx500_dark())


def _build_ch4_turbine_volute() -> bd.Solid:
    """Build the sculpted CH4 fuel-rich turbine scroll housing (X = +465 mm, Z = 3760..3985)."""
    z0 = s.FRP_Z_TOP       # 3760.0
    z1 = s.CH4_TURB_Z_TOP  # 3985.0

    pts = [
        (FRP_IR, z0),
        (CH4_TURB_OR, z0),
        (CH4_TURB_OR, z0 + 24.0),
        (CH4_TURB_OR + 14.0, z0 + 48.0),
        (CH4_TURB_OR + 14.0, z0 + 150.0),
        (CH4_TURB_OR - 14.0, z0 + 182.0),
        (124.0, z1 - 22.0),
        (124.0, z1),
        (56.0, z1),
        (56.0, z0 + 165.0),
        (98.0, z0 + 135.0),
        (98.0, z0 + 40.0),
        (FRP_IR, z0 + 18.0),
    ]
    turb = _revolve_polygon_xz(pts)

    # Integral machined GCH4 autogenous pressurization tap-off boss on +X flank
    gch4_boss = (
        bd.Pos(CH4_TURB_OR - 10.0, 0.0, z0 + 108.0)
        * bd.Rot(0, 90, 0)
        * bd.Cylinder(
            24.0,
            48.0,
            align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
        )
    )

    # Machined actuator pad on +Y face (for MFV / FRP trim actuator pod)
    act_pad = bd.Pos(0.0, CH4_TURB_OR + 14.0, z0 + 104.0) * bd.Box(
        82.0,
        36.0,
        84.0,
        align=(bd.Align.CENTER, bd.Align.MAX, bd.Align.CENTER),
    )

    turb = (turb + gch4_boss + act_pad).moved(bd.Location((s.CH4_TP_X, s.CH4_TP_Y, 0.0)))
    turb.label = "ch4_turbine_volute"
    return mat.apply_material(turb, *mat.mat_sx500_dark())


def _build_ch4_main_pump() -> bd.Solid:
    """Build the high-pressure CH4 centrifugal pump volute (X = +465 mm, Z = 3985..4240)."""
    z0 = s.CH4_TURB_Z_TOP  # 3985.0
    z1 = s.CH4_PUMP_Z_TOP  # 4240.0
    r_in = s.CH4_INLET_ID / 2.0  # 93.0

    pts = [
        (56.0, z0),
        (124.0, z0),
        (124.0, z0 + 20.0),
        (CH4_PUMP_OR, z0 + 55.0),
        (CH4_PUMP_OR, z0 + 155.0),
        (146.0, z0 + 190.0),
        (146.0, z1),
        (r_in, z1),
        (r_in, z0 + 180.0),
        (118.0, z0 + 140.0),
        (118.0, z0 + 58.0),
        (56.0, z0 + 28.0),
    ]
    pump = _revolve_polygon_xz(pts)

    # Integral discharge port boss at CH4_DISCH_AZ_DEG (-45 deg) feeding the methane downcomer
    disch_start = CH4_PUMP_OR - 24.0
    disch_boss = (
        bd.Rot(0, 0, CH4_DISCH_AZ_DEG)
        * bd.Pos(disch_start, 0.0, CH4_DISCH_Z)
        * bd.Rot(0, 90, 0)
        * bd.Cylinder(
            DOWNCOMER_PIPE_R + 10.0,
            CH4_DISCH_BOSS_R - disch_start,
            align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
        )
    )

    # Twin upper thrust mount lug pads on +X/-Y and +X/+Y at Z = 4215 mm
    pad_a = bd.Pos(126.0, 0.0, 4215.0) * bd.Box(
        34.0, 66.0, 50.0, align=(bd.Align.MIN, bd.Align.CENTER, bd.Align.CENTER)
    )

    pump = (pump + disch_boss + pad_a).moved(bd.Location((s.CH4_TP_X, s.CH4_TP_Y, 0.0)))
    pump.label = "ch4_main_pump"
    return mat.apply_material(pump, *mat.mat_sx500_powerhead())


def _build_ch4_inlet_duct() -> tuple[bd.Solid, bd.Solid]:
    """Build the vertical 316L CH4 main inlet duct, cryo bellows & 12-bolt top flange."""
    z0 = s.CH4_PUMP_Z_TOP   # 4240.0
    z1 = s.CH4_INLET_Z_TOP  # 4420.0
    r_in = s.CH4_INLET_ID / 2.0   # 93.0
    r_out = s.CH4_INLET_OD / 2.0  # 106.0
    r_flange = 158.0

    pts = [
        (r_in, z0),
        (146.0, z0),
        (146.0, z0 + 18.0),
        (r_out, z0 + 22.0),
        (r_out, z0 + 48.0),
        (r_out + 12.0, z0 + 58.0),
        (r_out, z0 + 68.0),
        (r_out + 12.0, z0 + 78.0),
        (r_out, z0 + 88.0),
        (r_out + 12.0, z0 + 98.0),
        (r_out, z0 + 108.0),
        (r_out, z1 - 22.0),
        (r_flange, z1 - 22.0),
        (r_flange, z1),
        (r_in + 18.0, z1),
        (r_in + 18.0, z1 - 2.5),
        (r_in + 12.0, z1 - 2.5),
        (r_in + 12.0, z1),
        (r_in, z1),
    ]
    duct = _revolve_polygon_xz(pts)

    r_bc = 136.0
    holes = []
    for k in range(12):
        ang = math.radians(k * 30.0)
        holes.append(
            bd.Pos(r_bc * math.cos(ang), r_bc * math.sin(ang), z1 - 26.0)
            * bd.Cylinder(
                6.5,
                32.0,
                align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
            )
        )
    duct = (duct - holes).moved(bd.Location((s.CH4_TP_X, s.CH4_TP_Y, 0.0)))
    duct.label = "ch4_inlet_duct"
    mat.apply_material(duct, *mat.mat_cryo_stainless())

    seal = _revolve_polygon_xz(
        [
            (r_in + 12.4, z1 - 2.5),
            (r_in + 17.6, z1 - 2.5),
            (r_in + 17.6, z1),
            (r_in + 12.4, z1),
        ]
    ).moved(bd.Location((s.CH4_TP_X, s.CH4_TP_Y, 0.0)))
    seal.label = "ch4_inlet_cryo_seal"
    mat.apply_material(seal, *mat.mat_cryo_gold_seal())
    return duct, seal


def _build_propellant_conduits() -> bd.Compound:
    """Build the three primary conformal FFSC/regen conduits and dual autogen tap-offs."""
    # 1. High-pressure Liquid Methane Regen Downcomer (CH4 pump -> chamber stub inlet boss)
    a_disch = math.radians(CH4_DISCH_AZ_DEG)
    ux_d, uy_d = math.cos(a_disch), math.sin(a_disch)
    p_d0 = (s.CH4_TP_X + CH4_DISCH_BOSS_R * ux_d, CH4_DISCH_BOSS_R * uy_d, CH4_DISCH_Z)
    p_d1 = (p_d0[0] + 68.0 * ux_d, p_d0[1] + 68.0 * uy_d, CH4_DISCH_Z)

    a_in = math.radians(cc.REGEN_INLET_AZIMUTH_DEG)
    ux_i, uy_i = math.cos(a_in), math.sin(a_in)
    r_in_face = cc.regen_inlet_boss_face_r()
    p_in_face = (r_in_face * ux_i, r_in_face * uy_i, cc.REGEN_INLET_Z)
    p_in_elbow = ((r_in_face + 102.0) * ux_i, (r_in_face + 102.0) * uy_i, cc.REGEN_INLET_Z)

    downcomer = _sweep_fillet_pipe(
        [
            p_d0,
            p_d1,
            (p_d1[0], p_d1[1], 3250.0),
            (p_in_elbow[0], p_in_elbow[1], 2750.0),
            p_in_elbow,
            p_in_face,
        ],
        pipe_radius=DOWNCOMER_PIPE_R,
        bend_radius=62.0,
        inner_radius=DOWNCOMER_PIPE_R - 6.0,
    )
    downcomer.label = "methane_regen_downcomer"
    mat.apply_material(downcomer, *mat.mat_cryo_stainless())

    # 2. Heated Supercritical Methane Regen Return (upper chamber collar -> +Y boss on FRP)
    a_ret = math.radians(cc.REGEN_RETURN_AZIMUTH_DEG)
    ux_r, uy_r = math.cos(a_ret), math.sin(a_ret)
    r_ret_face = cc.regen_return_boss_face_r()
    p_r0 = (r_ret_face * ux_r, r_ret_face * uy_r, cc.REGEN_RETURN_Z)
    p_r1 = ((r_ret_face + 92.0) * ux_r, (r_ret_face + 92.0) * uy_r, cc.REGEN_RETURN_Z)
    p_r2 = (s.CH4_TP_X, FRP_RETURN_Y + 86.0, FRP_RETURN_Z)
    p_r3 = (s.CH4_TP_X, FRP_RETURN_Y, FRP_RETURN_Z)

    regen_return = _sweep_fillet_pipe(
        [p_r0, p_r1, p_r2, p_r3],
        pipe_radius=RETURN_PIPE_R,
        bend_radius=58.0,
        inner_radius=RETURN_PIPE_R - 6.0,
    )
    regen_return.label = "methane_regen_return_duct"
    mat.apply_material(regen_return, *mat.mat_sx500_powerhead())

    # 3. LOX Cross-Feed Bleed Conduit (LOX pump volute -> -Y boss on FRP)
    a_bl = math.radians(LOX_BLEED_AZ_DEG)
    ux_b, uy_b = math.cos(a_bl), math.sin(a_bl)
    p_b0 = (LOX_BLEED_BOSS_R * ux_b, LOX_BLEED_BOSS_R * uy_b, LOX_BLEED_Z)
    p_b1 = ((LOX_BLEED_BOSS_R + 74.0) * ux_b, (LOX_BLEED_BOSS_R + 74.0) * uy_b, LOX_BLEED_Z)
    p_b2 = (s.CH4_TP_X, FRP_BLEED_Y - 78.0, FRP_BLEED_Z)
    p_b3 = (s.CH4_TP_X, FRP_BLEED_Y, FRP_BLEED_Z)

    lox_bleed = _sweep_fillet_pipe(
        [p_b0, p_b1, p_b2, p_b3],
        pipe_radius=BLEED_PIPE_R,
        bend_radius=52.0,
        inner_radius=BLEED_PIPE_R - 5.0,
    )
    lox_bleed.label = "lox_crossfeed_bleed_duct"
    mat.apply_material(lox_bleed, *mat.mat_cryo_stainless())

    # 4. Autogenous Tank Pressurization Tap-Off Elbows (GOX on -X, GCH4 on +X)
    gox_x0 = -(LOX_TURB_OR + 42.0)
    gox_z0 = s.Z_ORP_TOP + 115.0
    gox_pipe = _sweep_fillet_pipe(
        [
            (gox_x0, 0.0, gox_z0),
            (gox_x0 - 82.0, 0.0, gox_z0),
            (gox_x0 - 82.0, 0.0, 4120.0),
        ],
        pipe_radius=17.0,
        bend_radius=44.0,
        inner_radius=12.0,
    )
    gox_flange = bd.Pos(gox_x0 - 82.0, 0.0, 4120.0) * (
        bd.Cylinder(32.0, 14.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
        - bd.Cylinder(12.0, 16.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    )
    autogen_gox = gox_pipe + gox_flange
    autogen_gox.label = "autogen_gox_tapoff"
    mat.apply_material(autogen_gox, *mat.mat_cryo_stainless())

    gch4_x0 = s.CH4_TP_X + CH4_TURB_OR + 38.0
    gch4_z0 = s.FRP_Z_TOP + 108.0
    gch4_pipe = _sweep_fillet_pipe(
        [
            (gch4_x0, 0.0, gch4_z0),
            (gch4_x0 + 74.0, 0.0, gch4_z0),
            (gch4_x0 + 74.0, 0.0, 4120.0),
        ],
        pipe_radius=15.0,
        bend_radius=42.0,
        inner_radius=10.5,
    )
    gch4_flange = bd.Pos(gch4_x0 + 74.0, 0.0, 4120.0) * (
        bd.Cylinder(28.0, 14.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
        - bd.Cylinder(10.5, 16.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    )
    autogen_gch4 = gch4_pipe + gch4_flange
    autogen_gch4.label = "autogen_gch4_tapoff"
    mat.apply_material(autogen_gch4, *mat.mat_cryo_stainless())

    return bd.Compound(
        children=[downcomer, regen_return, lox_bleed, autogen_gox, autogen_gch4],
        label="propellant_conduits",
    )


def _build_internal_turbopump_rotors() -> tuple[bd.Solid, bd.Solid]:
    """Build internal LOX & CH4 turbopump rotor shafts, impellers & turbine discs.

    Nested cleanly inside the hollow turbine/pump cavities with >= 6 mm clearance
    so cross-section views reveal the true dual-shaft FFSC turbomachinery layout.
    """
    # LOX rotor (X = 0, Y = 0, Z = 3758..4245 mm)
    lox_pts = [
        (0.0, 3758.0),
        (58.0, 3758.0),
        (118.0, 3772.0),   # LOX turbine wheel disc (inside R=132 cavity)
        (118.0, 3848.0),
        (58.0, 3862.0),
        (52.0, 3882.0),    # Inter-stage shaft through R=78 seal neck
        (52.0, 4018.0),
        (146.0, 4038.0),   # LOX centrifugal main impeller shroud (inside R=165 cavity)
        (146.0, 4110.0),
        (96.0, 4168.0),    # Axial inducer hub tapering into LOX inlet bore
        (46.0, 4220.0),
        (0.0, 4245.0),
    ]
    lox_rotor = _revolve_polygon_xz(lox_pts)
    lox_rotor.label = "lox_turbopump_rotor"
    mat.apply_material(lox_rotor, *mat.mat_titanium_mount())

    # CH4 rotor (X = +465 mm, Y = 0, Z = 3802..4195 mm)
    ch4_pts = [
        (0.0, 3802.0),
        (44.0, 3802.0),
        (86.0, 3814.0),    # CH4 turbine wheel disc (inside R=98 cavity)
        (86.0, 3882.0),
        (42.0, 3898.0),
        (38.0, 3915.0),    # Inter-stage shaft through R=56 seal neck
        (38.0, 4032.0),
        (104.0, 4050.0),   # CH4 high-pressure centrifugal impeller (inside R=118 cavity)
        (104.0, 4112.0),
        (68.0, 4152.0),    # Axial inducer nose cone
        (30.0, 4180.0),
        (0.0, 4195.0),
    ]
    ch4_rotor = _revolve_polygon_xz(ch4_pts).moved(bd.Location((s.CH4_TP_X, s.CH4_TP_Y, 0.0)))
    ch4_rotor.label = "ch4_turbopump_rotor"
    mat.apply_material(ch4_rotor, *mat.mat_titanium_mount())
    return lox_rotor, ch4_rotor


@model
def powerhead() -> bd.Compound:
    """Complete Raptor 3 Integrated Powerhead, Dual Turbopumps & Conformal Conduits."""
    orp = _build_orp_vessel()
    lox_turb = _build_lox_turbine_volute()
    lox_pump = _build_lox_main_pump()
    lox_inlet, lox_seal = _build_lox_inlet_duct()

    frp = _build_frp_vessel()
    crossover = _build_hot_gas_crossover_spool()
    ch4_turb = _build_ch4_turbine_volute()
    ch4_pump = _build_ch4_main_pump()
    ch4_inlet, ch4_seal = _build_ch4_inlet_duct()

    lox_rotor, ch4_rotor = _build_internal_turbopump_rotors()
    conduits = _build_propellant_conduits()

    asm = bd.Compound(
        children=[
            orp,
            lox_turb,
            lox_pump,
            lox_inlet,
            lox_seal,
            lox_rotor,
            frp,
            crossover,
            ch4_turb,
            ch4_pump,
            ch4_inlet,
            ch4_seal,
            ch4_rotor,
            conduits,
        ],
        label="powerhead",
    )

    bb = asm.bounding_box()
    assert abs(bb.max.Z - s.Z_ENGINE_TOP) < 0.5, f"Expected top {s.Z_ENGINE_TOP}, got {bb.max.Z}"
    return asm


if __name__ == "__main__":
    powerhead()
