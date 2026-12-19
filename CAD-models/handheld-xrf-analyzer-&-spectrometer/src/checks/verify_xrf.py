"""Comprehensive geometric, optical, mating, mass, and kinematic verification script.

Run with:
    PYTHONPATH=src cad run src/checks/verify_xrf.py
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import build123d as bd
from cad import model
from cad.build123d import closest_points, leaves, posed

from lib.spec import BATTERY_SLIDE_DIR, SAMPLE_SPOT
from xrf_analyzer import handheld_xrf_analyzer


def find_part(tree, label: str):
    matches = [part for part in leaves(tree) if part.label == label]
    if len(matches) != 1:
        raise ValueError(f"Expected 1 part labelled {label!r}, found {len(matches)}")
    return matches[0]


def main():
    handle = handheld_xrf_analyzer()
    tree = handle.shape
    parts = list(leaves(tree, paths=True))
    print(f"Total leaf parts: {len(parts)}")

    # 1. Envelope checks
    bb = tree.bounding_box()
    print(
        f"Envelope (X x Y x Z): {bb.size.X:.2f} x {bb.size.Y:.2f} x {bb.size.Z:.2f} mm "
        f"(min=({bb.min.X:.2f}, {bb.min.Y:.2f}, {bb.min.Z:.2f}), "
        f"max=({bb.max.X:.2f}, {bb.max.Y:.2f}, {bb.max.Z:.2f}))"
    )
    assert abs(bb.min.Z) < 0.05, f"Model does not rest on Z=0: {bb.min.Z}"
    assert 224.0 <= bb.size.X <= 233.0, f"Length X out of spec: {bb.size.X}"
    assert 91.5 <= bb.size.Y <= 94.5, f"Width Y out of spec: {bb.size.Y}"
    assert 268.0 <= bb.size.Z <= 271.5, f"Height Z out of spec: {bb.size.Z}"

    # 2. Validity & positive signed volume for every leaf solid
    inverted = []
    invalid = []
    for path, part in parts:
        if not part.is_valid:
            invalid.append("/".join(path))
        for s in part.solids():
            if s.volume <= 0.0:
                inverted.append(("/".join(path), s.volume))
    assert not invalid, f"Invalid B-rep parts: {invalid}"
    assert not inverted, f"Inverted / non-positive solids: {inverted}"
    print("B-rep validity & positive signed volume: PASS (all parts sound)")

    # 3. Key mechanical mating & clearance measurements
    wear_plate = find_part(tree, "nose_wear_plate")
    h_left = find_part(tree, "housing_left")
    h_right = find_part(tree, "housing_right")
    bat_housing = find_part(tree, "battery_housing")
    cover_glass = find_part(tree, "display_cover_glass")
    lcd_panel = find_part(tree, "display_lcd_panel")
    hs_left = find_part(tree, "heatsink_left")
    bench = find_part(tree, "optical_bench_alu")

    d_nose_l = closest_points(wear_plate, h_left).distance
    d_nose_r = closest_points(wear_plate, h_right).distance
    d_bat_seam = closest_points(bat_housing, h_left).distance
    d_glass_air = closest_points(cover_glass, lcd_panel).distance
    d_hs_bench = closest_points(hs_left, bench).distance

    print(f"Contact nose_wear_plate <-> housing_left:   {d_nose_l:.3f} mm")
    print(f"Contact nose_wear_plate <-> housing_right:  {d_nose_r:.3f} mm")
    print(f"Reveal gap battery_housing <-> housing:     {d_bat_seam:.3f} mm")
    print(f"Air gap display_cover_glass <-> lcd_panel:  {d_glass_air:.3f} mm")
    print(f"Thermal interface heatsink <-> opt_bench:   {d_hs_bench:.3f} mm")

    assert d_nose_l < 0.05 and d_nose_r < 0.05, "Nose wear plate does not seat on housing"
    assert 0.2 <= d_bat_seam <= 0.6, f"Unexpected battery reveal seam: {d_bat_seam}"
    assert 0.8 <= d_glass_air <= 1.5, f"Unexpected glass-to-LCD air gap: {d_glass_air}"
    assert 0.05 <= d_hs_bench <= 0.5, f"Unexpected thermal pad gap: {d_hs_bench}"

    # 4. ED-XRF Optical Axis Alignment Verification (measured from cylindrical faces)
    col = find_part(tree, "tungsten_collimator")
    sdd = find_part(tree, "sdd_detector_snout")
    col_cyl = [f for f in col.faces() if f.geom_type == bd.GeomType.CYLINDER][0]
    sdd_cyl = [f for f in sdd.faces() if f.geom_type == bd.GeomType.CYLINDER][0]
    col_axis = col_cyl.axis_of_rotation
    sdd_axis = sdd_cyl.axis_of_rotation

    spot = bd.Vector(*SAMPLE_SPOT)
    col_ray_err = (spot - col_axis.position).cross(col_axis.direction).length
    sdd_ray_err = (spot - sdd_axis.position).cross(sdd_axis.direction).length
    included_angle = col_axis.direction.get_angle(sdd_axis.direction)
    if included_angle > 90.0:
        included_angle = 180.0 - included_angle
    print(
        f"Optical alignment to SAMPLE_SPOT: collimator err={col_ray_err:.4f} mm, "
        f"SDD err={sdd_ray_err:.4f} mm, included angle={included_angle:.2f} deg"
    )
    assert col_ray_err < 0.05, f"Collimator misaligned with SAMPLE_SPOT: {col_ray_err}"
    assert sdd_ray_err < 0.05, f"SDD snout misaligned with SAMPLE_SPOT: {sdd_ray_err}"
    assert abs(included_angle - 45.0) < 0.2, f"Unexpected tube-SDD angle: {included_angle}"

    # 5. Articulated Mechanism Pose Verification
    meas_tree = posed(handle, "measuring_alloy")
    swap_tree = posed(handle, "battery_swap")

    shutter_closed = find_part(tree, "ical_reference_target")
    shutter_open = find_part(meas_tree, "ical_reference_target")
    c_closed = shutter_closed.center(bd.CenterOf.MASS)
    c_open = shutter_open.center(bd.CenterOf.MASS)
    shutter_shift = (c_open - c_closed).length
    print(f"iCAL shutter target displacement (standby -> measuring): {shutter_shift:.2f} mm")
    assert shutter_shift > 10.0, f"iCAL shutter did not clear measurement aperture: {shutter_shift}"

    trig_rest = find_part(tree, "trigger_blade").center(bd.CenterOf.MASS)
    trig_pulled = find_part(meas_tree, "trigger_blade").center(bd.CenterOf.MASS)
    trig_dx = trig_pulled.X - trig_rest.X
    print(f"Trigger blade X pull (standby -> measuring): {trig_dx:.2f} mm")
    assert trig_dx < -2.0, f"Trigger did not pull rearward into grip: {trig_dx}"

    bat_in = find_part(tree, "battery_housing").center(bd.CenterOf.MASS)
    bat_out = find_part(swap_tree, "battery_housing").center(bd.CenterOf.MASS)
    bat_vec = bat_out - bat_in
    slide_dir = bd.Vector(*BATTERY_SLIDE_DIR)
    bat_proj = bat_vec.dot(slide_dir)
    bat_perp = (bat_vec - slide_dir * bat_proj).length
    print(f"Battery slide travel: {bat_proj:.2f} mm (off-axis err: {bat_perp:.4f} mm)")
    assert abs(bat_proj - 65.0) < 0.1 and bat_perp < 0.05, "Battery slide trajectory mismatch"

    # 6. Material Mass Summary from server inspection
    info = model.inspect(handle, "handheld_xrf_analyzer")
    total_mass = info["mass"]
    unweighed = info["unweighed"]
    print(f"Computed assembly mass: {total_mass:.3f} kg (target ~1.5-1.64 kg)")
    assert not unweighed, f"Parts missing material assignment: {unweighed}"
    assert 1.3 <= total_mass <= 1.8, f"Assembly mass out of realistic handheld XRF range: {total_mass}"

    print("\nALL GEOMETRIC, OPTICAL, MATING, MASS, AND KINEMATIC CHECKS PASSED!")


if __name__ == "__main__":
    main()
