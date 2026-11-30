"""Zero-emission aft superstructure, panoramic bridge, solar array, and radar mast.

Designed specifically for a battery-electric vessel:
  - No exhaust smoke funnel; replaced by a sculpted Battery Thermal Management
    & HV HVAC Cooling Penthouse with dark intake louvers and EV-cyan trim
  - 5-tier stepped Scandinavian-style accommodation block (Z = 11,500 to 26,000)
  - Full-beam panoramic navigation bridge (23.2 m wingspan) with recessed smoked
    transmissive glazing and interior bridge command consoles
  - Twin port & starboard totally-enclosed safety-orange lifeboats on davits
  - Rooftop monocrystalline marine solar PV array on compass deck
  - Swept aerodynamic mast with twin VSAT domes and articulated rotating radar bar
"""

from __future__ import annotations

import build123d as bd
from cad import model
from cad.build123d import materials, mechanism_state, paint

from lib.params import (
    BRIDGE_FLOOR_Z,
    BRIDGE_ROOF_Z,
    BRIDGE_WING_SPAN,
    COL_DARK_STEEL,
    COL_EV_CYAN,
    COL_EV_GLOW,
    COL_HULL_NAVY,
    COL_LIGHT_GREY,
    COL_SAFETY_ORANGE,
    COL_SAFETY_YELLOW,
    COL_SOLAR_PV,
    COL_VALVE_RED,
    COL_WALKWAY,
    COL_WHITE,
    SUPER_BASE_W,
    SUPER_X_AFT,
    SUPER_X_FWD,
    TIER_H,
    Z_MAIN_DECK,
    apply_finish,
    marine_aluminum,
    marine_steel,
    smoked_bridge_glass,
)

# Radar scanner mast pedestal datum
MAST_X = -39_200.0
RADAR_PED_TOP_Z = BRIDGE_ROOF_Z + 7_000.0  # 33,000 mm
RADAR_SPIN_Z0 = RADAR_PED_TOP_Z + 35.0     # 33,035 mm (35 mm bearing gap)


def _make_accommodation_tiers() -> list[bd.Solid]:
    """Build Tiers 1-4 stepped white marine accommodation decks with dark window bands."""
    parts: list[bd.Solid] = []
    # (tier_num, x_aft, x_fwd, width_y, has_cyan_stripe)
    tiers = [
        (1, -49_000.0, SUPER_X_FWD, SUPER_BASE_W, False),
        (2, -48_200.0, -34_900.0, 16_600.0, True),
        (3, -47_400.0, -36_100.0, 15_400.0, False),
        (4, -46_600.0, -37_300.0, 14_200.0, False),
    ]
    mat_white = materials.powder_coat(COL_WHITE, finish="satin")
    mat_dark = materials.powder_coat(COL_DARK_STEEL, finish="gloss")
    mat_cyan = materials.powder_coat(COL_EV_CYAN, finish="gloss")
    mat_deck = materials.powder_coat(COL_WALKWAY, finish="matte")

    for t_num, xa, xf, w_y, has_cyan in tiers:
        z0 = Z_MAIN_DECK + (t_num - 1) * TIER_H
        xc = (xa + xf) / 2.0
        length = xf - xa

        # Main tier structural hull with subtle chamfered forward corners
        pts = [
            bd.Vector(xa, -w_y / 2.0, z0),
            bd.Vector(xf - 900.0, -w_y / 2.0, z0),
            bd.Vector(xf, -w_y / 2.0 + 900.0, z0),
            bd.Vector(xf, w_y / 2.0 - 900.0, z0),
            bd.Vector(xf - 900.0, w_y / 2.0, z0),
            bd.Vector(xa, w_y / 2.0, z0),
        ]
        block = bd.extrude(bd.Face(bd.Wire.make_polygon(pts, close=True)), amount=TIER_H, dir=(0, 0, 1))

        # Cut clean architectural window strip recesses along forward & side facades
        win_z0 = z0 + 1_150.0
        win_h = 980.0
        cuts: list[bd.Shape] = []
        # Side cabin window bands (port & starboard)
        for sign in (1.0, -1.0):
            side_cut = (
                bd.Pos(xc - 200.0, sign * (w_y / 2.0 - 70.0), win_z0)
                * bd.Box(
                    length - 2_800.0,
                    160.0,
                    win_h,
                    align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
                )
            )
            cuts.append(side_cut)
        # Forward facing window strip (Tiers 2-4; Tier 1 is HV switchgear room)
        if t_num >= 2:
            fwd_cut = (
                bd.Pos(xf - 70.0, 0.0, win_z0)
                * bd.Box(
                    160.0,
                    w_y - 3_200.0,
                    win_h,
                    align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
                )
            )
            cuts.append(fwd_cut)
        else:
            # Tier 1 aft-facing/side louver grilles for switchgear room ventilation
            for sign in (1.0, -1.0):
                louver = (
                    bd.Pos(xf - 70.0, sign * 5_600.0, z0 + 900.0)
                    * bd.Box(
                        160.0,
                        2_800.0,
                        1_300.0,
                        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
                    )
                )
                cuts.append(louver)

        # Aft cabin window strip (Tiers 2-4) for clean 360-deg architectural detail
        if t_num >= 2:
            aft_cut = (
                bd.Pos(xa + 70.0, 0.0, win_z0)
                * bd.Box(
                    160.0,
                    w_y - 3_600.0,
                    win_h,
                    align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
                )
            )
            cuts.append(aft_cut)

        block = (block - cuts).solids()[0]
        block.label = f"super_tier_{t_num}"
        block.material = mat_white

        # Paint recessed window pockets gloss dark slate & top exterior balcony walkway teal
        dark_faces = []
        top_faces = []
        for f in block.faces():
            c = f.center()
            n = f.normal_at()
            if abs(c.Z - (z0 + TIER_H)) < 15.0 and n.Z > 0.95:
                top_faces.append(f)
            elif win_z0 - 10.0 <= c.Z <= win_z0 + win_h + 10.0:
                if (
                    abs(abs(c.Y) - (w_y / 2.0 - 150.0)) < 40.0
                    or abs(c.X - (xf - 150.0)) < 40.0
                    or abs(c.X - (xa + 150.0)) < 40.0
                ):
                    dark_faces.append(f)
            elif t_num == 1 and abs(c.X - (xf - 150.0)) < 40.0:
                dark_faces.append(f)

        if dark_faces:
            paint(block, dark_faces, mat_dark)
        if top_faces:
            paint(block, top_faces, mat_deck)
        parts.append(block)

        # Crisp electric-cyan zero-emission architectural stripe wrapping Tier 2 facade
        if has_cyan:
            stripe_z = z0 + 2_480.0
            for sign, sname in ((1.0, "port"), (-1.0, "stbd")):
                s_bar = (
                    bd.Pos(xc - 200.0, sign * (w_y / 2.0 + 35.0), stripe_z)
                    * bd.Box(length - 2_000.0, 70.0, 220.0)
                )
                parts.append(
                    apply_finish(
                        s_bar,
                        marine_aluminum(COL_EV_CYAN, roughness=0.22, metalness=0.20),
                        f"super_ev_stripe_{sname}",
                    )
                )
            fwd_bar = (
                bd.Pos(xf + 35.0, 0.0, stripe_z)
                * bd.Box(70.0, w_y - 2_000.0, 220.0)
            )
            parts.append(
                apply_finish(
                    fwd_bar,
                    marine_aluminum(COL_EV_CYAN, roughness=0.22, metalness=0.20),
                    "super_ev_stripe_fwd",
                )
            )

    return parts


def _make_panoramic_bridge() -> list[bd.Solid]:
    """Tier 5: Panoramic navigation bridge with full-beam docking wings & transmissive glazing."""
    parts: list[bd.Solid] = []
    z0 = BRIDGE_FLOOR_Z        # 23,100
    z_roof = BRIDGE_ROOF_Z     # 26,000
    wing_half = BRIDGE_WING_SPAN / 2.0  # 11,800 (extends 800 mm past 22 m hull beam!)

    # 1. Main Bridge Deck Slab + Full-Beam Cantilevered Docking Bridge Wings
    # Wing planform sweeps slightly forward at center for commanding 270-deg view
    wing_pts = [
        bd.Vector(-45_200.0, -7_200.0, z0),
        bd.Vector(-40_600.0, -7_200.0, z0),
        bd.Vector(-40_200.0, -wing_half, z0),
        bd.Vector(-37_200.0, -wing_half, z0),
        bd.Vector(-35_800.0, -6_400.0, z0),
        bd.Vector(-35_800.0, 6_400.0, z0),
        bd.Vector(-37_200.0, wing_half, z0),
        bd.Vector(-40_200.0, wing_half, z0),
        bd.Vector(-40_600.0, 7_200.0, z0),
        bd.Vector(-45_200.0, 7_200.0, z0),
    ]
    bridge_floor = bd.extrude(
        bd.Face(bd.Wire.make_polygon(wing_pts, close=True)),
        amount=980.0,
        dir=(0, 0, 1),
    )
    # Tapered underside brackets supporting cantilevered bridge wings cleanly into Tier 4 wall
    for sign in (1.0, -1.0):
        brace_pts = [
            bd.Vector(-38_700.0, sign * 7_100.0, z0 - 1_450.0),
            bd.Vector(-38_700.0, sign * 7_100.0, z0),
            bd.Vector(-38_700.0, sign * (wing_half - 400.0), z0),
        ]
        brace = bd.extrude(
            bd.Face(bd.Wire.make_polygon(brace_pts, close=True)),
            amount=1_200.0,
            both=True,
        )
        bridge_floor = bridge_floor + brace

    bridge_floor = bridge_floor.solids()[0]
    parts.append(
        apply_finish(
            bridge_floor,
            marine_steel(COL_WHITE, roughness=0.35, metalness=0.12),
            "bridge_lower_hull",
        )
    )

    # 2. Aft Bridge Core Bulkhead & Structural Corner Mullions (Z = z0+980 to z_roof)
    z_sill = z0 + 980.0       # 24,080
    win_h = z_roof - z_sill   # 1,920 mm panoramic window band
    aft_core = (
        bd.Pos(-43_100.0, 0.0, z_sill)
        * bd.Box(
            4_200.0,
            14_400.0,
            win_h,
            align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
        )
    )
    # 6 slim structural corner mullions framing the panoramic window bays
    mullion_coords = [
        (-36_050.0, -6_250.0),
        (-36_050.0, -2_100.0),
        (-36_050.0, 2_100.0),
        (-36_050.0, 6_250.0),
        (-37_400.0, -wing_half + 250.0),
        (-37_400.0, wing_half - 250.0),
        (-40_000.0, -wing_half + 250.0),
        (-40_000.0, wing_half - 250.0),
    ]
    for mx, my in mullion_coords:
        mul = (
            bd.Pos(mx, my, z_sill)
            * bd.Box(
                220.0,
                220.0,
                win_h,
                align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
            )
        )
        aft_core = aft_core + mul
    parts.append(
        apply_finish(
            aft_core.solids()[0],
            marine_steel(COL_WHITE, roughness=0.35, metalness=0.12),
            "bridge_core_and_mullions",
        )
    )

    # 3. Interior Bridge Command Console (visible through smoked transmissive bridge glass!)
    console = (
        bd.Pos(-37_800.0, 0.0, z_sill)
        * bd.Box(
            1_350.0,
            9_600.0,
            620.0,
            align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
        )
    )
    parts.append(
        apply_finish(
            console,
            marine_steel(COL_DARK_STEEL, roughness=0.42, metalness=0.25),
            "bridge_command_console",
        )
    )

    # 4. Smoked Transmissive Panoramic Bridge Glass Panes (with >40 mm air gap to all walls!)
    glass_t = 45.0
    glass_z0 = z_sill + 20.0
    glass_h = win_h - 40.0
    # Forward 3 wide panoramic panes between the 4 front mullions
    fwd_bays = ((-6_100.0, -2_250.0), (-1_950.0, 1_950.0), (2_250.0, 6_100.0))
    for idx, (y0, y1) in enumerate(fwd_bays, start=1):
        pane = (
            bd.Pos(-36_050.0, (y0 + y1) / 2.0, glass_z0)
            * bd.Box(
                glass_t,
                y1 - y0,
                glass_h,
                align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
            )
        )
        parts.append(apply_finish(pane, smoked_bridge_glass(), f"bridge_glass_fwd_{idx}"))

    # Wing-tip docking observation glass panes (port & starboard)
    for sign, sname in ((1.0, "port"), (-1.0, "stbd")):
        wing_pane = (
            bd.Pos(-38_700.0, sign * (wing_half - 250.0), glass_z0)
            * bd.Box(
                2_300.0,
                glass_t,
                glass_h,
                align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
            )
        )
        parts.append(apply_finish(wing_pane, smoked_bridge_glass(), f"bridge_glass_wing_{sname}"))

    # 5. Aerodynamic Overhanging Bridge Roof & Visor (Z = BRIDGE_ROOF_Z to +420 mm)
    roof_pts = [
        bd.Vector(-45_400.0, -7_400.0, z_roof),
        bd.Vector(-40_400.0, -7_400.0, z_roof),
        bd.Vector(-40_300.0, -wing_half - 250.0, z_roof),
        bd.Vector(-36_950.0, -wing_half - 250.0, z_roof),
        bd.Vector(-35_350.0, -6_600.0, z_roof),
        bd.Vector(-35_350.0, 6_600.0, z_roof),
        bd.Vector(-36_950.0, wing_half + 250.0, z_roof),
        bd.Vector(-40_300.0, wing_half + 250.0, z_roof),
        bd.Vector(-40_400.0, 7_400.0, z_roof),
        bd.Vector(-45_400.0, 7_400.0, z_roof),
    ]
    roof = bd.extrude(
        bd.Face(bd.Wire.make_polygon(roof_pts, close=True)),
        amount=420.0,
        dir=(0, 0, 1),
    )
    parts.append(
        apply_finish(
            roof,
            marine_steel(COL_WHITE, roughness=0.35, metalness=0.12),
            "bridge_roof_visor",
        )
    )
    return parts


def _make_ev_thermal_penthouse_and_solar() -> list[bd.Solid]:
    """Zero-emission Battery Thermal Management Penthouse + Rooftop Solar PV Array."""
    parts: list[bd.Solid] = []
    roof_top = BRIDGE_ROOF_Z + 420.0  # 26,420 mm

    # 1. Sleek Swept Aerodynamic EV Thermal Management & HVAC Penthouse (NO exhaust funnel!)
    # Trapezoidal swept side profile on XZ plane extruded transversely +-4,300 mm
    pent_pts = [
        bd.Vector(-45_100.0, 0.0, roof_top),
        bd.Vector(-40_900.0, 0.0, roof_top),
        bd.Vector(-41_900.0, 0.0, roof_top + 2_450.0),
        bd.Vector(-45_100.0, 0.0, roof_top + 2_150.0),
    ]
    pent = bd.extrude(
        bd.Face(bd.Wire.make_polygon(pent_pts, close=True)),
        amount=4_300.0,
        both=True,
    )
    # Recessed intake cooling louver bays on port & starboard penthouse walls
    louver_cuts = []
    for sign in (1.0, -1.0):
        louver_cuts.append(
            bd.Pos(-43_300.0, sign * (4_300.0 - 80.0), roof_top + 1_150.0)
            * bd.Box(2_600.0, 180.0, 1_150.0)
        )
    pent = (pent - louver_cuts).solids()[0]
    pent.label = "ev_thermal_penthouse"
    pent.material = materials.powder_coat(COL_WHITE, finish="satin")

    # Paint cooling louver recesses dark gunmetal
    louver_faces = [
        f for f in pent.faces()
        if abs(abs(f.center().Y) - (4_300.0 - 170.0)) < 50.0
    ]
    if louver_faces:
        paint(pent, louver_faces, materials.powder_coat(COL_DARK_STEEL, finish="matte"))
    parts.append(pent)

    # Sculpted EV-Cyan aerodynamic fin badges flanking the thermal penthouse
    for sign, sname in ((1.0, "port"), (-1.0, "stbd")):
        fin = (
            bd.Pos(-43_200.0, sign * 4_345.0, roof_top + 1_960.0)
            * bd.Box(2_800.0, 90.0, 240.0)
        )
        parts.append(
            apply_finish(
                fin,
                marine_aluminum(COL_EV_GLOW, roughness=0.18, metalness=0.18),
                f"penthouse_ev_badge_{sname}",
            )
        )

    # 2. Rooftop Marine Solar PV Array (4 angled monocrystalline panels on compass deck)
    pv_positions = (
        (-37_300.0, -4_200.0),
        (-37_300.0, 4_200.0),
        (-38_700.0, -8_600.0),
        (-38_700.0, 8_600.0),
    )
    for idx, (px, py) in enumerate(pv_positions, start=1):
        # Mounting frame
        frame = (
            bd.Pos(px, py, roof_top)
            * bd.Box(
                1_950.0,
                3_350.0,
                160.0,
                align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
            )
        )
        parts.append(
            apply_finish(
                frame,
                marine_aluminum(COL_LIGHT_GREY, roughness=0.35, metalness=0.65),
                f"solar_pv_frame_{idx}",
            )
        )
        # Photovoltaic glass panel seated flush atop frame
        panel = (
            bd.Pos(px, py, roof_top + 160.0)
            * bd.Box(
                1_850.0,
                3_250.0,
                55.0,
                align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
            )
        )
        parts.append(
            apply_finish(
                panel,
                marine_steel(COL_SOLAR_PV, roughness=0.14, metalness=0.25),
                f"solar_pv_panel_{idx}",
            )
        )

    return parts


def _make_lifeboats() -> list[bd.Solid]:
    """Twin totally-enclosed safety-orange rescue lifeboats on gravity davit cradles."""
    parts: list[bd.Solid] = []
    lb_x = -41_800.0
    lb_z = Z_MAIN_DECK + 2 * TIER_H + 650.0  # Mounted outboard at Tier 3 level (Z = 17,950)
    for sign, sname in ((1.0, "port"), (-1.0, "stbd")):
        lb_y = sign * 8_850.0
        # Twin steel gravity davit arms projecting cleanly from Tier 3 side wall (Y = +-7,700)
        for d_idx, dx in enumerate((-2_000.0, 2_000.0), start=1):
            davit = (
                bd.Pos(lb_x + dx, sign * 8_280.0, lb_z - 550.0)
                * bd.Box(
                    260.0,
                    1_150.0,
                    320.0,
                    align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
                )
            )
            cradle = (
                bd.Pos(lb_x + dx, lb_y, lb_z - 550.0)
                * bd.Box(
                    260.0,
                    320.0,
                    550.0,
                    align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
                )
            )
            parts.append(
                apply_finish(
                    (davit + cradle).solids()[0],
                    marine_steel(COL_LIGHT_GREY, roughness=0.45, metalness=0.25),
                    f"lifeboat_davit_{sname}_{d_idx}",
                )
            )

        # Streamlined enclosed orange lifeboat hull (revolved/lofted 6.8 m capsule)
        lb_len = 6_800.0
        sec_xs = (-3_400.0, -2_500.0, -1_200.0, 0.0, 1_400.0, 2_600.0, 3_400.0)
        sec_r_y = (160.0, 780.0, 1_120.0, 1_180.0, 1_080.0, 680.0, 140.0)
        sec_r_z = (180.0, 720.0, 960.0, 1_000.0, 920.0, 620.0, 140.0)
        faces = []
        for sx, ry, rz in zip(sec_xs, sec_r_y, sec_r_z):
            plane = bd.Plane.YZ.offset(lb_x + sx)
            edge = bd.Edge.make_ellipse(ry, rz, plane=plane.shift_origin(bd.Vector(lb_x + sx, lb_y, lb_z + 1_020.0)))
            faces.append(bd.Face(bd.Wire([edge])))
        boat = bd.loft(faces, ruled=True)
        parts.append(
            apply_finish(
                boat,
                marine_steel(COL_SAFETY_ORANGE, roughness=0.28, metalness=0.10),
                f"lifeboat_{sname}",
            )
        )
    return parts


def _make_radar_mast_and_scanner() -> tuple[bd.Solid, bd.Solid, list[bd.Solid]]:
    """Swept aerodynamic radar mast, twin satcom domes, and articulated rotating radar bar."""
    roof_top = BRIDGE_ROOF_Z + 420.0  # 26,420 mm
    mast_h = RADAR_PED_TOP_Z - roof_top  # 6,580 mm (top at Z = 33,000)

    # 1. Swept tapered aluminum mast column (lofted from rectangular base to streamlined top)
    base_face = (
        bd.Plane.XY.offset(roof_top)
        * bd.Pos(MAST_X + 350.0, 0.0)
        * bd.Rectangle(1_650.0, 1_400.0)
    )
    top_face = (
        bd.Plane.XY.offset(RADAR_PED_TOP_Z - 350.0)
        * bd.Pos(MAST_X, 0.0)
        * bd.Rectangle(820.0, 780.0)
    )
    column = bd.loft([base_face, top_face], ruled=True)

    # Radar scanner top pedestal cylinder (Z = 32,650 to RADAR_PED_TOP_Z = 33,000)
    ped = (
        bd.Pos(MAST_X, 0.0, RADAR_PED_TOP_Z - 360.0)
        * bd.Cylinder(
            radius=360.0,
            height=360.0,
            align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
        )
    )
    # Cross-tree yardarm at Z = 30,500 spanning +-3,400 mm (clears radomes cleanly)
    yardarm = (
        bd.Pos(MAST_X + 80.0, 0.0, 30_500.0)
        * bd.Box(320.0, 6_800.0, 260.0)
    )
    # Satcom platforms at Z = 28,600 port & starboard
    sat_plat = (
        bd.Pos(MAST_X + 180.0, 0.0, 28_600.0)
        * bd.Box(1_150.0, 5_600.0, 180.0)
    )
    # Tall lightning/VHF whip mast rising cleanly aft of radar pedestal
    whip = (
        bd.Pos(MAST_X - 520.0, 0.0, 30_500.0)
        * bd.Cylinder(
            radius=65.0,
            height=5_900.0,
            align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
        )
    )
    mast = (column + ped + yardarm + sat_plat + whip).solids()[0]
    mast = apply_finish(mast, marine_aluminum(COL_WHITE, roughness=0.32, metalness=0.25), "radar_mast")

    # 2. Twin VSAT / Starlink Maritime Satcom Radomes seated flush atop sat_plat (Z=28,690)
    extras: list[bd.Solid] = []
    for sign, sname in ((1.0, "port"), (-1.0, "stbd")):
        radome_base = (
            bd.Pos(MAST_X + 180.0, sign * 2_250.0, 28_690.0)
            * bd.Cylinder(
                radius=520.0,
                height=560.0,
                align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
            )
        )
        radome_ball = (
            bd.Pos(MAST_X + 180.0, sign * 2_250.0, 29_440.0)
            * bd.Sphere(radius=660.0)
        )
        radome = (radome_base + radome_ball).solids()[0]
        extras.append(
            apply_finish(
                radome,
                marine_aluminum(COL_WHITE, roughness=0.25, metalness=0.10),
                f"satcom_radome_{sname}",
            )
        )

    # Port (red) and Starboard (green) navigation sidelights on bridge wing tips
    for sign, sname, col in ((1.0, "port", COL_VALVE_RED), (-1.0, "stbd", "#22C55E")):
        light = (
            bd.Pos(-36_900.0, sign * (BRIDGE_WING_SPAN / 2.0 - 150.0), BRIDGE_ROOF_Z + 420.0)
            * bd.Cylinder(
                radius=140.0,
                height=380.0,
                align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
            )
        )
        extras.append(
            apply_finish(
                light,
                marine_aluminum(col, roughness=0.20, metalness=0.15),
                f"nav_light_{sname}",
            )
        )

    # 3. Articulated Rotating X-Band Marine Radar Scanner Bar (35 mm clear above mast pedestal)
    scanner_hub = (
        bd.Pos(MAST_X, 0.0, RADAR_SPIN_Z0)
        * bd.Cylinder(
            radius=280.0,
            height=420.0,
            align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
        )
    )
    scanner_bar = (
        bd.Pos(MAST_X, 0.0, RADAR_SPIN_Z0 + 420.0)
        * bd.Box(
            260.0,
            3_600.0,
            240.0,
            align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
        )
    )
    scanner = (scanner_hub + scanner_bar).solids()[0]
    scanner = apply_finish(
        scanner,
        marine_aluminum(COL_WHITE, roughness=0.28, metalness=0.20),
        "radar_scanner",
    )
    return mast, scanner, extras


@model
def superstructure():
    """Complete zero-emission aft superstructure, bridge, solar array, lifeboats & radar mast."""
    mast, scanner, mast_extras = _make_radar_mast_and_scanner()

    # Articulated revolute joint for rotating X-band marine radar scanner
    radar_joint = bd.RevoluteJoint(
        "radar_main_spin",
        mast,
        axis=bd.Axis((MAST_X, 0.0, RADAR_SPIN_Z0), (0, 0, 1)),
        angular_range=(-360.0, 360.0),
    )
    bd.RigidJoint("radar_main_spin", scanner, radar_joint.location)
    radar_joint.connect_to(scanner.joints["radar_main_spin"], angle=0.0)

    parts = [
        *_make_accommodation_tiers(),
        *_make_panoramic_bridge(),
        *_make_ev_thermal_penthouse_and_solar(),
        *_make_lifeboats(),
        mast,
        scanner,
        *mast_extras,
    ]
    assembly = bd.Compound(children=parts, label="superstructure")
    mechanism_state(assembly, "radar_forward", radar_main_spin=0.0)
    mechanism_state(assembly, "radar_quarter", radar_main_spin=90.0)
    return assembly


if __name__ == "__main__":
    superstructure()
