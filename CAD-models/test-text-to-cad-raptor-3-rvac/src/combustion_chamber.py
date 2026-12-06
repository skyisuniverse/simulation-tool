"""SpaceX Raptor 3 Vacuum (RVac) — Main Combustion Chamber, Throat & Core Stub Nozzle.

Spans Z = 2,250.0 mm (bolted transition flange mating to vac_nozzle_extension) up to
Z = 3,380.0 mm (main injector dome / powerhead datum plane).

Features:
- GRCop-42 copper-chrome-niobium inner liner: smooth continuous contour from the
  396 mm ID combustion barrel through the 225 mm ID throat and down the upper
  Rao parabolic supersonic stub to 1,045.8 mm ID at Z = 2,250 mm
- SX500 monolithic outer 350-bar pressure jacket & stub nozzle with 12 sculpted
  Raptor 3 conformal regenerative cooling flutes, upper 36-bolt flange, methane
  downcomer inlet port boss, heated-methane regen return boss, and twin igniter bosses
- 36 high-strength M16 flange bolt-and-nut fasteners clamping the Z = 2,250 mm joint
- Precision GRCop-42 coaxial swirl injector plate with concentric injector rings
  and central acoustic baffle hub (visible from below or in cutaway)
- Monolithic SX500 main injector dome bulkhead & cross-over hot-gas collar
"""

import math

import build123d as bd
from cad import model

from lib import materials as mat
from lib import specs as s

# Mating port geometry exported for powerhead conduit routing
REGEN_INLET_AZIMUTH_DEG = -25.0       # Matches vac_nozzle_extension transfer duct azimuth
REGEN_INLET_Z = 2345.0                # Upper chamber stub inlet boss Z (above top flange)
REGEN_RETURN_AZIMUTH_DEG = 35.0       # Heated methane regen exit from top chamber header
REGEN_RETURN_Z = 3295.0               # Upper chamber collector collar Z
CHAMBER_JACKET_OR = 258.0             # Cylindrical 350-bar MCC outer pressure jacket radius
CHAMBER_COLLAR_OR = 282.0             # Upper chamber regen collector ring radius
DOME_OR = 286.0                       # Main injector dome outer radius
DOME_LOX_PORT_IR = 108.0              # Central hot-GOX feed throat entering injector dome
LINER_JOINT_OUTER_R = s.R_INNER_JOINT + 8.5  # Copper liner outer radius at Z_JOINT (531.4 mm)


def _revolve_xz_wire(edges: list, arc_deg: float = 360.0) -> bd.Solid:
    """Make a planar face on XZ from closed edges and revolve about +Z."""
    face = bd.Face(bd.Wire(edges))
    return bd.revolve(face, axis=bd.Axis.Z, revolution_arc=arc_deg)


def _bez_xz(p0: tuple[float, float], p1: tuple[float, float], p2: tuple[float, float]):
    """Create a quadratic Bezier edge in the XZ plane (Y = 0)."""
    return bd.Bezier((p0[0], 0.0, p0[1]), (p1[0], 0.0, p1[1]), (p2[0], 0.0, p2[1]))


def _cubic_xz(
    p0: tuple[float, float],
    p1: tuple[float, float],
    p2: tuple[float, float],
    p3: tuple[float, float],
):
    """Create a cubic Bezier edge in the XZ plane (Y = 0)."""
    return bd.Bezier(
        (p0[0], 0.0, p0[1]),
        (p1[0], 0.0, p1[1]),
        (p2[0], 0.0, p2[1]),
        (p3[0], 0.0, p3[1]),
    )


def _liner_outer_stub_bez() -> tuple[tuple[float, float], tuple[float, float], tuple[float, float]]:
    """Quadratic Bezier for outer copper liner from throat exit arc to Z_JOINT.

    C1-tangent to the concentric outer throat arc at theta_n (36 deg) and smoothly
    converging to (LINER_JOINT_OUTER_R, Z_JOINT).
    """
    r_arc_out = s.R_DOWN_ARC - s.LINER_WALL  # 38.0 mm concentric outer throat arc radius
    cx = s.R_THROAT + s.R_DOWN_ARC           # 162.5 mm throat arc center
    p0 = (cx - r_arc_out * math.cos(s.THETA_N), s.Z_THROAT - r_arc_out * math.sin(s.THETA_N))
    p2 = (LINER_JOINT_OUTER_R, s.Z_JOINT)

    # Intersect tangent from p0 (slope dR/d(-Z) = tan(theta_n)) with inner-stub tangent at Z_JOINT
    dr_j, dz_j = s.rao_inner_tangent(s.T_JOINT)
    tan_j = dr_j / (-dz_j)
    tan_n = math.tan(s.THETA_N)
    zq = (p0[0] - p2[0] + tan_n * p0[1] - tan_j * p2[1]) / (tan_n - tan_j)
    rq = p2[0] - tan_j * (zq - p2[1])
    return (p0, (rq, zq), p2)


def _jacket_outer_stub_bez() -> tuple[tuple[float, float], tuple[float, float], tuple[float, float]]:
    """Quadratic Bezier for the smooth SX500 outer stub nozzle jacket (throat -> collector).

    Derived directly by strictly offsetting the copper liner outer Bezier outward
    so the structural SX500 jacket wall stays >= 24 mm thick everywhere along the stub.
    """
    lo0, lo1, _ = _liner_outer_stub_bez()
    p0 = (172.0, 2940.0)                    # Heavy 350-bar throat waist (+40 mm outside liner)
    p1 = (lo1[0] + 34.0, lo1[1] + 15.0)     # Strictly +34 mm outboard of liner control point
    p2 = (508.0, 2392.0)                    # Top of lower stub regen collector band (+46 mm)
    return (p0, p1, p2)


def _stub_jacket_r_at_z(z_target: float) -> float:
    """Evaluate outer radius of the SX500 stub jacket Bezier at height z_target."""
    p0, p1, p2 = _jacket_outer_stub_bez()
    a = p0[1] - 2.0 * p1[1] + p2[1]
    b = 2.0 * (p1[1] - p0[1])
    c = p0[1] - z_target
    if abs(a) < 1e-10:
        t = -c / b
    else:
        disc = max(0.0, b * b - 4.0 * a * c)
        t = (-b - math.sqrt(disc)) / (2.0 * a)
        if not (0.0 <= t <= 1.0):
            t = (-b + math.sqrt(disc)) / (2.0 * a)
    t = min(1.0, max(0.0, t))
    u = 1.0 - t
    return u * u * p0[0] + 2.0 * u * t * p1[0] + t * t * p2[0]


STUB_COLLECTOR_OR = s.R_OUTER_JOINT + 34.0  # 573.5 mm thick regen manifold band above upper flange


def regen_inlet_boss_face_r() -> float:
    """Radial X coordinate (at REGEN_INLET_AZIMUTH_DEG) of flat methane downcomer entry face."""
    return STUB_COLLECTOR_OR + 34.0


def regen_return_boss_face_r() -> float:
    """Radial X coordinate (at REGEN_RETURN_AZIMUTH_DEG) of flat heated-methane exit face."""
    return CHAMBER_COLLAR_OR + 24.0


def _build_copper_liner() -> bd.Solid:
    """Build the GRCop-42 copper-chrome-niobium chamber, throat, and stub inner liner."""
    cx = s.R_THROAT + s.R_DOWN_ARC  # 162.5 mm
    r_arc_in = s.R_DOWN_ARC         # 50.0 mm
    r_arc_out = s.R_DOWN_ARC - s.LINER_WALL  # 38.0 mm

    # Inner hot-gas path (bottom Z_JOINT -> top Z_INJECTOR_FACE)
    i0, i1, i2 = s.INNER_STUB_BEZ   # i0 = N (near throat), i2 = J (at Z_JOINT)
    e_in_stub = _bez_xz(i2, i1, i0)

    mid_th = 0.5 * s.THETA_N
    p_in_arc_mid = (cx - r_arc_in * math.cos(mid_th), s.Z_THROAT - r_arc_in * math.sin(mid_th))
    e_in_throat = bd.ThreePointArc(
        (i0[0], 0.0, i0[1]),
        (p_in_arc_mid[0], 0.0, p_in_arc_mid[1]),
        (s.R_THROAT, 0.0, s.Z_THROAT),
    )

    e_in_conv = _cubic_xz(
        (s.R_THROAT, s.Z_THROAT),
        (s.R_THROAT, s.Z_THROAT + 48.0),
        (s.R_CHAMBER, s.Z_CHAMBER_START - 48.0),
        (s.R_CHAMBER, s.Z_CHAMBER_START),
    )
    e_in_mcc = bd.Line(
        (s.R_CHAMBER, 0.0, s.Z_CHAMBER_START),
        (s.R_CHAMBER, 0.0, s.Z_INJECTOR_FACE),
    )

    # Top step (liner ends at Z_INJECTOR_FACE; coaxial injector plate sits cleanly atop it)
    r_mcc_out = s.R_CHAMBER + s.LINER_WALL  # 210.0 mm
    e_top = bd.Line(
        (s.R_CHAMBER, 0.0, s.Z_INJECTOR_FACE),
        (r_mcc_out, 0.0, s.Z_INJECTOR_FACE),
    )

    # Outer liner contour (top Z_INJECTOR_FACE -> bottom Z_JOINT)
    e_out_mcc = bd.Line(
        (r_mcc_out, 0.0, s.Z_INJECTOR_FACE),
        (r_mcc_out, 0.0, s.Z_CHAMBER_START),
    )
    r_throat_out = s.R_THROAT + s.LINER_WALL  # 124.5 mm
    e_out_conv = _cubic_xz(
        (r_mcc_out, s.Z_CHAMBER_START),
        (r_mcc_out, s.Z_CHAMBER_START - 48.0),
        (r_throat_out, s.Z_THROAT + 48.0),
        (r_throat_out, s.Z_THROAT),
    )

    lo0, lo1, lo2 = _liner_outer_stub_bez()
    p_out_arc_mid = (cx - r_arc_out * math.cos(mid_th), s.Z_THROAT - r_arc_out * math.sin(mid_th))
    e_out_throat = bd.ThreePointArc(
        (r_throat_out, 0.0, s.Z_THROAT),
        (p_out_arc_mid[0], 0.0, p_out_arc_mid[1]),
        (lo0[0], 0.0, lo0[1]),
    )
    e_out_stub = _bez_xz(lo0, lo1, lo2)
    e_bot = bd.Line((lo2[0], 0.0, lo2[1]), (i2[0], 0.0, i2[1]))

    liner = _revolve_xz_wire(
        [
            e_in_stub,
            e_in_throat,
            e_in_conv,
            e_in_mcc,
            e_top,
            e_out_mcc,
            e_out_conv,
            e_out_throat,
            e_out_stub,
            e_bot,
        ]
    )
    liner.label = "copper_chamber_liner"
    return mat.apply_material(liner, *mat.mat_grcop42_copper())


def _build_sx500_chamber_jacket() -> bd.Solid:
    """Build the monolithic SX500 350-bar outer chamber pressure jacket & stub nozzle."""
    cx = s.R_THROAT + s.R_DOWN_ARC
    r_arc_out = s.R_DOWN_ARC - s.LINER_WALL
    r_throat_out = s.R_THROAT + s.LINER_WALL
    r_mcc_out = s.R_CHAMBER + s.LINER_WALL  # 210.0 mm

    lo0, lo1, lo2 = _liner_outer_stub_bez()
    mid_th = 0.5 * s.THETA_N
    p_out_arc_mid = (cx - r_arc_out * math.cos(mid_th), s.Z_THROAT - r_arc_out * math.sin(mid_th))

    # Inner bore of jacket matches copper liner outer profile identically (Z_JOINT -> Z_INJECTOR_FACE)
    # plus short stepped seat up to Z_INJECTOR_FACE + 32 mm holding the injector plate rim!
    z_inj_top = s.Z_INJECTOR_FACE + 32.0  # 3352.0 mm
    e_in_stub = _bez_xz(lo2, lo1, lo0)
    e_in_throat = bd.ThreePointArc(
        (lo0[0], 0.0, lo0[1]),
        (p_out_arc_mid[0], 0.0, p_out_arc_mid[1]),
        (r_throat_out, 0.0, s.Z_THROAT),
    )
    e_in_conv = _cubic_xz(
        (r_throat_out, s.Z_THROAT),
        (r_throat_out, s.Z_THROAT + 48.0),
        (r_mcc_out, s.Z_CHAMBER_START - 48.0),
        (r_mcc_out, s.Z_CHAMBER_START),
    )
    e_in_mcc = bd.Line((r_mcc_out, 0.0, s.Z_CHAMBER_START), (r_mcc_out, 0.0, z_inj_top))

    # Top mating plane of chamber jacket at Z = 3352.0 mm (main_injector_dome sits flush on top)
    e_top = bd.Line((r_mcc_out, 0.0, z_inj_top), (CHAMBER_COLLAR_OR, 0.0, z_inj_top))

    # Outer sculpted Raptor 3 jacket profile (top -> bottom)
    z_flange_top = s.Z_JOINT + s.JOINT_FLANGE_THICK_UPPER  # 2286.0 mm
    jo0, jo1, jo2 = _jacket_outer_stub_bez()

    outer_upper_pts = [
        (CHAMBER_COLLAR_OR, z_inj_top),
        (CHAMBER_COLLAR_OR, 3245.0),
        (CHAMBER_JACKET_OR, 3230.0),
        (CHAMBER_JACKET_OR, 3085.0),
    ]
    edges = [e_in_stub, e_in_throat, e_in_conv, e_in_mcc, e_top]
    for a, b in zip(outer_upper_pts[:-1], outer_upper_pts[1:]):
        edges.append(bd.Line((a[0], 0.0, a[1]), (b[0], 0.0, b[1])))

    # Smooth hourglass waist from cylindrical MCC down around the 350-bar throat to jo0
    edges.append(
        _cubic_xz(
            (CHAMBER_JACKET_OR, 3085.0),
            (CHAMBER_JACKET_OR, 3020.0),
            (172.0, 2995.0),
            (172.0, 2940.0),
        )
    )
    # Smooth C1-continuous stub flare down to lower stub regen collector band
    edges.append(_bez_xz(jo0, jo1, jo2))

    # Lower stub regen collector manifold band (Z = 2286..2392) + heavy 36-bolt upper flange
    flange_pts = [
        jo2,
        (STUB_COLLECTOR_OR - 8.0, 2392.0),
        (STUB_COLLECTOR_OR, 2382.0),
        (STUB_COLLECTOR_OR, z_flange_top + 6.0),
        (STUB_COLLECTOR_OR + 8.0, z_flange_top),
        (s.R_JOINT_FLANGE_OD - 3.0, z_flange_top),
        (s.R_JOINT_FLANGE_OD, z_flange_top - 3.0),
        (s.R_JOINT_FLANGE_OD, s.Z_JOINT + 3.0),
        (s.R_JOINT_FLANGE_OD - 3.0, s.Z_JOINT),
        lo2,
    ]
    for a, b in zip(flange_pts[:-1], flange_pts[1:]):
        edges.append(bd.Line((a[0], 0.0, a[1]), (b[0], 0.0, b[1])))

    jacket = _revolve_xz_wire(edges)

    # Sculpted Raptor 3 integral axial cooling/stiffening ribs on the cylindrical MCC barrel
    # (12 clean longitudinal conformal flutes embedded into the 350-bar jacket wall)
    rib_proto = bd.Pos(CHAMBER_JACKET_OR - 4.0, 0.0, 3095.0) * bd.Box(
        18.0,
        24.0,
        130.0,
        align=(bd.Align.MIN, bd.Align.CENTER, bd.Align.MIN),
    )
    rib_solids = [bd.Rot(0, 0, k * 30.0) * rib_proto for k in range(12)]

    # Machined methane downcomer inlet port boss seated solidly in STUB_COLLECTOR_OR
    # (starts at STUB_COLLECTOR_OR - 16 mm, strictly > 30 mm clear of the copper inner liner)
    r_in_face = regen_inlet_boss_face_r()
    boss_start = STUB_COLLECTOR_OR - 16.0
    inlet_boss = (
        bd.Rot(0, 0, REGEN_INLET_AZIMUTH_DEG)
        * bd.Pos(boss_start, 0.0, REGEN_INLET_Z)
        * bd.Rot(0, 90, 0)
        * bd.Cylinder(
            36.0,
            r_in_face - boss_start,
            align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
        )
    )

    # Machined heated-methane regen return port boss on upper chamber collar (Z = 3295 mm, az = +35 deg)
    r_ret_face = regen_return_boss_face_r()
    return_boss = (
        bd.Rot(0, 0, REGEN_RETURN_AZIMUTH_DEG)
        * bd.Pos(CHAMBER_COLLAR_OR - 20.0, 0.0, REGEN_RETURN_Z)
        * bd.Rot(0, 90, 0)
        * bd.Cylinder(
            34.0,
            r_ret_face - (CHAMBER_COLLAR_OR - 20.0),
            align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
        )
    )

    # Twin flush Raptor 3 integrated torch-igniter / chamber pressure sensor bosses (at -135 deg & +135 deg)
    igniter_bosses = []
    for az in (-135.0, 135.0):
        b = (
            bd.Rot(0, 0, az)
            * bd.Pos(CHAMBER_COLLAR_OR - 15.0, 0.0, 3295.0)
            * bd.Rot(0, 90, 0)
            * bd.Cylinder(
                26.0,
                32.0,
                align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
            )
        )
        igniter_bosses.append(b)

    jacket = jacket + rib_solids + [inlet_boss, return_boss] + igniter_bosses

    # Cut 36 matching M16 bolt holes cleanly through the upper flange
    bolt_cutters = []
    for k in range(s.JOINT_BOLT_COUNT):
        ang = math.radians(k * 360.0 / s.JOINT_BOLT_COUNT)
        bx = s.R_JOINT_BOLT_CIRCLE * math.cos(ang)
        by = s.R_JOINT_BOLT_CIRCLE * math.sin(ang)
        hole = bd.Pos(bx, by, s.Z_JOINT - 5.0) * bd.Cylinder(
            8.0,
            s.JOINT_FLANGE_THICK_UPPER + 10.0,
            align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
        )
        bolt_cutters.append(hole)
    jacket = jacket - bolt_cutters

    jacket.label = "sx500_chamber_jacket"
    return mat.apply_material(jacket, *mat.mat_sx500_powerhead())


def _build_coaxial_injector_plate() -> bd.Solid:
    """Build the GRCop-42 coaxial swirl injector face with concentric recessed orifice rings."""
    z_bot = s.Z_INJECTOR_FACE          # 3320.0 mm
    z_top = s.Z_INJECTOR_FACE + 32.0   # 3352.0 mm
    r_od = s.R_CHAMBER + s.LINER_WALL  # 210.0 mm (seats cleanly on liner and inside jacket)

    # Main injector body disc
    plate = bd.Pos(0.0, 0.0, z_bot) * bd.Cylinder(
        r_od,
        z_top - z_bot,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )

    # Cut concentric coaxial swirl injector manifold rings & central acoustic damper cavity on bottom face
    grooves = []
    for r_in, r_out, depth in (
        (0.0, 26.0, 10.0),
        (48.0, 62.0, 8.0),
        (86.0, 100.0, 8.0),
        (124.0, 138.0, 8.0),
        (162.0, 176.0, 8.0),
    ):
        outer_c = bd.Pos(0.0, 0.0, z_bot - 1.0) * bd.Cylinder(
            r_out,
            depth + 1.0,
            align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
        )
        if r_in > 0.0:
            inner_c = bd.Pos(0.0, 0.0, z_bot - 2.0) * bd.Cylinder(
                r_in,
                depth + 3.0,
                align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
            )
            grooves.append(outer_c - inner_c)
        else:
            grooves.append(outer_c)

    # Central hot-LOX feed plenum recess on top face (communicates with ORP above)
    top_plenum = bd.Pos(0.0, 0.0, z_top - 14.0) * bd.Cylinder(
        DOME_LOX_PORT_IR,
        16.0,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    plate = plate - grooves - top_plenum
    plate.label = "coaxial_injector_plate"
    return mat.apply_material(plate, *mat.mat_grcop42_copper())


def _build_main_injector_dome() -> bd.Solid:
    """Build the monolithic SX500 main injector dome closing the chamber (Z = 3352..3380 mm)."""
    z_bot = s.Z_INJECTOR_FACE + 32.0  # 3352.0 mm
    z_top = s.Z_DOME_TOP              # 3380.0 mm

    pts = [
        (DOME_LOX_PORT_IR, z_bot),
        (DOME_OR - 4.0, z_bot),
        (DOME_OR, z_bot + 4.0),
        (DOME_OR, z_top - 4.0),
        (DOME_OR - 4.0, z_top),
        (DOME_LOX_PORT_IR, z_top),
    ]
    edges = [
        bd.Line((a[0], 0.0, a[1]), (b[0], 0.0, b[1]))
        for a, b in zip(pts, pts[1:] + pts[:1])
    ]
    dome = _revolve_xz_wire(edges)
    dome.label = "main_injector_dome"
    return mat.apply_material(dome, *mat.mat_sx500_dark())


def _build_joint_flange_bolts() -> bd.Compound:
    """Build 36 high-strength M16 aerospace hex bolts + nuts clamping the Z = 2250 mm flange."""
    z_lo_bot = s.Z_JOINT - s.JOINT_FLANGE_THICK_LOWER   # 2212.0 mm
    z_hi_top = s.Z_JOINT + s.JOINT_FLANGE_THICK_UPPER   # 2286.0 mm

    # Slight radial clearance (7.5 mm vs 8.0 mm bore) guarantees zero flange-bore interference
    shank = bd.Pos(0.0, 0.0, z_lo_bot - 14.0) * bd.Cylinder(
        7.5,
        (z_hi_top - z_lo_bot) + 28.0,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    hex_top = bd.Pos(0.0, 0.0, z_hi_top) * bd.extrude(
        bd.RegularPolygon(radius=14.0, side_count=6),
        amount=12.0,
    )
    hex_bot = bd.Pos(0.0, 0.0, z_lo_bot - 12.0) * bd.extrude(
        bd.RegularPolygon(radius=14.0, side_count=6),
        amount=12.0,
    )
    bolt_proto = shank + hex_top + hex_bot
    bolt_mat, bolt_col = mat.mat_actuator_dark()
    mat.apply_material(bolt_proto, bolt_mat, bolt_col)

    bolts = []
    for k in range(s.JOINT_BOLT_COUNT):
        ang = math.radians(k * 360.0 / s.JOINT_BOLT_COUNT)
        bx = s.R_JOINT_BOLT_CIRCLE * math.cos(ang)
        by = s.R_JOINT_BOLT_CIRCLE * math.sin(ang)
        b = bd.Pos(bx, by, 0.0) * bd.Rot(0, 0, math.degrees(ang)) * bolt_proto
        b.label = f"joint_bolt_{k + 1:02d}"
        bolts.append(b)

    return bd.Compound(children=bolts, label="joint_flange_bolts")


@model
def combustion_chamber() -> bd.Compound:
    """Complete Raptor 3 Main Combustion Chamber, Throat, Injector & Stub Nozzle subassembly."""
    liner = _build_copper_liner()
    jacket = _build_sx500_chamber_jacket()
    injector = _build_coaxial_injector_plate()
    dome = _build_main_injector_dome()
    bolts = _build_joint_flange_bolts()

    asm = bd.Compound(
        children=[liner, jacket, injector, dome, bolts],
        label="combustion_chamber",
    )

    bb = asm.bounding_box()
    assert abs(bb.max.Z - s.Z_DOME_TOP) < 0.5, f"Expected dome top {s.Z_DOME_TOP}, got {bb.max.Z}"
    return asm


if __name__ == "__main__":
    combustion_chamber()
