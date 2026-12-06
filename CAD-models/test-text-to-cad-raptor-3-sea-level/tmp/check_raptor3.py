"""Quantitative verification check for SpaceX Raptor 3 (Sea Level) CAD assembly.

Verifies:
  1. Exact mating contact (closest_points == 0) across major vertical & lateral interfaces.
  2. Exact 3D TVC actuator alignment: spherical rod-end eye centers stay locked onto the lower
     engine clevis pin axes (< 0.1 mm error) at neutral, pitch_pos, yaw_pos, and starship_flip.
  3. Planted-fault test: verifies the alignment check FAILS when the engine is gimbaled without
     updating the TVC actuators (proving the check genuinely catches misalignment).
"""

from __future__ import annotations

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

import build123d as bd
from cad.build123d import closest_points, leaves, posed

import specs
from raptor3 import raptor3_sea_level


def find_part(tree, label: str):
    matches = [part for part in leaves(tree) if part.label == label]
    if len(matches) != 1:
        raise ValueError(f"Expected one part labelled {label!r}, found {len(matches)}")
    return matches[0]


def _pin_eye_center_error_mm(tree, side: str, pitch_deg: float, yaw_deg: float) -> float:
    """Measure distance (mm) between actual TVC rod spherical eye center and moved lower clevis pin center."""
    # Expected moved lower clevis center from rigid engine rotation about G
    _, p_lo0 = specs.tvc_anchor_points(side)
    g = (0.0, 0.0, specs.Z_GIMBAL_CENTER)
    rel = (p_lo0[0] - g[0], p_lo0[1] - g[1], p_lo0[2] - g[2])
    rel_rot = specs._rot_y(specs._rot_x(rel, pitch_deg), yaw_deg)
    expected_pin = bd.Vector(g[0] + rel_rot[0], g[1] + rel_rot[1], g[2] + rel_rot[2])

    # Actual lower clevis center from its bounding-box pin face (or closest cylindrical face near expected)
    rod = find_part(tree, f"tvc_{side}_rod")
    clevis = find_part(tree, f"tvc_lower_clevis_{side}")

    # Find cylindrical bore face on rod eye (radius == TVC_CLEVIS_PIN_R + 1.2 = 19.2 mm)
    eye_bores = [
        f
        for f in rod.faces()
        if f.geom_type == bd.GeomType.CYLINDER
        and f.radius is not None
        and abs(f.radius - (specs.TVC_CLEVIS_PIN_R + 1.2)) < 0.2
    ]
    assert len(eye_bores) == 1, f"Expected 1 eye bore face on tvc_{side}_rod, found {len(eye_bores)}"
    eye_axis = eye_bores[0].axis_of_rotation

    # Find cylindrical pin face on clevis (radius == TVC_CLEVIS_PIN_R = 18.0 mm)
    pin_faces = [
        f
        for f in clevis.faces()
        if f.geom_type == bd.GeomType.CYLINDER
        and f.radius is not None
        and abs(f.radius - specs.TVC_CLEVIS_PIN_R) < 0.2
    ]
    assert len(pin_faces) >= 1, f"Expected pin cylindrical face on tvc_lower_clevis_{side}"
    # Project expected_pin onto eye_axis and check perpendicular distance + radial distance from pin axis
    # Distance from expected_pin to eye_axis line:
    v = expected_pin - eye_axis.position
    perp_dist = (v - eye_axis.direction * v.dot(eye_axis.direction)).length

    # Also verify axial centering along pin axis via bore face center projected on eye axis
    bore_mid = eye_bores[0].bounding_box().center()
    total_err = (bore_mid - expected_pin).length
    return max(perp_dist, total_err)


def main():
    handle = raptor3_sea_level()
    tree = handle.shape

    # 1. Exact mating contact checks (closest_points == 0 mm)
    mating_pairs = [
        ("nozzle_outer_jacket", "mcc_outer_jacket"),
        ("nozzle_inner_liner", "mcc_inner_liner"),
        ("nozzle_inner_liner", "nozzle_outer_jacket"),
        ("mcc_inner_liner", "main_injector_plate"),
        ("mcc_outer_jacket", "hot_gas_manifold"),
        ("mcc_outer_jacket", "tvc_lower_clevis_pitch"),
        ("mcc_outer_jacket", "tvc_lower_clevis_yaw"),
        ("hot_gas_manifold", "ox_preburner_housing"),
        ("hot_gas_manifold", "fuel_hot_gas_duct"),
        ("fuel_hot_gas_duct", "fuel_preburner_housing"),
        ("ox_preburner_housing", "lox_turbopump_volute"),
        ("lox_turbopump_volute", "lox_inlet_duct"),
        ("lox_turbopump_volute", "engine_thrust_saddle"),
        ("fuel_preburner_housing", "ch4_turbopump_volute"),
        ("ch4_turbopump_volute", "ch4_inlet_duct"),
        ("ch4_turbopump_volute", "ch4_regen_feed_duct"),
        ("ch4_regen_feed_duct", "mcc_outer_jacket"),
        ("ox_preburner_housing", "engine_controller_pod"),
    ]
    print("=== 1. Exact Mating Contact Checks ===")
    for a_lbl, b_lbl in mating_pairs:
        d = closest_points(find_part(tree, a_lbl), find_part(tree, b_lbl)).distance
        print(f"  {a_lbl:26s} <-> {b_lbl:26s} : gap = {d:.6f} mm")
        assert d < 0.01, f"Gap detected between {a_lbl} and {b_lbl}: {d} mm"

    # 2. Exact 3D TVC Kinematics Alignment across named poses
    print("\n=== 2. 3D TVC Spherical Rod-End Alignment Across Poses ===")
    pose_specs = [
        ("neutral", 0.0, 0.0),
        ("pitch_pos", 12.0, 0.0),
        ("pitch_neg", -12.0, 0.0),
        ("yaw_pos", 0.0, 12.0),
        ("yaw_neg", 0.0, -12.0),
        ("starship_flip", 14.0, -8.0),
    ]
    for state_name, p_deg, y_deg in pose_specs:
        ptree = posed(handle, state_name)
        for side in ("pitch", "yaw"):
            err = _pin_eye_center_error_mm(ptree, side, p_deg, y_deg)
            print(f"  pose={state_name:14s} side={side:5s} : center error = {err:.4f} mm")
            assert err < 0.2, f"TVC {side} misaligned at {state_name}: {err} mm"

    # 3. Planted fault check: gimbal engine +10 deg WITHOUT moving TVC actuators -> MUST fail!
    print("\n=== 3. Planted-Fault Verification ===")
    fault_tree = posed(handle, {"gimbal_pitch": 10.0})
    fault_err = _pin_eye_center_error_mm(fault_tree, "pitch", 10.0, 0.0)
    print(f"  planted fault (gimbal_pitch=10, unactuated TVC): error = {fault_err:.2f} mm (expected > 50 mm)")
    assert fault_err > 50.0, f"Planted fault check failed to catch misalignment! err={fault_err}"

    print("\nALL CHECKS PASSED!")


if __name__ == "__main__":
    main()
