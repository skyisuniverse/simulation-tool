"""Reusable geometric construction helpers for build123d structural CAD.

All functions keep build123d lazy-imported so module import stays instant.
"""

import math


def cylinder_between(p1, p2, radius, extend_both=0.0):
    """Create a solid cylinder aligned from 3D point p1 to p2."""
    import build123d as bd

    v1 = bd.Vector(*p1)
    v2 = bd.Vector(*p2)
    diff = v2 - v1
    length = diff.length
    if length < 1e-6:
        raise ValueError("cylinder_between requires distinct points")
    direction = diff.normalized()
    start = v1 - direction * extend_both
    total_len = length + 2.0 * extend_both
    plane = bd.Plane(origin=start, z_dir=direction)
    cyl = bd.Cylinder(
        radius=radius,
        height=total_len,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    return plane.location * cyl


def box_between(p1, p2, width, depth, extend_both=0.0):
    """Create a rectangular structural beam aligned from p1 to p2."""
    import build123d as bd

    v1 = bd.Vector(*p1)
    v2 = bd.Vector(*p2)
    diff = v2 - v1
    length = diff.length
    if length < 1e-6:
        raise ValueError("box_between requires distinct points")
    direction = diff.normalized()
    start = v1 - direction * extend_both
    total_len = length + 2.0 * extend_both
    plane = bd.Plane(origin=start, z_dir=direction)
    beam = bd.Box(
        width,
        depth,
        total_len,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    return plane.location * beam


def horizontal_bullet_tank(radius, cyl_len, head_ratio=0.75, axis="X"):
    """Create a smooth revolved horizontal cylindrical pressure vessel with ellipsoidal heads.

    Centered at (0, 0, 0), aligned along axis ('X' or 'Y').
    """
    import build123d as bd

    head_len = radius * head_ratio
    half_c = cyl_len / 2.0

    # Revolve in XZ plane around Z axis, then orient along X or Y
    pts_top = []
    n_arc = 10
    for i in range(n_arc + 1):
        ang = (math.pi / 2.0) * (i / n_arc)
        r = radius * math.cos(ang)
        z = half_c + head_len * math.sin(ang)
        pts_top.append((max(r, 0.0), z))

    pts_bot = []
    for i in range(n_arc + 1):
        ang = (math.pi / 2.0) * (i / n_arc)
        r = radius * math.sin(ang)
        z = -half_c - head_len * math.cos(ang)
        pts_bot.append((max(r, 0.0), z))

    # Build clean revolved profile with smooth splines for heads
    with bd.BuildPart() as bp:
        with bd.BuildSketch(bd.Plane.XZ):
            with bd.BuildLine():
                bd.Line((0.0, -half_c - head_len), (0.0, half_c + head_len))
                bd.Spline(list(reversed(pts_top)))
                bd.Line((radius, half_c), (radius, -half_c))
                bd.Spline(list(reversed(pts_bot)))
            bd.make_face()
        bd.revolve(axis=bd.Axis.Z, revolution_arc=360.0)

    solid = bp.part
    if axis == "X":
        return bd.Rot(0, 90, 0) * solid
    elif axis == "Y":
        return bd.Rot(-90, 0, 0) * solid
    return solid


def vertical_cryo_tank(radius, cyl_len, head_ratio=0.70):
    """Create a smooth vertical cylindrical cryogenic tank with ellipsoidal domes.

    Bottom of lower dome sits at Z = 0.
    """
    import build123d as bd

    head_len = radius * head_ratio
    solid = horizontal_bullet_tank(radius, cyl_len, head_ratio=head_ratio, axis="Z")
    return bd.Pos(0, 0, cyl_len / 2.0 + head_len) * solid


def swept_pipe(points, radius, bend_radius=None):
    """Create a smooth continuous pipe solid along a 3D list of waypoints with filleted bends."""
    import build123d as bd

    if len(points) < 2:
        raise ValueError("swept_pipe needs at least 2 points")

    if bend_radius is None:
        bend_radius = radius * 2.2

    pts = [bd.Vector(*p) for p in points]

    # Build filleted path manually with exact circular arcs so 3D bends never fail
    edges = []
    curr = pts[0]
    for i in range(1, len(pts) - 1):
        p_prev = pts[i - 1]
        p_curr = pts[i]
        p_next = pts[i + 1]
        d1 = (p_curr - p_prev)
        d2 = (p_next - p_curr)
        l1 = d1.length
        l2 = d2.length
        u1 = d1.normalized()
        u2 = d2.normalized()
        cos_a = max(-0.9999, min(0.9999, u1.dot(u2)))
        if cos_a > 0.9995:
            continue
        # Half deflection angle
        turn = math.acos(cos_a)
        tangent_dist = bend_radius * math.tan(turn / 2.0)
        max_t = min(l1 * 0.45, l2 * 0.45)
        if tangent_dist > max_t:
            tangent_dist = max_t
        arc_start = p_curr - u1 * tangent_dist
        arc_end = p_curr + u2 * tangent_dist
        # Midpoint on exact circular arc
        bisector = (-u1 + u2).normalized()
        eff_r = tangent_dist / math.tan(turn / 2.0)
        arc_center = p_curr + bisector * (eff_r / math.cos(turn / 2.0))
        arc_mid = arc_center - bisector * eff_r

        if (arc_start - curr).length > 1e-3:
            edges.append(bd.Edge.make_line(curr, arc_start))
        edges.append(bd.Edge.make_three_point_arc(arc_start, arc_mid, arc_end))
        curr = arc_end

    if (pts[-1] - curr).length > 1e-3:
        edges.append(bd.Edge.make_line(curr, pts[-1]))

    path = bd.Wire(edges)
    start_tan = (pts[1] - pts[0]).normalized()
    start_plane = bd.Plane(origin=pts[0], z_dir=start_tan)
    profile = start_plane * bd.Circle(radius)
    return bd.sweep(profile, path=path)


def fuse_many(shapes):
    """Fuse a non-empty list of shapes into a single solid/compound."""
    if not shapes:
        raise ValueError("fuse_many requires at least one shape")
    result = shapes[0]
    if len(shapes) > 1:
        result = result.fuse(*shapes[1:])
    return result
