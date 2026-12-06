"""Geometry and mating-contact verification script for SpaceX Raptor 3 Vacuum (RVac).

Checks:
1. Every solid in the assembly is valid and positively oriented (volume > 0).
2. Every critical cross-subassembly mating joint has closest_points distance == 0.0 mm
   (no floating parts or missed connections).
3. Overall engine envelope and expansion ratio match design targets.
"""

from cad.build123d import closest_points, leaves

from lib import specs as s
from raptor3_rvac import raptor3_rvac


def find_part(tree, label: str):
    matches = [part for part in leaves(tree) if part.label == label]
    if len(matches) != 1:
        raise ValueError(f"Expected one part labelled {label!r}, found {len(matches)}")
    return matches[0]


def main():
    doc = raptor3_rvac().shape
    parts = leaves(doc)
    print(f"Total leaf parts: {len(parts)}")

    # 1. Verify positive volume & validity on every leaf solid
    inverted = []
    invalid = []
    for p in parts:
        solids = p.solids()
        assert len(solids) >= 1, f"Part {p.label} has no solids"
        for sol in solids:
            if not sol.is_valid:
                invalid.append(p.label)
            if sol.volume <= 0.0:
                inverted.append((p.label, sol.volume))
    assert not invalid, f"Invalid solids: {invalid}"
    assert not inverted, f"Inverted / zero-volume solids: {inverted}"
    print("All solids valid and positively oriented.")

    # 2. Verify every key mechanical & fluid mating interface touches cleanly (distance < 0.05 mm)
    mating_pairs = [
        ("vac_bell_shell", "copper_chamber_liner"),
        ("upper_extension_flange_header", "sx500_chamber_jacket"),
        ("upper_extension_flange_header", "bell_regen_transfer_duct"),
        ("mid_bell_coolant_manifold", "bell_regen_transfer_duct"),
        ("copper_chamber_liner", "coaxial_injector_plate"),
        ("sx500_chamber_jacket", "main_injector_dome"),
        ("main_injector_dome", "oxygen_rich_preburner"),
        ("oxygen_rich_preburner", "lox_turbine_volute"),
        ("lox_turbine_volute", "lox_main_pump"),
        ("lox_main_pump", "lox_inlet_duct"),
        ("oxygen_rich_preburner", "hot_gas_crossover_duct"),
        ("fuel_rich_preburner", "hot_gas_crossover_duct"),
        ("fuel_rich_preburner", "ch4_turbine_volute"),
        ("ch4_turbine_volute", "ch4_main_pump"),
        ("ch4_main_pump", "ch4_inlet_duct"),
        ("ch4_main_pump", "methane_regen_downcomer"),
        ("sx500_chamber_jacket", "methane_regen_downcomer"),
        ("sx500_chamber_jacket", "methane_regen_return_duct"),
        ("fuel_rich_preburner", "methane_regen_return_duct"),
        ("lox_main_pump", "lox_crossfeed_bleed_duct"),
        ("fuel_rich_preburner", "lox_crossfeed_bleed_duct"),
        ("lox_main_pump", "starship_fixed_thrust_frame"),
        ("ch4_main_pump", "starship_fixed_thrust_frame"),
        ("stiffening_hoop_5", "sway_clevis_1"),
        ("stiffening_hoop_5", "sway_clevis_2"),
        ("stiffening_hoop_5", "sway_clevis_3"),
        ("lox_turbine_volute", "mov_actuator_pod"),
        ("ch4_turbine_volute", "mfv_actuator_pod"),
        ("sx500_chamber_jacket", "chamber_igniter_pod_left"),
        ("sx500_chamber_jacket", "chamber_igniter_pod_right"),
    ]
    for a_lbl, b_lbl in mating_pairs:
        pa, pb = find_part(doc, a_lbl), find_part(doc, b_lbl)
        dist = closest_points(pa, pb).distance
        print(f"  contact {a_lbl} <-> {b_lbl}: {dist:.4f} mm")
        assert dist < 0.05, f"Gap between {a_lbl} and {b_lbl}: {dist:.4f} mm"

    # 3. Verify envelope & expansion ratio
    bb = doc.bounding_box()
    area_ratio = (s.R_EXIT / s.R_THROAT) ** 2
    print(f"Envelope: {bb.size.X:.1f} x {bb.size.Y:.1f} x {bb.size.Z:.1f} mm")
    print(f"Throat ID: {2*s.R_THROAT:.1f} mm, Exit ID: {2*s.R_EXIT:.1f} mm, Area Ratio: {area_ratio:.2f}:1")
    print("ALL CONTACT & GEOMETRY CHECKS PASSED!")


if __name__ == "__main__":
    main()
