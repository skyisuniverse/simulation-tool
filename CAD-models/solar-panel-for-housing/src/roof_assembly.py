"""Residential Pitched-Roof Solar Panel Installation Assembly.

Combines the 440 W solar panel, slotted aluminum roof racking, end clamps,
waterproof shingle flashings + L-feet, MLPE microinverter, grounding lug,
and cutaway pitched residential shingle roof deck.

Parameters:
- roof_pitch: House roof slope angle in degrees (tunable directly in the CAD Viewer).
"""

import build123d as bd
from cad import model

from racking import racking_assembly, roof_deck_section
from solar_panel import solar_panel

ROOF_PITCH_DEG = model.param("roof_pitch", 28.0, min=10, max=45, step=1, unit="deg")


@model
def roof_mounted_solar_panel():
    """Complete 440 W solar panel installed on a pitched residential house roof."""
    panel = solar_panel().shape
    racking = racking_assembly().shape
    deck = roof_deck_section().shape

    flat_assy = bd.Compound(
        children=[panel, racking, deck],
        label="roof_system_flat",
    )

    # Pitch the roof about the Y axis so +X rises toward the roof ridge and -X slopes down to the eave
    pitched = bd.Rot(0, -ROOF_PITCH_DEG, 0) * flat_assy
    bb = pitched.bounding_box()
    # Lift cleanly so the lowest point of the cutaway roof sits at Z = 0
    grounded = bd.Pos(0, 0, -bb.min.Z) * pitched
    grounded.label = "roof_mounted_solar_panel"
    return grounded


if __name__ == "__main__":
    roof_mounted_solar_panel()
