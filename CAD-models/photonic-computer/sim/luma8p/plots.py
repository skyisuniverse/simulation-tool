"""Zero-dependency publication-grade SVG plot generator for LUMA-8P simulation results."""

from __future__ import annotations

import math
from pathlib import Path
from typing import Any, Dict, List


def _svg_header(width: int, height: int, title: str, subtitle: str) -> List[str]:
    return [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" width="{width}" height="{height}">',
        "<style>",
        "  .bg { fill: #0f141c; }",
        "  .panel { fill: #161d29; stroke: #273244; stroke-width: 1; }",
        "  .title { font: 700 18px -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif; fill: #f0f4f8; }",
        "  .sub { font: 400 12px -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif; fill: #94a3b8; }",
        "  .axis { stroke: #475569; stroke-width: 1.2; }",
        "  .grid { stroke: #243044; stroke-width: 1; stroke-dasharray: 3,4; }",
        "  .tick { font: 400 11px ui-monospace, SFMono-Regular, Menlo, monospace; fill: #cbd5e1; }",
        "  .label { font: 600 12px -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif; fill: #e2e8f0; }",
        "  .val { font: 600 11px ui-monospace, SFMono-Regular, Menlo, monospace; fill: #f8fafc; }",
        "</style>",
        f'<rect class="bg" x="0" y="0" width="{width}" height="{height}" rx="10"/>',
        f'<text class="title" x="28" y="34">{title}</text>',
        f'<text class="sub" x="28" y="54">{subtitle}</text>',
    ]


def write_link_budget_waterfall_svg(report: Dict[str, Any], out_path: Path) -> None:
    """Plot the 1550 nm C-band stage-by-stage optical power cascade (+18 dBm -> -9.35 dBm)."""
    w, h = 920, 470
    stages = report["link_budget"]["waterfall"]
    lines = _svg_header(
        w, h,
        "LUMA-8P Optical Link Budget Waterfall (1550 nm C-Band)",
        "Per-wavelength power cascade from +18.0 dBm CW comb laser launch to balanced Ge-on-Si photodiode (-9.35 dBm, 27.35 dB total loss)",
    )

    x0, y0, pw, ph = 85, 80, 795, 250
    lines.append(f'<rect class="panel" x="{x0}" y="{y0}" width="{pw}" height="{ph}" rx="6"/>')

    y_min, y_max = -14.0, 22.0
    def y_px(dbm: float) -> float:
        return y0 + ph * (y_max - dbm) / (y_max - y_min)

    for dbm in (-12, -6, 0, 6, 12, 18):
        yp = y_px(dbm)
        lines.append(f'<line class="grid" x1="{x0}" y1="{yp:.1f}" x2="{x0+pw}" y2="{yp:.1f}"/>')
        lines.append(f'<text class="tick" x="{x0-10}" y="{yp+4:.1f}" text-anchor="end">{dbm:+d} dBm</text>')

    y_zero = y_px(0.0)
    lines.append(f'<line x1="{x0}" y1="{y_zero:.1f}" x2="{x0+pw}" y2="{y_zero:.1f}" stroke="#64748b" stroke-width="1.3"/>')

    n = len(stages)
    step_x = pw / n
    bar_w = step_x * 0.58
    pts = []
    for i, st in enumerate(stages):
        cx = x0 + (i + 0.5) * step_x
        p_dbm = st["power_dbm"]
        yp = y_px(p_dbm)
        pts.append((cx, yp))
        # Bar from baseline (-14 dBm) up to cumulative power
        bar_h = max(2.0, y_px(y_min) - yp)
        color = "#38bdf8" if i == 0 else ("#22c55e" if i == n - 1 else "#60a5fa")
        lines.append(
            f'<rect x="{cx - bar_w/2:.1f}" y="{yp:.1f}" width="{bar_w:.1f}" height="{bar_h:.1f}" '
            f'fill="{color}" fill-opacity="0.82" rx="3"/>'
        )
        lines.append(f'<text class="val" x="{cx:.1f}" y="{yp-7:.1f}" text-anchor="middle">{p_dbm:+.1f}</text>')
        if st["loss_db"] > 0:
            lines.append(
                f'<text class="tick" x="{cx:.1f}" y="{yp+15:.1f}" text-anchor="middle" fill="#fde047">-{st["loss_db"]:.1f}</text>'
            )
        short = st["stage"].split("(")[0].strip()
        if len(short) > 18:
            short = short[:17] + "…"
        lines.append(
            f'<text class="tick" transform="translate({cx+4:.1f},{y0+ph+14}) rotate(32)" text-anchor="start">{short}</text>'
        )

    poly = " ".join(f"{x:.1f},{y:.1f}" for x, y in pts)
    lines.append(f'<polyline points="{poly}" fill="none" stroke="#f59e0b" stroke-width="2.2"/>')
    lines.append("</svg>")
    out_path.write_text("\n".join(lines), encoding="utf-8")


def write_enob_sweep_svg(report: Dict[str, Any], out_path: Path) -> None:
    """Plot Effective Number of Bits (ENOB) vs. CW Laser Launch Power across modes."""
    w, h = 860, 440
    lb = report["link_budget"]
    powers = lb["launch_powers_dbm"]
    sweep = lb["enob_sweep"]

    lines = _svg_header(
        w, h,
        "LUMA-8P Receiver ENOB vs. CW Laser Launch Power",
        "Analytical shot + TIA thermal + balanced-RIN + ADC noise model across Burst (4 GHz), Standard (2 GHz), and Lab (500 MHz) modes",
    )

    x0, y0, pw, ph = 80, 82, 730, 285
    lines.append(f'<rect class="panel" x="{x0}" y="{y0}" width="{pw}" height="{ph}" rx="6"/>')

    x_min, x_max = min(powers), max(powers)
    y_min, y_max = 4.0, 10.0

    def x_px(p: float) -> float:
        return x0 + pw * (p - x_min) / (x_max - x_min)

    def y_px(bits: float) -> float:
        return y0 + ph * (y_max - bits) / (y_max - y_min)

    for bits in (4, 5, 6, 7, 8, 9, 10):
        yp = y_px(bits)
        lines.append(f'<line class="grid" x1="{x0}" y1="{yp:.1f}" x2="{x0+pw}" y2="{yp:.1f}"/>')
        lines.append(f'<text class="tick" x="{x0-10}" y="{yp+4:.1f}" text-anchor="end">{bits}.0 b</text>')

    for p in powers:
        xp = x_px(p)
        lines.append(f'<line class="grid" x1="{xp:.1f}" y1="{y0}" x2="{xp:.1f}" y2="{y0+ph}"/>')
        lines.append(f'<text class="tick" x="{xp:.1f}" y="{y0+ph+20}" text-anchor="middle">+{p:.0f} dBm</text>')

    # Nominal +18 dBm design line
    x_nom = x_px(18.0)
    lines.append(f'<line x1="{x_nom:.1f}" y1="{y0}" x2="{x_nom:.1f}" y2="{y0+ph}" stroke="#f59e0b" stroke-width="1.5" stroke-dasharray="6,4"/>')
    lines.append(f'<text class="tick" x="{x_nom-6:.1f}" y="{y0+18}" text-anchor="end" fill="#fbbf24">Nominal +18 dBm</text>')

    styles = [
        ("precision", "High-Precision Lab (500 MHz, 512 GOPS)", "#22c55e"),
        ("standard", "Balanced Standard (2.0 GHz, 2.05 TOPS)", "#38bdf8"),
        ("burst", "High-Throughput Burst (4.0 GHz, 4.10 TOPS)", "#f43f5e"),
    ]
    for idx, (key, label, color) in enumerate(styles):
        vals = sweep[key]
        pts = " ".join(f"{x_px(p):.1f},{y_px(v):.1f}" for p, v in zip(powers, vals))
        lines.append(f'<polyline points="{pts}" fill="none" stroke="{color}" stroke-width="2.8"/>')
        for p, v in zip(powers, vals):
            lines.append(f'<circle cx="{x_px(p):.1f}" cy="{y_px(v):.1f}" r="4.2" fill="{color}" stroke="#0f141c" stroke-width="1.2"/>')
        # Legend entry
        lx, ly = x0 + 20, y0 + 24 + idx * 22
        lines.append(f'<line x1="{lx}" y1="{ly-4}" x2="{lx+22}" y2="{ly-4}" stroke="{color}" stroke-width="3"/>')
        lines.append(f'<text class="tick" x="{lx+30}" y="{ly}">{label}</text>')

    lines.append(f'<text class="label" x="{x0 + pw/2:.1f}" y="{h-18}" text-anchor="middle">CW Comb Laser Launch Power per Wavelength (dBm)</text>')
    lines.append("</svg>")
    out_path.write_text("\n".join(lines), encoding="utf-8")


def write_wdm_fidelity_svg(report: Dict[str, Any], out_path: Path) -> None:
    """Plot per-wavelength MVM NRMSE across the 8 ITU-T 200 GHz C-band WDM channels."""
    w, h = 860, 420
    lams = report["wdm_wavelengths_nm"]
    nrmses = [100.0 * v for v in report["clements_and_dft"]["dft8_per_wdm_nrmse"]]

    lines = _svg_header(
        w, h,
        "8-Channel C-Band WDM Optical DFT Fidelity (λ0 – λ7)",
        "Normalized RMS matrix-vector error (%) per ITU-T 200 GHz wavelength including MMI chromatic dispersion, 16-bit DAC, and Ge-PD noise",
    )
    x0, y0, pw, ph = 80, 82, 730, 260
    lines.append(f'<rect class="panel" x="{x0}" y="{y0}" width="{pw}" height="{ph}" rx="6"/>')

    y_max = max(5.0, math.ceil(max(nrmses) * 1.35))
    def y_px(v: float) -> float:
        return y0 + ph * (y_max - v) / y_max

    for frac in (0.0, 0.25, 0.5, 0.75, 1.0):
        val = frac * y_max
        yp = y_px(val)
        lines.append(f'<line class="grid" x1="{x0}" y1="{yp:.1f}" x2="{x0+pw}" y2="{yp:.1f}"/>')
        lines.append(f'<text class="tick" x="{x0-10}" y="{yp+4:.1f}" text-anchor="end">{val:.1f}%</text>')

    step = pw / len(lams)
    bar_w = step * 0.56
    palette = ["#38bdf8", "#22d3ee", "#2dd4bf", "#34d399", "#a3e635", "#facc15", "#fb923c", "#f87171"]
    for i, (lam, err_pct) in enumerate(zip(lams, nrmses)):
        cx = x0 + (i + 0.5) * step
        yp = y_px(err_pct)
        bh = max(2.0, (y0 + ph) - yp)
        lines.append(
            f'<rect x="{cx - bar_w/2:.1f}" y="{yp:.1f}" width="{bar_w:.1f}" height="{bh:.1f}" '
            f'fill="{palette[i % len(palette)]}" rx="4" fill-opacity="0.88"/>'
        )
        lines.append(f'<text class="val" x="{cx:.1f}" y="{yp-7:.1f}" text-anchor="middle">{err_pct:.2f}%</text>')
        lines.append(f'<text class="tick" x="{cx:.1f}" y="{y0+ph+18}" text-anchor="middle">λ{i}</text>')
        lines.append(f'<text class="tick" x="{cx:.1f}" y="{y0+ph+34}" text-anchor="middle">{lam:.2f} nm</text>')

    lines.append(f'<text class="label" x="{x0 + pw/2:.1f}" y="{h-14}" text-anchor="middle">ITU-T 200 GHz C-Band WDM Optical Channel</text>')
    lines.append("</svg>")
    out_path.write_text("\n".join(lines), encoding="utf-8")


def write_mzi_phase_map_svg(report: Dict[str, Any], out_path: Path) -> None:
    """Visualize the programmed internal (theta) and external (phi) phase angles of the 28-MZI DFT mesh."""
    w, h = 860, 400
    thetas = report["clements_and_dft"]["dft8_thetas_rad"]
    phis = report["clements_and_dft"]["dft8_phis_rad"]
    n_cells = len(thetas)

    lines = _svg_header(
        w, h,
        "8×8 Clements MZI Mesh Phase Map — Optical 8-Point DFT Unitary",
        f"Synthesized {n_cells} programmable MZI cells (56 TiN thermo-optic phase shifters) for exact coherent 8-point Fourier transform",
    )

    x0, y0, cw, ch = 95, 105, 25, 95
    lines.append(f'<text class="label" x="{x0-12}" y="{y0+52}" text-anchor="end">θ (0..π/2)</text>')
    lines.append(f'<text class="label" x="{x0-12}" y="{y0+ch+26+52}" text-anchor="end">φ (0..2π)</text>')

    def color_scale(norm: float, scheme: str) -> str:
        t = min(max(norm, 0.0), 1.0)
        if scheme == "theta":
            r = int(22 + 225 * t)
            g = int(78 + 145 * (1.0 - abs(t - 0.5) * 1.4))
            b = int(160 * (1.0 - t) + 40)
        else:
            r = int(45 + 195 * t)
            g = int(40 + 185 * (t ** 0.7))
            b = int(210 - 140 * t)
        return f"#{r:02x}{g:02x}{b:02x}"

    for i in range(n_cells):
        x = x0 + i * (cw + 1.5)
        th_n = thetas[i] / (math.pi / 2.0)
        ph_n = phis[i] / (2.0 * math.pi)
        lines.append(f'<rect x="{x:.1f}" y="{y0}" width="{cw}" height="{ch}" fill="{color_scale(th_n, "theta")}" rx="3"/>')
        lines.append(f'<rect x="{x:.1f}" y="{y0+ch+26}" width="{cw}" height="{ch}" fill="{color_scale(ph_n, "phi")}" rx="3"/>')
        if i % 2 == 0:
            lines.append(f'<text class="tick" x="{x+cw/2:.1f}" y="{y0+2*ch+48}" text-anchor="middle">M{i}</text>')

    lines.append(f'<text class="sub" x="{x0}" y="{h-24}">Ideal Clements Frobenius error: {report["clements_and_dft"]["dft8_ideal_frobenius_error"]:.2e} · Hardware WDM Cosine Similarity: {report["clements_and_dft"]["dft8_hw_cosine_sim"]:.4f}</text>')
    lines.append("</svg>")
    out_path.write_text("\n".join(lines), encoding="utf-8")


def generate_all_plots(report: Dict[str, Any], out_dir: Path) -> List[Path]:
    """Write all four engineering SVG figures into `out_dir`."""
    out_dir.mkdir(parents=True, exist_ok=True)
    paths = [
        out_dir / "link_budget_waterfall.svg",
        out_dir / "enob_vs_launch_power.svg",
        out_dir / "wdm_channel_fidelity.svg",
        out_dir / "mzi_phase_map.svg",
    ]
    write_link_budget_waterfall_svg(report, paths[0])
    write_enob_sweep_svg(report, paths[1])
    write_wdm_fidelity_svg(report, paths[2])
    write_mzi_phase_map_svg(report, paths[3])
    return paths
