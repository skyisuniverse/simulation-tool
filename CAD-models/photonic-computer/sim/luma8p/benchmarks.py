"""Quantitative physics & AI benchmarks for the LUMA-8P Photonic Core."""

from __future__ import annotations

import math
from typing import Any, Dict, List

import numpy as np

from .core import Luma8PCore, PhotonicHardwareConfig
from .mzi import MZIHardwareParams, clements_decompose, clements_reconstruct
from .physics import OPERATING_MODES, WDM_WAVELENGTHS_NM, compute_link_budget


def random_haar_unitary(n: int, rng: np.random.Generator) -> np.ndarray:
    """Sample a random Haar-distributed N x N complex unitary via QR decomposition."""
    z = (rng.normal(size=(n, n)) + 1j * rng.normal(size=(n, n))) / math.sqrt(2.0)
    q, r = np.linalg.qr(z)
    diag = np.diag(r)
    ph = diag / np.abs(diag)
    return q * ph[np.newaxis, :]


def dft_unitary(n: int = 8) -> np.ndarray:
    """Normalized N-point Discrete Fourier Transform unitary matrix."""
    k = np.arange(n)[:, None]
    m = np.arange(n)[None, :]
    return np.exp(-2j * math.pi * k * m / n) / math.sqrt(n)


def benchmark_clements_and_dft(seed: int = 2026) -> Dict[str, Any]:
    """Verify exact Clements decomposition on random Haar unitaries & 8-pt Optical DFT."""
    rng = np.random.default_rng(seed)
    haar_errors = []
    for _ in range(10):
        u = random_haar_unitary(8, rng)
        dec = clements_decompose(u)
        u_rec = clements_reconstruct(dec, hw=MZIHardwareParams(ideal=True))
        haar_errors.append(float(np.linalg.norm(u_rec - u)))

    # 8-point Optical DFT unitary compiled to Clements MZI mesh
    f8 = dft_unitary(8)
    f8_decomp = clements_decompose(f8)
    f8_ideal = clements_reconstruct(f8_decomp, hw=MZIHardwareParams(ideal=True))
    f8_ideal_err = float(np.linalg.norm(f8_ideal - f8))

    # Realistic hardware execution of Optical DFT across 8 WDM channels
    core = Luma8PCore(PhotonicHardwareConfig(mode_name="precision", seed=seed))
    core.program_matrix(f8)
    # 8 test waveforms (1 per WDM wavelength): pure tones + superpositions
    t = np.arange(8)[:, None]
    freqs = np.arange(8)[None, :]
    x_signals = np.cos(2.0 * math.pi * t * freqs / 8.0) + 0.3 * np.sin(2.0 * math.pi * t * ((freqs + 2) % 8) / 8.0)
    dft_metrics = core.evaluate_batch(x_signals)

    return {
        "haar_trials": 10,
        "haar_max_frobenius_error": max(haar_errors),
        "dft8_ideal_frobenius_error": f8_ideal_err,
        "dft8_n_mzis": len(f8_decomp.mzis),
        "dft8_hw_nrmse": dft_metrics.nrmse,
        "dft8_hw_cosine_sim": dft_metrics.mean_cosine_sim,
        "dft8_per_wdm_nrmse": dft_metrics.per_channel_nrmse,
        "dft8_thetas_rad": [round(c.theta, 4) for c in f8_decomp.mzis],
        "dft8_phis_rad": [round(c.phi, 4) for c in f8_decomp.mzis],
    }


def benchmark_link_budget_and_sweep() -> Dict[str, Any]:
    """Compute operating-mode budgets and ENOB vs. laser launch power sweep."""
    modes_summary: Dict[str, Any] = {}
    for key, mode in OPERATING_MODES.items():
        lb = compute_link_budget(mode=mode, launch_power_dbm=18.0)
        modes_summary[key] = {
            "name": mode.name,
            "symbol_rate_ghz": mode.symbol_rate_ghz,
            "noise_bw_ghz": round(mode.noise_bandwidth_hz / 1e9, 3),
            "total_loss_db": round(lb.total_loss_db, 2),
            "rx_power_dbm": round(lb.rx_power_dbm, 2),
            "rx_power_uw": round(lb.rx_power_uw, 2),
            "photocurrent_ua": round(lb.photocurrent_ua, 2),
            "shot_noise_ua": round(lb.shot_noise_ua, 4),
            "tia_noise_ua": round(lb.tia_noise_ua, 4),
            "rin_noise_ua": round(lb.rin_noise_ua, 4),
            "adc_noise_ua": round(lb.adc_noise_ua, 4),
            "total_noise_ua": round(lb.total_noise_ua, 4),
            "snr_db": round(lb.snr_db, 2),
            "enob_bits": round(lb.enob_bits, 2),
            "peak_tops": round(lb.peak_tops, 3),
            "optical_latency_ps": round(lb.optical_latency_ps, 1),
        }

    launch_powers_dbm = [8.0, 10.0, 12.0, 14.0, 16.0, 18.0, 20.0, 22.0]
    enob_sweep: Dict[str, List[float]] = {}
    for key, mode in OPERATING_MODES.items():
        enob_sweep[key] = [
            round(compute_link_budget(mode=mode, launch_power_dbm=p).enob_bits, 3)
            for p in launch_powers_dbm
        ]

    base_budget = compute_link_budget(mode=OPERATING_MODES["burst"], launch_power_dbm=18.0)
    waterfall = [
        {"stage": s, "loss_db": round(l, 2), "power_dbm": round(p, 2)}
        for s, l, p in base_budget.stages_db
    ]

    return {
        "modes": modes_summary,
        "waterfall": waterfall,
        "launch_powers_dbm": launch_powers_dbm,
        "enob_sweep": enob_sweep,
    }


def benchmark_thermal_and_crosstalk(seed: int = 2026) -> Dict[str, Any]:
    """Quantify impact of TEC temperature stability and thermal crosstalk pre-compensation."""
    rng = np.random.default_rng(seed)
    w_rand = rng.normal(0.0, 1.0, size=(8, 8)) / math.sqrt(8.0)
    x_batch = rng.normal(0.0, 1.0, size=(8, 8))

    scenarios = [
        ("Ideal (No Impairments)", dict(ideal=True, temp_drift_k=0.0, crosstalk_compensated=True)),
        ("TEC Locked (0.01 K) + K_th Comp", dict(ideal=False, temp_drift_k=0.01, crosstalk_compensated=True)),
        ("TEC Locked (0.01 K), Uncomp Xtalk", dict(ideal=False, temp_drift_k=0.01, crosstalk_compensated=False)),
        ("Moderate Drift (0.5 K) + Comp", dict(ideal=False, temp_drift_k=0.50, crosstalk_compensated=True)),
        ("Unstabilized (+2.0 K) + Comp", dict(ideal=False, temp_drift_k=2.00, crosstalk_compensated=True)),
    ]

    results = []
    for label, overrides in scenarios:
        cfg = PhotonicHardwareConfig(mode_name="precision", seed=seed, **overrides)
        core = Luma8PCore(cfg)
        core.program_matrix(w_rand)
        m = core.evaluate_batch(x_batch)
        results.append(
            {
                "scenario": label,
                "nrmse": round(m.nrmse, 5),
                "nrmse_pct": round(100.0 * m.nrmse, 3),
                "cosine_sim": round(m.mean_cosine_sim, 5),
                "effective_snr_db": round(m.effective_snr_db, 2),
            }
        )
    return {"scenarios": results}


def benchmark_optical_neural_network(seed: int = 2026) -> Dict[str, Any]:
    """Train a 2-layer 8->8->4 MLP on a nonlinear 8D task and run inference on LUMA-8P hardware.

    Demonstrates hybrid photonic-electronic AI execution:
      Layer 1 (8x8 dense MVM) -> executed in light on LUMA-8P WDM Core (8 samples in parallel!)
      Nonlinear Activation (ReLU) -> electronic CMOS/host activation
      Layer 2 (4x8 padded to 8x8 MVM) -> executed in light on LUMA-8P WDM Core
    """
    rng = np.random.default_rng(seed)
    n_classes = 4
    # Create 4 well-separated nonlinearly clustered manifolds in R^8
    centers = rng.normal(0.0, 1.5, size=(n_classes, 8))
    n_train = 640
    n_test = 160  # Multiple of 8 for clean 8-channel WDM batching

    def make_split(n_samples: int):
        xs = np.zeros((n_samples, 8))
        ys = np.zeros(n_samples, dtype=int)
        for i in range(n_samples):
            c = i % n_classes
            # Nonlinear radial + directional modulation
            noise = rng.normal(0.0, 0.55, size=8)
            xs[i] = centers[c] + noise
            ys[i] = c
        return xs, ys

    x_train, y_train = make_split(n_train)
    x_test, y_test = make_split(n_test)

    # Train 8 -> 8 (ReLU) -> 4 softmax MLP in float64 using simple Adam-free SGD with momentum
    w1 = rng.normal(0.0, 0.35, size=(8, 8))
    b1 = np.zeros(8)
    w2 = rng.normal(0.0, 0.35, size=(4, 8))
    b2 = np.zeros(4)

    lr = 0.08
    for _epoch in range(250):
        z1 = x_train @ w1.T + b1
        a1 = np.maximum(0.0, z1)
        logits = a1 @ w2.T + b2
        logits -= np.max(logits, axis=1, keepdims=True)
        probs = np.exp(logits)
        probs /= np.sum(probs, axis=1, keepdims=True)

        dlogits = probs.copy()
        dlogits[np.arange(n_train), y_train] -= 1.0
        dlogits /= n_train

        dw2 = dlogits.T @ a1
        db2 = np.sum(dlogits, axis=0)
        da1 = dlogits @ w2
        dz1 = da1 * (z1 > 0)
        dw1 = dz1.T @ x_train
        db1 = np.sum(dz1, axis=0)

        w1 -= lr * dw1
        b1 -= lr * db1
        w2 -= lr * dw2
        b2 -= lr * db2

    # Reference float64 inference on test set
    ref_h = np.maximum(0.0, x_test @ w1.T + b1)
    ref_logits = ref_h @ w2.T + b2
    ref_preds = np.argmax(ref_logits, axis=1)
    ref_acc = float(np.mean(ref_preds == y_test))

    # Pad W2 (4x8) -> (8x8) to map directly onto the 8x8 LUMA-8P photonic tile
    w2_padded = np.zeros((8, 8))
    w2_padded[:4, :] = w2

    mode_results = {}
    for mode_key in ("burst", "precision"):
        core1 = Luma8PCore(PhotonicHardwareConfig(mode_name=mode_key, seed=seed + 1))
        core2 = Luma8PCore(PhotonicHardwareConfig(mode_name=mode_key, seed=seed + 2))
        core1.program_matrix(w1)
        core2.program_matrix(w2_padded)

        hw_preds = []
        # Stream 8 test vectors per optical cycle across the 8 C-band WDM wavelengths!
        for start in range(0, n_test, 8):
            x_wdm = x_test[start : start + 8].T  # shape (8, 8)
            z1_opt = core1.infer_wdm_batch(x_wdm) + b1[:, None]
            a1_elec = np.maximum(0.0, z1_opt)
            z2_opt = core2.infer_wdm_batch(a1_elec)[:4, :] + b2[:, None]
            hw_preds.extend(np.argmax(z2_opt, axis=0).tolist())

        hw_preds_arr = np.array(hw_preds)
        hw_acc = float(np.mean(hw_preds_arr == y_test))
        agreement = float(np.mean(hw_preds_arr == ref_preds))
        mode_results[mode_key] = {
            "hw_accuracy": round(hw_acc, 4),
            "ref_agreement": round(agreement, 4),
            "accuracy_delta": round(hw_acc - ref_acc, 4),
        }

    return {
        "n_test_samples": n_test,
        "wdm_batches": n_test // 8,
        "float64_accuracy": round(ref_acc, 4),
        "photonic_modes": mode_results,
    }


def run_all_benchmarks(seed: int = 2026) -> Dict[str, Any]:
    """Execute the complete LUMA-8P physics and compute verification suite."""
    return {
        "wdm_wavelengths_nm": [round(float(w), 2) for w in WDM_WAVELENGTHS_NM],
        "clements_and_dft": benchmark_clements_and_dft(seed=seed),
        "link_budget": benchmark_link_budget_and_sweep(),
        "thermal_and_crosstalk": benchmark_thermal_and_crosstalk(seed=seed),
        "optical_neural_network": benchmark_optical_neural_network(seed=seed),
    }
