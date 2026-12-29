"""Unit tests for the pure domain layer: materials, propellants, V3 tank specs, and validation."""

from __future__ import annotations

import math
import unittest

from starship_tanks.domain import (
    ALL_TANKS,
    ALLOY_30X_STAINLESS,
    BOOSTER_TANKS,
    SHIP_TANKS,
    STARSHIP_V3_STACK,
    SUBCOOLED_LCH4,
    SUBCOOLED_LOX,
    compute_stack_budget,
    compute_tank_volume_metrics,
    get_tank_spec,
    nosecone_ogive_radius_m,
    validate_all_specs,
)


class TestDomainMaterials(unittest.TestCase):
    def test_cryogenic_strengthening_30x_stainless(self) -> None:
        cryo = ALLOY_30X_STAINLESS.at_temperature(77.0)
        ambient = ALLOY_30X_STAINLESS.at_temperature(293.0)
        reentry = ALLOY_30X_STAINLESS.at_temperature(900.0)

        self.assertGreater(cryo.yield_strength_mpa, ambient.yield_strength_mpa)
        self.assertGreater(ambient.yield_strength_mpa, reentry.yield_strength_mpa)
        self.assertGreater(cryo.youngs_modulus_mpa, ambient.youngs_modulus_mpa)
        self.assertGreater(ambient.thermal_conductivity_w_mk, cryo.thermal_conductivity_w_mk)
        self.assertAlmostEqual(ambient.density_t_per_mm3, 7.93e-9, places=12)

    def test_thermal_contraction_sign_and_magnitude(self) -> None:
        # Cooling 304L/30X from 293 K to 77 K contracts ~0.29%-0.32%
        eps = ALLOY_30X_STAINLESS.mean_thermal_strain(293.0, 77.0)
        self.assertLess(eps, -0.0025)
        self.assertGreater(eps, -0.0038)

    def test_invalid_temperature_raises(self) -> None:
        with self.assertRaises(ValueError):
            ALLOY_30X_STAINLESS.at_temperature(0.0)


class TestDomainPropellants(unittest.TestCase):
    def test_normal_boiling_points_via_antoine(self) -> None:
        # At 1 atm (101,325 Pa), Antoine inverse should match NBP within ~0.6 K
        t_lox = SUBCOOLED_LOX.saturation_temp_k(101_325.0)
        t_ch4 = SUBCOOLED_LCH4.saturation_temp_k(101_325.0)
        self.assertAlmostEqual(t_lox, SUBCOOLED_LOX.normal_boiling_temp_k, delta=0.8)
        self.assertAlmostEqual(t_ch4, SUBCOOLED_LCH4.normal_boiling_temp_k, delta=0.8)

    def test_subcooling_margin_positive_at_flight_ullage(self) -> None:
        self.assertGreater(SUBCOOLED_LOX.subcooling_margin_k(6.0e5), 30.0)
        self.assertGreater(SUBCOOLED_LCH4.subcooling_margin_k(6.0e5), 35.0)

    def test_vapor_pressure_roundtrip(self) -> None:
        p = SUBCOOLED_LOX.vapor_pressure_pa(95.0)
        self.assertAlmostEqual(SUBCOOLED_LOX.saturation_temp_k(p), 95.0, places=5)


class TestDomainSpecsAndValidation(unittest.TestCase):
    def test_all_eight_v3_tanks_present_and_unique(self) -> None:
        self.assertEqual(len(BOOSTER_TANKS), 4)
        self.assertEqual(len(SHIP_TANKS), 4)
        self.assertEqual(len(ALL_TANKS), 8)
        ids = [t.tank_id for t in ALL_TANKS]
        self.assertEqual(len(set(ids)), 8)
        self.assertEqual(get_tank_spec("booster_ch4_transfer_tube").outer_diameter_m, 3.70)

    def test_spec_validation_passes_with_zero_errors(self) -> None:
        errors = validate_all_specs()
        self.assertEqual(errors, [], f"Domain spec validation failed: {errors}")

    def test_starship_v3_propellant_budgets_match_target(self) -> None:
        budget = compute_stack_budget()
        # Booster V3 target ~3,650 t (within +/- 5%)
        self.assertAlmostEqual(
            budget.booster_total_propellant_kg,
            STARSHIP_V3_STACK.booster_target_propellant_kg,
            delta=180_000.0,
        )
        # Ship V3 target ~1,600 t (within +/- 5%)
        self.assertAlmostEqual(
            budget.ship_total_propellant_kg,
            STARSHIP_V3_STACK.ship_target_propellant_kg,
            delta=80_000.0,
        )
        # O/F ratio near Raptor 3 optimal 3.55
        self.assertAlmostEqual(budget.booster_of_ratio, 3.55, delta=0.15)
        self.assertAlmostEqual(budget.ship_of_ratio, 3.55, delta=0.15)

    def test_nosecone_ogive_monotonic_and_boundary_exact(self) -> None:
        self.assertAlmostEqual(nosecone_ogive_radius_m(33.25), 4.5, places=6)
        self.assertAlmostEqual(nosecone_ogive_radius_m(52.0), 0.0, places=6)
        self.assertGreater(nosecone_ogive_radius_m(42.0), nosecone_ogive_radius_m(48.0))

    def test_tank_volume_metrics_positive_and_consistent(self) -> None:
        for tank in ALL_TANKS:
            m = compute_tank_volume_metrics(tank)
            self.assertGreater(m.internal_volume_m3, 15.0)
            self.assertAlmostEqual(m.propellant_volume_m3 + m.ullage_volume_m3, m.internal_volume_m3, places=6)
            self.assertGreater(m.dry_shell_mass_kg, 200.0)


if __name__ == "__main__":
    unittest.main()
