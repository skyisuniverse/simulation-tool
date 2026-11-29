"""Aft Deckhouse, Navigation Bridge & Zero-Exhaust EV Mast/Cooling Fin (1:100 scale).

Models the modern aerodynamic aft superstructure of the VOLTA FEEDER 700 EV Container Ship:
  - 5-tier stepped marine-white accommodation deckhouse (Z = 100.0 to 240.0 mm) with
    recessed dark-tinted cabin window bands, EV cyan fascia trim, and aft walkways
  - Twin SOLAS international-orange enclosed lifeboats slung on port/starboard gravity davits
  - Full-beam cantilevered panoramic Navigation Bridge (Z = 240.0 to 270.0 mm, 216 mm wing-to-wing)
    with forward-raked anti-glare smoked glazing, diagonal wing support struts, and IMO port/stbd
    red & green navigation sidelights
  - Zero-exhaust sculpted aerodynamic EV Thermal Cooling Fin (replacing a diesel smokestack)
  - Swept navigation & radar mast with dual rotating radar scanners (articulated RevoluteJoint),
    twin marine VSAT/Satcom radomes, and rooftop photovoltaic (PV) solar panel arrays
"""

import build123d as bd
from bd_materials import glass, metals
from cad import model
from cad.build123d import mechanism_state, memo

from ship_spec import (
    BEAM,
    COL_BRIDGE_GLASS,
    COL_DARK_STEEL,
    COL_EV_CYAN,
    COL_HULL_UPPER,
    COL_LIFEBOAT,
    COL_SAFETY_YELLOW,
    COL_SOLAR_CELL,
    COL_SUPER_WHITE,
    DECK_HEIGHT,
    HALF_BEAM,
    X_SUPER_AFT,
    X_SUPER_FWD,
    Z_BRIDGE_FLOOR,
    Z_BRIDGE_ROOF,
    Z_MAIN_DECK,
    m,
)


def _white_marine(roughness: float = 0.28):
    mat = metals.mild_steel()
    mat.pbr = mat.pbr.override(roughness=roughness, metalness=0.14)
    return mat, COL_SUPER_WHITE


def _painted_steel(hex_color: str, roughness: float = 0.40, metalness: float = 0.25):
    mat = metals.mild_steel()
    mat.pbr = mat.pbr.override(roughness=roughness, metalness=0.25)
    return mat, hex_color


def _smoked_glass():
    mat = glass.soda_lime()
    mat.pbr = mat.pbr.override(transmission=1.0, roughness=0.06, ior=1.52)
    return mat, COL_BRIDGE_GLASS


def _build_deck_tier(
    name: str,
    x_aft: float,
    x_fwd: float,
    half_w: float,
    z_bot: float,
    height: float,
    with_windows: bool = True,
    with_cyan_trim: bool = False,
) -> list[bd.Shape]:
    """Construct one stepped accommodation deck tier with optional recessed cabin window bands
    and crisp horizontal EV electric-cyan fascia accent stripe."""
    L = x_fwd - x_aft
    W = 2.0 * half_w
    cx = 0.5 * (x_aft + x_fwd)

    m_w, c_w = _white_marine()
    m_dk, c_dk = _painted_steel(COL_DARK_STEEL, roughness=0.22, metalness=0.35)
    m_cy, c_cy = _painted_steel(COL_EV_CYAN, roughness=0.24, metalness=0.25)

    # Outer deckhouse block with subtle chamfered forward vertical edges for clean aero look
    pts = [
        (x_aft,        -half_w),
        (x_fwd - m(1.0), -half_w),
        (x_fwd,        -half_w + m(1.0)),
        (x_fwd,         half_w - m(1.0)),
        (x_fwd - m(1.0),  half_w),
        (x_aft,         half_w),
    ]
    base_face = bd.Face(bd.Wire.make_polygon([(x, y, z_bot) for (x, y) in pts]))
    block = bd.extrude(base_face, amount=height, dir=(0, 0, 1)).solid()

    parts = []
    recess = m(0.08)  # 0.8 mm crisp architectural window recess

    if with_windows:
        win_z = z_bot + height * 0.42
        win_h = height * 0.34
        cuts = []
        inserts = []

        # Forward row of rectangular cabin windows (5 crisp panes)
        n_fwd = 5
        span_fwd = W - m(3.2)
        pane_w = span_fwd / n_fwd * 0.65
        for i in range(n_fwd):
            wy = -span_fwd / 2.0 + (i + 0.5) * (span_fwd / n_fwd)
            cuts.append(
                bd.Pos(x_fwd - recess, wy, win_z)
                * bd.Box(recess + 0.2, pane_w, win_h, align=(bd.Align.MIN, bd.Align.CENTER, bd.Align.MIN))
            )
            pane = bd.Pos(x_fwd - recess + 0.1, wy, win_z + 0.08) * bd.Box(
                recess - 0.18, pane_w - 0.16, win_h - 0.16,
                align=(bd.Align.MIN, bd.Align.CENTER, bd.Align.MIN),
            )
            pane.label = f"{name}_win_fwd_{i + 1}"
            pane.material, pane.color = m_dk, c_dk
            inserts.append(pane)

        # Port & Starboard side cabin window strips (4 panes per side)
        n_side = 4
        span_side = L - m(3.0)
        sx_center = cx - m(0.4)
        spane_l = span_side / n_side * 0.64
        for side_name, side in (("port", 1.0), ("stbd", -1.0)):
            y_in = side * (half_w - recess)
            y_cut = y_in + side * (recess / 2.0 + 0.1)
            for i in range(n_side):
                wx = sx_center - span_side / 2.0 + (i + 0.5) * (span_side / n_side)
                cuts.append(
                    bd.Pos(wx, y_cut, win_z)
                    * bd.Box(spane_l, recess + 0.2, win_h, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
                )
                pane = bd.Pos(wx, y_in + side * (recess * 0.45), win_z + 0.08) * bd.Box(
                    spane_l - 0.16, recess * 0.7, win_h - 0.16,
                    align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
                )
                pane.label = f"{name}_win_{side_name}_{i + 1}"
                pane.material, pane.color = m_dk, c_dk
                inserts.append(pane)

        block = (block - cuts).solid()
        parts.extend(inserts)

    block.label = f"{name}_body"
    block.material, block.color = m_w, c_w
    parts.insert(0, block)

    if with_cyan_trim:
        # Thin architectural EV cyan trim ribbon seated cleanly on port/stbd exterior overhang lip
        trim_h = m(0.24)
        trim_t = m(0.10)
        for side_name, side in (("port", 1.0), ("stbd", -1.0)):
            y_pos = side * (half_w + trim_t / 2.0)
            bar = bd.Pos(cx - m(0.5), y_pos, z_bot + height - trim_h) * bd.Box(
                L - m(1.2), trim_t, trim_h,
                align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
            )
            bar.label = f"{name}_ev_trim_{side_name}"
            bar.material, bar.color = m_cy, c_cy
            parts.append(bar)

    return parts


@memo
def _lifeboat_and_davit_unit() -> tuple[bd.Solid, bd.Solid, bd.Solid]:
    """Single SOLAS enclosed rescue lifeboat (local X along hull, +Y outboard, Z=0 at davit base)
    with dark canopy dome and twin gravity davit arms. Returns (boat, canopy, davit_arms)."""
    boat_len = m(6.4)
    boat_r = m(1.15)
    # Torpedo-like enclosed lifeboat hull built from cylinder + conical bow/stern caps
    rot_x = bd.Rot(0.0, 90.0, 0.0)
    mid = rot_x * bd.Cylinder(radius=boat_r, height=boat_len * 0.56)
    nose = bd.Pos(boat_len * 0.28, 0.0, 0.0) * rot_x * bd.Cone(
        bottom_radius=boat_r, top_radius=m(0.22), height=boat_len * 0.22,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    tail = bd.Pos(-boat_len * 0.28, 0.0, 0.0) * bd.Rot(0.0, -90.0, 0.0) * bd.Cone(
        bottom_radius=boat_r, top_radius=m(0.25), height=boat_len * 0.22,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    boat_raw = (mid + nose + tail).solid()
    # Flat keel bottom slice at z = -0.85 m for authentic lifeboat hull chine
    keel_cut = bd.Pos(0.0, 0.0, -m(3.0)) * bd.Box(
        boat_len * 1.2, m(4.0), m(2.15),
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    boat = (boat_raw - keel_cut).solid()

    # Raised conning lookout dome on top (seated cleanly flush on boat top)
    canopy = bd.Pos(m(0.5), 0.0, boat_r - m(0.02)) * bd.Box(
        m(1.5), m(0.95), m(0.45),
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    # Trim canopy bottom against boat? Easier: seat canopy strictly above z = boat_r (11.5 mm)
    # on a small flat turret boss fused into boat!
    boss = bd.Pos(m(0.5), 0.0, boat_r * 0.72) * bd.Box(
        m(1.8), m(1.2), boat_r * 0.30,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    boat = (boat + boss).solid()
    canopy = bd.Pos(m(0.5), 0.0, boat_r * 1.02) * bd.Box(
        m(1.45), m(0.90), m(0.42),
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )

    # Twin gravity davit A-frame cradles mounted inboard (Y = -boat_r - 0.15 -> -boat_r - 1.15)
    # extending cleanly down to Z = -1.6 m (seated flush on Tier 2 sponson deck!)
    davits = []
    for dx in (-m(2.0), m(2.0)):
        # Vertical stanchion inboard of boat (clears boat by 0.2 mm) + top hook arm above boat
        post = bd.Pos(dx, -boat_r - m(0.32), -m(1.6)) * bd.Box(
            m(0.32), m(0.32), m(3.3),
            align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
        )
        arm = bd.Pos(dx, -boat_r - m(0.32), m(1.42)) * bd.Box(
            m(0.30), boat_r + m(0.65), m(0.28),
            align=(bd.Align.CENTER, bd.Align.MIN, bd.Align.MIN),
        )
        # Drop wire hook touching boat top cleanly
        hook = bd.Pos(dx, 0.0, boat_r) * bd.Cylinder(
            radius=m(0.08), height=m(1.42) - boat_r,
            align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
        )
        davits.append((post + arm + hook).solid())
    davit_pair = (davits[0] + bd.Pos(0.0, -boat_r - m(0.32), -m(1.6)) * bd.Box(
        m(4.32), m(0.32), m(0.25), align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    ) + davits[1]).solid()

    return boat, canopy, davit_pair


def _build_lifeboats() -> list[bd.Shape]:
    """Place twin SOLAS orange enclosed lifeboats on port & starboard sponsons at Tier 2."""
    boat_p, can_p, dav_p = _lifeboat_and_davit_unit()
    m_org, c_org = _painted_steel(COL_LIFEBOAT, roughness=0.30, metalness=0.10)
    m_dk, c_dk = _painted_steel(COL_DARK_STEEL, roughness=0.35, metalness=0.35)
    m_w, c_w = _white_marine()

    parts = []
    z_sponson = Z_MAIN_DECK + DECK_HEIGHT  # 128.0 mm (Tier 2 deck floor)
    x_lb = m(-46.8)

    for side_name, side in (("port", 1.0), ("stbd", -1.0)):
        # Structural steel sponson shelf projecting cleanly out from Tier 1 side wall (Y = +-78..+-92)
        sponson = bd.Pos(x_lb, side * m(8.5), z_sponson - m(0.45)) * bd.Box(
            m(7.6), m(1.4), m(0.45),
            align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
        )
        sponson.label = f"lifeboat_sponson_{side_name}"
        sponson.material, sponson.color = m_w, c_w
        parts.append(sponson)

        # Position lifeboat & davits cleanly on sponson top (davit base at local Z = -16.0 -> world z_sponson)
        # In local frame, davit post is at -Y (inboard) and boat center at Y=0.
        # For port (+Y), rotate 0 deg; for stbd (-Y), rotate 180 deg around Z!
        rot_z = 0.0 if side > 0 else 180.0
        y_boat = side * m(8.95)
        z_boat = z_sponson + m(1.6)
        xf = bd.Pos(x_lb, y_boat, z_boat) * bd.Rot(0.0, 0.0, rot_z)

        b = xf * boat_p
        b.label = f"lifeboat_hull_{side_name}"
        b.material, b.color = m_org, c_org

        c = xf * can_p
        c.label = f"lifeboat_canopy_{side_name}"
        c.material, c.color = m_dk, c_dk

        d = xf * dav_p
        d.label = f"lifeboat_davit_{side_name}"
        d.material, d.color = m_w, c_w

        parts.extend([b, c, d])

    return parts


def _build_navigation_bridge() -> bd.Compound:
    """Full-beam cantilevered panoramic Navigation Bridge (Z = 240.0 to 270.0 mm, 216 mm wide)
    with forward-raked anti-glare smoked glazing, wing support struts, and IMO sidelights."""
    m_w, c_w = _white_marine()
    m_dk, c_dk = _painted_steel(COL_DARK_STEEL, roughness=0.45, metalness=0.35)
    m_cy, c_cy = _painted_steel(COL_EV_CYAN, roughness=0.22, metalness=0.28)
    m_gl, c_gl = _smoked_glass()
    m_red, _ = _painted_steel("#E53935", roughness=0.22, metalness=0.15)
    m_grn, _ = _painted_steel("#00C853", roughness=0.22, metalness=0.15)

    parts = []
    z0 = Z_BRIDGE_FLOOR  # 240.0 mm
    h_br = Z_BRIDGE_ROOF - Z_BRIDGE_FLOOR  # 30.0 mm
    x_aft = m(-49.6)
    x_fwd_bot = m(-40.6)
    x_fwd_top = m(-39.6)  # Forward-raked anti-glare bridge windshield (+10 mm rake!)

    # 1. Lower solid bridge apron & floor deck spanning full wing-to-wing width (216 mm = BEAM!)
    # Central wheelhouse base + swept cantilevered port & starboard bridge wings
    wing_pts = [
        (x_aft,          -m(6.4)),
        (m(-44.0),       -m(6.4)),
        (m(-43.6),       -HALF_BEAM),
        (x_fwd_bot - m(0.4), -HALF_BEAM),
        (x_fwd_bot,      -m(6.4)),
        (x_fwd_bot,       m(6.4)),
        (x_fwd_bot - m(0.4),  HALF_BEAM),
        (m(-43.6),        HALF_BEAM),
        (m(-44.0),        m(6.4)),
        (x_aft,           m(6.4)),
    ]
    apron_h = m(1.05)  # Solid lower waist wall up to windowsill (Z = 240..250.5 mm)
    apron_face = bd.Face(bd.Wire.make_polygon([(x, y, z0) for (x, y) in wing_pts]))
    apron = bd.extrude(apron_face, amount=apron_h, dir=(0, 0, 1)).solid()
    apron.label = "bridge_apron_and_wings"
    apron.material, apron.color = m_w, c_w
    parts.append(apron)

    # Signature Electric-Cyan LED-style fascia band wrapping forward apron & bridge wing tips
    cyan_h = m(0.26)
    cyan_bar = bd.Pos(x_fwd_bot + m(0.06), 0.0, z0 + m(0.22)) * bd.Box(
        m(0.12), m(12.4), cyan_h,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    cyan_bar.label = "bridge_ev_cyan_brow"
    cyan_bar.material, cyan_bar.color = m_cy, c_cy
    parts.append(cyan_bar)

    # 2. Recessed dark interior wheelhouse core (leaves 1.2 mm air gap behind smoked glazing
    # so transmissive bridge windows NEVER draw mottled!)
    z_sill = z0 + apron_h
    h_glass = m(1.35)  # Panoramic window height Z = 250.5..264.0 mm
    z_header = z_sill + h_glass  # 264.0 mm
    h_roof_fascia = Z_BRIDGE_ROOF - z_header  # 6.0 mm

    core = bd.Pos(m(-45.8), 0.0, z_sill) * bd.Box(
        m(7.0), m(10.6), h_glass,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    core.label = "bridge_interior_core"
    core.material, core.color = m_dk, c_dk
    parts.append(core)

    # 3. Forward-raked wraparound smoked panoramic bridge glazing (clean air gap ahead of core!)
    # Lofted hollow glass belt (1.2 mm thick) around the forward and side wheelhouse + bridge wings
    gl_pts_bot = [
        (m(-43.6),        -m(10.55)),
        (x_fwd_bot - m(0.4), -m(10.55)),
        (x_fwd_bot,       -m(6.2)),
        (x_fwd_bot,        m(6.2)),
        (x_fwd_bot - m(0.4),  m(10.55)),
        (m(-43.6),         m(10.55)),
    ]
    gl_pts_top = [
        (m(-43.6),        -m(10.55)),
        (x_fwd_top - m(0.4), -m(10.55)),
        (x_fwd_top,       -m(6.2)),
        (x_fwd_top,        m(6.2)),
        (x_fwd_top - m(0.4),  m(10.55)),
        (m(-43.6),         m(10.55)),
    ]
    # Build forward-raked anti-glare glass wall cleanly (negative RotY tilts top forward toward +X!)
    # Compute exact box height so tilted top/bottom corners stay strictly inside [z_sill, z_header]
    gl_t = m(0.10)
    tilt_deg = -16.0  # -16 deg about +Y leans windshield top forward (+X) for true marine anti-glare rake
    import math
    cos_t = math.cos(math.radians(abs(tilt_deg)))
    sin_t = math.sin(math.radians(abs(tilt_deg)))
    pane_h = (h_glass - gl_t * sin_t - 0.16) / cos_t
    mull_t = m(0.22)
    mull_h = (h_glass - mull_t * sin_t - 0.16) / cos_t

    for idx_p, py in enumerate((-m(3.8), 0.0, m(3.8))):
        pane = (
            bd.Pos(x_fwd_bot + m(0.16), py, z_sill + h_glass / 2.0)
            * bd.Rot(0.0, tilt_deg, 0.0)
            * bd.Box(gl_t, m(3.45), pane_h)
        )
        pane.label = f"bridge_windshield_{idx_p + 1}"
        pane.material, pane.color = m_gl, c_gl
        parts.append(pane)

    # Port & Starboard cantilevered wing glazing (upright panoramic docking windows matching wingtip glass)
    for side_name, side in (("port", 1.0), ("stbd", -1.0)):
        wing_gl = (
            bd.Pos(x_fwd_bot - m(0.15), side * m(8.25), z_sill + 0.06)
            * bd.Rot(0.0, 0.0, -side * 5.0)
            * bd.Box(gl_t, m(3.7), h_glass - 0.12, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
        )
        wing_gl.label = f"bridge_wing_glass_{side_name}"
        wing_gl.material, wing_gl.color = m_gl, c_gl
        parts.append(wing_gl)

        # Wingtip end window
        end_gl = bd.Pos(m(-42.2), side * (HALF_BEAM - m(0.18)), z_sill + 0.06) * bd.Box(
            m(2.4), gl_t, h_glass - 0.12,
            align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
        )
        end_gl.label = f"bridge_wingtip_glass_{side_name}"
        end_gl.material, end_gl.color = m_gl, c_gl
        parts.append(end_gl)

    # Crisp white vertical mullions between windshield panes (strictly clear of glass & roof)
    for idx_m, my in enumerate((-m(5.75), -m(1.90), m(1.90), m(5.75))):
        mullion = (
            bd.Pos(x_fwd_bot + m(0.18), my, z_sill + h_glass / 2.0)
            * bd.Rot(0.0, tilt_deg, 0.0)
            * bd.Box(mull_t, m(0.22), mull_h)
        )
        mullion.label = f"bridge_mullion_{idx_m + 1}"
        mullion.material, mullion.color = m_w, c_w
        parts.append(mullion)

    # 4. Overhanging aerodynamic Bridge Roof Canopy (Z = 264.0..270.0 mm) with forward sun visor
    roof_pts = [
        (x_aft,           -m(6.4)),
        (m(-44.0),        -m(6.4)),
        (m(-43.6),        -HALF_BEAM),
        (x_fwd_top + m(0.3), -HALF_BEAM),
        (x_fwd_top + m(0.7), -m(6.2)),
        (x_fwd_top + m(0.7),  m(6.2)),
        (x_fwd_top + m(0.3),  HALF_BEAM),
        (m(-43.6),         HALF_BEAM),
        (m(-44.0),         m(6.4)),
        (x_aft,            m(6.4)),
    ]
    roof_face = bd.Face(bd.Wire.make_polygon([(x, y, z_header) for (x, y) in roof_pts]))
    roof = bd.extrude(roof_face, amount=h_roof_fascia, dir=(0, 0, 1)).solid()
    roof.label = "bridge_roof_canopy"
    roof.material, roof.color = m_w, c_w
    parts.append(roof)

    # 5. Diagonal structural Bridge Wing Support Struts (anchoring cantilevered wings to Tier 4/5)
    for side_name, side in (("port", 1.0), ("stbd", -1.0)):
        # Slanted strut beam from (Y=+-60, Z=216) out to wing underside (Y=+-96, Z=240)
        strut_pts = [
            (0.0, side * m(6.0), m(21.6)),
            (0.0, side * m(9.8), Z_BRIDGE_FLOOR),
            (0.0, side * m(8.8), Z_BRIDGE_FLOOR),
            (0.0, side * m(6.0), m(22.4)),
        ]
        strut_face = bd.Face(bd.Wire.make_polygon(strut_pts))
        strut = bd.Pos(m(-42.1), 0.0, 0.0) * bd.extrude(
            strut_face, amount=m(0.45), dir=(1, 0, 0), both=True
        ).solid()
        strut.label = f"bridge_wing_strut_{side_name}"
        strut.material, strut.color = m_w, c_w
        parts.append(strut)

        # IMO Navigation Sidelight Housing on wingtip roof (Port = Red, Starboard = Green!)
        nav_col = "#E53935" if side > 0 else "#00C853"
        nav_mat = m_red if side > 0 else m_grn
        nav_box = bd.Pos(m(-41.2), side * (HALF_BEAM - m(0.45)), Z_BRIDGE_ROOF) * bd.Box(
            m(0.70), m(0.55), m(0.55),
            align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
        )
        nav_box.label = f"nav_sidelight_{side_name}"
        nav_box.material, nav_box.color = nav_mat, nav_col
        parts.append(nav_box)

    return bd.Compound(children=parts, label="navigation_bridge")


def _build_ev_cooling_fin_and_solar() -> bd.Compound:
    """Zero-exhaust sculpted aerodynamic EV Thermal Cooling Tower Fin (replaces diesel funnel!)
    + Rooftop Photovoltaic (PV) Solar Panel Arrays."""
    m_w, c_w = _white_marine()
    m_navy, c_navy = _painted_steel(COL_HULL_UPPER, roughness=0.35, metalness=0.25)
    m_cy, c_cy = _painted_steel(COL_EV_CYAN, roughness=0.22, metalness=0.28)
    m_dk, c_dk = _painted_steel(COL_DARK_STEEL, roughness=0.50, metalness=0.35)
    m_pv, c_pv = _painted_steel(COL_SOLAR_CELL, roughness=0.18, metalness=0.45)

    parts = []

    # 1. Sculpted Swept EV Thermal Cooling Fin sitting aft of wheelhouse (X = -504..-468, Z = 270..312)
    #Wait: Bridge roof covers X = -496..-389! So seat the cooling fin flush on Bridge Roof (Z = 270.0 mm)
    # spanning X = -495..-466, Y = +-22 mm!
    fin_z0 = Z_BRIDGE_ROOF  # 270.0 mm
    fin_pts = [
        (m(-49.5), 0.0, fin_z0),
        (m(-46.4), 0.0, fin_z0),
        (m(-47.4), 0.0, fin_z0 + m(4.2)),
        (m(-49.8), 0.0, fin_z0 + m(3.6)),
    ]
    fin_body = bd.extrude(
        bd.Face(bd.Wire.make_polygon(fin_pts)),
        amount=m(2.0), dir=(0, 1, 0), both=True,
    ).solid()

    # Recessed dark heat-exchanger louver bays on both sides of the EV cooling fin
    hx_cuts = []
    hx_grilles = []
    for side_name, side in (("port", 1.0), ("stbd", -1.0)):
        hx_cuts.append(
            bd.Pos(m(-48.2), side * m(1.94), fin_z0 + m(0.8))
            * bd.Box(m(1.8), m(0.20), m(2.1), align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
        )
        grille = bd.Pos(m(-48.2), side * m(1.92), fin_z0 + m(0.86)) * bd.Box(
            m(1.70), m(0.10), m(1.98),
            align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
        )
        grille.label = f"ev_cooling_grille_{side_name}"
        grille.material, grille.color = m_dk, c_dk
        hx_grilles.append(grille)

    fin_body = (fin_body - hx_cuts).solid()
    fin_body.label = "ev_thermal_cooling_fin"
    fin_body.material, fin_body.color = m_navy, c_navy
    parts.append(fin_body)
    parts.extend(hx_grilles)

    # Signature Electric-Cyan aerodynamic leading-edge cap strip on the cooling fin
    cap_pts = [
        (m(-46.4), 0.0, fin_z0),
        (m(-46.05), 0.0, fin_z0),
        (m(-47.05), 0.0, fin_z0 + m(4.2)),
        (m(-47.4), 0.0, fin_z0 + m(4.2)),
    ]
    cyan_edge = bd.extrude(
        bd.Face(bd.Wire.make_polygon(cap_pts)),
        amount=m(1.85), dir=(0, 1, 0), both=True,
    ).solid()
    cyan_edge.label = "ev_fin_cyan_leading_edge"
    cyan_edge.material, cyan_edge.color = m_cy, c_cy
    parts.append(cyan_edge)

    # 2. Rooftop Photovoltaic (PV) Solar Panel Arrays on Bridge Roof (port & stbd of cooling fin)
    # and on Aft Tier 2 Terrace (Z = 128.0 mm)!
    for side_name, side in (("port", 1.0), ("stbd", -1.0)):
        # Bridge roof PV bank
        pv_frame = bd.Pos(m(-47.2), side * m(4.2), Z_BRIDGE_ROOF) * bd.Box(
            m(4.2), m(3.2), m(0.14),
            align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
        )
        pv_frame.label = f"bridge_solar_frame_{side_name}"
        pv_frame.material, pv_frame.color = m_w, c_w

        pv_cells = bd.Pos(m(-47.2), side * m(4.2), Z_BRIDGE_ROOF + m(0.14)) * bd.Box(
            m(3.9), m(2.9), m(0.06),
            align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
        )
        pv_cells.label = f"bridge_solar_cells_{side_name}"
        pv_cells.material, pv_cells.color = m_pv, c_pv
        parts.extend([pv_frame, pv_cells])

    # Aft Tier 2 open terrace PV solar canopy (X = -531, Y = 0, Z = 128.0 mm)
    aft_pv_frame = bd.Pos(m(-53.1), 0.0, Z_MAIN_DECK + DECK_HEIGHT) * bd.Box(
        m(0.85), m(13.0), m(0.14),
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    aft_pv_frame.label = "aft_terrace_solar_frame"
    aft_pv_frame.material, aft_pv_frame.color = m_w, c_w
    aft_pv_cells = bd.Pos(m(-53.1), 0.0, Z_MAIN_DECK + DECK_HEIGHT + m(0.14)) * bd.Box(
        m(0.68), m(12.6), m(0.06),
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    aft_pv_cells.label = "aft_terrace_solar_cells"
    aft_pv_cells.material, aft_pv_cells.color = m_pv, c_pv
    parts.extend([aft_pv_frame, aft_pv_cells])

    return bd.Compound(children=parts, label="ev_cooling_fin_and_solar")


def _build_radar_mast_and_satcom() -> tuple[bd.Compound, bd.Solid, tuple[float, float, float]]:
    """Swept navigation & radar mast + twin marine VSAT radomes + articulated upper radar scanner.

    Returns (fixed_mast_assembly, rotating_radar_scanner, radar_pivot_xyz).
    """
    m_w, c_w = _white_marine()
    m_dk, c_dk = _painted_steel(COL_DARK_STEEL, roughness=0.45, metalness=0.35)
    m_yel, c_yel = _painted_steel(COL_SAFETY_YELLOW, roughness=0.30, metalness=0.15)

    z0 = Z_BRIDGE_ROOF  # 270.0 mm
    xm = m(-43.0)       # Forward bridge roof centerline

    # Swept aerodynamic mast column (raked slightly aft as it rises 72 mm to Z = 342 mm)
    mast_pts = [
        (xm + m(0.8), 0.0, z0),
        (xm - m(0.6), 0.0, z0),
        (xm - m(1.3), 0.0, z0 + m(7.2)),
        (xm - m(0.8), 0.0, z0 + m(7.2)),
    ]
    mast_col = bd.extrude(
        bd.Face(bd.Wire.make_polygon(mast_pts)),
        amount=m(0.32), dir=(0, 1, 0), both=True,
    ).solid()

    # Twin horizontal navigation yardarms (lower at +3.0 m, upper at +5.2 m)
    yard_lo = bd.Pos(xm - m(0.35), 0.0, z0 + m(3.0)) * bd.Box(
        m(0.28), m(5.8), m(0.22), align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.CENTER)
    )
    yard_hi = bd.Pos(xm - m(0.75), 0.0, z0 + m(5.2)) * bd.Box(
        m(0.24), m(3.8), m(0.18), align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.CENTER)
    )
    # Forward X-band radar shelf bracket anchored into mast_col at +3.0 m
    xband_arm = bd.Pos(xm + m(0.10), 0.0, z0 + m(3.0)) * bd.Box(
        m(0.95), m(0.32), m(0.22), align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.CENTER)
    )
    xband_ped = bd.Pos(xm + m(0.35), 0.0, z0 + m(3.05)) * bd.Cylinder(
        radius=m(0.22), height=m(0.41), align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    xband_bar = bd.Pos(xm + m(0.35), 0.0, z0 + m(3.44)) * bd.Box(
        m(0.24), m(2.2), m(0.18), align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    # Upper S-band radar pedestal at mast peak (Z = z0 + 7.2 = 342.0 mm, embedded 0.5 mm into mast top)
    x_sband = xm - m(1.05)
    z_sband_base = z0 + m(7.2)
    sband_ped = bd.Pos(x_sband, 0.0, z_sband_base - 0.5) * bd.Cylinder(
        radius=m(0.26), height=m(0.45) + 0.5, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )

    mast_solid = (mast_col + yard_lo + yard_hi + xband_arm + xband_ped + xband_bar + sband_ped).solid()
    mast_solid.label = "navigation_radar_mast"
    mast_solid.material, mast_solid.color = m_w, c_w

    # Twin Marine VSAT / Satcom Radomes on bridge roof (port & stbd of mast)
    radomes = []
    for side_name, side in (("port", 1.0), ("stbd", -1.0)):
        rx, ry = m(-43.2), side * m(4.2)
        ped = bd.Pos(rx, ry, z0) * bd.Cylinder(
            radius=m(0.38), height=m(0.70), align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
        )
        dome = bd.Pos(rx, ry, z0 + m(1.25)) * bd.Sphere(radius=m(0.75))
        rad = (ped + dome).solid()
        rad.label = f"satcom_radome_{side_name}"
        rad.material, rad.color = m_w, c_w
        radomes.append(rad)

    # Articulated Rotating S-Band Radar Scanner Bar seated flush on sband_ped top (Z = 346.5 mm)
    z_pivot = z_sband_base + m(0.45)
    scanner = bd.Pos(x_sband, 0.0, z_pivot) * bd.Box(
        m(0.30), m(3.4), m(0.22),
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    scanner.label = "sband_radar_scanner"
    scanner.material, scanner.color = m_yel, c_yel

    fixed_mast = bd.Compound(children=[mast_solid, *radomes], label="mast_and_satcom")
    return fixed_mast, scanner, (x_sband, 0.0, z_pivot)


@model
def superstructure():
    """Complete Aft Deckhouse, Full-Beam Navigation Bridge, EV Cooling Fin, Lifeboats & Radar Mast."""
    z1 = Z_MAIN_DECK
    z2 = z1 + DECK_HEIGHT       # 128.0 mm
    z3 = z2 + DECK_HEIGHT       # 156.0 mm
    z4 = z3 + DECK_HEIGHT       # 184.0 mm
    z5 = z4 + DECK_HEIGHT       # 212.0 mm

    tier_parts = []
    tier_parts.extend(_build_deck_tier("tier1_machinery", m(-53.6), m(-40.4), m(7.8), z1, DECK_HEIGHT, with_windows=False, with_cyan_trim=False))
    tier_parts.extend(_build_deck_tier("tier2_mess",      m(-52.4), m(-40.4), m(7.2), z2, DECK_HEIGHT, with_windows=True,  with_cyan_trim=False))
    tier_parts.extend(_build_deck_tier("tier3_crew",      m(-51.4), m(-40.6), m(6.8), z3, DECK_HEIGHT, with_windows=True,  with_cyan_trim=True))
    tier_parts.extend(_build_deck_tier("tier4_officers",  m(-50.6), m(-40.8), m(6.4), z4, DECK_HEIGHT, with_windows=True,  with_cyan_trim=True))
    tier_parts.extend(_build_deck_tier("tier5_captain",   m(-49.8), m(-41.0), m(6.0), z5, DECK_HEIGHT, with_windows=True,  with_cyan_trim=False))

    deckhouse = bd.Compound(children=tier_parts, label="accommodation_tiers")
    lifeboats = bd.Compound(children=_build_lifeboats(), label="solas_lifeboats")
    bridge = _build_navigation_bridge()
    ev_fin = _build_ev_cooling_fin_and_solar()
    mast_fixed, radar_scanner, radar_pivot = _build_radar_mast_and_satcom()

    # Articulated RevoluteJoint on the S-band marine radar scanner
    radar_joint = bd.RevoluteJoint(
        "radar_spin",
        mast_fixed,
        axis=bd.Axis(radar_pivot, (0, 0, 1)),
        angular_range=(-180.0, 180.0),
    )
    bd.RigidJoint("radar_spin", radar_scanner, radar_joint.location)
    radar_joint.connect_to(radar_scanner.joints["radar_spin"], angle=0.0)

    assembly = bd.Compound(
        children=[deckhouse, lifeboats, bridge, ev_fin, mast_fixed, radar_scanner],
        label="superstructure",
    )
    mechanism_state(assembly, "radar_fore_aft", radar_spin=90.0)
    mechanism_state(assembly, "radar_athwartships", radar_spin=0.0)
    return assembly


if __name__ == "__main__":
    superstructure()
