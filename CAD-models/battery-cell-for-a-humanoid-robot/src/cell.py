"""HBC-40P: High-rate structural prismatic battery cell for a humanoid robot pack.

Engineering baseline (14S1P -> 51.1 V nom, 2.04 kWh / 16S1P -> 58.4 V nom, 2.34 kWh):
- Chemistry: High-rate NMC811 cathode / SiOx-graphite anode (3.65 V nom, 40 Ah, 146 Wh)
- Rate capability: 3C continuous (120 A / ~6.1 kW pack), 6C 10s peak (240 A / ~12.2 kW)
- Form factor: 120 x 22 x 86 mm deep-drawn Al 3003-H14 can (92.5 mm over terminals)
- Features: Flat bare-Al bottom TIM face, dual-metal +Al/-Cu busbar terminals with M4 bores,
  color-coded UL94 V-0 PPS insulators + FKM seals, calibrated scored burst vent, welded fill
  plug, 316L stainless NTC/datum collar, CCS pack-alignment shroud, dual flat-wound jelly
  rolls with straddling multi-tab current collectors, Mylar liner, and footstep shock pad.
"""

from __future__ import annotations

import build123d as bd
from cad import model

from parts.geometry import CellSpec
from parts.housing import build_can, build_pet_sleeve, build_top_lid, build_top_shroud
from parts.internals import (
    build_bottom_cushion,
    build_collector,
    build_internal_liner,
    build_jelly_roll,
    build_top_baffle,
    paint_separator_wrap,
)
from parts.safety import build_fill_plug, build_safety_vent, build_thermal_sense_collar
from parts.terminals import (
    build_terminal,
    build_terminal_insulator,
    build_terminal_seal,
)

# Live-editable parametric dimensions (units: mm)
CELL_WIDTH = model.param("cell_width", 120.0, min=100.0, max=160.0, step=1.0, unit="mm")
CELL_THICKNESS = model.param("cell_thickness", 22.0, min=18.0, max=32.0, step=0.5, unit="mm")
CAN_HEIGHT = model.param("can_height", 86.0, min=65.0, max=120.0, step=1.0, unit="mm")
CAN_WALL = model.param("can_wall", 0.80, min=0.50, max=1.50, step=0.05, unit="mm")
TERMINAL_PITCH = model.param("terminal_pitch", 77.0, min=68.0, max=110.0, step=1.0, unit="mm")


def current_spec() -> CellSpec:
    """Resolve and validate the current parametric specification."""
    spec = CellSpec(
        width=CELL_WIDTH,
        thickness=CELL_THICKNESS,
        can_height=CAN_HEIGHT,
        can_wall=CAN_WALL,
        terminal_pitch=TERMINAL_PITCH,
    )
    spec.validate()
    return spec


def _build_parts_dict(spec: CellSpec) -> dict[str, bd.Solid]:
    """Build every physical component of the cell in its exact assembled world frame."""
    return {
        "can_housing": build_can(spec),
        "top_lid": build_top_lid(spec),
        "pet_insulation_sleeve": build_pet_sleeve(spec),
        "top_insulator_shroud": build_top_shroud(spec),
        "safety_burst_vent": build_safety_vent(spec),
        "electrolyte_fill_plug": build_fill_plug(spec),
        "thermal_datum_collar": build_thermal_sense_collar(spec),
        "terminal_positive": build_terminal(spec, positive=True),
        "terminal_negative": build_terminal(spec, positive=False),
        "terminal_insulator_positive": build_terminal_insulator(spec, positive=True),
        "terminal_insulator_negative": build_terminal_insulator(spec, positive=False),
        "terminal_seal_positive": build_terminal_seal(spec, positive=True),
        "terminal_seal_negative": build_terminal_seal(spec, positive=False),
        "top_isolation_baffle": build_top_baffle(spec),
        "internal_mylar_liner": build_internal_liner(spec),
        "bottom_shock_cushion": build_bottom_cushion(spec),
        "jelly_roll_front": build_jelly_roll(spec, side="front"),
        "jelly_roll_rear": build_jelly_roll(spec, side="rear"),
        "collector_positive": build_collector(spec, positive=True),
        "collector_negative": build_collector(spec, positive=False),
    }


def _cut_part(part: bd.Solid, cutter: bd.Solid) -> bd.Solid:
    """Subtract a cutaway volume while preserving label, material, and colour."""
    label = part.label
    mat = part.material
    color = part.color
    cut = part - cutter
    assert cut.solids(), f"Cutaway removed entire solid for {label}"
    cut.label = label
    if mat is not None:
        cut.material = mat
    if color is not None:
        cut.color = color
    return cut


def _cut_box(x0: float, x1: float, y0: float, y1: float, z0: float, z1: float) -> bd.Solid:
    """Axis-aligned box helper spanning [x0, x1] x [y0, y1] x [z0, z1]."""
    return bd.Pos(x0, y0, z0) * bd.Box(
        x1 - x0,
        y1 - y0,
        z1 - z0,
        align=(bd.Align.MIN, bd.Align.MIN, bd.Align.MIN),
    )


@model
def humanoid_battery_cell():
    """Complete production-spec HBC-40P humanoid robot prismatic battery cell assembly."""
    spec = current_spec()
    p = _build_parts_dict(spec)

    housing = bd.Compound(
        children=[
            p["can_housing"],
            p["top_lid"],
            p["pet_insulation_sleeve"],
            p["top_insulator_shroud"],
        ],
        label="housing",
    )
    safety = bd.Compound(
        children=[
            p["safety_burst_vent"],
            p["electrolyte_fill_plug"],
            p["thermal_datum_collar"],
        ],
        label="safety_and_ports",
    )
    terminals = bd.Compound(
        children=[
            p["terminal_positive"],
            p["terminal_negative"],
            p["terminal_insulator_positive"],
            p["terminal_insulator_negative"],
            p["terminal_seal_positive"],
            p["terminal_seal_negative"],
        ],
        label="terminals",
    )
    internals = bd.Compound(
        children=[
            p["top_isolation_baffle"],
            p["internal_mylar_liner"],
            p["bottom_shock_cushion"],
            p["jelly_roll_front"],
            p["jelly_roll_rear"],
            p["collector_positive"],
            p["collector_negative"],
        ],
        label="internals",
    )

    asm = bd.Compound(
        children=[housing, safety, terminals, internals],
        label="humanoid_battery_cell",
    )

    # Verify outer envelope bounds directly inside the model body
    bb = asm.bounding_box()
    exp_x = spec.width + 2.0 * spec.pet_thickness
    exp_y = spec.thickness + 2.0 * spec.pet_thickness
    exp_z = spec.z_term_top
    assert abs(bb.size.X - exp_x) < 1e-3, f"Width {bb.size.X} != {exp_x}"
    assert abs(bb.size.Y - exp_y) < 1e-3, f"Thickness {bb.size.Y} != {exp_y}"
    assert abs(bb.size.Z - exp_z) < 1e-3, f"Height {bb.size.Z} != {exp_z}"
    return asm


@model
def humanoid_battery_cell_cutaway():
    """Stepped architectural cutaway revealing internal jelly rolls, tabs, and terminal seals."""
    spec = current_spec()
    p = _build_parts_dict(spec)

    x_hi = spec.width / 2.0 + 10.0
    y_lo = -(spec.thickness / 2.0 + 10.0)
    z_hi = spec.z_term_top + 10.0

    # Tiered cutaway zones along -Y (front) revealing each concentric layer cleanly
    p["pet_insulation_sleeve"] = _cut_part(
        p["pet_insulation_sleeve"],
        _cut_box(-spec.width * 0.36, x_hi, y_lo, 0.0, -2.0, z_hi),
    )
    p["can_housing"] = _cut_part(
        p["can_housing"],
        _cut_box(-spec.width * 0.28, x_hi, y_lo, 0.0, 7.0, z_hi),
    )
    p["internal_mylar_liner"] = _cut_part(
        p["internal_mylar_liner"],
        _cut_box(-spec.width * 0.20, x_hi, y_lo, 0.0, 11.0, z_hi),
    )
    # Section front jelly roll down its vertical midplane on the +X side to show wound layers
    p["jelly_roll_front"] = _cut_part(
        p["jelly_roll_front"],
        _cut_box(-6.0, x_hi, y_lo, -spec.roll_center_y, 15.0, z_hi),
    )
    paint_separator_wrap(p["jelly_roll_front"], spec, side="front")

    # Half-section the +X positive terminal stack (Y < 0, X > 23.5) to expose hermetic seal & rivet
    # while keeping the stainless thermal/datum collar at X = +19.5 intact in solid lid
    pos_seal_cut = _cut_box(23.5, x_hi, y_lo, 0.0, spec.z_baffle_bot - 0.5, z_hi)
    for name in (
        "top_insulator_shroud",
        "top_lid",
        "top_isolation_baffle",
        "terminal_insulator_positive",
        "terminal_seal_positive",
    ):
        p[name] = _cut_part(p[name], pos_seal_cut)

    housing = bd.Compound(
        children=[
            p["can_housing"],
            p["top_lid"],
            p["pet_insulation_sleeve"],
            p["top_insulator_shroud"],
        ],
        label="housing",
    )
    safety = bd.Compound(
        children=[
            p["safety_burst_vent"],
            p["electrolyte_fill_plug"],
            p["thermal_datum_collar"],
        ],
        label="safety_and_ports",
    )
    terminals = bd.Compound(
        children=[
            p["terminal_positive"],
            p["terminal_negative"],
            p["terminal_insulator_positive"],
            p["terminal_insulator_negative"],
            p["terminal_seal_positive"],
            p["terminal_seal_negative"],
        ],
        label="terminals",
    )
    internals = bd.Compound(
        children=[
            p["top_isolation_baffle"],
            p["internal_mylar_liner"],
            p["bottom_shock_cushion"],
            p["jelly_roll_front"],
            p["jelly_roll_rear"],
            p["collector_positive"],
            p["collector_negative"],
        ],
        label="internals",
    )

    return bd.Compound(
        children=[housing, safety, terminals, internals],
        label="humanoid_battery_cell_cutaway",
    )


@model
def humanoid_battery_cell_exploded():
    """Vertical Z-axis exploded engineering layout of every sub-component."""
    spec = current_spec()
    p = _build_parts_dict(spec)

    # Clear non-overlapping vertical separation (mm) illustrating manufacturing assembly order
    h_shift = spec.can_height - 86.0
    offsets = {
        "pet_insulation_sleeve": (0.0, 0.0, -(spec.can_height + 16.0)),
        "can_housing": (0.0, 0.0, 0.0),
        "internal_mylar_liner": (0.0, 0.0, 102.0 + h_shift),
        "bottom_shock_cushion": (0.0, 0.0, 198.0 + 2.0 * h_shift),
        "jelly_roll_front": (0.0, -10.0, 214.0 + 2.0 * h_shift),
        "jelly_roll_rear": (0.0, 10.0, 214.0 + 2.0 * h_shift),
        "collector_positive": (0.0, 0.0, 234.0 + 2.0 * h_shift),
        "collector_negative": (0.0, 0.0, 234.0 + 2.0 * h_shift),
        "top_isolation_baffle": (0.0, 0.0, 254.0 + 2.0 * h_shift),
        "terminal_seal_positive": (0.0, 0.0, 270.0 + 2.0 * h_shift),
        "terminal_seal_negative": (0.0, 0.0, 270.0 + 2.0 * h_shift),
        "top_lid": (0.0, 0.0, 286.0 + 2.0 * h_shift),
        "safety_burst_vent": (0.0, 0.0, 304.0 + 2.0 * h_shift),
        "electrolyte_fill_plug": (0.0, 0.0, 304.0 + 2.0 * h_shift),
        "thermal_datum_collar": (0.0, 0.0, 304.0 + 2.0 * h_shift),
        "top_insulator_shroud": (0.0, 0.0, 322.0 + 2.0 * h_shift),
        "terminal_insulator_positive": (0.0, 0.0, 342.0 + 2.0 * h_shift),
        "terminal_insulator_negative": (0.0, 0.0, 342.0 + 2.0 * h_shift),
        "terminal_positive": (0.0, 0.0, 368.0 + 2.0 * h_shift),
        "terminal_negative": (0.0, 0.0, 368.0 + 2.0 * h_shift),
    }

    children = []
    for name, (dx, dy, dz) in offsets.items():
        part = p[name]
        placed = bd.Pos(dx, dy, dz) * part
        placed.label = name
        children.append(placed)

    return bd.Compound(children=children, label="humanoid_battery_cell_exploded")


if __name__ == "__main__":
    humanoid_battery_cell()
    humanoid_battery_cell_cutaway()
    humanoid_battery_cell_exploded()
