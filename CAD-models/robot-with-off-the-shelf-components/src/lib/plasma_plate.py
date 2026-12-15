"""Helpers for flat CNC plasma-cut metal structural plates.

All plasma-cut parts obey strict flat-sheet DFM rules for a 55A-65A CNC plasma table:
  - Constant single thickness (3.0 mm A36 steel or 6.0 mm 6061-T6 aluminum)
  - All holes >= max(6.6 mm, 1.1*t), hole-to-edge >= 1.5*t, hole-to-hole >= 2.0*t
  - All internal cutout corners generously filleted (R >= 4.0 mm) to prevent plasma corner blowout
  - Truss lightening webs >= max(10 mm, 2.5*t) to resist thermal warping
"""

from __future__ import annotations

import math

import build123d as bd

from lib.materials import apply_plasma_aluminum, apply_plasma_steel
from lib.specs import HOLE_M6, HOLE_M8, T_ALU, T_STEEL


def make_plasma_cheek_plate(
    joint_r: float,
    arm_len: float,
    arm_w: float,
    bore_d: float,
    thickness: float,
    bolt_ring_r: float | None = None,
    bolt_ring_n: int = 6,
    bolt_ring_d: float = HOLE_M6,
    arm_holes: list[tuple[float, float, float]] | None = None,
    lightening_slot: tuple[float, float, float, float] | None = None,
    material: str = "steel",
    label: str = "plasma_cheek",
) -> bd.Part:
    """Flat CNC plasma-cut clevis cheek plate in XY plane (Z = 0 .. thickness).

    Geometry:
      - Circular eye centered at (0, 0) with outer radius `joint_r` and center bore `bore_d`.
      - Tapered rectangular structural arm extending along +Y from Y = 0 to Y = `arm_len`
        with end width `arm_w`, smoothly tangent/filleted into the circular eye.
      - Optional bolt circle around (0, 0) and mounting holes `(x, y, d)` on the arm.
      - Optional filleted rectangular/obround truss lightening cutout `(y_center, len_y, w_x, r)`.
    """
    half_w = arm_w / 2.0
    # Build smooth hull combining circular joint eye + arm rectangle
    with bd.BuildSketch() as sk:
        bd.Circle(joint_r)
        # Trapezoidal transition from joint eye tangent to arm end
        pts = [
            (-joint_r * 0.92, 0.0),
            (joint_r * 0.92, 0.0),
            (half_w, arm_len),
            (-half_w, arm_len),
        ]
        bd.Polygon(*pts, align=None)
        # Round outer arm tip corners
        tip_verts = [v for v in sk.vertices() if v.Y > arm_len - 1.0]
        if tip_verts:
            bd.fillet(tip_verts, min(8.0, half_w * 0.35))

        # Center bore (either actuator clearance bore or output hub pilot bore)
        if bore_d > 0.1:
            bd.Circle(bore_d / 2.0, mode=bd.Mode.SUBTRACT)

        # Actuator / hub mounting bolt circle
        if bolt_ring_r is not None and bolt_ring_n > 0:
            ring_pts = [
                (
                    bolt_ring_r * math.cos(2.0 * math.pi * i / bolt_ring_n),
                    bolt_ring_r * math.sin(2.0 * math.pi * i / bolt_ring_n),
                )
                for i in range(bolt_ring_n)
            ]
            with bd.Locations(*ring_pts):
                bd.Circle(bolt_ring_d / 2.0, mode=bd.Mode.SUBTRACT)

        # Arm bolting holes (mating to CNC/printed lug tangs)
        if arm_holes:
            for hx, hy, hd in arm_holes:
                with bd.Locations((hx, hy)):
                    bd.Circle(hd / 2.0, mode=bd.Mode.SUBTRACT)

        # Plasma truss lightening window
        if lightening_slot is not None:
            sy, slen, sw, sr = lightening_slot
            with bd.Locations((0.0, sy)):
                bd.RectangleRounded(sw, slen, sr, mode=bd.Mode.SUBTRACT)

    solid = bd.extrude(sk.sketch, amount=thickness)
    solid.label = label
    return apply_plasma_aluminum(solid) if material == "aluminum" else apply_plasma_steel(solid)


def extract_largest_planar_face_xy(part: bd.Shape) -> bd.Face:
    """Extract the largest planar face of a flat plasma-cut plate and lay it cleanly on Z = 0.

    Used by `cut_sheets.py` to derive 2D DXF cut profiles directly from the 3D solid topology!
    """
    planar_faces = [f for f in part.faces() if f.geom_type == bd.GeomType.PLANE]
    largest = max(planar_faces, key=lambda f: f.area)
    plane = bd.Plane(largest)
    flat = plane.to_local_coords(largest)
    # Normalize so its bounding box minimum corner sits cleanly at (0, 0, 0)
    bb = flat.bounding_box()
    return bd.Pos(-bb.min.X, -bb.min.Y, -bb.min.Z) * flat
