#!/usr/bin/env python3
"""
Starship RF Telemetry, Starlink Plasma-Wake Relay & W-Band Landing Radar Link Budgets.

Computes closed-form link budgets (dB) for:
1. Ship Leeward Conformal Starlink Ku-Band Up/Downlink during Hypersonic Reentry (Plasma-Wake Shadow, 550 km LEO)
2. Booster/Ship S-Band Direct-to-Ground Telemetry Downlink (2250 MHz @ 400 km slant range, 10 Mbps QPSK)
3. W-Band 77 GHz FMCW Landing & Mechazilla Catch Radar SNR (including Raptor methane-plume attenuation)
"""

from __future__ import annotations

import json
import math
from pathlib import Path
from typing import Dict

C_LIGHT = 299_792_458.0
K_BOLTZMANN_DB = -228.6  # dBW / (K * Hz)


def fspl_db(distance_m: float, freq_hz: float) -> float:
    return 20.0 * math.log10(4.0 * math.pi * distance_m * freq_hz / C_LIGHT)


def starlink_plasma_wake_budget() -> Dict:
    """Ship leeward conformal Ku-band phased array -> Starlink v2 LEO satellite at 550 km altitude (950 km worst slant).
    Uses Adaptive Coding & Modulation (ACM): drops from 150 Mbps orbital to 20 Mbps during peak Mach 22 plasma wake.
    """
    freq_hz = 14.25e9           # Ku uplink (vehicle -> satellite telemetry/HD video)
    slant_m = 950_000.0         # 950 km slant range (~35 deg elevation at worst-case LEO pass)
    tx_power_w = 25.0           # Solid-state GaN phased array aggregate RF power (14.0 dBW)
    tx_power_dbw = 10.0 * math.log10(tx_power_w)
    tx_ant_gain_dbi = 27.5      # Conformal flat phased array under ceramic radome at 50 deg scan angle
    tx_line_loss_db = 1.5
    eirp_dbw = tx_power_dbw + tx_ant_gain_dbi - tx_line_loss_db

    path_loss_db = fspl_db(slant_m, freq_hz)
    # Windward bow shock plasma is >60 dB opaque; leeward wake shadow at 40 deg AoA experiences ~11.5 dB diffraction + hot radome loss
    atm_loss_db = 1.2
    plasma_wake_loss_db = 11.5
    pointing_loss_db = 1.2

    # Starlink v2 satellite receiver G/T (high-gain spot beam ~33 dBi, T_sys ~ 550 K -> 27.4 dBK)
    sat_g_over_t_dbk = 5.6      # dB/K
    data_rate_bps = 20e6        # 20 Mbps ACM peak-plasma mode (4 Mbps telemetry + 16 Mbps H.265 dual video; 150 Mbps nominal orbital)
    rate_dbhz = 10.0 * math.log10(data_rate_bps)

    c_n0_dbhz = eirp_dbw - path_loss_db - atm_loss_db - plasma_wake_loss_db - pointing_loss_db + sat_g_over_t_dbk - K_BOLTZMANN_DB
    eb_n0_db = c_n0_dbhz - rate_dbhz
    req_eb_n0_db = 4.2          # DVB-S2X / LDPC QPSK/8PSK coded threshold
    margin_db = eb_n0_db - req_eb_n0_db

    return {
        "link_name": "Ship Leeward Starlink Ku-Band Peak-Plasma Reentry ACM Uplink",
        "frequency_ghz": 14.25,
        "slant_range_km": 950.0,
        "data_rate_mbps": 20.0,
        "nominal_orbital_rate_mbps": 150.0,
        "eirp_dbw": round(eirp_dbw, 2),
        "fspl_db": round(path_loss_db, 2),
        "plasma_wake_attenuation_db": plasma_wake_loss_db,
        "rx_g_over_t_dbk": sat_g_over_t_dbk,
        "received_c_n0_dbhz": round(c_n0_dbhz, 2),
        "achieved_eb_n0_db": round(eb_n0_db, 2),
        "required_eb_n0_db": req_eb_n0_db,
        "link_margin_db": round(margin_db, 2),
        "status": "PASS" if margin_db >= 3.0 else "FAIL",
    }


def sband_ground_telemetry_budget() -> Dict:
    """Booster/Ship S-band backup telemetry downlink -> Starbase 3.7m tracking dish at 1500 km horizon slant range."""
    freq_hz = 2.25e9
    slant_m = 1_500_000.0
    tx_power_w = 15.0           # Dual-redundant 15W S-band SSPA
    tx_power_dbw = 10.0 * math.log10(tx_power_w)
    tx_ant_gain_dbi = -3.0      # Worst-case aspect null of wrap-around conformal patch array
    tx_line_loss_db = 2.5
    eirp_dbw = tx_power_dbw + tx_ant_gain_dbi - tx_line_loss_db

    path_loss_db = fspl_db(slant_m, freq_hz)
    atm_pol_loss_db = 6.5       # Low-elevation atmosphere + multipath + plume + polarization mismatch
    # Ground station 3.7m dish at 2.25 GHz: ~36.2 dBi gain, T_sys = 180 K (22.5 dBK) -> G/T = 13.7 dB/K
    gs_g_over_t_dbk = 13.7
    data_rate_bps = 4.0e6       # 4 Mbps mission-critical PCM/CCSDS telemetry
    rate_dbhz = 10.0 * math.log10(data_rate_bps)

    c_n0_dbhz = eirp_dbw - path_loss_db - atm_pol_loss_db + gs_g_over_t_dbk - K_BOLTZMANN_DB
    eb_n0_db = c_n0_dbhz - rate_dbhz
    req_eb_n0_db = 3.5          # CCSDS LDPC rate 1/2 QPSK
    margin_db = eb_n0_db - req_eb_n0_db

    return {
        "link_name": "Booster/Ship S-Band Ground Station Telemetry Downlink (Horizon Worst-Case)",
        "frequency_ghz": 2.25,
        "slant_range_km": 1500.0,
        "data_rate_mbps": 4.0,
        "eirp_dbw": round(eirp_dbw, 2),
        "fspl_db": round(path_loss_db, 2),
        "atm_and_pol_loss_db": atm_pol_loss_db,
        "rx_g_over_t_dbk": gs_g_over_t_dbk,
        "received_c_n0_dbhz": round(c_n0_dbhz, 2),
        "achieved_eb_n0_db": round(eb_n0_db, 2),
        "required_eb_n0_db": req_eb_n0_db,
        "link_margin_db": round(margin_db, 2),
        "status": "PASS" if margin_db >= 3.0 else "FAIL",
    }


def wband_landing_radar_budget() -> Dict:
    """77 GHz W-band FMCW landing radar at 1500 m altitude through Raptor CH4/LOX plume."""
    freq_hz = 77.0e9
    lam = C_LIGHT / freq_hz
    range_m = 1500.0            # Initial radar lock altitude before landing burn
    tx_power_w = 2.0            # 33 dBm SiGe/GaN W-band PA
    ant_gain_lin = 10 ** (28.0 / 10.0)  # 28 dBi planar microstrip array
    rcs_m2 = 25.0               # Concrete launch pad / Mechazilla steel structure distributed RCS
    plume_two_way_loss_db = 8.0 # Methalox clean plume two-way RF attenuation
    plume_lin = 10 ** (plume_two_way_loss_db / 10.0)
    nf_lin = 10 ** (7.0 / 10.0) # 7 dB receiver noise figure
    t_sys_k = 290.0 * nf_lin
    coherent_int_s = 0.010      # 10 ms FMCW chirp integration (100 Hz update rate)
    bw_eff_hz = 1.0 / coherent_int_s

    pr_w = (tx_power_w * (ant_gain_lin ** 2) * (lam ** 2) * rcs_m2) / (((4.0 * math.pi) ** 3) * (range_m ** 4) * plume_lin)
    noise_w = 1.380649e-23 * t_sys_k * bw_eff_hz
    snr_db = 10.0 * math.log10(pr_w / noise_w)
    req_snr_db = 13.5           # P_d > 0.99, P_fa < 1e-6
    margin_db = snr_db - req_snr_db

    return {
        "link_name": "77 GHz W-Band FMCW Landing Radar (Plume-Penetrating Lock @ 1.5 km)",
        "frequency_ghz": 77.0,
        "altitude_range_m": range_m,
        "tx_power_w": tx_power_w,
        "antenna_gain_dbi": 28.0,
        "plume_two_way_loss_db": plume_two_way_loss_db,
        "update_rate_hz": 100.0,
        "achieved_snr_db": round(snr_db, 2),
        "required_snr_db": req_snr_db,
        "snr_margin_db": round(margin_db, 2),
        "status": "PASS" if margin_db >= 6.0 else "FAIL",
    }


def main() -> None:
    out_dir = Path(__file__).resolve().parent / "reports"
    out_dir.mkdir(parents=True, exist_ok=True)
    report = {
        "starlink_reentry": starlink_plasma_wake_budget(),
        "sband_ground": sband_ground_telemetry_budget(),
        "wband_radar": wband_landing_radar_budget(),
    }
    out_file = out_dir / "link_budgets.json"
    out_file.write_text(json.dumps(report, indent=2))

    for key, item in report.items():
        assert item["status"] == "PASS", f"Link budget {key} failed!"
    print(f"RF link budgets verified and written to {out_file}")
    print(f"  Starlink Ku Plasma-Wake (20 Mbps ACM): Eb/N0={report['starlink_reentry']['achieved_eb_n0_db']} dB (Margin +{report['starlink_reentry']['link_margin_db']} dB)")
    print(f"  S-Band Ground Backup (4 Mbps):     Eb/N0={report['sband_ground']['achieved_eb_n0_db']} dB (Margin +{report['sband_ground']['link_margin_db']} dB)")
    print(f"  W-Band 77 GHz Radar (1.5 km):      SNR={report['wband_radar']['achieved_snr_db']} dB (Margin +{report['wband_radar']['snr_margin_db']} dB)")


if __name__ == "__main__":
    main()
