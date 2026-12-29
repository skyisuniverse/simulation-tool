"""Coupled Cryogenic Chilldown & Thermal-Structural Stress Solver (CalculiX 2.23 CAX8 + Analytical).

Evaluates:
1. Cryogenic chilldown thermal contraction (radial & axial shrinkage from 293 K ambient to 72 K / 95 K)
   via real CalculiX 2.23 *COUPLED TEMPERATURE-DISPLACEMENT steady-state CAX8 FEA.
2. Thermally induced bending & discontinuity stresses across the wall and dome junctions.
3. Cross-cryo common-dome / transfer-tube heat transfer (95 K LCH4 vs 72 K LOX) and methane freeze-out
   safety margin above LCH4 triple point (90.69 K).
4. Cryogenic chilldown propellant boil-off mass required to cool the stainless tank structure from 293 K.
"""

from __future__ import annotations

from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any

from starship_tanks.domain.materials import ALLOY_30X_STAINLESS
from starship_tanks.domain.propellants import SUBCOOLED_LCH4, SUBCOOLED_LOX, get_propellant
from starship_tanks.domain.specs import TankGeometrySpec
from starship_tanks.domain.validation import compute_tank_volume_metrics
from starship_tanks.simulations.fea.ccx_deck import build_axisymmetric_thermal_structural_deck
from starship_tanks.simulations.fea.ccx_runner import CalculiXRunResult, CalculiXRunner
from starship_tanks.simulations.fea.mesh_generator import generate_axisymmetric_mesh


@dataclass(frozen=True)
class ChilldownThermalResult:
    """Coupled cryogenic chilldown and CalculiX 2.23 CAX8 thermal-structural results."""

    tank_id: str
    inner_fluid_temp_k: float
    outer_boundary_temp_k: float
    # Real CalculiX 2.23 CAX8 coupled thermal-structural outputs
    ccx_success: bool
    ccx_min_wall_temp_k: float
    ccx_max_wall_temp_k: float
    ccx_radial_shrinkage_mm: float
    ccx_axial_shrinkage_mm: float
    ccx_thermal_von_mises_mpa: float
    # Analytical cross-check of free cryogenic radial contraction: eps_th * R
    analytical_radial_shrinkage_mm: float
    # Chilldown sensible heat & propellant boil-off mass to chill dry steel from 293 K
    chilldown_heat_removed_mj: float
    chilldown_propellant_consumed_kg: float
    # Cross-cryo common dome / transfer tube interface check (LCH4 freeze-out margin above 90.69 K)
    is_cross_cryo_interface: bool
    cross_cryo_heat_transfer_kw: float
    ch4_freeze_margin_k: float

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def solve_chilldown_thermal_structural(
    spec: TankGeometrySpec,
    work_dir: Path | None = None,
    runner: CalculiXRunner | None = None,
) -> ChilldownThermalResult:
    """Run CalculiX 2.23 CAX8 coupled thermal-structural chilldown FEA + chilldown energy budget."""
    prop = get_propellant(spec.propellant)
    vol = compute_tank_volume_metrics(spec)
    ccx_runner = runner or CalculiXRunner()

    t_in = prop.subcooled_temp_k
    t_ref = 293.0

    # Outer thermal boundary depends on whether tank is submerged inside Main LOX (72 K) or exposed to ambient
    is_cross_cryo = (
        spec.tank_id == "booster_ch4_transfer_tube"
        or spec.has_shared_common_dome_top
        or spec.has_shared_common_dome_bottom
    )
    if spec.tank_id == "booster_ch4_transfer_tube":
        # 95 K LCH4 inside, 72 K subcooled LOX outside!
        t_out = SUBCOOLED_LOX.subcooled_temp_k
        h_in, h_out = 900.0, 900.0
    elif spec.tank_id == "booster_lox_header":
        # 72 K LOX inside and 72 K LOX outside (isothermal submerged chilldown)
        t_out = SUBCOOLED_LOX.subcooled_temp_k
        h_in, h_out = 900.0, 900.0
    else:
        t_out = 293.0
        h_in = 900.0
        h_out = 18.0 if not spec.has_mli_insulation else 1.5

    mesh = generate_axisymmetric_mesh(spec, n_bot=8, n_cyl=18, n_top=8, n_thick=2)
    deck = build_axisymmetric_thermal_structural_deck(
        spec,
        mesh,
        t_inner_k=t_in,
        t_outer_k=t_out,
        t_ref_k=t_ref,
        h_inner_w_m2k=h_in,
        h_outer_w_m2k=h_out,
    )
    out_dir = (work_dir or Path("outputs/thermal")) / spec.tank_id
    ccx_res: CalculiXRunResult = ccx_runner.run_deck(deck, out_dir, f"{spec.tank_id}_thermal_struct")

    # Analytical free radial contraction from 293 K to mean CalculiX wall temperature
    t_wall_mean = 0.5 * (ccx_res.min_temp_k + ccx_res.max_temp_k) if ccx_res.success else t_in
    eps_th = ALLOY_30X_STAINLESS.mean_thermal_strain(t_ref, t_wall_mean)
    anal_shrink_r_mm = abs(eps_th * spec.outer_radius_m * 1000.0)

    # Integrate sensible heat removed from 30X stainless steel shell during chilldown (293 K -> t_in)
    n_int = 30
    dt_int = (t_ref - t_in) / n_int
    dh_per_kg = sum(
        ALLOY_30X_STAINLESS.at_temperature(t_in + (i + 0.5) * dt_int).specific_heat_j_kgk * dt_int
        for i in range(n_int)
    )
    q_chill_j = vol.dry_shell_mass_kg * dh_per_kg
    m_chill_kg = q_chill_j / prop.latent_heat_vap_j_kg

    # Cross-cryo inter-tank heat transfer (LCH4 95 K <-> LOX 72 K across common dome or transfer tube)
    cross_q_kw = 0.0
    freeze_margin_k = prop.subcooled_temp_k - prop.triple_point_temp_k
    if is_cross_cryo:
        mat_mid = ALLOY_30X_STAINLESS.at_temperature(83.5)
        # Include thin thermal barrier / boundary-layer resistance on common dome or transfer tube
        r_cross = (1.0 / 450.0) + (spec.dome_wall_thickness_m / mat_mid.thermal_conductivity_w_mk) + (1.0 / 450.0)
        dt_cross = abs(SUBCOOLED_LCH4.subcooled_temp_k - SUBCOOLED_LOX.subcooled_temp_k)
        if spec.tank_id == "booster_ch4_transfer_tube":
            # Full cylindrical surface of 3.7 m transfer tube bathed in LOX (with internal cryo liner / insulation)
            r_liner = 0.006 / 0.045  # 6 mm closed-cell cryo barrier foam/liner prevents LCH4 freezing on tube wall!
            q_flux = dt_cross / (r_cross + r_liner)
            cross_q_kw = q_flux * vol.wetted_surface_area_m2 * 1e-3
            t_ch4_wall = SUBCOOLED_LCH4.subcooled_temp_k - q_flux * (1.0 / 450.0)
            freeze_margin_k = t_ch4_wall - SUBCOOLED_LCH4.triple_point_temp_k
        else:
            # Shared 9 m elliptical common dome area (~82 m^2) with thermal barrier
            r_barrier = 0.008 / 0.045
            q_flux = dt_cross / (r_cross + r_barrier)
            cross_q_kw = q_flux * 82.0 * 1e-3
            t_ch4_wall = SUBCOOLED_LCH4.subcooled_temp_k - q_flux * (1.0 / 450.0)
            freeze_margin_k = t_ch4_wall - SUBCOOLED_LCH4.triple_point_temp_k

    return ChilldownThermalResult(
        tank_id=spec.tank_id,
        inner_fluid_temp_k=t_in,
        outer_boundary_temp_k=t_out,
        ccx_success=ccx_res.success,
        ccx_min_wall_temp_k=ccx_res.min_temp_k,
        ccx_max_wall_temp_k=ccx_res.max_temp_k,
        ccx_radial_shrinkage_mm=abs(ccx_res.min_radial_disp_mm),
        ccx_axial_shrinkage_mm=abs(ccx_res.min_axial_disp_mm) + abs(ccx_res.max_axial_disp_mm),
        ccx_thermal_von_mises_mpa=ccx_res.max_von_mises_mpa,
        analytical_radial_shrinkage_mm=anal_shrink_r_mm,
        chilldown_heat_removed_mj=q_chill_j * 1e-6,
        chilldown_propellant_consumed_kg=m_chill_kg,
        is_cross_cryo_interface=is_cross_cryo,
        cross_cryo_heat_transfer_kw=cross_q_kw,
        ch4_freeze_margin_k=freeze_margin_k,
    )
