"""Heating, diagnostic, and divertor-cryopump vacuum ports for the Helias-5 stellarator.

Each 72-deg field period carries 5 stellarator-symmetric vacuum ports that originate
conformally at the twisted vacuum vessel, thread cleanly through the wide windows
between the 3D non-planar modular coils, and pierce out through the outer cryostat
with corrugated bellows sleeves, heavy bolted CF/ISO vacuum flanges, and viewports:
  1. port_eq_main    (phi=36 deg, Z=0):      OD 196 mm NBI / main heating & diagnostic port
  2. port_oblique_up (phi=56 deg, +24 deg):  OD 152 mm upper oblique ECRH / diagnostic port
  3. port_oblique_lo (phi=16 deg, -24 deg):  OD 152 mm lower oblique diagnostic port (twin)
  4. port_vert_up    (phi=52 deg, +Z):       OD 136 mm upper vertical divertor cryopump port
  5. port_vert_lo    (phi=20 deg, -Z):       OD 136 mm lower vertical divertor cryopump port (twin)
"""

import math

import build123d as bd
from bd_materials import glass, metals
from cad import model
from cad.build123d import materials, memo

from lib import spec
from vacuum_vessel import _build_vv_sector_shell


def _port_specs_period0() -> list[dict]:
    """Return geometric descriptors for the 5 ports strictly inside period 0 (0..72 deg)."""
    specs = []

    # 1. Main equatorial NBI/heating port at triangular symmetry plane (phi = 36 deg, Z = 0)
    phi36 = math.radians(36.0)
    r0_eq, _ = spec.offset_surface_rz(0.0, phi36, spec.VV_OUTER_OFFSET, 0.30)
    specs.append(
        {
            "name": "port_eq_main",
            "p_start": ((r0_eq - 25.0) * math.cos(phi36), (r0_eq - 25.0) * math.sin(phi36), 0.0),
            "p_end": (3490.0 * math.cos(phi36), 3490.0 * math.sin(phi36), 0.0),
            "cryo_r": spec.CRYO_OUTER_R,
            "r_od": 98.0,
            "wall": 12.0,
            "flange_r": 146.0,
            "flange_thk": 34.0,
            "has_window": True,
        }
    )

    # 2. Upper oblique ECRH/diagnostic port at phi = 56 deg (huge 246 mm clear coil window)
    phi56 = math.radians(56.0)
    r0_ob, z0_ob = spec.offset_surface_rz(math.radians(48.0), phi56, spec.VV_OUTER_OFFSET, 0.30)
    r1_ob = 3470.0
    z1_ob = z0_ob + 0.45 * (r1_ob - r0_ob)
    # Start slightly inward along the port axis so trim against VV is flush
    dx_ob = (r1_ob - r0_ob) * math.cos(phi56)
    dy_ob = (r1_ob - r0_ob) * math.sin(phi56)
    dz_ob = z1_ob - z0_ob
    L_ob = math.sqrt(dx_ob * dx_ob + dy_ob * dy_ob + dz_ob * dz_ob)
    ux_ob, uy_ob, uz_ob = dx_ob / L_ob, dy_ob / L_ob, dz_ob / L_ob
    p0_ob = (r0_ob * math.cos(phi56) - 25.0 * ux_ob, r0_ob * math.sin(phi56) - 25.0 * uy_ob, z0_ob - 25.0 * uz_ob)
    p1_ob = (r1_ob * math.cos(phi56), r1_ob * math.sin(phi56), z1_ob)
    specs.append(
        {
            "name": "port_oblique_up",
            "p_start": p0_ob,
            "p_end": p1_ob,
            "r_od": 76.0,
            "wall": 10.0,
            "flange_r": 116.0,
            "flange_thk": 28.0,
            "has_window": True,
        }
    )

    # 3. Lower oblique diagnostic port at phi = 16 deg (exact Rx(180) + Rz(72) twin of port 2)
    p0_ob_lo = spec.transform_coil_point(p0_ob, spec.PERIOD_DEG, True)
    p1_ob_lo = spec.transform_coil_point(p1_ob, spec.PERIOD_DEG, True)
    specs.append(
        {
            "name": "port_oblique_lo",
            "p_start": p0_ob_lo,
            "p_end": p1_ob_lo,
            "r_od": 76.0,
            "wall": 10.0,
            "flange_r": 116.0,
            "flange_thk": 28.0,
            "has_window": True,
        }
    )

    # 4. Upper vertical divertor cryopump port at phi = 52 deg, R = 2007 mm
    phi52 = math.radians(52.0)
    r0_vu, z0_vu = spec.offset_surface_rz(math.radians(90.0), phi52, spec.VV_OUTER_OFFSET, 0.30)
    p0_vu = (r0_vu * math.cos(phi52), r0_vu * math.sin(phi52), z0_vu - 25.0)
    p1_vu = (r0_vu * math.cos(phi52), r0_vu * math.sin(phi52), 1565.0)
    specs.append(
        {
            "name": "port_vert_up",
            "p_start": p0_vu,
            "p_end": p1_vu,
            "r_od": 68.0,
            "wall": 10.0,
            "flange_r": 106.0,
            "flange_thk": 26.0,
            "has_window": False,
        }
    )

    # 5. Lower vertical divertor cryopump port at phi = 20 deg (exact stellarator twin of port 4)
    p0_vl = spec.transform_coil_point(p0_vu, spec.PERIOD_DEG, True)
    p1_vl = spec.transform_coil_point(p1_vu, spec.PERIOD_DEG, True)
    specs.append(
        {
            "name": "port_vert_lo",
            "p_start": p0_vl,
            "p_end": p1_vl,
            "r_od": 68.0,
            "wall": 10.0,
            "flange_r": 106.0,
            "flange_thk": 26.0,
            "has_window": False,
        }
    )

    return specs


def port_clearance_cutters_period() -> list[bd.Solid]:
    """Return oversized cylindrical cutters for the 5 ports of period 0 (used to pierce cryostat)."""
    cutters = []
    for cfg in _port_specs_period0():
        va = bd.Vector(*cfg["p_start"])
        vb = bd.Vector(*cfg["p_end"])
        axis = vb - va
        u_dir = axis.normalized()
        # Extend past p_end slightly so outer cryostat wall cut is strictly non-coplanar
        pl = bd.Plane(origin=va, z_dir=u_dir)
        cyl = bd.extrude(bd.Face(bd.Wire([bd.Edge.make_circle(cfg["r_od"] + 2.5, pl)])), axis.length + 40.0)
        cutters.append(cyl.solids()[0])
    return cutters


def _build_single_port(cfg: dict, vv_shell: bd.Solid) -> tuple[bd.Solid, bd.Solid, bd.Solid | None]:
    """Build (duct_with_bellows, outer_flange, viewport_glass_or_cap) for one port."""
    va = bd.Vector(*cfg["p_start"])
    vb = bd.Vector(*cfg["p_end"])
    axis = vb - va
    total_len = axis.length
    u_dir = axis.normalized()
    r_od = cfg["r_od"]
    r_id = r_od - cfg["wall"]
    fl_r = cfg["flange_r"]
    fl_t = cfg["flange_thk"]

    pl0 = bd.Plane(origin=va, z_dir=u_dir)
    # Hollow port duct stopping cleanly at the back of the outer vacuum flange
    duct_len = total_len - fl_t
    outer_cyl = bd.extrude(bd.Face(bd.Wire([bd.Edge.make_circle(r_od, pl0)])), duct_len)
    inner_cyl = bd.extrude(bd.Face(bd.Wire([bd.Edge.make_circle(r_id, pl0)])), duct_len + 2.0)
    raw_duct = outer_cyl - inner_cyl

    # Add 3 bellows-style expansion rib rings near the outer end (outside cryostat wall!)
    bellows_rings = []
    for offset_back in (fl_t + 36.0, fl_t + 72.0, fl_t + 108.0):
        pos = va + u_dir * (total_len - offset_back)
        pl_r = bd.Plane(origin=pos, z_dir=u_dir)
        ring_out = bd.extrude(bd.Face(bd.Wire([bd.Edge.make_circle(r_od + 16.0, pl_r)])), 16.0)
        ring_in = bd.extrude(bd.Face(bd.Wire([bd.Edge.make_circle(r_od - 1.0, pl_r)])), 16.0)
        bellows_rings.append(ring_out - ring_in)

    duct_full = raw_duct
    for br in bellows_rings:
        duct_full = duct_full + br

    # Trim inner end flush against VV outer shell so it mates with 0.000 mm^3 overlap
    trimmed = duct_full - vv_shell
    duct_sol = sorted(trimmed.solids(), key=lambda s: s.volume, reverse=True)[0]

    # Heavy bolted CF/ISO vacuum flange collar at the outer tip (0.2 mm clearance from duct end)
    pl_fl = bd.Plane(origin=va + u_dir * (duct_len + 0.2), z_dir=u_dir)
    fl_outer = bd.extrude(bd.Face(bd.Wire([bd.Edge.make_circle(fl_r, pl_fl)])), fl_t - 0.2)
    fl_bore = bd.extrude(bd.Face(bd.Wire([bd.Edge.make_circle(r_id, pl_fl)])), fl_t + 2.0)

    # Raised bolt bosses around flange perimeter (8 hex-bolt studs)
    # Build as part of flange solid for ultra-clean low part count
    flange_body = fl_outer - fl_bore
    bolt_r = 0.5 * (r_od + fl_r) + 6.0
    for k in range(8):
        ang = 2.0 * math.pi * k / 8.0
        b_pt = pl_fl.from_local_coords((bolt_r * math.cos(ang), bolt_r * math.sin(ang), fl_t - 0.2))
        pl_b = bd.Plane(origin=b_pt, z_dir=u_dir)
        bolt_head = bd.extrude(bd.Face(bd.Wire([bd.Edge.make_circle(9.0, pl_b)])), 10.0)
        flange_body = flange_body + bolt_head
    flange_sol = flange_body.solids()[0]

    # Diagnostic sapphire/borosilicate viewport glass (for equatorial & oblique ports)
    # or blind cryopump vacuum cover plate seated inside the 8-bolt circle (0.000 mm^3 overlap)
    pl_cap = bd.Plane(origin=va + u_dir * (total_len + 0.4), z_dir=u_dir)
    if cfg["has_window"]:
        cap_sol = bd.extrude(bd.Face(bd.Wire([bd.Edge.make_circle(r_od + 6.0, pl_cap)])), 14.0).solids()[0]
    else:
        cap_sol = bd.extrude(bd.Face(bd.Wire([bd.Edge.make_circle(bolt_r - 11.0, pl_cap)])), 18.0).solids()[0]

    return duct_sol, flange_sol, cap_sol


@memo
def _build_period0_port_shapes() -> dict[str, bd.Solid]:
    """Build all 15 port solids (5 ports x duct/flange/cap) keyed by name for clean @memo caching."""
    vv_shell = _build_vv_sector_shell()
    shapes: dict[str, bd.Solid] = {}
    for cfg in _port_specs_period0():
        name = cfg["name"]
        duct, flange, cap = _build_single_port(cfg, vv_shell)
        shapes[f"{name}__duct"] = duct
        shapes[f"{name}__flange"] = flange
        shapes[f"{name}__cap"] = cap
    return shapes


@model
def port_set_period():
    """Single 72-deg field period set of 5 vacuum ports (ducts, flanges, viewports/caps)."""
    shapes = _build_period0_port_shapes()
    children = []
    for cfg in _port_specs_period0():
        name = cfg["name"]
        has_window = cfg["has_window"]
        duct = shapes[f"{name}__duct"]
        flange = shapes[f"{name}__flange"]
        cap = shapes[f"{name}__cap"]

        duct.label = f"{name}_duct"
        duct.material = materials.brushed(substrate=metals.stainless())
        duct.color = spec.COLOR_PORT_DUCT

        flange.label = f"{name}_flange"
        flange.material = metals.stainless()
        flange.material.pbr = flange.material.pbr.override(roughness=0.22, metalness=0.92)
        flange.color = spec.COLOR_PORT_FLANGE

        if has_window:
            cap.label = f"{name}_viewport"
            g = glass.borosilicate()
            g.pbr = g.pbr.override(roughness=0.05, transmission=0.92, opacity=0.35)
            cap.material = g
            cap.color = "#93c5fd"
        else:
            cap.label = f"{name}_cover"
            cap.material = materials.brushed(substrate=metals.stainless())
            cap.color = spec.COLOR_COIL_CLAMP

        children.append(bd.Compound(children=[duct, flange, cap], label=name))
    return bd.Compound(children=children, label="port_set_period")


def build_ports_assembly(num_sectors: int = spec.DEFAULT_VV_SECTORS) -> bd.Compound | None:
    """Place port sets on every active vacuum vessel period."""
    if num_sectors <= 0:
        return None
    p0 = port_set_period().shape
    if num_sectors >= spec.N_FP:
        active_periods = list(range(spec.N_FP))
    else:
        active_periods = [p % spec.N_FP for p in range(1, 1 + num_sectors)]

    children = []
    for p in active_periods:
        inst = bd.Rot(0, 0, p * spec.PERIOD_DEG) * p0
        inst.label = f"ports_p{p + 1}"
        children.append(inst)
    return bd.Compound(children=children, label="vacuum_ports")


@model
def ports_cutaway():
    """Vacuum ports for the 4 active vacuum-vessel sectors of the cutaway stellarator."""
    return build_ports_assembly(num_sectors=spec.DEFAULT_VV_SECTORS)


@model
def ports_full():
    """All 25 vacuum ports for the complete 360-deg stellarator."""
    return build_ports_assembly(num_sectors=spec.N_FP)


if __name__ == "__main__":
    ports_cutaway()
