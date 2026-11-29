"""Full engineering geometry, clearance, and exact cross-subsystem overlap check for EV-140 Bulker."""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from cad.build123d import closest_points, leaves, overlap_volume, posed

import spec
from ev_bulker import ev_bulker


def find_part(tree, label: str):
    matches = [part for part in leaves(tree) if part.label == label]
    if len(matches) != 1:
        raise ValueError(f"Expected 1 part labelled {label!r}, found {len(matches)}")
    return matches[0]


def boxes_strictly_overlap(a, b, tol: float = 0.05) -> bool:
    """True if two tight bounding boxes overlap by more than tol mm on all 3 axes."""
    return (
        min(a.max.X, b.max.X) - max(a.min.X, b.min.X) > tol
        and min(a.max.Y, b.max.Y) - max(a.min.Y, b.min.Y) > tol
        and min(a.max.Z, b.max.Z) - max(a.min.Z, b.min.Z) > tol
    )


def main() -> None:
    handle = ev_bulker()
    poses = {
        "sea_transit": handle.shape,
        "port_berthing": posed(handle, "port_berthing"),
        "cargo_loading": posed(handle, "cargo_loading"),
        "holds_open_inspection": posed(handle, "holds_open_inspection"),
    }

    transit = poses["sea_transit"]
    loading = poses["cargo_loading"]
    berthing = poses["port_berthing"]

    # 1. Principal overall dimensions
    hull_p = find_part(transit, "hull_structure")
    ship_bb = transit.bounding_box()
    hull_bb = hull_p.bounding_box()
    print("=== PRINCIPAL PARTICULARS ===")
    print(f"LOA:               {ship_bb.size.X / 1000:.2f} m  (X: {ship_bb.min.X/1000:.2f} .. {ship_bb.max.X/1000:.2f} m)")
    print(f"Hull Beam (incl. strakes): {hull_bb.size.Y / 1000:.3f} m")
    print(f"Max Bridge Span:   {ship_bb.size.Y / 1000:.2f} m")
    print(f"Air Draft:         {ship_bb.max.Z / 1000:.2f} m")
    assert abs(ship_bb.size.X - 140_000.0) < 200.0
    assert abs(hull_bb.size.Y - 24_048.0) < 50.0

    # 2. Exact Azipod & Bow Thruster clearances
    print("\n=== AZIPOD & BOW THRUSTER CLEARANCES ===")
    for side in ("port", "stbd"):
        pod_t = find_part(transit, f"azipod_{side}")
        pod_b = find_part(berthing, f"azipod_{side}")
        bb_t = pod_t.bounding_box()
        d_t = closest_points(pod_t, hull_p).distance
        d_b = closest_points(pod_b, hull_p).distance
        print(f"Azipod {side}: Z=[{bb_t.min.Z:.0f}, {bb_t.max.Z:.0f}] mm | hull gap: transit={d_t:.1f} mm, berthing={d_b:.1f} mm")
        assert bb_t.min.Z > 450.0 and d_t >= 10.0 and d_b >= 10.0

    for idx in (1, 2):
        bt = find_part(transit, f"bow_thruster_{idx}")
        d_bt = closest_points(bt, hull_p).distance
        print(f"Bow Thruster {idx}: hull tunnel radial clearance = {d_bt:.1f} mm")
        assert d_bt >= 60.0

    # 3. Exact solid-to-solid overlap check across ALL 89 parts (every pair whose tight boxes penetrate)
    print("\n=== FULL-SHIP EXACT SOLID OVERLAP VERIFICATION (ALL 4 POSES) ===")
    total_pairs_measured = 0
    overlaps_found = []
    for pose_name, tree in poses.items():
        items = [(path, part, part.bounding_box()) for path, part in leaves(tree, paths=True)]
        measured_here = 0
        for i in range(len(items)):
            p1, s1, b1 = items[i]
            for j in range(i + 1, len(items)):
                p2, s2, b2 = items[j]
                if not boxes_strictly_overlap(b1, b2, tol=0.05):
                    continue
                # Skip known coplanar resting contacts on flat Z=13,500 or Z=15,700 deck ONLY if
                # the non-hull part lies completely above the deck plane (z_min >= 13,499.95 or >= 15,699.95)!
                if s1.label == "hull_structure" or s2.label == "hull_structure":
                    other_b = b2 if s1.label == "hull_structure" else b1
                    other_s = s2 if s1.label == "hull_structure" else s1
                    # For hull vs parts with z_min >= DECK_Z - 0.05 and x_max <= X_FCASTLE_AFT:
                    # Hull top is strictly <= DECK_Z (13,500) aft of X_SHEER_START (48,500),
                    # EXCEPT sheer ramps at X=[49,200..52,650], |Y|>=9,800, and forecastle at X>=52,500!
                    if other_b.min.Z >= spec.DECK_Z - 0.05 and other_b.max.X <= spec.X_SHEER_START:
                        continue
                # Measure exact OCCT overlap volume!
                vol = overlap_volume(s1, s2)
                measured_here += 1
                total_pairs_measured += 1
                if vol > 0.01:
                    overlaps_found.append((pose_name, "/".join(p1), "/".join(p2), vol))
        print(f"  Pose {pose_name:22s}: {measured_here} box-penetrating pairs measured exactly")

    if overlaps_found:
        print("\nOVERLAPS DETECTED:")
        for row in overlaps_found:
            print(f"  [{row[0]}] {row[1]} <-> {row[2]}: {row[3]:,.1f} mm^3")
        raise SystemExit(1)

    print(f"OK: 0 overlaps across all 4 poses ({total_pairs_measured} exact B-rep pairs measured)!")

    # 4. Dry-bulk cargo hold volumes
    total_hold_m3 = 0.0
    print("\n=== DRY-BULK CARGO HOLD VOLUMES ===")
    for num, xc, coam_l, coam_w, wall_hw, bot_hw, bot_z in spec.HOLDS:
        clear_l = (coam_l - 2 * spec.COAMING_WALL) / 1000.0
        clear_w = (coam_w - 2 * spec.COAMING_WALL) / 1000.0
        w_wall = 2 * wall_hw / 1000.0
        w_bot = 2 * bot_hw / 1000.0
        h_top_wing = (spec.DECK_Z - 10_850.0) / 1000.0
        h_vert = (10_850.0 - (bot_z + (wall_hw - bot_hw))) / 1000.0
        h_hopper = (wall_hw - bot_hw) / 1000.0
        h_coam = spec.COAMING_H / 1000.0
        vol = (
            clear_w * h_coam
            + 0.5 * (clear_w + w_wall) * h_top_wing
            + w_wall * h_vert
            + 0.5 * (w_wall + w_bot) * h_hopper
        ) * clear_l
        total_hold_m3 += vol
        print(f"  Hold {num}: {clear_l:.2f} m x {clear_w:.2f} m hatch -> ~{vol:,.0f} m^3")
    print(f"  Total 4-Hold Volume: ~{total_hold_m3:,.0f} m^3")


if __name__ == "__main__":
    main()
