"""Reusable CNC-plasma-cut flat steel plate geometry builders.

Every helper produces flat, uniform-thickness B-rep solids (extruded along +Z
from Z = 0 to Z = thickness) with plasma-safe clearances, stadium tab slots,
generous corner radii, and zero non-sheet features (no edge chamfers, no pockets,
no bosses).
"""

import math
import build123d as bd
from bd_materials import metals
from cad.build123d import materials as finish_materials

from lib.spec import (
    COLOR_STEEL_ACCENT,
    COLOR_STEEL_HEAVY,
    COLOR_STEEL_STD,
    SLOT_CLR,
    SLOT_W_HEAVY,
    SLOT_W_STD,
    T_HEAVY,
    T_STD,
)


def apply_plate_material(part, thickness=T_STD, accent=False, label=None):
    """Assign mild steel material and consistent workshop appearance."""
    if accent:
        part.material = finish_materials.powder_coat(
            COLOR_STEEL_ACCENT, finish="satin", substrate=metals.mild_steel()
        )
    else:
        part.material = metals.mild_steel()
        part.material.pbr = part.material.pbr.override(roughness=0.42, metalness=0.65)
        part.color = COLOR_STEEL_HEAVY if thickness >= T_HEAVY - 0.1 else COLOR_STEEL_STD
    if label is not None:
        part.label = label
    return part


def slot_width_for_tab(tab_thickness):
    """Return plasma-cut stadium slot width for a mating tab thickness."""
    if abs(tab_thickness - T_HEAVY) < 0.1:
        return SLOT_W_HEAVY
    if abs(tab_thickness - T_STD) < 0.1:
        return SLOT_W_STD
    return tab_thickness + 2.0 * SLOT_CLR


def stadium_slot_face(cx, cy, tab_length, tab_thickness, angle_deg=0.0):
    """Create a 2D plasma-cut stadium slot face centered at (cx, cy).

    The straight section of the slot is ``tab_length + 2 * SLOT_CLR`` long and
    ``slot_w = tab_thickness + 2 * SLOT_CLR`` wide, capped by semicircular ends
    of radius ``slot_w / 2``. A rectangular tab of size ``tab_length x tab_thickness``
    sits cleanly inside with ``SLOT_CLR`` air clearance on all four sides and
    zero sharp internal corners for the plasma arc.
    """
    slot_w = slot_width_for_tab(tab_thickness)
    overall_len = tab_length + 2.0 * SLOT_CLR + slot_w
    with bd.BuildSketch() as sk:
        with bd.Locations((cx, cy)):
            bd.SlotOverall(overall_len, slot_w, rotation=angle_deg)
    return sk.face()


def rounded_rect_face(cx, cy, width, height, radius, angle_deg=0.0):
    """Create a 2D rounded rectangle face centered at (cx, cy)."""
    r = min(radius, width / 2.0 - 0.5, height / 2.0 - 0.5)
    with bd.BuildSketch() as sk:
        with bd.Locations((cx, cy)):
            bd.RectangleRounded(width, height, r, rotation=angle_deg)
    return sk.face()


def rect_face(cx, cy, width, height, angle_deg=0.0):
    """Create a 2D sharp rectangle face centered at (cx, cy)."""
    with bd.BuildSketch() as sk:
        with bd.Locations((cx, cy)):
            bd.Rectangle(width, height, rotation=angle_deg)
    return sk.face()


def circle_face(cx, cy, diameter):
    """Create a 2D circle face centered at (cx, cy)."""
    with bd.BuildSketch() as sk:
        with bd.Locations((cx, cy)):
            bd.Circle(diameter / 2.0)
    return sk.face()


def bolt_circle_points(cx, cy, bcd, count, start_angle_deg=0.0):
    """Return list of (x, y) hole centers on a bolt circle."""
    r = bcd / 2.0
    pts = []
    for i in range(count):
        ang = math.radians(start_angle_deg + i * 360.0 / count)
        pts.append((cx + r * math.cos(ang), cy + r * math.sin(ang)))
    return pts


def bolt_square_points(cx, cy, pitch, angle_deg=0.0):
    """Return 4 corner (x, y) hole centers of a square bolt pattern."""
    h = pitch / 2.0
    rad = math.radians(angle_deg)
    ca, sa = math.cos(rad), math.sin(rad)
    raw = [(-h, -h), (h, -h), (h, h), (-h, h)]
    return [(cx + x * ca - y * sa, cy + x * sa + y * ca) for x, y in raw]


def extrude_plate(outer_face, thickness, holes=None, tabs=None, label=None, accent=False):
    """Build a flat CNC-plasma-cut steel plate from Z=0 to Z=thickness.

    Args:
        outer_face: 2D Face representing the main outer profile on XY.
        thickness: Plate thickness in mm (T_HEAVY or T_STD).
        holes: Optional list of 2D Faces to subtract (circles, slots, windows).
        tabs: Optional list of 2D Faces to fuse onto the outer boundary before cutting holes.
        label: Part label.
        accent: If True, paint in workshop safety-orange accent finish.
    """
    face = outer_face
    if tabs:
        for t in tabs:
            face = face + t
    if holes:
        cut_compound = holes[0]
        for h in holes[1:]:
            cut_compound = cut_compound + h
        face = face - cut_compound
    solid = bd.extrude(face, thickness, dir=(0, 0, 1))
    assert len(solid.solids()) == 1, f"Plate {label} must be 1 solid, got {len(solid.solids())}"
    return apply_plate_material(solid, thickness=thickness, accent=accent, label=label)


def add_edge_tabs(edge_p1, edge_p2, tab_centers_frac, tab_len, tab_depth, outward_sign=1.0):
    """Generate rectangular tab 2D faces protruding outward along an edge segment.

    Each tab overlaps 2.0 mm into the plate interior so unioning is clean and exact,
    while protruding ``tab_depth`` strictly outside the edge line.
    """
    x1, y1 = edge_p1
    x2, y2 = edge_p2
    dx, dy = x2 - x1, y2 - y1
    length = math.hypot(dx, dy)
    ux, uy = dx / length, dy / length
    # Outward unit normal (rotated -90 deg for CCW boundary if outward_sign=+1)
    nx, ny = uy * outward_sign, -ux * outward_sign
    angle_deg = math.degrees(math.atan2(dy, dx))
    overlap = 2.0
    total_h = tab_depth + overlap
    shift_n = (tab_depth - overlap) / 2.0
    faces = []
    for frac in tab_centers_frac:
        px = x1 + dx * frac + nx * shift_n
        py = y1 + dy * frac + ny * shift_n
        faces.append(rect_face(px, py, tab_len, total_h, angle_deg=angle_deg))
    return faces


def slotted_gearbox_cutouts(cx, cy, pilot_d, bolt_sq, hole_d, travel_mm, slide_angle_deg=0.0):
    """Create plasma-cut tension-adjustable slots for a square-flange planetary gearbox.

    The central pilot opening and all 4 mounting bolt holes are elongated into
    stadium slots along ``slide_angle_deg`` by ``±travel_mm / 2`` so the belt
    center distance can be adjusted cleanly without machined parts.
    """
    cuts = []
    # Central elongated pilot slot
    with bd.BuildSketch() as sk_pilot:
        with bd.Locations((cx, cy)):
            bd.SlotOverall(pilot_d + travel_mm, pilot_d, rotation=slide_angle_deg)
    cuts.append(sk_pilot.face())

    # 4 slotted mounting holes
    for hx, hy in bolt_square_points(cx, cy, bolt_sq, angle_deg=slide_angle_deg):
        with bd.BuildSketch() as sk_h:
            with bd.Locations((hx, hy)):
                bd.SlotOverall(hole_d + travel_mm, hole_d, rotation=slide_angle_deg)
        cuts.append(sk_h.face())
    return cuts


def polygon_filleted_face(points, fillet_r):
    """Create a CCW 2D polygon face with filleted vertices."""
    with bd.BuildSketch() as sk:
        with bd.BuildLine():
            bd.Polyline(*points, close=True)
        bd.make_face()
        if fillet_r > 0:
            bd.fillet(sk.vertices(), fillet_r)
    return sk.face()
