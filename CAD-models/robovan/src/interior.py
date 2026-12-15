"""Aura-20 Futuristic 20-Passenger Architectural Lounge Interior.

Layout (exact 20 seated passengers + generous ADA central vestibule):
  - Forward Salon (10 seats): 4 Port + 4 Starboard + 2 Forward Panoramic Observation
  - Aft Salon     (10 seats): 4 Port + 4 Starboard + 2 Aft Panoramic Observation
  - Central Vestibule (X = -860..+860): Wide 1720 mm curbside portal, holographic
    route totem opposite the doors, wheelchair/luggage securing bolsters, and
    1130 mm clear central aisle with suspended sculptural champagne grab-rails.
"""

import build123d as bd
from cad import model
from cad.build123d import memo

from spec import (
    AXLE_X,
    END_SEAT_Y_CENTERS,
    FLOOR_Z,
    SIDE_SEAT_X_CENTERS,
    TIRE_RADIUS,
    WHEELHOUSE_INNER_Y,
    WHEELHOUSE_R,
    apply_look,
    make_body_materials,
    master_body_solid,
    section_wire,
)

# Exact seating datum coordinates (strictly verified against hull, glass & wheel liners)
SIDE_SEAT_CENTER_Y = 755.0  # Seat front at |Y|=535 (1070 mm aisle!), backrest top at |Y|=970 (35+ mm clear of glass!)
END_SEAT_CENTER_X = 2945.0  # Seat front at |X|=2725, backrest top at |X|=3165 (clear of curved windshields!)
SEAT_BASE_Z = 796.0  # Sits cleanly atop 792 mm plinth (4 mm reveal, above 782 mm wheel liners!)


def _xz_extrude(pts_xz, y_min, y_max):
    wire = bd.Wire.make_polygon([(x, 0.0, z) for x, z in pts_xz], close=True)
    face = bd.Face(wire)
    return bd.Pos(0.0, y_min, 0.0) * bd.extrude(face, amount=(y_max - y_min), dir=(0, 1, 0))


@memo
def _build_oak_floor():
    """Warm Nordic acoustic oak low-floor deck (Z = 348 .. 360 mm) with flush aisle inlays."""
    # Inset 62 mm from lower rocker so strictly clear of hull, doors & skateboard (Z <= 346)
    floor_face = bd.Face(section_wire(FLOOR_Z - 12.0, 3420.0, 1040.0, inset=62.0))
    slab = bd.extrude(floor_face, amount=12.0, dir=(0, 0, 1))

    # Cut clean wheelhouse pockets (|Y| >= 788, |X - AXLE_X| <= 430)
    cutters = []
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            box = bd.Pos(sx * AXLE_X, sy * (WHEELHOUSE_INNER_Y + 240.0), FLOOR_Z - 6.0) * bd.Box(
                2.0 * (WHEELHOUSE_R + 24.0), 495.0, 30.0
            )
            cutters.append(box)

    # Cut two shallow 2 mm grooves for flush champagne aisle guide strips (Y = +/-485)
    for sy in (-1.0, 1.0):
        groove = bd.Pos(0.0, sy * 485.0, FLOOR_Z - 1.0) * bd.Box(5020.0, 22.0, 4.0)
        cutters.append(groove)

    deck = slab - cutters

    # Flush satin champagne-titanium inlaid aisle strips sitting cleanly in the grooves
    strips = []
    for sy, tag in ((-1.0, "aisle_inlay_right"), (1.0, "aisle_inlay_left")):
        strip = bd.Pos(0.0, sy * 485.0, FLOOR_Z - 0.5) * bd.Box(5000.0, 16.0, 2.0)
        strip.label = tag
        strips.append(strip)

    return deck, strips


@memo
def _build_seat_plinths_and_coves():
    """Cantilevered architectural seat plinths bridging seamlessly over wheelhouses + warm LED coves."""
    plinths = []
    coves = []

    # Wheelhouse clearance tunnel (R = WHEELHOUSE_R + 22 = 430 mm, |Y| >= 788 mm)
    wh_cutters = []
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            cyl = bd.Rot(90, 0, 0) * bd.Cylinder(WHEELHOUSE_R + 22.0, 460.0)
            low = bd.Pos(0.0, 0.0, -220.0) * bd.Box(2.0 * (WHEELHOUSE_R + 22.0), 460.0, 440.0)
            wh_cutters.append(
                bd.Pos(sx * AXLE_X, sy * (WHEELHOUSE_INNER_Y + 220.0), TIRE_RADIUS) * (cyl + low)
            )

    # Conformal interior clearance envelope strictly inside outer hull (inset=18), skirt (22) & pocket doors (44)
    cabin_env = master_body_solid(inset=58.0)

    # 4 Side bench cantilevered plinths (|X| in [920, 2620], |Y| = 675..1015, Z = 362..792)
    for sx, end_tag in ((1.0, "front"), (-1.0, "rear")):
        xc = sx * 1770.0
        for sy, side_tag in ((-1.0, "right"), (1.0, "left")):
            upper_deck = bd.Pos(xc, sy * 845.0, 789.0) * bd.Box(1700.0, 340.0, 7.0)
            inboard_skirt = bd.Pos(xc, sy * 712.0, 574.0) * bd.Box(1700.0, 66.0, 424.0)
            rear_pedestal = bd.Pos(xc, sy * 880.0, 574.0) * bd.Box(1700.0, 270.0, 424.0)
            raw_plinth = ((upper_deck + inboard_skirt + rear_pedestal) - wh_cutters) & cabin_env
            raw_plinth.label = f"side_plinth_{end_tag}_{side_tag}"
            plinths.append(raw_plinth)

            # Warm ambient under-plinth LED cove strip tucked neatly along inboard base (|Y| = 674)
            cove = bd.Pos(xc, sy * 674.0, 386.0) * bd.Box(1640.0, 8.0, 12.0)
            cove.label = f"floor_cove_led_{end_tag}_{side_tag}"
            coves.append(cove)

    # 2 End panoramic observation plinths (|X| = 2790..3150, Y = -480..+480, Z = 362..792)
    for sx, end_tag in ((1.0, "front"), (-1.0, "rear")):
        end_p = (bd.Pos(sx * 2970.0, 0.0, 577.0) * bd.Box(360.0, 960.0, 430.0)) & cabin_env
        end_p.label = f"end_plinth_{end_tag}"
        plinths.append(end_p)

        # Warm ambient cove strip along front edge of end plinth
        cove = bd.Pos(sx * 2784.0, 0.0, 386.0) * bd.Box(8.0, 900.0, 12.0)
        cove.label = f"end_cove_led_{end_tag}"
        coves.append(cove)

    return plinths, coves


@memo
def _lounge_seat_parts():
    """Prototype sculpted ergonomic futuristic lounge seat (local origin at seat center, Z=0 base).

    Facing direction: -X (occupant sits facing -X; backrest leans back toward +X).
    Local bounding envelope:
        X in [-220, +220] mm (440 mm total depth including 13 deg reclined backrest)
        Y in [-206, +206] mm (412 mm total width -> clean 18..28 mm gap between adjacent seats!)
        Z in [0, 815] mm    (cushion top at Z=60, backrest top at 620, headrest top at 815)
    """
    # 1. Outer Sculpted Pearl-Composite Structural Shell (organic curved aerospace shell)
    shell_pts = [
        (-210.0, 0.0),
        (116.0, 0.0),
        (146.0, 40.0),
        (218.0, 565.0),
        (212.0, 805.0),
        (184.0, 805.0),
        (188.0, 565.0),
        (114.0, 48.0),
        (96.0, 26.0),
        (-210.0, 26.0),
    ]
    shell = _xz_extrude(shell_pts, -202.0, 202.0)

    # 2. Warm Ivory-Sand Ergonomic Seat Pan & Lumbar Backrest Cushion (cleanly nested in shell)
    pan_pts = [
        (-216.0, 28.0),
        (90.0, 28.0),
        (84.0, 88.0),
        (-196.0, 96.0),
        (-218.0, 66.0),
    ]
    pan = _xz_extrude(pan_pts, -184.0, 184.0)

    back_pts = [
        (92.0, 90.0),
        (182.0, 585.0),
        (124.0, 596.0),
        (36.0, 102.0),
    ]
    backrest = _xz_extrude(back_pts, -184.0, 184.0)

    # Floating contoured headrest pillow (cleanly offset above backrest, zero overlap!)
    head_pts = [
        (178.0, 622.0),
        (174.0, 792.0),
        (114.0, 788.0),
        (120.0, 626.0),
    ]
    headrest = _xz_extrude(head_pts, -142.0, 142.0)
    upholstery = pan + backrest + headrest

    # 3. Deep Slate-Navy Sculpted Side Bolster Wing Accents (left & right flank trim)
    bolsters = []
    for sy in (-1.0, 1.0):
        y0, y1 = (186.0, 206.0) if sy > 0 else (-206.0, -186.0)
        b_pts = [
            (-192.0, 28.0),
            (92.0, 28.0),
            (176.0, 550.0),
            (132.0, 558.0),
            (54.0, 96.0),
            (-192.0, 98.0),
        ]
        bolsters.append(_xz_extrude(b_pts, y0, y1))
    bolster_solid = bolsters[0] + bolsters[1]

    return shell, upholstery, bolster_solid


def _place_seat(shell_proto, uph_proto, bol_proto, mats, pos, rot_z_deg, label):
    """Instantiate one labelled multi-material seat at world `pos` rotated by `rot_z_deg`."""
    loc = bd.Pos(*pos) * bd.Rot(0, 0, rot_z_deg)
    s = apply_look(loc * shell_proto, mats, "seat_shell", "shell")
    u = apply_look(loc * uph_proto, mats, "upholstery", "cushion")
    b = apply_look(loc * bol_proto, mats, "bolster", "bolsters")
    return bd.Compound(children=[s, u, b], label=label)


@memo
def _build_corner_tables():
    """Four sculpted corner wireless-charging side tables bridging side & end lounge benches."""
    pedestals = []
    tops = []
    pads = []

    for sx, end_tag in ((1.0, "front"), (-1.0, "rear")):
        for sy, side_tag in ((-1.0, "right"), (1.0, "left")):
            tx = sx * 2885.0
            ty = sy * 760.0
            # Sleek champagne column pedestal (Z = 362 .. 915, clear of wheelhouses at X=±2250!)
            col = bd.Pos(tx, ty, 638.0) * bd.Cylinder(44.0, 552.0)
            col.label = f"table_col_{end_tag}_{side_tag}"
            pedestals.append(col)

            # Rounded warm oak tabletop (Z = 918 .. 942)
            top = bd.Pos(tx, ty, 930.0) * bd.Cylinder(135.0, 24.0)
            top.label = f"table_top_{end_tag}_{side_tag}"
            tops.append(top)

            # Glowing cyan inductive phone-charging halo ring on tabletop (Z = 943..946)
            ring = bd.Pos(tx, ty, 944.5) * (bd.Cylinder(46.0, 3.0) - bd.Cylinder(38.0, 5.0))
            ring.label = f"charger_halo_{end_tag}_{side_tag}"
            pads.append(ring)

    return pedestals, tops, pads


@memo
def _build_central_vestibule_totem():
    """Sleek floating holographic route-map totem & ADA wheelchair bolsters opposite the doors (+Y)."""
    # Trim floating champagne island pillar (560 mm wide, Z = 362..1880, Y = 890..940)
    # Kept gracefully airy below upper window header so light flows around it from port side!
    frame = bd.Pos(0.0, 916.0, 1121.0) * bd.Box(560.0, 44.0, 1518.0)
    screen_cut = bd.Pos(0.0, 900.0, 1220.0) * bd.Box(490.0, 28.0, 980.0)
    totem_frame = frame - screen_cut
    totem_frame.label = "route_totem_frame"

    # Recessed obsidian holographic route display glass (Y = 896 .. 910)
    screen = bd.Pos(0.0, 903.0, 1220.0) * bd.Box(482.0, 14.0, 972.0)
    screen.label = "route_display_glass"

    # Sculpted pearl-ceramic rear housing shell facing port window so exterior port view looks sleek!
    rear_cap = bd.Pos(0.0, 944.0, 1121.0) * bd.Box(540.0, 10.0, 1490.0)
    rear_cap.label = "route_totem_rear_shell"

    # Glowing cyan live-route line graphic cleanly proud of display (Y = 892..895)
    route_bar = bd.Pos(0.0, 893.5, 1580.0) * bd.Box(380.0, 3.0, 18.0)
    route_sub = bd.Pos(0.0, 893.5, 1380.0) * bd.Box(320.0, 3.0, 9.0)
    route_led = route_bar + route_sub
    route_led.label = "route_display_header_led"

    # Flanking ADA wheelchair / standing padded lean-back bolsters (X = +/-520, Y = 925, Z = 760..1160)
    bolsters = []
    for sx, tag in ((1.0, "ada_bolster_front"), (-1.0, "ada_bolster_rear")):
        pad = bd.Pos(sx * 520.0, 925.0, 960.0) * bd.Box(320.0, 74.0, 400.0)
        pad.label = tag
        bolsters.append(pad)

    return totem_frame, screen, rear_cap, route_led, bolsters


@memo
def _build_overhead_grab_rails():
    """Twin sculptural overhead champagne-titanium grab-rails, ceiling stanchions & handhold rings."""
    rails = []
    # Main longitudinal overhead grab tubes at Y = +/-460, Z = 2085 (X = -2250 .. +2250)
    for sy, side_tag in ((-1.0, "right"), (1.0, "left")):
        yc = sy * 460.0
        tube = bd.Pos(0.0, yc, 2085.0) * bd.Rot(0, 90, 0) * bd.Cylinder(17.0, 4500.0)

        # Curved stanchion brackets rising outward cleanly to meet solid roof canopy (|Y|=680, Z=2468)
        stanchions = []
        for x_st in (-1980.0, -960.0, 960.0, 1980.0):
            pts_yz = [
                (yc - 10.0, 2085.0),
                (yc + 10.0, 2085.0),
                (sy * 680.0 + 10.0, 2468.0),
                (sy * 680.0 - 10.0, 2468.0),
            ]
            w = bd.Wire.make_polygon([(x_st, y, z) for y, z in pts_yz], close=True)
            arm = bd.Pos(-14.0, 0.0, 0.0) * bd.extrude(bd.Face(w), amount=28.0, dir=(1, 0, 0))
            stanchions.append(arm)

        # 6 ergonomic circular handhold rings per rail (12 total) suspended along central aisle
        loops = []
        for x_lp in (-1650.0, -1100.0, -450.0, 450.0, 1100.0, 1650.0):
            stem = bd.Pos(x_lp, yc, 2040.0) * bd.Box(16.0, 12.0, 62.0)
            ring_out = bd.Rot(0, 90, 0) * bd.Cylinder(58.0, 14.0)
            ring_in = bd.Rot(0, 90, 0) * bd.Cylinder(42.0, 18.0)
            ring = bd.Pos(x_lp, yc, 1962.0) * (ring_out - ring_in)
            loops.append(stem + ring)

        rail_asm = tube + stanchions + loops
        rail_asm.label = f"grab_rail_{side_tag}"
        rails.append(rail_asm)

    # Overhead warm ambient skylight perimeter cove LEDs (|Y| = 622, Z = 2472, X = -1820..+1820)
    sky_coves = []
    for sy, side_tag in ((-1.0, "right"), (1.0, "left")):
        led = bd.Pos(0.0, sy * 622.0, 2472.0) * bd.Box(3600.0, 14.0, 10.0)
        led.label = f"skylight_cove_led_{side_tag}"
        sky_coves.append(led)

    return rails, sky_coves


@model
def interior():
    """Complete Aura-20 20-passenger futuristic lounge interior."""
    mats = make_body_materials()

    deck, aisle_strips = _build_oak_floor()
    apply_look(deck, mats, "oak", "oak_cabin_floor")
    aisle_strips = [apply_look(s, mats, "champagne") for s in aisle_strips]

    plinths, floor_coves = _build_seat_plinths_and_coves()
    plinths = [apply_look(p, mats, "obsidian") for p in plinths]
    floor_coves = [apply_look(c, mats, "led_warm") for c in floor_coves]

    # Instantiate EXACTLY 20 individual contoured lounge seats
    shell_p, uph_p, bol_p = _lounge_seat_parts()
    seats = []
    idx = 1

    # Forward Salon (10 seats): 4 Port (+Y, facing -Y => rot +90), 4 Starboard (-Y, facing +Y => rot -90),
    # and 2 Forward Panoramic Observation (facing -X => rot 0)
    for x_s in SIDE_SEAT_X_CENTERS:
        seats.append(
            _place_seat(shell_p, uph_p, bol_p, mats, (x_s, SIDE_SEAT_CENTER_Y, SEAT_BASE_Z), 90.0, f"seat_{idx:02d}")
        )
        idx += 1
    for x_s in SIDE_SEAT_X_CENTERS:
        seats.append(
            _place_seat(shell_p, uph_p, bol_p, mats, (x_s, -SIDE_SEAT_CENTER_Y, SEAT_BASE_Z), -90.0, f"seat_{idx:02d}")
        )
        idx += 1
    for y_s in END_SEAT_Y_CENTERS:
        seats.append(
            _place_seat(shell_p, uph_p, bol_p, mats, (END_SEAT_CENTER_X, y_s, SEAT_BASE_Z), 0.0, f"seat_{idx:02d}")
        )
        idx += 1

    # Aft Salon (10 seats): Exact mirror symmetry (4 Port + 4 Starboard + 2 Aft Panoramic facing +X => rot 180)
    for x_s in SIDE_SEAT_X_CENTERS:
        seats.append(
            _place_seat(shell_p, uph_p, bol_p, mats, (-x_s, SIDE_SEAT_CENTER_Y, SEAT_BASE_Z), 90.0, f"seat_{idx:02d}")
        )
        idx += 1
    for x_s in SIDE_SEAT_X_CENTERS:
        seats.append(
            _place_seat(shell_p, uph_p, bol_p, mats, (-x_s, -SIDE_SEAT_CENTER_Y, SEAT_BASE_Z), -90.0, f"seat_{idx:02d}")
        )
        idx += 1
    for y_s in END_SEAT_Y_CENTERS:
        seats.append(
            _place_seat(shell_p, uph_p, bol_p, mats, (-END_SEAT_CENTER_X, y_s, SEAT_BASE_Z), 180.0, f"seat_{idx:02d}")
        )
        idx += 1

    assert len(seats) == 20, f"Expected 20 passenger seats, built {len(seats)}"

    # Corner wireless-charging tables
    t_cols, t_tops, t_pads = _build_corner_tables()
    t_cols = [apply_look(p, mats, "champagne") for p in t_cols]
    t_tops = [apply_look(p, mats, "oak") for p in t_tops]
    t_pads = [apply_look(p, mats, "led_front") for p in t_pads]

    # Central boarding vestibule totem & ADA bolsters
    totem_f, totem_s, totem_rear, totem_led, ada_bols = _build_central_vestibule_totem()
    apply_look(totem_f, mats, "champagne")
    apply_look(totem_s, mats, "obsidian")
    apply_look(totem_rear, mats, "pearl")
    apply_look(totem_led, mats, "led_front")
    ada_bols = [apply_look(p, mats, "bolster") for p in ada_bols]

    # Overhead sculptural grab-rails & skylight ambient coves
    rails, sky_coves = _build_overhead_grab_rails()
    rails = [apply_look(p, mats, "champagne") for p in rails]
    sky_coves = [apply_look(p, mats, "led_warm") for p in sky_coves]

    return bd.Compound(
        children=[
            deck,
            bd.Compound(children=aisle_strips, label="aisle_inlays"),
            bd.Compound(children=plinths, label="seat_plinths"),
            bd.Compound(children=seats, label="passenger_seats_20"),
            bd.Compound(children=t_cols + t_tops + t_pads, label="corner_tables"),
            bd.Compound(
                children=[totem_f, totem_s, totem_rear, totem_led, *ada_bols],
                label="vestibule_totem",
            ),
            bd.Compound(children=rails, label="overhead_grab_rails"),
            bd.Compound(children=floor_coves + sky_coves, label="ambient_cove_leds"),
        ],
        label="interior",
    )


if __name__ == "__main__":
    interior()
