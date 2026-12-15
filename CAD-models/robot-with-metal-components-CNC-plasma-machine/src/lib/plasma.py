"""Reusable flat CNC plasma-cut metal plate builders and materials.

Every solid built through this module is a pure flat 2D profile extruded to constant
thickness T_HEAVY (6.0 mm) or T_STRUCT (3.0 mm) — 100% producible on a 2-axis CNC
plasma cutting table with zero milling, turning, or press-brake bending.
"""

import math
import build123d as bd
from bd_materials import metals
from cad.build123d import materials as cad_materials


# --- Materials (all mild steel physics: 7850 kg/m^3) ---

def mat_heavy_steel():
    """6.0 mm hot-rolled A36 mild steel with dark mill-scale gunmetal look."""
    m = metals.mild_steel()
    m.pbr = m.pbr.override(metalness=0.80, roughness=0.50)
    return m


def mat_truss_steel():
    """3.0 mm brushed/cleaned mild steel structural truss plates."""
    m = cad_materials.brushed(substrate=metals.mild_steel())
    m.pbr = m.pbr.override(metalness=0.88, roughness=0.32)
    return m


def mat_armor_orange():
    """3.0 mm mild steel exoskeleton accent panels in satin industrial safety orange."""
    return cad_materials.powder_coat(
        "#D85E24",
        finish="satin",
        substrate=metals.mild_steel(),
    )


def mat_armor_charcoal():
    """3.0 mm mild steel armor/shroud panels in satin dark charcoal."""
    return cad_materials.powder_coat(
        "#2A3038",
        finish="satin",
        substrate=metals.mild_steel(),
    )


def apply_style(part, kind="heavy"):
    """Assign native steel material and display color after all geometric operations."""
    if kind == "heavy":
        part.material = mat_heavy_steel()
        part.color = "#4C5661"
    elif kind == "truss":
        part.material = mat_truss_steel()
        part.color = "#A3ADB8"
    elif kind == "orange":
        part.material = mat_armor_orange()
    elif kind == "charcoal":
        part.material = mat_armor_charcoal()
    else:
        part.material = mat_heavy_steel()
        part.color = "#4C5661"
    return part


# --- 2D Plasma-Cut Geometry Primitives (always on XY plane, Z=0 -> Z=t) ---

def _ensure_ccw(pts):
    """Ensure polygon vertices are counter-clockwise in XY so face normal is +Z."""
    area = 0.0
    n = len(pts)
    for i in range(n):
        x1, y1 = pts[i]
        x2, y2 = pts[(i + 1) % n]
        area += x1 * y2 - x2 * y1
    return list(pts) if area >= 0 else list(reversed(pts))


def polygon_face(pts, fillet_r=0.0):
    """Build a closed planar XY face from 2D points, with optional corner rounding."""
    ccw = _ensure_ccw(pts)
    wire = bd.Wire.make_polygon([bd.Vector(x, y, 0.0) for x, y in ccw], close=True)
    face = bd.Face(wire)
    if fillet_r and fillet_r > 0.0:
        verts = face.vertices()
        if verts:
            face = bd.fillet(verts, radius=fillet_r)
    return face


def rect_face(w, h, cx=0.0, cy=0.0, fillet_r=0.0):
    """Axis-aligned rectangle face centered at (cx, cy) with optional corner fillets."""
    hw, hh = w / 2.0, h / 2.0
    pts = [
        (cx - hw, cy - hh),
        (cx + hw, cy - hh),
        (cx + hw, cy + hh),
        (cx - hw, cy + hh),
    ]
    return polygon_face(pts, fillet_r=fillet_r)


def slot_face(length, width, cx=0.0, cy=0.0, angle_deg=0.0, corner_r=None):
    """Plasma-cut rectangular slot with small corner reliefs centered at (cx, cy).

    Corner radius defaults to 0.8 mm for 6 mm slots and 0.6 mm for 3 mm slots, matching
    the tab clearances in dims.py so square tabs seat with zero geometric interference.
    """
    if corner_r is None:
        corner_r = 0.8 if width >= 5.0 else 0.6
    face = rect_face(length, width, 0.0, 0.0, fillet_r=corner_r)
    if angle_deg:
        face = face.rotate(bd.Axis.Z, angle_deg)
    if cx or cy:
        face = bd.Pos(cx, cy, 0.0) * face
    return face


def circle_face(diameter, cx=0.0, cy=0.0):
    """Circular planar XY face centered at (cx, cy)."""
    f = bd.Face(bd.Wire.make_circle(diameter / 2.0))
    if cx or cy:
        f = bd.Pos(cx, cy, 0.0) * f
    return f


def bolt_circle_holes(count, bcd, hole_d, cx=0.0, cy=0.0, start_angle_deg=0.0):
    """Return list of circular hole faces evenly spaced on a bolt circle diameter."""
    holes = []
    r = bcd / 2.0
    for i in range(count):
        ang = math.radians(start_angle_deg + i * 360.0 / count)
        holes.append(circle_face(hole_d, cx + r * math.cos(ang), cy + r * math.sin(ang)))
    return holes


def actuator_mount_holes(bore_d, bolt_count, bcd, bolt_d, cx=0.0, cy=0.0, start_angle_deg=0.0):
    """Center bearing/actuator bore plus circular bolt mounting pattern."""
    holes = [circle_face(bore_d, cx, cy)]
    holes.extend(bolt_circle_holes(bolt_count, bcd, bolt_d, cx, cy, start_angle_deg))
    return holes


def add_tabs(base_face, tabs):
    """Union rectangular tab faces onto a base 2D plate profile.

    Each entry in `tabs` is (cx, cy, length, width, angle_deg), where `length` is along
    the rotated X axis and `width` is along the rotated Y axis. Overlap slightly into
    the base face (by >= 1.0 mm) to ensure clean 2D boolean union.
    """
    result = base_face
    for cx, cy, length, width, angle_deg in tabs:
        tab = rect_face(length, width, 0.0, 0.0, fillet_r=0.0)
        if angle_deg:
            tab = tab.rotate(bd.Axis.Z, angle_deg)
        tab = bd.Pos(cx, cy, 0.0) * tab
        result = result + tab
    return result


def cut_features(base_face, cutouts):
    """Subtract a list of 2D cutout faces (holes, slots, truss pockets) from a 2D face."""
    if not cutouts:
        return base_face
    result = base_face
    for cut in cutouts:
        result = result - cut
    return result


def extrude_plate(face_2d, thickness, label, style="heavy", centered_z=True):
    """Extrude a 2D XY plasma-cut profile into a constant-thickness flat metal plate.

    If centered_z=True, plate spans [-thickness/2, +thickness/2] along Z.
    If centered_z=False, plate spans [0, thickness] along Z.
    """
    solid = bd.extrude(face_2d, thickness, dir=(0, 0, 1))
    if centered_z:
        solid = bd.Pos(0, 0, -thickness / 2.0) * solid
    # Ensure we return a single Part/Solid cleanly labelled and styled
    solid.label = label
    apply_style(solid, style)
    return solid


def truss_triangle(p1, p2, p3, fillet_r=3.5):
    """Filleted triangular Warren-truss lightening pocket for CNC plasma steel spars."""
    return polygon_face([p1, p2, p3], fillet_r=fillet_r)


def truss_trapezoid(x0, x1, y_bot0, y_top0, y_bot1, y_top1, fillet_r=4.0):
    """Filleted trapezoidal lightening window between x0 and x1."""
    pts = [
        (x0, y_bot0),
        (x1, y_bot1),
        (x1, y_top1),
        (x0, y_top0),
    ]
    return polygon_face(pts, fillet_r=fillet_r)


def place_in_yz(plate_xy, x_center):
    """Orient a plate built in XY (thickness along Z, centered) onto the YZ plane at X=x_center.

    Mapping: local X -> world Y, local Y -> world Z, local Z (thickness) -> world X.
    Wait: Rotation(90, 0, 90) or explicit plane? Let's verify exact right-handed basis!
    If local X -> world +Y, local Y -> world +Z, then local Z = X x Y -> world (+Y) x (+Z) = +X!
    Let's check: bd.Plane(origin=(x_center, 0, 0), x_dir=(0, 1, 0), z_dir=(1, 0, 0))
    Wait: x_dir=(0,1,0), z_dir=(1,0,0) => y_dir = z_dir x x_dir = (1,0,0) x (0,1,0) = (0,0,1) = +Z!
    EXACT!
    """
    plane = bd.Plane(origin=(x_center, 0.0, 0.0), x_dir=(0, 1, 0), z_dir=(1, 0, 0))
    return plane.location * plate_xy


def place_in_xz(plate_xy, y_center):
    """Orient a plate built in XY (thickness along Z, centered) onto the XZ plane at Y=y_center.

    Mapping: local X -> world +X, local Y -> world +Z, local Z (thickness) -> world -Y.
    Check: z_dir = (0, -1, 0), x_dir = (1, 0, 0) => y_dir = z x x = (0,-1,0) x (1,0,0) = (0,0,1) = +Z!
    EXACT!
    """
    plane = bd.Plane(origin=(0.0, y_center, 0.0), x_dir=(1, 0, 0), z_dir=(0, -1, 0))
    return plane.location * plate_xy


def place_in_xy(plate_xy, z_center):
    """Place a plate built in XY (thickness along Z, centered) horizontally at Z=z_center."""
    return bd.Pos(0.0, 0.0, z_center) * plate_xy
