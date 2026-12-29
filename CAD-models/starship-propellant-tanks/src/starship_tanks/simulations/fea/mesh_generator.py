"""Parametric Finite Element Mesh Generators for CalculiX 2.23 (CAX8R axisymmetric & S8R 3D shells).

Units strictly match CalculiX mm-N-MPa conventions:
- Coordinates: millimetres [mm]
- Pressures / stresses / moduli: MPa [N/mm^2]
- Forces: N
- Densities: tonnes/mm^3 [1e-12 * kg/m^3]
- Temperatures: Kelvin [K]
"""

from __future__ import annotations

import math
from dataclasses import dataclass

from starship_tanks.domain.specs import DomeProfile, TankGeometrySpec

M_TO_MM = 1000.0


@dataclass(frozen=True)
class AxisymmetricMesh:
    """Conforming 8-node quadratic axisymmetric continuum mesh (CalculiX CAX8R).

    Follows the complete meridian profile: bottom dome/sump -> cylindrical barrel -> top dome,
    with 2 quadratic elements across the wall thickness (5 nodes across thickness) for exact
    through-thickness bending, discontinuity stress, and heat-conduction gradients.
    """

    tank_id: str
    # Node ID (1-based) -> (r_mm, z_mm, 0.0)
    nodes: dict[int, tuple[float, float, float]]
    # Element ID (1-based) -> 8-node CAX8R connectivity tuple (CCW in r-z plane)
    elements: dict[int, tuple[int, ...]]
    # Inner-wall elements with (elem_id, face_label, z_mid_mm, region_name)
    inner_face_loads: tuple[tuple[int, str, float, str], ...]
    # Outer-wall elements with (elem_id, face_label, z_mid_mm, region_name)
    outer_face_loads: tuple[tuple[int, str, float, str], ...]
    # Node sets for boundary conditions & post-processing
    bottom_support_nodes: tuple[int, ...]
    top_ring_nodes: tuple[int, ...]
    inner_wall_nodes: tuple[int, ...]
    outer_wall_nodes: tuple[int, ...]
    z_min_mm: float
    z_max_mm: float


@dataclass(frozen=True)
class Shell3DMesh:
    """Conforming 3D 8-node quadratic doubly-curved thin-shell mesh (CalculiX S8R).

    Used for 3D linear eigenvalue buckling (*BUCKLE) and 3D modal frequency (*FREQUENCY) solves
    where non-axisymmetric circumferential lobes (n >= 2) and beam-bending modes govern.
    """

    tank_id: str
    nodes: dict[int, tuple[float, float, float]]
    elements: dict[int, tuple[int, ...]]
    # Element region split for assigning barrel vs dome wall thickness
    barrel_elements: tuple[int, ...]
    dome_elements: tuple[int, ...]
    bottom_ring_nodes: tuple[int, ...]
    top_ring_nodes: tuple[int, ...]
    baffle_ring_nodes: tuple[int, ...]
    z_min_mm: float
    z_max_mm: float


def _sample_meridian_points(
    spec: TankGeometrySpec,
    n_bot: int = 14,
    n_cyl: int = 36,
    n_top: int = 14,
) -> tuple[list[tuple[float, float, float, float, str]], float, float]:
    """Sample ordered meridian stations along inner/outer surfaces from bottom to top.

    Each station returns (r_in_mm, z_in_mm, r_out_mm, z_out_mm, region_tag).
    All stations avoid r=0 singularity by clamping inner pole radius to >= 25 mm (bore/outlet).
    """
    r_o = spec.outer_radius_m * M_TO_MM
    t_b = spec.barrel_wall_thickness_m * M_TO_MM
    t_d = spec.dome_wall_thickness_m * M_TO_MM
    length = spec.barrel_length_m * M_TO_MM
    r_bore = max(35.0, 0.5 * spec.central_bore_diameter_m * M_TO_MM)
    r_out = max(35.0, 0.5 * spec.outlet_diameter_m * M_TO_MM)

    stations: list[tuple[float, float, float, float, str]] = []

    # 1. Bottom dome / conical sump (from apex/outlet up to z=0 equator)
    h_bot = spec.bottom_dome_height_m * M_TO_MM
    if spec.bottom_dome_profile == DomeProfile.ELLIPSOIDAL_CONVEX_DOWN and h_bot > 1.0:
        r_start = r_bore if spec.central_bore_diameter_m > 0 else max(40.0, r_out)
        phi_max = math.acos(min(0.99, r_start / r_o))
        for i in range(n_bot):
            phi = phi_max * (1.0 - i / n_bot)  # phi_max -> 0 (equator excluded here, added by barrel)
            ro = r_o * math.cos(phi)
            zo = -h_bot * math.sin(phi)
            # Inward normal for lower ellipse (x/a)^2 + (z/b)^2 = 1
            nx = math.cos(phi) / r_o
            nz = -math.sin(phi) / h_bot
            nmag = math.hypot(nx, nz)
            ri = max(10.0, ro - t_d * (nx / nmag))
            zi = zo - t_d * (nz / nmag)
            stations.append((ri, zi, ro, zo, "bottom_dome"))
    elif spec.bottom_dome_profile == DomeProfile.CONICAL_SUMP_DOWN and h_bot > 1.0:
        # Smooth ASME Section VIII Div. 2 toriconical sump with knuckle fillet (eliminates sharp kink singularity)
        r_knuckle = min(0.28 * r_o, 0.45 * h_bot, 0.45 * (r_o - r_out))
        n_cone = max(4, n_bot // 2)
        n_knuck = max(4, n_bot - n_cone)
        # Straight lower cone from outlet up to tangent knuckle start
        theta_cone = math.atan2(r_o - r_knuckle - r_out, max(50.0, h_bot - r_knuckle * 0.5))
        r_tan = r_o - r_knuckle * (1.0 - math.cos(theta_cone))
        z_tan = -r_knuckle * math.sin(theta_cone)
        slant = math.hypot(r_tan - r_out, abs(-h_bot - z_tan))
        nx_c = abs(-h_bot - z_tan) / max(1.0, slant)
        nz_c = -(r_tan - r_out) / max(1.0, slant)
        for i in range(n_cone):
            u = i / n_cone
            ro = r_out + u * (r_tan - r_out)
            zo = -h_bot + u * (z_tan - (-h_bot))
            stations.append((max(10.0, ro - t_d * nx_c), zo - t_d * nz_c, ro, zo, "bottom_dome"))
        # Toroidal knuckle arc blending smoothly from cone angle theta_cone to vertical cylinder (0 deg)
        rc_k = r_o - r_knuckle
        zc_k = 0.0
        for i in range(n_knuck):
            ang = theta_cone * (1.0 - i / n_knuck)
            ro = rc_k + r_knuckle * math.cos(ang)
            zo = zc_k - r_knuckle * math.sin(ang)
            nx = math.cos(ang)
            nz = -math.sin(ang)
            stations.append((max(10.0, ro - t_d * nx), zo - t_d * nz, ro, zo, "bottom_dome"))

    # 2. Cylindrical barrel (z = 0 to z = length)
    for i in range(n_cyl + 1):
        z = length * (i / n_cyl)
        stations.append((r_o - t_b, z, r_o, z, "barrel"))

    # 3. Top dome (from equator z=length up to top apex/bore)
    h_top = spec.top_dome_height_m * M_TO_MM
    if spec.top_dome_profile == DomeProfile.ELLIPSOIDAL_CONVEX_UP and h_top > 1.0:
        r_end = r_bore if spec.central_bore_diameter_m > 0 else 50.0
        phi_max = math.acos(min(0.99, r_end / r_o))
        for i in range(1, n_top + 1):
            phi = phi_max * (i / n_top)
            ro = r_o * math.cos(phi)
            zo = length + h_top * math.sin(phi)
            nx = math.cos(phi) / r_o
            nz = math.sin(phi) / h_top
            nmag = math.hypot(nx, nz)
            ri = max(10.0, ro - t_d * (nx / nmag))
            zi = zo - t_d * (nz / nmag)
            stations.append((ri, zi, ro, zo, "top_dome"))
    elif spec.top_dome_profile == DomeProfile.OGIVE_CONFORMAL_UP and h_top > 1.0:
        r_cap = max(80.0, 0.5 * spec.top_cap_diameter_m * M_TO_MM)
        h_frust = max(100.0, h_top - r_cap)
        n_frust = max(4, n_top // 2)
        n_cap = max(4, n_top - n_frust)
        slant = math.hypot(r_o - r_cap, h_frust)
        nx_f = h_frust / slant
        nz_f = (r_o - r_cap) / slant
        for i in range(1, n_frust + 1):
            u = i / n_frust
            ro = r_o + u * (r_cap - r_o)
            zo = length + u * h_frust
            stations.append((max(10.0, ro - t_d * nx_f), zo - t_d * nz_f, ro, zo, "top_dome"))
        phi_max = math.acos(min(0.98, 45.0 / r_cap))
        for i in range(1, n_cap + 1):
            phi = phi_max * (i / n_cap)
            ro = r_cap * math.cos(phi)
            zo = length + h_frust + r_cap * math.sin(phi)
            ri = max(10.0, ro - t_d * math.cos(phi))
            zi = zo - t_d * math.sin(phi)
            stations.append((ri, zi, ro, zo, "top_dome"))

    z_min = min(min(s[1], s[3]) for s in stations)
    z_max = max(max(s[1], s[3]) for s in stations)
    return stations, z_min, z_max


def generate_axisymmetric_mesh(
    spec: TankGeometrySpec,
    n_bot: int = 12,
    n_cyl: int = 34,
    n_top: int = 12,
    n_thick: int = 2,
) -> AxisymmetricMesh:
    """Generate a conforming quadratic CAX8R axisymmetric mesh along the full tank meridian.

    Node ordering in CalculiX CAX8R (counter-clockwise in X=r, Y=z plane):
      Corner nodes: 1(inner-bot), 2(outer-bot), 3(outer-top), 4(inner-top)
      Midside nodes: 5(bot), 6(outer), 7(top), 8(inner)
    Thus Face 4 (nodes 4-1, midside 8) is the INNER fluid-contact wall, and
    Face 2 (nodes 2-3, midside 6) is the OUTER ambient/TPS wall!
    """
    # Use 2*N+1 meridian node rows so each quadratic CAX8R element spans 2 meridian intervals
    stations, z_min, z_max = _sample_meridian_points(
        spec,
        n_bot=2 * n_bot,
        n_cyl=2 * n_cyl,
        n_top=2 * n_top,
    )
    n_merid_nodes = len(stations)
    # Ensure odd number of meridian stations for quadratic element stepping by 2
    if n_merid_nodes % 2 == 0:
        stations.pop()
        n_merid_nodes -= 1

    n_rad_nodes = 2 * n_thick + 1  # 5 radial nodes across 2 quadratic through-thickness elements
    nodes: dict[int, tuple[float, float, float]] = {}
    grid: list[list[int]] = []
    nid = 1
    for ri, zi, ro, zo, _ in stations:
        row: list[int] = []
        for j in range(n_rad_nodes):
            xi = j / (n_rad_nodes - 1)
            r = ri + xi * (ro - ri)
            z = zi + xi * (zo - zi)
            nodes[nid] = (r, z, 0.0)
            row.append(nid)
            nid += 1
        grid.append(row)

    elements: dict[int, tuple[int, ...]] = {}
    inner_faces: list[tuple[int, str, float, str]] = []
    outer_faces: list[tuple[int, str, float, str]] = []
    eid = 1

    for i_el in range(0, n_merid_nodes - 2, 2):
        r0, r1, r2 = grid[i_el], grid[i_el + 1], grid[i_el + 2]
        region = stations[i_el + 1][4]
        z_mid = 0.5 * (stations[i_el][1] + stations[i_el + 2][1])
        for j_el in range(0, n_rad_nodes - 2, 2):
            # CalculiX CAX8R: (n1, n2, n3, n4, n5, n6, n7, n8) CCW in (r, z)
            # n1=(i0,j0) inner-bot, n2=(i0,j2) outer-bot, n3=(i2,j2) outer-top, n4=(i2,j0) inner-top
            # n5=(i0,j1) bot-mid,   n6=(i1,j2) outer-mid, n7=(i2,j1) top-mid,   n8=(i1,j0) inner-mid
            conn = (
                r0[j_el],
                r0[j_el + 2],
                r2[j_el + 2],
                r2[j_el],
                r0[j_el + 1],
                r1[j_el + 2],
                r2[j_el + 1],
                r1[j_el],
            )
            # Verify positive 2D Jacobian sign in (r, z) plane; flip if needed
            p1, p2, p4 = nodes[conn[0]], nodes[conn[1]], nodes[conn[3]]
            det = (p2[0] - p1[0]) * (p4[1] - p1[1]) - (p2[1] - p1[1]) * (p4[0] - p1[0])
            if det < 0.0:
                conn = (
                    conn[0],
                    conn[3],
                    conn[2],
                    conn[1],
                    conn[7],
                    conn[6],
                    conn[5],
                    conn[4],
                )
            elements[eid] = conn
            if j_el == 0:
                inner_faces.append((eid, "P4" if det >= 0.0 else "P1", z_mid, region))
            if j_el == n_rad_nodes - 3:
                outer_faces.append((eid, "P2" if det >= 0.0 else "P3", z_mid, region))
            eid += 1

    # Prune serendipity center nodes unused by 8-node CAX8 elements
    used_nodes = {n for conn in elements.values() for n in conn}
    nodes = {nid: coord for nid, coord in nodes.items() if nid in used_nodes}

    # Boundary node sets:
    # Simply-supported skirt ring: pin ONLY the mid-thickness node vertically at barrel bottom equator
    # so the dome-to-barrel tangent can rotate freely without artificial rigid clamping bending moments!
    eq_bot_idx = min(range(n_merid_nodes), key=lambda k: abs(stations[k][3] - 0.0))
    eq_top_idx = min(
        range(n_merid_nodes),
        key=lambda k: abs(stations[k][3] - spec.barrel_length_m * M_TO_MM),
    )

    bot_row_used = [n for n in grid[eq_bot_idx] if n in used_nodes]
    bottom_support_nodes = (bot_row_used[len(bot_row_used) // 2],)
    top_ring_nodes = tuple(n for n in grid[eq_top_idx] if n in used_nodes)
    inner_wall_nodes = tuple(row[0] for row in grid if row[0] in used_nodes)
    outer_wall_nodes = tuple(row[-1] for row in grid if row[-1] in used_nodes)

    return AxisymmetricMesh(
        tank_id=spec.tank_id,
        nodes=nodes,
        elements=elements,
        inner_face_loads=tuple(inner_faces),
        outer_face_loads=tuple(outer_faces),
        bottom_support_nodes=bottom_support_nodes,
        top_ring_nodes=top_ring_nodes,
        inner_wall_nodes=inner_wall_nodes,
        outer_wall_nodes=outer_wall_nodes,
        z_min_mm=z_min,
        z_max_mm=z_max,
    )


def generate_shell_3d_mesh(
    spec: TankGeometrySpec,
    n_theta: int = 24,
    n_z: int = 16,
) -> Shell3DMesh:
    """Generate a 360-degree 3D S8R quadratic thin-shell mesh of the cylindrical barrel.

    Built specifically for CalculiX 2.23 *BUCKLE (non-axisymmetric circumferential lobe buckling
    under axial compression or external collapse pressure) and *FREQUENCY (3D beam + shell modes).
    """
    r_mean = (spec.outer_radius_m - 0.5 * spec.barrel_wall_thickness_m) * M_TO_MM
    length = spec.barrel_length_m * M_TO_MM

    # Quadratic grid: 2*n_theta circumferential nodes (periodic!), 2*n_z + 1 axial nodes
    nt_nodes = 2 * n_theta
    nz_nodes = 2 * n_z + 1

    nodes: dict[int, tuple[float, float, float]] = {}
    grid: list[list[int]] = []
    nid = 1
    for iz in range(nz_nodes):
        z = length * (iz / (nz_nodes - 1))
        ring: list[int] = []
        for it in range(nt_nodes):
            theta = 2.0 * math.pi * (it / nt_nodes)
            x = r_mean * math.cos(theta)
            y = r_mean * math.sin(theta)
            nodes[nid] = (x, y, z)
            ring.append(nid)
            nid += 1
        grid.append(ring)

    elements: dict[int, tuple[int, ...]] = {}
    eid = 1
    for iz in range(0, nz_nodes - 2, 2):
        r0, r1, r2 = grid[iz], grid[iz + 1], grid[iz + 2]
        for it in range(0, nt_nodes, 2):
            it1 = (it + 1) % nt_nodes
            it2 = (it + 2) % nt_nodes
            # Outward normal (+r) follows CCW ordering in (theta, z) plane:
            # 1=(t0,z0), 2=(t2,z0), 3=(t2,z2), 4=(t0,z2), mid: 5=(t1,z0), 6=(t2,z1), 7=(t1,z2), 8=(t0,z1)
            elements[eid] = (
                r0[it],
                r0[it2],
                r2[it2],
                r2[it],
                r0[it1],
                r1[it2],
                r2[it1],
                r1[it],
            )
            eid += 1

    # Prune serendipity center nodes unused by 8-node S8R elements
    used_nodes = {n for conn in elements.values() for n in conn}
    nodes = {nid: coord for nid, coord in nodes.items() if nid in used_nodes}

    # Identify baffle/stiffener ring node rows (for ring-stiffened transfer tube external buckling)
    baffle_nodes: list[int] = []
    if spec.num_slosh_baffles > 0:
        for b in range(spec.num_slosh_baffles):
            frac = (b + 1) / (spec.num_slosh_baffles + 1)
            iz_baf = int(round(frac * (nz_nodes - 1)))
            if 0 < iz_baf < nz_nodes - 1:
                baffle_nodes.extend(n for n in grid[iz_baf] if n in used_nodes)

    return Shell3DMesh(
        tank_id=spec.tank_id,
        nodes=nodes,
        elements=elements,
        barrel_elements=tuple(elements.keys()),
        dome_elements=(),
        bottom_ring_nodes=tuple(n for n in grid[0] if n in used_nodes),
        top_ring_nodes=tuple(n for n in grid[-1] if n in used_nodes),
        baffle_ring_nodes=tuple(sorted(set(baffle_nodes))),
        z_min_mm=0.0,
        z_max_mm=length,
    )
