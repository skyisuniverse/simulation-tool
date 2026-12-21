"""Reusable build123d geometry primitives oriented in smartphone coordinates.

All functions keep build123d imports lazy inside function bodies or use attribute
access on the module (`import build123d as bd`) per the CAD model contract.
"""

import build123d as bd


def rounded_rect_y(width, height, radius, y0, y1, cx=0.0, cz=0.0):
    """Extrude a rounded rectangle in the XZ plane along Y from y0 to y1.

    Uses a right-handed transform so solid orientation stays positive:
    Plane.XY (x, y_2d, z_ext) -> Pos(0, y1, 0) * Rot(90, 0, 0) -> (x, y1 - z_ext, y_2d).
    """
    thk = y1 - y0
    assert thk > 0, f"Expected y1 > y0, got {y0}..{y1}"
    with bd.BuildSketch(bd.Plane.XY) as sk:
        with bd.Locations((cx, cz)):
            bd.RectangleRounded(width, height, radius)
    solid = bd.extrude(sk.sketch.face(), amount=thk)
    return bd.Pos(0.0, y1, 0.0) * bd.Rot(90.0, 0.0, 0.0) * solid


def capsule_y(width, height, y0, y1, cx=0.0, cz=0.0):
    """Extrude a horizontal or vertical stadium/capsule in XZ along Y from y0 to y1."""
    r = min(width, height) / 2.0 - 1e-4
    return rounded_rect_y(width, height, r, y0, y1, cx=cx, cz=cz)


def cylinder_y(radius, y0, y1, cx=0.0, cz=0.0):
    """Create a cylinder aligned along Y from y0 to y1 centered at (cx, cz)."""
    thk = y1 - y0
    assert thk > 0, f"Expected y1 > y0, got {y0}..{y1}"
    with bd.BuildSketch(bd.Plane.XY) as sk:
        with bd.Locations((cx, cz)):
            bd.Circle(radius)
    solid = bd.extrude(sk.sketch.face(), amount=thk)
    return bd.Pos(0.0, y1, 0.0) * bd.Rot(90.0, 0.0, 0.0) * solid


def capsule_x(length_z, thk_y, x0, x1, cy=0.0, cz=0.0):
    """Extrude a capsule in the YZ plane (height length_z along Z, width thk_y along Y)
    along X from x0 to x1.

    Plane.XY (u, v, w) -> Pos(x0, 0, 0) * Rot(0, 90, 0) maps:
      (u, v, w) -> (x0 + w, v, -u)  [Wait: check Rot(0, 90, 0): x'=z, y'=y, z'=-x]
    Let's place u = -z, v = y, w in [0, x1-x0]:
      (u, v, w) -> (x0 + w, v, -u) = (x0 + w, cy + v, cz - u).
    Since the capsule is symmetric in u and v, centering at (-cz, cy) maps cleanly to (cy, cz)!
    """
    span = x1 - x0
    assert span > 0, f"Expected x1 > x0, got {x0}..{x1}"
    r = min(length_z, thk_y) / 2.0 - 1e-4
    with bd.BuildSketch(bd.Plane.XY) as sk:
        with bd.Locations((-cz, cy)):
            bd.RectangleRounded(length_z, thk_y, r)
    solid = bd.extrude(sk.sketch.face(), amount=span)
    return bd.Pos(x0, 0.0, 0.0) * bd.Rot(0.0, 90.0, 0.0) * solid


def capsule_z(width_x, thk_y, z0, z1, cx=0.0, cy=0.0):
    """Extrude a capsule in the XY plane along Z from z0 to z1."""
    span = z1 - z0
    assert span > 0, f"Expected z1 > z0, got {z0}..{z1}"
    r = min(width_x, thk_y) / 2.0 - 1e-4
    with bd.BuildSketch(bd.Plane.XY.offset(z0)) as sk:
        with bd.Locations((cx, cy)):
            bd.RectangleRounded(width_x, thk_y, r)
    return bd.extrude(sk.sketch.face(), amount=span)


def cylinder_z(radius, z0, z1, cx=0.0, cy=0.0):
    """Create a cylinder aligned along Z from z0 to z1 centered at (cx, cy)."""
    span = z1 - z0
    assert span > 0, f"Expected z1 > z0, got {z0}..{z1}"
    with bd.BuildSketch(bd.Plane.XY.offset(z0)) as sk:
        with bd.Locations((cx, cy)):
            bd.Circle(radius)
    return bd.extrude(sk.sketch.face(), amount=span)
