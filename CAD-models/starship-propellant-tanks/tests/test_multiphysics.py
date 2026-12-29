"""End-to-end integration tests for the Multiphysics Orchestrator, Plots, and Engineering Reports."""

from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

from starship_tanks.reporting import generate_all_plots, write_engineering_report, write_json_results
from starship_tanks.simulations.contracts import MarginStatus
from starship_tanks.simulations.multiphysics import MultiphysicsPipeline


class TestMultiphysicsPipeline(unittest.TestCase):
    def test_full_multiphysics_pipeline_and_reporting(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            out = Path(td)
            pipeline = MultiphysicsPipeline()
            report = pipeline.run_full_suite(output_root=out)

            self.assertEqual(report.spec_validation_errors, ())
            self.assertEqual(len(report.fea_results), 8)
            self.assertEqual(len(report.cfd_results), 8)
            self.assertEqual(len(report.thermal_results), 8)
            self.assertEqual(len(report.margin_matrix), 8)

            # Verify zero catastrophic FAIL ratings across all 8 Starship V3 tanks
            for row in report.margin_matrix:
                self.assertNotEqual(
                    row.overall_status,
                    MarginStatus.FAIL,
                    f"Tank {row.tank_id} failed multiphysics check: {row.assessments}",
                )

            json_file = write_json_results(report, out / "summary" / "results.json")
            md_file = write_engineering_report(report, out / "summary" / "report.md")
            plots = generate_all_plots(report, out / "plots")

            # Verify JSON parses cleanly & plots are non-empty PNGs
            parsed = json.loads(json_file.read_text(encoding="utf-8"))
            self.assertEqual(len(parsed["margin_matrix"]), 8)
            self.assertIn("SpaceX Starship V3", md_file.read_text(encoding="utf-8"))
            self.assertEqual(len(plots), 4)
            for p in plots.values():
                self.assertTrue(p.exists() and p.stat().st_size > 10_000, f"Plot missing/tiny: {p}")


if __name__ == "__main__":
    unittest.main()
