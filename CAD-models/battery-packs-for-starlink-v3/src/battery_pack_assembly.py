"""Starlink V3 Orbital Satellite EPS Battery Pack — Root 3D CAD Assembly.

Assembles all subsystems of the SLV3-BAT-100V-3K6 (28S8P, 100.8 V, 3.63 kWh BOL):
- CNC Al 7075-T6 structural chassis & cold-plate housing
- Dual thermally conductive dielectric Sil-Pads
- Dual Al 6061-T6 interstitial PPR cell carriers
- 224 x Molicel INR21700-P45B cells (Bay A: S1..S14, Bay B: S15..S28)
- Top-side G10 carrier, PEEK spacers, 30 copper busbars & sense flex strips
- HV Power Switching Stage (100A fuse, Kilovac contactor, Kelvin shunt, precharge)
- MIL-DTL-38999 HV/Telemetry connectors, red Safe-and-Arm plug, rupture-disc vent
- SLV3-BMS-100V BMS Controller PCB Assembly
- Ribbed Al 6061-T6 EMI/micrometeoroid top lid + 24 x M4 titanium fasteners

Includes an `explode` glTF animation clip baked into exported GLB files for
interactive viewing and Blender Cycles exploded renders.
"""

import build123d as bd
from cad import model
from cad.build123d import animation

from bms_pcb_assembly import bms_pcb_assembly
from busbar_interconnect import busbar_interconnect
from cell_21700 import cell_21700
from cell_carrier import cell_carrier, thermal_sil_pad
from chassis_housing import chassis_housing
from hv_power_stage import hv_power_stage
from lib.spec import (
    BAY_A_Y_MID,
    BAY_B_Y_MID,
    CARRIER_X_MID,
    CHASSIS_H,
    Z_CELL_BOT,
    Z_FLOOR_TOP,
    cell_centers,
)
from top_lid import lid_fasteners, top_lid


def _build_pack(with_animation=True):
    chassis = chassis_housing().shape
    carrier_proto = cell_carrier().shape
    pad_proto = thermal_sil_pad().shape
    cell_proto = cell_21700().shape
    busbars = busbar_interconnect().shape
    hv_stage = hv_power_stage().shape
    bms = bms_pcb_assembly().shape
    lid = bd.Pos(0.0, 0.0, CHASSIS_H) * top_lid().shape
    lid.label = "top_lid"
    bolts = bd.Pos(0.0, 0.0, CHASSIS_H) * lid_fasteners().shape
    bolts.label = "lid_fasteners"

    # Place dual Sil-Pads (Z = 6.0..7.5)
    pad_a = bd.Pos(CARRIER_X_MID, BAY_A_Y_MID, Z_FLOOR_TOP) * pad_proto
    pad_a.label = "sil_pad_bay_a"
    pad_b = bd.Pos(CARRIER_X_MID, BAY_B_Y_MID, Z_FLOOR_TOP) * pad_proto
    pad_b.label = "sil_pad_bay_b"
    sil_pads = bd.Compound(children=[pad_a, pad_b], label="thermal_sil_pads")

    # Place dual Al 6061-T6 cell carriers (Z = 7.5..73.5)
    car_a = bd.Pos(CARRIER_X_MID, BAY_A_Y_MID, Z_CELL_BOT) * carrier_proto
    car_a.label = "cell_carrier_bay_a"
    car_b = bd.Pos(CARRIER_X_MID, BAY_B_Y_MID, Z_CELL_BOT) * carrier_proto
    car_b.label = "cell_carrier_bay_b"
    carriers = bd.Compound(children=[car_a, car_b], label="cell_carriers")

    # Place all 224 Molicel INR21700-P45B cells (Z = 7.5..77.7)
    cells_a = []
    cells_b = []
    for bay_idx, row_idx, col_idx, series_num, cx, cy in cell_centers():
        c = bd.Pos(cx, cy, Z_CELL_BOT) * cell_proto
        c.label = f"cell_s{series_num:02d}_p{col_idx + 1}"
        if bay_idx == 0:
            cells_a.append(c)
        else:
            cells_b.append(c)
    cell_stack = bd.Compound(
        children=[
            bd.Compound(children=cells_a, label="cells_bay_a_s01_s14"),
            bd.Compound(children=cells_b, label="cells_bay_b_s15_s28"),
        ],
        label="cell_stack_28s8p",
    )

    asm = bd.Compound(
        children=[
            chassis,
            sil_pads,
            carriers,
            cell_stack,
            busbars,
            hv_stage,
            bms,
            lid,
            bolts,
        ],
        label="starlink_v3_battery_pack",
    )

    if with_animation:
        # Bake vertical exploded-view showcase animation into exported GLBs
        exp = animation(asm, "explode", duration=4.0)
        exp.translation("lid_fasteners", by=(0, 0, 290), start=0.2, end=3.5)
        exp.translation("top_lid", by=(0, 0, 240), start=0.3, end=3.5)
        exp.translation("busbar_interconnect", by=(0, 0, 155), start=0.5, end=3.5)
        exp.translation("bms_pcb_assembly", by=(0, 0, 125), start=0.6, end=3.5)
        exp.translation("cell_stack_28s8p", by=(0, 0, 85), start=0.8, end=3.5)
        exp.translation("cell_carriers", by=(0, 0, 35), start=1.0, end=3.5)

    return asm


@model
def starlink_v3_battery_pack():
    """Complete assembled Starlink V3 100V 3.63 kWh orbital battery pack module."""
    return _build_pack(with_animation=True)


@model
def starlink_v3_battery_pack_open():
    """Open-lid cutaway inspection view showing internal 28S8P cells, busbars, HV stage & BMS."""
    full = _build_pack(with_animation=False)
    open_children = [c for c in full.children if c.label not in ("top_lid", "lid_fasteners")]
    return bd.Compound(children=open_children, label="starlink_v3_battery_pack_open")


if __name__ == "__main__":
    starlink_v3_battery_pack()
    starlink_v3_battery_pack_open()
