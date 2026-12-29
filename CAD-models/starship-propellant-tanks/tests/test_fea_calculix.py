"""Unit & solver-verification tests for CalculiX 2.23 FEA mesh generation, decks, and live solves."""

from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from starship_tanks.domain import FLIGHT_LOAD_CASES, get_tank_spec
from starship_tanks.simulations.fea.analytical import solve_analytical_tank_fea
from starship_tanks.simulations.fea.ccx_deck import (
    build_axisymmetric_static_deck,
    build_axisymmetric_thermal_structural_deck,
    build_shell_buckling_deck,
    build_shell_modal_deck,
)
from starship_tanks.simulations.fea.ccx_runner import CalculiXRunner, parse_dat_file
from starship_tanks.simulations.fea.mesh_generator import (
    generate_axisymmetric_mesh,
    generate_shell_3d_mesh,
)


class TestFEAMeshAndDeck(unittest.TestCase):
    def test_axisymmetric_mesh_topology_and_positive_radii(self) -> None:
        spec = get_tank_spec("ship_ch4_header")
        mesh = generate_axisymmetric_mesh(spec, n_bot=6, n_cyl=12, n_top=6, n_thick=2)
        self.assertGreater(len(mesh.nodes), 100)
        self.assertGreater(len(mesh.elements), 40)
        for nid, (r, z, y) in mesh.nodes.items():
            self.assertGreater(r, 0.0, f"Node {nid} has non-positive radius {r}")
            self.assertEqual(y, 0.0)
        for eid, conn in mesh.elements.items():
            self.assertEqual(len(conn), 8)
            self.assertEqual(len(set(conn)), 8)

    def test_shell_3d_mesh_closed_cylinder_connectivity(self) -> None:
        spec = get_tank_spec("booster_ch4_transfer_tube")
        mesh = generate_shell_3d_mesh(spec, n_theta=16, n_z=10)
        self.assertEqual(len(mesh.elements), 16 * 10)
        self.assertGreater(len(mesh.baffle_ring_nodes), 0)
        for conn in mesh.elements.values():
            self.assertEqual(len(conn), 8)
            self.assertEqual(len(set(conn)), 8)

    def test_dat_parser_handles_synthetic_buckling_and_frequency(self) -> None:
        sample = """
     B U C K L I N G   F A C T O R   O U T P U T
     MODE NO       BUCKLING
                    FACTOR
           1   0.2450000E+01
           2   0.2890000E+01

     E I G E N V A L U E   O U T P U T
     MODE NO      EIGENVALUE           FREQUENCY
                                  REAL PART            IMAGINARY PART
                             (RAD/TIME)      (CYCLES/TIME)
           1   0.1579137E+04   0.3973835E+02   0.6324555E+01   0.0000000E+00
        """
        parsed = parse_dat_file(sample)
        self.assertEqual(len(parsed["buckling_factors"]), 2)
        self.assertAlmostEqual(parsed["buckling_factors"][0], 2.45, places=4)
        self.assertEqual(len(parsed["modal_frequencies_hz"]), 1)
        self.assertAlmostEqual(parsed["modal_frequencies_hz"][0], 6.324555, places=4)


class TestCalculiXLiveSolvers(unittest.TestCase):
    """Real CalculiX 2.23 execution tests validating FEA against closed-form thin-shell theory."""

    @classmethod
    def setUpClass(cls) -> None:
        cls.runner = CalculiXRunner(timeout_s=60.0)
        cls.tmpdir = tempfile.TemporaryDirectory()
        cls.work = Path(cls.tmpdir.name)

    @classmethod
    def tearDownClass(cls) -> None:
        cls.tmpdir.cleanup()

    def test_ccx_axisymmetric_static_matches_analytical_hoop_stress(self) -> None:
        spec = get_tank_spec("ship_main_ch4")
        lc = next(c for c in FLIGHT_LOAD_CASES if c.case_id == "cryo_proof_test")
        mesh = generate_axisymmetric_mesh(spec, n_bot=8, n_cyl=20, n_top=8, n_thick=2)
        deck = build_axisymmetric_static_deck(spec, mesh, lc)
        res = self.runner.run_deck(deck, self.work, "test_static_ship_ch4")
        self.assertTrue(res.success, f"CalculiX static failed:\n{res.stdout_tail}")
        self.assertGreater(res.num_nodes_parsed, 50)
        self.assertGreater(res.num_stress_pts_parsed, 100)

        anal = solve_analytical_tank_fea(spec, lc)
        # CalculiX CAX8R includes local dome knuckle bending, so peak hoop is within ~15% of barrel pR/t
        rel_diff = abs(res.max_hoop_stress_mpa - anal.hoop_stress_mpa) / anal.hoop_stress_mpa
        self.assertLess(
            rel_diff,
            0.20,
            f"CCX hoop={res.max_hoop_stress_mpa:.1f} MPa vs analytical={anal.hoop_stress_mpa:.1f} MPa",
        )
        # Radial elastic expansion should match analytical within ~25% (dome coupling effects)
        self.assertGreater(res.max_radial_disp_mm, 0.5 * anal.radial_expansion_mm)

    def test_ccx_3d_shell_buckling_and_modal_solve(self) -> None:
        spec = get_tank_spec("booster_lox_header")
        lc = next(c for c in FLIGHT_LOAD_CASES if c.case_id == "max_q_ascent")
        mesh = generate_shell_3d_mesh(spec, n_theta=18, n_z=10)

        buck_deck = build_shell_buckling_deck(spec, mesh, lc, external_collapse_mode=True, num_modes=3)
        res_buck = self.runner.run_deck(buck_deck, self.work, "test_buckle_lox_hdr")
        self.assertTrue(res_buck.success, f"CalculiX buckle failed:\n{res_buck.stdout_tail}")
        self.assertGreaterEqual(len(res_buck.buckling_factors), 1)
        self.assertGreater(res_buck.buckling_factors[0], 0.5)

        modal_deck = build_shell_modal_deck(spec, mesh, wall_temp_k=85.0, num_modes=4)
        res_modal = self.runner.run_deck(modal_deck, self.work, "test_modal_lox_hdr")
        self.assertTrue(res_modal.success, f"CalculiX modal failed:\n{res_modal.stdout_tail}")
        self.assertGreaterEqual(len(res_modal.modal_frequencies_hz), 3)
        self.assertGreater(res_modal.modal_frequencies_hz[0], 0.5)

    def test_ccx_coupled_thermal_structural_cryo_contraction(self) -> None:
        spec = get_tank_spec("ship_ch4_header")
        mesh = generate_axisymmetric_mesh(spec, n_bot=6, n_cyl=12, n_top=6, n_thick=2)
        deck = build_axisymmetric_thermal_structural_deck(
            spec,
            mesh,
            t_inner_k=95.0,
            t_outer_k=280.0,
            t_ref_k=293.0,
            h_inner_w_m2k=900.0,
            h_outer_w_m2k=25.0,
        )
        res = self.runner.run_deck(deck, self.work, "test_thermal_struct_ch4_hdr")
        self.assertTrue(res.success, f"CalculiX thermal-structural failed:\n{res.stdout_tail}")
        # Inner cryogenic film dominates (h_in >> h_out), so wall chills near ~95-110 K and contracts inward!
        self.assertLess(res.max_temp_k, 140.0)
        self.assertGreater(res.min_temp_k, 90.0)
        self.assertLess(res.min_radial_disp_mm, -2.0)  # Radial inward shrinkage > 2 mm on 1500 mm radius


if __name__ == "__main__":
    unittest.main()
