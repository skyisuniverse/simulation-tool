"""Aura-20 Sculpted Organic-Aero Body, Titanium Exoskeleton Cage, Lights & Sensors.

All exterior shells derive from the exact same master surface loft (`spec.master_body_solid`)
with strict non-overlapping radial bands so adjacent panels meet with crisp architectural
shadow lines and zero volumetric overlap:
    - Outer Titanium Exoskeleton Cage : inset -13.0 .. -1.5 mm (wraps proudly outside hull & roof)
    - Outer Wheel-Arch Flares         : inset -11.0 .. -1.5 mm (strictly Z >= 392 mm)
    - Pearl Lower Hull & Roof Canopy  : inset   0.0 .. +18.0 mm (roof +22.0 mm)
    - Obsidian Rocker Skirt           : inset  -5.0 .. +22.0 mm (strictly Z <= 388 mm, open bottom)
    - Inner Greenhouse Pillar Cores   : inset  +0.5 .. +11.0 mm (strictly inside open glass zone)
    - Fixed Panoramic Glass (glazing) : inset +14.0 .. +22.0 mm (clean air gap behind pillars)
    - Pocket Sliding Doors (doors)    : inset +28.0 .. +44.0 mm (clean pocket cavity)
    - Wheelhouse Inner Liners         : strictly inside master_body_solid(inset=28.0)
"""

import math

import build123d as bd
from cad import model
from cad.build123d import memo

from spec import (
    AXLE_X,
    DOOR_OPENING_HALF_X,
    GROUND_Z,
    RAMP_WIDTH,
    TIRE_RADIUS,
    WHEELHOUSE_INNER_Y,
    WHEELHOUSE_R,
    apply_look,
    make_body_materials,
    master_body_solid,
    section_wire,
)


def _xz_extrude(pts_xz, y_min, y_max):
    """Build a solid from a closed 2D (x, z) polygon extruded along +Y over [y_min, y_max]."""
    wire = bd.Wire.make_polygon([(x, 0.0, z) for x, z in pts_xz], close=True)
    face = bd.Face(wire)
    solid = bd.extrude(face, amount=(y_max - y_min), dir=(0, 1, 0))
    return bd.Pos(0.0, y_min, 0.0) * solid


def _xz_spline_ribbon(left_pts, right_pts, y_min, y_max):
    """Build a smooth spline-bounded XZ ribbon extruded along +Y over [y_min, y_max]."""
    p_l = [(x, 0.0, z) for x, z in left_pts]
    p_r = [(x, 0.0, z) for x, z in right_pts]
    wire = bd.Wire(
        [
            bd.Spline(*p_l),
            bd.Line(p_l[-1], p_r[-1]),
            bd.Spline(*reversed(p_r)),
            bd.Line(p_r[0], p_l[0]),
        ]
    )
    face = bd.Face(wire)
    solid = bd.extrude(face, amount=(y_max - y_min), dir=(0, 1, 0))
    return bd.Pos(0.0, y_min, 0.0) * solid


def beltline_z(x):
    """Smooth dynamic sweeping beltline height Z(x).

    Drops low (905 mm) across the central lounge pavilion for airy panoramic views,
    then sweeps smoothly upward over the front & rear wheel shoulders to 1070 mm.
    """
    ax = abs(x)
    x0, x1 = 1350.0, 2850.0
    z_low, z_high = 905.0, 1070.0
    if ax <= x0:
        return z_low
    if ax >= x1:
        return z_high
    u = (ax - x0) / (x1 - x0)
    s = 0.5 - 0.5 * math.cos(math.pi * u)
    return z_low + s * (z_high - z_low)


@memo
def _master_shell(
    inset_outer,
    inset_inner,
    z_top_offset=0.0,
    z_bot_offset=0.0,
    open_bottom=True,
    open_top=False,
):
    """Cached hollow lofted body shell between two exact radial offsets."""
    outer = master_body_solid(
        inset=inset_outer, z_top_offset=z_top_offset, z_bot_offset=z_bot_offset
    )
    wall = max(2.0, inset_inner - inset_outer)
    inner_top = z_top_offset + 80.0 if open_top else z_top_offset - wall
    inner_bot = z_bot_offset - 80.0 if open_bottom else z_bot_offset + wall
    inner = master_body_solid(
        inset=inset_inner, z_top_offset=inner_top, z_bot_offset=inner_bot
    )
    return outer - inner


@memo
def _wheel_arch_cutters(radius=WHEELHOUSE_R):
    """Four cylindrical wheel-arch cutters extending outward from WHEELHOUSE_INNER_Y."""
    cutters = []
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            cyl = bd.Rot(90, 0, 0) * bd.Cylinder(radius, 650.0)
            yc = sy * (WHEELHOUSE_INNER_Y + 325.0)
            lower_box = bd.Pos(0.0, 0.0, -radius / 2.0) * bd.Box(
                2.0 * radius, 650.0, radius
            )
            cutters.append(bd.Pos(sx * AXLE_X, yc, TIRE_RADIUS) * (cyl + lower_box))
    return cutters


def _beltline_mask(z_bottom, z_offset=0.0):
    """XZ-extruded solid spanning from `z_bottom` up to `beltline_z(x) + z_offset`."""
    xs = [-3850.0 + i * (7700.0 / 38.0) for i in range(39)]
    pts = [(x, beltline_z(x) + z_offset) for x in xs]
    pts.append((3850.0, z_bottom))
    pts.append((-3850.0, z_bottom))
    return _xz_extrude(pts, -1400.0, 1400.0)


def _door_opening_cutter(z_min=348.0, z_max=2218.0):
    """Curbside (-Y) grand bi-parting doorway opening cutout."""
    return bd.Pos(0.0, -900.0, (z_min + z_max) / 2.0) * bd.Box(
        2.0 * DOOR_OPENING_HALF_X, 900.0, z_max - z_min
    )


def _visor_cavity_cutters():
    """Front & rear recessed aerodynamic visor pockets in the prow (|X| > 3240, Z = 540..915)."""
    cutters = []
    for sx in (-1.0, 1.0):
        pts = [
            (sx * 3240.0, 540.0),
            (sx * 3800.0, 540.0),
            (sx * 3800.0, 915.0),
            (sx * 3240.0, 915.0),
        ]
        cutters.append(_xz_extrude(pts, -960.0, 960.0))
    return cutters


def _arch_ribbon_cutters():
    """XZ-extruded sculpted ribbon masks for the 4 signature exoskeleton arches."""
    portal_cutters = []
    for sx in (1.0, -1.0):
        # Sleek sculpted cathedral portal arch: 82 mm wide at sill tapering to 70 mm over crown
        inner_pts = [
            (sx * 874.0, 392.0),
            (sx * 904.0, 1020.0),
            (sx * 926.0, 1750.0),
            (sx * 942.0, 2560.0),
        ]
        outer_pts = [
            (sx * 956.0, 392.0),
            (sx * 984.0, 1020.0),
            (sx * 1002.0, 1750.0),
            (sx * 1012.0, 2560.0),
        ]
        portal_cutters.append(_xz_spline_ribbon(inner_pts, outer_pts, -1400.0, 1400.0))

    boomerang_cutters = []
    for sx in (1.0, -1.0):
        # Swept fastback boomerang buttress arch springing cleanly out of the sweeping beltline!
        # Bold 112 mm anchored base tapering smoothly to razor-sharp 68 mm crown (clear of sensor pods!)
        z_base = beltline_z(2580.0) - 8.0
        inner_pts = [
            (sx * 2525.0, z_base),
            (sx * 2415.0, 1380.0),
            (sx * 2220.0, 1860.0),
            (sx * 1945.0, 2560.0),
        ]
        outer_pts = [
            (sx * 2638.0, z_base),
            (sx * 2515.0, 1380.0),
            (sx * 2305.0, 1860.0),
            (sx * 2013.0, 2560.0),
        ]
        boomerang_cutters.append(
            _xz_spline_ribbon(inner_pts, outer_pts, -1400.0, 1400.0)
        )

    return portal_cutters, boomerang_cutters


@memo
def _build_lower_rocker_skirt():
    """Deep obsidian ground-effect lower aero skirt (Z = 206 .. 388 mm, open bottom)."""
    shell = _master_shell(
        inset_outer=-5.0, inset_inner=22.0, z_bot_offset=-4.0, open_bottom=True
    )
    z_band = bd.Pos(0.0, 0.0, 297.0) * bd.Box(7800.0, 2800.0, 182.0)  # Z = 206..388
    skirt = shell & z_band

    cutters = list(_wheel_arch_cutters(WHEELHOUSE_R + 4.0))
    cutters.append(_door_opening_cutter(z_min=348.0, z_max=420.0))
    ramp_exit = bd.Pos(0.0, -1100.0, 325.0) * bd.Box(RAMP_WIDTH + 24.0, 600.0, 42.0)
    cutters.append(ramp_exit)

    # Recessed LED ground-glow channels on both flanks (|X| in [960, 1720], Z = 256..278)
    for sy in (-1.0, 1.0):
        for sx in (-1.0, 1.0):
            groove = bd.Pos(sx * 1340.0, sy * 1120.0, 267.0) * bd.Box(
                760.0, 120.0, 22.0
            )
            cutters.append(groove)

    return skirt - cutters


@memo
def _build_pearl_lower_hull():
    """Sculpted Pearl Ceramic Glacier White lower aerodynamic hull (Z = 392 .. beltline - 14)."""
    shell = _master_shell(inset_outer=0.0, inset_inner=18.0, open_bottom=True)
    mask = _beltline_mask(z_bottom=392.0, z_offset=-14.0)
    hull = shell & mask

    cutters = list(_wheel_arch_cutters(WHEELHOUSE_R + 4.0))
    cutters.append(_door_opening_cutter(z_min=380.0, z_max=1150.0))
    cutters.extend(_visor_cavity_cutters())

    return hull - cutters


@memo
def _build_floating_roof_canopy():
    """Sculpted Pearl White floating aerodynamic roof wing with panoramic skylight aperture."""
    shell = _master_shell(
        inset_outer=0.0, inset_inner=22.0, z_top_offset=0.0, open_bottom=True
    )
    roof_slab = bd.Pos(0.0, 0.0, 2385.0) * bd.Box(7800.0, 2800.0, 320.0)  # Z = 2225..2545
    roof = shell & roof_slab

    # Panoramic rounded-stadium skylight cutout in roof crown (4120 x 1160 mm)
    sky_wire = section_wire(2150.0, 2060.0, 580.0, flat_x=1420.0, inset=0.0)
    sky_cut = bd.extrude(bd.Face(sky_wire), amount=500.0, dir=(0, 0, 1))
    return roof - sky_cut


@memo
def _build_titanium_exoskeleton():
    """Unified Satin Champagne-Titanium Exoskeleton Cage + Recessed Greenhouse Structural Cores.

    Built from a SINGLE clean hollow outer shell (inset -13.0..-1.5 mm) intersected with
    the fused union of all arch/beltline/cant-rail masks — zero coincident-face Booleans,
    100% open hollow cabin, and crisp 1.5 mm architectural shadow gap outside the white hull!
    """
    outer_shell = _master_shell(
        inset_outer=-13.0,
        inset_inner=-1.5,
        z_top_offset=13.5,
        z_bot_offset=0.0,
        open_bottom=True,
    )

    portal_cutters, boomerang_cutters = _arch_ribbon_cutters()

    # Beltline champagne accent trim band (24 mm tall tracing sweeping beltline)
    belt_band = _beltline_mask(z_bottom=200.0, z_offset=12.0) - _beltline_mask(
        z_bottom=200.0, z_offset=-12.0
    )
    belt_band = belt_band - _door_opening_cutter(z_min=850.0, z_max=1150.0)

    # Longitudinal roof cant-rail accent trim band (Z = 2196 .. 2222)
    cant_band = bd.Pos(0.0, 0.0, 2209.0) * bd.Box(7800.0, 2800.0, 26.0)

    # Sculpted lower visor champagne lip blades tracing beneath front & rear obsidian visors (Z = 524..538)
    chin_lips = [
        _xz_extrude(
            [
                (sx * 3260.0, 524.0),
                (sx * 3800.0, 524.0),
                (sx * 3800.0, 538.0),
                (sx * 3260.0, 538.0),
            ],
            -915.0,
            915.0,
        )
        for sx in (1.0, -1.0)
    ]

    # Combine all cage cutters into ONE unified architectural exoskeleton mask
    cage_mask = (
        portal_cutters[0]
        + portal_cutters[1]
        + boomerang_cutters[0]
        + boomerang_cutters[1]
        + belt_band
        + cant_band
        + chin_lips[0]
        + chin_lips[1]
    )

    # Keep outer cage strictly clear of wheel-arch flares and lower rocker skirt (Z >= 392)
    above_skirt = bd.Pos(0.0, 0.0, 1500.0) * bd.Box(7800.0, 2800.0, 2216.0)  # Z >= 392
    cage = (outer_shell & cage_mask & above_skirt) - list(
        _wheel_arch_cutters(WHEELHOUSE_R + 38.0)
    )
    cage.label = "titanium_exoskeleton_cage"

    # Separate sleek dark structural pillar cores behind the 4 arches inside the open greenhouse
    # Strictly inside Z = beltline + 14 .. 2194 and inset = +0.5 .. +11.0 mm (clear of outer cage & glass!)
    core_shell = _master_shell(
        inset_outer=0.5, inset_inner=11.0, open_bottom=True, open_top=True
    )
    gh_lower = _beltline_mask(z_bottom=180.0, z_offset=14.0)
    gh_upper = bd.Pos(0.0, 0.0, 2400.0) * bd.Box(7800.0, 2800.0, 412.0)  # Z >= 2194
    pillar_mask = (
        portal_cutters[0]
        + portal_cutters[1]
        + boomerang_cutters[0]
        + boomerang_cutters[1]
    )
    pillar_cores = (core_shell & pillar_mask) - [gh_lower, gh_upper]
    pillar_cores.label = "greenhouse_pillar_cores"

    return cage, pillar_cores


@memo
def _build_visors_and_lights():
    """Front & rear obsidian aero visors, 3D dual-wing LED blades, V2X bar & ground glow."""
    visor_shell = _master_shell(inset_outer=3.0, inset_inner=19.0, open_bottom=True)
    light_shell = _master_shell(inset_outer=-3.0, inset_inner=1.5, open_bottom=True)

    visors = []
    front_leds = []
    rear_leds = []

    for sx, end_tag in ((1.0, "front"), (-1.0, "rear")):
        # Glossy obsidian aero visor filling the prow pocket cleanly (Z = 544 .. 910, |Y| <= 954)
        vis_box = _xz_extrude(
            [
                (sx * 3246.0, 544.0),
                (sx * 3780.0, 544.0),
                (sx * 3780.0, 910.0),
                (sx * 3246.0, 910.0),
            ],
            -954.0,
            954.0,
        )
        vis = visor_shell & vis_box
        vis.label = f"aero_visor_{end_tag}"
        visors.append(vis)

        # Signature 3D Crystalline Dual-Wing Light Blade + V2X micro-bar
        horiz_blade = _xz_extrude(
            [
                (sx * 3260.0, 706.0),
                (sx * 3790.0, 706.0),
                (sx * 3790.0, 742.0),
                (sx * 3260.0, 742.0),
            ],
            -910.0,
            910.0,
        )
        v2x_bar = _xz_extrude(
            [
                (sx * 3260.0, 838.0),
                (sx * 3790.0, 838.0),
                (sx * 3790.0, 856.0),
                (sx * 3260.0, 856.0),
            ],
            -520.0,
            520.0,
        )
        fangs = []
        for sy in (-1.0, 1.0):
            y0, y1 = (820.0, 900.0) if sy > 0 else (-900.0, -820.0)
            fangs.append(
                _xz_extrude(
                    [
                        (sx * 3260.0, 570.0),
                        (sx * 3790.0, 570.0),
                        (sx * 3790.0, 884.0),
                        (sx * 3260.0, 884.0),
                    ],
                    y0,
                    y1,
                )
            )

        blade_mask = horiz_blade + fangs[0] + fangs[1] + v2x_bar
        led_blade = light_shell & blade_mask
        led_blade.label = f"light_blade_{end_tag}"
        if sx > 0:
            front_leds.append(led_blade)
        else:
            rear_leds.append(led_blade)

    # Perimeter Ground-Glow Rocker LED Strips (seated cleanly in rocker grooves Z = 260..274)
    glow_shell = _master_shell(
        inset_outer=-3.5, inset_inner=8.0, z_bot_offset=-4.0, open_bottom=True
    )
    for sy, side_tag in ((-1.0, "right"), (1.0, "left")):
        for sx, end_tag in ((1.0, "front"), (-1.0, "rear")):
            yc = sy * 1120.0
            strip_box = bd.Pos(sx * 1340.0, yc, 267.0) * bd.Box(740.0, 180.0, 14.0)
            strip = glow_shell & strip_box
            strip.label = f"ground_glow_{end_tag}_{side_tag}"
            front_leds.append(strip)

    return visors, front_leds, rear_leds


@memo
def _build_wheel_arches_and_liners():
    """Sculpted obsidian wheel-arch eyebrow flares (Z >= 392) & conformal inner mud-liners."""
    flare_shell = _master_shell(
        inset_outer=-11.0, inset_inner=-1.5, open_bottom=True
    )
    inner_body_vol = master_body_solid(inset=28.0)

    flares = []
    liners = []

    for sx, end_tag in ((1.0, "front"), (-1.0, "rear")):
        ax = sx * AXLE_X
        for sy, side_tag in ((-1.0, "right"), (1.0, "left")):
            yc = sy * (WHEELHOUSE_INNER_Y + 260.0)
            # Outer eyebrow flare ring strictly above obsidian rocker skirt (Z >= 392)
            outer_cyl = bd.Rot(90, 0, 0) * bd.Cylinder(WHEELHOUSE_R + 34.0, 520.0)
            inner_cyl = bd.Rot(90, 0, 0) * bd.Cylinder(WHEELHOUSE_R + 4.0, 560.0)
            ring = bd.Pos(ax, yc, TIRE_RADIUS) * (outer_cyl - inner_cyl)
            above_skirt = bd.Pos(ax, yc, 650.0) * bd.Box(
                1200.0, 600.0, 516.0
            )  # Z = 392..908
            flare = (flare_shell & ring) & above_skirt
            flare.label = f"wheel_flare_{end_tag}_{side_tag}"
            flares.append(flare)

            # Inner curved wheelhouse tub liner trimmed strictly inside master_body_solid(inset=28)
            liner_w = 340.0
            liner_yc = sy * (WHEELHOUSE_INNER_Y + liner_w / 2.0)
            l_out = bd.Rot(90, 0, 0) * bd.Cylinder(WHEELHOUSE_R + 14.0, liner_w)
            l_in = bd.Rot(90, 0, 0) * bd.Cylinder(WHEELHOUSE_R + 2.0, liner_w + 10.0)
            back_yc = sy * (WHEELHOUSE_INNER_Y + 6.0)
            back_disk = (
                bd.Pos(ax, back_yc, TIRE_RADIUS)
                * bd.Rot(90, 0, 0)
                * bd.Cylinder(WHEELHOUSE_R + 14.0, 12.0)
            )
            tub = (bd.Pos(ax, liner_yc, TIRE_RADIUS) * (l_out - l_in)) + back_disk
            above_floor = bd.Pos(ax, liner_yc, 650.0) * bd.Box(
                1000.0, 500.0, 596.0
            )  # Z = 352..948
            liner = (tub & above_floor) & inner_body_vol
            liner.label = f"wheel_liner_{end_tag}_{side_tag}"
            liners.append(liner)

    return flares, liners


@memo
def _build_autonomous_sensor_pods():
    """Twin sleek dorsal aero sensor fins housing 360 deg LiDAR domes, cyan status halos & cameras."""
    fairings = []
    optics = []
    halos = []

    for sx, end_tag in ((1.0, "front"), (-1.0, "rear")):
        # Positioned strictly ahead/aft of boomerang roof arch (arch ends at |X| = 2013)
        xc = sx * 2245.0
        pod_pts = [
            (xc - sx * 160.0, 2522.0),
            (xc + sx * 155.0, 2522.0),
            (xc + sx * 115.0, 2584.0),
            (xc - sx * 100.0, 2592.0),
        ]
        f_mid = bd.Face(
            bd.Wire.make_polygon([(x, 0.0, z) for x, z in pod_pts], close=True)
        )
        base_fin = bd.Pos(0.0, -90.0, 0.0) * bd.extrude(
            f_mid, amount=180.0, dir=(0, 1, 0)
        )

        cheek_pts = [
            (xc - sx * 135.0, 2522.0),
            (xc + sx * 125.0, 2522.0),
            (xc + sx * 85.0, 2562.0),
            (xc - sx * 80.0, 2568.0),
        ]
        c_face = bd.Face(
            bd.Wire.make_polygon([(x, 0.0, z) for x, z in cheek_pts], close=True)
        )
        cheeks = bd.Pos(0.0, -140.0, 0.0) * bd.extrude(
            c_face, amount=280.0, dir=(0, 1, 0)
        )
        fairing = base_fin + cheeks

        # Cut recessed forward-facing LiDAR optical bezel pocket
        opt_cut = bd.Pos(xc + sx * 122.0, 0.0, 2552.0) * bd.Box(72.0, 200.0, 44.0)
        fairing = fairing - opt_cut
        fairing.label = f"sensor_pod_{end_tag}"
        fairings.append(fairing)

        # Smoked obsidian optical LiDAR window + top 360 deg puck (Z = 2594..2628)
        optic_box = bd.Pos(xc + sx * 114.0, 0.0, 2552.0) * bd.Box(44.0, 188.0, 36.0)
        puck = bd.Pos(xc, 0.0, 2612.0) * bd.Cylinder(54.0, 30.0)
        optic = optic_box + puck
        optic.label = f"lidar_optics_{end_tag}"
        optics.append(optic)

        # Glowing cyan autonomous-active status ring around top LiDAR dome
        ring_out = bd.Cylinder(58.0, 6.0)
        ring_in = bd.Cylinder(55.0, 8.0)
        halo = bd.Pos(xc, 0.0, 2618.0) * (ring_out - ring_in)
        halo.label = f"lidar_halo_{end_tag}"
        halos.append(halo)

    return fairings, optics, halos


@model
def body():
    """Complete Aura-20 exterior aerodynamic body, titanium exoskeleton, lights & sensors."""
    mats = make_body_materials()

    skirt = apply_look(_build_lower_rocker_skirt(), mats, "obsidian", "aero_rocker_skirt")
    hull = apply_look(_build_pearl_lower_hull(), mats, "pearl", "pearl_lower_hull")
    roof = apply_look(
        _build_floating_roof_canopy(), mats, "pearl", "floating_roof_canopy"
    )

    exo_cage, pillar_cores = _build_titanium_exoskeleton()
    apply_look(exo_cage, mats, "champagne")
    apply_look(pillar_cores, mats, "obsidian")

    visors, f_leds, r_leds = _build_visors_and_lights()
    visors = [apply_look(p, mats, "obsidian") for p in visors]
    f_leds = [apply_look(p, mats, "led_front") for p in f_leds]
    r_leds = [apply_look(p, mats, "led_rear") for p in r_leds]

    flares, liners = _build_wheel_arches_and_liners()
    flares = [apply_look(p, mats, "obsidian") for p in flares]
    liners = [apply_look(p, mats, "obsidian") for p in liners]

    sensor_fairings, sensor_optics, sensor_halos = _build_autonomous_sensor_pods()
    sensor_fairings = [apply_look(p, mats, "pearl") for p in sensor_fairings]
    sensor_optics = [apply_look(p, mats, "obsidian") for p in sensor_optics]
    sensor_halos = [apply_look(p, mats, "led_front") for p in sensor_halos]

    return bd.Compound(
        children=[
            skirt,
            hull,
            roof,
            exo_cage,
            pillar_cores,
            bd.Compound(children=visors, label="aero_visors"),
            bd.Compound(children=f_leds + sensor_halos, label="front_and_ground_leds"),
            bd.Compound(children=r_leds, label="rear_leds"),
            bd.Compound(children=flares, label="wheel_flares"),
            bd.Compound(children=liners, label="wheel_liners"),
            bd.Compound(children=sensor_fairings, label="sensor_pods"),
            bd.Compound(children=sensor_optics, label="sensor_optics"),
        ],
        label="body",
    )


if __name__ == "__main__":
    body()
