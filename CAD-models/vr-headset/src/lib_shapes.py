"""Shared pure-geometry builders for the curved toroidal visor and facial contours.

No module-level build123d kernel objects: `import build123d as bd` stays lazy
until called inside a `@model` body.
"""

import math
import build123d as bd

import dims


def silhouette_wire(inset: float = 0.0, y_plane: float = 0.0) -> bd.Wire:
    """Create a smooth, single-edge periodic closed spline wire of the visor outline on Y = y_plane."""
    pts_half = dims.visor_half_silhouette_points(inset=inset)
    # Build full symmetric loop without duplicating endpoints (0, top) and (0, nose_z)
    pts_full = list(pts_half) + [(-x, z) for (x, z) in reversed(pts_half[1:-1])]
    pts_3d = [bd.Vector(x, y_plane, z) for (x, z) in pts_full]
    edge = bd.Spline(*pts_3d, periodic=True)
    return bd.Wire([edge])


def silhouette_face(inset: float = 0.0, y_plane: float = 0.0) -> bd.Face:
    """Create a planar Face of the sculpted visor silhouette on Y = y_plane."""
    return bd.Face(silhouette_wire(inset=inset, y_plane=y_plane))


def silhouette_prism(inset: float, y_start: float, y_end: float) -> bd.Solid:
    """Extrude the visor silhouette cleanly from y_start to y_end along +Y."""
    length = y_end - y_start
    assert length > 0.0, f"Expected y_end > y_start, got {y_start}..{y_end}"
    face = silhouette_face(inset=inset, y_plane=y_start)
    return bd.extrude(face, amount=length, dir=(0, 1, 0))


def toroidal_dome_shell(
    r_outer: float,
    r_inner: float,
    z_half: float = 56.0,
    half_angle_deg: float = 46.0,
) -> bd.Solid:
    """Create a smooth double-curved toroidal dome shell centered on -Y.

    Vertical profile in YZ (X=0) is two concentric circular arcs of radii
    `R_VERT_DOME` and `R_VERT_DOME - (r_outer - r_inner)` revolving around the
    vertical axis at (0, Y_WRAP_CENTER, 0).
    """
    thickness = r_outer - r_inner
    assert thickness > 0.0, "r_outer must exceed r_inner"

    r_v_out = dims.R_VERT_DOME
    r_v_in = dims.R_VERT_DOME - thickness
    # Center of vertical dome arcs in YZ plane so outer arc apex sits at Y = Y_WRAP_CENTER - r_outer
    y_v_center = dims.Y_WRAP_CENTER - r_outer + r_v_out

    def _arc_pt(rv: float, z: float) -> tuple[float, float, float]:
        dy = math.sqrt(max(1.0, rv * rv - z * z))
        return (0.0, y_v_center - dy, z)

    p_out_bot = _arc_pt(r_v_out, -z_half)
    p_out_mid = _arc_pt(r_v_out, 0.0)
    p_out_top = _arc_pt(r_v_out, z_half)

    p_in_bot = _arc_pt(r_v_in, -z_half)
    p_in_mid = _arc_pt(r_v_in, 0.0)
    p_in_top = _arc_pt(r_v_in, z_half)

    e_out = bd.ThreePointArc(p_out_bot, p_out_mid, p_out_top)
    e_top = bd.Line(p_out_top, p_in_top)
    e_in = bd.ThreePointArc(p_in_top, p_in_mid, p_in_bot)
    e_bot = bd.Line(p_in_bot, p_out_bot)

    prof = bd.Face(bd.Wire([e_out, e_top, e_in, e_bot]))
    axis_z = bd.Axis((0.0, dims.Y_WRAP_CENTER, 0.0), (0.0, 0.0, 1.0))

    # Revolve symmetrically around the -Y direction:
    # Start profile lies at X=0, Y < Y_WRAP_CENTER, so rotate -half_angle_deg first, then revolve +2*half_angle_deg.
    prof_start = bd.Rotation(0, 0, -half_angle_deg) * prof.moved(
        bd.Location((0.0, -dims.Y_WRAP_CENTER, 0.0))
    )
    prof_start = prof_start.moved(bd.Location((0.0, dims.Y_WRAP_CENTER, 0.0)))
    return bd.revolve(prof_start, axis=axis_z, revolution_arc=2.0 * half_angle_deg)


def toroidal_solid_from_front(
    r_outer: float,
    y_back: float = 40.0,
    z_half: float = 56.0,
    half_angle_deg: float = 46.0,
) -> bd.Solid:
    """Solid volume bounded in front by the double-curved toroidal dome at r_outer
    and extending cleanly rearward past y_back.
    """
    r_v_out = dims.R_VERT_DOME
    y_v_center = dims.Y_WRAP_CENTER - r_outer + r_v_out

    def _arc_pt(z: float) -> tuple[float, float, float]:
        dy = math.sqrt(max(1.0, r_v_out * r_v_out - z * z))
        return (0.0, y_v_center - dy, z)

    p_bot = _arc_pt(-z_half)
    p_mid = _arc_pt(0.0)
    p_top = _arc_pt(z_half)
    # Keep inner radial boundary strictly < Y_WRAP_CENTER so revolution never crosses axis
    y_lim = min(y_back, dims.Y_WRAP_CENTER - 20.0)
    p_back_top = (0.0, y_lim, z_half)
    p_back_bot = (0.0, y_lim, -z_half)

    e_out = bd.ThreePointArc(p_bot, p_mid, p_top)
    e_top = bd.Line(p_top, p_back_top)
    e_back = bd.Line(p_back_top, p_back_bot)
    e_bot = bd.Line(p_back_bot, p_bot)

    prof = bd.Face(bd.Wire([e_out, e_top, e_back, e_bot]))
    axis_z = bd.Axis((0.0, dims.Y_WRAP_CENTER, 0.0), (0.0, 0.0, 1.0))

    prof_start = bd.Rotation(0, 0, -half_angle_deg) * prof.moved(
        bd.Location((0.0, -dims.Y_WRAP_CENTER, 0.0))
    )
    prof_start = prof_start.moved(bd.Location((0.0, dims.Y_WRAP_CENTER, 0.0)))
    return bd.revolve(prof_start, axis=axis_z, revolution_arc=2.0 * half_angle_deg)


def rear_wrap_cylinder(
    radius: float = dims.CHASSIS_REAR_WRAP_R,
    center_y: float = dims.CHASSIS_REAR_WRAP_CY,
    z_height: float = 120.0,
) -> bd.Solid:
    """Vertical cylinder representing the rear curved mounting surface of the chassis."""
    return bd.Pos(0.0, center_y, 0.0) * bd.Cylinder(radius, z_height)


def surface_normal_at(x: float, z: float, r_outer: float = dims.R_GLASS_OUTER) -> tuple[float, float, float]:
    """Approximate outward unit normal (pointing forward/-Y) of the toroidal dome at (x, z)."""
    y = dims.visor_front_y(x, z, radius=r_outer)
    # Horizontal radial vector away from (0, Y_WRAP_CENTER)
    nx = x
    ny = y - dims.Y_WRAP_CENTER
    horiz_len = math.hypot(nx, ny)
    # Vertical slope dz/dr from vertical dome radius
    r_v = dims.R_VERT_DOME
    nz = z / max(1.0, math.sqrt(max(1.0, r_v * r_v - z * z))) * horiz_len
    mag = math.sqrt(nx * nx + ny * ny + nz * nz)
    return (nx / mag, ny / mag, nz / mag)


def orientation_from_z_axis(direction: tuple[float, float, float]) -> bd.Plane:
    """Build a local Plane whose Z axis aligns with `direction`."""
    vec = bd.Vector(*direction).normalized()
    # Pick a stable reference up vector not parallel to vec
    ref = bd.Vector(0, 0, 1) if abs(vec.Z) < 0.9 else bd.Vector(1, 0, 0)
    x_dir = ref.cross(vec).normalized()
    return bd.Plane(origin=(0, 0, 0), x_dir=x_dir, z_dir=vec)


def sculpted_chassis_blank(inset_mid: float = 0.0, front_taper: float = 1.6, rear_taper: float = 0.8) -> bd.Solid:
    """Lofted organic visor blank with gentle barrel curvature from front to rear."""
    # Evenly spaced sections from well ahead of the glass to well behind the rear rim
    sections = [
        silhouette_face(inset=inset_mid + front_taper, y_plane=-54.0),
        silhouette_face(inset=inset_mid, y_plane=-22.0),
        silhouette_face(inset=inset_mid + rear_taper, y_plane=28.0),
    ]
    return bd.loft(sections)
