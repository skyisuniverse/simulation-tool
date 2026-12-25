"""Verification check script for Vesper-1 Personal LEO Spacecraft geometry & clearances."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

import build123d as bd
from cad.build123d import closest_points, leaves, overlap_volume, posed

from assembly import vesper1_spacecraft
from lib.spec import CAPSULE_MAX_R, NOSE_TIP_Z, OMS_EXIT_Z


def find_part(tree, label):
    matches = [part for part in leaves(tree) if part.label == label]
    if len(matches) != 1:
        raise ValueError(f"Expected one part labelled {label!r}, found {len(matches)}")
    return matches[0]


def main():
    handle = vesper1_spacecraft()
    tree = handle.shape
    bb = tree.bounding_box()
    print(f"As-built (launch_pad) bbox: X=[{bb.min.X:.1f}, {bb.max.X:.1f}], "
          f"Y=[{bb.min.Y:.1f}, {bb.max.Y:.1f}], Z=[{bb.min.Z:.1f}, {bb.max.Z:.1f}]")
    assert abs(bb.max.Z - NOSE_TIP_Z) < 5.0, f"Nose tip Z mismatch: {bb.max.Z}"
    assert abs(bb.min.Z - OMS_EXIT_Z) < 2.0, f"OMS nozzle Z mismatch: {bb.min.Z}"

    # Verify heat shield to SM thermal bulkhead clearance in launch_pad
    hs = find_part(tree, "pica_ablative_shield")
    sm_bulkhead = find_part(tree, "sm_mli_thermal_bulkhead")
    sm_trunk = find_part(tree, "sm_composite_trunk")
    d_hs_bulk = closest_points(hs, sm_bulkhead).distance
    d_hs_trunk = closest_points(hs, sm_trunk).distance
    print(f"Heat shield -> SM MLI bulkhead clearance: {d_hs_bulk:.2f} mm")
    print(f"Heat shield -> SM trunk skirt clearance : {d_hs_trunk:.2f} mm")
    assert d_hs_bulk > 50.0, f"Heat shield too close to SM bulkhead: {d_hs_bulk}"
    assert d_hs_trunk > 5.0, f"Heat shield interferes with SM trunk: {d_hs_trunk}"

    # Verify cupola clearance inside closed nose cone
    cupola = find_part(tree, "panoramic_cupola_dome")
    nc_shroud = find_part(tree, "nose_cone_tps_shroud")
    d_cup_nc = closest_points(cupola, nc_shroud).distance
    print(f"Cupola dome -> Closed nose cone clearance: {d_cup_nc:.2f} mm")
    assert d_cup_nc > 40.0, f"Cupola too close to nose cone: {d_cup_nc}"

    # Check orbit_cruise deployed solar wingspan!
    orbit_tree = posed(handle, "orbit_cruise")
    obb = orbit_tree.bounding_box()
    wingspan = obb.max.X - obb.min.X
    print(f"orbit_cruise wingspan (X): {wingspan:.1f} mm ({wingspan/1000:.2f} m)")
    assert wingspan > 7000.0, f"Expected >7.0 m deployed wingspan, got {wingspan}"

    # Check touchdown pose: footpads below Z=0 heat shield apex!
    td_tree = posed(handle, "touchdown")
    hs_td = find_part(td_tree, "pica_ablative_shield")
    pads = [p for p in leaves(td_tree) if p.label == "leg_crush_footpad"]
    assert len(pads) == 4, f"Expected 4 landing footpads, found {len(pads)}"
    pad_min_zs = [p.bounding_box().min.Z for p in pads]
    pad_max_rs = [max(abs(p.bounding_box().min.X), abs(p.bounding_box().max.X),
                      abs(p.bounding_box().min.Y), abs(p.bounding_box().max.Y)) for p in pads]
    hs_min_z = hs_td.bounding_box().min.Z
    ground_clearance = hs_min_z - max(pad_min_zs)
    print(f"touchdown heat shield min Z: {hs_min_z:.1f} mm; footpad min Zs: {[round(z, 1) for z in pad_min_zs]}")
    print(f"touchdown ground clearance below heat shield: {ground_clearance:.1f} mm; stance R: {max(pad_max_rs):.1f} mm")
    assert ground_clearance > 100.0, f"Insufficient heat shield ground clearance: {ground_clearance}"

    print("ALL GEOMETRIC & POSE CHECKS PASSED!")


if __name__ == "__main__":
    main()
