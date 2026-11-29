"""Hydrodynamic Hull Model for the VOLTA FEEDER 700 EV Container Ship (1:100 scale).

Constructs a faired naval hull with:
  - Parallel midbody, rising aft run for twin electric azipods, transom stern
  - Flared container-ship bow with forward-raked stem, raised forecastle, bulbous bow
  - Central aft directional stabilizer skeg and proud twin azipod mounting bosses
  - Port & starboard anti-roll bilge keels along the parallel midbody
  - Recessed cargo holds (Bays 0-4), dedicated EV battery hold, aft inverter room
  - Transverse bow tunnel thruster ducts (clear of bulbous bow) and anchor pockets
  - Three-zone maritime livery (oxide red lower, electric cyan boot-top, navy freeboard)
  - Side bulwarks, raised cargo hatch coamings, and weather deck tread plating
"""

import math
import build123d as bd
from bd_materials import metals
from cad import model
from cad.build123d import memo

from ship_spec import (
    AZIPOD_HULL_MOUNT_Z,
    AZIPOD_X,
    AZIPOD_Y,
    BEAM,
    BOW_THRUSTER_DIAM,
    BOW_THRUSTER_XS,
    BOW_THRUSTER_Z,
    CARGO_BAYS,
    COAMING_WALL_THK,
    COL_COAMING,
    COL_DECK,
    COL_HULL_BOOT,
    COL_HULL_LOWER,
    COL_HULL_UPPER,
    X_BATT_BAY_AFT,
    X_BATT_BAY_FWD,
    X_BOW_DECK,
    X_BOW_LOFT,
    X_BULB_TIP,
    X_FORECASTLE_START,
    X_MID_AFT,
    X_MID_FWD,
    X_STERN,
    X_SUPER_AFT,
    X_SUPER_FWD,
    Z_BOOT_HIGH,
    Z_BOOT_LOW,
    Z_BULWARK_TOP,
    Z_COAMING_TOP,
    Z_MAIN_DECK,
    Z_TANK_TOP,
    forecastle_deck_z,
    forecastle_half_beam,
    hull_half_beam_at,
    hull_station_params,
    m,
    stem_x_at_z,
)


def _marine_steel(hex_color: str, roughness: float = 0.42, metalness: float = 0.25):
    """Painted marine hull steel finish with authentic steel density."""
    mat = metals.mild_steel()
    mat.pbr = mat.pbr.override(roughness=roughness, metalness=metalness)
    return mat, hex_color


def _section_face(x: float) -> bd.Face:
    """Strictly symmetric YZ cross-section Face at longitudinal station x."""
    z_k, z_kn, z_d, hb_wl, hb_deck, n = hull_station_params(x)
    inv_n = 2.0 / n

    n_half = 8
    port_lower = [(x, 0.0, z_k)]
    for i in range(1, n_half):
        theta = (math.pi / 2.0) * (i / n_half)
        y = hb_wl * (math.sin(theta) ** inv_n)
        z = z_k + (z_kn - z_k) * (1.0 - (math.cos(theta) ** inv_n))
        port_lower.append((x, y, z))
    port_lower.append((x, hb_wl, z_kn))

    stbd_lower = [(x, -y, z) for (_, y, z) in reversed(port_lower)]
    port_bilge = bd.Spline(port_lower, tangents=[(0, 1, 0), (0, 0, 1)])
    stbd_bilge = bd.Spline(stbd_lower, tangents=[(0, 0, -1), (0, 1, 0)])

    n_up = 5
    port_up_pts = []
    stbd_up_pts = []
    for j in range(n_up + 1):
        u = j / n_up
        z = z_kn + (z_d - z_kn) * u
        y = hb_wl + (hb_deck - hb_wl) * (u * u * (3.0 - 2.0 * u))
        port_up_pts.append((x, y, z))
        stbd_up_pts.append((x, -y, z))
    stbd_up_pts.reverse()
    port_upper = bd.Spline(port_up_pts)
    stbd_upper = bd.Spline(stbd_up_pts)

    deck_line = bd.Line((x, hb_deck, z_d), (x, -hb_deck, z_d))
    wire = bd.Wire([stbd_upper, stbd_bilge, port_bilge, port_upper, deck_line])
    return bd.Face(wire)


def _build_forecastle_tier() -> bd.Solid:
    """Smoothly flared raised forecastle tier (X = 404 to 610 mm, Z = 100 to ~126.5 mm)."""
    xs = [m(40.4), m(44.52), m(48.64), m(52.76), m(56.88), X_BOW_LOFT]
    faces = []
    for x in xs:
        hb_bot = hull_half_beam_at(x, Z_MAIN_DECK)
        hb_top = forecastle_half_beam(x)
        z_top = forecastle_deck_z(x)
        z_bot = Z_MAIN_DECK - m(0.10)  # small overlap below Z_MAIN_DECK for manifold fuse
        pts = [
            (x, -hb_top, z_top),
            (x, -hb_bot, z_bot),
            (x,  hb_bot, z_bot),
            (x,  hb_top, z_top),
        ]
        faces.append(bd.Face(bd.Wire.make_polygon(pts)))
    return bd.loft(faces).solid()


def _build_raked_stem_cutter() -> bd.Solid:
    """Flat-raked bow trim tool carving a classic forward-sweeping container-ship stem
    above the bulbous bow top (Z = 42.5 mm cleanly above forecastle sheer Z = 140 mm)."""
    z_lo, z_hi = m(4.25), m(14.0)
    pts_xz = []
    for i in range(9):
        z = z_lo + (z_hi - z_lo) * (i / 8.0)
        pts_xz.append((stem_x_at_z(z), 0.0, z))
    stem_curve = bd.Spline(pts_xz)
    x_far = m(65.0)
    top_line = bd.Line(pts_xz[-1], (x_far, 0.0, z_hi))
    fwd_line = bd.Line((x_far, 0.0, z_hi), (x_far, 0.0, z_lo))
    bot_line = bd.Line((x_far, 0.0, z_lo), pts_xz[0])
    face = bd.Face(bd.Wire([stem_curve, top_line, fwd_line, bot_line]))
    return bd.extrude(face, amount=m(12.0), dir=(0, 1, 0), both=True).solid()


def _build_bulbous_bow() -> bd.Solid:
    """Sleek teardrop hydrodynamic bulbous bow extending from X=490 mm to X_BULB_TIP (626 mm),
    cleanly rooted inside the forefoot and well clear of the bow thruster at X=468 mm."""
    zc = m(2.55)
    r_bulb = m(1.55)
    x_start = m(49.0)
    x_sphere = X_BULB_TIP - r_bulb  # 610.5 mm -> nose tip at 626.0 mm exact

    rot_x = bd.Rot(45.0, 0.0, 0.0) * bd.Rot(0.0, 90.0, 0.0)
    trunk = bd.Pos(x_start, 0.0, zc) * rot_x * bd.Cylinder(
        radius=r_bulb,
        height=(x_sphere - x_start),
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    nose = bd.Pos(x_sphere, 0.0, zc) * bd.Rot(45.0, 0.0, 0.0) * bd.Sphere(radius=r_bulb)
    return (trunk + nose).solid()


def _build_aft_skeg() -> bd.Solid:
    """Centerline hydrodynamic stabilizer skeg between twin azipods."""
    skeg_pts = [
        (m(-53.8), m(1.5)),
        (m(-53.2), m(5.2)),
        (m(-33.0), m(2.6)),
        (m(-34.5), m(1.0)),
        (m(-52.0), m(1.2)),
    ]
    face = bd.Face(bd.Wire.make_polygon([(x, 0.0, z) for (x, z) in skeg_pts]))
    return bd.extrude(face, amount=m(0.42), dir=(0, 1, 0), both=True).solid()


def _build_azipod_bosses() -> list[bd.Solid]:
    """Proud circular hull-bottom mounting pads at Z = AZIPOD_HULL_MOUNT_Z for twin azipods."""
    bosses = []
    for side in (-1.0, 1.0):
        y = side * AZIPOD_Y
        boss = bd.Pos(AZIPOD_X, y, AZIPOD_HULL_MOUNT_Z) * bd.Cylinder(
            radius=m(1.45),
            height=m(2.2),
            align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
        )
        bosses.append(boss)
    return bosses


def _build_bilge_keels() -> list[bd.Solid]:
    """Port and starboard anti-roll bilge keels along the parallel midbody bilge turn."""
    keels = []
    keel_len = m(40.0)
    for side in (-1.0, 1.0):
        blade = bd.Box(keel_len, m(0.90), m(0.16))
        rot_angle = -42.0 * side
        blade = bd.Pos(0.0, side * m(10.18), m(0.62)) * bd.Rot(rot_angle, 0.0, 0.0) * blade
        keels.append(blade)
    return keels


@memo
def _build_unified_hull_solid() -> bd.Solid:
    """Construct complete solid hull with raked bow, bulbous bow, skeg, azipod pads,
    bilge keels, recessed cargo & battery holds, bow thruster tunnels, and anchor pockets."""
    # 1. Parallel midbody exact ruled loft across transverse block stations (avoids multi-hole planar face triangulation artifacts)
    mid_xs = [X_MID_AFT, m(-10.0), m(4.5), m(18.5), X_MID_FWD]
    midbody = bd.loft([_section_face(x) for x in mid_xs], ruled=True).solid()

    # 2. Aft run smooth loft (strictly uniform 40 mm spacing)
    aft_xs = [m(-60.0 + 4.0 * i) for i in range(10)]
    aft_loft = bd.loft([_section_face(x) for x in aft_xs])

    # 3. Forebody single continuous smooth loft (uniform spacing, flat keel Z=0 -> zero seam)
    fwd_xs = [m(24.0 + (37.0 / 7.0) * i) for i in range(8)]
    fwd_loft = bd.loft([_section_face(x) for x in fwd_xs])

    # 4. Raised forecastle tier
    forecastle = _build_forecastle_tier()

    # Fuse local aft and midbody appendages onto their clean loft sections first
    skeg = _build_aft_skeg()
    bosses = _build_azipod_bosses()
    aft_body = aft_loft
    for nm, p in [("skeg", skeg), ("boss_stbd", bosses[0]), ("boss_port", bosses[1])]:
        res = (aft_body + p).solids()
        assert len(res) == 1, f"Aft fuse of {nm} produced {len(res)} solids"
        aft_body = res[0]

    bilge_keels = _build_bilge_keels()
    mid_body = midbody
    for nm, p in [("bilge_stbd", bilge_keels[0]), ("bilge_port", bilge_keels[1])]:
        res = (mid_body + p).solids()
        assert len(res) == 1, f"Midbody fuse of {nm} produced {len(res)} solids"
        mid_body = res[0]

    # Join full hull envelope sequentially, verifying volume increases on every addition
    bulb = _build_bulbous_bow()
    outer = mid_body
    for nm, p in [
        ("aft_body", aft_body),
        ("fwd_loft", fwd_loft),
        ("forecastle", forecastle),
        ("bulb", bulb),
    ]:
        prev_vol = outer.volume
        res = (outer + p).solids()
        assert len(res) == 1, f"Hull fuse of {nm} produced {len(res)} solids"
        assert res[0].volume >= prev_vol * 0.99, f"Fuse of {nm} lost volume: {prev_vol} -> {res[0].volume}"
        outer = res[0]

    # Carve forward-raked container-ship bow stem above bulb top, trim any sub-keel droop < Z=0,
    # and bevel the lower forefoot cleanly up into the underside of the bulbous bow.
    stem_cutter = _build_raked_stem_cutter()
    keel_trim = bd.Pos(0.0, 0.0, -20.0) * bd.Box(
        m(140.0), m(30.0), 20.0,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    forefoot_pts = [
        (m(52.5), 0.0, -2.0),
        (m(62.0), 0.0, -2.0),
        (m(62.0), 0.0, m(1.0)),
        (m(56.5), 0.0, m(1.0)),
    ]
    forefoot_cut = bd.extrude(
        bd.Face(bd.Wire.make_polygon(forefoot_pts)),
        amount=m(6.0), dir=(0, 1, 0), both=True,
    )
    hull_trimmed = (outer - [stem_cutter, keel_trim, forefoot_cut]).solids()
    assert len(hull_trimmed) == 1, f"Stem/keel trim produced {len(hull_trimmed)} solids"
    outer = hull_trimmed[0]

    # 5. Cut recessed holds, battery bay, machinery space, bow thruster tunnels, anchor pockets
    cutouts = []

    for bay_id, x_aft, x_fwd, _, _ in CARGO_BAYS:
        cx = 0.5 * (x_aft + x_fwd)
        hold_len = (x_fwd - x_aft) - m(0.4)
        if bay_id == "bay_0":
            hold_wid = m(10.4)
            hold_z_bot = m(3.2)
        else:
            hold_wid = m(16.0)
            hold_z_bot = Z_TANK_TOP
        cutouts.append(
            bd.Pos(cx, 0.0, hold_z_bot)
            * bd.Box(
                hold_len,
                hold_wid,
                Z_MAIN_DECK - hold_z_bot + m(1.0),
                align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
            )
        )

    # Dedicated EV Battery Bay recess
    batt_cx = 0.5 * (X_BATT_BAY_AFT + X_BATT_BAY_FWD)
    batt_len = (X_BATT_BAY_FWD - X_BATT_BAY_AFT) - m(0.3)
    cutouts.append(
        bd.Pos(batt_cx, 0.0, m(4.2))
        * bd.Box(
            batt_len,
            m(14.8),
            Z_MAIN_DECK - m(4.2) + m(1.0),
            align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
        )
    )

    # Aft EV Powertrain Machinery Compartment (open at Z_MAIN_DECK, capped by superstructure deckhouse)
    mach_cx = 0.5 * (X_SUPER_AFT + X_SUPER_FWD)
    cutouts.append(
        bd.Pos(mach_cx, 0.0, m(5.6))
        * bd.Box(
            m(11.6),
            m(12.6),
            Z_MAIN_DECK - m(5.6) + m(1.0),
            align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
        )
    )

    # Twin transverse Bow Tunnel Thruster Ducts (well clear of bulbous bow!)
    for tx in BOW_THRUSTER_XS:
        tunnel = (
            bd.Pos(tx, 0.0, BOW_THRUSTER_Z)
            * bd.Rot(90.0, 0.0, 0.0)
            * bd.Cylinder(radius=BOW_THRUSTER_DIAM / 2.0, height=BEAM)
        )
        cutouts.append(tunnel)

    # Port & Starboard Recessed Bow Anchor Pockets
    for side in (-1.0, 1.0):
        ax = m(53.2)
        az = m(9.4)
        ay = side * hull_half_beam_at(ax, az)
        pocket = (
            bd.Pos(ax, ay + side * m(0.2), az)
            * bd.Rot(0.0, 0.0, -side * 16.0)
            * bd.Box(m(2.2), m(1.2), m(2.2))
        )
        cutouts.append(pocket)

    hull_cut = outer
    for tool in cutouts:
        res = (hull_cut - tool).solids()
        assert len(res) == 1, f"Cutout step produced {len(res)} solids"
        hull_cut = res[0]
    return hull_cut


def _build_hatch_coamings() -> list[bd.Solid]:
    """Raised steel cargo hatch coamings (Z = 100 to 114 mm) for Bays 0-4 and EV Battery Bay."""
    coamings = []
    h = Z_COAMING_TOP - Z_MAIN_DECK
    wall = COAMING_WALL_THK
    mat, col = _marine_steel(COL_COAMING, roughness=0.45, metalness=0.2)

    for bay_id, x_aft, x_fwd, _, _ in CARGO_BAYS:
        cx = 0.5 * (x_aft + x_fwd)
        inner_len = (x_fwd - x_aft) - m(0.4)
        inner_wid = m(10.4) if bay_id == "bay_0" else m(16.0)
        outer_box = bd.Pos(cx, 0.0, Z_MAIN_DECK) * bd.Box(
            inner_len + 2.0 * wall,
            inner_wid + 2.0 * wall,
            h,
            align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
        )
        inner_box = bd.Pos(cx, 0.0, Z_MAIN_DECK - 0.5) * bd.Box(
            inner_len,
            inner_wid,
            h + 1.0,
            align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
        )
        coaming = (outer_box - inner_box).solid()
        coaming.label = f"coaming_{bay_id}"
        coaming.material = mat
        coaming.color = col
        coamings.append(coaming)

    # Dedicated EV Battery Bay perimeter coaming
    batt_cx = 0.5 * (X_BATT_BAY_AFT + X_BATT_BAY_FWD)
    batt_inner_len = (X_BATT_BAY_FWD - X_BATT_BAY_AFT) - m(0.3)
    batt_inner_wid = m(14.8)
    batt_outer = bd.Pos(batt_cx, 0.0, Z_MAIN_DECK) * bd.Box(
        batt_inner_len + 2.0 * wall,
        batt_inner_wid + 2.0 * wall,
        h,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    batt_inner = bd.Pos(batt_cx, 0.0, Z_MAIN_DECK - 0.5) * bd.Box(
        batt_inner_len,
        batt_inner_wid,
        h + 1.0,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    batt_coaming = (batt_outer - batt_inner).solid()
    batt_coaming.label = "coaming_battery_bay"
    batt_coaming.material = mat
    batt_coaming.color = col
    coamings.append(batt_coaming)

    return coamings


def _build_side_bulwarks() -> list[bd.Solid]:
    """Port and starboard main-deck bulwark walls following the hull sheer line."""
    bulwarks = []
    bulwark_h = Z_BULWARK_TOP - Z_MAIN_DECK
    bulwark_t = m(0.22)
    mat, col = _marine_steel(COL_HULL_UPPER, roughness=0.40, metalness=0.25)

    xs = [m(-59.8), m(-54.0), m(-48.0), m(-42.0), m(-36.0), m(-30.0), m(-24.0), m(24.0), m(29.0), m(34.0), m(39.8)]

    for side, name in ((1.0, "bulwark_port"), (-1.0, "bulwark_stbd")):
        outer_pts = [(x, side * hull_half_beam_at(x, Z_MAIN_DECK)) for x in xs]
        inner_pts = [(x, side * (hull_half_beam_at(x, Z_MAIN_DECK) - bulwark_t)) for x in reversed(xs)]
        poly_pts = outer_pts + inner_pts
        face = bd.Face(bd.Wire.make_polygon([(x, y, Z_MAIN_DECK) for (x, y) in poly_pts]))
        wall = bd.extrude(face, amount=bulwark_h, dir=(0, 0, 1)).solid()
        wall.label = name
        wall.material = mat
        wall.color = col
        bulwarks.append(wall)

    y_transom = hull_half_beam_at(m(-59.8), Z_MAIN_DECK) - bulwark_t
    aft_wall = bd.Pos(m(-59.8), 0.0, Z_MAIN_DECK) * bd.Box(
        bulwark_t,
        2.0 * y_transom,
        bulwark_h,
        align=(bd.Align.MIN, bd.Align.CENTER, bd.Align.MIN),
    )
    aft_wall.label = "bulwark_transom"
    aft_wall.material = mat
    aft_wall.color = col
    bulwarks.append(aft_wall)

    return bulwarks


def _build_deck_walkways() -> list[bd.Solid]:
    """Anti-slip weather deck tread strips along port/starboard corridors and aft deck."""
    plates = []
    mat, col = _marine_steel(COL_DECK, roughness=0.72, metalness=0.15)
    t = m(0.05)

    aft_pad = bd.Pos(m(-56.9), 0.0, Z_MAIN_DECK) * bd.Box(
        m(5.2),
        m(16.2),
        t,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    aft_pad.label = "deck_aft_mooring"
    aft_pad.material = mat
    aft_pad.color = col
    plates.append(aft_pad)

    for side, name in ((1.0, "deck_walkway_port"), (-1.0, "deck_walkway_stbd")):
        walk = bd.Pos(m(-2.0), side * m(9.55), Z_MAIN_DECK) * bd.Box(
            m(56.0),
            m(1.65),
            t,
            align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
        )
        walk.label = name
        walk.material = mat
        walk.color = col
        plates.append(walk)

    return plates


@model
def hull():
    """Complete faired hydrodynamic hull assembly with 3-zone livery, coamings, and bulwarks."""
    solid = _build_unified_hull_solid()

    slab_x = m(140.0)
    slab_y = m(30.0)

    box_lower = bd.Pos(0.0, 0.0, -5.0) * bd.Box(
        slab_x, slab_y, Z_BOOT_LOW + 5.0,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    box_boot = bd.Pos(0.0, 0.0, Z_BOOT_LOW) * bd.Box(
        slab_x, slab_y, Z_BOOT_HIGH - Z_BOOT_LOW,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    box_upper = bd.Pos(0.0, 0.0, Z_BOOT_HIGH) * bd.Box(
        slab_x, slab_y, m(9.0),
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )

    lower_part = (solid & box_lower).solid()
    boot_part = (solid & box_boot).solid()
    upper_part = (solid & box_upper).solid()

    m_low, c_low = _marine_steel(COL_HULL_LOWER, roughness=0.52, metalness=0.12)
    m_boot, c_boot = _marine_steel(COL_HULL_BOOT, roughness=0.28, metalness=0.22)
    m_up, c_up = _marine_steel(COL_HULL_UPPER, roughness=0.38, metalness=0.25)

    lower_part.label = "hull_underwater"
    lower_part.material = m_low
    lower_part.color = c_low

    boot_part.label = "hull_boottop"
    boot_part.material = m_boot
    boot_part.color = c_boot

    upper_part.label = "hull_freeboard"
    upper_part.material = m_up
    upper_part.color = c_up

    bb = solid.bounding_box()
    assert abs(bb.size.X - (X_BULB_TIP - X_STERN)) < 4.0, f"Unexpected hull LOA: {bb.size.X}"
    assert abs(bb.size.Y - BEAM) < 3.0, f"Unexpected hull Beam: {bb.size.Y}"

    children = [lower_part, boot_part, upper_part]
    children.extend(_build_hatch_coamings())
    children.extend(_build_side_bulwarks())
    children.extend(_build_deck_walkways())

    return bd.Compound(children=children, label="hull")


if __name__ == "__main__":
    hull()
