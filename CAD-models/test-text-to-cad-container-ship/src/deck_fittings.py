"""Forward Aerodynamic Bow Windbreak, Anchors & Mooring Deck Fittings (1:100 scale).

Models the functional marine outfitting and eco-aerodynamic bow package of the VOLTA FEEDER 700:
  - Aerodynamic Bow Windbreak / Wave-Deflector Fairing on the forecastle (shielding Bay 0
    containers to cut headwind drag and boost EV range), with EV cyan chevron trim and an
    integrated windward Photovoltaic (PV) Solar Array
  - Twin housed Hall-type stockless bow anchors seated inside the recessed hull anchor pockets
  - Forecastle twin electric anchor windlasses, mooring winches, jackstaff bow navigation mast
  - Aft port electric mooring winch and safety-yellow twin-post mooring bollards (bitts)
"""

import build123d as bd
from bd_materials import metals
from cad import model
from cad.build123d import memo

from ship_spec import (
    COL_DARK_STEEL,
    COL_EV_CYAN,
    COL_HULL_UPPER,
    COL_SAFETY_YELLOW,
    COL_SOLAR_CELL,
    COL_SUPER_WHITE,
    X_FORECASTLE_START,
    Z_MAIN_DECK,
    forecastle_deck_z,
    forecastle_half_beam,
    hull_half_beam_at,
    m,
)


def _painted_steel(hex_color: str, roughness: float = 0.40, metalness: float = 0.25):
    mat = metals.mild_steel()
    mat.pbr = mat.pbr.override(roughness=roughness, metalness=metalness)
    return mat, hex_color


def _build_bow_windbreak() -> bd.Compound:
    """Aerodynamic forward bow windbreak fairing (X = 410..495 mm) seated cleanly on forecastle,
    rising to Z = 166 mm ahead of Bay 0 containers, with EV cyan trim and sloped solar panels."""
    m_w, c_w = _painted_steel(COL_SUPER_WHITE, roughness=0.28, metalness=0.14)
    m_cy, c_cy = _painted_steel(COL_EV_CYAN, roughness=0.22, metalness=0.28)
    m_pv, c_pv = _painted_steel(COL_SOLAR_CELL, roughness=0.18, metalness=0.45)

    # Forecastle deck rises smoothly from Z=122.1 at X=410 to Z=123.6 at X=495.
    # Start plinth cleanly at Z_max(x) + 0.05? No: conform the underside exactly to a straight
    # conservative slope lying strictly >= forecastle_deck_z(x) (forecastle_deck_z is convex t^1.4,
    # so a secant chord from X=410 to X=495 lies 0.1 mm ABOVE the curve! Zero overlap, <0.15 mm flush!).
    x_aft = m(41.0)
    x_mid = m(45.2)
    x_fwd = m(49.6)

    z_bot_aft = forecastle_deck_z(x_aft) + 0.05
    z_bot_mid = forecastle_deck_z(x_mid) + 0.08
    z_bot_fwd = forecastle_deck_z(x_fwd) + 0.05

    # Cross-sections narrowing forward and sloping down gracefully into the forecastle deck
    # Aft section (X=410): wide 132 mm (shields Bay 0 5-wide containers!), top at Z=166 mm
    # Mid section (X=452): width 112 mm, top at Z=150 mm
    # Fwd nose    (X=496): width 78 mm, top at Z=127 mm (blends sleekly into forecastle!)
    def _wb_face(x: float, zb: float, zt: float, hb_bot: float, hb_top: float) -> bd.Face:
        pts = [
            (x, -hb_top, zt),
            (x, -hb_bot, zb),
            (x,  hb_bot, zb),
            (x,  hb_top, zt),
        ]
        return bd.Face(bd.Wire.make_polygon(pts))

    # Straight planar windward roof from (x_aft=410, z=166.0) to (x_fwd=496, z=127.5)
    # Exact collinear mid height: 166.0 - (42/86)*(166.0 - 127.5) = 147.20 mm (exact 24.11 deg!)
    z_top_aft = m(16.6)
    z_top_fwd = m(12.75)
    z_top_mid = z_top_aft + (x_mid - x_aft) / (x_fwd - x_aft) * (z_top_fwd - z_top_aft)

    f_aft = _wb_face(x_aft, z_bot_aft, z_top_aft, m(6.9), m(6.3))
    f_mid = _wb_face(x_mid, z_bot_mid, z_top_mid, m(5.8), m(5.2))
    f_fwd = _wb_face(x_fwd, z_bot_fwd, z_top_fwd, m(4.2), m(3.8))

    fairing = bd.loft([f_aft, f_mid, f_fwd], ruled=True).solid()
    fairing.label = "bow_windbreak_fairing"
    fairing.material, fairing.color = m_w, c_w

    # Crisp EV Electric-Cyan crest cap along the aft aerodynamic crest (Z = 166..168.6 mm)
    crest = bd.Pos(x_aft, 0.0, z_top_aft) * bd.Box(
        m(0.45), m(12.6), m(0.26),
        align=(bd.Align.MIN, bd.Align.CENTER, bd.Align.MIN),
    )
    crest.label = "bow_windbreak_cyan_crest"
    crest.material, crest.color = m_cy, c_cy

    # Angled Solar Panel Array seated flush right onto the planar 24.11 deg sloped windward face
    import math
    slope_deg = math.degrees(math.atan2(z_top_aft - z_top_fwd, x_fwd - x_aft))
    pv_x = 0.5 * (x_aft + x_fwd)
    pv_z = 0.5 * (z_top_aft + z_top_fwd) + 0.05
    pv_panel = (
        bd.Pos(pv_x, 0.0, pv_z)
        * bd.Rot(0.0, slope_deg, 0.0)
        * bd.Box(m(6.4), m(7.8), m(0.14), align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    )
    pv_panel.label = "bow_windbreak_solar_array"
    pv_panel.material, pv_panel.color = m_pv, c_pv

    return bd.Compound(children=[fairing, crest, pv_panel], label="aerodynamic_bow_windbreak")


@memo
def _hall_anchor_solid() -> bd.Solid:
    """Compact forged Hall-type stockless ship anchor built in local frame (center at crown)."""
    crown = bd.Box(m(1.10), m(0.32), m(0.38))
    shank = bd.Pos(0.0, 0.0, m(0.19)) * bd.Cylinder(
        radius=m(0.14), height=m(1.35),
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    flukes = []
    for sx in (-1.0, 1.0):
        fluke_pts = [
            (sx * m(0.25), 0.0, -m(0.15)),
            (sx * m(0.55), 0.0, -m(0.15)),
            (sx * m(0.68), 0.0,  m(1.15)),
            (sx * m(0.42), 0.0,  m(1.30)),
            (sx * m(0.28), 0.0,  m(0.50)),
        ]
        f = bd.extrude(bd.Face(bd.Wire.make_polygon(fluke_pts)), amount=m(0.16), dir=(0, 1, 0), both=True)
        flukes.append(f)
    return (crown + [shank, *flukes]).solid()


def _build_bow_anchors() -> bd.Compound:
    """Housed Port & Starboard Hall anchors seated cleanly inside the bow anchor pockets."""
    anc_proto = _hall_anchor_solid()
    m_dk, c_dk = _painted_steel(COL_DARK_STEEL, roughness=0.52, metalness=0.45)

    anchors = []
    ax = m(53.2)
    az = m(8.62)  # Crown at 84.3..88.1, shank ends cleanly at 101.6 < pocket top 105.0!
    for side_name, side in (("port", 1.0), ("stbd", -1.0)):
        # Pocket in hull.py is centered at ax=532, az=94, rotated -side*16 deg around Z
        ay = side * (hull_half_beam_at(ax, m(9.4)) + m(0.22))
        anc = bd.Pos(ax, ay, az) * bd.Rot(0.0, 0.0, -side * 16.0) * anc_proto
        anc.label = f"bow_anchor_{side_name}"
        anc.material, anc.color = m_dk, c_dk
        anchors.append(anc)
    return bd.Compound(children=anchors, label="bow_anchors")


@memo
def _mooring_winch_solid() -> bd.Solid:
    """Compact electric mooring winch / anchor windlass unit (local Z=0 at baseplate)."""
    base = bd.Box(m(1.6), m(2.4), m(0.24), align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    side_l = bd.Pos(0.0, -m(0.95), m(0.24)) * bd.Box(
        m(1.2), m(0.26), m(1.05), align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    side_r = bd.Pos(0.0, m(0.95), m(0.24)) * bd.Box(
        m(1.2), m(0.26), m(1.05), align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    drum = bd.Pos(0.0, 0.0, m(0.85)) * bd.Rot(90.0, 0.0, 0.0) * bd.Cylinder(
        radius=m(0.46), height=m(1.75)
    )
    motor = bd.Pos(-m(0.45), m(1.10), m(0.55)) * bd.Rot(90.0, 0.0, 0.0) * bd.Cylinder(
        radius=m(0.32), height=m(0.65)
    )
    return (base + [side_l, side_r, drum, motor]).solid()


@memo
def _twin_bollard_solid() -> bd.Solid:
    """Twin-post maritime mooring bollard (bitts) seated at local Z = 0."""
    plate = bd.Box(m(1.1), m(0.55), m(0.12), align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    posts = []
    for dx in (-m(0.30), m(0.30)):
        post = bd.Pos(dx, 0.0, m(0.12)) * bd.Cylinder(
            radius=m(0.15), height=m(0.62), align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
        )
        cap = bd.Pos(dx, 0.0, m(0.74)) * bd.Cylinder(
            radius=m(0.19), height=m(0.10), align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
        )
        posts.extend([post, cap])
    return (plate + posts).solid()


def _build_mooring_and_bow_mast() -> bd.Compound:
    """Forecastle windlasses, aft mooring winch, safety-yellow bollards, and bow jackstaff mast."""
    winch_proto = _mooring_winch_solid()
    bitt_proto = _twin_bollard_solid()

    m_dk, c_dk = _painted_steel(COL_DARK_STEEL, roughness=0.45, metalness=0.40)
    m_yel, c_yel = _painted_steel(COL_SAFETY_YELLOW, roughness=0.32, metalness=0.15)
    m_w, c_w = _painted_steel(COL_SUPER_WHITE, roughness=0.30, metalness=0.18)

    items = []

    # 1. Twin Forecastle Electric Anchor Windlasses (X = 528, Y = +-16 mm)
    # Seat cleanly at forecastle_deck_z(x + 8 mm) so sloped deck never penetrates front edge!
    for side_name, side in (("port", 1.0), ("stbd", -1.0)):
        wx, wy = m(52.8), side * m(1.7)
        wz = forecastle_deck_z(wx + m(0.9))
        w = bd.Pos(wx, wy, wz) * winch_proto
        w.label = f"bow_windlass_{side_name}"
        w.material, w.color = m_dk, c_dk
        items.append(w)

    # Forward centerline mooring winch (X = 562, Y = 0)
    fwx = m(56.2)
    fwz = forecastle_deck_z(fwx + m(0.9))
    fw = bd.Pos(fwx, 0.0, fwz) * winch_proto
    fw.label = "bow_mooring_winch"
    fw.material, fw.color = m_dk, c_dk
    items.append(fw)

    # 2. Aft Port Electric Mooring Winch (seated flush on deck_aft_mooring top Z = 100.5 mm)
    aw = bd.Pos(m(-56.8), m(4.6), Z_MAIN_DECK + m(0.05)) * bd.Rot(0.0, 0.0, 90.0) * winch_proto
    aw.label = "aft_mooring_winch_port"
    aw.material, aw.color = m_dk, c_dk
    items.append(aw)

    # 3. Safety-Yellow Twin-Post Mooring Bollards (forecastle, midship walkways, aft poop deck)
    bollard_locs = [
        # Forecastle bollards (port & stbd)
        ("bitt_bow_port",  m(54.2),  m(3.4), forecastle_deck_z(m(54.8)), 0.0),
        ("bitt_bow_stbd",  m(54.2), -m(3.4), forecastle_deck_z(m(54.8)), 0.0),
        # Midship side-walkway bollards (flush on deck_walkway Z = 100.5 mm, outside stools!)
        ("bitt_mid_port_1", m(-22.0),  m(9.9), Z_MAIN_DECK + m(0.05), 0.0),
        ("bitt_mid_stbd_1", m(-22.0), -m(9.9), Z_MAIN_DECK + m(0.05), 0.0),
        ("bitt_mid_port_2", m(10.0),   m(9.9), Z_MAIN_DECK + m(0.05), 0.0),
        ("bitt_mid_stbd_2", m(10.0),  -m(9.9), Z_MAIN_DECK + m(0.05), 0.0),
        # Aft mooring deck bollards (flush on deck_aft_mooring Z = 100.5 mm, clear of MCS station)
        ("bitt_aft_port_1", m(-58.6),  m(5.8), Z_MAIN_DECK + m(0.05), 0.0),
        ("bitt_aft_port_2", m(-58.6),  m(1.8), Z_MAIN_DECK + m(0.05), 0.0),
        ("bitt_aft_stbd_1", m(-58.6), -m(1.8), Z_MAIN_DECK + m(0.05), 0.0),
    ]
    for lbl, bx, by, bz, rotz in bollard_locs:
        b = bd.Pos(bx, by, bz) * bd.Rot(0.0, 0.0, rotz) * bitt_proto
        b.label = lbl
        b.material, b.color = m_yel, c_yel
        items.append(b)

    # 4. Forward Bow Jackstaff / Navigation Mast (X = 588, Y = 0)
    mx = m(58.8)
    mz = forecastle_deck_z(mx + m(0.2))
    pole = bd.Pos(mx, 0.0, mz) * bd.Cone(
        bottom_radius=m(0.18), top_radius=m(0.09), height=m(4.2),
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    yard = bd.Pos(mx, 0.0, mz + m(3.3)) * bd.Box(
        m(0.12), m(1.6), m(0.12), align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.CENTER)
    )
    beacon = bd.Pos(mx, 0.0, mz + m(4.2)) * bd.Sphere(radius=m(0.16))
    bow_mast = (pole + yard + beacon).solid()
    bow_mast.label = "bow_navigation_mast"
    bow_mast.material, bow_mast.color = m_w, c_w
    items.append(bow_mast)

    return bd.Compound(children=items, label="mooring_and_bow_fittings")


@model
def deck_fittings():
    """Complete Forward Windbreak, Anchors, Mooring Winches, Bollards & Bow Mast assembly."""
    windbreak = _build_bow_windbreak()
    anchors = _build_bow_anchors()
    mooring = _build_mooring_and_bow_mast()
    return bd.Compound(children=[windbreak, anchors, mooring], label="deck_fittings")


if __name__ == "__main__":
    deck_fittings()
