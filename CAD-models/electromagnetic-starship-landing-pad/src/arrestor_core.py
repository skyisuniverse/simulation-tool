"""Electromagnetic Arrestor Core & Pulsed-Power Pad Sub-Assemblies.

Models the centerpiece SpaceX Starship V3 Maglev Landing Pad:
1. Reinforced octagonal concrete foundation plinth (42 m across flats, Z = 0..8.0 m)
   with central 7.4 m clear Raptor 3 flame bore & subterranean +/-Y twin exhaust tunnels
2. Refractory central blast liner & double-curved twin flame deflector wedge
3. 16x Modular 25 K REBCO 2G HTS Superconducting Cryostat Wedge Cassettes (annular bed)
4. 16x RF-Transparent SiC-Ceramic Composite Thermal Deck Cap Tiles
5. 8x Twin-Arc Vertical LIM/LSM Arrestor & 5-DOF Magnetic Stabilizer Pylons (opening two
   58-deg clear aerodynamic flap corridors along +/-Y)
6. 4x Retractable Zero-Shock Hold-Down Support Cradles
7. 8x Radial 25 MW / 200 MJ Pulsed-Power Conditioning Vaults (200 MW / 1,600 MJ total)
8. Closed-Loop 25 K Cryoplant & Dual Horizontal LN2/GHe Cryo Storage Bullets

Also exports `arrestor_core_cutaway` with a 90-degree front-right cutaway exposing the
REBCO HTS superconducting pancake coils, sub-deck flame deflector, and cryo manifolds.
"""

import math

import build123d as bd
from bd_materials import metals, plastics, resins
from cad import model
from cad.build123d import materials

from lib.specs import (
    CERAMIC_DECK_INNER_R,
    CERAMIC_DECK_OUTER_R,
    CERAMIC_DECK_THICK,
    CRADLE_ANGLES_DEG,
    CRADLE_ENGAGE_R,
    CRADLE_PEDESTAL_R,
    CRYOPLANT_POS,
    FLAME_DUCT_LINER_THICK,
    FLAME_DUCT_RADIUS,
    FLAME_TRENCH_WIDTH,
    HTS_CASSETTE_COUNT,
    HTS_CASSETTE_HEIGHT,
    HTS_CASSETTE_Z_BOT,
    HTS_INNER_R,
    HTS_OUTER_R,
    PAD_DECK_ELEVATION,
    PAD_OCTAGON_FLAT_DIA,
    PYLON_ACTIVE_HEIGHT,
    PYLON_ANGLES_DEG,
    PYLON_BASE_Z,
    PYLON_STATOR_DEPTH,
    PYLON_STATOR_FACE_R_ENGAGED,
    PYLON_STATOR_FACE_R_STOWED,
    PYLON_STATOR_WIDTH,
    VAULT_CENTER_R,
    VAULT_DEPTH,
    VAULT_HEIGHT,
    VAULT_WIDTH,
)

# Concrete slab separation between flame trench roof (Z=5,200) and HTS pocket floor (Z=5,800)
TRENCH_ROOF_Z = 5_200.0
HTS_POCKET_FLOOR_Z = 5_800.0


def _annular_sector_solid(r_in: float, r_out: float, angle_deg: float, height: float, z0: float = 0.0) -> bd.Solid:
    """Create a clean annular sector centered symmetrically on +X (from -angle/2 to +angle/2)."""
    half = math.radians(angle_deg / 2.0)
    p1 = (r_in * math.cos(-half), r_in * math.sin(-half))
    p2 = (r_out * math.cos(-half), r_out * math.sin(-half))
    p3 = (r_out * math.cos(half), r_out * math.sin(half))
    p4 = (r_in * math.cos(half), r_in * math.sin(half))
    pm_out = (r_out, 0.0)
    pm_in = (r_in, 0.0)
    with bd.BuildSketch(bd.Plane.XY.offset(z0)) as sk:
        with bd.BuildLine():
            bd.Line(p1, p2)
            bd.ThreePointArc(p2, pm_out, p3)
            bd.Line(p3, p4)
            bd.ThreePointArc(p4, pm_in, p1)
        bd.make_face()
    return bd.extrude(sk.sketch.face(), amount=height)


def _build_hts_cassette_parts(open_lid: bool = False) -> bd.Compound:
    """Build 1 of 16 modular 25 K REBCO HTS superconducting cryostat wedge cassettes.

    Centered on +X at Z = HTS_CASSETTE_Z_BOT..HTS_CASSETTE_Z_BOT + HTS_CASSETTE_HEIGHT.
    """
    r_in = HTS_INNER_R + 15.0
    r_out = HTS_OUTER_R - 15.0
    sector_deg = 20.4  # 22.5 deg pitch minus 2.1 deg service/expansion clearance
    z0 = HTS_CASSETTE_Z_BOT
    h = HTS_CASSETTE_HEIGHT

    ss_mat = metals.stainless()
    ss_mat.pbr = ss_mat.pbr.override(roughness=0.35, metalness=0.85)
    cu_mat = metals.copper()
    cu_mat.pbr = cu_mat.pbr.override(roughness=0.22, metalness=0.95)
    al_mat = metals.aluminum()
    al_mat.pbr = al_mat.pbr.override(roughness=0.30, metalness=0.88)
    g10_mat = plastics.fr4()

    children = []

    # Outer vacuum vessel shell: bottom tray + side walls (open top if open_lid, else sealed with flanged lid)
    outer_solid = _annular_sector_solid(r_in, r_out, sector_deg, h - 110.0, z0=z0)
    cavity = _annular_sector_solid(r_in + 140.0, r_out - 140.0, sector_deg - 3.2, h - 250.0, z0=z0 + 140.0)
    vessel = outer_solid - cavity
    vessel.label = "cryostat_vacuum_vessel"
    vessel.material = ss_mat
    vessel.color = "#8c96a3"
    children.append(vessel)

    if not open_lid:
        lid = _annular_sector_solid(r_in - 20.0, r_out + 20.0, sector_deg + 0.3, 105.0, z0=z0 + h - 105.0)
        lid.label = "cryostat_top_flange"
        lid.material = ss_mat
        lid.color = "#a2acb8"
        children.append(lid)

    # 77 K Aluminum Thermal Radiation Shield Liner inside vacuum cavity
    shield_outer = _annular_sector_solid(r_in + 185.0, r_out - 185.0, sector_deg - 4.4, h - 380.0, z0=z0 + 185.0)
    shield_inner = _annular_sector_solid(r_in + 245.0, r_out - 245.0, sector_deg - 5.8, h - 440.0, z0=z0 + 245.0)
    shield = shield_outer - shield_inner
    shield.label = "thermal_shield_77k"
    shield.material = al_mat
    shield.color = "#b8c7d9"
    children.append(shield)

    # Twin Stacked REBCO 2G HTS Double-Pancake Superconducting Racetrack Coils (25 K cold mass)
    coil_r_in = r_in + 310.0
    coil_r_out = r_out - 310.0
    coil_ang = sector_deg - 7.4
    for idx, z_coil in enumerate((z0 + 310.0, z0 + 820.0)):
        coil_o = _annular_sector_solid(coil_r_in, coil_r_out, coil_ang, 410.0, z0=z_coil)
        coil_bore = _annular_sector_solid(coil_r_in + 460.0, coil_r_out - 460.0, coil_ang - 6.0, 410.0, z0=z_coil)
        coil = coil_o - coil_bore
        coil.label = f"rebco_hts_pancake_{idx + 1}"
        coil.material = cu_mat
        coil.color = "#d68a2c"  # Gleaming copper-stabilized REBCO tape stack
        children.append(coil)

    # Two G10 cryogenic low-conductivity floor support blocks (Z = HTS_POCKET_FLOOR_Z..HTS_CASSETTE_Z_BOT)
    ped_h = z0 - HTS_POCKET_FLOOR_Z
    for idx, r_ped in enumerate((r_in + 500.0, r_out - 500.0)):
        ped = bd.Pos(r_ped, 0.0, HTS_POCKET_FLOOR_Z) * bd.Box(
            420.0, 900.0, ped_h - 4.0,
            align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
        )
        ped.label = f"g10_cryo_support_{idx + 1}"
        ped.material = g10_mat
        ped.color = "#4b7a5e"
        children.append(ped)

    # Radial 25 K GHe cryo-feed & binary HTS current-lead transfer pipe exiting outer radius
    feed_len = 280.0
    feed = bd.Pos(r_out + feed_len / 2.0 + 4.0, 0.0, z0 + h * 0.45) * bd.Rot(0, 90, 0) * bd.Cylinder(
        radius=130.0, height=feed_len
    )
    feed.label = "cryo_bus_transfer_port"
    feed.material = ss_mat
    feed.color = "#6e7a88"
    children.append(feed)

    return bd.Compound(children=children, label="hts_cryostat_cassette")


@model
def hts_cryostat_cassette():
    """Standalone detailed 25 K REBCO HTS superconducting cryostat cassette (open-lid inspection view)."""
    return _build_hts_cassette_parts(open_lid=True)


@model
def lim_stator_pylon():
    """Single 13.8 m Vertical LIM/LSM Arrestor & 5-DOF Magnetic Stabilizer Pylon.

    Built in local frame where:
    - Z = 0 is the pad deck surface (placed at Z = PAD_DECK_ELEVATION in assembly)
    - Stator active face lies at X = 0 facing -X (toward rocket centerline)
    - Structural A-frame buttress extends along +X (radially outward from rocket)
    """
    steel_dark = materials.powder_coat("RAL7016", finish="satin")
    steel_light = materials.powder_coat("RAL7035", finish="satin")
    cu_mat = metals.copper()
    cu_mat.pbr = cu_mat.pbr.override(roughness=0.25, metalness=0.92)
    cer_mat = resins.ceramic()
    orange_mat = materials.powder_coat("#d96b27", finish="satin")

    w = PYLON_STATOR_WIDTH
    d = PYLON_STATOR_DEPTH
    h_act = PYLON_ACTIVE_HEIGHT
    children = []

    # 1. Welded Structural Steel A-Frame Gantry (Spine + Sled + Twin Rear Buttresses + Tie Beams)
    spine = bd.Pos(120.0, 0.0, 500.0) * bd.Box(
        d - 120.0, w, h_act - 500.0,
        align=(bd.Align.MIN, bd.Align.CENTER, bd.Align.MIN),
    )
    sled = bd.Pos(100.0, 0.0, 220.0) * bd.Box(
        3_900.0, w + 160.0, 280.0,
        align=(bd.Align.MIN, bd.Align.CENTER, bd.Align.MIN),
    )
    buttress_h = h_act - 1_400.0
    buttress_dx = 2_400.0
    brace_len = math.hypot(buttress_h, buttress_dx)
    brace_angle = math.degrees(math.atan2(buttress_dx, buttress_h))
    mid_x = 0.5 * (d + 150.0 + 3_750.0)
    mid_z = 0.5 * (500.0 + h_act - 900.0)
    strut_l = (
        bd.Pos(mid_x, -w * 0.34, mid_z)
        * bd.Rot(0.0, -brace_angle, 0.0)
        * bd.Box(420.0, 340.0, brace_len - 200.0)
    )
    strut_r = (
        bd.Pos(mid_x, w * 0.34, mid_z)
        * bd.Rot(0.0, -brace_angle, 0.0)
        * bd.Box(420.0, 340.0, brace_len - 200.0)
    )
    tie_1 = bd.Pos(d - 40.0, 0.0, 4_500.0) * bd.Box(
        1_980.0, w * 0.78, 360.0,
        align=(bd.Align.MIN, bd.Align.CENTER, bd.Align.CENTER),
    )
    tie_2 = bd.Pos(d - 40.0, 0.0, 8_200.0) * bd.Box(
        1_220.0, w * 0.78, 360.0,
        align=(bd.Align.MIN, bd.Align.CENTER, bd.Align.CENTER),
    )
    a_frame = spine + [sled, strut_l, strut_r, tie_1, tie_2]
    a_frame.label = "stator_a_frame_weldment"
    a_frame.material = steel_dark
    a_frame.color = "#2f3640"
    children.append(a_frame)

    # 2. Five Vertically Stacked 3-Phase Liquid-Cooled Copper LIM/LSM Stator Cassettes
    n_cassettes = 5
    cass_h = (h_act - 900.0) / n_cassettes - 140.0
    for i in range(n_cassettes):
        zc = 700.0 + i * ((h_act - 900.0) / n_cassettes)
        # Copper 3-phase winding block proud on the front face (X = 55..116, 4 mm clear of spine)
        coil = bd.Pos(55.0, 0.0, zc) * bd.Box(
            61.0, w - 160.0, cass_h,
            align=(bd.Align.MIN, bd.Align.CENTER, bd.Align.MIN),
        )
        coil.label = f"lim_copper_winding_{i + 1}"
        coil.material = cu_mat
        coil.color = "#c9742e"
        children.append(coil)

        # RF-transparent SiC ceramic blast-shield face plate (X = 0..51, 4 mm clear of winding)
        face = bd.Pos(0.0, 0.0, zc + 30.0) * bd.Box(
            51.0, w - 220.0, cass_h - 60.0,
            align=(bd.Align.MIN, bd.Align.CENTER, bd.Align.MIN),
        )
        face.label = f"stator_ceramic_shield_{i + 1}"
        face.material = cer_mat
        face.color = "#d9d4c7"
        children.append(face)

    # 3. Top 6-DOF mmWave Radar / Solid-State LiDAR Tracking Pod & Warning Cap (Z = h_act..h_act+1300)
    cap = bd.Pos(80.0, 0.0, h_act + 6.0) * bd.Box(
        d + 250.0, w + 80.0, 620.0,
        align=(bd.Align.MIN, bd.Align.CENTER, bd.Align.MIN),
    )
    cap.label = "sensor_head_housing"
    cap.material = steel_light
    cap.color = "#d5dbe0"
    children.append(cap)

    sensor_bar = bd.Pos(-60.0, 0.0, h_act + 140.0) * bd.Box(
        136.0, 1_100.0, 340.0,
        align=(bd.Align.MIN, bd.Align.CENTER, bd.Align.MIN),
    )
    sensor_bar.label = "lidar_mmwave_array"
    sensor_bar.material = orange_mat
    sensor_bar.color = "#d96b27"
    children.append(sensor_bar)

    # 4. Dual High-Power Armored Busbar Conduit Risers up the Rear Spine (clear of ties along Y=+-240)
    for side, y_off in (("pos", -240.0), ("neg", 240.0)):
        bus = bd.Pos(d + 2_200.0, y_off, 520.0) * bd.Cylinder(
            radius=110.0, height=3_700.0,
            align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
        )
        bus.label = f"power_bus_riser_{side}"
        bus.material = orange_mat
        bus.color = "#d4752a"
        children.append(bus)

    return bd.Compound(children=children, label="lim_stator_pylon")


@model
def pulsed_power_vault():
    """Single Radial 25 MW / 200 MJ Pulsed-Power Conditioning Vault (1 of 8 around pad ring).

    Local frame: centered in X/Y, base at Z = 0, facing -X toward pad core.
    Houses 3x SiC NPC Variable-Frequency Inverter Cabinets + 4x Carbon-Fiber Compulsator/Ultracap
    Pulse Modules + Top Cooling Radiator Louvers + Rising DC Busway Bridge.
    """
    concrete_mat = resins.ceramic()
    concrete_mat.pbr = concrete_mat.pbr.override(roughness=0.88, metalness=0.02)
    steel_mat = materials.powder_coat("RAL7035", finish="satin")
    dark_mat = materials.powder_coat("RAL7016", finish="satin")
    orange_mat = materials.powder_coat("#d96b27", finish="satin")
    cu_mat = metals.copper()

    w = VAULT_WIDTH
    d = VAULT_DEPTH
    h = VAULT_HEIGHT
    children = []

    # Heavy concrete equipment plinth (Z = 0..450)
    plinth = bd.Box(d + 600.0, w + 600.0, 450.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    plinth.label = "vault_plinth"
    plinth.material = concrete_mat
    plinth.color = "#85898d"
    children.append(plinth)

    # Blast-hardened steel outer shelter shell (semi-recessed front bays show inverter & flywheel silhouettes)
    body = bd.Pos(0.0, 0.0, 455.0) * bd.Box(
        d, w, h - 850.0,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    body.label = "vault_enclosure"
    body.material = steel_mat
    body.color = "#cfd4da"
    children.append(body)

    # Roof liquid-cooling radiator louver bank (rejects SiC inverter & quench dump heat)
    roof = bd.Pos(0.0, 0.0, 455.0 + h - 845.0) * bd.Box(
        d - 400.0, w - 500.0, 720.0,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    roof.label = "radiator_louver_plenum"
    roof.material = dark_mat
    roof.color = "#373e47"
    children.append(roof)

    # 4x External Vertical Ultracapacitor / High-Speed Flywheel Pulse Cylinders along +X rear deck
    for i in range(4):
        yc = -w * 0.34 + i * (w * 0.68 / 3.0)
        cyl = bd.Pos(d / 2.0 + 780.0, yc, 455.0) * bd.Cylinder(
            radius=580.0, height=3_200.0,
            align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
        )
        cyl.label = f"flywheel_ultracap_module_{i + 1}"
        cyl.material = dark_mat
        cyl.color = "#28323e"
        children.append(cyl)

        cap = bd.Pos(d / 2.0 + 780.0, yc, 455.0 + 3_205.0) * bd.Cylinder(
            radius=520.0, height=220.0,
            align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
        )
        cap.label = f"pulse_module_cap_{i + 1}"
        cap.material = orange_mat
        cap.color = "#d96b27"
        children.append(cap)

    # Armored Copper/Orange High-Current Busway Duct exiting -X toward pad plinth wall (clean 15 mm clearance)
    busway = bd.Pos(-d / 2.0 - 800.0, 0.0, 2_400.0) * bd.Box(
        1_580.0, 1_100.0, 750.0,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.CENTER),
    )
    busway.label = "high_current_busway"
    busway.material = cu_mat
    busway.color = "#c2732d"
    children.append(busway)

    return bd.Compound(children=children, label="pulsed_power_vault")


def _build_foundation_plinth(cutaway: bool) -> bd.Solid:
    """Reinforced octagonal concrete plinth (42 m across flats, Z = 0..8.0 m) with flame bore,
    HTS annular cavity, and subterranean +/-Y twin exhaust flame trenches."""
    r_circum = (PAD_OCTAGON_FLAT_DIA / 2.0) / math.cos(math.pi / 8.0)
    with bd.BuildSketch(bd.Plane.XY) as sk:
        bd.RegularPolygon(radius=r_circum, side_count=8, rotation=22.5)
    plinth = bd.extrude(sk.sketch.face(), amount=PAD_DECK_ELEVATION)

    # Subtract central circular flame bore (R = 4,050 mm, full depth)
    bore = bd.Cylinder(
        FLAME_DUCT_RADIUS + FLAME_DUCT_LINER_THICK,
        PAD_DECK_ELEVATION + 200.0,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    # Subtract annular HTS cryostat + ceramic deck cavity (Z = 5,800..8,100 mm, R = 4,050..7,450 mm)
    hts_cavity = bd.Pos(0.0, 0.0, HTS_POCKET_FLOOR_Z) * bd.Cylinder(
        CERAMIC_DECK_OUTER_R,
        PAD_DECK_ELEVATION - HTS_POCKET_FLOOR_Z + 200.0,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    # Subtract twin subterranean Raptor 3 exhaust flame tunnel along +/-Y (Z = 0..5,200 mm)
    trench = bd.Pos(0.0, 0.0, -50.0) * bd.Box(
        FLAME_TRENCH_WIDTH,
        PAD_OCTAGON_FLAT_DIA + 4_000.0,
        TRENCH_ROOF_Z + 50.0,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )

    tools = [bore, hts_cavity, trench]
    if cutaway:
        # Remove entire front-right quadrant (+X, -Y) cleanly to Z = 0 to expose flame deflector & HTS coils
        cut_box = bd.Pos(0.0, -25_000.0, -50.0) * bd.Box(
            25_000.0, 25_000.0, PAD_DECK_ELEVATION + 550.0,
            align=(bd.Align.MIN, bd.Align.MIN, bd.Align.MIN),
        )
        tools.append(cut_box)

    result = plinth - tools
    result.label = "foundation_plinth"
    conc = resins.ceramic()
    conc.pbr = conc.pbr.override(roughness=0.90, metalness=0.02)
    result.material = conc
    result.color = "#8b9094"
    return result


def _build_flame_deflector(cutaway: bool) -> bd.Solid:
    """Double-curved refractory Raptor 3 twin flame deflector wedge splitting vertical plume to +/-Y."""
    half_y = 14_500.0
    apex_z = 3_950.0
    # Smooth double-concave curved wedge in YZ plane extruded along X
    with bd.BuildSketch(bd.Plane.YZ) as sk:
        with bd.BuildLine():
            bd.Line((-half_y, 0.0), (half_y, 0.0))
            bd.Spline([(half_y, 0.0), (8_000.0, 550.0), (3_200.0, 2_100.0), (350.0, apex_z)])
            bd.ThreePointArc((350.0, apex_z), (0.0, apex_z + 180.0), (-350.0, apex_z))
            bd.Spline([(-350.0, apex_z), (-3_200.0, 2_100.0), (-8_000.0, 550.0), (-half_y, 0.0)])
        bd.make_face()
    width_x = FLAME_TRENCH_WIDTH - 240.0
    wedge = bd.extrude(sk.sketch.face(), amount=width_x / 2.0, both=True)
    if cutaway:
        # Leave whole wedge visible in cutaway (it's a showcase feature!)
        pass
    wedge.label = "flame_deflector_wedge"
    mat = metals.mild_steel()
    mat.pbr = mat.pbr.override(roughness=0.58, metalness=0.65)
    wedge.material = mat
    wedge.color = "#434952"
    return wedge


def _build_flame_liner(cutaway: bool) -> bd.Solid:
    """Water-cooled steel & refractory central flame bore liner (Z = 5,200..7,990 mm)."""
    r_in = FLAME_DUCT_RADIUS
    r_out = FLAME_DUCT_RADIUS + FLAME_DUCT_LINER_THICK - 8.0
    h = PAD_DECK_ELEVATION - TRENCH_ROOF_Z - 10.0
    if cutaway:
        # 270-degree arc leaving +X/-Y (-90..0 deg) quadrant open
        liner = bd.Rot(0, 0, 135.0) * _annular_sector_solid(r_in, r_out, 270.0, h, z0=TRENCH_ROOF_Z)
    else:
        liner = bd.Pos(0, 0, TRENCH_ROOF_Z) * (
            bd.Cylinder(r_out, h, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
            - bd.Cylinder(r_in, h, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
        )
    liner.label = "flame_duct_liner"
    mat = metals.mild_steel()
    mat.pbr = mat.pbr.override(roughness=0.52, metalness=0.72)
    liner.material = mat
    liner.color = "#32373e"
    return liner


def _build_hold_down_cradle(engaged: bool = True) -> bd.Compound:
    """Single Retractable Zero-Shock Hold-Down Support Cradle (1 of 4 at 32.5/147.5/212.5/327.5 deg).

    Built in local frame on +X, Z = 0 is pad deck surface (placed at PAD_DECK_ELEVATION).
    When engaged, cradle seat pad stands at R = BASE_COLLAR_OUTER_R + 175 = 4,895 mm,
    top face at Z = 596 mm (4 mm clean mating clearance under vehicle cradled Z = 600 mm).
    """
    steel_mat = materials.powder_coat("RAL7016", finish="satin")
    orange_mat = materials.powder_coat("#d96b27", finish="satin")
    al_mat = metals.aluminum()

    children = []
    # Fixed deck pedestal anchored outside ceramic cap at R = CRADLE_PEDESTAL_R (8,900 mm)
    ped = bd.Pos(CRADLE_PEDESTAL_R, 0.0, 4.0) * bd.Box(
        1_800.0, 1_100.0, 1_250.0,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    ped.label = "cradle_pedestal"
    ped.material = steel_mat
    ped.color = "#39404a"
    children.append(ped)

    # Retractable cantilevered box arm extending radially inward to support vehicle load pad
    x_tip = CRADLE_ENGAGE_R + 300.0 if engaged else CRADLE_PEDESTAL_R - 1_500.0
    arm_len = (CRADLE_PEDESTAL_R - 920.0) - x_tip
    arm = bd.Pos(x_tip, 0.0, 140.0) * bd.Box(
        arm_len, 680.0, 340.0,
        align=(bd.Align.MIN, bd.Align.CENTER, bd.Align.MIN),
    )
    arm.label = "cradle_cantilever_arm"
    arm.material = orange_mat
    arm.color = "#d96b27"
    children.append(arm)

    # Elastomeric/Hydraulic Zero-Shock Load Seat Pad at tip (top at Z = 596 mm)
    seat = bd.Pos(x_tip + 220.0, 0.0, 484.0) * bd.Box(
        440.0, 740.0, 112.0,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    seat.label = "cradle_load_seat"
    seat.material = al_mat
    seat.color = "#c5ccd4"
    children.append(seat)

    return bd.Compound(children=children, label="hold_down_cradle")


def _build_cryoplant() -> bd.Compound:
    """Closed-Loop 25 K GHe/GM Cryoplant Building + Twin Horizontal LN2/GHe Storage Bullets."""
    steel_mat = materials.powder_coat("RAL7035", finish="satin")
    dark_mat = materials.powder_coat("RAL7016", finish="satin")
    white_mat = materials.powder_coat("RAL9016", finish="satin")
    conc_mat = resins.ceramic()
    conc_mat.pbr = conc_mat.pbr.override(roughness=0.88, metalness=0.02)

    cx, cy, _ = CRYOPLANT_POS
    children = []

    # Concrete equipment pad (Z = 0..350)
    pad = bd.Pos(cx - 4_000.0, cy, 0.0) * bd.Box(
        14_000.0, 22_000.0, 350.0,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    pad.label = "cryoplant_pad"
    pad.material = conc_mat
    pad.color = "#8c9196"
    children.append(pad)

    # Closed-Loop Cryocooler Compressor & Cold-Box Building (North half)
    bldg = bd.Pos(cx - 3_500.0, cy + 5_200.0, 355.0) * bd.Box(
        10_500.0, 9_200.0, 5_600.0,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    bldg.label = "cryocooler_building"
    bldg.material = steel_mat
    bldg.color = "#d5dae0"
    children.append(bldg)

    # Roof Heat-Rejection Condenser Units (3x)
    for i in range(3):
        hx = bd.Pos(cx - 6_500.0 + i * 3_000.0, cy + 5_200.0, 5_960.0) * bd.Box(
            2_200.0, 5_800.0, 1_100.0,
            align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
        )
        hx.label = f"cryo_chiller_unit_{i + 1}"
        hx.material = dark_mat
        hx.color = "#3b434d"
        children.append(hx)

    # Twin Horizontal Vacuum-Jacketed LN2 / GHe Cryo Buffer Bullets (South half)
    for idx, y_tank in enumerate((cy - 2_800.0, cy - 7_200.0)):
        # Cylindrical pressure vessel oriented along X with hemispherical end caps
        body_cyl = bd.Pos(cx - 4_000.0, y_tank, 2_250.0) * bd.Rot(0, 90, 0) * bd.Cylinder(
            radius=1_450.0, height=9_600.0
        )
        cap_l = bd.Pos(cx - 4_000.0 - 4_800.0, y_tank, 2_250.0) * bd.Sphere(radius=1_450.0)
        cap_r = bd.Pos(cx - 4_000.0 + 4_800.0, y_tank, 2_250.0) * bd.Sphere(radius=1_450.0)
        tank = body_cyl + cap_l + cap_r
        tank.label = f"cryo_bullet_tank_{idx + 1}"
        tank.material = white_mat
        tank.color = "#eef2f5"
        children.append(tank)

        # Two concrete saddles supporting each bullet
        for s_idx, x_sad in enumerate((-3_200.0, 3_200.0)):
            saddle = bd.Pos(cx - 4_000.0 + x_sad, y_tank, 355.0) * bd.Box(
                650.0, 2_400.0, 440.0,
                align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
            )
            saddle.label = f"tank_{idx + 1}_saddle_{s_idx + 1}"
            saddle.material = dark_mat
            saddle.color = "#545b63"
            children.append(saddle)

    # Elevated Vacuum-Jacketed Cryo Transfer Bridge running straight down 180 deg corridor (Y=0) to pad plinth
    bridge = bd.Pos(cx + 9_800.0, cy, 4_200.0) * bd.Rot(0, 90, 0) * bd.Cylinder(
        radius=360.0, height=15_200.0
    )
    bridge.label = "cryo_transfer_header"
    bridge.material = white_mat
    bridge.color = "#d6e2ec"
    children.append(bridge)

    return bd.Compound(children=children, label="cryoplant_facility")


def _build_arrestor_core_assembly(cutaway: bool = False, pylon_engaged: bool = True) -> bd.Compound:
    """Assemble the complete Electromagnetic Arrestor Core (full or 90-deg architectural cutaway)."""
    children = []

    # 1. Foundation Plinth, Flame Liner, and Twin Deflector Wedge
    children.append(_build_foundation_plinth(cutaway=cutaway))
    children.append(_build_flame_liner(cutaway=cutaway))
    children.append(_build_flame_deflector(cutaway=cutaway))

    # 2. 16x Modular 25 K REBCO HTS Superconducting Cryostat Wedge Cassettes
    cass_closed = _build_hts_cassette_parts(open_lid=False)
    cass_open = _build_hts_cassette_parts(open_lid=True)
    hts_parts = []
    for i in range(HTS_CASSETTE_COUNT):
        ang = i * (360.0 / HTS_CASSETTE_COUNT) + 11.25  # 11.25, 33.75, ..., 348.75 deg
        # In cutaway mode, expose open-lid coils in the front-right (-90..0 deg = 270..360 deg) quadrant!
        is_cut_quad = cutaway and (270.0 <= ang <= 360.0)
        proto = cass_open if is_cut_quad else cass_closed
        c = bd.Rot(0, 0, ang) * proto
        c.label = f"hts_cassette_{i + 1:02d}"
        hts_parts.append(c)
    children.append(bd.Compound(children=hts_parts, label="hts_superconducting_ring"))

    # 3. 16x RF-Transparent SiC-Ceramic Composite Thermal Deck Cap Tiles
    cer_mat = resins.ceramic()
    cer_mat.pbr = cer_mat.pbr.override(roughness=0.62, metalness=0.04)
    tile_proto = _annular_sector_solid(
        CERAMIC_DECK_INNER_R + 12.0,
        CERAMIC_DECK_OUTER_R - 12.0,
        21.4,
        CERAMIC_DECK_THICK - 8.0,
        z0=PAD_DECK_ELEVATION - CERAMIC_DECK_THICK + 4.0,
    )
    tile_proto.material = cer_mat
    tile_proto.color = "#ddd7c9"
    deck_tiles = []
    for i in range(HTS_CASSETTE_COUNT):
        ang = i * (360.0 / HTS_CASSETTE_COUNT) + 11.25
        if cutaway and (270.0 <= ang <= 360.0):
            continue  # Omit ceramic cap over front-right quadrant in cutaway to reveal REBCO coils
        tile = bd.Rot(0, 0, ang) * tile_proto
        tile.label = f"ceramic_deck_tile_{i + 1:02d}"
        deck_tiles.append(tile)
    children.append(bd.Compound(children=deck_tiles, label="ceramic_rf_deck_cap"))

    # 4. 8x Vertical LIM/LSM Arrestor & 5-DOF Magnetic Stabilizer Pylons + Deck Guide Rails
    pylon_proto = lim_stator_pylon().shape
    rail_mat = metals.mild_steel()
    rail_proto = bd.Box(
        6_600.0, 1_900.0, 212.0,
        align=(bd.Align.MIN, bd.Align.CENTER, bd.Align.MIN),
    )
    rail_proto.material = rail_mat
    rail_proto.color = "#5c646e"

    r_face = PYLON_STATOR_FACE_R_ENGAGED if pylon_engaged else PYLON_STATOR_FACE_R_STOWED
    pylon_parts = []
    for i, ang in enumerate(PYLON_ANGLES_DEG):
        if cutaway and (270.0 <= ang <= 360.0):
            continue  # Keep front-right cutaway unobstructed for clean visual inspection
        # Fixed deck guide rail bed (starts outside ceramic cap at R = 7,520 mm, extends radially out)
        # Wait: when pylon is engaged at R=4,850, its sled spans X = 4,950..8,850, so rail bed spans R = 4,900..11,500
        # Let's position twin side guide rails outside the ceramic cap (R = 7,500..11,600) AND front wear strips
        # flush on Z = PAD_DECK_ELEVATION + 4..216!
        rail = (
            bd.Rot(0, 0, ang)
            * bd.Pos(4_900.0, 0.0, PAD_DECK_ELEVATION + 4.0)
            * rail_proto
        )
        rail.label = f"pylon_rail_bed_{i + 1}"
        pylon_parts.append(rail)

        pylon = (
            bd.Rot(0, 0, ang)
            * bd.Pos(r_face, 0.0, PYLON_BASE_Z)
            * pylon_proto
        )
        pylon.label = f"lim_stator_pylon_{i + 1}"
        pylon_parts.append(pylon)
    children.append(bd.Compound(children=pylon_parts, label="lim_stator_array"))

    # 5. 4x Retractable Zero-Shock Hold-Down Support Cradles
    cradle_proto = _build_hold_down_cradle(engaged=pylon_engaged)
    cradles = []
    for i, ang in enumerate(CRADLE_ANGLES_DEG):
        if cutaway and (270.0 <= ang <= 360.0):
            continue
        cr = bd.Rot(0, 0, ang) * bd.Pos(0.0, 0.0, PAD_DECK_ELEVATION) * cradle_proto
        cr.label = f"hold_down_cradle_{i + 1}"
        cradles.append(cr)
    children.append(bd.Compound(children=cradles, label="hold_down_cradles"))

    # 6. 8x Radial 25 MW / 200 MJ Pulsed-Power Conditioning Vaults around Octagonal Perimeter
    # Plus radial high-current armored cable trays across the deck from plinth rim to each pylon rail
    vault_proto = pulsed_power_vault().shape
    cu_mat = metals.copper()
    tray_proto = bd.Box(
        8_200.0, 680.0, 200.0,
        align=(bd.Align.MIN, bd.Align.CENTER, bd.Align.MIN),
    )
    tray_proto.material = cu_mat
    tray_proto.color = "#c2732d"

    vaults = []
    # Plinth corner radius is 22,730 mm; at R = 27,200 mm, vault inner busway ends at 27,200 - 2,600 - 1,590 = 23,010 mm (cleanly clear!)
    r_vault = 27_200.0
    for i, ang in enumerate(PYLON_ANGLES_DEG):
        if cutaway and (270.0 <= ang <= 360.0):
            continue
        v = bd.Rot(0, 0, ang) * bd.Pos(r_vault, 0.0, 0.0) * vault_proto
        v.label = f"pulsed_power_vault_{i + 1}"
        vaults.append(v)

        tray = bd.Rot(0, 0, ang) * bd.Pos(11_550.0, 0.0, PAD_DECK_ELEVATION + 6.0) * tray_proto
        tray.label = f"deck_power_tray_{i + 1}"
        vaults.append(tray)
    children.append(bd.Compound(children=vaults, label="pulsed_power_ring"))

    # 7. Closed-Loop 25 K Cryoplant Facility (on -X flank, outside vaults)
    if not cutaway:
        children.append(_build_cryoplant())

    label = "arrestor_core_cutaway" if cutaway else "arrestor_core"
    return bd.Compound(children=children, label=label)


@model
def arrestor_core():
    """Complete Electromagnetic Arrestor Pad Core (200 MW pulsed power, 16x HTS cassettes, 8x LIM pylons)."""
    return _build_arrestor_core_assembly(cutaway=False, pylon_engaged=True)


@model
def arrestor_core_cutaway():
    """90-degree architectural cutaway exposing REBCO HTS pancake coils and twin Raptor flame deflector."""
    return _build_arrestor_core_assembly(cutaway=True, pylon_engaged=True)


if __name__ == "__main__":
    hts_cryostat_cassette()
    lim_stator_pylon()
    pulsed_power_vault()
    arrestor_core()
    arrestor_core_cutaway()
