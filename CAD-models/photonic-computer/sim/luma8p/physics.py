"""First-principles Silicon Photonics (220 nm SOI) physics & C-band link budget."""

from __future__ import annotations

import math
from dataclasses import dataclass, field
from typing import Dict, List, Tuple

import numpy as np

# Fundamental physical constants
C_LIGHT = 299_792_458.0          # m/s
Q_ELECTRON = 1.602_176_634e-19   # C
K_BOLTZMANN = 1.380_649e-23      # J/K
H_PLANCK = 6.626_070_15e-34      # J*s

# ITU-T 200 GHz C-band DWDM grid centered around 1550 nm (8 channels)
# Exact frequencies: 194.1, 193.9, 193.7, 193.5, 193.3, 193.1, 192.9, 192.7 THz
WDM_FREQUENCIES_THZ = np.array(
    [194.1, 193.9, 193.7, 193.5, 193.3, 193.1, 192.9, 192.7], dtype=np.float64
)
WDM_WAVELENGTHS_NM = (C_LIGHT / (WDM_FREQUENCIES_THZ * 1e12)) * 1e9  # 1544.53..1555.75 nm


@dataclass(frozen=True)
class SOIWaveguideModel:
    """220 nm x 450 nm Silicon-on-Insulator C-band strip waveguide model."""

    lambda0_nm: float = 1550.0
    n_eff0: float = 2.38
    n_group: float = 4.20
    dn_dt: float = 1.86e-4          # Silicon thermo-optic coefficient (K^-1)
    loss_db_per_cm: float = 1.20    # Propagation loss (dB/cm)
    heater_p_pi_mw: float = 18.0    # TiN heater power for pi phase shift (mW)
    heater_r_ohm: float = 270.0     # TiN heater resistance (Ohm)
    mzi_arm_length_um: float = 120.0
    die_optical_path_mm: float = 16.0

    def n_eff(self, wavelength_nm: float, delta_temp_k: float = 0.0) -> float:
        """Effective refractive index including linear dispersion and temperature drift."""
        d_lam = wavelength_nm - self.lambda0_nm
        dn_disp = -((self.n_group - self.n_eff0) / self.lambda0_nm) * d_lam
        return self.n_eff0 + dn_disp + self.dn_dt * delta_temp_k

    def thermal_phase_error_rad(
        self, delta_temp_k: float, wavelength_nm: float = 1550.0, path_imbalance_um: float | None = None
    ) -> float:
        """Parasitic MZI phase shift induced by residual die temperature drift across heater arm."""
        lam_um = wavelength_nm * 1e-3
        length_um = self.mzi_arm_length_um if path_imbalance_um is None else path_imbalance_um
        return (2.0 * math.pi / lam_um) * self.dn_dt * delta_temp_k * length_um

    def coupler_dispersion_error(self, wavelength_nm: float) -> float:
        """Broadband 2x2 MMI/DC splitting ratio drift across the 11.2 nm C-band span.

        Returns delta_kappa such that power split is 0.5 + delta_kappa (typical ~0.002/nm).
        """
        return 0.0018 * (wavelength_nm - self.lambda0_nm)

    def propagation_latency_ps(self) -> float:
        """Die-level optical compute propagation time in picoseconds."""
        length_m = self.die_optical_path_mm * 1e-3
        return (length_m * self.n_group / C_LIGHT) * 1e12

    def phase_to_heater_voltage(self, phase_rad: float) -> float:
        """Convert required thermo-optic phase [0, 2*pi) to TiN heater voltage (V)."""
        phase_wrapped = phase_rad % (2.0 * math.pi)
        power_w = (phase_wrapped / math.pi) * (self.heater_p_pi_mw * 1e-3)
        return math.sqrt(power_w * self.heater_r_ohm)

    def heater_voltage_to_phase(self, voltage_v: float) -> float:
        """Convert TiN heater drive voltage (V) back to induced optical phase (rad)."""
        power_w = (voltage_v ** 2) / self.heater_r_ohm
        return math.pi * (power_w / (self.heater_p_pi_mw * 1e-3))


@dataclass(frozen=True)
class OperatingMode:
    """Named LUMA-8P clock / readout operating point."""

    name: str
    symbol_rate_ghz: float
    adc_bits: int = 10
    noise_bw_factor: float = 0.70

    @property
    def noise_bandwidth_hz(self) -> float:
        return self.symbol_rate_ghz * 1e9 * self.noise_bw_factor

    def peak_tops(self, n_spatial: int = 8, n_wdm: int = 8) -> float:
        """Peak dense MVM throughput in TOPS (2*N^2 OPS per cycle per WDM channel)."""
        ops_per_cycle = 2 * n_spatial * n_spatial * n_wdm
        return (ops_per_cycle * self.symbol_rate_ghz * 1e9) / 1e12


OPERATING_MODES: Dict[str, OperatingMode] = {
    "burst": OperatingMode("High-Throughput Burst", symbol_rate_ghz=4.0, adc_bits=10),
    "standard": OperatingMode("Balanced Standard", symbol_rate_ghz=2.0, adc_bits=10),
    "precision": OperatingMode("High-Precision Lab", symbol_rate_ghz=0.5, adc_bits=12),
}


@dataclass
class OpticalLinkBudget:
    """End-to-end 1550 nm C-band optical power, loss waterfall, and noise budget."""

    launch_power_dbm: float
    stages_db: List[Tuple[str, float, float]]  # (stage_name, loss_db, cumulative_dbm)
    total_loss_db: float
    rx_power_dbm: float
    rx_power_uw: float
    photocurrent_ua: float
    shot_noise_ua: float
    tia_noise_ua: float
    rin_noise_ua: float
    adc_noise_ua: float
    total_noise_ua: float
    snr_db: float
    enob_bits: float
    mode: OperatingMode
    peak_tops: float
    optical_latency_ps: float


def compute_link_budget(
    mode: OperatingMode,
    launch_power_dbm: float = 18.0,
    n_spatial: int = 8,
    n_wdm: int = 8,
    mzi_loss_db: float = 0.25,
    pd_responsivity_a_w: float = 0.85,
    pd_dark_current_na: float = 50.0,
    tia_noise_pa_rt_hz: float = 12.0,
    laser_rin_dbc_hz: float = -145.0,
    balanced_cmrr_db: float = 20.0,
    waveguide: SOIWaveguideModel | None = None,
) -> OpticalLinkBudget:
    """Calculate exact per-wavelength optical power waterfall and receiver ENOB."""
    wg = waveguide or SOIWaveguideModel()

    ideal_split_db = 10.0 * math.log10(n_spatial)
    split_excess_db = 0.57
    mmi_tree_loss_db = round(ideal_split_db + split_excess_db, 2)  # 9.60 dB for N=8
    mesh_stage_loss_db = n_spatial * mzi_loss_db                   # 2.00 dB for N=8

    stage_losses: List[Tuple[str, float]] = [
        ("External PM-1550 Patch & FAU Connector", 1.00),
        ("Spot-Size Inverted-Taper Edge Coupler", 1.80),
        (f"1x{n_spatial} MMI Optical Distribution Tree", mmi_tree_loss_db),
        ("Input MRM Modulator Bank (IL + Bias)", 4.20),
        ("On-Chip Si Waveguides (2.5 cm @ 1.2 dB/cm)", 3.00),
        (f"V† Clements MZI Mesh ({n_spatial} layers)", mesh_stage_loss_db),
        ("Σ Diagonal VOA Stage (IL + Headroom)", mzi_loss_db + 1.00),
        (f"U Clements MZI Mesh ({n_spatial} layers)", mesh_stage_loss_db),
        ("Output 1x8 AWG WDM Demultiplexer", 2.50),
    ]

    cum = launch_power_dbm
    stages_waterfall: List[Tuple[str, float, float]] = [
        ("CW Comb Laser Launch (PM-1550)", 0.0, cum)
    ]
    total_loss = 0.0
    for name, loss in stage_losses:
        total_loss += loss
        cum -= loss
        stages_waterfall.append((name, loss, cum))

    rx_power_dbm = cum
    rx_power_w = 1e-3 * (10.0 ** (rx_power_dbm / 10.0))
    rx_power_uw = rx_power_w * 1e6

    # Photodiode current
    i_sig = pd_responsivity_a_w * rx_power_w  # A
    i_dark = pd_dark_current_na * 1e-9        # A
    bw = mode.noise_bandwidth_hz              # Hz

    # Noise variances (A^2)
    # Balanced detection measures differential signal +/- I_sig with 2 PDs;
    # common-mode laser RIN is suppressed by balanced_cmrr_db.
    var_shot = 2.0 * Q_ELECTRON * (i_sig + i_dark) * bw
    i_tia = tia_noise_pa_rt_hz * 1e-12
    var_tia = (i_tia ** 2) * bw
    rin_eff_lin = 10.0 ** ((laser_rin_dbc_hz - balanced_cmrr_db) / 10.0)
    var_rin = rin_eff_lin * (i_sig ** 2) * bw

    # Quantization noise for bipolar full-scale +/- I_sig across 2^B levels
    lsb = (2.0 * i_sig) / (2 ** mode.adc_bits)
    var_adc = (lsb ** 2) / 12.0

    total_var = var_shot + var_tia + var_rin + var_adc
    sigma_total = math.sqrt(total_var)

    # Full-scale bipolar RMS-to-noise (SINAD / SNR for full-scale peak-to-peak 2*I_sig)
    # Standard ENOB formula: (SINAD_dB - 1.76) / 6.02 where sinusoidal FS RMS = I_sig / sqrt(2)
    sinad_lin = ((i_sig / math.sqrt(2.0)) ** 2) / total_var
    sinad_db = 10.0 * math.log10(max(sinad_lin, 1e-12))
    # Peak-signal-to-noise ratio (20*log10(I_sig / sigma_total))
    snr_peak_db = 20.0 * math.log10(max(i_sig / sigma_total, 1e-12))
    enob = max(0.0, (sinad_db - 1.76) / 6.02)

    return OpticalLinkBudget(
        launch_power_dbm=launch_power_dbm,
        stages_db=stages_waterfall,
        total_loss_db=total_loss,
        rx_power_dbm=rx_power_dbm,
        rx_power_uw=rx_power_uw,
        photocurrent_ua=i_sig * 1e6,
        shot_noise_ua=math.sqrt(var_shot) * 1e6,
        tia_noise_ua=math.sqrt(var_tia) * 1e6,
        rin_noise_ua=math.sqrt(var_rin) * 1e6,
        adc_noise_ua=math.sqrt(var_adc) * 1e6,
        total_noise_ua=sigma_total * 1e6,
        snr_db=snr_peak_db,
        enob_bits=enob,
        mode=mode,
        peak_tops=mode.peak_tops(n_spatial=n_spatial, n_wdm=n_wdm),
        optical_latency_ps=wg.propagation_latency_ps(),
    )
