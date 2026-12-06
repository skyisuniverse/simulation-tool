"""Dimensional specifications and Rao parabolic bell math for SpaceX Raptor 3 Vacuum (RVac).

Coordinate system: millimetres, +Z up.
- Z = 0.0 mm is the vacuum nozzle exit plane (engine stands upright on Z = 0).
- Engine centerline is the Z axis (X = 0, Y = 0).
- Fuel-rich CH4 turbopump and preburner sit on the +X side of the powerhead.

Reference design targets (Starship Block 3 Raptor 3 Vacuum):
- Cycle: Full-Flow Staged Combustion (FFSC), subcooled LOX / LCH4
- Chamber pressure: ~350 bar
- Vacuum thrust: ~2,750 kN (~280 tf), Isp ~380 s
- Throat inner diameter: 225 mm (R_t = 112.5 mm)
- Nozzle exit inner diameter: 2,340 mm (R_e = 1,170 mm) -> area ratio 108.2:1
- Exit manifold outer diameter: 2,420 mm
- Overall engine height: 4,480 mm
- Mounting: Fixed Starship upper-stage aft mount (non-gimbaled)
"""

import math

# ---------------------------------------------------------------------------
# Primary Z stations (mm, measured upward from nozzle exit plane Z = 0)
# ---------------------------------------------------------------------------
Z_EXIT = 0.0
Z_EXIT_MANIFOLD_TOP = 54.0
Z_MID_MANIFOLD = 1350.0
Z_JOINT = 2250.0          # Structural flange & header joint: vac extension <-> core stub
Z_THROAT = 2960.0         # Nozzle throat minimum radius
Z_CHAMBER_START = 3075.0  # End of converging section / start of cylindrical MCC
Z_INJECTOR_FACE = 3320.0  # Main coaxial injector face (top of combustion volume)
Z_DOME_TOP = 3380.0       # Top of main injector dome / powerhead datum
Z_ORP_TOP = 3710.0        # Top of Oxygen-Rich Preburner
Z_LOX_TURB_TOP = 3960.0   # Top of LOX turbine housing
Z_LOX_PUMP_TOP = 4330.0   # Top of LOX main pump housing
Z_ENGINE_TOP = 4480.0     # Top of LOX main inlet cryo flange

# ---------------------------------------------------------------------------
# Throat, Chamber & Rao Parabolic Bell parameters (mm, degrees)
# ---------------------------------------------------------------------------
R_THROAT = 112.5          # 225 mm throat ID
R_CHAMBER = 198.0         # 396 mm MCC ID (contraction ratio ~3.10)
R_EXIT = 1170.0           # 2,340 mm exit ID (expansion ratio 108.16:1)

R_DOWN_ARC = 50.0         # Downstream throat circular transition radius
R_UP_ARC = 110.0          # Upstream converging circular transition radius
THETA_N_DEG = 36.0        # Inflection half-angle leaving throat arc
THETA_E_DEG = 9.0         # Exit lip half-angle

THETA_N = math.radians(THETA_N_DEG)
THETA_E = math.radians(THETA_E_DEG)

# Inflection point N where circular throat arc hands off to Rao quadratic Bezier
R_N = R_THROAT + R_DOWN_ARC * (1.0 - math.cos(THETA_N))
Z_N = Z_THROAT - R_DOWN_ARC * math.sin(THETA_N)

# Quadratic Bezier control point Q (intersection of tangents at N and E)
_TAN_N = math.tan(THETA_N)
_TAN_E = math.tan(THETA_E)
Z_Q = (R_N - R_EXIT + _TAN_N * Z_N) / (_TAN_N - _TAN_E)
R_Q = R_EXIT - _TAN_E * Z_Q

# Wall thicknesses (mm)
VAC_WALL_TOP = 15.0       # Vacuum bell regen channel wall thickness at Z_JOINT
VAC_WALL_BOT = 10.0       # Vacuum bell regen channel wall thickness at Z_EXIT
LINER_WALL = 12.0         # GRCop-42 copper chamber/throat/stub inner liner wall
JACKET_WALL_STUB = 15.0   # SX500 outer jacket on upper stub nozzle (at Z_JOINT)
JACKET_WALL_THROAT = 32.0 # Thick pressure-bearing jacket waist around throat
JACKET_WALL_MCC = 44.0    # Heavy 350-bar MCC outer pressure jacket

# Flange & bolt circle geometry at Z_JOINT
JOINT_FLANGE_THICK_LOWER = 38.0   # Lower (vac extension) flange ring thickness (Z_JOINT - 38 .. Z_JOINT)
JOINT_FLANGE_THICK_UPPER = 36.0   # Upper (chamber stub) flange ring thickness (Z_JOINT .. Z_JOINT + 36)
JOINT_FLANGE_RADIAL = 118.0       # Radial protrusion past outer wall (wrench clearance past header)
JOINT_BOLT_COUNT = 36

# External stiffening hoop Z locations on vacuum nozzle extension (mm)
# Chosen to avoid the exit manifold (0..54), mid-bell manifold (1350), and upper flange (2212..2250)
HOOP_Z_LIST = (360.0, 740.0, 1100.0, 1620.0, 1940.0)
STRINGER_COUNT = 12

# Powerhead & side-mounted CH4 turbopump layout (mm)
CH4_TP_X = 465.0          # Centerline X of Fuel-Rich Preburner & CH4 Turbopump
CH4_TP_Y = 0.0
FRP_Z_BOT = 3440.0
FRP_Z_TOP = 3760.0
CH4_TURB_Z_TOP = 3985.0
CH4_PUMP_Z_TOP = 4240.0
CH4_INLET_Z_TOP = 4420.0

# Inlet duct radii (mm)
LOX_INLET_ID = 260.0
LOX_INLET_OD = 290.0
CH4_INLET_ID = 186.0
CH4_INLET_OD = 212.0

# Fixed Starship mount structural envelope (wraps cleanly around upper inlet necks)
MOUNT_RING_Z_BOT = 4195.0
MOUNT_RING_Z_TOP = 4265.0
MOUNT_RING_IR = 695.0
MOUNT_RING_OR = 815.0
MOUNT_STRUT_COUNT = 6

# Aft-skirt nozzle sway-brace angular positions (degrees around Z)
# Centered cleanly in stringer bays and well clear of the -25 deg methane regen ducts
SWAY_BRACE_ANGLES_DEG = (30.0, 150.0, 270.0)


# ---------------------------------------------------------------------------
# Exact Rao Parabolic Bell evaluation helpers
# ---------------------------------------------------------------------------
def rao_inner_pt(t: float) -> tuple[float, float]:
    """Return (r, z) on the Rao inner quadratic Bezier for t in [0, 1].
    t = 0 is inflection point N (near throat); t = 1 is exit lip E (Z = 0).
    """
    u = 1.0 - t
    r = u * u * R_N + 2.0 * u * t * R_Q + t * t * R_EXIT
    z = u * u * Z_N + 2.0 * u * t * Z_Q + t * t * Z_EXIT
    return (r, z)


def rao_inner_tangent(t: float) -> tuple[float, float]:
    """Return derivative (dr/dt, dz/dt) on the Rao inner Bezier."""
    u = 1.0 - t
    dr = 2.0 * u * (R_Q - R_N) + 2.0 * t * (R_EXIT - R_Q)
    dz = 2.0 * u * (Z_Q - Z_N) + 2.0 * t * (Z_EXIT - Z_Q)
    return (dr, dz)


def rao_outward_normal(t: float) -> tuple[float, float]:
    """Return unit outward radial normal (nr, nz) at parameter t (nr > 0, nz > 0)."""
    dr, dz = rao_inner_tangent(t)
    # Tangent moves from N (top) toward E (bottom): dr > 0, dz < 0.
    # Outward normal pointing toward +R, +Z is (-dz, dr) normalized.
    length = math.hypot(-dz, dr)
    return (-dz / length, dr / length)


def rao_t_at_z(z_target: float) -> float:
    """Solve for Bezier parameter t in [0, 1] giving Z(t) == z_target."""
    # Quadratic equation: a*t^2 + b*t + c = 0
    a = Z_N - 2.0 * Z_Q + Z_EXIT
    b = 2.0 * (Z_Q - Z_N)
    c = Z_N - z_target
    if abs(a) < 1e-10:
        return -c / b
    disc = b * b - 4.0 * a * c
    if disc < 0.0:
        raise ValueError(f"z_target={z_target} outside Rao Bezier range [{Z_EXIT}, {Z_N}]")
    sqrt_d = math.sqrt(disc)
    t1 = (-b + sqrt_d) / (2.0 * a)
    t2 = (-b - sqrt_d) / (2.0 * a)
    for cand in (t1, t2):
        if -1e-9 <= cand <= 1.0 + 1e-9:
            return min(1.0, max(0.0, cand))
    raise ValueError(f"No root in [0, 1] for z_target={z_target}: {t1}, {t2}")


T_JOINT = rao_t_at_z(Z_JOINT)
R_INNER_JOINT, _ = rao_inner_pt(T_JOINT)


def split_quad_bezier(
    p0: tuple[float, float],
    p1: tuple[float, float],
    p2: tuple[float, float],
    t: float,
) -> tuple[
    tuple[tuple[float, float], tuple[float, float], tuple[float, float]],
    tuple[tuple[float, float], tuple[float, float], tuple[float, float]],
]:
    """Exact de Casteljau split of quadratic Bezier (p0, p1, p2) at t in [0, 1]."""
    u = 1.0 - t
    q0 = (u * p0[0] + t * p1[0], u * p0[1] + t * p1[1])
    q1 = (u * p1[0] + t * p2[0], u * p1[1] + t * p2[1])
    m = (u * q0[0] + t * q1[0], u * q0[1] + t * q1[1])
    return ((p0, q0, m), (m, q1, p2))


# Exact split inner Beziers: upper stub (N -> JOINT) and vacuum extension (JOINT -> EXIT)
INNER_STUB_BEZ, INNER_VAC_BEZ = split_quad_bezier(
    (R_N, Z_N), (R_Q, Z_Q), (R_EXIT, Z_EXIT), T_JOINT
)


def vac_wall_thickness(s: float) -> float:
    """Wall thickness of vacuum nozzle extension for s in [0, 1] (0=joint, 1=exit)."""
    return VAC_WALL_TOP * (1.0 - s) + VAC_WALL_BOT * s


def vac_outer_bez_pts() -> tuple[tuple[float, float], tuple[float, float], tuple[float, float]]:
    """Return quadratic Bezier (O0, O1, O2) for the vacuum extension outer skin.

    Constructed so endpoints lie horizontally at Z_JOINT and Z_EXIT with exact
    horizontal radial wall thickness matching the mating flange and exit plane,
    and mid control point maintains smooth, strictly positive wall thickness.
    """
    p0, p1, p2 = INNER_VAC_BEZ
    # At Z_JOINT (top) and Z_EXIT (bottom), horizontal offset keeps clean flat end faces.
    # Let's compute radial offset = wall / cos(slope_angle) so perpendicular thickness >= wall.
    n0 = rao_outward_normal(T_JOINT)
    n2 = rao_outward_normal(1.0)
    dr0 = VAC_WALL_TOP / n0[0]
    dr2 = VAC_WALL_BOT / n2[0]
    o0 = (p0[0] + dr0, Z_JOINT)
    o2 = (p2[0] + dr2, Z_EXIT)

    # Tangent slopes at top & bottom match inner tangents for uniform taper
    t_mid = 0.5 * (T_JOINT + 1.0)
    nm = rao_outward_normal(t_mid)
    r_mid_in, z_mid_in = rao_inner_pt(t_mid)
    w_mid = 0.5 * (VAC_WALL_TOP + VAC_WALL_BOT)
    # Point on outer curve at s = 0.5 should pass through (r_mid_in + w_mid*nm[0], z_mid_in + w_mid*nm[1])
    # For quadratic Bezier: M_out = 0.25*o0 + 0.5*o1 + 0.25*o2  =>  o1 = 2*M_out - 0.5*(o0 + o2)
    m_out_r = r_mid_in + w_mid * nm[0]
    m_out_z = z_mid_in + w_mid * nm[1]
    o1 = (2.0 * m_out_r - 0.5 * (o0[0] + o2[0]), 2.0 * m_out_z - 0.5 * (o0[1] + o2[1]))
    return (o0, o1, o2)


OUTER_VAC_BEZ = vac_outer_bez_pts()


def vac_outer_pt(s: float) -> tuple[float, float]:
    """Return (r, z) on the vacuum extension outer skin Bezier for s in [0, 1]."""
    o0, o1, o2 = OUTER_VAC_BEZ
    u = 1.0 - s
    r = u * u * o0[0] + 2.0 * u * s * o1[0] + s * s * o2[0]
    z = u * u * o0[1] + 2.0 * u * s * o1[1] + s * s * o2[1]
    return (r, z)


def vac_outer_s_at_z(z_target: float) -> float:
    """Solve for s in [0, 1] on OUTER_VAC_BEZ giving Z(s) == z_target."""
    o0, o1, o2 = OUTER_VAC_BEZ
    a = o0[1] - 2.0 * o1[1] + o2[1]
    b = 2.0 * (o1[1] - o0[1])
    c = o0[1] - z_target
    if abs(a) < 1e-10:
        return -c / b
    disc = b * b - 4.0 * a * c
    if disc < 0.0:
        raise ValueError(f"z_target={z_target} outside outer vac Bezier [{Z_EXIT}, {Z_JOINT}]")
    sqrt_d = math.sqrt(disc)
    for cand in ((-b + sqrt_d) / (2.0 * a), (-b - sqrt_d) / (2.0 * a)):
        if -1e-9 <= cand <= 1.0 + 1e-9:
            return min(1.0, max(0.0, cand))
    raise ValueError(f"No outer s root in [0, 1] for z={z_target}")


def vac_outer_r_at_z(z_target: float) -> float:
    """Exact outer skin radius of vacuum nozzle extension at height z_target."""
    return vac_outer_pt(vac_outer_s_at_z(z_target))[0]


def vac_outer_tangent_at_z(z_target: float) -> tuple[float, float]:
    """Return unit downward tangent (tr, tz) along outer vac skin at height z_target."""
    s = vac_outer_s_at_z(z_target)
    o0, o1, o2 = OUTER_VAC_BEZ
    u = 1.0 - s
    dr = 2.0 * u * (o1[0] - o0[0]) + 2.0 * s * (o2[0] - o1[0])
    dz = 2.0 * u * (o1[1] - o0[1]) + 2.0 * s * (o2[1] - o1[1])
    length = math.hypot(dr, dz)
    return (dr / length, dz / length)


def vac_outer_sub_bez(z_top: float, z_bot: float) -> tuple[tuple[float, float], tuple[float, float], tuple[float, float]]:
    """Return exact sub-Bezier of OUTER_VAC_BEZ between z_top and z_bot (z_top > z_bot)."""
    s0 = vac_outer_s_at_z(z_top)
    s1 = vac_outer_s_at_z(z_bot)
    # First split at s1 -> take left [0, s1], then split at s0/s1 -> take right [s0, s1]
    left, _ = split_quad_bezier(*OUTER_VAC_BEZ, s1)
    if s1 <= 1e-12:
        return left
    _, seg = split_quad_bezier(*left, s0 / s1)
    return seg


# Joint outer wall radius (exact)
R_OUTER_JOINT = OUTER_VAC_BEZ[0][0]
R_JOINT_FLANGE_OD = R_OUTER_JOINT + JOINT_FLANGE_RADIAL
R_JOINT_BOLT_CIRCLE = R_OUTER_JOINT + 0.78 * JOINT_FLANGE_RADIAL
