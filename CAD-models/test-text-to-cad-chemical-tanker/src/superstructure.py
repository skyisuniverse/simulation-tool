"""Aft accommodation superstructure, panoramic EV bridge, zero-emission thermal fin,
solar roof array, articulated radar mast, and stern SOLAS free-fall lifeboat.

Includes:
  - 3-tier stepped marine accommodation block (Poop, Officer, Captain/Cargo Control Room decks)
  - Tier 4 forward-raked panoramic EV navigation bridge with smoked transmissive glass & dark helm interior
  - Full-beam cantilevered port/starboard bridge wings with navigation sidelights (red/green)
  - Sleek zero-emission EV thermal-management & telemetry mast fin (no diesel exhaust funnel)
  - Bridge-roof flush marine photovoltaic solar panel array + twin VSAT satellite radomes
  - Swept aluminum radar mast with articulated rotating X-band radar scanner (RevoluteJoint)
  - Stern SOLAS international-orange enclosed free-fall lifeboat on angled steel launch skid
"""

import build123d as bd
from bd_materials import glass, metals
from cad import model
from cad.build123d import materials, memo

from lib import spec


def _make_smoked_bridge_glass():
    """Smoked transmissive bridge glazing (transmission=1 with mid blue-grey tint, zero mottling)."""
    mat = glass.borosilicate()
    mat.pbr = mat.pbr.override(transmission=1.0, roughness=0.06, ior=1.52)
    return mat


@memo
def _build_accommodation_tiers() -> list[bd.Solid]:
    """Build Tiers 1-3 of the aft accommodation block (Z=86..158) with recessed windows & railings."""
    mat_white = materials.powder_coat(spec.COLOR_SUPER_WHITE, finish="satin", substrate=metals.mild_steel())
    mat_deck = materials.powder_coat(spec.COLOR_DECK_GREY, finish="matte", substrate=metals.mild_steel())
    mat_teal = materials.powder_coat(spec.COLOR_EV_TEAL, finish="gloss", substrate=metals.aluminum())
    mat_dark = materials.powder_coat(spec.COLOR_BRIDGE_DARK, finish="satin", substrate=metals.aluminum())
    mat_rail = materials.powder_coat("#D8E0E6", finish="satin", substrate=metals.stainless())

    parts: list[bd.Solid] = []

    # Tier specs: (name, x_aft, x_fwd, half_w, z0, z1)
    tiers = [
        ("tier1_poop_deck", -432.0, -326.0, 54.0, spec.Z_MAIN_DECK, spec.Z_TIER1_TOP),   # Z=86..110
        ("tier2_officer_deck", -424.0, -336.0, 48.0, spec.Z_TIER1_TOP, spec.Z_TIER2_TOP), # Z=110..134
        ("tier3_ccr_deck", -414.0, -344.0, 43.0, spec.Z_TIER2_TOP, spec.Z_TIER3_TOP),     # Z=134..158
    ]

    for t_idx, (name, x0, x1, hw, z0, z1) in enumerate(tiers, start=1):
        cx = (x0 + x1) / 2.0
        length = x1 - x0
        width = hw * 2.0
        h = z1 - z0
        cz = (z0 + z1) / 2.0

        # Chamfered marine accommodation tier block
        block = bd.Pos(cx, 0.0, cz) * bd.Box(length, width, h)
        # Carve recessed window strip pockets along port, starboard, and forward walls
        win_z = z0 + h * 0.58
        win_h = 6.2 if t_idx < 3 else 7.2  # Wider panoramic observation windows on CCR (Tier 3)
        cuts = []
        # Forward window band
        cuts.append(bd.Pos(x1 - 0.8, 0.0, win_z) * bd.Box(2.2, width - 16.0, win_h))
        # Side cabin window pockets (3 windows per side)
        for side in (-1.0, 1.0):
            for wx_frac in (-0.28, 0.0, 0.28):
                wx = cx + wx_frac * length
                cuts.append(bd.Pos(wx, side * (hw - 0.8), win_z) * bd.Box(length * 0.19, 2.2, win_h))
        tier_solid = (block - cuts).solids()[0]
        tier_solid.label = name
        tier_solid.material = mat_white
        tier_solid.color = spec.COLOR_SUPER_WHITE
        parts.append(tier_solid)

        # Recessed dark tinted window glazing inserts seated cleanly inside cutouts (0.3 mm inset)
        fwd_win = bd.Pos(x1 - 1.1, 0.0, win_z) * bd.Box(0.8, width - 16.6, win_h - 0.6)
        fwd_win.label = f"{name}_fwd_windows"
        fwd_win.material = mat_dark
        fwd_win.color = spec.COLOR_BRIDGE_DARK
        parts.append(fwd_win)

        for side, s_tag in ((1.0, "port"), (-1.0, "stbd")):
            for j, wx_frac in enumerate((-0.28, 0.0, 0.28), start=1):
                wx = cx + wx_frac * length
                sw = bd.Pos(wx, side * (hw - 1.1), win_z) * bd.Box(length * 0.19 - 0.6, 0.8, win_h - 0.6)
                sw.label = f"{name}_win_{s_tag}_{j}"
                sw.material = mat_dark
                sw.color = spec.COLOR_BRIDGE_DARK
                parts.append(sw)

        # EV Teal architectural accent trim band on Tier 1 and Tier 3 sides
        if t_idx in (1, 3):
            for side, s_tag in ((1.0, "port"), (-1.0, "stbd")):
                stripe = bd.Pos(cx, side * (hw + 0.45), z0 + 3.2) * bd.Box(length - 4.0, 0.9, 1.8)
                stripe.label = f"{name}_ev_stripe_{s_tag}"
                stripe.material = mat_teal
                stripe.color = spec.COLOR_EV_TEAL
                parts.append(stripe)

        # Perimeter deck safety railings on the exposed stepped walkways of Tiers 1 & 2
        if t_idx in (1, 2):
            rail_h = 4.6
            # Thin perimeter U-frame rail along forward edge and sides of this tier's roof (Z = z1..z1+4.6)
            r_fwd = bd.Pos(x1 - 1.0, 0.0, z1 + rail_h) * bd.Box(0.7, width - 2.0, 0.7)
            r_port = bd.Pos(cx, hw - 1.0, z1 + rail_h) * bd.Box(length - 2.0, 0.7, 0.7)
            r_stbd = bd.Pos(cx, -(hw - 1.0), z1 + rail_h) * bd.Box(length - 2.0, 0.7, 0.7)
            r_aft = bd.Pos(x0 + 1.0, 0.0, z1 + rail_h) * bd.Box(0.7, width - 2.0, 0.7)
            r_assy = r_fwd + r_port + r_stbd + r_aft
            # Corner & side stanchion posts from z1 to z1 + rail_h
            for px in (x0 + 1.0, cx, x1 - 1.0):
                for py in (-(hw - 1.0), hw - 1.0):
                    r_assy = r_assy + bd.Pos(px, py, z1 + rail_h / 2.0) * bd.Box(0.7, 0.7, rail_h)
            for py in (-hw * 0.5, 0.0, hw * 0.5):
                r_assy = r_assy + bd.Pos(x1 - 1.0, py, z1 + rail_h / 2.0) * bd.Box(0.7, 0.7, rail_h)
            rail_solid = r_assy.solids()[0]
            rail_solid.label = f"{name}_walkway_railing"
            rail_solid.material = mat_rail
            rail_solid.color = "#D8E0E6"
            parts.append(rail_solid)

    return parts


@memo
def _build_panoramic_bridge() -> list[bd.Solid]:
    """Build Tier 4 forward-raked panoramic EV navigation bridge, smoked glass, interior helm,
    cantilevered full-beam bridge wings, and COLREGs red/green navigation sidelights.
    """
    mat_white = materials.powder_coat(spec.COLOR_SUPER_WHITE, finish="satin", substrate=metals.mild_steel())
    mat_dark = materials.powder_coat(spec.COLOR_BRIDGE_DARK, finish="matte", substrate=metals.aluminum())
    mat_teal = materials.powder_coat(spec.COLOR_EV_TEAL, finish="gloss", substrate=metals.aluminum())
    mat_glass = _make_smoked_bridge_glass()
    mat_port_red = materials.powder_coat(spec.COLOR_FIRE_RED, finish="gloss", substrate=metals.aluminum())
    mat_stbd_grn = materials.powder_coat(spec.COLOR_STBD_GREEN, finish="gloss", substrate=metals.aluminum())

    parts: list[bd.Solid] = []

    z0 = spec.Z_TIER3_TOP   # 158.0
    z1 = spec.Z_BRIDGE_TOP  # 184.0
    z_mid = (z0 + z1) / 2.0 # 171.0
    x_aft = -402.0
    x_fwd_bot = -350.0
    x_fwd_top = -343.5      # 6.5 mm forward anti-glare rake (~14 deg)
    hw = 39.0               # Central bridge house half-width

    # 1. Outer Bridge Shell (raked trapezoidal profile in XZ extruded across Y = -39..+39)
    def _trapezoid_prism(xa: float, xfb: float, xft: float, zb: float, zt: float, half_y: float) -> bd.Solid:
        pts = [(xa, 0.0, zb), (xfb, 0.0, zb), (xft, 0.0, zt), (xa, 0.0, zt)]
        face = bd.Face(bd.Wire([bd.Edge.make_line(pts[i], pts[(i + 1) % 4]) for i in range(4)]))
        return bd.extrude(face, amount=half_y, both=True).solids()[0]

    outer_bridge = _trapezoid_prism(x_aft, x_fwd_bot, x_fwd_top, z0, z1, hw)
    # Hollow interior cavity (wall thickness 3.2 mm floor/roof/aft, 3.0 mm sides)
    inner_cav = _trapezoid_prism(x_aft + 3.2, x_fwd_bot - 2.8, x_fwd_top - 2.8, z0 + 2.5, z1 - 3.0, hw - 3.0)

    # Panoramic window cutouts: front wraparound windows (4 bays separated by slim mullions) + side windows
    win_cuts = [inner_cav]
    # Front 4 panoramic window bays spanning Y = -33..+33, Z = 168.0..179.5
    for y_c in (-24.5, -8.5, 8.5, 24.5):
        win_cuts.append(bd.Pos(-346.0, y_c, 173.8) * bd.Box(16.0, 13.5, 11.2))
    # Port & Starboard side bridge windows
    for side in (-1.0, 1.0):
        win_cuts.append(bd.Pos(-368.0, side * hw, 173.8) * bd.Box(34.0, 10.0, 11.2))

    bridge_shell = (outer_bridge - win_cuts).solids()[0]
    bridge_shell.label = "navigation_bridge_shell"
    bridge_shell.material = mat_white
    bridge_shell.color = spec.COLOR_SUPER_WHITE
    parts.append(bridge_shell)

    # 2. Forward Bridge Sun-Visor Brow Overhang (sleek marine visor at Z = 182.2..184.0)
    visor = bd.Pos(x_fwd_top + 2.0, 0.0, z1 - 0.9) * bd.Box(4.0, hw * 2.0 + 1.0, 1.8)
    visor.label = "bridge_sun_visor"
    visor.material = mat_white
    visor.color = spec.COLOR_SUPER_WHITE
    parts.append(visor)

    # 3. Smoked Transmissive Bridge Glass Panes (seated inside window frames with >= 2 mm air gap from helm!)
    # Front angled glass pane matching the 14-deg forward rake (strictly inside the front mullions, clear of shell!)
    # Shell front wall thickness is ~2.8 mm; place 0.8 mm thick glass strip centered in the window openings.
    # For zero overlap with mullions, place 4 individual front glass panes + 2 side panes!
    # Forward wall slope: dx/dz = (x_fwd_top - x_fwd_bot) / (z1 - z0) = 6.5 / 26.0 = 0.25 -> angle = 14.036 deg
    for idx, y_c in enumerate((-24.5, -8.5, 8.5, 24.5), start=1):
        # At Z = 173.8 (dz = 15.8 above z0=158), outer wall X = -350 + 0.25*15.8 = -346.05
        # Inner wall X = -348.85; place pane centered at X = -347.4, tilted -14.04 deg around Y!
        pane = (
            bd.Pos(-347.4, y_c, 173.8)
            * bd.Rot(0.0, 14.036, 0.0)
            * bd.Box(0.8, 13.0, 10.6)
        )
        pane.label = f"bridge_front_glass_{idx}"
        pane.material = mat_glass
        pane.color = spec.COLOR_BRIDGE_GLASS
        parts.append(pane)

    for side, s_tag in ((1.0, "port"), (-1.0, "stbd")):
        spane = bd.Pos(-368.0, side * (hw - 1.5), 173.8) * bd.Box(33.4, 0.8, 10.6)
        spane.label = f"bridge_side_glass_{s_tag}"
        spane.material = mat_glass
        spane.color = spec.COLOR_BRIDGE_GLASS
        parts.append(spane)

    # 4. Dark Interior Bridge Helm & ECDIS Console (strictly recessed >= 5 mm behind glass, zero mottling!)
    console = bd.Pos(-357.5, 0.0, z0 + 6.5) * bd.Box(7.0, 48.0, 8.0)
    console.label = "bridge_helm_console"
    console.material = mat_dark
    console.color = spec.COLOR_BRIDGE_DARK
    parts.append(console)

    # Central EV digital conning display screen accent (EV teal glow strip atop helm console)
    screen = bd.Pos(-356.5, 0.0, z0 + 11.1) * bd.Box(1.2, 22.0, 1.2)
    screen.label = "bridge_ev_conning_display"
    screen.material = mat_teal
    screen.color = spec.COLOR_EV_TEAL
    parts.append(screen)

    # 5. Full-Beam Cantilevered Port & Starboard Bridge Wings (|Y| = 39.0..83.0, X = -376..-354)
    # Wing deck floor (Z = 158..161.5), front/aft bulwark windbreaks (Z = 161.5..170.5), underside taper struts
    wing_x0, wing_x1 = -376.0, -354.0
    wing_cx = (wing_x0 + wing_x1) / 2.0  # -365.0
    wing_len = wing_x1 - wing_x0        # 22.0
    wing_span = 83.0 - hw               # 44.0 mm each side

    for side, s_tag in ((1.0, "port"), (-1.0, "stbd")):
        wy_mid = side * (hw + wing_span / 2.0)  # +/-61.0
        deck_slab = bd.Pos(wing_cx, wy_mid, z0 + 1.75) * bd.Box(wing_len, wing_span, 3.5)
        fwd_wall = bd.Pos(wing_x1 - 1.0, wy_mid, z0 + 7.5) * bd.Box(2.0, wing_span, 8.0)
        aft_wall = bd.Pos(wing_x0 + 1.0, wy_mid, z0 + 7.5) * bd.Box(2.0, wing_span, 8.0)
        tip_wall = bd.Pos(wing_cx, side * 82.0, z0 + 7.5) * bd.Box(wing_len, 2.0, 8.0)
        # Tapered underside cantilever knee bracket bridging Tier 3 side (|Y|=43, Z=150) to wing underside (Z=158)
        knee_pts = [
            (0.0, side * 43.0, 148.0),
            (0.0, side * 43.0, z0),
            (0.0, side * 74.0, z0),
        ]
        if side < 0:
            knee_pts = list(reversed(knee_pts))
        knee_face = bd.Face(bd.Wire([bd.Edge.make_line(knee_pts[i], knee_pts[(i + 1) % 3]) for i in range(3)]))
        knee = bd.Pos(wing_cx, 0.0, 0.0) * bd.extrude(knee_face, amount=wing_len / 2.0 - 2.0, both=True)

        wing_solid = (deck_slab + fwd_wall + aft_wall + tip_wall + knee).solids()[0]
        wing_solid.label = f"bridge_wing_{s_tag}"
        wing_solid.material = mat_white
        wing_solid.color = spec.COLOR_SUPER_WHITE
        parts.append(wing_solid)

        # Wing-tip docking thruster control pedestal (inside wing floor Z=161.5..169.5)
        ped = bd.Pos(wing_cx, side * 76.5, z0 + 7.5) * bd.Box(5.0, 4.5, 8.0)
        ped.label = f"wing_docking_console_{s_tag}"
        ped.material = mat_dark
        ped.color = spec.COLOR_BRIDGE_DARK
        parts.append(ped)

        # COLREGs Navigation Sidelight Housing on wing leading corner (Port=Red, Stbd=Green)
        nav = bd.Pos(wing_x1 + 1.2, side * 80.0, z0 + 9.5) * bd.Box(2.4, 3.2, 3.2)
        nav.label = f"nav_sidelight_{s_tag}"
        nav.material = mat_port_red if side > 0 else mat_stbd_grn
        nav.color = spec.COLOR_FIRE_RED if side > 0 else spec.COLOR_STBD_GREEN
        parts.append(nav)

    return parts


@memo
def _build_ev_fin_solar_and_mast() -> tuple[list[bd.Solid], bd.Solid, bd.Solid]:
    """Build the zero-emission EV technical mast fin (replacing diesel funnel), bridge-roof
    solar array, twin satellite radomes, swept radar mast (static), and articulated radar scanner.
    Returns (static_parts, mast_base_solid, radar_scanner_solid).
    """
    mat_white = materials.powder_coat(spec.COLOR_SUPER_WHITE, finish="satin", substrate=metals.mild_steel())
    mat_teal = materials.powder_coat(spec.COLOR_EV_TEAL, finish="gloss", substrate=metals.aluminum())
    mat_dark = materials.powder_coat(spec.COLOR_STEEL_DARK, finish="matte", substrate=metals.aluminum())
    mat_solar = materials.powder_coat(spec.COLOR_SOLAR_CELL, finish="gloss", substrate=metals.aluminum())
    mat_alum = materials.anodized("#D8DFE6")

    parts: list[bd.Solid] = []
    z_roof = spec.Z_BRIDGE_TOP  # 184.0

    # 1. Zero-Emission EV Aerodynamic Technical & HVAC Heat-Rejection Fin (aft of bridge, X=-414..-402, Z=158..208)
    # Replaces traditional diesel smokestack with sleek tapered white & EV teal marine telemetry fin!
    def _fin_rect(z: float, x0: float, x1: float, hy: float) -> bd.Face:
        pts = [(x0, -hy, z), (x1, -hy, z), (x1, hy, z), (x0, hy, z)]
        return bd.Face(bd.Wire([bd.Edge.make_line(pts[i], pts[(i + 1) % 4]) for i in range(4)]))

    ev_fin = bd.loft(
        [
            _fin_rect(spec.Z_TIER3_TOP, -413.5, -402.0, 14.0),
            _fin_rect(206.0, -411.0, -403.0, 7.5),
        ],
        ruled=True,
    ).solids()[0]
    ev_fin.label = "ev_zero_emission_fin"
    ev_fin.material = mat_white
    ev_fin.color = spec.COLOR_SUPER_WHITE
    parts.append(ev_fin)

    # Crown EV teal cap on the zero-emission fin (Z = 206.0..209.5)
    fin_cap = bd.loft(
        [
            _fin_rect(206.0, -411.0, -403.0, 7.5),
            _fin_rect(209.5, -410.0, -403.5, 5.5),
        ],
        ruled=True,
    ).solids()[0]
    fin_cap.label = "ev_fin_teal_crown"
    fin_cap.material = mat_teal
    fin_cap.color = spec.COLOR_EV_TEAL
    parts.append(fin_cap)

    # 2. Flush Marine Photovoltaic (Solar) Roof Array on Bridge Deck Roof (Z = 184.0..186.2)
    # 2 rows x 3 panels cleanly arranged across X = -394..-352, Y = -34..+34
    for r_idx, sx in enumerate((-386.0, -357.0), start=1):
        for c_idx, sy in enumerate((-23.0, 0.0, 23.0), start=1):
            # Skip central aft slot if mast sits at (-372, 0); here rows at -386 and -357 clear mast at -372!
            frame = bd.Pos(sx, sy, z_roof + 0.8) * bd.Box(16.0, 18.5, 1.6)
            frame.label = f"solar_frame_{r_idx}_{c_idx}"
            frame.material = mat_alum
            frame.color = "#D8DFE6"
            parts.append(frame)

            cell = bd.Pos(sx, sy, z_roof + 1.85) * bd.Box(14.8, 17.3, 0.5)
            cell.label = f"solar_panel_{r_idx}_{c_idx}"
            cell.material = mat_solar
            cell.color = spec.COLOR_SOLAR_CELL
            parts.append(cell)

    # 3. Twin White VSAT / Maritime Satellite Radomes (at X = -372, Y = +/-26, Z = 184..200)
    for side, s_tag in ((1.0, "port"), (-1.0, "stbd")):
        ped = bd.Pos(-372.0, side * 26.0, z_roof + 3.0) * bd.Cone(3.4, 2.4, 6.0)
        dome = bd.Pos(-372.0, side * 26.0, z_roof + 10.2) * bd.Sphere(5.0)
        radome = (ped + dome).solids()[0]
        radome.label = f"satcom_radome_{s_tag}"
        radome.material = mat_white
        radome.color = spec.COLOR_SUPER_WHITE
        parts.append(radome)

    # 4. Swept Aluminum Radar & Communications Mast (base at X = -372, Y = 0, Z = 184..258)
    # Tapered raked main mast column + transverse signal yardarm + radar scanner pedestal platform
    mast_col = bd.loft(
        [
            _fin_rect(z_roof, -375.5, -368.5, 3.2),
            _fin_rect(256.0, -378.0, -375.6, 1.2),
        ],
        ruled=True,
    )
    yardarm = bd.Pos(-375.0, 0.0, 224.0) * bd.Box(1.8, 38.0, 1.6)
    # Forward radar platform shelf at Z = 236..238.2, extending forward to X = -361.0
    radar_shelf = bd.Pos(-368.0, 0.0, 237.1) * bd.Box(17.5, 5.6, 2.2)
    radar_pedestal = bd.Pos(-361.5, 0.0, 239.2) * bd.Cylinder(2.0, 2.0)  # Top at Z = 240.2
    masthead_light = bd.Pos(-376.8, 0.0, 257.5) * bd.Cylinder(1.2, 3.0)

    mast_solid = (mast_col + yardarm + radar_shelf + radar_pedestal + masthead_light).solids()[0]
    mast_solid.label = "navigation_radar_mast"
    mast_solid.material = mat_white
    mast_solid.color = spec.COLOR_SUPER_WHITE

    # 5. Articulated X-Band Marine Radar Scanner Bar (rotates around vertical Z-axis at X=-361.5, Z=240.4)
    # 0.2 mm running clearance above radar_pedestal top (240.2); half-span 9.0 mm clears mast (-375) by >4.5 mm!
    hub = bd.Pos(-361.5, 0.0, 241.3) * bd.Cylinder(1.6, 1.8)
    bar = bd.Pos(-361.5, 0.0, 242.8) * bd.Box(1.8, 18.0, 1.4)
    scanner_solid = (hub + bar).solids()[0]
    scanner_solid.label = "radar_scanner"
    scanner_solid.material = mat_teal
    scanner_solid.color = spec.COLOR_EV_TEAL

    return parts, mast_solid, scanner_solid


@memo
def _build_freefall_lifeboat() -> list[bd.Solid]:
    """Build the SOLAS international-orange enclosed free-fall chemical-tanker lifeboat
    and angled steel launch ramp on the stern poop deck (X = -478..-436, centerline Y = 0).
    """
    mat_steel = materials.powder_coat(spec.COLOR_STEEL_DARK, finish="satin", substrate=metals.mild_steel())
    mat_orange = materials.powder_coat(spec.COLOR_LIFEBOAT_ORANGE, finish="gloss", substrate=metals.mild_steel())
    mat_win = materials.powder_coat(spec.COLOR_BRIDGE_DARK, finish="gloss", substrate=metals.aluminum())

    parts: list[bd.Solid] = []
    z_deck = spec.Z_MAIN_DECK  # 86.0

    # 1. Angled Steel Free-Fall Launch Skid & Twin A-Frame Support Davits
    # Two parallel inclined steel slide rails at Y = +/-4.8, sloping downward aft at 26 deg
    # Pivot center around (-457, 0, 102); rails span 36 mm along slope, supported by vertical deck legs
    rail_len = 36.0
    slope_deg = 26.0
    rail_cx, rail_cz = -456.0, 102.0

    skid_assy = None
    for side in (-1.0, 1.0):
        ry = side * 4.8
        rail = (
            bd.Pos(rail_cx, ry, rail_cz)
            * bd.Rot(0.0, -slope_deg, 0.0)
            * bd.Box(rail_len, 1.4, 2.2)
        )
        # Forward tall support stanchion at X = -443 (deck Z=86 to Z=108.5)
        fwd_leg = bd.Pos(-443.0, ry, (z_deck + 108.0) / 2.0) * bd.Box(2.0, 1.6, 108.0 - z_deck)
        # Aft shorter support stanchion at X = -468 (deck Z=86 to Z=96.0)
        aft_leg = bd.Pos(-468.0, ry, (z_deck + 96.0) / 2.0) * bd.Box(2.0, 1.6, 96.0 - z_deck)
        unit = rail + fwd_leg + aft_leg
        skid_assy = unit if skid_assy is None else (skid_assy + unit)

    # Transverse cross-bracing tie beams connecting the port & starboard launch legs
    brace_fwd = bd.Pos(-443.0, 0.0, 96.0) * bd.Box(1.8, 9.6, 1.8)
    brace_aft = bd.Pos(-468.0, 0.0, 91.5) * bd.Box(1.8, 9.6, 1.8)
    skid_solid = (skid_assy + brace_fwd + brace_aft).solids()[0]
    skid_solid.label = "lifeboat_launch_ramp"
    skid_solid.material = mat_steel
    skid_solid.color = spec.COLOR_STEEL_DARK
    parts.append(skid_solid)

    # 2. Streamlined SOLAS Safety-Orange Enclosed Free-Fall Lifeboat (cradled 0.4 mm cleanly above rails!)
    # Build upright along X (length 32 mm, width 11.4 mm, height 10.4 mm) then tilt -26 deg to sit on rails
    def _lb_section(x: float, hw: float, z_bot: float, z_top: float) -> bd.Face:
        pts = [
            (x, -hw * 0.55, z_bot),
            (x, hw * 0.55, z_bot),
            (x, hw, z_bot + (z_top - z_bot) * 0.45),
            (x, hw * 0.65, z_top),
            (x, -hw * 0.65, z_top),
            (x, -hw, z_bot + (z_top - z_bot) * 0.45),
        ]
        return bd.Face(bd.Wire([bd.Edge.make_line(pts[i], pts[(i + 1) % len(pts)]) for i in range(len(pts))]))

    lb_raw = bd.loft(
        [
            _lb_section(-16.0, 1.2, 2.2, 5.2),     # Pointed plunge bow (facing aft -X for stern launch!)
            _lb_section(-10.0, 4.6, 0.2, 8.8),
            _lb_section(0.0, 5.7, 0.0, 10.2),
            _lb_section(10.0, 5.4, 0.0, 10.0),
            _lb_section(15.5, 4.4, 0.5, 8.8),      # Enclosed stern boarding transom
        ],
        ruled=False,
    ).solids()[0]

    # Position lifeboat cleanly atop the inclined rail top surface (rail half-height = 1.1 + 0.4 mm gap = 1.5 mm)
    lb_loc = bd.Pos(rail_cx, 0.0, rail_cz) * bd.Rot(0.0, -slope_deg, 0.0) * bd.Pos(0.0, 0.0, 1.5)
    lifeboat = lb_loc * lb_raw
    lifeboat.label = "solas_freefall_lifeboat"
    lifeboat.material = mat_orange
    lifeboat.color = spec.COLOR_LIFEBOAT_ORANGE
    parts.append(lifeboat)

    # Darkened cockpit observation visor strip cleanly trimmed flush atop the curved canopy
    visor_raw = (bd.Pos(7.5, 0.0, 10.15) * bd.Box(4.8, 5.6, 0.8) - lb_raw).solids()[0]
    visor = lb_loc * visor_raw
    visor.label = "lifeboat_canopy_window"
    visor.material = mat_win
    visor.color = spec.COLOR_BRIDGE_DARK
    parts.append(visor)

    return parts


@model
def superstructure():
    """Complete aft accommodation block, panoramic EV bridge, solar roof, articulated radar mast,
    and stern SOLAS free-fall lifeboat assembly.
    """
    tiers = _build_accommodation_tiers()
    bridge = _build_panoramic_bridge()
    roof_parts, mast_solid, scanner_solid = _build_ev_fin_solar_and_mast()
    lifeboat_parts = _build_freefall_lifeboat()

    # Articulated X-Band Radar Scanner RevoluteJoint about vertical Z-axis at (-361.5, 0, 240.4)
    radar_axis = bd.Axis((-361.5, 0.0, 240.4), (0.0, 0.0, 1.0))
    radar_j = bd.RevoluteJoint("radar_spin", mast_solid, axis=radar_axis, angular_range=(-360.0, 360.0))
    bd.RigidJoint("radar_spin", scanner_solid, radar_j.location)
    radar_j.connect_to(scanner_solid.joints["radar_spin"], angle=0.0)

    mast_grp = bd.Compound(children=[mast_solid, scanner_solid], label="radar_mast_assembly")

    return bd.Compound(
        children=[
            bd.Compound(children=tiers, label="accommodation_tiers"),
            bd.Compound(children=bridge, label="panoramic_bridge"),
            bd.Compound(children=roof_parts, label="ev_roof_and_solar"),
            mast_grp,
            bd.Compound(children=lifeboat_parts, label="stern_freefall_lifeboat"),
        ],
        label="superstructure",
    )


if __name__ == "__main__":
    superstructure()
