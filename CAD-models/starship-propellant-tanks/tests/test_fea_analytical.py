"""Unit tests for analytical thin-shell FEA benchmarks (Roark, Timoshenko, NASA SP-8007)."""

from __future__ import annotations

import math
import unittest

from starship_tanks.domain import ALL_TANKS, FLIGHT_LOAD_CASES, get_tank_spec
from starship_tanks.simulations.fea.analytical import (
    nasa_sp8007_knockdown,
    nasa_sp8007_pressure_delta_gamma,
    solve_analytical_tank_fea,
    windenburg_trilling_collapse_pressure_pa,
)


class TestAnalyticalFEA(unittest.TestCase):
    def test_hoop_stress_matches_pr_over_t(self) -> None:
        spec = get_tank_spec("ship_main_ch4")
        lc = next(c for c in FLIGHT_LOAD_CASES if c.case_id == "cryo_proof_test")
        res = solve_analytical_tank_fea(spec, lc)
        r_mean = spec.outer_radius_m - 0.5 * spec.barrel_wall_thickness_m
        expected_hoop_mpa = res.peak_internal_pressure_mpa * r_mean / spec.barrel_wall_thickness_m
        self.assertAlmostEqual(res.hoop_stress_mpa, expected_hoop_mpa, places=6)

    def test_pressurization_dramatically_improves_axial_buckling(self) -> None:
        spec = get_tank_spec("booster_main_lox")
        lc = next(c for c in FLIGHT_LOAD_CASES if c.case_id == "max_q_ascent")
        res = solve_analytical_tank_fea(spec, lc)
        # Pressure stabilization is the physical basis of Starship's balloon-style 30X tanks
        self.assertGreater(res.sp8007_knockdown_pressurized, res.sp8007_knockdown_unpressurized)
        self.assertGreater(res.allowable_axial_buckling_press_mpa, 2.0 * res.allowable_axial_buckling_unpress_mpa)
        self.assertGreater(res.axial_buckling_sf_pressurized, 1.5)

    def test_sp8007_knockdown_bounds_for_thin_shells(self) -> None:
        g_thin = nasa_sp8007_knockdown(4.5, 0.004)  # R/t = 1125
        g_thick = nasa_sp8007_knockdown(1.5, 0.015)  # R/t = 100
        self.assertGreater(g_thick, g_thin)
        self.assertGreater(g_thin, 0.15)
        self.assertLess(g_thin, 0.45)
        self.assertGreater(nasa_sp8007_pressure_delta_gamma(6.0e5, 200e9, 4.5, 0.004), 0.3)

    def test_ring_stiffeners_increase_external_collapse_pressure(self) -> None:
        p_long = windenburg_trilling_collapse_pressure_pa(205e9, 0.29, 1.85, 0.0055, 45.0)
        p_stiff = windenburg_trilling_collapse_pressure_pa(205e9, 0.29, 1.85, 0.0055, 4.2)
        self.assertGreater(p_stiff, 8.0 * p_long)

    def test_all_tanks_pass_cryo_proof_yield_analytically(self) -> None:
        proof = next(c for c in FLIGHT_LOAD_CASES if c.case_id == "cryo_proof_test")
        for tank in ALL_TANKS:
            res = solve_analytical_tank_fea(tank, proof)
            self.assertGreater(res.static_yield_sf, 1.0, f"{tank.tank_id} yields analytically at proof!")
            self.assertGreater(res.breathing_freq_hz, 50.0)
            self.assertGreater(res.filled_beam_bending_freq_hz, 0.2)


if __name__ == "__main__":
    unittest.main()
