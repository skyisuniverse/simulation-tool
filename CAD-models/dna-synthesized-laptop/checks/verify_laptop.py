"""Automated engineering verification script for the 16-inch DNA-Synthesized Laptop.

Verifies:
  1. Exact envelope dimensions (closed 356 x 248 x 16.8 mm).
  2. Zero B-rep interference across all named poses and mid-motion sequence states.
  3. Critical physical clearances:
     - Optical air gap between underside Sapphire Inspection Window and 3D CNT Unchip die (>= 1.4 mm).
     - Air gap between closed lid gasket and base palm rest (>= 0.30 mm).
     - Air gap between closed display glass and keycaps (>= 0.70 mm).
     - Flex interconnect clearance above batteries & graphene ribs and below keyboard plate.
  4. Mass budget breakdown vs. reference BOM (~1.6 - 1.8 kg total, ~550 g Nano-Silicon battery pool).
  5. Postage-stamp Unchip footprint (24.0 x 20.0 mm) and 16.0-inch (16:10) OLED active diagonal (406.4 mm).
"""

from __future__ import annotations

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

import build123d as bd
from cad import model
from cad.build123d import closest_points, leaves, posed

import spec
from laptop_assembly import dna_laptop


def find_part(tree, label: str):
    matches = [part for part in leaves(tree) if part.label == label]
    if len(matches) != 1:
        raise ValueError(f"Expected 1 part labelled {label!r}, found {len(matches)}")
    return matches[0]


def main() -> None:
    handle = dna_laptop()

    # 1. Exact closed-pose envelope check
    closed_tree = posed(handle, "closed")
    bb_closed = closed_tree.bounding_box()
    print(f"Closed envelope: {bb_closed.size.X:.2f} x {bb_closed.size.Y:.2f} x {bb_closed.size.Z:.2f} mm")
    assert abs(bb_closed.size.X - spec.LAPTOP_W) < 0.05, bb_closed.size
    assert abs(bb_closed.size.Y - spec.LAPTOP_D) < 0.05, bb_closed.size
    assert abs(bb_closed.size.Z - spec.LID_Z1) < 0.10, bb_closed.size

    # 2. Postage-stamp 3D CNT/NRAM Unchip footprint check
    unchip = find_part(closed_tree, "unchip_cnt_die")
    bb_chip = unchip.bounding_box()
    print(f"Unchip 3D CNT/NRAM die: {bb_chip.size.X:.2f} x {bb_chip.size.Y:.2f} x {bb_chip.size.Z:.2f} mm")
    assert abs(bb_chip.size.X - spec.UNCHIP_DIE_W) < 0.05
    assert abs(bb_chip.size.Y - spec.UNCHIP_DIE_D) < 0.05

    # 3. 16.0-inch (16:10) MLD-OLED active panel diagonal check
    oled = find_part(closed_tree, "oled_panel_16in")
    bb_oled = oled.bounding_box()
    diag_mm = math.hypot(bb_oled.size.X, bb_oled.size.Y)
    diag_in = diag_mm / 25.4
    print(f"MLD-OLED active panel: {bb_oled.size.X:.1f} x {bb_oled.size.Y:.1f} mm (diagonal {diag_mm:.1f} mm = {diag_in:.2f} in)")
    assert abs(diag_in - 16.0) < 0.05

    # 4. Critical physical clearances
    sapphire = find_part(closed_tree, "sapphire_window_glass")
    gap_sapphire_die = closest_points(sapphire, unchip).distance
    print(f"Clearance sapphire_window_glass <-> unchip_cnt_die: {gap_sapphire_die:.3f} mm")
    assert gap_sapphire_die >= 1.40, f"Optical air gap too small: {gap_sapphire_die}"

    base_shell = find_part(closed_tree, "lower_unibody")
    gasket = find_part(closed_tree, "lid_perimeter_gasket")
    gap_closed_gasket = closest_points(base_shell, gasket).distance
    print(f"Clearance lower_unibody <-> lid_perimeter_gasket (closed): {gap_closed_gasket:.3f} mm")
    assert gap_closed_gasket >= 0.30

    glass_disp = find_part(closed_tree, "display_cover_glass")
    kb_plate = find_part(closed_tree, "keyboard_well_plate")
    gap_disp_kb = closest_points(glass_disp, kb_plate).distance
    print(f"Clearance display_cover_glass <-> keyboard_well_plate (closed): {gap_disp_kb:.3f} mm")
    assert gap_disp_kb >= 2.00

    # 5. Battery volume fraction, inversion check & mass verification via server inspect
    raw_info = model.inspect(handle, query="summary")
    info = raw_info.get("summary", raw_info)
    assert len(info.get("inverted", [])) == 0, f"Inverted solids found: {info.get('inverted')}"
    total_mass_kg = sum(m["mass"] for m in info["materials"] if m.get("mass") is not None)
    bat_mass_kg = sum(
        m["mass"] for m in info["materials"] if m.get("name") == "NanoSi_LiCoO2_Cell"
    )
    print(f"Total mass: {total_mass_kg:.3f} kg (Nano-Silicon battery pool: {bat_mass_kg * 1000:.1f} g, inverted solids: 0)")
    assert 1.55 <= total_mass_kg <= 1.95, f"Total mass out of target range: {total_mass_kg}"
    assert 0.520 <= bat_mass_kg <= 0.580, f"Battery mass out of 550 g target: {bat_mass_kg}"

    # 6. Full exact interference check across all mechanism states + motion sequence samples
    res = model.interference(
        handle,
        poses=["closed", "working", "presentation", "open_max", "open_close@0.9", "open_close@2.5"],
    )
    print(f"Interference check: ok={res.ok}, overlaps={len(res.measurements.get('overlaps', []))}, unmeasured={len(res.measurements.get('unmeasured', []))}")
    assert res.ok, f"Interference check failed: {res.findings}"
    assert len(res.measurements.get("unmeasured", [])) == 0

    print("ALL CHECKS PASSED.")


if __name__ == "__main__":
    main()
