"""ARES-IV Martian Surface Habitat — External ISRU/ECLSS Skid, Radiators & Twin Solar Wings.

Builds:
  - Elevated +Y structural utility skid deck (X = -3350..+3350, Y = 5450..8050, Z = 380..520)
    on 6 leveling legs and footpads resting on Z = 0.
  - Gold-MLI shrouded utility umbilical conduit bridge linking habitat rear bulkhead to skid.
  - 2 spherical cryogenic propellant/reserve tanks (LOX & LCH4) with cradles & NASA ID bands.
  - 2 vertical cylindrical H2O & N2 buffer vessels + Sabatier ISRU / MOXIE O2 reactor stack.
  - High-emissivity vertical thermal rejection radiator bank centered cleanly between solar masts.
  - 2 elevated structural Solar Mast Pylons (X = +/-3050, Y = 6650, Z = 520..6250).
  - Twin articulated 2-bay Photovoltaic Solar Wings (`solar_port`, `solar_starboard`
    RevoluteJoints, -85..+85 deg sun tracking & edge-on Martian dust-storm stowage).
"""

from __future__ import annotations

import math

import build123d as bd
from cad import model
from cad.build123d import mechanism_state

import spec


def _make_strut(p0: tuple[float, float, float], p1: tuple[float, float, float], radius: float):
    v0 = bd.Vector(*p0)
    v1 = bd.Vector(*p1)
    dv = v1 - v0
    plane = bd.Plane(origin=v0, z_dir=dv.normalized())
    return plane * bd.Cylinder(
        radius, dv.length, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )


def _build_skid_and_umbilical():
    """Elevated +Y ISRU/ECLSS skid platform, 6 footpad legs, and habitat umbilical bridge."""
    y0 = spec.Y_SKID_FRONT
    y1 = spec.Y_SKID_BACK
    ym = (y0 + y1) / 2.0
    depth = y1 - y0
    width = 2.0 * spec.X_SKID_HALF
    z_top = spec.Z_SKID_DECK
    z_bot = z_top - 140.0

    # Structural I-beam/plate utility deck
    deck = bd.Pos(0, ym, z_bot) * bd.Box(
        width, depth, 140.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    # 6 leveling support legs & circular footpads resting strictly on Z = 0
    legs = []
    for lx in (-spec.X_SKID_HALF + 280.0, 0.0, spec.X_SKID_HALF - 280.0):
        for ly in (y0 + 280.0, y1 - 280.0):
            pad = bd.Pos(lx, ly, 0.0) * bd.Cylinder(
                240.0, 65.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
            ) + bd.Pos(lx, ly, 65.0) * bd.Cone(
                240.0, 110.0, 55.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
            )
            col = bd.Pos(lx, ly, 120.0) * bd.Cylinder(
                75.0, z_bot - 120.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
            )
            legs.append(pad + col)

    skid_base = deck + legs
    spec.apply_material(skid_base, "titanium", "titanium_dark", "eclss_skid_frame")

    # Utility Umbilical Conduit Bridge connecting habitat rear wall (Y = 4008) to Sabatier roof (Y = Y_SKID_FRONT + 280)
    # Passes cleanly through regolith_shield umbilical cutout (X = -760..+760, Z = 2190..3110)
    y_u0 = spec.R_HULL_OUT + 8.0
    y_u1 = spec.Y_SKID_FRONT + 280.0
    u_len = y_u1 - y_u0
    y_um = (y_u0 + y_u1) / 2.0

    tray = bd.Pos(0, y_um, 2340.0) * bd.Box(
        1180.0, u_len, 95.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    # Vertical support stanchions descending cleanly in front of Sabatier unit (Y = 5475 < 5520)
    u_stanchions = [
        bd.Pos(sx, spec.Y_SKID_FRONT + 32.0, z_top)
        * bd.Cylinder(32.0, 2340.0 - z_top, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
        for sx in (-480.0, 480.0)
    ]
    bridge_frame = tray + u_stanchions
    spec.apply_material(bridge_frame, "aluminum", "hull_frame", "umbilical_bridge_frame")

    # 3 gold-MLI wrapped insulated umbilical supply pipes resting cleanly atop tray (Z = 2436..2780)
    pipes = []
    for px, pr in ((-360.0, 95.0), (0.0, 115.0), (360.0, 95.0)):
        # Horizontal run from habitat outer hull wall to skid drop
        h_pipe = (
            bd.Pos(px, y_um, 2440.0 + pr)
            * bd.Rot(90, 0, 0)
            * bd.Cylinder(pr, u_len - 10.0)
        )
        # Vertical riser elbow descending neatly into Sabatier reactor manifold (Z = 1950..2440+pr)
        v_pipe = (
            bd.Pos(px, y_u1 - pr - 20.0, 1950.0)
            * bd.Cylinder(pr - 8.0, (2440.0 + pr) - 1950.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
        )
        pipes.append(h_pipe + v_pipe)
    umbilical_pipes = pipes[0] + pipes[1:] - bridge_frame
    spec.apply_material(umbilical_pipes, "gold_mli", "mli_gold", "umbilical_cryo_pipes")

    return [skid_base, bridge_frame, umbilical_pipes]


def _build_isru_tanks_and_reactor():
    """Cryogenic LOX/LCH4 spheres, vertical H2O/N2 buffer tanks, and Sabatier ISRU stack."""
    z0 = spec.Z_SKID_DECK
    parts = []

    # --- 2 Large Spherical Cryogenic Tanks (LOX at X = -1780, LCH4 at X = +1780, Y = Y_SKID_FRONT + 950) ---
    r_sph = 780.0
    z_sph = z0 + 1060.0  # center at Z = 1580 -> sphere bottom at 800 (280 mm cradle clearance)
    for tag, cx, band_color in (("lox", -1780.0, "tank_lox"), ("ch4", 1780.0, "tank_ch4")):
        cy = spec.Y_SKID_FRONT + 950.0
        sph = bd.Pos(cx, cy, z_sph) * bd.Sphere(r_sph)
        # Top valve boss dome
        boss = bd.Pos(cx, cy, z_sph + r_sph - 30.0) * bd.Cylinder(
            135.0, 160.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
        )
        tank_body = sph + boss
        spec.apply_material(tank_body, "radiator_white", "radiator_white", f"cryo_tank_{tag}")
        parts.append(tank_body)

        # Colored equatorial identification band cleanly proud outside sphere (R = r_sph + 3..r_sph + 24)
        band = (
            bd.Pos(cx, cy, z_sph) * bd.Cylinder(r_sph + 24.0, 145.0)
            - bd.Pos(cx, cy, z_sph) * bd.Cylinder(r_sph + 3.0, 165.0)
        )
        spec.apply_material(band, "orange_coat" if tag == "ch4" else "composite_matte", band_color, f"cryo_band_{tag}")
        parts.append(band)

        # 4 radial titanium cradle support legs cleanly mitered to sphere & deck Z = z0
        cradle_legs = []
        for i in range(4):
            a = math.radians(i * 90.0 + 45.0)
            p_bot = (cx + 680.0 * math.cos(a), cy + 680.0 * math.sin(a), z0)
            p_top = (cx + 520.0 * math.cos(a), cy + 520.0 * math.sin(a), z_sph - 420.0)
            cradle_legs.append(_make_strut(p_bot, p_top, 52.0))
        cradle_ring = (
            bd.Pos(cx, cy, z0) * bd.Cylinder(740.0, 48.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
            - bd.Pos(cx, cy, z0 - 5.0) * bd.Cylinder(620.0, 60.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
        )
        deck_trim = bd.Pos(cx, cy, z0 - 200.0) * bd.Box(2000.0, 2000.0, 200.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
        cradle = (cradle_ring + cradle_legs) - [tank_body, deck_trim]
        spec.apply_material(cradle, "titanium", "titanium_dark", f"cryo_cradle_{tag}")
        parts.append(cradle)

    # --- 2 Vertical Cylindrical H2O & N2 Buffer Tanks at X = +/-460, Y = Y_SKID_FRONT + 1500 ---
    for tag, cx, band_col in (("h2o", -460.0, "tank_h2o"), ("n2", 460.0, "tank_lox")):
        cy = spec.Y_SKID_FRONT + 1500.0
        rt = 365.0
        # Cylindrical skirt base (Z = z0..z0+240)
        skirt = (
            bd.Pos(cx, cy, z0) * bd.Cylinder(rt - 10.0, 240.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
            - bd.Pos(cx, cy, z0 - 5.0) * bd.Cylinder(rt - 55.0, 250.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
        )
        # Main pressure cylinder + spherical top & bottom domes
        cyl = bd.Pos(cx, cy, z0 + 520.0) * bd.Cylinder(
            rt, 1850.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
        )
        bot_cap = bd.Pos(cx, cy, z0 + 520.0) * bd.Sphere(rt)
        top_cap = bd.Pos(cx, cy, z0 + 2370.0) * bd.Sphere(rt)
        vessel = (cyl + bot_cap + top_cap)
        spec.apply_material(vessel, "hull_white", "hull_white", f"buffer_tank_{tag}")
        parts.append(vessel)

        skirt_clean = skirt - vessel
        spec.apply_material(skirt_clean, "titanium", "titanium_dark", f"buffer_skirt_{tag}")
        parts.append(skirt_clean)

        band = (
            bd.Pos(cx, cy, z0 + 1850.0) * bd.Cylinder(rt + 18.0, 140.0)
            - bd.Pos(cx, cy, z0 + 1850.0) * bd.Cylinder(rt + 2.0, 160.0)
        )
        spec.apply_material(band, "composite_matte", band_col, f"buffer_band_{tag}")
        parts.append(band)

    # --- Sabatier ISRU & MOXIE O2 Processing Rack at X = 0, Y = Y_SKID_FRONT + 430 ---
    y_sab = spec.Y_SKID_FRONT + 430.0
    sab = bd.Pos(0, y_sab, z0) * bd.Box(
        1340.0, 720.0, 1430.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    # Atmospheric CO2 intake & electrostatic dust filter stack rising cleanly beside umbilical
    intake = (
        bd.Pos(-780.0, y_sab, z0) * bd.Cylinder(170.0, 2380.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
        + bd.Pos(-780.0, y_sab, z0 + 2380.0) * bd.Cone(260.0, 110.0, 210.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    )
    # Secondary MOXIE compressor tower on +X flank
    moxie = (
        bd.Pos(780.0, y_sab, z0) * bd.Box(320.0, 520.0, 1720.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    )
    isru_unit = sab + intake + moxie
    spec.apply_material(isru_unit, "aluminum", "hull_frame", "sabatier_isru_unit")
    parts.append(isru_unit)

    return parts


def _build_thermal_radiators():
    """Vertical high-emissivity thermal rejection radiator bank centered at X = -2050..+2050."""
    y_rad = spec.Y_RAD_PLANE
    z0 = spec.Z_SKID_DECK
    z_bot = spec.Z_RAD_BOT
    z_top = spec.Z_RAD_TOP

    # 3 vertical titanium stanchion masts & top/bottom manifold headers
    masts = [
        bd.Pos(mx, y_rad, z0) * bd.Cylinder(58.0, z_top - z0 + 120.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
        for mx in (-spec.X_RAD_SPAN + 50.0, 0.0, spec.X_RAD_SPAN - 50.0)
    ]
    headers = [
        bd.Pos(0, y_rad, zh) * bd.Rot(0, 90, 0) * bd.Cylinder(48.0, 2.0 * spec.X_RAD_SPAN - 100.0)
        for zh in (z_bot, z_top)
    ]
    rad_frame = masts[0] + masts[1:] + headers
    spec.apply_material(rad_frame, "titanium", "titanium_dark", "radiator_support_frame")

    # Twin high-emissivity louvered radiator panels strictly between the masts (zero overlap!)
    panels = []
    for side in (-1.0, 1.0):
        px_in = side * 68.0
        px_out = side * (spec.X_RAD_SPAN - 118.0)
        px_c = (px_in + px_out) / 2.0
        pw = abs(px_out - px_in)
        # Main vertical thermal blanket panel
        panel = bd.Pos(px_c, y_rad, z_bot + 56.0) * bd.Box(
            pw, 44.0, (z_top - z_bot) - 112.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
        )
        # Raised horizontal heat-pipe manifold fins every 450 mm on both faces
        fins = []
        for zf in range(int(z_bot + 300), int(z_top - 200), 450):
            fins.append(bd.Pos(px_c, y_rad, zf) * bd.Box(pw - 20.0, 88.0, 24.0))
        panels.append(panel + fins)

    rad_panels = panels[0] + panels[1]
    spec.apply_material(rad_panels, "radiator_white", "radiator_white", "thermal_radiator_panels")
    return [rad_frame, rad_panels]


def _build_solar_mast_pylons():
    """Twin heavy elevated structural Solar Mast Pylons at X = +/-3050, Y = 6650."""
    z0 = spec.Z_SKID_DECK
    z_hub = spec.Z_SOLAR_HUB
    ym = spec.Y_SOLAR_MAST
    parts = []

    for idx, side in enumerate((-1.0, 1.0)):
        xm = side * spec.X_SOLAR_MAST
        # Stepped structural titanium column rising cleanly from utility skid deck to solar hub
        base_ped = bd.Pos(xm, ym, z0) * bd.Cylinder(
            260.0, 750.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
        )
        lower_col = bd.Pos(xm, ym, z0 + 750.0) * bd.Cylinder(
            185.0, 2650.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
        )
        upper_col = bd.Pos(xm, ym, z0 + 3400.0) * bd.Cylinder(
            145.0, (z_hub - 210.0) - (z0 + 3400.0), align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
        )
        # Diagonal brace strut down to skid edge for wind/storm stability
        brace_bot = (xm - side * 520.0, ym - 780.0, z0)
        brace_top = (xm, ym, z0 + 2350.0)
        brace = _make_strut(brace_bot, brace_top, 64.0)
        deck_trim = bd.Pos(xm, ym, z0 - 200.0) * bd.Box(2200.0, 2200.0, 200.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
        # Rotary sun-tracking drive housing at top of pylon (Z = z_hub - 210..z_hub + 210)
        drive_box = bd.Pos(xm, ym, z_hub) * bd.Rot(0, 90, 0) * bd.Cylinder(210.0, 440.0)

        pylon = (base_ped + lower_col + upper_col + drive_box + brace) - deck_trim
        spec.apply_material(pylon, "titanium", "titanium_dark", f"solar_mast_pylon_{idx + 1}")
        parts.append(pylon)

    return parts


def _build_solar_wing(side: float, name: str):
    """Articulated 2-bay deployable Photovoltaic Solar Wing on side (-1 port / +1 starboard)."""
    # Starts cleanly outside drive housing (|X| = 3050 + 220 = 3270) at |X| = 3285
    x_hub = side * (spec.X_SOLAR_MAST + 235.0)
    ym = spec.Y_SOLAR_MAST
    z_hub = spec.Z_SOLAR_HUB
    span = spec.SOLAR_WING_SPAN
    chord = spec.SOLAR_WING_CHORD

    # Torque boom shaft connecting rotary drive hub to inner wing root (length 220 mm)
    x_root = x_hub + side * 220.0
    shaft = (
        bd.Pos((x_hub + x_root) / 2.0, ym, z_hub)
        * bd.Rot(0, 90, 0)
        * bd.Cylinder(76.0, 220.0)
    )
    # Central longitudinal spine spar mounted underneath backing plate (Z = z_hub - 28, R = 36 -> top = +8 < +17.5!)
    x_tip = x_root + side * span
    x_mid = (x_root + x_tip) / 2.0
    spar = (
        bd.Pos(x_mid, ym, z_hub - 28.0)
        * bd.Rot(0, 90, 0)
        * bd.Cylinder(36.0, span)
    )

    # 2 articulated photovoltaic wing bays (inner & outer) with perimeter frame & cross-ribs
    bay_len = (span - 120.0) / 2.0  # 2640 mm each with 120 mm center hinge gap
    frame_parts = [shaft, spar]
    cell_tiles = []

    for bay_idx in range(2):
        bx0 = x_root + side * (bay_idx * (bay_len + 120.0))
        bxc = bx0 + side * (bay_len / 2.0)

        # Anodized aluminum perimeter frame & center rib
        frame_outer = bd.Pos(bxc, ym, z_hub) * bd.Box(bay_len, chord, 58.0)
        # Cut 2x4 grid of cell pockets? Even cleaner & faster: solid backing substrate (thickness 44 mm)
        # with proud perimeter rim rails (58 mm) and deep-blue PV cell tiles sitting 2 mm proud on top (+Z)!
        backing = bd.Pos(bxc, ym, z_hub - 6.0) * bd.Box(bay_len, chord, 44.0)
        # Perimeter border rails along +/-Y and inner/outer X ends
        rail_f = bd.Pos(bxc, ym - chord / 2.0 + 35.0, z_hub) * bd.Box(bay_len, 70.0, 62.0)
        rail_b = bd.Pos(bxc, ym + chord / 2.0 - 35.0, z_hub) * bd.Box(bay_len, 70.0, 62.0)
        rail_in = bd.Pos(bx0 + side * 35.0, ym, z_hub) * bd.Box(70.0, chord, 62.0)
        rail_out = bd.Pos(bx0 + side * (bay_len - 35.0), ym, z_hub) * bd.Box(70.0, chord, 62.0)
        frame_parts.extend([backing, rail_f, rail_b, rail_in, rail_out])

        # 3x4 array of monocrystalline deep-blue silicon PV cell tiles resting cleanly atop backing (Z = z_hub + 17..z_hub + 27)
        nx, ny = 4, 3
        usable_x = bay_len - 180.0
        usable_y = chord - 180.0
        gap = 36.0
        tw = (usable_x - (nx - 1) * gap) / nx
        td = (usable_y - (ny - 1) * gap) / ny
        for ix in range(nx):
            tx = bx0 + side * (90.0 + tw / 2.0 + ix * (tw + gap))
            for iy in range(ny):
                ty = (ym - usable_y / 2.0) + td / 2.0 + iy * (td + gap)
                cell_tiles.append(
                    bd.Pos(tx, ty, z_hub + 17.5)
                    * bd.Box(tw, td, 11.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
                )

    # Folding knuckle hinges joining Bay 1 and Bay 2 across the 120 mm gap
    x_hinge = x_root + side * (bay_len + 60.0)
    for hy in (ym - chord / 2.0 + 180.0, ym + chord / 2.0 - 180.0):
        frame_parts.append(bd.Pos(x_hinge, hy, z_hub) * bd.Box(130.0, 120.0, 74.0))

    wing_frame = frame_parts[0] + frame_parts[1:]
    spec.apply_material(wing_frame, "aluminum", "solar_frame", f"{name}_frame")

    cells = cell_tiles[0] + cell_tiles[1:]
    spec.apply_material(cells, "solar", "solar_cell", f"{name}_pv_cells")

    return bd.Compound(children=[wing_frame, cells], label=name)


@model
def power_thermal_eclss():
    """Complete +Y ISRU/ECLSS Utility Skid, Thermal Radiators, and Twin Articulated Solar Wings."""
    fixed_parts = [
        *_build_skid_and_umbilical(),
        *_build_isru_tanks_and_reactor(),
        *_build_thermal_radiators(),
        *_build_solar_mast_pylons(),
    ]
    fixed_asm = bd.Compound(children=fixed_parts, label="utility_skid_fixed")

    port_wing = _build_solar_wing(-1.0, "solar_wing_port")
    stbd_wing = _build_solar_wing(1.0, "solar_wing_starboard")

    # Connect twin articulated sun-tracking / storm-stow RevoluteJoints
    # Axis along +X: +angle tilts -Y leading edge DOWN toward southern Martian sun!
    # At +80 deg, wings stand nearly vertical to shed Martian dust during dust storms.
    ax_port = bd.Axis((-spec.X_SOLAR_MAST - 235.0, spec.Y_SOLAR_MAST, spec.Z_SOLAR_HUB), (1, 0, 0))
    j_port = bd.RevoluteJoint("solar_port", fixed_asm, axis=ax_port, angular_range=(-85.0, 85.0))
    bd.RigidJoint("solar_port", port_wing, j_port.location)
    j_port.connect_to(port_wing.joints["solar_port"], angle=22.0)  # as built: 22 deg sun tracking

    ax_stbd = bd.Axis((spec.X_SOLAR_MAST + 235.0, spec.Y_SOLAR_MAST, spec.Z_SOLAR_HUB), (1, 0, 0))
    j_stbd = bd.RevoluteJoint("solar_starboard", fixed_asm, axis=ax_stbd, angular_range=(-85.0, 85.0))
    bd.RigidJoint("solar_starboard", stbd_wing, j_stbd.location)
    j_stbd.connect_to(stbd_wing.joints["solar_starboard"], angle=22.0)

    asm = bd.Compound(
        children=[fixed_asm, port_wing, stbd_wing],
        label="power_thermal_eclss",
    )
    mechanism_state(asm, "solar_sun_track", solar_port=22.0, solar_starboard=22.0)
    mechanism_state(asm, "solar_flat_zenith", solar_port=0.0, solar_starboard=0.0)
    mechanism_state(asm, "solar_storm_stowed", solar_port=82.0, solar_starboard=82.0)
    return asm


if __name__ == "__main__":
    power_thermal_eclss()
