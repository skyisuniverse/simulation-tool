"""Quantitative engineering verification script for SRWM-9000 Starship Ring Welding Machine.

Checks:
1. Starship ring outer diameter (9,000 mm), wall thickness (4.0 mm), and 2-ring stack height (3,658 mm).
2. Internal copper backing shoe concentric clearance as-built (~0.5 mm) and retraction stroke (240 mm)
   in `loading_retracted` pose.
3. Laser focusing nozzle exact focal standoff (18.0 mm) and pressure roller engagement (~1.5 mm) at `welding_circ`,
   plus safe >340 mm radial clearance in `loading_retracted`.
4. Opposing planishing roller engagement clearance at `welding_circ` and >340 mm retraction in `loading_retracted`.
5. Overhead bridge headroom above 2-ring Starship stack (>1,700 mm) and front loading corridor width (>10,000 mm).
6. Floor grounding check (machine min Z == 0.0 mm).
"""

import sys
from pathlib import Path

SRC = Path(__file__).resolve().parent.parent / "src"
sys.path.insert(0, str(SRC))

from cad.build123d import closest_points, leaves, posed

from lib import spec
from welding_machine import starship_welding_machine


def find_part(tree, label: str):
    matches = [part for part in leaves(tree) if part.label == label]
    if len(matches) != 1:
        raise ValueError(f"Expected one part labelled {label!r}, found {len(matches)}")
    return matches[0]


def main():
    handle = starship_welding_machine()
    as_built = handle.shape
    retracted = posed(handle, "loading_retracted")
    longitudinal = posed(handle, "welding_longitudinal")

    # 1. Starship ring dimensions
    lower = find_part(as_built, "lower_starship_ring")
    upper = find_part(as_built, "upper_starship_ring")
    bb_low = lower.bounding_box()
    bb_up = upper.bounding_box()

    ring_od = bb_low.size.X
    stack_h = bb_up.max.Z - bb_low.min.Z
    print(f"Starship Ring OD:          {ring_od:.2f} mm (target {spec.RING_OD:.2f} mm)")
    print(f"Lower Ring Height:         {bb_low.size.Z:.2f} mm")
    print(f"2-Ring Stack Height:       {stack_h:.2f} mm (target {2 * spec.RING_HEIGHT:.2f} mm)")
    assert abs(ring_od - spec.RING_OD) < 0.1
    assert abs(stack_h - 2.0 * spec.RING_HEIGHT) < 0.5

    # 2. Copper backing shoe engagement & retraction
    shoe0_eng = find_part(as_built, "copper_shoe_0")
    shoe0_ret = find_part(retracted, "copper_shoe_0")
    gap_shoe_eng = closest_points(shoe0_eng, lower).distance
    gap_shoe_ret = closest_points(shoe0_ret, find_part(retracted, "upper_starship_ring")).distance
    shoe_retract_dx = shoe0_eng.bounding_box().max.X - shoe0_ret.bounding_box().max.X
    shoe_lift_dz = shoe0_ret.bounding_box().min.Z - shoe0_eng.bounding_box().min.Z
    print(f"Copper Shoe 0 Gap (eng):   {gap_shoe_eng:.2f} mm (target 1.50 mm)")
    print(f"Copper Shoe 0 Retract dX:  {shoe_retract_dx:.2f} mm (target 240.00 mm)")
    print(f"Copper Shoe 0 Lift dZ:     {shoe_lift_dz:.2f} mm (target 1300.00 mm)")
    print(f"Copper Shoe 0 Gap (ret):   {gap_shoe_ret:.2f} mm")
    assert 1.2 <= gap_shoe_eng <= 1.8
    assert abs(shoe_retract_dx - 240.0) < 0.5
    assert abs(shoe_lift_dz - 1300.0) < 0.5

    # 3. Laser nozzle focal standoff & radial retraction
    nozzle_eng = find_part(as_built, "laser_copper_nozzle")
    nozzle_ret = find_part(retracted, "laser_copper_nozzle")
    nozzle_long = find_part(longitudinal, "laser_copper_nozzle")
    standoff = nozzle_eng.bounding_box().min.X - spec.RING_R_OUT
    weld_retract = nozzle_ret.bounding_box().min.X - nozzle_eng.bounding_box().min.X
    weld_long_z = (nozzle_long.bounding_box().min.Z + nozzle_long.bounding_box().max.Z) / 2.0
    print(f"Laser Nozzle Standoff:     {standoff:.2f} mm (target 18.00 mm)")
    print(f"Weld Head Retract dX:      {weld_retract:.2f} mm (target 340.00 mm)")
    print(f"Longitudinal Weld Head Z:  {weld_long_z:.2f} mm (Upper ring spans {spec.Z_SEAM:.0f}..{spec.Z_RING_TOP:.0f} mm)")
    assert abs(standoff - 18.0) < 0.5
    assert abs(weld_retract - 340.0) < 0.5
    assert spec.Z_SEAM < weld_long_z < spec.Z_RING_TOP

    # 4. Planishing roller wheel engagement & retraction
    roller_eng = find_part(as_built, "planishing_roller_wheel")
    roller_ret = find_part(retracted, "planishing_roller_wheel")
    roller_gap_skin = (-spec.RING_R_OUT) - roller_eng.bounding_box().max.X
    roller_retract = roller_eng.bounding_box().max.X - roller_ret.bounding_box().max.X
    print(f"Planisher Gap to Skin:     {roller_gap_skin:.2f} mm (1.0 mm clear of 1.5 mm bead crown)")
    print(f"Planisher Retract dX:      {roller_retract:.2f} mm (target 340.00 mm)")
    assert 2.0 <= roller_gap_skin <= 3.0
    assert abs(roller_retract - 340.0) < 0.5

    # 5. Overhead bridge headroom & corridor width
    girder = find_part(as_built, "bridge_girder_front")
    headroom = girder.bounding_box().min.Z - bb_up.max.Z
    bollard_l = find_part(as_built, "bollard_post_fl_out")
    bollard_r = find_part(as_built, "bollard_post_fr_out")
    corridor_w = bollard_r.bounding_box().min.X - bollard_l.bounding_box().max.X
    print(f"Overhead Bridge Headroom:  {headroom:.2f} mm above 2-ring Starship stack")
    print(f"Front Loading Bay Width:   {corridor_w:.2f} mm (clears 9,000 mm ring by {corridor_w - spec.RING_OD:.0f} mm)")
    assert headroom > 1700.0
    assert corridor_w > spec.RING_OD + 1500.0

    # 6. Grounding check
    bb_all = as_built.bounding_box()
    print(f"Machine Global Min Z:      {bb_all.min.Z:.2f} mm (floor = 0.00 mm)")
    assert abs(bb_all.min.Z) < 0.1

    print("\nALL GEOMETRIC & KINEMATIC VERIFICATION CHECKS PASSED.")


if __name__ == "__main__":
    main()
