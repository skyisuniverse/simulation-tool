"""ISO A2 Engineering Manufacturing Drawing for SLV3-CHS-001 (Al 7075-T6 Chassis).

Projects Top, Front, Right, and Isometric views at ISO 1:2.5 scale directly
from the parametric build123d chassis geometry with zero annotation overlaps.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import build123d as bd  # noqa: F401
from cad.eng_drawing import Sheet, eng_drawing

from chassis_housing import chassis_housing
from lib.spec import (
    ARM_PLUG_BORE,
    ARM_PLUG_Y,
    CHASSIS_H,
    CONN_Z,
    HV_CONN_BORE,
    HV_CONN_Y,
    MOUNT_HOLE_DIA,
    MOUNT_LUG_H,
    MOUNT_X,
    MOUNT_Y,
    PACK_L,
    PACK_W,
    PCB_MOUNT_WORLD,
    TLM_CONN_BORE,
    TLM_CONN_Y,
)


@eng_drawing(out="../../drawings/slv3_chassis_drawing.pdf")
def chassis_drawing():
    part = chassis_housing().shape
    sheet = Sheet(
        "A2",
        scale=0.38,  # Generous annotation margins across all 4 views
        title="STARLINK V3 BATTERY CHASSIS",
        part_number="SLV3-CHS-001",
        material="AL 7075-T651",
        revision="A",
        author="STARLINK V3 EPS ENG",
        projection="THIRD ANGLE",
        general_tolerance="ISO 2768-m",
        revisions=[("A", "2026-12-21", "INITIAL FLIGHT RELEASE")],
        notes=[
            "BREAK ALL SHARP EDGES 0.3 MM MAX.",
            "Z=0 THERMAL BASEPLATE FLATNESS <= 0.05 MM.",
            "CHEM-FILM MIL-DTL-5541 TYPE II CLASS 3 MATING FACES.",
            "HARD ANODIZE EXTERIOR PER MIL-A-8625 TYPE III.",
            "ALL M4 LID HOLES: M4x0.7-6H DEPTH 12 MM (24 PLCS).",
        ],
    )

    top, front, right, iso = sheet.three_views(part, gap=56.0, iso=True)

    # --- TOP VIEW: Overall 480 x 460, body 416, M6 lug pitches 140 / 410 / 438, hole callouts ---
    top.overall()
    # Inner lug X pitch (140 mm) and outer lug X pitch (410 mm) stacked cleanly above TOP
    top.dim((MOUNT_X[1], MOUNT_Y[1], 0.0), (MOUNT_X[2], MOUNT_Y[1], 0.0))
    top.dim((MOUNT_X[0], MOUNT_Y[1], 0.0), (MOUNT_X[3], MOUNT_Y[1], 0.0))
    # Main body width (416 mm) and M6 lug Y pitch (438 mm) stacked cleanly to the RIGHT of TOP
    top.dim((PACK_L / 2.0, -PACK_W / 2.0, CHASSIS_H), (PACK_L / 2.0, PACK_W / 2.0, CHASSIS_H), offset=12.0)
    top.dim((MOUNT_X[3], MOUNT_Y[0], 0.0), (MOUNT_X[3], MOUNT_Y[1], 0.0), offset=38.0)
    # 8 x M6 spacecraft mounting holes (bottom-right lug pointing into clear lower-right space)
    top.hole(
        (MOUNT_X[3], MOUNT_Y[0], MOUNT_LUG_H),
        MOUNT_HOLE_DIA,
        thru=True,
        count=8,
        angle=-25,
        label="MOUNT LUGS",
    )
    # 6 x M3 BMS PCB standoff tapped holes (top-right standoff pointing clear into upper-right space)
    top.hole(
        (PCB_MOUNT_WORLD[5][0], PCB_MOUNT_WORLD[5][1], 24.0),
        2.5,
        depth=10.0,
        thread="M3x0.5-6H",
        count=6,
        angle=25,
        label="BMS PCB",
    )

    # --- FRONT VIEW (-Y side): Overall 88 mm height & 10 mm mounting lug flange height (both on LEFT) ---
    front.dim((-PACK_L / 2.0, -PACK_W / 2.0, 0.0), (-PACK_L / 2.0, -PACK_W / 2.0, CHASSIS_H), offset=-24.0)
    front.dim((MOUNT_X[0] - 16.0, MOUNT_Y[0], 0.0), (MOUNT_X[0] - 16.0, MOUNT_Y[0], MOUNT_LUG_H), offset=-18.0)

    # --- RIGHT VIEW (+X bulkhead connector face): 48 mm Z height + 3 connector bore callouts ---
    right.dim((PACK_L / 2.0, TLM_CONN_Y, 0.0), (PACK_L / 2.0, TLM_CONN_Y, CONN_Z), offset=62.0)
    right.hole(
        (PACK_L / 2.0, HV_CONN_Y, CONN_Z),
        HV_CONN_BORE,
        thru=True,
        angle=135,
        label="HV",
    )
    right.hole(
        (PACK_L / 2.0, ARM_PLUG_Y, CONN_Z),
        ARM_PLUG_BORE,
        thru=True,
        angle=120,
        label="ARM",
    )
    right.hole(
        (PACK_L / 2.0, TLM_CONN_Y, CONN_Z),
        TLM_CONN_BORE,
        thru=True,
        angle=45,
        label="TLM",
    )

    return sheet


if __name__ == "__main__":
    chassis_drawing()
