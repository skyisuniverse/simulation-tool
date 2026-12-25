"""Non-rotating central zero-G spine of the Aurelia-1 Orbital Space Habitat.

Contains:
- Rotary Seal & Magnetic Bearing Stator Core (Z = -2,300 .. +2,300 mm)
- Zenith Multi-Port Docking Node (+Z) with 1 axial & 2 radial IDSS ports
- Twin High-Gain Ka-Band Parabolic Comms Dish Outriggers
- Counter-Rotating Momentum Compensation Flywheel Housing
- Nadir Microgravity Science & ECLSS Core (-Z) with 8 External Cryo Tanks & 4 RCS/Reboost Pods
- Earth-Facing 7-Window Geodesic Nadir Observation Cupola with Deployed MMOD Shutters
"""

import math

import build123d as bd
from cad import model

import spec


def _revolved_ring(pts_rz):
    """Revolve an anticlockwise (r, z) polygon 360 deg around the Z axis."""
    poly = bd.Face(bd.Wire.make_polygon([bd.Vector(r, 0.0, z) for r, z in pts_rz]))
    return bd.revolve(poly, axis=bd.Axis.Z, revolution_arc=360.0)


def _build_idss_port(label_prefix: str):
    """Build an IDSS-style spacecraft docking adapter along +Z from z=0 to z=IDSS_LENGTH."""
    # Main titanium barrel + base mounting flange + soft-capture guide ring (fused single solid)
    barrel_pts = [
        (spec.IDSS_INNER_R, 0.0),
        (spec.IDSS_OUTER_R, 0.0),
        (spec.IDSS_OUTER_R, 140.0),
        (780.0, 180.0),
        (780.0, 700.0),
        (860.0, 730.0),
        (860.0, 820.0),
        (680.0, 820.0),
        (680.0, 700.0),
        (spec.IDSS_INNER_R, 680.0),
    ]
    barrel = _revolved_ring(barrel_pts)

    # 3 inward-canted IDSS alignment guide petals sitting cleanly on z = 820
    petals = []
    for k in range(3):
        ang = k * 120.0 + 30.0
        # Trapezoidal petal extruded along Z from 820 to 950, centered at radius 790
        p = bd.Pos(0, 0, 820.0) * bd.Rot(0, 0, ang) * bd.Pos(790.0, 0, 0) * bd.Box(
            55.0, 340.0, 130.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
        )
        petals.append(p)
    body = barrel
    for p in petals:
        body = body + p
    body.label = f"{label_prefix}_ring"
    spec.apply_titanium_dark(body)

    # Thermal MLI wrap band around barrel waist (r = 780..815, z = 200..680)
    wrap = _revolved_ring([
        (780.0, 200.0),
        (815.0, 200.0),
        (815.0, 680.0),
        (780.0, 680.0),
    ])
    wrap.label = f"{label_prefix}_thermal_wrap"
    spec.apply_hull_white(wrap)

    # Recessed pressure hatch bulkhead (z = 160..230, r = 0..640) with central viewport hole
    hatch = bd.Pos(0, 0, 160.0) * (
        bd.Cylinder(spec.IDSS_INNER_R, 70.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
        - bd.Cylinder(180.0, 70.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    )
    hatch.label = f"{label_prefix}_hatch"
    spec.apply_titanium_light(hatch)

    # Central hatch viewport glass (10 mm clearance from 180 bore -> r=175, z=180..215)
    window = bd.Pos(0, 0, 180.0) * bd.Cylinder(
        175.0, 35.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    window.label = f"{label_prefix}_viewport"
    spec.apply_viewport_glass(window)

    return bd.Compound(children=[body, wrap, hatch, window], label=label_prefix)


def _build_comms_dish_assembly(azimuth_deg: float, label: str):
    """Build an angled CFRP outrigger boom and high-gain Ka-band parabolic dish."""
    # Mount starts cleanly on the Zenith comms collar outer wall at r = 2,620, z = 7,000
    r0, z0 = 2620.0, 7000.0
    r1, z1 = 4400.0, 8950.0
    dr, dz = r1 - r0, z1 - z0
    length = math.hypot(dr, dz)
    tilt_from_z = math.degrees(math.atan2(dr, dz))

    # Base mounting knuckle (sits flush on collar outer cylinder r = 2,620..2,740)
    base_pad = bd.Pos(r0, 0, z0) * bd.Box(
        120.0, 260.0, 260.0, align=(bd.Align.MIN, bd.Align.CENTER, bd.Align.CENTER)
    )
    # Trim inner face cleanly against collar cylinder r <= 2,620
    collar_cut = bd.Pos(0, 0, 6500.0) * bd.Cylinder(
        2620.0, 1000.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    base_pad = base_pad - collar_cut
    base_pad.label = f"{label}_mount"
    spec.apply_titanium_dark(base_pad)

    # Boom starts at r0 + 120 along the angled axis
    p_start = bd.Vector(r0 + 120.0, 0.0, z0)
    p_end = bd.Vector(r1, 0.0, z1)
    vec = p_end - p_start
    b_len = vec.length
    b_tilt = math.degrees(math.atan2(vec.X, vec.Z))

    boom = (
        bd.Pos(p_start.X, 0.0, p_start.Z)
        * bd.Rot(0.0, b_tilt, 0.0)
        * bd.Cylinder(75.0, b_len, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    )
    # Trim any tiny corner overlap with base_pad
    boom = boom - base_pad
    boom.label = f"{label}_boom"
    spec.apply_cfrp(boom)

    # Gimbal housing at tip
    gimbal = bd.Pos(r1, 0.0, z1) * bd.Sphere(160.0)
    boom = boom - gimbal
    gimbal.label = f"{label}_gimbal"
    spec.apply_titanium_dark(gimbal)

    # Parabolic reflector dish (D = 1,900 mm, focal depth 260 mm), smooth B-spline revolution
    dish_r = 950.0
    dish_depth = 260.0
    n_pts = 8
    outer_pts = [
        bd.Vector(80.0 + (i / n_pts) * (dish_r - 80.0), 0.0,
                  dish_depth * ((80.0 + (i / n_pts) * (dish_r - 80.0)) / dish_r) ** 2)
        for i in range(n_pts + 1)
    ]
    inner_pts = [bd.Vector(p.X, 0.0, p.Z + 30.0) for p in outer_pts]
    e_outer = bd.Edge.make_spline(outer_pts)
    e_rim = bd.Edge.make_line(outer_pts[-1], inner_pts[-1])
    e_inner = bd.Edge.make_spline(list(reversed(inner_pts)))
    e_hub = bd.Edge.make_line(inner_pts[0], outer_pts[0])
    dish_face = bd.Face(bd.Wire([e_outer, e_rim, e_inner, e_hub]))
    dish_raw = bd.revolve(dish_face, axis=bd.Axis.Z, revolution_arc=360.0)
    # Place dish 170 mm off gimbal along its pointing vector (angled 55 deg from +Z)
    aim_tilt = 55.0
    dish_loc = bd.Pos(r1, 0.0, z1) * bd.Rot(0.0, aim_tilt, 0.0) * bd.Pos(0.0, 0.0, 170.0)
    dish = dish_loc * dish_raw
    dish.label = f"{label}_reflector"
    spec.apply_hull_white(dish)

    # Gimbal neck connecting gimbal sphere to dish back
    neck = (
        bd.Pos(r1, 0.0, z1)
        * bd.Rot(0.0, aim_tilt, 0.0)
        * bd.Pos(0.0, 0.0, 145.0)
        * bd.Cylinder(75.0, 40.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    )
    neck = (neck - gimbal) - dish
    neck.label = f"{label}_neck"
    spec.apply_titanium_light(neck)

    # Central feed-horn mast & gold receiver cone
    feed = (
        dish_loc
        * bd.Pos(0.0, 0.0, 32.0)
        * bd.Cylinder(38.0, 520.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    )
    feed_cone = (
        dish_loc
        * bd.Pos(0.0, 0.0, 552.0)
        * bd.Cone(95.0, 55.0, 140.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    )
    feed = (feed + feed_cone) - dish
    feed.label = f"{label}_feed_horn"
    spec.apply_gold_mli(feed)

    rot = bd.Rot(0.0, 0.0, azimuth_deg)
    parts = [rot * p for p in (base_pad, boom, gimbal, neck, dish, feed)]
    return bd.Compound(children=parts, label=label)


def _build_cryo_tank_column(azimuth_deg: float, label: str):
    """Build a vertical pair of spherical O2/N2 cryogenic COPV tanks with titanium cradle."""
    r_hull = spec.NADIR_CORE_R
    r_tank_c = 3020.0
    tank_r = 520.0
    z_upper = -6720.0
    z_lower = -7840.0

    upper_tank = bd.Pos(r_tank_c, 0.0, z_upper) * bd.Sphere(tank_r)
    upper_tank.label = f"{label}_o2_tank"
    spec.apply_hull_white(upper_tank)

    lower_tank = bd.Pos(r_tank_c, 0.0, z_lower) * bd.Sphere(tank_r)
    lower_tank.label = f"{label}_n2_tank"
    spec.apply_gold_mli(lower_tank)

    # Titanium mounting spine hugging the hull cylinder at r = 2,400 and cupping both spheres cleanly
    spine_bar = bd.Pos(r_hull - 40.0, 0.0, z_lower - 260.0) * bd.Box(
        260.0, 320.0, (z_upper - z_lower) + 520.0,
        align=(bd.Align.MIN, bd.Align.CENTER, bd.Align.MIN),
    )
    # Subtract the nadir core cylinder and both spheres so all mating surfaces have 0.0 mm overlap!
    core_cyl = bd.Pos(0.0, 0.0, spec.NADIR_CORE_Z1 - 200.0) * bd.Cylinder(
        r_hull, abs(spec.NADIR_CORE_Z0 - spec.NADIR_CORE_Z1) + 400.0,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    cradle = spine_bar - [core_cyl, upper_tank, lower_tank]
    cradle.label = f"{label}_cradle"
    spec.apply_titanium_dark(cradle)

    # Feed manifold pipe between the two tanks
    pipe = bd.Pos(r_tank_c, 0.0, z_lower + tank_r) * bd.Cylinder(
        55.0, (z_upper - z_lower) - 2.0 * tank_r,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    pipe = pipe - [upper_tank, lower_tank]
    pipe.label = f"{label}_manifold"
    spec.apply_copper_accent(pipe)

    rot = bd.Rot(0.0, 0.0, azimuth_deg)
    return bd.Compound(children=[rot * p for p in (cradle, upper_tank, lower_tank, pipe)], label=label)


def _build_thruster_pod(azimuth_deg: float, label: str):
    """Build an orbital reboost & RCS vernier thruster pod mounted cleanly on Nadir Core."""
    r_hull = spec.NADIR_CORE_R
    z_pod = -7550.0

    # Fairing block starting inside r_hull and trimmed exactly to r >= r_hull
    fairing = bd.Pos(r_hull - 40.0, 0.0, z_pod) * bd.Box(
        680.0, 560.0, 740.0, align=(bd.Align.MIN, bd.Align.CENTER, bd.Align.CENTER)
    )
    core_cyl = bd.Pos(0.0, 0.0, spec.NADIR_CORE_Z1 - 200.0) * bd.Cylinder(
        r_hull, abs(spec.NADIR_CORE_Z0 - spec.NADIR_CORE_Z1) + 400.0,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    fairing = fairing - core_cyl
    fairing.label = f"{label}_housing"
    spec.apply_titanium_dark(fairing)

    # Twin main reboost thruster bells canted 22 deg outward & downward from bottom of fairing
    nozzles = []
    for y_off in (-150.0, 150.0):
        bell = (
            bd.Pos(r_hull + 360.0, y_off, z_pod - 370.0)
            * bd.Rot(0.0, 180.0 - 22.0, 0.0)
            * bd.Cone(80.0, 145.0, 280.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
        )
        bell = bell - fairing
        nozzles.append(bell)

    # Twin lateral attitude vernier nozzles on ±Y faces
    for sgn in (-1.0, 1.0):
        vernier = (
            bd.Pos(r_hull + 380.0, sgn * 280.0, z_pod + 120.0)
            * bd.Rot(-sgn * 90.0, 0.0, 0.0)
            * bd.Cone(42.0, 78.0, 140.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
        )
        nozzles.append(vernier)

    nozzle_union = nozzles[0]
    for n in nozzles[1:]:
        nozzle_union = nozzle_union + n
    nozzle_union.label = f"{label}_nozzles"
    spec.apply_titanium_light(nozzle_union)

    rot = bd.Rot(0.0, 0.0, azimuth_deg)
    return bd.Compound(children=[rot * fairing, rot * nozzle_union], label=label)


def _build_nadir_cupola():
    """Build an ISS-inspired 7-window geodesic Nadir Observation Cupola with open MMOD shutters."""
    z_top = spec.CUPOLA_ADAPTER_Z1   # -8,800 mm
    z_bot = spec.CUPOLA_TIP_Z        # -10,050 mm
    h = z_top - z_bot                # 1,250 mm
    r_top = spec.CUPOLA_BASE_R       # 1,850 mm (circumradius of hex base)
    r_bot = spec.CUPOLA_TOP_R        # 1,050 mm (circumradius of nadir hex face)
    wall = 120.0

    # Construct solid hexagonal frustum via loft of two regular hexagons
    def hex_face(radius, z_val):
        pts = [
            bd.Vector(radius * math.cos(math.radians(k * 60.0)),
                      radius * math.sin(math.radians(k * 60.0)),
                      z_val)
            for k in range(6)
        ]
        return bd.Face(bd.Wire.make_polygon(pts))

    outer_frustum = bd.loft([hex_face(r_top, z_top), hex_face(r_bot, z_bot)], ruled=True)
    inner_frustum = bd.loft(
        [hex_face(r_top - wall, z_top + 5.0), hex_face(r_bot - wall, z_bot + wall)],
        ruled=True,
    )
    shell = outer_frustum - inner_frustum

    # Cut nadir bottom central circular viewport (R = 700 mm)
    nadir_cut = bd.Pos(0.0, 0.0, z_bot - 50.0) * bd.Cylinder(
        700.0, wall + 120.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )

    # Cut 6 large side windows on the 6 sloped trapezoidal facets
    # Apothem of hexagon = R * cos(30°)
    cos30 = math.cos(math.radians(30.0))
    apothem_top = r_top * cos30
    apothem_bot = r_bot * cos30
    dr_apothem = apothem_top - apothem_bot
    slope_len = math.hypot(dr_apothem, h)
    # Outward normal of face k=0 (midpoint at azimuth 30 deg): tilted downward by atan2(dr, h)
    slope_angle = math.degrees(math.atan2(dr_apothem, h))

    cutters = [nadir_cut]
    glass_panes = []
    shutters = []

    for k in range(6):
        az = k * 60.0 + 30.0
        # Midpoint of sloped facet
        r_mid = 0.5 * (apothem_top + apothem_bot)
        z_mid = 0.5 * (z_top + z_bot)
        # Local frame at facet center: +Z pointing outward normal, +X tangential, +Y up along slope
        # For az=0 (+X face): normal is (cos(slope), 0, -sin(slope))
        # Using Rot(0, 0, az) * Pos(r_mid, 0, z_mid) * Rot(0, 90 + slope_angle, 0):
        # Local +Z points outward normal! Local +Y points tangential, Local -X points up along slope.
        facet_loc = (
            bd.Rot(0.0, 0.0, az)
            * bd.Pos(r_mid, 0.0, z_mid)
            * bd.Rot(0.0, 90.0 + slope_angle, 0.0)
        )
        win_h = slope_len * 0.62
        win_w = 880.0
        cut_box = facet_loc * bd.Box(win_h, win_w, 420.0)
        cutters.append(cut_box)

        # Recessed borosilicate window glass seated cleanly inside the cut aperture (gap 12 mm per edge)
        pane = facet_loc * bd.Pos(0.0, 0.0, -55.0) * bd.Box(win_h - 24.0, win_w - 24.0, 32.0)
        pane.label = f"cupola_side_glass_{k + 1}"
        spec.apply_viewport_glass(pane)
        glass_panes.append(pane)

        # Deployed external micrometeoroid protective shutter hinged outside base ring, flared open
        shutter_loc = (
            bd.Rot(0.0, 0.0, az)
            * bd.Pos(r_top + 55.0, 0.0, z_top - 75.0)
            * bd.Rot(0.0, 22.0, 0.0)
        )
        shutter = shutter_loc * bd.Box(
            win_h * 0.85, win_w + 40.0, 42.0,
            align=(bd.Align.MIN, bd.Align.CENTER, bd.Align.CENTER),
        )
        shutter.label = f"cupola_shutter_{k + 1}"
        spec.apply_hull_white(shutter)
        shutters.append(shutter)

    frame = shell - cutters
    frame.label = "cupola_titanium_frame"
    spec.apply_titanium_dark(frame)

    # Nadir bottom circular viewport glass (r = 685 mm -> 15 mm clearance to 700 mm bore)
    nadir_glass = bd.Pos(0.0, 0.0, z_bot + 35.0) * bd.Cylinder(
        685.0, 36.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    nadir_glass.label = "cupola_nadir_glass"
    spec.apply_viewport_glass(nadir_glass)

    # Top base flange ring joining cupola to adapter cleanly at z_top = -8,800
    base_ring = bd.Pos(0.0, 0.0, z_top - 70.0) * (
        bd.Cylinder(r_top + 40.0, 70.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
        - bd.Cylinder(r_top - 10.0, 70.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    )
    # Subtract frame so ring hugs outer hex with zero overlap
    base_ring = base_ring - outer_frustum
    base_ring.label = "cupola_mounting_ring"
    spec.apply_titanium_light(base_ring)

    return bd.Compound(
        children=[frame, base_ring, nadir_glass] + glass_panes + shutters,
        label="nadir_cupola",
    )


@model
def central_spine():
    """Build the complete non-rotating central zero-G spine assembly."""
    children = []

    # 1. Rotary Seal & Magnetic Bearing Stator Core (Z = -2,300 .. +2,300)
    stator_pts = [
        (spec.STATOR_R_INNER, -spec.STATOR_HALF_Z),
        (spec.STATOR_SEAL_R, -spec.STATOR_HALF_Z),
        (spec.STATOR_SEAL_R, -spec.STATOR_SEAL_Z_MIN),
        (spec.STATOR_R_OUTER, -spec.STATOR_SEAL_Z_MIN),
        (spec.STATOR_R_OUTER, spec.STATOR_SEAL_Z_MIN),
        (spec.STATOR_SEAL_R, spec.STATOR_SEAL_Z_MIN),
        (spec.STATOR_SEAL_R, spec.STATOR_HALF_Z),
        (spec.STATOR_R_INNER, spec.STATOR_HALF_Z),
    ]
    stator = _revolved_ring(stator_pts)
    stator.label = "rotary_seal_stator"
    spec.apply_titanium_light(stator)
    children.append(stator)

    # Gold MLI rotary seal shroud bands on upper & lower stator collars
    for sgn, name in ((1.0, "upper_seal_band"), (-1.0, "lower_seal_band")):
        z_a = sgn * (spec.STATOR_SEAL_Z_MIN + 30.0)
        z_b = sgn * (spec.STATOR_HALF_Z - 30.0)
        z_lo, z_hi = min(z_a, z_b), max(z_a, z_b)
        band = _revolved_ring([
            (spec.STATOR_SEAL_R, z_lo),
            (spec.STATOR_SEAL_R + 65.0, z_lo),
            (spec.STATOR_SEAL_R + 65.0, z_hi),
            (spec.STATOR_SEAL_R, z_hi),
        ])
        band.label = name
        spec.apply_gold_mli(band)
        children.append(band)

    # 2. Zenith Transition Adapter (Z = +2,300 .. +2,900)
    zenith_adapter = _revolved_ring([
        (spec.STATOR_R_INNER, spec.ZENITH_ADAPTER_Z0),
        (spec.STATOR_R_OUTER, spec.ZENITH_ADAPTER_Z0),
        (spec.ZENITH_NODE_R, spec.ZENITH_ADAPTER_Z1),
        (spec.ZENITH_NODE_R - 200.0, spec.ZENITH_ADAPTER_Z1),
    ])
    zenith_adapter.label = "zenith_transition_adapter"
    spec.apply_gold_mli(zenith_adapter)
    children.append(zenith_adapter)

    # 3. Zenith Multi-Port Docking Node Hull (Z = +2,900 .. +7,100) + Radial Docking Pads
    z_hull = _revolved_ring([
        (spec.ZENITH_NODE_R - 200.0, spec.ZENITH_NODE_Z0),
        (spec.ZENITH_NODE_R, spec.ZENITH_NODE_Z0),
        (spec.ZENITH_NODE_R, spec.ZENITH_NODE_Z1),
        (spec.ZENITH_NODE_R - 200.0, spec.ZENITH_NODE_Z1),
    ])
    # Fuse clean flat radial docking mounting bosses on ±Y at Z = RADIAL_DOCK_Z
    for sgn in (-1.0, 1.0):
        boss = (
            bd.Pos(0.0, sgn * (spec.ZENITH_NODE_R - 220.0), spec.RADIAL_DOCK_Z)
            * bd.Rot(-sgn * 90.0, 0.0, 0.0)
            * bd.Cylinder(
                spec.IDSS_OUTER_R + 40.0,
                spec.RADIAL_DOCK_PAD_Y - (spec.ZENITH_NODE_R - 220.0),
                align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
            )
        )
        z_hull = z_hull + boss
    # Bore through radial docking tunnels along Y
    y_bore = (
        bd.Pos(0.0, 0.0, spec.RADIAL_DOCK_Z)
        * bd.Rot(90.0, 0.0, 0.0)
        * bd.Cylinder(spec.IDSS_INNER_R, 2.0 * (spec.RADIAL_DOCK_PAD_Y + 50.0))
    )
    z_hull = z_hull - y_bore
    z_hull.label = "zenith_docking_node"
    spec.apply_hull_white(z_hull)
    children.append(z_hull)

    # Solar Truss Structural Collar around Zenith Node (Z = 5,300 .. 6,500, r = 2,400 .. 2,600)
    # Includes flat vertical mounting pads at x = ±2,600 for exact zero-overlap solar truss join!
    solar_collar_ring = _revolved_ring([
        (spec.ZENITH_NODE_R, spec.SOLAR_TRUSS_Z - spec.SOLAR_COLLAR_HALF_Z),
        (spec.SOLAR_COLLAR_R, spec.SOLAR_TRUSS_Z - spec.SOLAR_COLLAR_HALF_Z),
        (spec.SOLAR_COLLAR_R, spec.SOLAR_TRUSS_Z + spec.SOLAR_COLLAR_HALF_Z),
        (spec.ZENITH_NODE_R, spec.SOLAR_TRUSS_Z + spec.SOLAR_COLLAR_HALF_Z),
    ])
    # Add flat mounting boss pads at x = ±SOLAR_COLLAR_R spanning the truss cross-section
    for sgn in (-1.0, 1.0):
        pad = bd.Pos(sgn * (spec.ZENITH_NODE_R + 20.0), 0.0, spec.SOLAR_TRUSS_Z) * bd.Box(
            spec.SOLAR_COLLAR_R - spec.ZENITH_NODE_R - 20.0,
            2.0 * (spec.SOLAR_TRUSS_HALF + 80.0),
            2.0 * (spec.SOLAR_TRUSS_HALF + 80.0),
            align=(bd.Align.MIN if sgn > 0 else bd.Align.MAX, bd.Align.CENTER, bd.Align.CENTER),
        )
        solar_collar_ring = solar_collar_ring + pad
    # Trim inside radius cleanly at ZENITH_NODE_R so 0.0 mm overlap with zenith_docking_node
    inner_trim = bd.Pos(0.0, 0.0, spec.ZENITH_NODE_Z0) * bd.Cylinder(
        spec.ZENITH_NODE_R, spec.ZENITH_NODE_Z1 - spec.ZENITH_NODE_Z0,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    solar_collar_ring = solar_collar_ring - inner_trim
    solar_collar_ring.label = "solar_truss_collar"
    spec.apply_titanium_dark(solar_collar_ring)
    children.append(solar_collar_ring)

    # Comms Gantry Collar at top of Zenith Node (Z = 6,850 .. 7,100, r = 2,400 .. 2,620)
    comms_collar = _revolved_ring([
        (spec.ZENITH_NODE_R, 6850.0),
        (2620.0, 6850.0),
        (2620.0, spec.ZENITH_NODE_Z1),
        (spec.ZENITH_NODE_R, spec.ZENITH_NODE_Z1),
    ])
    comms_collar.label = "comms_gantry_collar"
    spec.apply_titanium_light(comms_collar)
    children.append(comms_collar)

    # Zenith Conical Bulkhead Cap (Z = 7,100 .. 7,800)
    zenith_cap = _revolved_ring([
        (spec.ZENITH_NODE_R - 200.0, spec.ZENITH_NODE_Z1),
        (spec.ZENITH_NODE_R, spec.ZENITH_NODE_Z1),
        (spec.ZENITH_CAP_TOP_R, spec.ZENITH_CAP_Z1),
        (spec.IDSS_INNER_R, spec.ZENITH_CAP_Z1),
    ])
    zenith_cap.label = "zenith_bulkhead_cap"
    spec.apply_hull_shell(zenith_cap)
    children.append(zenith_cap)

    # 3 IDSS Docking Ports (1 Zenith Axial + 2 Radial ±Y)
    idss_z = bd.Pos(0.0, 0.0, spec.ZENITH_CAP_Z1) * _build_idss_port("idss_zenith")
    idss_pos_y = (
        bd.Pos(0.0, spec.RADIAL_DOCK_PAD_Y, spec.RADIAL_DOCK_Z)
        * bd.Rot(-90.0, 0.0, 0.0)
        * _build_idss_port("idss_port_y_pos")
    )
    idss_neg_y = (
        bd.Pos(0.0, -spec.RADIAL_DOCK_PAD_Y, spec.RADIAL_DOCK_Z)
        * bd.Rot(90.0, 0.0, 0.0)
        * _build_idss_port("idss_port_y_neg")
    )
    children.extend([idss_z, idss_pos_y, idss_neg_y])

    # Twin Ka-Band High-Gain Communications Dishes (at 45° and 225°, clear of ±X solar & ±Y docking)
    children.append(_build_comms_dish_assembly(45.0, "comms_dish_alpha"))
    children.append(_build_comms_dish_assembly(225.0, "comms_dish_beta"))

    # 4. Nadir Transition Adapter (Z = -2,300 .. -2,900)
    nadir_adapter = _revolved_ring([
        (spec.STATOR_R_INNER, spec.NADIR_ADAPTER_Z1),
        (spec.NADIR_CORE_R, spec.NADIR_ADAPTER_Z1),
        (spec.STATOR_R_OUTER, spec.NADIR_ADAPTER_Z0),
        (spec.STATOR_R_INNER, spec.NADIR_ADAPTER_Z0),
    ])
    nadir_adapter.label = "nadir_transition_adapter"
    spec.apply_gold_mli(nadir_adapter)
    children.append(nadir_adapter)

    # 5. Counter-Rotating Momentum Compensation Flywheel Housing (Z = -2,900 .. -4,100)
    flywheel_housing = _revolved_ring([
        (2100.0, spec.FLYWHEEL_Z1),
        (spec.NADIR_CORE_R, spec.FLYWHEEL_Z1),
        (spec.FLYWHEEL_R_OUT, spec.FLYWHEEL_Z1 + 180.0),
        (spec.FLYWHEEL_R_OUT, spec.FLYWHEEL_Z0 - 180.0),
        (spec.NADIR_CORE_R, spec.FLYWHEEL_Z0),
        (2100.0, spec.FLYWHEEL_Z0),
    ])
    # Add 12 external radial flywheel cooling ribs cleanly onto the outer drum face
    fin_list = []
    for k in range(12):
        ang = k * 30.0
        fin = (
            bd.Rot(0.0, 0.0, ang)
            * bd.Pos(spec.FLYWHEEL_R_OUT - 30.0, 0.0, 0.5 * (spec.FLYWHEEL_Z0 + spec.FLYWHEEL_Z1))
            * bd.Box(160.0, 90.0, 760.0, align=(bd.Align.MIN, bd.Align.CENTER, bd.Align.CENTER))
        )
        fin_list.append(fin)
    for f in fin_list:
        flywheel_housing = flywheel_housing + f
    flywheel_housing.label = "momentum_flywheel_housing"
    spec.apply_titanium_dark(flywheel_housing)
    children.append(flywheel_housing)

    # 6. Nadir Microgravity Lab & ECLSS Service Core (Z = -4,100 .. -8,300)
    nadir_core = _revolved_ring([
        (spec.NADIR_CORE_R - 200.0, spec.NADIR_CORE_Z1),
        (spec.NADIR_CORE_R, spec.NADIR_CORE_Z1),
        (spec.NADIR_CORE_R, spec.NADIR_CORE_Z0),
        (spec.NADIR_CORE_R - 200.0, spec.NADIR_CORE_Z0),
    ])
    nadir_core.label = "nadir_science_eclss_core"
    spec.apply_hull_white(nadir_core)
    children.append(nadir_core)

    # Radiator Truss Structural Collar around Nadir Core (Z = -6,200 .. -5,000, r = 2,400 .. 2,600)
    rad_collar = _revolved_ring([
        (spec.NADIR_CORE_R, spec.RAD_TRUSS_Z - spec.RAD_COLLAR_HALF_Z),
        (spec.RAD_COLLAR_R, spec.RAD_TRUSS_Z - spec.RAD_COLLAR_HALF_Z),
        (spec.RAD_COLLAR_R, spec.RAD_TRUSS_Z + spec.RAD_COLLAR_HALF_Z),
        (spec.NADIR_CORE_R, spec.RAD_TRUSS_Z + spec.RAD_COLLAR_HALF_Z),
    ])
    for sgn in (-1.0, 1.0):
        pad = bd.Pos(0.0, sgn * (spec.NADIR_CORE_R + 20.0), spec.RAD_TRUSS_Z) * bd.Box(
            520.0,
            spec.RAD_COLLAR_R - spec.NADIR_CORE_R - 20.0,
            900.0,
            align=(bd.Align.CENTER, bd.Align.MIN if sgn > 0 else bd.Align.MAX, bd.Align.CENTER),
        )
        rad_collar = rad_collar + pad
    nadir_inner_trim = bd.Pos(0.0, 0.0, spec.NADIR_CORE_Z1) * bd.Cylinder(
        spec.NADIR_CORE_R, abs(spec.NADIR_CORE_Z0 - spec.NADIR_CORE_Z1),
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    rad_collar = rad_collar - nadir_inner_trim
    rad_collar.label = "radiator_truss_collar"
    spec.apply_titanium_dark(rad_collar)
    children.append(rad_collar)

    # 8 External Cryogenic Spherical Tanks (4 columns × 2 tiers at ±45°, ±135°)
    for idx, az in enumerate((45.0, 135.0, 225.0, 315.0), start=1):
        children.append(_build_cryo_tank_column(az, f"cryo_tank_bay_{idx}"))

    # 4 Orbital Reboost & RCS Thruster Quads (at 0°, 90°, 180°, 270°, Z = -7,550)
    for idx, az in enumerate((0.0, 90.0, 180.0, 270.0), start=1):
        children.append(_build_thruster_pod(az, f"rcs_reboost_pod_{idx}"))

    # 7. Lower Conical Adapter to Nadir Cupola (Z = -8,300 .. -8,800)
    cupola_adapter = _revolved_ring([
        (spec.CUPOLA_BASE_R - 180.0, spec.CUPOLA_ADAPTER_Z1),
        (spec.CUPOLA_BASE_R, spec.CUPOLA_ADAPTER_Z1),
        (spec.NADIR_CORE_R, spec.NADIR_CORE_Z1),
        (spec.NADIR_CORE_R - 200.0, spec.NADIR_CORE_Z1),
    ])
    cupola_adapter.label = "cupola_bulkhead_adapter"
    spec.apply_hull_shell(cupola_adapter)
    children.append(cupola_adapter)

    # 8. Earth-Facing 7-Window Geodesic Observation Cupola (Z = -8,800 .. -10,050)
    children.append(_build_nadir_cupola())

    result = bd.Compound(children=children, label="central_spine")
    bb = result.bounding_box()
    assert bb.min.Z < -10000.0 and bb.max.Z > 8700.0, f"Unexpected spine Z bounds: {bb}"
    return result


if __name__ == "__main__":
    central_spine()
