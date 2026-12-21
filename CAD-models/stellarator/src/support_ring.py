"""Central structural support ring, coil mounting brackets, intercoil struts, and PF spider.

Architecture (W7-X class):
- 5-lobed pentagonal cast stainless-steel Central Support Ring (CSR) tracking R_axis(phi),
  assembled from 5 identical bolted 72-deg sectors with upper/lower flanges and ribbed pockets.
- 40 radial coil-to-CSR inboard mounting brackets (4 unique B-reps x 10 stellarator instances)
  trimmed conformally to both the coil outer casing and CSR outer wall.
- 110 intercoil lateral shear struts (22 per field period x 5) tying adjacent non-planar coils
  at upper, lower, and outboard flanks while keeping equatorial port windows at 0 and 36 deg clear.
- Upper and lower cryogenic PF-coil spider frames (hub rings, 10 vertical columns each, 10 radial
  cantilever beams each) grounding both Poloidal Field trim rings directly onto the CSR.
"""

import math

import build123d as bd
from bd_materials import metals
from cad import model
from cad.build123d import materials, memo

from coils import _build_modular_coil_parts, _build_pf_ring_and_clamp
from lib import spec

# PF support spider dimensions (grounded on CSR flanges Z = +/- 390 to PF clamps Z = +/- 1020)
SPIDER_COL_R = 975.0        # Inside CSR flange [905, 1345] at 0 deg and [735, 1035] at 36 deg
SPIDER_COL_RAD = 36.0       # 72 mm OD tubular cryogenic columns
SPIDER_HUB_IN_R = 925.0
SPIDER_HUB_OUT_R = 1035.0
SPIDER_HUB_HALF_H = 45.0    # Z in [975, 1065] mm (centered at PF_RING_Z = 1020)
SPIDER_BEAM_W = 68.0
SPIDER_BEAM_H = 82.0        # Centered at PF_RING_Z = 1020


def _csr_sector_plan_face(r_in_offset: float, r_out_offset: float, z: float) -> bd.Face:
    """Create one 72-deg 5-lobed annular sector Face at elevation z."""
    n = 24
    pts_out = []
    pts_in = []
    for k in range(n + 1):
        phi = spec.PERIOD_RAD * k / n
        r_in, r_out = spec.csr_radii(phi)
        r_i = r_in + r_in_offset
        r_o = r_out + r_out_offset
        pts_in.append((r_i * math.cos(phi), r_i * math.sin(phi), z))
        pts_out.append((r_o * math.cos(phi), r_o * math.sin(phi), z))
    e_out = bd.Edge.make_spline(pts_out)
    e_end = bd.Edge.make_line(pts_out[-1], pts_in[-1])
    e_in = bd.Edge.make_spline(list(reversed(pts_in)))
    e_start = bd.Edge.make_line(pts_in[0], pts_out[0])
    return bd.Face(bd.Wire([e_out, e_end, e_in, e_start]))


@memo
def _build_csr_sector_solid() -> bd.Solid:
    """Build one 72-deg 5-lobed I-section cast stainless Central Support Ring sector."""
    hz = spec.CSR_HALF_Z
    ft = spec.CSR_FLANGE_THK
    web_h = 2.0 * (hz - ft)

    # Upper & lower machined flanges (full radial width)
    top_flange = bd.extrude(_csr_sector_plan_face(0.0, 0.0, hz - ft), ft)
    bot_flange = bd.extrude(_csr_sector_plan_face(0.0, 0.0, -hz), ft)

    # Recessed central structural web (deep machined outboard pocket for stiffness + weight)
    web = bd.extrude(_csr_sector_plan_face(12.0, -95.0, -(hz - ft)), web_h)

    # Radial stiffening ribs & bolted sector end-plates inside the outboard pocket
    rib_angles_deg = (1.8, 18.0, 36.0, 54.0, 70.2)
    rib_thk = 30.0
    ribs = []
    for deg in rib_angles_deg:
        phi = math.radians(deg)
        r_in, r_out = spec.csr_radii(phi)
        # Span from inner web to slightly shy of outer lip so it stays inside the curved perimeter
        r_a = r_in + 14.0
        r_b = r_out - 6.0
        length = r_b - r_a
        r_mid = 0.5 * (r_a + r_b)
        rib = bd.Rot(0, 0, deg) * bd.Pos(r_mid, 0, 0) * bd.Box(length, rib_thk, web_h + 2.0)
        ribs.append(rib)

    # Trim ribs cleanly to the full outer/inner 5-lobed envelope
    envelope = bd.extrude(_csr_sector_plan_face(0.0, 0.0, -hz), 2.0 * hz)
    rib_union = ribs[0]
    for r in ribs[1:]:
        rib_union = rib_union + r
    rib_trimmed = rib_union & envelope

    sector = top_flange + bot_flange + web + rib_trimmed
    sols = sector.solids()
    assert len(sols) == 1, f"Expected 1 CSR sector solid, got {len(sols)}"
    assert sols[0].is_valid, "CSR sector solid is invalid"
    return sols[0]


@memo
def _build_csr_full_solid() -> bd.Solid:
    """Build the 5-sector CSR envelope (used as exact trimming reference for brackets)."""
    sec = _build_csr_sector_solid()
    ring = sec
    for p in range(1, spec.N_FP):
        ring = ring + (bd.Rot(0, 0, p * spec.PERIOD_DEG) * sec)
    return ring


@memo
def _build_coil_bracket_solid(type_idx: int) -> bd.Solid:
    """Build one conformal radial coil-to-CSR mounting bracket for modular coil type_idx (0..3).

    Connects the inboard spine of the modular coil (theta=180 deg) straight radially inward
    into the 5-lobed CSR outer wall, trimmed cleanly against both coil casing and CSR.
    """
    u = spec.COIL_U_RAD[type_idx]
    _pack, casing, _term = _build_modular_coil_parts(type_idx)
    csr_sec = _build_csr_sector_solid()
    # Include neighboring CSR sector at phi < 0 in case coil 1 tilts slightly across phi = 0
    csr_prev = bd.Rot(0, 0, -spec.PERIOD_DEG) * csr_sec

    # Evaluate inboard spine of coil at theta = pi
    p, _t, _r_vec, _b_vec = spec.coil_frame(math.pi, u)
    r_coil = math.hypot(p[0], p[1])
    phi_coil = math.atan2(p[1], p[0])
    z_coil = p[2]
    # Clamp bracket Z cleanly within the CSR structural web/flange height
    z_br = max(-spec.CSR_HALF_Z + 85.0, min(spec.CSR_HALF_Z - 85.0, z_coil))

    _, r_csr = spec.csr_radii(phi_coil)
    # Build raw radial pedestal block extending 40 mm into CSR web and 35 mm into coil outer casing
    r_start = r_csr - 115.0  # Reaches cleanly into the CSR recessed web!
    r_end = r_coil - 15.0    # Reaches cleanly into the coil outer casing (inboard outer face ~ r_coil - 64)
    length = r_end - r_start
    r_mid = 0.5 * (r_start + r_end)

    # Chamfered radial gusset box: 68 mm toroidally x 130 mm vertically
    raw_arm = (
        bd.Rot(0, 0, math.degrees(phi_coil))
        * bd.Pos(r_mid, 0, z_br)
        * bd.Box(length, 68.0, 128.0)
    )
    # Trim against the coil casing and both CSR sectors so it mates flush with 0.000 mm^3 overlap
    trimmed = raw_arm - casing - csr_sec - csr_prev
    # Also ensure it clears the coil's inner winding pack
    trimmed = trimmed - _pack
    sols = sorted(trimmed.solids(), key=lambda s: s.volume, reverse=True)
    assert sols, f"Coil bracket {type_idx} trimmed away completely"
    assert sols[0].is_valid, f"Coil bracket {type_idx} invalid"
    return sols[0]


@memo
def _build_period_intercoil_struts() -> list[bd.Solid]:
    """Build all 22 intercoil lateral shear struts for field period 0 (8 intercoil gaps).

    Places struts between adjacent coils (i, i+1) at upper (theta~92 deg), lower (theta~268 deg),
    and outboard (theta~0 deg) flanks — omitting the outboard equatorial strut at the two
    diagnostic/heating port windows (gap 3<->4 at 36 deg, and gap 7<->8 at 72 deg).
    """
    # Load the 4 unique coil prototypes (we need outer casing solids for exact trimming)
    casings = [_build_modular_coil_parts(k)[1] for k in range(spec.COILS_PER_HALF)]
    packs = [_build_modular_coil_parts(k)[0] for k in range(spec.COILS_PER_HALF)]
    placements = spec.all_coil_placements_deg()

    def placed_coil_casing_and_point(global_idx: int, th_deg: float):
        _idx, _p, ctype, zrot, flip = placements[global_idx % spec.TOTAL_MODULAR_COILS]
        u = spec.COIL_U_RAD[ctype]
        # To evaluate the coil at a target world poloidal angle when flipped (Z->-Z), flip theta
        th_local = math.radians(-th_deg if flip else th_deg)
        pt_local = spec.coil_centerline_xyz(th_local, u, 36.0)  # Mid-depth of outer casing spine
        pt_world = spec.transform_coil_point(pt_local, zrot, flip)
        if flip:
            xform = bd.Rot(0, 0, zrot) * bd.Rot(180, 0, 0)
        else:
            xform = bd.Rot(0, 0, zrot)
        return pt_world, xform * casings[ctype], xform * packs[ctype]

    struts = []
    for gap_i in range(spec.COILS_PER_PERIOD):
        idx_a = gap_i
        idx_b = (gap_i + 1) % spec.TOTAL_MODULAR_COILS
        # Stagger poloidal angle slightly on alternating gaps so clevis pads on opposite
        # flanks of a coil never meet at the same corner!
        stagger = 6.0 if (gap_i % 2 == 0) else -6.0

        # Port windows:
        #   gap 3 (36 deg) & gap 7 (72 deg): equatorial ports -> omit theta~0 strut
        #   gap 5 (~54 deg): upper vertical cryopump port -> omit upper strut
        #   gap 1 (~18 deg): lower vertical cryopump port -> omit lower strut
        if gap_i in (3, 7):
            strut_thetas = (78.0 + stagger, 282.0 - stagger)
        elif gap_i == 5:
            strut_thetas = (0.0 + stagger, 272.0 - stagger)
        elif gap_i == 1:
            strut_thetas = (0.0 + stagger, 88.0 + stagger)
        else:
            strut_thetas = (0.0 + stagger, 88.0 + stagger, 272.0 - stagger)

        for th_deg in strut_thetas:
            pa, cas_a, pack_a = placed_coil_casing_and_point(idx_a, th_deg)
            pb, cas_b, pack_b = placed_coil_casing_and_point(idx_b, th_deg)
            va = bd.Vector(*pa)
            vb = bd.Vector(*pb)
            axis = vb - va
            dist = axis.length
            assert dist > 60.0, f"Intercoil strut too short ({dist:.1f} mm) at gap {gap_i}, th={th_deg}"
            u_dir = axis.normalized()

            # Build stepped structural tie-strut (central D=36 mm shaft + D=50 mm clevis bosses)
            pl = bd.Plane(origin=va, z_dir=u_dir)
            shaft = bd.extrude(bd.Face(bd.Wire([bd.Edge.make_circle(18.0, pl)])), dist)
            pad_len = dist * 0.32
            pad_a = bd.extrude(bd.Face(bd.Wire([bd.Edge.make_circle(25.0, pl)])), pad_len)
            pl_b = bd.Plane(origin=va + u_dir * (dist - pad_len), z_dir=u_dir)
            pad_b = bd.extrude(bd.Face(bd.Wire([bd.Edge.make_circle(25.0, pl_b)])), pad_len)
            raw_strut = shaft + pad_a + pad_b

            # Trim flush against both adjacent coils' casings and winding packs -> 0.000 mm^3 overlap
            trimmed = raw_strut - cas_a - cas_b - pack_a - pack_b
            sols = sorted(trimmed.solids(), key=lambda s: s.volume, reverse=True)
            assert sols, f"Strut at gap {gap_i} th={th_deg} trimmed away!"
            struts.append(sols[0])

    return struts


@memo
def _build_pf_spider_parts() -> tuple[bd.Solid, bd.Solid, bd.Solid]:
    """Build (hub_ring, vertical_column, radial_beam) for the upper/lower PF support spiders."""
    # Circular cryogenic hub ring centered at Z = 0 (will be placed at Z = +/- PF_RING_Z)
    r_in = SPIDER_HUB_IN_R
    r_out = SPIDER_HUB_OUT_R
    hh = SPIDER_HUB_HALF_H
    ch = 8.0
    hub_pts = [
        (r_in + ch, 0.0, -hh),
        (r_out - ch, 0.0, -hh),
        (r_out, 0.0, -hh + ch),
        (r_out, 0.0, hh - ch),
        (r_out - ch, 0.0, hh),
        (r_in + ch, 0.0, hh),
        (r_in, 0.0, hh - ch),
        (r_in, 0.0, -hh + ch),
    ]
    hub_ring = bd.revolve(bd.Face(bd.Wire.make_polygon(hub_pts, close=True)), bd.Axis.Z, 360.0).solids()[0]

    # Vertical tubular cryogenic column connecting CSR flange (Z=390) to hub bottom (Z=975)
    col_h = (spec.PF_RING_Z - SPIDER_HUB_HALF_H) - spec.CSR_HALF_Z  # 975 - 390 = 585 mm
    col_z0 = spec.CSR_HALF_Z
    # Main cylindrical shaft + upper/lower bolted end-flanges (0.1 mm clearance inside faces)
    shaft = bd.Pos(SPIDER_COL_R, 0, col_z0 + col_h / 2.0) * bd.Cylinder(SPIDER_COL_RAD, col_h - 0.4)
    flange_bot = bd.Pos(SPIDER_COL_R, 0, col_z0 + 16.2) * bd.Cylinder(SPIDER_COL_RAD + 18.0, 32.0)
    flange_top = bd.Pos(SPIDER_COL_R, 0, col_z0 + col_h - 16.2) * bd.Cylinder(SPIDER_COL_RAD + 18.0, 32.0)
    column = (shaft + flange_bot + flange_top).solids()[0]

    # Radial cantilevered spider beam from hub outer face (1035) to PF clamp inner face (2507)
    _, pf_clamp = _build_pf_ring_and_clamp()
    r_start = SPIDER_HUB_OUT_R + 0.2
    r_end = spec.PF_RING_R - spec.PF_RING_W / 2.0 - 18.0 + 10.0  # Extend 10 mm into clamp then trim
    beam_len = r_end - r_start
    r_mid = 0.5 * (r_start + r_end)

    # Box beam with clean side-pocket machining relief
    raw_beam = bd.Pos(r_mid, 0, 0) * bd.Box(beam_len, SPIDER_BEAM_W, SPIDER_BEAM_H)
    # Recessed side pockets along the radial span for aerospace/cryo truss aesthetic
    pocket_x0 = r_start + 130.0
    pocket_span = 1140.0
    n_pockets = 4
    pitch = pocket_span / n_pockets
    pockets = []
    for k in range(n_pockets):
        px = pocket_x0 + (k + 0.5) * pitch
        pockets.append(bd.Pos(px, 0, 0) * bd.Box(pitch - 55.0, SPIDER_BEAM_W + 20.0, SPIDER_BEAM_H - 34.0))
    beam_with_pockets = raw_beam - pockets
    beam_trimmed = beam_with_pockets - pf_clamp
    beam_sol = sorted(beam_trimmed.solids(), key=lambda s: s.volume, reverse=True)[0]
    return hub_ring, column, beam_sol


@model
def central_support_ring():
    """5-lobed cast stainless Central Support Ring (5 bolted 72-deg sectors)."""
    sec = _build_csr_sector_solid()
    sec.label = "csr_sector"
    sec.material = materials.brushed(substrate=metals.stainless())
    sec.color = spec.COLOR_CSR

    children = []
    for p in range(spec.N_FP):
        inst = bd.Rot(0, 0, p * spec.PERIOD_DEG) * sec
        inst.label = f"csr_sector_{p + 1}"
        children.append(inst)
    return bd.Compound(children=children, label="central_support_ring")


@model
def coil_support_structure():
    """Complete internal cryogenic magnet support structure (CSR + 40 brackets + 110 struts + PF spiders)."""
    csr = central_support_ring().shape

    # 4 unique coil-to-CSR brackets instanced across all 40 coils
    br_protos = []
    for k in range(spec.COILS_PER_HALF):
        b = _build_coil_bracket_solid(k)
        b.label = f"coil_bracket_type_{k + 1}"
        b.material = materials.brushed(substrate=metals.stainless())
        b.color = spec.COLOR_COIL_CLAMP
        br_protos.append(b)

    bracket_children = []
    for global_idx, p, ctype, zrot, flip in spec.all_coil_placements_deg():
        proto = br_protos[ctype]
        if flip:
            placed = bd.Rot(0, 0, zrot) * bd.Rot(180, 0, 0) * proto
        else:
            placed = bd.Rot(0, 0, zrot) * proto
        placed.label = f"bracket_p{p + 1}_{global_idx % spec.COILS_PER_PERIOD + 1}"
        bracket_children.append(placed)
    brackets_grp = bd.Compound(children=bracket_children, label="coil_csr_brackets")

    # 22 intercoil struts for period 0 instanced across all 5 periods (110 struts total)
    p0_struts = _build_period_intercoil_struts()
    for idx, s in enumerate(p0_struts):
        s.label = f"strut_{idx + 1}"
        s.material = metals.titanium()
        s.color = spec.COLOR_COIL_CLAMP
    period_struts_grp = bd.Compound(children=p0_struts, label="period_struts")

    all_strut_periods = []
    for p in range(spec.N_FP):
        inst = bd.Rot(0, 0, p * spec.PERIOD_DEG) * period_struts_grp
        inst.label = f"intercoil_struts_p{p + 1}"
        all_strut_periods.append(inst)
    struts_grp = bd.Compound(children=all_strut_periods, label="intercoil_struts")

    # Upper and lower PF support spiders
    hub_base, col_base, beam_base = _build_pf_spider_parts()
    for part, lbl in ((hub_base, "pf_hub_ring"), (col_base, "pf_column"), (beam_base, "pf_radial_beam")):
        part.label = lbl
        part.material = materials.brushed(substrate=metals.stainless())
        part.color = spec.COLOR_CSR

    spider_children = []
    for side_name, z_sign in (("upper", 1.0), ("lower", -1.0)):
        z_pf = z_sign * spec.PF_RING_Z
        hub_inst = bd.Pos(0, 0, z_pf) * hub_base
        hub_inst.label = f"pf_hub_{side_name}"
        spider_children.append(hub_inst)

        for k in range(2 * spec.N_FP):
            ang = k * spec.HALF_PERIOD_DEG
            if z_sign > 0:
                col_inst = bd.Rot(0, 0, ang) * col_base
            else:
                col_inst = bd.Rot(0, 0, ang) * bd.Rot(180, 0, 0) * col_base
            col_inst.label = f"pf_col_{side_name}_{k + 1}"
            spider_children.append(col_inst)

            beam_inst = bd.Pos(0, 0, z_pf) * bd.Rot(0, 0, ang) * beam_base
            beam_inst.label = f"pf_beam_{side_name}_{k + 1}"
            spider_children.append(beam_inst)
    spiders_grp = bd.Compound(children=spider_children, label="pf_support_spiders")

    return bd.Compound(
        children=[csr, brackets_grp, struts_grp, spiders_grp],
        label="coil_support_structure",
    )


if __name__ == "__main__":
    coil_support_structure()
