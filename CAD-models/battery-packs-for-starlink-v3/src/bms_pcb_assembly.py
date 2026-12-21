"""SLV3-BMS-100V Battery Management System PCB 3D Assembly.

Dimensions (96 x 160 x 1.6 mm), 6 x M3 mounting holes, HV/LV galvanic isolation
corridor, and major IC/connector footprints match pcb/slv3_bms.kicad_pcb 1:1.
"""

import build123d as bd
from bd_materials import metals
from cad import model
from cad.build123d import materials

from lib.spec import (
    PCB_L,
    PCB_MOUNT_HOLE_DIA,
    PCB_MOUNT_WORLD,
    PCB_T,
    PCB_W,
    PCB_X_MID,
    PCB_X_MIN,
    PCB_Y_MID,
    PCB_Y_MIN,
    PCB_Z_BOT,
    PCB_Z_TOP,
)


def _pcb_pos(lx, ly):
    """Map KiCad PCB coordinates (0..96 in X, 0..160 in Y, Y down) to CAD world XY."""
    return PCB_X_MIN + lx, PCB_Y_MIN + (PCB_W - ly)


def _make_bms_pcb():
    parts = []

    # 1. 96 x 160 x 1.6 mm aerospace matte-green FR4/Tg170 PCB substrate
    with bd.BuildPart() as bp:
        with bd.BuildSketch(bd.Plane.XY.offset(PCB_Z_BOT)):
            with bd.Locations((PCB_X_MID, PCB_Y_MID)):
                bd.RectangleRounded(PCB_L, PCB_W, 3.0)
            with bd.Locations(*PCB_MOUNT_WORLD):
                bd.Circle(PCB_MOUNT_HOLE_DIA / 2.0, mode=bd.Mode.SUBTRACT)
        bd.extrude(amount=PCB_T)
    board = bp.part
    board.label = "bms_pcb_substrate"
    board.material = materials.soldermask("green", finish="matte")
    parts.append(board)

    # 2. Segmented white silkscreen HV/LV isolation barrier markers (in open gaps ONLY -> zero overlap)
    for idx, (lx0, lx1) in enumerate(((10.0, 12.5), (36.0, 42.5), (53.0, 54.5), (65.5, 74.5)), start=1):
        wx, wy = _pcb_pos((lx0 + lx1) / 2.0, 76.0)
        seg = bd.Pos(wx, wy, PCB_Z_TOP) * bd.Box(
            lx1 - lx0, 2.0, 0.08,
            align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
        )
        seg.label = f"hv_lv_iso_mark_{idx}"
        seg.material = materials.silkscreen("white")
        parts.append(seg)

    # 3. 6 x M3 titanium PCB mounting screws seated cleanly onto top of PCB
    screw_proto = bd.Cylinder(2.75, 2.5, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    screw_proto.material = metals.titanium()
    for idx, (mx, my) in enumerate(PCB_MOUNT_WORLD, start=1):
        sc = bd.Pos(mx, my, PCB_Z_TOP) * screw_proto
        sc.label = f"bms_m3_screw_{idx}"
        parts.append(sc)

    ic_mat = materials.mold_compound()
    conn_mat = materials.connector_housing("black")
    hdr_mat = materials.connector_housing("white")

    def add_box(label, lx, ly, dx, dy, dz, mat):
        wx, wy = _pcb_pos(lx, ly)
        box = bd.Pos(wx, wy, PCB_Z_TOP) * bd.Box(
            dx, dy, dz,
            align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
        )
        box.label = label
        box.material = mat
        parts.append(box)

    # --- HV DOMAIN (KiCad Y = 8..68 -> World Y = 112..172) ---
    # J1 & J2 clear of mounting screws at (6, 6) and (6, 80) by >= 8 mm!
    add_box("J1_sense_lower_14s", 11.0, 25.0, 7.5, 24.0, 8.5, hdr_mat)
    add_box("J2_sense_upper_14s", 11.0, 56.0, 7.5, 24.0, 8.5, hdr_mat)
    add_box("J3_shunt_kelvin", 84.0, 54.0, 7.5, 14.0, 8.5, hdr_mat)
    add_box("U1_afe_lower_14s", 36.0, 25.0, 10.0, 10.0, 1.8, ic_mat)
    add_box("U2_afe_upper_14s", 36.0, 56.0, 10.0, 10.0, 1.8, ic_mat)
    add_box("T1_isospi_xfmr", 62.0, 41.0, 12.0, 10.0, 6.2, ic_mat)
    for idx in range(4):
        add_box(f"R_bal_bank_{idx + 1}", 62.0, 14.0 + idx * 5.0, 6.4, 3.2, 1.2, ic_mat)

    # --- GALVANIC ISOLATION BOUNDARY (KiCad Y = 76 mm) ---
    add_box("U5_iso_dcdc_28v_5v", 24.0, 76.0, 20.0, 12.0, 10.5, materials.anodized("#2c3540", substrate=metals.aluminum()))
    add_box("U8_contactor_drv", 48.0, 76.0, 7.5, 9.5, 2.5, ic_mat)
    add_box("U9_precharge_drv", 60.0, 76.0, 7.5, 9.5, 2.5, ic_mat)
    add_box("U4_iso_shunt_amp", 80.0, 76.0, 8.0, 10.0, 2.6, ic_mat)

    # --- LV TELEMETRY & SUPERVISOR DOMAIN (KiCad Y = 88..150 -> World Y = 30..92) ---
    add_box("U6_ldo_3v3", 22.0, 104.0, 7.0, 6.5, 2.4, ic_mat)
    add_box("U3_supervisor_mcu", 46.0, 114.0, 10.0, 10.0, 1.8, ic_mat)
    add_box("U7_isospi_transceiver", 68.0, 100.0, 7.0, 7.0, 1.6, ic_mat)
    add_box("U11_can_fd_pri", 76.0, 124.0, 8.0, 10.0, 2.5, ic_mat)
    add_box("U12_can_fd_red", 76.0, 142.0, 8.0, 10.0, 2.5, ic_mat)
    add_box("J5_hv_ctrl_hdr", 34.0, 148.0, 22.0, 7.5, 8.5, conn_mat)
    add_box("J6_tlm_can_hdr", 86.0, 134.0, 7.5, 26.0, 8.5, conn_mat)

    return bd.Compound(children=parts, label="bms_pcb_assembly")


@model
def bms_pcb_assembly():
    return _make_bms_pcb()


if __name__ == "__main__":
    bms_pcb_assembly()
