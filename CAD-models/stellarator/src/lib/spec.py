"""Mathematical specification and VMEC-style Fourier geometry for the Helias-5 stellarator.

Architecture:
- 5-field-period modular Helias stellarator (W7-X class, scaled to compact HTS pilot R0 = 2000 mm).
- Exact stellarator symmetry: (R, phi, Z) -> (R, -phi, -Z), which is a rigid 180-deg rotation
  around the X-axis. Therefore each field period contains 8 non-planar modular coils built from
  only 4 unique B-rep coil geometries (each instanced 10 times across the 5 periods).
- Units: millimetres, +Z up.
"""

import math

# ---------------------------------------------------------------------------
# Fundamental machine parameters (mm, radians/degrees)
# ---------------------------------------------------------------------------
N_FP = 5                                # Field periods (5-fold symmetry)
PERIOD_DEG = 360.0 / N_FP               # 72.0 deg per field period
PERIOD_RAD = 2.0 * math.pi / N_FP       # 2*pi/5 rad
HALF_PERIOD_DEG = PERIOD_DEG / 2.0      # 36.0 deg
HALF_PERIOD_RAD = PERIOD_RAD / 2.0

R0 = 2000.0                             # Nominal major radius (mm)

# Modular coil count: 4 unique types per half-period -> 8 per period -> 40 total
COILS_PER_HALF = 4
COILS_PER_PERIOD = 2 * COILS_PER_HALF   # 8
TOTAL_MODULAR_COILS = N_FP * COILS_PER_PERIOD  # 40

# Nominal toroidal angles (rad) of the 4 unique coil types in half-period 1: (0, 36 deg)
# Slightly non-uniform spacing equalizes intercoil clearances and opens port windows
COIL_U_DEG = (4.8, 12.8, 22.6, 31.3)
COIL_U_RAD = tuple(math.radians(d) for d in COIL_U_DEG)

# ---------------------------------------------------------------------------
# VMEC-style Fourier coefficients for the Helias-5 plasma LCFS (mm)
#   R(theta, phi) = sum R_mn * cos(m * theta - n * N_FP * phi)
#   Z(theta, phi) = sum Z_mn * sin(m * theta - n * N_FP * phi)
#
# At phi = 0 (alpha = 0): classic tall, inboard-indented BEAN cross-section.
# At phi = 36 deg (alpha = pi): symmetric TRIANGULAR / D-shaped cross-section.
# ---------------------------------------------------------------------------
PLASMA_R_MN = (
    (0, 0, 2000.0),   # Major radius
    (0, 1,  140.0),   # Helical magnetic axis radial excursion
    (0, 2,   12.0),   # Second harmonic axis shaping
    (1, 0,  215.0),   # Average minor radius (~215 mm, aspect ratio ~9.3)
    (1, 1,  -68.0),   # Rotating elongation (tall narrow bean at phi=0, wider at phi=36)
    (1, 2,   -8.0),   # Subtle helical taper
    (2, 0,   20.0),   # Steady D-shaping
    (2, 1,   38.0),   # Bean indentation at phi=0, triangle reversal at phi=36
    (2, 2,   24.0),   # Reinforces inboard bean concavity & triangular tips
    (3, 1,   -6.0),   # Smooth higher-order Helias shaping
)

PLASMA_Z_MN = (
    (0, 1, -115.0),   # Helical magnetic axis vertical excursion
    (0, 2,  -10.0),   # Second harmonic vertical excursion
    (1, 0,  235.0),   # Vertical minor radius
    (1, 1,   82.0),   # Rotating elongation (tall bean at phi=0, compact triangle at phi=36)
    (1, 2,   10.0),
    (2, 0,  -12.0),
    (2, 1,  -28.0),
    (2, 2,   18.0),
    (3, 1,    5.0),
)

# ---------------------------------------------------------------------------
# Radial clearances and shell thicknesses (mm)
# ---------------------------------------------------------------------------
VV_INNER_OFFSET = 115.0      # Poloidal normal offset from plasma LCFS to VV inner wall
VV_WALL_THICKNESS = 22.0     # Vacuum vessel structural shell thickness
VV_OUTER_OFFSET = VV_INNER_OFFSET + VV_WALL_THICKNESS  # 137 mm

# Coil winding surface (CWS) centerline offset from plasma LCFS:
# Must leave clearance outside VV outer wall + half coil radial height
COIL_RADIAL_HEIGHT = 128.0   # Radial depth of modular coil casing (mm)
COIL_TOROIDAL_WIDTH = 86.0   # Toroidal width of modular coil casing (mm)
COIL_CORNER_RADIUS = 16.0    # Rounded corners of coil casing cross-section (mm)
COIL_CASING_RECESS = 12.0    # Side recess depth revealing copper HTS winding pack

# Centerline of coils sits at poloidal normal offset from plasma:
# Inner face of coil is at CWS_OFFSET - COIL_RADIAL_HEIGHT/2 = 285 - 64 = 221 mm (> 137 mm VV outer!)
CWS_OFFSET = 285.0           # Leaves ~84 mm radial gap between VV outer wall and coil inner face

# 3D Non-planar toroidal modulation parameters for modular coils (radians)
# phi(theta; u) = u + sum terms (strictly odd under (theta, u) -> (-theta, -u))
COIL_MOD_C1 = 0.064          # Primary helical twist: sin(theta - N_FP * u)
COIL_MOD_C2 = 0.040          # Bean/saddle curvature: sin(2*theta - N_FP * u)
COIL_MOD_C3 = 0.044          # Inboard/outboard sweep: sin(N_FP * u) * cos(theta)
COIL_MOD_C4 = -0.016         # Higher harmonic shaping: sin(2*N_FP * u) * cos(2*theta)

# ---------------------------------------------------------------------------
# Structural, cryostat, and facility envelopes (mm)
# ---------------------------------------------------------------------------
# Central support ring (5-lobed pentagonal W7-X-style cast ring tracking R_axis(phi))
# Inner bore stays clear of the cryostat central cylinder (CRYO_INNER_R + wall = 595 mm)
CSR_INNER_R_MEAN = 820.0
CSR_OUTER_R_MEAN = 1190.0
CSR_R_MOD = 155.0            # +155 mm outward lobe at bean (phi=0), -155 mm waist at triangle (phi=36)
CSR_HALF_Z = 390.0
CSR_FLANGE_THK = 55.0
CSR_WEB_THK = 48.0

# Poloidal Field (PF) / Trim Coils (upper & lower superconducting equilibrium rings)
PF_RING_R = 2580.0
PF_RING_Z = 1020.0
PF_RING_W = 110.0
PF_RING_H = 110.0

# Outer Cryostat Vessel (toroidal stainless-steel vacuum chamber)
CRYO_INNER_R = 560.0         # Central vertical access bore radius
CRYO_INNER_WALL_THK = 35.0
CRYO_OUTER_R = 3240.0        # Outer shell radius (diameter 6.48 m)
CRYO_OUTER_WALL_THK = 40.0
CRYO_HALF_Z = 1360.0         # Cryostat vertical extent: Z in [-1360, +1360] mm
CRYO_ENDPLATE_THK = 45.0

# Foundation / Torus Hall Support Base
FLOOR_Z = -1960.0            # Floor datum (mm)
BASE_RING_HEIGHT = 110.0     # Steel base plinth ring on floor: Z in [-1960, -1850]
BASE_RING_INNER_R = 960.0
BASE_RING_OUTER_R = 3160.0

# Cutaway configuration (default showcase)
DEFAULT_CRYO_SECTORS = 3     # 3 of 5 sectors (216 deg) shown on cutaway cryostat
DEFAULT_VV_SECTORS = 4       # 4 of 5 sectors (288 deg) shown on cutaway vacuum vessel

# Material & visual palette (sRGB hex, tuned for engineering CAD realism)
COLOR_PLASMA = "#d946ef"         # Luminous magenta-violet plasma core
COLOR_COIL_CASING = "#b87333"    # Warm bronze-copper cryogenic coil casing
COLOR_COIL_PACK = "#d99b43"      # Gold-amber HTS superconducting winding pack
COLOR_COIL_CLAMP = "#5a6672"     # Gunmetal steel intercoil clamps & flanges
COLOR_PF_COIL = "#2f4f6f"        # Deep slate-blue poloidal trim coils
COLOR_CSR = "#6c757d"            # Machined cast stainless central support ring
COLOR_VV = "#9aa5b1"             # Austenitic stainless steel vacuum vessel
COLOR_DIVERTOR = "#262a30"       # Dark CFC graphite / tungsten divertor tiles
COLOR_DIVERTOR_COOL = "#b5651d"  # Copper-alloy divertor cooling manifold
COLOR_PORT_DUCT = "#8b95a1"      # Brushed stainless steel port ducts
COLOR_PORT_FLANGE = "#c0c8d0"    # Bright machined vacuum flanges
COLOR_CRYOSTAT = "#c4ccd4"       # Satin brushed stainless outer cryostat
COLOR_CRYO_RIB = "#8e99a4"       # Darker structural stiffening ribs
COLOR_CRYO_FEED = "#3b82f6"      # Cryogenic helium supply manifold blue accent
COLOR_SUPPORT_LEG = "#475569"    # Structural painted steel support columns
COLOR_BASE_RING = "#334155"      # Heavy floor plinth ring


# ---------------------------------------------------------------------------
# Pure Python geometry evaluation (no build123d import at module level!)
# ---------------------------------------------------------------------------
def magnetic_axis_rz(phi: float) -> tuple[float, float]:
    """Return (R, Z) of the helical magnetic axis at toroidal angle phi (rad)."""
    a = N_FP * phi
    r = R0 + 140.0 * math.cos(a) + 12.0 * math.cos(2.0 * a)
    z = -115.0 * math.sin(a) - 10.0 * math.sin(2.0 * a)
    return r, z


def csr_radii(phi: float) -> tuple[float, float]:
    """Return (r_inner, r_outer) of the 5-lobed central support ring at toroidal angle phi."""
    c = math.cos(N_FP * phi)
    r_in = CSR_INNER_R_MEAN + 0.55 * CSR_R_MOD * c
    r_out = CSR_OUTER_R_MEAN + CSR_R_MOD * c
    return r_in, r_out


def plasma_rz(theta: float, phi: float) -> tuple[float, float]:
    """Return (R, Z) of the plasma LCFS at poloidal angle theta and toroidal angle phi (rad)."""
    a = N_FP * phi
    r = 0.0
    for m, n, coeff in PLASMA_R_MN:
        r += coeff * math.cos(m * theta - n * a)
    z = 0.0
    for m, n, coeff in PLASMA_Z_MN:
        z += coeff * math.sin(m * theta - n * a)
    return r, z


def plasma_drz_dtheta(theta: float, phi: float) -> tuple[float, float]:
    """Return poloidal tangent (dR/dtheta, dZ/dtheta) of the plasma LCFS."""
    a = N_FP * phi
    dr = 0.0
    for m, n, coeff in PLASMA_R_MN:
        if m != 0:
            dr -= m * coeff * math.sin(m * theta - n * a)
    dz = 0.0
    for m, n, coeff in PLASMA_Z_MN:
        if m != 0:
            dz += m * coeff * math.cos(m * theta - n * a)
    return dr, dz


def plasma_poloidal_normal_rz(theta: float, phi: float) -> tuple[float, float]:
    """Return unit outward normal (nR, nZ) in the poloidal plane of the plasma LCFS."""
    dr, dz = plasma_drz_dtheta(theta, phi)
    # Since theta runs CCW in (R, Z) (cos theta, sin theta), outward normal is (dz, -dr)
    mag = math.hypot(dr, dz)
    if mag < 1e-12:
        return 1.0, 0.0
    return dz / mag, -dr / mag


def offset_surface_rz(theta: float, phi: float, offset: float, smooth_factor: float = 0.0) -> tuple[float, float]:
    """Return (R, Z) on a conformal surface offset outward from the plasma LCFS.

    When smooth_factor > 0 (0..1), attenuates high-m bean indentation slightly so large
    offsets (like the coil winding surface) stay smooth and free of caustic cusps on
    the inboard concave side of the bean cross-section.
    """
    a = N_FP * phi
    r = 0.0
    dr = 0.0
    for m, n, coeff in PLASMA_R_MN:
        c = coeff * ((1.0 - smooth_factor) if m >= 2 else 1.0)
        ang = m * theta - n * a
        r += c * math.cos(ang)
        if m != 0:
            dr -= m * c * math.sin(ang)

    z = 0.0
    dz = 0.0
    for m, n, coeff in PLASMA_Z_MN:
        c = coeff * ((1.0 - smooth_factor) if m >= 2 else 1.0)
        ang = m * theta - n * a
        z += c * math.sin(ang)
        if m != 0:
            dz += m * c * math.cos(ang)

    mag = math.hypot(dr, dz)
    nr, nz = (dz / mag, -dr / mag) if mag > 1e-12 else (1.0, 0.0)
    return r + offset * nr, z + offset * nz


def rz_phi_to_xyz(r: float, z: float, phi: float) -> tuple[float, float, float]:
    """Convert cylindrical (R, Z, phi) to Cartesian (X, Y, Z)."""
    return (r * math.cos(phi), r * math.sin(phi), z)


def plasma_xyz(theta: float, phi: float) -> tuple[float, float, float]:
    r, z = plasma_rz(theta, phi)
    return rz_phi_to_xyz(r, z, phi)


def vv_xyz(theta: float, phi: float, outer: bool = False) -> tuple[float, float, float]:
    """Return (X, Y, Z) on the conformal vacuum vessel inner or outer surface."""
    off = VV_OUTER_OFFSET if outer else VV_INNER_OFFSET
    # Light attenuation of m>=2 concavity avoids tight inboard crease on the vessel shell
    r, z = offset_surface_rz(theta, phi, off, smooth_factor=0.30)
    return rz_phi_to_xyz(r, z, phi)


def coil_phi(theta: float, u: float) -> float:
    """Return the 3D non-planar toroidal angle phi(theta) for coil at base angle u (rad)."""
    a = N_FP * u
    dphi = (
        COIL_MOD_C1 * math.sin(theta - a)
        + COIL_MOD_C2 * math.sin(2.0 * theta - a)
        + COIL_MOD_C3 * math.sin(a) * math.cos(theta)
        + COIL_MOD_C4 * math.sin(2.0 * a) * math.cos(2.0 * theta)
    )
    return u + dphi


def coil_centerline_xyz(theta: float, u: float, radial_delta: float = 0.0) -> tuple[float, float, float]:
    """Return (X, Y, Z) on the 3D non-planar centerline of the coil at base angle u (rad).

    radial_delta shifts along the CWS outward poloidal normal (useful for guide spines
    or inner/outer coil surfaces).
    """
    phi = coil_phi(theta, u)
    # Stronger smoothing on CWS removes sharp concavity on inboard bean while keeping
    # the full dramatic D-bean-triangle envelope and helical excursion
    r, z = offset_surface_rz(theta, phi, CWS_OFFSET + radial_delta, smooth_factor=0.55)
    return rz_phi_to_xyz(r, z, phi)


def coil_frame(theta: float, u: float) -> tuple[
    tuple[float, float, float],
    tuple[float, float, float],
    tuple[float, float, float],
    tuple[float, float, float],
]:
    """Return (origin, tangent, outward_radial, toroidal_binormal) at (theta, u).

    Uses central finite differences for exact tangent and CWS normal projection so the
    cross-section frame is 100% twist-free and strictly periodic around theta in [0, 2*pi).
    """
    eps = 1e-4
    p = coil_centerline_xyz(theta, u, 0.0)
    p_plus = coil_centerline_xyz(theta + eps, u, 0.0)
    p_minus = coil_centerline_xyz(theta - eps, u, 0.0)
    tx = p_plus[0] - p_minus[0]
    ty = p_plus[1] - p_minus[1]
    tz = p_plus[2] - p_minus[2]
    t_len = math.sqrt(tx * tx + ty * ty + tz * tz)
    t = (tx / t_len, ty / t_len, tz / t_len)

    # Approximate outward normal from radial offset
    p_out = coil_centerline_xyz(theta, u, 10.0)
    nx = p_out[0] - p[0]
    ny = p_out[1] - p[1]
    nz = p_out[2] - p[2]
    # Gram-Schmidt orthogonalize outward normal against tangent
    dot = nx * t[0] + ny * t[1] + nz * t[2]
    rx = nx - dot * t[0]
    ry = ny - dot * t[1]
    rz = nz - dot * t[2]
    r_len = math.sqrt(rx * rx + ry * ry + rz * rz)
    r_vec = (rx / r_len, ry / r_len, rz / r_len)

    # Binormal b = t x r (points roughly in toroidal direction)
    b_vec = (
        t[1] * r_vec[2] - t[2] * r_vec[1],
        t[2] * r_vec[0] - t[0] * r_vec[2],
        t[0] * r_vec[1] - t[1] * r_vec[0],
    )
    return p, t, r_vec, b_vec


def all_coil_placements_deg() -> list[tuple[int, int, int, float, bool]]:
    """Return placement specs for all 40 modular coils.

    Each tuple is (global_idx, period_idx, coil_type_idx_0_to_3, z_rot_deg, flipped_x180).
    In period p (0..4):
      - Half 1: coil types 0, 1, 2, 3 rotated by Z = p * 72 deg (not flipped)
      - Half 2: coil types 3, 2, 1, 0 flipped 180 deg around X, then rotated by Z = (p+1) * 72 deg
    """
    specs = []
    idx = 0
    for p in range(N_FP):
        for ctype in range(COILS_PER_HALF):
            specs.append((idx, p, ctype, p * PERIOD_DEG, False))
            idx += 1
        for ctype in range(COILS_PER_HALF - 1, -1, -1):
            specs.append((idx, p, ctype, (p + 1) * PERIOD_DEG, True))
            idx += 1
    return specs


def transform_coil_point(
    pt: tuple[float, float, float], z_rot_deg: float, flipped_x180: bool
) -> tuple[float, float, float]:
    """Apply the rigid stellarator coil placement transform to a 3D point."""
    x, y, z = pt
    if flipped_x180:
        y, z = -y, -z
    ang = math.radians(z_rot_deg)
    ca, sa = math.cos(ang), math.sin(ang)
    return (x * ca - y * sa, x * sa + y * ca, z)
