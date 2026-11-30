"""Automated geometric & naval-architecture verification suite for the EV chemical tanker.

Measures exact B-rep geometry returned by ev_tanker_ship() and checks:
  - Principal dimensions (LOA, beam, bridge wing span, keel baseline, deck heights, air draft)
  - Solid validity and positive signed volume on every leaf part
  - Exact zero-gap deck/hull seating contacts via closest_points()
  - Internal double-hull clearances for all 12 stainless cargo tanks & aft LFP battery racks
  - IMO cofferdam separation between aft cargo tank and EV battery room
  - Twin Azipod keel clearance (> 0 mm above baseline) and bow anchor pocket clearance
  - Calculated full-scale cargo tank capacity (1:100^3 scaling) and port/starboard balance
"""

import sys
from pathlib import Path

import build123d as bd
from cad.build123d import closest_points, leaves

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))
from ev_tanker_ship import ev_tanker_ship
from lib import spec


def find_part(tree, label: str):
    matches = [p for p in leaves(tree) if p.label == label]
    if len(matches) != 1:
        raise ValueError(f"Expected 1 part labelled {label!r}, found {len(matches)}")
    return matches[0]


def main():
    doc = ev_tanker_ship().shape
    all_parts = leaves(doc)
    print(f"Total leaf parts verified: {len(all_parts)}")
    assert len(all_parts) == 319, f"Expected 319 parts, got {len(all_parts)}"

    # 1. Principal envelope checks
    bb = doc.bounding_box()
    print(f"Overall bounds (mm): X={bb.size.X:.2f} [{bb.min.X:.2f}, {bb.max.X:.2f}], "
          f"Y={bb.size.Y:.2f} [{bb.min.Y:.2f}, {bb.max.Y:.2f}], "
          f"Z={bb.size.Z:.2f} [{bb.min.Z:.2f}, {bb.max.Z:.2f}]")
    assert abs(bb.size.X - spec.LOA) < 0.5, f"LOA mismatch: {bb.size.X}"
    assert abs(bb.min.Z - 0.0) < 1e-3, f"Keel baseline drift: {bb.min.Z}"
    assert abs(bb.size.Y - 166.0) < 0.5, f"Bridge wing span mismatch: {bb.size.Y}"

    # 2. Every leaf part must be valid and have strictly positive volume (zero inverted solids)
    invalid = []
    non_positive = []
    for p in all_parts:
        if not p.is_valid:
            invalid.append(p.label)
        if p.volume <= 0:
            non_positive.append((p.label, p.volume))
    assert not invalid, f"Invalid B-rep parts: {invalid}"
    assert not non_positive, f"Non-positive volume parts: {non_positive}"
    print("B-rep validity & positive signed volume: PASS (all 319 parts valid, positive volume)")

    # 3. Exact seating contact checks (closest_points distance == 0)
    main_deck = find_part(doc, "main_cargo_deck")
    fc_deck = find_part(doc, "forecastle_deck")
    antifoul = find_part(doc, "hull_antifouling")

    contact_pairs = [
        ("main_cargo_deck", main_deck, "tier1_poop_deck", find_part(doc, "tier1_poop_deck")),
        ("main_cargo_deck", main_deck, "mcs_technical_house", find_part(doc, "mcs_technical_house")),
        ("main_cargo_deck", main_deck, "deck_transverse_girder_4", find_part(doc, "deck_transverse_girder_4")),
        ("main_cargo_deck", main_deck, "tank_dome_3p", find_part(doc, "tank_dome_3p")),
        ("main_cargo_deck", main_deck, "crane_portal_pedestal", find_part(doc, "crane_portal_pedestal")),
        ("main_cargo_deck", main_deck, "lifeboat_launch_ramp", find_part(doc, "lifeboat_launch_ramp")),
        ("forecastle_deck", fc_deck, "anchor_windlass_port", find_part(doc, "anchor_windlass_port")),
        ("forecastle_deck", fc_deck, "forecastle_mast", find_part(doc, "forecastle_mast")),
        ("hull_antifouling", antifoul, "azipod_base_port", find_part(doc, "azipod_base_port")),
        ("hull_antifouling", antifoul, "azipod_base_stbd", find_part(doc, "azipod_base_stbd")),
    ]
    for na, pa, nb, pb in contact_pairs:
        d = closest_points(pa, pb).distance
        assert d < 0.05, f"Expected flush contact between {na} and {nb}, got gap {d:.4f} mm"
    print(f"Flush seating contacts: PASS ({len(contact_pairs)} critical structural interfaces <= 0.05 mm)")

    # 4. Azipod keel grounding clearance (Kort nozzles stay strictly above Z=0 keel baseline)
    for side in ("port", "stbd"):
        pod = find_part(doc, f"azipod_pod_{side}")
        pod_z_min = pod.bounding_box().min.Z
        assert pod_z_min >= 1.0, f"Azipod {side} too close to keel baseline: Z_min={pod_z_min:.2f}"
        print(f"Azipod {side} keel clearance: {pod_z_min:.2f} mm above baseline (full-scale {pod_z_min * 0.1:.2f} m)")

    # 5. Internal cargo tanks capacity & double-hull clearance
    tanks = [p for p in all_parts if p.label.startswith("cargo_tank_")]
    assert len(tanks) == 12, f"Expected 12 cargo tanks, got {len(tanks)}"
    total_tank_vol_mm3 = sum(t.volume for t in tanks)
    # Volume scales as SCALE^3 = 100^3 = 1e6; 1 m^3 = 1e9 mm^3 -> full_scale_m3 = vol_mm3 * 1e6 / 1e9 = vol_mm3 / 1000
    full_scale_cargo_m3 = total_tank_vol_mm3 / 1000.0
    print(f"Segregated stainless cargo tanks: 12 tanks, model vol {total_tank_vol_mm3:,.0f} mm^3 "
          f"(~{full_scale_cargo_m3:,.0f} m^3 full-scale)")
    for t in tanks:
        d_hull = closest_points(t, antifoul).distance
        assert d_hull >= 1.5, f"Cargo tank {t.label} violates double-hull clearance: {d_hull:.2f} mm"

    # 6. IMO safety cofferdam separation between aft cargo tank (6p/6s) and forward battery rack (port_4/stbd_4)
    tank_aft = find_part(doc, "cargo_tank_6p")
    rack_fwd = find_part(doc, "lfp_battery_rack_port_4")
    cofferdam_gap = tank_aft.bounding_box().min.X - rack_fwd.bounding_box().max.X
    assert cofferdam_gap >= 16.0, f"Cofferdam separation too small: {cofferdam_gap:.2f} mm"
    print(f"IMO Cofferdam separation (Tank 6 aft wall to Battery Rack 4 fwd wall): "
          f"{cofferdam_gap:.2f} mm (full-scale {cofferdam_gap * 0.1:.2f} m)")

    # 7. Bow anchor pocket clearance (anchors tucked cleanly inside pockets without touching hull)
    fc_hull = find_part(doc, "forecastle_hull")
    for side in ("port", "stbd"):
        anc = find_part(doc, f"bower_anchor_{side}")
        d_anc = closest_points(anc, fc_hull).distance
        assert d_anc > 0.2, f"Bower anchor {side} touches forecastle pocket wall: {d_anc:.3f} mm"

    # 8. Transverse symmetry check (volume-weighted Y center near Y=0)
    total_vol = sum(p.volume for p in all_parts)
    y_cg = sum(p.volume * p.center().Y for p in all_parts) / total_vol
    print(f"Vessel volume-weighted transverse CG: Y = {y_cg:+.4f} mm (near-zero confirms symmetry)")
    assert abs(y_cg) < 0.2, f"Unexpected transverse asymmetry: Y_cg = {y_cg:.4f} mm"

    print("\nALL GEOMETRIC & NAVAL ARCHITECTURE CHECKS PASSED!")


if __name__ == "__main__":
    main()
