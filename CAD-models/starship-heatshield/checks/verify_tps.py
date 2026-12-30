"""Quantitative geometric verification checks for the SpaceX Starship Heatshield CAD models.

Verifies:
1. Full-scale hexagonal tile envelope (240 mm flat-to-flat x 33 mm thick) and lightweighting mass reduction.
2. Exact 3-pin stud seating on the curved R = 4500 mm 304L stainless steel hull skin (zero gap, zero overlap).
3. Positive mechanical radial and axial clearances between mounting studs, ceramic thermal collars,
   ablative/blanket clearance holes, and 4-finger Inconel spring retainer clips.
4. Inter-tile thermal expansion clearance between adjacent crunchwrap-wrapped hexagonal tiles on
   the curved 9 m Starship barrel.
5. Full-vehicle Starship Block 2 TPS coverage envelope dimensions (9 m diameter x 52.1 m height, 17 m aft span).
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

import build123d as bd
from cad.build123d import closest_points, leaves, overlap_volume, posed

import spec
from starship_heatshield import starship_heatshield
from starship_tps_overview import starship_tps_coverage
from tile import hex_tile, tile_assembly
from tile_closeup import tile_pin_mechanism


def find_part(tree, label: str):
    matches = [part for part in leaves(tree) if part.label == label]
    if len(matches) != 1:
        raise ValueError(f"Expected one part labelled {label!r}, found {len(matches)}")
    return matches[0]


def check_tile_geometry():
    t = hex_tile().shape
    bb = t.bounding_box()
    assert abs(bb.size.Y - spec.TILE_FLAT_TO_FLAT) < 0.05, f"Tile flat-to-flat {bb.size.Y} != {spec.TILE_FLAT_TO_FLAT}"
    assert abs(bb.size.Z - spec.TILE_THICKNESS) < 0.05, f"Tile thickness {bb.size.Z} != {spec.TILE_THICKNESS}"
    solid_hex_vol = (math.sqrt(3.0) / 2.0) * spec.TILE_FLAT_TO_FLAT**2 * spec.TILE_THICKNESS
    hollow_ratio = 1.0 - (t.volume / solid_hex_vol)
    assert 0.30 < hollow_ratio < 0.55, f"Unexpected waffle hollow ratio {hollow_ratio:.3f}"
    print(f"[PASS] hex_tile: {bb.size.Y:.2f} mm flat-to-flat x {bb.size.Z:.2f} mm thick, "
          f"vol={t.volume/1e3:.1f} cm^3 ({hollow_ratio*100:.1f}% mass saved by backside waffle & pockets)")


def check_closeup_mechanism():
    doc = tile_pin_mechanism().shape
    hull = find_part(doc, "hull_skin_304l")
    ablative = find_part(doc, "ablative_layer")
    blanket = find_part(doc, "thermal_blanket")
    crunchwrap = find_part(doc, "crunchwrap_seal")
    stud1 = find_part(doc, "stud_1")
    stud2 = find_part(doc, "stud_2")
    collar1 = find_part(doc, "collar_1")
    clips = [p for p in leaves(doc) if p.label == "retainer_clip"]
    assert len(clips) == 3

    # Studs must seat tangentially on the 304L hull skin (distance == 0, overlap == 0)
    for s in (stud1, stud2):
        d = closest_points(hull, s).distance
        ov = overlap_volume(hull.solid(), s.solid())
        assert d < 0.02, f"{s.label} floats {d:.4f} mm from hull"
        assert ov < 1e-3, f"{s.label} overlaps hull by {ov:.4f} mm^3"

    # Ablative & blanket stack contact + positive clearance to collars & crunchwrap
    assert closest_points(hull, ablative).distance < 1e-3
    assert closest_points(ablative, blanket).distance < 1e-3
    d_collar_blanket = closest_points(blanket, collar1).distance
    assert 0.25 < d_collar_blanket < 1.2, f"Collar-to-blanket radial clearance {d_collar_blanket:.3f} mm"
    d_crunch_blanket = closest_points(blanket, crunchwrap).distance
    assert 0.30 < d_crunch_blanket < 1.0, f"Crunchwrap-to-blanket standoff {d_crunch_blanket:.3f} mm"

    # Spring retainer clip radial float clearance to stud locking groove
    d_clip_stud = closest_points(stud1, clips[0]).distance
    assert 0.15 < d_clip_stud < 0.60, f"Retainer clip to stud clearance {d_clip_stud:.3f} mm"

    # Verify service_removed pose lifts tile cleanly by 110 mm
    removed = posed(tile_pin_mechanism(), "service_removed")
    tile_inst = find_part(doc, "hex_tile")
    tile_rem = find_part(removed, "hex_tile")
    travel = tile_rem.bounding_box().min.X - tile_inst.bounding_box().min.X
    assert abs(travel - 110.0) < 0.05, f"LinearJoint travel {travel:.3f} mm != 110.0"

    print(f"[PASS] tile_pin_mechanism: stud-hull tangent (0.00 mm), collar-blanket clearance={d_collar_blanket:.2f} mm, "
          f"crunchwrap-blanket clearance={d_crunch_blanket:.2f} mm, spring-clip float={d_clip_stud:.2f} mm, "
          f"service_removed travel={travel:.1f} mm")


def check_curved_panel_array():
    doc = starship_heatshield().shape
    # Measure minimum 3D clearance between two adjacent installed hex tiles (c2_r0 and c3_r0)
    tiles_by_path = {
        path[-2]: part
        for path, part in leaves(doc, paths=True)
        if part.label == "hex_tile" and len(path) >= 2
    }
    seals_by_path = {
        path[-2]: part
        for path, part in leaves(doc, paths=True)
        if part.label == "crunchwrap_seal" and len(path) >= 2
    }
    t_a = tiles_by_path["tile_c2_rp0"]
    t_b = tiles_by_path["tile_c2_rp1"]
    t_diag = tiles_by_path["hero_inspection_tile"]

    d_vert = closest_points(t_a, t_b).distance
    d_diag = closest_points(t_a, t_diag).distance
    d_seal_vert = closest_points(seals_by_path["tile_c2_rp0"], seals_by_path["tile_c2_rp1"]).distance
    d_seal_diag = closest_points(seals_by_path["tile_c2_rp0"], seals_by_path["hero_inspection_tile"]).distance

    assert 3.0 <= d_vert <= 4.0, f"Vertical inter-tile gap {d_vert:.3f} mm"
    assert 3.0 <= d_diag <= 4.5, f"Diagonal curved inter-tile gap {d_diag:.3f} mm"
    assert d_seal_vert >= 0.4, f"Vertical crunchwrap clearance {d_seal_vert:.3f} mm"
    assert d_seal_diag >= 0.4, f"Diagonal crunchwrap clearance {d_seal_diag:.3f} mm"

    # Verify hero tile LinearJoint lifts cleanly along its exact curved-hull normal
    inspected = posed(starship_heatshield(), "tile_inspection")
    hero_flight = t_diag.bounding_box().center()
    hero_pulled = [
        part for path, part in leaves(inspected, paths=True)
        if part.label == "hex_tile" and "hero_inspection_tile" in path
    ][0].bounding_box().center()
    pull_dist = (hero_pulled - hero_flight).length
    assert abs(pull_dist - 125.0) < 0.1, f"Hero tile pull distance {pull_dist:.2f} mm != 125.0"

    print(f"[PASS] starship_heatshield: vertical tile gap={d_vert:.2f} mm (crunchwrap clr={d_seal_vert:.2f} mm), "
          f"diagonal curved tile gap={d_diag:.2f} mm (crunchwrap clr={d_seal_diag:.2f} mm), "
          f"hero_tile_pull={pull_dist:.1f} mm")


def check_vehicle_overview():
    doc = starship_tps_coverage().shape
    hull = find_part(doc, "starship_hull_304l")
    tps = find_part(doc, "windward_tps_shell")
    bb_hull = hull.bounding_box()
    bb_all = doc.bounding_box()
    assert abs(bb_hull.size.X - 9000.0) < 2.0, bb_hull.size
    assert abs(bb_hull.size.Z - 52100.0) < 2.0, bb_hull.size
    assert abs(bb_all.size.Y - 17000.0) < 20.0, bb_all.size
    d_tps = closest_points(hull, tps).distance
    assert 10.0 <= d_tps <= 20.0, f"Overview TPS shell standoff {d_tps:.2f} mm"
    print(f"[PASS] starship_tps_coverage: hull={bb_hull.size.X/1e3:.2f} m dia x {bb_hull.size.Z/1e3:.2f} m tall, "
          f"aft span={bb_all.size.Y/1e3:.2f} m, TPS standoff={d_tps:.1f} mm")


if __name__ == "__main__":
    check_tile_geometry()
    check_closeup_mechanism()
    check_curved_panel_array()
    check_vehicle_overview()
    print("\nALL STARSHIP HEATSHIELD GEOMETRIC CHECKS PASSED.")
