"""Quantitative geometry, kinematics, clearance, and mass verification suite for
the Starship Heatshield Servicing Drone (SHSD-01 "TileHawk").

Run with:
    PYTHONPATH=src cad run checks/verify_drone.py
"""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))

import build123d as bd
from cad import model
from cad.build123d import closest_points, leaves, overlap_volume, posed

from drone_assembly import starship_tps_drone
from lib.specs import (
    ARM_SHOULDER_Z,
    HULL_WALL_Y,
    MAG_TILE_TOP_Z,
    MAG_Y_PICK,
    SKID_Z_BOTTOM,
    TILE_FLAT,
    TILE_THICK,
)
from servicing_scene import drone_on_starship_hull


def find_part(tree, label: str):
    matches = [part for part in leaves(tree) if part.label == label]
    if len(matches) != 1:
        raise ValueError(f"Expected one part labelled {label!r}, found {len(matches)}")
    return matches[0]


def find_by_suffix(tree, suffix: str):
    matches = [part for part in leaves(tree) if part.label and part.label.endswith(suffix)]
    if len(matches) != 1:
        raise ValueError(f"Expected one part ending with {suffix!r}, found {len(matches)}")
    return matches[0]


def main() -> None:
    print("=== 1. Building & inspecting standalone starship_tps_drone ===")
    drone_handle = starship_tps_drone()
    drone_struct = model.inspect(drone_handle, query="structure")["summary"]
    drone_root = model.inspect(drone_handle, "starship_tps_drone")
    bb_size = drone_root["bounds"]["size"]
    print(f"  ID        : {drone_handle.id}")
    print(f"  Parts     : {drone_struct['parts']}")
    print(f"  Envelope  : {bb_size[0]:.1f} x {bb_size[1]:.1f} x {bb_size[2]:.1f} mm")
    print(f"  Total mass: {drone_root['mass']:.2f} kg (declared + native material densities)")
    print(f"  Joints    : {len(drone_struct['joints'])}")
    print(f"  Couplings : {[c['name'] for c in drone_struct['couplings']]}")
    print(f"  States    : {[s['name'] for s in drone_struct['states']]}")
    print(f"  Sequences : {[s['name'] for s in drone_struct['sequences']]}")
    assert not drone_struct.get("inverted"), f"Inverted solids found: {drone_struct['inverted']}"

    # 2. Verify ground clearance of underslung tile magazine above landing skid plane
    drone_tree = drone_handle.shape
    cassette = find_part(drone_tree, "cassette_base_frame")
    ground_clearance = cassette.bounding_box().min.Z - SKID_Z_BOTTOM
    print(f"\n=== 2. Ground & hull safety clearances ===")
    print(f"  Magazine ground clearance above skids: {ground_clearance:.2f} mm")
    assert ground_clearance >= 40.0, f"Insufficient magazine ground clearance: {ground_clearance}"

    # Verify fore duct shroud clearance to Starship outer heatshield plane (Y = HULL_WALL_Y)
    fore_shrouds = [
        part
        for path, part in leaves(drone_tree, paths=True)
        if "pod_fore_" in "/".join(path) and part.label == "nacelle_shroud"
    ]
    assert len(fore_shrouds) == 2
    max_duct_y = max(s.bounding_box().max.Y for s in fore_shrouds)
    duct_wall_margin = HULL_WALL_Y - max_duct_y
    print(f"  Fore duct shroud max Y: {max_duct_y:.2f} mm -> margin to Starship wall: {duct_wall_margin:.2f} mm")
    assert duct_wall_margin >= 220.0, f"Fore ducts too close to Starship hull: {duct_wall_margin}"

    # 3. Verify 5-DOF Manipulator IK reach accuracy in `wall_install` and `tile_pick`
    print(f"\n=== 3. Manipulator IK & End-Effector alignment verification ===")
    tree_install = posed(drone_handle, "wall_install")
    cup1_inst = find_part(tree_install, "ee_vac_cup_1")
    cup2_inst = find_part(tree_install, "ee_vac_cup_2")
    cup3_inst = find_part(tree_install, "ee_vac_cup_3")
    platen_y = max(c.bounding_box().max.Y for c in (cup1_inst, cup2_inst, cup3_inst))
    print(f"  wall_install suction platen max Y: {platen_y:.2f} mm (target wall Y = {HULL_WALL_Y:.2f} mm)")
    assert abs(platen_y - (HULL_WALL_Y - 0.3)) < 1.0, f"Wall install Y error: {platen_y}"

    tree_pick = posed(drone_handle, "tile_pick")
    cup_pick = find_part(tree_pick, "ee_vac_cup_1")
    shuttle_tile = find_part(tree_pick, "shuttle_fresh_tile_ceramic")
    pick_gap = closest_points(cup_pick, shuttle_tile).distance
    tile_bb = shuttle_tile.bounding_box()
    tile_center_y = (tile_bb.min.Y + tile_bb.max.Y) / 2.0
    print(f"  tile_pick shuttle tile center Y : {tile_center_y:.2f} mm (target {MAG_Y_PICK:.2f} mm)")
    print(f"  tile_pick shuttle tile top Z    : {tile_bb.max.Z:.2f} mm (target {MAG_TILE_TOP_Z:.2f} mm)")
    print(f"  tile_pick vac-cup-to-tile gap   : {pick_gap:.3f} mm (0 overlap, < 1.0 mm contact)")
    assert abs(tile_center_y - MAG_Y_PICK) < 0.2
    assert abs(tile_bb.max.Z - MAG_TILE_TOP_Z) < 0.2
    assert 0.05 <= pick_gap <= 1.0, f"Unexpected pick contact gap: {pick_gap}"
    assert overlap_volume(cup_pick.solids()[0], shuttle_tile.solids()[0]) == 0.0

    # Verify flight_cruise retract stroke
    tree_flight = posed(drone_handle, "flight_cruise")
    pad_ext = find_part(tree_install, "perch_top_stbd_vacuum_cup")
    pad_ret = find_part(tree_flight, "perch_top_stbd_vacuum_cup")
    retract_dist = (pad_ext.bounding_box().center() - pad_ret.bounding_box().center()).length
    print(f"  flight_cruise perch retract     : {retract_dist:.2f} mm (spec 175.0 mm)")
    assert abs(retract_dist - 175.0) < 0.5

    # 4. Verify Starship hull servicing scene alignment & suction cup seating on intact hex tiles
    print(f"\n=== 4. Starship hull servicing scene alignment ===")
    scene_handle = drone_on_starship_hull()
    scene_tree = scene_handle.shape
    pad_tile_pairs = [
        ("perch_top_port_vacuum_cup", "tps_tile_c-2_r+1"),
        ("perch_top_stbd_vacuum_cup", "tps_tile_c+2_r+1"),
        ("perch_bot_port_vacuum_cup", "tps_tile_c-2_r-1"),
        ("perch_bot_stbd_vacuum_cup", "tps_tile_c+2_r-1"),
    ]
    for pad_lbl, tile_lbl in pad_tile_pairs:
        pad = find_part(scene_tree, pad_lbl)
        tile = find_part(scene_tree, tile_lbl)
        gap = closest_points(pad, tile).distance
        ov = overlap_volume(pad.solids()[0], tile.solids()[0])
        print(f"  {pad_lbl:28s} -> {tile_lbl}: gap={gap:.3f} mm, overlap={ov:.3f} mm^3")
        assert gap < 1.5 and ov == 0.0, f"Bad seating for {pad_lbl} on {tile_lbl}: gap={gap}, ov={ov}"

    # Verify held replacement tile alignment with exposed Starship mounting pins
    held_tile = find_part(scene_tree, "tps_tile_ceramic")
    pin1 = find_part(scene_tree, "starship_mount_pin_1")
    pin_gap = closest_points(held_tile, pin1).distance
    held_bb = held_tile.bounding_box()
    print(
        f"  Held replacement tile center    : X={(held_bb.min.X+held_bb.max.X)/2:.2f}, "
        f"Y={(held_bb.min.Y+held_bb.max.Y)/2:.2f}, Z={(held_bb.min.Z+held_bb.max.Z)/2:.2f} mm"
    )
    print(f"  Clearance to exposed hull pin 1 : {pin_gap:.2f} mm (ready to press & snap home)")
    assert abs((held_bb.min.Z + held_bb.max.Z) / 2.0 - ARM_SHOULDER_Z) < 0.2
    assert abs(held_bb.size.Z - TILE_FLAT) < 0.5
    assert abs(held_bb.size.Y - TILE_THICK) < 0.5
    assert 60.0 < pin_gap < 90.0

    # Verify interference via Python API on both models
    print(f"\n=== 5. Exact B-Rep interference checks ===")
    res_drone = model.interference(
        drone_handle,
        poses=[
            "wall_install",
            "tile_extract",
            "wall_retract",
            "wall_perch",
            "tile_pick",
            "flight_cruise",
            "service_cycle@1.0",
            "service_cycle@3.1",
            "service_cycle@5.3",
            "service_cycle@7.3",
            "service_cycle@11.0",
        ],
    )
    assert res_drone.ok, f"Drone interference failed: {res_drone.findings}"
    print("  PASS: starship_tps_drone has 0 overlaps across all 12 poses!")

    res_scene = model.interference(scene_handle)
    assert res_scene.ok, f"Scene interference failed: {res_scene.findings}"
    print("  PASS: drone_on_starship_hull has 0 overlaps across all 259 parts!")
    print("\nALL CHECKS PASSED SUCCESSFULLY!")


if __name__ == "__main__":
    main()
