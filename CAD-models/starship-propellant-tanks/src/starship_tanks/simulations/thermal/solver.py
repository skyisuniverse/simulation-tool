"""High-level Thermal Simulation Orchestrator coordinating Boil-Off, Reentry TPS, and CalculiX Chilldown."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any

from starship_tanks.domain.materials import ALLOY_30X_STAINLESS
from starship_tanks.domain.specs import ALL_TANKS, TankGeometrySpec
from starship_tanks.simulations.contracts import SafetyAssessment
from starship_tanks.simulations.fea.ccx_runner import CalculiXRunner
from starship_tanks.simulations.thermal.boiloff import BoilOffThermalResult, solve_cryo_boiloff
from starship_tanks.simulations.thermal.chilldown import (
    ChilldownThermalResult,
    solve_chilldown_thermal_structural,
)
from starship_tanks.simulations.thermal.reentry import ReentryThermalResult, solve_reentry_heating


@dataclass(frozen=True)
class TankThermalResult:
    """Complete Thermal & Cryogenic verification package for one Starship V3 propellant tank."""

    tank_id: str
    display_name: str
    boiloff: BoilOffThermalResult
    reentry: ReentryThermalResult
    chilldown: ChilldownThermalResult
    reentry_steel_assessment: SafetyAssessment
    thermal_stress_assessment: SafetyAssessment
    boiloff_hold_assessment: SafetyAssessment

    def to_dict(self) -> dict[str, Any]:
        return {
            "tank_id": self.tank_id,
            "display_name": self.display_name,
            "boiloff": self.boiloff.to_dict(),
            "reentry": self.reentry.to_dict(),
            "chilldown": self.chilldown.to_dict(),
            "reentry_steel_assessment": self.reentry_steel_assessment.to_dict(),
            "thermal_stress_assessment": self.thermal_stress_assessment.to_dict(),
            "boiloff_hold_assessment": self.boiloff_hold_assessment.to_dict(),
        }


class ThermalSimulationRunner:
    """Runs Pad/Orbit Boil-Off, Multi-Layer Reentry FVM, and CalculiX Chilldown Thermal-Structural."""

    def __init__(self, ccx_runner: CalculiXRunner | None = None) -> None:
        self._ccx = ccx_runner or CalculiXRunner()

    @property
    def discipline(self) -> str:
        return "thermal"

    def run_tank(self, spec: TankGeometrySpec, work_dir: Path | None = None) -> TankThermalResult:
        boiloff = solve_cryo_boiloff(spec)
        reentry = solve_reentry_heating(spec)
        chilldown = solve_chilldown_thermal_structural(spec, work_dir=work_dir, runner=self._ccx)

        reentry_assess = SafetyAssessment.evaluate(
            criterion="Peak 30X Stainless Wall Temperature During Atmospheric Entry",
            demand=reentry.peak_steel_wall_temp_k,
            allowable=reentry.steel_allowable_temp_k,
            unit="K",
            required_sf=1.20,
            note=f"Outer surface peaked at {reentry.peak_outer_surface_temp_k:.0f} K ({reentry.flight_regime}).",
        )

        cryo_yield = ALLOY_30X_STAINLESS.at_temperature(chilldown.inner_fluid_temp_k).yield_strength_mpa
        th_stress_assess = SafetyAssessment.evaluate(
            criterion="Cryogenic Chilldown Thermal Stress (CalculiX CAX8)",
            demand=max(0.1, chilldown.ccx_thermal_von_mises_mpa),
            allowable=cryo_yield,
            unit="MPa",
            required_sf=1.50,
            note=f"Radial cryo contraction = {chilldown.ccx_radial_shrinkage_mm:.2f} mm.",
        )

        # Pad subcooling hold time target >= 30 min prior to T-0 launch window scrub
        boil_assess = SafetyAssessment.evaluate(
            criterion="Launch Pad Subcooling Hold Window (to 1-bar NBP)",
            demand=30.0,
            allowable=boiloff.pad_subcooling_hold_min,
            unit="min",
            required_sf=1.00,
            note=f"Pad boil-off={boiloff.pad_boiloff_pct_per_hr:.2f}%/hr; LEO MLI={boiloff.orbit_mli_boiloff_pct_per_day:.2f}%/day.",
        )

        return TankThermalResult(
            tank_id=spec.tank_id,
            display_name=spec.display_name,
            boiloff=boiloff,
            reentry=reentry,
            chilldown=chilldown,
            reentry_steel_assessment=reentry_assess,
            thermal_stress_assessment=th_stress_assess,
            boiloff_hold_assessment=boil_assess,
        )

    def run_all(self, work_dir: Path | None = None) -> tuple[TankThermalResult, ...]:
        return tuple(self.run_tank(spec, work_dir=work_dir) for spec in ALL_TANKS)
