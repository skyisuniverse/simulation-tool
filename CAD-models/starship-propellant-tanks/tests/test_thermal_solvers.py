"""Unit and physics-verification tests for Thermal & Cryogenic Heat Transfer solvers."""

from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from starship_tanks.domain import ALL_TANKS, get_tank_spec
from starship_tanks.simulations.thermal import (
    ThermalSimulationRunner,
    solve_chilldown_thermal_structural,
    solve_cryo_boiloff,
    solve_reentry_heating,
)


class TestBoilOffSolver(unittest.TestCase):
    def test_mli_drastically_reduces_orbital_boiloff(self) -> None:
        spec = get_tank_spec("ship_main_lox")
        res = solve_cryo_boiloff(spec)
        self.assertGreater(res.pad_heat_leak_kw, 10.0)
        self.assertGreater(res.orbit_boiloff_pct_per_day, res.orbit_mli_boiloff_pct_per_day * 5.0)
        self.assertLess(res.orbit_mli_boiloff_pct_per_day, 0.35)
        self.assertGreater(res.pad_subcooling_hold_min, 30.0)

    def test_header_tanks_have_low_orbital_boiloff_with_mli(self) -> None:
        lox_hdr = solve_cryo_boiloff(get_tank_spec("ship_lox_header"))
        ch4_hdr = solve_cryo_boiloff(get_tank_spec("ship_ch4_header"))
        self.assertLess(lox_hdr.orbit_boiloff_pct_per_day, 1.0)
        self.assertLess(ch4_hdr.orbit_boiloff_pct_per_day, 1.0)


class TestReentryFVM(unittest.TestCase):
    def test_tps_and_blanket_protect_ship_30x_steel_during_orbital_reentry(self) -> None:
        ship_lox = solve_reentry_heating(get_tank_spec("ship_main_lox"))
        ship_hdr = solve_reentry_heating(get_tank_spec("ship_lox_header"))
        # Outer ceramic TPS radiates fiercely (~1400-1800 K) while underlying 30X steel stays cool (< 650 K!)
        self.assertGreater(ship_lox.peak_outer_surface_temp_k, 1300.0)
        self.assertLess(ship_lox.peak_outer_surface_temp_k, ship_lox.tps_allowable_temp_k)
        self.assertLess(ship_lox.peak_steel_wall_temp_k, 650.0)
        self.assertGreater(ship_hdr.peak_outer_surface_temp_k, ship_lox.peak_outer_surface_temp_k)
        self.assertLess(ship_hdr.peak_steel_wall_temp_k, 750.0)

    def test_booster_supersonic_entry_bare_steel_stays_below_limit(self) -> None:
        booster_lox = solve_reentry_heating(get_tank_spec("booster_main_lox"))
        self.assertFalse(booster_lox.has_tps_stack)
        self.assertLess(booster_lox.peak_steel_wall_temp_k, 750.0)


class TestCryogenicChilldownCalculiX(unittest.TestCase):
    def test_calculix_cryo_contraction_matches_analytical_thermal_strain(self) -> None:
        spec = get_tank_spec("ship_main_ch4")
        with tempfile.TemporaryDirectory() as td:
            res = solve_chilldown_thermal_structural(spec, work_dir=Path(td))
            self.assertTrue(res.ccx_success)
            # 9 m tank cooled from 293 K to ~95 K contracts radially by ~12-14 mm!
            rel_err = abs(res.ccx_radial_shrinkage_mm - res.analytical_radial_shrinkage_mm) / (
                res.analytical_radial_shrinkage_mm
            )
            self.assertLess(
                rel_err,
                0.15,
                f"CCX radial shrink={res.ccx_radial_shrinkage_mm:.2f} mm vs anal={res.analytical_radial_shrinkage_mm:.2f} mm",
            )
            self.assertGreater(res.chilldown_propellant_consumed_kg, 500.0)

    def test_cross_cryo_transfer_tube_avoids_methane_freezeout(self) -> None:
        spec = get_tank_spec("booster_ch4_transfer_tube")
        with tempfile.TemporaryDirectory() as td:
            res = solve_chilldown_thermal_structural(spec, work_dir=Path(td))
            self.assertTrue(res.ccx_success)
            self.assertTrue(res.is_cross_cryo_interface)
            self.assertGreater(res.cross_cryo_heat_transfer_kw, 0.0)
            self.assertGreater(res.ch4_freeze_margin_k, 2.0)

    def test_thermal_runner_executes_all_eight_tanks(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            runner = ThermalSimulationRunner()
            results = runner.run_all(work_dir=Path(td))
            self.assertEqual(len(results), len(ALL_TANKS))
            for r in results:
                self.assertTrue(r.chilldown.ccx_success)


if __name__ == "__main__":
    unittest.main()
