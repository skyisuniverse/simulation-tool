"""Verify exact structural seating contacts (distance == 0) and functional clearances."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from cad.build123d import closest_points, leaves
from ai_gpu_thor import ai_gpu_thor


def find_part(tree, label):
    matches = [part for part in leaves(tree) if part.label == label]
    if len(matches) != 1:
        raise ValueError(f"Expected one part labelled {label!r}, found {len(matches)}")
    return matches[0]


doc = ai_gpu_thor().shape
bb = doc.bounding_box()
print(f"Envelope: {bb.size.X:.2f} x {bb.size.Y:.2f} x {bb.size.Z:.2f} mm (Z min={bb.min.Z:.4f})")
assert abs(bb.min.Z) < 1e-4, f"Feet do not rest on Z=0: {bb.min.Z}"

# Exact zero-gap mechanical load-path seating contacts
contacts = [
    ("foot_front_left", "lower_frame"),
    ("foot_rear_right", "lower_frame"),
    ("lower_frame", "pcb_standoff_1"),
    ("pcb_standoff_1", "carrier_pcb"),
    ("carrier_pcb", "b2b_699pin_connector"),
    ("b2b_699pin_connector", "som_pcb"),
    ("som_pcb", "gpu_bga_substrate"),
    ("gpu_bga_substrate", "gpu_ihs_die"),
    ("gpu_ihs_die", "thermal_transfer_plate"),
    ("lpddr5x_ic_1", "dram_thermal_pad_1"),
    ("dram_thermal_pad_1", "thermal_transfer_plate"),
    ("thermal_transfer_plate", "heatsink_fin_array"),
    ("copper_heatpipe_1", "heatsink_fin_array"),
]

for a_name, b_name in contacts:
    a, b = find_part(doc, a_name), find_part(doc, b_name)
    d = closest_points(a, b).distance
    print(f"  contact {a_name:24s} <-> {b_name:24s}: {d:.4f} mm")
    assert d < 1e-3, f"Expected contact (0 mm) between {a_name} and {b_name}, got {d:.4f} mm"

# Exact positive functional clearances (moving / thermal air gaps)
clearances = [
    ("fan_impeller", "fan_stator_housing", 0.5),
    ("fan_impeller", "top_fan_grille", 1.0),
    ("heatsink_fin_array", "top_fan_grille", 0.2),
    ("lower_frame", "silver_upper_shroud", 0.3),
    ("lower_frame", "debug_cap_shell", 0.3),
    ("silver_upper_shroud", "debug_cap_shell", 0.3),
    ("captive_thumbscrew_2", "cap_insert_2", 0.1),
]

for a_name, b_name, min_gap in clearances:
    a, b = find_part(doc, a_name), find_part(doc, b_name)
    d = closest_points(a, b).distance
    print(f"  clearance {a_name:22s} <-> {b_name:24s}: {d:.4f} mm (min {min_gap} mm)")
    assert d >= min_gap - 1e-3, f"Clearance {a_name}<->{b_name} too tight: {d:.4f} < {min_gap}"

print("ALL CONTACTS AND CLEARANCES VERIFIED OK!")
