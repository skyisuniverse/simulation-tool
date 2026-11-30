"""Double-hull vessel geometry for the E-Cryo 120 EV Liquefied Gas Carrier.

Builds the parametric lofted double-hull as a unified watertight solid with:
  - Sweeping 24-deg raked naval bow stem and smooth revolved bulbous bow
  - Rising stern counter with centerline directional skeg & twin Azipod bossings
  - Midbody hydrodynamic bilge keels & twin transverse electric bow thruster tunnels
  - Three circular cryogenic cargo hold wells & under-deck EV battery vault cavity
  - Recessed bow anchor pockets, raised flared forecastle with storm breakwater,
    perimeter steel bulwarks, and cargo hold coaming collars
  - Crisp per-face marine paint bands (antifouling red, white boot-top, navy
    topsides, electric-cyan EV sheer stripe, anti-skid slate weather deck, and
    dark structural steel hold interiors) with zero overlapping Z-slice solids.
"""

from __future__ import annotations

import math
import build123d as bd
from cad import model
from cad.build123d import materials, memo, paint

from lib.params import (
    AZIPOD_MOUNT_Z,
    AZIPOD_X,
    AZIPOD_Y,
    BOW_THRUSTER_R,
    BOW_THRUSTER_XS,
    BOW_THRUSTER_Z,
    BULWARK_H,
    BULWARK_T,
    COL_ANTIFOULING,
    COL_BOOTTOP,
    COL_DARK_STEEL,
    COL_DECK_SLATE,
    COL_EV_CYAN,
    COL_HULL_NAVY,
    DOUBLE_BOTTOM_H,
    HALF_BEAM,
    MANIFOLD_X,
    TANKS,
    X_BOW_DECK,
    X_BULB_TIP,
    X_FORECASTLE_AFT,
    X_STERN,
    Z_BOOTTOP_TOP,
    Z_DRAFT,
    Z_EV_STRIPE_BOT,
    Z_EV_STRIPE_TOP,
    Z_FORECASTLE_DECK,
    Z_MAIN_DECK,
    apply_finish,
    hull_half_beam_at,
    marine_steel,
    stern_keel_z,
)

HOLD_WELL_CLEARANCE = 420.0
COAMING_H = 680.0
COAMING_T = 360.0

# Loft extends slightly past X_BOW_DECK so the raked stem cutter trims a crisp edge
X_BOW_RAW = 60_600.0

# Under-deck aft EV battery & propulsion power vault cavity
VAULT_X_AFT = -41_000.0
VAULT_X_FWD = -32_200.0
VAULT_HALF_W = 6_200.0
VAULT_Z_BOT = 4_200.0
VAULT_Z_TOP = 10_600.0


def _raked_stem_cutter() -> bd.Solid:
    """Volume strictly forward of the sweeping 24-deg raked naval bow stem.

    Starts at Z=4,550 (just above the bulbous bow top) and sweeps forward along
    a graceful curved stem line to X=60,150 at the forecastle bulwark tip.
    Used identically on hull, forecastle, and bow bulwark for a seamless stem.
    """
    pts = [
        bd.Vector(54_600.0, 0.0, 4_550.0),
        bd.Vector(55_850.0, 0.0, 6_200.0),
        bd.Vector(57_400.0, 0.0, 9_000.0),
        bd.Vector(58_600.0, 0.0, Z_MAIN_DECK),
        bd.Vector(59_700.0, 0.0, Z_FORECASTLE_DECK),
        bd.Vector(60_250.0, 0.0, Z_FORECASTLE_DECK + BULWARK_H + 400.0),
    ]
    stem_curve = bd.Edge.make_spline(pts)
    p_top_fwd = bd.Vector(64_000.0, 0.0, Z_FORECASTLE_DECK + BULWARK_H + 400.0)
    p_bot_fwd = bd.Vector(64_000.0, 0.0, 4_550.0)
    e_top = bd.Edge.make_line(pts[-1], p_top_fwd)
    e_front = bd.Edge.make_line(p_top_fwd, p_bot_fwd)
    e_bot = bd.Edge.make_line(p_bot_fwd, pts[0])
    face = bd.Face(bd.Wire([stem_curve, e_top, e_front, e_bot]))
    return bd.extrude(face, amount=14_000.0, both=True)


def _section_face_yz(x: float, z_top: float) -> bd.Face:
    """Symmetric transverse hull cross-section at station X with paint-band breaks.

    Every station has identical 12-edge topology:
      - 5 starboard exterior edges split at exact horizontal paint Z bands
        (Z_MAIN_DECK -> Z_EV_STRIPE_TOP -> Z_EV_STRIPE_BOT -> Z_BOOTTOP_TOP ->
         Z_DRAFT -> flat-bottom bilge corner)
      - 1 dead-flat horizontal keel bottom edge at exact stern_keel_z(x)
      - 5 matching port exterior edges up to Z_MAIN_DECK
      - 1 straight weather deck closing line
    """
    z_bot = min(stern_keel_z(x), Z_DRAFT - 450.0)
    plane = bd.Plane.YZ.offset(x)

    # Underwater bilge-to-waterline curve sampled by angle along the quarter-ellipse
    # bilge (theta = 0..90 deg) plus mid-side and waterline points -> zero undershoot
    z_bilge_top = min(z_bot + 2_500.0, Z_DRAFT - 120.0)
    port_uw: list[tuple[float, float]] = []
    for deg in (0.0, 22.5, 45.0, 67.5, 90.0):
        rad = math.radians(deg)
        z = z_bot + (z_bilge_top - z_bot) * (1.0 - math.cos(rad))
        y = max(hull_half_beam_at(x, z), 90.0)
        port_uw.append((y, z))
    # Mid-draft and waterline points above bilge turn
    z_mid = (z_bilge_top + Z_DRAFT) / 2.0
    port_uw.append((max(hull_half_beam_at(x, z_mid), 90.0), z_mid))
    port_uw.append((max(hull_half_beam_at(x, Z_DRAFT), 90.0), Z_DRAFT))

    def _p(y: float, z: float) -> bd.Vector:
        return plane.from_local_coords((y, z))

    # Port points at each paint band Z datum
    # Subtle 12-25 mm strake offsets prevent OCCT from unifying coplanar parallel-midbody
    # side faces so the white boot-top and EV cyan sheer strake stay unbroken end-to-end.
    p_uw_3d = [_p(y, z) for y, z in port_uw]
    p_draft = p_uw_3d[-1]
    p_bt = _p(max(hull_half_beam_at(x, Z_BOOTTOP_TOP) + 12.0, 90.0), Z_BOOTTOP_TOP)
    p_ev0 = _p(max(hull_half_beam_at(x, Z_EV_STRIPE_BOT) + 12.0, 90.0), Z_EV_STRIPE_BOT)
    p_ev1 = _p(max(hull_half_beam_at(x, Z_EV_STRIPE_TOP) + 32.0, 90.0), Z_EV_STRIPE_TOP)
    p_deck = _p(max(hull_half_beam_at(x, z_top) + 12.0, 90.0), z_top)

    # Starboard mirrored points
    s_uw_3d = [_p(-y, z) for y, z in reversed(port_uw)]
    s_draft = s_uw_3d[0]
    s_bt = _p(-max(hull_half_beam_at(x, Z_BOOTTOP_TOP) + 12.0, 90.0), Z_BOOTTOP_TOP)
    s_ev0 = _p(-max(hull_half_beam_at(x, Z_EV_STRIPE_BOT) + 12.0, 90.0), Z_EV_STRIPE_BOT)
    s_ev1 = _p(-max(hull_half_beam_at(x, Z_EV_STRIPE_TOP) + 32.0, 90.0), Z_EV_STRIPE_TOP)
    s_deck = _p(-max(hull_half_beam_at(x, z_top) + 12.0, 90.0), z_top)

    # Underwater bilge splines with tangent continuity into the dead-flat bottom
    t_p_top = (p_uw_3d[-1] - p_uw_3d[-2]).normalized()
    t_s_top = (s_uw_3d[1] - s_uw_3d[0]).normalized()
    e_s_uw = bd.Edge.make_spline(s_uw_3d, tangents=(t_s_top, bd.Vector(0, 1, 0)))
    e_p_uw = bd.Edge.make_spline(p_uw_3d, tangents=(bd.Vector(0, 1, 0), t_p_top))

    edges = [
        # Starboard top down to bilge corner
        bd.Edge.make_line(s_deck, s_ev1),
        bd.Edge.make_line(s_ev1, s_ev0),
        bd.Edge.make_line(s_ev0, s_bt),
        bd.Edge.make_line(s_bt, s_draft),
        e_s_uw,
        # Dead-flat bottom keel
        bd.Edge.make_line(s_uw_3d[-1], p_uw_3d[0]),
        # Port bilge corner up to sheer
        e_p_uw,
        bd.Edge.make_line(p_draft, p_bt),
        bd.Edge.make_line(p_bt, p_ev0),
        bd.Edge.make_line(p_ev0, p_ev1),
        bd.Edge.make_line(p_ev1, p_deck),
        # Main deck closing line
        bd.Edge.make_line(p_deck, s_deck),
    ]
    return bd.Face(bd.Wire(edges))


def _hull_stations() -> list[float]:
    """Station X coordinates from stern transom to forward bow loft extent.

    Bow stations straddle the transverse bow thruster tunnels (43,500 and 46,500)
    with >650 mm clearance from every station seam edge.
    """
    stations: list[float] = []
    # Stern run: -58,000 to -26,000 every 2 m
    for i in range(17):
        stations.append(X_STERN + i * 2_000.0)
    # Parallel midbody: -24,000 to +24,000 every 6 m
    for x in (-24_000.0, -18_000.0, -12_000.0, -6_000.0, 0.0, 6_000.0, 12_000.0, 18_000.0, 24_000.0):
        stations.append(x)
    # Bow entrance: +26,000 to X_BOW_RAW (trimmed cleanly by raked stem cutter)
    stations.extend(
        [
            26_000.0, 28_000.0, 30_000.0, 32_000.0, 34_000.0,
            36_000.0, 38_000.0, 40_000.0, 42_000.0,
            45_000.0, 48_000.0,
            50_500.0, 53_000.0, 55_500.0, 58_000.0, X_BOW_RAW,
        ]
    )
    return stations


@memo
def _build_main_hull_solid() -> bd.Solid:
    """Build the unified main hull solid (below Z_MAIN_DECK) with appendages & cavities."""
    # 1. Lofted bare hull shell with explicit paint-band edges
    faces = [_section_face_yz(x, Z_MAIN_DECK) for x in _hull_stations()]
    hull = bd.loft(faces, ruled=True)

    # 2. Trim sweeping 24-deg raked bow stem BEFORE adding the bulbous bow nose
    hull = hull - _raked_stem_cutter()

    # 3. Smooth revolved bulbous bow (teardrop nose along X axis at Z=2,500)
    bulb_z = 2_500.0
    bulb_r = 2_000.0
    bulb_x0 = 46_500.0
    outer_pts = [
        bd.Vector(bulb_x0, 0.0, bulb_z + bulb_r * 0.85),
        bd.Vector(51_000.0, 0.0, bulb_z + bulb_r * 0.96),
        bd.Vector(55_500.0, 0.0, bulb_z + bulb_r),
        bd.Vector(58_700.0, 0.0, bulb_z + bulb_r * 0.90),
        bd.Vector(60_850.0, 0.0, bulb_z + bulb_r * 0.54),
        bd.Vector(X_BULB_TIP, 0.0, bulb_z),
    ]
    e_back = bd.Edge.make_line(bd.Vector(bulb_x0, 0.0, bulb_z), outer_pts[0])
    e_curve = bd.Edge.make_spline(
        outer_pts,
        tangents=(bd.Vector(1, 0, 0.04), bd.Vector(0, 0, -1)),
    )
    e_axis = bd.Edge.make_line(outer_pts[-1], bd.Vector(bulb_x0, 0.0, bulb_z))
    bulb_face = bd.Face(bd.Wire([e_back, e_curve, e_axis]))
    bulb = bd.revolve(bulb_face, axis=bd.Axis((0, 0, bulb_z), (1, 0, 0)), revolution_arc=360)
    hull = hull + bulb

    # 4. Centerline directional stern skeg (protrudes cleanly under rising stern counter)
    skeg_profile = bd.Face(
        bd.Wire.make_polygon(
            [
                bd.Vector(-46_200.0, 0.0, 1_100.0),
                bd.Vector(-29_000.0, 0.0, 200.0),
                bd.Vector(-29_000.0, 0.0, 2_800.0),
                bd.Vector(-46_200.0, 0.0, 5_600.0),
            ],
            close=True,
        )
    )
    skeg = bd.extrude(skeg_profile, amount=420.0, both=True)
    hull = hull + skeg

    # 5. Twin Azipod mounting bossings (flat circular underside at exact AZIPOD_MOUNT_Z)
    boss_r = 1_150.0
    boss_h = 1_650.0
    for sign in (1.0, -1.0):
        boss = (
            bd.Pos(AZIPOD_X, sign * AZIPOD_Y, AZIPOD_MOUNT_Z)
            * bd.Cylinder(
                radius=boss_r,
                height=boss_h,
                align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
            )
        )
        hull = hull + boss

    # 6. Twin midbody hydrodynamic bilge keels (X = -22,000 to +22,000)
    for sign in (1.0, -1.0):
        bk = (
            bd.Pos(0.0, sign * 10_080.0, 820.0)
            * bd.Rot(-45.0 * sign, 0.0, 0.0)
            * bd.Box(44_000.0, 540.0, 140.0)
        )
        hull = hull + bk

    # 7. Carve internal cavities & tunnels in one batched cut
    cut_tools: list[bd.Shape] = []

    # 7a. Three circular cryogenic cargo hold wells (down to DOUBLE_BOTTOM_H)
    for _name, tx, tr, _tz in TANKS:
        r_well = tr + HOLD_WELL_CLEARANCE
        well = (
            bd.Pos(tx, 0.0, DOUBLE_BOTTOM_H)
            * bd.Cylinder(
                radius=r_well,
                height=Z_MAIN_DECK - DOUBLE_BOTTOM_H + 500.0,
                align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
            )
        )
        cut_tools.append(well)

    # 7b. Aft under-deck EV battery & propulsion power vault cavity
    vault = bd.Pos(
        (VAULT_X_AFT + VAULT_X_FWD) / 2.0,
        0.0,
        (VAULT_Z_BOT + VAULT_Z_TOP) / 2.0,
    ) * bd.Box(
        VAULT_X_FWD - VAULT_X_AFT,
        2.0 * VAULT_HALF_W,
        VAULT_Z_TOP - VAULT_Z_BOT,
    )
    cut_tools.append(vault)

    # 7c. Twin transverse electric bow thruster tunnels
    for bx in BOW_THRUSTER_XS:
        tunnel = (
            bd.Pos(bx, 0.0, BOW_THRUSTER_Z)
            * bd.Rot(90.0, 0.0, 0.0)
            * bd.Cylinder(radius=BOW_THRUSTER_R, height=26_000.0)
        )
        cut_tools.append(tunnel)

    # 7d. Port & starboard recessed anchor pockets on flared bow topsides
    for sign in (1.0, -1.0):
        ax = 50_000.0
        az = 9_400.0
        ay = hull_half_beam_at(ax, az)
        pocket = (
            bd.Pos(ax, sign * (ay - 150.0), az)
            * bd.Rot(0.0, 0.0, -sign * 19.5)
            * bd.Box(2_100.0, 1_150.0, 2_200.0)
        )
        cut_tools.append(pocket)

    hull = hull - cut_tools
    solids = hull.solids()
    assert len(solids) == 1, f"Expected single main hull solid, got {len(solids)}"
    return solids[0]


def _paint_main_hull(hull_solid: bd.Solid) -> bd.Solid:
    """Paint crisp exterior marine zones, slate deck, and dark steel interior wells."""
    mat_navy = materials.powder_coat(COL_HULL_NAVY, finish="satin")
    mat_red = materials.powder_coat(COL_ANTIFOULING, finish="matte")
    mat_white = materials.powder_coat(COL_BOOTTOP, finish="satin")
    mat_cyan = materials.powder_coat(COL_EV_CYAN, finish="gloss")
    mat_deck = materials.powder_coat(COL_DECK_SLATE, finish="matte")
    mat_dark = materials.powder_coat(COL_DARK_STEEL, finish="matte")

    hull_solid.label = "hull_main"
    hull_solid.material = mat_navy

    red_faces = []
    white_faces = []
    cyan_faces = []
    deck_faces = []
    dark_faces = []

    for f in hull_solid.faces():
        c = f.center()
        n = f.normal_at()
        bb = f.bounding_box()

        # Main weather deck top planar faces (Z == Z_MAIN_DECK, facing +Z)
        if abs(c.Z - Z_MAIN_DECK) < 15.0 and n.Z > 0.95:
            deck_faces.append(f)
            continue

        # Interior cargo hold well walls & floor
        in_hold = False
        for _name, tx, tr, _tz in TANKS:
            r_well = tr + HOLD_WELL_CLEARANCE
            dist = math.hypot(c.X - tx, c.Y)
            if dist <= r_well + 60.0 and c.Z < Z_MAIN_DECK - 5.0 and c.Z >= DOUBLE_BOTTOM_H - 30.0:
                in_hold = True
                break
        if in_hold:
            dark_faces.append(f)
            continue

        # Interior aft battery vault walls
        if (
            VAULT_X_AFT - 30.0 <= c.X <= VAULT_X_FWD + 30.0
            and abs(c.Y) <= VAULT_HALF_W + 30.0
            and VAULT_Z_BOT - 30.0 <= c.Z <= VAULT_Z_TOP + 30.0
        ):
            dark_faces.append(f)
            continue

        # Bow thruster tunnel cylindrical bore walls only (never exterior hull skin)
        if f.geom_type == bd.GeomType.CYLINDER:
            in_tunnel = False
            for bx in BOW_THRUSTER_XS:
                if math.hypot(c.X - bx, c.Z - BOW_THRUSTER_Z) <= BOW_THRUSTER_R + 40.0:
                    in_tunnel = True
                    break
            if in_tunnel:
                dark_faces.append(f)
                continue

        # Exterior horizontal paint bands (exact Z bounds from lofted band edges)
        if bb.max.Z <= Z_DRAFT + 15.0:
            red_faces.append(f)
        elif bb.min.Z >= Z_DRAFT - 15.0 and bb.max.Z <= Z_BOOTTOP_TOP + 15.0:
            white_faces.append(f)
        elif bb.min.Z >= Z_EV_STRIPE_BOT - 15.0 and bb.max.Z <= Z_EV_STRIPE_TOP + 15.0:
            cyan_faces.append(f)

    if red_faces:
        paint(hull_solid, red_faces, mat_red)
    if white_faces:
        paint(hull_solid, white_faces, mat_white)
    if cyan_faces:
        paint(hull_solid, cyan_faces, mat_cyan)
    if deck_faces:
        paint(hull_solid, deck_faces, mat_deck)
    if dark_faces:
        paint(hull_solid, dark_faces, mat_dark)
    return hull_solid


@memo
def _build_forecastle_solid() -> bd.Solid:
    """Build the flared raised forecastle solid trimmed by the exact raked bow stem."""
    xs = [X_FORECASTLE_AFT + i * 2_100.0 for i in range(12)]
    xs[-1] = X_BOW_RAW

    faces: list[bd.Face] = []
    for x in xs:
        y_bot = max(hull_half_beam_at(x, Z_MAIN_DECK), 180.0)
        y_mid = max(hull_half_beam_at(x, (Z_MAIN_DECK + Z_FORECASTLE_DECK) / 2.0), 180.0)
        y_top = max(hull_half_beam_at(x, Z_FORECASTLE_DECK), 180.0)
        plane = bd.Plane.YZ.offset(x)
        pts = [
            plane.from_local_coords((-y_top, Z_FORECASTLE_DECK)),
            plane.from_local_coords((-y_mid, (Z_MAIN_DECK + Z_FORECASTLE_DECK) / 2.0)),
            plane.from_local_coords((-y_bot, Z_MAIN_DECK)),
            plane.from_local_coords((y_bot, Z_MAIN_DECK)),
            plane.from_local_coords((y_mid, (Z_MAIN_DECK + Z_FORECASTLE_DECK) / 2.0)),
            plane.from_local_coords((y_top, Z_FORECASTLE_DECK)),
        ]
        faces.append(bd.Face(bd.Wire.make_polygon(pts, close=True)))

    fc = bd.loft(faces, ruled=True) - _raked_stem_cutter()
    solids = fc.solids()
    assert len(solids) == 1, f"Expected single forecastle solid, got {len(solids)}"
    return solids[0]


def _build_bow_bulwark() -> bd.Solid:
    """Curved protective steel bulwark around the forecastle perimeter, raked at stem."""
    xs = [X_FORECASTLE_AFT + i * 2_100.0 for i in range(12)]
    xs[-1] = X_BOW_RAW

    def _plan_wire(inset: float) -> bd.Wire:
        port_pts = []
        stbd_pts = []
        for x in xs:
            y = max(hull_half_beam_at(x, Z_FORECASTLE_DECK) - inset, 60.0)
            port_pts.append(bd.Vector(x, y, Z_FORECASTLE_DECK))
            stbd_pts.append(bd.Vector(x, -y, Z_FORECASTLE_DECK))
        return bd.Wire.make_polygon(stbd_pts + list(reversed(port_pts)), close=True)

    ring_face = bd.Face(_plan_wire(0.0)) - bd.Face(_plan_wire(BULWARK_T))
    bulwark = bd.extrude(ring_face, amount=BULWARK_H, dir=(0, 0, 1))
    # Open aft edge of forecastle and apply identical raked bow stem trim
    aft_open = bd.Pos(X_FORECASTLE_AFT + 150.0, 0.0, Z_FORECASTLE_DECK + BULWARK_H / 2.0) * bd.Box(
        900.0, 22_000.0, BULWARK_H + 200.0
    )
    bulwark = bulwark - [aft_open, _raked_stem_cutter()]
    return bulwark.solids()[0]


def _build_forecastle_breakwater() -> bd.Solid:
    """Swept V-shaped steel storm breakwater across the aft forecastle deck."""
    bw_h = 1_550.0
    bw_t = 340.0
    # V-apex points forward (+X) on centerline at X = 42,200; wings sweep aft to X = 39,200
    pts_outer = [
        bd.Vector(39_200.0, -7_200.0, Z_FORECASTLE_DECK),
        bd.Vector(42_200.0, 0.0, Z_FORECASTLE_DECK),
        bd.Vector(39_200.0, 7_200.0, Z_FORECASTLE_DECK),
        bd.Vector(39_200.0 - bw_t, 7_200.0 - 120.0, Z_FORECASTLE_DECK),
        bd.Vector(42_200.0 - bw_t * 1.15, 0.0, Z_FORECASTLE_DECK),
        bd.Vector(39_200.0 - bw_t, -7_200.0 + 120.0, Z_FORECASTLE_DECK),
    ]
    face = bd.Face(bd.Wire.make_polygon(pts_outer, close=True))
    return bd.extrude(face, amount=bw_h, dir=(0, 0, 1))


def _build_stern_bulwark() -> bd.Solid:
    """Curved protective steel bulwark around the aft mooring deck perimeter."""
    xs = [X_STERN + i * 1_600.0 for i in range(6)]  # -58,000 to -50,000

    def _plan_wire(inset: float) -> bd.Wire:
        port_pts = []
        stbd_pts = []
        for x in xs:
            y = max(hull_half_beam_at(x, Z_MAIN_DECK) - inset, 100.0)
            port_pts.append(bd.Vector(x, y, Z_MAIN_DECK))
            stbd_pts.append(bd.Vector(x, -y, Z_MAIN_DECK))
        return bd.Wire.make_polygon(list(reversed(stbd_pts)) + port_pts, close=True)

    ring_face = bd.Face(_plan_wire(0.0)) - bd.Face(_plan_wire(BULWARK_T))
    bulwark = bd.extrude(ring_face, amount=BULWARK_H, dir=(0, 0, 1))
    fwd_open = bd.Pos(-50_000.0, 0.0, Z_MAIN_DECK + BULWARK_H / 2.0) * bd.Box(
        800.0, 22_000.0, BULWARK_H + 200.0
    )
    bulwark = bulwark - fwd_open
    return bulwark.solids()[0]


def _build_side_gunwales() -> list[bd.Solid]:
    """Low weather-deck sheer coamings along port and starboard cargo decks."""
    gunwales: list[bd.Solid] = []
    coam_h = 420.0
    coam_t = 260.0
    segments = [
        (-22_000.0, MANIFOLD_X - 3_200.0, (1.0, -1.0)),
        (MANIFOLD_X + 3_200.0, 24_000.0, (1.0, -1.0)),
    ]
    for x0, x1, sides in segments:
        length = x1 - x0
        xc = (x0 + x1) / 2.0
        for sign in sides:
            box = bd.Pos(xc, sign * (HALF_BEAM - coam_t / 2.0), Z_MAIN_DECK) * bd.Box(
                length,
                coam_t,
                coam_h,
                align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
            )
            gunwales.append(box)
    return gunwales


@model
def hull():
    """Complete painted double-hull assembly of the E-Cryo 120 EV Gas Carrier."""
    hull_main = _paint_main_hull(_build_main_hull_solid())

    # Flared forecastle with painted navy sides & anti-skid slate top deck
    fc_solid = _build_forecastle_solid()
    fc_solid.label = "forecastle"
    fc_solid.material = materials.powder_coat(COL_HULL_NAVY, finish="satin")
    fc_top_faces = [
        f for f in fc_solid.faces()
        if abs(f.center().Z - Z_FORECASTLE_DECK) < 15.0 and f.normal_at().Z > 0.95
    ]
    if fc_top_faces:
        paint(fc_solid, fc_top_faces, materials.powder_coat(COL_DECK_SLATE, finish="matte"))

    # Bow bulwark, V-breakwater & stern bulwark
    bow_bulwark = apply_finish(
        _build_bow_bulwark(),
        marine_steel(COL_HULL_NAVY, roughness=0.38, metalness=0.14),
        "bow_bulwark",
    )
    breakwater = apply_finish(
        _build_forecastle_breakwater(),
        marine_steel(COL_HULL_NAVY, roughness=0.40, metalness=0.14),
        "forecastle_breakwater",
    )
    stern_bulwark = apply_finish(
        _build_stern_bulwark(),
        marine_steel(COL_HULL_NAVY, roughness=0.38, metalness=0.14),
        "stern_bulwark",
    )

    # Cargo-deck side gunwale coamings
    gunwale_parts = []
    for idx, g in enumerate(_build_side_gunwales(), start=1):
        gunwale_parts.append(
            apply_finish(
                g,
                marine_steel(COL_HULL_NAVY, roughness=0.38, metalness=0.14),
                f"side_gunwale_{idx}",
            )
        )

    # Three raised circular cargo hold coaming collars around the Moss tank wells
    coaming_parts = []
    for name, tx, tr, _tz in TANKS:
        r_in = tr + HOLD_WELL_CLEARANCE
        r_out = r_in + COAMING_T
        ring = (
            bd.Pos(tx, 0.0, Z_MAIN_DECK)
            * (
                bd.Cylinder(
                    radius=r_out,
                    height=COAMING_H,
                    align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
                )
                - bd.Cylinder(
                    radius=r_in,
                    height=COAMING_H + 100.0,
                    align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
                )
            )
        )
        coaming_parts.append(
            apply_finish(
                ring,
                marine_steel(COL_DARK_STEEL, roughness=0.45, metalness=0.22),
                f"hold_coaming_{name}",
            )
        )

    parts = [
        hull_main,
        fc_solid,
        bow_bulwark,
        breakwater,
        stern_bulwark,
        *gunwale_parts,
        *coaming_parts,
    ]
    assembly = bd.Compound(children=parts, label="hull")
    bb = assembly.bounding_box()
    assert abs(bb.size.X - 120_000.0) < 200.0, f"Unexpected LOA: {bb.size.X}"
    assert abs(bb.size.Y - 22_000.0) < 1_200.0, f"Unexpected Beam: {bb.size.Y}"
    assert bb.min.Z >= -2.0, f"Keel dipped below Z=0: {bb.min.Z}"
    return assembly


if __name__ == "__main__":
    hull()
