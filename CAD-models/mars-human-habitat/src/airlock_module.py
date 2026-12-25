"""ARES-IV Martian Surface Habitat — +X EVA Airlock, Suitports & -X Rover Docking Tunnel.

Builds:
  - +X Pressurized EVA Airlock cylinder saddle-mated cleanly to R_HULL_OUT, passing
    through the regolith shield collar with 4 mm radial clearance.
  - Interior perforated dust-trap airlock deck floor flush with Level 1 (Z = 2100).
  - Twin rear-entry Mars Suitport docking bays on +/-Y airlock flanks with sculpted
    docked EVA surface space suits (providing instant human scale).
  - Articulated outer EVA Pressure Hatch (`eva_hatch` RevoluteJoint, 0..95 deg outward).
  - External EVA grating porch with safety handrails, support legs, and footpads on Z = 0.
  - Articulated deployable Martian Boarding Ramp (`eva_ramp` RevoluteJoint, 0 deg deployed
    touching Z = 0 to 115 deg stowed near-vertical for dust storms).
  - -X Pressurized Rover / Expansion Docking Tunnel with NASA-IDS petaled berthing ring,
    support struts/footpads on Z = 0, and articulated Armored Dust Shutter
    (`rover_shutter` RevoluteJoint, 0 deg closed to 95 deg open canopy).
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


def _rounded_rect_face(width: float, height: float, radius: float, plane):
    """Build a rounded rectangle Face on the given build123d Plane."""
    with bd.BuildSketch(plane) as sk:
        bd.RectangleRounded(width, height, radius)
    return sk.sketch.face()


def _build_suitport_and_suit(side: float, idx: int):
    """Build one rear-entry Suitport docking pod and docked Mars EVA suit on side (+/-1 in Y)."""
    # Positioned on airlock flank at X = 5900, radially outside R_AIRLOCK_OUT = 1470
    x_c = 5900.0
    y_shell = side * (spec.R_AIRLOCK_OUT + 4.0)
    z_c = 3150.0

    # Docking port boss collar & protective overhead dust hood
    # Local outward direction is (0, side, 0)
    out_plane = bd.Plane(origin=(x_c, y_shell, z_c), z_dir=(0, side, 0), x_dir=(1, 0, 0))
    boss_outer = bd.extrude(_rounded_rect_face(760.0, 1080.0, 160.0, out_plane), 210.0)
    boss_inner = bd.extrude(
        _rounded_rect_face(620.0, 940.0, 120.0, out_plane.offset(60.0)), 170.0
    )
    # Trim inner face against airlock cylinder cleanly
    al_trim = (
        bd.Pos(spec.X_AIRLOCK_START, 0, spec.Z_AIRLOCK_AXIS)
        * bd.Rot(0, 90, 0)
        * bd.Cylinder(
            spec.R_AIRLOCK_OUT + 2.0,
            4000.0,
            align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
        )
    )
    collar = (boss_outer - boss_inner) - al_trim
    # Add angled overhead rain/dust visor canopy & lower astronaut donning stirrup platform
    canopy = (
        bd.Pos(x_c, y_shell + side * 340.0, z_c + 735.0)
        * bd.Box(860.0, 620.0, 55.0)
    )
    # Donning/doffing grated stirrup step directly under docked suit boots (Z = z_c - 958 .. z_c - 912)
    step_plate = (
        bd.Pos(x_c, y_shell + side * 520.0, z_c - 935.0)
        * bd.Box(720.0, 560.0, 44.0)
    )
    # Twin cantilevered support arms tying the stirrup step cleanly back to the airlock flank
    step_arm1 = bd.Pos(x_c - 280.0, y_shell + side * 240.0, z_c - 935.0) * bd.Box(70.0, 520.0, 58.0)
    step_arm2 = bd.Pos(x_c + 280.0, y_shell + side * 240.0, z_c - 935.0) * bd.Box(70.0, 520.0, 58.0)
    collar = (collar + canopy + step_plate + step_arm1 + step_arm2) - al_trim
    spec.apply_material(collar, "titanium", "titanium_dark", f"suitport_collar_{idx}")

    # Sculpted docked Mars EVA Space Suit (rear PLSS backpack seated cleanly outside collar at +220)
    y_plss = y_shell + side * 220.0
    # PLSS life-support backpack
    plss = bd.Pos(x_c, y_plss + side * 115.0, z_c + 90.0) * bd.Box(440.0, 210.0, 620.0)
    # Hard Upper Torso (HUT)
    y_torso = y_plss + side * 340.0
    torso = bd.Pos(x_c, y_torso, z_c + 90.0) * bd.Cylinder(225.0, 520.0)
    # Display & control chest pack
    chest = bd.Pos(x_c, y_torso + side * 215.0, z_c + 115.0) * bd.Box(240.0, 95.0, 190.0)
    # Waist / hip brief
    hip = bd.Pos(x_c, y_torso, z_c - 220.0) * bd.Cylinder(205.0, 170.0)
    # Twin articulated suit legs & boots
    legs = []
    for sx in (-115.0, 115.0):
        thigh = bd.Pos(x_c + sx, y_torso, z_c - 555.0) * bd.Cylinder(92.0, 500.0)
        boot = bd.Pos(x_c + sx, y_torso + side * 45.0, z_c - 845.0) * bd.Box(150.0, 270.0, 125.0)
        legs.extend([thigh, boot])
    # Twin suit arms at rest beside torso (X = +/-325 clears 244 mm waist belt cleanly)
    arms = []
    for sx in (-325.0, 325.0):
        arm = bd.Pos(x_c + sx, y_torso + side * 20.0, z_c + 10.0) * bd.Cylinder(72.0, 540.0)
        arms.append(arm)
    # Neck ring & helmet shell
    neck = bd.Pos(x_c, y_torso, z_c + 380.0) * bd.Cylinder(165.0, 60.0)
    helmet = bd.Pos(x_c, y_torso, z_c + 520.0) * bd.Sphere(165.0)

    suit_body = (plss + torso + chest + hip + legs + arms + neck + helmet) - collar
    spec.apply_material(suit_body, "hull_white", "suit_white", f"eva_suit_{idx}")

    # Gold-coated solar reflective helmet visor strictly proud of suit_body
    visor = (
        bd.Pos(x_c, y_torso + side * 42.0, z_c + 535.0) * bd.Sphere(138.0)
        - bd.Pos(x_c, y_torso, z_c + 520.0) * bd.Sphere(168.0)
    ) - suit_body
    parts = [collar, suit_body]
    if visor.solids():
        spec.apply_material(visor, "gold_mli", "mli_gold", f"eva_visor_{idx}")
        parts.append(visor)

    # Orange EVA safety collar ring wrapping cleanly outside waist/torso & trimmed against PLSS
    belt = (
        bd.Pos(x_c, y_torso, z_c - 155.0) * bd.Cylinder(244.0, 58.0)
        - bd.Pos(x_c, y_torso, z_c - 155.0) * bd.Cylinder(227.0, 70.0)
    ) - suit_body
    spec.apply_material(belt, "orange_coat", "safety_orange", f"eva_suit_stripe_{idx}")
    parts.append(belt)

    return bd.Compound(children=parts, label=f"suitport_bay_{idx}")


def _build_airlock_fixed_body():
    """Fixed pressurized +X EVA airlock hull, bulkhead, floor, suitports, and porch."""
    r_in = spec.R_AIRLOCK_IN
    r_out = spec.R_AIRLOCK_OUT
    z_ax = spec.Z_AIRLOCK_AXIS
    x0 = 3350.0  # Starts inside hull outer radius, then trimmed cleanly outside R_HULL_OUT
    x_end = spec.X_AIRLOCK_END

    # Pressure cylinder shell
    cyl_out = (
        bd.Pos(x0, 0, z_ax)
        * bd.Rot(0, 90, 0)
        * bd.Cylinder(r_out, x_end - x0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    )
    cyl_in = (
        bd.Pos(x0 - 20.0, 0, z_ax)
        * bd.Rot(0, 90, 0)
        * bd.Cylinder(r_in, x_end - x0 - 110.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    )
    # Trim saddle end cleanly flush outside R_HULL_OUT so zero overlap with pressure hull!
    hull_trim = bd.Pos(0, 0, 1000.0) * bd.Cylinder(
        spec.R_HULL_OUT + 1.0, 5000.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    # Cut EVA outer hatch opening in outer bulkhead (X = x_end - 160 .. x_end + 40)
    hatch_plane = bd.Plane(origin=(x_end - 180.0, 0, spec.Z_HATCH_CENTER), z_dir=(1, 0, 0), x_dir=(0, 1, 0))
    hatch_cut = bd.extrude(
        _rounded_rect_face(spec.HATCH_WIDTH, spec.HATCH_HEIGHT, 180.0, hatch_plane), 260.0
    )

    # Cut side oval apertures for rear-entry suitports? Keep small interior inspection recess
    shell = (cyl_out - cyl_in) - [hull_trim, hatch_cut]

    # Add 3 external circumferential stiffening rings cleanly clear of suitport canopies (X=5470..6330)
    rings = []
    for xr in (5150.0, 6520.0, 7290.0):
        ro = bd.Pos(xr, 0, z_ax) * bd.Rot(0, 90, 0) * bd.Cylinder(r_out + 68.0, 95.0)
        ri = bd.Pos(xr, 0, z_ax) * bd.Rot(0, 90, 0) * bd.Cylinder(r_out - 2.0, 115.0)
        rings.append(ro - ri)
    shell = shell + rings
    spec.apply_material(shell, "hull_white", "hull_white", "airlock_pressure_shell")

    # Outer hatch titanium frame bezel around doorway (X = x_end .. x_end + 36)
    bezel_pl = bd.Plane(origin=(x_end + 1.0, 0, spec.Z_HATCH_CENTER), z_dir=(1, 0, 0), x_dir=(0, 1, 0))
    bezel = bd.extrude(
        _rounded_rect_face(spec.HATCH_WIDTH + 150.0, spec.HATCH_HEIGHT + 150.0, 220.0, bezel_pl), 36.0
    ) - bd.extrude(
        _rounded_rect_face(spec.HATCH_WIDTH, spec.HATCH_HEIGHT, 180.0, bezel_pl.offset(-10.0)), 60.0
    )
    # Hinge knuckle clevises on +Y jamb edge outside door perimeter at Y = +615, X = x_end + 52
    knuckles = []
    for zk in (spec.Z_HATCH_CENTER - 520.0, spec.Z_HATCH_CENTER + 520.0):
        kn = bd.Pos(x_end + 52.0, 615.0, zk) * bd.Cylinder(32.0, 96.0)
        bridge = bd.Pos(x_end + 26.0, 615.0, zk) * bd.Box(48.0, 56.0, 84.0)
        knuckles.extend([kn, bridge])
    bezel = (bezel + knuckles) - shell
    spec.apply_material(bezel, "titanium", "titanium_dark", "airlock_hatch_frame")

    # Flat interior airlock deck floor flush with Level 1 (Z = 2000..2100)
    floor_box = bd.Pos((3980.0 + x_end - 130.0) / 2.0, 0, 2000.0) * bd.Box(
        (x_end - 130.0) - 3980.0,
        2.0 * r_in,
        100.0,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    # Intersect with inner bore cylinder (R_in - 3) so floor fits cleanly inside airlock cylinder!
    inner_clip = (
        bd.Pos(3900.0, 0, z_ax)
        * bd.Rot(0, 90, 0)
        * bd.Cylinder(r_in - 3.0, x_end - 3900.0 - 125.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    )
    airlock_floor = (floor_box & inner_clip) - hull_trim
    spec.apply_material(airlock_floor, "composite_matte", "deck_slate", "airlock_floor_grate")

    # External EVA Porch Platform (X = 7406..8750, Y = -960..+960, Z = 1950..2060)
    porch_len = spec.X_PORCH_END - (x_end + 6.0)
    porch_xc = x_end + 6.0 + porch_len / 2.0
    porch_deck = bd.Pos(porch_xc, 0, spec.Z_PORCH_TOP - 110.0) * bd.Box(
        porch_len, 1920.0, 110.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    # Add raised grip ribs on porch top surface
    porch_ribs = []
    for xr in range(int(x_end + 120), int(spec.X_PORCH_END - 80), 160):
        porch_ribs.append(
            bd.Pos(xr, 0, spec.Z_PORCH_TOP)
            * bd.Box(24.0, 1720.0, 10.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
        )
    porch = porch_deck + porch_ribs
    spec.apply_material(porch, "titanium", "titanium_dark", "eva_porch_deck")

    # Safety handrails along +/-Y edges of porch (Y = +/-925, clearing hatch swing completely!)
    rails = []
    for side in (-1.0, 1.0):
        ry = side * 925.0
        # 3 vertical stanchions
        for xs in (x_end + 80.0, porch_xc, spec.X_PORCH_END - 65.0):
            rails.append(
                bd.Pos(xs, ry, spec.Z_PORCH_TOP)
                * bd.Cylinder(24.0, 1020.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
            )
        # Top and mid horizontal rails
        for zr in (spec.Z_PORCH_TOP + 510.0, spec.Z_PORCH_TOP + 1000.0):
            rails.append(
                bd.Pos(porch_xc, ry, zr)
                * bd.Rot(0, 90, 0)
                * bd.Cylinder(24.0, porch_len - 130.0)
            )
    handrails = rails[0] + rails[1:]
    spec.apply_material(handrails, "orange_coat", "safety_orange", "eva_porch_handrails")

    # Under-airlock & porch support legs descending to ground footpads on Z = 0
    support_parts = []
    # Two pairs of support legs: under airlock barrel (X = 6840, between 6520 & 7290 rings) and porch (X = 8520)
    leg_specs = [
        ((6840.0, -960.0, 1985.0), (6840.0, -1120.0, 140.0), "airlock_leg_1"),
        ((6840.0, 960.0, 1985.0), (6840.0, 1120.0, 140.0), "airlock_leg_2"),
        ((8520.0, -780.0, spec.Z_PORCH_TOP - 110.0), (8520.0, -950.0, 140.0), "porch_leg_1"),
        ((8520.0, 780.0, spec.Z_PORCH_TOP - 110.0), (8520.0, 950.0, 140.0), "porch_leg_2"),
    ]
    porch_top_trim = bd.Pos(porch_xc, 0, spec.Z_PORCH_TOP - 110.0) * bd.Box(
        porch_len + 200.0, 2200.0, 300.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    porch_legs = []
    for p_top, p_bot, lbl in leg_specs:
        strut = _make_strut(p_bot, p_top, 55.0)
        # Trim any sliver penetrating the airlock shell or porch deck underside
        strut = strut - [
            bd.Pos(x0, 0, z_ax)
            * bd.Rot(0, 90, 0)
            * bd.Cylinder(r_out + 1.0, x_end - x0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)),
            porch_top_trim,
        ]
        pad = bd.Pos(p_bot[0], p_bot[1], 0.0) * bd.Cylinder(
            260.0, 75.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
        ) + bd.Pos(p_bot[0], p_bot[1], 75.0) * bd.Cone(
            260.0, 120.0, 68.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
        )
        leg_solid = strut + pad
        spec.apply_material(leg_solid, "titanium", "titanium_dark", lbl)
        support_parts.append(leg_solid)
        if lbl.startswith("porch_leg_"):
            porch_legs.append(leg_solid)

    # Cross tie beam cleanly mitered between the two front porch legs
    tie_porch = _make_strut((8520.0, -860.0, 1080.0), (8520.0, 860.0, 1080.0), 36.0) - porch_legs
    spec.apply_material(tie_porch, "aluminum", "hull_frame", "porch_cross_brace")
    support_parts.append(tie_porch)

    # Twin rear-entry Suitports & docked Mars EVA suits
    sp_starboard = _build_suitport_and_suit(-1.0, 1)
    sp_port = _build_suitport_and_suit(1.0, 2)

    return bd.Compound(
        children=[shell, bezel, airlock_floor, porch, handrails, *support_parts, sp_starboard, sp_port],
        label="eva_airlock_fixed",
    )


def _build_eva_hatch_door():
    """Articulated outer EVA Pressure Hatch built closed at X = X_AIRLOCK_END + 42."""
    x_door = spec.X_AIRLOCK_END + 42.0
    z_c = spec.Z_HATCH_CENTER
    pl = bd.Plane(origin=(x_door, 0, z_c), z_dir=(1, 0, 0), x_dir=(0, 1, 0))

    # Main pressure door leaf
    door = bd.extrude(
        _rounded_rect_face(spec.HATCH_WIDTH + 90.0, spec.HATCH_HEIGHT + 90.0, 195.0, pl), 64.0
    )
    # Recessed circular viewport cut cleanly all the way through 64 mm door leaf
    vp_cut = bd.Pos(x_door + 32.0, 0, z_c + 340.0) * bd.Rot(0, 90, 0) * bd.Cylinder(175.0, 200.0)
    door = door - vp_cut

    # External stiffener frame ribs & hinge arms straddling frame knuckles at (X_AIRLOCK_END + 52, 615)
    for zk in (z_c - 520.0, z_c + 520.0):
        for dz in (-74.0, 74.0):
            arm = bd.Pos(x_door + 26.0, 595.0, zk + dz) * bd.Box(48.0, 88.0, 38.0)
            door = door + arm
    # External viewport collar
    vp_ring = (
        bd.Pos(x_door + 64.0, 0, z_c + 340.0)
        * bd.Rot(0, 90, 0)
        * bd.Cylinder(215.0, 26.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
        - bd.Pos(x_door + 58.0, 0, z_c + 340.0)
        * bd.Rot(0, 90, 0)
        * bd.Cylinder(175.0, 40.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    )
    door = door + vp_ring
    spec.apply_material(door, "hull_white", "hull_white", "eva_hatch_leaf")

    # Armored fused silica hatch window (with 8 mm radial gap inside 175 mm bore)
    glass = (
        bd.Pos(x_door + 20.0, 0, z_c + 340.0)
        * bd.Rot(0, 90, 0)
        * bd.Cylinder(167.0, 28.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    )
    spec.apply_material(glass, "glass", "glass_silica", "eva_hatch_window")

    # Aerospace orange central locking handwheel & spokes
    wheel_x = x_door + 108.0
    rim = (
        bd.Pos(wheel_x, 0, z_c - 120.0) * bd.Rot(0, 90, 0) * bd.Cylinder(175.0, 28.0)
        - bd.Pos(wheel_x, 0, z_c - 120.0) * bd.Rot(0, 90, 0) * bd.Cylinder(138.0, 38.0)
    )
    hub = (
        bd.Pos(x_door + 64.0, 0, z_c - 120.0)
        * bd.Rot(0, 90, 0)
        * bd.Cylinder(44.0, 62.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    )
    spoke1 = bd.Pos(wheel_x, 0, z_c - 120.0) * bd.Box(24.0, 310.0, 28.0)
    spoke2 = bd.Pos(wheel_x, 0, z_c - 120.0) * bd.Box(24.0, 28.0, 310.0)
    wheel = rim + hub + spoke1 + spoke2
    spec.apply_material(wheel, "orange_coat", "safety_orange", "eva_hatch_wheel")

    return bd.Compound(children=[door, glass, wheel], label="eva_hatch_door")


def _build_eva_boarding_ramp():
    """Articulated deployable Martian boarding ramp built deployed touching Z = 0."""
    # Hinge pin centerline at (X_PORCH_END + 68, 0, Z_PORCH_TOP - 45) — clears porch across 0..115 deg
    hx = spec.X_PORCH_END + 68.0
    hz = spec.Z_PORCH_TOP - 45.0
    length = spec.RAMP_LENGTH
    width = spec.RAMP_WIDTH
    # Angle downward so ramp bottom toe lands flush at Z = 0.0 (matching landing footpads)
    ang_deg = math.degrees(math.asin((hz + 15.0) / length))

    # Build ramp in local frame from x = 0..length, top surface at z = +25, thickness 75 mm (z = -50..+25)
    deck = bd.Box(length, width, 75.0, align=(bd.Align.MIN, bd.Align.CENTER, bd.Align.CENTER))
    # Twin low boot/rover wheel side curbs starting at x = 200 (clears porch deck cleanly when stowed!)
    curbs = []
    for side in (-1.0, 1.0):
        curbs.append(
            bd.Pos(200.0, side * (width / 2.0 - 30.0), 37.5)
            * bd.Box(length - 320.0, 60.0, 140.0, align=(bd.Align.MIN, bd.Align.CENTER, bd.Align.MIN))
        )
    # Anti-slip Martian regolith traction cleats every 260 mm along ramp deck
    cleats = []
    for xc in range(220, int(length - 200), 260):
        cleats.append(
            bd.Pos(xc, 0, 37.5)
            * bd.Box(38.0, width - 160.0, 18.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
        )
    # Hinge barrel at local x = 0
    barrel = bd.Rot(90, 0, 0) * bd.Cylinder(38.0, width - 80.0)
    ramp_local = deck + curbs + cleats + barrel

    # Rotate downward by +ang_deg around +Y (Rot(0, +ang_deg, 0) tilts +X downward toward -Z!)
    ramp = bd.Pos(hx, 0, hz) * bd.Rot(0, ang_deg, 0) * ramp_local
    # Trim any tiny corner protruding below Z = 0 flat to Z = 0 so toe sits flush on Martian ground
    ground_trim = bd.Pos(hx + length / 2.0, 0, -250.0) * bd.Box(length + 800.0, width + 400.0, 500.0)
    ramp = ramp - ground_trim
    spec.apply_material(ramp, "titanium", "hull_frame", "eva_ramp_deck")

    # Safety orange side stripe rails along top of ramp curbs
    stripes = []
    for side in (-1.0, 1.0):
        stripes.append(
            bd.Pos(240.0, side * (width / 2.0 - 30.0), 178.0)
            * bd.Box(length - 400.0, 56.0, 26.0, align=(bd.Align.MIN, bd.Align.CENTER, bd.Align.MIN))
        )
    stripe_solid = bd.Pos(hx, 0, hz) * bd.Rot(0, ang_deg, 0) * (stripes[0] + stripes[1])
    spec.apply_material(stripe_solid, "orange_coat", "safety_orange", "eva_ramp_stripes")

    return bd.Compound(children=[ramp, stripe_solid], label="eva_boarding_ramp")


def _build_rover_dock_fixed():
    """Fixed -X Pressurized Rover / Expansion Docking Tunnel & NASA-IDS Petaled Collar."""
    r_in = spec.R_DOCK_IN
    r_out = spec.R_DOCK_OUT
    z_ax = spec.Z_DOCK_AXIS
    x_start = -3350.0
    x_end = spec.X_DOCK_END  # -6550

    cyl_out = (
        bd.Pos(x_start, 0, z_ax)
        * bd.Rot(0, -90, 0)
        * bd.Cylinder(r_out, abs(x_end - x_start), align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    )
    cyl_in = (
        bd.Pos(x_start + 20.0, 0, z_ax)
        * bd.Rot(0, -90, 0)
        * bd.Cylinder(r_in, abs(x_end - x_start) + 40.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    )
    hull_trim = bd.Pos(0, 0, 1000.0) * bd.Cylinder(
        spec.R_HULL_OUT + 1.0, 5000.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    shell = (cyl_out - cyl_in) - hull_trim

    # External structural stiffener rings outside regolith shield
    for xr in (-5200.0, -5900.0):
        ro = bd.Pos(xr, 0, z_ax) * bd.Rot(0, 90, 0) * bd.Cylinder(r_out + 60.0, 85.0)
        ri = bd.Pos(xr, 0, z_ax) * bd.Rot(0, 90, 0) * bd.Cylinder(r_out - 2.0, 105.0)
        shell = shell + (ro - ri)
    spec.apply_material(shell, "hull_white", "hull_white", "rover_tunnel_shell")

    # Gold MLI flexible bellows collar band between X = -5300 and -5800
    mli = (
        bd.Pos(-5550.0, 0, z_ax) * bd.Rot(0, 90, 0) * bd.Cylinder(r_out + 32.0, 440.0)
        - bd.Pos(-5550.0, 0, z_ax) * bd.Rot(0, 90, 0) * bd.Cylinder(r_out + 2.0, 460.0)
    )
    spec.apply_material(mli, "gold_mli", "mli_gold", "rover_tunnel_mli")

    # NASA-IDS-style Androgynous Petaled Berthing Collar at X = x_end .. x_end - 220
    collar_ring = (
        bd.Pos(x_end, 0, z_ax)
        * bd.Rot(0, -90, 0)
        * bd.Cylinder(r_out + 75.0, 145.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
        - bd.Pos(x_end + 10.0, 0, z_ax)
        * bd.Rot(0, -90, 0)
        * bd.Cylinder(r_in - 30.0, 170.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    )
    # 3 symmetric trapezoidal capture guide petals projecting outward toward -X
    petals = []
    for deg in (0.0, 120.0, 240.0):
        # Place on ring around X-axis (rotation about X)
        p_rad = math.radians(deg + 30.0)
        py = (r_in + 35.0) * math.cos(p_rad)
        pz = z_ax + (r_in + 35.0) * math.sin(p_rad)
        pl = bd.Plane(
            origin=(x_end - 145.0, py, pz),
            z_dir=(-1, 0, 0),
            x_dir=(0, -math.sin(p_rad), math.cos(p_rad)),
        )
        petal = bd.extrude(
            _rounded_rect_face(340.0, 70.0, 18.0, pl), 135.0
        )
        petals.append(petal)

    # Top center hinge clevis for the articulated dust shutter (straddled by shutter arms at Y=+/-180)
    shutter_clevis = bd.Pos(x_end - 220.0, 0, z_ax + r_out + 62.0) * bd.Box(150.0, 220.0, 82.0)
    collar = collar_ring + petals + shutter_clevis
    spec.apply_material(collar, "titanium", "titanium_dark", "rover_berthing_collar")

    # Interior recessed elastomeric pressure seal & closed inner iris bulkhead at X = x_end + 40
    inner_door = (
        bd.Pos(x_end + 80.0, 0, z_ax) * bd.Rot(0, 90, 0) * bd.Cylinder(r_in - 5.0, 60.0)
    )
    spec.apply_material(inner_door, "aluminum", "hull_frame", "rover_inner_bulkhead")

    # Twin under-tunnel support legs descending to ground footpads on Z = 0
    leg_parts = []
    for idx, side in enumerate((-1.0, 1.0)):
        # Bottom of tunnel at Y = side * 780 is Z = 3100 - sqrt(1200^2 - 780^2) = 3100 - 912 = 2188
        p_top = (-6050.0, side * 780.0, 2186.0)
        p_bot = (-6050.0, side * 980.0, 140.0)
        st = _make_strut(p_bot, p_top, 55.0)
        st = st - (
            bd.Pos(x_start, 0, z_ax)
            * bd.Rot(0, -90, 0)
            * bd.Cylinder(r_out + 1.0, abs(x_end - x_start), align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
        )
        pad = bd.Pos(p_bot[0], p_bot[1], 0.0) * bd.Cylinder(
            260.0, 75.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
        ) + bd.Pos(p_bot[0], p_bot[1], 75.0) * bd.Cone(
            260.0, 120.0, 68.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
        )
        leg = st + pad
        spec.apply_material(leg, "titanium", "titanium_dark", f"dock_support_leg_{idx + 1}")
        leg_parts.append(leg)

    cross = _make_strut((-6050.0, -870.0, 1080.0), (-6050.0, 870.0, 1080.0), 36.0) - leg_parts
    spec.apply_material(cross, "aluminum", "hull_frame", "dock_cross_brace")

    return bd.Compound(
        children=[shell, mli, collar, inner_door, *leg_parts, cross],
        label="rover_dock_fixed",
    )


def _build_rover_dust_shutter():
    """Articulated Armored Dust Shutter protecting the -X rover berthing collar."""
    x_shutter = spec.X_DOCK_END - 300.0  # -6850: clears capture petals (-6830) by 20 mm
    z_ax = spec.Z_DOCK_AXIS
    r_sh = spec.R_DOCK_OUT + 45.0

    disk = (
        bd.Pos(x_shutter, 0, z_ax)
        * bd.Rot(0, -90, 0)
        * bd.Cylinder(r_sh, 58.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    )
    # External stiffening cross-ribs & twin outer hinge arms straddling center clevis (Y = +/-165)
    rib1 = bd.Pos(x_shutter - 72.0, 0, z_ax) * bd.Box(32.0, r_sh * 1.72, 85.0)
    rib2 = bd.Pos(x_shutter - 72.0, 0, z_ax) * bd.Box(32.0, 85.0, r_sh * 1.72)
    arm_l = bd.Pos(x_shutter - 18.0, -165.0, z_ax + r_sh + 15.0) * bd.Box(90.0, 72.0, 110.0)
    arm_r = bd.Pos(x_shutter - 18.0, 165.0, z_ax + r_sh + 15.0) * bd.Box(90.0, 72.0, 110.0)
    shutter = disk + rib1 + rib2 + arm_l + arm_r
    spec.apply_material(shutter, "titanium", "hull_frame", "rover_dust_shutter_plate")

    # High-visibility orange docking target ring cleanly proud of cross-ribs (X = x_shutter - 100)
    target = (
        bd.Pos(x_shutter - 100.0, 0, z_ax) * bd.Rot(0, 90, 0) * bd.Cylinder(440.0, 16.0)
        - bd.Pos(x_shutter - 100.0, 0, z_ax) * bd.Rot(0, 90, 0) * bd.Cylinder(355.0, 26.0)
    )
    spec.apply_material(target, "orange_coat", "safety_orange", "rover_dock_target_ring")

    return bd.Compound(children=[shutter, target], label="rover_dust_shutter")


@model
def airlock_module():
    """Complete articulated +X EVA Airlock, Twin Suitports, Boarding Ramp & -X Rover Dock."""
    al_fixed = _build_airlock_fixed_body()
    hatch = _build_eva_hatch_door()
    ramp = _build_eva_boarding_ramp()
    dock_fixed = _build_rover_dock_fixed()
    shutter = _build_rover_dust_shutter()

    # Connect articulated joints BEFORE putting children into the returned Compound
    # 1. EVA Outer Pressure Hatch (+angle swings outward toward +X/+Y cleanly)
    hatch_axis = bd.Axis((spec.X_AIRLOCK_END + 52.0, 615.0, spec.Z_HATCH_CENTER), (0, 0, 1))
    j_hatch = bd.RevoluteJoint("eva_hatch", al_fixed, axis=hatch_axis, angular_range=(0.0, 95.0))
    bd.RigidJoint("eva_hatch", hatch, j_hatch.location)
    j_hatch.connect_to(hatch.joints["eva_hatch"], angle=0.0)

    # 2. EVA Deployable Boarding Ramp (0 deg = deployed on Z=0, +115 deg = stowed near-vertical)
    ramp_axis = bd.Axis((spec.X_PORCH_END + 68.0, 0.0, spec.Z_PORCH_TOP - 45.0), (0, -1, 0))
    j_ramp = bd.RevoluteJoint("eva_ramp", al_fixed, axis=ramp_axis, angular_range=(0.0, 115.0))
    bd.RigidJoint("eva_ramp", ramp, j_ramp.location)
    j_ramp.connect_to(ramp.joints["eva_ramp"], angle=0.0)

    # 3. -X Rover Docking Port Armored Dust Shutter (0 deg = closed, +95 deg = open canopy)
    shutter_axis = bd.Axis(
        (spec.X_DOCK_END - 295.0, 0.0, spec.Z_DOCK_AXIS + spec.R_DOCK_OUT + 80.0), (0, 1, 0)
    )
    j_shutter = bd.RevoluteJoint(
        "rover_shutter", dock_fixed, axis=shutter_axis, angular_range=(0.0, 95.0)
    )
    bd.RigidJoint("rover_shutter", shutter, j_shutter.location)
    j_shutter.connect_to(shutter.joints["rover_shutter"], angle=0.0)

    asm = bd.Compound(
        children=[al_fixed, hatch, ramp, dock_fixed, shutter],
        label="airlock_module",
    )
    mechanism_state(asm, "airlock_sealed", eva_hatch=0.0, eva_ramp=0.0, rover_shutter=0.0)
    mechanism_state(asm, "airlock_eva_open", eva_hatch=90.0, eva_ramp=0.0, rover_shutter=0.0)
    mechanism_state(asm, "airlock_rover_open", eva_hatch=0.0, eva_ramp=0.0, rover_shutter=92.0)
    mechanism_state(asm, "airlock_storm_stowed", eva_hatch=0.0, eva_ramp=112.0, rover_shutter=0.0)
    return asm


if __name__ == "__main__":
    airlock_module()
