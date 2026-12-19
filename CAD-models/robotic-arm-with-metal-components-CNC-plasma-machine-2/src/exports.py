"""Standing deliverable exporter for PLASMA-6R-1350.

Run `cad run src/exports.py` whenever you want to write fresh STEP, GLB, and
nested CNC plasma DXF deliverables into STEP/, GLB/, and DXF/.
"""

from pathlib import Path
from cad import model

from cut_sheets import sheet_5mm_01, sheet_8mm_01
from robot_arm import plasma_arm_full, plasma_arm_structure

ROOT = Path(__file__).resolve().parent.parent


def export_all():
    (ROOT / "STEP").mkdir(exist_ok=True)
    (ROOT / "GLB").mkdir(exist_ok=True)
    (ROOT / "DXF").mkdir(exist_ok=True)

    full = plasma_arm_full()
    struct = plasma_arm_structure()
    s8 = sheet_8mm_01()
    s5 = sheet_5mm_01()

    model.export(full, ROOT / "STEP/plasma_arm_full.step", ROOT / "GLB/plasma_arm_full.glb")
    model.export(struct, ROOT / "STEP/plasma_arm_structure.step")
    model.export(s8, ROOT / "DXF/sheet_8mm_01.dxf")
    model.export(s5, ROOT / "DXF/sheet_5mm_01.dxf")


if __name__ == "__main__":
    export_all()
