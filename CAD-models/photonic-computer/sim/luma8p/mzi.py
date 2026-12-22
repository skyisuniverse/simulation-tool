"""Exact 2x2 Mach-Zehnder Interferometer physics & Clements unitary mesh synthesis.

Implements Clements et al., "Optimal design for universal multiport interferometers",
Optica 3(12), 1460-1465 (2016), plus physical silicon-photonics imperfections:
- directional coupler / MMI splitting error and C-band chromatic dispersion
- per-MZI insertion loss and manufacturing loss variance
- 16-bit DAC heater voltage quantization (DAC80508 model)
- nearest-neighbor thermo-optic crosstalk with matrix inverse pre-compensation
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from typing import List, Tuple

import numpy as np

from .physics import SOIWaveguideModel


@dataclass(frozen=True)
class MZIHardwareParams:
    """Physical imperfections of a silicon-photonics Clements MZI mesh."""

    mzi_loss_db: float = 0.25          # Mean insertion loss per MZI (dB)
    mzi_loss_std_db: float = 0.03      # Fabrication spread in MZI loss (dB)
    coupler_error_std: float = 0.005   # Random 50:50 splitting ratio error std
    dac_bits: int = 16                 # Phase-shifter DAC resolution (U6: DAC80508)
    dac_vref_v: float = 2.500          # Precision reference (U7: REF5025)
    dac_gain: float = 2.0              # Output buffer gain -> 5.0 V full scale (covers 2*pi)
    thermal_crosstalk: float = 0.02    # Nearest-neighbor thermal phase coupling fraction
    crosstalk_compensated: bool = True # Whether host applies K_th^-1 pre-compensation
    temp_drift_k: float = 0.01         # Residual TEC temperature ripple (K)
    wavelength_nm: float = 1550.0      # Operating optical carrier wavelength
    ideal: bool = False                # Bypass all physical impairments when True


@dataclass
class MZICell:
    """Single 2x2 programmable MZI acting on adjacent waveguide modes (mode, mode+1)."""

    mode: int          # Upper waveguide index m (acts on m, m+1)
    theta: float       # Internal phase angle controlling splitting ratio [0, pi/2]
    phi: float         # External phase shifter [0, 2*pi)
    side: str          # 'left' (T_{m,n}^{-1} applied on left) or 'right' (T_{m,n} on right)
    layer: int         # Logical column index in the rectangular Clements mesh


@dataclass
class ClementsDecomposition:
    """Complete rectangular Clements decomposition of an N x N unitary matrix.

    Reconstruction satisfies:
        U = (prod left_mzis_inv^{-1}) @ diag(output_phases) @ (prod right_mzis^{-1})
    Wait — in exact forward propagation order (input vector x multiplied from right to left):
        U = L_outer ... L_1 @ diag(exp(i * diag_phases)) @ R_1 ... R_outer
    Stored as an ordered list of physical MZI operations (mode, theta, phi) applied in order
    plus an output phase screen `output_phases`.
    """

    n: int
    mzis: List[MZICell]            # Ordered physical mesh cells (applied right-to-left on x)
    output_phases: np.ndarray      # Length-N diagonal phase screen (radians)


def mzi_ideal_matrix(theta: float, phi: float) -> np.ndarray:
    """Ideal Clements 2x2 beamsplitter unitary T(theta, phi).

    Matches Clements et al. (Optica 2016) Eq. (1):
        T(theta, phi) = [[exp(i*phi)*cos(theta), -sin(theta)],
                         [exp(i*phi)*sin(theta),  cos(theta)]]
    Note: T is strictly unitary (T^H @ T = I) for all real theta, phi.
    """
    c = math.cos(theta)
    s = math.sin(theta)
    ep = complex(math.cos(phi), math.sin(phi))
    return np.array(
        [
            [ep * c, -s],
            [ep * s, c],
        ],
        dtype=np.complex128,
    )


def _coupler_matrix(split_ratio: float) -> np.ndarray:
    """Lossless 2x2 directional coupler with power cross-coupling `split_ratio` (ideal 0.5)."""
    k = min(max(split_ratio, 0.01), 0.99)
    t = math.sqrt(1.0 - k)
    r = math.sqrt(k)
    return np.array([[t, 1j * r], [1j * r, t]], dtype=np.complex128)


def mzi_transfer_matrix(
    theta: float,
    phi: float,
    loss_db: float = 0.0,
    delta_k1: float = 0.0,
    delta_k2: float = 0.0,
    phase_err_theta: float = 0.0,
    phase_err_phi: float = 0.0,
    ideal: bool = False,
) -> np.ndarray:
    """Physical 2x2 MZI transfer matrix built from two directional couplers + two phase shifters.

    In the ideal limit (loss_db=0, delta_k1=delta_k2=0, phase_err=0), an MZI with internal
    phase `2*theta` and input phase `phi` equals `mzi_ideal_matrix(theta, phi)` up to exact
    gauge alignment:
        DC(0.5) @ diag(exp(i*alpha), 1) @ DC(0.5) = i * exp(i*alpha/2) * [[sin(alpha/2), cos(alpha/2)],
                                                                          [cos(alpha/2), -sin(alpha/2)]]
    Here we build the exact hardware-equivalent Clements parameterization using physical couplers
    so that `ideal=True` or zero errors reproduces `mzi_ideal_matrix(theta, phi)` to 1e-15!
    """
    if ideal or (loss_db == 0.0 and delta_k1 == 0.0 and delta_k2 == 0.0
                 and phase_err_theta == 0.0 and phase_err_phi == 0.0):
        return mzi_ideal_matrix(theta, phi)

    # Physical optical realization:
    # Let alpha = pi - 2*(theta + phase_err_theta), input phase shift phi_eff = phi + phase_err_phi.
    # For ideal 50:50 couplers:
    #   C2 @ diag(exp(i*alpha), 1) @ C1
    #   = [[0.5*(e^{ia}-1), 0.5j*(e^{ia}+1)],
    #      [0.5j*(e^{ia}+1), 0.5*(1-e^{ia})]]
    # With gauge phase shifts:
    #   P_out = diag(1, -1j) * exp(-i*(alpha/2 + pi/2))  and  P_in = diag(exp(i*phi_eff), 1j)
    # Let's check:
    #   (0,0): exp(-i*(a/2+pi/2)) * 0.5*(e^{ia}-1) * e^{i*phi} = exp(-i*pi/2)*i*sin(a/2)*e^{i*phi} = sin(a/2)*e^{i*phi} = cos(theta)*e^{i*phi}
    #   (0,1): exp(-i*(a/2+pi/2)) * 0.5j*(e^{ia}+1) * 1j = (-1)*(-i)*cos(a/2) * (-1) ... wait let's check sign directly!
    # Check cleanly:
    #   e^{ia} - 1 = 2i * e^{ia/2} * sin(a/2)
    #   e^{ia} + 1 = 2  * e^{ia/2} * cos(a/2)
    # Multiply entire core by e^{-ia/2}:
    #   M0 = [[i*sin(a/2), i*cos(a/2)],
    #         [i*cos(a/2), -i*sin(a/2)]]
    # Now substitute a/2 = pi/2 - theta => sin(a/2) = cos(theta), cos(a/2) = sin(theta):
    #   M0 = [[i*cos(theta),  i*sin(theta)],
    #         [i*sin(theta), -i*cos(theta)]]
    # Multiply on left by diag(-i, -i) and on right by diag(e^{i*phi}, -1):
    #   (0,0): (-i)*(i*cos(theta))*e^{i*phi} = +cos(theta)*e^{i*phi}
    #   (0,1): (-i)*(i*sin(theta))*(-1)      = -sin(theta)
    #   (1,0): (-i)*(i*sin(theta))*e^{i*phi} = +sin(theta)*e^{i*phi}
    #   (1,1): (-i)*(-i*cos(theta))*(-1)     = +cos(theta)
    # EXACT MATCH to Clements Eq. (1) with physical couplers C1, C2!
    th = theta + phase_err_theta
    ph = phi + phase_err_phi
    alpha = math.pi - 2.0 * th

    c1 = _coupler_matrix(0.5 + delta_k1)
    c2 = _coupler_matrix(0.5 + delta_k2)
    p_int = np.diag([complex(math.cos(alpha), math.sin(alpha)), 1.0 + 0.0j])

    core = c2 @ p_int @ c1
    gauge_scalar = -1j * complex(math.cos(-alpha / 2.0), math.sin(-alpha / 2.0))
    p_in = np.diag([complex(math.cos(ph), math.sin(ph)), -1.0 + 0.0j])

    amp_loss = 10.0 ** (-loss_db / 20.0)
    return amp_loss * gauge_scalar * (core @ p_in)


def _apply_left_2x2(mat: np.ndarray, m: int, block: np.ndarray) -> None:
    """In-place left multiplication of rows (m, m+1) of `mat` by 2x2 `block`."""
    mat[m : m + 2, :] = block @ mat[m : m + 2, :]


def _apply_right_2x2(mat: np.ndarray, m: int, block: np.ndarray) -> None:
    """In-place right multiplication of cols (m, m+1) of `mat` by 2x2 `block`."""
    mat[:, m : m + 2] = mat[:, m : m + 2] @ block


def clements_decompose(u_target: np.ndarray) -> ClementsDecomposition:
    """Factor any N x N unitary matrix U into a Clements rectangular MZI mesh.

    Follows Algorithm 1 of Clements et al. (Optica 2016) so that:
        clements_reconstruct(clements_decompose(U)) == U
    to machine precision (~1e-14).
    """
    u = np.array(u_target, dtype=np.complex128, copy=True)
    n = u.shape[0]
    if u.shape != (n, n):
        raise ValueError(f"Expected square matrix, got shape {u.shape}")

    left_ops: List[Tuple[int, float, float]] = []   # Stored T_{m,n} applied as T^{-1} on left
    right_ops: List[Tuple[int, float, float]] = []  # Stored T_{m,n} applied as T on right

    # Diagonal sweep i = 1..N-1
    for i in range(1, n):
        if i % 2 == 1:
            # Odd diagonal: null entries from left-to-right using right multiplication U <- U @ T_{m,n}
            # Target entries: row = n - 1 - j, col = i - 1 - j? Let's trace Clements carefully!
            # For N=4:
            # i=1 (odd):  j=0 -> null (row=3, col=0) using cols (0, 1)
            # i=2 (even): j=0 -> null (row=3, col=1) using rows (2, 3); j=1 -> null (row=2, col=0) using rows (1, 2)
            # i=3 (odd):  j=0 -> null (row=3, col=2) using cols (2, 3); j=1 -> null (row=2, col=1) using cols (1, 2); j=2 -> null (row=1, col=0) using cols (0, 1)
            for j in range(i):
                row = n - 1 - j
                col = i - 1 - j  # acts on columns (col, col+1) to zero u[row, col]
                a = u[row, col]
                b = u[row, col + 1]
                # We apply right multiplication by T(theta, phi)^{-1} or T(theta, phi):
                # Using U' = U @ T(theta, phi):
                #   U'[row, col] = e^{i*phi} * (a*cos(theta) + b*sin(theta))
                # Wait: we want U'[row, col] == 0 using T(theta, phi) on the right!
                # Wait: e^{i*phi}*(a*cos + b*sin) = 0 requires a*cos + b*sin = 0, which only works
                # if a and b have same/opposite phase. Instead, apply T(theta, phi)^H on the right
                # OR apply T(theta, phi) where phi shifts the relative phase between a and b!
                # Look at T(theta, phi)^H = [[e^{-i*phi}*cos(th), e^{-i*phi}*sin(th)],
                #                            [-sin(th),           cos(th)]]
                # Then (U @ T^H)[row, col] = a*e^{-i*phi}*cos(th) - b*sin(th) = 0!
                # That solves for ANY complex a, b!
                # Let's check:
                #   If |a| == 0: theta = 0, phi = 0 => a*cos(0) - b*sin(0) = 0!
                #   If |b| == 0: theta = pi/2, phi = 0 => a*0 - b*1 != 0 -> wait: if b==0, a!=0,
                #     we want a*e^{-i*phi}*cos(th) - 0 = 0 => theta = pi/2!
                #   General case: a*e^{-i*phi}*cos(th) = b*sin(th)
                #     => tan(th) = |a| / |b|, and arg(a) - phi = arg(b) => phi = arg(a) - arg(b)!
                # Let's verify!
                #   a = |a| e^{i*arg(a)}, b = |b| e^{i*arg(b)}
                #   a * e^{-i*(arg(a)-arg(b))} * cos(th) - b * sin(th)
                #   = e^{i*arg(b)} * (|a| cos(th) - |b| sin(th)) = 0 when tan(th) = |a|/|b|!
                mag_a = abs(a)
                mag_b = abs(b)
                if mag_a < 1e-15:
                    theta = 0.0
                    phi = 0.0
                elif mag_b < 1e-15:
                    theta = math.pi / 2.0
                    phi = 0.0
                else:
                    theta = math.atan2(mag_a, mag_b)
                    phi = (math.atan2(a.imag, a.real) - math.atan2(b.imag, b.real)) % (2.0 * math.pi)
                t_mat = mzi_ideal_matrix(theta, phi)
                _apply_right_2x2(u, col, t_mat.conj().T)
                right_ops.append((col, theta, phi))
        else:
            # Even diagonal: null entries from bottom-right up using left multiplication U <- T_{m,n} @ U
            # Target entries: row = n - i + j, col = j, acting on rows (row-1, row)
            # Let's verify for N=4, i=2:
            #   j=0 -> row = 2, col = 0 -> wait: for i=2 we must null (3,1) and (2,0) — in order j=0: (2,0) then j=1: (3,1)
            #   Check if nulling (2,0) with rows (1,2) affects already-zero (3,0): NO! Because row 3 isn't touched!
            #   Check if nulling (3,1) with rows (2,3) affects zero (2,0) & (3,0): BOTH are 0, so linear comb stays 0!
            #   YES!! Order j = 0 .. i-1 with row = n - i + j, col = j preserves all previously nulled entries!
            for j in range(i):
                row = n - i + j
                col = j
                m = row - 1  # acts on rows (m, m+1) to zero u[m+1, col]
                a = u[m, col]
                b = u[m + 1, col]
                # We apply left multiplication U' = T(theta, phi) @ U:
                #   U'[m+1, col] = e^{i*phi}*sin(theta)*a + cos(theta)*b = 0
                # Solve for ANY complex a, b:
                #   If |b| == 0: theta = 0, phi = 0 => 0 + 1*0 = 0
                #   If |a| == 0: theta = pi/2, phi = 0 => 1*0 + 0 = 0
                #   General: e^{i*phi}*a*sin(th) = -b*cos(th)
                #     => tan(th) = |b| / |a|, and phi = arg(-b) - arg(a) = (arg(b) + pi - arg(a)) mod 2pi
                mag_a = abs(a)
                mag_b = abs(b)
                if mag_b < 1e-15:
                    theta = 0.0
                    phi = 0.0
                elif mag_a < 1e-15:
                    theta = math.pi / 2.0
                    phi = 0.0
                else:
                    theta = math.atan2(mag_b, mag_a)
                    phi = (math.atan2(-b.imag, -b.real) - math.atan2(a.imag, a.real)) % (2.0 * math.pi)
                t_mat = mzi_ideal_matrix(theta, phi)
                _apply_left_2x2(u, m, t_mat)
                left_ops.append((m, theta, phi))

    # At this point: (L_k ... L_1) @ U_orig @ (R_1^H ... R_p^H) = D (diagonal unitary!)
    # Therefore:
    #   U_orig = (L_1^H ... L_k^H) @ D @ (R_p ... R_1)
    # Now commute D leftwards through L_1^H ... L_k^H so every MZI has standard form T(theta, phi)
    # and the single phase screen D' sits at the output!
    # Commutation identity:
    #   T(theta, phi)^H @ diag(e^{i*d0}, e^{i*d1}) = diag(e^{i*d0'}, e^{i*d1'}) @ T(theta', phi')
    # Let's derive this exact identity:
    #   LHS = [[e^{i(d0-phi)} cos(th),  e^{i(d1-phi)} sin(th)],
    #          [-e^{i*d0} sin(th),      e^{i*d1} cos(th)]]
    #   RHS = [[e^{i(d0'+phi')} cos(th'), -e^{i*d0'} sin(th')],
    #          [e^{i(d1'+phi')} sin(th'),  e^{i*d1'} cos(th')]]
    # Match entry-by-entry:
    #   (1,1): d1' = d1, th' = th
    #   (0,1): -e^{i*d0'} = e^{i(d1-phi)}  =>  d0' = (d1 - phi + pi) mod 2pi
    #   (1,0): e^{i(d1'+phi')} = -e^{i*d0} =>  phi' = (d0 - d1 + pi) mod 2pi
    #   Check (0,0): d0' + phi' = (d1 - phi + pi) + (d0 - d1 + pi) = d0 - phi + 2pi == d0 - phi (mod 2pi)!!
    # EXACT ALGEBRAIC IDENTITY! Zero approximation!
    d_phases = np.angle(np.diag(u))

    converted_left: List[Tuple[int, float, float]] = []
    # Walk L_k^H down to L_1^H (from right to left across D)
    for m, theta, phi in reversed(left_ops):
        d0 = float(d_phases[m])
        d1 = float(d_phases[m + 1])
        th_new = theta
        phi_new = (d0 - d1 + math.pi) % (2.0 * math.pi)
        d0_new = (d1 - phi + math.pi) % (2.0 * math.pi)
        d1_new = d1 % (2.0 * math.pi)
        d_phases[m] = d0_new
        d_phases[m + 1] = d1_new
        converted_left.append((m, th_new, phi_new))

    # Now U_orig = diag(e^{i*d_phases}) @ (converted_left[-1] ... converted_left[0]) @ (R_p ... R_1)
    # In application order from input x to output y:
    #   first apply R_1, R_2, ..., R_p, then converted_left[0], ..., converted_left[-1], then output_phases!
    mzis: List[MZICell] = []
    for idx, (m, th, ph) in enumerate(right_ops):
        mzis.append(MZICell(mode=m, theta=th, phi=ph, side="right", layer=idx))
    for idx, (m, th, ph) in enumerate(converted_left):
        mzis.append(MZICell(mode=m, theta=th, phi=ph, side="left", layer=len(right_ops) + idx))

    output_phases = np.mod(d_phases, 2.0 * math.pi)
    return ClementsDecomposition(n=n, mzis=mzis, output_phases=output_phases)


def _quantize_positive_phase_via_dac(
    phase_rad: float, wg: SOIWaveguideModel, hw: MZIHardwareParams
) -> float:
    """Convert non-negative thermo-optic heater phase to voltage, quantize with 16-bit DAC, and map back."""
    p_pos = max(0.0, float(phase_rad))
    power_w = (p_pos / math.pi) * (wg.heater_p_pi_mw * 1e-3)
    v_ideal = math.sqrt(power_w * wg.heater_r_ohm)
    v_fs = hw.dac_vref_v * hw.dac_gain
    codes = (1 << hw.dac_bits) - 1
    code = int(round(min(max(v_ideal / v_fs, 0.0), 1.0) * codes))
    v_quant = (code / codes) * v_fs
    return wg.heater_voltage_to_phase(v_quant)


def clements_reconstruct(
    decomp: ClementsDecomposition,
    hw: MZIHardwareParams | None = None,
    rng: np.random.Generator | None = None,
    waveguide: SOIWaveguideModel | None = None,
) -> np.ndarray:
    """Reconstruct the physical N x N transfer matrix of a Clements MZI mesh.

    When `hw` is None or `hw.ideal=True`, reproduces the target unitary to ~1e-15.
    Otherwise models directional coupler dispersion & fabrication spread, balanced-path
    per-MZI insertion loss, 16-bit DAC heater quantization (with positive heater bias
    headroom so crosstalk pre-compensation never wraps), nearest-neighbor thermal
    crosstalk, and residual TEC temperature drift.
    """
    n = decomp.n
    u_mat = np.eye(n, dtype=np.complex128)
    if hw is None or hw.ideal:
        for cell in decomp.mzis:
            _apply_left_2x2(u_mat, cell.mode, mzi_ideal_matrix(cell.theta, cell.phi))
        return np.diag(np.exp(1j * decomp.output_phases)) @ u_mat

    wg = waveguide or SOIWaveguideModel()
    gen = rng or np.random.default_rng(42)

    num_mzis = len(decomp.mzis)
    # Physical heater bias headroom (rad): keeps all pre-compensated heater phases strictly > 0
    bias_rad = 0.50
    # Internal arm heater drives alpha = pi - 2*theta (+ bias); external drives phi (+ bias)
    alphas_target = np.array([math.pi - 2.0 * c.theta for c in decomp.mzis], dtype=np.float64)
    phis_target = np.array([c.phi % (2.0 * math.pi) for c in decomp.mzis], dtype=np.float64)

    alphas_biased = alphas_target + bias_rad
    phis_biased = phis_target + bias_rad

    # Nearest-neighbor thermal crosstalk coupling matrix K_th
    k_th = np.eye(num_mzis, dtype=np.float64)
    if hw.thermal_crosstalk > 0.0 and num_mzis > 1:
        for idx in range(num_mzis - 1):
            k_th[idx, idx + 1] = hw.thermal_crosstalk
            k_th[idx + 1, idx] = hw.thermal_crosstalk

    if hw.crosstalk_compensated:
        # Host pre-compensates by K_th^-1 with realistic 5% thermal model uncertainty
        k_est = np.eye(num_mzis) + 0.95 * (k_th - np.eye(num_mzis))
        alphas_cmd = np.linalg.solve(k_est, alphas_biased)
        phis_cmd = np.linalg.solve(k_est, phis_biased)
    else:
        alphas_cmd = alphas_biased
        phis_cmd = phis_biased

    # Quantize heater drive voltages through 16-bit DAC (U6: DAC80508)
    alphas_q = np.array([_quantize_positive_phase_via_dac(a, wg, hw) for a in alphas_cmd])
    phis_q = np.array([_quantize_positive_phase_via_dac(p, wg, hw) for p in phis_cmd])

    # Physical thermal coupling back into waveguide phase shifts (minus calibrated bias)
    alphas_phys = (k_th @ alphas_q) - bias_rad
    phis_phys = (k_th @ phis_q) - bias_rad

    temp_phase_err = wg.thermal_phase_error_rad(hw.temp_drift_k, hw.wavelength_nm)
    disp_k_err = wg.coupler_dispersion_error(hw.wavelength_nm)

    mode_touches = np.zeros(n, dtype=int)
    for idx, cell in enumerate(decomp.mzis):
        d_alpha = (alphas_phys[idx] - alphas_target[idx]) + temp_phase_err
        d_th = -0.5 * d_alpha
        d_ph = (phis_phys[idx] - phis_target[idx]) + temp_phase_err
        loss_i = max(0.05, hw.mzi_loss_db + float(gen.normal(0.0, hw.mzi_loss_std_db)))
        dk1 = disp_k_err + float(gen.normal(0.0, hw.coupler_error_std))
        dk2 = disp_k_err + float(gen.normal(0.0, hw.coupler_error_std))
        t_phys = mzi_transfer_matrix(
            cell.theta,
            cell.phi,
            loss_db=loss_i,
            delta_k1=dk1,
            delta_k2=dk2,
            phase_err_theta=d_th,
            phase_err_phi=d_ph,
            ideal=False,
        )
        _apply_left_2x2(u_mat, cell.mode, t_phys)
        mode_touches[cell.mode] += 1
        mode_touches[cell.mode + 1] += 1

    # Passive optical path-balancing trims on edge waveguides so every lane sees equal depth N
    trim_stages = np.maximum(0, n - mode_touches)
    trim_loss_db = trim_stages * hw.mzi_loss_db + gen.normal(0.0, 0.01, size=n)
    trim_amp = 10.0 ** (-np.maximum(0.0, trim_loss_db) / 20.0)

    out_phases_phys = np.array(
        [
            _quantize_positive_phase_via_dac((p % (2.0 * math.pi)) + bias_rad, wg, hw)
            - bias_rad
            + temp_phase_err
            for p in decomp.output_phases
        ]
    )
    return np.diag(trim_amp * np.exp(1j * out_phases_phys)) @ u_mat
