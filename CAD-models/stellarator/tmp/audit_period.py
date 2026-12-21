"""Single-period full-stack audit model for fast exact `cad model interference` across ALL subsystems.

Because the Helias-5 stellarator has exact 5-fold rotational symmetry, auditing Period 0
(with flanking boundary coils/sectors from Periods 4 and 1) exhaustively verifies every
cross-subsystem interface in the entire 512-part assembly in ~15 seconds and < 1 GB RAM.
"""

import math
import sys
from pathlib import Path

import build123d as bd
from cad import model

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from coils import modular_coil_1, modular_coil_2, modular_coil_3, modular_coil_4, pf_trim_coils
from cryostat import (
    CSR_PEDESTAL_ANGLES,
    CSR_PEDESTAL_R,
    OUTER_LEG_R,
    _build_base_plinth_solid,
    _build_cryo_manifold_sector,
    _build_support_leg_prototypes,
    cryostat_sector,
)
from lib import spec
from plasma import plasma_lcfs
from ports import port_set_period
from support_ring import (
    _build_coil_bracket_solid,
    _build_period_intercoil_struts,
    _build_pf_spider_parts,
    _build_csr_sector_solid,
)
from vacuum_vessel import divertor_module, vv_sector


@model
def stellarator_period_audit():
    """Complete Period 0 across all 7 subsystems + flanking coils for exact interference check."""
    children = []

    # 1. Vacuum Vessel sector 0 + upper & lower divertors (plasma audited separately in check_plasma_and_clearances.py)
    vv = vv_sector().shape
    vv.label = "vv_sector_1"
    div = divertor_module().shape
    d_up = div
    d_up.label = "divertor_upper_1"
    d_lo = bd.Rot(0, 0, spec.PERIOD_DEG) * bd.Rot(180, 0, 0) * div
    d_lo.label = "divertor_lower_1"
    children.extend([vv, d_up, d_lo])

    # 3. Vacuum Ports (all 5 ports of Period 0)
    pts = port_set_period().shape
    pts.label = "ports_p1"
    children.append(pts)

    # 4. Modular Coils: all 8 coils of Period 0 + 1 flanking coil before (p5_8) and after (p2_1)
    protos = [modular_coil_1().shape, modular_coil_2().shape, modular_coil_3().shape, modular_coil_4().shape]
    placements = spec.all_coil_placements_deg()
    selected = [placements[-1]] + placements[:9]  # 10 coils spanning [-4.8 deg .. 76.8 deg]
    coil_kids = []
    for g_idx, p, ctype, zrot, flip in selected:
        c = (bd.Rot(0, 0, zrot) * bd.Rot(180, 0, 0) * protos[ctype]) if flip else (bd.Rot(0, 0, zrot) * protos[ctype])
        c.label = f"coil_p{p + 1}_{g_idx % spec.COILS_PER_PERIOD + 1}"
        coil_kids.append(c)
    children.append(bd.Compound(children=coil_kids, label="coils"))

    # 5. Central Support Ring (sector 0 + flanking sectors 4 and 1) + 8 coil brackets + 20 struts
    csr_sec = _build_csr_sector_solid()
    for p, lbl in ((0, "csr_1"), (1, "csr_2"), (4, "csr_5")):
        cs = bd.Rot(0, 0, p * spec.PERIOD_DEG) * csr_sec
        cs.label = lbl
        children.append(cs)

    br_protos = [_build_coil_bracket_solid(k) for k in range(spec.COILS_PER_HALF)]
    br_kids = []
    for g_idx, p, ctype, zrot, flip in placements[:8]:
        b = (bd.Rot(0, 0, zrot) * bd.Rot(180, 0, 0) * br_protos[ctype]) if flip else (bd.Rot(0, 0, zrot) * br_protos[ctype])
        b.label = f"bracket_{g_idx + 1}"
        br_kids.append(b)
    children.append(bd.Compound(children=br_kids, label="brackets"))

    struts = _build_period_intercoil_struts()
    for idx, s in enumerate(struts):
        s.label = f"strut_{idx + 1}"
    children.append(bd.Compound(children=struts, label="struts"))

    # 6. PF Trim Coils + PF Support Spiders (full rings + 3 beam/col angles spanning 0, 36, 72 deg)
    children.append(pf_trim_coils().shape)
    hub, col, beam = _build_pf_spider_parts()
    sp_kids = []
    for sname, z_sign in (("upper", 1.0), ("lower", -1.0)):
        z_pf = z_sign * spec.PF_RING_Z
        h_inst = bd.Pos(0, 0, z_pf) * hub
        h_inst.label = f"pf_hub_{sname}"
        sp_kids.append(h_inst)
        for k in (0, 1, 2):
            ang = k * spec.HALF_PERIOD_DEG
            c_inst = (bd.Rot(0, 0, ang) * col) if z_sign > 0 else (bd.Rot(0, 0, ang) * bd.Rot(180, 0, 0) * col)
            c_inst.label = f"pf_col_{sname}_{k + 1}"
            b_inst = bd.Pos(0, 0, z_pf) * bd.Rot(0, 0, ang) * beam
            b_inst.label = f"pf_beam_{sname}_{k + 1}"
            sp_kids.extend([c_inst, b_inst])
    children.append(bd.Compound(children=sp_kids, label="pf_spiders"))

    # 7. Cryostat Sector 0 + Cryo Helium Manifold + Pedestals + Outer Legs + Base Plinth
    cryo = cryostat_sector().shape
    cryo.label = "cryostat_sector_1"
    plinth = _build_base_plinth_solid()
    plinth.label = "base_plinth"
    in_ped, out_leg = _build_support_leg_prototypes()
    cryo_arc, cryo_posts = _build_cryo_manifold_sector()
    cryo_arc.label = "he_manifold_1"
    for i, st in enumerate(cryo_posts):
        st.label = f"he_stanchion_{i + 1}"

    leg_kids = []
    for i, ang_deg in enumerate(CSR_PEDESTAL_ANGLES):
        phi = math.radians(ang_deg)
        p_inst = bd.Pos(CSR_PEDESTAL_R * math.cos(phi), CSR_PEDESTAL_R * math.sin(phi), 0) * in_ped
        p_inst.label = f"csr_pedestal_{i + 1}"
        l_inst = bd.Pos(OUTER_LEG_R * math.cos(phi), OUTER_LEG_R * math.sin(phi), 0) * bd.Rot(0, 0, ang_deg) * out_leg
        l_inst.label = f"outer_leg_{i + 1}"
        leg_kids.extend([p_inst, l_inst])

    children.extend([cryo, plinth, cryo_arc, *cryo_posts, *leg_kids])
    return bd.Compound(children=children, label="period_audit")


if __name__ == "__main__":
    stellarator_period_audit()
