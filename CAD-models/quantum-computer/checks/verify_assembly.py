"""Quantitative geometry, seating-contact, clearance, and pose envelope checks
for the Q-Core One Personal Quantum Computer assembly.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from cad.build123d import closest_points, leaves, posed

import spec
from quantum_computer import personal_quantum_computer


def find_part(tree, label: str):
    matches = [part for part in leaves(tree) if part.label == label]
    if len(matches) != 1:
        raise ValueError(f"Expected one part labelled {label!r}, found {len(matches)}")
    return matches[0]


def main():
    handle = personal_quantum_computer()
    showcase = handle.shape
    operating = posed(handle, "operating")
    service = posed(handle, "service")

    # 1. Envelope checks across poses
    bb_op = operating.bounding_box()
    bb_show = showcase.bounding_box()
    bb_srv = service.bounding_box()
    print(f"Operating envelope: {bb_op.size.X:.1f} x {bb_op.size.Y:.1f} x {bb_op.size.Z:.1f} mm")
    print(f"Showcase  envelope: {bb_show.size.X:.1f} x {bb_show.size.Y:.1f} x {bb_show.size.Z:.1f} mm")
    print(f"Service   envelope: {bb_srv.size.X:.1f} x {bb_srv.size.Y:.1f} x {bb_srv.size.Z:.1f} mm")
    assert abs(bb_op.min.Z - 0.0) < 0.05
    assert abs(bb_op.max.Z - spec.CROWN_TOP_Z) < 0.05
    assert abs(bb_op.size.X - spec.PLINTH_W) < 0.1  # closed shields sit fully inside 240 mm plinth footprint
    assert bb_srv.min.Y < -spec.PLINTH_D / 2.0 - 85.0  # drawer extended out 88 mm

    # 2. Structural zero-gap seating contacts along the vertical load path
    contact_pairs = [
        ("foot_collar_1", "plinth_skirt"),
        ("plinth_chassis", "bottom_vacuum_flange"),
        ("bottom_vacuum_flange", "bottom_viton_seal"),
        ("bottom_viton_seal", "borosilicate_vacuum_bell"),
        ("borosilicate_vacuum_bell", "top_viton_seal"),
        ("top_viton_seal", "top_300k_flange"),
        ("top_300k_flange", "stage_50k_strut_1"),
        ("stage_50k_strut_1", "stage_50k"),
        ("stage_mxc", "qpu_cold_finger"),
        ("qpu_cold_finger", "qpu_interposer_board"),
        ("qpu_interposer_board", "qpu_silicon_die"),
    ]
    for a_lbl, b_lbl in contact_pairs:
        d = closest_points(find_part(showcase, a_lbl), find_part(showcase, b_lbl)).distance
        print(f"Contact {a_lbl} <-> {b_lbl}: {d:.4f} mm")
        assert d < 0.02, f"Gap between {a_lbl} and {b_lbl}: {d} mm"

    # 3. Critical thermal, optical, and kinematic clearances (exact B-rep distance)
    d_glass_50k = closest_points(
        find_part(showcase, "borosilicate_vacuum_bell"),
        find_part(showcase, "stage_50k"),
    ).distance
    print(f"Clearance glass <-> 50K stage: {d_glass_50k:.3f} mm (target >= 10.0 mm)")
    assert d_glass_50k >= 10.0

    d_glass_shield_op = closest_points(
        find_part(operating, "borosilicate_vacuum_bell"),
        find_part(operating, "shield_mumetal_liner_right"),
    ).distance
    print(f"Clearance glass <-> closed mu-metal shield: {d_glass_shield_op:.3f} mm (target >= 6.0 mm)")
    assert d_glass_shield_op >= 6.0

    d_coax_plate = closest_points(
        find_part(showcase, "coax_loom_1"),
        find_part(showcase, "stage_50k"),
    ).distance
    print(f"Clearance coax_loom_1 <-> stage_50k bore: {d_coax_plate:.3f} mm (target >= 0.5 mm)")
    assert d_coax_plate >= 0.5

    d_drawer_closed = closest_points(
        find_part(operating, "drawer_faceplate"),
        find_part(operating, "plinth_chassis"),
    ).distance
    print(f"Clearance closed drawer_faceplate <-> plinth_chassis: {d_drawer_closed:.3f} mm (target >= 0.8 mm)")
    assert d_drawer_closed >= 0.8

    d_qpu_floor = closest_points(
        find_part(showcase, "helmholtz_bobbin_lower"),
        find_part(showcase, "chamber_floor_reflector"),
    ).distance
    print(f"Clearance QPU magnet <-> chamber floor: {d_qpu_floor:.3f} mm (target >= 10.0 mm)")
    assert d_qpu_floor >= 10.0

    # 4. Verify all solids have positive volume (no inverted solids)
    for part in leaves(showcase):
        for solid in part.solids():
            assert solid.volume > 0, f"Non-positive volume in {part.label}: {solid.volume}"

    print("ALL QUANTITATIVE GEOMETRY, CONTACT, AND CLEARANCE CHECKS PASSED.")


if __name__ == "__main__":
    main()
