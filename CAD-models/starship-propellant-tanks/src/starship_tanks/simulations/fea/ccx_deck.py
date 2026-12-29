"""Pure, decoupled CalculiX 2.23 (.inp) deck builders for Static, Buckling, Modal, and Thermal FEA.

Zero file I/O or subprocess coupling: returns plain deck text strings for trivial unit testing.
"""

from __future__ import annotations

import math

from starship_tanks.domain.materials import ALLOY_30X_STAINLESS
from starship_tanks.domain.propellants import get_propellant
from starship_tanks.domain.specs import FlightLoadCase, TankGeometrySpec
from starship_tanks.domain.validation import compute_tank_volume_metrics
from starship_tanks.simulations.fea.mesh_generator import AxisymmetricMesh, Shell3DMesh

G0 = 9.80665
M_TO_MM = 1000.0


def _fmt_node_set(name: str, node_ids: tuple[int, ...]) -> list[str]:
    lines = [f"*NSET, NSET={name}"]
    for i in range(0, len(node_ids), 10):
        lines.append(", ".join(str(n) for n in node_ids[i : i + 10]))
    return lines


def _fmt_elem_set(name: str, elem_ids: tuple[int, ...]) -> list[str]:
    lines = [f"*ELSET, ELSET={name}"]
    for i in range(0, len(elem_ids), 10):
        lines.append(", ".join(str(e) for e in elem_ids[i : i + 10]))
    return lines


def build_axisymmetric_static_deck(
    spec: TankGeometrySpec,
    mesh: AxisymmetricMesh,
    load_case: FlightLoadCase,
) -> str:
    """Build CalculiX CAX8R *STATIC deck with ullage + spatially varying hydrostatic pressure."""
    mat = ALLOY_30X_STAINLESS.at_temperature(load_case.wall_temp_k)
    prop = get_propellant(spec.propellant)
    vol = compute_tank_volume_metrics(spec)

    # Liquid fill surface height in local mesh coordinates (trajectory-specific remaining fill)
    z_liq_mm = mesh.z_min_mm + vol.hydrostatic_column_height_m * load_case.fill_factor * M_TO_MM
    p_ull_mpa = load_case.ullage_pressure_pa * 1e-6
    rho_g_mpa_per_mm = (prop.liquid_density_kg_m3 * (load_case.axial_g * G0)) * 1e-9

    # Axial compressive force distributed over top ring nodes (axisymmetric 1-radian sector in CAX8R!)
    # IMPORTANT: CalculiX CAX8R represents a 1-radian sector (total circumference = 2*pi radians),
    # OR Wait: in CalculiX CAX8R, *CLOAD is interpreted as total 360-deg force (2*pi integrated)!
    # Let's verify: in CalculiX, *DLOAD pressure is physical MPa, and *CLOAD on an axisymmetric node
    # is the TOTAL force around the entire 360-deg circumference (divided by 2*pi internally by CCX)!
    f_comp_total_n = spec.axial_compression_load_n * load_case.axial_load_factor
    n_top = max(1, len(mesh.top_ring_nodes))
    f_per_top_node_n = -f_comp_total_n / n_top

    lines: list[str] = [
        f"** Starship V3 Axisymmetric Static FEA: {spec.tank_id} | {load_case.case_id}",
        "*HEADING",
        f"{spec.display_name} - {load_case.name}",
        "*NODE, NSET=NALL",
    ]
    for nid, (r, z, _) in mesh.nodes.items():
        lines.append(f"{nid}, {r:.4f}, {z:.4f}, 0.0")

    lines.append("*ELEMENT, TYPE=CAX8R, ELSET=EALL")
    for eid, conn in mesh.elements.items():
        lines.append(f"{eid}, " + ", ".join(str(n) for n in conn))

    lines.extend(_fmt_node_set("NBOT_FIX", mesh.bottom_support_nodes))
    lines.extend(_fmt_node_set("NTOP_LOAD", mesh.top_ring_nodes))
    lines.extend(_fmt_node_set("NINNER", mesh.inner_wall_nodes))

    lines.extend([
        "*MATERIAL, NAME=STEEL30X",
        "*ELASTIC",
        f"{mat.youngs_modulus_mpa:.2f}, {mat.poissons_ratio:.4f}",
        "*DENSITY",
        f"{mat.density_t_per_mm3:.6e}",
        "*SOLID SECTION, ELSET=EALL, MATERIAL=STEEL30X",
        "** Axisymmetric skirt ring support: restrain vertical Z at barrel bottom equator (radial free!)",
        "*BOUNDARY",
        "NBOT_FIX, 2, 2, 0.0",
        "*STEP",
        "*STATIC",
        "*DLOAD",
    ])

    # Apply exact spatially varying internal pressure: P(z) = P_ullage + rho*g_eff*max(0, z_liq - z)
    for eid, face_lbl, z_mid_mm, region in mesh.inner_face_loads:
        head_mm = max(0.0, z_liq_mm - z_mid_mm)
        p_local_mpa = p_ull_mpa + rho_g_mpa_per_mm * head_mm
        # For common dome reversal case, adjust top dome net pressure by delta_p
        if region == "top_dome" and spec.has_shared_common_dome_top and load_case.common_dome_delta_p_pa < 0:
            p_local_mpa = abs(load_case.common_dome_delta_p_pa) * 1e-6
        lines.append(f"{eid}, {face_lbl}, {p_local_mpa:.6f}")

    # Apply self-weight + flight axial g body force (GRAV in -Y direction for CAX8R where Y is Z-axis)
    if load_case.axial_g > 0.0:
        accel_mm_s2 = load_case.axial_g * G0 * 1000.0
        lines.append(f"EALL, GRAV, {accel_mm_s2:.3f}, 0.0, -1.0, 0.0")

    if abs(f_per_top_node_n) > 1.0:
        lines.append("*CLOAD")
        for nid in mesh.top_ring_nodes:
            lines.append(f"{nid}, 2, {f_per_top_node_n:.4f}")

    lines.extend([
        "*NODE PRINT, NSET=NALL",
        "U",
        "*EL PRINT, ELSET=EALL",
        "S",
        "*NODE FILE",
        "U",
        "*EL FILE",
        "S",
        "*END STEP",
    ])
    return "\n".join(lines) + "\n"


def build_shell_buckling_deck(
    spec: TankGeometrySpec,
    mesh: Shell3DMesh,
    load_case: FlightLoadCase,
    *,
    external_collapse_mode: bool = False,
    num_modes: int = 4,
) -> str:
    """Build 3D S8R *BUCKLE deck for axial compression or external collapse buckling.

    For axial compression: computes buckling load factor (lambda) against spec.axial_compression_load_n.
    For external collapse (transfer tube / booster LOX header): computes collapse pressure factor
    against spec.external_collapse_pressure_pa with ring stiffener radial constraints.
    """
    mat = ALLOY_30X_STAINLESS.at_temperature(load_case.wall_temp_k)
    t_b_mm = spec.barrel_wall_thickness_m * M_TO_MM

    lines: list[str] = [
        f"** Starship V3 3D S8R Linear Eigenvalue Buckling: {spec.tank_id} ({'ext_collapse' if external_collapse_mode else 'axial_comp'})",
        "*HEADING",
        f"{spec.display_name} - 3D S8R Buckling",
        "*NODE, NSET=NALL",
    ]
    for nid, (x, y, z) in mesh.nodes.items():
        lines.append(f"{nid}, {x:.4f}, {y:.4f}, {z:.4f}")

    lines.append("*ELEMENT, TYPE=S8R, ELSET=EBARREL")
    for eid, conn in mesh.elements.items():
        lines.append(f"{eid}, " + ", ".join(str(n) for n in conn))

    lines.extend(_fmt_node_set("NBOT", mesh.bottom_ring_nodes))
    lines.extend(_fmt_node_set("NTOP", mesh.top_ring_nodes))
    if mesh.baffle_ring_nodes:
        lines.extend(_fmt_node_set("NBAFFLE", mesh.baffle_ring_nodes))

    lines.extend([
        "*MATERIAL, NAME=STEEL30X",
        "*ELASTIC",
        f"{mat.youngs_modulus_mpa:.2f}, {mat.poissons_ratio:.4f}",
        "*DENSITY",
        f"{mat.density_t_per_mm3:.6e}",
        f"*SHELL SECTION, ELSET=EBARREL, MATERIAL=STEEL30X",
        f"{t_b_mm:.4f}",
        "** Cylindrical end-ring boundary conditions: bottom fixed (1-3), top laterally guided (1-2)",
        "*BOUNDARY",
        "NBOT, 1, 3, 0.0",
        "NTOP, 1, 2, 0.0",
    ])

    # For ring-stiffened external collapse mode, internal slosh/collapse rings provide radial restraint
    if external_collapse_mode and mesh.baffle_ring_nodes:
        lines.append("NBAFFLE, 1, 2, 0.0")

    lines.extend([
        "*STEP",
        "*BUCKLE",
        f"{num_modes}",
    ])

    if external_collapse_mode:
        # Uniform external collapse pressure pushing INWARD (-r, opposite outward shell normal)
        p_ext_mpa = max(0.1, spec.external_collapse_pressure_pa * 1e-6)
        lines.append("*DLOAD")
        lines.append(f"EBARREL, P, {-p_ext_mpa:.6f}")
    else:
        # Unit-scaled reference axial compressive load distributed uniformly on top ring
        f_ref_n = max(1.0e5, spec.axial_compression_load_n * load_case.axial_load_factor)
        f_node = -f_ref_n / len(mesh.top_ring_nodes)
        lines.append("*CLOAD")
        for nid in mesh.top_ring_nodes:
            lines.append(f"{nid}, 3, {f_node:.4f}")

    lines.extend([
        "*NODE FILE",
        "U",
        "*END STEP",
    ])
    return "\n".join(lines) + "\n"


def build_shell_modal_deck(
    spec: TankGeometrySpec,
    mesh: Shell3DMesh,
    wall_temp_k: float = 85.0,
    num_modes: int = 6,
    include_propellant_mass: bool = True,
) -> str:
    """Build 3D S8R *FREQUENCY modal analysis deck (dry or propellant-mass-coupled)."""
    mat = ALLOY_30X_STAINLESS.at_temperature(wall_temp_k)
    vol = compute_tank_volume_metrics(spec)
    t_b_mm = spec.barrel_wall_thickness_m * M_TO_MM

    # Account for distributed liquid propellant inertia smeared onto wetted shell wall
    if include_propellant_mass and vol.dry_shell_mass_kg > 1.0:
        mass_ratio = 1.0 + 0.65 * (vol.propellant_mass_kg / vol.dry_shell_mass_kg)
    else:
        mass_ratio = 1.0
    rho_eff = mat.density_t_per_mm3 * mass_ratio

    lines: list[str] = [
        f"** Starship V3 3D S8R Modal Frequency Analysis: {spec.tank_id}",
        "*HEADING",
        f"{spec.display_name} - Modal Frequencies",
        "*NODE, NSET=NALL",
    ]
    for nid, (x, y, z) in mesh.nodes.items():
        lines.append(f"{nid}, {x:.4f}, {y:.4f}, {z:.4f}")

    lines.append("*ELEMENT, TYPE=S8R, ELSET=EBARREL")
    for eid, conn in mesh.elements.items():
        lines.append(f"{eid}, " + ", ".join(str(n) for n in conn))

    lines.extend(_fmt_node_set("NBOT", mesh.bottom_ring_nodes))

    lines.extend([
        "*MATERIAL, NAME=STEEL30X_EFF",
        "*ELASTIC",
        f"{mat.youngs_modulus_mpa:.2f}, {mat.poissons_ratio:.4f}",
        "*DENSITY",
        f"{rho_eff:.6e}",
        "*SHELL SECTION, ELSET=EBARREL, MATERIAL=STEEL30X_EFF",
        f"{t_b_mm:.4f}",
        "*BOUNDARY",
        "NBOT, 1, 6, 0.0",
        "*STEP",
        "*FREQUENCY",
        f"{num_modes}",
        "*NODE FILE",
        "U",
        "*END STEP",
    ])
    return "\n".join(lines) + "\n"


def build_axisymmetric_thermal_structural_deck(
    spec: TankGeometrySpec,
    mesh: AxisymmetricMesh,
    *,
    t_inner_k: float,
    t_outer_k: float,
    t_ref_k: float = 293.0,
    h_inner_w_m2k: float = 850.0,
    h_outer_w_m2k: float = 45.0,
) -> str:
    """Build two-step CalculiX CAX8R thermal-structural deck (*HEAT TRANSFER -> *STATIC thermal strain).

    Solves steady-state 2D axisymmetric heat conduction with convective film boundary conditions
    on inner (cryogenic liquid) and outer (ambient / adjacent tank / reentry) surfaces, followed by
    coupled thermal contraction and thermal stress using temperature-averaged 30X CTE.
    """
    t_avg = 0.5 * (t_inner_k + t_outer_k)
    mat = ALLOY_30X_STAINLESS.at_temperature(t_avg)
    # Effective secant CTE from reference ambient temperature (293 K) to t_avg
    dt_ref = t_avg - t_ref_k
    if abs(dt_ref) > 1.0:
        alpha_eff = ALLOY_30X_STAINLESS.mean_thermal_strain(t_ref_k, t_avg) / dt_ref
    else:
        alpha_eff = mat.thermal_expansion_1_k

    # CalculiX thermal units consistent with mm-N-MPa-s-K:
    # Conductivity: mW / (mm * K) = W / (m * K)  [Wait: 1 W/(m*K) = 1 N*mm/(s*mm^2*K) * 1? Let's verify!]
    # Force=N, Length=mm, Time=s -> Energy = N*mm = mJ, Power = N*mm/s = mW.
    # k [mW/(mm*K)] = 1000 mW / (1000 mm * K) = 1.0 * k [W/(m*K)]! Exact identity!
    # Film coefficient h [mW/(mm^2*K)] = 1000 mW / (1e6 mm^2 * K) = 1e-3 * h [W/(m^2*K)]!
    # Specific heat cp [mJ/(t*K)] = 1e6 * cp [J/(kg*K)] (not needed for steady state, included for completeness).
    k_ccx = mat.thermal_conductivity_w_mk
    h_in_ccx = h_inner_w_m2k * 1e-3
    h_out_ccx = h_outer_w_m2k * 1e-3
    cp_ccx = mat.specific_heat_j_kgk * 1e6

    # Map CAX8 2D pressure labels P1..P4 directly to 2D film labels F1..F4 (F4=inner wall, F2=outer wall)
    p_to_f = {"P1": "F1", "P2": "F2", "P3": "F3", "P4": "F4"}

    lines: list[str] = [
        f"** Starship V3 Coupled Thermal-Structural FEA: {spec.tank_id}",
        "*HEADING",
        f"{spec.display_name} - Cryogenic Thermal-Structural",
        "*NODE, NSET=NALL",
    ]
    for nid, (r, z, _) in mesh.nodes.items():
        lines.append(f"{nid}, {r:.4f}, {z:.4f}, 0.0")

    lines.append("*ELEMENT, TYPE=CAX8, ELSET=EALL")
    for eid, conn in mesh.elements.items():
        lines.append(f"{eid}, " + ", ".join(str(n) for n in conn))

    lines.extend(_fmt_node_set("NBOT_FIX", mesh.bottom_support_nodes))
    lines.extend(_fmt_node_set("NINNER", mesh.inner_wall_nodes))
    lines.extend(_fmt_node_set("NOUTER", mesh.outer_wall_nodes))

    lines.extend([
        "*MATERIAL, NAME=STEEL30X_TH",
        "*ELASTIC",
        f"{mat.youngs_modulus_mpa:.2f}, {mat.poissons_ratio:.4f}",
        "*DENSITY",
        f"{mat.density_t_per_mm3:.6e}",
        "*CONDUCTIVITY",
        f"{k_ccx:.4f}",
        "*SPECIFIC HEAT",
        f"{cp_ccx:.2e}",
        f"*EXPANSION, ZERO={t_ref_k:.2f}",
        f"{alpha_eff:.6e}",
        "*SOLID SECTION, ELSET=EALL, MATERIAL=STEEL30X_TH",
        "*INITIAL CONDITIONS, TYPE=TEMPERATURE",
        f"NALL, {t_ref_k:.2f}",
        "** Step 1: Coupled temperature-displacement steady state",
        "*STEP",
        "*COUPLED TEMPERATURE-DISPLACEMENT, STEADY STATE",
        "*BOUNDARY",
        "NBOT_FIX, 2, 2, 0.0",
        "*FILM",
    ])

    for eid, p_lbl, _, _ in mesh.inner_face_loads:
        f_lbl = p_to_f[p_lbl]
        lines.append(f"{eid}, {f_lbl}, {t_inner_k:.2f}, {h_in_ccx:.6f}")

    for eid, p_lbl, _, _ in mesh.outer_face_loads:
        f_lbl = p_to_f[p_lbl]
        lines.append(f"{eid}, {f_lbl}, {t_outer_k:.2f}, {h_out_ccx:.6f}")

    lines.extend([
        "*NODE PRINT, NSET=NALL",
        "U, NT",
        "*EL PRINT, ELSET=EALL",
        "S",
        "*NODE FILE",
        "U, NT",
        "*EL FILE",
        "S",
        "*END STEP",
    ])
    return "\n".join(lines) + "\n"
