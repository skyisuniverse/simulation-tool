"""Geometric, datum-contact, clearance, and multi-pose interference verification script."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

import build123d as bd
import cad
from cad.build123d import closest_points, leaves, posed

import specs as S
from dna_synthesizer import dna_synthesizer


def find_part(tree, label):
    matches = [part for part in leaves(tree) if part.label == label]
    if len(matches) != 1:
        raise ValueError(f"Expected one part labelled {label!r}, found {len(matches)}")
    return matches[0]


def _wafer_axis_xy(wafer_part):
    cyl = max(
        (f for f in wafer_part.faces() if f.geom_type == bd.GeomType.CYLINDER),
        key=lambda f: f.area,
    )
    pos = cyl.axis_of_rotation.position
    return pos.X, pos.Y


def main():
    handle = dna_synthesizer()
    root = handle.shape

    # 1. Global benchtop envelope verification
    bb = root.bounding_box()
    print(f"Envelope: {bb.size.X:.1f} x {bb.size.Y:.1f} x {bb.size.Z:.1f} mm")
    assert abs(bb.size.X - S.ENVELOPE_W) < 1.0, bb.size.X
    assert abs(bb.size.Z - 274.0) < 1.0, bb.size.Z

    # 2. Deck mounting contact (closest_points == 0.0 mm -> zero floating subsystems)
    deck = find_part(root, "main_optical_deck")
    for lbl in (
        "chilled_reagent_block",
        "pump_manifold_base",
        "enzymatic_reactor_cradle",
        "microfluidic_stage_base",
        "pneumatic_manifold_rail",
        "cycler_finned_heatsink",
        "deposition_chamber_base",
        "qc_microscope_c_arm",
        "loader_rail_chassis",
        "furnace_deck_flange",
        "gate_valve_guide_frame",
        "mfc_manifold_base",
        "vacuum_pump_isolator_pad",
    ):
        part = find_part(root, lbl)
        d = closest_points(deck, part).distance
        assert d < 0.01, f"{lbl} floats {d:.3f} mm off main_optical_deck!"
    print("Deck contact check: ALL 13 primary deck modules seated flush (0.000 mm)")

    # 3. Wafer datum alignment and clearances across key automated workflow poses
    # 3a. Closed / Deposition pose
    wafer_dep = find_part(root, "silicon_wafer_50mm")
    chuck = find_part(root, "deposition_wafer_chuck")
    fork_dep = find_part(root, "titanium_wafer_fork")
    dep_xy = _wafer_axis_xy(wafer_dep)
    chuck_center = chuck.bounding_box().center()
    assert abs(dep_xy[0] - chuck_center.X) < 0.01
    assert abs(dep_xy[1] - chuck_center.Y) < 0.01
    dep_gap = closest_points(fork_dep, chuck).distance
    print(
        f"Deposition pose: wafer ({dep_xy[0]:.2f}, {dep_xy[1]:.2f}) vs chuck "
        f"({chuck_center.X:.2f}, {chuck_center.Y:.2f}), fork-to-chuck gap={dep_gap:.2f} mm"
    )
    assert dep_gap > 2.0

    # 3b. Inline Optical QC Inspection pose
    tree_qc = posed(handle, "qc_inspect")
    wafer_qc = find_part(tree_qc, "silicon_wafer_50mm")
    lens = find_part(tree_qc, "qc_objective_barrel")
    qc_xy = _wafer_axis_xy(wafer_qc)
    lens_c = lens.bounding_box().center()
    qc_wd = closest_points(wafer_qc, lens).distance
    print(
        f"QC inspect pose: wafer ({qc_xy[0]:.2f}, {qc_xy[1]:.2f}) vs lens "
        f"({lens_c.X:.2f}, {lens_c.Y:.2f}), working distance={qc_wd:.2f} mm"
    )
    assert abs(qc_xy[0] - lens_c.X) < 0.01
    assert abs(qc_xy[1] - lens_c.Y) < 0.01
    assert qc_wd > 15.0

    # 3c. Vacuum Furnace Load pose
    tree_furn = posed(handle, "furnace_load")
    wafer_furn = find_part(tree_furn, "silicon_wafer_50mm")
    fork_furn = find_part(tree_furn, "titanium_wafer_fork")
    hearth = find_part(tree_furn, "furnace_wafer_hearth")
    vessel = find_part(tree_furn, "vacuum_furnace_vessel")
    gate = find_part(tree_furn, "gate_valve_blade")
    fw_xy = _wafer_axis_xy(wafer_furn)
    h_c = hearth.bounding_box().center()
    hearth_gap = closest_points(fork_furn, hearth).distance
    slot_gap = closest_points(fork_furn, vessel).distance
    gate_gap = closest_points(wafer_furn, gate).distance
    print(
        f"Furnace load pose: wafer ({fw_xy[0]:.2f}, {fw_xy[1]:.2f}) vs hearth "
        f"({h_c.X:.2f}, {h_c.Y:.2f}), fork-to-hearth gap={hearth_gap:.2f} mm, "
        f"fork-to-vessel gap={slot_gap:.2f} mm, wafer-to-gate gap={gate_gap:.2f} mm"
    )
    assert abs(fw_xy[0] - h_c.X) < 0.01
    assert abs(fw_xy[1] - h_c.Y) < 0.01
    assert hearth_gap > 2.5
    assert slot_gap > 3.5
    assert gate_gap > 10.0

    # 4. Exact multi-pose solid-solid interference check
    poses = [
        "service",
        "transfer_ready",
        "qc_inspect",
        "furnace_load",
        "showcase_open",
        "automated_fab_cycle@0.8",
        "automated_fab_cycle@2.2",
        "automated_fab_cycle@4.8",
    ]
    res = cad.model.interference(handle, poses=poses)
    print(f"Interference check across as-built + {len(poses)} poses: ok={res.ok}")
    assert res.ok, f"Interference findings: {res.findings}"
    print("ALL VERIFICATION CHECKS PASSED.")


if __name__ == "__main__":
    main()
