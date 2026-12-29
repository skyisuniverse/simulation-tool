"""Super Heavy Booster V3 (Block 3) parametric CAD models for all 4 propellant tanks & assemblies.

Models declared:
- booster_main_lox          : 9.0 m OD Main LOX Tank (annular around 3.7 m central CH4 transfer tube)
- booster_main_ch4          : 9.0 m OD Main CH4 Tank (above shared elliptical common dome)
- booster_ch4_transfer_tube : 3.7 m OD Coaxial CH4 Transfer Tube / Integrated Landing Tank
- booster_lox_header        : 2.0 m OD Offset Side-Mounted LOX Landing / Header Tank
- booster_tank_stack        : Complete 72.3 m Super Heavy V3 Propellant Tank Assembly (zero interference)
- booster_tank_stack_cutaway: 270-degree cutaway revealing internal domes, 3.7 m tube, baffles & header
"""

from __future__ import annotations

import build123d as bd
from cad import model

from starship_tanks.cad.primitives import (
    M_TO_MM,
    build_aft_skirt_ring,
    build_hot_stage_ring,
    build_tank_assembly,
)
from starship_tanks.domain.specs import (
    BOOSTER_CH4_TRANSFER_TUBE,
    BOOSTER_LOX_HEADER,
    BOOSTER_MAIN_CH4,
    BOOSTER_MAIN_LOX,
    STARSHIP_V3_STACK,
)


@model
def booster_main_lox():
    """Super Heavy Booster V3 Main LOX Tank (standalone complete vessel)."""
    part = build_tank_assembly(BOOSTER_MAIN_LOX, include_bottom_dome=True, include_top_dome=True)
    bb = part.bounding_box()
    assert abs(bb.size.X - 9000.0) < 80.0, f"Unexpected LOX OD: {bb.size.X}"
    assert abs(bb.size.Z - BOOSTER_MAIN_LOX.total_height_m * M_TO_MM) < 250.0, f"Unexpected LOX H: {bb.size.Z}"
    return part


@model
def booster_main_ch4():
    """Super Heavy Booster V3 Main CH4 Tank (standalone complete vessel with bottom common dome)."""
    part = build_tank_assembly(BOOSTER_MAIN_CH4, include_bottom_dome=True, include_top_dome=True)
    bb = part.bounding_box()
    assert abs(bb.size.X - 9000.0) < 80.0, f"Unexpected CH4 OD: {bb.size.X}"
    assert abs(bb.size.Z - BOOSTER_MAIN_CH4.total_height_m * M_TO_MM) < 120.0, f"Unexpected CH4 H: {bb.size.Z}"
    return part


@model
def booster_ch4_transfer_tube():
    """Super Heavy Booster V3 3.7 m Coaxial CH4 Transfer Tube / Integrated CH4 Landing Tank."""
    part = build_tank_assembly(BOOSTER_CH4_TRANSFER_TUBE, include_bottom_dome=True, include_top_dome=True)
    bb = part.bounding_box()
    assert abs(bb.size.X - 3700.0) < 160.0, f"Unexpected Transfer Tube OD: {bb.size.X}"
    return part


@model
def booster_lox_header():
    """Super Heavy Booster V3 Offset LOX Landing / Header Tank."""
    part = build_tank_assembly(BOOSTER_LOX_HEADER, include_bottom_dome=True, include_top_dome=True)
    bb = part.bounding_box()
    assert abs(bb.size.X - 2000.0) < 80.0, f"Unexpected LOX Header OD: {bb.size.X}"
    return part


def _build_booster_stack(cutaway_angle_deg: float = 360.0, label: str = "booster_tank_stack"):
    """Assemble all 4 Super Heavy V3 tanks with aft skirt and hot-stage ring (zero overlap)."""
    # Main LOX carries the shared elliptical common dome (top); Main CH4 starts 2 mm above equator
    lox_main = build_tank_assembly(
        BOOSTER_MAIN_LOX,
        include_bottom_dome=True,
        include_top_dome=True,
        cutaway_angle_deg=cutaway_angle_deg,
        place_in_stage=True,
    )
    ch4_main = bd.Pos(0.0, 0.0, 2.0) * build_tank_assembly(
        BOOSTER_MAIN_CH4,
        include_bottom_dome=False,  # Shared common dome physically owned by LOX tank
        include_top_dome=True,
        cutaway_angle_deg=cutaway_angle_deg,
        place_in_stage=True,
    )
    ch4_main.label = "booster_main_ch4_shell"

    # 3.7 m Coaxial CH4 Transfer Tube / Landing Tank sits cleanly inside LOX bore (3 mm radial clearance)
    # Keep transfer tube full 360 deg in cutaway so its bellows and massive scale stand out inside LOX!
    transfer_tube = build_tank_assembly(
        BOOSTER_CH4_TRANSFER_TUBE,
        include_bottom_dome=True,
        include_top_dome=True,
        cutaway_angle_deg=270.0 if cutaway_angle_deg < 359.0 else 360.0,
        place_in_stage=True,
    )

    # Offset LOX Landing / Header Tank (placed in the annular LOX space at +X = 3.17 m, always intact)
    lox_header = build_tank_assembly(
        BOOSTER_LOX_HEADER,
        include_bottom_dome=True,
        include_top_dome=True,
        cutaway_angle_deg=360.0,
        place_in_stage=True,
    )

    aft_skirt = build_aft_skirt_ring(
        STARSHIP_V3_STACK.outer_diameter_m,
        BOOSTER_MAIN_LOX.z_barrel_bottom_m,
        cutaway_angle_deg=cutaway_angle_deg,
        label="booster_aft_skirt",
    )
    hot_stage = build_hot_stage_ring(
        STARSHIP_V3_STACK.outer_diameter_m,
        BOOSTER_MAIN_CH4.z_barrel_top_m,
        STARSHIP_V3_STACK.booster_height_m,
        cutaway_angle_deg=cutaway_angle_deg,
        label="booster_hot_stage_ring",
    )

    return bd.Compound(
        children=[aft_skirt, lox_main, ch4_main, transfer_tube, lox_header, hot_stage],
        label=label,
    )


@model
def booster_tank_stack():
    """Complete 72.3 m Super Heavy Booster V3 Propellant Tank Assembly."""
    assy = _build_booster_stack(cutaway_angle_deg=360.0, label="booster_tank_stack")
    assert abs(assy.bounding_box().size.Z - STARSHIP_V3_STACK.booster_height_m * M_TO_MM) < 100.0
    return assy


@model
def booster_tank_stack_cutaway():
    """270-degree cutaway of Super Heavy Booster V3 revealing common dome, 3.7 m tube & offset LOX header."""
    return _build_booster_stack(cutaway_angle_deg=270.0, label="booster_tank_stack_cutaway")


if __name__ == "__main__":
    booster_main_lox()
    booster_main_ch4()
    booster_ch4_transfer_tube()
    booster_lox_header()
    booster_tank_stack()
    booster_tank_stack_cutaway()
