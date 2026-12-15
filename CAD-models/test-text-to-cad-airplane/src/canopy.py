"""Panoramic smoked-glass canopy, side windows, skylight, and recessed carbon window frames.

Derived from the exact same fuselage OML loft as fuselage.py so every window pane sits
flush along the aerodynamic mold line with clean gasket clearance and zero overlap.
"""

import build123d as bd
from cad import model
from cad.build123d import memo

import fuselage as fus
import spec


@memo
def _canopy_parts():
    # Outer glass shell: inset 3 mm from OML outside, 15 mm inside (12 mm aero polycarbonate)
    glass_outer = fus.build_fuselage_oml(inset=3.0, x_front=2200.0, x_aft=-1350.0, n_stations=14)
    glass_inner = fus.build_fuselage_oml(inset=15.0, x_front=2200.0, x_aft=-1350.0, n_stations=14)
    glass_shell = glass_outer - glass_inner

    # Recessed matte-carbon interior window frame bezel (inset 18..30 mm: 3 mm air gap behind glass!)
    frame_outer = fus.build_fuselage_oml(inset=18.0, x_front=2200.0, x_aft=-1350.0, n_stations=14)
    frame_inner = fus.build_fuselage_oml(inset=30.0, x_front=2200.0, x_aft=-1350.0, n_stations=14)
    frame_shell = frame_outer - frame_inner

    # Exact window volumes shrunk by 3 mm for flush glazing clearance inside fuselage cutout
    glass_cutters = fus.window_cutout_solids(shrink=3.0)
    # Slightly smaller inner opening for the interior bezel lip
    frame_openings = fus.window_cutout_solids(shrink=22.0)
    frame_outer_cutters = fus.window_cutout_solids(shrink=0.5)

    parts = []
    for name, cutter in glass_cutters.items():
        pane = glass_shell & cutter
        if pane.solids():
            spec.apply_finish(pane, spec.mat_canopy_glass, f"glass_{name}")
            parts.append(pane)

        bezel = (frame_shell & frame_outer_cutters[name]) - frame_openings[name]
        if bezel.solids():
            spec.apply_finish(bezel, spec.mat_carbon_dark, f"frame_{name}")
            parts.append(bezel)

    # Sleek dorsal spine aerodynamic fin antenna (EV satcom / telemetry shark-fin on upper spine)
    with bd.BuildSketch(bd.Plane.XZ) as sk_fin:
        bd.Polygon(
            (-1150.0, 1750.0),
            (-1560.0, 1685.0),
            (-1640.0, 1815.0),
            (-1470.0, 1820.0),
            align=None,
        )
        bd.fillet(sk_fin.vertices(), 16.0)
    sat_fin = bd.extrude(sk_fin.sketch.faces()[0], amount=14.0, both=True)
    # Trim bottom cleanly so it sits flush on top of the fuselage OML (no penetration!)
    sat_fin = sat_fin - fus.build_fuselage_oml(inset=0.0)
    if sat_fin.solids():
        spec.apply_finish(sat_fin, spec.mat_carbon_dark, "dorsal_satcom_fin")
        parts.append(sat_fin)

    return bd.Compound(children=parts, label="canopy")


@model
def canopy():
    return _canopy_parts()


if __name__ == "__main__":
    canopy()
