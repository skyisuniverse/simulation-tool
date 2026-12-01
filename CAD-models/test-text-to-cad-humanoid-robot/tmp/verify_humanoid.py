"""Dimensional & clearance verification check script for humanoid robot."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from cad.build123d import closest_points, leaves
from humanoid import humanoid


def find_part(tree, label):
    matches = [p for p in leaves(tree) if p.label == label]
    if len(matches) != 1:
        raise ValueError(f"Expected 1 part labelled {label!r}, found {len(matches)}")
    return matches[0]


tree = humanoid().shape
bb = tree.bounding_box()
print(f"Overall bounds (mm): X=[{bb.min.X:.2f}, {bb.max.X:.2f}] ({bb.size.X:.2f}), "
      f"Y=[{bb.min.Y:.2f}, {bb.max.Y:.2f}] ({bb.size.Y:.2f}), "
      f"Z=[{bb.min.Z:.2f}, {bb.max.Z:.2f}] ({bb.size.Z:.2f})")

# Sole flatness on both feet + toes
for lbl in ("l_foot_sole_main", "r_foot_sole_main", "l_toe_sole", "r_toe_sole"):
    p = find_part(tree, lbl)
    pbb = p.bounding_box()
    print(f"  {lbl}: Z_min={pbb.min.Z:.3f} mm")
    assert abs(pbb.min.Z) < 0.05, f"{lbl} not on Z=0: {pbb.min.Z}"

# Crown height
crown = find_part(tree, "head_crown_cap")
print(f"  head_crown_cap: Z_max={crown.bounding_box().max.Z:.2f} mm")
assert abs(crown.bounding_box().max.Z - 1730.0) < 0.2

# Visor air gap over sensor bulkhead and camera bezels (anti-mottling requirement!)
visor = find_part(tree, "head_obsidian_visor")
bulkhead = find_part(tree, "head_sensor_bulkhead")
cam_l = find_part(tree, "cam_left_bezel")
cam_c = find_part(tree, "cam_center_depth_bezel")
d_bulk = closest_points(visor, bulkhead).distance
d_caml = closest_points(visor, cam_l).distance
d_camc = closest_points(visor, cam_c).distance
print(f"  Visor clearance: bulkhead={d_bulk:.2f} mm, cam_left={d_caml:.2f} mm, cam_center={d_camc:.2f} mm")
assert d_bulk >= 2.0, f"Visor too close to bulkhead: {d_bulk}"
assert d_caml >= 1.0, f"Visor too close to left cam: {d_caml}"
assert d_camc >= 1.0, f"Visor too close to center cam: {d_camc}"

# Internal battery clearance inside torso bay
torso_core = find_part(tree, "torso_core")
batt = find_part(tree, "battery_pack_2p3kwh")
comp = find_part(tree, "ai_compute_module")
print(f"  Torso bay clearance: battery={closest_points(torso_core, batt).distance:.2f} mm, "
      f"compute={closest_points(torso_core, comp).distance:.2f} mm")

# Thigh-to-thigh medial gap
l_th = find_part(tree, "l_thigh_quad_shell")
r_th = find_part(tree, "r_thigh_quad_shell")
print(f"  Medial thigh-to-thigh gap: {closest_points(l_th, r_th).distance:.2f} mm")

# Arm-to-torso lateral clearance
l_bi = find_part(tree, "l_bicep_shell")
chest = find_part(tree, "chest_upper_carapace")
print(f"  Left bicep-to-chest gap: {closest_points(l_bi, chest).distance:.2f} mm")

print("ALL DIMENSIONAL AND CLEARANCE ASSERTIONS PASSED!")
