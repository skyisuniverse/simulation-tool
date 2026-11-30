"""Cryogenic Moss-Rosenberg spherical cargo tank system, piping, and hose crane.

Includes:
  - Three insulated aluminum Moss-type spherical cryogenic cargo tanks (13.0 m
    forward, 14.4 m midships & aft) with meridional cladding ribs, stainless
    equatorial structural rings, electric-cyan dome bands, and polar pipe towers
  - Three cylindrical dark-steel support skirts seated on the double bottom
  - Centerline overhead cryogenic pipe rack & access catwalk with portal trestles,
    4 stainless liquid/vapor manifold headers, and 3 tall safety vent masts
  - Port midships electric BOG reliquefaction & cargo compressor deckhouse
  - Port & starboard midships shore loading manifolds with drip trays & color-coded
    cryogenic valves (liquid blue, vapor yellow, ESD red)
  - Articulated starboard midships electro-hydraulic hose-handling crane
    (360-deg slewing turret + luffing boom)
"""

from __future__ import annotations

import math
import build123d as bd
from cad import model
from cad.build123d import materials, mechanism_state, memo, paint

from lib.params import (
    COL_DARK_STEEL,
    COL_EV_CYAN,
    COL_LIGHT_GREY,
    COL_SAFETY_YELLOW,
    COL_STAINLESS,
    COL_VALVE_BLUE,
    COL_VALVE_RED,
    COL_WALKWAY,
    COL_WHITE,
    CRANE_PEDESTAL_H,
    CRANE_X,
    CRANE_Y,
    DOUBLE_BOTTOM_H,
    MANIFOLD_X,
    PIPE_BRIDGE_Z,
    TANKS,
    Z_MAIN_DECK,
    apply_finish,
    marine_aluminum,
    marine_stainless,
    marine_steel,
    smoked_bridge_glass,
)

# Crane joint datums (pivot sits cleanly 485 mm forward of turret machinery house)
CRANE_TURRET_Z0 = Z_MAIN_DECK + CRANE_PEDESTAL_H + 30.0  # 15,730 mm (30 mm bearing gap)
CRANE_PIVOT_X = CRANE_X + 1_480.0
CRANE_PIVOT_Y = CRANE_Y
CRANE_PIVOT_Z = CRANE_TURRET_Z0 + 1_750.0                # 17,480 mm


@memo
def _build_moss_tank_solid(tx: float, tr: float, tz: float) -> bd.Solid:
    """Build one complete Moss-Rosenberg spherical cryogenic tank + welded support skirt.

    Unifying the insulated sphere, stainless equatorial ring, meridional cladding
    ribs, polar dome trunk, and cylindrical lower support skirt into one multi-painted
    structural solid mirrors real welded Moss tank construction and eliminates
    redundant concentric sphere-vs-cylinder interference checks.
    """
    # 1. Primary insulated aluminum spherical cryogenic pressure vessel
    sphere = bd.Pos(tx, 0.0, tz) * bd.Sphere(radius=tr)

    # 2. Stainless steel equatorial structural ring collar around equator (Z = tz-80 .. tz+440)
    eq_ring = (
        bd.Pos(tx, 0.0, tz - 80.0)
        * bd.Cylinder(
            radius=tr + 160.0,
            height=520.0,
            align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
        )
    )
    # 3. Welded cylindrical dark-steel support skirt extending down to double bottom (Z=2,400)
    skirt_r_out = tr + 150.0
    skirt_h = (tz - 60.0) - DOUBLE_BOTTOM_H
    skirt = (
        bd.Pos(tx, 0.0, DOUBLE_BOTTOM_H)
        * (
            bd.Cylinder(
                radius=skirt_r_out,
                height=skirt_h,
                align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
            )
            - bd.Cylinder(
                radius=tr - 220.0,
                height=skirt_h - 300.0,
                align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
            )
        )
    )
    body = sphere + eq_ring + skirt

    # 4. 12 meridional aluminum cladding ribs on the upper hemisphere
    rib_r_outer = tr + 75.0
    upper_clip = bd.Pos(tx, 0.0, tz + 420.0) * bd.Box(
        2.2 * rib_r_outer,
        2.2 * rib_r_outer,
        rib_r_outer + 300.0,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    for k in range(6):
        deg = k * 30.0
        hoop = (
            bd.Pos(tx, 0.0, tz)
            * bd.Rot(0.0, 0.0, deg)
            * bd.Rot(90.0, 0.0, 0.0)
            * bd.Cylinder(radius=rib_r_outer, height=130.0)
        )
        body = body + (hoop & upper_clip)

    # 5. Polar cryogenic dome trunk rising from crown to 60 mm below pipe bridge
    dome_z0 = tz + tr - 550.0
    dome_z1 = PIPE_BRIDGE_Z - 60.0
    dome_trunk = (
        bd.Pos(tx, 0.0, dome_z0)
        * bd.Cylinder(
            radius=1_480.0,
            height=dome_z1 - dome_z0,
            align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
        )
    )
    dome_flange = (
        bd.Pos(tx, 0.0, dome_z1 - 240.0)
        * bd.Cylinder(
            radius=1_680.0,
            height=240.0,
            align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
        )
    )
    cyan_collar = (
        bd.Pos(tx, 0.0, dome_z1 - 680.0)
        * bd.Cylinder(
            radius=1_560.0,
            height=300.0,
            align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
        )
    )
    body = (body + dome_trunk + dome_flange + cyan_collar).solids()[0]
    return body


def _make_moss_tanks() -> list[bd.Solid]:
    """Build and multi-paint all 3 Moss spherical cryogenic cargo tanks."""
    parts: list[bd.Solid] = []
    mat_white = materials.powder_coat(COL_WHITE, finish="satin")
    mat_ss = marine_stainless()[0]
    mat_cyan = materials.powder_coat(COL_EV_CYAN, finish="gloss")
    mat_dark = materials.powder_coat(COL_DARK_STEEL, finish="matte")

    for name, tx, tr, tz in TANKS:
        tank = _build_moss_tank_solid(tx, tr, tz)
        tank.label = name
        tank.material = mat_white

        ss_faces = []
        cyan_faces = []
        dark_faces = []
        dome_z1 = PIPE_BRIDGE_Z - 60.0
        for f in tank.faces():
            bb = f.bounding_box()
            c = f.center()
            if bb.max.Z <= tz - 70.0:
                dark_faces.append(f)
            elif bb.min.Z >= tz - 100.0 and bb.max.Z <= tz + 460.0:
                if math.hypot(c.X - tx, c.Y) >= tr + 40.0:
                    ss_faces.append(f)
            elif bb.min.Z >= dome_z1 - 700.0 and bb.max.Z <= dome_z1 - 360.0:
                if math.hypot(c.X - tx, c.Y) >= 1_510.0:
                    cyan_faces.append(f)
            elif bb.min.Z >= dome_z1 - 260.0:
                ss_faces.append(f)

        if dark_faces:
            paint(tank, dark_faces, mat_dark)
        if ss_faces:
            paint(tank, ss_faces, mat_ss)
        if cyan_faces:
            paint(tank, cyan_faces, mat_cyan)
        parts.append(tank)
    return parts


def _make_pipe_bridge_and_piping() -> list[bd.Solid]:
    """Overhead centerline cryogenic pipe rack, access catwalk, trestles, headers & vent masts."""
    parts: list[bd.Solid] = []
    bridge_x0 = -20_650.0
    bridge_x1 = 33_500.0
    bridge_len = bridge_x1 - bridge_x0
    bridge_cx = (bridge_x0 + bridge_x1) / 2.0

    # 1. Longitudinal structural steel pipe-bridge box girders (port & starboard stringers)
    girder_h = 340.0
    girder_w = 240.0
    for sign, sname in ((1.0, "port"), (-1.0, "stbd")):
        girder = (
            bd.Pos(bridge_cx, sign * 1_220.0, PIPE_BRIDGE_Z)
            * bd.Box(
                bridge_len,
                girder_w,
                girder_h,
                align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
            )
        )
        parts.append(
            apply_finish(
                girder,
                marine_steel(COL_LIGHT_GREY, roughness=0.45, metalness=0.25),
                f"pipe_bridge_girder_{sname}",
            )
        )

    # 2. Central anti-skid elevated access catwalk between the two girders
    walk_z = PIPE_BRIDGE_Z + 180.0
    walkway = (
        bd.Pos(bridge_cx, 0.0, walk_z)
        * bd.Box(
            bridge_len,
            2_160.0,
            140.0,
            align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
        )
    )
    parts.append(
        apply_finish(
            walkway,
            marine_steel(COL_WALKWAY, roughness=0.65, metalness=0.10),
            "pipe_bridge_catwalk",
        )
    )

    # 3. High-visibility yellow safety handrails along both sides of the elevated catwalk
    rail_h = 1_100.0
    rail_z0 = PIPE_BRIDGE_Z + girder_h
    for sign, sname in ((1.0, "port"), (-1.0, "stbd")):
        ry = sign * 1_220.0
        # Top & mid horizontal rails
        top_rail = (
            bd.Pos(bridge_cx, ry, rail_z0 + rail_h - 60.0)
            * bd.Box(bridge_len, 65.0, 65.0)
        )
        mid_rail = (
            bd.Pos(bridge_cx, ry, rail_z0 + rail_h * 0.52)
            * bd.Box(bridge_len, 50.0, 50.0)
        )
        railing = top_rail + mid_rail
        # Vertical stanchions every 4.5 m
        n_posts = 13
        for i in range(n_posts):
            px = bridge_x0 + 200.0 + i * ((bridge_len - 400.0) / (n_posts - 1))
            post = (
                bd.Pos(px, ry, rail_z0)
                * bd.Box(
                    70.0,
                    65.0,
                    rail_h,
                    align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
                )
            )
            railing = railing + post
        parts.append(
            apply_finish(
                railing.solids()[0],
                marine_steel(COL_SAFETY_YELLOW, roughness=0.35, metalness=0.15),
                f"pipe_bridge_handrail_{sname}",
            )
        )

    # 4. Four portal steel trestles standing squarely on the main deck between hold coamings
    trestle_xs = (-20_350.0, MANIFOLD_X, 16_650.0, 33_200.0)
    leg_y = 1_220.0
    leg_h = PIPE_BRIDGE_Z - Z_MAIN_DECK  # 9,000 mm
    for idx, tx in enumerate(trestle_xs, start=1):
        leg_p = (
            bd.Pos(tx, leg_y, Z_MAIN_DECK)
            * bd.Box(
                380.0,
                320.0,
                leg_h,
                align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
            )
        )
        leg_s = (
            bd.Pos(tx, -leg_y, Z_MAIN_DECK)
            * bd.Box(
                380.0,
                320.0,
                leg_h,
                align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
            )
        )
        cross_top = (
            bd.Pos(tx, 0.0, PIPE_BRIDGE_Z - 420.0)
            * bd.Box(
                340.0,
                2.0 * leg_y - 300.0,
                360.0,
                align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
            )
        )
        cross_mid = (
            bd.Pos(tx, 0.0, Z_MAIN_DECK + 4_200.0)
            * bd.Box(
                280.0,
                2.0 * leg_y - 300.0,
                300.0,
                align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
            )
        )
        trestle = (leg_p + leg_s + cross_top + cross_mid).solids()[0]
        parts.append(
            apply_finish(
                trestle,
                marine_steel(COL_LIGHT_GREY, roughness=0.45, metalness=0.25),
                f"pipe_bridge_trestle_{idx}",
            )
        )

    # 5. Four continuous brushed-stainless cryogenic liquid & vapor manifold pipe headers
    # Placed cleanly outboard of the girders at Y = +-1,720 and +-2,240 on cross-arms
    pipe_specs = [
        ("cryo_header_liquid_1", -1_720.0, 200.0, COL_VALVE_BLUE),
        ("cryo_header_liquid_2", -2_260.0, 200.0, COL_VALVE_BLUE),
        ("cryo_header_vapor_return", 1_740.0, 230.0, COL_SAFETY_YELLOW),
        ("cryo_header_spray_line", 2_280.0, 140.0, COL_STAINLESS),
    ]
    # Cantilever pipe-rack cross-beams at every tank & trestle X
    saddle_xs = (-20_350.0, -11_200.0, MANIFOLD_X, 7_400.0, 16_650.0, 25_200.0, 33_200.0)
    for sx in saddle_xs:
        for sign in (1.0, -1.0):
            arm = (
                bd.Pos(sx, sign * 1_960.0, PIPE_BRIDGE_Z)
                * bd.Box(
                    260.0,
                    1_240.0,
                    220.0,
                    align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
                )
            )
            parts.append(
                apply_finish(
                    arm,
                    marine_steel(COL_DARK_STEEL, roughness=0.45, metalness=0.35),
                    f"pipe_saddle_{int(sx)}_{'p' if sign > 0 else 's'}",
                )
            )

    pipe_z_base = PIPE_BRIDGE_Z + 220.0  # Sits flush atop cantilever arms
    for pname, py, pr, band_col in pipe_specs:
        pipe_z = pipe_z_base + pr
        pipe = (
            bd.Pos(bridge_cx, py, pipe_z)
            * bd.Rot(0.0, 90.0, 0.0)
            * bd.Cylinder(radius=pr, height=bridge_len - 200.0)
        )
        # Add expansion-loop flange rings offset +650 mm from each tank saddle clamp
        for _tname, tx, _tr, _tz in TANKS:
            flange = (
                bd.Pos(tx + 650.0, py, pipe_z)
                * bd.Rot(0.0, 90.0, 0.0)
                * bd.Cylinder(radius=pr + 65.0, height=160.0)
            )
            pipe = pipe + flange
        pipe = pipe.solids()[0]
        pipe.label = pname
        pipe.material = marine_stainless()[0]
        # Color-coded cryogenic line ID bands on flanges
        flange_faces = [
            f for f in pipe.faces()
            if math.hypot(f.center().Y - py, f.center().Z - pipe_z) >= pr + 30.0
        ]
        if flange_faces and band_col != COL_STAINLESS:
            paint(pipe, flange_faces, materials.powder_coat(band_col, finish="gloss"))
        parts.append(pipe)

    # 6. Three tall Pressure-Relief Cryogenic Vent Masts seated cleanly atop the vapor header
    # Vapor return header center Z = pipe_z_base + 230 = 20,950, top Z = 21,180
    for idx, (_tname, tx, _tr, _tz) in enumerate(TANKS, start=1):
        vx = tx + 1_350.0
        vy = 1_740.0
        vz0 = pipe_z_base + 465.0  # 5 mm clear above top of R=230 vapor header
        mast_h = 5_000.0           # Reaches Z = 26,185 mm
        riser = (
            bd.Pos(vx, vy, vz0)
            * bd.Cylinder(
                radius=200.0,
                height=mast_h,
                align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
            )
        )
        # Flared weather/flame-arrestor vent hood at top
        hood = (
            bd.Pos(vx, vy, vz0 + mast_h - 120.0)
            * bd.Cone(
                bottom_radius=200.0,
                top_radius=420.0,
                height=520.0,
                align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
            )
        )
        mast = (riser + hood).solids()[0]
        parts.append(
            apply_finish(
                mast,
                marine_stainless(),
                f"cryo_vent_mast_{idx}",
            )
        )
    return parts


def _make_midships_manifolds_and_compressor() -> list[bd.Solid]:
    """Port & starboard shore loading manifolds, drip trays, overhead crossover & BOG compressor house."""
    parts: list[bd.Solid] = []

    # 1. Port Midships Electric BOG Reliquefaction & Cargo Compressor Deckhouse
    # Sits cleanly at X = -1,900, Y = +7,250 (275 mm clear inboard of port manifold drip tray)
    comp_x = MANIFOLD_X
    comp_y = 7_250.0
    comp_l = 4_800.0
    comp_w = 2_800.0
    comp_h = 3_400.0
    comp_house = (
        bd.Pos(comp_x, comp_y, Z_MAIN_DECK)
        * bd.Box(
            comp_l,
            comp_w,
            comp_h,
            align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
        )
    )
    parts.append(
        apply_finish(
            comp_house,
            marine_steel(COL_WHITE, roughness=0.38, metalness=0.14),
            "bog_compressor_deckhouse",
        )
    )
    # Twin horizontal cryogenic reliquefaction heat-exchanger drums atop compressor house
    for d_idx, dy in enumerate((-680.0, 680.0), start=1):
        drum = (
            bd.Pos(comp_x, comp_y + dy, Z_MAIN_DECK + comp_h + 480.0)
            * bd.Rot(0.0, 90.0, 0.0)
            * bd.Cylinder(radius=460.0, height=3_800.0)
        )
        # Saddles connecting drum to roof
        for sx in (-1_200.0, 1_200.0):
            sad = (
                bd.Pos(comp_x + sx, comp_y + dy, Z_MAIN_DECK + comp_h)
                * bd.Box(
                    240.0,
                    640.0,
                    360.0,
                    align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
                )
            )
            drum = drum + sad
        parts.append(
            apply_finish(
                drum.solids()[0],
                marine_stainless(),
                f"reliquefaction_drum_{d_idx}",
            )
        )

    # 2. Port & Starboard Midships Shore Loading Manifold Stations (X = MANIFOLD_X)
    nozzle_xs = (
        MANIFOLD_X - 1_200.0,
        MANIFOLD_X - 400.0,
        MANIFOLD_X + 400.0,
        MANIFOLD_X + 1_200.0,
    )
    valve_cols = (COL_VALVE_BLUE, COL_VALVE_BLUE, COL_SAFETY_YELLOW, COL_VALVE_RED)

    for sign, sname in ((1.0, "port"), (-1.0, "stbd")):
        my = sign * 9_750.0
        # Stainless cryogenic spill drip tray on main deck
        tray = (
            bd.Pos(MANIFOLD_X, my, Z_MAIN_DECK)
            * bd.Box(
                3_800.0,
                1_650.0,
                260.0,
                align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
            )
        )
        parts.append(
            apply_finish(
                tray,
                marine_stainless(roughness=0.35),
                f"manifold_drip_tray_{sname}",
            )
        )

        # Manifold support frame rising from drip tray
        frame_z = Z_MAIN_DECK + 260.0
        for fx in (MANIFOLD_X - 1_650.0, MANIFOLD_X + 1_650.0):
            post = (
                bd.Pos(fx, my - sign * 250.0, frame_z)
                * bd.Box(
                    220.0,
                    220.0,
                    1_950.0,
                    align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
                )
            )
            parts.append(
                apply_finish(
                    post,
                    marine_steel(COL_DARK_STEEL, roughness=0.45, metalness=0.35),
                    f"manifold_frame_{sname}_{int(fx)}",
                )
            )

        # 4 flanged cryogenic shore-connection nozzles with color-coded ESD valves
        noz_z = Z_MAIN_DECK + 1_750.0
        for n_idx, (nx, vcol) in enumerate(zip(nozzle_xs, valve_cols), start=1):
            pipe_body = (
                bd.Pos(nx, my, noz_z)
                * bd.Rot(90.0, 0.0, 0.0)
                * bd.Cylinder(radius=170.0, height=1_500.0)
            )
            flange = (
                bd.Pos(nx, my + sign * 750.0, noz_z)
                * bd.Rot(90.0, 0.0, 0.0)
                * bd.Cylinder(radius=280.0, height=110.0)
            )
            nozzle = (pipe_body + flange).solids()[0]
            parts.append(
                apply_finish(
                    nozzle,
                    marine_stainless(),
                    f"manifold_nozzle_{sname}_{n_idx}",
                )
            )
            # Valve actuator dome above each manifold nozzle
            valve = (
                bd.Pos(nx, my - sign * 120.0, noz_z + 170.0)
                * bd.Cylinder(
                    radius=160.0,
                    height=440.0,
                    align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
                )
            )
            parts.append(
                apply_finish(
                    valve,
                    marine_steel(vcol, roughness=0.30, metalness=0.25),
                    f"manifold_valve_{sname}_{n_idx}",
                )
            )

    # 3. Transverse Overhead Crossover Pipe Bridge linking both shore manifolds to centerline rack
    # Placed at X = MANIFOLD_X +- 580 so both pipes cleanly clear Trestle #2 (X=-1,900+-190)
    # and saddle arms (X=-1,900+-130) by >215 mm on each side.
    cross_z = Z_MAIN_DECK + 4_550.0  # 16,050 mm (clears compressor house + drums cleanly)
    for idx, cx_off in enumerate((-580.0, 580.0), start=1):
        # Spans Y = -6,050 to +9,200 (clears starboard crane pedestal at Y=-7,900 by >1,000 mm)
        cross_pipe = (
            bd.Pos(MANIFOLD_X + cx_off, 1_575.0, cross_z)
            * bd.Rot(90.0, 0.0, 0.0)
            * bd.Cylinder(radius=170.0, height=15_250.0)
        )
        # Vertical riser up to underside of overhead longitudinal liquid/vapor headers
        riser_y = -1_720.0 if idx == 1 else 1_740.0
        riser_up = (
            bd.Pos(MANIFOLD_X + cx_off, riser_y, cross_z)
            * bd.Cylinder(
                radius=165.0,
                height=(PIPE_BRIDGE_Z + 215.0) - cross_z,
                align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
            )
        )
        # Vertical drop down to port manifold at Y = +9,200 (clear of compressor & valves)
        drop_port = (
            bd.Pos(MANIFOLD_X + cx_off, 9_200.0, Z_MAIN_DECK + 1_940.0)
            * bd.Cylinder(
                radius=160.0,
                height=cross_z - (Z_MAIN_DECK + 1_940.0),
                align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
            )
        )
        # Vertical drop down inboard of starboard crane at Y = -6,050
        drop_stbd = (
            bd.Pos(MANIFOLD_X + cx_off, -6_050.0, Z_MAIN_DECK + 1_750.0)
            * bd.Cylinder(
                radius=160.0,
                height=cross_z - (Z_MAIN_DECK + 1_750.0),
                align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
            )
        )
        header = (cross_pipe + riser_up + drop_port + drop_stbd).solids()[0]
        parts.append(
            apply_finish(
                header,
                marine_stainless(),
                f"midships_crossover_header_{idx}",
            )
        )

    return parts


def _make_hose_crane() -> tuple[bd.Solid, bd.Solid, bd.Solid]:
    """Starboard midships electro-hydraulic cryogenic hose-handling crane (pedestal, turret, boom)."""
    # 1. Fixed cylindrical steel pedestal seated flush on Z_MAIN_DECK
    base_flange = (
        bd.Pos(CRANE_X, CRANE_Y, Z_MAIN_DECK)
        * bd.Cylinder(
            radius=960.0,
            height=220.0,
            align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
        )
    )
    column = (
        bd.Pos(CRANE_X, CRANE_Y, Z_MAIN_DECK + 220.0)
        * bd.Cylinder(
            radius=740.0,
            height=CRANE_PEDESTAL_H - 220.0,
            align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
        )
    )
    ped = (base_flange + column).solids()[0]
    ped.label = "crane_pedestal"
    ped.material = materials.powder_coat(COL_SAFETY_YELLOW, finish="satin")
    flange_faces = [f for f in ped.faces() if f.bounding_box().max.Z <= Z_MAIN_DECK + 230.0]
    if flange_faces:
        paint(ped, flange_faces, materials.powder_coat(COL_DARK_STEEL, finish="matte"))

    # 2. Slewing crane turret housing + operator cabin + boom pivot clevis (30 mm gap above pedestal)
    turret_base = (
        bd.Pos(CRANE_X, CRANE_Y, CRANE_TURRET_Z0)
        * bd.Cylinder(
            radius=820.0,
            height=380.0,
            align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
        )
    )
    # Main machinery house & counterweight block
    mach_house = (
        bd.Pos(CRANE_X - 280.0, CRANE_Y, CRANE_TURRET_Z0 + 380.0)
        * bd.Box(
            2_550.0,
            1_720.0,
            2_100.0,
            align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
        )
    )
    # Upper hydraulic winch & A-frame gantry head
    gantry = (
        bd.Pos(CRANE_X - 450.0, CRANE_Y, CRANE_TURRET_Z0 + 2_480.0)
        * bd.Box(
            1_100.0,
            1_320.0,
            1_450.0,
            align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
        )
    )
    # Twin forward boom pivot clevis ears projecting ahead of machinery house
    clevis_z0 = CRANE_TURRET_Z0 + 1_100.0
    ear_p = (
        bd.Pos(CRANE_X + 1_320.0, CRANE_Y + 460.0, clevis_z0)
        * bd.Box(
            980.0,
            160.0,
            1_200.0,
            align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
        )
    )
    ear_s = (
        bd.Pos(CRANE_X + 1_320.0, CRANE_Y - 460.0, clevis_z0)
        * bd.Box(
            980.0,
            160.0,
            1_200.0,
            align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
        )
    )
    # Operator control cab on port side of turret
    cab = (
        bd.Pos(CRANE_X + 280.0, CRANE_Y + 1_120.0, CRANE_TURRET_Z0 + 520.0)
        * bd.Box(
            1_350.0,
            880.0,
            1_750.0,
            align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
        )
    )
    turret = (turret_base + mach_house + gantry + ear_p + ear_s + cab).solids()[0]
    turret.label = "crane_turret"
    turret.material = materials.powder_coat(COL_SAFETY_YELLOW, finish="satin")
    # Paint dark counterweight trim and cab window face
    dark_faces = [
        f for f in turret.faces()
        if f.bounding_box().max.X <= CRANE_X - 1_450.0
        or (f.center().Y >= CRANE_Y + 950.0 and f.normal_at().X > 0.85)
    ]
    if dark_faces:
        paint(turret, dark_faces, materials.powder_coat(COL_DARK_STEEL, finish="gloss"))

    # 3. Tapered electro-hydraulic luffing boom (fits cleanly between clevis ears with 40 mm gap)
    # Pivot centered at (CRANE_PIVOT_X, CRANE_PIVOT_Y, CRANE_PIVOT_Z), extends along +X
    boom_len = 10_600.0
    # Loft from root rectangular section (680 wide x 720 tall) to tip (420 wide x 440 tall)
    root_face = bd.Plane.YZ.offset(CRANE_PIVOT_X - 180.0) * bd.Pos(CRANE_PIVOT_Y, CRANE_PIVOT_Z) * bd.Rectangle(660.0, 720.0)
    tip_face = bd.Plane.YZ.offset(CRANE_PIVOT_X + boom_len) * bd.Pos(CRANE_PIVOT_Y, CRANE_PIVOT_Z) * bd.Rectangle(400.0, 440.0)
    boom_arm = bd.loft([root_face, tip_face], ruled=True)

    # Tip sheave pulley wheel housing & compact stowed hoist hook block
    sheave = (
        bd.Pos(CRANE_PIVOT_X + boom_len + 140.0, CRANE_PIVOT_Y, CRANE_PIVOT_Z)
        * bd.Rot(90.0, 0.0, 0.0)
        * bd.Cylinder(radius=340.0, height=340.0)
    )
    cable = (
        bd.Pos(CRANE_PIVOT_X + boom_len + 140.0, CRANE_PIVOT_Y, CRANE_PIVOT_Z - 680.0)
        * bd.Cylinder(
            radius=52.0,
            height=480.0,
            align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
        )
    )
    hook_block = (
        bd.Pos(CRANE_PIVOT_X + boom_len + 140.0, CRANE_PIVOT_Y, CRANE_PIVOT_Z - 1_280.0)
        * bd.Box(
            360.0,
            280.0,
            620.0,
            align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
        )
    )
    boom = (boom_arm + sheave + cable + hook_block).solids()[0]
    boom.label = "crane_boom"
    boom.material = materials.powder_coat(COL_SAFETY_YELLOW, finish="satin")
    hook_faces = [f for f in boom.faces() if f.bounding_box().max.Z <= CRANE_PIVOT_Z - 350.0]
    if hook_faces:
        paint(boom, hook_faces, materials.powder_coat(COL_DARK_STEEL, finish="satin"))

    return ped, turret, boom


@model
def cargo_system():
    """Complete cryogenic Moss cargo tank, pipe-rack, manifold, and hose-crane assembly."""
    ped, turret, boom = _make_hose_crane()

    # Revolute joint 1: 360-deg crane slewing about vertical Z axis
    slew_joint = bd.RevoluteJoint(
        "crane_slew",
        ped,
        axis=bd.Axis((CRANE_X, CRANE_Y, CRANE_TURRET_Z0), (0, 0, 1)),
        angular_range=(-180.0, 180.0),
    )
    bd.RigidJoint("crane_slew", turret, slew_joint.location)
    slew_joint.connect_to(turret.joints["crane_slew"], angle=0.0)

    # Revolute joint 2: boom luffing about -Y axis (+angle pitches boom UP)
    luff_joint = bd.RevoluteJoint(
        "crane_luff",
        turret,
        axis=bd.Axis((CRANE_PIVOT_X, CRANE_PIVOT_Y, CRANE_PIVOT_Z), (0, -1, 0)),
        angular_range=(-5.0, 62.0),
    )
    bd.RigidJoint("crane_luff", boom, luff_joint.location)
    # Connect stowed at +18 deg elevation as built
    luff_joint.connect_to(boom.joints["crane_luff"], angle=18.0)

    parts = [
        *_make_moss_tanks(),
        *_make_pipe_bridge_and_piping(),
        *_make_midships_manifolds_and_compressor(),
        ped,
        turret,
        boom,
    ]
    assembly = bd.Compound(children=parts, label="cargo_system")
    mechanism_state(assembly, "stowed", crane_slew=0.0, crane_luff=18.0)
    mechanism_state(assembly, "hose_transfer", crane_slew=-82.0, crane_luff=36.0)
    return assembly


if __name__ == "__main__":
    cargo_system()
