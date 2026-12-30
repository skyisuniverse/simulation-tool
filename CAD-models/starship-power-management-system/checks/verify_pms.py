"""Geometric, contact, clearance, kinematic, and mass verification for the
SpaceX Starship Power Management System (Super Heavy Booster + Upper Stage Ship).

Run with:
    PYTHONPATH=src cad run checks/verify_pms.py
"""

from cad import model
from cad.build123d import closest_points, leaves, overlap_volume, posed

import spec
from starship_pms_assembly import starship_power_management_system


def find_by_suffix(tree, suffix: tuple[str, ...]):
    matches = [part for path, part in leaves(tree, paths=True) if path[-len(suffix):] == suffix]
    if len(matches) != 1:
        raise ValueError(f"Expected 1 leaf matching suffix {suffix}, found {len(matches)}")
    return matches[0]


def main():
    handle = starship_power_management_system()
    tree = handle.shape

    # 1. Verify full-stack envelope dimensions
    bb = tree.bounding_box()
    print(f"Full Stack Bounds: X={bb.size.X:.1f} mm, Y={bb.size.Y:.1f} mm, Z={bb.size.Z:.1f} mm")
    assert abs(bb.size.Z - 122994.0) < 20.0, f"Unexpected stack height: {bb.size.Z}"
    assert bb.min.Z >= -1.0, f"Base below Z=0: {bb.min.Z}"

    # 2. Verify flush seating (distance == 0) of power units on decks & interstage umbilical mating
    aft_deck = find_by_suffix(tree, ("booster_aft_power_deck",))
    aft_batt_plate = find_by_suffix(tree, ("booster_aft_battery_1", "cold_plate_base"))
    d_aft = closest_points(aft_deck, aft_batt_plate).distance
    print(f"Booster Aft Battery #1 -> Aft Deck contact distance: {d_aft:.4f} mm")
    assert d_aft < 0.05, f"Booster aft battery floating by {d_aft} mm"

    fwd_deck = find_by_suffix(tree, ("booster_fwd_power_deck",))
    tmr_frame = find_by_suffix(tree, ("booster_tmr_avionics_rack", "avionics_rack_frame"))
    d_tmr = closest_points(fwd_deck, tmr_frame).distance
    print(f"Booster TMR Avionics Rack -> Fwd Deck contact distance: {d_tmr:.4f} mm")
    assert d_tmr < 0.05, f"Booster TMR rack floating by {d_tmr} mm"

    pay_deck = find_by_suffix(tree, ("ship_primary_power_deck",))
    ship_batt_plate = find_by_suffix(tree, ("ship_primary_battery_1", "cold_plate_base"))
    d_pay = closest_points(pay_deck, ship_batt_plate).distance
    print(f"Ship Primary Battery #1 -> Payload Deck contact distance: {d_pay:.4f} mm")
    assert d_pay < 0.05, f"Ship primary battery floating by {d_pay} mm"

    # 3. Verify Booster-to-Ship Interstage Breakaway Umbilical flush mating when stacked & 8000 mm gap at hot_staging
    hs_plug = find_by_suffix(tree, ("interstage_umbilical_stbd", "interstage_hv_plug_1"))
    ship_rec = find_by_suffix(tree, ("ship_interstage_receptacle_stbd",))
    d_umb_stacked = closest_points(hs_plug, ship_rec).distance
    ov_umb_stacked = overlap_volume(hs_plug.solids()[0], ship_rec.solids()[0])
    print(f"Interstage Umbilical (stacked): contact={d_umb_stacked:.4f} mm, overlap={ov_umb_stacked:.4f} mm^3")
    assert d_umb_stacked < 0.05, f"Interstage umbilical gap when stacked: {d_umb_stacked}"
    assert ov_umb_stacked < 0.01, f"Interstage umbilical overlap when stacked: {ov_umb_stacked}"

    # Verify Booster Hot-Stage Ring -> Ship Hull clean mating without overlap
    hs_ring = find_by_suffix(tree, ("booster_hot_stage_ring",))
    ship_hull = find_by_suffix(tree, ("ship_hull_shell",))
    d_stage = closest_points(hs_ring, ship_hull).distance
    ov_stage = overlap_volume(hs_ring.solids()[0], ship_hull.solids()[0])
    print(f"Hot-Stage Ring -> Ship Hull (stacked): contact={d_stage:.4f} mm, overlap={ov_stage:.4f} mm^3")
    assert d_stage < 0.05, f"Stage interface gap: {d_stage}"
    assert ov_stage < 0.01, f"Stage interface overlap: {ov_stage}"

    # Verify Ship RVac engines clear Booster Hot-Stage Blast Dome when stacked
    hs_dome = find_by_suffix(tree, ("booster_hot_stage_blast_dome",))
    rvac_1 = find_by_suffix(tree, ("ship_raptor_rvac_1",))
    d_rvac = closest_points(hs_dome, rvac_1).distance
    print(f"Ship RVac #1 -> Booster Hot-Stage Blast Dome clearance: {d_rvac:.1f} mm")
    assert d_rvac > 500.0, f"RVac too close to blast dome: {d_rvac} mm"

    # 4. Verify Kinematics at hot_staging (8000 mm stage separation) & reentry_glide (12000 mm sep)
    hot_tree = posed(handle, "hot_staging")
    hs_plug_hot = find_by_suffix(hot_tree, ("interstage_umbilical_stbd", "interstage_hv_plug_1"))
    ship_rec_hot = find_by_suffix(hot_tree, ("ship_interstage_receptacle_stbd",))
    d_umb_hot = closest_points(hs_plug_hot, ship_rec_hot).distance
    print(f"Interstage Umbilical (hot_staging): separation gap={d_umb_hot:.1f} mm")
    assert abs(d_umb_hot - 8000.0) < 5.0, f"Expected 8000 mm separation, got {d_umb_hot}"

    glide_tree = posed(handle, "reentry_glide")
    bb_glide = glide_tree.bounding_box()
    print(f"Reentry Glide Bounds: Z={bb_glide.size.Z:.1f} mm (expected ~134,994 mm)")
    assert abs(bb_glide.size.Z - (bb.size.Z + 12000.0)) < 25.0

    # 5. Summary inventory & mass report via cad.model.inspect
    info = model.inspect(handle, "starship_power_management_system")
    print(f"\nAssembly Inspection: volume={info.get('volume', 0):,.0f} mm^3, mass={info.get('mass', 0):,.1f} kg")
    print("ALL VERIFICATION CHECKS PASSED!")


if __name__ == "__main__":
    main()
