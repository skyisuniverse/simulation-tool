#!/usr/bin/env python3
"""Run the complete LUMA-8P Silicon Photonics physics, MZI mesh, and ONN benchmark suite."""

from __future__ import annotations

import json
from pathlib import Path

from luma8p.benchmarks import run_all_benchmarks
from luma8p.plots import generate_all_plots


def main() -> None:
    sim_dir = Path(__file__).resolve().parent
    out_dir = sim_dir / "output"
    out_dir.mkdir(parents=True, exist_ok=True)

    report = run_all_benchmarks(seed=2026)
    report_path = out_dir / "sim_report.json"
    report_path.write_text(json.dumps(report, indent=2), encoding="utf-8")
    plots = generate_all_plots(report, out_dir)

    print("=" * 72)
    print("LUMA-8P Desktop Photonic AI Workstation — Optical Physics Simulation")
    print("=" * 72)

    cd = report["clements_and_dft"]
    print(f"\n[1] Clements 8x8 Unitary Synthesis & Optical 8-pt DFT")
    print(f"    Haar random unitary max Frobenius error (10 trials): {cd['haar_max_frobenius_error']:.2e}")
    print(f"    Optical 8-pt DFT ideal error ({cd['dft8_n_mzis']} MZIs):            {cd['dft8_ideal_frobenius_error']:.2e}")
    print(f"    Optical 8-pt DFT hardware WDM NRMSE:                 {100*cd['dft8_hw_nrmse']:.2f}%")
    print(f"    Optical 8-pt DFT hardware cosine similarity:         {cd['dft8_hw_cosine_sim']:.5f}")

    print(f"\n[2] 1550 nm C-Band Optical Link Budget (+18.0 dBm CW Comb Laser)")
    for key in ("burst", "standard", "precision"):
        m = report["link_budget"]["modes"][key]
        print(
            f"    {m['name']:<24} | {m['symbol_rate_ghz']:4.1f} GHz | {m['peak_tops']:5.3f} TOPS | "
            f"Rx {m['rx_power_dbm']:+6.2f} dBm ({m['photocurrent_ua']:5.1f} uA) | "
            f"SNR {m['snr_db']:5.1f} dB | ENOB {m['enob_bits']:.2f} b"
        )

    print(f"\n[3] Thermal Stabilization & Crosstalk Sensitivity (8x8 Random MVM)")
    for sc in report["thermal_and_crosstalk"]["scenarios"]:
        print(
            f"    {sc['scenario']:<36} | NRMSE {sc['nrmse_pct']:6.3f}% | "
            f"CosSim {sc['cosine_sim']:.5f} | Eff SNR {sc['effective_snr_db']:5.1f} dB"
        )

    onn = report["optical_neural_network"]
    print(f"\n[4] 2-Layer Optical Neural Network Inference ({onn['n_test_samples']} samples / {onn['wdm_batches']} WDM batches)")
    print(f"    Float64 reference accuracy:        {100*onn['float64_accuracy']:.2f}%")
    for k, res in onn["photonic_modes"].items():
        print(
            f"    LUMA-8P {k:<10} hardware acc:   {100*res['hw_accuracy']:.2f}% "
            f"(ref agreement {100*res['ref_agreement']:.2f}%)"
        )

    print(f"\nWritten report: {report_path}")
    for p in plots:
        print(f"Written chart:  {p}")


if __name__ == "__main__":
    main()
