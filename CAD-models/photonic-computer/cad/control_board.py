"""3D Mechanical model of the 160x110 mm LUMA-8P Electro-Optic Control PCB (matched 1:1 to pcb/luma8p_ctrl.kicad_pcb)."""

from __future__ import annotations

import build123d as bd
from bd_materials import metals
from cad import model
from cad.build123d import materials

import params as P


def _kicad_to_world(kx: float, ky: float) -> tuple[float, float]:
    """Map KiCad board coordinates (kx: 0..160, ky: 0..110 y-down) to workstation world (X, Y)."""
    wx = P.PCB_CENTER_X - P.PCB_W / 2.0 + kx
    wy = P.PCB_CENTER_Y + P.PCB_D / 2.0 - ky
    return wx, wy


@model
def control_pcb_assembly():
    """160x110 mm matte-black ENIG mixed-signal control board with major ICs, inductors & headers at exact KiCad coordinates."""
    parts = []

    # 1. 160 x 110 x 1.6 mm FR-4 substrate with 2.0 mm corner chamfers & 4x M3 mounting holes
    pcb = bd.Pos(P.PCB_CENTER_X, P.PCB_CENTER_Y, P.Z_PCB_BOT + P.PCB_T / 2.0) * bd.Box(P.PCB_W, P.PCB_D, P.PCB_T)
    pcb = pcb.chamfer(2.0, None, pcb.edges().filter_by(bd.Axis.Z))
    hole_cuts = [
        bd.Pos(hx, hy, P.Z_PCB_BOT + P.PCB_T / 2.0) * bd.Cylinder(1.65, P.PCB_T + 1.0)
        for hx, hy in P.PCB_HOLES_WORLD
    ]
    pcb = pcb - hole_cuts
    pcb.material = materials.soldermask_matte_black()
    pcb.color = "#1b242c"
    pcb.label = "control_pcb_substrate"
    parts.append(pcb)

    # 4x M3 stainless mounting screws seated on PCB top
    for i, (hx, hy) in enumerate(P.PCB_HOLES_WORLD, start=1):
        scr = bd.Pos(hx, hy, P.Z_PCB_TOP + 1.1) * bd.Cylinder(2.6, 2.2)
        scr.material = metals.stainless()
        scr.color = "#8b95a2"
        scr.label = f"pcb_m3_screw_{i}"
        parts.append(scr)

    # 2. Key ICs placed at exact KiCad PCB coordinates (from pcb/scripts/build_board.py!)
    # Format: (label, kx, ky, w, d, h, kind)
    ic_specs = [
        ("U5_STM32G474", 64.0, 44.0, 9.0, 9.0, 1.6, "ic"),
        ("U6_DAC80508", 78.0, 74.0, 6.2, 5.2, 1.2, "ic"),
        ("U7_REF5025", 96.0, 68.0, 5.0, 6.0, 1.5, "ic"),
        ("U8_OPA4380", 114.0, 76.0, 5.0, 9.0, 1.6, "ic"),
        ("U9_MCP3204", 140.0, 76.0, 5.0, 9.0, 1.6, "ic"),
        ("U1_TPS54560B", 132.0, 34.0, 5.0, 6.0, 1.6, "ic"),
        ("U2_LMR14030", 106.0, 34.0, 5.0, 6.0, 1.6, "ic"),
        ("U3_ADM7150_DIG", 92.0, 22.0, 5.0, 6.0, 1.5, "ic"),
        ("U4_ADM7150_ANA", 128.0, 58.0, 5.0, 6.0, 1.5, "ic"),
        ("U10_DRV8871_TEC", 32.0, 78.0, 5.0, 6.0, 1.6, "ic"),
        ("L1_15uH", 146.0, 35.0, 7.2, 7.2, 5.0, "inductor"),
        ("L2_4u7H", 112.0, 46.0, 5.2, 5.2, 3.2, "inductor"),
        ("Y1_16MHz", 50.0, 42.0, 2.5, 3.2, 0.9, "metal"),
    ]
    for label, kx, ky, w, d, h, kind in ic_specs:
        wx, wy = _kicad_to_world(kx, ky)
        box = bd.Pos(wx, wy, P.Z_PCB_TOP + h / 2.0) * bd.Box(w, d, h)
        if kind == "ic":
            box.material = materials.mold_compound()
            box.color = "#262a31"
        elif kind == "inductor":
            box.material = materials.mold_compound()
            box.color = "#3b424d"
        else:
            box.material = metals.stainless()
            box.color = "#c5ccd4"
        box.label = label
        parts.append(box)

    # 3. Connectors at exact KiCad coordinates (all heights <= 11 mm -> Z <= 30.6 mm, > 7 mm clear below heatsink!)
    conn_specs = [
        ("J1_24V_IN", 132.0, 10.0, 10.2, 8.2, 10.5, "conn_green"),
        ("J2_USB_C", 78.0, 4.5, 9.0, 7.4, 3.4, "metal"),
        ("J3_SWD_UART", 52.0, 14.0, 15.2, 2.6, 8.5, "conn_black"),
        ("J4_OLED_I2C", 132.0, 99.0, 10.2, 2.6, 7.0, "conn_white"),
        ("J5_PIC_MEZZ_20P", 80.0, 97.0, 25.4, 5.2, 8.5, "conn_gold"),
        ("J6_TEC_OUT", 30.0, 99.0, 7.0, 7.0, 9.5, "conn_green"),
        ("J7_NTC_10K", 46.0, 99.0, 5.2, 2.6, 7.0, "conn_white"),
        ("J8_LID_INTERLOCK", 10.0, 76.0, 2.6, 5.2, 7.0, "conn_white"),
        ("J9_LASER_CTRL", 10.0, 50.0, 2.6, 15.2, 7.0, "conn_white"),
        ("J10_FANS_60MM", 26.0, 10.0, 10.2, 2.6, 8.5, "conn_white"),
    ]
    for label, kx, ky, w, d, h, style in conn_specs:
        wx, wy = _kicad_to_world(kx, ky)
        c = bd.Pos(wx, wy, P.Z_PCB_TOP + h / 2.0) * bd.Box(w, d, h)
        if style == "metal":
            c.material = metals.stainless()
            c.color = "#c8d0d8"
        elif style == "conn_green":
            c.material = materials.connector_housing("green")
            c.color = "#237a47"
        elif style == "conn_gold":
            c.material = materials.connector_housing("black")
            c.color = "#1f242c"
        elif style == "conn_white":
            c.material = materials.connector_housing("white")
            c.color = "#e5e7eb"
        else:
            c.material = materials.connector_housing("black")
            c.color = "#20242b"
        c.label = label
        parts.append(c)

    # 4. Gold ENIG trace accents representing the 8 parallel MZI DAC channels (U6 -> J5)
    for ch in range(8):
        kx = 74.5 + ch * 1.5
        wx, wy = _kicad_to_world(kx, 86.0)
        tr = bd.Pos(wx, wy, P.Z_PCB_TOP + 0.08) * bd.Box(0.45, 16.0, 0.16)
        tr.material = materials.enig()
        tr.color = "#d4af37"
        tr.label = f"pcb_mzi_trace_{ch}"
        parts.append(tr)

    return bd.Compound(children=parts, label="control_pcb_assembly")


if __name__ == "__main__":
    control_pcb_assembly()
