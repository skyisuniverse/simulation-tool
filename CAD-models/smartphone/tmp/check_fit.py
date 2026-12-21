"""Numeric clearance and dimensional verification for the smartphone assembly."""

from cad.build123d import closest_points, leaves

import spec
from smartphone import smartphone


def find_part(tree, label):
    matches = [part for part in leaves(tree) if part.label == label]
    if len(matches) != 1:
        raise ValueError(f"Expected one part labelled {label!r}, found {len(matches)}")
    return matches[0]


doc = smartphone().shape
chassis = find_part(doc, "unibody_chassis")
front_glass = find_part(doc, "front_cover_glass")
oled = find_part(doc, "oled_active_panel")
rear_glass = find_part(doc, "rear_glass_inset")
mag_ring = find_part(doc, "magsafe_magnet_ring")
qi_coil = find_part(doc, "qi2_copper_coil")
battery = find_part(doc, "steel_battery_pack")
vc = find_part(doc, "vapor_chamber")
main_sapph = find_part(doc, "main_sapphire")
main_barrel = find_part(doc, "main_barrel")
main_ring = find_part(doc, "main_ring")
power_btn = find_part(doc, "power_button")
cam_ctrl = find_part(doc, "camera_control_sapphire")

checks = {
    "front_glass_to_oled_air_gap_mm": closest_points(front_glass, oled).distance,
    "front_glass_to_chassis_radial_mm": closest_points(front_glass, chassis).distance,
    "rear_glass_to_chassis_gap_mm": closest_points(rear_glass, chassis).distance,
    "rear_glass_to_magsafe_mm": closest_points(rear_glass, mag_ring).distance,
    "magsafe_to_qi_coil_mm": closest_points(mag_ring, qi_coil).distance,
    "battery_to_vapor_chamber_mm": closest_points(battery, vc).distance,
    "main_sapphire_to_barrel_air_gap_mm": closest_points(main_sapph, main_barrel).distance,
    "main_ring_to_chassis_gap_mm": closest_points(main_ring, chassis).distance,
    "power_btn_to_chassis_gap_mm": closest_points(power_btn, chassis).distance,
    "cam_ctrl_to_chassis_gap_mm": closest_points(cam_ctrl, chassis).distance,
}

for k, v in checks.items():
    print(f"  {k:40s} = {v:.4f} mm")

assert checks["front_glass_to_oled_air_gap_mm"] >= 0.35, "Front glass air gap too tight"
assert checks["main_sapphire_to_barrel_air_gap_mm"] >= 0.45, "Sapphire optical air gap too tight"
assert checks["rear_glass_to_magsafe_mm"] >= 0.50, "MagSafe clearance behind rear glass too tight"
assert checks["power_btn_to_chassis_gap_mm"] >= 0.10, "Button clearance too tight"
assert abs(chassis.bounding_box().size.X - spec.WIDTH) < 0.01
assert abs(chassis.bounding_box().size.Z - spec.HEIGHT) < 0.01
assert abs(doc.bounding_box().size.Y - 13.64) < 0.02

print("ALL NUMERIC CLEARANCE & ENVELOPE CHECKS PASSED!")
