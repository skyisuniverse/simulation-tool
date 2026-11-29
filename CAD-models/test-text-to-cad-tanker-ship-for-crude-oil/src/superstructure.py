"""Modern aerodynamic aft superstructure, panoramic bridge, EV thermal-cooling fin, solar roof, and stern free-fall lifeboat.

Zero-emission architecture: replaces the conventional diesel exhaust funnel with an aerodynamic
liquid-cooling radiator fin tower, integrated solar PV roof panels, and sweeping cantilevered bridge wings.
"""

import build123d as bd
from cad import model

from spec import (
    COL_DECK_SLATE,
    COL_EV_CYAN,
    COL_EV_CYAN_GLOW,
    COL_GLASS_TINT,
    COL_HULL_NAVY,
    COL_LIFEBOAT_ORG,
    COL_SAFETY_YEL,
    COL_SOLAR_BLUE,
    COL_SUPER_WHITE,
    COL_TRIM_DARK,
    COL_VALVE_RED,
    X_SUPER_FWD,
    Z_DECK_TOP,
    apply_emissive,
    apply_marine_paint,
    apply_metal,
    apply_smoked_glass,
)


def _chamfered_deck_block(
    x_aft: float,
    x_fwd: float,
    half_w: float,
    z_bot: float,
    height: float,
    fwd_chamfer: float = 18.0,
    aft_chamfer: float = 6.0,
) -> bd.Solid:
    """Create a sleek chamfered hexagonal/octagonal accommodation tier extruded upward along +Z."""
    pts = [
        bd.Vector(x_aft + aft_chamfer, -half_w, z_bot),
        bd.Vector(x_fwd - fwd_chamfer, -half_w, z_bot),
        bd.Vector(x_fwd, -half_w + fwd_chamfer, z_bot),
        bd.Vector(x_fwd, half_w - fwd_chamfer, z_bot),
        bd.Vector(x_fwd - fwd_chamfer, half_w, z_bot),
        bd.Vector(x_aft + aft_chamfer, half_w, z_bot),
        bd.Vector(x_aft, half_w - aft_chamfer, z_bot),
        bd.Vector(x_aft, -half_w + aft_chamfer, z_bot),
    ]
    return bd.extrude(bd.Face(bd.Wire.make_polygon(pts)), amount=height, dir=(0, 0, 1))


def _window_strip_band(
    x_aft: float,
    x_fwd: float,
    half_w: float,
    z_bot: float,
    height: float,
    fwd_chamfer: float,
    offset_out: float = 0.7,
    thk: float = 0.6,
) -> bd.Solid:
    """Create a wraparound glazing strip sitting cleanly outside a deck tier with an air gap."""
    # Front and angled corner + side windows as a thin offset shell (open at aft end)
    r_in = offset_out
    r_out = offset_out + thk
    w_in = half_w + r_in
    w_out = half_w + r_out
    xf_in = x_fwd + r_in
    xf_out = x_fwd + r_out

    # Create thin wraparound frame by subtracting inner prism from outer prism, trimmed aft of x_aft
    outer = _chamfered_deck_block(x_aft, xf_out, w_out, z_bot, height, fwd_chamfer + 0.3, 0.0)
    inner = _chamfered_deck_block(x_aft - 2.0, xf_in, w_in, z_bot - 1.0, height + 2.0, fwd_chamfer + 0.1, 0.0)
    # Trim off the aft face so windows wrap forward + both sides only
    aft_trim = bd.Pos(x_aft - 5.0, 0, z_bot - 2.0) * bd.Box(
        16.0, 2.0 * w_out + 10.0, height + 4.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    band = outer - [inner, aft_trim]
    return band


@model
def radar_scanner():
    """Rotating X-band marine radar scanner bar built at world position (-566, 0, 342.5)."""
    rx, ry, rz = -566.0, 0.0, 342.5
    ped = bd.Pos(rx, ry, rz) * bd.Cylinder(
        radius=2.2, height=3.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    bar = bd.Pos(rx, ry, rz + 3.0) * bd.Box(
        2.6, 26.0, 1.8, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    radar = ped + bar
    radar.label = "radar_scanner"
    apply_marine_paint(radar, COL_SUPER_WHITE, roughness=0.25, metalness=0.14)
    return radar


def _build_superstructure_tiers() -> list[bd.Shape]:
    """Build 4 stepped accommodation tiers, cantilevered bridge wings, and wraparound glazing."""
    parts: list[bd.Shape] = []
    z1 = Z_DECK_TOP             # 153.0
    z2 = z1 + 30.0              # 183.0
    z3 = z2 + 28.0              # 211.0
    z4 = z3 + 27.0              # 238.0
    z5 = z4 + 32.0              # 270.0 (Bridge roof)

    # Tier 1: Poop & Cargo Control Room Deck (X = -705..-495, W = 194)
    t1 = _chamfered_deck_block(-705.0, X_SUPER_FWD, 97.0, z1, 30.0, fwd_chamfer=22.0, aft_chamfer=10.0)
    # Tier 2: Crew Accommodation Deck (X = -694..-506, W = 172)
    t2 = _chamfered_deck_block(-694.0, -506.0, 86.0, z2, 28.0, fwd_chamfer=20.0, aft_chamfer=10.0)
    # Tier 3: Officer & Operations Deck (X = -682..-518, W = 148)
    t3 = _chamfered_deck_block(-682.0, -518.0, 74.0, z3, 27.0, fwd_chamfer=18.0, aft_chamfer=8.0)

    # Tier 4: Panoramic Reverse-Raked Navigation Bridge (X = -645..-526 bottom -> -516 top)
    b_bot_pts = [
        bd.Vector(-645.0, -68.0, z4),
        bd.Vector(-544.0, -68.0, z4),
        bd.Vector(-526.0, -50.0, z4),
        bd.Vector(-526.0, 50.0, z4),
        bd.Vector(-544.0, 68.0, z4),
        bd.Vector(-645.0, 68.0, z4),
    ]
    b_top_pts = [
        bd.Vector(-645.0, -68.0, z5),
        bd.Vector(-534.0, -68.0, z5),
        bd.Vector(-516.0, -50.0, z5),
        bd.Vector(-516.0, 50.0, z5),
        bd.Vector(-534.0, 68.0, z5),
        bd.Vector(-645.0, 68.0, z5),
    ]
    bridge_core = bd.loft(
        [bd.Face(bd.Wire.make_polygon(b_bot_pts)), bd.Face(bd.Wire.make_polygon(b_top_pts))],
        ruled=True,
    )

    # Swept Cantilevered Full-Beam Bridge Wings (Y = +-68 out to +-142 mm for precision berthing)
    wing_solids = []
    for side in (1, -1):
        # Inner section (at bridge side Y=+-68) to wingtip (Y=+-142)
        y_in = side * 66.0
        y_out = side * 142.0
        w_in_pts = [
            bd.Vector(-598.0, y_in, z4 + 2.0),
            bd.Vector(-544.0, y_in, z4 + 2.0),
            bd.Vector(-540.0, y_in, z4 + 22.0),
            bd.Vector(-598.0, y_in, z4 + 22.0),
        ]
        w_out_pts = [
            bd.Vector(-588.0, y_out, z4 + 12.0),
            bd.Vector(-552.0, y_out, z4 + 12.0),
            bd.Vector(-548.0, y_out, z4 + 23.0),
            bd.Vector(-588.0, y_out, z4 + 23.0),
        ]
        wing = bd.loft(
            [bd.Face(bd.Wire.make_polygon(w_in_pts)), bd.Face(bd.Wire.make_polygon(w_out_pts))],
            ruled=True,
        )
        # Sleek open bridge-wing dodger parapet on top of wingtip
        wing_solids.append(wing)

    # Bridge roof brow visor (modern yacht/ship sunshade overhang)
    brow_pts = [
        bd.Vector(-647.0, -70.0, z5),
        bd.Vector(-532.0, -70.0, z5),
        bd.Vector(-512.0, -50.0, z5),
        bd.Vector(-512.0, 50.0, z5),
        bd.Vector(-532.0, 70.0, z5),
        bd.Vector(-647.0, 70.0, z5),
    ]
    bridge_roof = bd.extrude(bd.Face(bd.Wire.make_polygon(brow_pts)), amount=3.0, dir=(0, 0, 1))

    main_house = t1 + t2 + t3 + bridge_core + bridge_roof + wing_solids[0] + wing_solids[1]
    main_house.label = "superstructure_body"
    apply_marine_paint(main_house, COL_SUPER_WHITE, roughness=0.26, metalness=0.10)
    parts.append(main_house)

    # Dark architectural window backing frames (flush +0.1 mm outside tiers) + Smoked Glass (+0.7 mm air gap)
    backing_list = [
        _window_strip_band(-686.0, X_SUPER_FWD, 97.0, z1 + 15.0, 7.5, 22.0, offset_out=0.05, thk=0.35),
        _window_strip_band(-676.0, -506.0, 86.0, z2 + 13.0, 7.5, 20.0, offset_out=0.05, thk=0.35),
        _window_strip_band(-666.0, -518.0, 74.0, z3 + 12.0, 7.5, 18.0, offset_out=0.05, thk=0.35),
    ]
    backings = backing_list[0] + backing_list[1] + backing_list[2]
    backings.label = "window_recess_frames"
    apply_marine_paint(backings, COL_TRIM_DARK, roughness=0.45, metalness=0.15)
    parts.append(backings)

    glass_list = [
        _window_strip_band(-684.0, X_SUPER_FWD, 97.0, z1 + 15.5, 6.5, 22.0, offset_out=0.9, thk=0.6),
        _window_strip_band(-674.0, -506.0, 86.0, z2 + 13.5, 6.5, 20.0, offset_out=0.9, thk=0.6),
        _window_strip_band(-664.0, -518.0, 74.0, z3 + 12.5, 6.5, 18.0, offset_out=0.9, thk=0.6),
    ]

    # Reverse-raked Bridge Panoramic Windshield (sits 1.0 mm clear in front of bridge_core face)
    zb0 = z4 + 10.0  # 248.0
    zb1 = z4 + 27.0  # 265.0
    # Interpolate bridge forward slope: at z4(238)->-526, at z5(270)->-516 => slope = +10/32 per mm Z
    dx0 = (zb0 - z4) * (10.0 / 32.0)  # +3.125
    dx1 = (zb1 - z4) * (10.0 / 32.0)  # +8.4375

    def _bridge_glass_shell(off: float, thk: float) -> bd.Solid:
        # 3-panel reverse-raked panoramic bridge windshield (front + 45-deg port/stbd chamfers)
        # Stops cleanly inboard/forward of cantilevered bridge wings (Y=+-68, X=-540)
        def _ring(z_val: float, dx: float) -> list[bd.Vector]:
            return [
                # Outer profile (pushed forward along +X by off+thk)
                bd.Vector(-539.0 + dx + off + thk, -63.0, z_val),
                bd.Vector(-526.0 + dx + off + thk, -50.0, z_val),
                bd.Vector(-526.0 + dx + off + thk, 50.0, z_val),
                bd.Vector(-539.0 + dx + off + thk, 63.0, z_val),
                # Inner profile (pushed forward along +X by off, clear of bridge_core wall)
                bd.Vector(-539.0 + dx + off, 63.0, z_val),
                bd.Vector(-526.0 + dx + off, 50.0, z_val),
                bd.Vector(-526.0 + dx + off, -50.0, z_val),
                bd.Vector(-539.0 + dx + off, -63.0, z_val),
            ]

        return bd.loft(
            [
                bd.Face(bd.Wire.make_polygon(_ring(zb0, dx0))),
                bd.Face(bd.Wire.make_polygon(_ring(zb1, dx1))),
            ],
            ruled=True,
        )

    bridge_backing = _bridge_glass_shell(off=0.08, thk=0.35)
    bridge_backing.label = "bridge_window_frame"
    apply_marine_paint(bridge_backing, COL_TRIM_DARK, roughness=0.45, metalness=0.15)
    parts.append(bridge_backing)

    bridge_glass = _bridge_glass_shell(off=1.1, thk=0.7)
    glass_all = glass_list[0] + glass_list[1] + glass_list[2] + bridge_glass
    glass_all.label = "superstructure_glazing"
    apply_smoked_glass(glass_all, COL_GLASS_TINT)
    parts.append(glass_all)

    # Signature EV Cyan Fascia Band wrapping Tier 3 brow (Z = 235..238)
    ev_trim = _window_strip_band(-680.0, -518.0, 74.0, z4 - 3.5, 3.0, 18.0, offset_out=0.2, thk=0.8)
    ev_trim.label = "superstructure_ev_trim"
    apply_marine_paint(ev_trim, COL_EV_CYAN, roughness=0.22, metalness=0.14)
    parts.append(ev_trim)

    # Bridge-wing Navigation Sidelights (Port Red, Starboard Green)
    port_nav = bd.Pos(-550.0, 141.0, z4 + 23.0) * bd.Box(
        6.0, 3.0, 4.5, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    port_nav.label = "nav_light_port"
    apply_emissive(port_nav, COL_VALVE_RED, intensity=1.1)
    parts.append(port_nav)

    stbd_nav = bd.Pos(-550.0, -141.0, z4 + 23.0) * bd.Box(
        6.0, 3.0, 4.5, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    stbd_nav.label = "nav_light_stbd"
    apply_emissive(stbd_nav, "#18C964", intensity=1.1)
    parts.append(stbd_nav)

    return parts


def _build_ev_cooling_fin_and_mast() -> list[bd.Shape]:
    """Build zero-emission EV thermal-cooling fin tower, communications mast, radomes, and solar PV arrays."""
    parts: list[bd.Shape] = []
    z_roof = Z_DECK_TOP + 120.0  # 273.0 (top of bridge_roof brow)
    z_t3_top = Z_DECK_TOP + 85.0  # 238.0 (top of Tier 3 aft of bridge)

    # 1. Aerodynamic EV Liquid-Cooling Thermal Fin Tower (replaces diesel exhaust funnel!)
    # Base sits cleanly on Tier 3 aft roof (X=-676..-645, Z=238) & Bridge roof (X=-645..-615, Z=273)
    # Keep tower cleanly on Tier 3 roof aft of bridge (X = -676..-647) rising up to Z = 320 mm!
    fin_bot = [
        bd.Vector(-678.0, -18.0, z_t3_top),
        bd.Vector(-647.5, -24.0, z_t3_top),
        bd.Vector(-647.5, 24.0, z_t3_top),
        bd.Vector(-678.0, 18.0, z_t3_top),
    ]
    fin_top = [
        bd.Vector(-686.0, -10.0, 318.0),
        bd.Vector(-660.0, -14.0, 326.0),
        bd.Vector(-660.0, 14.0, 326.0),
        bd.Vector(-686.0, 10.0, 318.0),
    ]
    fin_body = bd.loft(
        [bd.Face(bd.Wire.make_polygon(fin_bot)), bd.Face(bd.Wire.make_polygon(fin_top))],
        ruled=True,
    )
    fin_body.label = "ev_thermal_cooling_fin"
    apply_marine_paint(fin_body, COL_HULL_NAVY, roughness=0.30, metalness=0.18)
    parts.append(fin_body)

    # Sleek glowing Electric Cyan vertical/swept telemetry blade cleanly ahead of fin leading edge
    # Fin front edge interpolates linearly from (-647.5 at Z=238) to (-660.0 at Z=326)
    z_bl_lo = z_roof + 1.0  # 274.0 -> fin front X = -647.5 - 12.5*(36/88) = -652.61
    z_bl_hi = 325.0         # fin front X = -647.5 - 12.5*(87/88) = -659.86
    x_bl_lo = -652.2
    x_bl_hi = -659.4
    blade_pts = [
        bd.Vector(x_bl_lo, 0.0, z_bl_lo),
        bd.Vector(x_bl_lo + 2.2, 0.0, z_bl_lo),
        bd.Vector(x_bl_hi + 2.2, 0.0, z_bl_hi),
        bd.Vector(x_bl_hi, 0.0, z_bl_hi),
    ]
    ev_blade = bd.extrude(bd.Face(bd.Wire.make_polygon(blade_pts)), amount=5.0, dir=(0, 1, 0), both=True)
    ev_blade.label = "ev_fin_glow_blade"
    apply_emissive(ev_blade, COL_EV_CYAN_GLOW, intensity=1.2)
    parts.append(ev_blade)

    # Dark radiator louver grilles seated cleanly outside both flanks of thermal fin
    louver_list = []
    for side in (1, -1):
        for k in range(5):
            zk = 282.0 + k * 6.5
            # Max half-width of fin at z_lo = zk - 1.2 is at front corner: 24.0 - 10.0 * ((z_lo - 238)/88)
            u_lo = (zk - 1.2 - z_t3_top) / 88.0
            y_surf = 24.0 - 10.0 * u_lo
            y_flank = side * (y_surf + 1.2)
            x_ctr = -665.0 - 8.0 * u_lo
            louver_list.append(bd.Pos(x_ctr, y_flank, zk) * bd.Box(14.0, 1.6, 2.2))
    louvers = louver_list[0]
    for lv in louver_list[1:]:
        louvers = louvers + lv
    louvers.label = "thermal_fin_louvers"
    apply_marine_paint(louvers, COL_TRIM_DARK, roughness=0.50, metalness=0.25)
    parts.append(louvers)

    # 2. Integrated Navigation & Communications Radar Mast on Bridge Roof (X = -566, Z = 273..342)
    mx = -566.0
    m_base = bd.Pos(mx, 0, z_roof) * bd.Box(
        14.0, 10.0, 4.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    # Tapered swept-back mast column
    mc_bot = [
        bd.Vector(mx - 6.0, -4.5, z_roof + 4.0),
        bd.Vector(mx + 6.0, -4.5, z_roof + 4.0),
        bd.Vector(mx + 6.0, 4.5, z_roof + 4.0),
        bd.Vector(mx - 6.0, 4.5, z_roof + 4.0),
    ]
    mc_top = [
        bd.Vector(mx - 3.5, -2.5, 342.0),
        bd.Vector(mx + 3.5, -2.5, 342.0),
        bd.Vector(mx + 3.5, 2.5, 342.0),
        bd.Vector(mx - 3.5, 2.5, 342.0),
    ]
    m_col = bd.loft(
        [bd.Face(bd.Wire.make_polygon(mc_bot)), bd.Face(bd.Wire.make_polygon(mc_top))],
        ruled=True,
    )
    # Cross-tree yardarms & secondary S-band radar platform
    yard1 = bd.Pos(mx, 0, 314.0) * bd.Box(3.5, 42.0, 2.2)
    yard2 = bd.Pos(mx + 6.0, 0, 326.0) * bd.Box(10.0, 12.0, 1.8)
    sband = bd.Pos(mx + 8.0, 0, 328.5) * bd.Box(2.2, 18.0, 1.6)
    # Tall masthead antenna spire (offset aft of rotating X-band radar at Z=342.5)
    spire = bd.Pos(mx - 2.0, -16.0, 315.0) * bd.Cylinder(
        radius=0.6, height=44.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    spire2 = bd.Pos(mx - 2.0, 16.0, 315.0) * bd.Cylinder(
        radius=0.6, height=34.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    mast = m_base + m_col + yard1 + yard2 + sband + spire + spire2
    mast.label = "navigation_radar_mast"
    apply_marine_paint(mast, COL_SUPER_WHITE, roughness=0.28, metalness=0.14)
    parts.append(mast)

    # 3. Twin Maritime Satcom / Starlink Radome Domes on Bridge Roof
    radomes = []
    for side in (1, -1):
        ped = bd.Pos(-600.0, side * 42.0, z_roof) * bd.Cylinder(
            radius=3.5, height=7.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
        )
        dome = bd.Pos(-600.0, side * 42.0, z_roof + 11.5) * bd.Sphere(radius=7.2)
        radomes.extend([ped, dome])
    radome_net = radomes[0]
    for r in radomes[1:]:
        radome_net = radome_net + r
    radome_net.label = "satcom_radomes"
    apply_marine_paint(radome_net, COL_SUPER_WHITE, roughness=0.20, metalness=0.05)
    parts.append(radome_net)

    # 4. Integrated Solar Photovoltaic Roof Panels (auxiliary hotel & avionics power)
    solar_frames = []
    solar_cells = []
    # Bridge roof solar banks flanking the mast (Port & Starboard)
    for side in (1, -1):
        for sx in (-624.0, -562.0):
            sy = side * 40.0 if sx > -590.0 else side * 14.0
            if sx < -590.0:
                sy = side * 40.0  # clear of radomes at X=-600, Y=+-42 -> place at X=-626, Y=+-36
                sx = -626.0
                sy = side * 36.0
            else:
                sx = -556.0
                sy = side * 42.0
            frame = bd.Pos(sx, sy, z_roof) * bd.Box(
                28.0, 34.0, 2.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
            )
            cell = bd.Pos(sx, sy, z_roof + 2.0) * bd.Box(
                25.6, 31.6, 0.8, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
            )
            solar_frames.append(frame)
            solar_cells.append(cell)

    # Aft Tier 3 roof solar banks flanking the EV cooling fin
    for side in (1, -1):
        frame = bd.Pos(-663.0, side * 48.0, z_t3_top) * bd.Box(
            28.0, 34.0, 2.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
        )
        cell = bd.Pos(-663.0, side * 48.0, z_t3_top + 2.0) * bd.Box(
            25.6, 31.6, 0.8, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
        )
        solar_frames.append(frame)
        solar_cells.append(cell)

    sf = solar_frames[0]
    for f in solar_frames[1:]:
        sf = sf + f
    sf.label = "solar_pv_frames"
    apply_metal(sf, "aluminum", "#C5CFD6", roughness=0.30)
    parts.append(sf)

    sc = solar_cells[0]
    for c in solar_cells[1:]:
        sc = sc + c
    sc.label = "solar_pv_panels"
    apply_marine_paint(sc, COL_SOLAR_BLUE, roughness=0.14, metalness=0.35)
    parts.append(sc)

    return parts


def _build_freefall_lifeboat() -> list[bd.Shape]:
    """Build iconic tanker stern free-fall enclosed lifeboat & sloped launch gantry ramp."""
    parts: list[bd.Shape] = []
    # Sloped launch skid at 30 deg downward toward stern (-X), centerline Y=0, X=-710..-780
    x_hi, z_hi = -712.0, Z_DECK_TOP + 34.0   # 187.0
    x_lo, z_lo = -776.0, Z_DECK_TOP + 6.0    # 159.0
    x_mid = (x_hi + x_lo) / 2.0              # -744.0
    z_mid = (z_hi + z_lo) / 2.0              # 173.0
    pitch_deg = -23.6  # Slopes down toward -X (atan2(28, 64) = 23.6 deg; +pitch lifts -X, -pitch drops -X? Wait: check!)
    # Check Rot(0, theta, 0): x' = x*cos + z*sin, z' = -x*sin + z*cos.
    # For x < 0 (-X aft): z' = -(-|x|)*sin = +|x|*sin! So to DROP -X downward, theta MUST BE NEGATIVE (-23.6 deg)!
    # Let's double-check: for x = -30, theta = -23.6 deg: z' = -(-30)*(-0.4) = -12 (DOWN!). Exact!

    # Launch gantry twin rails + support stanchions resting on Z_DECK_TOP = 153
    rail_l = bd.Pos(x_mid, 6.2, z_mid) * bd.Rot(0, pitch_deg, 0) * bd.Box(70.0, 2.0, 2.6)
    rail_r = bd.Pos(x_mid, -6.2, z_mid) * bd.Rot(0, pitch_deg, 0) * bd.Box(70.0, 2.0, 2.6)
    # Crossbars between rails
    cross1 = bd.Pos(x_mid + 20.0, 0, z_mid + 8.5) * bd.Rot(0, pitch_deg, 0) * bd.Box(2.5, 11.0, 2.0)
    cross2 = bd.Pos(x_mid - 20.0, 0, z_mid - 8.5) * bd.Rot(0, pitch_deg, 0) * bd.Box(2.5, 11.0, 2.0)
    # Vertical support A-frame legs standing cleanly on Z_DECK_TOP = 153 up to rail underside
    legs = []
    for lx, lz_top in ((-718.0, 183.0), (-744.0, 172.0), (-768.0, 161.5)):
        for side in (1, -1):
            legs.append(
                bd.Pos(lx, side * 6.2, Z_DECK_TOP)
                * bd.Box(2.2, 2.0, lz_top - Z_DECK_TOP, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
            )
    gantry = rail_l + rail_r + cross1 + cross2
    for lg in legs:
        gantry = gantry + lg
    gantry.label = "lifeboat_launch_ramp"
    apply_marine_paint(gantry, COL_HULL_NAVY, roughness=0.45, metalness=0.22)
    parts.append(gantry)

    # Streamlined SOLAS International Orange Enclosed Free-Fall Lifeboat (flat transom stern, clean bow)
    with bd.BuildSketch(bd.Plane.XZ) as lb_sk:
        with bd.BuildLine():
            bd.Spline(
                [(-28.0, 0.0), (-23.0, 4.8), (-11.0, 8.2), (10.0, 8.2)],
                tangents=((0, 1), (1, 0)),
            )
            bd.Line((10.0, 8.2), (23.0, 6.2))
            bd.Line((23.0, 6.2), (23.0, 0.0))
            bd.Line((23.0, 0.0), (-28.0, 0.0))
        bd.make_face()
    lb_raw = bd.revolve(lb_sk.face(), axis=bd.Axis.X, revolution_arc=360)
    # Flatten bottom slightly and widen into realistic enclosed lifeboat cross-section
    lb_scaled = bd.scale(lb_raw, (1.0, 1.08, 0.92))
    # Position cleanly above launch skid centerline (normal offset = +9.6 mm perpendicular to ramp)
    lifeboat = (
        bd.Pos(x_mid, 0.0, z_mid)
        * bd.Rot(0, pitch_deg, 0)
        * bd.Pos(0.0, 0.0, 9.8)
        * lb_scaled
    )
    lifeboat.label = "freefall_lifeboat"
    apply_marine_paint(lifeboat, COL_LIFEBOAT_ORG, roughness=0.26, metalness=0.06)
    parts.append(lifeboat)

    return parts


@model
def superstructure_static():
    """Complete aft superstructure, panoramic bridge, EV thermal fin, solar roof, and stern lifeboat."""
    children = [
        *_build_superstructure_tiers(),
        *_build_ev_cooling_fin_and_mast(),
        *_build_freefall_lifeboat(),
    ]
    return bd.Compound(children=children, label="superstructure_static")


@model
def superstructure():
    """Standalone preview assembly of the aft superstructure including the radar scanner."""
    return bd.Compound(
        children=[superstructure_static().shape, radar_scanner().shape],
        label="superstructure",
    )


if __name__ == "__main__":
    radar_scanner()
    superstructure_static()
    superstructure()
