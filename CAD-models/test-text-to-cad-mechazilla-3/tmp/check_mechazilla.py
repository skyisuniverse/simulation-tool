"""Exact geometric verification script for Mechazilla (Latest Generation / Pad B).

Run via: cad run tmp/check_mechazilla.py
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

import build123d as bd
from cad.build123d import closest_points, leaves, posed

import spec as S
from mechazilla import mechazilla


def find_part(tree, label):
    matches = [part for part in leaves(tree) if part.label == label]
    if len(matches) != 1:
        raise ValueError(f"Expected one part labelled {label!r}, found {len(matches)}")
    return matches[0]


def main():
    handle = mechazilla()
    tree = handle.shape
    bb = tree.bounding_box()
    print(f"Overall bounds: X=[{bb.min.X:.1f}, {bb.max.X:.1f}], Y=[{bb.min.Y:.1f}, {bb.max.Y:.1f}], Z=[{bb.min.Z:.1f}, {bb.max.Z:.1f}] mm")
    print(f"Total height (with lightning spire): {bb.size.Z / 1000.0:.2f} m")

    # 1. Exact seating checks (closest_points == 0)
    col_fp = find_part(tree, "tower_column_front_port")
    bp_fp = find_part(tree, "column_baseplate_front_port")
    gap_col = closest_points(col_fp, bp_fp).distance
    print(f"Tower column -> baseplate seating gap: {gap_col:.4f} mm")
    assert gap_col < 1e-2, f"Tower column floating by {gap_col} mm"

    leg_tf = find_part(tree, "olm_leg_foot_tower_port")
    pier_t = find_part(tree, "trench_pier_tower_side")
    gap_olm = closest_points(leg_tf, pier_t).distance
    print(f"OLM-B footpad -> concrete trench pier seating gap: {gap_olm:.4f} mm")
    assert gap_olm < 1e-2, f"OLM leg foot floating by {gap_olm} mm"

    # 2. Catch corridor width when chopsticks closed (as built / ship_stacking)
    pad_p = find_part(tree, "chopstick_port_catch_cushion_pad")
    pad_s = find_part(tree, "chopstick_starboard_catch_cushion_pad")
    closed_gap_y = pad_p.bounding_box().min.Y - pad_s.bounding_box().max.Y
    print(f"Closed chopstick inner cushion gap: {closed_gap_y:.1f} mm (Starship OD = {S.BOOSTER_OD:.1f} mm)")
    assert S.BOOSTER_OD + 150.0 <= closed_gap_y <= S.BOOSTER_OD + 600.0, f"Unexpected closed gap: {closed_gap_y}"

    # 3. Trolley alignment over OLM centerline (X = 23000 mm)
    tr_p = find_part(tree, "catch_trolley_port_catch_pin_pad")
    tr_s = find_part(tree, "catch_trolley_starboard_catch_pin_pad")
    tr_cx = 0.5 * (tr_p.bounding_box().min.X + tr_p.bounding_box().max.X)
    print(f"As-built catch trolley X center: {tr_cx:.1f} mm (OLM center = {S.OLM_X:.1f} mm)")
    assert abs(tr_cx - S.OLM_X) < 1.0, f"Trolley misaligned with OLM: {tr_cx} vs {S.OLM_X}"

    # Verify catch pin pad spans Booster/Starship pin radius (R = 4800..5300 mm)
    pin_pad_ymin = tr_p.bounding_box().min.Y
    pin_pad_ymax = tr_p.bounding_box().max.Y
    print(f"Port trolley catch-pin pad Y range: [{pin_pad_ymin:.1f}, {pin_pad_ymax:.1f}] mm (booster pin ~4800..5300)")
    assert pin_pad_ymin <= 4800.0 and pin_pad_ymax >= 5300.0

    # 4. SQD capture hood connected position (as built -> touches Starship aft skin at X=18500, Y=0)
    hood = find_part(tree, "sqd_capture_hood")
    hood_bb = hood.bounding_box()
    print(f"Connected SQD capture hood bounds: X=[{hood_bb.min.X:.1f}, {hood_bb.max.X:.1f}], Y=[{hood_bb.min.Y:.1f}, {hood_bb.max.Y:.1f}], Z=[{hood_bb.min.Z:.1f}, {hood_bb.max.Z:.1f}]")
    # Hood front rim center should lie right near (18500, 0, 86800)
    assert abs(hood_bb.max.X - S.SQD_TARGET_X) < 1200.0

    # 5. Posed checks: catch_ready (+28 deg spread) & carriage passing SQD height (Z_upper = 86 m)
    ready_tree = posed(handle, "catch_ready")
    pad_p_open = find_part(ready_tree, "chopstick_port_catch_cushion_pad")
    pad_s_open = find_part(ready_tree, "chopstick_starboard_catch_cushion_pad")
    open_dist = closest_points(pad_p_open, pad_s_open).distance
    print(f"Catch-ready (+28 deg) minimum cushion-to-cushion clearance: {open_dist:.1f} mm")
    assert open_dist > 14000.0, f"Catch-ready opening too narrow: {open_dist}"

    # Check carriage passing right across SQD elevation (carriage_lift = -25200 -> Z_upper = 86800 mm!)
    pass_tree = posed(handle, {
        "carriage_lift": -25200.0,
        "chopstick_spread": 28.0,
        "sqd_swing": -130.0,
    })
    carr_front = find_part(pass_tree, "carriage_upper_bridge_front")
    sqd_br = find_part(pass_tree, "sqd_cantilever_bracket")
    sqd_tr = find_part(pass_tree, "sqd_boom_truss")
    arm_st = find_part(pass_tree, "chopstick_starboard_truss_girder")

    d_carr_sqd_br = closest_points(carr_front, sqd_br).distance
    d_carr_sqd_tr = closest_points(carr_front, sqd_tr).distance
    d_arm_sqd_tr = closest_points(arm_st, sqd_tr).distance
    print(f"Mid-pass clearance (carriage Z=86.8 m, SQD retracted -130 deg):")
    print(f"  Carriage <-> SQD mount bracket:   {d_carr_sqd_br:.1f} mm")
    print(f"  Carriage <-> Retracted SQD boom:  {d_carr_sqd_tr:.1f} mm")
    print(f"  Stbd Chopstick <-> Retracted SQD: {d_arm_sqd_tr:.1f} mm")
    assert d_carr_sqd_br > 2000.0
    assert d_carr_sqd_tr > 2000.0
    assert d_arm_sqd_tr > 2000.0

    print("ALL GEOMETRIC CHECKS PASSED!")


if __name__ == "__main__":
    main()
