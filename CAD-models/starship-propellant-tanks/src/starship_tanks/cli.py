"""Command-line interface for running Starship V3 Multiphysics Simulations & Reporting."""

from __future__ import annotations

import argparse
from pathlib import Path

from starship_tanks.reporting import generate_all_plots, write_engineering_report, write_json_results
from starship_tanks.simulations.multiphysics import MultiphysicsPipeline


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="SpaceX Starship V3 Propellant Tanks — Multiphysics Simulation & Reporting CLI"
    )
    parser.add_argument(
        "--out",
        type=Path,
        default=Path("outputs"),
        help="Output directory for CalculiX decks, JSON results, plots, and Markdown report.",
    )
    parser.add_argument("--no-plots", action="store_true", help="Skip Matplotlib dashboard generation.")
    args = parser.parse_args(argv)

    out_root: Path = args.out
    pipeline = MultiphysicsPipeline()
    print("[starship-v3] Running full FEA (CalculiX 2.23) + CFD + Thermal multiphysics suite...")
    report = pipeline.run_full_suite(output_root=out_root)

    json_path = write_json_results(report, out_root / "summary" / "starship_v3_multiphysics_results.json")
    md_path = write_engineering_report(report, out_root / "summary" / "engineering_report.md")
    print(f"[starship-v3] Wrote JSON results : {json_path}")
    print(f"[starship-v3] Wrote Markdown doc : {md_path}")

    if not args.no_plots:
        plots = generate_all_plots(report, out_root / "plots")
        for name, p in plots.items():
            print(f"[starship-v3] Wrote plot [{name:17s}]: {p}")

    # Summary line of overall statuses
    print("\n=== Multiphysics Margin Summary ===")
    for row in report.margin_matrix:
        print(f"  {row.tank_id:28s} -> {row.overall_status.value}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
