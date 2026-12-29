"""JSON and Markdown engineering report exporters for the Starship V3 multiphysics simulation suite."""

from __future__ import annotations

import json
import math
from pathlib import Path
from typing import Any

from starship_tanks.domain import ALL_TANKS
from starship_tanks.simulations.multiphysics import SystemMultiphysicsReport


def _sanitize_json(obj: Any) -> Any:
    if isinstance(obj, float):
        if math.isinf(obj):
            return "inf" if obj > 0 else "-inf"
        if math.isnan(obj):
            return None
        return obj
    if isinstance(obj, dict):
        return {k: _sanitize_json(v) for k, v in obj.items()}
    if isinstance(obj, (list, tuple)):
        return [_sanitize_json(v) for v in obj]
    return obj


def write_json_results(report: SystemMultiphysicsReport, out_path: Path) -> Path:
    out_path.parent.mkdir(parents=True, exist_ok=True)
    payload = _sanitize_json(report.to_dict())
    out_path.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    return out_path


def write_engineering_report(report: SystemMultiphysicsReport, out_path: Path) -> Path:
    """Write a complete tabular Markdown engineering verification report."""
    b = report.stack_budget
    lines: list[str] = [
        f"# {report.vehicle_name} — Propellant Tank CAD & Multiphysics Engineering Report",
        "",
        "## 1. Vehicle Propellant & Structural Mass Budget",
        "",
        "| Stage | LOX Mass [t] | LCH4 Mass [t] | Total Propellant [t] | O/F Ratio | Dry Tank Shells [t] |",
        "| --- | ---: | ---: | ---: | ---: | ---: |",
        f"| Super Heavy Booster V3 (72.3 m) | {b.booster_lox_kg/1e3:.1f} | {b.booster_ch4_kg/1e3:.1f} | "
        f"{b.booster_total_propellant_kg/1e3:.1f} | {b.booster_of_ratio:.3f} | {b.booster_dry_tanks_kg/1e3:.2f} |",
        f"| Starship Upper Stage Ship V3 (52.0 m) | {b.ship_lox_kg/1e3:.1f} | {b.ship_ch4_kg/1e3:.1f} | "
        f"{b.ship_total_propellant_kg/1e3:.1f} | {b.ship_of_ratio:.3f} | {b.ship_dry_tanks_kg/1e3:.2f} |",
        f"| **Full Stack V3 (124.3 m)** | **{(b.booster_lox_kg+b.ship_lox_kg)/1e3:.1f}** | "
        f"**{(b.booster_ch4_kg+b.ship_ch4_kg)/1e3:.1f}** | **{b.total_stack_propellant_kg/1e3:.1f}** | — | "
        f"**{b.total_stack_dry_tanks_kg/1e3:.2f}** |",
        "",
        "## 2. All 8 Propellant Tank Geometric Specifications",
        "",
        "| Tank ID | Propellant | OD [m] | Total H [m] | Wall [mm] | Internal Vol [m³] | Prop Mass [t] | Dry Mass [t] |",
        "| --- | :---: | ---: | ---: | ---: | ---: | ---: | ---: |",
    ]
    for spec, vm in zip(ALL_TANKS, report.volume_metrics):
        lines.append(
            f"| `{spec.tank_id}` | {spec.propellant.value} | {spec.outer_diameter_m:.2f} | "
            f"{spec.total_height_m:.2f} | {spec.barrel_wall_thickness_m*1000:.1f} | "
            f"{vm.internal_volume_m3:.1f} | {vm.propellant_mass_kg/1e3:.1f} | {vm.dry_shell_mass_kg/1e3:.2f} |"
        )

    lines.extend([
        "",
        "## 3. Structural FEA Summary (CalculiX 2.23 CAX8R/S8R + NASA SP-8007)",
        "",
        "| Tank ID | CCX Proof vM [MPa] | CCX Max-Q vM [MPa] | Yield SF | Buckling SF (Unpress -> 6 bar) | CCX S8R Mode 1 [Hz] | Ext Collapse SF |",
        "| --- | ---: | ---: | ---: | :---: | ---: | ---: |",
    ])
    for fea in report.fea_results:
        mq = next(c for c in fea.analytical_cases if c.load_case_id == "max_q_ascent")
        f1 = fea.ccx_modal.modal_frequencies_hz[0] if fea.ccx_modal.modal_frequencies_hz else 0.0
        ext_s = (
            f"{fea.external_collapse_assessment.safety_factor:.2f}"
            if fea.external_collapse_assessment is not None
            else "N/A"
        )
        unp_s = "inf" if math.isinf(mq.axial_buckling_sf_unpressurized) else f"{mq.axial_buckling_sf_unpressurized:.2f}"
        pre_s = "inf" if math.isinf(mq.axial_buckling_sf_pressurized) else f"{mq.axial_buckling_sf_pressurized:.2f}"
        lines.append(
            f"| `{fea.tank_id}` | {fea.ccx_static_proof.max_von_mises_mpa:.1f} | "
            f"{fea.ccx_static_max_q.max_von_mises_mpa:.1f} | {fea.static_yield_assessment.safety_factor:.2f} | "
            f"{unp_s} -> {pre_s} | {f1:.2f} | {ext_s} |"
        )

    lines.extend([
        "",
        "## 4. CFD Summary (Slosh FVM, Sump Outflow / 1D MOC Water-Hammer, Ullage Stratification)",
        "",
        "| Tank ID | Slosh f1 [Hz] | Baffle Force Drop [%] | Outlet v [m/s] | NPSHa / NPSHr | MOC Surge [MPa] | Ullage Mean T [K] | Pressurant Mass [kg] |",
        "| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |",
    ])
    for cfd in report.cfd_results:
        lines.append(
            f"| `{cfd.tank_id}` | {cfd.slosh.modal_frequencies_hz[0]:.3f} | "
            f"{cfd.slosh.baffle_force_reduction_pct:.1f}% | {cfd.outflow.outlet_velocity_m_s:.2f} | "
            f"{cfd.outflow.cavitation_margin_ratio:.2f} | {cfd.outflow.moc_peak_surge_mpa:.3f} | "
            f"{cfd.ullage.mean_ullage_temp_k:.1f} | {cfd.ullage.autogenous_pressurant_mass_kg:.0f} |"
        )

    lines.extend([
        "",
        "## 5. Thermal & Cryogenic Summary (Boil-Off, Multi-Layer Reentry FVM, CalculiX CAX8 Chilldown)",
        "",
        "| Tank ID | Pad Boil-Off [%/hr] | LEO MLI [%/day] | Peak Outer T [K] | Peak 30X Steel T [K] | CCX Cryo Shrink [mm] | CCX Thermal Stress [MPa] |",
        "| --- | ---: | ---: | ---: | ---: | ---: | ---: |",
    ])
    for th in report.thermal_results:
        lines.append(
            f"| `{th.tank_id}` | {th.boiloff.pad_boiloff_pct_per_hr:.2f} | "
            f"{th.boiloff.orbit_mli_boiloff_pct_per_day:.3f} | {th.reentry.peak_outer_surface_temp_k:.0f} | "
            f"{th.reentry.peak_steel_wall_temp_k:.0f} | {th.chilldown.ccx_radial_shrinkage_mm:.2f} | "
            f"{th.chilldown.ccx_thermal_von_mises_mpa:.1f} |"
        )

    lines.extend([
        "",
        "## 6. Engineering Scope & Modeling Assumptions",
        "",
        "- Structural FEA uses linear-elastic CalculiX 2.23 (`CAX8R`/`CAX8` axisymmetric continuum & `S8R` 3D shells) combined with NASA SP-8007 imperfection knockdown factors; first-pass engineering sizing, not flight certification.",
        "- Material model represents SpaceX cold-rolled 3/4-hard 30X/304L-301 stainless steel across 65 K to 1,250 K.",
        "- CFD combines exact annular/cylindrical Bessel slosh eigenmodes, 2nd-order TVD-MUSCL SSPRK2 FVM free-surface slosh, 2D axisymmetric sparse FVM sump outflow, 1D elastic-pipe MOC water-hammer, and 2D axisymmetric autogenous ullage thermal stratification.",
        "- Thermal analysis couples nonlinear Stefan-Boltzmann pad/LEO boil-off, implicit Backward-Euler multi-layer reentry TPS conduction, and CalculiX 2.23 `*COUPLED TEMPERATURE-DISPLACEMENT` cryogenic chilldown.",
    ])

    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return out_path
