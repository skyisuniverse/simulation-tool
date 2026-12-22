"""Automated verification tests for the LUMA-8P Silicon Photonics simulator."""

from __future__ import annotations

import math
import sys
import unittest
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from luma8p.benchmarks import dft_unitary, random_haar_unitary
from luma8p.core import Luma8PCore, PhotonicHardwareConfig
from luma8p.mzi import (
    MZIHardwareParams,
    clements_decompose,
    clements_reconstruct,
    mzi_ideal_matrix,
    mzi_transfer_matrix,
)
from luma8p.physics import OPERATING_MODES, SOIWaveguideModel, compute_link_budget


class TestPhotonicCore(unittest.TestCase):
    def test_mzi_physical_matches_ideal(self) -> None:
        """Zero-imperfection physical 2-coupler MZI must match Clements ideal unitary."""
        for theta in (0.0, 0.37, math.pi / 4, 1.21, math.pi / 2):
            for phi in (0.0, 0.9, math.pi, 5.1):
                m_id = mzi_ideal_matrix(theta, phi)
                m_ph = mzi_transfer_matrix(theta, phi, loss_db=0.0, ideal=False)
                self.assertLess(np.linalg.norm(m_id - m_ph), 1e-13)
                # Strict unitarity
                self.assertLess(np.linalg.norm(m_id.conj().T @ m_id - np.eye(2)), 1e-14)

    def test_clements_exact_decomposition(self) -> None:
        """Clements decomposition must reconstruct random N=4 and N=8 unitaries to machine precision."""
        rng = np.random.default_rng(12345)
        for n in (4, 8):
            for _ in range(5):
                u = random_haar_unitary(n, rng)
                decomp = clements_decompose(u)
                self.assertEqual(len(decomp.mzis), n * (n - 1) // 2)
                u_rec = clements_reconstruct(decomp, hw=MZIHardwareParams(ideal=True))
                err = float(np.linalg.norm(u_rec - u))
                self.assertLess(err, 1e-12, f"Clements reconstruction error too large for N={n}: {err}")

    def test_optical_dft_and_svd_mvm_ideal(self) -> None:
        """Ideal SVD+Clements core reproduces arbitrary real and complex 8x8 MVMs to ~1e-13."""
        rng = np.random.default_rng(99)
        w = rng.normal(size=(8, 8))
        x = rng.normal(size=(8, 8))

        core = Luma8PCore(PhotonicHardwareConfig(ideal=True))
        info = core.program_matrix(w)
        self.assertEqual(info["n_mzis_total"], 64.0)  # 28 + 8 + 28
        y_hw = core.infer_wdm_batch(x)
        y_ref = w @ x
        self.assertLess(float(np.linalg.norm(y_hw - y_ref)), 1e-12)

        # Complex unitary DFT
        f8 = dft_unitary(8)
        core.program_matrix(f8)
        xc = rng.normal(size=(8, 8)) + 1j * rng.normal(size=(8, 8))
        self.assertLess(float(np.linalg.norm(core.infer_wdm_batch(xc) - f8 @ xc)), 1e-12)

    def test_link_budget_and_enob_monotonicity(self) -> None:
        """Link budget matches spec waterfall and ENOB increases with power and drops with BW."""
        lb_burst = compute_link_budget(OPERATING_MODES["burst"], launch_power_dbm=18.0)
        lb_prec = compute_link_budget(OPERATING_MODES["precision"], launch_power_dbm=18.0)
        lb_lowp = compute_link_budget(OPERATING_MODES["burst"], launch_power_dbm=12.0)

        self.assertAlmostEqual(lb_burst.total_loss_db, 27.35, places=2)
        self.assertAlmostEqual(lb_burst.rx_power_dbm, -9.35, places=2)
        self.assertAlmostEqual(lb_burst.peak_tops, 4.096, places=3)
        self.assertGreater(lb_prec.enob_bits, lb_burst.enob_bits)
        self.assertGreater(lb_burst.enob_bits, lb_lowp.enob_bits)
        self.assertAlmostEqual(SOIWaveguideModel().propagation_latency_ps(), 224.15, delta=0.5)

    def test_thermal_stabilization_and_crosstalk_compensation(self) -> None:
        """TEC locking (0.01 K) + crosstalk compensation must dramatically outperform unstabilized drift."""
        rng = np.random.default_rng(7)
        w = rng.normal(size=(8, 8))
        x = rng.normal(size=(8, 8))

        good = Luma8PCore(PhotonicHardwareConfig(mode_name="precision", temp_drift_k=0.01, crosstalk_compensated=True))
        good.program_matrix(w)
        m_good = good.evaluate_batch(x)

        bad_temp = Luma8PCore(PhotonicHardwareConfig(mode_name="precision", temp_drift_k=2.0, crosstalk_compensated=True))
        bad_temp.program_matrix(w)
        m_bad_temp = bad_temp.evaluate_batch(x)

        bad_xtalk = Luma8PCore(PhotonicHardwareConfig(mode_name="precision", temp_drift_k=0.01, crosstalk_compensated=False))
        bad_xtalk.program_matrix(w)
        m_bad_xtalk = bad_xtalk.evaluate_batch(x)

        self.assertLess(m_good.nrmse, 0.05)
        self.assertGreater(m_good.mean_cosine_sim, 0.998)
        self.assertLess(m_good.nrmse, m_bad_temp.nrmse * 0.35)
        self.assertLess(m_good.nrmse, m_bad_xtalk.nrmse * 0.5)


if __name__ == "__main__":
    unittest.main(verbosity=2)
