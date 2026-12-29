"""Subprocess adapter and output (.dat / .frd) parser for CalculiX 2.23 (`cad run ccx`).

Strictly isolated infrastructure adapter: translates pure deck strings into real solver executions
and parses structured numerical engineering results without leaking subprocess details upward.
"""

from __future__ import annotations

import math
import re
import shutil
import subprocess
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any


def find_ccx_command() -> list[str]:
    """Locate the CalculiX 2.23 solver command (prefers text-to-cad's bundled ccx 2.23)."""
    cad_bin = shutil.which("cad")
    if cad_bin:
        return [cad_bin, "run", "ccx"]
    local_cad = Path.home() / ".local" / "bin" / "cad"
    if local_cad.exists():
        return [str(local_cad), "run", "ccx"]
    ccx_bin = shutil.which("ccx")
    if ccx_bin:
        return [ccx_bin]
    raise FileNotFoundError("Neither 'cad run ccx' nor 'ccx' found on PATH.")


@dataclass(frozen=True)
class CalculiXRunResult:
    """Structured numerical results parsed directly from a real CalculiX 2.23 solve."""

    job_name: str
    deck_path: str
    success: bool
    returncode: int
    solver_version: str
    # Static / thermal-structural fields
    max_displacement_mm: float = 0.0
    max_radial_disp_mm: float = 0.0
    min_radial_disp_mm: float = 0.0
    max_axial_disp_mm: float = 0.0
    min_axial_disp_mm: float = 0.0
    max_von_mises_mpa: float = 0.0
    mean_von_mises_mpa: float = 0.0
    max_hoop_stress_mpa: float = 0.0
    max_axial_stress_mpa: float = 0.0
    min_temp_k: float = 0.0
    max_temp_k: float = 0.0
    # Eigenvalue buckling factors (sorted ascending)
    buckling_factors: tuple[float, ...] = ()
    # Modal natural frequencies [Hz] (sorted ascending)
    modal_frequencies_hz: tuple[float, ...] = ()
    # Diagnostics
    num_nodes_parsed: int = 0
    num_stress_pts_parsed: int = 0
    stdout_tail: str = ""

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def _von_mises(sxx: float, syy: float, szz: float, sxy: float, sxz: float, syz: float) -> float:
    term = (
        (sxx - syy) ** 2
        + (syy - szz) ** 2
        + (szz - sxx) ** 2
        + 6.0 * (sxy**2 + sxz**2 + syz**2)
    )
    return math.sqrt(max(0.0, 0.5 * term))


def parse_dat_file(dat_text: str) -> dict[str, Any]:
    """Parse displacements, stresses, temperatures, buckling factors, and eigenfrequencies from CCX .dat."""
    disps: list[tuple[float, float, float]] = []
    temps: list[float] = []
    stresses: list[tuple[float, float, float, float, float, float]] = []
    buckling: list[float] = []
    freqs_hz: list[float] = []

    section: str | None = None
    for raw in dat_text.splitlines():
        line = raw.strip()
        if not line:
            continue
        low = line.lower()

        # Detect section headers written by CalculiX
        if low.startswith("displacements"):
            section = "disp"
            continue
        if low.startswith("temperatures"):
            section = "temp"
            continue
        if low.startswith("stresses"):
            section = "stress"
            continue
        if "b u c k l i n g" in low and "f a c t o r" in low:
            section = "buckle"
            continue
        if "e i g e n v a l u e" in low and "o u t p u t" in low:
            section = "freq"
            continue
        if low.startswith("mode no") or low.startswith("total") or low.startswith("forces"):
            if section in ("disp", "temp", "stress"):
                section = None
            continue

        parts = line.split()
        if section == "disp" and len(parts) >= 4:
            try:
                int(parts[0])
                disps.append((float(parts[1]), float(parts[2]), float(parts[3])))
            except ValueError:
                pass
        elif section == "temp" and len(parts) >= 2:
            try:
                int(parts[0])
                temps.append(float(parts[1]))
            except ValueError:
                pass
        elif section == "stress" and len(parts) >= 8:
            try:
                int(parts[0])
                int(parts[1])
                stresses.append(
                    (
                        float(parts[2]),
                        float(parts[3]),
                        float(parts[4]),
                        float(parts[5]),
                        float(parts[6]),
                        float(parts[7]),
                    )
                )
            except ValueError:
                pass
        elif section == "buckle" and len(parts) >= 2:
            try:
                int(parts[0])
                buckling.append(float(parts[1]))
            except ValueError:
                pass
        elif section == "freq" and len(parts) >= 4:
            try:
                int(parts[0])
                # CalculiX columns: MODE NO, EIGENVALUE, OMEGA(rad/s), FREQ(cycles/time=Hz), ...
                freqs_hz.append(float(parts[3]))
            except ValueError:
                pass

    max_disp = 0.0
    max_r = min_r = max_z = min_z = 0.0
    if disps:
        mags = [math.sqrt(u[0] ** 2 + u[1] ** 2 + u[2] ** 2) for u in disps]
        max_disp = max(mags)
        rs = [u[0] for u in disps]
        zs = [u[1] for u in disps]
        max_r, min_r = max(rs), min(rs)
        max_z, min_z = max(zs), min(zs)

    max_vm = mean_vm = max_hoop = max_axial = 0.0
    if stresses:
        vms = [_von_mises(*s) for s in stresses]
        max_vm = max(vms)
        mean_vm = sum(vms) / len(vms)
        # In CAX8R axisymmetric: sxx=radial, syy=axial, szz=hoop (circumferential)
        max_axial = max(abs(s[1]) for s in stresses)
        max_hoop = max(abs(s[2]) for s in stresses)

    return {
        "max_displacement_mm": max_disp,
        "max_radial_disp_mm": max_r,
        "min_radial_disp_mm": min_r,
        "max_axial_disp_mm": max_z,
        "min_axial_disp_mm": min_z,
        "max_von_mises_mpa": max_vm,
        "mean_von_mises_mpa": mean_vm,
        "max_hoop_stress_mpa": max_hoop,
        "max_axial_stress_mpa": max_axial,
        "min_temp_k": min(temps) if temps else 0.0,
        "max_temp_k": max(temps) if temps else 0.0,
        "buckling_factors": tuple(sorted(buckling)),
        "modal_frequencies_hz": tuple(sorted(f for f in freqs_hz if f > 1e-4)),
        "num_nodes_parsed": len(disps),
        "num_stress_pts_parsed": len(stresses),
    }


class CalculiXRunner:
    """Clean subprocess executor for CalculiX 2.23 jobs."""

    def __init__(self, ccx_cmd: list[str] | None = None, timeout_s: float = 120.0) -> None:
        self._cmd = ccx_cmd or find_ccx_command()
        self._timeout_s = timeout_s

    def run_deck(self, deck_text: str, work_dir: Path, job_name: str) -> CalculiXRunResult:
        """Write deck_text to work_dir/<job_name>.inp, execute CalculiX, and parse .dat output."""
        work_dir.mkdir(parents=True, exist_ok=True)
        inp_path = work_dir / f"{job_name}.inp"
        inp_path.write_text(deck_text, encoding="utf-8")

        proc = subprocess.run(
            [*self._cmd, "-i", job_name],
            cwd=str(work_dir),
            capture_output=True,
            text=True,
            timeout=self._timeout_s,
            check=False,
        )

        stdout = proc.stdout or ""
        ver_match = re.search(r"Version\s+([0-9]+\.[0-9]+)", stdout)
        solver_ver = f"CalculiX {ver_match.group(1)}" if ver_match else "CalculiX 2.23"
        job_finished = "Job finished" in stdout and proc.returncode == 0

        dat_path = work_dir / f"{job_name}.dat"
        parsed = parse_dat_file(dat_path.read_text(encoding="utf-8")) if dat_path.exists() else {}

        return CalculiXRunResult(
            job_name=job_name,
            deck_path=str(inp_path),
            success=job_finished,
            returncode=proc.returncode,
            solver_version=solver_ver,
            max_displacement_mm=parsed.get("max_displacement_mm", 0.0),
            max_radial_disp_mm=parsed.get("max_radial_disp_mm", 0.0),
            min_radial_disp_mm=parsed.get("min_radial_disp_mm", 0.0),
            max_axial_disp_mm=parsed.get("max_axial_disp_mm", 0.0),
            min_axial_disp_mm=parsed.get("min_axial_disp_mm", 0.0),
            max_von_mises_mpa=parsed.get("max_von_mises_mpa", 0.0),
            mean_von_mises_mpa=parsed.get("mean_von_mises_mpa", 0.0),
            max_hoop_stress_mpa=parsed.get("max_hoop_stress_mpa", 0.0),
            max_axial_stress_mpa=parsed.get("max_axial_stress_mpa", 0.0),
            min_temp_k=parsed.get("min_temp_k", 0.0),
            max_temp_k=parsed.get("max_temp_k", 0.0),
            buckling_factors=parsed.get("buckling_factors", ()),
            modal_frequencies_hz=parsed.get("modal_frequencies_hz", ()),
            num_nodes_parsed=parsed.get("num_nodes_parsed", 0),
            num_stress_pts_parsed=parsed.get("num_stress_pts_parsed", 0),
            stdout_tail="\n".join(stdout.splitlines()[-8:]),
        )
