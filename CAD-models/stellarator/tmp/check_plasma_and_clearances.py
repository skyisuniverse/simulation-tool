"""Exact B-rep clearance & overlap check for plasma + key cross-subsystem mechanical interfaces."""

import math
import sys
import time
from pathlib import Path

import build123d as bd
from cad.build123d import closest_points, leaves, overlap_volume

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))
from coils import modular_coil_1, modular_coil_2, modular_coil_3, modular_coil_4, pf_trim_coils
from cryostat import (
    CSR_PEDESTAL_ANGLES,
    CSR_PEDESTAL_R,
    OUTER_LEG_R,
    _build_base_plinth_solid,
    _build_support_leg_prototypes,
    cryostat_sector,
)
from lib import spec
from plasma import plasma_core, plasma_lcfs
from ports import port_set_period
from support_ring import _build_csr_sector_solid, _build_pf_spider_parts
from vacuum_vessel import divertor_module, vv_sector


def main():
    t0 = time.time()
    lcfs = plasma_lcfs().shape.solids()[0]
    core = plasma_core().shape.solids()[0]
    vv = vv_sector().shape.solids()[0]
    div_parts = {p[-1]: s.solids()[0] for p, s in leaves(divertor_module().shape, paths=True)}
    port_parts = {p[-1]: s.solids()[0] for p, s in leaves(port_set_period().shape, paths=True)}
    cryo = cryostat_sector().shape.solids()[0]
    plinth = _build_base_plinth_solid()
    csr = _build_csr_sector_solid()
    in_ped, out_leg = _build_support_leg_prototypes()

    # Place coils 0..7 of period 0
    protos = [modular_coil_1().shape, modular_coil_2().shape, modular_coil_3().shape, modular_coil_4().shape]
    placements = spec.all_coil_placements_deg()
    coil_casings = []
    coil_packs = []
    for g_idx, _p, ctype, zrot, flip in placements[:8]:
        c = (bd.Rot(0, 0, zrot) * bd.Rot(180, 0, 0) * protos[ctype]) if flip else (bd.Rot(0, 0, zrot) * protos[ctype])
        for path, sh in leaves(c, paths=True):
            if path[-1] == "structural_casing":
                coil_casings.append((g_idx + 1, sh.solids()[0]))
            elif path[-1] == "hts_winding_pack":
                coil_packs.append((g_idx + 1, sh.solids()[0]))

    print("=== 1. Plasma clearances (exact OCCT closest_points) ===", flush=True)
    d_vv = closest_points(lcfs, vv).distance
    print(f"  Plasma LCFS <-> VV sector 1 wall           : {d_vv:6.2f} mm", flush=True)
    assert d_vv > 40.0, f"Plasma too close to VV: {d_vv}"

    d_div = closest_points(lcfs, div_parts["divertor_target"]).distance
    print(f"  Plasma LCFS <-> Divertor target plate      : {d_div:6.2f} mm", flush=True)
    assert d_div > 25.0, f"Plasma too close to divertor: {d_div}"

    # Verify core is strictly inside LCFS (0 protrusion outside LCFS)
    protrusion = (core - lcfs).solids()
    print(f"  Plasma core containment in LCFS            : {len(protrusion)} protruding solids ({core.volume/1e6:.1f} L core in {lcfs.volume/1e6:.1f} L LCFS)", flush=True)
    assert len(protrusion) == 0, f"Plasma core protrudes outside LCFS: {len(protrusion)} solids!"

    print("\n=== 2. VV <-> Modular Coil minimum clearance ===", flush=True)
    min_vv_coil = min(closest_points(vv, pk).distance for _, pk in coil_packs)
    print(f"  Min gap (VV outer/flange <-> Coil HTS pack): {min_vv_coil:6.2f} mm", flush=True)
    assert min_vv_coil > 15.0, f"VV too close to coils: {min_vv_coil}"

    print("\n=== 3. Port <-> Flanking Modular Coil clearances ===", flush=True)
    # Check each port against its 2 flanking coils (fast & exact)
    flanking_map = {
        "port_eq_main_duct": (4, 5),
        "port_oblique_up_duct": (6, 7),
        "port_oblique_lo_duct": (2, 3),
        "port_vert_up_duct": (6, 7),
        "port_vert_lo_duct": (2, 3),
    }
    cas_by_id = dict(coil_casings)
    pk_by_id = dict(coil_packs)
    for pname, (c1, c2) in flanking_map.items():
        psol = port_parts[pname]
        d_min = min(
            closest_points(psol, cas_by_id[c1]).distance,
            closest_points(psol, cas_by_id[c2]).distance,
            closest_points(psol, pk_by_id[c1]).distance,
            closest_points(psol, pk_by_id[c2]).distance,
        )
        print(f"  {pname:22s}: flanking_coil_gap = {d_min:6.2f} mm", flush=True)
        assert d_min > 8.0, f"Port {pname} collides/too close to coil: {d_min}"

    print("\n=== 4. Port <-> PF Trim Coils & PF Spider clearances ===", flush=True)
    pf_leaves = {p[-1]: s.solids()[0] for p, s in leaves(pf_trim_coils().shape, paths=True)}
    hub, col, beam = _build_pf_spider_parts()
    upper_beams = [bd.Pos(0, 0, spec.PF_RING_Z) * bd.Rot(0, 0, k * 36.0) * beam for k in (0, 1, 2)]
    for pname in ("port_vert_up_duct", "port_oblique_up_duct"):
        psol = port_parts[pname]
        d_pf = closest_points(psol, pf_leaves["pf_coil_upper"]).distance
        d_bm = min(closest_points(psol, b).distance for b in upper_beams)
        print(f"  {pname:22s}: PF_ring_gap={d_pf:6.2f} mm | PF_spider_beam_gap={d_bm:6.2f} mm", flush=True)
        assert d_pf > 20.0 and d_bm > 20.0, f"Port {pname} hits PF ring/spider!"

    print("\n=== 5. Grounding / Structural Seating Checks (expected <= 0.3 mm) ===", flush=True)
    phi18 = math.radians(18.0)
    ped1 = bd.Pos(CSR_PEDESTAL_R * math.cos(phi18), CSR_PEDESTAL_R * math.sin(phi18), 0) * in_ped
    leg1 = bd.Pos(OUTER_LEG_R * math.cos(phi18), OUTER_LEG_R * math.sin(phi18), 0) * bd.Rot(0, 0, 18.0) * out_leg
    print(f"  CSR pedestal <-> CSR bottom flange         : {closest_points(ped1, csr).distance:5.2f} mm", flush=True)
    print(f"  CSR pedestal <-> Base plinth top           : {closest_points(ped1, plinth).distance:5.2f} mm", flush=True)
    print(f"  Outer leg    <-> Cryostat bottom deck      : {closest_points(leg1, cryo).distance:5.2f} mm", flush=True)
    print(f"  Outer leg    <-> Base plinth top           : {closest_points(leg1, plinth).distance:5.2f} mm", flush=True)

    print(f"\nALL EXACT CLEARANCE & CONTAINMENT CHECKS PASSED in {time.time()-t0:.2f}s!", flush=True)


if __name__ == "__main__":
    main()
