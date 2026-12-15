"""Reusable parametric structural steel & truss geometry builders (build123d).

Built with clean exact placement helpers so structural members butt cleanly without
unintended overlaps or fragile multi-body booleans.
"""

import math


def strut_between(p1, p2, radius, trim_start=0.0, trim_end=0.0):
    """Create a cylindrical steel strut from 3D point p1 to p2 with optional end trims.

    Trimming the ends keeps diagonal struts cleanly terminated against column/chord
    surfaces with zero solid-to-solid overlap.
    """
    import build123d as bd

    v = bd.Vector(p2[0] - p1[0], p2[1] - p1[1], p2[2] - p1[2])
    total_len = v.length
    net_len = total_len - trim_start - trim_end
    if net_len <= 1.0:
        raise ValueError(f"Strut too short after trim: total={total_len}, net={net_len}")
    axis_dir = v.normalized()
    start = bd.Vector(*p1) + axis_dir * trim_start
    plane = bd.Plane(origin=start, z_dir=axis_dir)
    cyl = plane * bd.Cylinder(
        radius=radius,
        height=net_len,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    return cyl


def box_beam_between(p1, p2, width, height, up=(0.0, 0.0, 1.0), trim_start=0.0, trim_end=0.0):
    """Create a rectangular steel box girder between p1 and p2 oriented with 'up'."""
    import build123d as bd

    v = bd.Vector(p2[0] - p1[0], p2[1] - p1[1], p2[2] - p1[2])
    total_len = v.length
    net_len = total_len - trim_start - trim_end
    if net_len <= 1.0:
        raise ValueError(f"Box beam too short after trim: total={total_len}, net={net_len}")
    z_dir = v.normalized()
    up_v = bd.Vector(*up)
    if abs(z_dir.dot(up_v.normalized())) > 0.99:
        up_v = bd.Vector(1.0, 0.0, 0.0)
    x_dir = up_v.cross(z_dir).normalized()
    start = bd.Vector(*p1) + z_dir * trim_start
    plane = bd.Plane(origin=start, x_dir=x_dir, z_dir=z_dir)
    beam = plane * bd.Box(
        width,
        height,
        net_len,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    return beam


def make_label_compound(parts, label):
    """Wrap a list of labelled parts into a build123d Compound."""
    import build123d as bd

    return bd.Compound(children=parts, label=label)


def pipe_elbow_segments(points, radius):
    """Create a continuous smooth swept pipe along a polyline with rounded bend elbows."""
    import build123d as bd

    if len(points) < 2:
        raise ValueError("Need at least 2 points for pipe")
    # Build wire with tangent-filleted corners via Polyline + fillet or direct Sweep
    wire = bd.Wire.make_polygon([bd.Vector(*p) for p in points], close=False)
    if len(points) > 2:
        # Fillet interior vertices cleanly with bend radius = 2.2 * radius
        bend_r = min(radius * 2.2, 600.0)
        verts = [v for v in wire.vertices()][1:-1]
        try:
            wire = wire.fillet_2d(bend_r, verts)
        except Exception:
            pass
    start_pt = wire.position_at(0.0)
    start_tan = wire.tangent_at(0.0)
    profile = bd.Plane(origin=start_pt, z_dir=start_tan) * bd.Circle(radius)
    solid = bd.sweep(profile, path=wire, transition=bd.Transition.ROUND)
    return solid


def radial_angles(count, start_deg=0.0):
    """Return evenly spaced angles in degrees."""
    step = 360.0 / count
    return [start_deg + i * step for i in range(count)]


def polar_xy(cx, cy, radius, deg):
    """Return (x, y) on a circle of given radius at angle deg."""
    rad = math.radians(deg)
    return cx + radius * math.cos(rad), cy + radius * math.sin(rad)
