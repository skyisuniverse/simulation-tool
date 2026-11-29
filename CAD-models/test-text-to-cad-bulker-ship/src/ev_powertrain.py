"""Battery-electric (EV) propulsion & energy storage system for the EV-140 Bulker Ship.

Includes:
  - Dedicated 24-unit Swappable 20-ft ISO Megawatt LFP Battery Container Bay (~38 MWh)
    with flared crane-drop cell-guide gantry, recessed lower tier + visible deck tier
  - High-Voltage DC Safety-Orange Busbar Trunking & Port/Starboard MCS Shore-Power Cabinets
  - Twin 360-deg Azimuthing Electric Propulsion Pods (pulling-type Azipods with 4-blade
    bronze propellers, articulated via RevoluteJoints)
  - Twin Transverse Electric Bow Thruster impellers inside the forward hull tunnels
"""

from __future__ import annotations

import build123d as bd
from bd_materials import metals
from cad import model
from cad.build123d import configuration_sequence, materials, mechanism_state, paint

import spec


def _steel_mat(hex_color: str, roughness: float = 0.42):
    mat = materials.powder_coat(hex_color, finish="satin", substrate=metals.mild_steel())
    mat.pbr = mat.pbr.override(roughness=roughness)
    return mat


def _build_iso_battery_pack() -> bd.Solid:
    """One sleek 20-ft ISO Megawatt LFP Battery Container centered in X/Y, base at Z = 0."""
    L, W, H = spec.ISO20_L, spec.ISO20_W, spec.ISO20_H

    # Main insulated container body (inset 20 mm inside corner rails)
    core = bd.Pos(0.0, 0.0, 20.0) * bd.Box(
        L - 40.0,
        W - 40.0,
        H - 40.0,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )

    # Heavy ISO corner structural frame beams (4 longitudinal rails + 4 vertical posts + 4 end crossbars)
    beam = 160.0
    frame_parts: list[bd.Solid] = []
    for sy in (-1.0, 1.0):
        for z_rail in (0.0, H - beam):
            frame_parts.append(
                bd.Pos(0.0, sy * (W / 2.0 - beam / 2.0), z_rail)
                * bd.Box(L, beam, beam, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
            )
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            frame_parts.append(
                bd.Pos(sx * (L / 2.0 - beam / 2.0), sy * (W / 2.0 - beam / 2.0), 0.0)
                * bd.Box(beam, beam, H, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
            )
        for z_rail in (0.0, H - beam):
            frame_parts.append(
                bd.Pos(sx * (L / 2.0 - beam / 2.0), 0.0, z_rail)
                * bd.Box(beam, W, beam, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
            )

    # Signature EV Cyan charge-status light strip running along upper side walls AND bold roof bars
    ev_strips = [
        bd.Pos(0.0, sy * (W / 2.0 + 5.0), H - 460.0)
        * bd.Box(L - 560.0, 36.0, 150.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
        for sy in (-1.0, 1.0)
    ] + [
        bd.Pos(0.0, sy * (W / 2.0 - 440.0), H - 15.0)
        * bd.Box(L - 620.0, 340.0, 65.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
        for sy in (-1.0, 1.0)
    ]

    # Compact central liquid-cooling thermal radiator pack on roof (leaves bright pearl-white + cyan roof visible!)
    cooler = bd.Pos(0.0, 0.0, H - 20.0) * bd.Box(
        L - 2_200.0,
        740.0,
        120.0,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )

    # Aft-end safety-orange High-Voltage DC automatic plug-in docking manifold
    hv_plug = bd.Pos(-(L / 2.0 - 10.0), 0.0, 520.0) * bd.Box(
        100.0,
        780.0,
        680.0,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )

    pack = core + cooler + hv_plug
    for p in frame_parts + ev_strips:
        pack = pack + p

    sol = pack.solids()[0]
    sol.label = "mw_battery_container"
    sol.material = _steel_mat(spec.COLOR_BATTERY_BODY, roughness=0.34)

    # Paint structural frame & roof cooler charcoal, status strip EV cyan, HV dock orange
    mat_frame = _steel_mat(spec.COLOR_BATTERY_FRAME, roughness=0.48)
    mat_cyan = _steel_mat(spec.COLOR_EV_CYAN, roughness=0.22)
    mat_hv = _steel_mat(spec.COLOR_HV_ORANGE, roughness=0.35)

    frame_faces = []
    cyan_faces = []
    hv_faces = []
    for f in sol.faces():
        bb = f.bounding_box()
        c = f.center()
        if bb.max.X <= -(L / 2.0 - 30.0) and abs(c.Y) < 420.0 and 480.0 <= c.Z <= 1_240.0:
            hv_faces.append(f)
        elif (
            (
                (bb.min.Y >= W / 2.0 - 15.0 or bb.max.Y <= -(W / 2.0 - 15.0))
                and H - 480.0 <= c.Z <= H - 290.0
                and abs(c.X) <= L / 2.0 - 240.0
            )
            or (
                bb.min.Z >= H - 20.0
                and W / 2.0 - 640.0 <= abs(c.Y) <= W / 2.0 - 240.0
                and abs(c.X) <= L / 2.0 - 280.0
            )
        ):
            cyan_faces.append(f)
        elif (
            (bb.min.Z >= H + 55.0 and abs(c.Y) <= 420.0)
            or bb.max.Z <= beam + 10.0
            or (bb.min.Z >= H - beam - 10.0 and (abs(c.Y) >= W / 2.0 - beam - 15.0 or abs(c.X) >= L / 2.0 - beam - 15.0))
            or abs(c.X) >= L / 2.0 - beam - 10.0
        ):
            frame_faces.append(f)

    if frame_faces:
        paint(sol, frame_faces, mat_frame)
    if cyan_faces:
        paint(sol, cyan_faces, mat_cyan)
    if hv_faces:
        paint(sol, hv_faces, mat_hv)

    return sol


def _build_battery_bay_structure() -> bd.Solid:
    """Protective deck coaming, corner cell-guide posts with flared entry tips, and HV busbars."""
    x0, x1 = spec.BATT_BAY_X0, spec.BATT_BAY_X1
    xc = 0.5 * (x0 + x1)
    bay_l = x1 - x0
    bay_w = 2.0 * spec.BATT_BAY_HALF_W
    coam_h = 950.0
    wall = 300.0

    # Protective outer bay coaming sitting on main deck Z = 13,500
    outer = bd.Pos(xc, 0.0, spec.DECK_Z) * bd.Box(
        bay_l,
        bay_w,
        coam_h,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    inner = bd.Pos(xc, 0.0, spec.DECK_Z - 40.0) * bd.Box(
        bay_l - 2.0 * wall,
        bay_w - 2.0 * wall,
        coam_h + 120.0,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    frame = outer - inner

    # Structural cell-guide stanchion columns placed strictly in the gaps between containers!
    # Row X boundaries: -42,600 (aft edge), -36,300 (center divider), -30,000 (fwd edge)
    # Col Y boundaries: -8,700, -5,800, -2,900, 0, +2,900, +5,800, +8,700
    guide_xs = (-42_620.0, -36_300.0, -29_980.0)
    guide_ys = (-8_700.0, -5_800.0, -2_900.0, 0.0, 2_900.0, 5_800.0, 8_700.0)
    post_z0 = spec.BATT_BAY_FLOOR_Z + 10.0
    post_top = spec.BATT_TIER_ZS[1] + spec.ISO20_H + 220.0  # ~16,300 mm
    post_h = post_top - post_z0

    posts: list[bd.Solid] = []
    for gx in guide_xs:
        for gy in guide_ys:
            # 160 x 160 mm vertical steel H-guide column (strictly inside 242 mm X / 462 mm Y gaps!)
            post = bd.Pos(gx, gy, post_z0) * bd.Box(
                150.0,
                160.0,
                post_h,
                align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
            )
            posts.append(post)

    # Transverse structural catwalk tie-beams along aft, middle & fwd dividers at Z = DECK_Z + 50
    for gx in guide_xs:
        tie = bd.Pos(gx, 0.0, spec.DECK_Z + 40.0) * bd.Box(
            150.0,
            bay_w - 2.0 * wall + 80.0,
            240.0,
            align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
        )
        posts.append(tie)

    # Perimeter upper guard rails along port & starboard outer edges of battery bay
    for sy in (-1.0, 1.0):
        top_rail = bd.Pos(xc, sy * (spec.BATT_BAY_HALF_W - 150.0), post_top - 180.0) * bd.Box(
            bay_l,
            180.0,
            180.0,
            align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
        )
        posts.append(top_rail)

    for p in posts:
        frame = frame + p

    sol = frame.solids()[0]
    sol.label = "battery_bay_gantry"
    sol.material = _steel_mat(spec.COLOR_BATTERY_FRAME, roughness=0.48)
    return sol


def _build_hv_busbars_and_mcs() -> bd.Compound:
    """High-Voltage safety-orange DC busbar trunking & Port/Starboard MCS Shore-Charging Stations."""
    mat_hv = _steel_mat(spec.COLOR_HV_ORANGE, roughness=0.36)
    mat_white = _steel_mat(spec.COLOR_SUPERSTRUCTURE, roughness=0.35)
    mat_dark = _steel_mat(spec.COLOR_BATTERY_FRAME, roughness=0.48)
    mat_cyan = _steel_mat(spec.COLOR_EV_CYAN, roughness=0.24)

    parts: list[bd.Shape] = []

    # 1. Twin overhead armored HV DC Busbar Bridges connecting Battery Bay (-43,100) to
    #    Aft Power Conversion & Switchboard House (-44,800) at Z = 13,850..14,250
    bus_parts: list[bd.Solid] = []
    # Main transverse collector busbar across aft face of battery bay coaming (X = -43,320)
    collector = bd.Pos(-43_340.0, 0.0, spec.DECK_Z + 280.0) * bd.Box(
        360.0,
        16_800.0,
        420.0,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    bus_parts.append(collector)
    # 4 heavy longitudinal HV DC feeder conduits bridging cleanly into superstructure front wall
    for y_feed in (-6_800.0, -2_400.0, 2_400.0, 6_800.0):
        feeder = bd.Pos(-44_050.0, y_feed, spec.DECK_Z + 330.0) * bd.Box(
            1_460.0,
            420.0,
            320.0,
            align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
        )
        bus_parts.append(feeder)
    # Support legs from collector down to main deck
    for y_leg in (-7_600.0, -3_800.0, 0.0, 3_800.0, 7_600.0):
        leg = bd.Pos(-43_340.0, y_leg, spec.DECK_Z) * bd.Box(
            260.0,
            200.0,
            300.0,
            align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
        )
        bus_parts.append(leg)

    bus_solid = bus_parts[0]
    for bp in bus_parts[1:]:
        bus_solid = bus_solid + bp
    bus_sol = bus_solid.solids()[0]
    bus_sol.label = "hv_dc_busbar_bridge"
    bus_sol.material = mat_hv
    parts.append(bus_sol)

    # 2. Port & Starboard Megawatt Charging System (MCS) Shore-Power Cabinets
    #    Positioned cleanly between Tier 1 (±9,160) and side guardrail (±10,950)!
    for sy, side in ((-1.0, "stbd"), (1.0, "port")):
        x_mcs = -47_200.0
        y_mcs = sy * 9_780.0
        cab = bd.Pos(x_mcs, y_mcs, spec.DECK_Z) * bd.Box(
            3_200.0,
            980.0,
            2_550.0,
            align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
        )
        # Safety-orange automated shore-power cable reel drum (outboard max Y = 10,450 < guardrail ~10,980!)
        reel = (
            bd.Pos(x_mcs, y_mcs + sy * 560.0, spec.DECK_Z + 1_250.0)
            * bd.Rot(90.0, 0.0, 0.0)
            * bd.Cylinder(radius=580.0, height=200.0)
        )
        # Horizontal HV conduit connecting MCS cabinet inboard toward Tier 1 (stops at ±9,200 -> 40 mm gap!)
        conduit = bd.Pos(x_mcs, y_mcs - sy * 535.0, spec.DECK_Z + 520.0) * bd.Box(
            600.0,
            90.0,
            380.0,
            align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
        )
        # Upper EV status visor strip
        visor = bd.Pos(x_mcs, y_mcs + sy * 515.0, spec.DECK_Z + 2_200.0) * bd.Box(
            2_800.0,
            60.0,
            180.0,
            align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
        )
        mcs = (cab + reel + conduit + visor).solids()[0]
        mcs.label = f"mcs_shore_charger_{side}"
        mcs.material = mat_white

        # Paint reel & conduit HV orange, visor EV cyan, base dark
        o_faces = []
        c_faces = []
        d_faces = []
        for f in mcs.faces():
            c = f.center()
            if c.Z >= spec.DECK_Z + 2_180.0 and abs(c.Y) >= abs(y_mcs) + 470.0:
                c_faces.append(f)
            elif abs(c.Y) >= abs(y_mcs) + 505.0 or abs(c.Y) <= abs(y_mcs) - 505.0:
                o_faces.append(f)
            elif c.Z <= spec.DECK_Z + 200.0:
                d_faces.append(f)
        if o_faces:
            paint(mcs, o_faces, mat_hv)
        if c_faces:
            paint(mcs, c_faces, mat_cyan)
        if d_faces:
            paint(mcs, d_faces, mat_dark)
        parts.append(mcs)

    return bd.Compound(children=parts, label="hv_bus_and_mcs")


def _build_azipod(y_pod: float, side: str) -> bd.Solid:
    """One pulling-type 360-deg Azimuthing Electric Propulsion Pod centered at (AZIPOD_X, y_pod)."""
    xc = spec.AZIPOD_X
    z_axis = spec.AZIPOD_AXIS_Z
    z_top = spec.AZIPOD_MOUNT_Z - 20.0  # 20 mm azimuth seal gap below hull bossing (5,100)

    # 1. Circular azimuth slewing collar flange at top of strut
    collar = bd.Pos(xc, y_pod, z_top - 360.0) * bd.Cylinder(
        radius=1_280.0,
        height=360.0,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )

    # 2. Streamlined NACA-like elliptical vertical strut fin (fits cleanly inside R=1,280 collar)
    strut_pts = [
        (xc + 1_160.0, y_pod),
        (xc + 480.0, y_pod + 500.0),
        (xc - 580.0, y_pod + 430.0),
        (xc - 1_180.0, y_pod),
        (xc - 580.0, y_pod - 430.0),
        (xc + 480.0, y_pod - 500.0),
    ]
    strut_wire = bd.Wire([bd.Edge.make_spline([bd.Vector(x, y, z_axis) for x, y in strut_pts], periodic=True)])
    strut_face = bd.Face(strut_wire)
    if strut_face.normal_at().Z < 0:
        strut_face = -strut_face
    strut = bd.extrude(strut_face, amount=(z_top - 340.0) - z_axis)

    # 3. Smooth hydrodynamic torpedo electric motor nacelle (revolved spline along X)
    #    Spans xc - 3,300 (aft tapered tailcone) to xc + 2,900 (forward propeller boss)
    pod_pts = [
        bd.Vector(xc - 3_300.0, 0.0, 0.0),
        bd.Vector(xc - 2_750.0, 480.0, 0.0),
        bd.Vector(xc - 1_700.0, 860.0, 0.0),
        bd.Vector(xc, 980.0, 0.0),
        bd.Vector(xc + 1_550.0, 920.0, 0.0),
        bd.Vector(xc + 2_650.0, 620.0, 0.0),
        bd.Vector(xc + 2_900.0, 420.0, 0.0),
        bd.Vector(xc + 2_900.0, 0.0, 0.0),
    ]
    pod_curve = bd.Edge.make_spline(pod_pts[:-1])
    front_cap = bd.Edge.make_line(pod_pts[-2], pod_pts[-1])
    axis_edge = bd.Edge.make_line(pod_pts[-1], pod_pts[0])
    pod_face = bd.Face(bd.Wire([pod_curve, front_cap, axis_edge]))
    nacelle = bd.Pos(0.0, y_pod, z_axis) * bd.revolve(pod_face, axis=bd.Axis.X, revolution_arc=360.0)

    # Lower hydrodynamic anti-vortex stabilizing fin under pod
    fin = bd.Pos(xc - 700.0, y_pod, z_axis - 1_380.0) * bd.Box(
        2_400.0,
        220.0,
        620.0,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )

    # 4. Forward Pulling 4-Blade Skewed Nickel-Aluminum Bronze Propeller (X = xc + 3,080)
    x_prop = xc + 3_080.0
    hub = (
        bd.Pos(x_prop - 240.0, y_pod, z_axis)
        * bd.Rot(0.0, 90.0, 0.0)
        * bd.Cylinder(radius=430.0, height=580.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    )
    spinner = (
        bd.Pos(x_prop + 340.0, y_pod, z_axis)
        * bd.Rot(0.0, 90.0, 0.0)
        * bd.Cone(bottom_radius=430.0, top_radius=60.0, height=620.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    )

    # 4 pitched airfoil-like marine propeller blades (R = 1,900 mm -> Ø3,800 mm!)
    r_tip = spec.AZIPOD_PROP_D / 2.0
    blades: list[bd.Solid] = []
    # Single pitched elliptical blade built radially along +Z, pitched 28 deg around Z, then rotated 0/90/180/270 around X
    b_root = bd.Plane.XY.offset(360.0) * bd.Rot(0.0, 0.0, 36.0) * bd.Ellipse(220.0, 70.0)
    b_mid = bd.Plane.XY.offset(1_220.0) * bd.Rot(0.0, 0.0, 26.0) * bd.Ellipse(520.0, 52.0)
    b_tip = bd.Plane.XY.offset(r_tip) * bd.Rot(0.0, 0.0, 18.0) * bd.Ellipse(260.0, 28.0)
    one_blade = bd.loft([b_root, b_mid, b_tip], ruled=False)
    for k in range(4):
        bl = bd.Pos(x_prop + 50.0, y_pod, z_axis) * bd.Rot(k * 90.0 + 22.0, 0.0, 0.0) * one_blade
        blades.append(bl)

    pod_all = collar + strut + nacelle + fin + hub + spinner
    for bl in blades:
        pod_all = pod_all + bl

    sol = pod_all.solids()[0]
    sol.label = f"azipod_{side}"
    sol.material = _steel_mat(spec.COLOR_HULL_NAVY, roughness=0.38)

    # Paint propeller & spinner warm nickel-aluminum bronze; collar EV cyan
    mat_bronze = metals.bronze()
    mat_bronze.pbr = mat_bronze.pbr.override(roughness=0.40, metalness=0.82)
    mat_cyan = _steel_mat(spec.COLOR_EV_CYAN, roughness=0.25)

    # Select propeller blades + hub + spinner ONLY (exclude nacelle whose min.X = xc - 3,300!)
    prop_faces = [f for f in sol.faces() if f.bounding_box().min.X >= x_prop - 360.0]
    collar_faces = [f for f in sol.faces() if f.bounding_box().min.Z >= z_top - 380.0]
    if prop_faces:
        paint(sol, prop_faces, mat_bronze)
    if collar_faces:
        paint(sol, collar_faces, mat_cyan)
    return sol


def _build_bow_thrusters() -> bd.Compound:
    """Twin electric bow thruster drive pods & 4-blade bronze impellers inside forward hull tunnels."""
    mat_bronze = metals.bronze()
    mat_bronze.pbr = mat_bronze.pbr.override(roughness=0.28)
    mat_dark = _steel_mat(spec.COLOR_DARK_STEEL, roughness=0.45)

    units: list[bd.Shape] = []
    r_imp = spec.BOW_THRUSTER_R - 80.0  # 820 mm radius -> 80 mm radial clearance inside Ø1,800 tunnel

    for idx, bx in enumerate(spec.BOW_THRUSTER_XS, start=1):
        # Compact submersible electric motor hub centered at (bx, 0, BOW_THRUSTER_Z), axis along Y
        hub = (
            bd.Pos(bx, 0.0, spec.BOW_THRUSTER_Z)
            * bd.Rot(90.0, 0.0, 0.0)
            * bd.Cylinder(radius=250.0, height=1_050.0)
        )
        # 4 pitched Kaplan impeller blades radially in XZ plane around Y axis
        b0 = bd.Plane.XY.offset(210.0) * bd.Rot(0.0, 0.0, 28.0) * bd.Ellipse(130.0, 34.0)
        b1 = bd.Plane.XY.offset(r_imp) * bd.Rot(0.0, 0.0, 20.0) * bd.Ellipse(190.0, 22.0)
        one_b = bd.loft([b0, b1], ruled=True)
        # Rotate blade into XZ plane (around Y axis)
        unit = hub
        for k in range(4):
            bl = (
                bd.Pos(bx, 0.0, spec.BOW_THRUSTER_Z)
                * bd.Rot(0.0, k * 90.0, 0.0)
                * bd.Rot(0.0, 0.0, 90.0)
                * one_b
            )
            unit = unit + bl

        sol = unit.solids()[0]
        sol.label = f"bow_thruster_{idx}"
        sol.material = mat_bronze
        hub_faces = [
            f
            for f in sol.faces()
            if (f.center().X - bx) ** 2 + (f.center().Z - spec.BOW_THRUSTER_Z) ** 2 <= 270.0**2
        ]
        if hub_faces:
            paint(sol, hub_faces, mat_dark)
        units.append(sol)

    return bd.Compound(children=units, label="bow_thrusters")


def build_ev_powertrain_parts() -> tuple[bd.Compound, bd.Solid, bd.Solid]:
    """Build fixed battery bay/MCS/thrusters compound plus port & stbd Azipod solids for jointing."""
    # 1. Battery Bay Gantry + 24 swappable 20-ft MW Battery Containers (shared B-rep placement!)
    gantry = _build_battery_bay_structure()
    pack_proto = _build_iso_battery_pack()

    packs: list[bd.Shape] = []
    for t_idx, tz in enumerate(spec.BATT_TIER_ZS, start=1):
        for r_idx, rx in enumerate(spec.BATT_ROW_XS, start=1):
            for c_idx, cy in enumerate(spec.BATT_COL_YS, start=1):
                placed = bd.Pos(rx, cy, tz) * pack_proto
                placed.label = f"battery_t{t_idx}_r{r_idx}_c{c_idx}"
                packs.append(placed)

    batt_bay = bd.Compound(children=[gantry] + packs, label="swappable_battery_bay")
    hv_mcs = _build_hv_busbars_and_mcs()
    bow_thrusters = _build_bow_thrusters()

    fixed_ev = bd.Compound(
        children=[batt_bay, hv_mcs, bow_thrusters],
        label="ev_fixed_systems",
    )

    azipod_port = _build_azipod(+spec.AZIPOD_Y, "port")
    azipod_stbd = _build_azipod(-spec.AZIPOD_Y, "stbd")
    return fixed_ev, azipod_port, azipod_stbd


@model
def ev_powertrain() -> bd.Compound:
    """Standalone EV powertrain assembly: 24 MW battery bay, MCS chargers, Azipods, bow thrusters."""
    fixed_ev, azipod_port, azipod_stbd = build_ev_powertrain_parts()

    # Anchor Azipod azimuth steering joints onto the fixed gantry reference for standalone preview
    anchor = fixed_ev.children[0].children[0]  # battery_bay_gantry
    j_port = bd.RevoluteJoint(
        "azipod_port_steer",
        anchor,
        axis=bd.Axis((spec.AZIPOD_X, +spec.AZIPOD_Y, spec.AZIPOD_MOUNT_Z), (0.0, 0.0, 1.0)),
        angular_range=(-90.0, 90.0),
    )
    bd.RigidJoint("azipod_port_steer", azipod_port, j_port.location)
    j_port.connect_to(azipod_port.joints["azipod_port_steer"], angle=0.0)

    j_stbd = bd.RevoluteJoint(
        "azipod_stbd_steer",
        anchor,
        axis=bd.Axis((spec.AZIPOD_X, -spec.AZIPOD_Y, spec.AZIPOD_MOUNT_Z), (0.0, 0.0, 1.0)),
        angular_range=(-90.0, 90.0),
    )
    bd.RigidJoint("azipod_stbd_steer", azipod_stbd, j_stbd.location)
    j_stbd.connect_to(azipod_stbd.joints["azipod_stbd_steer"], angle=0.0)

    asm = bd.Compound(
        children=[fixed_ev, azipod_port, azipod_stbd],
        label="ev_powertrain",
    )
    mechanism_state(asm, "ahead", azipod_port_steer=0.0, azipod_stbd_steer=0.0)
    mechanism_state(asm, "crabbing_stbd", azipod_port_steer=75.0, azipod_stbd_steer=75.0)
    return configuration_sequence(
        asm,
        "azipod_test",
        [(0.0, "ahead"), (2.0, "crabbing_stbd"), (4.0, "ahead")],
    )


if __name__ == "__main__":
    ev_powertrain()
