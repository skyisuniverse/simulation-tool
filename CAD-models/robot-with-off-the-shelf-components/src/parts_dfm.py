"""Standalone DFM verification models for the three core fabrication processes in Forge-H1.

Check:
  - plasma_cheek_6mm_al:    cad model dfm "$ID" --process sheet --material aluminum --thickness 6 --kerf 1.6
  - plasma_gusset_3mm_steel: cad model dfm "$ID" --process sheet --material mild_steel --thickness 3 --kerf 1.6
  - cnc_femur_lug:          cad model dfm "$ID" --process cnc --material aluminum --tools 3,6,10
  - printed_humerus_lug:    cad model dfm "$ID" --process printing --technology fdm --material petg --build-volume 256x256x256 --layer-height 0.2
  - printed_forearm_lug:    cad model dfm "$ID" --process printing --technology fdm --material petg --build-volume 256x256x256 --layer-height 0.2
"""

from __future__ import annotations

from cad import model

from lib.extrusions import tslot_corner_gusset_plate
from lib.plasma_plate import make_plasma_cheek_plate
from lib.specs import HOLE_M6, HOLE_M8, QDD_100, T_ALU, T_STEEL
from lib.tubes import (
    cnc_round_tube_lug,
    cnc_square_tube_lug,
    printed_humerus_top_lug,
    printed_round_tang_lug,
    printed_twin_forearm_lug,
)


@model
def plasma_cheek_6mm_al():
    """6 mm 6061-T6 aluminum plasma-cut double-shear knee parent cheek plate."""
    return make_plasma_cheek_plate(
        joint_r=56.0,
        arm_len=104.0,
        arm_w=50.0,
        bore_d=QDD_100["bore_od"],
        thickness=T_ALU,
        bolt_ring_r=44.5,
        bolt_ring_n=6,
        bolt_ring_d=HOLE_M6,
        arm_holes=[(-13.0, 68.0, HOLE_M8), (13.0, 68.0, HOLE_M8), (-13.0, 90.0, HOLE_M8), (13.0, 90.0, HOLE_M8)],
        material="aluminum",
        label="plasma_cheek_6mm_al",
    )


@model
def plasma_gusset_3mm_steel():
    """3 mm A36 mild steel plasma-cut 4040 T-slot corner gusset plate."""
    return tslot_corner_gusset_plate(
        leg_a=84.0, leg_b=84.0, thickness=T_STEEL, hole_d=HOLE_M8, label="plasma_gusset_3mm_steel"
    )


@model
def cnc_femur_lug():
    """CNC-machined 6061-T6 aluminum lug for 40x40 square CF femur tube."""
    return cnc_square_tube_lug(
        outer_w=50.0,
        outer_d=50.0,
        socket_depth=32.0,
        base_h=38.0,
        tang_w=36.0,
        bolt_d=9.0,
        label="cnc_femur_lug",
    )


@model
def cnc_tibia_lug():
    """CNC-machined 6061-T6 aluminum lug for Ø36 round CF tibia tube."""
    return cnc_round_tube_lug(
        collar_od=46.0,
        tang_w=30.0,
        tang_d=50.0,
        socket_depth=36.0,
        base_h=38.0,
        bolt_d=9.0,
        label="cnc_tibia_lug",
    )


@model
def printed_humerus_lug():
    """FDM 3D-printed PETG-CF lug for Ø28 round CF humerus tube (elbow end)."""
    return printed_round_tang_lug(label="printed_humerus_lug")


@model
def printed_humerus_cap_lug():
    """FDM 3D-printed PETG-CF lug for Ø28 round CF humerus tube (shoulder yaw end)."""
    return printed_humerus_top_lug(label="printed_humerus_cap_lug")


@model
def printed_forearm_lug():
    """FDM 3D-printed PETG-CF dual-bore lug for twin Ø16 round CF forearm tubes."""
    return printed_twin_forearm_lug(tang_w=24.0, block_w=32.0, label="printed_forearm_lug")


if __name__ == "__main__":
    plasma_cheek_6mm_al()
    plasma_gusset_3mm_steel()
    cnc_femur_lug()
    cnc_tibia_lug()
    printed_humerus_lug()
    printed_humerus_cap_lug()
    printed_forearm_lug()
