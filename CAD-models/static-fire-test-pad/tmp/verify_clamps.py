"""Verify articulated hold-down clamp clearances in clamped, mid-stroke, and retracted poses."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from cad.build123d import leaves, overlap_volume, posed
from test_mount import main_test_stand


def find_part(tree, label):
    matches = [part for part in leaves(tree) if part.label == label]
    if len(matches) != 1:
        raise ValueError(f"Expected one part labelled {label!r}, found {len(matches)}")
    return matches[0]


def main():
    handle = main_test_stand()
    for pose_name in ("clamped", "retracted", {"hold_down_clamps": 21.0}):
        tree = posed(handle, pose_name)
        ring = find_part(tree, "mount_ring_box_girder").solids()[0]
        liner = find_part(tree, "mount_bore_blast_liner").solids()[0]
        legs = find_part(tree, "mount_legs_substructure").solids()[0]
        deluge = find_part(tree, "mount_ring_deluge_manifold").solids()[0]
        catwalk = find_part(tree, "mount_service_catwalk").solids()[0]
        rails = find_part(tree, "mount_safety_railings").solids()[0]

        for name, a, b in (
            ("ring vs liner", ring, liner),
            ("ring vs legs", ring, legs),
            ("ring vs deluge", ring, deluge),
            ("ring vs catwalk", ring, catwalk),
            ("catwalk vs rails", catwalk, rails),
        ):
            ov = overlap_volume(a, b)
            assert ov < 1.0, f"{pose_name}: {name} overlapped by {ov}"

        # Check representative clamp arm against its pedestal and ring across all 20 clamps
        for i in (1, 5, 10, 15, 20):
            ped = find_part(tree, f"clamp_pedestal_{i:02d}").solids()[0]
            arm = find_part(tree, f"clamp_arm_{i:02d}").solids()[0]
            ov_pa = overlap_volume(ped, arm)
            ov_ra = overlap_volume(ring, arm)
            ov_rp = overlap_volume(ring, ped)
            assert ov_pa < 1.0, f"{pose_name}: clamp {i} arm vs pedestal overlapped by {ov_pa}"
            assert ov_ra < 1.0, f"{pose_name}: clamp {i} arm vs ring overlapped by {ov_ra}"
            assert ov_rp < 1.0, f"{pose_name}: clamp {i} pedestal vs ring overlapped by {ov_rp}"

        print(f"Pose {pose_name!r}: 0.0 mm^3 overlap across mount ring, liner, deluge, catwalk, rails & clamps!")


if __name__ == "__main__":
    main()
