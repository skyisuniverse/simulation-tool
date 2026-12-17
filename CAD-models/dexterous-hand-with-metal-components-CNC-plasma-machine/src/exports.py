"""Standing deliverables exporter for PLASMA-HAND H5.

Writes:
  - STEP/plasma_hand_h5.step        : AP242 full 149-part metal assembly
  - GLB/plasma_hand_h5.glb          : Interactive 3D glTF with motion & explode clips
  - DXF/sheet_20mm_aluminum.dxf     : Nested 2.0 mm 6061-T6 Al CNC plasma sheet
  - DXF/sheet_15mm_stainless.dxf    : Nested 1.5 mm 304 SS CNC plasma sheet
  - DXF/sheet_12mm_bronze.dxf       : Nested 1.2 mm C510 Bronze CNC plasma sheet
"""

from pathlib import Path
from cad import model

from cut_sheets import (
    sheet_12mm_bronze,
    sheet_15mm_stainless,
    sheet_20mm_aluminum,
)
from hand import plasma_hand_h5

ROOT = Path(__file__).resolve().parent.parent

if __name__ == "__main__":
    model.export(
        plasma_hand_h5(),
        ROOT / "STEP/plasma_hand_h5.step",
        ROOT / "GLB/plasma_hand_h5.glb",
    )
    model.export(sheet_20mm_aluminum(), ROOT / "DXF/sheet_20mm_aluminum.dxf")
    model.export(sheet_15mm_stainless(), ROOT / "DXF/sheet_15mm_stainless.dxf")
    model.export(sheet_12mm_bronze(), ROOT / "DXF/sheet_12mm_bronze.dxf")
    print("All PLASMA-HAND H5 deliverables exported successfully.")
