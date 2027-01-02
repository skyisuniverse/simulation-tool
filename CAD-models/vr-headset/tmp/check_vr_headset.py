"""Quantitative verification script for Nova XR VR headset geometry and kinematics."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from cad.build123d import leaves, posed
from vr_headset import vr_headset


def find_part(tree, label: str):
    matches = [p for p in leaves(tree) if p.label == label]
    if len(matches) != 1:
        raise ValueError(f"Expected 1 part labelled {label!r}, found {len(matches)}")
    return matches[0]


def ipd_distance(tree) -> float:
    l_lens = find_part(tree, "pancake_eyepiece_lens_left")
    r_lens = find_part(tree, "pancake_eyepiece_lens_right")
    return l_lens.bounding_box().center().X - r_lens.bounding_box().center().X


def cradle_rear_y(tree) -> float:
    pad = find_part(tree, "occipital_cushion_pad")
    return pad.bounding_box().center().Y


def cradle_center_z(tree) -> float:
    pad = find_part(tree, "occipital_cushion_pad")
    return pad.bounding_box().center().Z


def main():
    handle = vr_headset()
    nom = posed(handle, "nominal")
    narrow = posed(handle, "narrow_ipd_58mm")
    wide = posed(handle, "wide_ipd_72mm")
    compact = posed(handle, "compact_fit")
    large = posed(handle, "large_fit")
    donning = posed(handle, "donning_open")

    ipd_nom = ipd_distance(nom)
    ipd_narrow = ipd_distance(narrow)
    ipd_wide = ipd_distance(wide)

    y_compact = cradle_rear_y(compact)
    y_nom = cradle_rear_y(nom)
    y_large = cradle_rear_y(large)
    travel = y_large - y_compact

    z_nom = cradle_center_z(nom)
    z_donning = cradle_center_z(donning)
    lift_z = z_donning - z_nom

    # Check every solid has strictly positive signed volume (zero inside-out solids)
    inverted = []
    for p in leaves(nom):
        for s in p.solids():
            if s.volume <= 0.0:
                inverted.append((p.label, s.volume))

    print(f"IPD nominal: {ipd_nom:.2f} mm (target 64.00)")
    print(f"IPD narrow:  {ipd_narrow:.2f} mm (target 58.00)")
    print(f"IPD wide:    {ipd_wide:.2f} mm (target 72.00)")
    print(f"Rear strap cradle Y: compact={y_compact:.2f}, nominal={y_nom:.2f}, large={y_large:.2f} -> travel={travel:.2f} mm (target 35.00)")
    print(f"Donning open lift: Z nominal={z_nom:.2f} -> donning_open={z_donning:.2f} (delta +{lift_z:.2f} mm upward)")
    print(f"Inverted solids: {len(inverted)}")

    assert abs(ipd_nom - 64.0) < 0.05, ipd_nom
    assert abs(ipd_narrow - 58.0) < 0.05, ipd_narrow
    assert abs(ipd_wide - 72.0) < 0.05, ipd_wide
    assert abs(travel - 35.0) < 0.05, travel
    assert lift_z > 55.0, f"Expected strap to lift upward in donning_open, got {lift_z}"
    assert not inverted, f"Found inverted solids: {inverted}"
    print("ALL QUANTITATIVE GEOMETRY & KINEMATIC ASSERTIONS PASSED!")


if __name__ == "__main__":
    main()
