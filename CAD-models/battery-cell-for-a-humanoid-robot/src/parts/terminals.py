"""High-current dual-metal terminals, PPS insulators, and FKM compression seals.

Parts:
- build_terminal: Monolithic +Al 1060 or -Cu C11000 high-current busbar terminal post.
- build_terminal_insulator: Color-coded UL94 V-0 PPS insulator collar with polarity tab.
- build_terminal_seal: FKM (Viton) fluoroelastomer hermetic compression seal ring.
"""

from __future__ import annotations

import build123d as bd
from bd_materials import metals, plastics

from .geometry import CellSpec, cylinder_z, rounded_rect_prism


def build_terminal(spec: CellSpec, positive: bool) -> bd.Solid:
    """High-current busbar terminal (+Al 1060 or -Cu C11000) with M4 tapped mount."""
    tx = spec.term_x if positive else -spec.term_x

    # 1. Lower internal rivet / weld retention foot clamping against collector bridge
    rivet = cylinder_z(spec.term_rivet_d, spec.term_rivet_h, z_bottom=spec.z_rivet_bot, x=tx)
    rivet_bot = rivet.edges().filter_by_position(
        bd.Axis.Z, spec.z_rivet_bot - 0.02, spec.z_rivet_bot + 0.02
    )
    if rivet_bot:
        rivet = rivet.chamfer(0.15, None, rivet_bot)

    # 2. Central pass-through shaft spanning collector -> baffle -> seal -> grommet -> flange
    shaft_h = spec.z_ins_flange_top - spec.z_collector_bot
    shaft = cylinder_z(spec.term_shaft_d, shaft_h, z_bottom=spec.z_collector_bot, x=tx)

    # 3. Upper rectangular busbar contact block (supports laser-welded or bolted busbars)
    pad = rounded_rect_prism(
        spec.term_pad_x,
        spec.term_pad_y,
        spec.term_pad_h,
        spec.term_pad_r,
        z_bottom=spec.z_ins_flange_top,
        x=tx,
    )
    pad_top_edges = pad.edges().filter_by_position(
        bd.Axis.Z, spec.z_term_top - 0.02, spec.z_term_top + 0.02
    )
    if pad_top_edges:
        pad = pad.chamfer(0.50, None, pad_top_edges)

    term = rivet + shaft + pad

    # 4. Blind M4x0.7 tapped service bore with 45-deg lead-in countersink & drill cone
    z_bore_bot = spec.z_term_top - spec.term_m4_depth
    bore = cylinder_z(spec.term_m4_bore_d, spec.term_m4_depth + 0.3, z_bottom=z_bore_bot, x=tx)
    csk_h = 0.55
    csk = bd.Pos(tx, 0, spec.z_term_top - csk_h) * bd.Cone(
        bottom_radius=spec.term_m4_bore_d / 2.0,
        top_radius=spec.term_m4_bore_d / 2.0 + csk_h,
        height=csk_h + 0.05,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    tip_h = 1.0
    drill_tip = bd.Pos(tx, 0, z_bore_bot - tip_h) * bd.Cone(
        bottom_radius=0.01,
        top_radius=spec.term_m4_bore_d / 2.0,
        height=tip_h + 0.02,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )

    term = term - [bore, csk, drill_tip]

    if positive:
        term.label = "terminal_positive"
        term.material = metals.aluminum()
        term.material.pbr = term.material.pbr.override(roughness=0.17)
        term.color = "#E3E9EF"
    else:
        term.label = "terminal_negative"
        term.material = metals.copper()
        term.material.pbr = term.material.pbr.override(roughness=0.19)
        term.color = "#D47B48"

    return term


def build_terminal_insulator(spec: CellSpec, positive: bool) -> bd.Solid:
    """Color-coded UL94 V-0 PPS terminal insulator collar with raised polarity mark."""
    sign = 1.0 if positive else -1.0
    tx = sign * spec.term_x

    # 1. Insulating grommet sleeve seated in upper portion of lid bore (above FKM seal)
    z_grommet_bot = spec.z_lid_bot + spec.seal_h
    z_foot_bot = spec.z_lid_top - spec.lid_recess_depth
    grommet = cylinder_z(
        spec.ins_bore_d,
        z_foot_bot - z_grommet_bot + 0.2,
        z_bottom=z_grommet_bot,
        x=tx,
    )

    # 2. Anti-rotation lid-nest foot (0.10 mm clearance inside lid pocket)
    foot_x = spec.ins_flange_x - 0.80 - 2.0 * spec.ins_foot_clr
    foot_y = spec.ins_flange_y - 0.80 - 2.0 * spec.ins_foot_clr
    foot_r = max(0.8, spec.ins_flange_r - 0.50)
    foot = rounded_rect_prism(
        foot_x, foot_y, spec.lid_recess_depth + 0.1, foot_r, z_bottom=z_foot_bot, x=tx
    )

    # 3. Main flange + raised anti-short containment skirt around terminal busbar block
    total_upper_h = spec.ins_flange_h + spec.ins_skirt_h
    flange_and_skirt = rounded_rect_prism(
        spec.ins_flange_x,
        spec.ins_flange_y,
        total_upper_h,
        spec.ins_flange_r,
        z_bottom=spec.z_lid_top,
        x=tx,
    )
    z_skirt_top = spec.z_ins_flange_top + spec.ins_skirt_h
    skirt_top_edges = flange_and_skirt.edges().filter_by_position(
        bd.Axis.Z, z_skirt_top - 0.02, z_skirt_top + 0.02
    )
    if skirt_top_edges:
        flange_and_skirt = flange_and_skirt.chamfer(0.25, None, skirt_top_edges)

    # 4. Outboard polarity indicator ear with crisp molded '+' or '-' relief
    tab_overlap = 2.0
    tab_len = spec.pol_tab_ext + tab_overlap
    tab_cx = tx + sign * (spec.ins_flange_x / 2.0 + (spec.pol_tab_ext - tab_overlap) / 2.0)
    tab = rounded_rect_prism(
        tab_len,
        spec.pol_tab_y,
        spec.ins_flange_h,
        1.4,
        z_bottom=spec.z_lid_top,
        x=tab_cx,
    )

    sym_cx = tx + sign * (spec.ins_flange_x / 2.0 + spec.pol_tab_ext / 2.0)
    sym_h = 0.45
    sym_bar_x = bd.Pos(sym_cx, 0, spec.z_ins_flange_top) * bd.Box(
        2.5,
        0.72,
        sym_h,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    parts_to_fuse = [grommet, foot, flange_and_skirt, tab, sym_bar_x]
    if positive:
        sym_bar_y = bd.Pos(sym_cx, 0, spec.z_ins_flange_top) * bd.Box(
            0.72,
            2.5,
            sym_h,
            align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
        )
        parts_to_fuse.append(sym_bar_y)

    ins = parts_to_fuse[0]
    for p in parts_to_fuse[1:]:
        ins = ins + p

    # 5. Cut terminal block pocket inside skirt (0.10 mm clearance) & central shaft bore
    pocket_cut = rounded_rect_prism(
        spec.term_pad_x + 2.0 * spec.ins_pocket_clr,
        spec.term_pad_y + 2.0 * spec.ins_pocket_clr,
        spec.ins_skirt_h + 1.0,
        spec.term_pad_r + spec.ins_pocket_clr,
        z_bottom=spec.z_ins_flange_top,
        x=tx,
    )
    shaft_bore = cylinder_z(
        spec.term_shaft_d,
        total_upper_h + spec.lid_thickness + 1.0,
        z_bottom=z_grommet_bot - 0.5,
        x=tx,
    )
    ins = ins - [pocket_cut, shaft_bore]

    ins.material = plastics.pps()
    if positive:
        ins.label = "terminal_insulator_positive"
        ins.material.pbr = ins.material.pbr.override(roughness=0.38)
        ins.color = "#C8372D"
    else:
        ins.label = "terminal_insulator_negative"
        ins.material.pbr = ins.material.pbr.override(roughness=0.40)
        ins.color = "#23282E"

    return ins


def build_terminal_seal(spec: CellSpec, positive: bool) -> bd.Solid:
    """FKM (Viton) fluoroelastomer hermetic compression seal in lower lid bore."""
    tx = spec.term_x if positive else -spec.term_x
    outer = cylinder_z(spec.ins_bore_d, spec.seal_h, z_bottom=spec.z_lid_bot, x=tx)
    inner = cylinder_z(spec.term_shaft_d, spec.seal_h + 1.0, z_bottom=spec.z_lid_bot - 0.5, x=tx)
    seal = outer - inner

    seal.label = "terminal_seal_positive" if positive else "terminal_seal_negative"
    seal.material = plastics.rubber()
    seal.material.pbr = seal.material.pbr.override(roughness=0.52)
    seal.color = "#1C7C70"
    return seal
