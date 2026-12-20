"""Exact geometric, contact, clearance, and mass verification for HBC-40P cell.

Run with:
    PYTHONPATH=src cad run checks/verify_cell.py
"""

from __future__ import annotations

import sys
from pathlib import Path

import build123d as bd
from cad import model
from cad.build123d import closest_points, leaves, overlap_volume

SRC_DIR = Path(__file__).resolve().parent.parent / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from cell import current_spec, humanoid_battery_cell  # noqa: E402


def find_part(tree: bd.Shape, label: str) -> bd.Shape:
    """Locate a unique placed leaf part in an assembly tree by label."""
    matches = [part for part in leaves(tree) if part.label == label]
    if len(matches) != 1:
        raise ValueError(f"Expected one part labelled {label!r}, found {len(matches)}")
    return matches[0]


def verify_contacts(parts: dict[str, bd.Shape], pairs: list[tuple[str, str]]) -> None:
    """Assert every mating pair touches with zero floating gap."""
    for a_name, b_name in pairs:
        dist = closest_points(parts[a_name], parts[b_name]).distance
        assert dist < 1e-3, f"Floating contact: {a_name} <-> {b_name} gap = {dist:.4f} mm"


def verify_clearances(
    parts: dict[str, bd.Shape], checks: list[tuple[str, str, float]]
) -> dict[str, float]:
    """Assert electrical/mechanical clearances meet minimum requirements."""
    measured: dict[str, float] = {}
    for a_name, b_name, min_mm in checks:
        dist = closest_points(parts[a_name], parts[b_name]).distance
        key = f"{a_name} <-> {b_name}"
        measured[key] = dist
        assert dist >= min_mm - 1e-4, (
            f"Clearance violation: {key} measured {dist:.3f} mm < required {min_mm:.3f} mm"
        )
    return measured


def run_planted_fault_self_test(parts: dict[str, bd.Shape]) -> None:
    """Confirm contact, clearance, and overlap checks fail on planted faults."""
    # Fault 1: Lift collector_positive by 0.5 mm -> breaks vertical contact with jelly_roll_front
    lifted = dict(parts)
    lifted["collector_positive"] = bd.Pos(0, 0, 0.5) * parts["collector_positive"]
    caught_float = False
    try:
        verify_contacts(lifted, [("collector_positive", "jelly_roll_front")])
    except AssertionError:
        caught_float = True
    assert caught_float, "Planted floating-part fault was NOT caught!"

    # Fault 2: Shift terminal_positive sideways by 3.0 mm -> violates clearance & overlaps top_lid
    shifted = dict(parts)
    shifted["terminal_positive"] = bd.Pos(3.0, 0, 0) * parts["terminal_positive"]
    caught_clr = False
    try:
        verify_clearances(shifted, [("terminal_positive", "top_lid", 1.4)])
    except AssertionError:
        caught_clr = True
    assert caught_clr, "Planted clearance fault was NOT caught!"

    ov = overlap_volume(shifted["terminal_positive"].solid(), parts["top_lid"].solid())
    assert ov > 1.0, f"Planted overlap fault was NOT caught (overlap={ov:.4f} mm^3)!"


def main() -> None:
    spec = current_spec()
    handle = humanoid_battery_cell()
    tree = handle.shape

    all_leaves = leaves(tree)
    assert len(all_leaves) == 20, f"Expected 20 parts, got {len(all_leaves)}"
    parts = {p.label: find_part(tree, p.label) for p in all_leaves}

    # 1. Validity & positive signed volume for every solid
    for name, part in parts.items():
        solids = part.solids()
        assert len(solids) == 1, f"{name}: expected 1 solid, got {len(solids)}"
        s = solids[0]
        assert s.is_valid, f"{name}: BRepCheck failed"
        assert s.volume > 0.0, f"{name}: non-positive volume {s.volume}"

    # 2. Outer envelope & terminal pitch exact measurements
    can_bb = parts["can_housing"].bounding_box()
    full_bb = tree.bounding_box()
    assert abs(can_bb.size.X - spec.width) < 1e-3
    assert abs(can_bb.size.Y - spec.thickness) < 1e-3
    assert abs(can_bb.size.Z - spec.can_height) < 1e-3
    assert abs(full_bb.size.X - (spec.width + 2.0 * spec.pet_thickness)) < 1e-3
    assert abs(full_bb.size.Y - (spec.thickness + 2.0 * spec.pet_thickness)) < 1e-3
    assert abs(full_bb.size.Z - spec.z_term_top) < 1e-3

    pos_x = parts["terminal_positive"].bounding_box().center().X
    neg_x = parts["terminal_negative"].bounding_box().center().X
    measured_pitch = pos_x - neg_x
    assert abs(measured_pitch - spec.terminal_pitch) < 1e-3, (
        f"Terminal pitch {measured_pitch:.3f} != {spec.terminal_pitch:.3f}"
    )

    # Bottom flat thermal interface pad area at Z = 0
    bottom_faces = [
        f
        for f in parts["can_housing"].faces()
        if f.normal_at().Z < -0.99 and abs(f.bounding_box().min.Z) < 1e-3
    ]
    assert len(bottom_faces) == 1, f"Expected 1 flat bottom TIM face, got {len(bottom_faces)}"
    tim_area_mm2 = bottom_faces[0].area
    assert tim_area_mm2 > 1900.0, f"Bottom TIM contact area {tim_area_mm2:.1f} mm^2 too small"

    # 3. Verify all physical mating contacts (zero floating gaps)
    mating_pairs = [
        ("can_housing", "pet_insulation_sleeve"),
        ("can_housing", "top_lid"),
        ("can_housing", "internal_mylar_liner"),
        ("top_lid", "top_insulator_shroud"),
        ("top_lid", "safety_burst_vent"),
        ("top_lid", "electrolyte_fill_plug"),
        ("top_lid", "thermal_datum_collar"),
        ("top_lid", "top_isolation_baffle"),
        ("top_lid", "terminal_seal_positive"),
        ("top_lid", "terminal_seal_negative"),
        ("terminal_seal_positive", "terminal_insulator_positive"),
        ("terminal_seal_negative", "terminal_insulator_negative"),
        ("terminal_insulator_positive", "terminal_positive"),
        ("terminal_insulator_negative", "terminal_negative"),
        ("terminal_positive", "collector_positive"),
        ("terminal_negative", "collector_negative"),
        ("top_isolation_baffle", "collector_positive"),
        ("top_isolation_baffle", "collector_negative"),
        ("collector_positive", "jelly_roll_front"),
        ("collector_positive", "jelly_roll_rear"),
        ("collector_negative", "jelly_roll_front"),
        ("collector_negative", "jelly_roll_rear"),
        ("jelly_roll_front", "bottom_shock_cushion"),
        ("jelly_roll_rear", "bottom_shock_cushion"),
        ("bottom_shock_cushion", "internal_mylar_liner"),
    ]
    verify_contacts(parts, mating_pairs)

    # 4. Verify electrical insulation & safety clearances
    clearance_reqs = [
        ("terminal_positive", "top_lid", 1.49),
        ("terminal_negative", "top_lid", 1.49),
        ("terminal_positive", "can_housing", 1.49),
        ("terminal_negative", "can_housing", 1.49),
        ("terminal_positive", "terminal_negative", 54.0),
        ("collector_positive", "can_housing", 1.50),
        ("collector_negative", "can_housing", 1.50),
        ("collector_positive", "top_lid", 1.49),
        ("collector_negative", "top_lid", 1.49),
        ("collector_positive", "collector_negative", 45.0),
        ("collector_positive", "safety_burst_vent", 10.0),
        ("collector_negative", "safety_burst_vent", 10.0),
        ("jelly_roll_front", "jelly_roll_rear", 0.29),
        ("jelly_roll_front", "can_housing", 0.70),
        ("jelly_roll_rear", "can_housing", 0.70),
    ]
    measured_clearances = verify_clearances(parts, clearance_reqs)

    # 5. Planted-fault self-test
    run_planted_fault_self_test(parts)

    # 6. Mass & electrochemical pack summary from exact server material inspection
    info = model.inspect(handle, "humanoid_battery_cell")
    assert info["unweighed"] == [], f"Unweighed parts found: {info['unweighed']}"
    total_mass_kg = info["mass"]
    jr_vol_cm3 = (
        parts["jelly_roll_front"].solid().volume + parts["jelly_roll_rear"].solid().volume
    ) / 1000.0
    # Can+sleeve prismatic displacement volume (excluding protruding terminals, standard cell spec)
    cell_box_vol_l = (
        (spec.width + 2.0 * spec.pet_thickness)
        * (spec.thickness + 2.0 * spec.pet_thickness)
        * spec.can_height
        / 1e6
    )
    # Realistic NMC811/SiOx high-rate jelly-roll volumetric energy density: 1030 Wh/L active core
    est_energy_wh = (jr_vol_cm3 / 1000.0) * 1030.0
    nominal_v = 3.65
    est_capacity_ah = est_energy_wh / nominal_v
    grav_wh_kg = est_energy_wh / total_mass_kg
    vol_wh_l = est_energy_wh / cell_box_vol_l

    print("=== HBC-40P Cell Verification PASSED ===")
    print(f"Parts verified:           {len(parts)} valid positive-volume solids")
    print(f"Can envelope:             {can_bb.size.X:.2f} x {can_bb.size.Y:.2f} x {can_bb.size.Z:.2f} mm")
    print(f"Sleeved overall envelope: {full_bb.size.X:.2f} x {full_bb.size.Y:.2f} x {full_bb.size.Z:.2f} mm")
    print(f"Terminal pitch:           {measured_pitch:.2f} mm")
    print(f"Bottom flat TIM area:     {tim_area_mm2:.1f} mm^2 ({tim_area_mm2/100:.2f} cm^2)")
    print(f"Mating contacts checked:  {len(mating_pairs)} / {len(mating_pairs)} touching (gap < 0.001 mm)")
    print("Key electrical/mechanical clearances:")
    for k, v in measured_clearances.items():
        print(f"  {k:44s}: {v:.3f} mm")
    print("Planted-fault self-test:  PASSED (floating, clearance, and overlap faults caught)")
    print("\n=== Mass & Electrochemical Estimates (derived from B-rep) ===")
    print(f"Total cell mass:          {total_mass_kg * 1000:.1f} g ({total_mass_kg:.4f} kg)")
    print(f"Active jelly-roll volume: {jr_vol_cm3:.2f} cm^3")
    print(f"Cell prismatic body vol:  {cell_box_vol_l * 1000:.2f} cm^3 ({cell_box_vol_l:.4f} L)")
    print(f"Estimated energy/cap:     {est_energy_wh:.1f} Wh ({est_capacity_ah:.1f} Ah @ {nominal_v} V nom)")
    print(f"Specific energy:          {grav_wh_kg:.1f} Wh/kg")
    print(f"Volumetric energy:        {vol_wh_l:.1f} Wh/L")
    print(f"14S1P torso pack cells:   {14 * nominal_v:.1f} V nom | {14 * est_energy_wh / 1000:.2f} kWh | {14 * total_mass_kg:.2f} kg cells")
    print(f"16S1P torso pack cells:   {16 * nominal_v:.1f} V nom | {16 * est_energy_wh / 1000:.2f} kWh | {16 * total_mass_kg:.2f} kg cells")


if __name__ == "__main__":
    main()
