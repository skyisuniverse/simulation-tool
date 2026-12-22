#!/usr/bin/env python3
"""Automated geometry, mating contact, and mechanical alignment check for LUMA-8P CAD workstation."""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import build123d as bd
from cad.build123d import closest_points, leaves

import params as P
from workstation import luma8p_workstation


def find_part(tree, label: str):
    matches = [p for p in leaves(tree) if p.label == label]
    if len(matches) != 1:
        raise ValueError(f"Expected 1 part labelled {label!r}, found {len(matches)}")
    return matches[0]


def main() -> int:
    doc = luma8p_workstation().shape
    all_parts = leaves(doc)
    bb = doc.bounding_box()
    print(f"Workstation leaf parts: {len(all_parts)}")
    print(f"Overall bounds (mm): X={bb.size.X:.2f}, Y={bb.size.Y:.2f}, Z={bb.size.Z:.2f}")

    # 1. Verify overall envelope (allowing front FC/APC optical barrels & rear SMA projections)
    chassis = find_part(doc, "chassis_unibody")
    cbb = chassis.bounding_box()
    assert abs(cbb.size.X - P.CHASSIS_W) < 0.1, f"Chassis X mismatch: {cbb.size.X}"
    assert abs(cbb.size.Y - (P.CHASSIS_D + 3.0)) < 0.1, f"Chassis Y mismatch: {cbb.size.Y}"
    print(f"[1] Chassis envelope verified: {cbb.size.X:.1f} x {cbb.size.Y:.1f} x {cbb.size.Z:.1f} mm")

    # 2. Verify physical seating / contact (closest_points == 0) of critical stacked interfaces
    contacts = [
        ("chassis_unibody", "foot_ring_1"),
        ("chassis_unibody", "control_pcb_substrate"),
        ("chassis_unibody", "tec_coldplate"),
        ("tec_coldplate", "peltier_tec_40x40"),
        ("peltier_tec_40x40", "ofhc_copper_pedestal"),
        ("ofhc_copper_pedestal", "photonic_interposer_2p5d"),
        ("photonic_interposer_2p5d", "siph_pic_die_16x16"),
        ("siph_pic_die_16x16", "quartz_fau_16ch"),
        ("chassis_unibody", "laser_copper_base"),
    ]
    for a_lbl, b_lbl in contacts:
        d = closest_points(find_part(doc, a_lbl), find_part(doc, b_lbl)).distance
        assert d < 0.05, f"Expected contact between {a_lbl} and {b_lbl}, measured gap {d:.3f} mm"
    print(f"[2] All {len(contacts)} critical structural & thermal stack interfaces verified in contact (gap < 0.05 mm)")

    # 3. Verify positive air clearances where required
    clearances = [
        ("ar_borosilicate_window", "top_bezel_frame", 0.5, "AR glass window air gap prevents mottling"),
        ("control_pcb_substrate", "cw_comb_laser_housing", 8.0, "PCB to CW Comb Laser lateral clearance"),
        ("control_pcb_substrate", "rear_finned_heatsink", 15.0, "PCB to elevated rear heatsink vertical clearance"),
        ("U5_STM32G474", "rear_finned_heatsink", 10.0, "MCU to heatsink clearance"),
        ("J1_24V_IN", "rear_finned_heatsink", 5.0, "24V connector to heatsink clearance"),
    ]
    for a_lbl, b_lbl, min_mm, desc in clearances:
        d = closest_points(find_part(doc, a_lbl), find_part(doc, b_lbl)).distance
        assert d >= min_mm, f"{desc}: measured {d:.2f} mm < {min_mm:.2f} mm"
        print(f"    OK {desc}: {d:.2f} mm (>= {min_mm:.1f} mm)")

    # 4. Verify PCB dimensions match KiCad 160.0 x 110.0 x 1.6 mm exactly
    pcb = find_part(doc, "control_pcb_substrate")
    pbb = pcb.bounding_box()
    assert abs(pbb.size.X - 160.0) < 0.05, pbb.size
    assert abs(pbb.size.Y - 110.0) < 0.05, pbb.size
    assert abs(pbb.size.Z - 1.6) < 0.05, pbb.size
    print(f"[3] Control PCB dimensions verified against KiCad datum: {pbb.size.X:.1f} x {pbb.size.Y:.1f} x {pbb.size.Z:.1f} mm")

    # 5. Verify PIC die dimensions (16.0 x 16.0 mm)
    die = find_part(doc, "siph_pic_die_16x16")
    dbb = die.bounding_box()
    assert abs(dbb.size.X - 16.0) < 0.05 and abs(dbb.size.Y - 16.0) < 0.05, dbb.size
    print(f"[4] SiPh PIC die verified: {dbb.size.X:.1f} x {dbb.size.Y:.1f} x {dbb.size.Z:.1f} mm")

    print("\nALL LUMA-8P CAD CHECKS PASSED!")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
