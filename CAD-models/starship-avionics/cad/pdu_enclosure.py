"""
Starship 48V Smart Power Distribution Unit (B-PDU-LV / S-PDU-LV) Enclosure.

Houses the 140x100 mm starship_pdu_rio 4-layer 2 oz copper KiCad PCB, ideal-diode
OR-ing MOSFETs, 4-channel smart eFuses, copper busbar feedthrough studs with orange
insulator shrouds, and MIL-DTL-38999 switched load & CAN-FD connectors.
"""

from __future__ import annotations

import build123d as bd
from bd_materials import metals
from cad import model
from cad.build123d import materials

import common as C
from fcu_chassis import make_mil38999_connector


def pdu_enclosure_body(label_name: str = "pdu_enclosure") -> bd.Compound:
    L, W, H = C.PDU_LENGTH, C.PDU_WIDTH, C.PDU_HEIGHT
    fl_w, fl_t = C.PDU_FLANGE_W, C.PDU_FLANGE_T

    # 1. Milled Al 6061-T6 chassis + cold-plate mounting flanges
    box_h = H - 8.0
    body = bd.Pos(0, 0, box_h / 2.0) * bd.Box(L, W, box_h)
    flanges = bd.Pos(0, 0, fl_t / 2.0) * bd.Box(L - 18.0, W + 2 * fl_w, fl_t)
    housing = body + flanges

    holes = []
    for sx in (-L / 2.0 + 24.0, 0.0, L / 2.0 - 24.0):
        for sy in (-(W / 2.0 + fl_w / 2.0), W / 2.0 + fl_w / 2.0):
            holes.append(bd.Pos(sx, sy, fl_t / 2.0) * bd.Cylinder(2.25, fl_t + 2.0))
    housing = housing - bd.Compound(children=holes)
    housing.material = materials.anodized("#343a40")
    housing.label = "pdu_housing"

    # 2. Top EMI cover plate with recessed stiffener pad
    lid = bd.Pos(0, 0, box_h + 3.0) * bd.Box(L - 2.0, W - 2.0, 6.0)
    stiff = bd.Pos(0, 0, box_h + 7.0) * bd.Box(L - 36.0, W - 36.0, 2.0)
    cover = lid + stiff
    cover.material = materials.anodized("#495057")
    cover.label = "pdu_cover"

    # 3. High-Current 48V Bus A & Bus B Input Terminal Block (-X face) with orange HV/LV power shrouds
    shrouds = []
    studs = []
    for idx, sy in enumerate((-32.0, -10.0, 12.0, 34.0)):
        shroud = bd.Pos(-L / 2.0 - 9.0, sy, 26.0) * bd.Box(18.0, 16.0, 22.0)
        shrouds.append(shroud)
        # Copper busbar stud starts cleanly at outer face of shroud (-L/2 - 18.0) -> extends outward 12 mm
        stud = bd.Pos(-L / 2.0 - 24.0, sy, 26.0) * bd.Cylinder(4.0, 12.0, rotation=(0, 90, 0))
        studs.append(stud)
    shroud_c = bd.Compound(children=shrouds, label="terminal_shrouds")
    shroud_c.material = materials.connector_housing("#d9531e")
    stud_c = bd.Compound(children=studs, label="copper_busbar_studs")
    stud_c.material = metals.copper()

    # 4. Switched eFuse Output & Dual CAN-FD / Cryo RIO Connectors (+X face)
    c_out1 = bd.Pos(L / 2.0, -34.0, 26.0) * make_mil38999_connector(radius=12.0, length=20.0, color="#6b3228")
    c_out1.label = "j3_efuse_outputs"
    c_can = bd.Pos(L / 2.0, 4.0, 26.0) * make_mil38999_connector(radius=9.5, length=20.0, color="#2d4c6e")
    c_can.label = "j4_dual_canfd"
    c_cryo = bd.Pos(L / 2.0, 36.0, 26.0) * make_mil38999_connector(radius=9.5, length=20.0, color="#2e5945")
    c_cryo.label = "j5_cryo_rtd_pt"

    return bd.Compound(
        children=[housing, cover, shroud_c, stud_c, c_out1, c_can, c_cryo],
        label=label_name,
    )


@model
def pdu_enclosure():
    return pdu_enclosure_body("pdu_enclosure")


if __name__ == "__main__":
    pdu_enclosure()
