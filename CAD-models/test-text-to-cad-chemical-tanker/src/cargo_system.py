"""IMO Type II Chemical Cargo System: segregated stainless tanks, external deck girders,
pipe rack, catwalk, midships cargo manifold, and articulated hose-handling crane.

Includes:
  - 12 internal segregated duplex 2205 stainless-steel cargo tanks (6 pairs, hopper-chamfered)
  - 7 external transverse structural deck girders (signature stainless chemical tanker feature)
  - 12 tank access domes, electric deepwell pump heads (Framo-style), P/V breather stacks & risers
  - Central elevated longitudinal pipe rack with 14 parallel stainless chemical & utility pipelines
  - Elevated crew safety catwalk (flying bridge) from MCS house to forecastle with handrails
  - Midships transverse 8-line flanged chemical cargo manifold with drip trays & valve handwheels
  - Articulated centerline portal-mounted electric-hydraulic hose-handling crane (slew + luff joints)
"""

import build123d as bd
from bd_materials import metals
from cad import model
from cad.build123d import materials, memo

from lib import spec


@memo
def _build_internal_cargo_tanks() -> list[bd.Solid]:
    """Build 12 segregated duplex stainless-steel cargo tanks strictly inside the double hull."""
    mat_ss = materials.brushed(substrate=metals.stainless())
    parts: list[bd.Solid] = []

    # Port tank cross-section in YZ plane (strictly clear of double-hull cargo hold walls & hoppers)
    # Cargo hold cavity: Z=12..84, |Y|<=68, hopper slope (56,12)->(68,24)
    # Tank envelope: Z=14..82, Y=3..64, hopper chamfer (53,14)->(64,25)
    port_yz = [
        (0.0, spec.TANK_HALF_GAP_CL, spec.TANK_Z_MIN),
        (0.0, 53.0, spec.TANK_Z_MIN),
        (0.0, spec.TANK_OUTER_Y, 25.0),
        (0.0, spec.TANK_OUTER_Y, spec.TANK_Z_MAX),
        (0.0, spec.TANK_HALF_GAP_CL, spec.TANK_Z_MAX),
    ]
    stbd_yz = [(0.0, -y, z) for (_, y, z) in reversed(port_yz)]

    def _make_tank_solid(pts_yz: list[tuple[float, float, float]]) -> bd.Solid:
        edges = [
            bd.Edge.make_line(pts_yz[i], pts_yz[(i + 1) % len(pts_yz)])
            for i in range(len(pts_yz))
        ]
        return bd.extrude(bd.Face(bd.Wire(edges)), amount=spec.TANK_LEN, dir=(1, 0, 0)).solids()[0]

    port_proto = _make_tank_solid(port_yz)
    stbd_proto = _make_tank_solid(stbd_yz)

    for idx, cx in enumerate(spec.TANK_CENTER_XS, start=1):
        x0 = cx - spec.TANK_LEN / 2.0
        # Number tanks forward-to-aft or aft-to-forward; label clearly as bay 1..6 (aft=6, fwd=1)
        tank_num = spec.N_TANK_PAIRS + 1 - idx
        p_tank = bd.Pos(x0, 0.0, 0.0) * port_proto
        p_tank.label = f"cargo_tank_{tank_num}p"
        p_tank.material = mat_ss
        p_tank.color = spec.COLOR_STAINLESS
        parts.append(p_tank)

        s_tank = bd.Pos(x0, 0.0, 0.0) * stbd_proto
        s_tank.label = f"cargo_tank_{tank_num}s"
        s_tank.material = mat_ss
        s_tank.color = spec.COLOR_STAINLESS
        parts.append(s_tank)

    return parts


@memo
def _build_deck_girders() -> list[bd.Solid]:
    """Build 7 external transverse T-beam structural deck girders (signature chemical tanker feature)."""
    mat_girder = materials.powder_coat("#DDE3E8", finish="satin", substrate=metals.mild_steel())
    parts: list[bd.Solid] = []

    span = spec.GIRDER_HALF_SPAN * 2.0  # 148.0 mm
    web_h = 3.2
    flange_h = 0.8
    # T-section cross-section built once at X=0, Z=86..90
    web = bd.Pos(0.0, 0.0, spec.GIRDER_Z_MIN + web_h / 2.0) * bd.Box(2.0, span, web_h)
    flange = bd.Pos(0.0, 0.0, spec.GIRDER_Z_MIN + web_h + flange_h / 2.0) * bd.Box(spec.GIRDER_THICK, span, flange_h)
    girder_proto = (web + flange).solids()[0]

    for idx, gx in enumerate(spec.TANK_BULKHEAD_XS, start=1):
        g = bd.Pos(gx, 0.0, 0.0) * girder_proto
        g.label = f"deck_transverse_girder_{idx}"
        g.material = mat_girder
        g.color = "#DDE3E8"
        parts.append(g)

    return parts


@memo
def _build_tank_domes_and_pumps() -> list[bd.Solid]:
    """Build 12 stainless cargo tank access domes, electric deepwell pumps, P/V stacks, and branch pipes."""
    mat_ss = materials.brushed(substrate=metals.stainless())
    mat_teal = materials.powder_coat(spec.COLOR_EV_TEAL, finish="satin", substrate=metals.aluminum())
    mat_dark = materials.powder_coat(spec.COLOR_STEEL_DARK, finish="satin", substrate=metals.mild_steel())

    parts: list[bd.Solid] = []
    z0 = spec.Z_MAIN_DECK  # 86.0

    # Prototypes built at origin (X=0, Y=0)
    # 1. Bolted Tank Access Coaming & Dome Cover (Z = 86..91.2)
    coaming = bd.Pos(0.0, 0.0, z0 + 2.0) * bd.Cylinder(7.2, 4.0)
    flange = bd.Pos(0.0, 0.0, z0 + 4.4) * bd.Cylinder(8.2, 0.8)
    lid = bd.Pos(0.0, 0.0, z0 + 5.1) * bd.Cylinder(7.6, 0.6)
    dome_proto = (coaming + flange + lid).solids()[0]

    # 2. Electric Deepwell Cargo Pump Head (vertical stainless pedestal + EV teal electric motor)
    pump_base = bd.Pos(0.0, 0.0, z0 + 2.2) * bd.Cylinder(3.4, 4.4)       # Z = 86.0..90.4
    pump_motor = bd.Pos(0.0, 0.0, z0 + 5.9) * bd.Cylinder(3.0, 3.0)      # Z = 90.4..93.4
    pump_cap = bd.Pos(0.0, 0.0, z0 + 7.8) * bd.Cylinder(2.4, 0.8)        # Z = 93.4..94.2

    # 3. High-Velocity Pressure/Vacuum (P/V) Chemical Breather Valve Stack (Z = 86..98.5)
    pv_flange = bd.Pos(0.0, 0.0, z0 + 0.5) * bd.Cylinder(2.4, 1.0)
    pv_stem = bd.Pos(0.0, 0.0, z0 + 6.0) * bd.Cylinder(1.2, 10.0)
    pv_hood = bd.Pos(0.0, 0.0, z0 + 11.7) * bd.Cone(2.6, 1.0, 1.8)
    pv_proto = (pv_flange + pv_stem + pv_hood).solids()[0]

    for idx, cx in enumerate(spec.TANK_CENTER_XS, start=1):
        tank_num = spec.N_TANK_PAIRS + 1 - idx
        for side, s_tag in ((1.0, "p"), (-1.0, "s")):
            # Tank dome centered at (cx, side * 44)
            dome = bd.Pos(cx, side * 44.0, 0.0) * dome_proto
            dome.label = f"tank_dome_{tank_num}{s_tag}"
            dome.material = mat_ss
            dome.color = spec.COLOR_STAINLESS
            parts.append(dome)

            # Deepwell pump at (cx + 14.0, side * 32.0) — strictly clear of crane portal legs (|Y|=17.5, X=13..23)
            px = cx + 14.0
            py = side * 32.0
            pb = bd.Pos(px, py, 0.0) * pump_base
            pb.label = f"deepwell_pump_base_{tank_num}{s_tag}"
            pb.material = mat_ss
            pb.color = spec.COLOR_STAINLESS
            parts.append(pb)

            pm = bd.Pos(px, py, 0.0) * (pump_motor + pump_cap).solids()[0]
            pm.label = f"deepwell_pump_motor_{tank_num}{s_tag}"
            pm.material = mat_teal
            pm.color = spec.COLOR_EV_TEAL
            parts.append(pm)

            # Transverse stainless discharge branch pipe from pump (|Y|=29.0) cleanly into pipe rack edge (|Y|=14.0)
            # Runs at Z = 91.8 (strictly below longitudinal pipes Z=93.2..94.8 and above girders Z=90.0!)
            y_in = side * 14.0
            y_out = side * 28.8
            y_mid = (y_in + y_out) / 2.0
            branch = (
                bd.Pos(px, y_mid, 91.6)
                * bd.Rot(90, 0, 0)
                * bd.Cylinder(0.8, abs(y_out - y_in))
            )
            branch.label = f"cargo_branch_pipe_{tank_num}{s_tag}"
            branch.material = mat_ss
            branch.color = spec.COLOR_STAINLESS
            parts.append(branch)

            # P/V breather valve stack at (cx - 14.0, side * 54.0)
            pv = bd.Pos(cx - 14.0, side * 54.0, 0.0) * pv_proto
            pv.label = f"pv_breather_{tank_num}{s_tag}"
            pv.material = mat_dark if idx % 2 == 0 else mat_ss
            pv.color = spec.COLOR_STEEL_DARK if idx % 2 == 0 else spec.COLOR_STAINLESS
            parts.append(pv)

    return parts


@memo
def _build_pipe_rack_and_catwalk() -> list[bd.Solid]:
    """Build central longitudinal chemical pipe rack (14 stainless pipes), support trestles,
    and elevated crew safety catwalk (flying bridge) with handrails.
    """
    mat_ss = materials.brushed(substrate=metals.stainless())
    mat_steel = materials.powder_coat("#646E78", finish="satin", substrate=metals.mild_steel())
    mat_grate = materials.powder_coat(spec.COLOR_DECK_GREY, finish="matte", substrate=metals.mild_steel())
    mat_rail = materials.powder_coat(spec.COLOR_CATWALK_YELLOW, finish="satin", substrate=metals.mild_steel())
    mat_n2 = materials.powder_coat("#4A89C7", finish="satin", substrate=metals.stainless())

    parts: list[bd.Solid] = []

    # 1. Pipe Rack & Catwalk H-Frame Support Trestles sitting on top of the 7 transverse girders (Z=90.0)
    # Columns at Y = +/-15.0 (Z=90.0..100.2), pipe support beam at Z=92.0..93.0, catwalk beam at Z=99.0..100.2
    col_p = bd.Pos(0.0, 15.0, 95.1) * bd.Box(1.8, 1.4, 10.2)
    col_s = bd.Pos(0.0, -15.0, 95.1) * bd.Box(1.8, 1.4, 10.2)
    pipe_beam = bd.Pos(0.0, 0.0, 92.5) * bd.Box(1.8, 28.6, 1.0)
    walk_beam = bd.Pos(0.0, 0.0, 99.6) * bd.Box(1.8, 28.6, 1.2)
    trestle_proto = (col_p + col_s + pipe_beam + walk_beam).solids()[0]

    # Add trestles at bulkhead girders (flanking the midships manifold X=-24.5 and X=+2.5 instead of X=-11)
    col_p_full = bd.Pos(0.0, 15.0, 93.1) * bd.Box(1.8, 1.4, 14.2)
    col_s_full = bd.Pos(0.0, -15.0, 93.1) * bd.Box(1.8, 1.4, 14.2)
    trestle_deck_proto = (col_p_full + col_s_full + pipe_beam + walk_beam).solids()[0]

    trestle_idx = 0
    for tx in spec.TANK_BULKHEAD_XS:
        if abs(tx - spec.X_MANIFOLD) < 1.0:
            # Two full-height deck trestles strictly flanking the 8 manifold headers (X = -20.8..-1.2)
            for fx in (-24.5, 2.5):
                trestle_idx += 1
                tr = bd.Pos(fx, 0.0, 0.0) * trestle_deck_proto
                tr.label = f"pipe_trestle_{trestle_idx}"
                tr.material = mat_steel
                tr.color = "#646E78"
                parts.append(tr)
        else:
            trestle_idx += 1
            tr = bd.Pos(tx, 0.0, 0.0) * trestle_proto
            tr.label = f"pipe_trestle_{trestle_idx}"
            tr.material = mat_steel
            tr.color = "#646E78"
            parts.append(tr)

    # 2. 14 Parallel Longitudinal Pipelines resting cleanly on pipe_beam top (Z=93.0 -> center Z=93.85, R=0.80)
    # Spanning X = -270..+236 (506 mm continuous segregated chemical pipelines!)
    pipe_len = 506.0
    pipe_cx = (-270.0 + 236.0) / 2.0  # -17.0
    pipe_r = 0.80
    pipe_z = 93.85  # Bottom at 93.05 (0.05 mm clean clearance above beam Z=93.0), top at 94.65
    pipe_proto = bd.Pos(pipe_cx, 0.0, pipe_z) * bd.Rot(0, 90, 0) * bd.Cylinder(pipe_r, pipe_len)

    # 14 pipes evenly spaced from Y = -13.0 to +13.0 (2.0 mm pitch -> 0.4 mm air gap between adjacent pipes)
    for i in range(14):
        py = -13.0 + i * 2.0
        p = bd.Pos(0.0, py, 0.0) * pipe_proto
        if i in (0, 13):
            # Outer two utility lines: Nitrogen inert-gas header & vapor recovery line (blue-tinted)
            p.label = f"n2_utility_pipe_{'stbd' if i == 0 else 'port'}"
            p.material = mat_n2
            p.color = "#4A89C7"
        else:
            p.label = f"chemical_cargo_pipe_{i}"
            p.material = mat_ss
            p.color = spec.COLOR_STAINLESS
        parts.append(p)

    # 3. Elevated Crew Safety Catwalk (Flying Bridge) from MCS house (X=-282) to forecastle break (X=+344)
    # Deck grating plate: Z = 100.2..101.6, width Y = -6.2..+6.2
    walk_x0 = spec.X_MCS_FWD  # -282.0
    walk_x1 = 344.0
    walk_len = walk_x1 - walk_x0
    walk_cx = (walk_x0 + walk_x1) / 2.0
    catwalk = bd.Pos(walk_cx, 0.0, 100.9) * bd.Box(walk_len, 12.4, 1.4)
    catwalk.label = "crew_catwalk_deck"
    catwalk.material = mat_grate
    catwalk.color = spec.COLOR_DECK_GREY
    parts.append(catwalk)

    # Forward catwalk support columns under the extension past X=244 (X=295 and X=340, down to deck Z=86)
    for idx, fx in enumerate((295.0, 340.0), start=1):
        for side, s_tag in ((1.0, "port"), (-1.0, "stbd")):
            col = bd.Pos(fx, side * 5.2, (spec.Z_MAIN_DECK + 100.2) / 2.0) * bd.Box(1.8, 1.4, 100.2 - spec.Z_MAIN_DECK)
            col.label = f"catwalk_fwd_leg_{idx}_{s_tag}"
            col.material = mat_steel
            col.color = "#646E78"
            parts.append(col)

    # Short access ramp connecting catwalk end (X=344, Z=100.2..101.6) up to forecastle deck (X=352, Z=102.6..104.0)
    ramp_pts = [
        (344.0, 0.0, 100.2),
        (352.0, 0.0, 102.6),
        (352.0, 0.0, 104.0),
        (344.0, 0.0, 101.6),
    ]
    ramp_edges = [bd.Edge.make_line(ramp_pts[i], ramp_pts[(i + 1) % 4]) for i in range(4)]
    ramp = bd.extrude(bd.Face(bd.Wire(ramp_edges)), amount=6.2, both=True)
    ramp.label = "catwalk_forecastle_ramp"
    ramp.material = mat_grate
    ramp.color = spec.COLOR_DECK_GREY
    parts.append(ramp)

    # Catwalk Safety Handrails (port & starboard, Y = +/-5.8, top rail Z=106.2, mid rail Z=104.0)
    # Stanchions spaced cleanly every 40 mm along X, staying well below crane portal underside (Z=109.0)!
    for side, s_tag in ((1.0, "port"), (-1.0, "stbd")):
        ry = side * 5.8
        top_rail = bd.Pos(walk_cx, ry, 106.2) * bd.Box(walk_len, 0.6, 0.6)
        mid_rail = bd.Pos(walk_cx, ry, 104.0) * bd.Box(walk_len, 0.5, 0.5)
        rail_assy = top_rail + mid_rail
        # Add vertical stanchions from Z=101.6 to Z=106.2
        x_pos = walk_x0 + 4.0
        while x_pos <= walk_x1 - 4.0:
            post = bd.Pos(x_pos, ry, 103.9) * bd.Box(0.6, 0.6, 4.6)
            rail_assy = rail_assy + post
            x_pos += 38.0
        rail_solid = rail_assy.solids()[0]
        rail_solid.label = f"catwalk_handrail_{s_tag}"
        rail_solid.material = mat_rail
        rail_solid.color = spec.COLOR_CATWALK_YELLOW
        parts.append(rail_solid)

    return parts


@memo
def _build_midships_manifold() -> list[bd.Solid]:
    """Build the midships transverse chemical cargo manifold station (X=-23..+1, Y=-73..+73)."""
    mat_ss = materials.brushed(substrate=metals.stainless())
    mat_frame = materials.powder_coat(spec.COLOR_STEEL_DARK, finish="satin", substrate=metals.mild_steel())
    mat_valve = materials.powder_coat(spec.COLOR_FIRE_RED, finish="satin", substrate=metals.mild_steel())
    mat_teal = materials.powder_coat(spec.COLOR_EV_TEAL, finish="satin", substrate=metals.aluminum())

    parts: list[bd.Solid] = []
    # Centered around X = -11.0 (transverse girder #4 sits at X = -11.0 +/- 1.8, Z = 86..90)
    mx_center = spec.X_MANIFOLD  # -11.0

    # 1. Port & Starboard Stainless-Steel Spill Containment Drip Trays (Z = 90.0..92.6, above girder #4)
    for side, s_tag in ((1.0, "port"), (-1.0, "stbd")):
        ty = side * 65.5  # Spans |Y| = 58.0..73.0
        outer_tray = bd.Pos(mx_center, ty, 91.3) * bd.Box(25.0, 15.0, 2.6)
        inner_cut = bd.Pos(mx_center, ty, 91.8) * bd.Box(23.0, 13.0, 2.2)
        tray = (outer_tray - inner_cut).solids()[0]
        tray.label = f"manifold_drip_tray_{s_tag}"
        tray.material = mat_ss
        tray.color = spec.COLOR_STAINLESS
        parts.append(tray)

        # Support legs under drip tray (at X = -22 and X = 0, strictly clear of X=-11 girder!)
        for k, lx in enumerate((-22.0, 0.0), start=1):
            leg = bd.Pos(lx, ty, 88.0) * bd.Box(1.8, 13.0, 4.0)
            leg.label = f"manifold_tray_leg_{s_tag}_{k}"
            leg.material = mat_frame
            leg.color = spec.COLOR_STEEL_DARK
            parts.append(leg)

        # Manifold Overhead Pipe Support Portal Frame flanking the drip tray (Y = +/-64, Z = 92.6..103.5)
        col_aft = bd.Pos(-22.5, side * 63.0, 98.0) * bd.Box(1.6, 1.6, 10.8)
        col_fwd = bd.Pos(0.5, side * 63.0, 98.0) * bd.Box(1.6, 1.6, 10.8)
        top_bar = bd.Pos(mx_center, side * 63.0, 103.0) * bd.Box(24.6, 1.8, 1.4)
        # Cross support beam directly under the transverse manifold pipes (Z = 94.8..95.8)
        pipe_bar = bd.Pos(mx_center, side * 63.0, 95.3) * bd.Box(24.6, 1.6, 1.0)
        frame = (col_aft + col_fwd + top_bar + pipe_bar).solids()[0]
        frame.label = f"manifold_frame_{s_tag}"
        frame.material = mat_frame
        frame.color = spec.COLOR_STEEL_DARK
        parts.append(frame)

    # 2. Eight Parallel Transverse Chemical Manifold Crossover Pipes (upper tier Z = 96.8, R = 0.85)
    # Strictly clear above the longitudinal pipes (top at Z=94.65) AND below catwalk beams (bottom Z=99.0)!
    # Pipe spans Y = -70.0..+70.0 (140 mm total) with bolted end flanges at Y = +/-70.3
    mani_xs = (-20.8, -18.0, -15.2, -12.4, -9.6, -6.8, -4.0, -1.2)
    for idx, px in enumerate(mani_xs, start=1):
        # Main transverse crossover header + end flanges
        pipe = bd.Pos(px, 0.0, 96.8) * bd.Rot(90, 0, 0) * bd.Cylinder(0.82, 140.0)
        fl_p = bd.Pos(px, 70.3, 96.8) * bd.Rot(90, 0, 0) * bd.Cylinder(1.35, 0.6)
        fl_s = bd.Pos(px, -70.3, 96.8) * bd.Rot(90, 0, 0) * bd.Cylinder(1.35, 0.6)
        line = (pipe + fl_p + fl_s).solids()[0]
        line.label = f"manifold_header_{idx}"
        line.material = mat_ss
        line.color = spec.COLOR_STAINLESS
        parts.append(line)

        # Port & Starboard Gate Valve Actuators & Handwheels (at Y = +/-60.5, Z = 97.65..100.45)
        for side, s_tag in ((1.0, "p"), (-1.0, "s")):
            stem = bd.Pos(px, side * 60.5, 98.85) * bd.Cylinder(0.45, 2.4)
            wheel = bd.Pos(px, side * 60.5, 100.25) * bd.Cylinder(1.1, 0.35)
            v = (stem + wheel).solids()[0]
            v.label = f"manifold_valve_{idx}{s_tag}"
            # Alternate vapor-recovery teal valve on outer lines, safety red on chemical cargo lines
            is_vapor = idx in (1, 8)
            v.material = mat_teal if is_vapor else mat_valve
            v.color = spec.COLOR_EV_TEAL if is_vapor else spec.COLOR_FIRE_RED
            parts.append(v)

    return parts


@memo
def _build_hose_crane_links() -> tuple[bd.Solid, bd.Solid, bd.Solid]:
    """Build the 3 rigid links of the midships portal-mounted electric-hydraulic hose-handling crane:
      1. pedestal_portal: 4-legged portal gantry straddling pipe rack & catwalk + cylindrical pedestal
      2. turret:          rotating crane machinery house, operator cab & boom clevis lugs
      3. boom:            tapered box-girder luffing boom + hydraulic ram cylinder + head sheave & hook
    Built in world coordinates at as-built zero pose (slew=0 pointing +X, luff=0 horizontal).
    """
    cx = spec.X_CRANE_PORTAL   # +18.0
    leg_y = spec.CRANE_PORTAL_LEG_Y  # 17.5 (clear outside pipe rack |Y|<=15.8 & inside tank domes)
    z_deck = spec.Z_MAIN_DECK  # 86.0
    z_bridge_bot = 109.0       # Clears catwalk handrails (Z=106.5) by 2.5 mm!
    z_bridge_top = 111.5
    z_ped_top = 124.0

    # 1. Fixed Portal Gantry & Cylindrical Pedestal Column
    legs = []
    for dx in (-4.5, 4.5):
        for side in (-1.0, 1.0):
            leg = bd.Pos(cx + dx, side * leg_y, (z_deck + z_bridge_bot) / 2.0) * bd.Box(
                2.4, 2.4, z_bridge_bot - z_deck
            )
            legs.append(leg)
    bridge = bd.Pos(cx, 0.0, (z_bridge_bot + z_bridge_top) / 2.0) * bd.Box(12.0, leg_y * 2.0 + 3.0, z_bridge_top - z_bridge_bot)
    column = bd.Pos(cx, 0.0, (z_bridge_top + z_ped_top) / 2.0) * bd.Cylinder(5.4, z_ped_top - z_bridge_top)
    pedestal = bridge + column
    for lg in legs:
        pedestal = pedestal + lg
    pedestal_solid = pedestal.solids()[0]

    # 2. Rotating Slewing Turret & Machinery House (starts at Z=124.2 -> 0.2 mm running clearance)
    z_slew = 124.2
    slew_ring = bd.Pos(cx, 0.0, z_slew + 0.9) * bd.Cylinder(5.6, 1.8)      # Z = 124.2..126.0
    house = bd.Pos(cx - 1.5, 0.0, 131.0) * bd.Box(14.0, 10.6, 10.0)        # Z = 126.0..136.0
    cab = bd.Pos(cx + 1.5, -6.5, 131.5) * bd.Box(7.0, 3.2, 7.6)            # Starboard operator cab
    # Twin clevis pivot ears protruding upward at Y = +/-4.4, centered at pivot (cx+2.0, Z=139.0)
    ear_p = bd.Pos(cx + 2.0, 4.4, 138.8) * bd.Box(5.2, 1.4, 6.2)
    ear_s = bd.Pos(cx + 2.0, -4.4, 138.8) * bd.Box(5.2, 1.4, 6.2)
    turret_solid = (slew_ring + house + cab + ear_p + ear_s).solids()[0]

    # 3. Articulated Luffing Crane Boom + Head Sheave + Hook Block
    # Pivot center at (cx + 2.0, 0.0, 139.0) = (20.0, 0.0, 139.0), clearing house roof (Z=136.0) at all luff angles!
    # Width at root Y = -3.1..+3.1 (0.6 mm clearance inside each clevis ear at |Y| = 3.7..5.1!).
    piv_x = cx + 2.0   # 20.0
    piv_z = 139.0
    boom_len = spec.CRANE_BOOM_LEN  # 88.0

    def _yz_rect(x: float, half_y: float, z_lo: float, z_hi: float) -> bd.Face:
        pts = [(x, -half_y, z_lo), (x, half_y, z_lo), (x, half_y, z_hi), (x, -half_y, z_hi)]
        return bd.Face(bd.Wire([bd.Edge.make_line(pts[i], pts[(i + 1) % 4]) for i in range(4)]))

    boom_beam = bd.loft(
        [
            _yz_rect(piv_x - 1.5, 3.1, piv_z - 2.3, piv_z + 2.3),
            _yz_rect(piv_x + boom_len, 1.6, piv_z - 1.3, piv_z + 1.5),
        ],
        ruled=True,
    )
    # Boom tip head sheave housing & compact suspended hook block
    sheave = bd.Pos(piv_x + boom_len + 1.0, 0.0, piv_z) * bd.Rot(90, 0, 0) * bd.Cylinder(2.2, 2.2)
    cable = bd.Pos(piv_x + boom_len + 1.0, 0.0, piv_z - 4.0) * bd.Cylinder(0.45, 5.0)
    hook_block = bd.Pos(piv_x + boom_len + 1.0, 0.0, piv_z - 7.5) * bd.Box(2.4, 1.8, 3.0)

    boom_solid = (boom_beam + sheave + cable + hook_block).solids()[0]
    return pedestal_solid, turret_solid, boom_solid


@model
def cargo_system():
    """Complete chemical cargo subsystem: 12 internal stainless tanks, deck girders, tank domes,
    pipe rack, crew catwalk, midships cargo manifold, and articulated hose-handling crane.
    """
    tanks = _build_internal_cargo_tanks()
    girders = _build_deck_girders()
    domes = _build_tank_domes_and_pumps()
    rack_walk = _build_pipe_rack_and_catwalk()
    manifold = _build_midships_manifold()

    pedestal, turret, boom = _build_hose_crane_links()

    mat_ped = materials.powder_coat(spec.COLOR_STEEL_DARK, finish="satin", substrate=metals.mild_steel())
    mat_crane = materials.powder_coat(spec.COLOR_CRANE_YELLOW, finish="gloss", substrate=metals.mild_steel())

    pedestal.label = "crane_portal_pedestal"
    pedestal.material = mat_ped
    pedestal.color = spec.COLOR_STEEL_DARK

    turret.label = "crane_turret"
    turret.material = mat_crane
    turret.color = spec.COLOR_CRANE_YELLOW

    boom.label = "crane_boom"
    boom.material = mat_crane
    boom.color = spec.COLOR_CRANE_YELLOW

    # Articulated Crane Joints:
    # 1. Slew about vertical Z-axis at (X_CRANE_PORTAL, 0, 124.2), range -160..+160 deg, as built 0 deg
    slew_axis = bd.Axis((spec.X_CRANE_PORTAL, 0.0, 124.2), (0.0, 0.0, 1.0))
    slew_j = bd.RevoluteJoint("crane_slew", pedestal, axis=slew_axis, angular_range=(-160.0, 160.0))
    bd.RigidJoint("crane_slew", turret, slew_j.location)
    slew_j.connect_to(turret.joints["crane_slew"], angle=0.0)

    # 2. Luff about horizontal -Y axis at (X_CRANE_PORTAL + 2.0, 0, 139.0), so +angle lifts boom UP!
    luff_axis = bd.Axis((spec.X_CRANE_PORTAL + 2.0, 0.0, 139.0), (0.0, -1.0, 0.0))
    luff_j = bd.RevoluteJoint("crane_luff", turret, axis=luff_axis, angular_range=(0.0, 62.0))
    bd.RigidJoint("crane_luff", boom, luff_j.location)
    luff_j.connect_to(boom.joints["crane_luff"], angle=14.0)  # Stowed at 14 deg elevation

    crane_grp = bd.Compound(children=[pedestal, turret, boom], label="hose_crane")

    return bd.Compound(
        children=[
            bd.Compound(children=tanks, label="internal_cargo_tanks"),
            bd.Compound(children=girders, label="deck_transverse_girders"),
            bd.Compound(children=domes, label="cargo_tank_domes"),
            bd.Compound(children=rack_walk, label="pipe_rack_and_catwalk"),
            bd.Compound(children=manifold, label="cargo_manifold"),
            crane_grp,
        ],
        label="cargo_system",
    )


if __name__ == "__main__":
    cargo_system()
