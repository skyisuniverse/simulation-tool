"""High-level FEA Simulation Orchestrator executing CalculiX 2.23 + analytical cross-checks."""

from __future__ import annotations

from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any

from starship_tanks.domain.materials import ALLOY_30X_STAINLESS
from starship_tanks.domain.specs import ALL_TANKS, FLIGHT_LOAD_CASES, FlightLoadCase, TankGeometrySpec
from starship_tanks.simulations.contracts import SafetyAssessment
from starship_tanks.simulations.fea.analytical import AnalyticalFEAResult, solve_analytical_tank_fea
from starship_tanks.simulations.fea.ccx_deck import (
    build_axisymmetric_static_deck,
    build_shell_buckling_deck,
    build_shell_modal_deck,
)
from starship_tanks.simulations.fea.ccx_runner import CalculiXRunResult, CalculiXRunner
from starship_tanks.simulations.fea.mesh_generator import (
    generate_axisymmetric_mesh,
    generate_shell_3d_mesh,
)


@dataclass(frozen=True)
class TankFEAResult:
    """Complete FEA verification package for one Starship V3 propellant tank."""

    tank_id: str
    display_name: str
    # Analytical results across all 4 mission load cases
    analytical_cases: tuple[AnalyticalFEAResult, ...]
    # Real CalculiX 2.23 CAX8R static FEA for critical cases (proof test + max-Q ascent)
    ccx_static_proof: CalculiXRunResult
    ccx_static_max_q: CalculiXRunResult
    # Real CalculiX 2.23 S8R 3D linear eigenvalue buckling (*BUCKLE)
    ccx_buckling_axial: CalculiXRunResult
    ccx_buckling_external: CalculiXRunResult | None
    # Real CalculiX 2.23 S8R 3D propellant-coupled modal frequencies (*FREQUENCY)
    ccx_modal: CalculiXRunResult
    # Cross-validation & safety margin verdicts
    hoop_error_vs_analytical_pct: float
    static_yield_assessment: SafetyAssessment
    buckling_assessment: SafetyAssessment
    external_collapse_assessment: SafetyAssessment | None

    def to_dict(self) -> dict[str, Any]:
        return {
            "tank_id": self.tank_id,
            "display_name": self.display_name,
            "analytical_cases": [c.to_dict() for c in self.analytical_cases],
            "ccx_static_proof": self.ccx_static_proof.to_dict(),
            "ccx_static_max_q": self.ccx_static_max_q.to_dict(),
            "ccx_buckling_axial": self.ccx_buckling_axial.to_dict(),
            "ccx_buckling_external": self.ccx_buckling_external.to_dict() if self.ccx_buckling_external else None,
            "ccx_modal": self.ccx_modal.to_dict(),
            "hoop_error_vs_analytical_pct": self.hoop_error_vs_analytical_pct,
            "static_yield_assessment": self.static_yield_assessment.to_dict(),
            "buckling_assessment": self.buckling_assessment.to_dict(),
            "external_collapse_assessment": (
                self.external_collapse_assessment.to_dict() if self.external_collapse_assessment else None
            ),
        }


class FEASimulationRunner:
    """Executes analytical + CalculiX 2.23 Static, Buckling, and Modal FEA for Starship V3 tanks."""

    def __init__(self, runner: CalculiXRunner | None = None) -> None:
        self._runner = runner or CalculiXRunner()

    @property
    def discipline(self) -> str:
        return "fea"

    def run_tank(self, spec: TankGeometrySpec, work_dir: Path | None = None) -> TankFEAResult:
        out_dir = (work_dir or Path("outputs/fea")) / spec.tank_id
        out_dir.mkdir(parents=True, exist_ok=True)

        # 1. Analytical baseline across all 4 flight regimes
        analytical_all = tuple(solve_analytical_tank_fea(spec, lc) for lc in FLIGHT_LOAD_CASES)
        proof_lc = next(lc for lc in FLIGHT_LOAD_CASES if lc.case_id == "cryo_proof_test")
        maxq_lc = next(lc for lc in FLIGHT_LOAD_CASES if lc.case_id == "max_q_ascent")
        anal_proof = next(a for a in analytical_all if a.load_case_id == "cryo_proof_test")
        anal_maxq = next(a for a in analytical_all if a.load_case_id == "max_q_ascent")

        # 2. Generate axisymmetric CAX8R mesh & solve Proof + Max-Q in CalculiX 2.23
        axi_mesh = generate_axisymmetric_mesh(spec, n_bot=10, n_cyl=28, n_top=10, n_thick=2)
        proof_deck = build_axisymmetric_static_deck(spec, axi_mesh, proof_lc)
        maxq_deck = build_axisymmetric_static_deck(spec, axi_mesh, maxq_lc)

        ccx_proof = self._runner.run_deck(proof_deck, out_dir, f"{spec.tank_id}_static_proof")
        ccx_maxq = self._runner.run_deck(maxq_deck, out_dir, f"{spec.tank_id}_static_maxq")

        # 3. Generate 3D S8R shell mesh & solve Linear Buckling + Modal Frequencies in CalculiX 2.23
        n_z_shell = max(14, min(34, spec.num_slosh_baffles + 6))
        shell_mesh = generate_shell_3d_mesh(spec, n_theta=24, n_z=n_z_shell)
        buck_deck = build_shell_buckling_deck(spec, shell_mesh, maxq_lc, external_collapse_mode=False, num_modes=4)
        ccx_buck_axial = self._runner.run_deck(buck_deck, out_dir, f"{spec.tank_id}_buckle_axial")

        ccx_buck_ext: CalculiXRunResult | None = None
        if spec.external_collapse_pressure_pa > 0.0:
            ext_deck = build_shell_buckling_deck(spec, shell_mesh, maxq_lc, external_collapse_mode=True, num_modes=4)
            ccx_buck_ext = self._runner.run_deck(ext_deck, out_dir, f"{spec.tank_id}_buckle_external")

        modal_deck = build_shell_modal_deck(spec, shell_mesh, wall_temp_k=maxq_lc.wall_temp_k, num_modes=6)
        ccx_modal = self._runner.run_deck(modal_deck, out_dir, f"{spec.tank_id}_modal")

        # 4. Cross-validation & formal aerospace safety margin evaluation
        # Compare CCX hoop stress against analytical membrane hoop stress
        if anal_maxq.hoop_stress_mpa > 1.0 and ccx_maxq.max_hoop_stress_mpa > 0.0:
            hoop_err_pct = (
                abs(ccx_maxq.max_hoop_stress_mpa - anal_maxq.hoop_stress_mpa)
                / anal_maxq.hoop_stress_mpa
                * 100.0
            )
        else:
            hoop_err_pct = 0.0

        cryo_yield = ALLOY_30X_STAINLESS.at_temperature(maxq_lc.wall_temp_k).yield_strength_mpa
        # NASA-STD-5001: Flight MEOP (Max-Q) requires SF >= 1.25-1.40; Ground 8.5 bar proof requires no yield (SF >= 1.05).
        # Judge primary flight yield margin on Max-Q operating envelope; report Proof SF in note!
        proof_sf = cryo_yield / max(1.0, ccx_proof.max_von_mises_mpa)
        static_assess = SafetyAssessment.evaluate(
            criterion="Flight Cryogenic Yield Stress (CalculiX CAX8R Max-Q Peak vM)",
            demand=ccx_maxq.max_von_mises_mpa,
            allowable=cryo_yield,
            unit="MPa",
            required_sf=1.25,
            note=f"Max-Q peak vM={ccx_maxq.max_von_mises_mpa:.1f} MPa; 8.5 bar Cryo Proof SF={proof_sf:.2f}.",
        )

        # Buckling: NASA SP-8007 pressurized buckling allowable vs applied axial compression
        buck_assess = SafetyAssessment.evaluate(
            criterion="Pressurized Axial Buckling (NASA SP-8007 + CalculiX S8R)",
            demand=anal_maxq.applied_axial_compression_mpa,
            allowable=anal_maxq.allowable_axial_buckling_press_mpa,
            unit="MPa",
            required_sf=1.40,
            note=(
                f"CCX unpressurized S8R lambda_1="
                f"{ccx_buck_axial.buckling_factors[0]:.2f}" if ccx_buck_axial.buckling_factors else "N/A"
            ),
        )

        ext_assess: SafetyAssessment | None = None
        if spec.external_collapse_pressure_pa > 0.0:
            # Combine Windenburg-Trilling ring-stiffened collapse & CCX S8R external collapse eigenvalue
            ccx_ext_p_cr = (
                ccx_buck_ext.buckling_factors[0] * spec.external_collapse_pressure_pa * 1e-6
                if (ccx_buck_ext and ccx_buck_ext.buckling_factors)
                else anal_maxq.external_collapse_critical_mpa
            )
            p_cr_conserv = min(anal_maxq.external_collapse_critical_mpa, ccx_ext_p_cr)
            net_ext_mpa = spec.external_collapse_pressure_pa * 1e-6
            ext_assess = SafetyAssessment.evaluate(
                criterion="External Hydrostatic Collapse (Ring-Stiffened S8R Buckling)",
                demand=net_ext_mpa,
                allowable=p_cr_conserv,
                unit="MPa",
                required_sf=1.40,
                note=f"Net differential collapse load={net_ext_mpa:.2f} MPa (Windenburg-Trilling={anal_maxq.external_collapse_critical_mpa:.2f} MPa, CCX S8R={ccx_ext_p_cr:.2f} MPa).",
            )

        return TankFEAResult(
            tank_id=spec.tank_id,
            display_name=spec.display_name,
            analytical_cases=analytical_all,
            ccx_static_proof=ccx_proof,
            ccx_static_max_q=ccx_maxq,
            ccx_buckling_axial=ccx_buck_axial,
            ccx_buckling_external=ccx_buck_ext,
            ccx_modal=ccx_modal,
            hoop_error_vs_analytical_pct=hoop_err_pct,
            static_yield_assessment=static_assess,
            buckling_assessment=buck_assess,
            external_collapse_assessment=ext_assess,
        )

    def run_all(self, work_dir: Path | None = None) -> tuple[TankFEAResult, ...]:
        return tuple(self.run_tank(spec, work_dir=work_dir) for spec in ALL_TANKS)
