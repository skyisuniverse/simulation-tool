#!/usr/bin/env python3
"""
Master verification runner for all Starship Avionics Python engineering models.
Runs budgets, TMR/FDIR simulation, RF link budgets, and transient thermal simulation,
and generates a combined verified summary report.
"""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path


def main() -> None:
    models_dir = Path(__file__).resolve().parent
    scripts = [
        "budgets.py",
        "tmr_fdir_sim.py",
        "link_budget.py",
        "thermal_power_sim.py",
    ]
    for script in scripts:
        print(f"\n=== Running {script} ===")
        subprocess.run([sys.executable, str(models_dir / script)], check=True)

    reports_dir = models_dir / "reports"
    combined = {
        "budgets": json.loads((reports_dir / "budgets.json").read_text()),
        "tmr_fdir": json.loads((reports_dir / "tmr_fdir_sim.json").read_text()),
        "link_budgets": json.loads((reports_dir / "link_budgets.json").read_text()),
        "thermal": json.loads((reports_dir / "thermal_sim.json").read_text()),
    }
    (reports_dir / "summary_verified.json").write_text(json.dumps(combined, indent=2))
    print("\nALL PYTHON ENGINEERING MODELS PASSED VERIFICATION.")


if __name__ == "__main__":
    main()
