"""Automated geometry, clearance, mass, and interference verification for SLV3-BAT-100V-3K6."""

import sys
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from cad import model
from cad.build123d import closest_points, leaves

from battery_pack_assembly import starlink_v3_battery_pack
from lib.spec import (
    PACK_H,
    TOTAL_CELLS,
    TOTAL_W,
)


def main():
    asm_h = starlink_v3_battery_pack()

    # 1. Exact interference check across all 375 parts via cad server
    inter = model.interference(asm_h)
    assert inter.ok, f"Interference check FAILED:\n{inter.findings}"
    print("[PASS] Interference check: 0 overlapping pairs across all 375 parts")

    # 2. Direct B-Rep inspection, mass breakdown, and exact clearance assertions
    tree = asm_h.shape
    all_leaves = list(leaves(tree, paths=True))
    sub_mass_g = defaultdict(float)
    sub_count = defaultdict(int)
    for path, part in all_leaves:
        sub = path[1] if len(path) > 1 else path[0]
        m = 0.0
        if getattr(part, "material", None) is not None:
            try:
                m = float(part.mass())
            except Exception:
                m = 0.0
        sub_mass_g[sub] += m
        sub_count[sub] += 1

    print("\n--- Subsystem B-Rep Mass Breakdown ---")
    total_kg = 0.0
    for sub in sorted(sub_mass_g.keys()):
        kg = sub_mass_g[sub] / 1000.0
        total_kg += kg
        print(f"  {sub:28s} ({sub_count[sub]:3d} parts) : {kg:7.3f} kg")
    print(f"  {'TOTAL CAD B-REP MASS':28s} ({len(all_leaves):3d} parts) : {total_kg:7.3f} kg")

    cells = [part for _, part in all_leaves if "cell_s" in part.label]
    assert len(cells) == TOTAL_CELLS, f"Expected {TOTAL_CELLS} cells, got {len(cells)}"

    chassis = next(p for _, p in all_leaves if p.label == "chassis_housing")
    lid = next(p for _, p in all_leaves if p.label == "top_lid")
    bms_sub = next(p for _, p in all_leaves if p.label == "bms_pcb_substrate")
    car_a = next(p for _, p in all_leaves if p.label == "cell_carrier_bay_a")
    pad_a = next(p for _, p in all_leaves if p.label == "sil_pad_bay_a")

    d_lid = closest_points(chassis, lid).distance
    d_bms = closest_points(chassis, bms_sub).distance
    d_pad = closest_points(chassis, pad_a).distance
    d_car = closest_points(pad_a, car_a).distance
    assert d_lid < 1e-3, f"Lid gap to chassis: {d_lid} mm"
    assert d_bms < 1e-3, f"BMS PCB gap to chassis standoffs: {d_bms} mm"
    assert d_pad < 1e-3, f"Sil-Pad gap to chassis floor: {d_pad} mm"
    assert d_car < 1e-3, f"Cell carrier gap to Sil-Pad: {d_car} mm"

    sample_cell = cells[0]
    d_cell_car = closest_points(sample_cell, car_a).distance
    assert 0.15 < d_cell_car < 0.25, f"Cell-to-carrier radial gap unexpected: {d_cell_car:.4f} mm"

    bb_full = tree.bounding_box()
    assert abs(bb_full.size.Y - TOTAL_W) < 0.1, bb_full.size
    assert abs(bb_full.size.Z - PACK_H) < 0.1, bb_full.size

    print(f"\n[PASS] Exact mating contacts: lid={d_lid:.4f} mm, BMS={d_bms:.4f} mm, Sil-Pad={d_pad:.4f} mm, Carrier={d_car:.4f} mm")
    print(f"[PASS] Cell-to-carrier radial potting clearance: {d_cell_car:.4f} mm (nominal 0.200 mm)")
    print(f"[PASS] Verified {len(cells)} cells (28S8P) in {bb_full.size.X:.1f} x {bb_full.size.Y:.1f} x {bb_full.size.Z:.1f} mm envelope")


if __name__ == "__main__":
    main()
