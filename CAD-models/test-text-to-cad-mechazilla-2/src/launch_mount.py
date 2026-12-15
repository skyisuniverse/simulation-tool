"""Orbital Launch Mount B (OLM-B) — Latest-generation square steel launch mount
spanning Pad B's bidirectional flame trench, with water-cooled deluge deck, 20 hold-down
clamps, armored dual Booster Quick Disconnect (BQD) hood, and cryogenic/deluge manifolds.
"""

import math

import build123d as bd
from cad import model

from lib import dims as D
from lib import materials as M
from lib.truss import polar_xy, radial_angles


def _build_abutment_piers():
    """Two heavy armored steel-clad abutment bridge piers flanking the flame trench."""
    parts = []
    pier_y = D.OLM_TABLE_Y_SIZE  # 18000 mm
    pier_h = D.OLM_PIER_TOP_Z    # 10000 mm

    # West pier (tower side): X in [11000, 14000], sloping buttress on -X down to X=9600
    west_pts = [
        (9600.0, D.GRADE_Z),
        (14000.0, D.GRADE_Z),
        (14000.0, pier_h),
        (11400.0, pier_h),
        (11400.0, 5200.0),
    ]
    # Plane.XZ has local X=+X, local Y=+Z, normal=-Y
    west_face = bd.Plane.XZ * bd.Face(
        bd.Wire.make_polygon([bd.Vector(x, z, 0) for x, z in west_pts], close=True)
    )
    west_pier = bd.Pos(0, -pier_y / 2.0, 0) * bd.extrude(west_face, amount=pier_y, dir=(0, 1, 0))
    west_pier.label = "olm_pier_west"
    M.apply_look(west_pier, M.dark_armor_steel())
    parts.append(west_pier)

    # East pier: X in [29000, 32000], sloping buttress on +X down to X=33400
    east_pts = [
        (29000.0, D.GRADE_Z),
        (33400.0, D.GRADE_Z),
        (31600.0, 5200.0),
        (31600.0, pier_h),
        (29000.0, pier_h),
    ]
    east_face = bd.Plane.XZ * bd.Face(
        bd.Wire.make_polygon([bd.Vector(x, z, 0) for x, z in east_pts], close=True)
    )
    east_pier = bd.Pos(0, -pier_y / 2.0, 0) * bd.extrude(east_face, amount=pier_y, dir=(0, 1, 0))
    east_pier.label = "olm_pier_east"
    M.apply_look(east_pier, M.dark_armor_steel())
    parts.append(east_pier)

    # Heavy vertical exterior blast-stiffener fins along both piers (facing +/-Y flame exits)
    rib_proto = bd.Box(2400.0, 280.0, pier_h - 600.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    M.apply_look(rib_proto, M.tower_steel())
    for side_x, cx in (("west", 12700.0), ("east", 30300.0)):
        for side_y, y_pos in (("port", pier_y / 2.0 + 140.0), ("stbd", -pier_y / 2.0 - 140.0)):
            r = bd.Pos(cx, y_pos, 300.0) * rib_proto
            r.label = f"olm_pier_rib_{side_x}_{side_y}"
            parts.append(r)

    return bd.Compound(children=parts, label="olm_abutment_piers")


def _build_square_launch_table():
    """Chamfered 18 m x 18 m square steel box-girder OLM-B launch deck with central bore."""
    parts = []
    half_x = D.OLM_TABLE_X_SIZE / 2.0
    half_y = D.OLM_TABLE_Y_SIZE / 2.0
    chamfer = 1800.0

    # Octagonal-chamfered square footprint centered at (OLM_CENTER_X, 0)
    pts = [
        (half_x - chamfer, -half_y),
        (half_x, -half_y + chamfer),
        (half_x, half_y - chamfer),
        (half_x - chamfer, half_y),
        (-half_x + chamfer, half_y),
        (-half_x, half_y - chamfer),
        (-half_x, -half_y + chamfer),
        (-half_x + chamfer, -half_y),
    ]
    outer_face = bd.Face(bd.Wire.make_polygon([bd.Vector(x, y, 0) for x, y in pts], close=True))
    deck_solid = bd.Pos(D.OLM_CENTER_X, 0, D.OLM_PIER_TOP_Z) * bd.extrude(
        outer_face, amount=D.OLM_DECK_THICKNESS, dir=(0, 0, 1)
    )
    # Cut central exhaust bore (diameter 9400 mm) cleanly through the deck
    bore_cut = bd.Pos(D.OLM_CENTER_X, 0, D.OLM_PIER_TOP_Z - 100.0) * bd.Cylinder(
        radius=D.OLM_BORE_DIAMETER / 2.0,
        height=D.OLM_DECK_THICKNESS + 200.0,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    deck = deck_solid - bore_cut
    deck.label = "olm_square_deck"
    M.apply_look(deck, M.tower_steel())
    parts.append(deck)

    # Recessed water-cooled exhaust throat liner & shower-head deluge ring inside the bore
    # Sits strictly inside radius [4450, 4680] (20 mm clear of 4700 bore wall) and descends to Z=9250
    liner_outer = bd.Pos(D.OLM_CENTER_X, 0, 9250.0) * bd.Cylinder(
        radius=D.OLM_BORE_DIAMETER / 2.0 - 20.0,
        height=D.OLM_DECK_TOP_Z - 9250.0,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    liner_inner = bd.Pos(D.OLM_CENTER_X, 0, 9150.0) * bd.Cylinder(
        radius=D.STARSHIP_RADIUS - 120.0,
        height=D.OLM_DECK_TOP_Z - 9050.0,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    liner = liner_outer - liner_inner
    liner.label = "olm_water_cooled_throat_liner"
    M.apply_look(liner, M.diverter_plate_steel(), "#626973")
    parts.append(liner)

    # High-pressure perimeter water-deluge ring pipe suspended directly beneath deck around bore
    deluge_ring = bd.Pos(D.OLM_CENTER_X, 0, 9550.0) * bd.Torus(
        major_radius=5450.0, minor_radius=360.0
    )
    deluge_ring.label = "olm_deluge_ring_manifold"
    M.apply_look(deluge_ring, M.deluge_water_pipe())
    parts.append(deluge_ring)

    # Deep outer box-girder skirt beams along +/-Y edges (spanning over the flame trench)
    skirt_proto = bd.Box(
        D.OLM_TABLE_X_SIZE - 2.0 * chamfer - 200.0,
        450.0,
        950.0,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MAX),
    )
    M.apply_look(skirt_proto, M.dark_armor_steel())
    for side, y_pos in (("port", half_y - 250.0), ("stbd", -half_y + 250.0)):
        sk = bd.Pos(D.OLM_CENTER_X, y_pos, D.OLM_PIER_TOP_Z) * skirt_proto
        sk.label = f"olm_trench_girder_skirt_{side}"
        parts.append(sk)

    return bd.Compound(children=parts, label="olm_launch_table")


def _build_hold_down_clamps():
    """20 radial Super Heavy hold-down & launch clamp assemblies around the 9.0 m ring."""
    parts = []

    # Build one canonical armored clamp hood + inward booster support shoe at local origin
    # Local +X points radially INWARD toward rocket centerline; local Z=0 rests on OLM_DECK_TOP_Z
    hood_pts = [
        (-520.0, 0.0),
        (360.0, 0.0),
        (360.0, 420.0),
        (120.0, 980.0),
        (-520.0, 980.0),
    ]
    hood_face = bd.Plane.XZ * bd.Face(
        bd.Wire.make_polygon([bd.Vector(x, z, 0) for x, z in hood_pts], close=True)
    )
    hood = bd.Pos(0, -340.0, 0) * bd.extrude(hood_face, amount=680.0, dir=(0, 1, 0))
    # Protruding inward booster support & hold-down shoe
    shoe = bd.Pos(360.0, 0, 140.0) * bd.Box(
        340.0,
        360.0,
        240.0,
        align=(bd.Align.MIN, bd.Align.CENTER, bd.Align.MIN),
    )
    clamp_proto = hood + shoe
    M.apply_look(clamp_proto, M.dark_armor_steel())

    # Safety-yellow alignment bumper cap on top of each clamp hood
    cap_proto = bd.Pos(-200.0, 0, 980.0) * bd.Box(
        560.0,
        520.0,
        85.0,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    M.apply_look(cap_proto, M.safety_yellow())

    # 20 clamps at 18 deg spacing, starting at 9 deg so angle=180 deg (-X) stays symmetrical for BQD
    for idx, deg in enumerate(radial_angles(D.OLM_CLAMP_COUNT, start_deg=9.0)):
        cx, cy = polar_xy(D.OLM_CENTER_X, D.OLM_CENTER_Y, D.OLM_CLAMP_PITCH_R, deg)
        # Local +X points radially inward -> rotate by deg + 180
        rot_z = deg + 180.0
        cl = bd.Pos(cx, cy, D.OLM_DECK_TOP_Z) * bd.Rot(0, 0, rot_z) * clamp_proto
        cl.label = f"hold_down_clamp_{idx + 1:02d}"
        parts.append(cl)

        cp = bd.Pos(cx, cy, D.OLM_DECK_TOP_Z) * bd.Rot(0, 0, rot_z) * cap_proto
        cp.label = f"hold_down_cap_{idx + 1:02d}"
        parts.append(cp)

    return bd.Compound(children=parts, label="olm_hold_down_clamps")


def _build_booster_qd_hood():
    """Armored dual Booster Quick Disconnect (BQD) blast bunker on the -X side of OLM-B."""
    parts = []
    # Positioned behind clamp ring (X_min of clamps at R=4900+520=5420 -> X=16080)
    # BQD bunker occupies X in [12650, 15800], Y in [-2100, +2100], Z in [12400, 16300]
    bunker_pts = [
        (12650.0, D.OLM_DECK_TOP_Z),
        (15800.0, D.OLM_DECK_TOP_Z),
        (15800.0, D.OLM_DECK_TOP_Z + 3350.0),
        (14650.0, D.OLM_DECK_TOP_Z + 3950.0),
        (12650.0, D.OLM_DECK_TOP_Z + 3950.0),
    ]
    bunker_face = bd.Plane.XZ * bd.Face(
        bd.Wire.make_polygon([bd.Vector(x, z, 0) for x, z in bunker_pts], close=True)
    )
    bunker = bd.Pos(0, -2100.0, 0) * bd.extrude(bunker_face, amount=4200.0, dir=(0, 1, 0))
    # Carve front coupler alcove on +X face
    alcove = bd.Pos(15100.0, 0, D.OLM_DECK_TOP_Z + 550.0) * bd.Box(
        800.0,
        2900.0,
        2350.0,
        align=(bd.Align.MIN, bd.Align.CENTER, bd.Align.MIN),
    )
    bqd_shell = bunker - alcove
    bqd_shell.label = "bqd_armored_bunker"
    M.apply_look(bqd_shell, M.dark_armor_steel())
    parts.append(bqd_shell)

    # Dual cryogenic quick-disconnect coupler plate & LOX / LCH4 nozzles inside alcove
    plate = bd.Pos(15120.0, 0, D.OLM_DECK_TOP_Z + 950.0) * bd.Box(
        220.0,
        2200.0,
        1550.0,
        align=(bd.Align.MIN, bd.Align.CENTER, bd.Align.MIN),
    )
    plate.label = "bqd_coupler_plate"
    M.apply_look(plate, M.machined_rail_steel())
    parts.append(plate)

    for tag, y_off in (("lox", 620.0), ("lch4", -620.0)):
        noz = (
            bd.Pos(15340.0, y_off, D.OLM_DECK_TOP_Z + 1720.0)
            * bd.Rot(0, 90, 0)
            * bd.Cylinder(radius=290.0, height=580.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
        )
        noz.label = f"bqd_nozzle_{tag}"
        M.apply_look(noz, M.cryo_stainless())
        parts.append(noz)

    return bd.Compound(children=parts, label="booster_quick_disconnect")


def _build_olm_supply_piping_and_rails():
    """Cryogenic propellant risers, water deluge feed trunks & safety-yellow perimeter handrails."""
    parts = []

    # Twin cryogenic propellant feed risers (LOX & LCH4) on outer -X face of West Pier
    # Clear of pier face (pier buttress at Z=5200..10000 is X=11400; base at Z=0 is X=9600 -> stand at X=9100..9400)
    for tag, y_off in (("lox", 1200.0), ("lch4", -1200.0)):
        riser = bd.Pos(9150.0, y_off, D.GRADE_Z) * bd.Cylinder(
            radius=280.0,
            height=D.OLM_PIER_TOP_Z + 1200.0,
            align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
        )
        riser.label = f"olm_cryo_riser_{tag}"
        M.apply_look(riser, M.cryo_stainless())
        parts.append(riser)

        # Horizontal crossover header into West Pier / OLM-B box girder
        cross = (
            bd.Pos(9430.0, y_off, D.OLM_PIER_TOP_Z + 900.0)
            * bd.Rot(0, 90, 0)
            * bd.Cylinder(radius=260.0, height=3070.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
        )
        cross.label = f"olm_cryo_crossover_{tag}"
        M.apply_look(cross, M.cryo_stainless())
        parts.append(cross)

    # Twin large high-pressure blue water deluge feed risers on outer +X face of East Pier
    for tag, y_off in (("port", 3400.0), ("stbd", -3400.0)):
        w_riser = bd.Pos(33850.0, y_off, D.GRADE_Z) * bd.Cylinder(
            radius=410.0,
            height=D.OLM_PIER_TOP_Z + 1200.0,
            align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
        )
        w_riser.label = f"olm_deluge_riser_{tag}"
        M.apply_look(w_riser, M.deluge_water_pipe())
        parts.append(w_riser)

        w_cross = (
            bd.Pos(30500.0, y_off, D.OLM_PIER_TOP_Z + 800.0)
            * bd.Rot(0, 90, 0)
            * bd.Cylinder(radius=390.0, height=2940.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
        )
        w_cross.label = f"olm_deluge_crossover_{tag}"
        M.apply_look(w_cross, M.deluge_water_pipe())
        parts.append(w_cross)

    # Safety-yellow perimeter handrails along +/-Y and +X deck edges (clear of BQD on -X)
    half_x = D.OLM_TABLE_X_SIZE / 2.0
    half_y = D.OLM_TABLE_Y_SIZE / 2.0
    rail_len_y = D.OLM_TABLE_X_SIZE - 4000.0
    rail_h = 1150.0
    rail_proto_x = bd.Box(rail_len_y, 70.0, 70.0)
    M.apply_look(rail_proto_x, M.safety_yellow())
    post_proto = bd.Box(70.0, 70.0, rail_h, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    M.apply_look(post_proto, M.safety_yellow())

    for side, y_pos, y_out in (("port", half_y - 240.0, 1.0), ("stbd", -half_y + 240.0, -1.0)):
        top_bar = bd.Pos(D.OLM_CENTER_X, y_pos, D.OLM_DECK_TOP_Z + rail_h + 35.0) * rail_proto_x
        top_bar.label = f"olm_handrail_{side}_top"
        parts.append(top_bar)
        mid_bar = bd.Pos(D.OLM_CENTER_X, y_pos + y_out * 75.0, D.OLM_DECK_TOP_Z + rail_h * 0.52) * rail_proto_x
        mid_bar.label = f"olm_handrail_{side}_mid"
        parts.append(mid_bar)
        for ip in range(7):
            px = D.OLM_CENTER_X - rail_len_y / 2.0 + ip * (rail_len_y / 6.0)
            post = bd.Pos(px, y_pos, D.OLM_DECK_TOP_Z) * post_proto
            post.label = f"olm_handrail_post_{side}_{ip}"
            parts.append(post)

    # +X side handrail
    rail_proto_y = bd.Box(70.0, rail_len_y, 70.0)
    M.apply_look(rail_proto_y, M.safety_yellow())
    x_pos = D.OLM_CENTER_X + half_x - 240.0
    top_east = bd.Pos(x_pos, 0, D.OLM_DECK_TOP_Z + rail_h + 35.0) * rail_proto_y
    top_east.label = "olm_handrail_east_top"
    parts.append(top_east)
    mid_east = bd.Pos(x_pos + 75.0, 0, D.OLM_DECK_TOP_Z + rail_h * 0.52) * rail_proto_y
    mid_east.label = "olm_handrail_east_mid"
    parts.append(mid_east)
    for ip in range(7):
        py = -rail_len_y / 2.0 + ip * (rail_len_y / 6.0)
        post = bd.Pos(x_pos, py, D.OLM_DECK_TOP_Z) * post_proto
        post.label = f"olm_handrail_post_east_{ip}"
        parts.append(post)

    return bd.Compound(children=parts, label="olm_piping_and_rails")


@model
def launch_mount():
    """Latest-generation Orbital Launch Mount B (OLM-B) square steel launch table."""
    piers = _build_abutment_piers()
    table = _build_square_launch_table()
    clamps = _build_hold_down_clamps()
    bqd = _build_booster_qd_hood()
    piping = _build_olm_supply_piping_and_rails()
    return bd.Compound(
        children=[piers, table, clamps, bqd, piping],
        label="launch_mount",
    )


if __name__ == "__main__":
    launch_mount()
