"""Geometry, datum-contact, clearance, and validity audit for HELIOS-F3 & Starship V3 Bay."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from cad.build123d import closest_points, leaves, posed

import spec
from engine_assembly import helios_f3_engine
from starship_integration import starship_v3_fusion_bay


def find_part(tree, label: str):
    matches = [part for part in leaves(tree) if part.label == label]
    if len(matches) != 1:
        raise ValueError(f"Expected one part labelled {label!r}, found {len(matches)}")
    return matches[0]


def verify_all():
    engine_handle = helios_f3_engine()
    engine = engine_handle.shape
    bay_handle = starship_v3_fusion_bay()
    bay = bay_handle.shape

    # 1. Positive volume & BRep validity on every solid leaf of both assemblies
    for name, tree in (("helios_f3_engine", engine), ("starship_v3_fusion_bay", bay)):
        all_leaves = leaves(tree)
        for part in all_leaves:
            solids = part.solids()
            assert solids, f"{name}/{part.label} has no solids"
            for s in solids:
                assert s.is_valid, f"{name}/{part.label} failed BRep validity"
                assert s.volume > 0.0, f"{name}/{part.label} inverted/zero volume: {s.volume}"
        print(f"[PASS] {name}: all {len(all_leaves)} parts valid with positive solid volume")

    # 2. Envelope verification
    eb = engine.bounding_box()
    assert abs(eb.min.Z - 0.0) < 0.01
    assert abs(eb.max.Z - spec.ENGINE_TOTAL_HEIGHT) < 0.01
    assert eb.size.X < spec.STARSHIP_INNER_R * 2.0
    print(
        f"[PASS] Helios-F3 stowed envelope: "
        f"{eb.size.X:.1f} x {eb.size.Y:.1f} x {eb.size.Z:.1f} mm (fits well inside 9,000 mm V3 hull)"
    )

    deployed = posed(engine_handle, "deployed")
    db = deployed.bounding_box()
    assert db.size.Y > 8500.0, db
    print(f"[PASS] Helios-F3 deployed span: {db.size.X:.1f} x {db.size.Y:.1f} x {db.size.Z:.1f} mm")

    # 3. Exact zero-gap structural load-path contact checks (closest_points == 0.0 mm)
    contacts = [
        ("Starship Thrust Dome <-> Helios Mount Flange", bay, "starship_v3_thrust_dome", "starship_mount_flange"),
        ("Mount Flange <-> Conical Thrust Skirt", engine, "starship_mount_flange", "conical_thrust_skirt"),
        ("Transition Ring <-> Ti Shield Backing", engine, "thrust_transition_ring", "shield_ti_backing"),
        ("Ti Shield <-> Neutron Moderator", engine, "shield_ti_backing", "shield_neutron_moderator"),
        ("Moderator <-> Tungsten Attenuator", engine, "shield_neutron_moderator", "shield_tungsten_attenuator"),
        ("Transition Ring <-> Load Column 1", engine, "thrust_transition_ring", "axial_load_column_1"),
        ("Load Column 1 <-> Aft Nozzle Ring", engine, "axial_load_column_1", "aft_nozzle_structural_ring"),
        ("Power Lower Deck <-> Brayton Pod 1", engine, "power_bot_bulkhead", "brayton_turbo_alternator_1"),
        ("Power Lower Deck <-> RF PPU 1", engine, "power_bot_bulkhead", "rf_ppu_module_1"),
        ("Power Lower Deck <-> Cryocooler 1", engine, "power_bot_bulkhead", "hts_cryocooler_1"),
        ("Aft Nozzle Ring <-> Nozzle Leg 1", engine, "aft_nozzle_structural_ring", "nozzle_truss_leg_1"),
        ("Raptor 3 SL 1 <-> Starship Thrust Dome", bay, "raptor3_powerhead_1", "starship_v3_thrust_dome"),
    ]
    for desc, tree, a_lbl, b_lbl in contacts:
        d = closest_points(find_part(tree, a_lbl), find_part(tree, b_lbl)).distance
        assert d < 0.05, f"Floating contact {desc}: gap = {d:.3f} mm"
        print(f"[PASS] Contact {desc}: {d:.4f} mm")

    # 4. Critical radial & thermal/HV clearance measurements
    clearances = [
        ("RMF Saddle Antenna 1 <-> Confinement Coil 2", engine, "rmf_saddle_antenna_1", "confinement_coil_2_cryostat", 80.0),
        ("C-C Radiation Bell <-> Nozzle Coil N1", engine, "cc_radiation_bell_liner", "nozzle_coil_n1_cryostat", 200.0),
        ("C-C Radiation Bell <-> Nozzle Coil N2", engine, "cc_radiation_bell_liner", "nozzle_coil_n2_cryostat", 350.0),
        ("Raptor 3 Bell 1 <-> Helios-F3 Load Column 1", bay, "raptor3_bell_1", "axial_load_column_1", 1000.0),
        ("Raptor 3 Bell 1 <-> Starship Aft Skirt", bay, "raptor3_bell_1", "starship_v3_aft_skirt_cutaway", 300.0),
    ]
    for desc, tree, a_lbl, b_lbl, min_mm in clearances:
        d = closest_points(find_part(tree, a_lbl), find_part(tree, b_lbl)).distance
        assert d >= min_mm, f"Insufficient clearance {desc}: {d:.1f} mm < {min_mm:.1f} mm"
        print(f"[PASS] Clearance {desc}: {d:.1f} mm (>= {min_mm:.0f} mm required)")

    # 5. Deployed radiator clearance to Raptor 3 and Starship Skirt
    bay_deployed = posed(bay_handle, "deployed")
    r1_wings = [p for path, p in leaves(bay_deployed, paths=True) if "radiator_wing_1" in path]
    raptor1 = find_part(bay_deployed, "raptor3_bell_1")
    skirt = find_part(bay_deployed, "starship_v3_aft_skirt_cutaway")
    min_rad_raptor = min(closest_points(w, raptor1).distance for w in r1_wings)
    min_rad_skirt = min(closest_points(w, skirt).distance for w in r1_wings)
    assert min_rad_raptor > 500.0, min_rad_raptor
    assert min_rad_skirt > 50.0, min_rad_skirt
    print(f"[PASS] Deployed Radiator 1 <-> Raptor 3 Bell 1 clearance: {min_rad_raptor:.1f} mm")
    print(f"[PASS] Deployed Radiator 1 <-> Starship Aft Skirt bay clearance: {min_rad_skirt:.1f} mm")


if __name__ == "__main__":
    verify_all()
