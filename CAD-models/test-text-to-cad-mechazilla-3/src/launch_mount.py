"""Latest-Generation Orbital Launch Mount B (OLM-B — Pad B).

Features the Pad B square water-cooled steel launch deck perched over the bidirectional
flame trench on 4 armored corner legs, 20 hold-down & Raptor spin-start clamps,
blast-protected Booster Quick Disconnect (BQD) housing, and deluge ring manifolds.
"""

import math
import build123d as bd
from cad import model

import spec as S


def _build_launch_table():
    """Square chamfered heavy steel launch deck with 9.2 m circular Raptor exhaust bore."""
    parts = []
    h = S.OLM_TABLE_Z_TOP - S.OLM_TABLE_Z_BOT  # 4000 mm
    s = S.OLM_TABLE_HALF                        # 9600 mm
    c = S.OLM_TABLE_CHAMFER                     # 2400 mm

    # Octagonal-chamfered square deck outline
    pts = [
        (-s + c, -s), (s - c, -s),
        (s, -s + c), (s, s - c),
        (s - c, s), (-s + c, s),
        (-s, s - c), (-s, -s + c),
    ]
    outer_face = bd.Face(bd.Wire.make_polygon([bd.Vector(p[0], p[1], 0.0) for p in pts], close=True))
    deck_solid = bd.extrude(outer_face, amount=h)

    # Subtract central circular Raptor exhaust aperture + tapered lower blast flare
    bore = bd.Cylinder(
        S.OLM_BORE_R, h + 100.0,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    deck_solid = deck_solid - bd.Pos(0.0, 0.0, -50.0) * bore
    deck_solid = bd.Pos(S.OLM_X, S.OLM_Y, S.OLM_TABLE_Z_BOT) * deck_solid
    parts.append(S.apply_look(deck_solid, "olm_square_launch_table", S.mat_gunmetal_steel))

    # Inner water-cooled stainless steel exhaust throat collar liner (inside R=4600, R_inner=4400)
    liner_outer = bd.Cylinder(
        S.OLM_BORE_R - 10.0, h - 200.0,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    liner_inner = bd.Cylinder(
        S.OLM_BORE_R - 220.0, h,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    liner = bd.Pos(S.OLM_X, S.OLM_Y, S.OLM_TABLE_Z_BOT + 100.0) * (liner_outer - bd.Pos(0, 0, -100) * liner_inner)
    parts.append(S.apply_look(liner, "olm_exhaust_blast_collar", S.mat_charred_steel))

    # Perimeter structural stiffener skirt ribs on the 4 flat deck sides
    rib_span = 2.0 * (s - c) - 800.0
    for angle_deg, name in ((0, "far"), (90, "port"), (180, "tower"), (270, "stbd")):
        rad = math.radians(angle_deg)
        # Top & bottom flange bands on the outer wall
        for z_off, band in ((300.0, "bot"), (h - 600.0, "top")):
            flange = (
                bd.Pos(S.OLM_X, S.OLM_Y, S.OLM_TABLE_Z_BOT + z_off)
                * bd.Rot(0.0, 0.0, angle_deg)
                * bd.Pos(s, 0.0, 0.0)
                * bd.Box(320.0, rib_span, 300.0, align=(bd.Align.MIN, bd.Align.CENTER, bd.Align.MIN))
            )
            parts.append(S.apply_look(flange, f"olm_deck_flange_{name}_{band}", S.mat_dark_steel))

    # Deck top stainless wear ring where Super Heavy aft skirt & clamps interface
    ring_o = bd.Cylinder(5850.0, 260.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    ring_i = bd.Cylinder(4520.0, 400.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    wear_ring = bd.Pos(S.OLM_X, S.OLM_Y, S.OLM_TABLE_Z_TOP) * (ring_o - bd.Pos(0, 0, -70) * ring_i)
    parts.append(S.apply_look(wear_ring, "olm_booster_interface_ring", S.mat_machined_steel))

    return bd.Compound(children=parts, label="olm_table")


def _build_olm_legs():
    """4 armored steel bridge piers transferring OLM-B loads onto the concrete trench walls."""
    parts = []
    leg_h = S.OLM_TABLE_Z_BOT - S.TRENCH_PIER_Z_TOP  # 5500 mm
    # Pier tops sit on X_local = +-(TRENCH_HALF_W_X + 2100) = +-9300 mm -> X_world = 13700, 32300
    # Wait: deck half-width is 9600 mm with 2400 mm chamfer; place leg tops squarely under flat perimeter
    # At X_local = +-8400, deck spans Y in [-8400, +8400] (since |x|+|y| <= 16800).
    # Concrete trench wall spans X_local in [7200, 11400] (width 4200 mm).
    # So leg X_local center = +-8400 mm (width 2200 mm -> spans [7300, 9500], 100% on concrete pier AND under deck!).
    leg_x_off = 8400.0
    leg_y_off = 6400.0
    foot_h = 450.0
    col_h = leg_h - foot_h

    for sx, nx in ((-1, "tower"), (1, "far")):
        for sy, ny in ((-1, "stbd"), (1, "port")):
            lx = S.OLM_X + sx * leg_x_off
            ly = S.OLM_Y + sy * leg_y_off

            # Heavy bolted concrete anchor footpad at pier interface
            foot = bd.Pos(lx, ly, S.TRENCH_PIER_Z_TOP) * bd.Box(
                2800.0, 3600.0, foot_h,
                align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
            )
            parts.append(S.apply_look(foot, f"olm_leg_foot_{nx}_{ny}", S.mat_dark_steel))

            # Main armored box-column leg resting flush on top of footpad
            col = bd.Pos(lx, ly, S.TRENCH_PIER_Z_TOP + foot_h) * bd.Box(
                2200.0, 3000.0, col_h,
                align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
            )
            parts.append(S.apply_look(col, f"olm_leg_{nx}_{ny}", S.mat_gunmetal_steel))

            # Outer sloped blast-deflector armor buttress flush against outer +/-Y face of leg
            butt = bd.Pos(lx, ly + sy * 2050.0, S.TRENCH_PIER_Z_TOP + foot_h) * bd.Box(
                1800.0, 1100.0, col_h - 500.0,
                align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
            )
            parts.append(S.apply_look(butt, f"olm_leg_buttress_{nx}_{ny}", S.mat_dark_steel))

        # Horizontal tie-beam girder linking Port and Starboard legs on each concrete pier
        tie = bd.Pos(S.OLM_X + sx * leg_x_off, S.OLM_Y, S.TRENCH_PIER_Z_TOP + 1600.0) * bd.Box(
            1800.0, 2.0 * leg_y_off - 3000.0, 1600.0,
            align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
        )
        parts.append(S.apply_look(tie, f"olm_pier_tie_girder_{nx}", S.mat_dark_steel))

    return bd.Compound(children=parts, label="olm_support_legs")


def _build_hold_down_clamps():
    """20 armored Super Heavy hold-down & Raptor spin-start quick-disconnect clamp hoods."""
    parts = []
    z_base = S.OLM_TABLE_Z_TOP + 260.0  # Rests cleanly on top of wear ring (21760 mm)

    # Build one armored trapezoidal clamp hood centered at local origin, then place 20 around circle
    hood_pts = [
        (0.0, 0.0),
        (1450.0, 0.0),
        (1450.0, 1150.0),
        (260.0, 1450.0),
        (0.0, 1100.0),
    ]
    hood_face = bd.Plane.XZ * bd.Face(bd.Wire.make_polygon([bd.Vector(p[0], p[1], 0.0) for p in hood_pts], close=True))
    hood_proto = bd.Pos(0.0, -340.0, 0.0) * bd.extrude(hood_face, amount=680.0, dir=(0, 1, 0))
    # Retractable inner hold-down arm tip (stainless pin lug facing booster)
    lug_proto = bd.Pos(-180.0, 0.0, 750.0) * bd.Box(
        180.0, 320.0, 280.0,
        align=(bd.Align.MIN, bd.Align.CENTER, bd.Align.MIN),
    )

    # Skip angle 180 deg slot if occupied by BQD bunker? Wait: 20 clamps at 9, 27, 45, ... deg
    # Putting clamps at odd multiples of 9 deg avoids 180 deg dead-center where BQD sits!
    for i in range(S.OLM_CLAMP_COUNT):
        ang = 9.0 + i * (360.0 / S.OLM_CLAMP_COUNT)
        loc = (
            bd.Pos(S.OLM_X, S.OLM_Y, z_base)
            * bd.Rot(0.0, 0.0, ang)
            * bd.Pos(4720.0, 0.0, 0.0)
        )
        h_inst = loc * hood_proto
        l_inst = loc * lug_proto
        parts.append(S.apply_look(h_inst, f"hold_down_hood_{i + 1:02d}", S.mat_gunmetal_steel))
        parts.append(S.apply_look(l_inst, f"hold_down_lug_{i + 1:02d}", S.mat_machined_steel))

    return bd.Compound(children=parts, label="hold_down_clamps")


def _build_bqd_enclosure():
    """Armored Booster Quick Disconnect (BQD) blast hood & cryo umbilical housing on -X deck edge."""
    parts = []
    z_deck = S.OLM_TABLE_Z_TOP  # 21500 mm
    # Placed on tower-facing (-X) edge of OLM deck, cleanly outside the clamp ring (R_outer ~ 6170 -> X_local < -6300)
    bqd_x_front = S.OLM_X - 6350.0   # 16650 mm (faces booster)
    bqd_x_back = S.OLM_X - 9450.0    # 13550 mm (near tower-side edge of OLM table)
    bqd_len_x = bqd_x_front - bqd_x_back  # 3100 mm
    bqd_w_y = 3200.0
    bqd_h = 4400.0

    # Sloped armored hood profile in XZ
    pts = [
        (bqd_x_back, z_deck),
        (bqd_x_front, z_deck),
        (bqd_x_front, z_deck + bqd_h),
        (bqd_x_back + 600.0, z_deck + bqd_h),
        (bqd_x_back, z_deck + bqd_h - 900.0),
    ]
    face = bd.Plane.XZ * bd.Face(bd.Wire.make_polygon([bd.Vector(p[0], p[1], 0.0) for p in pts], close=True))
    hood = bd.Pos(0.0, -bqd_w_y / 2.0, 0.0) * bd.extrude(face, amount=bqd_w_y, dir=(0, 1, 0))
    parts.append(S.apply_look(hood, "bqd_armored_hood", S.mat_dark_steel))

    # Twin rapid-closing armored blast doors on the booster-facing (+X) front of the BQD hood
    for sy, ny in ((-1, "stbd"), (1, "port")):
        door = bd.Pos(bqd_x_front + 10.0, sy * 620.0, z_deck + 900.0) * bd.Box(
            180.0, 1180.0, 2700.0,
            align=(bd.Align.MIN, bd.Align.CENTER, bd.Align.MIN),
        )
        parts.append(S.apply_look(door, f"bqd_blast_door_{ny}", S.mat_charred_steel))

    # Two cryogenic LOX / CH4 main feed pipes feeding from tower side (-X) into rear of BQD hood
    riser_x = S.OLM_X - 10450.0  # Cleanly outboard of deck flange (-9920 mm)
    riser_r = 380.0
    riser_top_z = S.OLM_TABLE_Z_TOP + 1200.0
    for sy, ny in ((-1, "ch4"), (1, "lox")):
        # Vertical cryo riser rising along outer tower-side pier edge up above deck level
        riser = bd.Pos(riser_x, sy * 1000.0, S.TRENCH_PIER_Z_TOP) * bd.Cylinder(
            riser_r, riser_top_z - S.TRENCH_PIER_Z_TOP,
            align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
        )
        parts.append(S.apply_look(riser, f"bqd_cryo_riser_{ny}", S.mat_cryo_white))

        # Horizontal feed stub entering back of BQD hood cleanly above deck surface
        stub_len = bqd_x_back - (riser_x + riser_r)
        stub = (
            bd.Pos(riser_x + riser_r, sy * 1000.0, riser_top_z - riser_r)
            * bd.Rot(0.0, 90.0, 0.0)
            * bd.Cylinder(340.0, stub_len, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
        )
        parts.append(S.apply_look(stub, f"bqd_cryo_feed_{ny}", S.mat_cryo_white))

    # Deck perimeter deluge water manifold pipes on +/-Y sides with mounting hangers
    for sy, ny in ((-1, "stbd"), (1, "port")):
        y_pipe = sy * (S.OLM_TABLE_HALF + 700.0)
        z_pipe = S.OLM_TABLE_Z_BOT + 1400.0
        deluge_pipe = (
            bd.Pos(S.OLM_X, y_pipe, z_pipe)
            * bd.Rot(0.0, 90.0, 0.0)
            * bd.Cylinder(360.0, 12800.0)
        )
        parts.append(S.apply_look(deluge_pipe, f"olm_deluge_manifold_{ny}", S.mat_cryo_white))
        # Twin support brackets connecting deluge manifold cleanly to table side wall
        for bx, bn in ((-4200.0, "a"), (4200.0, "b")):
            y_br = sy * (S.OLM_TABLE_HALF + 170.0)
            br = bd.Pos(S.OLM_X + bx, y_br, z_pipe) * bd.Box(
                280.0, 340.0, 420.0,
                align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.CENTER),
            )
            parts.append(S.apply_look(br, f"olm_deluge_bracket_{ny}_{bn}", S.mat_dark_steel))

    return bd.Compound(children=parts, label="bqd_and_deluge")


@model
def launch_mount():
    """Latest-generation Pad B Orbital Launch Mount (OLM-B) assembly."""
    children = [
        _build_launch_table(),
        _build_olm_legs(),
        _build_hold_down_clamps(),
        _build_bqd_enclosure(),
    ]
    asm = bd.Compound(children=children, label="launch_mount")
    bb = asm.bounding_box()
    assert abs(bb.min.Z - S.TRENCH_PIER_Z_TOP) < 1.0, f"Expected OLM feet on pier Z={S.TRENCH_PIER_Z_TOP}, got {bb.min.Z}"
    return asm


if __name__ == "__main__":
    launch_mount()
