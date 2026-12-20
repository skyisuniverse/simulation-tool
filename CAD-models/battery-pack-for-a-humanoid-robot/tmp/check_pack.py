"""Quantitative verification script for the humanoid robot battery pack."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from cad import model
from cad.build123d import closest_points, leaves, mass_properties, posed

from battery_pack import battery_pack


def find_part(tree, label):
    matches = [part for part in leaves(tree) if part.label == label]
    if len(matches) != 1:
        raise ValueError(f"Expected one part labelled {label!r}, found {len(matches)}")
    return matches[0]


def main():
    handle = battery_pack()
    doc = handle.shape

    # 1. Verify exact mating contacts (distance == 0, no floating assemblies)
    contacts = [
        ("chassis_frame", "front_thermal_cover"),
        ("chassis_frame", "rear_armor_heatsink"),
        ("chassis_frame", "cell_holder_front"),
        ("chassis_frame", "cell_holder_rear"),
        ("chassis_frame", "bms_pcb"),
        ("front_thermal_cover", "dock_housing"),
        ("front_thermal_cover", "dock_seal_bezel"),
        ("front_thermal_cover", "thermal_pad_front"),
        ("rear_armor_heatsink", "thermal_pad_rear"),
        ("rear_armor_heatsink", "bms_tim_outer"),
        ("bms_pcb", "bms_tim_inner"),
        ("busbar_b_minus_collector", "hv_riser_b_minus"),
        ("hv_riser_b_minus", "pdu_busbar_b_minus_in"),
        ("pdu_busbar_b_minus_in", "shunt_lug_in"),
        ("mosfet_output_terminal", "pdu_busbar_b_minus_dock"),
        ("pdu_busbar_b_minus_dock", "dock_blade_b_minus"),
        ("busbar_b_plus_collector", "hv_riser_b_plus"),
        ("hv_riser_b_plus", "pdu_busbar_b_plus_in"),
        ("pdu_busbar_b_plus_in", "hv_fuse_lug_in"),
        ("hv_fuse_lug_out", "pdu_busbar_b_plus_dock"),
        ("pdu_busbar_b_plus_dock", "dock_blade_b_plus"),
        ("wake_push_button", "wake_switch_actuator"),
    ]
    print("=== Mating Contact Verification ===")
    for a_lbl, b_lbl in contacts:
        d = closest_points(find_part(doc, a_lbl), find_part(doc, b_lbl)).distance
        assert d < 0.01, f"Gap of {d:.3f} mm between {a_lbl} and {b_lbl}"
        print(f"  OK {a_lbl} <-> {b_lbl}: gap = {d:.4f} mm")

    # 2. Verify kinematic states: locked vs unlocked
    print("\n=== Kinematic Latch Verification ===")
    locked_tree = posed(handle, "locked")
    unlocked_tree = posed(handle, "unlocked")

    lp_locked = find_part(locked_tree, "locking_pawl_left").bounding_box()
    rp_locked = find_part(locked_tree, "locking_pawl_right").bounding_box()
    hdl_locked = find_part(locked_tree, "handle_bail_body").bounding_box()
    print(f"  LOCKED   left pawl X=[{lp_locked.min.X:.2f}, {lp_locked.max.X:.2f}], "
          f"right pawl X=[{rp_locked.min.X:.2f}, {rp_locked.max.X:.2f}], "
          f"handle Z_max={hdl_locked.max.Z:.2f}")
    assert abs(lp_locked.min.X - (-126.0)) < 0.05
    assert abs(rp_locked.max.X - 126.0) < 0.05
    assert hdl_locked.max.Z <= 376.0

    lp_open = find_part(unlocked_tree, "locking_pawl_left").bounding_box()
    rp_open = find_part(unlocked_tree, "locking_pawl_right").bounding_box()
    hdl_open = find_part(unlocked_tree, "handle_bail_body").bounding_box()
    print(f"  UNLOCKED left pawl X=[{lp_open.min.X:.2f}, {lp_open.max.X:.2f}], "
          f"right pawl X=[{rp_open.min.X:.2f}, {rp_open.max.X:.2f}], "
          f"handle Z_max={hdl_open.max.Z:.2f}")
    assert abs(lp_open.min.X - (-117.0)) < 0.05  # 1.0 mm recessed inside -118 mm wall
    assert abs(rp_open.max.X - 117.0) < 0.05     # 1.0 mm recessed inside +118 mm wall
    assert hdl_open.max.Z > 410.0                # full gloved carry clearance above Z=376

    # 3. Verify server inspection summary (materials, inverted solids, unweighed parts, CoM)
    print("\n=== Inspection & Mass Properties ===")
    raw = model.inspect(handle)
    info = raw.get("summary", raw)
    assert not info.get("inverted"), f"Inverted solids found: {info['inverted']}"
    mats = info.get("materials", [])
    unweighed = [m for m in mats if m.get("density") is None]
    assert not unweighed, f"Unweighed parts found: {unweighed}"

    # Compute overall Center of Mass & Inertia using exact B-rep solids & material densities
    solids_with_density = []
    for leaf in leaves(doc):
        rho_kg_m3 = leaf.material.material.density  # kg/m^3
        rho_kg_mm3 = rho_kg_m3 * 1e-9
        for s in leaf.solids():
            solids_with_density.append((s, rho_kg_mm3))
    mp = mass_properties(solids_with_density)
    print(f"  Total mass: {mp.mass:.3f} kg")
    print(f"  Total solid volume: {mp.volume / 1e6:.3f} L ({mp.volume:.0f} mm^3)")
    print(f"  Center of mass (X, Y, Z): ({mp.center_of_mass.X:.2f}, {mp.center_of_mass.Y:.2f}, {mp.center_of_mass.Z:.2f}) mm")
    ixx, iyy, izz = mp.inertia[0][0] * 1e-6, mp.inertia[1][1] * 1e-6, mp.inertia[2][2] * 1e-6
    print(f"  Principal moments (Ixx, Iyy, Izz): ({ixx:.4f}, {iyy:.4f}, {izz:.4f}) kg*m^2")
    print(f"  No inverted solids, 0 unweighed parts across {len(leaves(doc))} leaf parts.")
    print("\nALL QUANTITATIVE CHECKS PASSED!")


if __name__ == "__main__":
    main()
