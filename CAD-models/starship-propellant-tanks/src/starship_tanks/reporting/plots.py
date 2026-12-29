"""Publication-grade Matplotlib dashboards for FEA, CFD, Thermal, and Multiphysics Margin Matrix.

Strictly decoupled from physics computation: consumes only SystemMultiphysicsReport data objects.
"""

from __future__ import annotations

from pathlib import Path

import matplotlib
import numpy as np

matplotlib.use("Agg")
import matplotlib.pyplot as plt

from starship_tanks.simulations.multiphysics import SystemMultiphysicsReport

SHORT_LABELS = {
    "booster_main_lox": "B-LOX\nMain",
    "booster_main_ch4": "B-CH4\nMain",
    "booster_ch4_transfer_tube": "B-CH4\n3.7m Tube",
    "booster_lox_header": "B-LOX\nHeader",
    "ship_main_lox": "S-LOX\nMain",
    "ship_main_ch4": "S-CH4\nMain",
    "ship_lox_header": "S-LOX\nHeader",
    "ship_ch4_header": "S-CH4\nHeader",
}


def _short(tank_id: str) -> str:
    return SHORT_LABELS.get(tank_id, tank_id)


def plot_fea_dashboard(report: SystemMultiphysicsReport, out_path: Path) -> Path:
    """3-panel FEA summary: CalculiX vs Analytical Stress, Buckling Stabilization, and Modal Frequencies."""
    fig, axes = plt.subplots(1, 3, figsize=(18, 5.8), dpi=160)
    fig.suptitle(
        "SpaceX Starship V3 Propellant Tanks — Structural FEA Dashboard (CalculiX 2.23 + NASA SP-8007)",
        fontsize=13,
        fontweight="bold",
        y=0.98,
    )

    labels = [_short(r.tank_id) for r in report.fea_results]
    x = np.arange(len(labels))
    w = 0.28

    # Panel A: CalculiX CAX8R Peak von Mises vs Analytical Hoop Stress (Max-Q Ascent & Proof)
    ax = axes[0]
    ccx_vm_proof = [r.ccx_static_proof.max_von_mises_mpa for r in report.fea_results]
    ccx_vm_maxq = [r.ccx_static_max_q.max_von_mises_mpa for r in report.fea_results]
    anal_hoop_maxq = [
        next(c for c in r.analytical_cases if c.load_case_id == "max_q_ascent").hoop_stress_mpa
        for r in report.fea_results
    ]
    ax.bar(x - w, ccx_vm_proof, w, label="CalculiX CAX8R Proof (8.5 bar)", color="#2B6CB0")
    ax.bar(x, ccx_vm_maxq, w, label="CalculiX CAX8R Max-Q", color="#DD6B20")
    ax.bar(x + w, anal_hoop_maxq, w, label="Analytical pR/t Max-Q", color="#38A169", alpha=0.85)
    ax.axhline(1135.0, color="#C53030", linestyle="--", linewidth=1.4, label="30X Cryo Yield (85 K)")
    ax.set_title("A. Static Peak Stress vs Cryogenic 30X Yield")
    ax.set_ylabel("Stress [MPa]")
    ax.set_xticks(x)
    ax.set_xticklabels(labels, fontsize=8)
    ax.grid(axis="y", alpha=0.3)
    ax.legend(fontsize=7.5, loc="upper right")

    # Panel B: Pressure Stabilization Impact on Axial Buckling Safety Factor (capped at 12 for clarity)
    ax = axes[1]
    sf_unp = [
        min(12.0, next(c for c in r.analytical_cases if c.load_case_id == "max_q_ascent").axial_buckling_sf_unpressurized)
        for r in report.fea_results
    ]
    sf_pre = [
        min(12.0, next(c for c in r.analytical_cases if c.load_case_id == "max_q_ascent").axial_buckling_sf_pressurized)
        for r in report.fea_results
    ]
    ax.bar(x - 0.18, sf_unp, 0.36, label="Unpressurized (SP-8007)", color="#A0AEC0")
    ax.bar(x + 0.18, sf_pre, 0.36, label="6 bar Pressurized (Balloon Stabilized)", color="#3182CE")
    ax.axhline(1.4, color="#C53030", linestyle="--", linewidth=1.3, label="Required SF = 1.40")
    ax.set_title("B. Axial Buckling SF (Pressure Stabilization)")
    ax.set_ylabel("Buckling Safety Factor (capped at 12)")
    ax.set_xticks(x)
    ax.set_xticklabels(labels, fontsize=8)
    ax.grid(axis="y", alpha=0.3)
    ax.legend(fontsize=7.5, loc="upper left")

    # Panel C: CalculiX 3D S8R Propellant-Coupled Structural Natural Frequencies (Modes 1 & 2)
    ax = axes[2]
    f1 = [r.ccx_modal.modal_frequencies_hz[0] if r.ccx_modal.modal_frequencies_hz else 0.0 for r in report.fea_results]
    f2 = [
        r.ccx_modal.modal_frequencies_hz[1] if len(r.ccx_modal.modal_frequencies_hz) > 1 else 0.0
        for r in report.fea_results
    ]
    ax.bar(x - 0.18, f1, 0.36, label="CCX S8R Mode 1", color="#805AD5")
    ax.bar(x + 0.18, f2, 0.36, label="CCX S8R Mode 2", color="#B794F4")
    ax.set_title("C. Propellant-Coupled Structural Modes (CCX S8R)")
    ax.set_ylabel("Natural Frequency [Hz]")
    ax.set_yscale("log")
    ax.set_xticks(x)
    ax.set_xticklabels(labels, fontsize=8)
    ax.grid(axis="y", which="both", alpha=0.25)
    ax.legend(fontsize=7.5, loc="upper left")

    fig.tight_layout(rect=(0, 0, 1, 0.94))
    out_path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out_path, dpi=160)
    plt.close(fig)
    return out_path


def plot_cfd_dashboard(report: SystemMultiphysicsReport, out_path: Path) -> Path:
    """4-panel CFD summary: FVM Slosh Forces, 1D MOC Water-Hammer, Ullage Stratification, and NPSH."""
    fig, axes = plt.subplots(2, 2, figsize=(15, 10), dpi=160)
    fig.suptitle(
        "SpaceX Starship V3 Propellant Tanks — CFD Dashboard (Slosh FVM, MOC Water-Hammer, Ullage, NPSH)",
        fontsize=13,
        fontweight="bold",
        y=0.98,
    )

    cfd_by_id = {r.tank_id: r for r in report.cfd_results}

    # Panel A: 2D TVD-MUSCL FVM Slosh Lateral Force (Booster Main LOX Unbaffled vs Ring-Baffled + 3.7m Core)
    ax = axes[0, 0]
    b_lox = cfd_by_id["booster_main_lox"].slosh
    ax.plot(b_lox.time_s, b_lox.force_unbaffled_kn, label="Unbaffled Smooth Wall", color="#E53E3E", alpha=0.75, lw=1.4)
    ax.plot(
        b_lox.time_s,
        b_lox.force_baffled_kn,
        label=f"Ring Baffles + 3.7 m Core (-{b_lox.baffle_force_reduction_pct:.1f}% peak)",
        color="#2B6CB0",
        lw=1.8,
    )
    ax.set_title("A. Booster V3 Main LOX Slosh CFD (TVD-MUSCL FVM)")
    ax.set_xlabel("Time [s]")
    ax.set_ylabel("Lateral Slosh Force [kN]")
    ax.grid(alpha=0.3)
    ax.legend(fontsize=8)

    # Panel B: 1D MOC Water-Hammer Valve Pressure Surge during MECO / Landing Cutoff
    ax = axes[0, 1]
    for tid, lbl, col in [
        ("booster_ch4_transfer_tube", "Booster 3.7 m CH4 Transfer Tube (46 m)", "#D69E2E"),
        ("ship_lox_header", "Ship LOX Header Spine Feedline (45 m)", "#3182CE"),
        ("ship_main_ch4", "Ship Main CH4 Downcomer (18.5 m)", "#38A169"),
    ]:
        out = cfd_by_id[tid].outflow
        ax.plot(out.time_s, out.valve_pressure_mpa, label=lbl, color=col, lw=1.7)
    ax.axhline(2.50, color="#C53030", linestyle="--", lw=1.2, label="Feedline Surge Rating (2.50 MPa)")
    ax.set_title("B. 1D MOC Feedline Water-Hammer Pressure Surge (MECO/SECO)")
    ax.set_xlabel("Time after Valve Closure Start [s]")
    ax.set_ylabel("Valve Inlet Total Pressure [MPa]")
    ax.grid(alpha=0.3)
    ax.legend(fontsize=8)

    # Panel C: 2D Axisymmetric Autogenous Ullage Thermal Stratification Profile
    ax = axes[1, 0]
    for tid, lbl, col in [
        ("booster_main_lox", "Booster Main LOX (GOX 380 K)", "#2B6CB0"),
        ("booster_main_ch4", "Booster Main CH4 (GCH4 380 K)", "#DD6B20"),
        ("ship_main_lox", "Ship Main LOX (GOX 380 K)", "#319795"),
        ("ship_lox_header", "Ship LOX Header (GOX 380 K)", "#805AD5"),
    ]:
        ull = cfd_by_id[tid].ullage
        ax.plot(ull.temp_profile_k, ull.z_norm_profile, label=f"{lbl} (mean {ull.mean_ullage_temp_k:.0f} K)", color=col, lw=1.8)
    ax.set_title("C. 2D Axisymmetric Autogenous Ullage Stratification T(z/H)")
    ax.set_xlabel("Centerline Ullage Gas Temperature [K]")
    ax.set_ylabel("Normalized Ullage Height z / H_ullage")
    ax.grid(alpha=0.3)
    ax.legend(fontsize=8, loc="lower right")

    # Panel D: Raptor 3 Turbopump Cavitation Margin (NPSHa / NPSHr) across all 8 tanks
    ax = axes[1, 1]
    labels = [_short(r.tank_id) for r in report.cfd_results]
    x = np.arange(len(labels))
    cav_ratios = [r.outflow.cavitation_margin_ratio for r in report.cfd_results]
    colors = ["#2F855A" if v >= 1.5 else "#D69E2E" for v in cav_ratios]
    ax.bar(x, cav_ratios, 0.58, color=colors)
    ax.axhline(1.5, color="#C53030", linestyle="--", lw=1.3, label="Required Cavitation SF = 1.50")
    ax.set_title("D. Raptor 3 End-of-Burn Cavitation Margin (NPSHa / NPSHr)")
    ax.set_ylabel("NPSHa / NPSHr Ratio")
    ax.set_xticks(x)
    ax.set_xticklabels(labels, fontsize=8)
    ax.grid(axis="y", alpha=0.3)
    ax.legend(fontsize=8)

    fig.tight_layout(rect=(0, 0, 1, 0.95))
    out_path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out_path, dpi=160)
    plt.close(fig)
    return out_path


def plot_thermal_dashboard(report: SystemMultiphysicsReport, out_path: Path) -> Path:
    """3-panel Thermal summary: Multi-Layer Reentry FVM, Pad/LEO Boil-Off, and CalculiX Cryo Contraction."""
    fig, axes = plt.subplots(1, 3, figsize=(18, 5.8), dpi=160)
    fig.suptitle(
        "SpaceX Starship V3 Propellant Tanks — Thermal & Cryogenic Dashboard (Reentry FVM, Boil-Off, CalculiX CAX8)",
        fontsize=13,
        fontweight="bold",
        y=0.98,
    )

    th_by_id = {r.tank_id: r for r in report.thermal_results}

    # Panel A: Ship V3 Windward TPS vs Steel Wall Reentry Temperature Trajectories
    ax = axes[0]
    s_hdr = th_by_id["ship_lox_header"].reentry
    s_lox = th_by_id["ship_main_lox"].reentry
    b_lox = th_by_id["booster_main_lox"].reentry
    ax.plot(s_hdr.time_s, s_hdr.outer_temp_k, label="Ship Apex LOX Header TPS Outer", color="#E53E3E", lw=1.8)
    ax.plot(s_lox.time_s, s_lox.outer_temp_k, label="Ship Main LOX TPS Outer", color="#DD6B20", lw=1.6, ls="--")
    ax.plot(s_hdr.time_s, s_hdr.steel_temp_k, label="Ship Apex LOX Header 30X Steel", color="#2B6CB0", lw=1.9)
    ax.plot(s_lox.time_s, s_lox.steel_temp_k, label="Ship Main LOX 30X Steel", color="#38A169", lw=1.7)
    ax.plot(b_lox.time_s, b_lox.steel_temp_k, label="Booster Bare 30X Entry (Mach 5.5)", color="#805AD5", lw=1.7)
    ax.axhline(900.0, color="#9B2C2C", ls=":", lw=1.4, label="30X Steel Reentry Limit (900 K)")
    ax.set_title("A. Multi-Layer Atmospheric Reentry Aero-Heating FVM")
    ax.set_xlabel("Entry Time [s]")
    ax.set_ylabel("Temperature [K]")
    ax.grid(alpha=0.3)
    ax.legend(fontsize=7.2, loc="upper right")

    # Panel B: LEO On-Orbit Daily Boil-Off (Baseline vs 20-Layer MLI Orbital Depot)
    ax = axes[1]
    labels = [_short(r.tank_id) for r in report.thermal_results]
    x = np.arange(len(labels))
    orb_base = [max(1e-3, r.boiloff.orbit_boiloff_pct_per_day) for r in report.thermal_results]
    orb_mli = [max(1e-3, r.boiloff.orbit_mli_boiloff_pct_per_day) for r in report.thermal_results]
    ax.bar(x - 0.18, orb_base, 0.36, label="Flight Baseline (Bare/TPS)", color="#ED8936")
    ax.bar(x + 0.18, orb_mli, 0.36, label="With 20-Layer Vacuum MLI", color="#319795")
    ax.set_yscale("log")
    ax.set_title("B. On-Orbit LEO Boil-Off Rate (Baseline vs MLI Depot)")
    ax.set_ylabel("Daily Boil-Off [%/day] (log scale)")
    ax.set_xticks(x)
    ax.set_xticklabels(labels, fontsize=8)
    ax.grid(axis="y", which="both", alpha=0.25)
    ax.legend(fontsize=7.5)

    # Panel C: CalculiX CAX8 Coupled Cryogenic Radial Contraction (FEA vs Analytical Integral)
    ax = axes[2]
    ccx_dr = [r.chilldown.ccx_radial_shrinkage_mm for r in report.thermal_results]
    anal_dr = [r.chilldown.analytical_radial_shrinkage_mm for r in report.thermal_results]
    ax.bar(x - 0.18, ccx_dr, 0.36, label="CalculiX CAX8 Coupled FEA", color="#3182CE")
    ax.bar(x + 0.18, anal_dr, 0.36, label="Analytical Integral alpha(T)dT", color="#68D391")
    ax.set_title("C. Cryogenic Chilldown Radial Contraction (293 K -> Cryo)")
    ax.set_ylabel("Radial Shrinkage [mm]")
    ax.set_xticks(x)
    ax.set_xticklabels(labels, fontsize=8)
    ax.grid(axis="y", alpha=0.3)
    ax.legend(fontsize=7.5)

    fig.tight_layout(rect=(0, 0, 1, 0.94))
    out_path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out_path, dpi=160)
    plt.close(fig)
    return out_path


def plot_margin_matrix(report: SystemMultiphysicsReport, out_path: Path) -> Path:
    """Color-coded System Multiphysics Safety Factor Matrix across all 8 tanks & 9 criteria."""
    criteria = [
        ("fea_static_yield", "FEA Static\nYield"),
        ("fea_axial_buckling", "FEA Axial\nBuckling"),
        ("fea_external_collapse", "FEA External\nCollapse"),
        ("cfd_cavitation_npsh", "CFD Raptor 3\nNPSH"),
        ("cfd_water_hammer", "CFD MECO\nWater-Hammer"),
        ("cfd_slosh_damping", "CFD Slosh\nDamping"),
        ("thermal_reentry_steel", "Thermal\nReentry Wall"),
        ("thermal_cryo_stress", "Thermal\nCryo Stress"),
        ("thermal_pad_hold", "Thermal Pad\nHold Window"),
    ]
    n_tanks = len(report.margin_matrix)
    n_crit = len(criteria)
    grid_color = np.zeros((n_tanks, n_crit), dtype=np.float64)
    cell_text: list[list[str]] = []

    for i, row in enumerate(report.margin_matrix):
        txt_row: list[str] = []
        for j, (key, _) in enumerate(criteria):
            if key not in row.assessments:
                grid_color[i, j] = 0.0  # N/A neutral
                txt_row.append("N/A")
            else:
                a = row.assessments[key]
                sf_str = "inf" if a.safety_factor > 99.0 else f"{a.safety_factor:.2f}"
                txt_row.append(f"{a.status.value}\nSF={sf_str}")
                if a.status.value == "PASS":
                    grid_color[i, j] = 2.0
                elif a.status.value == "MARGINAL":
                    grid_color[i, j] = 1.0
                else:
                    grid_color[i, j] = -1.0
        cell_text.append(txt_row)

    from matplotlib.colors import ListedColormap

    cmap = ListedColormap(["#FEB2B2", "#EDF2F7", "#FEFCBF", "#C6F6D5"])
    fig, ax = plt.subplots(figsize=(14.5, 6.2), dpi=160)
    # Map values {-1, 0, 1, 2} -> {0, 1, 2, 3}
    idx_map = np.where(grid_color < -0.5, 0, np.where(grid_color < 0.5, 1, np.where(grid_color < 1.5, 2, 3)))
    ax.imshow(idx_map, cmap=cmap, vmin=0, vmax=3, aspect="auto")

    for i in range(n_tanks):
        for j in range(n_crit):
            ax.text(j, i, cell_text[i][j], ha="center", va="center", fontsize=8, fontweight="bold", color="#1A202C")

    ax.set_xticks(np.arange(n_crit))
    ax.set_xticklabels([c[1] for c in criteria], fontsize=8.5, fontweight="bold")
    ax.set_yticks(np.arange(n_tanks))
    ax.set_yticklabels([r.display_name for r in report.margin_matrix], fontsize=8.5, fontweight="bold")
    ax.set_xticks(np.arange(-0.5, n_crit, 1), minor=True)
    ax.set_yticks(np.arange(-0.5, n_tanks, 1), minor=True)
    ax.grid(which="minor", color="#CBD5E0", linestyle="-", linewidth=1.2)
    ax.tick_params(which="minor", bottom=False, left=False)
    ax.set_title(
        "SpaceX Starship V3 Propellant Tank System — Multiphysics Design Margin Matrix (All 8 Tanks)",
        fontsize=12.5,
        fontweight="bold",
        pad=14,
    )

    fig.tight_layout()
    out_path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out_path, dpi=160)
    plt.close(fig)
    return out_path


def generate_all_plots(report: SystemMultiphysicsReport, plots_dir: Path) -> dict[str, Path]:
    """Generate all 4 engineering dashboards and return their saved file paths."""
    plots_dir.mkdir(parents=True, exist_ok=True)
    return {
        "fea_dashboard": plot_fea_dashboard(report, plots_dir / "fea_structural_dashboard.png"),
        "cfd_dashboard": plot_cfd_dashboard(report, plots_dir / "cfd_fluid_dynamics_dashboard.png"),
        "thermal_dashboard": plot_thermal_dashboard(report, plots_dir / "thermal_cryogenic_dashboard.png"),
        "margin_matrix": plot_margin_matrix(report, plots_dir / "multiphysics_margin_matrix.png"),
    }
