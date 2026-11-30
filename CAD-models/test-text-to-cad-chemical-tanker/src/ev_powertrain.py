"""All-electric marine propulsion and energy storage subsystem for the EV chemical tanker.

Includes:
  - Internal aft liquid-cooled LFP marine battery room (8 modular rack banks, thermal manifolds,
    orange HV DC busbars, twin SiC traction inverter/power-conversion cabinets)
  - Deck-level Megawatt Charging System (MCS) & battery thermal-management technical house
    (aft of the IMO cargo cofferdam) with port/starboard shore-power charging bays & chiller fans
  - Twin 360-deg articulated electric azimuth thrusters (Azipods) with Kort nozzles and
    articulated 4-bladed bronze propellers (4 RevoluteJoints total)
  - Electric bow tunnel thruster seated inside the forward hull tunnel
"""

import math

import build123d as bd
from bd_materials import metals, plastics
from cad import model
from cad.build123d import materials, memo

from lib import spec


@memo
def _build_battery_room() -> list[bd.Solid]:
    """Build the internal aft liquid-cooled LFP battery room strictly inside X=-362..-282, Z=35..82."""
    parts: list[bd.Solid] = []

    mat_floor = materials.powder_coat(spec.COLOR_STEEL_DARK, finish="matte", substrate=metals.mild_steel())
    mat_rack = materials.powder_coat(spec.COLOR_BATTERY_WHITE, finish="satin", substrate=metals.aluminum())
    mat_teal = materials.powder_coat(spec.COLOR_EV_TEAL, finish="gloss", substrate=metals.aluminum())
    mat_hv = materials.powder_coat(spec.COLOR_HV_ORANGE, finish="satin", substrate=metals.copper())
    mat_inv = materials.powder_coat("#42505E", finish="satin", substrate=metals.aluminum())

    # 1. Structural insulated floor deck plate (Z = 35.0..36.2)
    room_len = (spec.X_BATT_ROOM_FWD - 2.0) - (spec.X_BATT_ROOM_AFT + 2.0)  # 76 mm
    room_cx = (spec.X_BATT_ROOM_FWD + spec.X_BATT_ROOM_AFT) / 2.0          # -322.0
    floor = bd.Pos(room_cx, 0.0, spec.Z_BATT_FLOOR + 0.6) * bd.Box(room_len, 94.0, 1.2)
    floor.label = "battery_room_floor"
    floor.material = mat_floor
    floor.color = spec.COLOR_STEEL_DARK
    parts.append(floor)

    # 2. Eight Modular Liquid-Cooled LFP Marine Battery Rack Cabinets (4 port + 4 starboard)
    # Strictly inside X=-362..-282: inverters at -358..-346, racks spanning -341.5..-283.5 (1.5 mm fwd clearance)
    rack_xs = (-335.5, -320.0, -304.5, -289.5)  # 12.0 mm wide each -> 3.0-3.5 mm service gap between racks
    for side, side_name in ((1.0, "port"), (-1.0, "stbd")):
        for idx, rx in enumerate(rack_xs, start=1):
            # Main LFP rack enclosure (12.0 x 30 x 36 mm, Z = 36.2..72.2)
            cab = bd.Pos(rx, side * 28.0, 36.2 + 18.0) * bd.Box(12.0, 30.0, 36.0)
            cab.label = f"lfp_battery_rack_{side_name}_{idx}"
            cab.material = mat_rack
            cab.color = spec.COLOR_BATTERY_WHITE
            parts.append(cab)

            # Vertical EV teal thermal-cooling riser strip on aisle-facing front (Y = +/-12.6)
            cool_bar = bd.Pos(rx, side * 12.6, 36.2 + 18.0) * bd.Box(3.0, 0.8, 32.0)
            cool_bar.label = f"battery_cooling_bar_{side_name}_{idx}"
            cool_bar.material = mat_teal
            cool_bar.color = spec.COLOR_EV_TEAL
            parts.append(cool_bar)

        # Longitudinal overhead High-Voltage Orange DC Busbar Trunking (X=-354..-285, Z = 73.2..76.0)
        bus = bd.Pos(-319.5, side * 24.0, 74.6) * bd.Box(69.0, 4.5, 2.8)
        bus.label = f"hv_dc_busbar_{side_name}"
        bus.material = mat_hv
        bus.color = spec.COLOR_HV_ORANGE
        parts.append(bus)

        # Twin SiC Traction Inverter & Power Conversion Drives at aft end (X = -352, Z = 36.2..70.2)
        inv = bd.Pos(-352.0, side * 26.0, 36.2 + 17.0) * bd.Box(12.0, 26.0, 34.0)
        inv.label = f"traction_inverter_{side_name}"
        inv.material = mat_inv
        inv.color = "#42505E"
        parts.append(inv)

        # Vertical HV feeder riser connecting inverter top (70.2) cleanly up to busbar underside (73.2)
        riser = bd.Pos(-350.0, side * 24.0, 71.7) * bd.Box(3.5, 3.5, 3.0)
        riser.label = f"inverter_hv_riser_{side_name}"
        riser.material = mat_hv
        riser.color = spec.COLOR_HV_ORANGE
        parts.append(riser)

    return parts


@memo
def _build_mcs_charging_house() -> list[bd.Solid]:
    """Build the deck-level Megawatt Charging System (MCS) & battery thermal house (X=-324..-282)."""
    parts: list[bd.Solid] = []

    mat_white = materials.powder_coat(spec.COLOR_SUPER_WHITE, finish="satin", substrate=metals.mild_steel())
    mat_dark = materials.powder_coat(spec.COLOR_STEEL_DARK, finish="matte", substrate=metals.mild_steel())
    mat_teal = materials.powder_coat(spec.COLOR_EV_TEAL, finish="gloss", substrate=metals.aluminum())
    mat_hv = materials.powder_coat(spec.COLOR_HV_ORANGE, finish="satin", substrate=metals.copper())
    mat_ss = materials.brushed(substrate=metals.stainless())

    cx = (spec.X_MCS_FWD + spec.X_MCS_AFT) / 2.0     # -303.0
    length = spec.X_MCS_FWD - spec.X_MCS_AFT          # 42.0
    width = spec.MCS_HALF_W * 2.0                     # 108.0
    height = spec.MCS_Z_TOP - spec.Z_MAIN_DECK        # 24.0 (Z=86..110)

    # Main technical deckhouse with recessed port & starboard MCS shore-charging alcoves
    body = bd.Pos(cx, 0.0, spec.Z_MAIN_DECK + height / 2.0) * bd.Box(length, width, height)
    # Cut port & starboard shore-charging bay recesses (X=-315..-291, Z=89..104, depth 5 mm)
    alcoves = [
        bd.Pos(cx, side * (spec.MCS_HALF_W - 2.0), 96.5) * bd.Box(24.0, 6.0, 15.0)
        for side in (-1.0, 1.0)
    ]
    body_cut = (body - alcoves).solids()[0]
    body_cut.label = "mcs_technical_house"
    body_cut.material = mat_white
    body_cut.color = spec.COLOR_SUPER_WHITE
    parts.append(body_cut)

    # Port & Starboard MCS Shore-Power Charging Bays: dark switchboard backplate, orange cable reels,
    # and EV teal illuminated charge-status header bars
    for side, side_name in ((1.0, "port"), (-1.0, "stbd")):
        # Recessed panel backing (inside alcove at |Y| = 49.0..50.0)
        panel = bd.Pos(cx, side * 49.5, 96.5) * bd.Box(22.0, 1.0, 13.5)
        panel.label = f"mcs_panel_{side_name}"
        panel.material = mat_dark
        panel.color = spec.COLOR_STEEL_DARK
        parts.append(panel)

        # High-voltage orange MCS shore-power cable reel drum (mounted at |Y| = 50.0..53.2)
        reel = (
            bd.Pos(cx - 5.0, side * 51.6, 95.5)
            * bd.Rot(90, 0, 0)
            * bd.Cylinder(4.6, 3.2)
        )
        reel.label = f"mcs_cable_reel_{side_name}"
        reel.material = mat_hv
        reel.color = spec.COLOR_HV_ORANGE
        parts.append(reel)

        # Dual MCS Megawatt Coupler Sockets next to reel
        for j, dx in enumerate((4.0, 8.2), start=1):
            sock = (
                bd.Pos(cx + dx, side * 51.2, 97.5)
                * bd.Rot(90, 0, 0)
                * bd.Cylinder(1.5, 2.4)
            )
            sock.label = f"mcs_coupler_{side_name}_{j}"
            sock.material = mat_hv
            sock.color = spec.COLOR_HV_ORANGE
            parts.append(sock)

        # Crisp EV Teal horizontal charge-status light bar above each MCS bay (Z=105.5..107.8)
        bar = bd.Pos(cx, side * (spec.MCS_HALF_W + 0.5), 106.8) * bd.Box(34.0, 1.0, 2.2)
        bar.label = f"mcs_ev_status_bar_{side_name}"
        bar.material = mat_teal
        bar.color = spec.COLOR_EV_TEAL
        parts.append(bar)

    # Forward thermal management radiator louver panels (facing cargo deck at X = -282)
    for side, side_name in ((1.0, "port"), (-1.0, "stbd")):
        louver = bd.Pos(spec.X_MCS_FWD + 0.7, side * 34.0, 99.0) * bd.Box(1.4, 24.0, 12.0)
        louver.label = f"battery_chiller_louver_{side_name}"
        louver.material = mat_dark
        louver.color = spec.COLOR_STEEL_DARK
        parts.append(louver)

    # Twin Rooftop Closed-Loop Glycol Battery Chiller Fan Units (Z = 110.0..115.0)
    for side, side_name in ((1.0, "port"), (-1.0, "stbd")):
        chiller_base = bd.Pos(cx, side * 30.0, spec.MCS_Z_TOP + 2.0) * bd.Box(26.0, 22.0, 4.0)
        chiller_base.label = f"battery_chiller_unit_{side_name}"
        chiller_base.material = mat_dark
        chiller_base.color = spec.COLOR_STEEL_DARK
        parts.append(chiller_base)

        for k, dx in enumerate((-6.5, 6.5), start=1):
            shroud = bd.Pos(cx + dx, side * 30.0, spec.MCS_Z_TOP + 4.8) * bd.Cylinder(4.8, 1.6)
            shroud.label = f"chiller_fan_shroud_{side_name}_{k}"
            shroud.material = mat_teal
            shroud.color = spec.COLOR_EV_TEAL
            parts.append(shroud)

    # Two IMO Cofferdam Safety Breather Vents on the cofferdam strip (X = -273, Y = +/-48, Z = 86..96)
    for side, side_name in ((1.0, "port"), (-1.0, "stbd")):
        vent = bd.Pos(-273.0, side * 48.0, spec.Z_MAIN_DECK + 5.0) * bd.Cylinder(1.8, 10.0)
        cap = bd.Pos(-273.0, side * 48.0, spec.Z_MAIN_DECK + 10.7) * bd.Cylinder(2.6, 1.4)
        full_vent = (vent + cap).solids()[0]
        full_vent.label = f"cofferdam_vent_{side_name}"
        full_vent.material = mat_ss
        full_vent.color = spec.COLOR_STAINLESS
        parts.append(full_vent)

    return parts


@memo
def _build_azipod_parts_at_origin() -> tuple[bd.Solid, bd.Solid, bd.Solid]:
    """Build one complete Azipod thruster's 3 rigid links centered at X=0, Y=0, Z in world coords:
      1. base_ring: fixed stern mounting flange (Z = 32.0..34.0)
      2. pod_unit:  steerable strut + permanent-magnet motor torpedo pod + Kort nozzle + struts
      3. propeller: 4-bladed skewed bronze marine propeller spinning inside the Kort nozzle
    """
    z_mount = spec.Z_AZIPOD_MOUNT  # 34.0
    z_axis = spec.Z_AZIPOD_AXIS    # 13.0

    # 1. Fixed Mounting Collar (Z = 32.0..34.0, flush against stern underside flat Z=34.0)
    base_ring = bd.Pos(0.0, 0.0, z_mount - 1.0) * bd.Cylinder(9.6, 2.0)

    # 2. Steerable Pod Assembly (0.2 mm axial clearance below fixed collar -> starts at Z = 31.8)
    slew_plate = bd.Pos(0.0, 0.0, z_mount - 3.1) * bd.Cylinder(8.8, 1.8)  # Z = 30.0..31.8

    # Hydrodynamic vertical strut (streamlined elliptical fairing from Z=15.5 to Z=30.0, X=-4.5..+11.5)
    strut_face = bd.Face(bd.Wire.make_ellipse(8.0, 3.2, bd.Plane.XY))
    strut = bd.Pos(3.5, 0.0, 15.5) * bd.extrude(strut_face, amount=14.5, dir=(0, 0, 1))

    # Streamlined permanent-magnet electric motor torpedo pod along X (X = -6.0..+14.0, centered at Z=13.0)
    # Forward nose cone at +14.0, aft shaft shoulder flat at -6.0 (propeller sits aft at -6.6..-12.6)
    pod_pts = [
        (-6.0, 3.0),
        (-6.0, 4.2),
        (-2.0, 5.1),
        (4.0, 5.2),
        (10.0, 4.1),
        (13.2, 2.2),
        (14.5, 0.0),
    ]
    p_curve = bd.Edge.make_spline([(p[0], 0.0, z_axis + p[1]) for p in pod_pts[1:]])
    p_aft = bd.Edge.make_line((-6.0, 0.0, z_axis), (-6.0, 0.0, z_axis + pod_pts[1][1]))
    p_axis = bd.Edge.make_line((14.5, 0.0, z_axis), (-6.0, 0.0, z_axis))
    pod_face = bd.Face(bd.Wire([p_aft, p_curve, p_axis]))
    motor_pod = bd.revolve(pod_face, axis=bd.Axis((0.0, 0.0, z_axis), (1.0, 0.0, 0.0)), revolution_arc=360.0)

    # High-efficiency Kort Nozzle surrounding the aft propeller (X = -14.2..-4.8, R_in=9.8, R_out=11.5)
    # Revolved airfoil-like ring profile centered at Z = z_axis
    r_in = spec.AZIPOD_NOZZLE_R_IN    # 9.8
    r_out = spec.AZIPOD_NOZZLE_R_OUT  # 11.5
    noz_pts = [
        (-4.8, r_in + 0.7),
        (-7.0, r_out),
        (-11.5, r_out - 0.2),
        (-14.2, r_in + 0.5),
        (-11.5, r_in),
        (-7.5, r_in),
    ]
    noz_edges = [
        bd.Edge.make_line(
            (noz_pts[i][0], 0.0, z_axis + noz_pts[i][1]),
            (noz_pts[(i + 1) % len(noz_pts)][0], 0.0, z_axis + noz_pts[(i + 1) % len(noz_pts)][1]),
        )
        for i in range(len(noz_pts))
    ]
    nozzle = bd.revolve(
        bd.Face(bd.Wire(noz_edges)),
        axis=bd.Axis((0.0, 0.0, z_axis), (1.0, 0.0, 0.0)),
        revolution_arc=360.0,
    )

    # Three radial fairing struts anchoring the Kort nozzle cleanly to the motor pod & vertical strut
    # Placed at X = -5.4 (forward of propeller plane X = -7.2..-11.6!) so zero clash with spinning blades!
    nozzle_struts = []
    for ang_deg in (0.0, 120.0, 240.0):
        # Strut extends radially along +Z in local frame rotated by ang_deg around X-axis at z_axis
        rad_bar = (
            bd.Pos(-5.5, 0.0, z_axis)
            * bd.Rot(ang_deg, 0.0, 0.0)
            * bd.Pos(0.0, 0.0, 7.2)
            * bd.Box(2.2, 1.4, 7.0)
        )
        nozzle_struts.append(rad_bar)

    # Top nozzle-to-strut gusset fin connecting nozzle crown (Z=24.5) cleanly to vertical strut
    crown_fin = bd.Pos(-5.0, 0.0, 25.5) * bd.Box(9.5, 2.2, 5.5)

    pod_unit = slew_plate + strut + motor_pod + nozzle + crown_fin
    for st in nozzle_struts:
        pod_unit = pod_unit + st
    pod_solid = pod_unit.solids()[0]

    # 3. 4-Bladed Skewed Bronze Marine Propeller (X = -6.5..-12.8, strictly 0.5 mm aft of motor pod X=-6.0
    #    and radial R <= 9.2 mm strictly inside R_in = 9.8 mm Kort nozzle!)
    # Hub: conical nose aft (-13.0) + cylindrical boss (-6.6..-11.2)
    hub_pts = [
        (-6.6, 0.0),
        (-6.6, 2.4),
        (-11.0, 2.3),
        (-13.2, 0.8),
        (-13.8, 0.0),
    ]
    hub_edges = [
        bd.Edge.make_line(
            (hub_pts[i][0], 0.0, z_axis + hub_pts[i][1]),
            (hub_pts[(i + 1) % len(hub_pts)][0], 0.0, z_axis + hub_pts[(i + 1) % len(hub_pts)][1]),
        )
        for i in range(len(hub_pts))
    ]
    prop_hub = bd.revolve(
        bd.Face(bd.Wire(hub_edges)),
        axis=bd.Axis((0.0, 0.0, z_axis), (1.0, 0.0, 0.0)),
        revolution_arc=360.0,
    )

    # 4 pitched elliptical hydrofoil blades radiating from hub (R = 1.7..8.9 mm, clear of R_in=9.8 nozzle)
    # Build ellipse with major_r=3.6 along X, minor_r=1.9 along Y on Plane.XY, extrude thickness along Z,
    # then rotate 90 deg about Y so major_r=3.6 runs radially along Z and chord=1.9 sits in XY!
    b_profile = bd.Face(bd.Wire.make_ellipse(3.6, 1.9, bd.Plane.XY))
    b_solid = bd.Rot(0.0, 90.0, 0.0) * bd.extrude(b_profile, amount=0.35, both=True)
    prop = prop_hub
    for k in range(4):
        ang = k * 90.0
        # Pitch 34 deg about radial Z axis, shift radially out to r = 5.3 (covers r = 1.7..8.9 mm)
        # Centered at X = -9.5 so axial span stays strictly within [-11.4, -7.6], clear of struts at -6.6
        b_pitched = (
            bd.Pos(-9.5, 0.0, z_axis)
            * bd.Rot(ang, 0.0, 0.0)
            * bd.Pos(0.0, 0.0, 5.3)
            * bd.Rot(0.0, 0.0, 34.0)
            * b_solid
        )
        prop = prop + b_pitched

    prop_solid = prop.solids()[0]
    return base_ring.solids()[0], pod_solid, prop_solid


@memo
def _build_bow_thruster() -> list[bd.Solid]:
    """Build the electric bow tunnel thruster seated cleanly inside the forward tunnel (X=370, Z=22)."""
    mat_pod = materials.powder_coat(spec.COLOR_STEEL_DARK, finish="satin", substrate=metals.mild_steel())
    mat_bronze = metals.bronze()

    cx, cz = spec.X_BOW_THRUSTER, spec.Z_BOW_THRUSTER
    # Central submerged electric drive pod along Y (length 15 mm, R = 2.8 mm)
    pod = bd.Pos(cx, 0.0, cz) * bd.Rot(90, 0, 0) * bd.Cylinder(2.8, 15.0)
    # Upper and lower mounting struts reaching cleanly to tunnel wall (R = 8.95 mm, < R_BOW_TUNNEL=9.0)
    strut_v = bd.Pos(cx, 0.0, cz) * bd.Box(2.2, 5.0, 17.8)
    pod_assy = (pod + strut_v).solids()[0]
    pod_assy.label = "bow_thruster_pod"
    pod_assy.material = mat_pod
    pod_assy.color = spec.COLOR_STEEL_DARK

    # 4-bladed bronze transverse impeller at Y = +9.4 (clear of pod ending at Y = +7.5)
    imp_hub = bd.Pos(cx, 9.4, cz) * bd.Rot(90, 0, 0) * bd.Cylinder(2.4, 3.0)
    b_prof = bd.Face(bd.Wire.make_ellipse(3.1, 1.5, bd.Plane.XY))
    b_leaf = bd.Rot(0.0, 90.0, 0.0) * bd.extrude(b_prof, amount=0.32, both=True)
    imp = imp_hub
    for k in range(4):
        ang = k * 90.0
        # Rotate around Y axis (thruster axis) and pitch blades 30 deg
        blade = (
            bd.Pos(cx, 9.4, cz)
            * bd.Rot(0.0, ang, 0.0)
            * bd.Pos(0.0, 0.0, 4.9)
            * bd.Rot(0.0, 0.0, 30.0)
            * b_leaf
        )
        imp = imp + blade
    imp_solid = imp.solids()[0]
    imp_solid.label = "bow_thruster_impeller"
    imp_solid.material = mat_bronze
    imp_solid.color = spec.COLOR_BRONZE

    return [pod_assy, imp_solid]


def _make_azipod_assembly(side_name: str, y_pos: float) -> bd.Compound:
    """Place one articulated Azipod at (X_AZIPOD, y_pos) with steering + propeller RevoluteJoints."""
    base_raw, pod_raw, prop_raw = _build_azipod_parts_at_origin()

    mat_base = materials.powder_coat(spec.COLOR_STEEL_DARK, finish="satin", substrate=metals.mild_steel())
    mat_pod = materials.powder_coat(spec.COLOR_EV_TEAL, finish="satin", substrate=metals.mild_steel())
    mat_bronze = metals.bronze()

    loc = bd.Pos(spec.X_AZIPOD, y_pos, 0.0)
    base = loc * base_raw
    pod = loc * pod_raw
    prop = loc * prop_raw

    base.label = f"azipod_base_{side_name}"
    base.material = mat_base
    base.color = spec.COLOR_STEEL_DARK

    pod.label = f"azipod_pod_{side_name}"
    pod.material = mat_pod
    pod.color = spec.COLOR_EV_TEAL

    prop.label = f"azipod_prop_{side_name}"
    prop.material = mat_bronze
    prop.color = spec.COLOR_BRONZE

    # Joint 1: 360-deg azimuth steering about vertical Z-axis at (X_AZIPOD, y_pos, Z_AZIPOD_MOUNT - 2.0)
    steer_name = f"azipod_{side_name}_steer"
    steer_axis = bd.Axis((spec.X_AZIPOD, y_pos, spec.Z_AZIPOD_MOUNT - 2.0), (0.0, 0.0, 1.0))
    steer_j = bd.RevoluteJoint(steer_name, base, axis=steer_axis, angular_range=(-180.0, 180.0))
    bd.RigidJoint(steer_name, pod, steer_j.location)
    steer_j.connect_to(pod.joints[steer_name], angle=0.0)

    # Joint 2: Propeller rotation about local X-axis at (X_AZIPOD - 6.3, y_pos, Z_AZIPOD_AXIS)
    spin_name = f"prop_{side_name}_spin"
    spin_axis = bd.Axis((spec.X_AZIPOD - 6.3, y_pos, spec.Z_AZIPOD_AXIS), (1.0, 0.0, 0.0))
    spin_j = bd.RevoluteJoint(spin_name, pod, axis=spin_axis, angular_range=(-360.0, 360.0))
    bd.RigidJoint(spin_name, prop, spin_j.location)
    spin_j.connect_to(prop.joints[spin_name], angle=0.0)

    return bd.Compound(children=[base, pod, prop], label=f"azipod_{side_name}")


@model
def ev_powertrain():
    """Complete EV energy storage, shore-charging, and articulated electric propulsion assembly."""
    batt_parts = _build_battery_room()
    mcs_parts = _build_mcs_charging_house()
    bow_thruster_parts = _build_bow_thruster()

    azipod_port = _make_azipod_assembly("port", spec.Y_AZIPOD)
    azipod_stbd = _make_azipod_assembly("stbd", -spec.Y_AZIPOD)

    battery_grp = bd.Compound(children=batt_parts, label="battery_room")
    mcs_grp = bd.Compound(children=mcs_parts, label="mcs_charging_station")
    bow_grp = bd.Compound(children=bow_thruster_parts, label="bow_thruster")

    return bd.Compound(
        children=[battery_grp, mcs_grp, bow_grp, azipod_port, azipod_stbd],
        label="ev_powertrain",
    )


if __name__ == "__main__":
    ev_powertrain()
