"""Aft accommodation superstructure, full-beam navigation bridge, EV thermal tower,
integrated solar PV arrays, navigation/radar mast, and SOLAS free-fall lifeboat
for the EV-140 Bulker Ship.

No diesel exhaust funnel: replaced by a sleek zero-emission EV Thermal Management
& Battery Cooling Tower with heat-exchanger louvers and twin silent axial roof fans.
"""

from __future__ import annotations

import build123d as bd
from bd_materials import metals
from cad import model
from cad.build123d import materials, paint

import spec


def _steel_mat(hex_color: str, roughness: float = 0.40):
    mat = materials.powder_coat(hex_color, finish="satin", substrate=metals.mild_steel())
    mat.pbr = mat.pbr.override(roughness=roughness)
    return mat


def _build_accommodation_and_bridge() -> bd.Solid:
    """5-tier stepped marine white accommodation block with forward-raked panoramic bridge & wings."""
    z1 = spec.DECK_Z          # 13,500
    z2 = z1 + 3_000.0         # 16,500
    z3 = z2 + 2_800.0         # 19,300
    z4 = z3 + 2_800.0         # 22,100
    z5 = z4 + 2_800.0         # 24,900 (Bridge deck)
    z6 = z5 + 3_100.0         # 28,000 (Compass deck)

    # Tier 1: Power conversion & switchboard house (-62,200 .. -44,800, Y = ±9,160)
    t1 = bd.Pos(-53_500.0, 0.0, z1) * bd.Box(
        17_400.0, 18_320.0, z2 - z1,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    # Tier 2: Crew quarters (-60,800 .. -46,400, Y = ±8,100)
    t2 = bd.Pos(-53_600.0, 0.0, z2 - 20.0) * bd.Box(
        14_400.0, 16_200.0, z3 - z2 + 20.0,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    # Tier 3: Officers & mess (-59,400 .. -47,400, Y = ±7,200)
    t3 = bd.Pos(-53_400.0, 0.0, z3 - 20.0) * bd.Box(
        12_000.0, 14_400.0, z4 - z3 + 20.0,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    # Tier 4: Captain & ship office (-58,200 .. -48,400, Y = ±6,400)
    t4 = bd.Pos(-53_300.0, 0.0, z4 - 20.0) * bd.Box(
        9_800.0, 12_800.0, z5 - z4 + 20.0,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )

    # Tier 5: Navigation Wheelhouse with classic 15-deg forward-raked anti-glare bridge front!
    bridge_pts = [
        (-57_200.0, z5 - 20.0),
        (-47_400.0, z5 - 20.0),
        (-46_600.0, z6),          # forward rake at top!
        (-57_200.0, z6),
    ]
    b_face = bd.Face(bd.Wire.make_polygon([bd.Vector(x, 0.0, z) for x, z in bridge_pts]))
    if b_face.normal_at().Y < 0:
        b_face = -b_face
    t5_core = bd.extrude(b_face, amount=6_600.0, both=True)  # width 13,200 mm

    # Full-beam enclosed bridge docking wings spanning Y = -12,200 .. +12,200 (24.4 m!)
    wing_pts = [
        (-51_000.0, z5),
        (-47_400.0, z5),
        (-46_650.0, z6 - 200.0),
        (-51_000.0, z6 - 200.0),
    ]
    w_face = bd.Face(bd.Wire.make_polygon([bd.Vector(x, 0.0, z) for x, z in wing_pts]))
    if w_face.normal_at().Y < 0:
        w_face = -w_face
    bridge_wings = bd.extrude(w_face, amount=12_200.0, both=True)

    # Structural triangular under-wing support brackets anchoring bridge wings into Tier 4
    brackets: list[bd.Solid] = []
    for sy in (-1.0, 1.0):
        bk_pts = [
            (sy * 6_350.0, z5 + 20.0),
            (sy * 11_600.0, z5 + 20.0),
            (sy * 6_350.0, z5 - 2_250.0),
        ]
        bk_f = bd.Face(bd.Wire.make_polygon([bd.Vector(-49_200.0, y, z) for y, z in bk_pts]))
        if bk_f.normal_at().X < 0:
            bk_f = -bk_f
        brackets.append(bd.extrude(bk_f, amount=420.0, both=True))

    # Overhanging dark-slate anti-glare sun-visor brow along top of wheelhouse & wings
    brow = bd.Pos(-46_600.0, 0.0, z6 - 220.0) * bd.Box(
        950.0, 24_600.0, 220.0,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )

    # Recessed cabin window dark trims (raised 45 mm dark architectural window ribbons on Tiers 2-4)
    # Using shallow proud window frames avoids any boolean-cut Z-fighting and reads super sharp!
    win_bands: list[bd.Solid] = []
    tier_specs = [
        (z2, -46_400.0, 14_400.0, 8_100.0, -53_600.0),
        (z3, -47_400.0, 12_000.0, 7_200.0, -53_400.0),
        (z4, -48_400.0, 9_800.0, 6_400.0, -53_300.0),
    ]
    for tz, x_fwd, tl, hw, txc in tier_specs:
        # Front bridge-facing cabin windows (5 evenly spaced windows per tier)
        for i in range(5):
            wy = -(hw - 1_500.0) + 2.0 * (hw - 1_500.0) * i / 4.0
            win_bands.append(
                bd.Pos(x_fwd + 25.0, wy, tz + 1_150.0)
                * bd.Box(70.0, 1_300.0, 820.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
            )
        # Port & starboard side cabin windows (4 per side per tier)
        for sy in (-1.0, 1.0):
            for i in range(4):
                wx = txc - tl * 0.34 + tl * 0.68 * i / 3.0
                win_bands.append(
                    bd.Pos(wx, sy * (hw + 25.0), tz + 1_150.0)
                    * bd.Box(1_350.0, 70.0, 820.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
                )

    # Panoramic forward-raked bridge glazing ribbon (sloped parallel to bridge front!)
    g_pts = [
        (-47_180.0, z5 + 1_150.0),
        (-47_040.0, z5 + 1_150.0),
        (-46_660.0, z6 - 480.0),
        (-46_800.0, z6 - 480.0),
    ]
    g_f = bd.Face(bd.Wire.make_polygon([bd.Vector(x, 0.0, z) for x, z in g_pts]))
    if g_f.normal_at().Y < 0:
        g_f = -g_f
    bridge_glass_front = bd.extrude(g_f, amount=11_700.0, both=True)

    # Bridge wing side & aft docking windows
    wing_side_glass = [
        bd.Pos(-49_100.0, sy * 12_225.0, z5 + 1_150.0)
        * bd.Box(3_100.0, 70.0, 1_300.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
        for sy in (-1.0, 1.0)
    ]

    # External deck-to-deck companionway stair runs on starboard & port forward faces
    stairs: list[bd.Solid] = []
    for sy in (-1.0, 1.0):
        # Tier 1 roof -> Tier 2 roof -> Tier 3 roof -> Tier 4 roof
        stair_runs = [
            (-45_700.0, sy * 8_420.0, z1, z2),
            (-46_800.0, sy * 7_550.0, z2, z3),
            (-47_800.0, sy * 6_750.0, z3, z4),
        ]
        for sx, sy_pos, za, zb in stair_runs:
            s_pts = [
                (sx - 1_500.0, za),
                (sx - 900.0, za),
                (sx + 600.0, zb),
                (sx, zb),
            ]
            sf = bd.Face(bd.Wire.make_polygon([bd.Vector(x, sy_pos, z) for x, z in s_pts]))
            if sf.normal_at().Y < 0:
                sf = -sf
            stairs.append(bd.extrude(sf, amount=320.0, both=True))

    # EV Cyan signature architectural accent band around Tier 1 upper parapet
    ev_accent = bd.Pos(-53_500.0, 0.0, z2 - 420.0) * bd.Box(
        17_480.0, 18_400.0, 260.0,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )

    # Sculpted EV Thermal Management & Battery Cooling Tower (Replaces Diesel Funnel!)
    # Forward-swept sleek aerodynamic casing rising cleanly behind Tiers 3-5
    tower_pts = [
        (-61_900.0, z3 - 100.0),
        (-57_000.0, z3 - 100.0),
        (-56_400.0, 31_400.0),
        (-60_500.0, 31_400.0),
    ]
    tf = bd.Face(bd.Wire.make_polygon([bd.Vector(x, 0.0, z) for x, z in tower_pts]))
    if tf.normal_at().Y < 0:
        tf = -tf
    thermal_tower = bd.extrude(tf, amount=3_200.0, both=True)  # 6.4 m wide sleek casing

    # EV Cyan vertical chevron/stripe along both sides of the EV Thermal Cooling Tower
    tower_cyan = [
        bd.Pos(-58_700.0, sy * 3_225.0, 26_200.0)
        * bd.Box(2_800.0, 70.0, 4_200.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
        for sy in (-1.0, 1.0)
    ]

    # Dark heat-exchanger radiator louver grilles on both sides of the thermal tower
    tower_louvers = [
        bd.Pos(-59_200.0, sy * 3_225.0, 21_200.0)
        * bd.Box(3_400.0, 70.0, 4_200.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
        for sy in (-1.0, 1.0)
    ]

    # Twin silent axial heat-exchanger roof fan shrouds atop thermal tower (Z = 31,400..32,250)
    fans = [
        bd.Pos(-58_450.0, sy * 1_450.0, 31_360.0)
        * bd.Cylinder(radius=1_120.0, height=880.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
        for sy in (-1.0, 1.0)
    ]

    # Fuse entire superstructure monolithically so ZERO internal overlap exists
    body = t1 + t2 + t3 + t4 + t5_core + bridge_wings + brow + bridge_glass_front + ev_accent + thermal_tower
    for p in brackets + win_bands + wing_side_glass + stairs + tower_cyan + tower_louvers + fans:
        body = body + p

    sol = body.solids()[0]
    sol.label = "accommodation_and_ev_tower"
    sol.material = _steel_mat(spec.COLOR_SUPERSTRUCTURE, roughness=0.34)

    # Paint architectural accents: smoked bridge glass, dark trim/louvers/fans, EV cyan stripes, deck floors
    mat_glass = _steel_mat(spec.COLOR_GLASS, roughness=0.10)
    mat_trim = _steel_mat(spec.COLOR_BRIDGE_TRIM, roughness=0.45)
    mat_cyan = _steel_mat(spec.COLOR_EV_CYAN, roughness=0.25)
    mat_deck = _steel_mat(spec.COLOR_DECK, roughness=0.65)

    glass_faces = []
    trim_faces = []
    cyan_faces = []
    deck_faces = []

    for f in sol.faces():
        bb = f.bounding_box()
        c = f.center()
        n = f.normal_at()

        # EV Cyan Tier 1 band & Thermal Tower upper side accent
        if (
            (z2 - 440.0 <= bb.min.Z and bb.max.Z <= z2 - 140.0 and (abs(c.Y) > 9_170.0 or c.X > -44_790.0 or c.X < -62_210.0))
            or (26_180.0 <= bb.min.Z and bb.max.Z <= 30_420.0 and 3_210.0 <= abs(c.Y) <= 3_270.0 and -60_200.0 <= c.X <= -57_200.0)
        ):
            cyan_faces.append(f)
        # Bridge front & wing glazing
        elif (
            (z5 + 1_100.0 <= bb.min.Z and bb.max.Z <= z6 - 440.0 and c.X >= -47_220.0)
            or (z5 + 1_120.0 <= bb.min.Z and bb.max.Z <= z5 + 2_480.0 and abs(c.Y) >= 12_210.0)
        ):
            glass_faces.append(f)
        # Cabin window strips (proud by 25 mm on front & sides of Tiers 2-4)
        elif (
            (z2 + 1_120.0 <= bb.min.Z <= z4 + 2_000.0)
            and (bb.max.Z - bb.min.Z <= 860.0)
            and (
                (abs(n.X) > 0.9 and c.X > -48_500.0)
                or (abs(n.Y) > 0.9 and (abs(c.Y) > 8_110.0 or (z3 <= c.Z <= z4 and abs(c.Y) > 7_210.0) or (z4 <= c.Z <= z5 and abs(c.Y) > 6_410.0)))
            )
        ):
            glass_faces.append(f)
        # Bridge sun-visor brow, tower radiator louvers, roof fans
        elif (
            (bb.min.Z >= z6 - 240.0 and c.X >= -47_100.0)
            or (bb.min.Z >= 31_350.0)
            or (21_150.0 <= bb.min.Z and bb.max.Z <= 25_450.0 and 3_210.0 <= abs(c.Y) <= 3_270.0 and -61_000.0 <= c.X <= -57_400.0)
        ):
            trim_faces.append(f)
        # Open horizontal exterior deck walkways
        elif n.Z > 0.95 and any(abs(c.Z - zd) < 40.0 for zd in (z2, z3, z4, z5)):
            deck_faces.append(f)

    if glass_faces:
        paint(sol, glass_faces, mat_glass)
    if trim_faces:
        paint(sol, trim_faces, mat_trim)
    if cyan_faces:
        paint(sol, cyan_faces, mat_cyan)
    if deck_faces:
        paint(sol, deck_faces, mat_deck)
    return sol


def _build_solar_pv_arrays() -> bd.Compound:
    """Framed monocrystalline Solar PV rooftop arrays on Compass Deck & Bridge Wings."""
    mat_solar = _steel_mat(spec.COLOR_SOLAR, roughness=0.16)
    mat_alu = metals.aluminum()
    mat_alu.pbr = mat_alu.pbr.override(roughness=0.28)

    panels: list[bd.Shape] = []

    def make_panel(xc: float, yc: float, z0: float, lx: float, ly: float, label: str) -> bd.Solid:
        frame = bd.Pos(xc, yc, z0) * bd.Box(
            lx, ly, 95.0,
            align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
        )
        cells = bd.Pos(xc, yc, z0 + 60.0) * bd.Box(
            lx - 140.0, ly - 140.0, 55.0,
            align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
        )
        sol = (frame + cells).solids()[0]
        sol.label = label
        sol.material = mat_alu
        top_cells = [f for f in sol.faces() if f.bounding_box().min.Z >= z0 + 100.0]
        if top_cells:
            paint(sol, top_cells, mat_solar)
        return sol

    # 1. Compass deck port & starboard solar banks (Z = 28,020, clear of center mast & aft radomes!)
    for sy, side in ((-1.0, "stbd"), (1.0, "port")):
        panels.append(make_panel(-50_800.0, sy * 4_250.0, spec.COMPASS_DECK_Z + 20.0, 5_600.0, 3_600.0, f"solar_compass_{side}"))
        # Bridge wing roof solar arrays (Z = 27,820, Y = ±9,200)
        panels.append(make_panel(-49_000.0, sy * 9_300.0, spec.COMPASS_DECK_Z - 180.0, 3_200.0, 4_800.0, f"solar_wing_{side}"))

    return bd.Compound(children=panels, label="solar_pv_arrays")


def _build_navigation_mast_and_comms() -> bd.Compound:
    """Compass-deck integrated radar mast, twin VSAT/Starlink radomes, and nav lights."""
    mat_white = _steel_mat(spec.COLOR_SUPERSTRUCTURE, roughness=0.35)
    mat_dark = _steel_mat(spec.COLOR_BRIDGE_TRIM, roughness=0.45)
    mat_red = _steel_mat("#D62828", roughness=0.25)
    mat_green = _steel_mat("#2A9D8F", roughness=0.25)

    z0 = spec.COMPASS_DECK_Z + 20.0
    xm = -52_200.0

    # Tapered forward-raked streamlined monopole mast rising 10.5 m to Z = 38,520
    m0 = bd.Plane.XY.offset(z0) * bd.Pos(xm, 0.0) * bd.Rectangle(1_150.0, 820.0)
    m1 = bd.Plane.XY.offset(z0 + 10_500.0) * bd.Pos(xm - 600.0, 0.0) * bd.Rectangle(320.0, 260.0)
    mast_shaft = bd.loft([m0, m1], ruled=True)

    # Lower S-band radar platform & rotating scanner bar (Z = 33,200)
    plat_s = bd.Pos(xm - 100.0, 0.0, z0 + 5_100.0) * bd.Box(
        1_300.0, 2_200.0, 240.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    scanner_s = bd.Pos(xm + 120.0, 0.0, z0 + 5_480.0) * bd.Box(
        340.0, 3_600.0, 220.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    ped_s = bd.Pos(xm + 120.0, 0.0, z0 + 5_320.0) * bd.Cylinder(
        radius=220.0, height=200.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )

    # Upper X-band radar cross-tree yardarm & scanner bar (Z = 36,200)
    yard = bd.Pos(xm - 450.0, 0.0, z0 + 8_100.0) * bd.Box(
        320.0, 6_400.0, 220.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    scanner_x = bd.Pos(xm - 220.0, 0.0, z0 + 8_420.0) * bd.Box(
        260.0, 2_400.0, 180.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    ped_x = bd.Pos(xm - 220.0, 0.0, z0 + 8_280.0) * bd.Cylinder(
        radius=160.0, height=180.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )

    # Top lightning rod / anemometer whip
    whip = bd.Pos(xm - 600.0, 0.0, z0 + 10_450.0) * bd.Cylinder(
        radius=45.0, height=1_800.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )

    mast_all = mast_shaft + plat_s + ped_s + scanner_s + yard + ped_x + scanner_x + whip
    mast_sol = mast_all.solids()[0]
    mast_sol.label = "navigation_radar_mast"
    mast_sol.material = mat_white

    dark_faces = [f for f in mast_sol.faces() if f.bounding_box().min.Z >= z0 + 5_300.0 and f.bounding_box().max.Z <= z0 + 5_750.0]
    if dark_faces:
        paint(mast_sol, dark_faces, mat_dark)

    parts: list[bd.Shape] = [mast_sol]

    # Twin white VSAT / Starlink satellite communication radomes on aft compass deck corners
    for sy, side in ((-1.0, "stbd"), (1.0, "port")):
        rx, ry = -55_600.0, sy * 4_600.0
        ped = bd.Pos(rx, ry, z0) * bd.Cylinder(
            radius=360.0, height=750.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
        )
        dome = bd.Pos(rx, ry, z0 + 1_300.0) * bd.Sphere(radius=820.0)
        radome = (ped + dome).solids()[0]
        radome.label = f"satcom_radome_{side}"
        radome.material = mat_white
        parts.append(radome)

    # Port (Red) and Starboard (Green) navigation sidelight boxes on outer bridge wing tips
    for sy, side, lmat in ((-1.0, "stbd", mat_green), (1.0, "port", mat_red)):
        nav = bd.Pos(-47_300.0, sy * 12_360.0, spec.BRIDGE_DECK_Z + 1_900.0) * bd.Box(
            420.0, 240.0, 520.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
        )
        nav.label = f"nav_light_{side}"
        nav.material = lmat
        parts.append(nav)

    return bd.Compound(children=parts, label="navigation_mast_and_comms")


def _build_freefall_lifeboat() -> bd.Compound:
    """SOLAS stern free-fall rescue-orange lifeboat & angled launch ramp behind Tier 1."""
    mat_steel = _steel_mat(spec.COLOR_BRIDGE_TRIM, roughness=0.50)
    mat_orange = _steel_mat(spec.COLOR_LIFEBOAT, roughness=0.30)
    mat_glass = _steel_mat(spec.COLOR_GLASS, roughness=0.14)

    # Angled steel launch skid ramp on centerline (X = -62,350..-68,100, Z = 13,500..18,200)
    ramp_base_x0 = -67_800.0
    ramp_base_x1 = -62_450.0
    z_deck = spec.DECK_Z

    legs: list[bd.Solid] = []
    for sy in (-1.0, 1.0):
        # Aft shorter support legs, forward taller support legs -> 30-deg aft launch angle
        legs.append(
            bd.Pos(-66_900.0, sy * 1_150.0, z_deck)
            * bd.Box(340.0, 260.0, 2_200.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
        )
        legs.append(
            bd.Pos(-63_100.0, sy * 1_150.0, z_deck)
            * bd.Box(340.0, 260.0, 4_300.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
        )

    # Inclined twin launch rails (tilted 28 deg down toward stern -X!)
    rail_len = 6_400.0
    rails = [
        bd.Pos(-65_100.0, sy * 1_150.0, z_deck + 3_250.0)
        * bd.Rot(0.0, -28.0, 0.0)
        * bd.Box(rail_len, 240.0, 320.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.CENTER))
        for sy in (-1.0, 1.0)
    ]
    crossbars = [
        bd.Pos(-66_900.0, 0.0, z_deck + 1_900.0)
        * bd.Box(260.0, 2_400.0, 260.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.CENTER)),
        bd.Pos(-63_100.0, 0.0, z_deck + 4_000.0)
        * bd.Box(260.0, 2_400.0, 260.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.CENTER)),
    ]

    skid = legs[0]
    for p in legs[1:] + rails + crossbars:
        skid = skid + p
    skid_sol = skid.solids()[0]
    skid_sol.label = "lifeboat_launch_skid"
    skid_sol.material = mat_steel

    # Sculpted enclosed aerodynamic SOLAS rescue-orange free-fall lifeboat resting cleanly on rails
    # Built locally along -X (pointed nose aft), then tilted -28 deg around Y and placed 40 mm above rails!
    lb_s0 = bd.Plane.YZ.offset(2_600.0) * bd.Pos(0.0, 950.0) * bd.Ellipse(1_050.0, 920.0)
    lb_s1 = bd.Plane.YZ.offset(0.0) * bd.Pos(0.0, 1_050.0) * bd.Ellipse(1_240.0, 1_020.0)
    lb_s2 = bd.Plane.YZ.offset(-2_100.0) * bd.Pos(0.0, 980.0) * bd.Ellipse(1_020.0, 860.0)
    lb_s3 = bd.Plane.YZ.offset(-3_550.0) * bd.Pos(0.0, 820.0) * bd.Ellipse(260.0, 220.0)
    lb_hull = bd.loft([lb_s0, lb_s1, lb_s2, lb_s3], ruled=False)

    # Conning hatch blister on top
    conning = bd.Pos(950.0, 0.0, 1_750.0) * bd.Box(
        1_700.0, 1_150.0, 620.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    lb = (lb_hull + conning).solids()[0]
    # Place cleanly above the -28 deg rails (rail top surface at local z = +160, lifeboat bottom at z ≈ +30 -> offset +240 normal!)
    lb = (
        bd.Pos(-65_400.0, 0.0, z_deck + 3_560.0)
        * bd.Rot(0.0, -28.0, 0.0)
        * lb
    )
    lb.label = "solas_freefall_lifeboat"
    lb.material = mat_orange
    win_faces = [f for f in lb.faces() if f.bounding_box().min.Z >= z_deck + 5_550.0]
    if win_faces:
        paint(lb, win_faces, mat_glass)

    return bd.Compound(children=[skid_sol, lb], label="freefall_lifeboat_system")


@model
def superstructure() -> bd.Compound:
    """Complete aft accommodation block, bridge, EV thermal tower, solar PV, mast, and lifeboat."""
    accom = _build_accommodation_and_bridge()
    solar = _build_solar_pv_arrays()
    mast = _build_navigation_mast_and_comms()
    lifeboat = _build_freefall_lifeboat()
    return bd.Compound(
        children=[accom, solar, mast, lifeboat],
        label="superstructure",
    )


if __name__ == "__main__":
    superstructure()
