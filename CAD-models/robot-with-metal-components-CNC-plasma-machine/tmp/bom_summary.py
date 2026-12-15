# /// script
# dependencies = ["cad[build123d]"]
# ///
"""Compute exact BOM, largest-part dimensions, and sheet utilization from vulcan_p1_humanoid."""
import sys
from pathlib import Path
from collections import defaultdict

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))
import build123d as bd
from cad.build123d import leaves
from humanoid import vulcan_p1_humanoid

tree = vulcan_p1_humanoid().shape
by_gauge = defaultdict(list)
sub_counts = defaultdict(lambda: [0, 0, 0.0])  # [n_6mm, n_3mm, mass_kg]

for path, part in leaves(tree, paths=True):
    solid = part.solids()[0]
    planar = [f for f in solid.faces() if f.geom_type == bd.GeomType.PLANE]
    broad = max(planar, key=lambda f: f.area)
    t = round(solid.volume / broad.area, 1)
    flat = bd.Plane(broad).to_local_coords(broad)
    bb = flat.bounding_box()
    w, h = sorted([bb.size.X, bb.size.Y], reverse=True)
    mass_kg = solid.volume * 7.85e-6  # nominal mild steel 7850 kg/m^3
    by_gauge[t].append((part.label, w, h, broad.area, mass_kg))
    sub = path[1] if len(path) > 1 else path[0]
    if t > 4.5:
        sub_counts[sub][0] += 1
    else:
        sub_counts[sub][1] += 1
    sub_counts[sub][2] += mass_kg

for t in sorted(by_gauge.keys(), reverse=True):
    rows = by_gauge[t]
    max_part = max(rows, key=lambda r: r[1])
    total_area_m2 = sum(r[3] for r in rows) / 1e6
    sheet_area_m2 = (2438.4 * 1219.2) / 1e6
    print(f"Gauge {t:.1f} mm: {len(rows)} parts, net area {total_area_m2:.3f} m^2 "
          f"({100*total_area_m2/sheet_area_m2:.1f}% of one 4x8 ft sheet), "
          f"largest part: {max_part[0]} ({max_part[1]:.1f} x {max_part[2]:.1f} mm)")

print("\nBy link:")
for sub, (n6, n3, m) in sorted(sub_counts.items()):
    print(f"  {sub:26s}: {n6:2d} x 6mm, {n3:2d} x 3mm  (~{m:.2f} kg)")
