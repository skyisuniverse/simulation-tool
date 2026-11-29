"""Double-hull vessel structure, bulbous bow, forecastle, and segregated crude oil cargo tanks.

Built at 1:100 scale (1600 mm LOA x 280 mm Beam x 150 mm Moulded Depth).
Features a true MARPOL-compliant double-hull cavity housing 10 segregated cargo tanks,
a watertight transverse cofferdam, a below-deck EV battery vault space, and an aft HV room.
"""

import math

import build123d as bd
from cad import model
from cad.build123d import memo

from spec import (
    BOW_THRUSTER_R,
    BOW_THRUSTER_XS,
    BOW_THRUSTER_Z,
    CAVITY_Y_HALF,
    CAVITY_Z_BOT,
    COL_ANTIFOUL,
    COL_DECK_GREEN,
    COL_DECK_SLATE,
    COL_EV_CYAN,
    COL_HULL_NAVY,
    COL_TANK_EPOXY,
    COL_TRIM_DARK,
    DECK_THK,
    HALF_BEAM,
    N_TANK_BAYS,
    TANK_BAY_LEN,
    X_AFT_MID,
    X_BATT_VAULT_AFT,
    X_BULB_TIP,
    X_CARGO_AFT,
    X_CARGO_FWD,
    X_COFFERDAM_AFT,
    X_EV_ROOM_AFT,
    X_EV_ROOM_Z_BOT,
    X_FC_AFT,
    X_FWD_MID,
    X_STEM_DECK,
    X_STERN,
    X_AZIPOD,
    Y_AZIPOD,
    Z_AZIPOD_FLANGE_BOT,
    Z_BOOT_HIGH,
    Z_BOOT_LOW,
    Z_DECK_TOP,
    Z_FC_BULWARK,
    Z_FC_TOP,
    Z_MAIN_DECK,
    apply_marine_paint,
    apply_metal,
    forecastle_half_beam,
    hull_bilge_radius,
    hull_bottom_z,
    hull_deck_half_beam,
    hull_wl_half_beam,
)


def _hull_section_face(x: float, n_bilge: int = 7) -> bd.Face:
    """Build a 4-edge planar hull cross-section Face in the YZ plane at station x.

    Topology is identical at every station:
      1. Flat bottom line
      2. Port bilge-to-sheer spline
      3. Flat deck line at Z_MAIN_DECK
      4. Starboard sheer-to-bilge spline
    """
    z_bot = hull_bottom_z(x)
    w_top = hull_deck_half_beam(x)
    w_low = hull_wl_half_beam(x)
    r = hull_bilge_radius(x)
    w_flat = max(0.8, w_low - r)
    y_bc = w_flat
    z_bc = z_bot + r

    # Port (+Y) bilge & side curve points from keel flat to deck edge
    port_pts = []
    for i in range(n_bilge + 1):
        ang = -math.pi / 2.0 + (math.pi / 2.0) * (i / n_bilge)
        y = y_bc + r * math.cos(ang)
        z = z_bc + r * math.sin(ang)
        port_pts.append((x, y, z))

    # Intermediate side points for smooth bow/stern flare
    z_mid1 = z_bc + 0.45 * (Z_MAIN_DECK - z_bc)
    w_mid1 = w_low + 0.25 * (w_top - w_low)
    z_mid2 = z_bc + 0.78 * (Z_MAIN_DECK - z_bc)
    w_mid2 = w_low + 0.68 * (w_top - w_low)
    port_pts.append((x, w_mid1, z_mid1))
    port_pts.append((x, w_mid2, z_mid2))
    port_pts.append((x, w_top, Z_MAIN_DECK))

    stbd_pts = [(px, -py, pz) for (px, py, pz) in reversed(port_pts)]

    e_bot = bd.Edge.make_line((x, -w_flat, z_bot), (x, w_flat, z_bot))
    e_port = bd.Edge.make_spline([bd.Vector(*p) for p in port_pts])
    e_top = bd.Edge.make_line((x, w_top, Z_MAIN_DECK), (x, -w_top, Z_MAIN_DECK))
    e_stbd = bd.Edge.make_spline([bd.Vector(*p) for p in stbd_pts])

    wire = bd.Wire([e_bot, e_port, e_top, e_stbd])
    return bd.Face(wire)


@memo
def _build_outer_hull_solid() -> bd.Solid:
    """Build the monolithic hollow double-hull solid (before waterline color slicing)."""
    # 1. Parallel midbody (exact extrusion — zero spline oscillation)
    mid_face = _hull_section_face(X_AFT_MID)
    mid_solid = bd.extrude(mid_face, amount=(X_FWD_MID - X_AFT_MID), dir=(1, 0, 0))

    # 2. Aft pram-stern loft (clean evenly spaced stations — zero spline ripple)
    n_aft = 6
    aft_xs = [
        X_STERN + (X_AFT_MID - X_STERN) * (i / n_aft) for i in range(n_aft + 1)
    ]
    aft_faces = [_hull_section_face(x) for x in aft_xs]
    aft_solid = bd.loft(aft_faces, ruled=False)

    # 3. Forward bow entrance loft
    n_fwd = 6
    fwd_xs = [
        X_FWD_MID + (X_STEM_DECK - X_FWD_MID) * (i / n_fwd) for i in range(n_fwd + 1)
    ]
    fwd_faces = [_hull_section_face(x) for x in fwd_xs]
    fwd_solid = bd.loft(fwd_faces, ruled=False)

    hull = mid_solid + aft_solid + fwd_solid

    # 4. Hydrodynamic bulbous bow (tall ellipsoidal fairing blended into lower stem)
    z_bulb = 42.0
    bulb_profile = [
        (650.0, 0.0),
        (650.0, 26.0),
        (710.0, 25.0),
        (758.0, 21.0),
        (790.0, 13.5),
        (802.0, 6.5),
        (X_BULB_TIP, 0.0),
    ]
    with bd.BuildSketch(bd.Plane.XZ) as bulb_sk:
        with bd.BuildLine():
            bd.Line(bulb_profile[0], bulb_profile[1])
            bd.Spline(
                bulb_profile[1:],
                tangents=((1, -0.02), (0, -1)),
            )
            bd.Line(bulb_profile[-1], bulb_profile[0])
        bd.make_face()
    bulb_raw = bd.revolve(bulb_sk.face(), axis=bd.Axis.X, revolution_arc=360)
    # Slightly narrower transversely than vertically (classic elliptical tanker bulb)
    bulb = bd.Pos(0, 0, z_bulb) * bd.scale(bulb_raw, (1.0, 0.78, 1.15))
    hull = hull + bulb

    # 5. Centerline stern course-stability skeg (clear of 360-deg azipod sweep)
    skeg_pts = [
        bd.Vector(-748.0, 0.0, 95.0),
        bd.Vector(-738.0, 0.0, 34.0),
        bd.Vector(-545.0, 0.0, 14.0),
        bd.Vector(-505.0, 0.0, 18.0),
        bd.Vector(-505.0, 0.0, 95.0),
    ]
    skeg_face = bd.Face(bd.Wire.make_polygon(skeg_pts))
    skeg = bd.extrude(skeg_face, amount=4.5, dir=(0, 1, 0), both=True)
    hull = hull + skeg

    # 6. Twin flat-bottomed azipod mounting bosses fared into pram stern underside
    for side in (1, -1):
        boss = (
            bd.Pos(X_AZIPOD, side * Y_AZIPOD, Z_AZIPOD_FLANGE_BOT)
            * bd.Cone(
                bottom_radius=14.5,
                top_radius=19.0,
                height=34.0,
                align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
            )
        )
        hull = hull + boss

    # 7. Bilge keels (port & starboard roll-damping fins along parallel midbody)
    for side in (1, -1):
        # Positioned along the 45-deg bilge turn from X=-270 to +270
        y_bk = side * (HALF_BEAM - 22.0 + 22.0 * math.cos(math.pi / 4.0) - 2.0)
        z_bk = 22.0 - 22.0 * math.sin(math.pi / 4.0) + 2.0
        angle = -45.0 if side > 0 else 45.0
        keel_fin = (
            bd.Pos(0, y_bk, z_bk)
            * bd.Rot(angle, 0, 0)
            * bd.Box(
                540.0,
                9.5,
                2.4,
                align=(bd.Align.CENTER, bd.Align.MIN if side > 0 else bd.Align.MAX, bd.Align.CENTER),
            )
        )
        hull = hull + keel_fin

    # 8. Cut MARPOL double-hull internal cavities & bow thruster tunnels in one clean batch
    cuts = []
    # Main cargo tank cavity (X = -292..+428)
    cuts.append(
        bd.Pos((X_CARGO_AFT + X_CARGO_FWD) / 2.0, 0, CAVITY_Z_BOT)
        * bd.Box(
            X_CARGO_FWD - X_CARGO_AFT,
            2.0 * CAVITY_Y_HALF,
            Z_MAIN_DECK - CAVITY_Z_BOT + 1.0,
            align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
        )
    )
    # Below-deck EV Structural Battery Vault cavity (X = -435..-310, behind 18 mm cofferdam)
    cuts.append(
        bd.Pos((X_BATT_VAULT_AFT + X_COFFERDAM_AFT) / 2.0, 0, CAVITY_Z_BOT)
        * bd.Box(
            X_COFFERDAM_AFT - X_BATT_VAULT_AFT,
            2.0 * CAVITY_Y_HALF,
            Z_MAIN_DECK - CAVITY_Z_BOT + 1.0,
            align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
        )
    )
    # Aft HV Propulsion & Inverter Room cavity (X = -575..-440, safely above rising pram stern)
    cuts.append(
        bd.Pos((X_EV_ROOM_AFT + X_AFT_MID) / 2.0, 0, X_EV_ROOM_Z_BOT)
        * bd.Box(
            X_AFT_MID - X_EV_ROOM_AFT,
            144.0,
            Z_MAIN_DECK - X_EV_ROOM_Z_BOT + 1.0,
            align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
        )
    )
    # Transverse electric bow thruster tunnels
    for bx in BOW_THRUSTER_XS:
        cuts.append(
            bd.Pos(bx, 0, BOW_THRUSTER_Z)
            * bd.Rot(90, 0, 0)
            * bd.Cylinder(radius=BOW_THRUSTER_R, height=220.0)
        )

    hull = hull - cuts
    solids = hull.solids()
    if len(solids) != 1:
        info = [(round(s.volume, 1), tuple(round(v, 1) for v in s.bounding_box().min), tuple(round(v, 1) for v in s.bounding_box().max)) for s in solids]
        raise AssertionError(f"Expected 1 outer hull solid, got {len(solids)}: {info}")
    return solids[0]


def _deck_planform_face(x_start: float, x_end: float, half_beam_fn, z_level: float, n_pts: int = 36) -> bd.Face:
    """Create a smooth symmetric deck planform Face on Z = z_level."""
    xs = [x_start + (x_end - x_start) * (i / n_pts) for i in range(n_pts + 1)]
    port_pts = [bd.Vector(x, half_beam_fn(x), z_level) for x in xs]
    stbd_pts = [bd.Vector(x, -half_beam_fn(x), z_level) for x in reversed(xs)]

    # Split into parallel midbody straights & curved bow/stern if full length, or smooth spline
    e_port = bd.Edge.make_spline(port_pts)
    e_fwd = bd.Edge.make_line(port_pts[-1], stbd_pts[0])
    e_stbd = bd.Edge.make_spline(stbd_pts)
    e_aft = bd.Edge.make_line(stbd_pts[-1], port_pts[0])
    return bd.Face(bd.Wire([e_port, e_fwd, e_stbd, e_aft]))


def _exact_main_deck_face(z_level: float) -> bd.Face:
    """Create exact main deck planform matching straight midbody + curved bow & stern."""
    aft_xs = [X_STERN + (X_AFT_MID - X_STERN) * (i / 14) for i in range(15)]
    fwd_xs = [X_FWD_MID + (X_STEM_DECK - X_FWD_MID) * (i / 14) for i in range(15)]

    e_aft_port = bd.Edge.make_spline([bd.Vector(x, hull_deck_half_beam(x), z_level) for x in aft_xs])
    e_mid_port = bd.Edge.make_line((X_AFT_MID, HALF_BEAM, z_level), (X_FWD_MID, HALF_BEAM, z_level))
    e_fwd_port = bd.Edge.make_spline([bd.Vector(x, hull_deck_half_beam(x), z_level) for x in fwd_xs])

    w_bow = hull_deck_half_beam(X_STEM_DECK)
    w_stern = hull_deck_half_beam(X_STERN)
    e_bow = bd.Edge.make_line((X_STEM_DECK, w_bow, z_level), (X_STEM_DECK, -w_bow, z_level))

    e_fwd_stbd = bd.Edge.make_spline(
        [bd.Vector(x, -hull_deck_half_beam(x), z_level) for x in reversed(fwd_xs)]
    )
    e_mid_stbd = bd.Edge.make_line((X_FWD_MID, -HALF_BEAM, z_level), (X_AFT_MID, -HALF_BEAM, z_level))
    e_aft_stbd = bd.Edge.make_spline(
        [bd.Vector(x, -hull_deck_half_beam(x), z_level) for x in reversed(aft_xs)]
    )
    e_stern = bd.Edge.make_line((X_STERN, -w_stern, z_level), (X_STERN, w_stern, z_level))

    wire = bd.Wire(
        [e_aft_port, e_mid_port, e_fwd_port, e_bow, e_fwd_stbd, e_mid_stbd, e_aft_stbd, e_stern]
    )
    return bd.Face(wire)


def _build_forecastle() -> tuple[bd.Solid, bd.Solid, bd.Solid]:
    """Build raised forecastle hull shell, deck plate, and perimeter bulwark."""
    f_bot = _deck_planform_face(X_FC_AFT, X_STEM_DECK, hull_deck_half_beam, Z_DECK_TOP, n_pts=18)
    f_top = _deck_planform_face(X_FC_AFT, X_STEM_DECK + 3.0, forecastle_half_beam, Z_FC_TOP, n_pts=18)
    fc_body = bd.loft([f_bot, f_top], ruled=True)

    # Forecastle deck plate (2 mm thick)
    fc_deck = bd.extrude(f_top, amount=2.0, dir=(0, 0, 1))

    # Perimeter flared bulwark (open at aft edge X_FC_AFT so crew can access forecastle stairs)
    f_bul_out = _deck_planform_face(
        X_FC_AFT, X_STEM_DECK + 3.0, forecastle_half_beam, Z_FC_TOP + 2.0, n_pts=18
    )
    f_bul_top = _deck_planform_face(
        X_FC_AFT,
        X_STEM_DECK + 4.5,
        lambda x: forecastle_half_beam(x) + 1.2,
        Z_FC_BULWARK,
        n_pts=18,
    )
    bul_outer = bd.loft([f_bul_out, f_bul_top], ruled=True)

    f_bul_in_bot = _deck_planform_face(
        X_FC_AFT - 2.0,
        X_STEM_DECK - 1.5,
        lambda x: max(1.5, forecastle_half_beam(x) - 3.0),
        Z_FC_TOP + 1.8,
        n_pts=18,
    )
    f_bul_in_top = _deck_planform_face(
        X_FC_AFT - 2.0,
        X_STEM_DECK,
        lambda x: max(1.5, forecastle_half_beam(x) - 1.8),
        Z_FC_BULWARK + 1.0,
        n_pts=18,
    )
    bul_inner = bd.loft([f_bul_in_bot, f_bul_in_top], ruled=True)
    fc_bulwark = bul_outer - bul_inner

    return fc_body, fc_deck, fc_bulwark


def _build_internal_cargo_tanks() -> list[bd.Shape]:
    """Build longitudinal & transverse corrugated bulkheads plus 10 epoxy-lined crude oil tanks."""
    parts: list[bd.Shape] = []
    bh_thk = 3.6
    tank_h = Z_MAIN_DECK - CAVITY_Z_BOT - 1.0  # 129 mm (1 mm clearance under deck plate)

    # Centerline longitudinal bulkhead separating Port & Starboard cargo tanks
    cl_bh = (
        bd.Pos((X_CARGO_AFT + X_CARGO_FWD) / 2.0, 0, CAVITY_Z_BOT)
        * bd.Box(
            X_CARGO_FWD - X_CARGO_AFT - 1.0,
            bh_thk,
            tank_h,
            align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
        )
    )
    cl_bh.label = "centerline_bulkhead"
    apply_marine_paint(cl_bh, COL_DECK_SLATE, roughness=0.55)
    parts.append(cl_bh)

    # 4 transverse bulkheads dividing the 5 cargo tank bays
    for i in range(1, N_TANK_BAYS):
        x_bh = X_CARGO_AFT + i * TANK_BAY_LEN
        for side, sname in ((1, "port"), (-1, "stbd")):
            w_bh = CAVITY_Y_HALF - bh_thk / 2.0 - 0.8
            y_ctr = side * (bh_thk / 2.0 + 0.4 + w_bh / 2.0)
            t_bh = (
                bd.Pos(x_bh, y_ctr, CAVITY_Z_BOT)
                * bd.Box(
                    bh_thk,
                    w_bh,
                    tank_h,
                    align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
                )
            )
            t_bh.label = f"transverse_bulkhead_{i}_{sname}"
            apply_marine_paint(t_bh, COL_DECK_SLATE, roughness=0.55)
            parts.append(t_bh)

    # 10 segregated crude oil cargo tank liners with hopper chamfers (minimizing sloshing)
    gap = 1.4
    tank_len = TANK_BAY_LEN - bh_thk - 2.0 * gap
    tank_w = CAVITY_Y_HALF - bh_thk / 2.0 - 2.0 * gap
    tank_z0 = CAVITY_Z_BOT + 0.8
    tank_z1 = Z_MAIN_DECK - 1.5
    cham = 14.0

    for bay in range(N_TANK_BAYS):
        bay_num = N_TANK_BAYS - bay  # Tank 5 aft .. Tank 1 forward (naval numbering)
        x0 = X_CARGO_AFT + bay * TANK_BAY_LEN + bh_thk / 2.0 + gap
        for side, sname in ((1, "port"), (-1, "stbd")):
            y_in = side * (bh_thk / 2.0 + gap)
            y_out = side * (CAVITY_Y_HALF - gap)
            y_lo, y_hi = min(y_in, y_out), max(y_in, y_out)
            # Hopper-chamfered cross-section in YZ plane
            pts = [
                bd.Vector(x0, y_lo + cham, tank_z0),
                bd.Vector(x0, y_hi - cham, tank_z0),
                bd.Vector(x0, y_hi, tank_z0 + cham),
                bd.Vector(x0, y_hi, tank_z1 - cham),
                bd.Vector(x0, y_hi - cham, tank_z1),
                bd.Vector(x0, y_lo + cham, tank_z1),
                bd.Vector(x0, y_lo, tank_z1 - cham),
                bd.Vector(x0, y_lo, tank_z0 + cham),
            ]
            tank = bd.extrude(bd.Face(bd.Wire.make_polygon(pts)), amount=tank_len, dir=(1, 0, 0))
            tank.label = f"cargo_tank_{bay_num}_{sname}"
            apply_marine_paint(tank, COL_TANK_EPOXY, roughness=0.48)
            parts.append(tank)

    return parts


def _build_stowed_anchors() -> list[bd.Shape]:
    """Build port and starboard stockless Hall anchors stowed against bow flare."""
    anchors = []
    ax = 690.0
    az = 132.0
    w_hull = hull_deck_half_beam(ax)
    for side, sname in ((1, "port"), (-1, "stbd")):
        # Crown + twin flukes + shank
        crown = bd.Box(16.0, 4.0, 5.5)
        fluke_fwd = bd.Pos(5.0, 0, -6.5) * bd.Rot(0, -14, 0) * bd.Box(4.5, 3.6, 13.0)
        fluke_aft = bd.Pos(-5.0, 0, -6.5) * bd.Rot(0, 14, 0) * bd.Box(4.5, 3.6, 13.0)
        shank = bd.Pos(0, 0, 8.5) * bd.Cylinder(1.6, 15.0)
        anc = crown + fluke_fwd + fluke_aft + shank
        # Place neatly outboard of upper bow skin without intersecting
        y_pos = side * (w_hull + 5.2)
        rot_z = -24.0 if side > 0 else 24.0
        rot_x = -8.0 if side > 0 else 8.0
        placed = bd.Pos(ax, y_pos, az) * bd.Rot(rot_x, 12.0, rot_z) * anc
        placed.label = f"anchor_{sname}"
        apply_metal(placed, "steel", COL_TRIM_DARK, roughness=0.45)
        anchors.append(placed)
    return anchors


@model
def hull():
    """Complete double-hull structure, waterline livery bands, main deck, forecastle, and cargo tanks."""
    outer = _build_outer_hull_solid()

    # Exact horizontal color slices at Z_BOOT_LOW (91) and Z_BOOT_HIGH (98)
    box_lower = bd.Pos(0, 0, -10.0) * bd.Box(
        1800.0, 400.0, Z_BOOT_LOW + 10.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    box_boot = bd.Pos(0, 0, Z_BOOT_LOW) * bd.Box(
        1800.0, 400.0, Z_BOOT_HIGH - Z_BOOT_LOW, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    box_upper = bd.Pos(0, 0, Z_BOOT_HIGH) * bd.Box(
        1800.0, 400.0, Z_MAIN_DECK - Z_BOOT_HIGH + 5.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )

    hull_lower = outer & box_lower
    hull_boottop = outer & box_boot
    hull_upper = outer & box_upper

    assert hull_lower.solids(), "hull_lower slice empty"
    assert hull_boottop.solids(), "hull_boottop slice empty"
    assert hull_upper.solids(), "hull_upper slice empty"

    hull_lower.label = "hull_lower"
    apply_marine_paint(hull_lower, COL_ANTIFOUL, roughness=0.52, metalness=0.04)

    hull_boottop.label = "hull_boottop"
    apply_marine_paint(hull_boottop, COL_EV_CYAN, roughness=0.25, metalness=0.12)

    hull_upper.label = "hull_upper"
    apply_marine_paint(hull_upper, COL_HULL_NAVY, roughness=0.34, metalness=0.14)

    # Main deck plating (Z = 150..153 mm)
    deck_face = _exact_main_deck_face(Z_MAIN_DECK)
    main_deck = bd.extrude(deck_face, amount=DECK_THK, dir=(0, 0, 1))
    main_deck.label = "main_deck"
    apply_marine_paint(main_deck, COL_DECK_GREEN, roughness=0.62, metalness=0.04)

    # Cargo-deck spill containment coaming (fishplate rail along port & stbd gunwale)
    coamings = []
    for side, sname in ((1, "port"), (-1, "stbd")):
        rail = (
            bd.Pos(70.0, side * (HALF_BEAM - 2.2), Z_DECK_TOP)
            * bd.Box(
                740.0,
                2.4,
                4.2,
                align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
            )
        )
        rail.label = f"spill_coaming_{sname}"
        apply_marine_paint(rail, COL_HULL_NAVY, roughness=0.38)
        coamings.append(rail)

    # Raised forecastle
    fc_body, fc_deck, fc_bulwark = _build_forecastle()
    fc_body.label = "forecastle_hull"
    apply_marine_paint(fc_body, COL_HULL_NAVY, roughness=0.34, metalness=0.14)

    fc_deck.label = "forecastle_deck"
    apply_marine_paint(fc_deck, COL_DECK_SLATE, roughness=0.60, metalness=0.05)

    fc_bulwark.label = "forecastle_bulwark"
    apply_marine_paint(fc_bulwark, COL_HULL_NAVY, roughness=0.34, metalness=0.14)

    # Internal bulkheads and 10 segregated crude oil cargo tanks
    internal_tanks = bd.Compound(children=_build_internal_cargo_tanks(), label="cargo_tanks")
    anchors = _build_stowed_anchors()

    children = [
        hull_lower,
        hull_boottop,
        hull_upper,
        main_deck,
        *coamings,
        fc_body,
        fc_deck,
        fc_bulwark,
        internal_tanks,
        *anchors,
    ]
    asm = bd.Compound(children=children, label="hull")

    # Sanity-check overall hull bounds
    bb = asm.bounding_box()
    assert abs((bb.max.X - bb.min.X) - 1600.0) < 2.0, f"Unexpected LOA: {bb.size.X}"
    assert abs(bb.size.Y - 280.0) < 12.0, f"Unexpected beam: {bb.size.Y}"
    return asm


if __name__ == "__main__":
    hull()
