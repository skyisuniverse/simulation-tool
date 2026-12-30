#!/usr/bin/env python3
"""
Starship Nosecone Avionics Bay & HV Battery Transient Thermal Model.

Simulates lumped-node thermal response of:
1. Ship Forward Avionics Bay Cold Plate (conduction-cooled 3x FCU + 2x Switch + 2x PDU + 3x IMU)
   with paraffin Phase-Change Material (PCM) thermal capacitor (T_melt = 44 C, h_f = 210 kJ/kg)
   and glycol-water pumped cooling loop rejecting heat to leeward skin radiator / cryo boil-off HX.
2. Aft 400V HV Actuator Battery Pack during peak belly-flop, flip, and landing burn (C-rate heating).

Ensures FCU junction/chassis temperatures remain <= 65 C (limit 85 C) and Li-Ion cells <= 55 C (limit 60 C).
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Dict, List


def run_thermal_simulation() -> Dict:
    # Node 1: Avionics Bay Cold Plate + Chassis Assembly (Al 6061-T6 + electronics)
    m_cp_kg = 65.0          # Effective thermal mass (rack + cold plate + chassis shells)
    cp_al = 896.0           # J / (kg K)
    c_cp = m_cp_kg * cp_al  # J / K

    # Paraffin PCM heat sink embedded in cold plate for peak reentry isolation (no active exterior radiator during plasma!)
    m_pcm_kg = 5.5          # 5.5 kg paraffin PCM (Octadecane/Docosane aerospace blend, sized for ~40-50% melt reserve)
    t_melt_c = 44.0
    latent_cap_j = m_pcm_kg * 210_000.0  # 1.155 MJ latent capacity

    # Node 2: Aft HV Battery Pack (2x 28 kWh = 292 kg total cell + module mass)
    m_bat_kg = 292.0
    cp_bat = 1050.0         # J / (kg K) Li-Ion module effective Cp
    c_bat = m_bat_kg * cp_bat
    r_int_ohm = 0.018       # Parallel-pack effective internal resistance at 400V (2 packs parallel)

    # Initial conditions after on-orbit chilldown prior to Deorbit + Reentry + Landing (1800s critical window)
    t_cp = 22.0             # C
    pcm_melted_j = 0.0
    t_bat = 24.0            # C

    dt = 1.0                # 1 second time step
    total_s = 1800          # 0-900s Deorbit/Prep, 900-1620s Hypersonic Reentry, 1620-1780s Belly-Flop/Flip/Catch, 1780-1800s Post-Catch

    peak_t_cp = t_cp
    peak_t_bat = t_bat
    samples: List[Dict] = []

    for s in range(total_s + 1):
        if s < 900:
            phase = "Deorbit & Entry Prep"
            q_elec_w = 1150.0       # Forward bay concentrated dissipation (FCUs, Switches, PDUs, IMUs, Starlink modem)
            q_aero_leak_w = 80.0    # Minimal orbital solar/earth IR leak
            q_reject_w = 950.0      # Active glycol-water loop to leeward radiator / cryo HX
            p_hv_w = 40_000.0       # Modest flap pre-position & e-TVC deorbit burn
        elif s < 1620:
            phase = "Hypersonic Reentry (Plasma)"
            q_elec_w = 1380.0       # Peak compute + Starlink high-power transmit
            q_aero_leak_w = 620.0   # Aerothermal soak through leeward insulation & bulkhead
            q_reject_w = 350.0      # Exterior radiator bypassed; residual cryo-vapor vent HX cooling only
            p_hv_w = 135_000.0      # Continuous hypersonic aero flap trim & damping
        elif s < 1780:
            phase = "Belly-Flop, Flip & Catch"
            q_elec_w = 1520.0       # Peak GNC + Radar + LiDAR + full actuation telemetry
            q_aero_leak_w = 420.0   # Residual heatshield soak-back
            q_reject_w = 400.0
            p_hv_w = 345_000.0      # Peak flap torque + 3-Raptor e-TVC landing burn
        else:
            phase = "Post-Catch Safeing"
            q_elec_w = 650.0
            q_aero_leak_w = 250.0
            q_reject_w = 600.0
            p_hv_w = 5_000.0

        # Cold plate thermal step with PCM clamp at t_melt_c
        q_net_cp_j = (q_elec_w + q_aero_leak_w - q_reject_w) * dt
        if q_net_cp_j > 0 and t_cp >= t_melt_c and pcm_melted_j < latent_cap_j:
            absorbed = min(q_net_cp_j, latent_cap_j - pcm_melted_j)
            pcm_melted_j += absorbed
            q_net_cp_j -= absorbed
        t_cp += q_net_cp_j / c_cp

        # HV Battery I^2*R ohmic heating (assuming 370V under load) + cold-plate cooling (250 W/pack)
        i_hv_a = p_hv_w / 370.0
        q_bat_gen_w = (i_hv_a ** 2) * r_int_ohm
        q_bat_cool_w = 450.0 if t_bat > 25.0 else 0.0
        t_bat += ((q_bat_gen_w - q_bat_cool_w) * dt) / c_bat

        peak_t_cp = max(peak_t_cp, t_cp)
        peak_t_bat = max(peak_t_bat, t_bat)

        if s % 120 == 0 or s in (900, 1620, 1780, 1800):
            samples.append({
                "t_s": s,
                "phase": phase,
                "cold_plate_c": round(t_cp, 2),
                "fcu_junction_est_c": round(t_cp + 16.0, 2),  # 16 C chassis-to-junction delta-T
                "pcm_melt_pct": round((pcm_melted_j / latent_cap_j) * 100.0, 1),
                "hv_battery_c": round(t_bat, 2),
            })

    peak_junction_c = peak_t_cp + 16.0
    report = {
        "parameters": {
            "cold_plate_thermal_mass_kg": m_cp_kg,
            "pcm_mass_kg": m_pcm_kg,
            "pcm_melt_temp_c": t_melt_c,
            "pcm_latent_capacity_mj": round(latent_cap_j / 1e6, 2),
            "hv_battery_mass_kg": m_bat_kg,
        },
        "summary": {
            "peak_cold_plate_c": round(peak_t_cp, 2),
            "cold_plate_limit_c": 65.0,
            "peak_fcu_junction_c": round(peak_junction_c, 2),
            "fcu_junction_limit_c": 85.0,
            "pcm_utilization_pct": round((pcm_melted_j / latent_cap_j) * 100.0, 1),
            "peak_hv_battery_c": round(peak_t_bat, 2),
            "hv_battery_limit_c": 60.0,
            "thermal_pass": peak_t_cp <= 65.0 and peak_junction_c <= 85.0 and peak_t_bat <= 60.0,
        },
        "timeline": samples,
    }
    return report


def main() -> None:
    out_dir = Path(__file__).resolve().parent / "reports"
    out_dir.mkdir(parents=True, exist_ok=True)
    report = run_thermal_simulation()
    out_file = out_dir / "thermal_sim.json"
    out_file.write_text(json.dumps(report, indent=2))

    assert report["summary"]["thermal_pass"], f"Thermal limit violated: {report['summary']}"
    s = report["summary"]
    print(f"Thermal simulation verified and written to {out_file}")
    print(f"  Peak Cold Plate: {s['peak_cold_plate_c']} C (limit 65 C) | FCU Junction: {s['peak_fcu_junction_c']} C (limit 85 C) | PCM used: {s['pcm_utilization_pct']}%")
    print(f"  Peak HV Battery: {s['peak_hv_battery_c']} C (limit 60 C)")


if __name__ == "__main__":
    main()
