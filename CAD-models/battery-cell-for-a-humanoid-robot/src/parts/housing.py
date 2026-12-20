"""External structural and dielectric housing parts for the HBC-40P cell.

Parts:
- build_can: Deep-drawn 3003-H14 aluminum prismatic structural can.
- build_top_lid: Laser-welded aluminum top cover plate with bores, vent seat & pockets.
- build_pet_sleeve: High-dielectric cobalt-blue PET outer insulation film wrap.
- build_top_shroud: Molded flame-retardant PC/PBT top dielectric bezel & CCS interface.
"""

from __future__ import annotations

import build123d as bd
from bd_materials import metals, plastics
from cad.build123d import materials

from .geometry import CellSpec, cylinder_z, rounded_rect_prism, stadium_prism


def build_can(spec: CellSpec) -> bd.Solid:
    """Deep-drawn Al 3003-H14 prismatic can with flat bottom thermal-interface pad."""
    outer = rounded_rect_prism(
        spec.width, spec.thickness, spec.can_height, spec.can_corner_r, z_bottom=0.0
    )
    # Bottom outer perimeter fillet preserves a wide dead-flat TIM contact zone at Z=0
    bot_edges = outer.edges().filter_by_position(bd.Axis.Z, -0.01, 0.01)
    outer = outer.fillet(spec.can_bottom_r, bot_edges)

    # Cut inner cavity from Z = can_floor to above can_height
    cavity = rounded_rect_prism(
        spec.inner_w,
        spec.inner_t,
        spec.can_height - spec.can_floor + 2.0,
        spec.inner_r,
        z_bottom=spec.can_floor,
    )
    can = outer - cavity

    # Subtle internal bottom floor fillet (0.5 mm) to match deep-drawing die radius
    inner_floor_edges = can.edges().filter_by_position(
        bd.Axis.Z, spec.can_floor - 0.02, spec.can_floor + 0.02
    )
    if inner_floor_edges:
        can = can.fillet(0.50, inner_floor_edges)

    # Top rim edge treatments: inner laser-weld V-groove bevel & subtle outer break
    top_edges = can.edges().filter_by_position(
        bd.Axis.Z, spec.can_height - 0.02, spec.can_height + 0.02
    )
    # Split top edges into outer perimeter vs inner perimeter by radial distance from Z-axis
    # Inner perimeter stays within half-width = inner_w/2, half-thickness = inner_t/2
    inner_top = bd.ShapeList()
    outer_top = bd.ShapeList()
    for e in top_edges:
        bb = e.bounding_box()
        if (
            abs(bb.center().X) <= spec.inner_w / 2.0 + 0.05
            and abs(bb.center().Y) <= spec.inner_t / 2.0 + 0.05
            and bb.max.X <= spec.inner_w / 2.0 + 0.05
            and bb.max.Y <= spec.inner_t / 2.0 + 0.05
            and bb.min.X >= -spec.inner_w / 2.0 - 0.05
            and bb.min.Y >= -spec.inner_t / 2.0 - 0.05
        ):
            inner_top.append(e)
        else:
            outer_top.append(e)

    if inner_top:
        can = can.chamfer(spec.weld_bevel, None, inner_top)
    if outer_top:
        can = can.chamfer(0.18, None, outer_top)

    can.label = "can_housing"
    can.material = metals.aluminum()
    can.material.pbr = can.material.pbr.override(roughness=0.30, anisotropy=0.25)
    can.color = "#CBD3DC"
    return can


def build_top_lid(spec: CellSpec) -> bd.Solid:
    """Precision laser-welded aluminum top cover plate seated flush inside can rim."""
    lid = rounded_rect_prism(
        spec.inner_w,
        spec.inner_t,
        spec.lid_thickness,
        spec.inner_r,
        z_bottom=spec.z_lid_bot,
    )

    # Matching perimeter laser-weld groove chamfer on outer top rim
    top_edges = lid.edges().filter_by_position(
        bd.Axis.Z, spec.z_lid_top - 0.02, spec.z_lid_top + 0.02
    )
    if top_edges:
        lid = lid.chamfer(spec.weld_bevel, None, top_edges)

    cuts = []

    # 1. Terminal pass-through bores and anti-rotation insulator pockets at X = +/- term_x
    pocket_x = spec.ins_flange_x - 0.80
    pocket_y = spec.ins_flange_y - 0.80
    pocket_r = max(1.0, spec.ins_flange_r - 0.40)
    for sign in (-1.0, 1.0):
        tx = sign * spec.term_x
        cuts.append(
            cylinder_z(
                spec.ins_bore_d,
                spec.lid_thickness + 1.0,
                z_bottom=spec.z_lid_bot - 0.5,
                x=tx,
            )
        )
        cuts.append(
            rounded_rect_prism(
                pocket_x,
                pocket_y,
                spec.lid_recess_depth + 0.5,
                pocket_r,
                z_bottom=spec.z_lid_top - spec.lid_recess_depth,
                x=tx,
            )
        )

    # 2. Central safety burst vent through-aperture + stepped laser-weld seat
    cuts.append(
        stadium_prism(
            spec.vent_open_x,
            spec.vent_open_y,
            spec.lid_thickness + 1.0,
            z_bottom=spec.z_lid_bot - 0.5,
        )
    )
    cuts.append(
        stadium_prism(
            spec.vent_flange_x,
            spec.vent_flange_y,
            spec.vent_step_depth + 0.5,
            z_bottom=spec.z_lid_top - spec.vent_step_depth,
        )
    )

    # 3. Electrolyte fill port (-X) and thermistor/datum collar bore (+X)
    for sign in (-1.0, 1.0):
        px = sign * spec.port_x_offset
        cuts.append(
            cylinder_z(
                spec.port_bore_d,
                spec.lid_thickness + 1.0,
                z_bottom=spec.z_lid_bot - 0.5,
                x=px,
            )
        )
        cuts.append(
            cylinder_z(
                spec.port_cbore_d,
                spec.port_cbore_depth + 0.5,
                z_bottom=spec.z_lid_top - spec.port_cbore_depth,
                x=px,
            )
        )

    lid = lid - cuts
    lid.label = "top_lid"
    lid.material = metals.aluminum()
    lid.material.pbr = lid.material.pbr.override(roughness=0.24)
    lid.color = "#D6DEE6"
    return lid


def build_pet_sleeve(spec: CellSpec) -> bd.Solid:
    """High-dielectric cobalt-blue PET insulation film wrapping the can walls."""
    z0 = spec.pet_z_bottom
    h = (spec.can_height - spec.pet_z_top_margin) - z0
    outer = rounded_rect_prism(
        spec.width + 2.0 * spec.pet_thickness,
        spec.thickness + 2.0 * spec.pet_thickness,
        h,
        spec.can_corner_r + spec.pet_thickness,
        z_bottom=z0,
    )
    inner = rounded_rect_prism(
        spec.width,
        spec.thickness,
        h + 2.0,
        spec.can_corner_r,
        z_bottom=z0 - 1.0,
    )
    sleeve = outer - inner
    sleeve.label = "pet_insulation_sleeve"
    sleeve.material = plastics.petg()
    sleeve.material.pbr = sleeve.material.pbr.override(
        roughness=0.28, clearcoat=0.35, clearcoat_roughness=0.18
    )
    sleeve.color = "#1B5E9E"
    return sleeve


def build_top_shroud(spec: CellSpec) -> bd.Solid:
    """Flame-retardant top dielectric shroud with vent-manifold lip & CCS alignment pins."""
    z0 = spec.z_lid_top
    z_top = z0 + spec.shroud_thickness

    # Slightly inset inside the weld bevel so the laser-weld perimeter stays cleanly exposed
    shroud_w = spec.inner_w - 2.0 * spec.weld_bevel
    shroud_t = spec.inner_t - 2.0 * spec.weld_bevel
    shroud_r = max(1.0, spec.inner_r - spec.weld_bevel)

    body = rounded_rect_prism(shroud_w, shroud_t, spec.shroud_thickness, shroud_r, z_bottom=z0)

    # Raised vent-exhaust manifold gasket rim framing the central safety burst vent
    vent_cut_x = spec.vent_flange_x + 0.40
    vent_cut_y = spec.vent_flange_y + 0.40
    lip_outer = stadium_prism(
        vent_cut_x + 2.0 * spec.shroud_vent_lip_w,
        vent_cut_y + 2.0 * spec.shroud_vent_lip_w,
        spec.shroud_vent_lip_h,
        z_bottom=z_top,
    )
    body = body + lip_outer

    # Four CCS (Cell Contact System) corner alignment pins for pack busbar registration
    pin_x = spec.inner_w / 2.0 - 4.0
    pin_y = spec.inner_t / 2.0 - 3.4
    pins = []
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            pin = cylinder_z(spec.ccs_pin_d, spec.ccs_pin_h, z_bottom=z_top, x=sx * pin_x, y=sy * pin_y)
            pin_top_edges = pin.edges().filter_by_position(
                bd.Axis.Z, z_top + spec.ccs_pin_h - 0.02, z_top + spec.ccs_pin_h + 0.02
            )
            if pin_top_edges:
                pin = pin.chamfer(0.35, None, pin_top_edges)
            pins.append(pin)
    body = body + pins

    # Cutouts (all with generous radial clearance around mating hardware)
    cuts = []

    # Central burst vent cutout (cuts through both shroud base and raised lip)
    cuts.append(
        stadium_prism(
            vent_cut_x,
            vent_cut_y,
            spec.shroud_thickness + spec.shroud_vent_lip_h + 2.0,
            z_bottom=z0 - 1.0,
        )
    )

    # Terminal insulator flange cutouts + outboard polarity-tab notches
    term_cut_x = spec.ins_flange_x + 0.60
    term_cut_y = spec.ins_flange_y + 0.60
    term_cut_r = spec.ins_flange_r + 0.20
    tab_cut_x = spec.pol_tab_ext + 1.0
    tab_cut_y = spec.pol_tab_y + 0.60
    for sign in (-1.0, 1.0):
        tx = sign * spec.term_x
        cuts.append(
            rounded_rect_prism(
                term_cut_x,
                term_cut_y,
                spec.shroud_thickness + 2.0,
                term_cut_r,
                z_bottom=z0 - 1.0,
                x=tx,
            )
        )
        tab_cx = tx + sign * (spec.ins_flange_x / 2.0 + spec.pol_tab_ext / 2.0)
        cuts.append(
            rounded_rect_prism(
                tab_cut_x,
                tab_cut_y,
                spec.shroud_thickness + 2.0,
                1.2,
                z_bottom=z0 - 1.0,
                x=tab_cx,
            )
        )

    # Fill port (-X) and thermistor/datum collar (+X) circular inspection cutouts
    port_cut_d = spec.port_cbore_d + 0.40
    for sign in (-1.0, 1.0):
        cuts.append(
            cylinder_z(
                port_cut_d,
                spec.shroud_thickness + 2.0,
                z_bottom=z0 - 1.0,
                x=sign * spec.port_x_offset,
            )
        )

    shroud = body - cuts
    shroud.label = "top_insulator_shroud"
    shroud.material = materials.connector_housing("#242930")
    shroud.material.pbr = shroud.material.pbr.override(roughness=0.46)
    shroud.color = "#242930"
    return shroud
