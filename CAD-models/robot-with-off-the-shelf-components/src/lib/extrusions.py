"""Off-the-shelf T-slot aluminum extrusion profiles (4040 and 2040 series, 6063-T5).

Builds authentic 8 mm (4040) and 6 mm (2040) T-slot cross-sections extruded along +Z,
centered in X and Y, spanning Z = 0 .. length (or centered when requested).
"""

from __future__ import annotations

import build123d as bd

from lib.materials import apply_plasma_steel, apply_tslot_extrusion


def _slot_cutout_8mm(face_half: float) -> bd.Face:
    """Single 8 mm series T-slot void on the +X face (x = face_half), mirrored/rotated for all faces."""
    # Standard 4040 profile: 8.2 mm mouth, 2.5 mm lip, 16.5 mm inner chamber, 11.0 mm total depth
    pts = [
        (face_half + 0.5, -4.1),
        (face_half - 2.5, -4.1),
        (face_half - 5.0, -8.2),
        (face_half - 11.0, -8.2),
        (face_half - 11.0, 8.2),
        (face_half - 5.0, 8.2),
        (face_half - 2.5, 4.1),
        (face_half + 0.5, 4.1),
    ]
    return bd.make_face(bd.Wire.make_polygon([bd.Vector(x, y, 0) for x, y in pts]))


def _slot_cutout_6mm(face_half: float) -> bd.Face:
    """Single 6 mm series T-slot void on the +X face (x = face_half)."""
    pts = [
        (face_half + 0.5, -3.1),
        (face_half - 1.6, -3.1),
        (face_half - 3.2, -5.6),
        (face_half - 6.0, -5.6),
        (face_half - 6.0, 5.6),
        (face_half - 3.2, 5.6),
        (face_half - 1.6, 3.1),
        (face_half + 0.5, 3.1),
    ]
    return bd.make_face(bd.Wire.make_polygon([bd.Vector(x, y, 0) for x, y in pts]))


def extrusion_4040(length: float, label: str = "extrusion_4040", centered: bool = False) -> bd.Part:
    """40x40 mm 8-series T-slot aluminum extrusion along +Z."""
    with bd.BuildSketch() as sk:
        bd.RectangleRounded(40.0, 40.0, 2.0)
        bd.Circle(5.0, mode=bd.Mode.SUBTRACT)
    face = sk.sketch.face()
    slot = _slot_cutout_8mm(20.0)
    cutouts = [bd.Rot(0, 0, angle) * slot for angle in (0, 90, 180, 270)]
    profile = face - cutouts
    solid = bd.extrude(profile, amount=length)
    if centered:
        solid = bd.Pos(0, 0, -length / 2) * solid
    solid.label = label
    return apply_tslot_extrusion(solid)


def extrusion_2040(length: float, label: str = "extrusion_2040", centered: bool = False) -> bd.Part:
    """20x40 mm (X=20, Y=40) 6-series T-slot aluminum extrusion along +Z."""
    with bd.BuildSketch() as sk:
        bd.RectangleRounded(20.0, 40.0, 1.5)
        with bd.Locations((0, -10.0), (0, 10.0)):
            bd.Circle(2.5, mode=bd.Mode.SUBTRACT)
    face = sk.sketch.face()
    s6 = _slot_cutout_6mm(10.0)
    cutouts = [
        bd.Pos(0, -10.0, 0) * s6,
        bd.Pos(0, 10.0, 0) * s6,
        bd.Pos(0, -10.0, 0) * bd.Rot(0, 0, 180) * s6,
        bd.Pos(0, 10.0, 0) * bd.Rot(0, 0, 180) * s6,
        bd.Pos(0, 10.0, 0) * bd.Rot(0, 0, 90) * s6,
        bd.Pos(0, -10.0, 0) * bd.Rot(0, 0, 270) * s6,
    ]
    profile = face - cutouts
    solid = bd.extrude(profile, amount=length)
    if centered:
        solid = bd.Pos(0, 0, -length / 2) * solid
    solid.label = label
    return apply_tslot_extrusion(solid)


def tslot_corner_gusset_plate(
    leg_a: float = 80.0,
    leg_b: float = 80.0,
    thickness: float = 3.0,
    hole_d: float = 8.5,
    label: str = "tslot_gusset",
) -> bd.Part:
    """Flat CNC plasma-cut L-shaped corner gusset plate for 4040 T-slot joints (in XY, Z=0..t)."""
    # L-gusset with 45° diagonal brace web and M8 T-nut mounting holes
    arm_w = 34.0
    pts = [
        (0.0, 0.0),
        (leg_a, 0.0),
        (leg_a, arm_w),
        (arm_w, leg_b),
        (0.0, leg_b),
    ]
    with bd.BuildSketch() as sk:
        bd.Polygon(*pts, align=None)
        bd.fillet(sk.vertices(), 4.0)
        holes = [
            (20.0, 17.0),
            (leg_a - 20.0, 17.0),
            (17.0, leg_b - 20.0),
        ]
        with bd.Locations(*holes):
            bd.Circle(hole_d / 2, mode=bd.Mode.SUBTRACT)
    solid = bd.extrude(sk.sketch, amount=thickness)
    solid.label = label
    return apply_plasma_steel(solid)
