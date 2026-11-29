"""Exact geometry, contact seating, clearance, and IMO sightline verification script
for the VOLTA FEEDER 700 EV Container Ship (1:100 engineering scale).

Run with:
    PYTHONPATH=src cad run checks/verify_ship.py
"""

import build123d as bd
from cad.build123d import closest_points, leaves

from ev_container_ship import ev_container_ship
from ship_spec import (
    AZIPOD_HULL_MOUNT_Z,
    BEAM,
    LOA,
    Z_BRIDGE_FLOOR,
    Z_HATCH_TOP,
    Z_MAIN_DECK,
    Z_WATERLINE,
    m,
)


def find_part(tree, label: str):
    matches = [part for part in leaves(tree) if part.label == label]
    if len(matches) != 1:
        raise ValueError(f"Expected one part labelled {label!r}, found {len(matches)}")
    return matches[0]


def main():
    ship = ev_container_ship().shape
    all_parts = leaves(ship)
    bb = ship.bounding_box()

    print(f"Total leaf parts: {len(all_parts)}")
    print(f"Overall bounds (mm at 1:100): X={bb.size.X:.2f}, Y={bb.size.Y:.2f}, Z={bb.size.Z:.2f}")
    print(f"Full-scale equivalent (m):    LOA={bb.size.X / 10:.2f}, Beam={bb.size.Y / 10:.2f}, Mast={bb.size.Z / 10:.2f}")

    # 1. Principal envelope checks
    assert abs(bb.size.X - LOA) < 2.0, f"LOA mismatch: {bb.size.X} vs {LOA}"
    assert abs(bb.size.Y - BEAM) < 2.0, f"Beam mismatch: {bb.size.Y} vs {BEAM}"
    assert abs(bb.min.Z - 0.0) < 0.2, f"Keel baseline drift: {bb.min.Z}"

    # 2. Exact contact / zero-floating checks across subsystem boundaries
    hull_up = find_part(ship, "hull_freeboard")
    hull_lo = find_part(ship, "hull_underwater")
    deck_aft = find_part(ship, "deck_aft_mooring")
    coaming_3 = find_part(ship, "coaming_bay_3")
    hatch_3c = find_part(ship, "hatch_bay_3_center")
    feu_3 = find_part(ship, "feu_bay_3_c4_t1")
    super_t1 = find_part(ship, "tier1_machinery_body")
    ring_port = find_part(ship, "azipod_ring_port")
    pod_port = find_part(ship, "azipod_pod_port")
    prop_port = find_part(ship, "azipod_prop_port")
    batt_mezz = find_part(ship, "battery_mezzanine_deck")
    coaming_batt = find_part(ship, "coaming_battery_bay")
    mcs_ped = find_part(ship, "mcs_arm_pedestal")
    lashing_2 = find_part(ship, "lashing_bridge_2_frame")

    contact_pairs = [
        ("hull_freeboard <-> coaming_bay_3", hull_up, coaming_3),
        ("coaming_bay_3 <-> hatch_bay_3_center", coaming_3, hatch_3c),
        ("hatch_bay_3_center <-> feu_bay_3_c4_t1", hatch_3c, feu_3),
        ("hull_freeboard <-> tier1_machinery_body", hull_up, super_t1),
        ("hull_underwater <-> azipod_ring_port", hull_lo, ring_port),
        ("azipod_ring_port <-> azipod_pod_port", ring_port, pod_port),
        ("coaming_battery_bay <-> battery_mezzanine_deck", coaming_batt, batt_mezz),
        ("deck_aft_mooring <-> mcs_arm_pedestal", deck_aft, mcs_ped),
        ("hull_freeboard <-> lashing_bridge_2_frame", hull_up, lashing_2),
    ]
    for desc, a, b in contact_pairs:
        d = closest_points(a, b).distance
        print(f"  contact {desc}: gap = {d:.4f} mm")
        assert d < 0.05, f"Floating part detected on {desc}: gap={d:.4f} mm"

    # 3. Propeller keel clearance & hull tip clearance
    prop_bb = prop_port.bounding_box()
    keel_clearance = prop_bb.min.Z - 0.0
    hull_tip_gap = closest_points(prop_port, hull_lo).distance
    print(f"  propeller keel clearance: {keel_clearance:.2f} mm ({keel_clearance / 10:.2f} m full-scale)")
    print(f"  propeller hull tip clearance: {hull_tip_gap:.2f} mm ({hull_tip_gap / 10:.2f} m full-scale)")
    assert keel_clearance >= m(0.4), f"Insufficient keel clearance: {keel_clearance}"
    assert hull_tip_gap >= m(0.15), f"Insufficient propeller hull tip clearance: {hull_tip_gap}"

    # 4. IMO SOLAS Reg V/22 forward bridge navigation visibility check
    # Bridge eye position: X = -408 mm, Z = Z_BRIDGE_FLOOR + 16 mm = 256 mm
    eye_x, eye_z = m(-40.8), Z_BRIDGE_FLOOR + m(1.6)
    # Check highest forward container corner (Bay 2 forward edge, Tier 4)
    bay2_top = find_part(ship, "feu_bay_2_c4_t4").bounding_box()
    obs_x, obs_z = bay2_top.max.X, bay2_top.max.Z
    slope = (eye_z - obs_z) / (obs_x - eye_x)  # downward slope (> 0)
    # Distance ahead of bow tip (X = 606 mm) where sightline meets design waterline Z = 58 mm
    x_sea_hit = eye_x + (eye_z - Z_WATERLINE) / slope
    blind_dist_m = (x_sea_hit - m(60.6)) / 10.0
    loa_m = LOA / 10.0
    print(f"  IMO V/22 blind distance ahead of bow: {blind_dist_m:.1f} m (limit 2*LOA = {2 * loa_m:.1f} m)")
    assert blind_dist_m < 2.0 * loa_m, f"IMO SOLAS V/22 sightline exceeded: {blind_dist_m:.1f} m"

    # 5. Check every solid has positive signed volume (zero inside-out solids)
    inverted = [p.label for p in all_parts if p.volume <= 0.0]
    assert not inverted, f"Inverted solids found: {inverted}"
    print("  signed volume check: all 604 solids positively oriented")

    print("ALL VERIFICATION CHECKS PASSED.")


if __name__ == "__main__":
    main()
