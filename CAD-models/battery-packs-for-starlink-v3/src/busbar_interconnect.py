"""28S8P top-side busbar interconnect, G10 insulating carrier, and sense flex strips.

Non-crossing aerospace HV architecture:
- Dual 1.8 mm G10/FR4 insulating plates with 224 x Ø15 mm clear cell vent windows
- 12 x PEEK insulating spacer posts seating G10 plates onto Al cell carriers
- 26 inter-row collector busbars + continuous -X U-turn midpoint bridge (S14+->S15-)
- Pack B- feed at Z=79.8..81.8 passing OVER Pack B+ raceway at Z=72.0..74.0 (5.8 mm air gap!)
- Dual amber Kapton cell-sense flex strips passing cleanly through PEEK bulkhead grommets
"""

import build123d as bd
from bd_materials import metals, plastics
from cad import model
from cad.build123d import materials

from lib.spec import (
    BAY_A_Y_MID,
    BAY_A_Y_MIN,
    BAY_B_Y_MID,
    BAY_B_Y_MIN,
    BULKHEAD_X_MAX,
    BULKHEAD_X_MIN,
    BUSBAR_T,
    BUSBAR_W,
    CARRIER_L,
    CARRIER_W,
    CARRIER_X_MAX,
    CARRIER_X_MID,
    CARRIER_X_MIN,
    CELL_PITCH,
    COLS_PER_BAY,
    G10_T,
    G10_Z_BOT,
    G10_Z_TOP,
    ROWS_PER_BAY,
    SPINE_W,
    Z_CARRIER_TOP,
)


def _make_g10_plate(y_mid, label):
    vent_locs = [
        (
            CARRIER_X_MIN + CELL_PITCH / 2.0 + r * CELL_PITCH,
            y_mid - CARRIER_W / 2.0 + CELL_PITCH / 2.0 + c * CELL_PITCH,
        )
        for r in range(ROWS_PER_BAY)
        for c in range(COLS_PER_BAY)
    ]
    with bd.BuildPart() as bp:
        with bd.BuildSketch(bd.Plane.XY.offset(G10_Z_BOT)):
            with bd.Locations((CARRIER_X_MID, y_mid)):
                bd.RectangleRounded(CARRIER_L, CARRIER_W, 3.0)
            with bd.Locations(*vent_locs):
                bd.Circle(7.5, mode=bd.Mode.SUBTRACT)
        bd.extrude(amount=G10_T)
    part = bp.part
    part.label = label
    part.material = plastics.fr4()
    part.color = "#8c9a68"
    return part


def _make_busbar_assembly():
    children = []

    # 1. Dual G10 insulating carrier plates (Z = 78.0..79.8 mm)
    children.append(_make_g10_plate(BAY_A_Y_MID, "g10_carrier_bay_a"))
    children.append(_make_g10_plate(BAY_B_Y_MID, "g10_carrier_bay_b"))

    # 2. 12 x PEEK insulating spacer posts (Z = 73.5..78.0 mm) seated on solid tie-column locations
    post_h = G10_Z_BOT - Z_CARRIER_TOP  # 4.5 mm
    post_proto = bd.Cylinder(3.5, post_h, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    post_proto.material = plastics.peek()
    post_proto.color = "#c8a97e"
    post_idx = 0
    for bay_y_min in (BAY_A_Y_MIN, BAY_B_Y_MIN):
        for r_gap in (1, 7, 13):
            for c_gap in (1, 7):
                post_idx += 1
                px = CARRIER_X_MIN + r_gap * CELL_PITCH
                py = bay_y_min + c_gap * CELL_PITCH
                p = bd.Pos(px, py, Z_CARRIER_TOP) * post_proto
                p.label = f"peek_spacer_{post_idx:02d}"
                children.append(p)

    # 3. PEEK insulating saddle in center spine notch (-X midpoint busbar support)
    saddle = bd.Pos(-223.0, 0.0, 73.0) * bd.Box(
        14.0, SPINE_W, G10_Z_TOP - 73.0,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    saddle.label = "peek_midpoint_saddle"
    saddle.material = plastics.peek()
    saddle.color = "#c8a97e"
    children.append(saddle)

    cu_mat = metals.copper()
    cu_mat.pbr = cu_mat.pbr.override(roughness=0.22)
    ni_cu_mat = materials.bare_copper(oxidized=False)

    # 4. 13 inter-row collector busbar rails per bay (Z = 79.8..81.8 mm)
    rail_len = CARRIER_W - 6.0  # 186.0 mm along Y
    rail_proto = bd.Box(
        BUSBAR_W, rail_len, BUSBAR_T,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    rail_proto.material = ni_cu_mat

    for bay_name, y_mid in (("bay_a", BAY_A_Y_MID), ("bay_b", BAY_B_Y_MID)):
        for r in range(ROWS_PER_BAY - 1):
            bx = CARRIER_X_MIN + (r + 1) * CELL_PITCH
            bar = bd.Pos(bx, y_mid, G10_Z_TOP) * rail_proto
            bar.label = f"busbar_{bay_name}_r{r + 1:02d}"
            children.append(bar)

    # 5. Continuous -X U-turn midpoint busbar (S14+ -> S15-) spanning Bay A to Bay B
    midpoint_bar = bd.Pos(CARRIER_X_MIN + 2.0, 0.0, G10_Z_TOP) * bd.Box(
        4.0, 2 * (BAY_B_Y_MID + rail_len / 2.0), BUSBAR_T,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    midpoint_bar.label = "busbar_midpoint_s14_s15"
    midpoint_bar.material = cu_mat
    children.append(midpoint_bar)

    # 6. Pack B- collector & bulkhead feed into HV Bay (stays at Z = 79.8..81.8 mm)
    with bd.BuildPart() as bneg_bp:
        with bd.BuildSketch(bd.Plane.XY.offset(G10_Z_TOP)):
            with bd.Locations((CARRIER_X_MAX - 2.0, BAY_A_Y_MID)):
                bd.Rectangle(4.0, rail_len)
            with bd.Locations((120.5, BAY_A_Y_MID)):
                bd.Rectangle(33.0, 14.0)  # X = 104..137 at Y = -103, Z = 79.8..81.8
        bd.extrude(amount=BUSBAR_T)
    bneg_bar = bneg_bp.part
    bneg_bar.label = "busbar_pack_b_neg"
    bneg_bar.material = cu_mat
    children.append(bneg_bar)

    # 7. Pack B+ collector, bulkhead feed, step-down into lower bulkhead raceway (Z = 72..74)
    # Passes 5.8 mm UNDERNEATH B- (Z = 79.8) and sense flexes (Z = 81.8) -> ZERO crossing!
    race_z = 72.0
    with bd.BuildPart() as bpos_bp:
        # Bay B collector + bulkhead tongue at Z = 79.8..81.8 (stops at X = 123)
        with bd.BuildSketch(bd.Plane.XY.offset(G10_Z_TOP)):
            with bd.Locations((CARRIER_X_MAX - 2.0, BAY_B_Y_MID)):
                bd.Rectangle(4.0, rail_len)
            with bd.Locations((113.5, BAY_B_Y_MID)):
                bd.Rectangle(19.0, 14.0)
        bd.extrude(amount=BUSBAR_T)
        # Vertical step-down post at (X = 120.5, Y = +103, Z = 72.0..79.8)
        with bd.BuildSketch(bd.Plane.XY.offset(race_z)):
            with bd.Locations((120.5, BAY_B_Y_MID)):
                bd.Rectangle(5.0, 14.0)
        bd.extrude(amount=G10_Z_TOP - race_z)
        # Lower insulated bulkhead raceway running Y = +103 down to Main Fuse at Y = -160 (Z = 72..74)
        with bd.BuildSketch(bd.Plane.XY.offset(race_z)):
            with bd.Locations((120.5, -28.5)):
                bd.Rectangle(5.0, 277.0)
            with bd.Locations((126.5, -160.0)):
                bd.Rectangle(17.0, 12.0)  # Terminates at X = 135, Y = -160, Z = 72..74
        bd.extrude(amount=BUSBAR_T)
    bpos_bar = bpos_bp.part
    bpos_bar.label = "busbar_pack_b_pos"
    bpos_bar.material = cu_mat
    children.append(bpos_bar)

    # 8. Four PEEK insulating bulkhead pass-through grommets (slots aligned to busbar & flex Z)
    flex_z = G10_Z_TOP + BUSBAR_T  # 81.8 mm
    grommet_specs = [
        ("grommet_b_neg", -103.0, 77.0, 20.0, 12.0, 15.0, 3.0, G10_Z_TOP + BUSBAR_T / 2.0),
        ("grommet_b_pos", 103.0, 77.0, 20.0, 12.0, 15.0, 3.0, G10_Z_TOP + BUSBAR_T / 2.0),
        ("grommet_sense_a", -28.0, 79.0, 14.0, 8.0, 8.5, 1.8, flex_z + 0.25),
        ("grommet_sense_b", 28.0, 79.0, 14.0, 8.0, 8.5, 1.8, flex_z + 0.25),
    ]
    bk_t = BULKHEAD_X_MAX - BULKHEAD_X_MIN
    for gname, gy, gz, gw, gh, slot_w, slot_h, slot_z in grommet_specs:
        g_plane = bd.Plane(
            origin=(BULKHEAD_X_MIN, gy, gz),
            x_dir=(0.0, 1.0, 0.0),
            z_dir=(1.0, 0.0, 0.0),
        )
        with bd.BuildPart() as gbp:
            with bd.BuildSketch(g_plane):
                bd.RectangleRounded(gw, gh, 1.8)
                with bd.Locations((0.0, slot_z - gz)):
                    bd.Rectangle(slot_w, slot_h, mode=bd.Mode.SUBTRACT)
            bd.extrude(amount=bk_t)
        gpart = gbp.part
        gpart.label = gname
        gpart.material = plastics.peek()
        gpart.color = "#d4a359"
        children.append(gpart)

    # 9. Dual amber Kapton polyimide cell-voltage sense flex-PCB strips (Z = 81.8..82.3 mm)
    for fname, fy in (("sense_flex_bay_a", -28.0), ("sense_flex_bay_b", 28.0)):
        flex = bd.Pos((CARRIER_X_MIN + 124.0) / 2.0, fy, flex_z) * bd.Box(
            124.0 - CARRIER_X_MIN, 7.0, 0.5,
            align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
        )
        flex.label = fname
        flex.material = plastics.pc()
        flex.color = "#d97706"
        children.append(flex)

    return bd.Compound(children=children, label="busbar_interconnect")


@model
def busbar_interconnect():
    return _make_busbar_assembly()


if __name__ == "__main__":
    busbar_interconnect()
