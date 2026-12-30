"""Comprehensive geometric & kinematic verification script for the SpaceX Starship SPMT."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

import build123d as bd
from cad.build123d import closest_points, leaves, posed

from lib import specs
from starship_spmt import spmt_open_compound, starship_spmt_booster, starship_spmt_ship


def parts_matching(tree, predicate):
    return [(p, leaf) for p, leaf in leaves(tree, paths=True) if predicate(p, leaf)]


def main():
    booster_h = starship_spmt_booster()
    ship_h = starship_spmt_ship()
    bare_h = spmt_open_compound()

    # 1. Verify as-built (highway_rollout) geometry
    tree = booster_h.shape
    bb = tree.bounding_box()
    print(f"[As-built Booster SPMT] bounds = {bb.size.X:.1f} x {bb.size.Y:.1f} x {bb.size.Z:.1f} mm")
    print(f"  X: [{bb.min.X:.1f}, {bb.max.X:.1f}], Y: [{bb.min.Y:.1f}, {bb.max.Y:.1f}], Z: [{bb.min.Z:.1f}, {bb.max.Z:.1f}]")
    assert abs(bb.min.Z - 0.0) < 0.5, f"Tires must rest at Z=0, got {bb.min.Z}"

    # Verify all 96 tires touch Z = 0.0 mm
    tires = parts_matching(tree, lambda p, l: l.label in ("tire_L", "tire_R"))
    assert len(tires) == 96, f"Expected 96 tires, found {len(tires)}"
    max_tire_z_err = max(abs(leaf.bounding_box().min.Z - 0.0) for _, leaf in tires)
    print(f"  Tire count: {len(tires)}, max ground-contact Z error: {max_tire_z_err:.4f} mm")
    assert max_tire_z_err < 0.5

    # Verify bare SPMT outer track width (exact 12,030 mm)
    bare_bb = bare_h.shape.bounding_box()
    print(f"[Bare SPMT Open Compound] bounds = {bare_bb.size.X:.1f} x {bare_bb.size.Y:.1f} x {bare_bb.size.Z:.1f} mm")
    assert abs(bare_bb.size.Y - 12030.0) < 1.0, f"Expected 12,030 mm track outer width, got {bare_bb.size.Y}"

    # 2. Verify parked_on_outriggers pose: all 4 elephant footpads sit cleanly at Z = 0.0 mm!
    parked = posed(booster_h, "parked_on_outriggers")
    pads = parts_matching(parked, lambda p, l: l.label == "elephant_footpad")
    assert len(pads) == 4, f"Expected 4 elephant footpads, found {len(pads)}"
    for path, pad in pads:
        pmin = pad.bounding_box().min.Z
        assert abs(pmin - 0.0) < 0.5, f"Parked footpad {path} Z={pmin}, expected 0.0"
    print("  [parked_on_outriggers] All 4 outrigger footpads planted flush at Z = 0.0 mm!")

    # 3. Verify lowered_deck_disengage pose: deck at 1,200 mm, tires at Z=0, footpads at Z=0!
    lowered = posed(booster_h, "lowered_deck_disengage")
    decks_low = parts_matching(lowered, lambda p, l: l.label == "deck_frame")
    for path, d in decks_low:
        z_top = d.bounding_box().max.Z
        assert abs(z_top - 1200.0) < 0.5, f"Lowered deck top {z_top} != 1200"
    pads_low = parts_matching(lowered, lambda p, l: l.label == "elephant_footpad")
    for path, pad in pads_low:
        assert abs(pad.bounding_box().min.Z - 0.0) < 0.5
    tires_low = parts_matching(lowered, lambda p, l: l.label in ("tire_L", "tire_R"))
    for path, t in tires_low:
        assert abs(t.bounding_box().min.Z - 0.0) < 0.5
    print("  [lowered_deck_disengage] Deck=1,200 mm, all 96 tires=0.0 mm, all 4 footpads=0.0 mm!")

    # 4. Verify high_lift_clearance pose: deck at 1,800 mm, tires stay at Z=0!
    raised = posed(booster_h, "high_lift_clearance")
    decks_hi = parts_matching(raised, lambda p, l: l.label == "deck_frame")
    for path, d in decks_hi:
        assert abs(d.bounding_box().max.Z - 1800.0) < 0.5
    tires_hi = parts_matching(raised, lambda p, l: l.label in ("tire_L", "tire_R"))
    for path, t in tires_hi:
        assert abs(t.bounding_box().min.Z - 0.0) < 0.5
    print("  [high_lift_clearance] Deck=1,800 mm, all 96 tires planted at Z=0.0 mm!")

    # 5. Verify OLM Hold-Down Clamps engage R < 4,500 mm when clamped and clear R > 4,500 mm when open!
    shoes_closed = parts_matching(tree, lambda p, l: l.label == "clamp_contact_shoe")
    assert len(shoes_closed) == 20
    # Clamp 01 is at azimuth 0 deg (+X)
    c1_closed = [l for p, l in shoes_closed if "clamp_01" in p][0]
    r_closed = c1_closed.bounding_box().min.X
    open_tree = posed(booster_h, "clamps_open_loading")
    c1_open = [l for p, l in parts_matching(open_tree, lambda p, l: l.label == "clamp_contact_shoe") if "clamp_01" in p][0]
    r_open = c1_open.bounding_box().min.X
    print(f"  [Hold-down clamp 01 inner radius] clamped = {r_closed:.1f} mm (< 4500), open = {r_open:.1f} mm (> 4500)")
    assert r_closed < 4450.0, f"Clamped shoe should grip inside 4500 mm, got {r_closed}"
    assert r_open > 4520.0, f"Open shoe should clear 4500 mm booster wall, got {r_open}"

    # 6. Verify crab_diagonal_45 tire-to-central-spine clearance!
    crab = posed(booster_h, "crab_diagonal_45")
    first_spine = [l for p, l in parts_matching(crab, lambda p, l: l.label == "central_spine") if "spmt_mod_port_rear" in p][0]
    first_tires = [l for p, l in parts_matching(crab, lambda p, l: l.label in ("tire_L", "tire_R")) if "bogie_steer_port_a01_L" in p]
    min_crab_gap = min(closest_points(first_spine, t).distance for t in first_tires)
    print(f"  [crab_diagonal_45] Min tire-to-spine clearance = {min_crab_gap:.2f} mm")
    assert min_crab_gap > 20.0, f"Crab steer clearance too tight: {min_crab_gap} mm"

    # 7. Verify Ship Adapter clearance over retracted booster clamps in starship_spmt_ship
    ship_tree = ship_h.shape
    adapter_ring = [l for p, l in parts_matching(ship_tree, lambda p, l: l.label == "ship_adapter_ring")][0]
    ship_clamps = [l for p, l in parts_matching(ship_tree, lambda p, l: l.label == "clamp_arm_body")]
    min_adapter_clamp_gap = min(closest_points(adapter_ring, c).distance for c in ship_clamps)
    print(f"  [starship_spmt_ship] Min Ship Adapter to retracted booster clamp gap = {min_adapter_clamp_gap:.2f} mm")
    assert min_adapter_clamp_gap > 15.0, f"Ship adapter too close to booster clamps: {min_adapter_clamp_gap} mm"

    print("ALL GEOMETRIC AND KINEMATIC ASSERTIONS PASSED!")


if __name__ == "__main__":
    main()
