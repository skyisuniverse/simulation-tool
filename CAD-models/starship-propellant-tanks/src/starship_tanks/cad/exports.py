"""Standing deliverable exporter for STEP and GLB files of all Starship V3 propellant tank models."""

from __future__ import annotations

from pathlib import Path

from cad import model

from starship_tanks.cad.booster_tanks import (
    booster_ch4_transfer_tube,
    booster_lox_header,
    booster_main_ch4,
    booster_main_lox,
    booster_tank_stack,
    booster_tank_stack_cutaway,
)
from starship_tanks.cad.full_stack import (
    starship_v3_propellant_system,
    starship_v3_propellant_system_cutaway,
)
from starship_tanks.cad.ship_tanks import (
    ship_ch4_header,
    ship_lox_header,
    ship_main_ch4,
    ship_main_lox,
    ship_tank_stack,
    ship_tank_stack_cutaway,
)

ROOT = Path(__file__).resolve().parents[3]


def export_all_deliverables(out_root: Path | None = None) -> None:
    """Export STEP and GLB CAD deliverables for all 8 tanks and stage/full-stack assemblies."""
    base = out_root or ROOT
    step_dir = base / "STEP"
    glb_dir = base / "GLB"
    step_dir.mkdir(parents=True, exist_ok=True)
    glb_dir.mkdir(parents=True, exist_ok=True)

    models = [
        booster_main_lox,
        booster_main_ch4,
        booster_ch4_transfer_tube,
        booster_lox_header,
        booster_tank_stack,
        booster_tank_stack_cutaway,
        ship_main_lox,
        ship_main_ch4,
        ship_lox_header,
        ship_ch4_header,
        ship_tank_stack,
        ship_tank_stack_cutaway,
        starship_v3_propellant_system,
        starship_v3_propellant_system_cutaway,
    ]
    for m in models:
        handle = m()
        name = handle.name
        model.export(handle, step_dir / f"{name}.step", glb_dir / f"{name}.glb")


if __name__ == "__main__":
    export_all_deliverables()
