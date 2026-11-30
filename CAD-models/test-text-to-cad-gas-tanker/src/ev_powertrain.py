"""Electric propulsion, Megawatt BESS battery banks, and MCS shore-charging tower.

Includes:
  - Twin 360-deg steerable pulling electric Azipod thrusters (articulated steering
    + rotating 5-blade skewed Ni-Al bronze propellers)
  - Twin transverse electric bow thruster impellers inside the bow hull tunnels
  - Internal under-deck Megawatt LFP propulsion battery racks & VFD inverters
  - Aft-deck modular swappable Megawatt BESS battery bay with A-60 fire screen,
    glycol thermal-management manifolds, and HV-orange DC busbar conduits
  - Articulated Megawatt Charging System (MCS) shore-power boom on starboard aft deck
"""

from __future__ import annotations

import math
import build123d as bd
from cad import model
from cad.build123d import materials, mechanism_state, paint

from lib.params import (
    AZIPOD_CLEARANCE,
    AZIPOD_MOUNT_Z,
    AZIPOD_PROP_R,
    AZIPOD_SHAFT_Z,
    AZIPOD_X,
    AZIPOD_Y,
    BESS_BAY_X_MAX,
    BESS_BAY_X_MIN,
    BESS_PLATFORM_Z,
    BOW_THRUSTER_R,
    BOW_THRUSTER_XS,
    BOW_THRUSTER_Z,
    COL_BRONZE,
    COL_DARK_STEEL,
    COL_EV_CYAN,
    COL_EV_GLOW,
    COL_HULL_NAVY,
    COL_LIGHT_GREY,
    COL_SAFETY_ORANGE,
    COL_STAINLESS,
    COL_WHITE,
    MCS_PEDESTAL_H,
    MCS_X,
    MCS_Y,
    Z_MAIN_DECK,
    apply_finish,
    marine_aluminum,
    marine_bronze,
    marine_stainless,
    marine_steel,
)

# Under-deck aft battery vault coordinates (matching hull.py cavity)
VAULT_X_AFT = -41_000.0
VAULT_X_FWD = -32_200.0
VAULT_HALF_W = 6_200.0
VAULT_Z_BOT = 4_200.0
VAULT_Z_TOP = 10_600.0

# Azipod key axial coordinates relative to AZIPOD_X
POD_STRUT_TOP_Z = AZIPOD_MOUNT_Z - 140.0 - AZIPOD_CLEARANCE  # 4,670 mm (30-40 mm below fixed collar)
POD_NOSE_FACE_X = AZIPOD_X + 2_250.0                          # Forward shaft seal face
PROP_HUB_AFT_X = POD_NOSE_FACE_X + AZIPOD_CLEARANCE           # 40 mm axial running gap


def _make_azipod_mount(side: str, y_pos: float) -> bd.Solid:
    """Stationary hull-mounted azimuth bearing ring seated flush at AZIPOD_MOUNT_Z."""
    collar_h = 140.0
    collar = (
        bd.Pos(AZIPOD_X, y_pos, AZIPOD_MOUNT_Z - collar_h)
        * bd.Cylinder(
            radius=1_060.0,
            height=collar_h,
            align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
        )
    )
    return apply_finish(
        collar,
        marine_steel(COL_DARK_STEEL, roughness=0.35, metalness=0.55),
        f"azipod_mount_{side}",
    )


def _make_azipod_pod(side: str, y_pos: float) -> bd.Solid:
    """Streamlined steerable electric Azipod strut + torpedo motor nacelle."""
    # 1. Upper azimuth slewing ring
    ring_h = 200.0
    slew_ring = (
        bd.Pos(AZIPOD_X, y_pos, POD_STRUT_TOP_Z - ring_h)
        * bd.Cylinder(
            radius=1_000.0,
            height=ring_h,
            align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
        )
    )

    # 2. Hydrodynamic foil-section vertical strut (symmetrical NACA-like foil)
    strut_z0 = AZIPOD_SHAFT_Z + 150.0
    strut_z1 = POD_STRUT_TOP_Z - ring_h + 20.0
    foil_pts = [
        (AZIPOD_X + 1_350.0, y_pos),
        (AZIPOD_X + 750.0, y_pos + 420.0),
        (AZIPOD_X - 350.0, y_pos + 390.0),
        (AZIPOD_X - 1_550.0, y_pos + 110.0),
        (AZIPOD_X - 1_650.0, y_pos),
        (AZIPOD_X - 1_550.0, y_pos - 110.0),
        (AZIPOD_X - 350.0, y_pos - 390.0),
        (AZIPOD_X + 750.0, y_pos - 420.0),
    ]
    foil_3d = [bd.Vector(px, py, strut_z0) for px, py in foil_pts]
    foil_face = bd.Face(bd.Wire([bd.Edge.make_spline(foil_3d, periodic=True)]))
    strut = bd.extrude(foil_face, amount=strut_z1 - strut_z0, dir=(0, 0, 1))

    # 3. Torpedo permanent-magnet electric motor nacelle (revolved along X at AZIPOD_SHAFT_Z)
    x_tail = AZIPOD_X - 2_850.0
    x_mid_aft = AZIPOD_X - 1_300.0
    x_mid_fwd = AZIPOD_X + 1_350.0
    x_nose = POD_NOSE_FACE_X
    r_pod = 840.0
    r_nose = 520.0

    p_tail = bd.Vector(x_tail, y_pos, AZIPOD_SHAFT_Z)
    p_nose_axis = bd.Vector(x_nose, y_pos, AZIPOD_SHAFT_Z)
    p_nose_rim = bd.Vector(x_nose, y_pos, AZIPOD_SHAFT_Z + r_nose)

    nacelle_curve_pts = [
        p_tail,
        bd.Vector(AZIPOD_X - 2_350.0, y_pos, AZIPOD_SHAFT_Z + 440.0),
        bd.Vector(x_mid_aft, y_pos, AZIPOD_SHAFT_Z + r_pod),
        bd.Vector(AZIPOD_X, y_pos, AZIPOD_SHAFT_Z + r_pod + 20.0),
        bd.Vector(x_mid_fwd, y_pos, AZIPOD_SHAFT_Z + r_pod * 0.96),
        p_nose_rim,
    ]
    e_curve = bd.Edge.make_spline(
        nacelle_curve_pts,
        tangents=(bd.Vector(0.25, 0, 1), bd.Vector(1, 0, -0.35)),
    )
    e_front = bd.Edge.make_line(p_nose_rim, p_nose_axis)
    e_axis = bd.Edge.make_line(p_nose_axis, p_tail)
    nacelle = bd.revolve(
        bd.Face(bd.Wire([e_curve, e_front, e_axis])),
        axis=bd.Axis((AZIPOD_X, y_pos, AZIPOD_SHAFT_Z), (1, 0, 0)),
        revolution_arc=360,
    )

    # 4. Lower hydrodynamic swirl-recovery skeg fin beneath aft nacelle
    fin_pts = [
        bd.Vector(AZIPOD_X - 2_400.0, y_pos, AZIPOD_SHAFT_Z - 150.0),
        bd.Vector(AZIPOD_X - 2_150.0, y_pos, AZIPOD_SHAFT_Z - 1_280.0),
        bd.Vector(AZIPOD_X - 350.0, y_pos, AZIPOD_SHAFT_Z - 1_280.0),
        bd.Vector(AZIPOD_X + 250.0, y_pos, AZIPOD_SHAFT_Z - 600.0),
    ]
    fin = bd.extrude(bd.Face(bd.Wire.make_polygon(fin_pts, close=True)), amount=110.0, both=True)

    pod = (slew_ring + strut + nacelle + fin).solids()[0]
    pod.label = f"azipod_pod_{side}"
    pod.material = materials.powder_coat(COL_HULL_NAVY, finish="satin")

    # Paint crisp EV cyan trim on upper azimuth slewing ring
    cyan_faces = [
        f for f in pod.faces()
        if f.bounding_box().min.Z >= POD_STRUT_TOP_Z - ring_h - 10.0
        and abs(f.normal_at().Z) < 0.5
    ]
    if cyan_faces:
        paint(pod, cyan_faces, materials.powder_coat(COL_EV_CYAN, finish="gloss"))
    return pod


def _make_azipod_propeller(side: str, y_pos: float) -> bd.Solid:
    """5-bladed skewed Ni-Al bronze marine pulling propeller."""
    hub_len = 860.0
    r_hub_aft = 480.0
    r_hub_fwd = 360.0
    x0 = PROP_HUB_AFT_X
    x1 = x0 + hub_len
    x_tip = x1 + 420.0

    # Smooth hub + ogive spinner nose revolved around propeller shaft axis
    p_aft_ax = bd.Vector(x0, y_pos, AZIPOD_SHAFT_Z)
    p_aft_rim = bd.Vector(x0, y_pos, AZIPOD_SHAFT_Z + r_hub_aft)
    p_tip = bd.Vector(x_tip, y_pos, AZIPOD_SHAFT_Z)
    hub_pts = [
        p_aft_rim,
        bd.Vector(x0 + hub_len * 0.5, y_pos, AZIPOD_SHAFT_Z + 440.0),
        bd.Vector(x1, y_pos, AZIPOD_SHAFT_Z + r_hub_fwd),
        bd.Vector(x1 + 240.0, y_pos, AZIPOD_SHAFT_Z + 220.0),
        p_tip,
    ]
    e_back = bd.Edge.make_line(p_aft_ax, p_aft_rim)
    e_outer = bd.Edge.make_spline(
        hub_pts,
        tangents=(bd.Vector(1, 0, -0.05), bd.Vector(0, 0, -1)),
    )
    e_axis = bd.Edge.make_line(p_tip, p_aft_ax)
    prop = bd.revolve(
        bd.Face(bd.Wire([e_back, e_outer, e_axis])),
        axis=bd.Axis((x0, y_pos, AZIPOD_SHAFT_Z), (1, 0, 0)),
        revolution_arc=360,
    )

    # 5 skewed elliptical hydrofoil blades pitched at 30 deg
    n_blades = 5
    xc_blade = x0 + hub_len * 0.48
    # Handed pitch: port and starboard counter-rotate
    pitch_sign = 1.0 if side == "port" else -1.0

    # Build one sculpted hydrofoil blade lofted from root (r=320) to tip (r=AZIPOD_PROP_R)
    blade_radii = (320.0, 720.0, 1_150.0, 1_520.0, AZIPOD_PROP_R)
    chords = (360.0, 620.0, 780.0, 640.0, 190.0)
    thicknesses = (95.0, 76.0, 56.0, 36.0, 16.0)
    pitches = (42.0, 34.0, 27.0, 22.0, 18.0)
    skews = (0.0, -40.0, -110.0, -195.0, -280.0)

    blade_faces: list[bd.Face] = []
    for r, chord, thick, pitch_deg, skew in zip(
        blade_radii, chords, thicknesses, pitches, skews
    ):
        a = chord / 2.0
        b = thick / 2.0
        ang = math.radians(pitch_sign * pitch_deg)
        ca, sa = math.cos(ang), math.sin(ang)
        # 8-point airfoil section in local (x, y) rotated by pitch around radial Z
        sec_pts = []
        for k in range(8):
            th = 2.0 * math.pi * k / 8.0
            lx = a * math.cos(th)
            ly = b * math.sin(th)
            wx = lx * ca - ly * sa
            wy = lx * sa + ly * ca + skew * pitch_sign
            sec_pts.append(bd.Vector(xc_blade + wx, y_pos + wy, AZIPOD_SHAFT_Z + r))
        blade_faces.append(bd.Face(bd.Wire([bd.Edge.make_spline(sec_pts, periodic=True)])))

    blade0 = bd.loft(blade_faces, ruled=True)
    for idx in range(n_blades):
        deg = idx * (360.0 / n_blades)
        rot_blade = (
            bd.Pos(xc_blade, y_pos, AZIPOD_SHAFT_Z)
            * bd.Rot(deg, 0.0, 0.0)
            * bd.Pos(-xc_blade, -y_pos, -AZIPOD_SHAFT_Z)
            * blade0
        )
        prop = prop + rot_blade

    prop = prop.solids()[0]
    return apply_finish(prop, marine_bronze(), f"azipod_prop_{side}")


def _make_bow_thrusters() -> list[bd.Solid]:
    """Twin electric transverse bow thruster hubs + 4-blade impellers inside tunnels."""
    parts: list[bd.Solid] = []
    for idx, bx in enumerate(BOW_THRUSTER_XS, start=1):
        # Central torpedo gearbox housing spanning Y = -1,070 to +130 (30 mm clear of impeller)
        gear_pod = (
            bd.Pos(bx, -470.0, BOW_THRUSTER_Z)
            * bd.Rot(90.0, 0.0, 0.0)
            * bd.Cylinder(radius=250.0, height=1_200.0)
        )
        # 3 radial stator struts stopping 30 mm clear of R=850 hull tunnel bore
        for s_deg in (0.0, 120.0, 240.0):
            strut = (
                bd.Pos(bx, 0.0, BOW_THRUSTER_Z)
                * bd.Rot(0.0, s_deg, 0.0)
                * bd.Pos(0.0, -520.0, 520.0)
                * bd.Box(120.0, 260.0, 580.0)
            )
            gear_pod = gear_pod + strut
        parts.append(
            apply_finish(
                gear_pod.solids()[0],
                marine_steel(COL_DARK_STEEL, roughness=0.40, metalness=0.45),
                f"bow_thruster_housing_{idx}",
            )
        )

        # 4-blade bronze tunnel impeller spanning Y = +160 to +600 (R=780 inside R=850 tunnel)
        imp_hub = (
            bd.Pos(bx, 380.0, BOW_THRUSTER_Z)
            * bd.Rot(90.0, 0.0, 0.0)
            * bd.Cylinder(radius=240.0, height=440.0)
        )
        for b_idx in range(4):
            b_deg = b_idx * 90.0
            blade = (
                bd.Pos(bx, 380.0, BOW_THRUSTER_Z)
                * bd.Rot(0.0, b_deg, 0.0)
                * bd.Pos(0.0, 0.0, 490.0)
                * bd.Rot(0.0, 0.0, 28.0)
                * bd.Box(260.0, 55.0, 560.0)
            )
            imp_hub = imp_hub + blade
        parts.append(
            apply_finish(
                imp_hub.solids()[0],
                marine_bronze(),
                f"bow_thruster_impeller_{idx}",
            )
        )
    return parts


def _make_underdeck_battery_vault() -> list[bd.Solid]:
    """Internal under-deck Megawatt LFP battery banks & propulsion VFD inverters."""
    parts: list[bd.Solid] = []
    # 2 decks (lower Z=4,200, mezzanine Z=7,350) x 2 sides (port/stbd) x 3 rack banks
    rack_w = 2_100.0
    rack_d = 3_600.0
    rack_h = 2_550.0
    rack_xs = (-39_400.0, -36_600.0, -33_800.0)

    # Mezzanine steel grating walkway along port & stbd inside vault
    mezz_z = VAULT_Z_BOT + 2_950.0
    for sign, sname in ((1.0, "port"), (-1.0, "stbd")):
        mezz = (
            bd.Pos((VAULT_X_AFT + VAULT_X_FWD) / 2.0, sign * 4_100.0, mezz_z)
            * bd.Box(
                VAULT_X_FWD - VAULT_X_AFT - 300.0,
                3_800.0,
                160.0,
                align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
            )
        )
        parts.append(
            apply_finish(
                mezz,
                marine_steel(COL_DARK_STEEL, roughness=0.50, metalness=0.30),
                f"vault_mezzanine_{sname}",
            )
        )

    for tier_idx, z_base in enumerate((VAULT_Z_BOT, mezz_z + 160.0), start=1):
        for side_sign, sname in ((1.0, "port"), (-1.0, "stbd")):
            for r_idx, rx in enumerate(rack_xs, start=1):
                rack = (
                    bd.Pos(rx, side_sign * 4_100.0, z_base)
                    * bd.Box(
                        rack_w,
                        rack_d,
                        rack_h,
                        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
                    )
                )
                parts.append(
                    apply_finish(
                        rack,
                        marine_aluminum(COL_WHITE, roughness=0.35, metalness=0.25),
                        f"vault_bess_rack_t{tier_idx}_{sname}_{r_idx}",
                    )
                )

    # Central Propulsion DC-Link & Dual Azipod VFD Inverter Cabinets on lower floor
    for idx, rx in enumerate((-39_000.0, -35_200.0), start=1):
        cab = (
            bd.Pos(rx, 0.0, VAULT_Z_BOT)
            * bd.Box(
                2_600.0,
                2_200.0,
                2_400.0,
                align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
            )
        )
        parts.append(
            apply_finish(
                cab,
                marine_steel(COL_DARK_STEEL, roughness=0.38, metalness=0.35),
                f"vfd_inverter_cabinet_{idx}",
            )
        )
    # HV orange DC main busbar trunk running along centerline overhead of VFD cabinets
    busbar = (
        bd.Pos(-37_100.0, 0.0, VAULT_Z_BOT + 2_400.0)
        * bd.Box(
            7_200.0,
            650.0,
            260.0,
            align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
        )
    )
    parts.append(
        apply_finish(
            busbar,
            marine_aluminum(COL_SAFETY_ORANGE, roughness=0.32, metalness=0.20),
            "vault_hv_dc_busbar",
        )
    )
    return parts


def _make_deck_bess_bay() -> list[bd.Solid]:
    """Aft-deck swappable Megawatt BESS container bay + A-60 cargo fire screen."""
    parts: list[bd.Solid] = []

    # 1. A-60 Fire & Blast Separation Bulkhead forward of BESS bay (X = -21,800)
    screen_x = -21_800.0
    screen_h = 3_250.0
    screen_w = 17_200.0
    screen_t = 400.0
    fire_screen = (
        bd.Pos(screen_x, 0.0, Z_MAIN_DECK)
        * bd.Box(
            screen_t,
            screen_w,
            screen_h,
            align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
        )
    )
    # Add vertical stiffening ribs on aft face of fire screen
    for sy in (-7_200.0, -3_600.0, 0.0, 3_600.0, 7_200.0):
        rib = (
            bd.Pos(screen_x - screen_t / 2.0 - 140.0, sy, Z_MAIN_DECK)
            * bd.Box(
                280.0,
                220.0,
                screen_h - 100.0,
                align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
            )
        )
        fire_screen = fire_screen + rib
    parts.append(
        apply_finish(
            fire_screen.solids()[0],
            marine_steel(COL_LIGHT_GREY, roughness=0.45, metalness=0.22),
            "bess_fire_screen_a60",
        )
    )

    # 2. Ventilated steel BESS mounting plinth on main deck
    bay_cx = (BESS_BAY_X_MIN + BESS_BAY_X_MAX) / 2.0  # -27,000
    bay_len = BESS_BAY_X_MAX - BESS_BAY_X_MIN         # 9,200
    bay_w = 16_400.0
    plinth_h = BESS_PLATFORM_Z - Z_MAIN_DECK          # 350 mm
    plinth = (
        bd.Pos(bay_cx, 0.0, Z_MAIN_DECK)
        * bd.Box(
            bay_len,
            bay_w,
            plinth_h,
            align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
        )
    )
    parts.append(
        apply_finish(
            plinth,
            marine_steel(COL_DARK_STEEL, roughness=0.48, metalness=0.28),
            "bess_deck_plinth",
        )
    )

    # 3. Four swappable 20-ft Marine Megawatt BESS Battery Cassettes (side-by-side)
    # Each cassette: 6,400 mm (X) x 2,650 mm (Y) x 2,950 mm (Z) -> 2.5 MWh each (10 MWh deck bank!)
    mod_l = 6_400.0
    mod_w = 2_650.0
    mod_h = 2_950.0
    mod_ys = (-5_700.0, -1_900.0, 1_900.0, 5_700.0)

    for idx, my in enumerate(mod_ys, start=1):
        # Main armored enclosure with chamfered top roof edges (via extruded polygon profile)
        prof = [
            bd.Vector(bay_cx - mod_l / 2.0, my - mod_w / 2.0, BESS_PLATFORM_Z),
            bd.Vector(bay_cx + mod_l / 2.0, my - mod_w / 2.0, BESS_PLATFORM_Z),
            bd.Vector(bay_cx + mod_l / 2.0, my + mod_w / 2.0, BESS_PLATFORM_Z),
            bd.Vector(bay_cx - mod_l / 2.0, my + mod_w / 2.0, BESS_PLATFORM_Z),
        ]
        body = bd.extrude(bd.Face(bd.Wire.make_polygon(prof, close=True)), amount=mod_h, dir=(0, 0, 1))
        # Recess subtle thermal louver bay on forward & aft end faces
        louver_cut_fwd = (
            bd.Pos(bay_cx + mod_l / 2.0 - 70.0, my, BESS_PLATFORM_Z + mod_h * 0.56)
            * bd.Box(160.0, mod_w * 0.72, mod_h * 0.42)
        )
        louver_cut_aft = (
            bd.Pos(bay_cx - mod_l / 2.0 + 70.0, my, BESS_PLATFORM_Z + mod_h * 0.56)
            * bd.Box(160.0, mod_w * 0.72, mod_h * 0.42)
        )
        body = (body - [louver_cut_fwd, louver_cut_aft]).solids()[0]
        body.label = f"bess_module_{idx}"
        body.material = materials.powder_coat(COL_WHITE, finish="satin")

        # Paint recessed radiator grille pockets dark gunmetal
        recess_faces = [
            f for f in body.faces()
            if abs(abs(f.center().X - bay_cx) - (mod_l / 2.0 - 150.0)) < 60.0
        ]
        if recess_faces:
            paint(body, recess_faces, materials.powder_coat(COL_DARK_STEEL, finish="matte"))
        parts.append(body)

        # Glowing EV-cyan vertical State-of-Charge (SOC) status light strips on outer sides
        for s_sign in (-1.0, 1.0):
            soc_bar = (
                bd.Pos(bay_cx + 1_600.0, my + s_sign * (mod_w / 2.0 + 30.0), BESS_PLATFORM_Z + 1_450.0)
                * bd.Box(2_200.0, 60.0, 260.0)
            )
            parts.append(
                apply_finish(
                    soc_bar,
                    marine_aluminum(COL_EV_GLOW, roughness=0.15, metalness=0.10),
                    f"bess_soc_strip_{idx}_{'p' if s_sign > 0 else 's'}",
                )
            )

        # Rooftop liquid-cooling chiller heat-exchanger unit on each BESS module
        chiller = (
            bd.Pos(bay_cx - 600.0, my, BESS_PLATFORM_Z + mod_h)
            * bd.Box(
                3_400.0,
                1_900.0,
                580.0,
                align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
            )
        )
        parts.append(
            apply_finish(
                chiller,
                marine_steel(COL_DARK_STEEL, roughness=0.40, metalness=0.35),
                f"bess_chiller_{idx}",
            )
        )

    # 4. Transverse High-Voltage DC Collector Bus & Glycol Thermal Header behind BESS modules
    bus_x = bay_cx - mod_l / 2.0 - 520.0  # -30,720 (clears modules by 150 mm)
    hv_collector = (
        bd.Pos(bus_x, 0.0, BESS_PLATFORM_Z + 1_200.0)
        * bd.Box(380.0, 14_200.0, 380.0)
    )
    # 4 short HV orange feeder stubs connecting collector cleanly to each BESS aft wall
    for my in mod_ys:
        stub = (
            bd.Pos(bus_x + 355.0, my, BESS_PLATFORM_Z + 1_200.0)
            * bd.Box(330.0, 340.0, 340.0)
        )
        hv_collector = hv_collector + stub
    # Twin aft HV DC cable trunks routing cleanly into the superstructure switchgear wall (X=-33,800)
    for ty in (-3_200.0, 3_200.0):
        trunk = (
            bd.Pos(-32_355.0, ty, BESS_PLATFORM_Z + 1_200.0)
            * bd.Box(2_890.0, 420.0, 380.0)
        )
        hv_collector = hv_collector + trunk
    parts.append(
        apply_finish(
            hv_collector.solids()[0],
            marine_aluminum(COL_SAFETY_ORANGE, roughness=0.30, metalness=0.20),
            "bess_hv_dc_manifold",
        )
    )

    # Stainless glycol cooling header running parallel above the HV collector
    cool_header = (
        bd.Pos(bus_x, 0.0, BESS_PLATFORM_Z + 2_250.0)
        * bd.Rot(90.0, 0.0, 0.0)
        * bd.Cylinder(radius=140.0, height=14_000.0)
    )
    parts.append(
        apply_finish(
            cool_header,
            marine_stainless(),
            "bess_glycol_header",
        )
    )

    return parts


def _make_mcs_charging_station() -> tuple[bd.Solid, bd.Solid]:
    """Megawatt Charging System (MCS) pedestal + articulated slewing charging boom."""
    # 1. Fixed MCS Shore-Power Transformer Pedestal on starboard aft deck
    base_z = Z_MAIN_DECK
    ped_top_z = base_z + MCS_PEDESTAL_H  # 14,600 mm

    plinth = (
        bd.Pos(MCS_X, MCS_Y, base_z)
        * bd.Box(
            2_400.0,
            1_850.0,
            1_750.0,
            align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
        )
    )
    column = (
        bd.Pos(MCS_X, MCS_Y, base_z + 1_750.0)
        * bd.Cylinder(
            radius=520.0,
            height=MCS_PEDESTAL_H - 1_750.0,
            align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
        )
    )
    ped = (plinth + column).solids()[0]
    ped.label = "mcs_pedestal"
    ped.material = materials.powder_coat(COL_WHITE, finish="satin")

    # EV cyan accent on upper cylindrical column
    col_faces = [
        f for f in ped.faces()
        if f.bounding_box().min.Z >= base_z + 1_740.0 and abs(f.normal_at().Z) < 0.5
    ]
    if col_faces:
        paint(ped, col_faces, materials.powder_coat(COL_EV_CYAN, finish="gloss"))

    # 2. Articulated Megawatt Charging Cable Boom (30 mm vertical bearing gap above pedestal)
    boom_z0 = ped_top_z + 30.0  # 14,630 mm
    turret = (
        bd.Pos(MCS_X, MCS_Y, boom_z0)
        * bd.Cylinder(
            radius=560.0,
            height=720.0,
            align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
        )
    )
    # Sleek twin-spar outreach arm extending 4,900 mm along +X (as built, stowed fore-and-aft)
    arm_len = 4_900.0
    arm_z = boom_z0 + 480.0
    arm_beam = (
        bd.Pos(MCS_X + 200.0, MCS_Y, arm_z)
        * bd.Box(
            arm_len,
            420.0,
            340.0,
            align=(bd.Align.MIN, bd.Align.CENTER, bd.Align.CENTER),
        )
    )
    # Articulated drop head & liquid-cooled MCS megawatt coupler at boom tip
    tip_x = MCS_X + 200.0 + arm_len - 180.0
    drop_head = (
        bd.Pos(tip_x, MCS_Y, arm_z - 1_350.0)
        * bd.Cylinder(
            radius=240.0,
            height=1_350.0,
            align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
        )
    )
    coupler = (
        bd.Pos(tip_x, MCS_Y, arm_z - 1_850.0)
        * bd.Box(
            420.0,
            520.0,
            520.0,
            align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
        )
    )
    boom = (turret + arm_beam + drop_head + coupler).solids()[0]
    boom.label = "mcs_boom"
    boom.material = materials.powder_coat(COL_WHITE, finish="satin")

    # Paint coupler head HV-orange for instant visibility
    coupler_faces = [
        f for f in boom.faces()
        if f.bounding_box().max.Z <= arm_z - 1_300.0
    ]
    if coupler_faces:
        paint(boom, coupler_faces, materials.powder_coat(COL_SAFETY_ORANGE, finish="gloss"))

    return ped, boom


@model
def ev_powertrain():
    """Complete EV propulsion, Megawatt BESS batteries, and MCS charging assembly."""
    # Fixed & moving Azipod hardware (port & starboard)
    azipod_parts: list[bd.Solid] = []
    for side, sign in (("port", 1.0), ("stbd", -1.0)):
        y_pos = sign * AZIPOD_Y
        mount = _make_azipod_mount(side, y_pos)
        pod = _make_azipod_pod(side, y_pos)
        prop = _make_azipod_propeller(side, y_pos)

        # Revolute joint 1: 360-deg azimuth steering about vertical Z axis
        steer_joint = bd.RevoluteJoint(
            f"azipod_{side}_steer",
            mount,
            axis=bd.Axis((AZIPOD_X, y_pos, POD_STRUT_TOP_Z), (0, 0, 1)),
            angular_range=(-180.0, 180.0),
        )
        bd.RigidJoint(f"azipod_{side}_steer", pod, steer_joint.location)
        steer_joint.connect_to(pod.joints[f"azipod_{side}_steer"], angle=0.0)

        # Revolute joint 2: propeller rotation about horizontal shaft axis
        prop_joint = bd.RevoluteJoint(
            f"azipod_{side}_prop",
            pod,
            axis=bd.Axis((PROP_HUB_AFT_X, y_pos, AZIPOD_SHAFT_Z), (1, 0, 0)),
            angular_range=(-360.0, 360.0),
        )
        bd.RigidJoint(f"azipod_{side}_prop", prop, prop_joint.location)
        prop_joint.connect_to(prop.joints[f"azipod_{side}_prop"], angle=0.0)

        azipod_parts.extend([mount, pod, prop])

    # MCS shore-charging pedestal & slewing charging boom
    mcs_ped, mcs_boom = _make_mcs_charging_station()
    mcs_joint = bd.RevoluteJoint(
        "mcs_boom_slew",
        mcs_ped,
        axis=bd.Axis((MCS_X, MCS_Y, Z_MAIN_DECK + MCS_PEDESTAL_H + 30.0), (0, 0, 1)),
        angular_range=(-95.0, 25.0),
    )
    bd.RigidJoint("mcs_boom_slew", mcs_boom, mcs_joint.location)
    mcs_joint.connect_to(mcs_boom.joints["mcs_boom_slew"], angle=0.0)

    parts = [
        *azipod_parts,
        *_make_bow_thrusters(),
        *_make_underdeck_battery_vault(),
        *_make_deck_bess_bay(),
        mcs_ped,
        mcs_boom,
    ]
    assembly = bd.Compound(children=parts, label="ev_powertrain")
    mechanism_state(
        assembly,
        "underway",
        azipod_port_steer=0.0,
        azipod_stbd_steer=0.0,
        mcs_boom_slew=0.0,
    )
    mechanism_state(
        assembly,
        "crabbing_berth",
        azipod_port_steer=75.0,
        azipod_stbd_steer=75.0,
        mcs_boom_slew=0.0,
    )
    mechanism_state(
        assembly,
        "shore_charging",
        azipod_port_steer=0.0,
        azipod_stbd_steer=0.0,
        mcs_boom_slew=-80.0,
    )
    return assembly


if __name__ == "__main__":
    ev_powertrain()
