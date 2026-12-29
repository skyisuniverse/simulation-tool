"""Integrated System-Level Multiphysics Orchestrator (FEA + CFD + Thermal -> Flight Margin Matrix)."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any

from starship_tanks.domain import (
    ALL_TANKS,
    STARSHIP_V3_STACK,
    StackMassBudget,
    TankVolumeMetrics,
    compute_stack_budget,
    compute_tank_volume_metrics,
    validate_all_specs,
)
from starship_tanks.simulations.cfd import CFDSimulationRunner, TankCFDResult
from starship_tanks.simulations.contracts import MarginStatus, SafetyAssessment
from starship_tanks.simulations.fea import FEASimulationRunner, TankFEAResult
from starship_tanks.simulations.thermal import TankThermalResult, ThermalSimulationRunner


@dataclass(frozen=True)
class TankMarginRow:
    """Unified multiphysics safety-factor summary row for one Starship V3 propellant tank."""

    tank_id: str
    display_name: str
    assessments: dict[str, SafetyAssessment]
    overall_status: MarginStatus

    def to_dict(self) -> dict[str, Any]:
        return {
            "tank_id": self.tank_id,
            "display_name": self.display_name,
            "overall_status": self.overall_status.value,
            "assessments": {k: v.to_dict() for k, v in self.assessments.items()},
        }


@dataclass(frozen=True)
class SystemMultiphysicsReport:
    """Master system-level engineering package aggregating Geometry, FEA, CFD, and Thermal results."""

    vehicle_name: str
    spec_validation_errors: tuple[str, ...]
    stack_budget: StackMassBudget
    volume_metrics: tuple[TankVolumeMetrics, ...]
    fea_results: tuple[TankFEAResult, ...]
    cfd_results: tuple[TankCFDResult, ...]
    thermal_results: tuple[TankThermalResult, ...]
    margin_matrix: tuple[TankMarginRow, ...]

    def to_dict(self) -> dict[str, Any]:
        from dataclasses import asdict

        return {
            "vehicle_name": self.vehicle_name,
            "spec_validation_errors": list(self.spec_validation_errors),
            "stack_budget": asdict(self.stack_budget),
            "volume_metrics": [asdict(v) for v in self.volume_metrics],
            "fea_results": [r.to_dict() for r in self.fea_results],
            "cfd_results": [r.to_dict() for r in self.cfd_results],
            "thermal_results": [r.to_dict() for r in self.thermal_results],
            "margin_matrix": [m.to_dict() for m in self.margin_matrix],
        }


def _aggregate_status(assessments: dict[str, SafetyAssessment]) -> MarginStatus:
    statuses = [a.status for a in assessments.values()]
    if MarginStatus.FAIL in statuses:
        return MarginStatus.FAIL
    if MarginStatus.MARGINAL in statuses:
        return MarginStatus.MARGINAL
    return MarginStatus.PASS


class MultiphysicsPipeline:
    """Dependency-injected orchestrator combining FEA, CFD, and Thermal simulation runners."""

    def __init__(
        self,
        fea_runner: FEASimulationRunner | None = None,
        cfd_runner: CFDSimulationRunner | None = None,
        thermal_runner: ThermalSimulationRunner | None = None,
    ) -> None:
        self._fea = fea_runner or FEASimulationRunner()
        self._cfd = cfd_runner or CFDSimulationRunner()
        self._thermal = thermal_runner or ThermalSimulationRunner()

    def run_full_suite(self, output_root: Path) -> SystemMultiphysicsReport:
        """Execute domain validation + FEA + CFD + Thermal across all 8 Starship V3 tanks."""
        errors = tuple(validate_all_specs())
        budget = compute_stack_budget()
        volumes = tuple(compute_tank_volume_metrics(t) for t in ALL_TANKS)

        fea_all = self._fea.run_all(work_dir=output_root / "fea")
        cfd_all = self._cfd.run_all(work_dir=output_root / "cfd")
        th_all = self._thermal.run_all(work_dir=output_root / "thermal")

        margin_rows: list[TankMarginRow] = []
        for spec, fea, cfd, th in zip(ALL_TANKS, fea_all, cfd_all, th_all):
            row_map: dict[str, SafetyAssessment] = {
                "fea_static_yield": fea.static_yield_assessment,
                "fea_axial_buckling": fea.buckling_assessment,
                "cfd_cavitation_npsh": cfd.cavitation_assessment,
                "cfd_water_hammer": cfd.water_hammer_assessment,
                "cfd_slosh_damping": cfd.slosh_damping_assessment,
                "thermal_reentry_steel": th.reentry_steel_assessment,
                "thermal_cryo_stress": th.thermal_stress_assessment,
                "thermal_pad_hold": th.boiloff_hold_assessment,
            }
            if fea.external_collapse_assessment is not None:
                row_map["fea_external_collapse"] = fea.external_collapse_assessment

            margin_rows.append(
                TankMarginRow(
                    tank_id=spec.tank_id,
                    display_name=spec.display_name,
                    assessments=row_map,
                    overall_status=_aggregate_status(row_map),
                )
            )

        return SystemMultiphysicsReport(
            vehicle_name=STARSHIP_V3_STACK.name,
            spec_validation_errors=errors,
            stack_budget=budget,
            volume_metrics=volumes,
            fea_results=fea_all,
            cfd_results=cfd_all,
            thermal_results=th_all,
            margin_matrix=tuple(margin_rows),
        )
