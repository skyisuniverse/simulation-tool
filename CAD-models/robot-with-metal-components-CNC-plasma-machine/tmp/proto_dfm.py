"""Prototype check of plasma-cut tab-and-slot plates against sheet-metal DFM."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

import build123d as bd
from cad import model
from lib import dims, plasma


@model
def proto_joint_pair():
    """Two interlocking 6 mm mild steel plates: side spar + slotted transverse bulkhead."""
    t = dims.T_HEAVY
    # Side spar in XY (local X = Y, local Y = Z): 84 wide x 200 tall
    spar_2d = plasma.polygon_face([(-42, 0), (42, 0), (34, 200), (-34, 200)], fillet_r=8.0)
    cutouts = [
        *plasma.actuator_mount_holes(dims.BORE_HIP, 6, dims.BCD_HIP, dims.HOLE_M8, 0.0, 42.0),
        plasma.truss_triangle((-20, 88), (20, 88), (0, 128), fillet_r=4.0),
        plasma.truss_triangle((-18, 152), (18, 152), (0, 185), fillet_r=3.5),
        # Slot to receive transverse bulkhead tab at local Y = 140
        plasma.slot_face(dims.SLOT_6_L, dims.SLOT_6_W, 0.0, 140.0, angle_deg=0.0),
    ]
    spar_2d = plasma.cut_features(spar_2d, cutouts)
    spar_l = plasma.place_in_yz(plasma.extrude_plate(spar_2d, t, "spar_l", "heavy"), 28.0)
    spar_r = plasma.place_in_yz(plasma.extrude_plate(spar_2d, t, "spar_r", "heavy"), -28.0)

    # Transverse bulkhead in XY (thickness along Z, placed at Z = 140)
    # Inner span between spars: X in [-25, +25], tabs protrude from ±25 to ±31 (flush with outer spar faces)
    bh_2d = plasma.rect_face(50.0, 56.0, 0.0, 0.0, fillet_r=3.0)
    # Add two tabs on +X and -X edges (overlapping inward by 2 mm to union cleanly)
    bh_2d = plasma.add_tabs(bh_2d, [
        (25.0 + (t - 2.0) / 2.0, 0.0, t + 2.0, dims.TAB_6_L, 0.0),
        (-(25.0 + (t - 2.0) / 2.0), 0.0, t + 2.0, dims.TAB_6_L, 0.0),
    ])
    bh_2d = plasma.cut_features(bh_2d, [plasma.circle_face(20.0, 0.0, 0.0)])
    bh = plasma.place_in_xy(plasma.extrude_plate(bh_2d, t, "bulkhead", "heavy"), 140.0)
    return bd.Compound(children=[spar_l, spar_r, bh], label="proto_joint_pair")


if __name__ == "__main__":
    proto_joint_pair()
