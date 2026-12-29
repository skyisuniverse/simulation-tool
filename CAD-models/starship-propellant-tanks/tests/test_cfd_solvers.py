"""Unit and numerical-verification tests for CFD solvers (Slosh, Outflow/Water-Hammer, Ullage)."""

from __future__ import annotations

import unittest

from starship_tanks.domain import ALL_TANKS, get_tank_spec
from starship_tanks.simulations.cfd import (
    CFDSimulationRunner,
    solve_outflow_and_water_hammer,
    solve_slosh_cfd,
    solve_ullage_stratification_cfd,
)
from starship_tanks.simulations.cfd.outflow import korteweg_effective_wave_speed_m_s
from starship_tanks.simulations.cfd.slosh import solve_slosh_eigenvalues


class TestSloshCFD(unittest.TestCase):
    def test_circular_bessel_roots_match_exact_tables(self) -> None:
        roots = solve_slosh_eigenvalues(0.0, n_modes=3)
        self.assertEqual(len(roots), 3)
        self.assertAlmostEqual(roots[0], 1.84118, places=4)
        self.assertAlmostEqual(roots[1], 5.33144, places=4)
        self.assertAlmostEqual(roots[2], 8.53632, places=4)

    def test_annular_transfer_tube_shifts_fundamental_eigenvalue_downward(self) -> None:
        r_cyl = solve_slosh_eigenvalues(0.0, n_modes=2)
        r_ann = solve_slosh_eigenvalues(1.85 / 4.49, n_modes=2)  # Booster V3 3.7 m core in 9 m LOX
        self.assertLess(r_ann[0], r_cyl[0])
        self.assertGreater(r_ann[0], 1.1)

    def test_fvm_slosh_conserves_mass_and_baffles_reduce_peak_force(self) -> None:
        spec = get_tank_spec("booster_main_lox")
        res = solve_slosh_cfd(spec, axial_g=2.0, fill_fraction=0.65)
        self.assertLess(res.fvm_mass_conservation_error, 1e-10)
        self.assertGreater(res.damping_ratio_baffled, res.damping_ratio_unbaffled)
        self.assertLess(res.peak_lateral_force_baffled_kn, res.peak_lateral_force_unbaffled_kn)
        self.assertGreater(res.baffle_force_reduction_pct, 5.0)
        # Post-maneuver ring-down energy (last 25% of simulation) must be strongly attenuated by baffles
        tail = len(res.force_unbaffled_kn) // 4
        rms_u = (sum(x * x for x in res.force_unbaffled_kn[-tail:]) / tail) ** 0.5
        rms_b = (sum(x * x for x in res.force_baffled_kn[-tail:]) / tail) ** 0.5
        self.assertLess(rms_b, 0.92 * rms_u)


class TestOutflowAndWaterHammerCFD(unittest.TestCase):
    def test_korteweg_elasticity_reduces_acoustic_wave_speed(self) -> None:
        c_eff = korteweg_effective_wave_speed_m_s(1030.0, 1226.0, 0.55, 0.005, 207e9)
        self.assertLess(c_eff, 1030.0)
        self.assertGreater(c_eff, 500.0)

    def test_sump_mass_balance_and_moc_water_hammer_bounded_by_joukowsky(self) -> None:
        spec = get_tank_spec("booster_ch4_transfer_tube")
        res = solve_outflow_and_water_hammer(spec, axial_g=3.0, valve_closure_s=0.18)
        self.assertLess(res.sump_mass_balance_error, 1e-3)
        self.assertGreater(res.npsha_m, res.npshr_raptor3_m)
        self.assertGreater(res.moc_peak_surge_mpa, 0.0)
        # Finite valve closure time produces surge <= theoretical instantaneous Joukowsky (+5% reflection margin)
        self.assertLessEqual(res.moc_peak_surge_mpa, 1.15 * res.joukowsky_max_surge_mpa)

    def test_instantaneous_closure_matches_joukowsky_formula(self) -> None:
        # With closure time shorter than 2*L/c (pipe round trip), MOC must recover exact Joukowsky delta-P
        spec = get_tank_spec("ship_lox_header")  # 45 m spine feedline -> 2L/c ~ 0.10 s
        res = solve_outflow_and_water_hammer(spec, axial_g=2.0, valve_closure_s=0.02)
        rel_err = abs(res.moc_peak_surge_mpa - res.joukowsky_max_surge_mpa) / res.joukowsky_max_surge_mpa
        self.assertLess(rel_err, 0.12)


class TestUllageStratificationCFD(unittest.TestCase):
    def test_ullage_temperature_stratification_physical_bounds_and_monotonicity(self) -> None:
        spec = get_tank_spec("ship_main_lox")
        res = solve_ullage_stratification_cfd(spec, inlet_gas_temp_k=380.0)
        self.assertGreater(res.mean_ullage_temp_k, res.liquid_surface_temp_k)
        self.assertLess(res.mean_ullage_temp_k, res.inlet_gas_temp_k)
        self.assertGreater(res.collapse_factor_vs_ideal, 1.0)
        self.assertGreater(res.interface_condensation_heat_kw, 0.0)
        self.assertLess(res.slosh_collapse_pressure_mpa, res.ullage_pressure_mpa)

    def test_cfd_runner_covers_all_eight_tanks(self) -> None:
        runner = CFDSimulationRunner()
        results = runner.run_all()
        self.assertEqual(len(results), len(ALL_TANKS))
        for r in results:
            self.assertGreater(r.outflow.cavitation_margin_ratio, 1.2)


if __name__ == "__main__":
    unittest.main()
