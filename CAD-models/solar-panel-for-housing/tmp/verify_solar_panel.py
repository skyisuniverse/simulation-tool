"""Verification script for the 440 W solar panel and pitched-roof installation."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

import build123d as bd
from cad.build123d import closest_points, leaves

import spec
from racking import racking_assembly, roof_deck_section
from solar_panel import solar_panel


def find_part(tree, label):
    matches = [part for part in leaves(tree) if part.label == label]
    if len(matches) != 1:
        raise ValueError(f"Expected one part labelled {label!r}, found {len(matches)}")
    return matches[0]


def main():
    panel = solar_panel().shape
    racking = racking_assembly().shape
    deck = roof_deck_section().shape

    # 1. Verify standalone solar panel outer dimensions
    p_bb = panel.bounding_box()
    assert abs(p_bb.size.X - 1722.0) < 1e-3, f"Length mismatch: {p_bb.size.X}"
    assert abs(p_bb.size.Y - 1134.0) < 1e-3, f"Width mismatch: {p_bb.size.Y}"
    assert abs(p_bb.size.Z - 30.0) < 1e-3, f"Frame height mismatch: {p_bb.size.Z}"

    # 2. Verify 108 half-cut silicon cells and 3.2 mm glass thickness
    cell_leaves = [p for path, p in leaves(panel, paths=True) if "pv_cells" in path]
    assert len(cell_leaves) == 108, f"Expected 108 cells, got {len(cell_leaves)}"
    glass = find_part(panel, "tempered_glass")
    assert abs(glass.bounding_box().size.Z - 3.2) < 1e-3, glass.bounding_box().size

    # 3. Verify electrical assembly clears Z=0 rail plane and sits flush on backsheet
    back = find_part(panel, "backsheet")
    jb_ctr = find_part(panel, "jbox_center")
    assert closest_points(back, jb_ctr).distance < 1e-3, "Center junction box not seated on backsheet"
    assert jb_ctr.bounding_box().min.Z > 4.0, f"Junction box dips too close to Z=0: {jb_ctr.bounding_box().min.Z}"

    # 4. Verify frame rests cleanly on upper/lower mounting rails (0.0 mm contact)
    rail_south = find_part(panel, "rail_south")
    rail_lower = find_part(racking, "rail_lower")
    rail_upper = find_part(racking, "rail_upper")
    assert closest_points(rail_south, rail_lower).distance < 1e-3, "Frame not seated on lower rail"
    assert closest_points(rail_south, rail_upper).distance < 1e-3, "Frame not seated on upper rail"

    # 5. Verify end clamp grips top of frame at 0.0 mm contact
    clamp_body = [
        p for path, p in leaves(racking, paths=True)
        if path[-2:] == ("end_clamp_lower_north", "end_clamp_body")
    ][0]
    rail_north = find_part(panel, "rail_north")
    assert closest_points(clamp_body, rail_north).distance < 1e-3, "End clamp not contacting module top lip"

    # 6. Verify convective roof cooling airflow gap (shingles top to panel bottom)
    shingles = find_part(deck, "roof_shingles")
    airflow_gap = p_bb.min.Z - shingles.bounding_box().max.Z
    assert abs(airflow_gap - 97.2) < 1e-3, f"Unexpected cooling air gap: {airflow_gap}"

    # 7. Verify microinverter clears panel bottom and roof shingles
    mi = find_part(racking, "microinverter_housing")
    mi_panel_gap = p_bb.min.Z - mi.bounding_box().max.Z
    mi_roof_gap = mi.bounding_box().min.Z - shingles.bounding_box().max.Z
    assert mi_panel_gap > 10.0, f"Microinverter too close to panel: {mi_panel_gap}"
    assert mi_roof_gap > 50.0, f"Microinverter too close to roof: {mi_roof_gap}"

    print(
        f"ALL CHECKS PASSED:\n"
        f"  Module envelope: {p_bb.size.X:.1f} x {p_bb.size.Y:.1f} x {p_bb.size.Z:.1f} mm\n"
        f"  Cell count: {len(cell_leaves)} half-cut M10 cells\n"
        f"  AR glass thickness: {glass.bounding_box().size.Z:.2f} mm\n"
        f"  Roof-to-module convective cooling gap: {airflow_gap:.1f} mm\n"
        f"  Microinverter clearances: {mi_panel_gap:.1f} mm below module, {mi_roof_gap:.1f} mm above roof"
    )


if __name__ == "__main__":
    main()
