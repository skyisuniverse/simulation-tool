# /// script
# dependencies = ["cad[build123d]"]
# ///
"""Audit exported nested CNC plasma DXF cut sheets and verify BOM / sheet utilization."""
from collections import Counter
import ezdxf
from ezdxf import bbox
from cad.engine.export.dxf import validate_dxf_file

for path in ("DXF/vulcan_p1_sheet_6mm_a36.dxf", "DXF/vulcan_p1_sheet_3mm_11ga.dxf"):
    print(f"=== {path} ===")
    findings = validate_dxf_file(path)
    print(f"  validate_dxf_file findings: {len(findings)}")
    for f in findings:
        print("   ", f.render())
    doc = ezdxf.readfile(path)
    msp = doc.modelspace()
    insunits = doc.header.get("$INSUNITS")
    ext = bbox.extents(msp)
    cut_ents = list(msp.query('*[layer=="CUT"]'))
    ref_ents = list(msp.query('*[layer=="REF"]'))
    types = Counter(e.dxftype() for e in cut_ents)
    circles = list(msp.query('CIRCLE[layer=="CUT"]'))
    min_d = min((c.dxf.radius * 2.0 for c in circles), default=0.0)
    max_d = max((c.dxf.radius * 2.0 for c in circles), default=0.0)
    print(f"  $INSUNITS={insunits} (4=mm), total extents={ext.size.x:.1f} x {ext.size.y:.1f} mm")
    print(f"  CUT entities: {len(cut_ents)} ({dict(types)}), REF entities: {len(ref_ents)}")
    print(f"  CUT CIRCLE count: {len(circles)}, diameter range: {min_d:.2f} .. {max_d:.2f} mm")
