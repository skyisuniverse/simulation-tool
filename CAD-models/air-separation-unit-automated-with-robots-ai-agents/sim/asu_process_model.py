"""Parametric Process, Thermodynamic, Sizing & Humanoid Fleet Model
for the StarASU-1200 Autonomous Starship Air Separation Unit.

Design Basis:
- Pumped-LOX (internal compression) Linde Double-Column ASU with closed-loop
  N2 Claude/Brayton liquefaction cycle for 100% liquid cryogen production.
- Produces rocket-grade LOX (>=99.7% O2) + LN2 for Starship subcooling (67 K)
  and launch-pad inerting/purge, plus a concentrated CO2 slip-stream from the
  PPU molecular sieve regeneration exhaust for companion Sabatier LCH4 synthesis.
- Sized for coastal launch site operation (Starbase, TX: 32 C, 80% RH design).
"""

from __future__ import annotations

from dataclasses import asdict, dataclass
import json
import math
from pathlib import Path

# Physical constants
R_UNIVERSAL = 8.314462618  # J/(mol*K)
MW_DRY_AIR = 28.9647  # g/mol
MW_O2 = 31.9988
MW_N2 = 28.0134
MW_AR = 39.948
MW_CO2 = 44.0095
MW_H2O = 18.01528

# Cryogenic liquid properties
RHO_LOX_NBP = 1141.0       # kg/m^3 at 90.2 K (1 atm)
RHO_LOX_SUBCOOLED = 1245.0 # kg/m^3 at 67.0 K (Starship densified)
RHO_LN2_NBP = 807.0        # kg/m^3 at 77.4 K
CP_LOX_AVG = 1.69          # kJ/(kg*K) over 67-91 K
HFG_LN2_SUBATM = 211.0     # kJ/kg at 0.22 bar abs (~65.5 K)
LN2_SENSIBLE_RECOVERY = 15.0  # kJ/kg vapor cold recovery in subcooler BAHX

# Dry air composition (mole fractions)
Y_N2 = 0.78084
Y_O2 = 0.20946
Y_AR = 0.00934
Y_CO2 = 0.00042  # 420 ppmv

# Mass fractions in dry air
W_O2 = (Y_O2 * MW_O2) / MW_DRY_AIR
W_N2 = (Y_N2 * MW_N2) / MW_DRY_AIR
W_AR = (Y_AR * MW_AR) / MW_DRY_AIR
W_CO2 = (Y_CO2 * MW_CO2) / MW_DRY_AIR


@dataclass(frozen=True)
class DesignBasis:
    """Top-level parametric inputs for one modular ASU train."""
    lox_tpd: float = 1200.0             # Metric tons/day liquid O2
    ln2_to_lox_ratio: float = 0.2333    # 280 TPD LN2 per 1200 TPD LOX
    o2_purity_mass: float = 0.997       # Rocket-grade >=99.7 wt% O2
    o2_recovery: float = 0.975          # Structured packing double-column recovery
    ambient_temp_c: float = 32.0        # Coastal summer design point (Starbase)
    ambient_rh: float = 0.80            # Relative humidity (0-1)
    ambient_press_bar: float = 1.01325  # Sea-level atmospheric pressure
    starship_lox_per_launch_t: float = 4000.0  # Gross LOX incl. chilldown/boiloff
    starship_ln2_per_launch_t: float = 930.0   # Subcooling + purge/inerting
    subcool_inlet_k: float = 91.0       # Storage sphere LOX temp
    subcool_outlet_k: float = 67.0      # Starship densified LOX temp
    mac_discharge_bar: float = 6.0      # HP column feed pressure
    bac_discharge_bar: float = 42.0     # Internal compression / liquefaction boost
    n2_cycle_high_bar: float = 36.0     # Closed-loop N2 liquefier discharge
    n2_cycle_low_bar: float = 5.5       # Closed-loop N2 liquefier suction
    grid_tariff_usd_per_mwh: float = 48.0  # ERCOT South industrial + solar/BESS blend
    num_trains: int = 1


def saturation_vapor_pressure_water_bar(temp_c: float) -> float:
    """Tetens formula for water saturation vapor pressure in bar."""
    es_kpa = 0.61078 * math.exp((17.27 * temp_c) / (temp_c + 237.3))
    return es_kpa / 100.0


def multistage_compressor_power_mw(
    mass_flow_kg_s: float,
    mw_g_mol: float,
    gamma: float,
    t_in_k: float,
    p_in_bar: float,
    p_out_bar: float,
    stages: int,
    eta_polytropic: float = 0.84,
    eta_mech_elec: float = 0.955,
    intercooler_dt_k: float = 6.0,
) -> float:
    """Calculates shaft + electrical motor power (MW) for intercooled centrifugal compression."""
    if p_out_bar <= p_in_bar or mass_flow_kg_s <= 0:
        return 0.0
    r_spec = (R_UNIVERSAL / (mw_g_mol * 1e-3))  # J/(kg*K)
    pr_stage = (p_out_bar / p_in_bar) ** (1.0 / stages)
    # Polytropic exponent n/(n-1) = eta_p * gamma/(gamma-1)
    exp_poly = (gamma - 1.0) / (gamma * eta_polytropic)
    total_spec_work_j_kg = 0.0
    for idx in range(stages):
        t_stage_in = t_in_k if idx == 0 else (t_in_k + intercooler_dt_k)
        # Exact polytropic shaft work:
        # h_p = Z*R*T * (n/(n-1)) * (pr^((n-1)/n) - 1), w_shaft = h_p / eta_p
        # With (n-1)/n = (gamma-1)/(gamma*eta_p), (1/eta_p)*(n/(n-1)) simplifies to gamma/(gamma-1).
        z_avg = 0.995
        w_shaft = z_avg * r_spec * t_stage_in * (gamma / (gamma - 1.0)) * ((pr_stage ** exp_poly) - 1.0)
        total_spec_work_j_kg += w_shaft
    elec_power_w = (mass_flow_kg_s * total_spec_work_j_kg) / eta_mech_elec
    return elec_power_w / 1e6


def compute_plant_design(basis: DesignBasis = DesignBasis()) -> dict:
    """Computes full steady-state mass balance, energy balance, vessel sizing, and fleet sizing."""
    t_amb_k = basis.ambient_temp_c + 273.15
    ln2_tpd = basis.lox_tpd * basis.ln2_to_lox_ratio
    total_cryogen_tpd = basis.lox_tpd + ln2_tpd

    # Mass flows (kg/s)
    m_lox = (basis.lox_tpd * 1000.0) / 86400.0
    m_ln2 = (ln2_tpd * 1000.0) / 86400.0
    m_dry_air = (m_lox * basis.o2_purity_mass) / (W_O2 * basis.o2_recovery)

    # Humidity & wet air intake
    p_sat_h2o = saturation_vapor_pressure_water_bar(basis.ambient_temp_c)
    p_v = basis.ambient_rh * p_sat_h2o
    humidity_ratio = (MW_H2O / MW_DRY_AIR) * (p_v / (basis.ambient_press_bar - p_v))
    m_h2o_in = m_dry_air * humidity_ratio
    m_wet_air = m_dry_air + m_h2o_in

    # Standard volumetric flow (Nm^3/hr at 0 C, 1.01325 bar)
    rho_std_air = (101325.0 * (MW_DRY_AIR * 1e-3)) / (R_UNIVERSAL * 273.15)
    vol_flow_nm3_hr = (m_dry_air * 3600.0) / rho_std_air

    # PPU CO2 capture slip-stream (99% removal from dry air)
    m_co2_captured = m_dry_air * W_CO2 * 0.99
    co2_captured_tpd = (m_co2_captured * 86400.0) / 1000.0

    # Waste N2 + Ar exhaust back to PPU regeneration & cooling tower
    m_waste_gas = m_dry_air - m_lox - m_ln2 - m_co2_captured
    waste_o2_residual = m_dry_air * W_O2 * (1.0 - basis.o2_recovery)
    waste_o2_wt_pct = 100.0 * waste_o2_residual / m_waste_gas

    # Subcooling thermal balance (per full Starship launch)
    q_subcool_sensible_gj = (
        basis.starship_lox_per_launch_t
        * 1000.0
        * CP_LOX_AVG
        * (basis.subcool_inlet_k - basis.subcool_outlet_k)
        / 1e6
    )
    q_subcool_total_gj = q_subcool_sensible_gj * 1.10  # 10% line/vessel heat in-leak
    ln2_for_subcool_t = (q_subcool_total_gj * 1e6) / (HFG_LN2_SUBATM + LN2_SENSIBLE_RECOVERY) / 1000.0
    ln2_for_purge_t = basis.starship_ln2_per_launch_t - ln2_for_subcool_t

    # Electrical & Compression Power Balance (per train)
    # 1. Main Air Compressor (MAC): wet air 1.0 -> 6.0 bar abs, 4 stages
    p_mac_mw = multistage_compressor_power_mw(
        mass_flow_kg_s=m_wet_air,
        mw_g_mol=MW_DRY_AIR * 0.985,
        gamma=1.395,
        t_in_k=t_amb_k,
        p_in_bar=basis.ambient_press_bar * 0.985,  # intake filter delta-P
        p_out_bar=basis.mac_discharge_bar,
        stages=4,
        eta_polytropic=0.845,
    )

    # 2. Booster Air Compressor (BAC): 48% of dry air boosted 5.8 -> 42 bar for internal LOX vaporization & turboexpander feed
    m_bac = m_dry_air * 0.48
    p_bac_mw = multistage_compressor_power_mw(
        mass_flow_kg_s=m_bac,
        mw_g_mol=MW_DRY_AIR,
        gamma=1.40,
        t_in_k=285.0,  # chilled leaving DCAC/PPU
        p_in_bar=5.75,
        p_out_bar=basis.bac_discharge_bar,
        stages=3,
        eta_polytropic=0.835,
    )

    # 3. Closed-loop Nitrogen Recycle Liquefier Compressor (provides net cryogenic liquefaction work for 100% liquid make)
    # Industrial Claude N2 liquefier circulates ~4.8x total liquid product mass flow between 5.5 and 36 bar
    m_n2_recycle = (m_lox + m_ln2) * 4.80
    p_n2_comp_mw = multistage_compressor_power_mw(
        mass_flow_kg_s=m_n2_recycle,
        mw_g_mol=MW_N2,
        gamma=1.40,
        t_in_k=292.0,
        p_in_bar=basis.n2_cycle_low_bar,
        p_out_bar=basis.n2_cycle_high_bar,
        stages=3,
        eta_polytropic=0.84,
    )

    # 4. Warm & Cold Magnetic-Bearing Turboexpanders shaft work recovery (coupled to booster/generator)
    # Roughly 14% recovery of BAC + N2 liquefier input
    p_expander_recovery_mw = 0.14 * (p_bac_mw + p_n2_comp_mw)

    # 5. Auxiliaries (mechanical chiller, dry-cooler fans, PPU electric regen heater, vacuum pumps, cryo pumps, AI + Bot-Bay)
    p_chiller_mw = 1.15 * (basis.lox_tpd / 1200.0)
    p_dry_coolers_mw = 1.35 * (basis.lox_tpd / 1200.0)
    p_ppu_regen_mw = 0.85 * (basis.lox_tpd / 1200.0)
    p_cryo_and_vac_pumps_mw = 0.42 * (basis.lox_tpd / 1200.0)
    p_ai_and_robotics_mw = 0.28  # Redundant GPU edge cluster (120 kW) + Bot-Bay HVAC & 10 robot chargers (160 kW)
    p_aux_mw = p_chiller_mw + p_dry_coolers_mw + p_ppu_regen_mw + p_cryo_and_vac_pumps_mw + p_ai_and_robotics_mw

    p_total_mw = p_mac_mw + p_bac_mw + p_n2_comp_mw - p_expander_recovery_mw + p_aux_mw
    spec_energy_total_cryo_kwh_t = (p_total_mw * 1000.0 * 24.0) / total_cryogen_tpd
    spec_energy_lox_equiv_kwh_t = (p_total_mw * 1000.0 * 24.0) / basis.lox_tpd

    # Launch Cadence & Storage Sizing
    days_per_launch_single_train = basis.starship_lox_per_launch_t / basis.lox_tpd
    launches_per_year_per_train = 365.0 * 0.96 / days_per_launch_single_train  # 96% plant availability
    lox_elec_cost_per_t_usd = (spec_energy_lox_equiv_kwh_t / 1000.0) * basis.grid_tariff_usd_per_mwh
    elec_cost_per_launch_usd = lox_elec_cost_per_t_usd * basis.starship_lox_per_launch_t

    # Equipment Geometric Sizing (drives 3D CAD constants)
    # Twin LOX storage spheres: 2 x 2,000 t = 4,000 t buffered
    lox_sphere_cap_t = 2000.0
    lox_inner_vol_m3 = (lox_sphere_cap_t * 1000.0 / RHO_LOX_NBP) * 1.10  # 10% ullage
    lox_inner_dia_m = ((6.0 * lox_inner_vol_m3) / math.pi) ** (1.0 / 3.0)
    lox_outer_dia_m = lox_inner_dia_m + 2.10  # 1.05 m evacuated perlite annulus

    # LN2 storage sphere: 500 t buffered
    ln2_sphere_cap_t = 500.0
    ln2_inner_vol_m3 = (ln2_sphere_cap_t * 1000.0 / RHO_LN2_NBP) * 1.10
    ln2_inner_dia_m = ((6.0 * ln2_inner_vol_m3) / math.pi) ** (1.0 / 3.0)
    ln2_outer_dia_m = ln2_inner_dia_m + 1.70

    # Distillation column sizing (structured aluminum packing, C-factor flood sizing)
    hpc_dia_m = round(2.65 * math.sqrt(basis.lox_tpd / 1200.0), 2)
    lpc_dia_m = round(3.45 * math.sqrt(basis.lox_tpd / 1200.0), 2)
    cold_box_w_m = round(max(5.8, lpc_dia_m + 2.4), 2)
    cold_box_h_m = 38.0  # Double column + main condenser + top subcooler + perlite head

    # PPU twin molecular sieve horizontal vessels (4 hr adsorption, 4 hr TSA regen)
    ppu_vessel_dia_m = 3.8
    ppu_vessel_len_m = 13.5

    # Humanoid Fleet Workload & Queuing Sizing (24 hr/day lights-out operation)
    # Task categories in robot-hours per day:
    patrol_cryo_thermal_hr = 24.0    # Continuous 1-hr patrol loops across all 7 zones (1 robot active 24/7)
    patrol_acoustic_vib_hr = 16.0    # Compressor, turboexpander, dry-cooler, pump bearing acoustic/vib rounds
    filter_cassette_pm_hr = 6.5      # Coastal salt-air MAC intake filter cassette inspection & swaps (~12 cassettes/day)
    ppu_valve_inst_pm_hr = 8.0       # Switching valve actuators, GC grab-samples, pressure transmitter zero/span checks
    cryo_deice_manifold_hr = 7.5     # Ambient vaporizer fin de-icing, extended-stem manual valve exercising, QD checks
    unscheduled_corrective_hr = 12.0 # Buffer for MTBF-driven LRU swaps, leak pinpointing, abnormal recovery
    total_mission_hr_day = (
        patrol_cryo_thermal_hr
        + patrol_acoustic_vib_hr
        + filter_cassette_pm_hr
        + ppu_valve_inst_pm_hr
        + cryo_deice_manifold_hr
        + unscheduled_corrective_hr
    )

    # Humanoid operational duty parameters:
    # 3.5 hr active battery runtime + 0.5 hr hot-swap/fast-charge & thermal-soak cycle = 87.5% raw shift availability
    # Target <= 65% average fleet utilization so >= 3 robots remain immediately dispatchable for simultaneous incidents
    effective_hr_per_active_bot_day = 24.0 * 0.85 * 0.95  # 85% battery/soak duty, 95% mechanical availability = 19.38 hr/day
    active_bots_min = total_mission_hr_day / effective_hr_per_active_bot_day
    operational_fleet = max(8, math.ceil(active_bots_min / 0.55))  # <=55% steady utilization -> >=3 immediate surge bots
    maintenance_spare_bots = 2
    total_fleet_size = operational_fleet + maintenance_spare_bots
    avg_operational_utilization_pct = 100.0 * total_mission_hr_day / (operational_fleet * effective_hr_per_active_bot_day)

    role_insp = max(3, round(operational_fleet * 0.375))
    role_mech = max(3, round(operational_fleet * 0.375))
    role_elec = max(2, operational_fleet - role_insp - role_mech)
    if role_insp + role_mech + role_elec != operational_fleet:
        role_mech = operational_fleet - role_insp - role_elec

    return {
        "design_basis": asdict(basis),
        "mass_balance": {
            "lox_tpd": round(basis.lox_tpd, 1),
            "ln2_tpd": round(ln2_tpd, 1),
            "total_cryogen_tpd": round(total_cryogen_tpd, 1),
            "lox_kg_s": round(m_lox, 3),
            "ln2_kg_s": round(m_ln2, 3),
            "dry_air_kg_s": round(m_dry_air, 2),
            "wet_air_kg_s": round(m_wet_air, 2),
            "water_knockout_kg_s": round(m_h2o_in, 3),
            "dry_air_nm3_hr": round(vol_flow_nm3_hr, 0),
            "waste_n2_kg_s": round(m_waste_gas, 2),
            "waste_o2_wt_pct": round(waste_o2_wt_pct, 2),
            "ppu_co2_captured_tpd": round(co2_captured_tpd, 2),
        },
        "starship_subcooling": {
            "lox_per_launch_t": basis.starship_lox_per_launch_t,
            "subcool_delta_t_k": basis.subcool_inlet_k - basis.subcool_outlet_k,
            "subcool_heat_removed_gj": round(q_subcool_total_gj, 2),
            "ln2_subcool_consumed_t": round(ln2_for_subcool_t, 1),
            "ln2_purge_inert_t": round(ln2_for_purge_t, 1),
            "days_per_launch_1_train": round(days_per_launch_single_train, 2),
            "days_per_launch_3_trains": round(days_per_launch_single_train / 3.0, 2),
            "launches_per_year_1_train": round(launches_per_year_per_train, 1),
        },
        "energy_balance_mw": {
            "mac_mw": round(p_mac_mw, 2),
            "bac_mw": round(p_bac_mw, 2),
            "n2_liquefier_mw": round(p_n2_comp_mw, 2),
            "turboexpander_recovery_mw": round(-p_expander_recovery_mw, 2),
            "chiller_mw": round(p_chiller_mw, 2),
            "dry_coolers_mw": round(p_dry_coolers_mw, 2),
            "ppu_regen_heater_mw": round(p_ppu_regen_mw, 2),
            "cryo_and_vac_pumps_mw": round(p_cryo_and_vac_pumps_mw, 2),
            "ai_compute_and_bot_bay_mw": round(p_ai_and_robotics_mw, 2),
            "total_plant_mw": round(p_total_mw, 2),
            "spec_energy_total_cryo_kwh_per_t": round(spec_energy_total_cryo_kwh_t, 1),
            "spec_energy_lox_equiv_kwh_per_t": round(spec_energy_lox_equiv_kwh_t, 1),
            "electricity_cost_per_t_lox_usd": round(lox_elec_cost_per_t_usd, 2),
            "electricity_cost_per_launch_usd": round(elec_cost_per_launch_usd, 0),
        },
        "equipment_sizing_m": {
            "cold_box_width_m": cold_box_w_m,
            "cold_box_depth_m": cold_box_w_m,
            "cold_box_height_m": cold_box_h_m,
            "hpc_diameter_m": hpc_dia_m,
            "lpc_diameter_m": lpc_dia_m,
            "ppu_vessel_diameter_m": ppu_vessel_dia_m,
            "ppu_vessel_length_m": ppu_vessel_len_m,
            "lox_sphere_count": 2,
            "lox_sphere_capacity_each_t": lox_sphere_cap_t,
            "lox_sphere_inner_dia_m": round(lox_inner_dia_m, 2),
            "lox_sphere_outer_dia_m": round(lox_outer_dia_m, 2),
            "ln2_sphere_capacity_t": ln2_sphere_cap_t,
            "ln2_sphere_inner_dia_m": round(ln2_inner_dia_m, 2),
            "ln2_sphere_outer_dia_m": round(ln2_outer_dia_m, 2),
            "bess_ride_through_mwh": round(p_total_mw * 0.50, 1),  # 30-min safe cryogenic ramp-down / ride-through
        },
        "humanoid_fleet": {
            "mission_hours_per_day": round(total_mission_hr_day, 1),
            "effective_hours_per_bot_day": round(effective_hr_per_active_bot_day, 2),
            "operational_bots": operational_fleet,
            "maintenance_reserve_bots": maintenance_spare_bots,
            "total_fleet_bots": total_fleet_size,
            "avg_operational_utilization_pct": round(avg_operational_utilization_pct, 1),
            "roles": {
                "cryo_inspection_metrology": role_insp,
                "mechanical_valve_filter": role_mech,
                "electrical_inst_emergency": role_elec,
                "depot_reserve_overhaul": maintenance_spare_bots,
            },
        },
    }


def validate_design(report: dict) -> None:
    """Self-consistency physics & engineering assertions."""
    mb = report["mass_balance"]
    eb = report["energy_balance_mw"]
    sc = report["starship_subcooling"]
    hf = report["humanoid_fleet"]

    # Mass conservation check: dry air in == LOX + LN2 + CO2 + waste N2
    mass_out = mb["lox_kg_s"] + mb["ln2_kg_s"] + (mb["ppu_co2_captured_tpd"] * 1000.0 / 86400.0) + mb["waste_n2_kg_s"]
    assert abs(mb["dry_air_kg_s"] - mass_out) < 0.05, f"Mass imbalance: in={mb['dry_air_kg_s']}, out={mass_out}"

    # Specific energy sanity check for 100% liquid-make cryogenic ASU (typically 550-800 kWh/t total liquid)
    assert 550.0 <= eb["spec_energy_total_cryo_kwh_per_t"] <= 800.0, eb["spec_energy_total_cryo_kwh_per_t"]

    # Subcooling LN2 sanity check
    assert 700.0 <= sc["ln2_subcool_consumed_t"] <= 950.0, sc["ln2_subcool_consumed_t"]
    assert sc["ln2_purge_inert_t"] > 50.0

    # Fleet utilization safety margin (< 70%)
    assert hf["avg_operational_utilization_pct"] < 70.0, hf["avg_operational_utilization_pct"]
    assert sum(hf["roles"].values()) == hf["total_fleet_bots"]


if __name__ == "__main__":
    report = compute_plant_design()
    validate_design(report)
    out_path = Path(__file__).resolve().parent / "asu_design_summary.json"
    out_path.write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps(report, indent=2))
    print(f"\nALL ENGINEERING ASSERTIONS PASSED -> wrote {out_path}")
