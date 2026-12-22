"""Hinged CNC anodized aluminum top bezel lid and anti-reflective Schott Borofloat 33 optical viewing window."""

from __future__ import annotations

import build123d as bd
from bd_materials import glass, metals
from cad import model
from cad.build123d import materials

import params as P


@model
def top_lid_assembly():
    """Hinged aluminum top bezel frame + recessed AR borosilicate glass window (with 1.0 mm air gap)."""
    parts = []

    # 1. CNC Top Aluminum Bezel Frame (Z: Z_TUB_TOP .. Z_TOP = 74..84 mm)
    outer = bd.Pos(0, 0, P.Z_TUB_TOP + P.LID_H / 2.0) * bd.Box(P.CHASSIS_W, P.CHASSIS_D, P.LID_H)
    outer = outer.fillet(6.0, outer.edges().filter_by(bd.Axis.Z))
    top_edges = outer.edges().sort_by(bd.Axis.Z)[-8:]
    outer = outer.chamfer(1.8, None, top_edges)

    # Clear optical viewing aperture through the top bezel centered over the PIC Core & CW Laser!
    # Main through-opening: (WINDOW_W - 8) x (WINDOW_D - 8)
    aperture = bd.Pos(P.WINDOW_X, P.WINDOW_Y, P.Z_TUB_TOP + P.LID_H / 2.0) * bd.Box(
        P.WINDOW_W - 8.0, P.WINDOW_D - 8.0, P.LID_H + 4.0
    )
    aperture = aperture.fillet(4.0, aperture.edges().filter_by(bd.Axis.Z))

    # Recessed glass mounting rabbet pocket from the top (Z: Z_TOP - 5.0 .. Z_TOP + 1.0)
    # Sized WINDOW_W x WINDOW_D (leaves >= 1.0 mm perimeter air gap around glass pane!)
    rabbet = bd.Pos(P.WINDOW_X, P.WINDOW_Y, P.Z_TOP - 2.0) * bd.Box(P.WINDOW_W, P.WINDOW_D, 6.0)
    rabbet = rabbet.fillet(5.0, rabbet.edges().filter_by(bd.Axis.Z))

    frame = outer - [aperture, rabbet]
    frame.material = materials.anodized("darkgrey")
    frame.color = "#2f3641"
    frame.label = "top_bezel_frame"
    parts.append(frame)

    # 2. Anti-Reflective Schott Borofloat 33 Optical Inspection Window
    # Placed inside rabbet with explicit 1.0 mm air gap on all sides AND 1.0 mm above rabbet shelf
    # so zero coplanar faces touch aluminum (prevents rendering mottling per build123d-modeling.md)!
    glass_w = P.WINDOW_W - 2.0 * P.WINDOW_AIR_GAP
    glass_d = P.WINDOW_D - 2.0 * P.WINDOW_AIR_GAP
    glass_z_center = (P.Z_TOP - 5.0) + P.WINDOW_AIR_GAP + P.WINDOW_T / 2.0  # Z: 80.0..83.0 mm (1 mm recessed!)
    window = bd.Pos(P.WINDOW_X, P.WINDOW_Y, glass_z_center) * bd.Box(glass_w, glass_d, P.WINDOW_T)
    window = window.fillet(4.2, window.edges().filter_by(bd.Axis.Z))
    window.material = glass.borosilicate()
    window.material.pbr = window.material.pbr.override(transmission=1.0, roughness=0.04, ior=1.47)
    window.color = "#d6e6f2"
    window.label = "ar_borosilicate_window"
    parts.append(window)

    # 3. Brushed champagne-gold trim accent bar on rear solid deck of top lid
    trim = bd.Pos(0.0, 62.0, P.Z_TOP + 0.25) * bd.Box(160.0, 6.0, 0.5)
    trim.material = metals.gold()
    trim.material.pbr = trim.material.pbr.override(roughness=0.25)
    trim.color = "#c9a456"
    trim.label = "luma8p_lid_accent_bar"
    parts.append(trim)

    return bd.Compound(children=parts, label="top_lid_assembly")


if __name__ == "__main__":
    top_lid_assembly()
