# /// script
# dependencies = ["cad[build123d]"]
# ///
"""Quantitative verification of PLASMA-6R-1350 geometry, clearances, reach, and DXF cut sheets."""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

import build123d as bd
import ezdxf
from ezdxf import bbox as dxf_bbox
from cad.build123d import closest_points, leaves, posed
from cad.engine.export.dxf import validate_dxf_file

from robot_arm import plasma_arm_full, plasma_arm_structure


def find_part(tree, label):
    matches = [part for part in leaves(tree) if part.label == label]
    if len(matches) != 1:
        raise ValueError(f"Expected one part labelled {label!r}, found {len(matches)}")
    return matches[0]


def verify_dxf(path, expected_w, expected_h, min_hole_d):
    findings = list(validate_dxf_file(path))
    errors = [f for f in findings if getattr(f, "severity", None) == "error"]
    assert not errors, f"{path}: DXF validation errors: {errors}"

    doc = ezdxf.readfile(path)
    assert doc.header.get("$INSUNITS") == 4, f"{path}: expected mm ($INSUNITS=4)"
    msp = doc.modelspace()
    ext = dxf_bbox.extents(msp)
    assert abs(ext.size.x - expected_w) < 1.0, f"{path}: X extent {ext.size.x} != {expected_w}"
    assert abs(ext.size.y - expected_h) < 1.0, f"{path}: Y extent {ext.size.y} != {expected_h}"

    cut_entities = list(msp.query('*[layer=="CUT"]'))
    ref_entities = list(msp.query('*[layer=="REF"]'))
    circles = list(msp.query('CIRCLE[layer=="CUT"]'))
    diams = sorted(round(c.dxf.radius * 2.0, 2) for c in circles)
    assert len(cut_entities) > 50, f"{path}: unexpectedly few CUT entities ({len(cut_entities)})"
    assert len(ref_entities) >= 4, f"{path}: missing REF border"
    assert diams[0] >= min_hole_d - 0.05, f"{path}: hole {diams[0]} mm < {min_hole_d} mm"
    print(
        f"DXF OK {path}: {ext.size.x:.1f}x{ext.size.y:.1f} mm, "
        f"{len(cut_entities)} CUT entities, {len(circles)} circles, "
        f"min hole={diams[0]:.2f} mm, max hole={diams[-1]:.2f} mm"
    )


def verify_arm():
    full_handle = plasma_arm_full()
    struct_handle = plasma_arm_structure()
    full_tree = full_handle.shape
    struct_tree = struct_handle.shape

    struct_parts = leaves(struct_tree)
    full_parts = leaves(full_tree)
    print(f"Parts: {len(struct_parts)} plasma-cut steel plates | {len(full_parts)} total parts in full arm")
    assert len(struct_parts) == 57, f"Expected 57 structural plates, got {len(struct_parts)}"

    # 1. Ground seating check (anchor plate sits on Z = 0)
    anchor = find_part(full_tree, "base_anchor_plate")
    assert abs(anchor.bounding_box().min.Z) < 1e-4, f"Anchor Z min = {anchor.bounding_box().min.Z}"

    # 2. Structural seating / contact checks (distance == 0, nothing floats)
    base_top = find_part(full_tree, "base_top_ring")
    slew_in = find_part(full_tree, "j1_slew_inner_ring")
    slew_out = find_part(full_tree, "j1_slew_outer_gear_ring")
    turret_floor = find_part(full_tree, "turret_floor_plate")
    assert closest_points(base_top, slew_in).distance < 1e-3, "J1 slew inner floats above base!"
    assert closest_points(slew_out, turret_floor).distance < 1e-3, "Turret floor floats above J1 slew!"

    # 3. Link-to-link side clevis clearances (exact B-rep minimum distances)
    t_cheek_r = find_part(full_tree, "turret_cheek_right")
    l2_cheek_r = find_part(full_tree, "lower_arm_cheek_right")
    l3_cheek_r = find_part(full_tree, "forearm_cheek_right")
    yoke_r = find_part(full_tree, "wrist_yoke_cheek_right")
    l5_skin_t = find_part(full_tree, "wrist_pitch_skin_top")

    g_j2 = closest_points(t_cheek_r, l2_cheek_r).distance
    g_j3 = closest_points(l2_cheek_r, l3_cheek_r).distance
    g_j5 = closest_points(yoke_r, l5_skin_t).distance
    print(f"Clevis clearances: J2={g_j2:.2f} mm, J3={g_j3:.2f} mm, J5={g_j5:.2f} mm")
    assert g_j2 >= 7.5, f"J2 clearance too tight: {g_j2}"
    assert g_j3 >= 7.5, f"J3 clearance too tight: {g_j3}"
    assert g_j5 >= 4.5, f"J5 clearance too tight: {g_j5}"

    # 4. Verify CNC vertical torch alignment & reach in working poses
    for pose_name in ("cnc_cut_center", "cnc_cut_far", "cnc_cut_left"):
        ptree = posed(full_handle, pose_name)
        nozzle = find_part(ptree, "torch_copper_nozzle")
        barrel = find_part(ptree, "torch_barrel")
        vec = (nozzle.bounding_box().center() - barrel.bounding_box().center()).normalized()
        angle_from_down = vec.get_angle(bd.Vector(0, 0, -1))
        tip_z = nozzle.bounding_box().min.Z
        tip_r = math.hypot(nozzle.bounding_box().center().X, nozzle.bounding_box().center().Y)
        print(
            f"Pose {pose_name:15s}: torch angle from -Z = {angle_from_down:.2f} deg, "
            f"radial reach = {tip_r:.1f} mm, tip Z = {tip_z:.1f} mm"
        )
        assert angle_from_down < 0.25, f"{pose_name}: torch not vertical ({angle_from_down} deg)"

    # 5. Measure max horizontal reach (J2=+90, J3=-90, J5=0 -> straight horizontal along +X)
    stretched = posed(full_handle, {"j2_shoulder": 90.0, "j3_elbow": -90.0, "j5_pitch": 0.0})
    nozzle_max = find_part(stretched, "torch_copper_nozzle")
    max_reach_x = nozzle_max.bounding_box().max.X
    print(f"Maximum horizontal reach to plasma torch tip: {max_reach_x:.1f} mm (envelope diam {2*max_reach_x:.0f} mm)")
    assert max_reach_x > 1400.0, f"Expected > 1400 mm reach, got {max_reach_x}"

    # 6. Verify planted-fault test: shifting a part to create overlap MUST be caught!
    bad_dist = closest_points(t_cheek_r, bd.Pos(0, 10.0, 0) * l2_cheek_r).distance
    assert bad_dist == 0.0, "Planted-fault sanity check failed!"
    print("ALL GEOMETRY, CLEARANCE, REACH, AND PLANTED-FAULT CHECKS PASSED!")


if __name__ == "__main__":
    verify_dxf("tmp/sheet_8mm_01.dxf", 2440.0, 1220.0, 9.0)
    verify_dxf("tmp/sheet_5mm_01.dxf", 1220.0, 1220.0, 5.5)
    verify_arm()
