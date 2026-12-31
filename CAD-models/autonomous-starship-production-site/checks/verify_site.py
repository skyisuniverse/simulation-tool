"""Deterministic geometric verification checks for the Autonomous Starship Production Site.

Run with: cad run checks/verify_site.py
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from cad.build123d import leaves

from energy_systems import energy_campus_yard, megablock_unit
from ring_production_cell import ring_production_cell
from robots import humanoid_robot, welding_robot_6axis
from site_assembly import starship_production_site, starship_production_site_cutaway
from starship_vehicles import starship_upper_stage, super_heavy_booster


def check_bounds(handle, expected_x, expected_y, expected_z, tol_mm=150.0):
    shape = handle.shape
    bb = shape.bounding_box()
    sx, sy, sz = bb.size.X, bb.size.Y, bb.size.Z
    print(f"[CHECK] {handle.name:34s} | bounds = {sx:9.1f} x {sy:9.1f} x {sz:8.1f} mm | parts = {len(leaves(shape))}")
    assert abs(sx - expected_x) <= tol_mm, f"{handle.name} X={sx} != {expected_x}"
    assert abs(sy - expected_y) <= tol_mm, f"{handle.name} Y={sy} != {expected_y}"
    assert abs(sz - expected_z) <= tol_mm, f"{handle.name} Z={sz} != {expected_z}"


def main():
    # 1. Humanoid height ~1.77 m & grounded at Z=0
    h = humanoid_robot()
    bb_h = h.shape.bounding_box()
    assert abs(bb_h.min.Z) < 1.0, f"Humanoid not grounded: min.Z={bb_h.min.Z}"
    assert 1700.0 <= bb_h.size.Z <= 1800.0, f"Unexpected humanoid height: {bb_h.size.Z}"
    print(f"[PASS] humanoid_robot grounded at Z={bb_h.min.Z:.2f} mm, height={bb_h.size.Z:.1f} mm")

    # 2. Welding robot grounded at Z=0
    w = welding_robot_6axis()
    bb_w = w.shape.bounding_box()
    assert abs(bb_w.min.Z) < 1.0, f"Welding robot not grounded: min.Z={bb_w.min.Z}"
    print(f"[PASS] welding_robot_6axis grounded at Z={bb_w.min.Z:.2f} mm, reach X={bb_w.size.X:.1f} mm")

    # 3. Starship (52 m) & Super Heavy Booster (71 m) nominal dimensions
    ship = starship_upper_stage()
    bb_s = ship.shape.bounding_box()
    assert abs(bb_s.size.Z - 52055.0) < 100.0, f"Ship height {bb_s.size.Z}"
    print(f"[PASS] starship_upper_stage height={bb_s.size.Z / 1000:.2f} m, span={bb_s.size.X / 1000:.2f} m")

    booster = super_heavy_booster()
    bb_b = booster.shape.bounding_box()
    assert abs(bb_b.size.Z - 71000.0) < 50.0, f"Booster height {bb_b.size.Z}"
    print(f"[PASS] super_heavy_booster height={bb_b.size.Z / 1000:.2f} m, span={bb_b.size.X / 1000:.2f} m")

    # 4. Tesla Megablock 20 MWh modular skid footprint (18.6 m x 6.8 m)
    check_bounds(megablock_unit(), 18600.0, 6800.0, 3350.0, tol_mm=50.0)

    # 5. Ring Production Cell & Energy Campus Yard
    check_bounds(ring_production_cell(), 48000.0, 24000.0, 15100.0, tol_mm=200.0)
    check_bounds(energy_campus_yard(), 220000.0, 108000.0, 12200.0, tol_mm=250.0)

    # 6. Master Site & Cutaway Site envelopes (380 m x 260 m)
    full = starship_production_site()
    bb_f = full.shape.bounding_box()
    assert abs(bb_f.size.X - 380000.0) < 50.0
    assert abs(bb_f.size.Y - 260000.0) < 50.0
    assert 99000.0 <= bb_f.size.Z <= 102000.0
    print(f"[PASS] starship_production_site envelope = {bb_f.size.X/1000:.1f} x {bb_f.size.Y/1000:.1f} x {bb_f.size.Z/1000:.1f} m")

    cut = starship_production_site_cutaway()
    bb_c = cut.shape.bounding_box()
    assert abs(bb_c.size.X - 380000.0) < 50.0
    assert abs(bb_c.size.Y - 260000.0) < 50.0
    print(f"[PASS] starship_production_site_cutaway envelope = {bb_c.size.X/1000:.1f} x {bb_c.size.Y/1000:.1f} x {bb_c.size.Z/1000:.1f} m")
    print("\nALL GEOMETRIC VERIFICATION CHECKS PASSED.")


if __name__ == "__main__":
    main()
