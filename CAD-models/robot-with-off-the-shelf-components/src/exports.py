"""Standing deliverables export script for Forge-H1.

Run with `cad run src/exports.py` to regenerate all CNC plasma DXF cut sheets
(and optionally STEP / GLB deliverables).
"""

from __future__ import annotations

from pathlib import Path

from cad import model

from cut_sheets import (
    plasma_sheet_3mm_steel,
    plasma_sheet_6mm_alu,
    plasma_sheet_stand_6mm_steel,
)
from humanoid import forge_h1, forge_h1_on_stand

ROOT = Path(__file__).resolve().parent.parent


def export_all() -> None:
    dxf_dir = ROOT / "DXF"
    dxf_dir.mkdir(parents=True, exist_ok=True)

    model.export(plasma_sheet_3mm_steel(), dxf_dir / "forge_h1_plasma_3mm_a36_steel.dxf")
    model.export(plasma_sheet_6mm_alu(), dxf_dir / "forge_h1_plasma_6mm_6061_alu.dxf")
    model.export(plasma_sheet_stand_6mm_steel(), dxf_dir / "forge_h1_test_stand_6mm_steel.dxf")


if __name__ == "__main__":
    export_all()
