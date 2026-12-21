"""Fast, exact B-rep cross-subsystem interference & clearance audit for Helias-5 Stellarator.

Strategy:
1. Precomputes tight exact bounding boxes ONCE per part.
2. Focuses on Period 2 (which has full cryostat + VV + divertors + ports + 8 coils +
   CSR + brackets + struts + PF spiders + legs) vs Periods 1, 2, 3 and global 360-deg parts.
3. Skips intra-subsystem pairs already certified 0-overlap by `cad model interference`,
   while ALSO checking `vacuum_ports` internal pairs.
4. Uses exact OCCT `closest_points` to rule out pairs with > 0.01 mm air gap in milliseconds,
   and exact OCCT `overlap_volume` on every contacting pair!
"""

import sys
import time
from pathlib import Path

import build123d as bd
from cad.build123d import closest_points, leaves, overlap_volume

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))
from stellarator import stellarator_full


def subsystem_of(path_str: str) -> str:
    parts = path_str.split("/")
    return parts[1] if len(parts) > 1 else parts[0]


def period_of(path_str: str) -> int | None:
    for p in range(1, 6):
        if any(k in path_str for k in ("pf_col_", "pf_beam_", "pf_clamp_")):
            return None
        if (
            f"_p{p}/" in path_str
            or f"_p{p}_" in path_str
            or path_str.endswith(f"_{p}")
            or f"_{p}/" in path_str
        ):
            return p
    return None


def main():
    t0 = time.time()
    doc = stellarator_full().shape
    all_leaves = [("/".join(p), s) for p, s in leaves(doc, paths=True)]
    print(f"Loaded stellarator_full: {len(all_leaves)} leaf parts in {time.time()-t0:.2f}s", flush=True)

    # Filter to Period 2 + Global parts, and check against Period 1/2/3 + Global
    # Note: for PF spider cols/beams/clamps (1..10), keep indices 1..6 (spanning periods 1..3)
    def keep_in_neighborhood(p_str: str) -> bool:
        per = period_of(p_str)
        if per is not None:
            return per in (1, 2, 3)
        for idx in (7, 8, 9, 10):
            if p_str.endswith(f"_{idx}"):
                return False
        return True

    def is_target(p_str: str) -> bool:
        per = period_of(p_str)
        if per == 2:
            return True
        if per is None:
            for idx in (1, 2, 5, 6, 7, 8, 9, 10):
                if p_str.endswith(f"_{idx}"):
                    return False
            return True
        return False

    relevant = [(p, s) for p, s in all_leaves if keep_in_neighborhood(p)]
    targets = [(p, s) for p, s in relevant if is_target(p)]
    print(f"Precomputing tight bounding boxes for {len(relevant)} nearby parts...", flush=True)
    t_bb = time.time()
    tbbs = {p: s.bounding_box(optimal=True) for p, s in relevant}
    solids = {p: s.solids()[0] for p, s in relevant}
    print(f"Done in {time.time()-t_bb:.2f}s. Testing {len(targets)} Period-2/global targets...", flush=True)

    # Intra-subsystem pairs already certified by `cad model interference`:
    certified_intra = {
        "modular_coil_cage",
        "pf_trim_coils",
        "coil_support_structure",
        "vacuum_vessel",
        "cryostat_and_supports",
    }

    overlaps = []
    tested_dist = 0
    tested_vol = 0
    seen = set()

    for pa, _ in targets:
        sub_a = subsystem_of(pa)
        ba = tbbs[pa]
        for pb, _ in relevant:
            if pa == pb:
                continue
            key = (pa, pb) if pa < pb else (pb, pa)
            if key in seen:
                continue
            seen.add(key)

            sub_b = subsystem_of(pb)
            if sub_a == sub_b and sub_a in certified_intra:
                continue
            # Intentional nested plasma core inside translucent LCFS
            if {"plasma_lcfs", "plasma_core"} == {pa.split("/")[-1], pb.split("/")[-1]}:
                continue

            bb = tbbs[pb]
            if (
                ba.max.X < bb.min.X or bb.max.X < ba.min.X
                or ba.max.Y < bb.min.Y or bb.max.Y < ba.min.Y
                or ba.max.Z < bb.min.Z or bb.max.Z < ba.min.Z
            ):
                continue

            tested_dist += 1
            d = closest_points(solids[pa], solids[pb]).distance
            if d > 0.01:
                continue

            tested_vol += 1
            vol = overlap_volume(solids[pa], solids[pb])
            if vol > 0.05:
                overlaps.append((vol, pa, pb))
                print(f"  OVERLAP {vol:10.2f} mm^3: {pa}  <-->  {pb}", flush=True)

    print(
        f"\nMeasured distance on {tested_dist} touching-box cross-subsystem pairs, "
        f"exact volume on {tested_vol} contacting pairs in {time.time()-t0:.1f}s.",
        flush=True,
    )
    print(f"Total unexpected overlaps (> 0.05 mm^3): {len(overlaps)}", flush=True)

    def get_one(substr):
        m = [solids[p] for p, _ in relevant if substr in p]
        assert m, f"Missing part matching {substr}"
        return m[0]

    print("\n=== Key Engineering Clearances & Mating Contacts ===", flush=True)
    pairs_to_measure = [
        ("Plasma LCFS <-> VV sector 2 (min gap)", "plasma_lcfs", "vv_sector_2"),
        ("Plasma LCFS <-> Divertor upper 2", "plasma_lcfs", "divertor_upper_2/divertor_target"),
        ("VV sector 2 <-> Coil p2_1 winding pack", "vv_sector_2", "coil_p2_1/hts_winding_pack"),
        ("VV sector 2 <-> Coil p2_4 winding pack", "vv_sector_2", "coil_p2_4/hts_winding_pack"),
        ("Main EQ port p2 <-> Coil p2_4 casing", "ports_p2/port_eq_main/port_eq_main_duct", "coil_p2_4/structural_casing"),
        ("Oblique UP port p2 <-> Coil p2_6 casing", "ports_p2/port_oblique_up/port_oblique_up_duct", "coil_p2_6/structural_casing"),
        ("Vert UP port p2 <-> Coil p2_6 casing", "ports_p2/port_vert_up/port_vert_up_duct", "coil_p2_6/structural_casing"),
        ("Vert UP port p2 <-> PF coil upper", "ports_p2/port_vert_up/port_vert_up_duct", "pf_coil_upper"),
        ("CSR sector 2 <-> CSR pedestal p2_1 (seat)", "csr_sector_2", "csr_pedestal_p2_1"),
        ("Base plinth <-> Outer leg p2_1 (seat)", "base_plinth_ring", "outer_leg_p2_1"),
        ("Cryostat sector 2 <-> Outer leg p2_1 (seat)", "cryostat_sector_2", "outer_leg_p2_1"),
        ("Cryostat sector 2 <-> Main EQ port p2 (hole)", "cryostat_sector_2", "ports_p2/port_eq_main/port_eq_main_duct"),
    ]
    for desc, sub_a, sub_b in pairs_to_measure:
        d = closest_points(get_one(sub_a), get_one(sub_b)).distance
        print(f"  {desc:48s}: {d:6.2f} mm", flush=True)

    assert len(overlaps) == 0, f"Found {len(overlaps)} unexpected overlaps!"
    print("\nALL CROSS-SUBSYSTEM INTERFERENCE CHECKS PASSED (0 OVERLAPS)!", flush=True)


if __name__ == "__main__":
    main()
