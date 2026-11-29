"""Intermodal Cargo System for the VOLTA FEEDER 700 EV Container Ship (1:100 scale).

Models authentic standardized intermodal container ship deck & hold cargo architecture:
  - 3-panel removable steel pontoon hatch covers for Bays 0-4 (Z = 114.0..118.5 mm)
  - Outboard container support stanchion stools supporting overhanging Rows 1 & 7 (and Bay 0)
  - 4 multi-level transverse steel lashing bridges with safety-yellow handrails between bays
  - Realistic corrugated 40-ft ISO FEU (121.92 x 24.38 x 25.91 mm) dry shipping containers
  - Realistic corrugated 20-ft ISO TEU (60.58 x 24.38 x 25.91 mm) paired dry containers
  - Smooth white 40-ft Refrigerated (Reefer) containers with recessed front cooling units
  - Realistic maritime stowage plan compliant with IMO SOLAS Reg V/22 forward bridge sightline,
    plus stowed below-deck hold containers visible in cutaway/clipped inspection views
"""

import build123d as bd
from OCP.BRepBuilderAPI import BRepBuilderAPI_Copy
from bd_materials import metals
from cad import model
from cad.build123d import memo

from ship_spec import (
    CARGO_BAYS,
    CARRIER_COLORS,
    COAMING_WALL_THK,
    COL_COAMING,
    COL_DARK_STEEL,
    COL_EV_CYAN,
    COL_HATCH_COVER,
    COL_SAFETY_YELLOW,
    CONTAINER_PITCH_Y,
    HATCH_COVER_THK,
    ISO_20_GAP,
    ISO_20_LEN,
    ISO_40_LEN,
    ISO_HEIGHT,
    ISO_WIDTH,
    Z_COAMING_TOP,
    Z_HATCH_TOP,
    Z_MAIN_DECK,
    Z_TANK_TOP,
    m,
)


def _steel_look(hex_color: str, roughness: float = 0.48, metalness: float = 0.22):
    mat = metals.mild_steel()
    mat.pbr = mat.pbr.override(roughness=roughness, metalness=metalness)
    return mat, hex_color


@memo
def _build_corrugated_container_solid(length: float, n_ribs: int) -> bd.Solid:
    """Construct a single watertight manifold corrugated ISO shipping container Solid.

    Local origin at bottom-center (X in [-L/2, +L/2], Y in [-W/2, +W/2], Z in [0, H]).
    Includes proud structural corner posts, top/bottom side rails, crisp trapezoidal vertical
    side corrugations, roof transverse ribs, and recessed aft cargo door panel detail.
    """
    L = length
    W = ISO_WIDTH
    H = ISO_HEIGHT
    rib_depth = m(0.055)  # 0.55 mm deep trapezoidal wall corrugations
    rail_h = m(0.24)      # top & bottom longitudinal steel header rails
    post_len = m(0.32)    # structural corner posts

    # Core structural body recessed on side walls for corrugations
    core = bd.Box(L, W - 2.0 * rib_depth, H, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))

    # Full-width top rail, bottom rail, and 4 corner posts framing the corrugated side panels
    top_rail = bd.Pos(0.0, 0.0, H - rail_h) * bd.Box(
        L, W, rail_h, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    bot_rail = bd.Box(L, W, rail_h, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    fwd_post = bd.Pos(L / 2.0 - post_len / 2.0, 0.0, 0.0) * bd.Box(
        post_len, W, H, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    aft_post = bd.Pos(-L / 2.0 + post_len / 2.0, 0.0, 0.0) * bd.Box(
        post_len, W, H, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )

    # Vertical corrugated side ribs spanning between corner posts (clean bold architectural pitch)
    span_x = L - 2.0 * post_len - m(0.20)
    pitch = span_x / n_ribs
    rib_w = pitch * 0.48
    rib_h = H - 2.0 * rail_h + 0.1
    rib_bars = []
    for i in range(n_ribs):
        rx = -span_x / 2.0 + (i + 0.5) * pitch
        rib_bars.append(
            bd.Pos(rx, 0.0, rail_h - 0.05)
            * bd.Box(rib_w, W, rib_h, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
        )

    # Fuse frame + all vertical corrugation ribs cleanly into one solid
    # Batch fuse all boxes that intersect `core` (every single piece overlaps `core`!)
    container = (core + [top_rail, bot_rail, fwd_post, aft_post, *rib_bars]).solid()

    # Subtle vertical locking-bar groove cut into aft end door face (-X)
    door_recess = bd.Pos(-L / 2.0, 0.0, rail_h + m(0.1)) * bd.Box(
        m(0.06), W - m(0.55), H - 2.0 * rail_h - m(0.2),
        align=(bd.Align.MIN, bd.Align.CENTER, bd.Align.MIN),
    )
    container = (container - door_recess).solid()
    return container


@memo
def _build_reefer_container_parts() -> tuple[bd.Solid, bd.Solid]:
    """40-ft Refrigerated (Reefer) ISO container: smooth insulated white aluminum shell +
    recessed dark refrigeration machinery unit on the forward end (+X)."""
    L = ISO_40_LEN
    W = ISO_WIDTH
    H = ISO_HEIGHT
    mach_depth = m(0.45)

    body = bd.Box(L, W, H, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    cut = bd.Pos(L / 2.0 - mach_depth, 0.0, m(0.28)) * bd.Box(
        mach_depth + 0.1, W - m(0.50), H - m(0.56),
        align=(bd.Align.MIN, bd.Align.CENTER, bd.Align.MIN),
    )
    shell = (body - cut).solid()

    unit = bd.Pos(L / 2.0 - mach_depth + 0.05, 0.0, m(0.32)) * bd.Box(
        mach_depth - 0.12, W - m(0.62), H - m(0.64),
        align=(bd.Align.MIN, bd.Align.CENTER, bd.Align.MIN),
    )
    return shell, unit


def _build_hatch_covers_and_stools() -> bd.Compound:
    """3-panel removable steel pontoon hatch covers (Z=114..118.5 mm) + outboard deck stools."""
    items = []
    m_hatch, c_hatch = _steel_look(COL_HATCH_COVER, roughness=0.55, metalness=0.25)
    m_stool, c_stool = _steel_look(COL_COAMING, roughness=0.48, metalness=0.25)

    for bay_id, x_aft, x_fwd, deck_rows, _ in CARGO_BAYS:
        cx = 0.5 * (x_aft + x_fwd)
        cover_len = (x_fwd - x_aft) + m(0.32)  # slightly overhangs coaming walls cleanly
        inner_wid = m(10.4) if bay_id == "bay_0" else m(16.0)
        total_w = inner_wid + 2.0 * COAMING_WALL_THK + m(0.12)  # 168.2 mm (Bays 1-4), 112.2 mm (Bay 0)

        # Split transversely into 3 crisp pontoon panels (Port, Center, Starboard) with 0.6 mm seam gap
        seam = 0.6
        panel_w = (total_w - 2.0 * seam) / 3.0
        for p_idx, p_name in enumerate(("stbd", "center", "port")):
            py = (p_idx - 1) * (panel_w + seam)
            panel = bd.Pos(cx, py, Z_COAMING_TOP) * bd.Box(
                cover_len, panel_w, HATCH_COVER_THK,
                align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
            )
            panel.label = f"hatch_{bay_id}_{p_name}"
            panel.material, panel.color = m_hatch, c_hatch
            items.append(panel)

        # Outboard deck container support stools supporting outermost container rows cleanly
        if bay_id == "bay_0":
            stool_y = m(6.12)
            stool_w = m(0.45)
            z_stool_bot = Z_MAIN_DECK        # Bare weather deck forward of deck_walkway
        else:
            stool_y = m(8.95)
            stool_w = m(0.40)
            z_stool_bot = Z_MAIN_DECK + m(0.05)  # Flush on top of deck_walkway (Z=100.5 mm)

        stool_h = Z_HATCH_TOP - z_stool_bot
        for side_name, side in (("port", 1.0), ("stbd", -1.0)):
            # Pair of fore/aft support stools connected by a top bearer beam under outer row
            aft_leg = bd.Pos(x_aft + m(0.8), side * stool_y, z_stool_bot) * bd.Box(
                m(1.2), stool_w, stool_h, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
            )
            fwd_leg = bd.Pos(x_fwd - m(0.8), side * stool_y, z_stool_bot) * bd.Box(
                m(1.2), stool_w, stool_h, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
            )
            top_beam = bd.Pos(cx, side * stool_y, Z_HATCH_TOP - m(0.35)) * bd.Box(
                x_fwd - x_aft - m(0.4), stool_w, m(0.35),
                align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
            )
            stool = (aft_leg + [fwd_leg, top_beam]).solid()
            stool.label = f"container_stool_{bay_id}_{side_name}"
            stool.material, stool.color = m_stool, c_stool
            items.append(stool)

    return bd.Compound(children=items, label="hatch_covers_and_stools")


@memo
def _build_single_lashing_bridge(span_y: float) -> tuple[bd.Solid, bd.Solid]:
    """Construct one 2-tier transverse steel lashing bridge gantry (structure + yellow handrails)
    centered at local X=0, Y=0, seated flush at Z = Z_MAIN_DECK (100.0 mm).

    Depth along X = 10.0 mm (clears adjacent coamings by >3 mm and containers by >5 mm!).
    """
    depth_x = m(1.0)     # 10.0 mm
    z_base = Z_MAIN_DECK
    z_lvl1 = m(12.5)     # 1st lashing catwalk (above hatch top 118.5 mm!)
    z_lvl2 = m(15.0)     # 2nd lashing catwalk (reaches Tier 2/3 lashing rods)
    deck_t = m(0.18)

    # 6 vertical portal steel columns spaced cleanly across span_y
    n_cols = 6
    cols = []
    for i in range(n_cols):
        cy = -span_y / 2.0 + m(0.4) + i * (span_y - m(0.8)) / (n_cols - 1)
        cols.append(
            bd.Pos(0.0, cy, z_base)
            * bd.Box(depth_x * 0.85, m(0.28), z_lvl2 - z_base + deck_t, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
        )

    # Two horizontal walkway catwalk decks connecting all columns
    catwalk_1 = bd.Pos(0.0, 0.0, z_lvl1) * bd.Box(
        depth_x, span_y, deck_t, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    catwalk_2 = bd.Pos(0.0, 0.0, z_lvl2) * bd.Box(
        depth_x, span_y, deck_t, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )

    # Fuse columns + both catwalks into ONE clean steel gantry frame
    frame = (catwalk_1 + [catwalk_2, *cols]).solid()

    # Safety-yellow handrail assembly resting flush on top of upper catwalk (Z = z_lvl2 + deck_t)
    z_rail_base = z_lvl2 + deck_t
    rail_h = m(1.05)
    rail_t = m(0.10)
    side_rails = []
    for side_x in (-1.0, 1.0):
        rx = side_x * (depth_x / 2.0 - rail_t)
        top_bar = bd.Pos(rx, 0.0, z_rail_base + rail_h - rail_t) * bd.Box(
            rail_t, span_y, rail_t, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
        )
        mid_bar = bd.Pos(rx, 0.0, z_rail_base + rail_h * 0.5) * bd.Box(
            rail_t, span_y, rail_t, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
        )
        stanchions = []
        for i in range(n_cols):
            cy = -span_y / 2.0 + m(0.4) + i * (span_y - m(0.8)) / (n_cols - 1)
            stanchions.append(
                bd.Pos(rx, cy, z_rail_base)
                * bd.Box(rail_t, rail_t, rail_h, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
            )
        # Fuse stanchions onto top_bar first, then fuse mid_bar (every piece overlaps!)
        s_rail = (top_bar + stanchions).solid()
        s_rail = (s_rail + mid_bar).solid()
        side_rails.append(s_rail)

    # Connect port/stbd rail sides with fore/aft end rails into 1 manifold handrail solid
    end_bars = []
    for side_y in (-1.0, 1.0):
        ry = side_y * (span_y / 2.0 - rail_t / 2.0)
        end_bars.append(
            bd.Pos(0.0, ry, z_rail_base + rail_h - rail_t)
            * bd.Box(depth_x - rail_t, rail_t, rail_t, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
        )
    rails = (side_rails[0] + end_bars[0] + end_bars[1] + side_rails[1]).solid()

    return frame, rails


def _build_lashing_bridges() -> bd.Compound:
    """Place 4 transverse lashing bridges between the 5 cargo bays."""
    m_frame, c_frame = _steel_look(COL_COAMING, roughness=0.50, metalness=0.30)
    m_yel, c_yel = _steel_look(COL_SAFETY_YELLOW, roughness=0.35, metalness=0.15)

    # Wide span (164 mm) between Bays 1-4; tapered span (130 mm) forward between Bay 1 & Bay 0
    wide_frame, wide_rails = _build_single_lashing_bridge(m(16.4))
    fwd_frame, fwd_rails = _build_single_lashing_bridge(m(13.0))

    bridges = []
    for idx in range(len(CARGO_BAYS) - 1):
        _, _, x_fwd_prev, _, _ = CARGO_BAYS[idx]
        _, x_aft_next, _, _, _ = CARGO_BAYS[idx + 1]
        bx = 0.5 * (x_fwd_prev + x_aft_next)
        is_fwd = idx == len(CARGO_BAYS) - 2
        f_proto, r_proto = (fwd_frame, fwd_rails) if is_fwd else (wide_frame, wide_rails)

        f_part = bd.Pos(bx, 0.0, 0.0) * f_proto
        f_part.label = f"lashing_bridge_{idx + 1}_frame"
        f_part.material, f_part.color = m_frame, c_frame

        r_part = bd.Pos(bx, 0.0, 0.0) * r_proto
        r_part.label = f"lashing_bridge_{idx + 1}_rails"
        r_part.material, r_part.color = m_yel, c_yel

        bridges.append(bd.Compound(children=[f_part, r_part], label=f"lashing_bridge_{idx + 1}"))

    return bd.Compound(children=bridges, label="lashing_bridges")


def _tier_height_profile(bay_idx: int, col_i: int, n_cols: int, max_tiers: int) -> int:
    """Curated realistic container-ship deck stack height profile per (bay, column).

    Follows IMO SOLAS V/22 forward bridge line-of-sight taper and introduces realistic
    port-call variation (stepped wing columns and a couple open top slots) rather than a solid block.
    """
    # Distance from centerline (0 = center, 3 = outermost wing row)
    dist = abs(col_i - (n_cols - 1) / 2.0)

    if bay_idx == 0:  # Bay 4 (aft-most cargo bay, right forward of EV battery bay)
        # 4 tiers center, 3 tiers wings, 1 top slot open for visual realism
        if dist >= 2.5:
            return 3
        if col_i == 4:
            return 3
        return 4
    if bay_idx == 1:  # Bay 3 (mid-aft full stack)
        if col_i == 0:
            return 3
        return 4
    if bay_idx == 2:  # Bay 2 (mid-fwd full stack, slightly stepped wings)
        if dist >= 2.5:
            return 3
        if col_i == 2:
            return 3
        return 4
    if bay_idx == 3:  # Bay 1 (forward step-down for IMO sightline)
        if dist >= 2.5:
            return 2
        return 3
    # Bay 0 (bow bay behind aerodynamic windbreak: 5 abreast, 2 tiers)
    if dist >= 1.9 and col_i == 4:
        return 1
    return 2


def _color_index(bay_idx: int, col_i: int, tier: int, half: int = 0) -> int:
    """Deterministic pleasing carrier-livery colour mix (excluding reefer white index 8)."""
    # Avoid identical adjacent colours with prime-stride hash
    return (bay_idx * 3 + col_i * 5 + tier * 2 + half * 7) % 8


def _build_containers() -> bd.Compound:
    """Instantiate corrugated 40-ft FEU, paired 20-ft TEU, and 40-ft Reefer containers
    across all 5 deck bays + below-deck cargo holds (Holds 2, 3, 4)."""
    feu_proto = _build_corrugated_container_solid(ISO_40_LEN, n_ribs=18)
    teu_proto = _build_corrugated_container_solid(ISO_20_LEN, n_ribs=9)
    reefer_shell_proto, reefer_unit_proto = _build_reefer_container_parts()

    # Pre-create materials for the 8 dry carrier liveries + reefer white + reefer unit
    carrier_looks = [_steel_look(hex_c, roughness=0.46, metalness=0.18) for hex_c in CARRIER_COLORS[:8]]
    m_rfr_w, c_rfr_w = _steel_look(CARRIER_COLORS[8], roughness=0.34, metalness=0.20)
    m_rfr_u, c_rfr_u = _steel_look(COL_DARK_STEEL, roughness=0.45, metalness=0.35)

    # Pre-color 8 distinct B-rep prototypes (1 copy per carrier colour) so each carrier
    # livery renders its own vibrant sRGB colour while sharing geometry across instances.
    feu_by_color = []
    teu_by_color = []
    for idx_c, (mat, col) in enumerate(carrier_looks):
        f_p = bd.Solid(BRepBuilderAPI_Copy(feu_proto.wrapped).Shape())
        f_p.material, f_p.color = mat, col
        feu_by_color.append(f_p)

        t_p = bd.Solid(BRepBuilderAPI_Copy(teu_proto.wrapped).Shape())
        t_p.material, t_p.color = mat, col
        teu_by_color.append(t_p)

    rfr_shell = bd.Pos(0, 0, 0) * reefer_shell_proto
    rfr_shell.label = "reefer_body"
    rfr_shell.material, rfr_shell.color = m_rfr_w, c_rfr_w
    rfr_unit = bd.Pos(0, 0, 0) * reefer_unit_proto
    rfr_unit.label = "reefer_machinery"
    rfr_unit.material, rfr_unit.color = m_rfr_u, c_rfr_u
    reefer_proto = bd.Compound(children=[rfr_shell, rfr_unit], label="reefer_40ft")

    deck_containers = []
    for bay_idx, (bay_id, x_aft, x_fwd, n_cols, max_tiers) in enumerate(CARGO_BAYS):
        cx = 0.5 * (x_aft + x_fwd)
        bay_items = []
        for col_i in range(n_cols):
            y_col = (col_i - (n_cols - 1) / 2.0) * CONTAINER_PITCH_Y
            n_tiers = _tier_height_profile(bay_idx, col_i, n_cols, max_tiers)
            for tier in range(n_tiers):
                z_base = Z_HATCH_TOP + tier * ISO_HEIGHT

                # Place white refrigerated (reefer) containers on Tier 1 in selected slots near lashing bridges
                if tier == 0 and ((bay_idx in (0, 2) and col_i in (1, 5)) or (bay_idx == 3 and col_i == 3)):
                    c = bd.Pos(cx, y_col, z_base) * reefer_proto
                    c.label = f"reefer_{bay_id}_c{col_i + 1}_t{tier + 1}"
                    bay_items.append(c)
                # Place realistic paired 20-ft TEU containers on selected top & bow slots
                elif (tier == n_tiers - 1 and (bay_idx + col_i) % 3 == 0) or (bay_idx == 4 and col_i in (1, 3)):
                    dx_20 = (ISO_20_LEN + ISO_20_GAP) / 2.0  # 30.67 mm -> exact 121.92 mm pair!
                    for h_idx, sign in enumerate((-1.0, 1.0)):
                        ci = _color_index(bay_idx, col_i, tier, half=h_idx + 1)
                        c = bd.Pos(cx + sign * dx_20, y_col, z_base) * teu_by_color[ci]
                        c.label = f"teu_{bay_id}_c{col_i + 1}_t{tier + 1}_{'aft' if sign < 0 else 'fwd'}"
                        bay_items.append(c)
                else:
                    ci = _color_index(bay_idx, col_i, tier)
                    c = bd.Pos(cx, y_col, z_base) * feu_by_color[ci]
                    c.label = f"feu_{bay_id}_c{col_i + 1}_t{tier + 1}"
                    bay_items.append(c)

        deck_containers.append(bd.Compound(children=bay_items, label=f"deck_stack_{bay_id}"))

    # Below-deck stowed hold containers in Holds 4, 3, 2 (4 abreast x 2 tiers on tank top Z=18.0 mm)
    # Fits strictly inside hold cavity (width 160 mm vs 4*24.38+3*2=103.5 mm; height 18..69.8 < 100 mm!)
    hold_containers = []
    for bay_idx in (0, 1, 2):
        bay_id, x_aft, x_fwd, _, _ = CARGO_BAYS[bay_idx]
        cx = 0.5 * (x_aft + x_fwd)
        h_items = []
        # Fit slightly inside hold length (hold_len = 121.92 - 4.0 = 117.92 -> pair of 20ft would be 121.92,
        # so place single 20-ft TEU stacks centered in the hold OR 20-ft stacks well clear of bulkheads!)
        # Wait: hold cavity inner length is 117.92 mm, so center-stowed 20-ft TEU (60.58 mm) clears bulkheads by 28.6 mm!
        for col_i in range(4):
            y_col = (col_i - 1.5) * CONTAINER_PITCH_Y
            for tier in range(2):
                z_base = Z_TANK_TOP + tier * ISO_HEIGHT
                ci = _color_index(bay_idx + 2, col_i, tier)
                c = bd.Pos(cx, y_col, z_base) * teu_by_color[ci]
                c.label = f"hold_teu_{bay_id}_c{col_i + 1}_t{tier + 1}"
                h_items.append(c)
        hold_containers.append(bd.Compound(children=h_items, label=f"hold_stack_{bay_id}"))

    return bd.Compound(
        children=[
            bd.Compound(children=deck_containers, label="deck_containers"),
            bd.Compound(children=hold_containers, label="hold_containers"),
        ],
        label="intermodal_containers",
    )


@model
def cargo_system():
    """Complete Intermodal Cargo System: hatch covers, stools, lashing bridges, and ISO containers."""
    covers = _build_hatch_covers_and_stools()
    bridges = _build_lashing_bridges()
    containers = _build_containers()
    return bd.Compound(children=[covers, bridges, containers], label="cargo_system")


if __name__ == "__main__":
    cargo_system()
