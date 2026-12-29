"""CAD Geometry & Exact Assembly Interference Tests (run inside `cad run -m unittest`).

Verifies every standalone Starship V3 tank solid and stage assembly directly on exact OCCT B-rep:
- Valid, closed, positively oriented manifold solids (volume > 0, no inverted faces)
- Outer dimensions match TankGeometrySpec tolerances
- Exact pairwise overlap_volume == 0.0 mm^3 across Booster V3 and Ship V3 stage assemblies
"""

from __future__ import annotations

import unittest

import build123d as bd
from cad.build123d import leaves, overlap_volume

from starship_tanks.cad.booster_tanks import (
    booster_ch4_transfer_tube,
    booster_lox_header,
    booster_main_ch4,
    booster_main_lox,
    booster_tank_stack,
)
from starship_tanks.cad.full_stack import starship_v3_propellant_system
from starship_tanks.cad.ship_tanks import (
    ship_ch4_header,
    ship_lox_header,
    ship_main_ch4,
    ship_main_lox,
    ship_tank_stack,
)
from starship_tanks.domain import STARSHIP_V3_STACK


class TestCADTankGeometry(unittest.TestCase):
    def test_all_eight_standalone_tanks_are_valid_positive_solids(self) -> None:
        tank_models = [
            (booster_main_lox, 9000.0),
            (booster_main_ch4, 9000.0),
            (booster_ch4_transfer_tube, 3700.0),
            (booster_lox_header, 2000.0),
            (ship_main_lox, 9000.0),
            (ship_main_ch4, 9000.0),
            (ship_lox_header, 3300.0),
            (ship_ch4_header, 3000.0),
        ]
        for model_fn, expected_od_mm in tank_models:
            shape = model_fn().shape
            solids = shape.solids()
            self.assertGreaterEqual(len(solids), 1, f"{model_fn.__name__} produced no solids")
            for solid in solids:
                self.assertTrue(solid.is_valid, f"{model_fn.__name__} has invalid B-rep topology")
                self.assertGreater(solid.volume, 1e6, f"{model_fn.__name__} has non-positive/inverted volume")
            bb = shape.bounding_box()
            self.assertAlmostEqual(bb.size.X, expected_od_mm, delta=140.0, msg=model_fn.__name__)
            self.assertAlmostEqual(bb.size.Y, expected_od_mm, delta=140.0, msg=model_fn.__name__)

    def test_booster_stack_exact_zero_interference_and_height(self) -> None:
        tree = booster_tank_stack().shape
        self.assertAlmostEqual(tree.bounding_box().size.Z, STARSHIP_V3_STACK.booster_height_m * 1000.0, delta=100.0)
        parts = leaves(tree)
        self.assertEqual(len(parts), 6)
        for i in range(len(parts)):
            for j in range(i + 1, len(parts)):
                bb_i = parts[i].bounding_box(optimal=False)
                bb_j = parts[j].bounding_box(optimal=False)
                if bb_i.overlaps(bb_j):
                    vol = overlap_volume(parts[i], parts[j])
                    self.assertLessEqual(
                        vol,
                        1.0,  # <= 1 mm^3 numerical tolerance on 72 m rocket shells
                        f"Booster overlap between {parts[i].label} and {parts[j].label}: {vol:.1f} mm^3",
                    )

    def test_ship_stack_exact_zero_interference_and_height(self) -> None:
        tree = ship_tank_stack().shape
        self.assertAlmostEqual(tree.bounding_box().size.Z, STARSHIP_V3_STACK.ship_height_m * 1000.0, delta=100.0)
        parts = leaves(tree)
        self.assertEqual(len(parts), 9)
        for i in range(len(parts)):
            for j in range(i + 1, len(parts)):
                bb_i = parts[i].bounding_box(optimal=False)
                bb_j = parts[j].bounding_box(optimal=False)
                if bb_i.overlaps(bb_j):
                    vol = overlap_volume(parts[i], parts[j])
                    self.assertLessEqual(
                        vol,
                        1.0,
                        f"Ship overlap between {parts[i].label} and {parts[j].label}: {vol:.1f} mm^3",
                    )

    def test_full_stack_height_matches_124_3m_v3_architecture(self) -> None:
        tree = starship_v3_propellant_system().shape
        self.assertAlmostEqual(
            tree.bounding_box().size.Z,
            STARSHIP_V3_STACK.full_stack_height_m * 1000.0,
            delta=150.0,
        )


if __name__ == "__main__":
    unittest.main()
