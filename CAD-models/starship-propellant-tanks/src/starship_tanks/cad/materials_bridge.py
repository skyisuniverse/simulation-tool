"""Bridge between pure domain material specs and build123d / bd_materials visual finishes.

Uses lazy imports inside functions so importing this module never triggers early OCCT loading.
"""

from __future__ import annotations

from starship_tanks.domain.propellants import PropellantType
from starship_tanks.domain.specs import TankCategory, TankGeometrySpec


# Engineering sRGB colour palette for high-clarity CAD viewer & cutaway inspection
COLOR_LOX_MAIN = "#8FAEC7"       # Cryogenic steel-blue stainless
COLOR_CH4_MAIN = "#B8C0C8"       # Bright brushed 30X stainless silver
COLOR_TRANSFER_TUBE = "#C8A464"  # Warm gold-tinted stainless for Block 3 3.7 m core
COLOR_LOX_HEADER = "#4A89C4"     # Deep cryogenic blue for LOX landing/header tanks
COLOR_CH4_HEADER = "#D4884A"     # Copper-amber accent for CH4 header tank
COLOR_STRUCTURAL_RING = "#68727C"  # Dark satin stainless for skirts, flanges, hot-stage ring
COLOR_FEEDLINE = "#7A8B99"       # Satin alloy piping
COLOR_NOSECONE_GHOST = "#D8E0E8"  # Translucent reference nosecone fairing envelope


def tank_color_hex(spec: TankGeometrySpec) -> str:
    """Return a consistent, semantically clear sRGB hex colour for a tank."""
    if spec.category == TankCategory.TRANSFER_LANDING_TANK:
        return COLOR_TRANSFER_TUBE
    if spec.category == TankCategory.HEADER_LANDING_TANK:
        return COLOR_LOX_HEADER if spec.propellant == PropellantType.LOX else COLOR_CH4_HEADER
    return COLOR_LOX_MAIN if spec.propellant == PropellantType.LOX else COLOR_CH4_MAIN


def make_stainless_30x_material(roughness: float = 0.28):
    """Create a 304L / 30X stainless steel bd_materials object with realistic rolled finish."""
    from bd_materials import metals

    mat = metals.stainless()
    mat.pbr = mat.pbr.override(roughness=roughness, metalness=0.92)
    return mat


def make_ghost_fairing_material():
    """Create a clean translucent material for reference outer hull / nosecone envelopes."""
    from bd_materials import metals

    mat = metals.stainless()
    mat.pbr = mat.pbr.override(roughness=0.25, metalness=0.35, opacity=0.18)
    return mat


def apply_tank_finish(shape, spec: TankGeometrySpec, label: str | None = None) -> None:
    """Assign 30X stainless steel material, semantic colour, and label to a CAD shape."""
    shape.material = make_stainless_30x_material()
    shape.color = tank_color_hex(spec)
    shape.label = label or spec.tank_id


def apply_structural_finish(shape, label: str, color: str = COLOR_STRUCTURAL_RING) -> None:
    """Assign brushed structural stainless finish to skirts, flanges, and feedlines."""
    shape.material = make_stainless_30x_material(roughness=0.38)
    shape.color = color
    shape.label = label
