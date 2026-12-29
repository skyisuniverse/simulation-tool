"""Abstract solver protocols and immutable result contracts shared across FEA, CFD, and Thermal."""

from __future__ import annotations

from dataclasses import asdict, dataclass
from enum import Enum
from pathlib import Path
from typing import Any, Protocol, TypeVar

from starship_tanks.domain.specs import TankGeometrySpec


class MarginStatus(str, Enum):
    PASS = "PASS"
    MARGINAL = "MARGINAL"
    FAIL = "FAIL"


@dataclass(frozen=True)
class SafetyAssessment:
    """Standardized aerospace structural/fluid/thermal safety margin verdict."""

    criterion: str
    demand: float
    allowable: float
    unit: str
    safety_factor: float
    margin_of_safety: float  # MS = (allowable / demand) - 1 = SF - 1
    status: MarginStatus
    note: str = ""

    @classmethod
    def evaluate(
        cls,
        *,
        criterion: str,
        demand: float,
        allowable: float,
        unit: str,
        required_sf: float = 1.4,
        note: str = "",
    ) -> "SafetyAssessment":
        if demand <= 1e-12:
            sf = float("inf")
            ms = float("inf")
            status = MarginStatus.PASS
        else:
            sf = allowable / demand
            ms = sf - 1.0
            if sf >= required_sf:
                status = MarginStatus.PASS
            elif sf >= 1.0:
                status = MarginStatus.MARGINAL
            else:
                status = MarginStatus.FAIL
        return cls(
            criterion=criterion,
            demand=demand,
            allowable=allowable,
            unit=unit,
            safety_factor=sf,
            margin_of_safety=ms,
            status=status,
            note=note,
        )

    def to_dict(self) -> dict[str, Any]:
        d = asdict(self)
        d["status"] = self.status.value
        return d


TResult = TypeVar("TResult", covariant=True)


class TankSimulationSolver(Protocol[TResult]):
    """Decoupled port implemented by every physics solver (FEA, CFD, Thermal)."""

    @property
    def discipline(self) -> str:
        """Short discipline identifier ('fea', 'cfd', 'thermal')."""
        ...

    def run_tank(self, spec: TankGeometrySpec, work_dir: Path | None = None) -> TResult:
        """Execute all applicable physics sub-studies for a single tank specification."""
        ...
