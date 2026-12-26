"""Geometric verification checks for Tesla Megapack 3 and Megablock assemblies."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from cad.build123d import closest_points, leaves

import spec
from megablock import megablock
from megapack3 import megapack3


def find_by_path_suffix(tree, suffix: tuple[str, ...]):
    matches = [part for path, part in leaves(tree, paths=True) if path[-len(suffix):] == suffix]
    if len(matches) != 1:
        raise ValueError(f"Expected 1 match for {suffix}, found {len(matches)}")
    return matches[0]


def main() -> None:
    mp = megapack3().shape

    # 1. Exact enclosure body dimensions (shell + roof + skid)
    skid = find_by_path_suffix(mp, ("foundation_and_chassis", "foundation_skid"))
    shell = find_by_path_suffix(mp, ("foundation_and_chassis", "enclosure_shell"))
    roof = find_by_path_suffix(mp, ("foundation_and_chassis", "roof_cap"))

    assert abs(skid.bounding_box().min.Z - 0.0) < 1e-4, f"Skid min Z != 0: {skid.bounding_box().min.Z}"
    assert abs(skid.bounding_box().max.Z - spec.SKID_H) < 1e-4
    assert abs(roof.bounding_box().max.Z - spec.HEIGHT) < 1e-4
    assert abs(shell.bounding_box().size.X - spec.LENGTH) < 1e-4
    assert abs(shell.bounding_box().size.Y - spec.DEPTH) < 1e-4

    # 2. Structural load path contacts (distance == 0)
    d_skid_shell = closest_points(skid, shell).distance
    d_shell_roof = closest_points(shell, roof).distance
    assert d_skid_shell < 1e-3, f"Skid does not touch shell: {d_skid_shell}"
    assert d_shell_roof < 1e-3, f"Roof does not touch shell: {d_shell_roof}"

    # 3. Internal LFP battery module sits squarely on its rack shelf rail (bay 1 tier 1)
    mod1 = find_by_path_suffix(mp, ("bay1_lfp_sic", "lfp_battery_module_1", "lfp_module_chassis_1"))
    rail_l = find_by_path_suffix(mp, ("bay1_lfp_sic", "bay_rack_utilities", "rack_frame_left"))
    d_mod_rail = closest_points(mod1, rail_l).distance
    assert d_mod_rail < 1e-3, f"LFP module floats above rack rail: {d_mod_rail}"

    # 4. Thermal bay structural frame rests squarely on bay floor
    t_frame = find_by_path_suffix(mp, ("thermal_bay", "thermal_bay_frame"))
    d_tframe_shell = closest_points(t_frame, shell).distance
    assert d_tframe_shell < 1e-3, f"Thermal frame does not sit on shell floor: {d_tframe_shell}"

    # 5. Megablock back-to-back unit air gap == BACK_TO_BACK_GAP (160.0 mm)
    mb = megablock().shape
    lf_shell = find_by_path_suffix(mb, ("megapack3_left_front", "foundation_and_chassis", "enclosure_shell"))
    lr_shell = find_by_path_suffix(mb, ("megapack3_left_rear", "foundation_and_chassis", "enclosure_shell"))
    gap_y = lr_shell.bounding_box().min.Y - lf_shell.bounding_box().max.Y
    assert abs(gap_y - spec.BACK_TO_BACK_GAP) < 1e-3, f"Back-to-back gap {gap_y} != {spec.BACK_TO_BACK_GAP}"

    # 6. Megablock left-to-right pair gap == TRANSFORMER_BAY_GAP (3200.0 mm)
    rf_shell = find_by_path_suffix(mb, ("megapack3_right_front", "foundation_and_chassis", "enclosure_shell"))
    gap_x = rf_shell.bounding_box().min.X - lf_shell.bounding_box().max.X
    assert abs(gap_x - spec.TRANSFORMER_BAY_GAP) < 1e-3, f"Transformer gap {gap_x} != {spec.TRANSFORMER_BAY_GAP}"

    print("ALL GEOMETRIC CHECKS PASSED:")
    print(f"  Megapack 3 body envelope: {shell.bounding_box().size.X:.1f} x {shell.bounding_box().size.Y:.1f} x {roof.bounding_box().max.Z:.1f} mm")
    print(f"  Skid-to-shell contact:    {d_skid_shell:.4f} mm")
    print(f"  Shell-to-roof contact:    {d_shell_roof:.4f} mm")
    print(f"  LFP module-to-rail seat:  {d_mod_rail:.4f} mm")
    print(f"  Thermal frame-to-floor:   {d_tframe_shell:.4f} mm")
    print(f"  Megablock back-to-back Y: {gap_y:.2f} mm (spec {spec.BACK_TO_BACK_GAP:.1f} mm)")
    print(f"  Megablock transformer X:  {gap_x:.2f} mm (spec {spec.TRANSFORMER_BAY_GAP:.1f} mm)")


if __name__ == "__main__":
    main()
