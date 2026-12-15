"""Deterministic engineering verification of Mechazilla Gen-2 datums, contacts & clearances."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from cad.build123d import closest_points, leaves, posed

from lib import dims as D
from mechazilla import mechazilla


def find_part(tree, label):
    matches = [p for p in leaves(tree) if p.label == label]
    if len(matches) != 1:
        raise ValueError(f"Expected 1 part labelled {label!r}, found {len(matches)}")
    return matches[0]


def group_parts(tree, prefix):
    return [p for path, p in leaves(tree, paths=True) if prefix in path]


handle = mechazilla()
doc = handle.shape

# 1. Master Envelope & Datum Verification
bb = doc.bounding_box()
print(f"Overall bounds: X=[{bb.min.X:.1f}, {bb.max.X:.1f}], Y=[{bb.min.Y:.1f}, {bb.max.Y:.1f}], Z=[{bb.min.Z:.1f}, {bb.max.Z:.1f}] mm")
assert abs(bb.max.Z - 146000.0) < 1e-3, f"Expected 146.0 m spire tip, got {bb.max.Z}"
assert abs(bb.min.Z - (-6500.0)) < 1e-3, f"Expected -6.5 m foundation base, got {bb.min.Z}"

# 2. Structural Grounding Contact Checks (0 mm gap -> seated, not floating)
apron = find_part(doc, "pad_concrete_apron")
olm_west = find_part(doc, "olm_pier_west")
olm_east = find_part(doc, "olm_pier_east")
col_fl = find_part(doc, "tower_column_fl")
bp_fl = find_part(doc, "tower_baseplate_fl")
dw_house = find_part(doc, "drawworks_armored_house")
dw_pad = find_part(doc, "drawworks_concrete_pad")

for name, a, b in (
    ("OLM-B west pier on Pad B apron", olm_west, apron),
    ("OLM-B east pier on Pad B apron", olm_east, apron),
    ("Tower 2 column FL on baseplate FL", col_fl, bp_fl),
    ("Drawworks house on drawworks pad", dw_house, dw_pad),
):
    dist = closest_points(a, b).distance
    print(f"Contact check [{name}]: {dist:.4f} mm")
    assert dist < 1e-3, f"{name} is floating by {dist} mm"

# 3. Starship V3 9.0 m Envelope Clearances (as built, parallel catch)
rail_p = find_part(doc, "chopstick_port_catch_rail")
rail_s = find_part(doc, "chopstick_starboard_catch_rail")
rub_p = find_part(doc, "chopstick_port_guide_rub_rail")
rub_s = find_part(doc, "chopstick_starboard_guide_rub_rail")
inner_rail_span = rail_p.bounding_box().min.Y - rail_s.bounding_box().max.Y
inner_rub_span = rub_p.bounding_box().min.Y - rub_s.bounding_box().max.Y
print(f"Parallel catch rail inner span: {inner_rail_span:.1f} mm (clears 9000 mm hull by {(inner_rail_span - 9000)/2:.1f} mm/side)")
print(f"Inner guide rub-rail clear gap: {inner_rub_span:.1f} mm (clears 9000 mm hull by {(inner_rub_span - 9000)/2:.1f} mm/side)")
assert inner_rail_span > D.STARSHIP_DIAMETER
assert inner_rub_span > D.STARSHIP_DIAMETER

# 4. Posed Clearance: Carriage + Chopsticks passing stowed SQD arm during full_stack_sequence@3.5
import build123d as bd

pass_tree = posed(handle, "full_stack_sequence@3.5")
sqd_comp = bd.Compound(children=group_parts(pass_tree, "sqd_arm"))
carr_comp = bd.Compound(children=group_parts(pass_tree, "carriage") + group_parts(pass_tree, "chopstick_starboard"))
min_pass_gap = closest_points(sqd_comp, carr_comp).distance
print(f"Min clearance during carriage pass past stowed SQD (t=3.5s): {min_pass_gap:.1f} mm")
assert min_pass_gap > 1000.0, f"Unexpectedly tight SQD pass clearance: {min_pass_gap} mm"

# 5. Posed Elevation Check: ship_stacking & pad_service carriage bounds
stack_tree = posed(handle, "ship_stacking")
stack_rail = find_part(stack_tree, "chopstick_port_catch_rail")
svc_tree = posed(handle, "pad_service")
svc_rail = find_part(svc_tree, "chopstick_port_catch_rail")
print(f"Catch rail elevation — pad_service: {svc_rail.bounding_box().max.Z/1000:.2f} m | as_built: {rail_p.bounding_box().max.Z/1000:.2f} m | ship_stacking: {stack_rail.bounding_box().max.Z/1000:.2f} m")
assert abs(stack_rail.bounding_box().max.Z - (D.ARM_RAIL_TOP_Z + 34000.0)) < 1.0
assert abs(svc_rail.bounding_box().max.Z - (D.ARM_RAIL_TOP_Z - 54000.0)) < 1.0

print("ALL DETERMINISTIC ENGINEERING CHECKS PASSED!")
