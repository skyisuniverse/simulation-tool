"""Reusable clean B-rep geometry helpers for StarASU-1200 CAD modules.

Uses lazy `import build123d as bd` (attribute-style) and exact placement math
so mating solids meet cleanly at Z=0 or target datums with zero unwanted overlaps.
"""

import math
import build123d as bd
from bd_materials import metals, plastics
from cad.build123d import materials as cad_mat

from .constants import (
    COL_AI_CYAN,
    COL_HSI_ORANGE,
    COL_SAFETY_LANE,
    COL_STEEL_DARK,
    COL_STEEL_MID,
)


def paint_powder(shape, color_hex: str, finish: str = "satin"):
    """Assigns mild-steel powder coat finish with an explicit sRGB hex color."""
    shape.material = cad_mat.powder_coat(color_hex, finish=finish)
    shape.color = color_hex
    return shape


def paint_stainless(shape, color_hex: str | None = None):
    """Assigns stainless brushed material."""
    shape.material = metals.stainless()
    if color_hex:
        shape.color = color_hex
    return shape


def paint_aluminum(shape, color_hex: str | None = None):
    """Assigns aluminum material."""
    shape.material = metals.aluminum()
    if color_hex:
        shape.color = color_hex
    return shape


def box_on_z(w: float, d: float, h: float, cx: float = 0.0, cy: float = 0.0, z0: float = 0.0):
    """Axis-aligned box resting with its bottom face at z0."""
    return bd.Pos(cx, cy, z0 + h / 2.0) * bd.Box(w, d, h)


def cyl_on_z(radius: float, height: float, cx: float = 0.0, cy: float = 0.0, z0: float = 0.0):
    """Vertical cylinder resting with its bottom face at z0."""
    return bd.Pos(cx, cy, z0 + height / 2.0) * bd.Cylinder(radius, height)


def horizontal_vessel(radius: float, total_len: float, axis: str = "X"):
    """Pressure vessel with cylindrical shell and hemispherical heads centered at origin."""
    cyl_len = max(100.0, total_len - 2.0 * radius)
    # Build along Z first, then orient cleanly
    shell = bd.Cylinder(radius, cyl_len)
    cap_top = bd.Pos(0, 0, cyl_len / 2.0) * bd.Sphere(radius)
    cap_bot = bd.Pos(0, 0, -cyl_len / 2.0) * bd.Sphere(radius)
    vessel = shell + cap_top + cap_bot
    if axis == "X":
        return vessel.rotate(bd.Axis.Y, 90)
    if axis == "Y":
        return vessel.rotate(bd.Axis.X, 90)
    return vessel


def pipe_segment(p1: tuple[float, float, float], p2: tuple[float, float, float], radius: float):
    """Straight cylindrical pipe segment between 3D points p1 and p2."""
    dx = p2[0] - p1[0]
    dy = p2[1] - p1[1]
    dz = p2[2] - p1[2]
    length = math.sqrt(dx * dx + dy * dy + dz * dz)
    if length < 1e-3:
        raise ValueError("Zero-length pipe segment")
    mid = ((p1[0] + p2[0]) / 2.0, (p1[1] + p2[1]) / 2.0, (p1[2] + p2[2]) / 2.0)
    cyl = bd.Cylinder(radius, length)
    # Align +Z axis of cylinder to vector (dx, dy, dz)
    ux, uy, uz = dx / length, dy / length, dz / length
    if abs(uz) > 0.9999:
        if uz < 0:
            cyl = cyl.rotate(bd.Axis.X, 180.0)
    else:
        # Cross product of (0,0,1) with (ux,uy,uz) is (-uy, ux, 0)
        angle_deg = math.degrees(math.acos(max(-1.0, min(1.0, uz))))
        rot_axis = bd.Axis((0, 0, 0), (-uy, ux, 0))
        cyl = cyl.rotate(rot_axis, angle_deg)
    return bd.Pos(*mid) * cyl


def pipe_run(points: list[tuple[float, float, float]], radius: float, label: str, color_hex: str):
    """Fused multi-segment pipe run with spherical elbow joints (no self-overlap seams)."""
    if len(points) < 2:
        raise ValueError("Pipe run needs >= 2 points")
    acc = pipe_segment(points[0], points[1], radius)
    for i in range(1, len(points) - 1):
        acc = acc + (bd.Pos(*points[i]) * bd.Sphere(radius * 1.06))
        acc = acc + pipe_segment(points[i], points[i + 1], radius)
    acc.label = label
    paint_powder(acc, color_hex)
    return acc


def robot_ramp(
    x0: float,
    y0: float,
    z0: float,
    run_len: float,
    width: float,
    rise_h: float,
    direction: str = "+X",
    label: str = "robot_ramp",
):
    """8-degree humanoid-accessible ramp with non-slip deck and side safety curbs.

    Rises from z0 at start edge to z0 + rise_h along direction ('+X', '-X', '+Y', '-Y').
    """
    # Right-triangle wedge in XZ plane (extents x in [0, run_len], z in [0, rise_h])
    pts = [(0.0, 0.0), (run_len, 0.0), (run_len, rise_h)]
    with bd.BuildPart() as bp:
        with bd.BuildSketch(bd.Plane.XZ):
            bd.Polygon(*pts)
        bd.extrude(amount=width / 2.0, both=True)
    wedge = bp.part
    # Side guide rails (curbs) on top edges so humanoids never step off edge
    slope_len = math.hypot(run_len, rise_h)
    slope_deg = math.degrees(math.atan2(rise_h, run_len))
    rail_h = 950.0
    rail_bar = bd.Box(slope_len, 60.0, 60.0).rotate(bd.Axis.Y, -slope_deg)
    mid_x = run_len / 2.0
    mid_z = rise_h / 2.0 + rail_h
    rail_l = bd.Pos(mid_x, width / 2.0 - 50.0, mid_z) * rail_bar
    rail_r = bd.Pos(mid_x, -width / 2.0 + 50.0, mid_z) * rail_bar
    posts = []
    n_posts = max(2, int(run_len // 2200) + 1)
    for i in range(n_posts):
        frac = i / (n_posts - 1)
        px = 120.0 + frac * (run_len - 240.0)
        pz_base = (px / run_len) * rise_h
        for sy in (-1, 1):
            posts.append(box_on_z(60.0, 60.0, rail_h, px, sy * (width / 2.0 - 50.0), pz_base))

    ramp_solid = wedge
    for p in posts:
        ramp_solid = ramp_solid + p
    ramp_solid = ramp_solid + rail_l + rail_r

    if direction == "-X":
        ramp_solid = ramp_solid.rotate(bd.Axis.Z, 180.0)
    elif direction == "+Y":
        ramp_solid = ramp_solid.rotate(bd.Axis.Z, 90.0)
    elif direction == "-Y":
        ramp_solid = ramp_solid.rotate(bd.Axis.Z, -90.0)

    placed = bd.Pos(x0, y0, z0) * ramp_solid
    placed.label = label
    paint_powder(placed, COL_STEEL_MID)
    return placed


def localization_pylon(x: float, y: float, z0: float = 0.0, label: str = "uwb_pylon"):
    """UWB + AprilTag visual-inertial localization beacon mast for bipedal robot navigation."""
    base = box_on_z(520.0, 520.0, 180.0, 0.0, 0.0, 0.0)
    mast = cyl_on_z(75.0, 4000.0, 0.0, 0.0, 180.0)
    tag_panel = box_on_z(460.0, 460.0, 460.0, 0.0, 0.0, 2200.0)
    post = base + mast + tag_panel
    post.label = f"{label}_mast"
    paint_powder(post, COL_SAFETY_LANE)

    beacon = cyl_on_z(130.0, 320.0, 0.0, 0.0, 4180.0)
    beacon.label = f"{label}_uwb_dome"
    paint_powder(beacon, COL_AI_CYAN, finish="gloss")

    return bd.Pos(x, y, z0) * bd.Compound(children=[post, beacon], label=label)


def cryo_valve_unit(
    x: float,
    y: float,
    z_pipe: float = 1150.0,
    facing: str = "-Y",
    handwheel_z: float = 1150.0,
    label: str = "cryo_valve",
):
    """Extended-stem cryogenic valve with standardized HSI orange D-ring handwheel.

    Designed for <=25 N*m humanoid actuation with 350 mm frost-free thermal stem.
    """
    # Valve body along X axis
    body = bd.Cylinder(130.0, 460.0).rotate(bd.Axis.Y, 90.0)
    flange_l = bd.Pos(-230.0, 0.0, 0.0) * bd.Cylinder(195.0, 45.0).rotate(bd.Axis.Y, 90.0)
    flange_r = bd.Pos(230.0, 0.0, 0.0) * bd.Cylinder(195.0, 45.0).rotate(bd.Axis.Y, 90.0)
    bonnet = bd.Pos(0.0, -240.0, 0.0) * bd.Cylinder(65.0, 360.0).rotate(bd.Axis.X, 90.0)
    valve_metal = body + flange_l + flange_r + bonnet
    valve_metal.label = f"{label}_body"
    paint_stainless(valve_metal)

    # Ergonomic HSI orange handwheel (torus rim + spokes + center hub) facing -Y
    rim = bd.Torus(165.0, 22.0).rotate(bd.Axis.X, 90.0)
    spoke1 = bd.Box(310.0, 34.0, 34.0)
    spoke2 = bd.Box(34.0, 34.0, 310.0)
    hub = bd.Cylinder(48.0, 65.0).rotate(bd.Axis.X, 90.0)
    wheel = bd.Pos(0.0, -455.0, 0.0) * (rim + spoke1 + spoke2 + hub)
    wheel.label = f"{label}_hsi_handwheel"
    paint_powder(wheel, COL_HSI_ORANGE, finish="gloss")

    comp = bd.Compound(children=[valve_metal, wheel], label=label)
    if facing == "+Y":
        comp = comp.rotate(bd.Axis.Z, 180.0)
    elif facing == "+X":
        comp = comp.rotate(bd.Axis.Z, 90.0)
    elif facing == "-X":
        comp = comp.rotate(bd.Axis.Z, -90.0)

    return bd.Pos(x, y, z_pipe) * comp
