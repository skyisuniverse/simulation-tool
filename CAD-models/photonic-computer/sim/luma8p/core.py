"""Full LUMA-8P 8x8 Coherent SVD + 8-Channel C-Band WDM Photonic Tensor Core Simulator."""

from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Dict, List, Optional

import numpy as np

from .mzi import (
    ClementsDecomposition,
    MZIHardwareParams,
    clements_decompose,
    clements_reconstruct,
)
from .physics import (
    OPERATING_MODES,
    OperatingMode,
    SOIWaveguideModel,
    WDM_WAVELENGTHS_NM,
    compute_link_budget,
)


@dataclass
class PhotonicHardwareConfig:
    """Hardware parameters for the LUMA-8P 8x8 WDM Photonic Core."""

    n_spatial: int = 8
    n_wdm: int = 8
    mode_name: str = "precision"
    launch_power_dbm: float = 18.0
    mzi_loss_db: float = 0.25
    mzi_loss_std_db: float = 0.03
    coupler_error_std: float = 0.004
    thermal_crosstalk: float = 0.02
    crosstalk_compensated: bool = True
    temp_drift_k: float = 0.01
    dac_bits: int = 16
    ideal: bool = False
    seed: int = 2026

    @property
    def mode(self) -> OperatingMode:
        return OPERATING_MODES[self.mode_name]


@dataclass
class InferenceMetrics:
    """Quantitative fidelity & throughput report for a photonic MVM batch."""

    nrmse: float                   # Normalized RMS error ||Y_hw - Y_ref||_F / ||Y_ref||_F
    per_channel_nrmse: List[float] # NRMSE for each of the 8 C-band WDM wavelengths
    mean_cosine_sim: float         # Mean cosine similarity across WDM output vectors
    effective_snr_db: float        # Empirical output SNR (dB)
    effective_enob_bits: float     # Empirical ENOB from actual MVM residuals
    link_enob_bits: float          # Analytical link-budget ENOB (dB -> bits)
    peak_tops: float
    optical_latency_ps: float


class Luma8PCore:
    """Executable physical model of the LUMA-8P 8x8 SVD-MZI + 8-lambda WDM core.

    Programs arbitrary 8x8 weight matrices W = U * Sigma * V^H onto 64 programmable
    silicon-photonics MZIs (28 in V^H, 8 in Sigma VOA, 28 in U) and executes 8
    parallel matrix-vector products simultaneously across ITU-T C-band wavelengths.
    """

    def __init__(self, config: Optional[PhotonicHardwareConfig] = None) -> None:
        self.config = config or PhotonicHardwareConfig()
        self.waveguide = SOIWaveguideModel()
        self.rng = np.random.default_rng(self.config.seed)

        self.w_target: Optional[np.ndarray] = None
        self.sigma_max: float = 1.0
        self.u_decomp: Optional[ClementsDecomposition] = None
        self.vh_decomp: Optional[ClementsDecomposition] = None
        self.sigma_norm: Optional[np.ndarray] = None
        self._channel_matrices: Dict[int, np.ndarray] = {}

    def program_matrix(self, weight_matrix: np.ndarray) -> Dict[str, float]:
        """Compile W -> SVD -> Clements MZI phases and materialize per-wavelength matrices."""
        w = np.asarray(weight_matrix, dtype=np.complex128)
        n = self.config.n_spatial
        if w.shape != (n, n):
            raise ValueError(f"Expected ({n}, {n}) matrix, got {w.shape}")

        u, s, vh = np.linalg.svd(w, full_matrices=True)
        sigma_max = float(np.max(s))
        if sigma_max < 1e-15:
            sigma_max = 1.0

        self.w_target = w
        self.sigma_max = sigma_max
        self.sigma_norm = s / sigma_max
        self.u_decomp = clements_decompose(u)
        self.vh_decomp = clements_decompose(vh)

        # Materialize the physical optical transfer matrix at each WDM wavelength
        # using a deterministic fabrication seed so all wavelengths traverse the
        # SAME physical silicon die (same fabrication errors, different chromatic dispersion).
        self._channel_matrices.clear()
        expected_amp_loss = 10.0 ** (-(2 * n + 1) * self.config.mzi_loss_db / 20.0)

        for ch_idx in range(self.config.n_wdm):
            lam_nm = float(WDM_WAVELENGTHS_NM[ch_idx])
            hw = MZIHardwareParams(
                mzi_loss_db=self.config.mzi_loss_db,
                mzi_loss_std_db=self.config.mzi_loss_std_db,
                coupler_error_std=self.config.coupler_error_std,
                dac_bits=self.config.dac_bits,
                thermal_crosstalk=self.config.thermal_crosstalk,
                crosstalk_compensated=self.config.crosstalk_compensated,
                temp_drift_k=self.config.temp_drift_k,
                wavelength_nm=lam_nm,
                ideal=self.config.ideal,
            )
            # Shared die fabrication realization across all 8 WDM channels
            u_rng = np.random.default_rng(self.config.seed + 101)
            vh_rng = np.random.default_rng(self.config.seed + 202)
            voa_rng = np.random.default_rng(self.config.seed + 303)

            u_phys = clements_reconstruct(self.u_decomp, hw=hw, rng=u_rng, waveguide=self.waveguide)
            vh_phys = clements_reconstruct(self.vh_decomp, hw=hw, rng=vh_rng, waveguide=self.waveguide)

            if self.config.ideal:
                sig_phys = np.diag(self.sigma_norm)
                norm_gain = self.sigma_max
            else:
                # Diagonal Sigma VOA layer: 1 MZI attenuation + small thermal/DAC error
                voa_loss_db = np.maximum(
                    0.05,
                    self.config.mzi_loss_db
                    + voa_rng.normal(0.0, self.config.mzi_loss_std_db, size=n),
                )
                voa_amp = 10.0 ** (-voa_loss_db / 20.0)
                # VOA angle theta_sigma = arccos(sigma_norm) with DAC quantization
                sig_angles = np.arccos(np.clip(self.sigma_norm, 0.0, 1.0))
                temp_err = 0.25 * self.waveguide.thermal_phase_error_rad(
                    self.config.temp_drift_k, lam_nm
                )
                sig_realized = np.cos(np.clip(sig_angles + temp_err, 0.0, math.pi / 2.0))
                sig_phys = np.diag(voa_amp * sig_realized)
                # Calibrated electronic TIA/post-scale gain compensates mean path insertion loss
                norm_gain = self.sigma_max / expected_amp_loss

            self._channel_matrices[ch_idx] = norm_gain * (u_phys @ sig_phys @ vh_phys)

        # Estimate total active TiN heater power across 28 + 8 + 28 MZIs (avg half-pi bias)
        heater_power_mw = (len(self.u_decomp.mzis) + len(self.vh_decomp.mzis) + n) * 2 * (
            self.waveguide.heater_p_pi_mw * 0.5
        )
        return {
            "n_mzis_total": float(len(self.u_decomp.mzis) + len(self.vh_decomp.mzis) + n),
            "sigma_max": self.sigma_max,
            "est_heater_power_mw": heater_power_mw,
        }

    def infer_wdm_batch(self, x_batch: np.ndarray) -> np.ndarray:
        """Execute 8 parallel optical matrix-vector products Y[:, k] = W_phys(lambda_k) @ X[:, k].

        Args:
            x_batch: Shape (8, M) where M <= 8 (columns correspond to C-band WDM channels).
        Returns:
            Optical output matrix Y of shape (8, M) with realistic receiver noise & ADC quantization.
        """
        if self.w_target is None:
            raise RuntimeError("Call program_matrix(W) before running optical inference.")

        x = np.asarray(x_batch, dtype=np.complex128)
        n = self.config.n_spatial
        if x.ndim == 1:
            x = x[:, np.newaxis]
        if x.shape[0] != n or x.shape[1] > self.config.n_wdm:
            raise ValueError(f"Expected shape ({n}, <= {self.config.n_wdm}), got {x.shape}")

        m_cols = x.shape[1]
        y_out = np.zeros((n, m_cols), dtype=np.complex128)

        link = compute_link_budget(
            mode=self.config.mode,
            launch_power_dbm=self.config.launch_power_dbm,
            n_spatial=self.config.n_spatial,
            n_wdm=self.config.n_wdm,
            mzi_loss_db=self.config.mzi_loss_db,
            waveguide=self.waveguide,
        )
        # Relative RMS noise referred to full-scale output amplitude
        rel_noise_std = link.total_noise_ua / max(link.photocurrent_ua, 1e-9)

        for ch in range(m_cols):
            y_ch = self._channel_matrices[ch] @ x[:, ch]
            if not self.config.ideal:
                # Full-scale receiver reference amplitude for this channel
                fs_scale = max(float(np.max(np.abs(y_ch))), 1e-6)
                noise_re = self.rng.normal(0.0, rel_noise_std * fs_scale, size=n)
                noise_im = (
                    self.rng.normal(0.0, rel_noise_std * fs_scale, size=n)
                    if np.iscomplexobj(x_batch) or np.iscomplexobj(self.w_target)
                    else np.zeros(n)
                )
                y_ch = y_ch + noise_re + 1j * noise_im
            y_out[:, ch] = y_ch

        if np.isrealobj(x_batch) and np.all(np.abs(self.w_target.imag) < 1e-12):
            return y_out.real
        return y_out

    def evaluate_batch(self, x_batch: np.ndarray) -> InferenceMetrics:
        """Run optical MVM batch and compute full error, SNR, and ENOB metrics."""
        y_ref = self.w_target @ x_batch
        if np.isrealobj(x_batch) and np.all(np.abs(self.w_target.imag) < 1e-12):
            y_ref = y_ref.real
        y_hw = self.infer_wdm_batch(x_batch)

        err = y_hw - y_ref
        ref_norm = float(np.linalg.norm(y_ref))
        nrmse = float(np.linalg.norm(err)) / max(ref_norm, 1e-12)

        per_ch: List[float] = []
        cos_sims: List[float] = []
        for ch in range(x_batch.shape[1]):
            yr = y_ref[:, ch]
            yh = y_hw[:, ch]
            per_ch.append(float(np.linalg.norm(yh - yr) / max(np.linalg.norm(yr), 1e-12)))
            denom = float(np.linalg.norm(yr) * np.linalg.norm(yh))
            cos_sims.append(float(np.abs(np.vdot(yr, yh)) / max(denom, 1e-12)))

        emp_snr_db = -20.0 * math.log10(max(nrmse, 1e-12))
        emp_enob = max(0.0, (emp_snr_db - 1.76) / 6.02)
        link = compute_link_budget(
            mode=self.config.mode,
            launch_power_dbm=self.config.launch_power_dbm,
            n_spatial=self.config.n_spatial,
            n_wdm=self.config.n_wdm,
            mzi_loss_db=self.config.mzi_loss_db,
            waveguide=self.waveguide,
        )

        return InferenceMetrics(
            nrmse=nrmse,
            per_channel_nrmse=per_ch,
            mean_cosine_sim=float(np.mean(cos_sims)),
            effective_snr_db=emp_snr_db,
            effective_enob_bits=emp_enob,
            link_enob_bits=link.enob_bits,
            peak_tops=link.peak_tops,
            optical_latency_ps=link.optical_latency_ps,
        )
