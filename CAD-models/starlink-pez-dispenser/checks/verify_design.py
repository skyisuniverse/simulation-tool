"""Comprehensive geometry, clearance, kinematics, and mass verification for Starship Starlink Pez Dispenser."""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

import build123d as bd
from cad import model
from cad.build123d import closest_points, leaves, posed

from assembly import (
    pez_dispenser_mechanism,
    starlink_pez_dispenser,
    starlink_pez_dispenser_enclosed,
)
from lib.spec import (
    ACTIVE_SAT_Z_BOT,
    DOOR_LIFT_MAX,
    DOOR_RETRACT_MAX,
    HULL_OD,
    HULL_R_OUT,
    SAT_L,
    SAT_PITCH_Z,
    SAT_W,
    SAT_Y_CENTER,
    SLOT_Z_BOT,
    SLOT_Z_TOP,
)


def find_parts(tree, label):
    return [part for part in leaves(tree) if part.label == label]


def find_part(tree, label):
    matches = find_parts(tree, label)
    if len(matches) != 1:
        raise ValueError(f"Expected one part labelled {label!r}, found {len(matches)}")
    return matches[0]


def verify():
    handle = starlink_pez_dispenser()
    info = model.inspect(handle, query="summary")
    summary = info.get("summary", info)
    parts_info = summary.get("parts", {})
    part_count = parts_info.get("occurrences", parts_info) if isinstance(parts_info, dict) else parts_info

    print("=== MODEL SUMMARY ===")
    print(f"Name      : {summary.get('name', handle.name)}")
    print(f"Parts     : {part_count}")
    print(f"Bounds    : {summary['bounds']['size']}")
    print(f"Inverted  : {summary.get('inverted', [])}")
    assert not summary.get("inverted"), f"Inside-out solids detected: {summary['inverted']}"

    # 1. Verify Starship 9m outer hull diameter
    tree_deploying = handle.shape
    hull_skin = find_part(tree_deploying, "hull_skin")
    hull_bb = hull_skin.bounding_box()
    print(f"Hull OD   : X={hull_bb.size.X:.1f} mm, Y={hull_bb.size.Y:.1f} mm, Z={hull_bb.size.Z:.1f} mm")
    assert abs(hull_bb.size.X - HULL_OD) < 1.0
    assert abs(hull_bb.size.Y - HULL_OD) < 1.0

    # 2. Verify STOWED pose: door flush in hull slot, active sat parked inside rack, pusher behind sat
    tree_stowed = posed(handle, "stowed")
    door_stowed = find_part(tree_stowed, "pez_door_skin")
    door_bb = door_stowed.bounding_box()
    print(f"Stowed Door : Y_max={door_bb.max.Y:.1f} (R_OUT={HULL_R_OUT}), Z=[{door_bb.min.Z:.1f}, {door_bb.max.Z:.1f}]")
    assert abs(door_bb.max.Y - HULL_R_OUT) < 1.0, "Stowed door not flush with Starship 9m OML"
    assert door_bb.min.Z > SLOT_Z_BOT and door_bb.max.Z < SLOT_Z_TOP, "Stowed door outside slot Z"

    # Check stowed active satellite vs pusher bumper gap
    sat_stowed_parts = [p for path, p in leaves(tree_stowed, paths=True) if "starlink_active_deploy" in path]
    sat_stowed_y_min = min(p.bounding_box().min.Y for p in sat_stowed_parts)
    pusher_bumpers_stowed = find_part(tree_stowed, "pusher_contact_bumpers")
    pusher_gap = sat_stowed_y_min - pusher_bumpers_stowed.bounding_box().max.Y
    print(f"Stowed Pusher->Sat gap : {pusher_gap:.2f} mm")
    assert 1.0 <= pusher_gap <= 10.0, f"Unexpected stowed pusher gap: {pusher_gap}"

    # 3. Verify DOOR_RETRACTED pose: door retracted 260 mm along -Y, fully inside R_CLEAR=4350
    tree_retracted = posed(handle, "door_retracted")
    door_ret = find_part(tree_retracted, "pez_door_skin")
    ret_bb = door_ret.bounding_box()
    retract_delta = door_bb.max.Y - ret_bb.max.Y
    print(f"Door Retract Travel    : {retract_delta:.1f} mm (expected {DOOR_RETRACT_MAX})")
    assert abs(retract_delta - DOOR_RETRACT_MAX) < 1.0

    # 4. Verify DOOR_OPEN pose: door lifted 1150 mm above slot top (5400 mm)
    tree_open = posed(handle, "door_open")
    door_open = find_part(tree_open, "pez_door_skin")
    open_bb = door_open.bounding_box()
    lift_delta = open_bb.min.Z - door_bb.min.Z
    slot_clearance = open_bb.min.Z - SLOT_Z_TOP
    print(f"Door Lift Travel       : {lift_delta:.1f} mm, clearance above slot: {slot_clearance:.1f} mm")
    assert abs(lift_delta - DOOR_LIFT_MAX) < 1.0
    assert slot_clearance > 100.0, f"Open door does not clear slot top: {slot_clearance}"

    # 5. Verify DEPLOYED pose: active satellite completely outside 9m Starship hull
    tree_deployed = posed(handle, "deployed")
    sat_dep_parts = [p for path, p in leaves(tree_deployed, paths=True) if "starlink_active_deploy" in path]
    sat_dep_y_min = min(p.bounding_box().min.Y for p in sat_dep_parts)
    hull_clear = sat_dep_y_min - HULL_R_OUT
    print(f"Deployed Sat Hull Clear: {hull_clear:.1f} mm past Starship 9m OML")
    assert hull_clear > 100.0, f"Deployed satellite did not clear hull: {hull_clear}"

    # 6. Verify REINDEXED pose: queued Sat #11 elevated directly into active deployment elevation
    tree_reidx = posed(handle, "reindexed")
    sat11_parts = [p for path, p in leaves(tree_reidx, paths=True) if "starlink_queued_11" in path]
    sat11_z_min = min(p.bounding_box().min.Z for p in sat11_parts)
    print(f"Reindexed Sat #11 Z_min: {sat11_z_min:.1f} mm (Active chute datum: {ACTIVE_SAT_Z_BOT})")
    assert abs(sat11_z_min - ACTIVE_SAT_Z_BOT) < 5.0, f"Reindexed Sat #11 elevation off: {sat11_z_min}"

    # 7. Verify mass report (all parts have materials assigned)
    unweighed = summary.get("unweighed", [])
    print(f"Unweighed parts        : {len(unweighed)}")
    assert len(unweighed) == 0, f"Parts missing materials: {unweighed}"

    # 8. Verify secondary configurations build & have no inverted solids
    for name, fn in (
        ("enclosed", starlink_pez_dispenser_enclosed),
        ("mechanism", pez_dispenser_mechanism),
    ):
        sub_info = model.inspect(fn(), query="summary")
        sub_sum = sub_info.get("summary", sub_info)
        p_info = sub_sum.get("parts", {})
        sub_parts = p_info.get("occurrences", p_info) if isinstance(p_info, dict) else p_info
        assert not sub_sum.get("inverted"), f"{name} has inverted solids: {sub_sum['inverted']}"
        print(f"Verified {name:10s}: {sub_parts} parts, inverted=0")

    print("\nALL GEOMETRIC, KINEMATIC & CLEARANCE CHECKS PASSED!")


if __name__ == "__main__":
    verify()
