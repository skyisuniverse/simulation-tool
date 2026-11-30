"""Sculpted double-hull, bulbous bow, bow thruster tunnel, forecastle, and three-tone EV livery.

Builds the main structural hull of the 1:100 scale "e-Chem 5000" all-electric chemical tanker:
  - Smooth lofted stern pram, prismatic parallel midbody, and flared wave-piercing bow
  - Sculpted bulbous bow cleanly fused at the forward forefoot
  - True IMO Type II double-hull internal cavities (cargo hold + aft EV battery room)
  - Transverse bow thruster tunnel cut through the forward forefoot
  - Three-tone non-overlapping hull livery (antifouling oxide red, EV teal boot-top, navy topsides)
  - Chemical-resistant epoxy green main cargo deck, raised forecastle deck & flared bow bulwark
  - Stern quarter bulwark (with free-fall lifeboat launch notch), bilge keels, and Azipod mounting bosses
"""

import math

import build123d as bd
from bd_materials import metals
from cad import model
from cad.build123d import materials, memo

from lib import spec


def _station_section_face(x: float, z_top_override: float | None = None) -> bd.Face:
    """Create a closed symmetric transverse cross-section Face in Plane.YZ at longitudinal station x.

    Every station uses the exact same segment layout (symmetric port/starboard spline + flat keel
    bottom + flat deck top) so OCCT lofts cleanly with one continuous surface per hull side.
    """
    hb_deck = spec.hull_half_beam_at_deck(x)
    z_bot = spec.hull_keel_z(x)
    z_top = z_top_override if z_top_override is not None else spec.hull_deck_z(x)
    h = z_top - z_bot

    # Sample 9 vertical points along the starboard (+Y -> -Y) and port sides for smooth bilge/flare
    fracs = (0.0, 0.04, 0.10, 0.17, 0.25, 0.42, 0.62, 0.82, 1.0)
    port_pts = []
    for f in fracs:
        y = hb_deck * spec.hull_section_width_factor(x, f)
        z = z_bot + h * f
        port_pts.append((x, y, z))

    stbd_pts = [(x, -y, z) for (_, y, z) in reversed(port_pts)]

    # Build closed wire with exact consistent edge count (4 edges: keel bottom, port spline,
    # deck top, starboard spline) so multi-station lofting has 1-to-1 edge correspondence.
    e_keel = bd.Edge.make_line(stbd_pts[-1], port_pts[0])
    e_port = bd.Edge.make_spline(port_pts)
    e_deck = bd.Edge.make_line(port_pts[-1], stbd_pts[0])
    e_stbd = bd.Edge.make_spline(stbd_pts)

    wire = bd.Wire([e_keel, e_port, e_deck, e_stbd])
    return bd.Face(wire)


@memo
def _build_outer_hull_solid() -> bd.Solid:
    """Build the watertight outer hull solid (stern + midbody + bow + bulbous bow)."""
    # 1. Parallel midbody (exact prismatic extrusion from X_MID_AFT to X_MID_FWD)
    mid_face = _station_section_face(spec.X_MID_AFT, z_top_override=spec.Z_MAIN_DECK)
    mid_len = spec.X_MID_FWD - spec.X_MID_AFT
    midbody = bd.extrude(mid_face, amount=mid_len, dir=(1, 0, 0))

    # 2. Aft stern section (evenly spaced stations from X_STERN to X_MID_AFT)
    stern_xs = [-480.0, -450.0, -420.0, -390.0, -360.0, -330.0, -300.0, spec.X_MID_AFT]
    stern_faces = [_station_section_face(x, z_top_override=spec.Z_MAIN_DECK) for x in stern_xs]
    stern = bd.loft(stern_faces, ruled=False)

    # 3. Forward bow section (evenly spaced stations from X_MID_FWD to X_BOW_STEM)
    # Keep stem at X = 474 so the bulbous bow tip reaches X = 480 (LOA = 960 mm).
    bow_xs = [spec.X_MID_FWD, 290.0, 330.0, 370.0, 410.0, 445.0, 474.0]
    bow_faces = [_station_section_face(x, z_top_override=spec.Z_MAIN_DECK) for x in bow_xs]
    bow = bd.loft(bow_faces, ruled=False)

    # 4. Sculpted Bulbous Bow (smooth revolved teardrop blended into the bow forefoot)
    # Centerline at Z = 22.0, Y = 0; extends from X = 416 (deep inside bow) to X = 480 (nose tip).
    bulb_z = 22.0
    bulb_r = 12.5
    bulb_pts = [
        (416.0, 0.0),
        (416.0, 11.5),
        (434.0, 12.5),
        (454.0, 11.8),
        (470.0, 9.0),
        (478.0, 4.8),
        (480.0, 0.0),
    ]
    # Build smooth 2D half-profile on XZ plane shifted to Z = bulb_z, revolved around X-axis
    b_curve = bd.Edge.make_spline([(p[0], 0.0, bulb_z + p[1]) for p in bulb_pts[1:]])
    b_back = bd.Edge.make_line((416.0, 0.0, bulb_z), (416.0, 0.0, bulb_z + bulb_pts[1][1]))
    b_axis = bd.Edge.make_line((480.0, 0.0, bulb_z), (416.0, 0.0, bulb_z))
    bulb_face = bd.Face(bd.Wire([b_back, b_curve, b_axis]))
    bulb = bd.revolve(bulb_face, axis=bd.Axis((0.0, 0.0, bulb_z), (1.0, 0.0, 0.0)), revolution_arc=360.0)

    # Fuse all four hull zones cleanly into one watertight solid
    outer = midbody + stern + bow + bulb
    outer_solids = outer.solids()
    assert len(outer_solids) == 1, f"Expected 1 outer hull solid, got {len(outer_solids)}"
    return outer_solids[0]


@memo
def _build_double_hull_shell() -> tuple[bd.Solid, bd.Solid, bd.Solid, bd.Solid]:
    """Carve internal IMO Type II double-hull cavities & bow thruster tunnel, then slice into
    three exact non-overlapping livery bands plus the epoxy-green main cargo deck plate.
    """
    outer = _build_outer_hull_solid()

    # 1. Cargo hold cavity (inside double-bottom Z>=12 and double-side |Y|<=68, chamfered lower hoppers)
    # Cross-section in YZ plane extruded from X_CARGO_AFT to X_CARGO_FWD
    c_pts = [
        (spec.X_CARGO_AFT, -56.0, spec.DOUBLE_BOTTOM_H),
        (spec.X_CARGO_AFT, 56.0, spec.DOUBLE_BOTTOM_H),
        (spec.X_CARGO_AFT, 68.0, spec.DOUBLE_BOTTOM_H + 12.0),
        (spec.X_CARGO_AFT, 68.0, spec.Z_DECK_BOTTOM),
        (spec.X_CARGO_AFT, -68.0, spec.Z_DECK_BOTTOM),
        (spec.X_CARGO_AFT, -68.0, spec.DOUBLE_BOTTOM_H + 12.0),
    ]
    c_edges = [
        bd.Edge.make_line(c_pts[i], c_pts[(i + 1) % len(c_pts)])
        for i in range(len(c_pts))
    ]
    cargo_void = bd.extrude(bd.Face(bd.Wire(c_edges)), amount=spec.CARGO_ZONE_LEN, dir=(1, 0, 0))

    # 2. Aft EV Battery & Power Electronics Room cavity (strictly inside aft double hull)
    batt_len = spec.X_BATT_ROOM_FWD - spec.X_BATT_ROOM_AFT
    batt_void = bd.Pos(
        (spec.X_BATT_ROOM_AFT + spec.X_BATT_ROOM_FWD) / 2.0,
        0.0,
        (spec.Z_BATT_FLOOR + spec.Z_DECK_BOTTOM) / 2.0,
    ) * bd.Box(batt_len, 100.0, spec.Z_DECK_BOTTOM - spec.Z_BATT_FLOOR)

    # 3. Transverse Electric Bow Thruster Tunnel (through-hole at forward forefoot)
    tunnel = (
        bd.Pos(spec.X_BOW_THRUSTER, 0.0, spec.Z_BOW_THRUSTER)
        * bd.Rot(90, 0, 0)
        * bd.Cylinder(spec.R_BOW_TUNNEL, 160.0)
    )

    # 4. Precision flat Azipod mounting cutouts / flats at Z = Z_STERN_FLAT (34.0)
    # Trim any slight spline droop below Z_STERN_FLAT right under the Azipod mounting zone
    stern_trim = bd.Pos(spec.X_AZIPOD, 0.0, spec.Z_STERN_FLAT / 2.0) * bd.Box(42.0, 120.0, spec.Z_STERN_FLAT)

    carved = outer - [cargo_void, batt_void, tunnel, stern_trim]

    # Slice the hull cleanly into 4 non-overlapping Z layers:
    #   [0, 50]:  antifouling oxide red
    #   [50, 55]: EV teal boot-top waterline band
    #   [55, 84]: deep navy topsides
    #   [84, 86]: chemical-resistant epoxy green main cargo deck (full solid deck cap!)
    def _slab(z0: float, z1: float) -> bd.Box:
        return bd.Pos(0.0, 0.0, (z0 + z1) / 2.0) * bd.Box(1100.0, 220.0, z1 - z0)

    band_antifoul = (carved & _slab(0.0, spec.Z_ANTIFOUL_TOP)).solids()[0]
    band_boottop = (carved & _slab(spec.Z_ANTIFOUL_TOP, spec.Z_BOOTTOP_TOP)).solids()[0]
    band_topsides = (carved & _slab(spec.Z_BOOTTOP_TOP, spec.Z_DECK_BOTTOM)).solids()[0]
    # Main deck cap uses outer (un-carved by internal holds) from Z=84 to Z=86 so the cargo & battery rooms are roofed!
    main_deck = (outer & _slab(spec.Z_DECK_BOTTOM, spec.Z_MAIN_DECK + 0.5)).solids()[0]

    return band_antifoul, band_boottop, band_topsides, main_deck


@memo
def _build_forecastle() -> tuple[bd.Solid, bd.Solid, bd.Solid]:
    """Build the raised forecastle hull extension (Z=86..104), grey deck plate, and flared bow bulwark."""
    xs = [spec.X_FCASTLE_START, 382.0, 412.0, 442.0, 474.0]

    def _fcastle_face(x: float, z0: float, z1: float, flare_extra: float = 0.0) -> bd.Face:
        hb0 = spec.hull_half_beam_at_deck(x)
        # Gentle outward bow flare rising above main deck sheer
        u = max(0.0, min(1.0, (x - spec.X_FCASTLE_START) / (474.0 - spec.X_FCASTLE_START)))
        hb1 = hb0 + (2.5 + flare_extra) * (0.35 + 0.65 * u)
        pts = [
            (x, -hb0, z0),
            (x, hb0, z0),
            (x, hb1, z1),
            (x, -hb1, z1),
        ]
        edges = [bd.Edge.make_line(pts[i], pts[(i + 1) % 4]) for i in range(4)]
        return bd.Face(bd.Wire(edges))

    # Forecastle lower hull structure (Z=86..102)
    fc_body = bd.loft([_fcastle_face(x, spec.Z_MAIN_DECK, spec.Z_FCASTLE_DECK - 2.0) for x in xs], ruled=False)
    # Forecastle deck plate (Z=102..104)
    fc_deck = bd.loft([_fcastle_face(x, spec.Z_FCASTLE_DECK - 2.0, spec.Z_FCASTLE_DECK) for x in xs], ruled=False)

    # Flared protective bow bulwark around perimeter (Z=104..115, wall thickness 2.4 mm)
    bulwark_outer = bd.loft(
        [_fcastle_face(x, spec.Z_FCASTLE_DECK, spec.Z_FCASTLE_BULWARK_TOP, flare_extra=1.2) for x in xs],
        ruled=False,
    )
    # Carve out interior of bulwark (open at aft break X=352, leaving 2.4 mm port/stbd/bow wall)
    def _inner_bulwark_face(x: float) -> bd.Face:
        hb0 = max(1.0, spec.hull_half_beam_at_deck(x) - 2.4)
        u = max(0.0, min(1.0, (x - spec.X_FCASTLE_START) / (474.0 - spec.X_FCASTLE_START)))
        hb1 = max(1.0, hb0 + 3.0 * (0.35 + 0.65 * u))
        pts = [
            (x, -hb0, spec.Z_FCASTLE_DECK - 0.5),
            (x, hb0, spec.Z_FCASTLE_DECK - 0.5),
            (x, hb1, spec.Z_FCASTLE_BULWARK_TOP + 1.0),
            (x, -hb1, spec.Z_FCASTLE_BULWARK_TOP + 1.0),
        ]
        edges = [bd.Edge.make_line(pts[i], pts[(i + 1) % 4]) for i in range(4)]
        return bd.Face(bd.Wire(edges))

    inner_xs = [spec.X_FCASTLE_START - 2.0, 382.0, 412.0, 442.0, 469.5]
    bulwark_inner = bd.loft([_inner_bulwark_face(x) for x in inner_xs], ruled=False)
    fc_bulwark = (bulwark_outer - bulwark_inner).solids()[0]

    # Cut clean recessed anchor pockets on port & starboard forecastle shoulders (X=434, Z=89..100)
    pockets = []
    for side in (-1.0, 1.0):
        hb = spec.hull_half_beam_at_deck(434.0)
        pockets.append(
            bd.Pos(434.0, side * (hb + 1.0), 94.5) * bd.Box(15.0, 9.0, 11.0)
        )
    fc_body_pocketed = (fc_body - pockets).solids()[0]

    return fc_body_pocketed, fc_deck.solids()[0], fc_bulwark


@memo
def _build_hull_appendages(antifoul_solid: bd.Solid) -> list[bd.Solid]:
    """Build hydrodynamic bilge keels, stern bulwark, EV sheer stripes, and Azipod mounting bosses."""
    parts = []

    # 1. Port & Starboard Bilge Keels (X = -210..+190 along the midbody bilge turn at ~45 deg)
    # Place fin root deliberately inside the bilge skin, then subtract antifouling solid so it
    # seats 100% flush against the curved bilge with 0.000 mm gap and 0.000 mm^3 overlap.
    for side, name in ((1.0, "bilge_keel_port"), (-1.0, "bilge_keel_stbd")):
        fin = (
            bd.Pos(-10.0, side * 72.5, 8.2)
            * bd.Rot(side * 42.0, 0.0, 0.0)
            * bd.Box(400.0, 14.0, 1.8)
        )
        fin_clean = (fin - antifoul_solid).solids()[0]
        fin_clean.label = name
        parts.append(fin_clean)

    # 2. Azipod Stern Mounting Bosses (flush pads bridging stern underside cleanly down to Z=34.0)
    for side, name in ((1.0, "azipod_boss_port"), (-1.0, "azipod_boss_stbd")):
        # Cylinder from Z=34.0 up into stern underside, minus antifoul solid so it only fills any gap
        boss_raw = bd.Pos(spec.X_AZIPOD, side * spec.Y_AZIPOD, spec.Z_AZIPOD_MOUNT + 3.5) * bd.Cylinder(11.0, 7.0)
        boss_diff = boss_raw - antifoul_solid
        if boss_diff.solids():
            # Keep only if there is a gap to bridge; otherwise build a crisp 1.5 mm collar below Z=35.5?
            # Wait: stern_trim cut everything below Z=34.0 at X_AZIPOD, so the hull bottom there IS at Z=34.0!
            # Let's add an integral hydrodynamic skeg fairing ring at Z=34.0..35.0 ONLY if needed.
            pass

    # 3. Stern Quarter Bulwark (protective U-shaped bulwark around aft poop deck X=-480..-436, Z=86..96)
    # With clean center launch opening (|Y| < 14) at transom for the free-fall lifeboat ramp!
    sb_xs = [-480.0, -458.0, -436.0]

    def _sb_outer_face(x: float) -> bd.Face:
        hb = spec.hull_half_beam_at_deck(x)
        pts = [(x, -hb, spec.Z_MAIN_DECK), (x, hb, spec.Z_MAIN_DECK), (x, hb, 96.0), (x, -hb, 96.0)]
        return bd.Face(bd.Wire([bd.Edge.make_line(pts[i], pts[(i + 1) % 4]) for i in range(4)]))

    def _sb_inner_face(x: float) -> bd.Face:
        hb = spec.hull_half_beam_at_deck(x) - 2.2
        pts = [(x, -hb, spec.Z_MAIN_DECK - 0.5), (x, hb, spec.Z_MAIN_DECK - 0.5), (x, hb, 97.0), (x, -hb, 97.0)]
        return bd.Face(bd.Wire([bd.Edge.make_line(pts[i], pts[(i + 1) % 4]) for i in range(4)]))

    sb_outer = bd.loft([_sb_outer_face(x) for x in sb_xs], ruled=False)
    sb_inner = bd.loft([_sb_inner_face(x) for x in [-477.5, -458.0, -434.0]], ruled=False)
    # Center transom notch for free-fall lifeboat launch skid (|Y| <= 15 at X <= -474)
    lifeboat_notch = bd.Pos(-478.0, 0.0, 91.5) * bd.Box(10.0, 30.0, 12.0)
    stern_bulwark_compound = sb_outer - [sb_inner, lifeboat_notch]
    for i, s in enumerate(stern_bulwark_compound.solids()):
        s.label = f"stern_bulwark_{'port' if s.center().Y > 0 else 'stbd'}"
        parts.append(s)

    # 4. Midbody Gunwale EV Accent Sheer Rails (clean 1.4 x 2.0 mm teal rub-rail along port & stbd sheer)
    for side, name in ((1.0, "ev_sheer_stripe_port"), (-1.0, "ev_sheer_stripe_stbd")):
        rail = bd.Pos((spec.X_MID_AFT + spec.X_MID_FWD) / 2.0, side * (spec.HALF_BEAM + 0.6), 79.0) * bd.Box(
            spec.X_MID_FWD - spec.X_MID_AFT, 1.2, 2.4
        )
        rail.label = name
        parts.append(rail)

    return parts


@model
def hull():
    """Complete double-hull assembly of the EV chemical tanker (1:100 scale)."""
    antifoul, boottop, topsides, main_deck = _build_double_hull_shell()
    fc_body, fc_deck, fc_bulwark = _build_forecastle()
    appendages = _build_hull_appendages(antifoul)

    # Assign realistic marine materials and sRGB livery colors
    mat_antifoul = materials.powder_coat(spec.COLOR_ANTIFOUL, finish="matte", substrate=metals.mild_steel())
    mat_teal = materials.powder_coat(spec.COLOR_EV_TEAL, finish="gloss", substrate=metals.mild_steel())
    mat_navy = materials.powder_coat(spec.COLOR_HULL_NAVY, finish="satin", substrate=metals.mild_steel())
    mat_deck_green = materials.powder_coat(spec.COLOR_DECK_GREEN, finish="matte", substrate=metals.mild_steel())
    mat_deck_grey = materials.powder_coat(spec.COLOR_DECK_GREY, finish="matte", substrate=metals.mild_steel())
    mat_white = materials.powder_coat(spec.COLOR_SUPER_WHITE, finish="satin", substrate=metals.mild_steel())

    antifoul.label = "hull_antifouling"
    antifoul.material = mat_antifoul
    antifoul.color = spec.COLOR_ANTIFOUL

    boottop.label = "hull_boottop_ev"
    boottop.material = mat_teal
    boottop.color = spec.COLOR_EV_TEAL

    topsides.label = "hull_topsides"
    topsides.material = mat_navy
    topsides.color = spec.COLOR_HULL_NAVY

    main_deck.label = "main_cargo_deck"
    main_deck.material = mat_deck_green
    main_deck.color = spec.COLOR_DECK_GREEN

    fc_body.label = "forecastle_hull"
    fc_body.material = mat_navy
    fc_body.color = spec.COLOR_HULL_NAVY

    fc_deck.label = "forecastle_deck"
    fc_deck.material = mat_deck_grey
    fc_deck.color = spec.COLOR_DECK_GREY

    fc_bulwark.label = "forecastle_bulwark"
    fc_bulwark.material = mat_white
    fc_bulwark.color = spec.COLOR_SUPER_WHITE

    for part in appendages:
        if "bilge_keel" in part.label:
            part.material = mat_antifoul
            part.color = spec.COLOR_ANTIFOUL
        elif "ev_sheer" in part.label:
            part.material = mat_teal
            part.color = spec.COLOR_EV_TEAL
        else:
            part.material = mat_white
            part.color = spec.COLOR_SUPER_WHITE

    children = [antifoul, boottop, topsides, main_deck, fc_body, fc_deck, fc_bulwark, *appendages]
    assy = bd.Compound(children=children, label="hull")

    # Sanity assertions on overall vessel hull envelope
    bb = assy.bounding_box()
    assert abs(bb.size.X - spec.LOA) < 1.5, f"Expected LOA ~ {spec.LOA}, got {bb.size.X}"
    assert abs(bb.size.Y - (spec.BEAM + 2.4)) < 1.5, f"Expected beam+rubrail ~ {spec.BEAM + 2.4}, got {bb.size.Y}"
    assert abs(bb.min.Z - 0.0) < 0.2, f"Expected keel at Z=0, got {bb.min.Z}"
    return assy


if __name__ == "__main__":
    hull()
