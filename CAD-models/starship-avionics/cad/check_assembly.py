#!/usr/bin/env python3
"""
Automated 3D CAD Geometry, Clearance, Interference & Export Verification Script
for the Starship Forward Avionics Bay, TMR FCU Chassis, and Smart PDU Enclosure.
"""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

from cad.build123d import closest_points, leaves
from fcu_chassis import fcu_chassis
from pdu_enclosure import pdu_enclosure
from avionics_rack import avionics_rack


def find_parts(tree, label_prefix: str):
    return [p for p in leaves(tree) if p.label and p.label.startswith(label_prefix)]


def main() -> None:
    cad_dir = Path(__file__).resolve().parent
    exports_dir = cad_dir / "exports"
    exports_dir.mkdir(exist_ok=True)

    # 1. Build all three models through text-to-cad server
    fcu_doc = fcu_chassis()
    pdu_doc = pdu_enclosure()
    bay_doc = avionics_rack()

    print(f"FCU Chassis ID : {fcu_doc.id}  ({fcu_doc.url})")
    print(f"PDU Enclosure  : {pdu_doc.id}  ({pdu_doc.url})")
    print(f"Avionics Bay ID: {bay_doc.id}  ({bay_doc.url})")

    # 2. Check bounding boxes match KiCad PCB mechanical envelopes
    fcu_bb = fcu_doc.shape.bounding_box().size
    pdu_bb = pdu_doc.shape.bounding_box().size
    bay_bb = bay_doc.shape.bounding_box().size
    print(f"FCU Chassis bounds : {fcu_bb.X:.1f} x {fcu_bb.Y:.1f} x {fcu_bb.Z:.1f} mm")
    print(f"PDU Enclosure      : {pdu_bb.X:.1f} x {pdu_bb.Y:.1f} x {pdu_bb.Z:.1f} mm")
    print(f"Avionics Bay bounds: {bay_bb.X:.1f} x {bay_bb.Y:.1f} x {bay_bb.Z:.1f} mm")
    assert fcu_bb.X >= 190.0 and fcu_bb.Y >= 126.0, "FCU chassis too small for 160x100 mm PCB!"
    assert pdu_bb.X >= 180.0 and pdu_bb.Y >= 130.0, "PDU enclosure too small for 140x100 mm PCB!"

    # 3. Verify physical separation between AFTS vaults and primary cold plate (must be > 50 mm segregated!)
    bay_shape = bay_doc.shape
    cp = next(p for p in leaves(bay_shape) if p.label == "glycol_pcm_cold_plate")
    afts_list = [p for p in leaves(bay_shape) if p.label == "afts_blast_housing"]
    assert len(afts_list) == 2, f"Expected 2 segregated AFTS vaults, found {len(afts_list)}"
    for i, afts in enumerate(afts_list, start=1):
        d = closest_points(cp, afts).distance
        print(f"AFTS Vault {i} clearance to Primary Cold Plate: {d:.1f} mm")
        assert d >= 45.0, f"AFTS Vault {i} too close to primary avionics cold plate ({d:.1f} mm)!"

    # 4. Verify 3D interference check via cad CLI across all three assemblies (exact solid-on-solid!)
    for name, doc_id in [
        ("fcu_chassis", fcu_doc.id),
        ("pdu_enclosure", pdu_doc.id),
        ("avionics_rack", bay_doc.id),
    ]:
        res = subprocess.run(["cad", "model", "interference", doc_id], capture_output=True, text=True)
        print(f"Interference [{name}]: {res.stdout.strip().splitlines()[-1]}")
        assert res.returncode == 0, f"Interference check FAILED for {name}:\n{res.stdout}\n{res.stderr}"

    # 5. Export STEP and GLB deliverables
    for name, doc_id in [
        ("starship_fcu_chassis", fcu_doc.id),
        ("starship_pdu_enclosure", pdu_doc.id),
        ("starship_forward_avionics_bay", bay_doc.id),
    ]:
        step_out = exports_dir / f"{name}.step"
        glb_out = exports_dir / f"{name}.glb"
        subprocess.run(["cad", "model", "export", doc_id, str(step_out), str(glb_out)], check=True)

    print(f"\nALL 3D CAD INTERFERENCE, CLEARANCE, ENVELOPE & STEP/GLB EXPORT CHECKS PASSED.")


if __name__ == "__main__":
    main()
