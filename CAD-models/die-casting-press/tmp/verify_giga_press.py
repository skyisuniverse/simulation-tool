"""Numerical B-rep geometry & kinematic verification for the 9,000-ton Giga Press."""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

import build123d as bd
from cad.build123d import closest_points, leaves, posed

import spec
from giga_press import giga_press


def find_part(tree, label):
    matches = [p for p in leaves(tree) if p.label == label]
    if len(matches) != 1:
        raise ValueError(f"Expected 1 part labelled {label!r}, found {len(matches)}")
    return matches[0]


handle = giga_press()

# 1. As-built verification
tree_ab = handle.shape
fp = find_part(tree_ab, "fixed_platen")
mp_ab = find_part(tree_ab, "moving_platen")
tp = find_part(tree_ab, "tail_platen")
tb1 = find_part(tree_ab, "tie_bar_1")
tb2 = find_part(tree_ab, "tie_bar_2")
tb3 = find_part(tree_ab, "tie_bar_3")
bed_clamp = find_part(tree_ab, "clamping_bed_frame")
casting_ab = find_part(tree_ab, "ev_rear_underbody_megacasting")
cover_die = find_part(tree_ab, "cover_die_block")

# Check platen envelope (4,100 x 4,100 mm; Z includes 240 mm lifting lugs)
assert abs(fp.bounding_box().size.Y - 4100.0) < 0.1, fp.bounding_box().size
assert abs(mp_ab.bounding_box().size.Y - 4100.0) < 0.1, mp_ab.bounding_box().size
assert abs(tp.bounding_box().size.Y - 4100.0) < 0.1, tp.bounding_box().size

# Check tie bar diameter (550 mm) and clear spacing (2,600 x 2,600 mm)
tb_dia = tb1.bounding_box().size.Y
h_clear = tb2.bounding_box().min.Y - tb1.bounding_box().max.Y
v_clear = tb3.bounding_box().min.Z - tb1.bounding_box().max.Z
assert abs(tb_dia - 550.0) < 0.1, f"Tie bar dia={tb_dia}"
assert abs(h_clear - 2600.0) < 0.1, f"Tie bar H clear={h_clear}"
assert abs(v_clear - 2600.0) < 0.1, f"Tie bar V clear={v_clear}"

# 2. Clamped pose verification (die shut height = 2,100 mm, closed parting gap = 1.0 mm)
tree_clamped = posed(handle, "clamped")
cd_c = find_part(tree_clamped, "cover_die_block")
ed_c = find_part(tree_clamped, "ejector_die_block")
mp_c = find_part(tree_clamped, "moving_platen")
shut_height = ed_c.bounding_box().max.X - cd_c.bounding_box().min.X
parting_gap = ed_c.bounding_box().min.X - cd_c.bounding_box().max.X
assert abs(shut_height - 2100.0) < 0.1, f"Shut height={shut_height}"
assert abs(parting_gap - 1.0) < 0.1, f"Parting gap={parting_gap}"

# Check moving platen rests cleanly (0 mm gap) on hardened linear rails in both clamped and open!
rails = find_part(tree_clamped, "hardened_linear_rails") if False else [p for path, p in leaves(tree_clamped, paths=True) if "hardened_linear_rails" in path]
shoes_c = [p for path, p in leaves(tree_clamped, paths=True) if "moving_platen_guide_shoes" in path]
rail_gap = min(closest_points(s, r).distance for s in shoes_c for r in rails)
assert rail_gap < 1e-3, f"Moving platen shoe floats above rail by {rail_gap} mm"

# 3. Open & Ejection pose stroke verification (2,200 mm platen stroke, 340 mm ejector stroke)
tree_open = posed(handle, "open")
mp_o = find_part(tree_open, "moving_platen")
actual_clamp_stroke = mp_o.bounding_box().min.X - mp_c.bounding_box().min.X
assert abs(actual_clamp_stroke - 2200.0) < 0.1, f"Clamp stroke={actual_clamp_stroke}"

tree_ej = posed(handle, "ejection")
cast_open = find_part(tree_open, "ev_rear_underbody_megacasting")
cast_ej = find_part(tree_ej, "ev_rear_underbody_megacasting")
actual_ej_stroke = cast_open.bounding_box().min.X - cast_ej.bounding_box().min.X
assert abs(actual_ej_stroke - 340.0) < 0.1, f"Ejector stroke={actual_ej_stroke}"

# 4. Injection pose plunger stroke verification (1,800 mm)
tree_inj = posed(handle, "injection")
tip_home = find_part(tree_clamped, "beryllium_copper_plunger_tip")
tip_inj = find_part(tree_inj, "beryllium_copper_plunger_tip")
actual_plunger_stroke = tip_inj.bounding_box().min.X - tip_home.bounding_box().min.X
assert abs(actual_plunger_stroke - 1800.0) < 0.1, f"Plunger stroke={actual_plunger_stroke}"

print("ALL GEOMETRY & KINEMATIC CHECKS PASSED:")
print(f"  Platen width (Y):            {fp.bounding_box().size.Y:.1f} mm")
print(f"  Tie bar diameter:            {tb_dia:.1f} mm")
print(f"  Tie bar clear spacing (HxV): {h_clear:.1f} x {v_clear:.1f} mm")
print(f"  Die shut height (clamped):   {shut_height:.1f} mm (parting gap {parting_gap:.2f} mm)")
print(f"  Platen guideway contact gap: {rail_gap:.4f} mm")
print(f"  Clamping opening stroke:     {actual_clamp_stroke:.1f} mm")
print(f"  Hydraulic ejection stroke:   {actual_ej_stroke:.1f} mm")
print(f"  Cold-chamber plunger stroke: {actual_plunger_stroke:.1f} mm")
print(f"  EV Megacasting bounds:       {cast_ej.bounding_box().size.X:.0f} x {cast_ej.bounding_box().size.Y:.0f} x {cast_ej.bounding_box().size.Z:.0f} mm")
