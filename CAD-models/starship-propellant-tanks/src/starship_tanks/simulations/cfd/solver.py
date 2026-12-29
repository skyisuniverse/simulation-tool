"""High-level CFD Simulation Orchestrator coordinating Slosh, Outflow/Water-Hammer, and Ullage CFD."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any

from starship_tanks.domain.specs import ALL_TANKS, TankGeometrySpec
from starship_tanks.simulations.cfd.outflow import OutflowCFDResult, solve_outflow_and_water_hammer
from starship_tanks.simulations.cfd.slosh import SloshCFDResult, solve_slosh_cfd
from starship_tanks.simulations.cfd.ullage import UllageCFDResult, solve_ullage_stratification_cfd
from starship_tanks.simulations.contracts import SafetyAssessment


@dataclass(frozen=True)
class TankCFDResult:
    """Complete CFD analysis package for one Starship V3 propellant tank."""

    tank_id: str
    display_name: str
    slosh: SloshCFDResult
    outflow: OutflowCFDResult
    ullage: UllageCFDResult
    cavitation_assessment: SafetyAssessment
    water_hammer_assessment: SafetyAssessment
    slosh_damping_assessment: SafetyAssessment

    def to_dict(self) -> dict[str, Any]:
        return {
            "tank_id": self.tank_id,
            "display_name": self.display_name,
            "slosh": self.slosh.to_dict(),
            "outflow": self.outflow.to_dict(),
            "ullage": self.ullage.to_dict(),
            "cavitation_assessment": self.cavitation_assessment.to_dict(),
            "water_hammer_assessment": self.water_hammer_assessment.to_dict(),
            "slosh_damping_assessment": self.slosh_damping_assessment.to_dict(),
        }


class CFDSimulationRunner:
    """Runs Slosh, Sump Outflow / Water-Hammer, and Ullage Stratification CFD for Starship V3 tanks."""

    @property
    def discipline(self) -> str:
        return "cfd"

    def run_tank(self, spec: TankGeometrySpec, work_dir: Path | None = None) -> TankCFDResult:
        slosh = solve_slosh_cfd(spec, axial_g=2.0, fill_fraction=0.65)
        # Authentic Raptor 3 MECO/SECO ramped thrust tail-off valve closure (1.10 s) mitigates water-hammer
        outflow = solve_outflow_and_water_hammer(spec, axial_g=3.0, valve_closure_s=1.10)
        ullage = solve_ullage_stratification_cfd(spec, inlet_gas_temp_k=380.0)

        # Formal fluid-engineering safety margin assessments
        cav_assess = SafetyAssessment.evaluate(
            criterion="Raptor 3 Turbopump Cavitation Margin (NPSHa / NPSHr)",
            demand=outflow.npshr_raptor3_m,
            allowable=max(0.1, outflow.npsha_m),
            unit="m",
            required_sf=1.50,
            note="Evaluated at 10% EOB residual column under 3.0 g axial acceleration.",
        )

        # High-pressure stainless feedline / manifold surge allowable (2.5 MPa / 25 bar rated transfer piping)
        wh_assess = SafetyAssessment.evaluate(
            criterion="MECO/SECO Feedline Water-Hammer Peak Pressure vs Piping Rating",
            demand=outflow.moc_peak_total_pressure_mpa,
            allowable=2.50,
            unit="MPa",
            required_sf=1.25,
            note=f"1D MOC surge={outflow.moc_peak_surge_mpa:.3f} MPa (ramped Raptor 3 1.10 s shutdown).",
        )

        # Slosh damping ratio target >= 0.015 (1.5% critical damping for GNC flight stability)
        slosh_assess = SafetyAssessment.evaluate(
            criterion="Baffled Slosh Damping Ratio (GNC Flight Control Margin)",
            demand=0.015,
            allowable=slosh.damping_ratio_baffled,
            unit="zeta",
            required_sf=1.00,
            note=f"Baffles cut peak lateral slosh force by {slosh.baffle_force_reduction_pct:.1f}%.",
        )

        return TankCFDResult(
            tank_id=spec.tank_id,
            display_name=spec.display_name,
            slosh=slosh,
            outflow=outflow,
            ullage=ullage,
            cavitation_assessment=cav_assess,
            water_hammer_assessment=wh_assess,
            slosh_damping_assessment=slosh_assess,
        )

    def run_all(self, work_dir: Path | None = None) -> tuple[TankCFDResult, ...]:
        return tuple(self.run_tank(spec, work_dir=work_dir) for spec in ALL_TANKS)
