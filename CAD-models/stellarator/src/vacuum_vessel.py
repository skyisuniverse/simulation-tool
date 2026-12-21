"""Conformal 3D stainless-steel vacuum vessel sectors and island divertor modules.

Each vacuum vessel sector spans one 72-deg field period with exact stellarator symmetry,
conformal 22 mm wall thickness, and flanged end collars at the period joints.
Each field period houses an upper and lower graphite/tungsten island divertor assembly
(stellarator-symmetric twins) along the helical X-point ridges.
"""

import math

import build123d as bd
from bd_materials import metals, plastics
from cad import model
from cad.build123d import materials, memo

from lib import spec

N_THETA_VV = 20
N_PHI_VV = 12
VV_FLANGE_PROUD = 20.0      # Radial flange projection outside VV outer wall (clears coils by ~28 mm)
VV_FLANGE_THK = 18.0        # Toroidal flange width at each period boundary


def _vv_face(phi: float, offset: float, smooth: float = 0.30) -> bd.Face:
    pts = []
    for i in range(N_THETA_VV):
        th = 2.0 * math.pi * i / N_THETA_VV
        r, z = spec.offset_surface_rz(th, phi, offset, smooth_factor=smooth)
        pts.append(spec.rz_phi_to_xyz(r, z, phi))
    return bd.Face(bd.Wire([bd.Edge.make_spline(pts, periodic=True)]))


@memo
def _build_vv_sector_shell() -> bd.Solid:
    """Build one 72-deg hollow conformal vacuum vessel sector with flanged ends."""
    # Outer shell spans exactly phi in [0, 72 deg]
    outer_secs = [
        _vv_face(spec.PERIOD_RAD * k / N_PHI_VV, spec.VV_OUTER_OFFSET)
        for k in range(N_PHI_VV + 1)
    ]
    outer_solid = bd.loft(outer_secs)

    # Inner bore cutter extends +/- 2.5 deg beyond ends for clean non-coplanar boolean cut
    ext = math.radians(2.5)
    inner_secs = [
        _vv_face(-ext + (spec.PERIOD_RAD + 2.0 * ext) * k / (N_PHI_VV + 2), spec.VV_INNER_OFFSET)
        for k in range(N_PHI_VV + 3)
    ]
    inner_cutter = bd.loft(inner_secs)

    # End mating flange collars (spanning [0, dphi] and [72-dphi, 72] deg)
    dphi_flange = VV_FLANGE_THK / spec.R0  # ~0.009 rad (~0.52 deg)
    flange_r_off = spec.VV_OUTER_OFFSET + VV_FLANGE_PROUD

    f0_secs = [
        _vv_face(0.0, flange_r_off),
        _vv_face(0.5 * dphi_flange, flange_r_off),
        _vv_face(dphi_flange, flange_r_off),
    ]
    flange_start = bd.loft(f0_secs)

    f1_secs = [
        _vv_face(spec.PERIOD_RAD - dphi_flange, flange_r_off),
        _vv_face(spec.PERIOD_RAD - 0.5 * dphi_flange, flange_r_off),
        _vv_face(spec.PERIOD_RAD, flange_r_off),
    ]
    flange_end = bd.loft(f1_secs)

    shell = (outer_solid + flange_start + flange_end) - inner_cutter
    solids = shell.solids()
    assert len(solids) == 1, f"Expected 1 VV sector solid, got {len(solids)}"
    return solids[0]


@memo
def _build_divertor_unit_shapes() -> tuple[bd.Solid, bd.Solid, list[bd.Solid]]:
    """Build one island divertor target plate (upper half-period), cooling pipe, and wall mounts.

    Spans phi in [8 deg, 30 deg] along the upper high-curvature poloidal crest
    (theta in [72 deg, 122 deg]), cleanly situated between the plasma (offset=0)
    and VV inner wall (offset=115 mm).
    """
    n_phi = 8
    n_arc = 10
    phi_start = math.radians(8.0)
    phi_end = math.radians(30.0)
    th_start = math.radians(72.0)
    th_end = math.radians(124.0)

    off_inner = 56.0   # Plasma-facing graphite armor surface (56 mm outside LCFS)
    off_outer = 82.0   # Back of target module (33 mm radial clearance to VV inner wall)

    sections = []
    for k in range(n_phi + 1):
        phi = phi_start + (phi_end - phi_start) * k / n_phi
        pts_in = []
        pts_out = []
        for j in range(n_arc + 1):
            th = th_start + (th_end - th_start) * j / n_arc
            r_in, z_in = spec.offset_surface_rz(th, phi, off_inner, smooth_factor=0.30)
            r_out, z_out = spec.offset_surface_rz(th, phi, off_outer, smooth_factor=0.30)
            pts_in.append(spec.rz_phi_to_xyz(r_in, z_in, phi))
            pts_out.append(spec.rz_phi_to_xyz(r_out, z_out, phi))
        # Closed quad-ribbon section: inner arc forward, side edge, outer arc backward, side edge
        e_in = bd.Edge.make_spline(pts_in)
        e_s1 = bd.Edge.make_line(pts_in[-1], pts_out[-1])
        e_out = bd.Edge.make_spline(list(reversed(pts_out)))
        e_s2 = bd.Edge.make_line(pts_out[0], pts_in[0])
        wire = bd.Wire([e_in, e_s1, e_out, e_s2])
        sections.append(bd.Face(wire))

    target_plate = bd.loft(sections)
    assert len(target_plate.solids()) == 1
    target_solid = target_plate.solids()[0]

    # Copper-alloy cooling header manifold running along the back spine of the divertor plate
    pipe_pts = []
    th_mid = 0.5 * (th_start + th_end)
    pipe_r_off = off_outer + 11.5  # Center of D=16 mm pipe -> 85.5..101.5 mm (clear of target & VV!)
    for k in range(n_phi + 1):
        phi = phi_start + (phi_end - phi_start) * k / n_phi
        r_p, z_p = spec.offset_surface_rz(th_mid, phi, pipe_r_off, smooth_factor=0.30)
        pipe_pts.append(spec.rz_phi_to_xyz(r_p, z_p, phi))
    pipe_path = bd.Wire([bd.Edge.make_spline(pipe_pts)])
    p0 = bd.Vector(*pipe_pts[0])
    t0 = (bd.Vector(*pipe_pts[1]) - p0).normalized()
    pipe_plane = bd.Plane(origin=p0, z_dir=t0)
    pipe_face = bd.Face(bd.Wire([bd.Edge.make_circle(8.0, pipe_plane)]))
    cool_pipe = bd.sweep(pipe_face, path=pipe_path)
    assert len(cool_pipe.solids()) == 1
    cool_solid = cool_pipe.solids()[0]

    # 4 radial mounting standoffs (two flanking pairs) trimmed cleanly to both curved walls
    # Subtract both vv_shell and its stellarator-flipped twin so both upper and lower
    # divertors clear the lofted VV inner wall with 0.000 mm^3 overlap!
    vv_shell = _build_vv_sector_shell()
    vv_shell_twin = bd.Rot(0, 0, spec.PERIOD_DEG) * bd.Rot(180, 0, 0) * vv_shell
    mounts = []
    for frac in (0.22, 0.78):
        phi = phi_start + (phi_end - phi_start) * frac
        for dth_deg in (-12.0, 12.0):
            th_m = th_mid + math.radians(dth_deg)
            r1, z1 = spec.offset_surface_rz(th_m, phi, off_outer - 8.0, smooth_factor=0.30)
            r2, z2 = spec.offset_surface_rz(th_m, phi, spec.VV_INNER_OFFSET + 8.0, smooth_factor=0.30)
            pa = bd.Vector(*spec.rz_phi_to_xyz(r1, z1, phi))
            pb = bd.Vector(*spec.rz_phi_to_xyz(r2, z2, phi))
            vec = pb - pa
            pl = bd.Plane(origin=pa, z_dir=vec.normalized())
            raw_cyl = bd.extrude(bd.Face(bd.Wire([bd.Edge.make_circle(9.0, pl)])), vec.length)
            trimmed = raw_cyl - target_solid - vv_shell - vv_shell_twin
            sols = sorted(trimmed.solids(), key=lambda s: s.volume, reverse=True)
            assert sols, "Divertor mount trimmed away completely"
            mounts.append(sols[0])

    return target_solid, cool_solid, mounts


@model
def vv_sector():
    """Single 72-deg conformal stainless-steel vacuum vessel sector."""
    body = _build_vv_sector_shell()
    body.label = "vv_sector"
    body.material = materials.brushed(substrate=metals.stainless())
    body.color = spec.COLOR_VV
    assert body.is_valid, "vv_sector solid is invalid"
    return body


@model
def divertor_module():
    """Single island divertor unit (CFC graphite/tungsten target + copper cooling header + mounts)."""
    target, pipe, mounts = _build_divertor_unit_shapes()

    target.label = "divertor_target"
    target.material = plastics.cfrp()
    target.material.pbr = target.material.pbr.override(roughness=0.55, metalness=0.25)
    target.color = spec.COLOR_DIVERTOR

    pipe.label = "cooling_manifold"
    pipe.material = metals.copper()
    pipe.color = spec.COLOR_DIVERTOR_COOL

    mount_children = []
    for idx, m in enumerate(mounts):
        m.label = f"mount_{idx + 1}"
        m.material = metals.stainless()
        m.color = spec.COLOR_COIL_CLAMP
        mount_children.append(m)

    return bd.Compound(children=[target, pipe, *mount_children], label="divertor_module")


def build_vacuum_vessel_assembly(num_sectors: int = spec.DEFAULT_VV_SECTORS, include_divertors: bool = True):
    """Compose the vacuum vessel sectors (0..num_sectors-1) and their internal divertor modules.

    Starts at period 1 (72 deg) when cutaway so period 0 (0..72 deg, front-right view)
    is the open inspection window exposing the bare plasma!
    """
    if num_sectors <= 0:
        return None
    sector_shape = vv_sector().shape
    div_shape = divertor_module().shape if include_divertors else None

    if num_sectors >= spec.N_FP:
        active_periods = list(range(spec.N_FP))
    else:
        # Leave period 0 (0..72 deg) open as the showcase window!
        active_periods = [p % spec.N_FP for p in range(1, 1 + num_sectors)]

    children = []
    for p in active_periods:
        sec = bd.Rot(0, 0, p * spec.PERIOD_DEG) * sector_shape
        sec.label = f"vv_sector_{p + 1}"
        children.append(sec)

        if div_shape is not None:
            # Upper divertor in half-period 1
            d_up = bd.Rot(0, 0, p * spec.PERIOD_DEG) * div_shape
            d_up.label = f"divertor_upper_{p + 1}"
            # Lower stellarator-symmetric twin in half-period 2
            d_lo = bd.Rot(0, 0, (p + 1) * spec.PERIOD_DEG) * bd.Rot(180, 0, 0) * div_shape
            d_lo.label = f"divertor_lower_{p + 1}"
            children.extend([d_up, d_lo])

    return bd.Compound(children=children, label="vacuum_vessel")


@model
def vacuum_vessel_cutaway():
    """4-of-5-sector cutaway vacuum vessel with internal island divertors."""
    return build_vacuum_vessel_assembly(num_sectors=spec.DEFAULT_VV_SECTORS)


@model
def vacuum_vessel_full():
    """Complete 360-deg 5-sector vacuum vessel with all 10 island divertors."""
    return build_vacuum_vessel_assembly(num_sectors=spec.N_FP)


if __name__ == "__main__":
    vacuum_vessel_cutaway()
