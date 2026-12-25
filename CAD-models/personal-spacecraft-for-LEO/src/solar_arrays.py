"""Vesper-1 Deployable 2-Panel Accordion GaAs Solar Array Wing (Inner + Outer Panels)."""

import build123d as bd
from bd_materials import metals, plastics
from cad import model

from lib.spec import (
    COL_CARBON,
    COL_SOLAR_CELL,
    COL_SOLAR_GRID,
    COL_TITANIUM,
    SOLAR_FOLD_GAP,
    SOLAR_FOLD_Z_OFFSET,
    SOLAR_PANEL_LEN,
    SOLAR_PANEL_THK,
    SOLAR_PANEL_WID,
    SOLAR_ROOT_X,
    SOLAR_ROOT_Z,
)


def _build_panel_cells(x_face: float, x_dir: float, z_top: float, z_bot: float, prefix: str):
    """Build sapphire-blue GaAs photovoltaic cell tile array on one face of a solar panel."""
    # Active face normal points along +x_dir (+1 or -1)
    margin_y = 34.0
    margin_z = 36.0
    cols = 4
    rows = 6
    gap = 12.0
    usable_y = SOLAR_PANEL_WID - 2 * margin_y
    usable_z = (z_top - z_bot) - 2 * margin_z
    cell_w = (usable_y - (cols - 1) * gap) / cols
    cell_h = (usable_z - (rows - 1) * gap) / rows
    cell_thk = 3.0

    cells = []
    for c in range(cols):
        cy = -usable_y / 2.0 + cell_w / 2.0 + c * (cell_w + gap)
        for r in range(rows):
            cz = z_bot + margin_z + cell_h / 2.0 + r * (cell_h + gap)
            tile = bd.Pos(x_face + x_dir * (cell_thk * 0.5 + 0.5), cy, cz) * bd.Box(
                cell_thk, cell_w, cell_h
            )
            cells.append(tile)
    cell_compound = cells[0]
    for t in cells[1:]:
        cell_compound = cell_compound + t
    cell_compound.label = f"{prefix}_gaas_cells"
    cell_compound.material = plastics.pmma()
    cell_compound.material.pbr = cell_compound.material.pbr.override(
        roughness=0.14, metalness=0.28
    )
    cell_compound.color = COL_SOLAR_CELL

    # Silver interconnect bus strips running along panel length between columns
    buses = []
    for c in range(cols - 1):
        by = -usable_y / 2.0 + cell_w + gap * 0.5 + c * (cell_w + gap)
        bus = bd.Pos(
            x_face + x_dir * 1.2,
            by,
            0.5 * (z_top + z_bot),
        ) * bd.Box(2.0, 5.0, usable_z)
        buses.append(bus)
    bus_assy = buses[0]
    for b in buses[1:]:
        bus_assy = bus_assy + b
    bus_assy.label = f"{prefix}_silver_buses"
    bus_assy.material = metals.silver()
    bus_assy.material.pbr = bus_assy.material.pbr.override(roughness=0.22)
    bus_assy.color = COL_SOLAR_GRID

    return [cell_compound, bus_assy]


def build_solar_inner_panel():
    """Starboard (+X) inner solar panel & root deployment yoke, built STOWED hanging along -Z.

    Root RevoluteJoint at (SOLAR_ROOT_X, 0, SOLAR_ROOT_Z) along (0, -1, 0):
      +90 deg deploys inner panel horizontally outward along +X, with +X cells facing +Z!
    """
    z_top = SOLAR_ROOT_Z - 64.0
    z_bot = z_top - SOLAR_PANEL_LEN
    z_mid = 0.5 * (z_top + z_bot)
    x_c = SOLAR_ROOT_X
    t = SOLAR_PANEL_THK

    # Root hinge knuckle & compact neck staying strictly inside +-34 mm until below SADA ears (Z <= -252)
    knuckle = bd.Pos(x_c, 0, SOLAR_ROOT_Z) * bd.Rot(90, 0, 0) * bd.Cylinder(16.0, 68.0)
    neck = bd.Pos(x_c, 0, SOLAR_ROOT_Z - 26.0) * bd.Box(22.0, 58.0, 44.0)
    crossbar = bd.Pos(x_c, 0, SOLAR_ROOT_Z - 54.0) * bd.Box(22.0, 340.0, 24.0)
    yoke = knuckle + neck + crossbar
    yoke.label = "solar_inner_yoke"
    yoke.material = metals.titanium()
    yoke.material.pbr = yoke.material.pbr.override(roughness=0.32)
    yoke.color = COL_TITANIUM

    # Carbon-honeycomb panel frame
    frame = bd.Pos(x_c, 0, z_mid) * bd.Box(t, SOLAR_PANEL_WID, SOLAR_PANEL_LEN)
    # Bottom accordion-fold hinge lugs reaching down to fold axis at z_fold = z_bot - SOLAR_FOLD_Z_OFFSET
    x_fold = x_c + t * 0.5 + SOLAR_FOLD_GAP * 0.5
    z_fold = z_bot - SOLAR_FOLD_Z_OFFSET
    lugs = []
    for y_lug in (-320.0, 320.0):
        # Vertical tang from z_bot down to z_fold, plus boss reaching out to x_fold
        tang = bd.Pos(x_c, y_lug, z_bot - SOLAR_FOLD_Z_OFFSET * 0.5) * bd.Box(t, 26.0, SOLAR_FOLD_Z_OFFSET + 8.0)
        knuck = bd.Pos(0.5 * (x_c + x_fold), y_lug, z_fold) * bd.Box(
            x_fold - x_c + 12.0, 26.0, 18.0
        )
        lugs.extend([tang, knuck])
    frame = frame + lugs
    frame.label = "solar_inner_frame"
    frame.material = plastics.cfrp()
    frame.material.pbr = frame.material.pbr.override(roughness=0.44, metalness=0.08)
    frame.color = COL_CARBON

    # Trim yoke against frame so zero internal overlap!
    yoke = yoke - frame
    yoke.label = "solar_inner_yoke"
    yoke.material = metals.titanium()
    yoke.material.pbr = yoke.material.pbr.override(roughness=0.32)
    yoke.color = COL_TITANIUM

    # Active GaAs cells on +X face (faces +Z sunward when deployed +90 deg!)
    cells = _build_panel_cells(x_c + t * 0.5, +1.0, z_top, z_bot, "solar_inner")

    return bd.Compound(children=[yoke, frame, *cells], label="solar_inner_panel")


def build_solar_outer_panel():
    """Starboard (+X) outer solar panel, built STOWED folded flat outside the inner panel.

    Fold RevoluteJoint at (x_fold, 0, z_bot) along (0, +1, 0):
      +180 deg unfolds outer panel outward away from inner panel to collinear extension!
      Its -X active cell face flips to +X (and then +Z when root deploys +90 deg!).
    """
    z_top = SOLAR_ROOT_Z - 64.0
    z_bot = z_top - SOLAR_PANEL_LEN
    z_mid = 0.5 * (z_top + z_bot)
    t = SOLAR_PANEL_THK
    x_fold = SOLAR_ROOT_X + t * 0.5 + SOLAR_FOLD_GAP * 0.5
    x_c = x_fold + SOLAR_FOLD_GAP * 0.5 + t * 0.5  # Clean 16 mm air gap from inner panel!

    frame = bd.Pos(x_c, 0, z_mid) * bd.Box(t, SOLAR_PANEL_WID, SOLAR_PANEL_LEN)
    # Matching outer clevis ears straddling the inner panel's hinge lugs at Y = +-320 mm (6 mm side clearance!)
    z_fold = z_bot - SOLAR_FOLD_Z_OFFSET
    ears = []
    for y_lug in (-320.0, 320.0):
        for dy in (-28.0, 28.0):
            tang = bd.Pos(x_c, y_lug + dy, z_bot - SOLAR_FOLD_Z_OFFSET * 0.5) * bd.Box(
                t, 16.0, SOLAR_FOLD_Z_OFFSET + 8.0
            )
            ear = bd.Pos(0.5 * (x_c + x_fold), y_lug + dy, z_fold) * bd.Box(
                x_c - x_fold + 12.0, 16.0, 18.0
            )
            ears.extend([tang, ear])
    frame = frame + ears
    frame.label = "solar_outer_frame"
    frame.material = plastics.cfrp()
    frame.material.pbr = frame.material.pbr.override(roughness=0.44, metalness=0.08)
    frame.color = COL_CARBON

    # Active GaAs cells on -X face (protected inward while stowed; rotates to +Z sunward when deployed!)
    cells = _build_panel_cells(x_c - t * 0.5, -1.0, z_top, z_bot, "solar_outer")

    return bd.Compound(children=[frame, *cells], label="solar_outer_panel")


@model
def solar_inner_panel():
    return build_solar_inner_panel()


@model
def solar_outer_panel():
    return build_solar_outer_panel()


if __name__ == "__main__":
    solar_inner_panel()
    solar_outer_panel()
