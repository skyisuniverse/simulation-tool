"""Independent geometric & clearance verification suite for Aurelia-1 Space Habitat.

Measures critical mating contacts, rotating-vs-stationary clearances (as built and at
extreme posed angles), overall dimensions, and interior habitable envelope directly
from the built B-rep geometry.
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

import build123d as bd
from cad.build123d import closest_points, leaves, posed

from assembly import space_habitat, space_habitat_cutaway
import spec


def find_part(tree, label: str):
    matches = [part for part in leaves(tree) if part.label == label]
    if len(matches) != 1:
        raise ValueError(f"Expected 1 part labelled {label!r}, found {len(matches)}")
    return matches[0]


def find_subtree(tree, group_label: str):
    return [part for path, part in leaves(tree, paths=True) if group_label in path]


def min_distance_groups(parts_a, parts_b):
    """Exact minimum B-rep distance between two part groups (coarse box pruned)."""
    best = float("inf")
    best_pair = None
    boxes_a = [p.bounding_box(optimal=False) for p in parts_a]
    boxes_b = [p.bounding_box(optimal=False) for p in parts_b]
    for pa, ba in zip(parts_a, boxes_a):
        for pb, bb in zip(parts_b, boxes_b):
            # Lower bound on distance between axis-aligned boxes
            dx = max(0.0, ba.min.X - bb.max.X, bb.min.X - ba.max.X)
            dy = max(0.0, ba.min.Y - bb.max.Y, bb.min.Y - ba.max.Y)
            dz = max(0.0, ba.min.Z - bb.max.Z, bb.min.Z - ba.max.Z)
            if math.sqrt(dx * dx + dy * dy + dz * dz) >= best:
                continue
            d = closest_points(pa, pb).distance
            if d < best:
                best = d
                best_pair = (pa.label, pb.label)
    return best, best_pair


def main():
    hab_handle = space_habitat()
    doc = hab_handle.shape

    # 1. Verify overall bounding envelope
    bb = doc.bounding_box()
    print(f"Overall bounds: {bb.size.X:.1f} x {bb.size.Y:.1f} x {bb.size.Z:.1f} mm")
    assert abs(bb.size.X - 54400.0) < 5.0, bb.size
    assert abs(bb.size.Y - 34400.0) < 5.0, bb.size
    assert abs(bb.size.Z - 20042.0) < 20.0, bb.size

    # 2. Verify rotary seal bearing clearance (stator vs rotating hub drum = 70.0 mm exact)
    stator = find_part(doc, "rotary_seal_stator")
    hub = find_part(doc, "rotating_hub_drum")
    hub_gap = closest_points(stator, hub).distance
    print(f"Rotary bearing clearance (stator <-> hub_drum): {hub_gap:.2f} mm")
    assert 69.5 <= hub_gap <= 70.5, f"Expected 70 mm bearing clearance, got {hub_gap}"

    # 3. Verify critical flush mechanical contacts (distance == 0.0 mm)
    contact_pairs = [
        ("solar_truss_collar", "solar_stub_stbd_root_flange"),
        ("radiator_truss_collar", "radiator_wing_pos_y_root_flange"),
        ("zenith_bulkhead_cap", "idss_zenith_ring"),
        ("rotating_hub_drum", "crew_spoke_pos_x_hull"),
        ("crew_spoke_pos_x_hull", "ring_pressure_hull"),
        ("cupola_bulkhead_adapter", "cupola_titanium_frame"),
    ]
    for a_lbl, b_lbl in contact_pairs:
        d = closest_points(find_part(doc, a_lbl), find_part(doc, b_lbl)).distance
        print(f"Mating contact ({a_lbl} <-> {b_lbl}): {d:.3f} mm")
        assert d < 0.05, f"Floating gap {d:.3f} mm between {a_lbl} and {b_lbl}"

    # 4. Verify spinning centrifuge clearance to radiators (as built)
    centrifuge_parts = find_subtree(doc, "centrifuge_assembly")
    radiator_parts = find_subtree(doc, "radiator_assembly")
    rad_gap, rad_pair = min_distance_groups(centrifuge_parts, radiator_parts)
    print(f"Centrifuge <-> Radiator clearance: {rad_gap:.1f} mm ({rad_pair})")
    assert rad_gap > 1900.0, f"Radiator clearance too small: {rad_gap}"

    # 5. Verify spinning centrifuge clearance to solar wings at extreme 90-deg edge-on tilt!
    edge_tree = posed(hab_handle, "edge_on_90")
    cent_edge = find_subtree(edge_tree, "centrifuge_assembly")
    stbd_edge = find_subtree(edge_tree, "solar_wing_stbd")
    solar_gap, solar_pair = min_distance_groups(cent_edge, stbd_edge)
    print(f"Centrifuge <-> Solar Wing clearance at 90-deg tilt: {solar_gap:.1f} mm ({solar_pair})")
    assert solar_gap > 250.0, f"Solar wing clearance at 90-deg tilt too small: {solar_gap}"

    # 6. Verify SARJ alpha rotary joint clearance (stator vs rotor = 60.0 mm)
    sarj_gap = closest_points(
        find_part(doc, "solar_stub_stbd_sarj_stator"),
        find_part(doc, "solar_wing_stbd_sarj_rotor"),
    ).distance
    print(f"SARJ rotary gap (stator <-> rotor): {sarj_gap:.2f} mm")
    assert 59.5 <= sarj_gap <= 60.5, f"Unexpected SARJ gap: {sarj_gap}"

    # 7. Compute interior habitable dimensions & pressurized volume
    headroom = spec.DECK_R_SURFACE - spec.RING_R_CEIL
    floor_circumference = 2.0 * math.pi * (spec.DECK_R_SURFACE / 1000.0)
    floor_area_m2 = floor_circumference * (2.0 * spec.DECK_HALF_Z / 1000.0)
    # Exact cross-sectional area of interior octagon cavity via shoelace
    pts = spec.ring_inner_profile_pts()
    n = len(pts)
    area_mm2 = 0.5 * abs(
        sum(pts[i][0] * pts[(i + 1) % n][1] - pts[(i + 1) % n][0] * pts[i][1] for i in range(n))
    )
    # Pappus centroid theorem (profile symmetric about r = RING_R_CENTER)
    ring_vol_m3 = (area_mm2 * 1e-6) * (2.0 * math.pi * (spec.RING_R_CENTER / 1000.0))
    # Add central spine + spokes pressurized volume
    spine_vol_m3 = math.pi * (2.2**2) * (4.2 + 4.2) + math.pi * (2.05**2) * 4.6
    spokes_vol_m3 = 2.0 * math.pi * (0.92**2) * 8.6 + 2.0 * math.pi * (0.71**2) * 8.6
    total_vol_m3 = ring_vol_m3 + spine_vol_m3 + spokes_vol_m3
    print(
        f"Interior headroom: {headroom:.0f} mm | Floor area: {floor_area_m2:.1f} m^2 | "
        f"Ring vol: {ring_vol_m3:.1f} m^3 | Total pressurized vol: {total_vol_m3:.1f} m^3"
    )
    assert headroom == 3140.0

    # 8. Confirm cutaway builds and preserves exact outer envelope
    cut_doc = space_habitat_cutaway().shape
    cut_bb = cut_doc.bounding_box()
    assert abs(cut_bb.size.X - bb.size.X) < 1.0 and abs(cut_bb.size.Z - bb.size.Z) < 1.0
    print("ALL GEOMETRIC & KINEMATIC VERIFICATION CHECKS PASSED!")


if __name__ == "__main__":
    main()
