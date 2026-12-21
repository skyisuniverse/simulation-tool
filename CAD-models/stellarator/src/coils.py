"""3D non-planar superconducting modular coils and poloidal equilibrium trim coils.

Exact Helias-5 stellarator symmetry means all 40 modular coils (8 per field period)
are rigid placements of just 4 unique B-rep coil assemblies:
  - Inner superconducting HTS winding pack (gleaming gold-copper conductor jacket)
  - Outer load-bearing machined structural casing spine (dark cast steel/bronze)
  - Cryogenic terminal feed boss on the outboard crest

Also provides the upper and lower Poloidal Field (PF) equilibrium trim rings
with 10 stainless structural clamp collars at the 36-deg symmetry planes.
"""

import math

import build123d as bd
from bd_materials import metals
from cad import model
from cad.build123d import materials, memo

from lib import spec

N_COIL_SECTIONS = 32  # Smooth periodic cross-section stations per coil loop


def _build_swept_coil_layer(
    u: float,
    r_min: float,
    r_max: float,
    half_b: float,
    chamfer: float = 10.0,
    n_total: int = N_COIL_SECTIONS,
) -> bd.Solid:
    """Loft one closed 3D non-planar coil layer in the twist-free CWS-normal frame."""
    r_mid = 0.5 * (r_min + r_max)
    hr = 0.5 * (r_max - r_min)
    ch = min(chamfer, hr * 0.45, half_b * 0.45)

    prof_2d = (
        (r_mid - hr + ch, -half_b),
        (r_mid + hr - ch, -half_b),
        (r_mid + hr, -half_b + ch),
        (r_mid + hr, half_b - ch),
        (r_mid + hr - ch, half_b),
        (r_mid - hr + ch, half_b),
        (r_mid - hr, half_b - ch),
        (r_mid - hr, -half_b + ch),
    )

    def section_face(th: float) -> bd.Face:
        p, _t, r_vec, b_vec = spec.coil_frame(th, u)
        pts = [
            (
                p[0] + lr * r_vec[0] + lb * b_vec[0],
                p[1] + lr * r_vec[1] + lb * b_vec[1],
                p[2] + lr * r_vec[2] + lb * b_vec[2],
            )
            for lr, lb in prof_2d
        ]
        return bd.Face(bd.Wire.make_polygon(pts, close=True))

    half = n_total // 2
    s1 = bd.loft([section_face(2.0 * math.pi * i / n_total) for i in range(0, half + 1)])
    s2 = bd.loft([section_face(2.0 * math.pi * i / n_total) for i in range(half, n_total + 1)])
    full = s1 + s2
    sols = full.solids()
    assert len(sols) == 1, f"Expected 1 closed coil solid, got {len(sols)}"
    assert sols[0].is_valid, "Swept coil solid is invalid"
    return sols[0]


@memo
def _build_modular_coil_parts(type_idx: int) -> tuple[bd.Solid, bd.Solid, bd.Solid]:
    """Build (winding_pack, outer_casing, terminal_box) for coil type_idx in 0..3."""
    u = spec.COIL_U_RAD[type_idx]

    # Inner HTS winding pack: radial [-62, +9.0] mm, toroidal width 76 mm (half=38)
    winding_pack = _build_swept_coil_layer(u, -62.0, 9.0, half_b=38.0, chamfer=10.0)

    # Outer structural casing spine: radial [+11.5, +64] mm, toroidal width 86 mm (half=43)
    # 2.5 mm G10 cryogenic ground-insulation groove guarantees 0.000 mm^3 interference
    outer_casing = _build_swept_coil_layer(u, 11.5, 64.0, half_b=43.0, chamfer=10.0)

    # Compact cryogenic electrical/He terminal header box perched on top-outboard flank (theta=32 deg)
    th_term = math.radians(32.0)
    p, t_vec, r_vec, b_vec = spec.coil_frame(th_term, u)
    # Start just proud of outer casing outer face (+64.5 mm) so it touches cleanly with 0 overlap
    origin = bd.Vector(
        p[0] + 64.2 * r_vec[0],
        p[1] + 64.2 * r_vec[1],
        p[2] + 64.2 * r_vec[2],
    )
    term_plane = bd.Plane(origin=origin, x_dir=bd.Vector(*t_vec), z_dir=bd.Vector(*r_vec))
    # Chamfered rectangular terminal header housing: 72 mm along coil x 58 mm wide x 48 mm tall
    tw, tb, th_box, c = 36.0, 29.0, 48.0, 6.0
    t_pts = [
        term_plane.from_local_coords((x, y, 0.0))
        for x, y in (
            (-tw + c, -tb), (tw - c, -tb), (tw, -tb + c), (tw, tb - c),
            (tw - c, tb), (-tw + c, tb), (-tw, tb - c), (-tw, -tb + c),
        )
    ]
    t_base = bd.extrude(bd.Face(bd.Wire.make_polygon(t_pts, close=True)), th_box)
    # Trim any tiny curved corner bite against outer_casing
    trimmed = t_base - outer_casing
    term_sol = sorted(trimmed.solids(), key=lambda s: s.volume, reverse=True)[0]
    return winding_pack, outer_casing, term_sol


def _make_coil_compound(type_idx: int) -> bd.Compound:
    pack, casing, term = _build_modular_coil_parts(type_idx)

    pack.label = "hts_winding_pack"
    pack.material = metals.copper()
    pack.material.pbr = pack.material.pbr.override(roughness=0.28, metalness=0.92)
    pack.color = spec.COLOR_COIL_PACK

    casing.label = "structural_casing"
    casing.material = metals.bronze()
    casing.material.pbr = casing.material.pbr.override(roughness=0.38, metalness=0.85)
    casing.color = spec.COLOR_COIL_CASING

    term.label = "cryo_terminal_box"
    term.material = materials.brushed(substrate=metals.stainless())
    term.color = spec.COLOR_COIL_CLAMP

    return bd.Compound(children=[pack, casing, term], label=f"coil_type_{type_idx + 1}")


@model
def modular_coil_1():
    return _make_coil_compound(0)


@model
def modular_coil_2():
    return _make_coil_compound(1)


@model
def modular_coil_3():
    return _make_coil_compound(2)


@model
def modular_coil_4():
    return _make_coil_compound(3)


@memo
def _build_pf_ring_and_clamp() -> tuple[bd.Solid, bd.Solid]:
    """Build one circular superconducting Poloidal Field (PF) ring coil and one clamp collar."""
    r = spec.PF_RING_R
    hw = spec.PF_RING_W / 2.0
    hh = spec.PF_RING_H / 2.0
    ch = 14.0

    # Profile in XZ plane (Y=0) revolved around Z-axis
    pts = [
        (r - hw + ch, 0.0, -hh),
        (r + hw - ch, 0.0, -hh),
        (r + hw, 0.0, -hh + ch),
        (r + hw, 0.0, hh - ch),
        (r + hw - ch, 0.0, hh),
        (r - hw + ch, 0.0, hh),
        (r - hw, 0.0, hh - ch),
        (r - hw, 0.0, -hh + ch),
    ]
    prof = bd.Face(bd.Wire.make_polygon(pts, close=True))
    ring = bd.revolve(prof, bd.Axis.Z, 360.0).solids()[0]

    # Machined stainless clamping saddle band wrapping outside the PF ring (+18 mm thick, 5 deg arc)
    pad = 18.0
    ch2 = 16.0
    hw2 = hw + pad
    hh2 = hh + pad
    pts_out = [
        (r - hw2 + ch2, 0.0, -hh2),
        (r + hw2 - ch2, 0.0, -hh2),
        (r + hw2, 0.0, -hh2 + ch2),
        (r + hw2, 0.0, hh2 - ch2),
        (r + hw2 - ch2, 0.0, hh2),
        (r - hw2 + ch2, 0.0, hh2),
        (r - hw2, 0.0, hh2 - ch2),
        (r - hw2, 0.0, -hh2 + ch2),
    ]
    # Inner hole enlarged by 0.25 mm clearance so clamp never shares volume with ring
    hw_i = hw + 0.25
    hh_i = hh + 0.25
    ch_i = ch
    pts_in = [
        (r - hw_i + ch_i, 0.0, -hh_i),
        (r + hw_i - ch_i, 0.0, -hh_i),
        (r + hw_i, 0.0, -hh_i + ch_i),
        (r + hw_i, 0.0, hh_i - ch_i),
        (r + hw_i - ch_i, 0.0, hh_i),
        (r - hw_i + ch_i, 0.0, hh_i),
        (r - hw_i, 0.0, hh_i - ch_i),
        (r - hw_i, 0.0, -hh_i + ch_i),
    ]
    outer_f = bd.Face(bd.Wire.make_polygon(pts_out, close=True))
    inner_f = bd.Face(bd.Wire.make_polygon(pts_in, close=True))
    collar_ring_face = outer_f - inner_f
    clamp_arc = 3.2  # degrees (~144 mm wide collar)
    clamp = bd.Rot(0, 0, -clamp_arc / 2.0) * bd.revolve(collar_ring_face, bd.Axis.Z, clamp_arc).solids()[0]
    return ring, clamp


@model
def pf_trim_coils():
    """Upper and lower Poloidal Field (PF) equilibrium trim rings with 20 clamp collars."""
    ring_base, clamp_base = _build_pf_ring_and_clamp()

    ring_base.label = "pf_coil_ring"
    ring_base.material = materials.anodized("#2f4f6f")
    ring_base.color = spec.COLOR_PF_COIL

    clamp_base.label = "pf_clamp_collar"
    clamp_base.material = materials.brushed(substrate=metals.stainless())
    clamp_base.color = spec.COLOR_COIL_CLAMP

    children = []
    for side_name, z_sign in (("upper", 1.0), ("lower", -1.0)):
        z = z_sign * spec.PF_RING_Z
        r_inst = bd.Pos(0, 0, z) * ring_base
        r_inst.label = f"pf_coil_{side_name}"
        children.append(r_inst)

        for k in range(2 * spec.N_FP):
            ang = k * spec.HALF_PERIOD_DEG  # Every 36 deg (bean & triangular planes)
            c_inst = bd.Pos(0, 0, z) * bd.Rot(0, 0, ang) * clamp_base
            c_inst.label = f"pf_clamp_{side_name}_{k + 1}"
            children.append(c_inst)

    return bd.Compound(children=children, label="pf_trim_coils")


@model
def modular_coil_cage():
    """Complete 40-coil non-planar modular magnet cage (5 periods x 8 coils)."""
    prototypes = [
        modular_coil_1().shape,
        modular_coil_2().shape,
        modular_coil_3().shape,
        modular_coil_4().shape,
    ]
    children = []
    for global_idx, p, ctype, zrot, flip in spec.all_coil_placements_deg():
        proto = prototypes[ctype]
        if flip:
            placed = bd.Rot(0, 0, zrot) * bd.Rot(180, 0, 0) * proto
        else:
            placed = bd.Rot(0, 0, zrot) * proto
        placed.label = f"coil_p{p + 1}_{global_idx % spec.COILS_PER_PERIOD + 1}"
        children.append(placed)
    return bd.Compound(children=children, label="modular_coil_cage")


if __name__ == "__main__":
    modular_coil_cage()
    pf_trim_coils()
