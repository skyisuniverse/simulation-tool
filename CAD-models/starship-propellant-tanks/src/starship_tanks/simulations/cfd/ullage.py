"""2D Axisymmetric Autogenous Ullage Pressurization & Thermal Stratification CFD Solver.

Models SpaceX Starship's autogenous pressurization (warm vaporized GOX / GCH4 injected through top
diffuser into the cryogenic ullage space above the subcooled liquid interface):
- Solves 2D axisymmetric unsteady advection-diffusion energy equation with buoyant-jet circulation
  (upwind FVM in (r, z) cylindrical coordinates) to capture thermal stratification gradients T(r, z).
- Computes interfacial condensation heat flux Q_cond, autogenous pressurant gas mass budget required
  for full expulsion, and ullage pressure collapse sensitivity if slosh mixes cold liquid into ullage.
"""

from __future__ import annotations

import math
from dataclasses import asdict, dataclass
from typing import Any

import numpy as np

from starship_tanks.domain.propellants import get_propellant
from starship_tanks.domain.specs import TankGeometrySpec
from starship_tanks.domain.validation import compute_tank_volume_metrics


@dataclass(frozen=True)
class UllageCFDResult:
    """2D Axisymmetric Autogenous Ullage Stratification & Pressurant Budget CFD outputs."""

    tank_id: str
    pressurant_species: str
    ullage_pressure_mpa: float
    inlet_gas_temp_k: float
    liquid_surface_temp_k: float
    mean_ullage_temp_k: float
    top_dome_temp_k: float
    interface_condensation_heat_kw: float
    # Autogenous pressurant mass required to displace 100% of propellant at flight pressure
    autogenous_pressurant_mass_kg: float
    collapse_factor_vs_ideal: float  # Actual pressurant mass / ideal isothermal gas mass (> 1 due to cooling)
    # Worst-case pressure drop if aggressive slosh quenches 35% of ullage thermal stratification
    slosh_collapse_pressure_mpa: float
    slosh_collapse_drop_pct: float
    # Axial centerline stratification profile for plotting: (z_norm [0..1], T_centerline [K])
    z_norm_profile: tuple[float, ...]
    temp_profile_k: tuple[float, ...]

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def solve_ullage_stratification_cfd(
    spec: TankGeometrySpec,
    ullage_pressure_pa: float | None = None,
    inlet_gas_temp_k: float = 380.0,
    nr: int = 16,
    nz: int = 24,
) -> UllageCFDResult:
    """Solve 2D axisymmetric ullage thermal stratification FVM with diffuser jet & wall heat transfer."""
    prop = get_propellant(spec.propellant)
    vol = compute_tank_volume_metrics(spec)

    p_ull = ullage_pressure_pa if ullage_pressure_pa is not None else spec.nominal_ullage_pressure_pa
    t_sat = prop.saturation_temp_k(p_ull)
    t_liq = prop.subcooled_temp_k
    # Effective liquid-vapor interface temperature sits between subcooled bulk and saturation
    t_interface = 0.65 * t_liq + 0.35 * t_sat

    r_max = spec.inner_radius_m
    # Representative mid-burn ullage column height (35% expelled + 4% initial ullage)
    h_ull = max(1.0, 0.39 * spec.total_height_m)

    dr = r_max / nr
    dz = h_ull / nz
    r_c = (np.arange(nr) + 0.5) * dr
    r_f = np.arange(nr + 1) * dr
    cell_vol = math.pi * (r_f[1:] ** 2 - r_f[:-1] ** 2) * dz  # shape (nr,)

    # Mean ullage vapor properties + eddy thermal diffusivity from diffuser jet turbulence
    t_ref = 0.5 * (inlet_gas_temp_k + t_interface)
    rho_g = prop.vapor_density_kg_m3(p_ull, t_ref)
    alpha_mol = prop.vapor_conductivity_w_mk / (rho_g * prop.vapor_cp_j_kgk)

    # Diffuser volumetric inflow velocity matching propellant expulsion rate
    q_expulsion = max(0.05, spec.peak_mass_flow_rate_kg_s / prop.liquid_density_kg_m3)
    v_down_mean = q_expulsion / (math.pi * r_max**2)
    # Turbulent eddy diffusivity scales with diffuser jet speed * radius (Pr_t ~ 0.85)
    alpha_eff = alpha_mol + 0.012 * v_down_mean * r_max

    # Axisymmetric recirculating jet velocity field (divergence-free streamfunction):
    # Downward diffuser plume near centerline (r < 0.5*R) returning along warm outer wall
    z_c = (np.arange(nz) + 0.5) * dz
    rr, zz = np.meshgrid(r_c / r_max, z_c / h_ull)
    # Uniform downward displacement + weak convective recirculation roll
    v_z = -v_down_mean * (1.0 + 0.65 * (1.0 - 2.0 * rr**2) * np.sin(math.pi * zz))
    v_r = v_down_mean * (0.32 * (r_max / h_ull) * rr * (1.0 - rr**2) * np.cos(math.pi * zz))

    # Initialize linear stratification between liquid interface (z=0) and diffuser top (z=H)
    t_field = np.broadcast_to(
        (t_interface + (inlet_gas_temp_k - t_interface) * (z_c / h_ull))[:, None], (nz, nr)
    ).copy()

    # Explicit upwind + central diffusion time marching to quasi-steady stratification
    dt_adv = 0.40 * min(dr / max(1e-4, float(np.max(np.abs(v_r)))), dz / max(1e-4, float(np.max(np.abs(v_z)))))
    dt_diff = 0.20 * min(dr**2, dz**2) / max(1e-6, alpha_eff)
    dt = min(dt_adv, dt_diff, 0.25)
    n_steps = 220

    # Wall heat sink coefficient (cold tank wall at ~130 K above liquid line)
    t_wall_ull = min(210.0, t_sat + 35.0)
    h_wall_conv = 18.0  # W/(m^2*K) internal gas-to-wall convection

    for _ in range(n_steps):
        t_new = t_field.copy()
        # Axial diffusion & upwind advection
        t_bot = np.full((1, nr), t_interface)
        t_top = np.full((1, nr), inlet_gas_temp_k)
        t_pad_z = np.vstack([t_bot, t_field, t_top])

        diff_z = alpha_eff * (t_pad_z[2:, :] - 2.0 * t_pad_z[1:-1, :] + t_pad_z[:-2, :]) / (dz**2)
        adv_z = np.where(
            v_z >= 0.0,
            v_z * (t_pad_z[1:-1, :] - t_pad_z[:-2, :]) / dz,
            v_z * (t_pad_z[2:, :] - t_pad_z[1:-1, :]) / dz,
        )

        # Radial axisymmetric diffusion (1/r d/dr(r dT/dr)) + upwind advection
        # Symmetry at r=0, Robin convection at r=R
        t_left = t_field[:, :1]
        t_right = t_field[:, -1:] - (h_wall_conv * dr / max(1e-3, rho_g * prop.vapor_cp_j_kgk * alpha_eff)) * (
            t_field[:, -1:] - t_wall_ull
        )
        t_pad_r = np.hstack([t_left, t_field, t_right])

        flux_e = r_f[1:][None, :] * (t_pad_r[:, 2:] - t_pad_r[:, 1:-1]) / dr
        flux_w = r_f[:-1][None, :] * (t_pad_r[:, 1:-1] - t_pad_r[:, :-2]) / dr
        diff_r = alpha_eff * (flux_e - flux_w) / (r_c[None, :] * dr)

        adv_r = np.where(
            v_r >= 0.0,
            v_r * (t_pad_r[:, 1:-1] - t_pad_r[:, :-2]) / dr,
            v_r * (t_pad_r[:, 2:] - t_pad_r[:, 1:-1]) / dr,
        )

        t_new = t_field + dt * (diff_z + diff_r - adv_z - adv_r)
        # Enforce physical thermal bounds [t_interface, inlet_gas_temp_k]
        t_field = np.clip(t_new, t_interface, inlet_gas_temp_k)

    # Volume-weighted mean ullage temperature (proper axisymmetric integral!)
    weights = cell_vol[None, :] / float(np.sum(cell_vol) * nz)
    t_mean = float(np.sum(t_field * weights))
    t_top_mean = float(np.mean(t_field[-1, :]))

    # Interfacial condensation heat transfer rate at z=0 boundary
    dtdz_bot = (t_field[0, :] - t_interface) / (0.5 * dz)
    k_eff = rho_g * prop.vapor_cp_j_kgk * alpha_eff
    area_rings = math.pi * (r_f[1:] ** 2 - r_f[:-1] ** 2)
    q_cond_w = float(np.sum(k_eff * dtdz_bot * area_rings))

    # Autogenous pressurant mass budget required to fill 100% tank volume at T_mean (vs ideal at T_inlet)
    m_press_actual = prop.vapor_density_kg_m3(p_ull, t_mean) * vol.internal_volume_m3
    m_press_ideal = prop.vapor_density_kg_m3(p_ull, inlet_gas_temp_k) * vol.internal_volume_m3
    collapse_factor = m_press_actual / max(1e-6, m_press_ideal)

    # Ullage collapse risk if violent slosh quenches 35% of ullage superheat toward T_interface
    t_quenched = t_mean - 0.35 * (t_mean - t_interface)
    p_collapsed = p_ull * (t_quenched / t_mean)
    drop_pct = (1.0 - p_collapsed / p_ull) * 100.0

    z_prof = tuple(round(float(v), 4) for v in (z_c / h_ull))
    t_prof = tuple(round(float(v), 2) for v in t_field[:, 0])

    return UllageCFDResult(
        tank_id=spec.tank_id,
        pressurant_species=f"Autogenous G{prop.formula}",
        ullage_pressure_mpa=p_ull * 1e-6,
        inlet_gas_temp_k=inlet_gas_temp_k,
        liquid_surface_temp_k=t_interface,
        mean_ullage_temp_k=t_mean,
        top_dome_temp_k=t_top_mean,
        interface_condensation_heat_kw=q_cond_w * 1e-3,
        autogenous_pressurant_mass_kg=m_press_actual,
        collapse_factor_vs_ideal=collapse_factor,
        slosh_collapse_pressure_mpa=p_collapsed * 1e-6,
        slosh_collapse_drop_pct=drop_pct,
        z_norm_profile=z_prof,
        temp_profile_k=t_prof,
    )
