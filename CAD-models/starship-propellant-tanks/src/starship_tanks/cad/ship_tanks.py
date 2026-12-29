"""Starship Upper Stage Ship V3 (Block 3) parametric CAD models for all 4 propellant tanks & assemblies.

Models declared:
- ship_main_lox          : 9.0 m OD Main LOX Tank (with V3 conical sump interface & CH4 downcomer bore)
- ship_main_ch4          : 9.0 m OD Main CH4 Tank (above shared common dome)
- ship_lox_header        : 3.3 m OD Nosecone Apex Conformal LOX Header Tank (with V3 conical sump)
- ship_ch4_header        : 3.0 m OD Upper Nosecone CH4 Header Tank
- ship_tank_stack        : Complete 52.0 m Starship Ship V3 Propellant Tank Assembly (zero interference)
- ship_tank_stack_cutaway: 270-degree cutaway revealing nosecone headers, common dome, downcomer & baffles
"""

from __future__ import annotations

import build123d as bd
from cad import model

from starship_tanks.cad.primitives import (
    M_TO_MM,
    build_aft_skirt_ring,
    build_feedline_pipe,
    build_ship_nosecone_envelope,
    build_tank_assembly,
)
from starship_tanks.domain.specs import (
    SHIP_CH4_HEADER,
    SHIP_LOX_HEADER,
    SHIP_MAIN_CH4,
    SHIP_MAIN_LOX,
    STARSHIP_V3_STACK,
)


@model
def ship_main_lox():
    """Starship Ship V3 Main LOX Tank (standalone complete vessel)."""
    part = build_tank_assembly(SHIP_MAIN_LOX, include_bottom_dome=True, include_top_dome=True)
    bb = part.bounding_box()
    assert abs(bb.size.X - 9000.0) < 80.0, f"Unexpected Ship LOX OD: {bb.size.X}"
    return part


@model
def ship_main_ch4():
    """Starship Ship V3 Main CH4 Tank (standalone complete vessel with bottom common dome)."""
    part = build_tank_assembly(SHIP_MAIN_CH4, include_bottom_dome=True, include_top_dome=True)
    bb = part.bounding_box()
    assert abs(bb.size.X - 9000.0) < 80.0, f"Unexpected Ship CH4 OD: {bb.size.X}"
    return part


@model
def ship_lox_header():
    """Starship Ship V3 Nosecone Apex Conformal LOX Header Tank (with V3 conical sump)."""
    part = build_tank_assembly(SHIP_LOX_HEADER, include_bottom_dome=True, include_top_dome=True)
    bb = part.bounding_box()
    assert abs(bb.size.X - SHIP_LOX_HEADER.outer_diameter_m * M_TO_MM) < 80.0
    return part


@model
def ship_ch4_header():
    """Starship Ship V3 Upper Nosecone CH4 Header Tank (below LOX header in nosecone)."""
    part = build_tank_assembly(SHIP_CH4_HEADER, include_bottom_dome=True, include_top_dome=True)
    bb = part.bounding_box()
    assert abs(bb.size.X - SHIP_CH4_HEADER.outer_diameter_m * M_TO_MM) < 80.0
    return part


def _build_ship_stack(cutaway_angle_deg: float = 360.0, label: str = "ship_tank_stack"):
    """Assemble all 4 Ship V3 tanks, central CH4 downcomer, spine header feedlines & nosecone envelope."""
    lox_main = build_tank_assembly(
        SHIP_MAIN_LOX,
        include_bottom_dome=True,
        include_top_dome=True,
        cutaway_angle_deg=cutaway_angle_deg,
        place_in_stage=True,
    )
    ch4_main = bd.Pos(0.0, 0.0, 2.0) * build_tank_assembly(
        SHIP_MAIN_CH4,
        include_bottom_dome=False,  # Shared common dome physically owned by Ship Main LOX
        include_top_dome=True,
        cutaway_angle_deg=cutaway_angle_deg,
        place_in_stage=True,
    )
    ch4_main.label = "ship_main_ch4_shell"

    # Central CH4 main downcomer running cleanly through Ship Main LOX central bore (650 mm OD)
    ch4_downcomer = build_feedline_pipe(
        r_outer_mm=320.0,
        wall_mm=12.0,
        z_bottom_mm=1900.0,
        z_top_mm=(SHIP_MAIN_LOX.z_barrel_top_m + SHIP_MAIN_LOX.top_dome_height_m) * M_TO_MM - 40.0,
        label="ship_ch4_main_downcomer",
    )

    # Nosecone Apex LOX Header Tank & Upper Nosecone CH4 Header Tank (kept 360 deg or 270 deg in cutaway)
    hdr_angle = 270.0 if cutaway_angle_deg < 359.0 else 360.0
    lox_header = build_tank_assembly(
        SHIP_LOX_HEADER,
        include_bottom_dome=True,
        include_top_dome=True,
        cutaway_angle_deg=hdr_angle,
        place_in_stage=True,
    )
    ch4_header = build_tank_assembly(
        SHIP_CH4_HEADER,
        include_bottom_dome=True,
        include_top_dome=True,
        cutaway_angle_deg=hdr_angle,
        place_in_stage=True,
    )

    # Dedicated header spine feedlines running from nosecone headers down to Ship forward dome bulkhead
    ch4_hdr_feed = build_feedline_pipe(
        r_outer_mm=115.0,
        wall_mm=8.0,
        z_bottom_mm=(SHIP_MAIN_CH4.z_highest_m * M_TO_MM) + 40.0,
        z_top_mm=(SHIP_CH4_HEADER.z_lowest_m * M_TO_MM) - 180.0,
        x_offset_mm=0.0,
        y_offset_mm=0.0,
        label="ship_ch4_header_feedline",
    )
    lox_hdr_feed = build_feedline_pipe(
        r_outer_mm=130.0,
        wall_mm=8.0,
        z_bottom_mm=(SHIP_MAIN_CH4.z_highest_m * M_TO_MM) + 40.0,
        z_top_mm=(SHIP_LOX_HEADER.z_lowest_m * M_TO_MM) - 180.0,
        x_offset_mm=-1750.0,  # Offset leeward spine routing around CH4 header tank
        y_offset_mm=0.0,
        label="ship_lox_header_feedline",
    )

    aft_skirt = build_aft_skirt_ring(
        STARSHIP_V3_STACK.outer_diameter_m,
        SHIP_MAIN_LOX.z_barrel_bottom_m,
        cutaway_angle_deg=cutaway_angle_deg,
        label="ship_aft_skirt",
    )
    nosecone_ref = build_ship_nosecone_envelope(cutaway_angle_deg=cutaway_angle_deg)

    return bd.Compound(
        children=[
            aft_skirt,
            lox_main,
            ch4_main,
            ch4_downcomer,
            lox_header,
            ch4_header,
            ch4_hdr_feed,
            lox_hdr_feed,
            nosecone_ref,
        ],
        label=label,
    )


@model
def ship_tank_stack():
    """Complete 52.0 m Starship Ship V3 Propellant Tank Assembly."""
    assy = _build_ship_stack(cutaway_angle_deg=360.0, label="ship_tank_stack")
    assert abs(assy.bounding_box().size.Z - STARSHIP_V3_STACK.ship_height_m * M_TO_MM) < 120.0
    return assy


@model
def ship_tank_stack_cutaway():
    """270-degree cutaway of Starship Ship V3 revealing nosecone headers, common dome & downcomer."""
    return _build_ship_stack(cutaway_angle_deg=270.0, label="ship_tank_stack_cutaway")


if __name__ == "__main__":
    ship_main_lox()
    ship_main_ch4()
    ship_lox_header()
    ship_ch4_header()
    ship_tank_stack()
    ship_tank_stack_cutaway()
