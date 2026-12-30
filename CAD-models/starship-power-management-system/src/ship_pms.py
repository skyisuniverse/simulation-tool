"""Stage 2: SpaceX Starship Upper Stage (Ship) Power Management System (52 m tall, 9 m diameter).

Local coordinate frame: Z_ship = 0 (aft skirt rim) .. 52,000 mm (nosecone apex).

Subsystems modeled in cutaway architectural context:
1. Ship Aft Skirt, 6-Engine Bay & Aft Flap Power Zone (Z_ship = 0 .. 6,800 mm):
   - 3x Sea-Level Raptor 3 ETVC gimbal pods + 3x Raptor Vacuum (RVac) engines.
   - 2x Articulated 800V Dual-Motor Aft Flap Drives + Swept Stainless/TPS Aero Flaps (Port & Stbd).
   - 2x Aft 800V HV Buffer Battery Packs, 1x Aft Smart SSPDU, 1x Aft 800V->48V DC-DC Converter,
     Aft 800V & 48V Ring Busbars, Port-Leeward SQD ("SQUID") Umbilical Panel,
     and 2x Interstage Mating Umbilical Receptacle Plates at Z_ship = 0.
2. Ship Main Propellant Tanks & Leeward Dual Raceways (Z_ship = 6,800 .. 32,000 mm):
   - Cutaway Main LOX & CH4 tanks with common dome.
   - Twin Leeward Armored Power & Data Raceways (70 deg & 110 deg) with tank sensor junction boxes.
   - Windward black TPS ceramic heatshield accent strips along cutaway margins.
3. Ship Primary Payload Power & Avionics Deck (Z_ship = 32,400 .. 41,500 mm):
   - 6x Primary 800V HV Smart Battery Packs in a leeward horseshoe bank.
   - 2x Primary Smart SSPDUs, 2x Primary 800V->48V DC-DC Converters, TMR Flight Computer /
     Starlink / FTS Rack, Payload Power Interface & Orbital Solar MPPT Controller,
     and 2x Stowed Orbital Solar Array Wing Cassettes.
4. Nosecone Forward Flap Bay & Header Tank Power Node (Z_ship = 42,200 .. 52,000 mm):
   - Smooth tangent-ogive cutaway stainless nosecone shell.
   - 2x Articulated 800V Forward Flap Drives + Swept Nosecone Flaps (Port & Stbd).
   - 2x Forward HV Buffer Battery Packs, Forward Nosecone Smart SSPDU, Forward 800V Ring Bus.
   - Spherical Cryogenic LOX Header Tank + Cryo-Valve & Telemetry Power Node.
"""

import math
import build123d as bd
from bd_materials import metals, plastics
from cad import model

import spec
from actuator_drives import (
    aft_flap_drive,
    aft_flap_drive_port,
    etvc_raptor_pod,
    fwd_flap_drive,
    fwd_flap_drive_port,
)
from hv_battery_module import hv_battery_pack
from power_units import dcdc_converter, payload_mppt_unit, smart_pdu, tmr_avionics_rack
from structure_helpers import (
    build_vertical_raceway,
    busbar_standoffs,
    cutaway_cylinder,
    cutaway_dome,
    radial_place,
    ring_busbar,
)
from umbilical_qd import quick_disconnect_panel


def _notch_for_raceways(deck: bd.Solid, z_bot: float, height: float) -> bd.Solid:
    """Cut rectangular raceway pass-through slots at 70 deg & 110 deg."""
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


def _raptor_vacuum_engine() -> bd.Solid:
    """Raptor Vacuum (RVac) fixed engine with large radiatively-cooled vacuum nozzle (Z = -2450..0)."""
    head = bd.Pos(0, 0, -780.0) * bd.Cylinder(330.0, 780.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    bell = bd.Pos(0, 0, -2450.0) * bd.Cone(
        1040.0, 290.0, 1670.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    eng = head + bell
    eng.label = "raptor3_vacuum_engine"
    eng.material = metals.stainless()
    eng.color = spec.COLOR_ENGINE_BELL
    return eng


def _build_ogive_cutaway_shell(
    z_start: float = spec.SHIP_OGIVE_START_Z,
    z_end: float = spec.SHIP_HEIGHT,
    thickness: float = spec.HULL_THICKNESS,
    start_deg: float = spec.CUTAWAY_START_DEG,
    span_deg: float = spec.CUTAWAY_SPAN_DEG,
) -> bd.Solid:
    """Build a smooth revolved tangent-ogive cutaway shell (single smooth spline surface)."""
    n_pts = 18
    # Stop smoothly at r_tip = 260 mm (Z = 51,600) to avoid degenerate zero-radius tip slivers,
    # then cap cleanly with a rounded stainless nose cap dome!
    z_tip_join = z_end - 420.0
    outer_pts = []
    inner_pts = []
    for i in range(n_pts):
        frac = i / (n_pts - 1)
        z = z_start + frac * (z_tip_join - z_start)
        ro = max(spec.ogive_radius(z, 0.0), 220.0)
        ri = max(ro - thickness, 140.0)
        outer_pts.append((ro, 0.0, z))
        inner_pts.append((ri, 0.0, z))

    sp_out = bd.Spline(outer_pts)
    sp_in = bd.Spline(list(reversed(inner_pts)))
    cap_bot = bd.Line(inner_pts[0], outer_pts[0])
    cap_top = bd.Line(outer_pts[-1], inner_pts[-1])
    face = bd.Face(bd.Wire([cap_bot, sp_out, cap_top, sp_in]))
    ogive = bd.Rot(0, 0, start_deg) * bd.revolve(face, axis=bd.Axis.Z, revolution_arc=span_deg)

    # Rounded stainless nose cap dome closing the apex cleanly (Z = 51,580..52,000)
    r_join = outer_pts[-1][0]
    cap = cutaway_dome(r_join, thickness, z_tip_join, z_end - z_tip_join, start_deg, span_deg, dome_up=True, r_hole=40.0)
    return ogive + cap


def _build_stowed_solar_cassette(label: str) -> bd.Compound:
    """Build a vertically stowed orbital folding solar array wing cassette (5200 mm tall)."""
    # Structural aluminum deployment rail frame (local Z = 0..5200, X = 1100 wide, Y = 220 deep)
    frame_h = 5200.0
    rail_l = bd.Pos(-520.0, 0.0, 0.0) * bd.Box(70.0, 220.0, frame_h, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    rail_r = bd.Pos(520.0, 0.0, 0.0) * bd.Box(70.0, 220.0, frame_h, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    end_b = bd.Pos(0.0, 0.0, 0.0) * bd.Box(1110.0, 220.0, 90.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    end_t = bd.Pos(0.0, 0.0, frame_h - 90.0) * bd.Box(
        1110.0, 220.0, 90.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    frame = rail_l + rail_r + end_b + end_t
    frame.label = f"{label}_frame"
    frame.material = metals.aluminum()
    frame.color = spec.COLOR_HEATSINK_ALU

    # Folded multi-panel photovoltaic blanket stack (deep solar blue)
    panels = []
    for i in range(6):
        pz = 140.0 + i * 820.0
        p = bd.Pos(0.0, -10.0, pz) * bd.Box(
            940.0, 140.0, 760.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
        )
        p.label = f"{label}_pv_panel_{i + 1}"
        p.material = plastics.abs_()
        p.color = spec.COLOR_SOLAR_CELL
        panels.append(p)

    # Bottom HV DC solar output junction tap (Orange)
    tap = bd.Pos(0.0, -140.0, 120.0) * bd.Box(
        260.0, 80.0, 150.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    tap.label = f"{label}_hv_output_box"
    tap.material = plastics.peek()
    tap.color = spec.COLOR_HV_ORANGE

    return bd.Compound(children=[frame, *panels, tap], label=label)


def build_ship_power_system(label: str = "ship_power_system") -> bd.Compound:
    """Assemble the complete Starship Upper Stage Power Management System (Z_ship = 0..52,000 mm)."""
    batt_shape = hv_battery_pack().shape
    pdu_shape = smart_pdu().shape
    dcdc_shape = dcdc_converter().shape
    tmr_shape = tmr_avionics_rack().shape
    mppt_shape = payload_mppt_unit().shape
    qd_shape = quick_disconnect_panel().shape
    etvc_pod_shape = etvc_raptor_pod().shape
    rvac_shape = _raptor_vacuum_engine()
    aft_flap_stbd_shape = aft_flap_drive().shape
    aft_flap_port_shape = aft_flap_drive_port().shape
    fwd_flap_stbd_shape = fwd_flap_drive().shape
    fwd_flap_port_shape = fwd_flap_drive_port().shape

    # =========================================================================
    # 1. Outer 304L Stainless Cutaway Hull + Smooth Ogive Nosecone + TPS Trim
    # =========================================================================
    cyl_hull = cutaway_cylinder(spec.R_HULL_IN, spec.R_OUTER, 0.0, spec.SHIP_OGIVE_START_Z)
    ogive_hull = _build_ogive_cutaway_shell()
    hull = cyl_hull + ogive_hull

    # Cut clean clevis feedthrough slots at 0 deg (Stbd) & 180 deg (Port) for Aft & Forward Flaps
    aft_deck_top = spec.SHIP_AFT_DECK_Z + spec.SHIP_AFT_DECK_T
    fwd_deck_top = spec.SHIP_FWD_FLAP_DECK_Z + spec.SHIP_FWD_FLAP_DECK_T
    flap_cuts = [
        # Aft flap clevis slots (Z = 3,420..4,520)
        bd.Pos(spec.R_OUTER, 0.0, aft_deck_top + 100.0)
        * bd.Box(500.0, 340.0, 1060.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)),
        bd.Pos(-spec.R_OUTER, 0.0, aft_deck_top + 100.0)
        * bd.Box(500.0, 340.0, 1060.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)),
        # Forward flap clevis slots in tapered ogive (Z = 42,400..43,250)
        bd.Pos(3580.0, 0.0, fwd_deck_top + 40.0)
        * bd.Box(700.0, 300.0, 820.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)),
        bd.Pos(-3580.0, 0.0, fwd_deck_top + 40.0)
        * bd.Box(700.0, 300.0, 820.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)),
    ]
    hull = hull - flap_cuts
    hull.label = "ship_hull_shell"
    hull.material = metals.stainless()
    hull.color = spec.COLOR_HULL_STEEL

    # Windward Black TPS Heatshield Trim Strips flanking the cutaway edges (-15..-7 deg & 187..195 deg)
    tps_stbd = cutaway_cylinder(spec.R_OUTER, spec.R_OUTER + 32.0, 600.0, spec.SHIP_OGIVE_START_Z, -15.0, 8.0)
    tps_port = cutaway_cylinder(spec.R_OUTER, spec.R_OUTER + 32.0, 600.0, spec.SHIP_OGIVE_START_Z, 187.0, 8.0)
    # Trim TPS strip cleanly clear of Aft Flap hinge area (Z = 3,200..4,700 is at 0/180 deg, outside -15..-7 & 187..195!)
    tps_stbd.label = "ship_tps_edge_stbd"
    tps_port.label = "ship_tps_edge_port"
    for tp in (tps_stbd, tps_port):
        tp.material = plastics.phenolic()
        tp.color = spec.COLOR_TPS_TILE

    # Internal circumferential structural ring frames along cylinder
    ring_zs = (900.0, 6800.0, 11500.0, 16000.0, 20500.0, 25000.0, 29500.0, 34890.0)
    rings = []
    for idx, rz in enumerate(ring_zs):
        rf = cutaway_cylinder(spec.R_RING_IN, spec.R_HULL_IN, rz, rz + spec.RING_HEIGHT)
        rf.label = f"ship_ring_frame_{idx + 1}"
        rf.material = metals.stainless()
        rf.color = spec.COLOR_RING_FRAME
        rings.append(rf)

    # =========================================================================
    # 2. Ship Aft Skirt, 6-Engine Bay & Aft Flap Power Zone (Z_ship = 0..6,800)
    # =========================================================================
    thrust_puck = bd.Pos(0, 0, spec.SHIP_THRUST_PUCK_Z) * bd.Cylinder(
        spec.R_RING_IN, spec.SHIP_THRUST_PUCK_T, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    # Cut clean grommet feedthrough bores for the two interstage HV risers (R = 4170 at 70 & 110 deg)
    puck_bores = []
    for ang in spec.RACEWAY_ANGLES_DEG:
        rx, ry = spec.polar_xy(4170.0, ang)
        puck_bores.append(
            bd.Pos(rx, ry, spec.SHIP_THRUST_PUCK_Z - 10.0)
            * bd.Cylinder(58.0, spec.SHIP_THRUST_PUCK_T + 20.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
        )
    thrust_puck = thrust_puck - puck_bores
    thrust_puck.label = "ship_thrust_puck"
    thrust_puck.material = metals.stainless()
    thrust_puck.color = spec.COLOR_RING_FRAME

    engines = []
    # 3x Inner Sea-Level Gimbaled Raptor 3 ETVC Pods (R = 800 mm, Z_exit = +450 mm)
    for idx, ang in enumerate((90.0, 210.0, 330.0)):
        x, y = spec.polar_xy(800.0, ang)
        pod = bd.Pos(x, y, spec.SHIP_THRUST_PUCK_Z) * bd.Rot(0, 0, ang) * etvc_pod_shape
        pod.label = f"ship_raptor_sl_etvc_{idx + 1}"
        engines.append(pod)
    # 3x Outer Raptor Vacuum (RVac) Fixed Engines (R = 2550 mm, Z_exit = +150 mm)
    for idx, ang in enumerate((30.0, 150.0, 270.0)):
        x, y = spec.polar_xy(2550.0, ang)
        rvac = bd.Pos(x, y, spec.SHIP_THRUST_PUCK_Z) * rvac_shape
        rvac.label = f"ship_raptor_rvac_{idx + 1}"
        engines.append(rvac)

    # Ship Aft Power Deck (Z_ship = 3,200..3,360 mm, flush to inner hull R_HULL_IN)
    aft_deck = cutaway_cylinder(2150.0, spec.R_HULL_IN, spec.SHIP_AFT_DECK_Z, aft_deck_top)
    aft_deck.label = "ship_aft_power_deck"
    aft_deck.material = metals.stainless()
    aft_deck.color = spec.COLOR_RING_FRAME

    # 2x Articulated 800V Aft Flap Drives (Starboard +X, Port -X)
    aft_flap_s = bd.Pos(spec.R_OUTER, 0.0, aft_deck_top) * aft_flap_stbd_shape
    aft_flap_s.label = "ship_aft_flap_drive_stbd"
    aft_flap_p = bd.Pos(-spec.R_OUTER, 0.0, aft_deck_top) * aft_flap_port_shape
    aft_flap_p.label = "ship_aft_flap_drive_port"

    # 2x Aft 800V HV Buffer Battery Packs (54 deg & 126 deg) + 1x Ship Aft Smart SSPDU (90 deg)
    aft_batt_s = radial_place(batt_shape, 3420.0, 54.0, aft_deck_top)
    aft_batt_s.label = "ship_aft_battery_stbd"
    aft_batt_p = radial_place(batt_shape, 3420.0, 126.0, aft_deck_top)
    aft_batt_p.label = "ship_aft_battery_port"
    aft_pdu = radial_place(pdu_shape, 3420.0, 90.0, aft_deck_top)
    aft_pdu.label = "ship_aft_pdu"

    # Aft Upper Shelf & 800V->48V DC-DC Converter at 90 deg (76..104 deg, flush to R_HULL_IN & clear of raceways)
    aft_dcdc_shelf = cutaway_cylinder(2850.0, spec.R_HULL_IN, 4800.0, 4900.0, 76.0, 28.0)
    aft_dcdc_shelf.label = "ship_aft_dcdc_shelf"
    aft_dcdc_shelf.material = metals.stainless()
    aft_dcdc_shelf.color = spec.COLOR_RING_FRAME
    aft_dcdc = radial_place(dcdc_shape, 3420.0, 90.0, 4900.0)
    aft_dcdc.label = "ship_aft_dcdc"

    # Ship Aft 800V Orange & 48V Blue Ring Busbars + insulated deck standoffs
    aft_hv_bus = ring_busbar(2520.0, aft_deck_top + 400.0, 80.0, 80.0, 0.0, 180.0)
    aft_hv_bus.label = "ship_aft_800v_ring_bus"
    aft_hv_bus.material = plastics.peek()
    aft_hv_bus.color = spec.COLOR_HV_ORANGE
    aft_hv_posts = busbar_standoffs(
        "ship_aft_hv_bus_posts", 2520.0, aft_deck_top, aft_deck_top + 360.0, (25.0, 75.0, 105.0, 155.0)
    )

    aft_lv_bus = ring_busbar(2340.0, aft_deck_top + 200.0, 64.0, 64.0, 15.0, 150.0)
    aft_lv_bus.label = "ship_aft_48v_ring_bus"
    aft_lv_bus.material = metals.aluminum()
    aft_lv_bus.color = spec.COLOR_LV_BLUE
    aft_lv_posts = busbar_standoffs(
        "ship_aft_lv_bus_posts", 2340.0, aft_deck_top, aft_deck_top + 168.0, (40.0, 90.0, 140.0), post_r=22.0
    )

    # Ship Quick Disconnect (SQD / "SQUID") Umbilical Panel mounted tangent-flush on Port-Leeward hull (152 deg)
    sx, sy = spec.polar_xy(spec.R_OUTER, 152.0)
    sqd = bd.Pos(sx, sy, 4900.0) * bd.Rot(0, 0, 152.0 - 90.0) * qd_shape
    sqd.label = "ship_quick_disconnect_sqd"

    # 2x Interstage Mating Umbilical Receptacle Plates at Z_ship = 0 (mating cleanly atop Booster's interstage_umbilical)
    ship_interstage_plates = []
    for tag, ang in (("stbd", spec.RACEWAY_ANGLES_DEG[0]), ("port", spec.RACEWAY_ANGLES_DEG[1])):
        ix, iy = spec.polar_xy(4050.0, ang)
        plate = (
            bd.Pos(ix, iy, 0.0)
            * bd.Rot(0, 0, ang - 90.0)
            * bd.Box(580.0, 280.0, 150.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
        )
        plate.label = f"ship_interstage_receptacle_{tag}"
        plate.material = plastics.peek()
        plate.color = spec.COLOR_HV_ORANGE
        ship_interstage_plates.append(plate)

        # Vertical HV jumper pipe rising from interstage receptacle (Z=150) up to Ship Aft Deck underside (Z=3200)
        rx, ry = spec.polar_xy(4170.0, ang)
        jumper = bd.Pos(rx, ry, 150.0) * bd.Cylinder(
            42.0, spec.SHIP_AFT_DECK_Z - 150.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
        )
        jumper.label = f"ship_interstage_hv_riser_{tag}"
        jumper.material = plastics.peek()
        jumper.color = spec.COLOR_HV_ORANGE
        ship_interstage_plates.append(jumper)

    # =========================================================================
    # 3. Ship Main Propellant Tanks & Leeward Armored Raceways (Z_ship = 6,800..32,000)
    # =========================================================================
    lox_wall = cutaway_cylinder(spec.R_TANK_IN, spec.R_TANK_OUT, 7800.0, 18600.0)
    lox_aft_dome = cutaway_dome(spec.R_TANK_OUT, spec.TANK_THICKNESS, 7800.0, 1250.0, dome_up=False, r_hole=320.0)
    lox_common_dome = cutaway_dome(spec.R_TANK_OUT, spec.TANK_THICKNESS, 18600.0, 1250.0, dome_up=True, r_hole=320.0)
    lox_tank = lox_wall + lox_aft_dome + lox_common_dome
    lox_tank.label = "ship_lox_tank_cutaway"
    lox_mat = metals.aluminum()
    lox_mat.pbr = lox_mat.pbr.override(opacity=0.36, roughness=0.45)
    lox_tank.material = lox_mat
    lox_tank.color = spec.COLOR_LOX_TANK

    ch4_wall = cutaway_cylinder(spec.R_TANK_IN, spec.R_TANK_OUT, 20100.0, 30400.0)
    ch4_fwd_dome = cutaway_dome(spec.R_TANK_OUT, spec.TANK_THICKNESS, 30400.0, 1250.0, dome_up=True, r_hole=180.0)
    ch4_tank = ch4_wall + ch4_fwd_dome
    ch4_tank.label = "ship_ch4_tank_cutaway"
    ch4_mat = metals.aluminum()
    ch4_mat.pbr = ch4_mat.pbr.override(opacity=0.36, roughness=0.45)
    ch4_tank.material = ch4_mat
    ch4_tank.color = spec.COLOR_CH4_TANK

    # Twin Leeward Armored Power & Data Raceways (Z_ship = 3,360 .. 34,850 mm)
    raceways = []
    for tag, ang in (("stbd", spec.RACEWAY_ANGLES_DEG[0]), ("port", spec.RACEWAY_ANGLES_DEG[1])):
        rw = build_vertical_raceway(
            label=f"ship_raceway_{tag}",
            angle_deg=ang,
            r_center=spec.R_RACEWAY_CENTER,
            z_bot=aft_deck_top,
            z_top=34850.0,
            z_junctions=(13500.0, 19800.0, 26500.0),
        )
        raceways.append(rw)

    # =========================================================================
    # 4. Ship Primary Payload Power & Avionics Deck (Z_ship = 32,400 .. 41,500)
    # =========================================================================
    pay_deck_top = spec.SHIP_PAYLOAD_DECK_Z + spec.SHIP_PAYLOAD_DECK_T
    pay_deck = _notch_for_raceways(
        cutaway_cylinder(1600.0, spec.R_HULL_IN, spec.SHIP_PAYLOAD_DECK_Z, pay_deck_top),
        spec.SHIP_PAYLOAD_DECK_Z,
        spec.SHIP_PAYLOAD_DECK_T,
    )
    pay_deck.label = "ship_primary_power_deck"
    pay_deck.material = metals.stainless()
    pay_deck.color = spec.COLOR_RING_FRAME

    # 6x Ship Primary 800V Smart Battery Packs in a leeward horseshoe bank (R = 3560 mm)
    payload_units = []
    for idx, ang in enumerate((25.0, 51.0, 77.0, 103.0, 129.0, 155.0)):
        b = radial_place(batt_shape, 3560.0, ang, pay_deck_top)
        b.label = f"ship_primary_battery_{idx + 1}"
        payload_units.append(b)

    # Inner Primary PMDC & TMR Flight Computer Ring (R = 2120..2260 mm, inside the 2840 mm ring bus)
    ship_tmr = radial_place(tmr_shape, 2120.0, 90.0, pay_deck_top)
    ship_tmr.label = "ship_tmr_avionics_rack"
    payload_units.append(ship_tmr)

    for tag, ang in (("stbd", 32.0), ("port", 148.0)):
        p = radial_place(pdu_shape, 2240.0, ang, pay_deck_top)
        p.label = f"ship_primary_pdu_{tag}"
        payload_units.append(p)

    # Primary Deck 800V Orange & 48V Blue Ring Busbars + stacked insulator standoffs
    pay_hv_bus = ring_busbar(2840.0, pay_deck_top + 440.0, 80.0, 80.0, 15.0, 150.0)
    pay_hv_bus.label = "ship_primary_800v_ring_bus"
    pay_hv_bus.material = plastics.peek()
    pay_hv_bus.color = spec.COLOR_HV_ORANGE

    pay_lv_bus = ring_busbar(2840.0, pay_deck_top + 220.0, 64.0, 64.0, 15.0, 150.0)
    pay_lv_bus.label = "ship_primary_48v_ring_bus"
    pay_lv_bus.material = metals.aluminum()
    pay_lv_bus.color = spec.COLOR_LV_BLUE
    pay_bus_posts_lo = busbar_standoffs(
        "ship_primary_bus_posts_lo", 2840.0, pay_deck_top, pay_deck_top + 188.0, (25.0, 65.0, 115.0, 155.0), post_r=24.0
    )
    pay_bus_posts_hi = busbar_standoffs(
        "ship_primary_bus_posts_hi", 2840.0, pay_deck_top + 252.0, pay_deck_top + 400.0, (25.0, 65.0, 115.0, 155.0), post_r=24.0
    )

    # Upper Payload Mezzanine Deck (Z_ship = 34,900..35,040, R = 1650..2950, arc 15..165) + 4 support columns
    mez_top = spec.SHIP_MEZZANINE_DECK_Z + spec.SHIP_MEZZANINE_DECK_T
    mez_deck = cutaway_cylinder(1650.0, 2950.0, spec.SHIP_MEZZANINE_DECK_Z, mez_top, 15.0, 150.0)
    mez_deck.label = "ship_pmdc_mezzanine_deck"
    mez_deck.material = metals.stainless()
    mez_deck.color = spec.COLOR_RING_FRAME

    mez_cols = []
    for idx, ang in enumerate((18.0, 62.0, 118.0, 162.0)):
        cx, cy = spec.polar_xy(1760.0, ang)
        col = bd.Pos(cx, cy, pay_deck_top) * bd.Cylinder(
            52.0, spec.SHIP_MEZZANINE_DECK_Z - pay_deck_top, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
        )
        col.label = f"ship_mezzanine_column_{idx + 1}"
        col.material = metals.stainless()
        col.color = spec.COLOR_RING_FRAME
        mez_cols.append(col)

    # Mezzanine units: 2x Primary 800V->48V DC-DC Converters + 1x Payload Power & Solar MPPT Controller
    for tag, ang in (("stbd", 40.0), ("port", 140.0)):
        dc = radial_place(dcdc_shape, 2320.0, ang, mez_top)
        dc.label = f"ship_primary_dcdc_{tag}"
        payload_units.append(dc)

    mppt = radial_place(mppt_shape, 2300.0, 90.0, mez_top)
    mppt.label = "ship_payload_mppt_controller"
    payload_units.append(mppt)

    # 2x Stowed Orbital Solar Array Wing Cassettes (Z = 35,600..40,800, R = 3350 at 58 deg & 122 deg)
    # Mounted cleanly on two cantilevered brackets from the leeward hull ring at Z = 35,450..35,600
    solar_assets = []
    for tag, ang in (("stbd", 58.0), ("port", 122.0)):
        cass = _build_stowed_solar_cassette(f"ship_solar_cassette_{tag}")
        placed_cass = radial_place(cass, 3350.0, ang, 35600.0)
        placed_cass.label = f"ship_solar_cassette_{tag}"
        solar_assets.append(placed_cass)

        # Mounting bracket shelf at Z = 35,480..35,600 (R = 3200..4100 -> inside ogive r_in(35,600) = 4,450!)
        bx, by = spec.polar_xy(3650.0, ang)
        sbrk = (
            bd.Pos(bx, by, 35480.0)
            * bd.Rot(0, 0, ang - 90.0)
            * bd.Box(1120.0, 900.0, 120.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
        )
        sbrk.label = f"ship_solar_mount_{tag}"
        sbrk.material = metals.aluminum()
        sbrk.color = spec.COLOR_RING_FRAME
        solar_assets.append(sbrk)

    # Vertical Payload-to-Nosecone HV/LV Power Riser Trunk (90 deg leeward spine, R = 2780, Z = 35,040..42,200)
    # Check ogive clearance at Z = 42,200: r_in = 3,693 >> 2,780 + 80 = 2,860!
    # Check mezzanine MPPT clearance: MPPT at R=2300 ends at R = 2300 + 310 = 2,610 < 2,720!
    nose_riser_hv = bd.Pos(-65.0, 2790.0, mez_top) * bd.Cylinder(
        38.0, spec.SHIP_FWD_FLAP_DECK_Z - mez_top, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    nose_riser_hv.label = "ship_nosecone_800v_riser"
    nose_riser_hv.material = plastics.peek()
    nose_riser_hv.color = spec.COLOR_HV_ORANGE

    nose_riser_lv = bd.Pos(65.0, 2790.0, mez_top) * bd.Cylinder(
        30.0, spec.SHIP_FWD_FLAP_DECK_Z - mez_top, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    nose_riser_lv.label = "ship_nosecone_48v_riser"
    nose_riser_lv.material = plastics.peek()
    nose_riser_lv.color = spec.COLOR_LV_BLUE

    # =========================================================================
    # 5. Nosecone Forward Flap Bay & Header Tank Power Node (Z_ship = 42,200..51,000)
    # =========================================================================
    # Forward Flap & Nosecone Power Deck (R = 1100..3640 mm, 17 mm weld clearance inside ogive r_in=3657)
    fwd_deck = cutaway_cylinder(1100.0, 3640.0, spec.SHIP_FWD_FLAP_DECK_Z, fwd_deck_top)
    fwd_deck.label = "ship_fwd_flap_power_deck"
    fwd_deck.material = metals.stainless()
    fwd_deck.color = spec.COLOR_RING_FRAME

    # 2x Articulated 800V Forward Nosecone Flap Drives (mounted at R = 3480, Z = fwd_deck_top, clear of ogive)
    fwd_flap_s = bd.Pos(3480.0, 0.0, fwd_deck_top) * fwd_flap_stbd_shape
    fwd_flap_s.label = "ship_fwd_flap_drive_stbd"
    fwd_flap_p = bd.Pos(-3480.0, 0.0, fwd_deck_top) * fwd_flap_port_shape
    fwd_flap_p.label = "ship_fwd_flap_drive_port"

    # 2x Forward HV Buffer Battery Packs (62 deg & 118 deg, R = 2360 mm)
    fwd_batt_s = radial_place(batt_shape, 2360.0, 62.0, fwd_deck_top)
    fwd_batt_s.label = "ship_fwd_battery_stbd"
    fwd_batt_p = radial_place(batt_shape, 2360.0, 118.0, fwd_deck_top)
    fwd_batt_p.label = "ship_fwd_battery_port"

    # Forward 800V Orange Ring Bus + deck standoffs
    fwd_hv_bus = ring_busbar(1660.0, fwd_deck_top + 380.0, 72.0, 72.0, 10.0, 160.0)
    fwd_hv_bus.label = "ship_fwd_800v_ring_bus"
    fwd_hv_bus.material = plastics.peek()
    fwd_hv_bus.color = spec.COLOR_HV_ORANGE
    fwd_hv_posts = busbar_standoffs(
        "ship_fwd_hv_bus_posts", 1660.0, fwd_deck_top, fwd_deck_top + 344.0, (25.0, 90.0, 155.0), post_r=24.0
    )

    # Upper Nosecone PDU Shelf (flush to tapered ogive r_in(43,870) = 3262 mm)
    nose_pdu_shelf = cutaway_cylinder(1400.0, 3230.0, 43750.0, 43870.0, 62.0, 56.0)
    nose_pdu_shelf.label = "ship_nosecone_pdu_shelf"
    nose_pdu_shelf.material = metals.stainless()
    nose_pdu_shelf.color = spec.COLOR_RING_FRAME

    nose_pdu = radial_place(pdu_shape, 2050.0, 90.0, 43870.0)
    nose_pdu.label = "ship_nosecone_pdu"

    # Spherical Cryogenic LOX Header Tank (centered at Z = 47,800, R = 1220 -> Z = 46,580..49,020)
    header_tank = bd.Pos(0.0, 0.0, spec.SHIP_HEADER_TANK_CENTER_Z) * bd.Sphere(spec.SHIP_HEADER_TANK_R)
    header_tank.label = "ship_lox_header_tank"
    header_tank.material = metals.aluminum()
    header_tank.color = spec.COLOR_LOX_TANK

    # Header Tank Cryo-Valve Power & Telemetry Node suspended directly beneath Header Tank (Z = 45,550..46,070)
    hdr_node = bd.Pos(0.0, 0.0, 45550.0) * bd.Box(
        820.0, 540.0, 520.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    hdr_node.label = "ship_header_valve_power_node"
    hdr_node.material = metals.aluminum()
    hdr_node.color = spec.COLOR_AVIONICS_BODY

    # Structural Titanium Yoke Beam anchoring Header Power Node & Tank back to leeward ogive hull
    # Runs from Y = +270 (rear of hdr_node) to Y = +2650 (just inside ogive r_in(45,810) = 2690 mm)
    hdr_support = bd.Pos(0.0, 1460.0, 45670.0) * bd.Box(
        260.0, 2380.0, 120.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    hdr_support.label = "ship_header_tank_support_beam"
    hdr_support.material = metals.titanium()
    hdr_support.color = spec.COLOR_TITANIUM

    # Cryo-valve actuator umbilical column connecting power node up to Header Tank bottom (Z = 46,070..46,580)
    hdr_valve_col = bd.Pos(0.0, 0.0, 46070.0) * bd.Cylinder(
        180.0, 510.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    hdr_valve_col.label = "ship_header_cryo_valve_drive"
    hdr_valve_col.material = metals.aluminum()
    hdr_valve_col.color = spec.COLOR_LV_BLUE

    # L-shaped 48V power & sensor conduit offset cleanly beside support beam (X = +185) into rear of Header Power Node
    hdr_feed_v = bd.Pos(185.0, 1520.0, 43870.0) * bd.Cylinder(
        34.0, 45880.0 - 43870.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    hdr_feed_h = (
        bd.Pos(185.0, 270.0, 45880.0)
        * bd.Rot(-90, 0, 0)
        * bd.Cylinder(34.0, 1520.0 - 270.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    )
    hdr_feed = hdr_feed_v + hdr_feed_h
    hdr_feed.label = "ship_header_48v_feeder"
    hdr_feed.material = plastics.peek()
    hdr_feed.color = spec.COLOR_LV_BLUE

    return bd.Compound(
        children=[
            hull,
            tps_stbd,
            tps_port,
            *rings,
            thrust_puck,
            *engines,
            aft_deck,
            aft_flap_s,
            aft_flap_p,
            aft_batt_s,
            aft_batt_p,
            aft_pdu,
            aft_dcdc_shelf,
            aft_dcdc,
            aft_hv_bus,
            aft_hv_posts,
            aft_lv_bus,
            aft_lv_posts,
            sqd,
            *ship_interstage_plates,
            lox_tank,
            ch4_tank,
            *raceways,
            pay_deck,
            *payload_units,
            pay_hv_bus,
            pay_lv_bus,
            pay_bus_posts_lo,
            pay_bus_posts_hi,
            mez_deck,
            *mez_cols,
            *solar_assets,
            nose_riser_hv,
            nose_riser_lv,
            fwd_deck,
            fwd_flap_s,
            fwd_flap_p,
            fwd_batt_s,
            fwd_batt_p,
            fwd_hv_bus,
            fwd_hv_posts,
            nose_pdu_shelf,
            nose_pdu,
            header_tank,
            hdr_node,
            hdr_support,
            hdr_valve_col,
            hdr_feed,
        ],
        label=label,
    )


@model
def ship_power_system():
    """Starship Upper Stage (Ship) Power Management System (52 m cutaway assembly)."""
    return build_ship_power_system("ship_power_system")


if __name__ == "__main__":
    ship_power_system()
