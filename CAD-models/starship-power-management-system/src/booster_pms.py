"""Stage 1: SpaceX Super Heavy Booster Power Management System (71 m tall, 9 m diameter).

Subsystems modeled in cutaway architectural context (Z = 0 .. 71,000 mm):
1. Aft Thrust & ETVC Bay (Z = 0 .. 6,500 mm):
   - 33 Raptor 3 engines (13 inner/middle gimbaled ETVC pods + 20 outer boost engines)
   - Aft 800V ETVC power ring, 4x Modular 800V HV Battery Packs, 2x Smart SSPDUs,
     2x 800V->48V DC-DC Converters, Aft 800V & 48V Ring Busbars, and Port BQD Umbilical Panel.
2. Propellant Tank Structure & Armored Vertical Power Raceways (Z = 6,500 .. 62,000 mm):
   - Cutaway LOX & CH4 cryogenic tank shells + central CH4 downcomer.
   - Dual Redundant Armored Leeward Raceways (70 deg & 110 deg) carrying twin 800V HV trunks,
     48V avionics trunks, triple-redundant data trunks, and mid-body sensor junction boxes.
3. Forward PMDC, Avionics & Grid Fin Actuation Bay (Z = 62,000 .. 69,000 mm):
   - 4x Forward 800V HV Battery Packs, 2x Forward Smart SSPDUs, 2x 800V->48V DC-DC Converters,
     Triple-Modular-Redundant (TMR) Flight Computer / Starlink / FTS Rack, Ring Busbars.
   - 4x Articulated 800V Dual-Motor Planetary Grid Fin Drives + Titanium Lattice Grid Fins.
4. Hot-Staging Ring & Interstage Breakaway Umbilicals (Z = 69,000 .. 71,000 mm):
   - 360-deg vented titanium hot-stage truss ring, blast dome, and 2x Interstage Breakaway Umbilicals.
"""

import math
import build123d as bd
from bd_materials import metals, plastics
from cad import model
from cad.build123d import mechanism_state

import spec
from actuator_drives import etvc_raptor_pod, grid_fin_drive
from hv_battery_module import hv_battery_pack
from power_units import dcdc_converter, smart_pdu, tmr_avionics_rack
from structure_helpers import (
    build_vertical_raceway,
    busbar_standoffs,
    cutaway_cylinder,
    cutaway_dome,
    radial_place,
    ring_busbar,
)
from umbilical_qd import interstage_umbilical, quick_disconnect_panel


def _notch_for_raceways(deck: bd.Solid, z_bot: float, height: float) -> bd.Solid:
    """Cut clean rectangular pass-through slots at the twin vertical raceway stations."""
    cuts = []
    for ang in spec.RACEWAY_ANGLES_DEG:
        x, y = spec.polar_xy(spec.R_RACEWAY_CENTER + 15.0, ang)
        slot = (
            bd.Pos(x, y, z_bot - 5.0)
            * bd.Rot(0, 0, ang - 90.0)
            * bd.Box(540.0, 260.0, height + 10.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
        )
        cuts.append(slot)
    return deck - cuts


def _outer_boost_raptor() -> bd.Solid:
    """Compact fixed outer-ring Raptor 3 boost engine (Z = -2150..0, exit R = 530 mm)."""
    head = bd.Pos(0, 0, -820.0) * bd.Cylinder(290.0, 820.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    bell = bd.Pos(0, 0, -2150.0) * bd.Cone(530.0, 240.0, 1330.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    eng = head + bell
    eng.label = "raptor3_boost_engine"
    eng.material = metals.stainless()
    eng.color = spec.COLOR_ENGINE_BELL
    return eng


def build_booster_power_system(label: str = "booster_power_system") -> bd.Compound:
    """Assemble the complete Super Heavy Booster Power Management System (Z = 0..71,000 mm)."""
    # Reuse child document shapes (each built once, shared by placement)
    batt_shape = hv_battery_pack().shape
    pdu_shape = smart_pdu().shape
    dcdc_shape = dcdc_converter().shape
    tmr_shape = tmr_avionics_rack().shape
    qd_shape = quick_disconnect_panel().shape
    interstage_shape = interstage_umbilical().shape
    etvc_pod_shape = etvc_raptor_pod().shape
    gf_shape = grid_fin_drive().shape
    outer_raptor_shape = _outer_boost_raptor()

    # =========================================================================
    # 1. Outer 304L Stainless Cutaway Hull & Structural Ring Frames
    # =========================================================================
    hull = cutaway_cylinder(spec.R_HULL_IN, spec.R_OUTER, 0.0, spec.BOOSTER_HOTSTAGE_BOT_Z)
    # Cut circular through-hull ports for the two leeward grid fin drive shafts (35 deg & 145 deg)
    gf_axis_z = spec.BOOSTER_GRIDFIN_DECK_Z + spec.BOOSTER_GRIDFIN_DECK_T + 1150.0
    gf_ports = []
    for ang in (35.0, 145.0):
        x, y = spec.polar_xy(spec.R_OUTER - 120.0, ang)
        port = (
            bd.Pos(x, y, gf_axis_z)
            * bd.Rot(0, 0, ang)
            * bd.Rot(0, 90, 0)
            * bd.Cylinder(335.0, 300.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
        )
        gf_ports.append(port)
    hull = hull - gf_ports
    hull.label = "booster_hull_shell"
    hull.material = metals.stainless()
    hull.color = spec.COLOR_HULL_STEEL

    # Circumferential internal structural ring frames (R = 4340..4455, clear of raceways at R <= 4292)
    ring_zs = (
        900.0, 6450.0, 11000.0, 15500.0, 20000.0, 24500.0, 29000.0, 33500.0,
        38000.0, 42500.0, 47000.0, 51500.0, 56000.0, 60500.0, 68850.0,
    )
    rings = []
    for idx, rz in enumerate(ring_zs):
        r_frame = cutaway_cylinder(spec.R_RING_IN, spec.R_HULL_IN, rz, rz + spec.RING_HEIGHT)
        r_frame.label = f"booster_ring_frame_{idx + 1}"
        r_frame.material = metals.stainless()
        r_frame.color = spec.COLOR_RING_FRAME
        rings.append(r_frame)

    # =========================================================================
    # 2. Aft Thrust Puck, 33 Raptor 3 Engines & ETVC Power Ring (Z = 0..3,600)
    # =========================================================================
    thrust_puck = bd.Pos(0, 0, spec.BOOSTER_THRUST_PUCK_Z) * bd.Cylinder(
        spec.R_RING_IN, spec.BOOSTER_THRUST_PUCK_T, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    thrust_puck.label = "booster_thrust_puck"
    thrust_puck.material = metals.stainless()
    thrust_puck.color = spec.COLOR_RING_FRAME

    engines = []
    # 3 inner gimbaled Raptor 3 ETVC pods
    for idx, ang in enumerate((90.0, 210.0, 330.0)):
        x, y = spec.polar_xy(760.0, ang)
        pod = bd.Pos(x, y, spec.BOOSTER_THRUST_PUCK_Z) * bd.Rot(0, 0, ang) * etvc_pod_shape
        pod.label = f"raptor_inner_etvc_{idx + 1}"
        engines.append(pod)
    # 10 middle gimbaled Raptor 3 ETVC pods
    for idx in range(10):
        ang = idx * 36.0
        x, y = spec.polar_xy(2280.0, ang)
        pod = bd.Pos(x, y, spec.BOOSTER_THRUST_PUCK_Z) * bd.Rot(0, 0, ang) * etvc_pod_shape
        pod.label = f"raptor_mid_etvc_{idx + 1}"
        engines.append(pod)
    # 20 outer fixed boost Raptor 3 engines
    for idx in range(20):
        ang = 9.0 + idx * 18.0
        x, y = spec.polar_xy(3720.0, ang)
        eng = bd.Pos(x, y, spec.BOOSTER_THRUST_PUCK_Z) * outer_raptor_shape
        eng.label = f"raptor_outer_boost_{idx + 1}"
        engines.append(eng)

    # ETVC 800V High-Voltage Distribution Ring mounted cleanly above Thrust Puck (Z = 2560..2680)
    etvc_hv_ring = ring_busbar(2280.0, 2680.0, 120.0, 100.0, 0.0, 360.0)
    etvc_hv_ring.label = "booster_etvc_hv_ring"
    etvc_hv_ring.material = plastics.peek()
    etvc_hv_ring.color = spec.COLOR_HV_ORANGE

    # Support insulators connecting ETVC HV ring down to thrust puck top (Z = 2460..2630)
    etvc_posts = []
    for idx in range(8):
        ang = idx * 45.0
        x, y = spec.polar_xy(2280.0, ang)
        post = bd.Pos(x, y, spec.BOOSTER_THRUST_PUCK_Z + spec.BOOSTER_THRUST_PUCK_T) * bd.Cylinder(
            42.0, 170.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
        )
        post.label = f"etvc_ring_standoff_{idx + 1}"
        post.material = metals.aluminum()
        post.color = spec.COLOR_HEATSINK_ALU
        etvc_posts.append(post)

    # =========================================================================
    # 3. Booster Aft Power & Battery Bay (Z = 3,600 .. 5,800 mm)
    # =========================================================================
    aft_deck_top = spec.BOOSTER_AFT_DECK_Z + spec.BOOSTER_AFT_DECK_T
    aft_deck = cutaway_cylinder(2150.0, spec.R_HULL_IN, spec.BOOSTER_AFT_DECK_Z, aft_deck_top)
    aft_deck.label = "booster_aft_power_deck"
    aft_deck.material = metals.stainless()
    aft_deck.color = spec.COLOR_RING_FRAME

    # Side upper mezzanine shelves for 2x 800V->48V DC-DC Converters (flush to inner hull R_HULL_IN)
    aft_shelf_stbd = cutaway_cylinder(2850.0, spec.R_HULL_IN, 5050.0, spec.BOOSTER_AFT_UPPER_SHELF_Z, 2.0, 30.0)
    aft_shelf_port = cutaway_cylinder(2850.0, spec.R_HULL_IN, 5050.0, spec.BOOSTER_AFT_UPPER_SHELF_Z, 148.0, 30.0)
    aft_shelf_stbd.label = "booster_aft_dcdc_shelf_stbd"
    aft_shelf_port.label = "booster_aft_dcdc_shelf_port"
    for sh in (aft_shelf_stbd, aft_shelf_port):
        sh.material = metals.stainless()
        sh.color = spec.COLOR_RING_FRAME

    aft_units = []
    # 4x Modular 800V HV Smart Battery Packs along leeward arc
    for idx, ang in enumerate((48.0, 76.0, 104.0, 132.0)):
        b = radial_place(batt_shape, 3480.0, ang, aft_deck_top)
        b.label = f"booster_aft_battery_{idx + 1}"
        aft_units.append(b)

    # 2x Smart SSPDUs (Starboard & Port flanks)
    for tag, ang in (("stbd", 16.0), ("port", 164.0)):
        p = radial_place(pdu_shape, 3450.0, ang, aft_deck_top)
        p.label = f"booster_aft_pdu_{tag}"
        aft_units.append(p)

        dc = radial_place(dcdc_shape, 3480.0, ang, spec.BOOSTER_AFT_UPPER_SHELF_Z)
        dc.label = f"booster_aft_dcdc_{tag}"
        aft_units.append(dc)

    # Aft 800V HV Orange Ring Busbar & 48V Blue Ring Busbar (R = 2560 & 2380, clear of battery fronts R >= 2975)
    aft_hv_bus = ring_busbar(2560.0, aft_deck_top + 380.0, 80.0, 80.0, 10.0, 160.0)
    aft_hv_bus.label = "booster_aft_800v_ring_bus"
    aft_hv_bus.material = plastics.peek()
    aft_hv_bus.color = spec.COLOR_HV_ORANGE
    aft_hv_posts = busbar_standoffs(
        "booster_aft_hv_bus_posts", 2560.0, aft_deck_top, aft_deck_top + 340.0, (20.0, 65.0, 115.0, 160.0)
    )

    aft_lv_bus = ring_busbar(2380.0, aft_deck_top + 200.0, 64.0, 64.0, 10.0, 160.0)
    aft_lv_bus.label = "booster_aft_48v_ring_bus"
    aft_lv_bus.material = metals.aluminum()
    aft_lv_bus.color = spec.COLOR_LV_BLUE
    aft_lv_posts = busbar_standoffs(
        "booster_aft_lv_bus_posts", 2380.0, aft_deck_top, aft_deck_top + 168.0, (35.0, 90.0, 145.0), post_r=22.0
    )

    # Two vertical 800V feeder risers dropping from Aft HV Ring Bus down to ETVC HV Ring (angles 28 & 152)
    aft_etvc_risers = []
    for idx, ang in enumerate((28.0, 152.0)):
        x, y = spec.polar_xy(2320.0, ang)
        riser = bd.Pos(x, y, 2730.0) * bd.Cylinder(
            42.0, 870.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
        )
        riser.label = f"booster_etvc_hv_feeder_{idx + 1}"
        riser.material = plastics.peek()
        riser.color = spec.COLOR_HV_ORANGE
        aft_etvc_risers.append(riser)

    # Port-side Booster Quick Disconnect (BQD) Ground Shore-Power & Telemetry Umbilical Panel
    # Mounted tangent-flush at R = R_OUTER (4500 mm), angle = 175 deg, Z = 4500 mm
    bx, by = spec.polar_xy(spec.R_OUTER, 175.0)
    bqd = bd.Pos(bx, by, 4500.0) * bd.Rot(0, 0, 175.0 - 90.0) * qd_shape
    bqd.label = "booster_quick_disconnect_bqd"

    # =========================================================================
    # 4. Propellant Tanks (Cutaway Context) & Twin Vertical Armored Raceways
    # =========================================================================
    lox_wall = cutaway_cylinder(spec.R_TANK_IN, spec.R_TANK_OUT, 7600.0, 34400.0)
    lox_aft_dome = cutaway_dome(spec.R_TANK_OUT, spec.TANK_THICKNESS, 7600.0, 1400.0, dome_up=False, r_hole=510.0)
    lox_common_dome = cutaway_dome(spec.R_TANK_OUT, spec.TANK_THICKNESS, 34400.0, 1400.0, dome_up=True, r_hole=510.0)
    lox_tank = lox_wall + lox_aft_dome + lox_common_dome
    lox_tank.label = "booster_lox_tank_cutaway"
    lox_mat = metals.aluminum()
    lox_mat.pbr = lox_mat.pbr.override(opacity=0.36, roughness=0.45)
    lox_tank.material = lox_mat
    lox_tank.color = spec.COLOR_LOX_TANK

    ch4_wall = cutaway_cylinder(spec.R_TANK_IN, spec.R_TANK_OUT, 36000.0, 60200.0)
    ch4_fwd_dome = cutaway_dome(spec.R_TANK_OUT, spec.TANK_THICKNESS, 60200.0, 1400.0, dome_up=True, r_hole=180.0)
    ch4_tank = ch4_wall + ch4_fwd_dome
    ch4_tank.label = "booster_ch4_tank_cutaway"
    ch4_mat = metals.aluminum()
    ch4_mat.pbr = ch4_mat.pbr.override(opacity=0.36, roughness=0.45)
    ch4_tank.material = ch4_mat
    ch4_tank.color = spec.COLOR_CH4_TANK

    # Central CH4 Transfer Downcomer Pipe (R = 450 mm, clears dome holes R = 510 mm by 60 mm)
    downcomer = bd.Pos(0.0, 0.0, spec.BOOSTER_THRUST_PUCK_Z + spec.BOOSTER_THRUST_PUCK_T) * bd.Cylinder(
        450.0, 33000.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    downcomer.label = "booster_ch4_downcomer"
    downcomer.material = metals.stainless()
    downcomer.color = spec.COLOR_RING_FRAME

    # Twin Armored Vertical Power & Data Raceways (Z = 3,760 .. 69,000 mm)
    raceways = []
    for tag, ang in (("stbd", spec.RACEWAY_ANGLES_DEG[0]), ("port", spec.RACEWAY_ANGLES_DEG[1])):
        rw = build_vertical_raceway(
            label=f"booster_raceway_{tag}",
            angle_deg=ang,
            r_center=spec.R_RACEWAY_CENTER,
            z_bot=aft_deck_top,
            z_top=spec.BOOSTER_HOTSTAGE_BOT_Z,
            z_junctions=(18000.0, 35500.0, 50000.0),
        )
        raceways.append(rw)

    # =========================================================================
    # 5. Booster Forward PMDC, Battery Array, TMR Avionics & Grid Fin Bay (Z = 62,000..69,000)
    # =========================================================================
    fwd_deck_top = spec.BOOSTER_FWD_DECK_Z + spec.BOOSTER_FWD_DECK_T
    fwd_deck = _notch_for_raceways(
        cutaway_cylinder(1750.0, spec.R_HULL_IN, spec.BOOSTER_FWD_DECK_Z, fwd_deck_top),
        spec.BOOSTER_FWD_DECK_Z,
        spec.BOOSTER_FWD_DECK_T,
    )
    fwd_deck.label = "booster_fwd_power_deck"
    fwd_deck.material = metals.stainless()
    fwd_deck.color = spec.COLOR_RING_FRAME

    # Side shelves for Forward 800V->48V DC-DC Converters (flush to inner hull R_HULL_IN)
    fwd_shelf_stbd = cutaway_cylinder(2850.0, spec.R_HULL_IN, 63800.0, spec.BOOSTER_FWD_UPPER_SHELF_Z, 2.0, 30.0)
    fwd_shelf_port = cutaway_cylinder(2850.0, spec.R_HULL_IN, 63800.0, spec.BOOSTER_FWD_UPPER_SHELF_Z, 148.0, 30.0)
    fwd_shelf_stbd.label = "booster_fwd_dcdc_shelf_stbd"
    fwd_shelf_port.label = "booster_fwd_dcdc_shelf_port"
    for sh in (fwd_shelf_stbd, fwd_shelf_port):
        sh.material = metals.stainless()
        sh.color = spec.COLOR_RING_FRAME

    fwd_units = []
    # 4x Forward 800V Smart Battery Packs (powering Grid Fin drives & forward avionics)
    for idx, ang in enumerate((48.0, 76.0, 104.0, 132.0)):
        b = radial_place(batt_shape, 3480.0, ang, fwd_deck_top)
        b.label = f"booster_fwd_battery_{idx + 1}"
        fwd_units.append(b)

    # 2x Forward Smart SSPDUs + 2x Forward 800V->48V DC-DC Converters
    for tag, ang in (("stbd", 16.0), ("port", 164.0)):
        p = radial_place(pdu_shape, 3450.0, ang, fwd_deck_top)
        p.label = f"booster_fwd_pdu_{tag}"
        fwd_units.append(p)

        dc = radial_place(dcdc_shape, 3480.0, ang, spec.BOOSTER_FWD_UPPER_SHELF_Z)
        dc.label = f"booster_fwd_dcdc_{tag}"
        fwd_units.append(dc)

    # Center-Leeward Triple-Modular-Redundant (TMR) Flight Computer / Starlink / FTS Rack
    tmr = radial_place(tmr_shape, 2320.0, 90.0, fwd_deck_top)
    tmr.label = "booster_tmr_avionics_rack"
    fwd_units.append(tmr)

    # Forward 800V Orange & 48V Blue Ring Busbars (R = 2820 & 2660? Keep LV at R=2820 stacked beneath HV with standoffs)
    fwd_hv_bus = ring_busbar(2820.0, fwd_deck_top + 420.0, 80.0, 80.0, 10.0, 160.0)
    fwd_hv_bus.label = "booster_fwd_800v_ring_bus"
    fwd_hv_bus.material = plastics.peek()
    fwd_hv_bus.color = spec.COLOR_HV_ORANGE

    fwd_lv_bus = ring_busbar(2820.0, fwd_deck_top + 220.0, 64.0, 64.0, 10.0, 160.0)
    fwd_lv_bus.label = "booster_fwd_48v_ring_bus"
    fwd_lv_bus.material = metals.aluminum()
    fwd_lv_bus.color = spec.COLOR_LV_BLUE
    # Standoffs from deck -> LV bus bottom (188) and LV bus top (252) -> HV bus bottom (380)
    fwd_bus_posts_lo = busbar_standoffs(
        "booster_fwd_bus_posts_lo", 2820.0, fwd_deck_top, fwd_deck_top + 188.0, (20.0, 65.0, 115.0, 160.0), post_r=24.0
    )
    fwd_bus_posts_hi = busbar_standoffs(
        "booster_fwd_bus_posts_hi", 2820.0, fwd_deck_top + 252.0, fwd_deck_top + 380.0, (20.0, 65.0, 115.0, 160.0), post_r=24.0
    )

    # Grid Fin Annular Structural Deck (full 360 deg open ring flush to inner hull R_HULL_IN)
    gf_deck_top = spec.BOOSTER_GRIDFIN_DECK_Z + spec.BOOSTER_GRIDFIN_DECK_T
    gf_deck = _notch_for_raceways(
        cutaway_cylinder(2600.0, spec.R_HULL_IN, spec.BOOSTER_GRIDFIN_DECK_Z, gf_deck_top, 0.0, 360.0),
        spec.BOOSTER_GRIDFIN_DECK_Z,
        spec.BOOSTER_GRIDFIN_DECK_T,
    )
    gf_deck.label = "booster_gridfin_deck"
    gf_deck.material = metals.stainless()
    gf_deck.color = spec.COLOR_RING_FRAME

    # Grid Fin 800V Ring Power Bus (R = 2840 mm, supported cleanly on 4 insulated deck stanchions)
    gf_hv_ring = ring_busbar(2840.0, gf_deck_top + 1680.0, 84.0, 84.0, 0.0, 360.0)
    gf_hv_ring.label = "booster_gridfin_800v_ring"
    gf_hv_ring.material = plastics.peek()
    gf_hv_ring.color = spec.COLOR_HV_ORANGE
    gf_hv_posts = busbar_standoffs(
        "booster_gridfin_ring_posts", 2840.0, gf_deck_top, gf_deck_top + 1638.0, (0.0, 90.0, 180.0, 270.0), post_r=36.0
    )

    # 4x Articulated 800V Grid Fin Electromechanical Drives
    grid_fins = []
    for idx, ang in enumerate(spec.GRIDFIN_ANGLES_DEG):
        gf = bd.Rot(0, 0, ang) * bd.Pos(spec.R_OUTER, 0.0, gf_deck_top) * gf_shape
        gf.label = f"booster_gridfin_{idx + 1}"
        grid_fins.append(gf)

    # =========================================================================
    # 6. Hot-Staging Ring & Interstage Breakaway Electrical Umbilicals (Z = 69,000..71,000)
    # =========================================================================
    hs_bot = cutaway_cylinder(4280.0, spec.R_OUTER, spec.BOOSTER_HOTSTAGE_BOT_Z, 69240.0, 0.0, 360.0)
    hs_top = cutaway_cylinder(4220.0, spec.R_OUTER, 70760.0, spec.BOOSTER_HOTSTAGE_TOP_Z, 0.0, 360.0)
    hs_ring = hs_bot + hs_top
    for i in range(24):
        ang = i * 15.0
        x, y = spec.polar_xy(4395.0, ang)
        col = (
            bd.Pos(x, y, 69240.0)
            * bd.Rot(0, 0, ang)
            * bd.Box(200.0, 220.0, 1520.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
        )
        hs_ring = hs_ring + col
    hs_ring.label = "booster_hot_stage_ring"
    hs_ring.material = metals.titanium()
    hs_ring.color = spec.COLOR_TITANIUM

    # Titanium Hot-Stage Blast Deflector Dome (cutaway open on front so interior stays visible)
    hs_dome = cutaway_dome(4260.0, 50.0, 69240.0, 1150.0, dome_up=True, r_hole=200.0)
    hs_dome.label = "booster_hot_stage_blast_dome"
    hs_dome.material = metals.titanium()
    hs_dome.color = spec.COLOR_TITANIUM

    # 2x Interstage Breakaway Electrical Umbilicals bridging Booster Raceways -> Ship Aft Interface
    interstage_units = []
    for tag, ang in (("stbd", spec.RACEWAY_ANGLES_DEG[0]), ("port", spec.RACEWAY_ANGLES_DEG[1])):
        umb = radial_place(interstage_shape, 4040.0, ang, spec.BOOSTER_HOTSTAGE_TOP_Z - 440.0)
        umb.label = f"interstage_umbilical_{tag}"
        interstage_units.append(umb)

        # Cantilever shelf + vertical tie gusset meeting underside of hs_top (Z=70,760, R=4220..4265)
        # Strictly clear of hot-stage columns (R >= 4295) and umbilical body (R <= 4200)!
        x_b, y_b = spec.polar_xy(4075.0, ang)
        shelf = (
            bd.Pos(x_b, y_b, spec.BOOSTER_HOTSTAGE_TOP_Z - 520.0)
            * bd.Rot(0, 0, ang - 90.0)
            * bd.Box(560.0, 380.0, 80.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
        )
        x_t, y_t = spec.polar_xy(4242.0, ang)
        tie = (
            bd.Pos(x_t, y_t, spec.BOOSTER_HOTSTAGE_TOP_Z - 440.0)
            * bd.Rot(0, 0, ang - 90.0)
            * bd.Box(420.0, 44.0, 200.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
        )
        brk = shelf + tie
        brk.label = f"interstage_umbilical_bracket_{tag}"
        brk.material = metals.titanium()
        brk.color = spec.COLOR_TITANIUM
        interstage_units.append(brk)

    return bd.Compound(
        children=[
            hull,
            *rings,
            thrust_puck,
            *engines,
            etvc_hv_ring,
            *etvc_posts,
            aft_deck,
            aft_shelf_stbd,
            aft_shelf_port,
            *aft_units,
            aft_hv_bus,
            aft_hv_posts,
            aft_lv_bus,
            aft_lv_posts,
            *aft_etvc_risers,
            bqd,
            lox_tank,
            ch4_tank,
            downcomer,
            *raceways,
            fwd_deck,
            fwd_shelf_stbd,
            fwd_shelf_port,
            *fwd_units,
            fwd_hv_bus,
            fwd_lv_bus,
            fwd_bus_posts_lo,
            fwd_bus_posts_hi,
            gf_deck,
            gf_hv_ring,
            gf_hv_posts,
            *grid_fins,
            hs_ring,
            hs_dome,
            *interstage_units,
        ],
        label=label,
    )


@model
def booster_power_system():
    """Super Heavy Booster Power Management System (71 m cutaway assembly)."""
    return build_booster_power_system("booster_power_system")


if __name__ == "__main__":
    booster_power_system()
