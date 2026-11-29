"""Hydrodynamic Ro-Ro hull, bulbous bow, hollow multi-deck garage, and internal ramps.

Constructs the E-RoRo 140 hull in cleanly mating horizontal paint/structural bands:
  - hull_antifoul (0.0 -> 5.8 m): Underwater hull with pram stern overhang, bilge keels,
    centerline stern skeg, bulbous bow, and twin transverse bow thruster tunnels.
  - hull_boottop  (5.8 -> 6.5 m): White waterline boot-topping belt.
  - hull_navy     (6.5 -> 11.4 m): Marine navy lower hull topside with portal cutouts.
  - garage_shell  (11.4 -> 22.8 m): Glacier-white enclosed multi-deck vehicle garage with
    aerodynamic bow flare, upper shoulder tumblehome, ventilation louvers, lifeboat alcoves,
    and weather deck roof slab.
  - Internal Decks 1-4, centerline structural casing/pillars, sloped internal vehicle ramps
    (Deck 2 -> 3 and Deck 3 -> 4), and cyan EV exterior livery trim.
"""

import math
import build123d as bd
from bd_materials import metals, plastics
from cad import model
from cad.build123d import memo

import spec as S

M = S.M


def _lerp(a: float, b: float, t: float) -> float:
    return a + (b - a) * t


def _piecewise(z_m: float, table: list[tuple[float, float]]) -> float:
    if z_m <= table[0][0]:
        return table[0][1]
    if z_m >= table[-1][0]:
        return table[-1][1]
    for i in range(len(table) - 1):
        z0, v0 = table[i]
        z1, v1 = table[i + 1]
        if z0 <= z_m <= z1:
            t = (z_m - z0) / (z1 - z0)
            return _lerp(v0, v1, t)
    return table[-1][1]


# Longitudinal and transverse hull form control tables (elevation in metres)
_X_AFT_TABLE = [
    (0.0, -40.0),
    (1.2, -43.0),
    (2.6, -46.5),
    (4.0, -50.0),
    (5.0, -55.0),
    (5.45, -67.4),
    (5.8, -68.0),
    (22.8, -68.0),
]

_X_FWD_TABLE = [
    (0.0, 56.5),
    (1.2, 59.8),
    (2.6, 62.2),
    (4.0, 63.5),
    (5.8, 64.8),
    (6.5, 65.2),
    (8.8, 66.4),
    (11.4, 67.6),
    (15.0, 68.7),
    (19.2, 69.5),
    (22.2, 69.0),
    (22.8, 68.6),
]

_BEAM_FACTOR_TABLE = [
    (0.0, 0.76),
    (0.6, 0.88),
    (1.4, 0.96),
    (2.4, 1.00),
    (19.2, 1.00),
    (22.2, 0.965),
    (22.8, 0.955),
]

_TRANSOM_FACTOR_TABLE = [
    (0.0, 0.36),
    (2.6, 0.54),
    (4.5, 0.72),
    (5.45, 0.88),
    (5.8, 0.90),
    (8.8, 0.94),
    (11.4, 0.96),
    (19.2, 0.96),
    (22.8, 0.92),
]

_BOW_FULLNESS_TABLE = [
    (0.0, 0.42),
    (2.6, 0.48),
    (5.8, 0.56),
    (11.4, 0.68),
    (19.2, 0.78),
    (22.8, 0.76),
]


def _waterline_face(z_m: float, inset_m: float = 0.0, aft_inset_m: float = 0.0, fwd_inset_m: float = 0.0) -> bd.Face:
    """Build a smooth, symmetric closed horizontal waterline Face at z_m (metres).

    All sections share identical segment counts and anticlockwise (+Z normal) winding
    so lofting between any subset of sections produces fair, twist-free B-rep surfaces.
    """
    x_aft = _piecewise(z_m, _X_AFT_TABLE) + aft_inset_m
    x_fwd = _piecewise(z_m, _X_FWD_TABLE) - fwd_inset_m
    hb = max(1.0, (S.HALF_BEAM / M) * _piecewise(z_m, _BEAM_FACTOR_TABLE) - inset_m)
    transom_y = max(0.8, hb * _piecewise(z_m, _TRANSOM_FACTOR_TABLE))
    bow_full = _piecewise(z_m, _BOW_FULLNESS_TABLE)

    # Longitudinal shoulder stations
    x_aft_shoulder = max(x_aft + 4.0, -44.0)
    x_fwd_shoulder = min(x_fwd - 8.0, 34.0)
    nose_r = max(0.45, min(1.35, hb * 0.11))

    # Build starboard side (+X forward, -Y starboard) from transom to bow tip (anticlockwise in XY)
    # 1. Aft run (5 sampled spline points from transom to aft shoulder)
    aft_pts = []
    for i in range(5):
        t = i / 4.0
        s = 3 * t * t - 2 * t * t * t
        px = _lerp(x_aft, x_aft_shoulder, t)
        py = -_lerp(transom_y, hb, s)
        aft_pts.append((px * M, py * M))

    # 2. Forward entrance curve (6 sampled spline points from fwd shoulder to rounded stem nose)
    bow_pts = []
    x_bow_end = x_fwd - nose_r
    for i in range(6):
        t = i / 5.0
        px = _lerp(x_fwd_shoulder, x_bow_end, t)
        # Smooth super-elliptic / power bow entry curve
        u = 1.0 - t
        # Blend quadratic nose taper with fullness
        width_frac = math.sin(u * math.pi / 2.0) ** (1.45 - 0.65 * bow_full)
        py = -max(nose_r, hb * width_frac)
        bow_pts.append((px * M, py * M))

    # Build closed anticlockwise wire on plane at Z = z_m * M
    # Order: Transom port->stbd, Stbd aft spline, Stbd midbody line, Stbd bow spline,
    #        Bow nose arc (stbd->tip->port), Port bow spline, Port midbody line, Port aft spline.
    z = z_m * M
    stbd_transom = bd.Vector(aft_pts[0][0], aft_pts[0][1], z)
    port_transom = bd.Vector(aft_pts[0][0], -aft_pts[0][1], z)
    stbd_aft_sh = bd.Vector(aft_pts[-1][0], aft_pts[-1][1], z)
    port_aft_sh = bd.Vector(aft_pts[-1][0], -aft_pts[-1][1], z)
    stbd_fwd_sh = bd.Vector(bow_pts[0][0], bow_pts[0][1], z)
    port_fwd_sh = bd.Vector(bow_pts[0][0], -bow_pts[0][1], z)
    stbd_nose = bd.Vector(bow_pts[-1][0], bow_pts[-1][1], z)
    port_nose = bd.Vector(bow_pts[-1][0], -bow_pts[-1][1], z)
    bow_tip = bd.Vector(x_fwd * M, 0.0, z)

    stbd_aft_vecs = [bd.Vector(x, y, z) for x, y in aft_pts]
    stbd_bow_vecs = [bd.Vector(x, y, z) for x, y in bow_pts]
    port_bow_vecs = [bd.Vector(x, -y, z) for x, y in reversed(bow_pts)]
    port_aft_vecs = [bd.Vector(x, -y, z) for x, y in reversed(aft_pts)]

    edges = [
        bd.Edge.make_line(port_transom, stbd_transom),
        bd.Edge.make_spline(stbd_aft_vecs),
        bd.Edge.make_line(stbd_aft_sh, stbd_fwd_sh),
        bd.Edge.make_spline(stbd_bow_vecs),
        bd.Edge.make_three_point_arc(stbd_nose, bow_tip, port_nose),
        bd.Edge.make_spline(port_bow_vecs),
        bd.Edge.make_line(port_fwd_sh, port_aft_sh),
        bd.Edge.make_spline(port_aft_vecs),
    ]
    wire = bd.Wire(edges)
    return bd.Face(wire)


def _loft_band(z_levels: list[float], inset_m: float = 0.0, aft_inset_m: float = 0.0, fwd_inset_m: float = 0.0, ruled: bool = False) -> bd.Solid:
    faces = [_waterline_face(z, inset_m=inset_m, aft_inset_m=aft_inset_m, fwd_inset_m=fwd_inset_m) for z in z_levels]
    return bd.loft(faces, ruled=ruled)


def _build_bulbous_bow() -> bd.Solid:
    """Smooth integrated naval bulbous bow protruding cleanly ~4.5 m past lower stem to X = +69.5 m."""
    # Revolved teardrop profile blended smoothly into lower bow forefoot (Z = 0.25 -> 4.35 m)
    z_c = 2.30 * M
    pts = [
        (55.0 * M, 0.0),
        (55.0 * M, 2.00 * M),
        (60.0 * M, 2.05 * M),
        (64.5 * M, 1.90 * M),
        (67.4 * M, 1.48 * M),
        (68.9 * M, 0.85 * M),
        (69.5 * M, 0.0),
    ]
    spline_pts = [bd.Vector(x, r, 0) for x, r in pts[1:]]
    e_back = bd.Edge.make_line(bd.Vector(pts[0][0], 0, 0), bd.Vector(pts[1][0], pts[1][1], 0))
    e_top = bd.Edge.make_spline(spline_pts, tangents=(bd.Vector(1, 0, 0), bd.Vector(0, -1, 0)))
    e_axis = bd.Edge.make_line(bd.Vector(pts[-1][0], 0, 0), bd.Vector(pts[0][0], 0, 0))
    face = bd.Face(bd.Wire([e_back, e_top, e_axis]))
    bulb = bd.revolve(face, axis=bd.Axis.X, revolution_arc=360)
    bulb = bd.Pos(0, 0, z_c) * bulb
    return bulb


def _steel_material(color_hex: str, roughness: float = 0.45):
    mat = metals.mild_steel()
    mat.pbr = mat.pbr.override(roughness=roughness, metalness=0.20)
    return mat, color_hex


def _paint_part(shape, label: str, color_hex: str, roughness: float = 0.45, metalness: float = 0.18):
    mat = metals.mild_steel()
    mat.pbr = mat.pbr.override(roughness=roughness, metalness=metalness)
    shape.label = label
    shape.material = mat
    shape.color = color_hex
    return shape


@memo
def _build_hull_bands():
    """Build the four watertight exterior hull bands and trim details."""
    w_in = S.WALL_THICK / M  # 0.70 m side wall thickness
    aft_in = 0.90            # 0.90 m transom structural thickness
    fwd_in = 1.60            # 1.60 m bow collision bulkhead thickness

    # --- 1. Underwater Anti-Fouling Hull (0.0 -> 5.8 m) ---
    # Split into main lower hull (0.0 -> 5.0 m) + pram stern counter transition (5.0 -> 5.8 m)
    # for fair hydrodynamic lines without spline overshoot!
    lower_main = _loft_band([0.0, 0.8, 1.8, 3.2, 5.0], ruled=False)
    lower_pram = _loft_band([5.0, 5.45, 5.8], ruled=True)
    antifoul = lower_main + lower_pram

    # Fuse bulbous bow
    bulb = _build_bulbous_bow()
    antifoul = antifoul + bulb

    # Centerline stern skeg (hydrodynamic directional stability between twin Azipods)
    # Runs from X = -42 m to -57.5 m, Z = 0.15 m to 5.4 m (clears twin Azipods at Y = ±5.4 m!)
    skeg_pts = [
        (-42.0 * M, 0.15 * M),
        (-56.5 * M, 0.45 * M),
        (-58.0 * M, 2.2 * M),
        (-59.0 * M, 5.3 * M),
        (-42.0 * M, 5.3 * M),
    ]
    skeg_face = bd.Face(bd.Wire.make_polygon([bd.Vector(x, 0, z) for x, z in skeg_pts]))
    skeg = bd.extrude(skeg_face, amount=1.2 * M, both=True)
    # Place center stern skeg symmetrically about Y=0
    antifoul = antifoul + skeg

    # Twin reinforced stern pod mounting bosses descending cleanly under the pram counter
    # at X = AZIPOD_X, Y = ±AZIPOD_Y so the Azipod steering ring seats flat at Z = 4.95 m!
    for y_sign in (1.0, -1.0):
        boss = bd.Pos(S.AZIPOD_X, y_sign * S.AZIPOD_Y, 4.95 * M) * bd.Cylinder(
            radius=1.25 * M,
            height=0.85 * M,
            align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
        )
        antifoul = antifoul + boss

    # Twin bilge keels along parallel midbody (X = -26 m to +22 m)
    for y_sign in (1.0, -1.0):
        bk_angle = 38.0 if y_sign > 0 else -38.0
        # Positioned along lower bilge turn (Y ≈ ±11.25 m, Z ≈ 0.85 m)
        bk = (
            bd.Pos(-2.0 * M, y_sign * 11.25 * M, 0.85 * M)
            * bd.Rot(bk_angle, 0, 0)
            * bd.Box(46.0 * M, 0.90 * M, 0.22 * M)
        )
        antifoul = antifoul + bk

    # Hollow Deck 1 Lower Hold inside underwater hull (Z = 2.8 -> 5.8 m)
    # Keep solid aft of X = -44 m (pram machinery space) and solid double-bottom below Z = 2.8 m!
    hold_lower_cut = bd.Pos(-6.0 * M, 0.0, 2.8 * M) * bd.Box(
        76.0 * M,
        2.0 * (S.INNER_HALF_BEAM - 0.6 * M),
        3.2 * M,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    antifoul = antifoul - hold_lower_cut

    # Cut twin transverse bow thruster tunnels completely through the forward hull
    tunnel_cuts = []
    for bx in (S.BOW_THRUSTER_X1, S.BOW_THRUSTER_X2):
        cyl = (
            bd.Pos(bx, 0.0, S.BOW_THRUSTER_Z)
            * bd.Rot(90, 0, 0)
            * bd.Cylinder(radius=S.BOW_THRUSTER_D / 2.0, height=22.0 * M)
        )
        tunnel_cuts.append(cyl)
    antifoul = antifoul - tunnel_cuts
    _paint_part(antifoul, "hull_antifoul", S.COLOR_ANTIFOUL, roughness=0.55, metalness=0.12)

    # --- 2. Waterline Boot-Topping Band (5.8 -> 6.5 m) ---
    boottop_outer = _loft_band([5.8, 6.5], ruled=True)
    boottop_inner = _loft_band([5.75, 6.55], inset_m=w_in, aft_inset_m=aft_in, fwd_inset_m=fwd_in, ruled=True)
    boottop = boottop_outer - boottop_inner
    _paint_part(boottop, "hull_boottop", S.COLOR_BOOT_TOP, roughness=0.35, metalness=0.10)

    # --- 3. Marine Navy Hull Topside (6.5 -> 11.4 m) ---
    navy_outer = _loft_band([6.5, 8.8, 11.4], ruled=True)
    navy_inner = _loft_band([6.45, 8.8, 11.45], inset_m=w_in, aft_inset_m=aft_in, fwd_inset_m=fwd_in, ruled=True)
    navy = navy_outer - navy_inner

    # Portal cutout tools (shared by navy and garage_shell)
    stern_portal_cut = bd.Pos(S.X_STERN + 0.2 * M, 0.0, S.DECK2_Z) * bd.Box(
        3.5 * M,
        S.STERN_PORTAL_W,
        S.STERN_PORTAL_H,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    side_portal_cut = bd.Pos(S.SIDE_RAMP_X, -S.HALF_BEAM + 0.2 * M, S.DECK2_Z) * bd.Box(
        S.SIDE_PORTAL_W,
        3.0 * M,
        S.SIDE_PORTAL_H,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    # Recessed bow anchor hawsepipe pockets (port & stbd)
    hawse_cuts = []
    for y_sign in (1.0, -1.0):
        # Hull half-beam around X=58 m, Z=10.0 m is ~6.3 m
        hc = bd.Pos(57.5 * M, y_sign * 6.5 * M, 10.2 * M) * bd.Rot(0, 0, y_sign * -24) * bd.Box(
            2.6 * M, 1.4 * M, 2.2 * M
        )
        hawse_cuts.append(hc)

    navy = navy - [stern_portal_cut, side_portal_cut]
    _paint_part(navy, "hull_navy", S.COLOR_HULL_NAVY, roughness=0.40, metalness=0.22)

    # --- 4. Glacier-White Enclosed Multi-Deck Garage Shell (11.4 -> 22.8 m) ---
    garage_outer = _loft_band([11.4, 14.5, 19.2, 22.2, 22.8], ruled=True)
    # Hollow interior from 11.35 m up to 22.2 m (leaving solid 0.6 m weather deck roof 22.2 -> 22.8 m!)
    garage_inner = _loft_band([11.35, 14.5, 19.2, 22.2], inset_m=w_in, aft_inset_m=aft_in, fwd_inset_m=fwd_in, ruled=True)
    garage = garage_outer - garage_inner

    # Cut upper portions of stern ramp portal & starboard side ramp portal
    garage_cuts = [stern_portal_cut, side_portal_cut]

    # Cut modern horizontal cargo-hold ventilation louver recesses along parallel midbody flanks
    # (Clean recessed architectural openings on Decks 3 & 4 flanks, X = -38 -> +10 m, clear of lifeboat alcove at X=20..31 m)
    for y_sign in (1.0, -1.0):
        for x_slot in (-38, -26, -14, -2, 10):
            # Deck 3 vent slot (Z = 16.5 -> 17.3 m)
            slot3 = bd.Pos(x_slot * M, y_sign * (S.HALF_BEAM - 0.15 * M), 16.9 * M) * bd.Box(
                8.8 * M, 0.55 * M, 0.80 * M
            )
            # Deck 4 vent slot (Z = 20.5 -> 21.15 m)
            slot4 = bd.Pos(x_slot * M, y_sign * (S.HALF_BEAM - 0.25 * M), 20.85 * M) * bd.Box(
                8.8 * M, 0.70 * M, 0.65 * M
            )
            garage_cuts.extend([slot3, slot4])

        # Recessed lifeboat alcove on upper side (X = 20.0 -> 31.0 m, Z = 18.95 -> 22.05 m)
        alcove = bd.Pos(25.5 * M, y_sign * (S.HALF_BEAM - 0.55 * M), 20.50 * M) * bd.Box(
            11.0 * M, 1.8 * M, 3.1 * M
        )
        garage_cuts.append(alcove)

    # Recessed Megawatt Shore-Charging (MCS) bay pocket on Starboard parallel aft flank (X = -40 m, Z = 12.2..14.8 m)
    mcs_pocket = bd.Pos(-40.0 * M, -S.HALF_BEAM + 0.12 * M, 13.5 * M) * bd.Box(
        6.0 * M, 0.65 * M, 2.6 * M
    )
    garage_cuts.append(mcs_pocket)

    garage = garage - garage_cuts
    _paint_part(garage, "garage_shell", S.COLOR_GARAGE_WHITE, roughness=0.35, metalness=0.12)

    return antifoul, boottop, navy, garage


@memo
def _build_internal_decks():
    """Build internal vehicle decks (Decks 2, 3, 4), sloped internal ramps, and structural casing."""
    deck_inset = S.WALL_THICK / M + 0.04   # 40 mm clean assembly clearance to inner hull wall
    aft_in = 0.94
    fwd_in = 1.65

    # --- Deck 2: Main Heavy Vehicle Deck (Z = 8.2 -> 8.8 m) ---
    d2_face = _waterline_face(8.2, inset_m=deck_inset, aft_inset_m=aft_in, fwd_inset_m=fwd_in)
    deck2 = bd.extrude(d2_face, amount=S.DECK2_SLAB)
    _paint_part(deck2, "deck_2_main", S.COLOR_DECK_GREY, roughness=0.72, metalness=0.15)

    # --- Deck 3: Upper Vehicle Deck (Z = 14.0 -> 14.5 m) ---
    # Cut rectangular opening on Port side (X = -26 m -> +4 m, Y = +4.4 -> +9.8 m) for Internal Ramp 2->3
    d3_face = _waterline_face(14.0, inset_m=deck_inset, aft_inset_m=aft_in, fwd_inset_m=fwd_in)
    deck3 = bd.extrude(d3_face, amount=S.DECK3_SLAB)
    ramp23_cut = bd.Pos(-11.0 * M, 7.1 * M, 13.9 * M) * bd.Box(
        30.0 * M, 5.4 * M, 0.8 * M, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    deck3 = deck3 - ramp23_cut
    _paint_part(deck3, "deck_3_upper", S.COLOR_DECK_GREY, roughness=0.72, metalness=0.15)

    # --- Deck 4: Top Car Deck (Z = 18.6 -> 19.0 m) ---
    # Cut rectangular opening on Starboard side (X = +6 m -> +30 m, Y = -9.8 -> -4.4 m) for Internal Ramp 3->4
    d4_face = _waterline_face(18.6, inset_m=deck_inset, aft_inset_m=aft_in, fwd_inset_m=fwd_in)
    deck4 = bd.extrude(d4_face, amount=S.DECK4_SLAB)
    ramp34_cut = bd.Pos(18.0 * M, -7.1 * M, 18.5 * M) * bd.Box(
        24.0 * M, 5.4 * M, 0.7 * M, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    deck4 = deck4 - ramp34_cut
    _paint_part(deck4, "deck_4_top", S.COLOR_DECK_GREY, roughness=0.72, metalness=0.15)

    # --- Internal Fixed Ramp: Deck 2 (X=-26, Z=8.8) -> Deck 3 (X=+4, Z=14.5) ---
    r23_pts = [
        (-26.0 * M, S.DECK2_Z),
        (4.0 * M, S.DECK3_Z),
        (4.0 * M, S.DECK3_Z - 0.35 * M),
        (-24.2 * M, S.DECK2_Z),
    ]
    r23_face = bd.Face(bd.Wire.make_polygon([bd.Vector(x, 0, z) for x, z in r23_pts]))
    ramp_2_to_3 = bd.Pos(0, 7.1 * M, 0) * bd.extrude(r23_face, amount=2.5 * M, both=True)
    _paint_part(ramp_2_to_3, "internal_ramp_2_to_3", S.COLOR_RAMP_STEEL, roughness=0.65, metalness=0.25)

    # --- Internal Fixed Ramp: Deck 3 (X=+6, Z=14.5) -> Deck 4 (X=+30, Z=19.0) ---
    r34_pts = [
        (6.0 * M, S.DECK3_Z),
        (30.0 * M, S.DECK4_Z),
        (30.0 * M, S.DECK4_Z - 0.32 * M),
        (7.7 * M, S.DECK3_Z),
    ]
    r34_face = bd.Face(bd.Wire.make_polygon([bd.Vector(x, 0, z) for x, z in r34_pts]))
    ramp_3_to_4 = bd.Pos(0, -7.1 * M, 0) * bd.extrude(r34_face, amount=2.5 * M, both=True)
    _paint_part(ramp_3_to_4, "internal_ramp_3_to_4", S.COLOR_RAMP_STEEL, roughness=0.65, metalness=0.25)

    # --- Centerline Structural Pillars (Clear of vehicle lanes, spanning between decks) ---
    pillars = []
    # Place clean centerline pillar rows on Decks 2, 3, 4 (skipping aft stern entrance area X < -34 m!)
    for i, px in enumerate((-32.0, -18.0, -4.0, 10.0, 24.0, 38.0)):
        # Deck 2 -> 3 pillar
        p2 = bd.Pos(px * M, 0.0, S.DECK2_Z) * bd.Box(
            0.55 * M, 0.55 * M, (S.DECK3_Z - S.DECK3_SLAB) - S.DECK2_Z,
            align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
        )
        _paint_part(p2, f"pillar_d2_{i}", S.COLOR_SAFETY_YELLOW, roughness=0.45, metalness=0.20)
        pillars.append(p2)

        # Deck 3 -> 4 pillar
        p3 = bd.Pos(px * M, 0.0, S.DECK3_Z) * bd.Box(
            0.48 * M, 0.48 * M, (S.DECK4_Z - S.DECK4_SLAB) - S.DECK3_Z,
            align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
        )
        _paint_part(p3, f"pillar_d3_{i}", S.COLOR_SAFETY_YELLOW, roughness=0.45, metalness=0.20)
        pillars.append(p3)

        # Deck 4 -> Weather Deck pillar
        p4 = bd.Pos(px * M, 0.0, S.DECK4_Z) * bd.Box(
            0.42 * M, 0.42 * M, (S.WEATHER_DECK_Z - S.WEATHER_DECK_SLAB) - S.DECK4_Z,
            align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
        )
        _paint_part(p4, f"pillar_d4_{i}", S.COLOR_SAFETY_YELLOW, roughness=0.45, metalness=0.20)
        pillars.append(p4)

    # --- Signature EV Cyan Exterior Livery Stripes (Parallel midbody flanks, zero overlap!) ---
    stripes = []
    for side_name, y_sign in (("port", 1.0), ("stbd", -1.0)):
        # Upper cyan stripe along Z = 11.55 -> 12.15 m (parallel midbody X = -44 -> +34 m)
        # Split on starboard around side ramp opening (X = 8.6 -> 15.4 m)!
        if y_sign > 0:
            segs = [(-44.0, 34.0)]
        else:
            # Leave clean clearance around starboard side ramp hoist posts at X = 8.11..8.59 & 15.41..15.89 m
            segs = [(-44.0, 8.05), (15.95, 34.0)]
        for k, (x0, x1) in enumerate(segs):
            length = (x1 - x0) * M
            xc = (x0 + x1) * 0.5 * M
            st = bd.Pos(xc, y_sign * (S.HALF_BEAM + 0.04 * M), 11.85 * M) * bd.Box(
                length, 0.08 * M, 0.55 * M
            )
            _paint_part(st, f"ev_stripe_{side_name}_{k}", S.COLOR_EV_CYAN, roughness=0.28, metalness=0.15)
            stripes.append(st)

        # Upper sheer accent stripe just below the tumblehome shoulder (Z = 18.95 m)
        top_st = bd.Pos(-5.0 * M, y_sign * (S.HALF_BEAM + 0.04 * M), 18.95 * M) * bd.Box(
            78.0 * M, 0.08 * M, 0.35 * M
        )
        _paint_part(top_st, f"ev_top_stripe_{side_name}", S.COLOR_EV_CYAN, roughness=0.28, metalness=0.15)
        stripes.append(top_st)

    # --- Stern & Side Portal Structural Coaming Frames ---
    # Stern portal surround frame (sits flush on aft transom around opening)
    st_top = bd.Pos(S.X_STERN - 0.12 * M, 0.0, S.DECK2_Z + S.STERN_PORTAL_H + 0.25 * M) * bd.Box(
        0.24 * M, S.STERN_PORTAL_W + 1.0 * M, 0.50 * M
    )
    _paint_part(st_top, "stern_portal_lintel", S.COLOR_HULL_NAVY, roughness=0.42, metalness=0.25)

    # Side portal lintel neatly spanning between side hoist posts (X = 8.65..15.35 m)
    sd_top = bd.Pos(S.SIDE_RAMP_X, -S.HALF_BEAM - 0.10 * M, S.DECK2_Z + S.SIDE_PORTAL_H + 0.22 * M) * bd.Box(
        S.SIDE_PORTAL_W - 0.10 * M, 0.20 * M, 0.44 * M
    )
    _paint_part(sd_top, "side_portal_lintel", S.COLOR_HULL_NAVY, roughness=0.42, metalness=0.25)

    return [deck2, deck3, deck4, ramp_2_to_3, ramp_3_to_4, st_top, sd_top] + pillars + stripes


@model
def hull():
    """Complete watertight Ro-Ro hull shell, multi-deck interior, internal ramps, and EV livery."""
    antifoul, boottop, navy, garage = _build_hull_bands()
    interior = _build_internal_decks()
    comp = bd.Compound(children=[antifoul, boottop, navy, garage] + interior, label="hull")

    # Verify principal dimensions directly on built geometry
    bb = comp.bounding_box()
    assert abs(bb.size.X - S.LOA) < 500.0, f"Hull LOA mismatch: {bb.size.X}"
    assert abs(bb.size.Y - (S.BEAM + 0.16 * M)) < 500.0, f"Hull beam mismatch: {bb.size.Y}"
    assert abs(bb.size.Z - S.WEATHER_DECK_Z) < 100.0, f"Hull depth mismatch: {bb.size.Z}"
    return comp


if __name__ == "__main__":
    hull()
