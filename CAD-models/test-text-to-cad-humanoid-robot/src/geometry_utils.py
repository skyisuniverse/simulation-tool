"""Reusable smooth sculptural CAD primitives, material setters, and joint helpers.

Designed for clean OCCT topology, smooth automotive-grade curvature, and zero
boolean/loft pitfalls.
"""

import math
import build123d as bd
from bd_materials import glass, metals, plastics

from specs import PALETTE


# ---------------------------------------------------------------------------
# Material Factories (instantiated lazily inside model bodies)
# ---------------------------------------------------------------------------
def apply_material(shape, kind: str, label: str | None = None):
    """Assign realistic physical material + PBR look + hex color to a shape."""
    if label is not None:
        shape.label = label

    if kind == "shell_pearl":
        mat = plastics.abs_()
        mat.pbr = mat.pbr.override(
            roughness=0.22,
            metalness=0.04,
            transmission=0.0,
            opacity=1.0,
            clearcoat=0.55,
            clearcoat_roughness=0.12,
        )
        shape.material = mat
        shape.color = PALETTE["shell_pearl"]
    elif kind == "shell_silver":
        mat = metals.aluminum()
        mat.pbr = mat.pbr.override(roughness=0.28, metalness=0.78)
        shape.material = mat
        shape.color = PALETTE["shell_silver"]
    elif kind == "frame_graphite":
        mat = metals.aluminum()
        mat.pbr = mat.pbr.override(roughness=0.42, metalness=0.68)
        shape.material = mat
        shape.color = PALETTE["frame_graphite"]
    elif kind == "actuator_dark":
        mat = metals.titanium()
        mat.pbr = mat.pbr.override(roughness=0.34, metalness=0.76)
        shape.material = mat
        shape.color = PALETTE["actuator_dark"]
    elif kind == "titanium_accent":
        mat = metals.titanium()
        mat.pbr = mat.pbr.override(roughness=0.22, metalness=0.90)
        shape.material = mat
        shape.color = PALETTE["titanium_accent"]
    elif kind == "chrome_rod":
        mat = metals.stainless()
        mat.pbr = mat.pbr.override(roughness=0.10, metalness=0.96)
        shape.material = mat
        shape.color = PALETTE["chrome_rod"]
    elif kind == "elastomer":
        mat = plastics.tpu()
        mat.pbr = mat.pbr.override(roughness=0.84, metalness=0.0)
        shape.material = mat
        shape.color = PALETTE["elastomer"]
    elif kind == "visor":
        # Rich glossy smoked obsidian glass: subtle depth revealing internal optics
        mat = glass.soda_lime()
        mat.pbr = mat.pbr.override(
            roughness=0.03,
            metalness=0.08,
            transmission=0.72,
            clearcoat=1.0,
            clearcoat_roughness=0.02,
            ior=1.56,
        )
        shape.material = mat
        shape.color = PALETTE["visor_tint"]
    elif kind == "optics_lens":
        mat = glass.borosilicate()
        mat.pbr = mat.pbr.override(
            roughness=0.05, metalness=0.15, clearcoat=1.0, clearcoat_roughness=0.03
        )
        shape.material = mat
        shape.color = PALETTE["optics_lens"]
    elif kind == "led_cyan":
        mat = plastics.pmma()
        mat.pbr = mat.pbr.override(
            roughness=0.15,
            metalness=0.0,
            emissive=PALETTE["led_cyan"],
            emissive_intensity=1.8,
        )
        shape.material = mat
        shape.color = PALETTE["led_cyan"]
    elif kind == "battery_cell":
        mat = metals.aluminum()
        mat.pbr = mat.pbr.override(roughness=0.35, metalness=0.65)
        shape.material = mat
        shape.color = PALETTE["battery_cell"]
    elif kind == "copper_coil":
        mat = metals.copper()
        mat.pbr = mat.pbr.override(roughness=0.26, metalness=0.92)
        shape.material = mat
        shape.color = PALETTE["copper_coil"]
    else:
        raise ValueError(f"Unknown material kind: {kind!r}")

    return shape


# ---------------------------------------------------------------------------
# Smooth Superellipse / Asymmetric Organic Section & Loft Builders
# ---------------------------------------------------------------------------
def superellipse_face(
    rx: float,
    ry_front: float,
    ry_back: float | None = None,
    z: float = 0.0,
    x_shift: float = 0.0,
    y_shift: float = 0.0,
    n: float = 2.4,
    pts: int = 28,
    rx_inner: float | None = None,
    side: int = 1,
) -> bd.Face:
    """Create a smooth closed planar face at height z using an asymmetric superellipse.

    - ry_front extends toward -Y (front of robot).
    - ry_back extends toward +Y (back of robot); defaults to ry_front.
    - rx_inner optionally sets the medial (-side * X) half-width distinct from lateral (+side * X).
    """
    if ry_back is None:
        ry_back = ry_front
    rx_pos = rx if side > 0 else (rx_inner if rx_inner is not None else rx)
    rx_neg = (rx_inner if rx_inner is not None else rx) if side > 0 else rx

    coords = []
    for i in range(pts):
        theta = 2.0 * math.pi * i / pts
        ct, st = math.cos(theta), math.sin(theta)
        ux = math.copysign(abs(ct) ** (2.0 / n), ct)
        uy = math.copysign(abs(st) ** (2.0 / n), st)
        x = x_shift + ux * (rx_pos if ux >= 0.0 else rx_neg)
        # -Y is front (st < 0), +Y is back (st > 0)
        y = y_shift + uy * (ry_back if uy >= 0.0 else ry_front)
        coords.append((x, y, z))

    edge = bd.Edge.make_spline(coords, periodic=True)
    return bd.Face(bd.Wire(edge))


def loft_stations(stations: list[dict], ruled: bool = False) -> bd.Solid:
    """Loft evenly-spaced superellipse stations into a smooth organic Solid.

    Each station dict accepts keys of superellipse_face:
    z, rx, ry_front, ry_back (opt), x_shift (opt), y_shift (opt), n (opt),
    rx_inner (opt), side (opt), pts (opt).
    """
    faces = [superellipse_face(**st) for st in stations]
    solid = bd.loft(faces, ruled=ruled)
    return solid


def shell_arc_face(
    rx_out: float,
    ry_front_out: float,
    ry_back_out: float,
    thickness: float,
    ang_start_deg: float,
    ang_end_deg: float,
    z: float = 0.0,
    x_shift: float = 0.0,
    y_shift: float = 0.0,
    n: float = 2.4,
    arc_pts: int = 18,
) -> bd.Face:
    """Build a closed curved C-section armor shell face between ang_start_deg and ang_end_deg.

    Angle convention: 0 deg = +X, -90 deg (270 deg) = -Y (front), +90 deg = +Y (back), 180 deg = -X.
    Produces clean separate front/rear/side armor fairings with real physical panel gaps!
    """
    def eval_pt(theta_deg: float, inset: float) -> tuple[float, float, float]:
        th = math.radians(theta_deg)
        ct, st = math.cos(th), math.sin(th)
        ux = math.copysign(abs(ct) ** (2.0 / n), ct)
        uy = math.copysign(abs(st) ** (2.0 / n), st)
        rx = max(2.0, rx_out - inset)
        ry_f = max(2.0, ry_front_out - inset)
        ry_b = max(2.0, ry_back_out - inset)
        x = x_shift + ux * rx
        y = y_shift + uy * (ry_b if uy >= 0.0 else ry_f)
        return (x, y, z)

    angles = [
        ang_start_deg + (ang_end_deg - ang_start_deg) * i / (arc_pts - 1)
        for i in range(arc_pts)
    ]
    outer_pts = [eval_pt(a, 0.0) for a in angles]
    inner_pts = [eval_pt(a, thickness) for a in reversed(angles)]

    e_out = bd.Edge.make_spline(outer_pts)
    e_cap1 = bd.Edge.make_line(outer_pts[-1], inner_pts[0])
    e_in = bd.Edge.make_spline(inner_pts)
    e_cap2 = bd.Edge.make_line(inner_pts[-1], outer_pts[0])
    return bd.Face(bd.Wire([e_out, e_cap1, e_in, e_cap2]))


def loft_shell_stations(stations: list[dict], ruled: bool = False) -> bd.Solid:
    """Loft curved armor shell sections into a contoured fairing solid."""
    faces = [shell_arc_face(**st) for st in stations]
    return bd.loft(faces, ruled=ruled)


def make_actuator_drum(
    center: tuple[float, float, float],
    axis: str,
    radius: float,
    width: float,
    ring_radius: float | None = None,
    ring_width: float = 2.0,
    label_prefix: str = "actuator",
    both_caps: bool = True,
    cap_side: int = 1,
) -> list[bd.Shape]:
    """Create a sleek precision rotary harmonic-drive actuator housing + titanium accent ring(s).

    axis: 'X', 'Y', or 'Z'.
    Returns list of colored, non-overlapping solid parts ready to include in a link Compound.
    """
    cx, cy, cz = center
    rot = {"X": bd.Rot(0, 90, 0), "Y": bd.Rot(-90, 0, 0), "Z": bd.Rot(0, 0, 0)}[axis]
    pos = bd.Pos(cx, cy, cz) * rot

    # Core drum with subtle edge chamfers
    core_w = width - (2.0 * (ring_width + 0.4) if both_caps else (ring_width + 0.4))
    core_offset = 0.0 if both_caps else -cap_side * (ring_width + 0.4) / 2.0
    drum = bd.Cylinder(radius, max(4.0, core_w))
    c_val = min(2.2, radius * 0.12, max(4.0, core_w) * 0.18)
    try:
        drum = drum.chamfer(c_val, None, drum.edges())
    except Exception:
        pass
    drum = pos * bd.Pos(0, 0, core_offset) * drum
    apply_material(drum, "actuator_dark", f"{label_prefix}_drum")

    parts = [drum]

    r_ring = ring_radius if ring_radius is not None else radius * 0.86
    r_inner = r_ring * 0.62
    cap_sides = (-1, 1) if both_caps else (cap_side,)
    for s in cap_sides:
        z_cap = core_offset + s * (max(4.0, core_w) / 2.0 + 0.35 + ring_width / 2.0)
        # Machined brushed titanium ring
        ring = bd.Cylinder(r_ring, ring_width) - bd.Cylinder(r_inner, ring_width + 1.0)
        try:
            ring = ring.chamfer(min(0.6, ring_width * 0.25), None, ring.edges())
        except Exception:
            pass
        ring = pos * bd.Pos(0, 0, z_cap) * ring
        tag = "pos" if s > 0 else "neg"
        apply_material(ring, "titanium_accent", f"{label_prefix}_ring_{tag}")
        parts.append(ring)

        # Recessed dark center encoder cap
        hub = bd.Cylinder(r_inner - 0.6, ring_width * 0.85)
        hub = pos * bd.Pos(0, 0, z_cap - s * 0.15) * hub
        apply_material(hub, "frame_graphite", f"{label_prefix}_hub_{tag}")
        parts.append(hub)

    return parts


def make_clevis_fork(
    center: tuple[float, float, float],
    axis: str,
    ear_span: float,
    ear_thick: float,
    ear_radius: float,
    stem_dir: tuple[float, float, float],
    stem_length: float,
    label: str,
    material: str = "frame_graphite",
) -> bd.Shape:
    """Build a sculpted rounded dual-ear clevis yoke straddling a joint drum.

    axis: 'X' or 'Y' (axis of the joint pin).
    ear_span: center-to-center distance between the two fork ears (inner clearance = ear_span - ear_thick).
    stem_dir: unit direction along Z (+1 up, -1 down) where the fork merges into its limb.
    """
    cx, cy, cz = center
    sz = stem_dir[2]
    # Build two rounded stadium ears straddling the pin axis
    ears = []
    for s in (-1, 1):
        if axis == "X":
            # Ears lie in YZ plane at X = cx + s * ear_span/2
            ear_cyl = bd.Pos(cx + s * ear_span / 2.0, cy, cz) * bd.Rot(0, 90, 0) * bd.Cylinder(ear_radius, ear_thick)
            ear_bar = (
                bd.Pos(cx + s * ear_span / 2.0, cy, cz + sz * stem_length / 2.0)
                * bd.Box(ear_thick, ear_radius * 1.85, stem_length)
            )
            ear = ear_cyl + ear_bar
        elif axis == "Y":
            # Ears lie in XZ plane at Y = cy + s * ear_span/2
            ear_cyl = bd.Pos(cx, cy + s * ear_span / 2.0, cz) * bd.Rot(-90, 0, 0) * bd.Cylinder(ear_radius, ear_thick)
            ear_bar = (
                bd.Pos(cx, cy + s * ear_span / 2.0, cz + sz * stem_length / 2.0)
                * bd.Box(ear_radius * 1.85, ear_thick, stem_length)
            )
            ear = ear_cyl + ear_bar
        else:
            raise ValueError(axis)
        ears.append(ear)

    # Bridge across the base of the fork
    bridge_z = cz + sz * (stem_length - 6.0)
    if axis == "X":
        bridge = bd.Pos(cx, cy, bridge_z) * bd.Box(ear_span + ear_thick, ear_radius * 1.75, 14.0)
    else:
        bridge = bd.Pos(cx, cy, bridge_z) * bd.Box(ear_radius * 1.75, ear_span + ear_thick, 14.0)

    yoke = ears[0] + ears[1] + bridge
    apply_material(yoke, material, label)
    return yoke


def capsule_z(
    center_xy: tuple[float, float],
    z_bot: float,
    z_top: float,
    rx: float,
    ry: float,
    n: float = 2.4,
    cap_frac: float = 0.14,
) -> bd.Solid:
    """Create a smoothly rounded vertical capsule-loft solid from z_bot to z_top."""
    x0, y0 = center_xy
    h = z_top - z_bot
    dz = max(1.5, h * cap_frac)
    stations = [
        {"z": z_bot,            "rx": rx * 0.42, "ry_front": ry * 0.42, "x_shift": x0, "y_shift": y0, "n": 2.0, "pts": 20},
        {"z": z_bot + dz * 0.5, "rx": rx * 0.86, "ry_front": ry * 0.86, "x_shift": x0, "y_shift": y0, "n": n,   "pts": 20},
        {"z": z_bot + dz * 1.3, "rx": rx,        "ry_front": ry,        "x_shift": x0, "y_shift": y0, "n": n,   "pts": 20},
        {"z": z_top - dz * 1.3, "rx": rx,        "ry_front": ry,        "x_shift": x0, "y_shift": y0, "n": n,   "pts": 20},
        {"z": z_top - dz * 0.5, "rx": rx * 0.86, "ry_front": ry * 0.86, "x_shift": x0, "y_shift": y0, "n": n,   "pts": 20},
        {"z": z_top,            "rx": rx * 0.42, "ry_front": ry * 0.42, "x_shift": x0, "y_shift": y0, "n": 2.0, "pts": 20},
    ]
    return loft_stations(stations)


def connect_revolute(
    name: str,
    parent: bd.Shape,
    child: bd.Shape,
    origin: tuple[float, float, float],
    direction: tuple[float, float, float],
    angular_range: tuple[float, float],
    angle: float = 0.0,
    nested: bool = False,
):
    """Create and pair a RevoluteJoint between parent and child cleanly.

    When nested=True (pairing across nested sub-assemblies), attaches the matching
    RigidJoint at the moving joint's exact frame without calling connect_to.
    """
    j = bd.RevoluteJoint(
        name,
        parent,
        axis=bd.Axis(origin, direction),
        angular_range=angular_range,
    )
    bd.RigidJoint(name, child, j.location)
    if not nested:
        j.connect_to(child.joints[name], angle=angle)
    return j
