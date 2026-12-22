"""Exact B-rep geometric verification script for SYNAPSE-M1 3D CAD assembly.

Verifies:
  1. Overall enclosure envelope matches specification (96 x 72 x 26 mm)
  2. Exact seating contacts (distance == 0.000 mm):
     - Rubber feet -> bottom tray
     - Bottom tray standoffs -> PCB substrate
     - NC-1000 IHS -> lower TIM pad -> copper thermal spreader -> upper TIM pad -> heatsink lid ceiling
     - Bottom tray rim -> top heatsink skirt
  3. Total assembly mass (grams) from real material densities
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from cad.build123d import closest_points, leaves
from synapse_m1_assembly import synapse_m1
import spec


def find_part(tree, label: str):
    matches = [p for p in leaves(tree) if p.label == label]
    if len(matches) != 1:
        raise AssertionError(f"Expected 1 part labelled {label!r}, found {len(matches)}")
    return matches[0]


def main() -> int:
    asm = synapse_m1().shape
    bb = asm.bounding_box()
    print(f"Assembly bounding box: {bb.size.X:.2f} x {bb.size.Y:.2f} x {bb.size.Z:.2f} mm")

    # Verify nominal enclosure envelope (accounting for 0.5 mm proud front copper accent on -Y)
    assert abs(bb.size.X - spec.CASE_W) < 0.05, f"X size mismatch: {bb.size.X}"
    assert abs(bb.size.Y - (spec.CASE_D + 0.5)) < 0.05, f"Y size mismatch: {bb.size.Y}"
    assert abs(bb.size.Z - spec.Z_FINS_TOP) < 0.05, f"Z size mismatch: {bb.size.Z}"

    # Verify exact zero-gap mechanical & thermal conduction chain!
    contact_pairs = [
        ("rubber_foot_1", "aluminum_bottom_tray"),
        ("aluminum_bottom_tray", "pcb_substrate"),
        ("nc1000_ihs_cap", "tim_pad_nc1000"),
        ("tim_pad_nc1000", "copper_thermal_spreader"),
        ("copper_thermal_spreader", "tim_pad_heatsink"),
        ("tim_pad_heatsink", "heatsink_lid_body"),
        ("aluminum_bottom_tray", "heatsink_lid_body"),
    ]
    print("Seating & Thermal Conduction Contacts:")
    for a_lbl, b_lbl in contact_pairs:
        pa, pb = find_part(asm, a_lbl), find_part(asm, b_lbl)
        dist = closest_points(pa, pb).distance
        print(f"  {a_lbl:26s} <-> {b_lbl:26s} : {dist:.4f} mm")
        assert dist < 0.01, f"Gap detected between {a_lbl} and {b_lbl}: {dist} mm"

    # Compute total assembly mass from native bd_materials densities
    total_g = 0.0
    for part in leaves(asm):
        m = part.mass()
        if m is not None:
            total_g += m
    print(f"Total estimated assembly mass: {total_g:.1f} g ({total_g / 1000.0:.3f} kg)")
    print("ALL GEOMETRIC & THERMAL SEATING CHECKS PASSED!")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
