"""Cryogenic Pad Standby & On-Orbit LEO Propellant Boil-Off Thermal Solver.

Models steady-state and quasi-transient multi-layer conduction + convection + Stefan-Boltzmann
radiation balance across bare 30X stainless steel (with atmospheric frost layer on pad), ceramic TPS,
or 20-layer vacuum MLI for both ground launch-pad standby and LEO orbital propellant depot coast.
"""

from __future__ import annotations

import math
from dataclasses import asdict, dataclass
from typing import Any

from scipy.optimize import brentq

from starship_tanks.domain.materials import (
    ALLOY_30X_STAINLESS,
    CERAMIC_FIBER_BLANKET,
    MLI_CRYO_BLANKET,
    TPS_TUFROC_TILE,
)
from starship_tanks.domain.propellants import get_propellant
from starship_tanks.domain.specs import TankGeometrySpec
from starship_tanks.domain.validation import compute_tank_volume_metrics

SIGMA_SB = 5.670374419e-8  # Stefan-Boltzmann constant [W / (m^2 * K^4)]
SOLAR_FLUX_LEO = 1361.0    # W/m^2 AM0 solar irradiance
EARTH_IR_LEO = 237.0       # W/m^2 average Earth outgoing IR
EARTH_ALBEDO = 0.30


def _solve_surface_equilibrium(
    t_inner_k: float,
    r_cond_m2k_w: float,
    q_absorbed_w_m2: float,
    emissivity: float,
    t_amb_k: float,
    h_conv_w_m2k: float,
    t_rad_sink_k: float,
) -> tuple[float, float]:
    """Solve nonlinear outer-skin radiative + convective + conductive energy balance via Brent's method.

    Balance at outer surface T_s:
      q_absorbed + h_conv*(T_amb - T_s) - eps*sigma*(T_s^4 - T_rad_sink^4) = (T_s - T_inner) / R_cond
    Returns (T_surface_K, q_into_tank_W_m2).
    """

    def residual(t_s: float) -> float:
        q_net_ext = (
            q_absorbed_w_m2
            + h_conv_w_m2k * (t_amb_k - t_s)
            - emissivity * SIGMA_SB * (t_s**4 - t_rad_sink_k**4)
        )
        q_in = (t_s - t_inner_k) / r_cond_m2k_w
        return q_net_ext - q_in

    t_low = max(3.0, min(t_inner_k, t_rad_sink_k) - 5.0)
    t_high = max(t_amb_k, 650.0)
    t_surf = float(brentq(residual, t_low, t_high, xtol=1e-6))
    q_in = max(0.0, (t_surf - t_inner_k) / r_cond_m2k_w)
    return t_surf, q_in


@dataclass(frozen=True)
class BoilOffThermalResult:
    """Launch-pad standby and LEO on-orbit cryogenic boil-off thermal analysis for one tank."""

    tank_id: str
    propellant_name: str
    subcooled_temp_k: float
    saturation_temp_1bar_k: float
    saturation_temp_flight_k: float
    # Launch Pad Standby (Starbase Texas ambient 300 K, 8 m/s wind, frost/ice layer on bare steel)
    pad_outer_skin_temp_k: float
    pad_heat_leak_kw: float
    pad_boiloff_rate_kg_s: float
    pad_boiloff_pct_per_hr: float
    pad_subcooling_hold_min: float  # Time for subcooled bulk to warm to 1-bar boiling point
    # LEO On-Orbit Coast / Orbital Propellant Depot (bare/TPS vs optional MLI)
    orbit_outer_skin_temp_k: float
    orbit_heat_leak_kw: float
    orbit_boiloff_rate_kg_s: float
    orbit_boiloff_pct_per_day: float
    orbit_mli_boiloff_pct_per_day: float  # Benchmark if 20-layer MLI is applied

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def solve_cryo_boiloff(
    spec: TankGeometrySpec,
    t_pad_amb_k: float = 300.0,
    wind_speed_m_s: float = 8.0,
) -> BoilOffThermalResult:
    """Solve Launch Pad and LEO On-Orbit steady thermal resistance networks & boil-off rates."""
    prop = get_propellant(spec.propellant)
    vol = compute_tank_volume_metrics(spec)
    mat = ALLOY_30X_STAINLESS.at_temperature(0.5 * (prop.subcooled_temp_k + 220.0))

    t_liq = prop.subcooled_temp_k
    t_sat_1bar = prop.normal_boiling_temp_k
    t_sat_flt = prop.saturation_temp_k(spec.nominal_ullage_pressure_pa)
    area_ext = vol.wetted_surface_area_m2

    # Internal liquid natural convection resistance + steel wall conduction resistance
    h_in_liq = 650.0  # W/(m^2*K) cryogenic boiling/natural convection inside wall
    r_in = 1.0 / h_in_liq
    r_steel = spec.barrel_wall_thickness_m / mat.thermal_conductivity_w_mk

    # Additional insulation layers depending on tank configuration:
    # - Windward 50% of Ship main tanks has TPS tile + ceramic fiber blanket; leeward 50% is bare steel
    # - Header tanks have MLI / internal payload bay shielding
    # - Submerged tanks (Booster transfer tube & LOX header) sit inside 72 K LOX!
    r_tps = (
        TPS_TUFROC_TILE.thickness_m / TPS_TUFROC_TILE.thermal_conductivity_w_mk
        + CERAMIC_FIBER_BLANKET.thickness_m / CERAMIC_FIBER_BLANKET.thermal_conductivity_w_mk
    )
    r_mli_vac = MLI_CRYO_BLANKET.thickness_m / MLI_CRYO_BLANKET.thermal_conductivity_w_mk
    r_frost = 0.008 / 0.14  # ~8 mm atmospheric frost/ice layer on cold bare pad skin (k_frost ~ 0.14 W/mK)

    # ---- REGIME 1: LAUNCH PAD STANDBY ----
    if spec.external_collapse_pressure_pa > 0.0:
        # Submerged inside Booster Main LOX tank (72 K outer liquid bath!)
        t_bath = 72.0
        # For Booster CH4 transfer tube (95 K inside, 72 K LOX outside): heat leaves CH4 into LOX!
        # Report absolute cross-cryo heat transfer magnitude cleanly
        r_total_sub = r_in + r_steel + (1.0 / 650.0)
        q_flux_pad = abs(t_bath - t_liq) / r_total_sub
        t_skin_pad = 0.5 * (t_bath + t_liq)
    else:
        # External forced convection on pad (Churchill-Bernstein high-Re cylinder correlation)
        # For 9 m cylinder in 8 m/s wind, h_conv ~ 14-20 W/(m^2*K)
        h_pad_conv = 6.0 + 1.6 * wind_speed_m_s
        q_solar_pad = 0.25 * 850.0 * 0.35  # Average cylindrical projected solar absorption on pad
        if spec.has_mli_insulation:
            # Enclosed inside nosecone/payload bay (purged dry N2 at ~285 K, insulated with MLI/blanket)
            r_cond_pad = r_in + r_steel + 0.025 / 0.032  # N2-purged foam/blanket effective R
            t_skin_pad, q_flux_pad = _solve_surface_equilibrium(
                t_liq, r_cond_pad, 0.0, 0.30, 285.0, 6.0, 285.0
            )
        elif spec.has_tps_windward:
            # 50% windward TPS + 50% leeward frosted stainless steel
            t_s_tps, q_tps = _solve_surface_equilibrium(
                t_liq, r_in + r_steel + r_tps, 0.25 * 850.0 * TPS_TUFROC_TILE.solar_absorptivity,
                TPS_TUFROC_TILE.surface_emissivity, t_pad_amb_k, h_pad_conv, t_pad_amb_k,
            )
            t_s_bare, q_bare = _solve_surface_equilibrium(
                t_liq, r_in + r_steel + r_frost, q_solar_pad, 0.65, t_pad_amb_k, h_pad_conv, t_pad_amb_k
            )
            t_skin_pad = 0.5 * (t_s_tps + t_s_bare)
            q_flux_pad = 0.5 * (q_tps + q_bare)
        else:
            t_skin_pad, q_flux_pad = _solve_surface_equilibrium(
                t_liq, r_in + r_steel + r_frost, q_solar_pad, 0.65, t_pad_amb_k, h_pad_conv, t_pad_amb_k
            )

    q_pad_w = q_flux_pad * area_ext
    mdot_pad = q_pad_w / prop.latent_heat_vap_j_kg
    pct_hr_pad = (mdot_pad * 3600.0 / max(1.0, vol.propellant_mass_kg)) * 100.0

    # Time for subcooled propellant bulk to absorb sensible heat up to 1-bar NBP
    q_subcool_cap_j = vol.propellant_mass_kg * prop.liquid_cp_j_kgk * max(1.0, t_sat_1bar - t_liq)
    hold_min_pad = (q_subcool_cap_j / max(1.0, q_pad_w)) / 60.0

    # ---- REGIME 2: LEO ON-ORBIT COAST / PROPELLANT DEPOT (VACUUM) ----
    # Sun-oriented cylinder orbital average incident flux (view factor ~0.25 solar + ~0.35 Earth IR + albedo)
    if spec.external_collapse_pressure_pa > 0.0:
        # Booster submerged tanks do not orbit; evaluate residual coast heat leak cleanly
        t_skin_orb = t_skin_pad
        q_flux_orb = q_flux_pad
        q_flux_mli = 1.5
    else:
        # Bare/TPS orbital equilibrium (vacuum: h_conv = 0, space radiation sink = 3 K)
        # Orbit-averaged absorbed flux on sun-facing / attitude-controlled Starship cylinder:
        alpha_bare = 0.28  # Polished 30X stainless solar absorptivity
        eps_bare = 0.22
        q_abs_bare = alpha_bare * (0.25 * SOLAR_FLUX_LEO + 0.12 * EARTH_ALBEDO * SOLAR_FLUX_LEO) + eps_bare * (
            0.35 * EARTH_IR_LEO
        )
        if spec.has_mli_insulation:
            q_abs_mli = MLI_CRYO_BLANKET.solar_absorptivity * (0.15 * SOLAR_FLUX_LEO) + MLI_CRYO_BLANKET.surface_emissivity * (
                0.35 * EARTH_IR_LEO
            )
            t_skin_orb, q_flux_orb = _solve_surface_equilibrium(
                t_liq, r_in + r_steel + r_mli_vac, q_abs_mli, MLI_CRYO_BLANKET.surface_emissivity, 3.0, 0.0, 3.0
            )
            q_flux_mli = q_flux_orb
        elif spec.has_tps_windward:
            q_abs_tps = TPS_TUFROC_TILE.solar_absorptivity * (0.18 * SOLAR_FLUX_LEO) + TPS_TUFROC_TILE.surface_emissivity * (
                0.35 * EARTH_IR_LEO
            )
            t_orb_tps, q_orb_tps = _solve_surface_equilibrium(
                t_liq, r_in + r_steel + r_tps, q_abs_tps, TPS_TUFROC_TILE.surface_emissivity, 3.0, 0.0, 3.0
            )
            # Leeward side oriented toward deep space during LEO depot coast (sun-shielded attitude!)
            t_orb_lee, q_orb_lee = _solve_surface_equilibrium(
                t_liq, r_in + r_steel + 0.05, 0.30 * q_abs_bare, eps_bare, 3.0, 0.0, 3.0
            )
            t_skin_orb = 0.5 * (t_orb_tps + t_orb_lee)
            q_flux_orb = 0.5 * (q_orb_tps + q_orb_lee)
            _, q_flux_mli = _solve_surface_equilibrium(
                t_liq, r_in + r_steel + r_mli_vac, 0.14 * 0.20 * SOLAR_FLUX_LEO + 0.04 * 80.0, 0.04, 3.0, 0.0, 3.0
            )
        else:
            t_skin_orb, q_flux_orb = _solve_surface_equilibrium(
                t_liq, r_in + r_steel + 0.05, q_abs_bare, eps_bare, 3.0, 0.0, 3.0
            )
            _, q_flux_mli = _solve_surface_equilibrium(
                t_liq, r_in + r_steel + r_mli_vac, 0.14 * 0.20 * SOLAR_FLUX_LEO + 0.04 * 80.0, 0.04, 3.0, 0.0, 3.0
            )

    q_orb_w = q_flux_orb * area_ext
    mdot_orb = q_orb_w / prop.latent_heat_vap_j_kg
    pct_day_orb = (mdot_orb * 86_400.0 / max(1.0, vol.propellant_mass_kg)) * 100.0

    mdot_mli = (q_flux_mli * area_ext) / prop.latent_heat_vap_j_kg
    pct_day_mli = (mdot_mli * 86_400.0 / max(1.0, vol.propellant_mass_kg)) * 100.0

    return BoilOffThermalResult(
        tank_id=spec.tank_id,
        propellant_name=prop.name,
        subcooled_temp_k=t_liq,
        saturation_temp_1bar_k=t_sat_1bar,
        saturation_temp_flight_k=t_sat_flt,
        pad_outer_skin_temp_k=t_skin_pad,
        pad_heat_leak_kw=q_pad_w * 1e-3,
        pad_boiloff_rate_kg_s=mdot_pad,
        pad_boiloff_pct_per_hr=pct_hr_pad,
        pad_subcooling_hold_min=hold_min_pad,
        orbit_outer_skin_temp_k=t_skin_orb,
        orbit_heat_leak_kw=q_orb_w * 1e-3,
        orbit_boiloff_rate_kg_s=mdot_orb,
        orbit_boiloff_pct_per_day=pct_day_orb,
        orbit_mli_boiloff_pct_per_day=pct_day_mli,
    )
