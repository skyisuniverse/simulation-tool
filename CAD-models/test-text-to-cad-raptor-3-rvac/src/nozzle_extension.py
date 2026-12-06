"""SpaceX Raptor 3 Vacuum (RVac) — Regeneratively-Cooled Vacuum Nozzle Extension.

Spans Z = 0.0 mm (exit plane, ID 2,340 mm, exit manifold OD 2,420 mm) up to
Z = 2,250.0 mm (structural transition flange mating to the core chamber stub,
ID 1,045.8 mm).

Features:
- Smooth single-face Rao parabolic bell inner and outer skins (exact Bezier) with
  12 integral longitudinal anti-buckling stringer ribs formed between hoops
- Exit turnaround coolant manifold at Z = 0..54 mm
- Five hat-section anti-buckling external stiffening hoops
- Mid-bell regenerative coolant splitter/collector manifold at Z = 1,350 mm
- Upper extension header manifold & 36-bolt structural flange at Z = 2,148..2,250 mm
- Recessed gold-plated metallic cryogenic flange seal
- Conformal high-pressure methane transfer line linking upper and mid-bell manifolds
"""

import math

import build123d as bd
from cad import model

from lib import materials as mat
from lib import specs as s

# Azimuth angle (degrees) for the conformal methane regen transfer duct on the bell
REGEN_FEED_AZIMUTH_DEG = -25.0
UPPER_HEADER_Z_BOT = s.Z_JOINT - 110.0      # Z = 2140.0 mm
UPPER_HEADER_PORT_Z = s.Z_JOINT - 74.0      # Z = 2176.0 mm (boss top 2206 < flange bot 2212)
MID_MANIFOLD_HALF_H = 44.0                  # Z = 1306..1394 mm
REGEN_PIPE_RADIUS = 22.0                    # 44 mm OD conformal transfer line


def _revolve_xz_wire(edges: list, arc_deg: float = 360.0) -> bd.Solid:
    """Make a planar face on XZ from closed edges and revolve about +Z."""
    wire = bd.Wire(edges)
    face = bd.Face(wire)
    return bd.revolve(face, axis=bd.Axis.Z, revolution_arc=arc_deg)


def _bez_xz(p0: tuple[float, float], p1: tuple[float, float], p2: tuple[float, float]):
    """Create a quadratic Bezier edge in the XZ plane (Y = 0)."""
    return bd.Bezier((p0[0], 0.0, p0[1]), (p1[0], 0.0, p1[1]), (p2[0], 0.0, p2[1]))


def _upper_header_od() -> float:
    return s.vac_outer_r_at_z(UPPER_HEADER_Z_BOT) + 18.0


def _mid_manifold_od() -> float:
    return s.vac_outer_r_at_z(s.Z_MID_MANIFOLD) + 58.0


def _upper_port_face_r() -> float:
    """Radial position of the flat boss face on the upper header (clears flange OD)."""
    return s.R_JOINT_FLANGE_OD + 14.0


def _mid_port_center_r() -> float:
    """Radial center of the top-facing inlet boss on the mid-bell manifold."""
    return _mid_manifold_od() + 18.0


def _mid_port_top_z() -> float:
    """Z plane of the flat top mating face of the mid-bell regen inlet boss."""
    return s.Z_MID_MANIFOLD + MID_MANIFOLD_HALF_H + 14.0


def _stringer_bays() -> list[tuple[float, float]]:
    """Return clear (z_bot, z_top) spans between hoops and manifolds."""
    ring_spans = [(s.Z_EXIT, s.Z_EXIT_MANIFOLD_TOP)]
    for zc in s.HOOP_Z_LIST:
        scale = 1.0 + 0.18 * (1.0 - zc / s.Z_JOINT)
        half_h = 22.0 * scale
        ring_spans.append((zc - half_h, zc + half_h))
    ring_spans.append((s.Z_MID_MANIFOLD - MID_MANIFOLD_HALF_H, s.Z_MID_MANIFOLD + MID_MANIFOLD_HALF_H))
    ring_spans.append((UPPER_HEADER_Z_BOT, s.Z_JOINT))
    ring_spans.sort(key=lambda pair: pair[0])

    return [
        (z_low, z_high)
        for (_, z_low), (z_high, _) in zip(ring_spans[:-1], ring_spans[1:])
        if z_high - z_low > 60.0
    ]


def _build_bell_shell() -> bd.Solid:
    """Build the smooth Rao parabolic vacuum bell wall with integral axial stiffening ribs."""
    i0, i1, i2 = s.INNER_VAC_BEZ
    o0, o1, o2 = s.OUTER_VAC_BEZ

    e_inner = _bez_xz(i0, i1, i2)
    e_bot = bd.Line((i2[0], 0.0, i2[1]), (o2[0], 0.0, o2[1]))
    e_outer = _bez_xz(o2, o1, o0)
    e_top = bd.Line((o0[0], 0.0, o0[1]), (i0[0], 0.0, i0[1]))

    shell = _revolve_xz_wire([e_inner, e_bot, e_outer, e_top])

    # Fuse 12 integral longitudinal stiffening stringers cleanly into the outer skin
    # (embedded 2.5 mm inside the 10-16 mm bell wall to avoid coincident-surface splits,
    # trimmed 1.0 mm clear of each hoop/manifold edge so ribs never touch adjacent rings).
    rib_depth = 15.0
    embed = 2.5
    ang_deg = 1.35
    end_trim = 1.0

    rib_solids = []
    for z_bot, z_top in _stringer_bays():
        p0, p1, p2 = s.vac_outer_sub_bez(z_top - end_trim, z_bot + end_trim)
        in0 = (p0[0] - embed, p0[1])
        in1 = (p1[0] - embed, p1[1])
        in2 = (p2[0] - embed, p2[1])
        out0 = (p0[0] + rib_depth, p0[1])
        out1 = (p1[0] + rib_depth, p1[1])
        out2 = (p2[0] + rib_depth, p2[1])

        face = bd.Face(
            bd.Wire(
                [
                    _bez_xz(in0, in1, in2),
                    bd.Line((in2[0], 0.0, in2[1]), (out2[0], 0.0, out2[1])),
                    _bez_xz(out2, out1, out0),
                    bd.Line((out0[0], 0.0, out0[1]), (in0[0], 0.0, in0[1])),
                ]
            )
        )
        rib_proto = bd.Rot(0, 0, -ang_deg / 2.0) * bd.revolve(
            face, axis=bd.Axis.Z, revolution_arc=ang_deg
        )
        for k in range(s.STRINGER_COUNT):
            az = 15.0 + k * (360.0 / s.STRINGER_COUNT)
            rib_solids.append(bd.Rot(0, 0, az) * rib_proto)

    shell = shell + rib_solids
    shell.label = "vac_bell_shell"
    return mat.apply_material(shell, *mat.mat_nozzle_bell())


def _build_exit_manifold() -> bd.Solid:
    """Build the toroidal exit lip coolant turnaround manifold (Z = 0..54 mm, OD 2420 mm)."""
    z_bot = s.Z_EXIT
    z_top = s.Z_EXIT_MANIFOLD_TOP
    p0, p1, p2 = s.vac_outer_sub_bez(z_top, z_bot)

    r_top_skin = p0[0]
    r_bot_skin = p2[0]
    r_od = 1210.0

    e_inner = _bez_xz(p0, p1, p2)
    pts = [
        (r_bot_skin, z_bot),
        (r_od - 6.0, z_bot),
        (r_od, z_bot + 8.0),
        (r_od, z_top - 14.0),
        (r_od - 10.0, z_top - 4.0),
        (r_top_skin + 8.0, z_top),
        (r_top_skin, z_top),
    ]
    edges = [e_inner]
    for a, b in zip(pts[:-1], pts[1:]):
        edges.append(bd.Line((a[0], 0.0, a[1]), (b[0], 0.0, b[1])))

    solid = _revolve_xz_wire(edges)
    solid.label = "exit_turnaround_manifold"
    return mat.apply_material(solid, *mat.mat_nozzle_hoop())


def _build_stiffening_hoop(z_center: float, idx: int) -> bd.Solid:
    """Build a sculpted hat-section anti-buckling stiffening hoop conforming to the bell."""
    scale = 1.0 + 0.18 * (1.0 - z_center / s.Z_JOINT)
    base_h = 44.0 * scale
    crown_h = 20.0 * scale
    proj = 34.0 * scale

    z_bot = z_center - base_h / 2.0
    z_top = z_center + base_h / 2.0
    p0, p1, p2 = s.vac_outer_sub_bez(z_top, z_bot)

    r_top = p0[0]
    r_bot = p2[0]
    r_mid = s.vac_outer_r_at_z(z_center)
    r_crown = max(r_bot, r_mid) + proj
    r_step = max(r_bot, r_mid) + proj * 0.42

    z_c_bot = z_center - crown_h / 2.0
    z_c_top = z_center + crown_h / 2.0

    e_inner = _bez_xz(p0, p1, p2)
    pts = [
        (r_bot, z_bot),
        (r_step, z_bot),
        (r_crown - 4.0, z_c_bot),
        (r_crown, z_c_bot + 3.0),
        (r_crown, z_c_top - 3.0),
        (r_crown - 4.0, z_c_top),
        (r_step, z_top),
        (r_top, z_top),
    ]
    edges = [e_inner]
    for a, b in zip(pts[:-1], pts[1:]):
        edges.append(bd.Line((a[0], 0.0, a[1]), (b[0], 0.0, b[1])))

    hoop = _revolve_xz_wire(edges)
    hoop.label = f"stiffening_hoop_{idx}"
    return mat.apply_material(hoop, *mat.mat_nozzle_hoop())


def _build_mid_bell_manifold() -> bd.Solid:
    """Build the toroidal mid-bell regenerative coolant manifold with top-entry regen boss."""
    z_bot = s.Z_MID_MANIFOLD - MID_MANIFOLD_HALF_H
    z_top = s.Z_MID_MANIFOLD + MID_MANIFOLD_HALF_H
    p0, p1, p2 = s.vac_outer_sub_bez(z_top, z_bot)

    r_top = p0[0]
    r_bot = p2[0]
    r_od = _mid_manifold_od()

    e_inner = _bez_xz(p0, p1, p2)
    pts = [
        (r_bot, z_bot),
        (r_bot + 16.0, z_bot),
        (r_od - 10.0, z_bot + 14.0),
        (r_od, z_bot + 24.0),
        (r_od, z_top - 24.0),
        (r_od - 10.0, z_top - 14.0),
        (r_top + 16.0, z_top),
        (r_top, z_top),
    ]
    edges = [e_inner]
    for a, b in zip(pts[:-1], pts[1:]):
        edges.append(bd.Line((a[0], 0.0, a[1]), (b[0], 0.0, b[1])))

    manifold = _revolve_xz_wire(edges)

    # Integral elbow collector boss protruding radially and presenting a clean flat top face
    r_boss_c = _mid_port_center_r()
    z_boss_top = _mid_port_top_z()
    boss_r = REGEN_PIPE_RADIUS + 10.0

    radial_neck = (
        bd.Pos(r_od - 24.0, 0.0, s.Z_MID_MANIFOLD)
        * bd.Rot(0, 90, 0)
        * bd.Cylinder(
            boss_r - 2.0,
            (r_boss_c - (r_od - 24.0)),
            align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
        )
    )
    vert_socket = bd.Pos(r_boss_c, 0.0, s.Z_MID_MANIFOLD - boss_r * 0.7) * bd.Cylinder(
        boss_r,
        z_boss_top - (s.Z_MID_MANIFOLD - boss_r * 0.7),
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    boss_assy = bd.Rot(0, 0, REGEN_FEED_AZIMUTH_DEG) * (radial_neck + vert_socket)

    manifold = manifold + boss_assy
    manifold.label = "mid_bell_coolant_manifold"
    return mat.apply_material(manifold, *mat.mat_cryo_stainless())


def _build_upper_header_and_flange() -> tuple[bd.Solid, bd.Solid]:
    """Build the upper extension header manifold + 36-bolt flange and gold cryo seal."""
    z_bot = UPPER_HEADER_Z_BOT
    z_flange_bot = s.Z_JOINT - s.JOINT_FLANGE_THICK_LOWER
    z_top = s.Z_JOINT

    p0, p1, p2 = s.vac_outer_sub_bez(z_top, z_bot)
    r_top = p0[0]
    r_bot = p2[0]
    r_header_od = _upper_header_od()
    r_flange_od = s.R_JOINT_FLANGE_OD

    r_seal_in = r_top + 10.0
    r_seal_out = r_top + 16.0
    z_seal_bot = z_top - 2.5

    e_inner = _bez_xz(p0, p1, p2)
    pts = [
        (r_bot, z_bot),
        (r_bot + 10.0, z_bot),
        (r_header_od, z_bot + 10.0),
        (r_header_od, z_flange_bot - 4.0),
        (r_header_od + 3.0, z_flange_bot),
        (r_flange_od - 4.0, z_flange_bot),
        (r_flange_od, z_flange_bot + 4.0),
        (r_flange_od, z_top - 3.0),
        (r_flange_od - 3.0, z_top),
        (r_seal_out, z_top),
        (r_seal_out, z_seal_bot),
        (r_seal_in, z_seal_bot),
        (r_seal_in, z_top),
        (r_top, z_top),
    ]
    edges = [e_inner]
    for a, b in zip(pts[:-1], pts[1:]):
        edges.append(bd.Line((a[0], 0.0, a[1]), (b[0], 0.0, b[1])))

    header = _revolve_xz_wire(edges)

    # Integral machined flat port boss reaching cleanly past the flange OD
    r_face = _upper_port_face_r()
    boss_start = r_header_od - 20.0
    boss = (
        bd.Rot(0, 0, REGEN_FEED_AZIMUTH_DEG)
        * bd.Pos(boss_start, 0.0, UPPER_HEADER_PORT_Z)
        * bd.Rot(0, 90, 0)
        * bd.Cylinder(
            REGEN_PIPE_RADIUS + 8.0,
            r_face - boss_start,
            align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
        )
    )
    header = header + boss

    # Cut 36 flange bolt holes cleanly through the flange rim
    bolt_cutters = []
    for k in range(s.JOINT_BOLT_COUNT):
        ang = math.radians(k * 360.0 / s.JOINT_BOLT_COUNT)
        bx = s.R_JOINT_BOLT_CIRCLE * math.cos(ang)
        by = s.R_JOINT_BOLT_CIRCLE * math.sin(ang)
        hole = bd.Pos(bx, by, z_flange_bot - 5.0) * bd.Cylinder(
            8.0,
            s.JOINT_FLANGE_THICK_LOWER + 10.0,
            align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
        )
        bolt_cutters.append(hole)
    header = header - bolt_cutters
    assert len(header.solids()) == 1, f"Expected 1 solid in upper header, got {len(header.solids())}"
    header.label = "upper_extension_flange_header"
    mat.apply_material(header, *mat.mat_cryo_stainless())

    # Precision gold metallic cryo seal ring nested cleanly inside the flange gland
    seal_pts = [
        (r_seal_in + 0.3, z_seal_bot),
        (r_seal_out - 0.3, z_seal_bot),
        (r_seal_out - 0.3, z_top),
        (r_seal_in + 0.3, z_top),
    ]
    seal_edges = [
        bd.Line((a[0], 0.0, a[1]), (b[0], 0.0, b[1]))
        for a, b in zip(seal_pts, seal_pts[1:] + seal_pts[:1])
    ]
    seal = _revolve_xz_wire(seal_edges)
    seal.label = "joint_cryo_seal"
    mat.apply_material(seal, *mat.mat_cryo_gold_seal())

    return header, seal


def _build_bell_regen_transfer_pipe() -> bd.Solid:
    """Build the smooth hydroformed methane regen transfer duct linking upper & mid manifolds.

    Uses a filleted polyline path (zero spline overshoot): exits horizontally (+X) from
    the flat upper header boss face, bends cleanly down along the bell contour outside
    hoops 5 & 4, and bends smoothly vertical (-Z) onto the flat top face of the mid-bell boss.
    """
    r_top_face = _upper_port_face_r()
    r_mid_c = _mid_port_center_r()
    z_mid_top = _mid_port_top_z()

    pts = [
        (r_top_face, 0.0, UPPER_HEADER_PORT_Z),
        (r_top_face + 64.0, 0.0, UPPER_HEADER_PORT_Z),
        (r_mid_c, 0.0, z_mid_top + 130.0),
        (r_mid_c, 0.0, z_mid_top),
    ]
    path = bd.FilletPolyline(*pts, radius=56.0)
    start_plane = bd.Plane(origin=path @ 0, z_dir=path % 0)
    profile = start_plane * bd.Face(bd.Wire.make_circle(REGEN_PIPE_RADIUS))
    pipe = bd.sweep(profile, path=path)

    pipe = bd.Rot(0, 0, REGEN_FEED_AZIMUTH_DEG) * pipe
    pipe.label = "bell_regen_transfer_duct"
    return mat.apply_material(pipe, *mat.mat_cryo_stainless())


@model
def vac_nozzle_extension() -> bd.Compound:
    """Complete Raptor 3 Vacuum regeneratively-cooled nozzle extension subassembly."""
    bell = _build_bell_shell()
    exit_man = _build_exit_manifold()
    hoops = bd.Compound(
        children=[_build_stiffening_hoop(z, i) for i, z in enumerate(s.HOOP_Z_LIST, start=1)],
        label="stiffening_hoops",
    )
    mid_man = _build_mid_bell_manifold()
    upper_header, seal = _build_upper_header_and_flange()
    regen_pipe = _build_bell_regen_transfer_pipe()

    asm = bd.Compound(
        children=[bell, exit_man, hoops, mid_man, upper_header, seal, regen_pipe],
        label="vac_nozzle_extension",
    )

    bb = asm.bounding_box()
    assert abs(bb.min.Z - s.Z_EXIT) < 0.5, f"Expected exit at Z=0, got {bb.min.Z}"
    assert abs(bb.max.Z - s.Z_JOINT) < 0.5, f"Expected top at Z={s.Z_JOINT}, got {bb.max.Z}"
    assert abs(bb.size.X - 2420.0) < 2.0, f"Expected OD 2420 mm, got {bb.size.X}"
    return asm


if __name__ == "__main__":
    vac_nozzle_extension()
