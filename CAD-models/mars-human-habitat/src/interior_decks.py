"""ARES-IV Martian Surface Habitat — Two-Level Human Interior & Water-Wall Core.

Builds:
  - Central Annular Water-Wall SPE Radiation Storm-Shelter & ECLSS Core
    (320 mm translucent water-bladder jacket around 1.44 m inner storm refuge,
    extending cleanly from Level 1 to Level 2 ceiling Z = 7350 so the upper dome
    opens into a dramatic skylight atrium beneath the Cupola).
  - Structural Level 1 Deck (Z = 2000..2100) with underfloor sub-deck utility tanks
    and warm birch acoustic inlay panels.
  - Structural Level 2 Deck (Z = 4700..4850) with stairwell cutout & safety railing.
  - 14-tread Helical Inter-Deck Staircase wrapping around the +Y rear of the core
    (R = 1070..1850, azimuth +18..+162 deg) with continuous curved handrail.
  - Level 1 Interior Zones:
      * Front-Left (-152..-96 deg): 3 Vertical Hydroponic / Aeroponic Crop Bays
        with sculpted multi-tone foliage canopies and overhead grow-LED bars.
      * Front-Right (-84..-34 deg): Astrobiology & Geology Science Lab with curved
        workbench, containment glovebox, telemetry monitors, and swivel stools.
      * Rear (+Y): Galley / Med-Bay & ISS-style ECLSS payload racks.
  - Level 2 Interior Zones:
      * Front-Center (-112..-68 deg): Mission Command & Rover Teleop Bridge.
      * Front-Right (-60..-24 deg): Crew Wardroom dining table & 4 molded chairs.
      * Front-Left (-162..-122 deg): Compact Mars-G Exercise / Treadmill bay.
      * Perimeter (+132..+174, +84..+126, +36..+78, -14..+26 deg): 4 Private Crew
        Sleep Cabins with bunks, personal desks, and warm acoustic partitions.
"""

from __future__ import annotations

import math

import build123d as bd
from cad import model

import spec


def _annular_sector_solid(
    r_in: float, r_out: float, deg0: float, deg1: float, z0: float, z1: float, steps: int = 12
):
    """Build an extruded annular arc sector solid between r_in..r_out, deg0..deg1, z0..z1."""
    pts = []
    for i in range(steps + 1):
        a = math.radians(deg0 + (deg1 - deg0) * i / steps)
        pts.append((r_out * math.cos(a), r_out * math.sin(a)))
    for i in range(steps, -1, -1):
        a = math.radians(deg0 + (deg1 - deg0) * i / steps)
        pts.append((r_in * math.cos(a), r_in * math.sin(a)))
    face = bd.Face(bd.Wire.make_polygon([bd.Vector(x, y, z0) for x, y in pts]))
    return bd.extrude(face, z1 - z0, dir=(0, 0, 1))


def _build_water_wall_core():
    """Central 320 mm annular water-wall SPE storm-shelter & ECLSS plumbing spine."""
    r_in = spec.R_CORE_IN
    r_out = spec.R_CORE_OUT
    parts = []

    # Structural aluminum retaining frame rings (Level 1 base/top, Level 2 base/mid/crown)
    ring_zs = [
        (spec.Z_DECK1_FLOOR, 65.0),
        (spec.Z_DECK2_BOT - 65.0, 65.0),
        (spec.Z_DECK2_FLOOR, 65.0),
        (6100.0, 55.0),
        (7300.0, 85.0),
    ]
    rings = []
    for z0, h in ring_zs:
        r = (
            bd.Pos(0, 0, z0) * bd.Cylinder(r_out, h, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
            - bd.Pos(0, 0, z0 - 5.0) * bd.Cylinder(r_in, h + 10.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
        )
        rings.append(r)

    # 6 vertical aluminum stanchions separating the 6 curved water bladder tanks
    # Leave the front-facing sector (-120..-60 deg) on Level 2 with an open storm-shelter hatch frame!
    stanchions = []
    for i in range(6):
        deg = i * 60.0
        for z_bot, z_top in ((spec.Z_DECK1_FLOOR + 65.0, spec.Z_DECK2_BOT - 65.0), (spec.Z_DECK2_FLOOR + 65.0, 7300.0)):
            st = (
                bd.Rot(0, 0, deg)
                * bd.Pos((r_in + r_out) / 2.0, 0, z_bot)
                * bd.Box(r_out - r_in - 8.0, 72.0, z_top - z_bot, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
            )
            stanchions.append(st)

    # Crown ceiling diffuser cap on top of core (Z = 7385..7465)
    cap = bd.Pos(0, 0, 7385.0) * bd.Cylinder(
        r_out + 45.0, 75.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    core_frame = rings[0] + rings[1:] + stanchions + cap
    spec.apply_material(core_frame, "aluminum", "hull_frame", "water_core_frame")
    parts.append(core_frame)

    # Translucent aqua-blue water-wall radiation bladder panels (5 on Level 2 + 5 on Level 1,
    # leaving sector 4 [-120..-60 deg -> 240..300 deg] as storm-shelter doorway entry!)
    bladders = []
    for i in range(6):
        d0 = i * 60.0 + 5.0
        d1 = (i + 1) * 60.0 - 5.0
        if i == 4:  # 240..300 deg (-120..-60 deg): storm shelter entry opening on Level 2
            # Keep solid lower tank on Level 1, open doorway on Level 2!
            bladders.append(_annular_sector_solid(r_in + 16.0, r_out - 16.0, d0, d1, spec.Z_DECK1_FLOOR + 72.0, spec.Z_DECK2_BOT - 72.0, steps=8))
            continue
        bladders.append(_annular_sector_solid(r_in + 16.0, r_out - 16.0, d0, d1, spec.Z_DECK1_FLOOR + 72.0, spec.Z_DECK2_BOT - 72.0, steps=8))
        bladders.append(_annular_sector_solid(r_in + 16.0, r_out - 16.0, d0, d1, spec.Z_DECK2_FLOOR + 72.0, 6095.0, steps=8))
        bladders.append(_annular_sector_solid(r_in + 16.0, r_out - 16.0, d0, d1, 6160.0, 7295.0, steps=8))

    water_panels = bladders[0] + bladders[1:]
    spec.apply_material(water_panels, "water", "water_core", "water_wall_bladders")
    parts.append(water_panels)

    # Interior ECLSS central air-duct riser inside storm-shelter core (R = 0..220, shifted slightly +Y)
    duct = bd.Pos(0, 320.0, spec.Z_DECK1_FLOOR) * bd.Cylinder(
        195.0, 7380.0 - spec.Z_DECK1_FLOOR, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    spec.apply_material(duct, "aluminum", "steel_bright", "central_eclss_duct")
    parts.append(duct)

    return bd.Compound(children=parts, label="water_wall_core")


def _build_decks_and_underfloor():
    """Level 1 and Level 2 structural floor decks, warm wood inlays, and sub-floor utilities."""
    r_deck = spec.R_HULL_IN - 12.0  # 3838 mm: 12 mm clearance inside Al-Li hull inner wall
    parts = []

    # --- Level 1 Structural Deck (Z = 2000..2084) + Warm Birch Walkway Inlay (Z = 2084..2100) ---
    d1_base = bd.Pos(0, 0, spec.Z_DECK1_BOT) * bd.Cylinder(
        r_deck, 84.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    spec.apply_material(d1_base, "composite_matte", "deck_slate", "deck1_structural_slab")
    parts.append(d1_base)

    # Warm birch architectural flooring ring on Level 1 (outside core, recessed 2 mm cleanly above slab)
    d1_wood = (
        bd.Pos(0, 0, spec.Z_DECK1_BOT + 84.0)
        * bd.Cylinder(r_deck - 140.0, 16.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
        - bd.Pos(0, 0, spec.Z_DECK1_BOT + 80.0)
        * bd.Cylinder(spec.R_CORE_OUT + 30.0, 26.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    )
    spec.apply_material(d1_wood, "wood", "wood_warm", "deck1_birch_inlay")
    parts.append(d1_wood)

    # Underfloor sub-deck utility & greywater recovery tanks nested cleanly inside lower dished bulkhead
    # At R = 2100, lower inner ellipse height is 2000 - 510 * sqrt(1 - (2100/3850)^2) = 1572 mm.
    sub_tanks = []
    for i in range(6):
        deg = i * 60.0 + 30.0
        tk = (
            bd.Rot(0, 0, deg)
            * bd.Pos(1450.0, 0, 1785.0)
            * bd.Rot(0, 90, 0)
            * bd.Cylinder(175.0, 1200.0)
        )
        sub_tanks.append(tk)
    tanks_solid = sub_tanks[0] + sub_tanks[1:]
    spec.apply_material(tanks_solid, "titanium", "tank_h2o", "subfloor_recovery_tanks")
    parts.append(tanks_solid)

    # --- Level 2 Structural Deck (Z = 4700..4834) + Warm Birch Inlay (Z = 4834..4850) ---
    # Cut central core passage (R = R_CORE_OUT + 4) AND stairwell well (+14..+166 deg, R = 1044..1885)
    core_hole = bd.Pos(0, 0, spec.Z_DECK2_BOT - 10.0) * bd.Cylinder(
        spec.R_CORE_OUT + 4.0, 180.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    stair_well = _annular_sector_solid(
        spec.R_CORE_OUT, spec.R_STAIR_OUT + 40.0, 12.0, 168.0, spec.Z_DECK2_BOT - 10.0, spec.Z_DECK2_FLOOR + 20.0, steps=18
    )

    d2_base = (
        bd.Pos(0, 0, spec.Z_DECK2_BOT)
        * bd.Cylinder(r_deck, 134.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
        - [core_hole, stair_well]
    )
    spec.apply_material(d2_base, "composite_matte", "deck_slate", "deck2_structural_slab")
    parts.append(d2_base)

    d2_wood = (
        bd.Pos(0, 0, spec.Z_DECK2_BOT + 134.0)
        * bd.Cylinder(r_deck - 140.0, 16.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
        - [
            bd.Pos(0, 0, spec.Z_DECK2_BOT + 130.0)
            * bd.Cylinder(spec.R_CORE_OUT + 35.0, 26.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)),
            stair_well,
        ]
    )
    spec.apply_material(d2_wood, "wood", "wood_warm", "deck2_birch_inlay")
    parts.append(d2_wood)

    # Level 2 curved safety balustrade guarding the open stairwell perimeter (R = 1915, deg 12..145)
    # Leave exit landing open at deg 148..172 so crew step cleanly off the top stair onto Level 2!
    r_rail = spec.R_STAIR_OUT + 65.0
    rail_posts = []
    for deg in range(15, 146, 26):
        rad = math.radians(deg)
        rail_posts.append(
            bd.Pos(r_rail * math.cos(rad), r_rail * math.sin(rad), spec.Z_DECK2_FLOOR)
            * bd.Cylinder(22.0, 940.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
        )
    # Curved top & mid rails via extruded annular arcs
    rail_top = _annular_sector_solid(r_rail - 18.0, r_rail + 18.0, 14.0, 146.0, spec.Z_DECK2_FLOOR + 905.0, spec.Z_DECK2_FLOOR + 945.0, steps=16)
    rail_mid = _annular_sector_solid(r_rail - 14.0, r_rail + 14.0, 14.0, 146.0, spec.Z_DECK2_FLOOR + 455.0, spec.Z_DECK2_FLOOR + 485.0, steps=16)
    balustrade = rail_top + rail_mid + rail_posts
    spec.apply_material(balustrade, "orange_coat", "safety_orange", "deck2_stair_balustrade")
    parts.append(balustrade)

    return bd.Compound(children=parts, label="habitat_decks")


def _build_helical_stairs():
    """14-tread cantilevered helical staircase wrapping the rear +Y side of the water-wall core."""
    n_steps = 14
    deg_start = 18.0
    deg_end = 158.0
    z_start = spec.Z_DECK1_FLOOR
    z_end = spec.Z_DECK2_FLOOR
    dz = (z_end - z_start) / n_steps
    d_ang = (deg_end - deg_start) / n_steps

    treads = []
    brackets = []
    stanchions = []

    for i in range(n_steps):
        a0 = deg_start + i * d_ang
        a1 = a0 + d_ang * 0.92  # small architectural shadow gap between treads
        z_top = z_start + (i + 1) * dz
        # Warm birch stair tread (42 mm thick, starting 3 mm clear outside inner spine R_STAIR_IN+35)
        tread = _annular_sector_solid(
            spec.R_STAIR_IN + 38.0, spec.R_STAIR_OUT - 15.0, a0, a1, z_top - 42.0, z_top, steps=4
        )
        treads.append(tread)
        # Aluminum structural cantilever support web beneath each tread
        am = (a0 + a1) / 2.0
        br = (
            bd.Rot(0, 0, am)
            * bd.Pos((spec.R_STAIR_IN + 38.0 + spec.R_STAIR_OUT - 25.0) / 2.0, 0, z_top - 92.0)
            * bd.Box(spec.R_STAIR_OUT - spec.R_STAIR_IN - 65.0, 48.0, 50.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
        )
        brackets.append(br)
        # Outer stair handrail post on every second tread (R = 16 enters R = 28 knuckle cleanly)
        if i % 2 == 0 or i == n_steps - 1:
            rm = math.radians(am)
            rx = (spec.R_STAIR_OUT - 32.0) * math.cos(rm)
            ry = (spec.R_STAIR_OUT - 32.0) * math.sin(rm)
            stanchions.append(
                bd.Pos(rx, ry, z_top)
                * bd.Cylinder(16.0, 880.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
            )

    # Helical outer handrail connecting post tops with R=20 tubes & R=28 machined knuckle spheres
    # (distinct radii eliminate exact sphere-cylinder tangency cleanly!)
    rail_segs = []
    r_hr = spec.R_STAIR_OUT - 32.0
    pts_hr = []
    for i in range(n_steps):
        am = math.radians(deg_start + (i + 0.5) * d_ang)
        z_hr = z_start + (i + 1) * dz + 880.0
        pts_hr.append(bd.Vector(r_hr * math.cos(am), r_hr * math.sin(am), z_hr))
    for p0, p1 in zip(pts_hr[:-1], pts_hr[1:]):
        dv = p1 - p0
        pl = bd.Plane(origin=p0, z_dir=dv.normalized())
        rail_segs.append(pl * bd.Cylinder(20.0, dv.length, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)))
        rail_segs.append(bd.Pos(p0) * bd.Sphere(28.0))
    rail_segs.append(bd.Pos(pts_hr[-1]) * bd.Sphere(28.0))

    # Inner helical spine stringer running cleanly along R_STAIR_IN (1070..1105)
    spine = _annular_sector_solid(
        spec.R_STAIR_IN, spec.R_STAIR_IN + 35.0, deg_start, deg_end, z_start + 100.0, z_end - 80.0, steps=16
    )

    treads_solid = treads[0] + treads[1:]
    spec.apply_material(treads_solid, "wood", "wood_warm", "stair_treads")

    frame_solid = brackets[0] + brackets[1:] + spine
    spec.apply_material(frame_solid, "aluminum", "hull_frame", "stair_stringer")

    rail_solid = stanchions[0] + stanchions[1:] + rail_segs
    spec.apply_material(rail_solid, "orange_coat", "safety_orange", "stair_handrail")

    return bd.Compound(children=[treads_solid, frame_solid, rail_solid], label="helical_staircase")


def _build_level1_hydroponics():
    """3 modular vertical hydroponic crop bays in Level 1 Front-Left (-148..-96 deg)."""
    z0 = spec.Z_DECK1_FLOOR
    bay_angles = (-142.0, -124.0, -106.0)
    frames = []
    foliage_dark = []
    foliage_light = []
    leds = []

    for deg in bay_angles:
        # Place each bay radially at R = 3120, facing inward toward habitat center!
        bay_loc = bd.Rot(0, 0, deg) * bd.Pos(3120.0, 0, z0)
        # Base hydroponic nutrient tank & 4 vertical corner posts (width 820 tangential, depth 560 radial)
        base = bd.Box(560.0, 820.0, 380.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
        posts = []
        for sx in (-250.0, 250.0):
            for sy in (-385.0, 385.0):
                posts.append(
                    bd.Pos(sx, sy, 380.0)
                    * bd.Box(48.0, 48.0, 1980.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
                )
        top_cap = bd.Pos(0, 0, 2360.0) * bd.Box(
            560.0, 820.0, 70.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
        )
        # 4 tray shelves
        trays = []
        for tier in range(4):
            zt = 440.0 + tier * 485.0
            trays.append(
                bd.Pos(0, 0, zt)
                * bd.Box(470.0, 740.0, 75.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
            )
            # Lush sculpted leafy crop clusters resting cleanly atop each tray (zt + 76 .. zt + 280)
            for cy in (-235.0, 0.0, 235.0):
                for cx in (-110.0, 110.0):
                    # Ellipsoid-like foliage canopy domes
                    bush = bd.Pos(cx, cy, zt + 150.0) * bd.Cylinder(88.0, 140.0)
                    top_dome = bd.Pos(cx, cy, zt + 220.0) * bd.Sphere(88.0)
                    cluster = bush + top_dome
                    # Trim bottom cleanly at zt + 76 so zero overlap with tray!
                    trim = bd.Pos(cx, cy, zt) * bd.Box(240.0, 240.0, 76.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
                    cluster = cluster - trim
                    if (tier + int(cy > 0) + int(cx > 0)) % 2 == 0:
                        foliage_dark.append(bay_loc * cluster)
                    else:
                        foliage_light.append(bay_loc * cluster)
            # Overhead full-spectrum LED grow light bar mounted cleanly below next shelf / top cap
            led_z = zt + 420.0
            leds.append(
                bay_loc
                * bd.Pos(0, 0, led_z)
                * bd.Box(160.0, 690.0, 28.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
            )

        bay_frame = bay_loc * (base + posts + top_cap + trays)
        frames.append(bay_frame)

    f_solid = frames[0] + frames[1:]
    spec.apply_material(f_solid, "hull_white", "hydro_frame", "hydroponic_bay_frames")

    p1 = foliage_dark[0] + foliage_dark[1:]
    spec.apply_material(p1, "foliage", "plant_green", "hydroponic_crops_primary")

    p2 = foliage_light[0] + foliage_light[1:]
    spec.apply_material(p2, "foliage", "plant_leaf", "hydroponic_crops_secondary")

    led_solid = leds[0] + leds[1:]
    spec.apply_material(led_solid, "screen", "grow_led", "hydroponic_grow_leds")

    return bd.Compound(children=[f_solid, p1, p2, led_solid], label="hydroponic_farm_bay")


def _build_level1_science_lab():
    """Astrobiology & Geology Wet/Dry Science Lab in Level 1 Front-Right (-80..-36 deg)."""
    z0 = spec.Z_DECK1_FLOOR
    # Curved laboratory workbench from -78 deg to -38 deg, R = 2820..3580
    bench_base = _annular_sector_solid(2900.0, 3560.0, -78.0, -38.0, z0, z0 + 860.0, steps=10)
    spec.apply_material(bench_base, "composite_matte", "console_dark", "lab_bench_cabinets")

    bench_top = _annular_sector_solid(2800.0, 3600.0, -79.0, -37.0, z0 + 860.0, z0 + 915.0, steps=10)
    spec.apply_material(bench_top, "wood", "wood_warm", "lab_bench_worktop")

    # Overhead reagent & sample lockers (-76..-40 deg, Z = 3800..4450) with rear stanchions down to worktop
    overhead = _annular_sector_solid(3120.0, 3620.0, -76.0, -40.0, z0 + 1720.0, z0 + 2350.0, steps=10)
    spec.apply_material(overhead, "hull_white", "wall_cream", "lab_overhead_lockers")

    lab_posts = [
        bd.Rot(0, 0, deg)
        * bd.Pos(3480.0, 0, z0 + 916.0)
        * bd.Box(55.0, 55.0, 803.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
        for deg in (-73.0, -43.0)
    ]
    lab_post_solid = lab_posts[0] + lab_posts[1]
    spec.apply_material(lab_post_solid, "aluminum", "hull_frame", "lab_locker_stanchions")

    # Martian Regolith Containment Glovebox resting atop bench at -64 deg
    gb_loc = bd.Rot(0, 0, -64.0) * bd.Pos(3200.0, 0, z0 + 916.0)
    gb_frame = gb_loc * (
        bd.Box(540.0, 780.0, 560.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
        - bd.Pos(-45.0, 0, 50.0)
        * bd.Box(490.0, 700.0, 460.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    )
    spec.apply_material(gb_frame, "aluminum", "hull_frame", "lab_glovebox_frame")

    gb_glass = gb_loc * bd.Pos(-255.0, 0, 280.0) * bd.Box(20.0, 680.0, 440.0)
    spec.apply_material(gb_glass, "glass", "glass_silica", "lab_glovebox_window")

    # Dual lab telemetry monitors & optical spectrometer at -48 deg
    mon_loc = bd.Rot(0, 0, -48.0) * bd.Pos(3280.0, 0, z0 + 916.0)
    stand = mon_loc * (
        bd.Box(160.0, 480.0, 40.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
        + bd.Pos(0, 0, 40.0) * bd.Cylinder(26.0, 220.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
        + bd.Pos(0, 0, 260.0) * bd.Box(42.0, 660.0, 370.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    )
    spec.apply_material(stand, "composite_matte", "console_dark", "lab_monitor_chassis")

    screen = mon_loc * bd.Pos(-28.0, 0, 280.0) * bd.Box(10.0, 610.0, 325.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    spec.apply_material(screen, "screen", "screen_cyan", "lab_telemetry_display")

    # Two ergonomic lab stools positioned inward at R = 2360
    stools = []
    for deg in (-66.0, -48.0):
        sloc = bd.Rot(0, 0, deg) * bd.Pos(2360.0, 0, z0)
        s_base = bd.Cylinder(210.0, 36.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
        s_post = bd.Pos(0, 0, 36.0) * bd.Cylinder(32.0, 560.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
        s_seat = bd.Pos(0, 0, 596.0) * bd.Cylinder(195.0, 58.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
        stools.append(sloc * (s_base + s_post + s_seat))
    stools_solid = stools[0] + stools[1]
    spec.apply_material(stools_solid, "composite_matte", "fabric_blue", "lab_stools")

    return bd.Compound(
        children=[bench_base, bench_top, overhead, lab_post_solid, gb_frame, gb_glass, stand, screen, stools_solid],
        label="science_lab_bay",
    )


def _build_level1_rear_racks():
    """Rear (+Y) Level 1 ECLSS Life-Support Racks, Galley & Med-Bay (R = 2650..3650)."""
    z0 = spec.Z_DECK1_FLOOR
    parts = []
    # 4 modular ISS-style ISPR ECLSS & Avionics Racks (+42, +68, +94, +120 deg)
    racks = []
    panels = []
    for idx, deg in enumerate((44.0, 70.0, 96.0, 122.0)):
        rloc = bd.Rot(0, 0, deg) * bd.Pos(3150.0, 0, z0)
        body = bd.Box(680.0, 960.0, 2320.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
        racks.append(rloc * body)
        # Front status bezel inset 2 mm proud toward habitat center (-X in local frame)
        bezel = bd.Pos(-352.0, 0, 1520.0) * bd.Box(20.0, 620.0, 340.0)
        panels.append(rloc * bezel)
    rack_solid = racks[0] + racks[1:]
    spec.apply_material(rack_solid, "hull_white", "wall_cream", "eclss_ispr_racks")
    parts.append(rack_solid)

    panel_solid = panels[0] + panels[1:]
    spec.apply_material(panel_solid, "screen", "screen_amber", "eclss_status_panels")
    parts.append(panel_solid)

    return bd.Compound(children=parts, label="level1_eclss_racks")


def _build_level2_command_bridge():
    """Level 2 Front-Center Mission Command & Rover Teleoperation Bridge (-112..-68 deg)."""
    z0 = spec.Z_DECK2_FLOOR
    # Sweeping curved mission console desk facing the -Y panoramic viewport (R = 2600..3320)
    desk_ped = _annular_sector_solid(2720.0, 3260.0, -108.0, -72.0, z0, z0 + 730.0, steps=10)
    spec.apply_material(desk_ped, "composite_matte", "console_dark", "command_console_base")

    desk_top = _annular_sector_solid(2580.0, 3340.0, -110.0, -70.0, z0 + 730.0, z0 + 785.0, steps=10)
    spec.apply_material(desk_top, "wood", "wood_warm", "command_console_top")

    # 3 wide angled holographic/OLED mission monitors arrayed along outer rim of desk
    bezels = []
    screens = []
    for idx, deg in enumerate((-102.0, -90.0, -78.0)):
        mloc = bd.Rot(0, 0, deg) * bd.Pos(3150.0, 0, z0 + 786.0)
        b = (
            bd.Pos(0, 0, 0) * bd.Cylinder(28.0, 140.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
            + bd.Pos(0, 0, 140.0) * bd.Box(46.0, 560.0, 340.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
        )
        s = bd.Pos(-28.0, 0, 158.0) * bd.Box(10.0, 516.0, 300.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
        bezels.append(mloc * b)
        screens.append(mloc * s)
    b_solid = bezels[0] + bezels[1:]
    spec.apply_material(b_solid, "composite_matte", "console_dark", "command_monitor_frames")

    s_solid = screens[0] + screens[1:]
    spec.apply_material(s_solid, "screen", "screen_cyan", "command_telemetry_screens")

    # 2 ergonomic aerospace pilot/teleop chairs at R = 2160 (-100 deg & -80 deg)
    chairs = []
    for deg in (-100.0, -80.0):
        cloc = bd.Rot(0, 0, deg) * bd.Pos(2160.0, 0, z0)
        ped = (
            bd.Cylinder(240.0, 38.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
            + bd.Pos(0, 0, 38.0) * bd.Cylinder(38.0, 410.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
        )
        seat = bd.Pos(0, 0, 448.0) * bd.Box(460.0, 480.0, 72.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
        # Backrest sits toward habitat center (-X in local radial frame -> astronaut faces outward toward -Y window!)
        back = bd.Pos(-205.0, 0, 520.0) * bd.Box(75.0, 460.0, 620.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
        chairs.append(cloc * (ped + seat + back))
    chairs_solid = chairs[0] + chairs[1]
    spec.apply_material(chairs_solid, "composite_matte", "fabric_blue", "command_chairs")

    return bd.Compound(
        children=[desk_ped, desk_top, b_solid, s_solid, chairs_solid],
        label="mission_command_bridge",
    )


def _build_level2_wardroom_and_gym():
    """Level 2 Front-Right Crew Wardroom Table (-56..-24 deg) & Front-Left Mars-G Gym (-154..-124 deg)."""
    z0 = spec.Z_DECK2_FLOOR
    parts = []

    # --- Wardroom Communal Dining & Briefing Table at -42 deg, R = 2780 ---
    tloc = bd.Rot(0, 0, -42.0) * bd.Pos(2780.0, 0, z0)
    t_ped = tloc * (
        bd.Cylinder(320.0, 40.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
        + bd.Pos(0, 0, 40.0) * bd.Cylinder(78.0, 690.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    )
    spec.apply_material(t_ped, "aluminum", "hull_frame", "wardroom_table_pedestal")
    parts.append(t_ped)

    t_top = tloc * bd.Pos(0, 0, 730.0) * bd.Cylinder(580.0, 54.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    spec.apply_material(t_top, "wood", "wood_warm", "wardroom_table_top")
    parts.append(t_top)

    # 4 dining chairs arranged around the wardroom table
    w_chairs = []
    for c_ang in (30.0, 120.0, 210.0, 300.0):
        crad = math.radians(c_ang)
        cx, cy = 790.0 * math.cos(crad), 790.0 * math.sin(crad)
        ch_loc = tloc * bd.Pos(cx, cy, 0) * bd.Rot(0, 0, c_ang + 180.0)
        ch = (
            bd.Cylinder(175.0, 30.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
            + bd.Pos(0, 0, 30.0) * bd.Cylinder(30.0, 410.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
            + bd.Pos(0, 0, 440.0) * bd.Box(380.0, 400.0, 56.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
            + bd.Pos(-165.0, 0, 496.0) * bd.Box(55.0, 380.0, 440.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
        )
        w_chairs.append(ch_loc * ch)
    wc_solid = w_chairs[0] + w_chairs[1:]
    spec.apply_material(wc_solid, "composite_matte", "fabric_blue", "wardroom_chairs")
    parts.append(wc_solid)

    # --- Compact Mars-G Exercise / Treadmill Station at -142 deg, R = 2850 ---
    gloc = bd.Rot(0, 0, -142.0) * bd.Pos(2850.0, 0, z0)
    tread_base = gloc * (
        bd.Box(720.0, 1480.0, 145.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
        # Upright resistive harness frame & console mast at +Y end
        + bd.Pos(-260.0, 620.0, 145.0) * bd.Cylinder(32.0, 1280.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
        + bd.Pos(260.0, 620.0, 145.0) * bd.Cylinder(32.0, 1280.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
        + bd.Pos(0, 620.0, 1340.0) * bd.Box(580.0, 160.0, 160.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    )
    spec.apply_material(tread_base, "composite_matte", "console_dark", "mars_gym_treadmill")
    parts.append(tread_base)

    # Orange exercise harness crossbar cleanly above console top (Z = 1500)
    bar = gloc * bd.Pos(0, 620.0, 1534.0) * bd.Rot(0, 90, 0) * bd.Cylinder(24.0, 640.0)
    spec.apply_material(bar, "orange_coat", "safety_orange", "mars_gym_harness_bar")
    parts.append(bar)

    return bd.Compound(children=parts, label="wardroom_and_gym")


def _build_level2_crew_cabins():
    """4 Private Crew Sleep Cabins arrayed radially along Level 2 perimeter."""
    z0 = spec.Z_DECK2_FLOOR
    h_wall = 2240.0  # Rises to Z = 7090 (cleanly below dome tangent Z_HULL_CYL_TOP = 7200!)
    # 4 private cabins with radial privacy partitions, bunks, mattresses, and personal desks
    cabin_sectors = [
        (132.0, 174.0),  # Cabin 1: Commander
        (84.0, 126.0),   # Cabin 2: Flight Engineer
        (36.0, 78.0),    # Cabin 3: Astrobiologist
        (-14.0, 26.0),   # Cabin 4: Medical Officer
    ]
    walls = []
    bunks = []
    mattresses = []

    for d0, d1 in cabin_sectors:
        # Radial end partition walls (R = 2380..3790)
        for edge_deg in (d0, d1):
            w = (
                bd.Rot(0, 0, edge_deg)
                * bd.Pos(3085.0, 0, z0)
                * bd.Box(1410.0, 62.0, h_wall, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
            )
            walls.append(w)
        # Inner curved acoustic privacy bulkhead with 740 mm wide doorway opening in center
        dm = (d0 + d1) / 2.0
        half_door_deg = 9.0
        walls.append(_annular_sector_solid(2360.0, 2425.0, d0 + 1.0, dm - half_door_deg, z0, z0 + h_wall, steps=5))
        walls.append(_annular_sector_solid(2360.0, 2425.0, dm + half_door_deg, d1 - 1.0, z0, z0 + h_wall, steps=5))
        # Doorway header transom above 1950 mm opening
        walls.append(_annular_sector_solid(2360.0, 2425.0, dm - half_door_deg, dm + half_door_deg, z0 + 1950.0, z0 + h_wall, steps=4))
        # Acoustic cabin ceiling soffit panel
        walls.append(_annular_sector_solid(2360.0, 3760.0, d0 + 1.0, d1 - 1.0, z0 + h_wall, z0 + h_wall + 55.0, steps=8))

        # Built-in curved sleep bunk frame along outer perimeter wall (R = 2960..3740, Z = z0..z0+520)
        bunk = _annular_sector_solid(2960.0, 3740.0, d0 + 3.0, d1 - 3.0, z0, z0 + 520.0, steps=8)
        bunks.append(bunk)

        # Cobalt-blue crew sleep mattress resting cleanly atop bunk (Z = z0 + 520..z0 + 685)
        matt = _annular_sector_solid(2990.0, 3710.0, d0 + 4.0, d1 - 4.0, z0 + 520.0, z0 + 685.0, steps=8)
        mattresses.append(matt)

    wall_solid = walls[0] + walls[1:]
    spec.apply_material(wall_solid, "composite_matte", "wall_cream", "crew_cabin_partitions")

    bunk_solid = bunks[0] + bunks[1:]
    spec.apply_material(bunk_solid, "wood", "wood_warm", "crew_cabin_bunks")

    matt_solid = mattresses[0] + mattresses[1:]
    spec.apply_material(matt_solid, "composite_matte", "fabric_blue", "crew_cabin_mattresses")

    return bd.Compound(
        children=[wall_solid, bunk_solid, matt_solid],
        label="crew_sleep_cabins",
    )


@model
def interior_decks():
    """Complete two-level human interior architecture for ARES-IV Mars Habitat."""
    core = _build_water_wall_core()
    decks = _build_decks_and_underfloor()
    stairs = _build_helical_stairs()
    hydro = _build_level1_hydroponics()
    lab = _build_level1_science_lab()
    racks = _build_level1_rear_racks()
    bridge = _build_level2_command_bridge()
    ward = _build_level2_wardroom_and_gym()
    cabins = _build_level2_crew_cabins()

    asm = bd.Compound(
        children=[core, decks, stairs, hydro, lab, racks, bridge, ward, cabins],
        label="interior_decks",
    )
    bb = asm.bounding_box()
    assert bb.max.X < spec.R_HULL_IN, f"Interior X exceeds inner hull radius: {bb.max.X}"
    assert bb.min.X > -spec.R_HULL_IN, f"Interior -X exceeds inner hull radius: {bb.min.X}"
    return asm


if __name__ == "__main__":
    interior_decks()
