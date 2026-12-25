"""Quantitative geometry, kinematic envelope, clearance, and exact B-rep interference verification
for SpaceX Starship Block 3 (V3) with Aether-9 Deployable Positive-Energy Warp Drive.

Run with:
    PYTHONPATH=src cad run checks/verify_warp_starship.py
"""

import sys
import time
from pathlib import Path

SRC_DIR = Path(__file__).resolve().parent.parent / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

import build123d as bd
from cad import model
from cad.build123d import closest_points, leaves, overlap_volume, posed

import spec
from starship_warp_assembly import starship_v3_warp_drive


def check_exact_interference(tree, pose_name: str, tol_mm3: float = 0.01) -> tuple[int, list]:
    """Check EVERY solid pair whose loose bounding boxes meet using exact OCCT overlap_volume."""
    part_entries = []
    for path, part in leaves(tree, paths=True):
        full_name = "/".join(path)
        for s_idx, solid in enumerate(part.solids()):
            lbl = full_name if len(part.solids()) == 1 else f"{full_name}[{s_idx}]"
            part_entries.append((lbl, solid, solid.bounding_box(optimal=False)))

    n = len(part_entries)
    checked = 0
    overlaps = []
    for i in range(n):
        lbl_a, sol_a, bb_a = part_entries[i]
        for j in range(i + 1, n):
            lbl_b, sol_b, bb_b = part_entries[j]
            if not bb_a.overlaps(bb_b):
                continue
            checked += 1
            vol = overlap_volume(sol_a, sol_b)
            if vol > tol_mm3:
                overlaps.append((lbl_a, lbl_b, vol))
    return checked, overlaps


def verify_fault_detection_self_test():
    """Confirm the exact interference checker catches a planted overlap before trusting its pass."""
    a = bd.Box(100, 100, 100)
    b = bd.Pos(95, 0, 0) * bd.Box(100, 100, 100)  # 5 x 100 x 100 = 50,000 mm^3 planted overlap
    a.label, b.label = "plate_a", "plate_b"
    fault_tree = bd.Compound(children=[a, b], label="fault_test")
    _, overlaps = check_exact_interference(fault_tree, "self_test")
    assert len(overlaps) == 1 and abs(overlaps[0][2] - 50_000.0) < 1.0, overlaps
    print(f"Self-test PASSED: planted 50,000 mm^3 fault caught ({overlaps[0][2]:.1f} mm^3)")


def main():
    t0 = time.time()
    verify_fault_detection_self_test()

    handle = starship_v3_warp_drive()
    print(f"\n=== MODEL HANDLE ===")
    print(f"ID:   {handle.id}")
    print(f"View: {handle.url}")

    # 1. Exact B-rep interference audit across ALL 4 operational poses (338 parts)
    print("\n=== EXACT B-REP INTERFERENCE AUDIT (ALL 338 PARTS x 4 POSES) ===")
    total_pairs_checked = 0
    pose_trees = {}
    for pose_name in ("deployed", "half_unfold", "extended", "stowed"):
        tp = time.time()
        tree = posed(handle, pose_name)
        pose_trees[pose_name] = tree
        checked, overlaps = check_exact_interference(tree, pose_name)
        total_pairs_checked += checked
        print(f"  pose '{pose_name:11s}': {checked:4d} candidate pairs measured in {time.time()-tp:.2f}s -> {len(overlaps)} overlaps")
        for la, lb, vol in overlaps:
            print(f"    OVERLAP: {la} <-> {lb}: {vol:.1f} mm^3")
        assert len(overlaps) == 0, f"Found {len(overlaps)} overlaps in pose {pose_name}!"

    # 2. Verify DEPLOYED pose geometry & ring circularity
    deployed_tree = pose_trees["deployed"]
    dep_arcs = [
        s for p, s in leaves(deployed_tree, paths=True)
        if "toroidal_arc_" in "/".join(p) and s.label == "arc_structural_duct"
    ]
    assert len(dep_arcs) == 8
    arc_xs = [b for s in dep_arcs for b in (s.bounding_box().min.X, s.bounding_box().max.X)]
    arc_ys = [b for s in dep_arcs for b in (s.bounding_box().min.Y, s.bounding_box().max.Y)]
    ring_od_x = max(arc_xs) - min(arc_xs)
    ring_od_y = max(arc_ys) - min(arc_ys)

    couplers = {
        path[1]: s
        for path, s in leaves(deployed_tree, paths=True)
        if s.label == "phase_lock_coupler"
    }
    gap_0 = closest_points(couplers["toroidal_arc_q1_cw"], couplers["toroidal_arc_q4_ccw"]).distance
    gap_90 = closest_points(couplers["toroidal_arc_q1_ccw"], couplers["toroidal_arc_q2_cw"]).distance
    gap_180 = closest_points(couplers["toroidal_arc_q2_ccw"], couplers["toroidal_arc_q3_cw"]).distance
    gap_270 = closest_points(couplers["toroidal_arc_q3_ccw"], couplers["toroidal_arc_q4_cw"]).distance

    print("\n=== DEPLOYED WARP-CRUISE ENVELOPE ===")
    print(f"Toroidal Ring OD (X x Y):      {ring_od_x:.1f} x {ring_od_y:.1f} mm (target 12,960.0 mm)")
    print(f"Phase-lock gaps (0/90/180/270): {gap_0:.2f} / {gap_90:.2f} / {gap_180:.2f} / {gap_270:.2f} mm")
    assert abs(ring_od_x - 12_960.0) < 2.0, ring_od_x
    assert abs(ring_od_y - 12_960.0) < 2.0, ring_od_y
    for g in (gap_0, gap_90, gap_180, gap_270):
        assert 15.0 < g < 25.0, g

    # 3. Verify STOWED pose flush 9.0 m Starship Block 3 mold line & internal clearances
    stowed_tree = pose_trees["stowed"]
    stowed_skins = [s for _, s in leaves(stowed_tree, paths=True) if s.label == "conformal_aero_skin"]
    stowed_tps = [s for _, s in leaves(stowed_tree, paths=True) if s.label == "conformal_tps_armor"]
    max_skin_x = max(max(abs(s.bounding_box().min.X), abs(s.bounding_box().max.X)) for s in stowed_skins)
    max_skin_y = max(max(abs(s.bounding_box().min.Y), abs(s.bounding_box().max.Y)) for s in stowed_skins)
    max_tps_y = max(s.bounding_box().max.Y for s in stowed_tps)

    stowed_arcs = [s for p, s in leaves(stowed_tree, paths=True) if "toroidal_arc_" in "/".join(p) and s.label == "arc_structural_duct"]
    stowed_coils = [s for _, s in leaves(stowed_tree, paths=True) if s.label.startswith("frc_ybco_coil_")]
    stowed_caps = [s for _, s in leaves(stowed_tree, paths=True) if s.label.startswith("soliton_cap_bank_")]
    stowed_longs = [s for _, s in leaves(stowed_tree, paths=True) if s.label.startswith("bay_longeron_")]
    raptor_vacs = [s for _, s in leaves(stowed_tree, paths=True) if s.label.startswith("raptor3_vac_")]
    aft_dome = [s for _, s in leaves(stowed_tree, paths=True) if s.label == "aft_thrust_bulkhead_dome"][0]

    min_arc_coil = min(closest_points(a, c).distance for a in stowed_arcs for c in stowed_coils)
    min_arc_cap = min(closest_points(a, c).distance for a in stowed_arcs for c in stowed_caps)
    min_arc_long = min(closest_points(a, l).distance for a in stowed_arcs for l in stowed_longs)
    min_rvac_dome = min(closest_points(r, aft_dome).distance for r in raptor_vacs)

    print("\n=== STOWED LAUNCH & MACH 25 REENTRY ENVELOPE ===")
    print(f"Conformal stainless max |X|, |Y|:  {max_skin_x:.1f}, {max_skin_y:.1f} mm (hull R = {spec.HULL_RADIUS:.1f} mm)")
    print(f"Conformal windward TPS max +Y:     {max_tps_y:.1f} mm (TPS R = {spec.TPS_OUTER_RADIUS:.1f} mm)")
    print(f"Stowed arc-to-fusion-coil gap:     {min_arc_coil:.1f} mm")
    print(f"Stowed arc-to-capacitor gap:       {min_arc_cap:.1f} mm")
    print(f"Stowed arc-to-longeron gap:        {min_arc_long:.1f} mm")
    print(f"Raptor 3 RVac-to-thrust-dome gap:  {min_rvac_dome:.1f} mm")

    assert max_skin_x <= spec.HULL_RADIUS + 1.0
    assert max_skin_y <= spec.HULL_RADIUS + 1.0
    assert max_tps_y <= spec.TPS_OUTER_RADIUS + 1.0
    assert min_arc_coil > 500.0
    assert min_arc_cap > 300.0
    assert min_arc_long > 500.0
    assert min_rvac_dome > 100.0

    print(f"\nALL CHECKS PASSED ({total_pairs_checked} exact B-rep solid pairs verified, 0 overlaps, {time.time()-t0:.2f}s)!")


if __name__ == "__main__":
    main()
