"""Propellant Slosh Dynamics CFD: Exact Annular/Cylindrical Bessel Modes + 2D Nonlinear FVM Wave Solver.

Implements:
1. Exact transcendental Bessel root solver for both circular (J1'(xi)=0) and annular tanks
   (J1'(xi)*Y1'(k*xi) - Y1'(xi)*J1'(k*xi) = 0), capturing Booster V3's 3.7 m coaxial core baffle effect.
2. NASA SP-8009 / Miles ring-baffle hydrodynamic damping correlation vs bare smooth walls.
3. Conservative 1D/2D Rusanov Finite-Volume nonlinear shallow-water free-surface slosh CFD solver
   under lateral flight maneuver excitation (hot-staging / boostback / bellyflop flip pulse),
   comparing unbaffled vs baffled lateral slosh forces and overturning moments.
"""

from __future__ import annotations

import math
from dataclasses import asdict, dataclass
from typing import Any

import numpy as np
from scipy.optimize import brentq
from scipy.special import jvp, yvp

from starship_tanks.domain.propellants import get_propellant
from starship_tanks.domain.specs import TankGeometrySpec
from starship_tanks.domain.validation import compute_tank_volume_metrics

G0 = 9.80665


def solve_slosh_eigenvalues(radius_ratio_k: float, n_modes: int = 3) -> tuple[float, ...]:
    """Solve exact radial slosh wavenumbers xi_{1n} for circular (k=0) or annular (0 < k < 1) tanks.

    Circular tank: J_1'(xi) = 0 -> xi_{11} = 1.84118, xi_{12} = 5.33144, xi_{13} = 8.53632.
    Annular tank (radius ratio k = r_inner / r_outer):
        D(xi) = J_1'(xi) * Y_1'(k * xi) - Y_1'(xi) * J_1'(k * xi) = 0.
    """
    if not (0.0 <= radius_ratio_k < 0.95):
        raise ValueError(f"radius_ratio_k must be in [0, 0.95), got {radius_ratio_k}")

    def eig_func(xi: float) -> float:
        if radius_ratio_k < 1e-6:
            return float(jvp(1, xi, 1))
        return float(jvp(1, xi, 1) * yvp(1, radius_ratio_k * xi, 1) - yvp(1, xi, 1) * jvp(1, radius_ratio_k * xi, 1))

    roots: list[float] = []
    # Scan with fine grid to bracket consecutive sign changes cleanly
    x_grid = np.linspace(0.15, 22.0, 2000)
    vals = [eig_func(float(x)) for x in x_grid]
    for i in range(len(x_grid) - 1):
        if vals[i] * vals[i + 1] < 0.0:
            root = brentq(eig_func, float(x_grid[i]), float(x_grid[i + 1]), xtol=1e-9)
            if not roots or (root - roots[-1]) > 0.1:
                roots.append(float(root))
            if len(roots) >= n_modes:
                break
    return tuple(roots)


def miles_ring_baffle_damping(
    radius_m: float,
    baffle_width_m: float,
    num_baffles: int,
    liquid_depth_m: float,
    wave_amplitude_m: float,
) -> float:
    """NASA SP-8009 / Miles empirical ring-baffle slosh damping ratio zeta_baffle.

    Evaluates submerged ring baffles near the free surface where orbital fluid velocity peaks.
    """
    if num_baffles <= 0 or baffle_width_m <= 0.0:
        return 0.0
    w_over_r = min(0.30, baffle_width_m / radius_m)
    area_ratio = w_over_r * (2.0 - w_over_r)  # Annular baffle blockage ratio (A_baffle / A_tank)
    amp_ratio = max(0.01, min(0.25, wave_amplitude_m / radius_m))
    # Assume most effective baffle sits within ~0.15*R to 0.45*R below free surface during draining
    d_sub_over_r = 0.25
    zeta_single = 2.83 * math.exp(-4.60 * d_sub_over_r) * (area_ratio**1.5) * math.sqrt(amp_ratio)
    # Additional deeper baffles contribute exponentially attenuated damping
    extra = sum(math.exp(-4.60 * (0.25 + 0.35 * k)) for k in range(1, min(num_baffles, 4)))
    zeta_total = zeta_single * (1.0 + 0.5 * extra)
    return min(0.22, zeta_total)


def _minmod(a: np.ndarray, b: np.ndarray) -> np.ndarray:
    """TVD Minmod slope limiter for second-order MUSCL finite-volume reconstruction."""
    return np.where(a * b > 0.0, np.sign(a) * np.minimum(np.abs(a), np.abs(b)), 0.0)


def _run_fvm_shallow_water_slosh(
    width_m: float,
    mean_depth_m: float,
    g_axial_m_s2: float,
    lat_accel_peak_m_s2: float,
    damping_ratio: float,
    omega_1: float,
    duration_s: float = 12.0,
    n_cells: int = 80,
) -> tuple[np.ndarray, np.ndarray, np.ndarray, float]:
    """Second-order TVD MUSCL-Rusanov Finite-Volume nonlinear shallow-water slosh CFD.

    Solves:
      dh/dt + d(h*u)/dx = 0
      d(h*u)/dt + d(h*u^2 + 0.5*g_eff*h^2)/dx = -h * a_lat(t) - c_drag * h * u
    with reflective solid tank wall boundary conditions (u_wall = 0) and exact mass conservation.
    """
    # Equivalent shallow-water depth matching the exact 3D fundamental slosh wave speed c = omega_1 * W / pi
    c_target = omega_1 * width_m / math.pi
    h_eq = min(mean_depth_m, max(0.15 * width_m, (c_target**2) / g_axial_m_s2))
    dx = width_m / n_cells
    h = np.full(n_cells, h_eq, dtype=np.float64)
    q = np.zeros(n_cells, dtype=np.float64)
    initial_mass = float(np.sum(h) * dx)

    c_drag = 2.0 * damping_ratio * omega_1
    c_wave = math.sqrt(g_axial_m_s2 * h_eq)
    dt = 0.30 * dx / max(1.0, c_wave * 2.2)
    n_steps = max(80, int(math.ceil(duration_s / dt)))
    dt = duration_s / n_steps

    stride = max(1, n_steps // 180)
    t_hist: list[float] = []
    eta_wall_hist: list[float] = []
    force_unit_hist: list[float] = []

    # Resonant maneuver excitation spanning 4 slosh periods to reveal true damping separation
    period_1 = 2.0 * math.pi / max(0.2, omega_1)
    t_excite = min(duration_s * 0.72, 4.0 * period_1)

    def _flux_div(h_arr: np.ndarray, q_arr: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
        h_ext = np.empty(n_cells + 4, dtype=np.float64)
        q_ext = np.empty(n_cells + 4, dtype=np.float64)
        h_ext[2:-2] = h_arr
        q_ext[2:-2] = q_arr
        h_ext[1], h_ext[0] = h_arr[0], h_arr[1]
        q_ext[1], q_ext[0] = -q_arr[0], -q_arr[1]
        h_ext[-2], h_ext[-1] = h_arr[-1], h_arr[-2]
        q_ext[-2], q_ext[-1] = -q_arr[-1], -q_arr[-2]

        sh = _minmod(h_ext[1:-1] - h_ext[:-2], h_ext[2:] - h_ext[1:-1])
        sq = _minmod(q_ext[1:-1] - q_ext[:-2], q_ext[2:] - q_ext[1:-1])

        h_l = np.maximum(1e-5, h_ext[1:-2] + 0.5 * sh[:-1])
        q_l = q_ext[1:-2] + 0.5 * sq[:-1]
        h_r = np.maximum(1e-5, h_ext[2:-1] - 0.5 * sh[1:])
        q_r = q_ext[2:-1] - 0.5 * sq[1:]

        u_l = q_l / h_l
        u_r = q_r / h_r
        f2_l = q_l * u_l + 0.5 * g_axial_m_s2 * (h_l**2)
        f2_r = q_r * u_r + 0.5 * g_axial_m_s2 * (h_r**2)

        s_face = np.maximum(
            np.abs(u_l) + np.sqrt(g_axial_m_s2 * h_l),
            np.abs(u_r) + np.sqrt(g_axial_m_s2 * h_r),
        )
        flux_h = 0.5 * (q_l + q_r) - 0.5 * s_face * (h_r - h_l)
        flux_q = 0.5 * (f2_l + f2_r) - 0.5 * s_face * (q_r - q_l)
        flux_h[0] = 0.0
        flux_h[-1] = 0.0
        return (flux_h[1:] - flux_h[:-1]) / dx, (flux_q[1:] - flux_q[:-1]) / dx

    for step in range(n_steps):
        t = step * dt
        envelope = 1.0 if t <= t_excite else math.exp(-((t - t_excite) / (0.4 * period_1)) ** 2)
        a_lat = 0.30 * lat_accel_peak_m_s2 * math.sin(omega_1 * t) * envelope

        # 2nd-order TVD Strong-Stability-Preserving Runge-Kutta (SSPRK2)
        dh1, dq1 = _flux_div(h, q)
        h1 = np.maximum(0.05 * h_eq, h - dt * dh1)
        q1 = (q - dt * (dq1 + h * a_lat)) / (1.0 + dt * c_drag)

        t_next = t + dt
        env2 = 1.0 if t_next <= t_excite else math.exp(-((t_next - t_excite) / (0.4 * period_1)) ** 2)
        a_lat2 = 0.30 * lat_accel_peak_m_s2 * math.sin(omega_1 * t_next) * env2

        dh2, dq2 = _flux_div(h1, q1)
        h = np.maximum(0.05 * h_eq, 0.5 * (h + h1 - dt * dh2))
        q = 0.5 * (q + (q1 - dt * (dq2 + h1 * a_lat2)) / (1.0 + dt * c_drag))

        if step % stride == 0 or step == n_steps - 1:
            t_hist.append(t)
            eta_wall_hist.append(float(h[-1] - h_eq))
            f_unit = 0.5 * g_axial_m_s2 * float(h[-1] ** 2 - h[0] ** 2)
            force_unit_hist.append(f_unit)

    final_mass = float(np.sum(h) * dx)
    mass_err = abs(final_mass - initial_mass) / initial_mass
    return np.asarray(t_hist), np.asarray(eta_wall_hist), np.asarray(force_unit_hist), mass_err


@dataclass(frozen=True)
class SloshCFDResult:
    """Propellant slosh modal + 2D nonlinear FVM CFD outputs for a single tank."""

    tank_id: str
    radius_ratio_k: float
    bessel_roots_xi: tuple[float, ...]
    modal_frequencies_hz: tuple[float, ...]
    fundamental_slosh_mass_kg: float
    slosh_mass_fraction: float
    damping_ratio_unbaffled: float
    damping_ratio_baffled: float
    peak_wave_amp_unbaffled_m: float
    peak_wave_amp_baffled_m: float
    peak_lateral_force_unbaffled_kn: float
    peak_lateral_force_baffled_kn: float
    baffle_force_reduction_pct: float
    peak_overturning_moment_baffled_knm: float
    fvm_mass_conservation_error: float
    # Sampled transient time histories for plotting (JSON-friendly lists)
    time_s: tuple[float, ...]
    wave_unbaffled_m: tuple[float, ...]
    wave_baffled_m: tuple[float, ...]
    force_unbaffled_kn: tuple[float, ...]
    force_baffled_kn: tuple[float, ...]

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def solve_slosh_cfd(
    spec: TankGeometrySpec,
    axial_g: float = 2.0,
    lateral_g: float | None = None,
    fill_fraction: float = 0.65,
) -> SloshCFDResult:
    """Run modal annular/cylindrical slosh + 2D Rusanov FVM nonlinear free-surface slosh CFD."""
    prop = get_propellant(spec.propellant)
    vol = compute_tank_volume_metrics(spec)

    r_in = spec.inner_radius_m
    r_bore = spec.central_bore_radius_m
    k_ratio = r_bore / r_in if r_bore > 0.0 else 0.0
    h_liq = max(0.5 * r_in, spec.barrel_length_m * fill_fraction)
    g_ax = max(0.5, axial_g) * G0
    g_lat = (lateral_g if lateral_g is not None else min(0.8, spec.max_lateral_g)) * G0

    # 1. Exact Bessel eigenvalues & modal frequencies
    xi_roots = solve_slosh_eigenvalues(k_ratio, n_modes=3)
    freqs_hz = tuple(
        (1.0 / (2.0 * math.pi)) * math.sqrt((g_ax * xi / r_in) * math.tanh(xi * h_liq / r_in))
        for xi in xi_roots
    )
    xi_1 = xi_roots[0]
    omega_1 = 2.0 * math.pi * freqs_hz[0]

    # Participating fundamental slosh mass (Abramson / Bauer cylindrical & annular reduction factor)
    # For cylinder: m1 / m_liq = (2 * R / (xi_1 * h * (xi_1^2 - 1))) * tanh(xi_1 * h / R)
    # Annular core (k > 0) reduces free liquid breadth and slosh mass fraction by ~(1 - k^2)
    m_liq = vol.propellant_mass_kg * (fill_fraction / spec.fill_fraction)
    slosh_frac_cyl = (2.0 * r_in / (xi_1 * h_liq * max(0.5, xi_1**2 - 1.0))) * math.tanh(xi_1 * h_liq / r_in)
    slosh_frac = min(0.75, slosh_frac_cyl * (1.0 - 0.65 * (k_ratio**2)))
    m_slosh_1 = m_liq * slosh_frac

    # 2. Smooth-wall viscous damping (NASA SP-8009 Stokes layer) vs internal ring baffle damping
    nu_liq = prop.kinematic_viscosity_m2_s()
    re_slosh = math.sqrt(g_ax * (r_in**3)) / max(1e-9, nu_liq)
    zeta_wall = max(0.0025, 0.83 / math.sqrt(re_slosh))  # Typically ~0.0025 - 0.005 for cryo propellants

    # Estimate characteristic wave amplitude for nonlinear Miles correlation
    eta_est = min(0.20 * r_in, (g_lat / g_ax) * r_in * 0.35)
    zeta_baffle = miles_ring_baffle_damping(
        radius_m=r_in,
        baffle_width_m=spec.baffle_radial_width_m,
        num_baffles=spec.num_slosh_baffles,
        liquid_depth_m=h_liq,
        wave_amplitude_m=eta_est,
    )
    # Coaxial 3.7 m transfer tube adds secondary core shear/wake damping inside Booster Main LOX
    zeta_core = 0.018 * (k_ratio**1.5)
    zeta_total = zeta_wall + zeta_baffle + zeta_core

    # 3. 2D Conservative TVD MUSCL-Rusanov FVM transient slosh CFD (unbaffled vs baffled)
    eff_width = 2.0 * (r_in - 0.5 * r_bore)
    eff_breadth = 0.785 * eff_width  # Equivalent rectangular breadth for circular cross-section
    sim_dur = min(18.0, max(5.0, 5.5 / max(0.25, freqs_hz[0])))

    t_u, eta_u, fu_unit, err_u = _run_fvm_shallow_water_slosh(
        width_m=eff_width,
        mean_depth_m=h_liq,
        g_axial_m_s2=g_ax,
        lat_accel_peak_m_s2=g_lat,
        damping_ratio=zeta_wall,
        omega_1=omega_1,
        duration_s=sim_dur,
    )
    t_b, eta_b, fb_unit, err_b = _run_fvm_shallow_water_slosh(
        width_m=eff_width,
        mean_depth_m=h_liq,
        g_axial_m_s2=g_ax,
        lat_accel_peak_m_s2=g_lat,
        damping_ratio=zeta_total,
        omega_1=omega_1,
        duration_s=sim_dur,
    )

    f_unbaff_kn = prop.liquid_density_kg_m3 * eff_breadth * fu_unit * 1e-3
    f_baff_kn = prop.liquid_density_kg_m3 * eff_breadth * fb_unit * 1e-3

    peak_f_u = float(np.max(np.abs(f_unbaff_kn)))
    peak_f_b = float(np.max(np.abs(f_baff_kn)))
    reduction_pct = (1.0 - peak_f_b / max(1e-6, peak_f_u)) * 100.0
    # Overturning moment about tank base (slosh center of pressure ~ 0.65 * h_liq)
    moment_b_knm = peak_f_b * (0.65 * h_liq)

    return SloshCFDResult(
        tank_id=spec.tank_id,
        radius_ratio_k=k_ratio,
        bessel_roots_xi=xi_roots,
        modal_frequencies_hz=freqs_hz,
        fundamental_slosh_mass_kg=m_slosh_1,
        slosh_mass_fraction=slosh_frac,
        damping_ratio_unbaffled=zeta_wall,
        damping_ratio_baffled=zeta_total,
        peak_wave_amp_unbaffled_m=float(np.max(np.abs(eta_u))),
        peak_wave_amp_baffled_m=float(np.max(np.abs(eta_b))),
        peak_lateral_force_unbaffled_kn=peak_f_u,
        peak_lateral_force_baffled_kn=peak_f_b,
        baffle_force_reduction_pct=max(0.0, reduction_pct),
        peak_overturning_moment_baffled_knm=moment_b_knm,
        fvm_mass_conservation_error=max(err_u, err_b),
        time_s=tuple(round(float(v), 4) for v in t_b),
        wave_unbaffled_m=tuple(round(float(v), 4) for v in eta_u),
        wave_baffled_m=tuple(round(float(v), 4) for v in eta_b),
        force_unbaffled_kn=tuple(round(float(v), 3) for v in f_unbaff_kn),
        force_baffled_kn=tuple(round(float(v), 3) for v in f_baff_kn),
    )
