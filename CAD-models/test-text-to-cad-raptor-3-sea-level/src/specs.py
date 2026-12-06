"""Shared dimensions, contour math, material looks, and TVC kinematics for SpaceX Raptor 3 (Sea Level).

Units: millimetres (mm), +Z up, engine thrust centerline along Z (X=0, Y=0).
Z = 0.0 mm is the nozzle exit plane; Z = 3100.0 mm is the top vehicle thrust-puck interface plane.
"""

from __future__ import annotations

import math

from cad import model

# ---------------------------------------------------------------------------
# Parametric top-level specifications (real-world SpaceX Raptor 3 Sea-Level)
# ---------------------------------------------------------------------------
EXIT_DIAMETER = model.param("exit_diameter", 1300.0, min=1150.0, max=1450.0, step=10.0, unit="mm")
THROAT_DIAMETER = model.param("throat_diameter", 212.0, min=190.0, max=240.0, step=2.0, unit="mm")
NOZZLE_LENGTH = model.param("nozzle_length", 1520.0, min=1350.0, max=1700.0, step=10.0, unit="mm")
TOTAL_HEIGHT = model.param("total_height", 3100.0, min=2900.0, max=3300.0, step=10.0, unit="mm")
GIMBAL_MAX_DEG = model.param("gimbal_max_deg", 15.0, min=5.0, max=18.0, step=1.0, unit="deg")

# Derived Nozzle radii (expansion ratio ~34.34:1 at nominal 1300/212 mm)
R_EXIT_OUT = EXIT_DIAMETER / 2.0        # 650.0 mm (includes exit toroidal manifold collar)
R_EXIT_JACKET = R_EXIT_OUT - 9.0        # 641.0 mm nominal outer closeout shell at exit
R_EXIT_IN = R_EXIT_OUT - 28.0           # 622.0 mm inner gas wall at exit -> (622/106)^2 = 34.43
R_THROAT_IN = THROAT_DIAMETER / 2.0     # 106.0 mm inner throat radius
R_THROAT_LINER_OUT = R_THROAT_IN + 11.0 # 117.0 mm GRCop liner OD at throat
R_THROAT_COOLANT_GAP = 5.0              # 5.0 mm annular regen cooling passage
R_THROAT_JACKET_IN = R_THROAT_LINER_OUT + R_THROAT_COOLANT_GAP  # 122.0 mm
R_THROAT_JACKET_OUT = 148.0             # 148.0 mm outer superalloy jacket radius at throat

# Z stations (mm)
Z_EXIT = 0.0
Z_EXIT_MANIFOLD_TOP = 46.0
Z_LINER_BOTTOM = 16.0                   # Copper liner seats on exit manifold internal step at Z=16
Z_THROAT = NOZZLE_LENGTH                # 1520.0 mm
Z_MCC_CONV_TOP = Z_THROAT + 190.0       # 1710.0 mm (converging section ends)
Z_MCC_CYL_TOP = Z_MCC_CONV_TOP + 370.0  # 2080.0 mm (main combustion chamber cylinder ends)
Z_INJECTOR_TOP = Z_MCC_CYL_TOP + 40.0   # 2120.0 mm (main injector plate top / dome base)
Z_HOT_GAS_TOP = Z_INJECTOR_TOP + 170.0  # 2290.0 mm (main hot-gas manifold top -> ox preburner base)
Z_OX_PREBURNER_TOP = Z_HOT_GAS_TOP + 270.0   # 2560.0 mm
Z_LOX_VOLUTE_TOP = Z_OX_PREBURNER_TOP + 210.0  # 2770.0 mm
Z_GIMBAL_CENTER = TOTAL_HEIGHT - 225.0  # 2875.0 mm (cardan gimbal pivot plane)
Z_THRUST_PUCK_TOP = TOTAL_HEIGHT        # 3100.0 mm

# Main Combustion Chamber (MCC) radii (mm)
R_MCC_IN = 180.0                        # 360 mm chamber ID (contraction ratio 2.88)
R_MCC_LINER_OUT = 192.0                 # 12 mm GRCop copper liner thickness
R_MCC_JACKET_IN = 198.0                 # 6 mm annular regen cooling passage
R_MCC_JACKET_OUT = 246.0                # 48 mm thick 350-bar SX500 pressure jacket
R_MCC_UPPER_MANIFOLD = 272.0            # Upper regen collector manifold ring OD/2
R_MCC_LOWER_MANIFOLD = 186.0            # Lower throat coolant manifold OD/2

# Powerhead & Turbopump datums (mm)
OX_PB_R_BASE = 186.0
OX_PB_R_MID = 164.0
OX_PB_R_TOP = 178.0

LOX_VOLUTE_Z_MID = (Z_OX_PREBURNER_TOP + Z_LOX_VOLUTE_TOP) / 2.0  # 2665.0 mm
LOX_INLET_R_OUT = 92.0
LOX_INLET_R_IN = 78.0

# Side-mounted CH4 Turbopump (top) + Fuel-Rich Preburner/Turbine (bottom) on +X side
# Mirrors the authentic Raptor FFSC shaft stack: cryogenic pumps on top near tank feedlines,
# hot turbines on bottom right beside the Main Injector Hot-Gas Manifold.
CH4_PUMP_X = 445.0
CH4_PUMP_Y = 0.0
CH4_TURBINE_Z_BOT = 2165.0
CH4_TURBINE_Z_TOP = 2535.0
CH4_TURBINE_R_BOT = 120.0
CH4_TURBINE_R_TOP = 130.0
CH4_VOLUTE_Z_BOT = 2535.0
CH4_VOLUTE_Z_TOP = 2745.0
CH4_VOLUTE_Z_MID = 2640.0
CH4_VOLUTE_R = 136.0
CH4_INLET_X = 445.0
CH4_INLET_R_OUT = 76.0
CH4_INLET_R_IN = 64.0

# Fuel-rich hot-gas crossover duct endpoints (flat vertical mating faces at X=315 and X=250)
FUEL_HGD_START = (315.0, 0.0, 2235.0)                 # Fuel turbine exhaust boss flat face (X=315)
FUEL_HGD_END = (250.0, 0.0, 2205.0)                   # Main injector hot-gas manifold flat face (X=250)
FUEL_HGD_R_OUT = 74.0
FUEL_HGD_R_IN = 56.0

# Gimbal Cardan & Thrust Mount datums (mm)
CARDAN_R_IN = 152.0                     # Clears central LOX bellows (R~104 mm) at +/-15 deg
CARDAN_R_OUT = 212.0
CARDAN_HEIGHT = 86.0
CARDAN_PIN_R = 30.0
THRUST_PUCK_R_OUT = 345.0
THRUST_PUCK_R_IN = 148.0

# Dual Electromechanical TVC Actuators (orthogonal 90 deg spacing on -X half, clear of CH4 pump)
TVC_AZIMUTH_DEG = {
    "pitch": 135.0,   # (-X, +Y) quadrant
    "yaw": -135.0,    # (-X, -Y) quadrant
}
TVC_LOWER_R = 375.0
TVC_LOWER_Z = 1965.0
TVC_UPPER_R = 465.0
TVC_UPPER_Z = 2975.0
TVC_CYLINDER_R = 44.0
TVC_ROD_R = 23.0
TVC_CLEVIS_PIN_R = 18.0


# ---------------------------------------------------------------------------
# Rao Parabolic Bell Nozzle Contour Math
# ---------------------------------------------------------------------------
def rao_bell_bezier_points() -> tuple[tuple[float, float], tuple[float, float], tuple[float, float], tuple[float, float]]:
    """Return exact inner contour anchor & Bezier control points from throat down to exit.

    Returns:
        (p_throat, p_n, p_ctrl, p_exit) as (r, z) pairs:
        - Circular throat arc from p_throat (vertical tangent) to p_n (angle theta_n = 32 deg)
        - Exact quadratic Bezier parabola from p_n through p_ctrl to p_exit (exit angle 7.5 deg)
    """
    r_arc = 58.0
    theta_n = math.radians(32.0)
    theta_e = math.radians(7.5)

    p_throat = (R_THROAT_IN, Z_THROAT)
    r_n = R_THROAT_IN + r_arc * (1.0 - math.cos(theta_n))
    z_n = Z_THROAT - r_arc * math.sin(theta_n)
    p_n = (r_n, z_n)
    p_exit = (R_EXIT_IN, Z_EXIT)

    # Intersect tangent from p_n (slope dr/d(-z) = tan(theta_n)) with tangent from p_exit (tan(theta_e))
    tn = math.tan(theta_n)
    te = math.tan(theta_e)
    z_ctrl = (R_EXIT_IN - r_n - tn * z_n) / (te - tn)
    r_ctrl = R_EXIT_IN - te * z_ctrl
    p_ctrl = (r_ctrl, z_ctrl)
    return p_throat, p_n, p_ctrl, p_exit


def eval_rao_inner(t: float) -> tuple[float, float]:
    """Evaluate quadratic Bezier inner bell contour at parameter t in [0, 1] (0=near throat, 1=exit)."""
    _, p_n, p_ctrl, p_exit = rao_bell_bezier_points()
    u = 1.0 - t
    r = u * u * p_n[0] + 2.0 * u * t * p_ctrl[0] + t * t * p_exit[0]
    z = u * u * p_n[1] + 2.0 * u * t * p_ctrl[1] + t * t * p_exit[1]
    return (r, z)


def rao_inner_r_at_z(z_target: float) -> float:
    """Return inner nozzle gas wall radius R(z) for any z in [Z_EXIT, Z_THROAT]."""
    p_throat, p_n, p_ctrl, p_exit = rao_bell_bezier_points()
    if z_target >= p_n[1]:
        r_arc = 58.0
        dz = min(max(Z_THROAT - z_target, 0.0), r_arc)
        return R_THROAT_IN + r_arc - math.sqrt(max(r_arc * r_arc - dz * dz, 0.0))
    # Solve quadratic Bezier z(t) = z_target via bisection (strictly monotonic)
    lo, hi = 0.0, 1.0
    for _ in range(40):
        mid = 0.5 * (lo + hi)
        _, z_mid = eval_rao_inner(mid)
        if z_mid > z_target:
            lo = mid
        else:
            hi = mid
    r_val, _ = eval_rao_inner(0.5 * (lo + hi))
    return r_val


def nozzle_wall_radii_at_z(z: float) -> tuple[float, float, float, float]:
    """Return (r_in, r_liner_out, r_jacket_in, r_jacket_out) at station z in [Z_EXIT, Z_THROAT]."""
    frac = min(max((Z_THROAT - z) / (Z_THROAT - Z_EXIT), 0.0), 1.0)  # 0 at throat, 1 at exit
    r_in = rao_inner_r_at_z(z)
    t_liner = 11.0 * (1.0 - frac) + 8.0 * frac
    t_gap = R_THROAT_COOLANT_GAP * (1.0 - frac) + 4.0 * frac
    t_jacket = 26.0 * (1.0 - frac) + 11.0 * frac
    r_liner_out = r_in + t_liner
    r_jacket_in = r_liner_out + t_gap
    r_jacket_out = r_jacket_in + t_jacket
    return (r_in, r_liner_out, r_jacket_in, r_jacket_out)


# ---------------------------------------------------------------------------
# 3D Analytic TVC Gimbal Kinematics Solver
# ---------------------------------------------------------------------------
def tvc_anchor_points(side: str) -> tuple[tuple[float, float, float], tuple[float, float, float]]:
    """Return (p_upper, p_lower) world coordinates for 'pitch' or 'yaw' TVC actuator at neutral."""
    az = math.radians(TVC_AZIMUTH_DEG[side])
    ca, sa = math.cos(az), math.sin(az)
    p_upper = (TVC_UPPER_R * ca, TVC_UPPER_R * sa, TVC_UPPER_Z)
    p_lower = (TVC_LOWER_R * ca, TVC_LOWER_R * sa, TVC_LOWER_Z)
    return p_upper, p_lower


def _rot_x(v: tuple[float, float, float], deg: float) -> tuple[float, float, float]:
    rad = math.radians(deg)
    c, s = math.cos(rad), math.sin(rad)
    return (v[0], c * v[1] - s * v[2], s * v[1] + c * v[2])


def _rot_y(v: tuple[float, float, float], deg: float) -> tuple[float, float, float]:
    rad = math.radians(deg)
    c, s = math.cos(rad), math.sin(rad)
    return (c * v[0] + s * v[2], v[1], -s * v[0] + c * v[2])


def solve_tvc_pose(pitch_deg: float, yaw_deg: float) -> dict[str, float]:
    """Compute exact joint values so both TVC actuators stay locked on the engine clevis lugs.

    Gimbal kinematic chain (from ground thrust_puck_adapter):
      1. gimbal_yaw   : RevoluteJoint about Y axis at (0, 0, Z_GIMBAL_CENTER)  -> cardan_ring
      2. gimbal_pitch : RevoluteJoint about X axis at (0, 0, Z_GIMBAL_CENTER)  -> engine_core
    So a point P on the engine transforms as:
      P' = G + R_y(yaw_deg) * R_x(pitch_deg) * (P - G)

    Each TVC actuator kinematic chain (from ground thrust_puck_adapter at P_upper):
      Let local actuator frame at neutral have:
        - e_z0 = unit vector from P_upper to P_lower_0 (nominal cylinder axis)
        - e_t  = horizontal tangential axis (-sin(az), cos(az), 0)  [swivel_a axis]
        - e_r  = e_t x e_z0                                        [swivel_b axis, in radial-Z plane]
      Then rotation by swivel_a (about e_t) followed by swivel_b (about rotated e_r) maps e_z0 to:
        d = cos(b)*cos(a)*e_z0 - sin(a)*e_r_perp + ...
      Exact inverse kinematics projects unit target vector u = (P_lower' - P_upper) / L onto (e_t, e_r, e_z0)!
    """
    g = (0.0, 0.0, Z_GIMBAL_CENTER)
    joints: dict[str, float] = {
        "gimbal_yaw": float(yaw_deg),
        "gimbal_pitch": float(pitch_deg),
    }

    for side in ("pitch", "yaw"):
        p_up, p_lo0 = tvc_anchor_points(side)
        # Nominal vector & length
        v0 = (p_lo0[0] - p_up[0], p_lo0[1] - p_up[1], p_lo0[2] - p_up[2])
        L0 = math.sqrt(v0[0] ** 2 + v0[1] ** 2 + v0[2] ** 2)
        ez0 = (v0[0] / L0, v0[1] / L0, v0[2] / L0)

        az = math.radians(TVC_AZIMUTH_DEG[side])
        # Tangent axis (horizontal, perpendicular to radial direction)
        et = (-math.sin(az), math.cos(az), 0.0)
        # Third orthogonal axis: er = et x ez0 (lies in the radial-vertical plane)
        er = (
            et[1] * ez0[2] - et[2] * ez0[1],
            et[2] * ez0[0] - et[0] * ez0[2],
            et[0] * ez0[1] - et[1] * ez0[0],
        )

        # Transform lower clevis lug by R_y(yaw) * R_x(pitch) about G
        rel = (p_lo0[0] - g[0], p_lo0[1] - g[1], p_lo0[2] - g[2])
        rel_rot = _rot_y(_rot_x(rel, pitch_deg), yaw_deg)
        p_lo = (g[0] + rel_rot[0], g[1] + rel_rot[1], g[2] + rel_rot[2])

        v = (p_lo[0] - p_up[0], p_lo[1] - p_up[1], p_lo[2] - p_up[2])
        L = math.sqrt(v[0] ** 2 + v[1] ** 2 + v[2] ** 2)
        u = (v[0] / L, v[1] / L, v[2] / L)

        # Components of target direction u in orthonormal basis (et, er, ez0):
        # Applying R(et, alpha) then R(er', beta) to ez0:
        #   1) R(er, beta) * ez0 = cos(beta)*ez0 + sin(beta)*et   (since er x ez0 = +et!)
        #   2) R(et, alpha) * [cos(beta)*ez0 + sin(beta)*et]
        #      = sin(beta)*et + cos(beta)*[cos(alpha)*ez0 - sin(alpha)*er]  (since et x ez0 = +er, Wait: check sign!)
        # Let's check exact cross product:
        #   et x ez0 = er  =>  R(et, +alpha) * ez0 = cos(alpha)*ez0 + sin(alpha)*er
        #   er x ez0 = -et =>  R(er, +beta)  * ez0 = cos(beta)*ez0 - sin(beta)*et
        # Check: (et, er, ez0) has et x er = (et x (et x ez0)) = -ez0 -> LEFT-handed unless we check!
        # Let's verify: et . ez0 = 0, |et|=1, |ez0|=1 => |er|=1, er = et x ez0 => (et, ez0, er) is RIGHT-handed!
        # Therefore:
        #   et x ez0 = +er
        #   er x ez0 = (et x ez0) x ez0 = -et
        # So applying R(et, alpha) first (parent joint on ground), then R(er_local, beta) (child joint on gimbal yoke):
        #   u = R(et, alpha) * R(er, beta) * ez0
        #     = R(et, alpha) * (cos(beta)*ez0 - sin(beta)*et)
        #     = -sin(beta)*et + cos(beta)*(cos(alpha)*ez0 + sin(alpha)*er)
        # Therefore:
        #   u . et  = -sin(beta)
        #   u . er  =  cos(beta) * sin(alpha)
        #   u . ez0 =  cos(beta) * cos(alpha)
        u_t = u[0] * et[0] + u[1] * et[1] + u[2] * et[2]
        u_r = u[0] * er[0] + u[1] * er[1] + u[2] * er[2]
        u_z = u[0] * ez0[0] + u[1] * ez0[1] + u[2] * ez0[2]

        beta_rad = math.asin(max(-1.0, min(1.0, -u_t)))
        alpha_rad = math.atan2(u_r, u_z)

        joints[f"tvc_{side}_swivel_a"] = math.degrees(alpha_rad)
        joints[f"tvc_{side}_swivel_b"] = math.degrees(beta_rad)
        joints[f"tvc_{side}_stroke"] = L - L0

    return joints


def tvc_local_basis(side: str) -> tuple[
    tuple[float, float, float],
    tuple[float, float, float],
    tuple[float, float, float],
    tuple[float, float, float],
    float,
]:
    """Return (p_upper, et, er, ez0, L0) for building and rigging a TVC actuator."""
    p_up, p_lo0 = tvc_anchor_points(side)
    v0 = (p_lo0[0] - p_up[0], p_lo0[1] - p_up[1], p_lo0[2] - p_up[2])
    L0 = math.sqrt(v0[0] ** 2 + v0[1] ** 2 + v0[2] ** 2)
    ez0 = (v0[0] / L0, v0[1] / L0, v0[2] / L0)
    az = math.radians(TVC_AZIMUTH_DEG[side])
    et = (-math.sin(az), math.cos(az), 0.0)
    er = (
        et[1] * ez0[2] - et[2] * ez0[1],
        et[2] * ez0[0] - et[0] * ez0[2],
        et[0] * ez0[1] - et[1] * ez0[0],
    )
    return p_up, et, er, ez0, L0


# ---------------------------------------------------------------------------
# Material Factories (called inside @model bodies so bd_materials loads lazily)
# ---------------------------------------------------------------------------
def mat_inconel_sx500():
    """SX500 / Inconel 718 satin nickel superalloy (Raptor 3 structural jacket & preburners)."""
    from bd_materials import metals

    m = metals.alloy_steel()
    m.pbr = m.pbr.override(roughness=0.32, metalness=0.90, anisotropy=0.25)
    return m, "#6c7480"


def mat_inconel_cast():
    """3D-printed / cast SX500 matte-satin superalloy for manifolds and volute castings."""
    from bd_materials import metals

    m = metals.alloy_steel()
    m.pbr = m.pbr.override(roughness=0.42, metalness=0.86)
    return m, "#828a96"


def mat_grcop_copper():
    """GRCop-42 copper-chromium-niobium alloy for inner combustion chamber & nozzle liner."""
    from bd_materials import metals

    m = metals.copper()
    m.pbr = m.pbr.override(roughness=0.26, metalness=0.95)
    return m, "#c47448"


def mat_stainless_304l():
    """Brushed 304L stainless steel for ducts, stiffener bands, and bellows."""
    from bd_materials import metals

    m = metals.stainless()
    m.pbr = m.pbr.override(roughness=0.24, metalness=0.94, anisotropy=0.35)
    return m, "#c2cad4"


def mat_titanium_forged():
    """Machined Ti-6Al-4V aerospace titanium for gimbal cardan, thrust saddle, and clevises."""
    from bd_materials import metals

    m = metals.titanium()
    m.pbr = m.pbr.override(roughness=0.28, metalness=0.90)
    return m, "#949aa4"


def mat_actuator_dark():
    """Hard-anodized dark aerospace aluminum/steel for TVC servo housings & controller pod."""
    from cad.build123d import materials

    return materials.anodized("#2c323b"), "#2c323b"


def mat_chrome_rod():
    """Mirror-ground hardened steel piston rod for TVC actuators."""
    from bd_materials import metals

    m = metals.stainless()
    m.pbr = m.pbr.override(roughness=0.10, metalness=0.98)
    return m, "#dce2e8"


def mat_thermal_gold():
    """Heat-tinted Inconel / metallic gold-amber accent for valve caps and cryogenic bellows."""
    from bd_materials import metals

    m = metals.bronze()
    m.pbr = m.pbr.override(roughness=0.32, metalness=0.92)
    return m, "#b59153"


def apply_look(part, look_fn):
    """Apply (material, srgb_hex) to a finished part in the right order (material first, then color)."""
    mat, color = look_fn()
    part.material = mat
    part.color = color
    return part
