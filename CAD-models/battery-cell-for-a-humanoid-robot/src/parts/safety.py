"""Safety vent, electrolyte fill seal, and thermistor/datum collar for HBC-40P.

Parts:
- build_safety_vent: Laser-scored 1050 aluminum explosion-proof burst vent membrane.
- build_fill_plug: Laser-welded aluminum electrolyte fill-port sealing pin.
- build_thermal_sense_collar: 316L stainless NTC thermistor seat & module fixture datum.
"""

from __future__ import annotations

import build123d as bd
from bd_materials import metals

from .geometry import CellSpec, cylinder_z, stadium_prism


def build_safety_vent(spec: CellSpec) -> bd.Solid:
    """Calibrated scored aluminum burst vent membrane seated in lid counterbore."""
    z_base = spec.z_lid_top - spec.vent_step_depth
    flange_x = spec.vent_flange_x - 0.20
    flange_y = spec.vent_flange_y - 0.20
    dish_x = spec.vent_open_x - 1.40
    dish_y = spec.vent_open_y - 1.40

    # Perimeter weld flange
    plate = stadium_prism(flange_x, flange_y, spec.vent_plate_t, z_bottom=z_base)

    # Recessed central thin rupture diaphragm pocket
    dish_z = z_base + spec.vent_diaphragm_t
    dish_cut = stadium_prism(dish_x, dish_y, spec.vent_plate_t, z_bottom=dish_z)
    vent = plate - dish_cut

    # Authentic calibrated laser-score rupture pattern (central spine + double-Y end scores)
    score_depth = 0.09
    score_w = 0.28
    score_z = dish_z - score_depth

    spine_len = max(6.0, dish_x - dish_y - 1.0)
    spine = bd.Pos(0, 0, score_z) * bd.Box(
        spine_len,
        score_w,
        score_depth + 0.3,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )

    score_cuts = [spine]
    branch_len = dish_y * 0.44
    for sx in (-1.0, 1.0):
        jx = sx * (spine_len / 2.0)
        for sy in (-1.0, 1.0):
            angle = 45.0 * sy * sx
            arm = bd.Box(
                branch_len,
                score_w,
                score_depth + 0.3,
                align=(bd.Align.MIN, bd.Align.CENTER, bd.Align.MIN),
            )
            if sx < 0:
                arm = bd.Rot(0, 0, 180.0 + angle) * arm
            else:
                arm = bd.Rot(0, 0, angle) * arm
            arm = bd.Pos(jx, 0, score_z) * arm
            score_cuts.append(arm)

    # Outer perimeter C-hinge score ring inside diaphragm
    ring_outer = stadium_prism(dish_x - 1.0, dish_y - 1.0, score_depth + 0.3, z_bottom=score_z)
    ring_inner = stadium_prism(
        dish_x - 1.0 - 2.0 * score_w,
        dish_y - 1.0 - 2.0 * score_w,
        score_depth + 0.5,
        z_bottom=score_z - 0.1,
    )
    score_ring = ring_outer - ring_inner
    score_cuts.append(score_ring)

    vent = vent - score_cuts
    vent.label = "safety_burst_vent"
    vent.material = metals.aluminum()
    vent.material.pbr = vent.material.pbr.override(roughness=0.16)
    vent.color = "#E4EAF0"
    return vent


def build_fill_plug(spec: CellSpec) -> bd.Solid:
    """Laser-welded aluminum electrolyte fill-port sealing pin at X = -port_x_offset."""
    px = -spec.port_x_offset
    z_step = spec.z_lid_top - spec.port_cbore_depth

    shank_h = z_step - spec.z_lid_bot
    shank = cylinder_z(spec.port_bore_d - 0.10, shank_h, z_bottom=spec.z_lid_bot, x=px)
    head = cylinder_z(spec.plug_head_d, spec.plug_head_h, z_bottom=z_step, x=px)
    plug = shank + head

    z_head_top = z_step + spec.plug_head_h
    top_edges = plug.edges().filter_by_position(bd.Axis.Z, z_head_top - 0.02, z_head_top + 0.02)
    if top_edges:
        plug = plug.chamfer(0.14, None, top_edges)

    # Subtle central laser-seal tack dimple
    dimple = cylinder_z(1.6, 0.25, z_bottom=z_head_top - 0.12, x=px)
    plug = plug - dimple

    plug.label = "electrolyte_fill_plug"
    plug.material = metals.aluminum()
    plug.material.pbr = plug.material.pbr.override(roughness=0.18)
    plug.color = "#DFE6EE"
    return plug


def build_thermal_sense_collar(spec: CellSpec) -> bd.Solid:
    """316L stainless NTC thermistor seat & module datum collar at X = +port_x_offset."""
    px = spec.port_x_offset
    z_step = spec.z_lid_top - spec.port_cbore_depth

    shank_h = z_step - spec.z_lid_bot
    shank = cylinder_z(spec.port_bore_d - 0.10, shank_h, z_bottom=spec.z_lid_bot, x=px)
    head = cylinder_z(spec.plug_head_d, spec.port_cbore_depth, z_bottom=z_step, x=px)
    collar = shank + head

    # Blind precision-reamed thermistor probe / alignment pin bore (hermetic bottom floor preserved)
    bore_depth = 1.05
    bore = cylinder_z(2.40, bore_depth + 0.3, z_bottom=spec.z_lid_top - bore_depth, x=px)
    csk = bd.Pos(px, 0, spec.z_lid_top - 0.22) * bd.Cone(
        bottom_radius=1.20,
        top_radius=1.45,
        height=0.25,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    collar = collar - [bore, csk]

    collar.label = "thermal_datum_collar"
    collar.material = metals.stainless()
    collar.material.pbr = collar.material.pbr.override(roughness=0.24)
    collar.color = "#B7C0C9"
    return collar
