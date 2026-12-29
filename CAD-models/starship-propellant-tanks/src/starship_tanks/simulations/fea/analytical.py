"""Closed-form aerospace thin-shell structural mechanics (Roark, Timoshenko, NASA SP-8007).

Provides independent analytical benchmarks for verifying CalculiX 2.23 FEA results across:
- Membrane hoop, meridional, and von Mises stresses (ullage + peak hydrostatic head + axial thrust)
- 2:1 Ellipsoidal dome & conical sump discontinuity stresses
- NASA SP-8007 imperfection-corrected axial buckling (unpressurized vs pressure-stabilized)
- Ring-stiffened external collapse pressure buckling (Windenburg-Trilling / von Mises)
- Shell radial breathing and propellant-coupled cantilever beam bending frequencies
"""

from __future__ import annotations

import math
from dataclasses import asdict, dataclass
from typing import Any

from starship_tanks.domain.materials import ALLOY_30X_STAINLESS
from starship_tanks.domain.propellants import get_propellant
from starship_tanks.domain.specs import DomeProfile, FlightLoadCase, TankGeometrySpec
from starship_tanks.domain.validation import compute_tank_volume_metrics

G0 = 9.80665


@dataclass(frozen=True)
class AnalyticalFEAResult:
    """Analytical structural mechanics predictions for one tank under a given flight load case."""

    tank_id: str
    load_case_id: str
    wall_temp_k: float
    yield_strength_mpa: float
    youngs_modulus_mpa: float
    # Pressures [MPa]
    ullage_pressure_mpa: float
    hydrostatic_head_mpa: float
    peak_internal_pressure_mpa: float
    # Barrel membrane stresses [MPa]
    hoop_stress_mpa: float
    axial_stress_mpa: float
    barrel_von_mises_mpa: float
    radial_expansion_mm: float
    # Dome / sump stresses [MPa]
    dome_crown_stress_mpa: float
    dome_knuckle_stress_mpa: float
    # Buckling (NASA SP-8007)
    classical_buckling_stress_mpa: float
    sp8007_knockdown_unpressurized: float
    sp8007_knockdown_pressurized: float
    allowable_axial_buckling_unpress_mpa: float
    allowable_axial_buckling_press_mpa: float
    applied_axial_compression_mpa: float
    axial_buckling_sf_unpressurized: float
    axial_buckling_sf_pressurized: float
    # External collapse buckling (critical for submerged transfer tube / booster LOX header)
    external_collapse_critical_mpa: float
    external_collapse_sf: float
    # Vibration / Modal
    breathing_freq_hz: float
    filled_beam_bending_freq_hz: float
    # Overall static yield safety factor
    static_yield_sf: float

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def nasa_sp8007_knockdown(radius_m: float, thickness_m: float) -> float:
    """NASA SP-8007 lower-bound empirical knockdown factor gamma for unpressurized cylinders."""
    r_over_t = radius_m / thickness_m
    phi = (1.0 / 16.0) * math.sqrt(r_over_t)
    return 1.0 - 0.901 * (1.0 - math.exp(-phi))


def nasa_sp8007_pressure_delta_gamma(
    pressure_pa: float, youngs_modulus_pa: float, radius_m: float, thickness_m: float
) -> float:
    """NASA SP-8007 / Seide-Weingarten internal pressure stabilization increment Delta_gamma.

    Empirical fit to NASA SP-8007 Fig. 12 for p_bar = (p / E) * (R / t)^2.
    """
    if pressure_pa <= 0.0:
        return 0.0
    p_bar = (pressure_pa / youngs_modulus_pa) * ((radius_m / thickness_m) ** 2)
    # Smooth asymptotic saturation toward ~0.55-0.65 boost as p_bar -> 1.5+
    return 0.62 * (1.0 - math.exp(-1.25 * (p_bar**0.72)))


def windenburg_trilling_collapse_pressure_pa(
    youngs_modulus_pa: float,
    poissons_ratio: float,
    radius_m: float,
    thickness_m: float,
    bay_length_m: float,
) -> float:
    """Windenburg-Trilling / DTMB inter-ring lobar collapse pressure [Pa] for ring-stiffened shells.

    Accurate for thin cylinders of length L_bay between rigid ring stiffeners (slosh/collapse frames).
    """
    d = 2.0 * radius_m
    t_over_d = thickness_m / d
    l_over_d = max(0.05, bay_length_m / d)
    numerator = 2.42 * youngs_modulus_pa * (t_over_d**2.5)
    denom = ((1.0 - poissons_ratio**2) ** 0.75) * (l_over_d - 0.45 * math.sqrt(t_over_d))
    if denom <= 1e-9:
        return youngs_modulus_pa * (t_over_d**2)
    return numerator / denom


def solve_analytical_tank_fea(spec: TankGeometrySpec, load_case: FlightLoadCase) -> AnalyticalFEAResult:
    """Solve closed-form thin-shell stresses, NASA SP-8007 buckling, and modal frequencies."""
    mat = ALLOY_30X_STAINLESS.at_temperature(load_case.wall_temp_k)
    prop = get_propellant(spec.propellant)
    vol_metrics = compute_tank_volume_metrics(spec)

    r_mean = spec.outer_radius_m - 0.5 * spec.barrel_wall_thickness_m
    t_b = spec.barrel_wall_thickness_m
    t_d = spec.dome_wall_thickness_m
    e_pa = mat.youngs_modulus_pa
    nu = mat.poissons_ratio

    # Hydrostatic head at bottom of barrel under axial g and trajectory-specific remaining fill
    p_ull = load_case.ullage_pressure_pa
    h_liq_eff = vol_metrics.hydrostatic_column_height_m * load_case.fill_factor
    p_hydro = prop.liquid_density_kg_m3 * (load_case.axial_g * G0) * h_liq_eff
    p_peak = p_ull + p_hydro

    # Barrel membrane stresses at critical lower barrel ring
    sigma_hoop = (p_peak * r_mean) / t_b
    # Net axial membrane stress: pressure end-cap tension minus compressive stack load
    f_comp = spec.axial_compression_load_n * load_case.axial_load_factor
    a_cross = 2.0 * math.pi * r_mean * t_b
    sigma_comp_applied = f_comp / a_cross
    sigma_axial_net = (p_ull * r_mean) / (2.0 * t_b) - sigma_comp_applied
    sigma_vm_barrel = math.sqrt(sigma_hoop**2 - sigma_hoop * sigma_axial_net + sigma_axial_net**2)

    # Elastic radial expansion [mm]
    eps_hoop = (sigma_hoop - nu * sigma_axial_net) / e_pa
    delta_r_mm = eps_hoop * r_mean * 1000.0

    # Dome / conical sump stresses
    if spec.bottom_dome_profile == DomeProfile.CONICAL_SUMP_DOWN:
        # Conical shell hoop stress: p * R / (t * cos(alpha)), alpha = cone half-angle
        r_out = 0.5 * spec.outlet_diameter_m
        alpha = math.atan2(r_mean - r_out, max(0.05, spec.bottom_dome_height_m))
        cos_a = max(0.25, math.cos(alpha))
        sigma_dome_crown = (p_peak * r_mean) / (t_d * cos_a)
        sigma_dome_knuckle = 1.25 * sigma_dome_crown  # Cylinder-to-cone junction bending SCF
    else:
        # 2:1 Semi-ellipsoidal bulkhead (Roark Table 13.1):
        # Crown stress = p*R^2 / (2*h*t); Knuckle meridional = p*R/(2*t), hoop = p*R/t * (1 - R^2/(2*h^2))
        h_d = max(0.1 * r_mean, spec.bottom_dome_height_m)
        sigma_dome_crown = (p_peak * r_mean**2) / (2.0 * h_d * t_d)
        k_knuckle = abs(1.0 - (r_mean**2) / (2.0 * h_d**2))
        sigma_knuckle_h = (p_peak * r_mean / t_d) * max(0.35, k_knuckle)
        sigma_knuckle_m = (p_peak * r_mean) / (2.0 * t_d)
        # Include local discontinuity bending boost (~1.15x on 2:1 head)
        sigma_dome_knuckle = 1.15 * math.sqrt(
            sigma_knuckle_h**2 - sigma_knuckle_h * sigma_knuckle_m + sigma_knuckle_m**2
        )

    # Axial compression buckling (NASA SP-8007)
    sigma_cl = (e_pa / math.sqrt(3.0 * (1.0 - nu**2))) * (t_b / r_mean)
    # Effective smeared wall thickness including longitudinal stringers for buckling inertia
    if spec.num_stringers > 0:
        a_stringers = spec.num_stringers * spec.stringer_height_m * spec.stringer_thickness_m
        t_eff_buck = t_b * (1.0 + 0.65 * (a_stringers / a_cross))
    else:
        t_eff_buck = t_b
    sigma_cl_eff = (e_pa / math.sqrt(3.0 * (1.0 - nu**2))) * (t_eff_buck / r_mean)

    gamma_0 = nasa_sp8007_knockdown(r_mean, t_eff_buck)
    delta_gamma_p = nasa_sp8007_pressure_delta_gamma(p_ull, e_pa, r_mean, t_eff_buck)
    gamma_p = min(0.90, gamma_0 + delta_gamma_p)

    # Pressurized cylinder also carries tensile pressure axial preload p*R/(2*t) before net compression hits
    sigma_buck_unpress = gamma_0 * sigma_cl_eff
    sigma_buck_press = gamma_p * sigma_cl_eff + (p_ull * r_mean) / (2.0 * t_b)

    sf_buck_unpress = sigma_buck_unpress / sigma_comp_applied if sigma_comp_applied > 1.0 else float("inf")
    sf_buck_press = sigma_buck_press / sigma_comp_applied if sigma_comp_applied > 1.0 else float("inf")

    # External collapse pressure (transfer tube & submerged booster LOX header)
    n_bays = max(1, spec.num_slosh_baffles + 1)
    l_bay = spec.barrel_length_m / n_bays
    p_collapse_cr = windenburg_trilling_collapse_pressure_pa(e_pa, nu, r_mean, t_b, l_bay)
    if spec.external_collapse_pressure_pa > 0.0:
        # external_collapse_pressure_pa is the net worst-case external differential collapse load
        net_ext_p = spec.external_collapse_pressure_pa
        sf_ext_collapse = p_collapse_cr / net_ext_p
    else:
        sf_ext_collapse = float("inf")

    # Structural modal frequencies
    # 1. Axisymmetric radial breathing frequency [Hz]
    f_breath = (1.0 / (2.0 * math.pi * r_mean)) * math.sqrt(e_pa / (mat.density_kg_m3 * (1.0 - nu**2)))

    # 2. Cantilever thin-walled beam 1st bending mode (coupled with liquid propellant mass)
    i_beam = math.pi * (r_mean**3) * t_b
    total_mass = vol_metrics.dry_shell_mass_kg + 0.65 * vol_metrics.propellant_mass_kg
    m_per_len = total_mass / max(1.0, spec.total_height_m)
    f_bend = (3.516 / (2.0 * math.pi * (spec.total_height_m**2))) * math.sqrt(e_pa * i_beam / m_per_len)

    peak_stress_mpa = max(sigma_vm_barrel, sigma_dome_crown, sigma_dome_knuckle) * 1e-6
    static_sf = mat.yield_strength_mpa / max(1e-6, peak_stress_mpa)

    return AnalyticalFEAResult(
        tank_id=spec.tank_id,
        load_case_id=load_case.case_id,
        wall_temp_k=load_case.wall_temp_k,
        yield_strength_mpa=mat.yield_strength_mpa,
        youngs_modulus_mpa=mat.youngs_modulus_mpa,
        ullage_pressure_mpa=p_ull * 1e-6,
        hydrostatic_head_mpa=p_hydro * 1e-6,
        peak_internal_pressure_mpa=p_peak * 1e-6,
        hoop_stress_mpa=sigma_hoop * 1e-6,
        axial_stress_mpa=sigma_axial_net * 1e-6,
        barrel_von_mises_mpa=sigma_vm_barrel * 1e-6,
        radial_expansion_mm=delta_r_mm,
        dome_crown_stress_mpa=sigma_dome_crown * 1e-6,
        dome_knuckle_stress_mpa=sigma_dome_knuckle * 1e-6,
        classical_buckling_stress_mpa=sigma_cl_eff * 1e-6,
        sp8007_knockdown_unpressurized=gamma_0,
        sp8007_knockdown_pressurized=gamma_p,
        allowable_axial_buckling_unpress_mpa=sigma_buck_unpress * 1e-6,
        allowable_axial_buckling_press_mpa=sigma_buck_press * 1e-6,
        applied_axial_compression_mpa=sigma_comp_applied * 1e-6,
        axial_buckling_sf_unpressurized=sf_buck_unpress,
        axial_buckling_sf_pressurized=sf_buck_press,
        external_collapse_critical_mpa=p_collapse_cr * 1e-6,
        external_collapse_sf=sf_ext_collapse,
        breathing_freq_hz=f_breath,
        filled_beam_bending_freq_hz=f_bend,
        static_yield_sf=static_sf,
    )
