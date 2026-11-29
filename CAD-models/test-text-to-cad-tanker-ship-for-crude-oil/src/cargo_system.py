"""Crude oil cargo transfer deck systems: pipelines, midships manifolds, catwalk, pumps, vents, and hose cranes.

Sub-models:
  - crane_pedestal: fixed midships hose-handling crane pedestal
  - crane_turret: rotating slewing machinery house & operator cab
  - crane_boom: luffing box-girder jib boom & hose-handling sheave
  - cargo_system_static: main crude pipelines, vapor/COW/foam headers, 10 electric deepwell
    pump heads, expansion hatches, P/V risers, midships manifolds + drip trays, elevated catwalk,
    inert gas vent mast, and crane rest cradles
  - cargo_system: standalone preview assembly of the complete cargo transfer system
"""

import build123d as bd
from cad import model

from spec import (
    COL_DECK_SLATE,
    COL_EV_CYAN,
    COL_GLASS_TINT,
    COL_HULL_NAVY,
    COL_PIPE_CRUDE,
    COL_PIPE_FOAM,
    COL_PIPE_VAPOR,
    COL_SAFETY_YEL,
    COL_SUPER_WHITE,
    COL_TRIM_DARK,
    COL_VALVE_RED,
    CRANE_BOOM_LEN,
    TANK_CENTERS_X,
    X_CRANE_PED,
    X_MANIFOLD_CTR,
    Y_CRANE_PED,
    Z_CRANE_BOOM_PIVOT,
    Z_CRANE_SLEW,
    Z_DECK_TOP,
    apply_marine_paint,
    apply_metal,
    apply_smoked_glass,
)

# Pipe layout constants
Z_PIPE_MAIN = Z_DECK_TOP + 7.2     # 160.2 mm centerline for main longitudinal pipes (top <= 163.2)
Z_PIPE_CROSS = Z_DECK_TOP + 14.0   # 167.0 mm centerline for manifold & branch crossovers (bot >= 163.6, top <= 170.4)
Z_CATWALK = Z_DECK_TOP + 18.0      # 171.0 mm underside of elevated catwalk (0.6 mm clear above crossovers)
CRUDE_YS = (-20.0, -29.0, -38.0, -47.0)
VAPOR_Y = 21.0
COW_Y = 30.0
FOAM_Y = 39.0


def _x_pipe(x0: float, x1: float, y: float, z: float, r: float) -> bd.Solid:
    """Horizontal pipe cylinder along +X from x0 to x1."""
    length = x1 - x0
    return (
        bd.Pos(x0, y, z)
        * bd.Rot(0, 90, 0)
        * bd.Cylinder(radius=r, height=length, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    )


def _y_pipe(x: float, y0: float, y1: float, z: float, r: float) -> bd.Solid:
    """Horizontal pipe cylinder along +Y from y0 to y1."""
    length = y1 - y0
    return (
        bd.Pos(x, y0, z)
        * bd.Rot(-90, 0, 0)
        * bd.Cylinder(radius=r, height=length, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    )


def _z_pipe(x: float, y: float, z0: float, z1: float, r: float) -> bd.Solid:
    """Vertical pipe cylinder along +Z from z0 to z1."""
    length = z1 - z0
    return bd.Pos(x, y, z0) * bd.Cylinder(
        radius=r, height=length, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )


@model
def crane_pedestal():
    """Fixed cylindrical crane pedestal centered at (0, 0), Z_DECK_TOP to Z_CRANE_SLEW - 0.5."""
    h_ped = (Z_CRANE_SLEW - 0.5) - Z_DECK_TOP  # 37.5 mm
    base = bd.Pos(0, 0, Z_DECK_TOP) * bd.Cylinder(
        radius=11.5, height=3.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    column = bd.Pos(0, 0, Z_DECK_TOP + 2.5) * bd.Cylinder(
        radius=8.0, height=h_ped - 2.5, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    top_flange = bd.Pos(0, 0, Z_CRANE_SLEW - 2.5) * bd.Cylinder(
        radius=9.4, height=2.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    ped = base + column + top_flange
    ped.label = "crane_pedestal"
    apply_marine_paint(ped, COL_HULL_NAVY, roughness=0.38, metalness=0.18)
    return ped


@model
def crane_turret():
    """Rotating hose-handling crane slewing house, operator cab, and boom heel clevis lugs."""
    z0 = Z_CRANE_SLEW  # 191.0 mm (0.5 mm clear above pedestal top)
    slew_ring = bd.Pos(0, 0, z0) * bd.Cylinder(
        radius=8.8, height=4.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    # Main machinery house (back wall at X=-5.5 leaves clear space for boom luffing at X=-9.5)
    house = bd.Pos(2.5, 0, z0 + 4.0) * bd.Box(
        16.0, 14.0, 19.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    # Twin boom heel clevis lugs extending aft to X=-12.5, centered at Y=+-4.6 (inner gap 7.2 mm)
    lug_l = bd.Pos(-8.5, 4.6, Z_CRANE_BOOM_PIVOT) * bd.Box(8.5, 2.0, 8.0)
    lug_r = bd.Pos(-8.5, -4.6, Z_CRANE_BOOM_PIVOT) * bd.Box(8.5, 2.0, 8.0)
    # Side operator cabin frame (+Y side)
    cab = bd.Pos(1.5, 9.5, z0 + 5.5) * bd.Box(
        10.5, 5.5, 13.5, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )

    body = slew_ring + house + lug_l + lug_r + cab
    body.label = "crane_turret_body"
    apply_marine_paint(body, COL_SUPER_WHITE, roughness=0.28, metalness=0.12)

    # EV Cyan electric-drive stripe on machinery house
    stripe = bd.Pos(10.7, 0, z0 + 13.5) * bd.Box(0.4, 13.6, 3.0)
    stripe.label = "crane_ev_stripe"
    apply_marine_paint(stripe, COL_EV_CYAN, roughness=0.22, metalness=0.14)

    # Operator cab glazed windshield panel (offset cleanly outside cab face)
    glass_pane = bd.Pos(-4.1, 9.5, z0 + 13.0) * bd.Box(0.6, 4.4, 6.5)
    glass_pane.label = "crane_cab_glass"
    apply_smoked_glass(glass_pane, COL_GLASS_TINT)

    return bd.Compound(children=[body, stripe, glass_pane], label="crane_turret")


@model
def crane_boom():
    """Articulated box-girder crane jib boom, built stowed pointing -X from pivot (-9.5, 0, Z_CRANE_BOOM_PIVOT)."""
    x_piv = -9.5
    z_piv = Z_CRANE_BOOM_PIVOT  # 205.0 mm
    x_tip = x_piv - CRANE_BOOM_LEN  # -95.5 mm

    # Tapered box-girder boom (width 5.6 mm fits cleanly inside 7.2 mm turret clevis gap)
    pts_heel = [
        bd.Vector(x_piv + 2.0, -2.8, z_piv - 3.0),
        bd.Vector(x_piv + 2.0, 2.8, z_piv - 3.0),
        bd.Vector(x_piv + 2.0, 2.8, z_piv + 3.0),
        bd.Vector(x_piv + 2.0, -2.8, z_piv + 3.0),
    ]
    pts_tip = [
        bd.Vector(x_tip, -1.8, z_piv - 2.0),
        bd.Vector(x_tip, 1.8, z_piv - 2.0),
        bd.Vector(x_tip, 1.8, z_piv + 2.0),
        bd.Vector(x_tip, -1.8, z_piv + 2.0),
    ]
    beam = bd.loft(
        [bd.Face(bd.Wire.make_polygon(pts_heel)), bd.Face(bd.Wire.make_polygon(pts_tip))],
        ruled=True,
    )
    # Pivot boss knuckle & tip cheek plates
    heel_boss = (
        bd.Pos(x_piv, 0, z_piv)
        * bd.Rot(90, 0, 0)
        * bd.Cylinder(radius=3.2, height=5.8)
    )
    tip_head = bd.Pos(x_tip - 2.5, 0, z_piv - 0.8) * bd.Box(5.5, 4.2, 5.2)
    boom = beam + heel_boss + tip_head
    boom.label = "crane_boom_girder"
    apply_marine_paint(boom, COL_SAFETY_YEL, roughness=0.32, metalness=0.12)

    # Tip sheave wheel & stowed cargo hose hook block hanging under jib head (clear of tip_head ending at x_tip-5.25)
    sheave = (
        bd.Pos(x_tip - 8.4, 0, z_piv - 1.0)
        * bd.Rot(90, 0, 0)
        * bd.Cylinder(radius=2.8, height=1.6)
    )
    wire = _z_pipe(x_tip - 8.8, 0, z_piv - 12.0, z_piv - 3.6, 0.5)
    hook_block = bd.Pos(x_tip - 8.8, 0, z_piv - 14.5) * bd.Box(3.4, 2.4, 5.0)
    tackle = sheave + wire + hook_block
    tackle.label = "crane_hook_tackle"
    apply_metal(tackle, "steel", COL_TRIM_DARK, roughness=0.4)

    return bd.Compound(children=[boom, tackle], label="crane_boom")


def _build_catwalk() -> list[bd.Shape]:
    """Build the iconic tanker elevated fore-and-aft flying bridge catwalk with safety handrails."""
    parts: list[bd.Shape] = []
    x_start = -493.0  # Meets aft superstructure front cleanly at X=-495
    x_end = 573.0     # Meets forecastle aft face cleanly at X=+575
    cw_w = 15.0       # Y = -7.5..+7.5 (passes cleanly through firewall slot Y=-12..+12)

    # Main walkway grating deck
    walk_deck = (
        bd.Pos((x_start + x_end) / 2.0, 0.0, Z_CATWALK)
        * bd.Box(x_end - x_start, cw_w, 1.8, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    )
    walk_deck.label = "catwalk_deck"
    apply_marine_paint(walk_deck, COL_DECK_SLATE, roughness=0.58, metalness=0.15)
    parts.append(walk_deck)

    # Support portal trestle legs (avoiding battery HV buses, firewall, and manifold crossovers)
    trestle_xs_batt = (-428.0, -394.0, -362.0, -326.0)  # sit on battery platform Z=160
    trestle_xs_deck = (
        -482.0, -456.0, -276.0, -192.0, -125.0, -30.0,
        24.0, 148.0, 232.0, 304.0, 412.0, 492.0, 556.0,
    )
    leg_solids = []
    for tx in trestle_xs_batt:
        for side in (1, -1):
            leg_solids.append(
                bd.Pos(tx, side * 6.4, Z_DECK_TOP + 7.0)
                * bd.Box(1.8, 1.6, Z_CATWALK - (Z_DECK_TOP + 7.0), align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
            )
    for tx in trestle_xs_deck:
        for side in (1, -1):
            leg_solids.append(
                bd.Pos(tx, side * 6.4, Z_DECK_TOP)
                * bd.Box(1.8, 1.6, Z_CATWALK - Z_DECK_TOP, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
            )
        # Cross tie beam under catwalk
        leg_solids.append(
            bd.Pos(tx, 0.0, Z_CATWALK - 1.8)
            * bd.Box(1.8, cw_w - 0.4, 1.8, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
        )
    trestles = leg_solids[0]
    for s in leg_solids[1:]:
        trestles = trestles + s
    trestles.label = "catwalk_trestles"
    apply_marine_paint(trestles, COL_HULL_NAVY, roughness=0.45, metalness=0.2)
    parts.append(trestles)

    # Safety-yellow catwalk handrails & stanchions
    rail_solids = []
    for side in (1, -1):
        ry = side * (cw_w / 2.0 - 0.6)
        # Top rail & mid rail
        rail_solids.append(_x_pipe(x_start, x_end, ry, Z_CATWALK + 9.5, 0.55))
        rail_solids.append(_x_pipe(x_start, x_end, ry, Z_CATWALK + 5.6, 0.40))
        # Vertical stanchions spaced cleanly every 42 mm
        sx = x_start + 4.0
        while sx <= x_end - 2.0:
            rail_solids.append(_z_pipe(sx, ry, Z_CATWALK + 1.8, Z_CATWALK + 9.6, 0.45))
            sx += 42.0
    rails = rail_solids[0]
    for s in rail_solids[1:]:
        rails = rails + s
    rails.label = "catwalk_handrails"
    apply_marine_paint(rails, COL_SAFETY_YEL, roughness=0.35, metalness=0.10)
    parts.append(rails)

    return parts


def _build_crude_pipelines_and_manifolds() -> list[bd.Shape]:
    """Build main longitudinal crude oil pipes, vapor/COW/foam headers, midships manifolds, and drip trays."""
    parts: list[bd.Shape] = []
    x_pipe_aft = -282.0
    x_pipe_fwd = 385.0

    # ------------------------------------------------------------------
    # 1. Unified Crude Oil Piping Network (longitudinal + manifolds + tank crossovers)
    # ------------------------------------------------------------------
    crude_elems: list[bd.Solid] = []

    # 4 Main longitudinal crude oil headers along Starboard pipe lane
    for idx, py in enumerate(CRUDE_YS):
        crude_elems.append(_x_pipe(x_pipe_aft, x_pipe_fwd, py, Z_PIPE_MAIN, 3.0))
        # Flanged couplings every 120 mm along main run
        for fx in (-240.0, -120.0, 0.0, 140.0, 260.0, 360.0):
            crude_elems.append(_x_pipe(fx - 0.8, fx + 0.8, py, Z_PIPE_MAIN, 4.1))
        # Aft blanking end cap
        crude_elems.append(_x_pipe(x_pipe_aft - 1.2, x_pipe_aft, py, Z_PIPE_MAIN, 4.1))
        # Forward end cap
        crude_elems.append(_x_pipe(x_pipe_fwd, x_pipe_fwd + 1.2, py, Z_PIPE_MAIN, 4.1))

    # 4 Heavy Transverse Midships Crude Oil Manifold Crossovers (Port Y=+123 to Stbd Y=-123)
    manifold_xs = (
        X_MANIFOLD_CTR - 22.0,  # +46
        X_MANIFOLD_CTR - 10.0,  # +58
        X_MANIFOLD_CTR + 2.0,   # +70
        X_MANIFOLD_CTR + 14.0,  # +82
    )
    for m_idx, mx in enumerate(manifold_xs):
        crude_elems.append(_y_pipe(mx, -123.0, 123.0, Z_PIPE_CROSS, 3.4))
        # Vertical riser tie-in into its dedicated longitudinal crude pipe
        crude_elems.append(_z_pipe(mx, CRUDE_YS[m_idx], Z_PIPE_MAIN, Z_PIPE_CROSS, 3.0))
        # Heavy ASA presentation flanges at Port & Starboard outboard tips + valve bodies
        for side in (1, -1):
            y_tip = side * 123.0
            crude_elems.append(_y_pipe(mx, y_tip - 1.2, y_tip + 1.2, Z_PIPE_CROSS, 5.6))
            # Outboard spool flange near drip tray (clear of stools at Y=+-100 & +-118)
            crude_elems.append(_y_pipe(mx, side * 105.5 - 1.0, side * 105.5 + 1.0, Z_PIPE_CROSS, 4.6))
            # Manifold gate valve bonnet body
            crude_elems.append(
                bd.Pos(mx, side * 110.5, Z_PIPE_CROSS)
                * bd.Box(5.2, 5.0, 6.2)
            )

    # Transverse Tank Pump Branch Pipes tying each of the 10 electric deepwell pumps into the main crude headers
    for b_idx, tx in enumerate(TANK_CENTERS_X):
        # In Bay 3 (tx=+68), shift pump aft/fwd clear of midships manifold -> +126
        px = 126.0 if abs(tx - X_MANIFOLD_CTR) < 10.0 else (tx - 24.0)
        target_y = CRUDE_YS[b_idx % len(CRUDE_YS)]
        # Continuous transverse branch from starboard pump (-68) to port pump (+68) at Z_PIPE_CROSS
        crude_elems.append(_y_pipe(px, -68.0, 68.0, Z_PIPE_CROSS, 2.0))
        # Tie-in vertical tee to longitudinal header
        crude_elems.append(_z_pipe(px, target_y, Z_PIPE_MAIN, Z_PIPE_CROSS, 2.0))

    # Crude Oil Washing (COW) longitudinal line along port lane (Y = COW_Y)
    crude_elems.append(_x_pipe(x_pipe_aft, x_pipe_fwd, COW_Y, Z_PIPE_MAIN, 2.0))
    for fx in (-200.0, -40.0, 160.0, 320.0):
        crude_elems.append(_x_pipe(fx - 0.7, fx + 0.7, COW_Y, Z_PIPE_MAIN, 2.9))

    crude_net = crude_elems[0]
    for e in crude_elems[1:]:
        crude_net = crude_net + e
    crude_net.label = "crude_oil_piping"
    apply_marine_paint(crude_net, COL_PIPE_CRUDE, roughness=0.34, metalness=0.28)
    parts.append(crude_net)

    # ------------------------------------------------------------------
    # 2. Vapor Emission Control (VEC) & Inert Gas Header (Safety Yellow)
    # ------------------------------------------------------------------
    vec_elems: list[bd.Solid] = [
        _x_pipe(x_pipe_aft, 456.0, VAPOR_Y, Z_PIPE_MAIN, 2.7),
        # Transverse Vapor Return Manifold at X = +94 (Port Y=+123 to Stbd Y=-123)
        _y_pipe(X_MANIFOLD_CTR + 26.0, -123.0, 123.0, Z_PIPE_CROSS, 2.9),
        _z_pipe(X_MANIFOLD_CTR + 26.0, VAPOR_Y, Z_PIPE_MAIN, Z_PIPE_CROSS, 2.6),
        # Connection branch terminating cleanly at forward Inert Gas Vent Mast outer wall (Y=28-3.8=24.2)
        _y_pipe(456.0, VAPOR_Y, 24.2, Z_PIPE_MAIN, 2.4),
    ]
    for side in (1, -1):
        vec_elems.append(
            _y_pipe(X_MANIFOLD_CTR + 26.0, side * 123.0 - 1.0, side * 123.0 + 1.0, Z_PIPE_CROSS, 4.9)
        )
    vec_net = vec_elems[0]
    for e in vec_elems[1:]:
        vec_net = vec_net + e
    vec_net.label = "vapor_inert_gas_piping"
    apply_marine_paint(vec_net, COL_PIPE_VAPOR, roughness=0.36, metalness=0.14)
    parts.append(vec_net)

    # ------------------------------------------------------------------
    # 3. Deck Foam Fire-Fighting Main (Fire Red)
    # ------------------------------------------------------------------
    foam_line = _x_pipe(x_pipe_aft, 480.0, FOAM_Y, Z_PIPE_MAIN, 1.8)
    foam_line.label = "fire_foam_main"
    apply_marine_paint(foam_line, COL_PIPE_FOAM, roughness=0.34, metalness=0.14)
    parts.append(foam_line)

    # ------------------------------------------------------------------
    # 4. Valve Actuator Handwheels (Red) on Manifold & Tank Branches
    # ------------------------------------------------------------------
    valves = []
    for mx in manifold_xs:
        for side in (1, -1):
            stem = _z_pipe(mx, side * 110.5, Z_PIPE_CROSS + 3.5, Z_PIPE_CROSS + 8.5, 0.65)
            wheel = (
                bd.Pos(mx, side * 110.5, Z_PIPE_CROSS + 8.5)
                * bd.Cylinder(radius=2.6, height=0.9)
            )
            valves.extend([stem, wheel])
    valve_net = valves[0]
    for v in valves[1:]:
        valve_net = valve_net + v
    valve_net.label = "manifold_valve_actuators"
    apply_marine_paint(valve_net, COL_VALVE_RED, roughness=0.32, metalness=0.16)
    parts.append(valve_net)

    # ------------------------------------------------------------------
    # 5. Pipe Sleepers & Midships Manifold Stainless Drip Trays (Save-Alls)
    # ------------------------------------------------------------------
    sleeper_xs = (-262.0, -198.0, -134.0, -56.0, 14.0, 134.0, 196.0, 266.0, 336.0)
    sleepers = []
    for sx in sleeper_xs:
        # Starboard sleeper supporting CRUDE_YS (-47..-20), top at Z_PIPE_MAIN - 3.0 = 158.5
        sleepers.append(
            bd.Pos(sx, -33.5, Z_DECK_TOP)
            * bd.Box(2.4, 34.0, Z_PIPE_MAIN - 3.0 - Z_DECK_TOP, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
        )
        # Port sleeper supporting VAPOR/COW/FOAM (+21..+39), top at Z_PIPE_MAIN - 2.7 = 158.8
        sleepers.append(
            bd.Pos(sx, 30.0, Z_DECK_TOP)
            * bd.Box(2.4, 24.0, Z_PIPE_MAIN - 2.7 - Z_DECK_TOP, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
        )
    sleeper_net = sleepers[0]
    for s in sleepers[1:]:
        sleeper_net = sleeper_net + s
    sleeper_net.label = "pipe_sleepers"
    apply_marine_paint(sleeper_net, COL_DECK_SLATE, roughness=0.52, metalness=0.22)
    parts.append(sleeper_net)

    # Port & Starboard Midships Manifold Spill Containment Drip Trays & Pipe Stools
    for side, sname in ((1, "port"), (-1, "stbd")):
        tray_outer = (
            bd.Pos(X_MANIFOLD_CTR + 2.0, side * 112.0, Z_DECK_TOP)
            * bd.Box(68.0, 34.0, 4.5, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
        )
        tray_cut = (
            bd.Pos(X_MANIFOLD_CTR + 2.0, side * 112.0, Z_DECK_TOP + 1.5)
            * bd.Box(64.0, 30.0, 4.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
        )
        tray = tray_outer - tray_cut
        # Support stools rising from tray floor up to manifold underside (Z_PIPE_CROSS - 3.45)
        for stool_y in (side * 100.0, side * 118.0):
            stool = (
                bd.Pos(X_MANIFOLD_CTR + 2.0, stool_y, Z_DECK_TOP + 1.5)
                * bd.Box(
                    58.0,
                    2.2,
                    (Z_PIPE_CROSS - 3.45) - (Z_DECK_TOP + 1.5),
                    align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
                )
            )
            tray = tray + stool
        tray.label = f"manifold_drip_tray_{sname}"
        apply_metal(tray, "stainless", "#BCC6CE", roughness=0.30)
        parts.append(tray)

    return parts


def _build_tank_deck_equipment() -> list[bd.Shape]:
    """Build 10 electric deepwell cargo pump heads, tank expansion hatches, P/V vent risers, vent mast, and crane cradles."""
    parts: list[bd.Shape] = []
    hatch_solids = []
    pump_solids = []
    pv_solids = []

    for b_idx, tx in enumerate(TANK_CENTERS_X):
        is_mid = abs(tx - X_MANIFOLD_CTR) < 10.0
        # Position domes & pump heads clear of midships manifold (+36..+102) & crane pedestals (+10, Y=+-94)
        hx = 108.0 if is_mid else (tx + 24.0)
        px = 126.0 if is_mid else (tx - 24.0)
        pvx = 114.0 if is_mid else (tx + 26.0)

        for side in (1, -1):
            # 1. Raised Tank Expansion Dome & Access Hatch
            trunk = bd.Pos(hx, side * 76.0, Z_DECK_TOP) * bd.Cylinder(
                radius=9.5, height=6.5, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
            )
            lid = bd.Pos(hx, side * 76.0, Z_DECK_TOP + 6.5) * bd.Cylinder(
                radius=10.6, height=1.8, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
            )
            hatch_solids.extend([trunk, lid])

            # 2. Submerged Electric Deepwell Cargo Pump Motor Head (EV Framo-style)
            # Base flange + vertical motor housing + top drive cap (clears transverse branch pipe at Z=166.5)
            p_base = bd.Pos(px, side * 68.0, Z_DECK_TOP) * bd.Cylinder(
                radius=5.8, height=2.5, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
            )
            p_col = bd.Pos(px, side * 68.0, Z_DECK_TOP + 2.5) * bd.Cylinder(
                radius=3.6, height=8.8, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
            )
            # Electric motor head mounted cleanly above the discharge tee (Z = 168.8..176.5)
            p_head = bd.Pos(px, side * 68.0, Z_PIPE_CROSS + 2.2) * bd.Cylinder(
                radius=4.6, height=7.8, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
            )
            pump_solids.extend([p_base, p_col, p_head])

            # 3. High-Velocity Pressure-Vacuum (P/V) Vent Riser near outer tank margin
            pv_base = bd.Pos(pvx, side * 114.0, Z_DECK_TOP) * bd.Cylinder(
                radius=2.8, height=2.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
            )
            pv_pipe = _z_pipe(pvx, side * 114.0, Z_DECK_TOP + 2.0, Z_DECK_TOP + 33.0, 1.5)
            pv_cowl = bd.Pos(pvx, side * 114.0, Z_DECK_TOP + 33.0) * bd.Cone(
                bottom_radius=1.5,
                top_radius=3.2,
                height=4.5,
                align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
            )
            pv_solids.extend([pv_base, pv_pipe, pv_cowl])

            # 4. Butterworth Tank-Cleaning Deck Access Plates (2 per tank bay, clear of cranes & manifold)
            for dx_bw in (-44.0, 44.0):
                bx = tx + dx_bw
                if -8.0 <= bx <= 104.0:
                    continue
                bw = bd.Pos(bx, side * 98.0, Z_DECK_TOP) * bd.Cylinder(
                    radius=3.8, height=1.8, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
                )
                hatch_solids.append(bw)

    hatches = hatch_solids[0]
    for s in hatch_solids[1:]:
        hatches = hatches + s
    hatches.label = "cargo_tank_hatches"
    apply_marine_paint(hatches, COL_HULL_NAVY, roughness=0.42, metalness=0.18)
    parts.append(hatches)

    pumps = pump_solids[0]
    for s in pump_solids[1:]:
        pumps = pumps + s
    pumps.label = "electric_deepwell_pumps"
    apply_marine_paint(pumps, COL_EV_CYAN, roughness=0.28, metalness=0.18)
    parts.append(pumps)

    pvs = pv_solids[0]
    for s in pv_solids[1:]:
        pvs = pvs + s
    pvs.label = "pv_vent_risers"
    apply_marine_paint(pvs, COL_SUPER_WHITE, roughness=0.35, metalness=0.14)
    parts.append(pvs)

    # 5. Forward Inert Gas Vent Mast (X = 456, Y = +28, rising to Z = 258 mm)
    mast_x, mast_y = 456.0, 28.0
    m_base = bd.Pos(mast_x, mast_y, Z_DECK_TOP) * bd.Cylinder(
        radius=5.5, height=3.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    m_col = bd.Pos(mast_x, mast_y, Z_DECK_TOP + 3.0) * bd.Cone(
        bottom_radius=3.8,
        top_radius=2.2,
        height=98.0,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    m_cap = bd.Pos(mast_x, mast_y, Z_DECK_TOP + 101.0) * bd.Cylinder(
        radius=4.0, height=4.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    # Fore-and-aft bracing struts in XZ plane (Y=28, seated on flat deck foot pads so tilted ends clear main_deck)
    pad1 = bd.Pos(mast_x - 16.0, mast_y, Z_DECK_TOP) * bd.Cylinder(
        radius=2.2, height=1.5, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    pad2 = bd.Pos(mast_x + 16.0, mast_y, Z_DECK_TOP) * bd.Cylinder(
        radius=2.2, height=1.5, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    strut1 = (
        bd.Pos(mast_x - 16.0, mast_y, Z_DECK_TOP + 0.8)
        * bd.Rot(0, 18, 0)
        * bd.Cylinder(radius=1.1, height=43.5, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    )
    strut2 = (
        bd.Pos(mast_x + 16.0, mast_y, Z_DECK_TOP + 0.8)
        * bd.Rot(0, -18, 0)
        * bd.Cylinder(radius=1.1, height=43.5, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    )
    ig_mast = m_base + m_col + m_cap + pad1 + pad2 + strut1 + strut2
    ig_mast.label = "inert_gas_vent_mast"
    apply_marine_paint(ig_mast, COL_SUPER_WHITE, roughness=0.32, metalness=0.14)
    parts.append(ig_mast)

    # 6. Stowed Crane Boom Rest Cradles (at X = -62, Y = +-94, stopping 1.2 mm below stowed boom Z=202)
    for side, sname in ((1, "port"), (-1, "stbd")):
        cx = X_CRANE_PED - 72.0  # -62.0
        cy = side * Y_CRANE_PED
        post = bd.Pos(cx, cy, Z_DECK_TOP) * bd.Cylinder(
            radius=2.4, height=47.5, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
        )
        saddle = bd.Pos(cx, cy, Z_DECK_TOP + 47.5) * bd.Box(
            5.0, 9.0, 1.5, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
        )
        cradle = post + saddle
        cradle.label = f"crane_rest_cradle_{sname}"
        apply_marine_paint(cradle, COL_HULL_NAVY, roughness=0.45, metalness=0.2)
        parts.append(cradle)

    return parts


@model
def cargo_system_static():
    """All fixed crude oil cargo piping, manifolds, catwalk, deepwell pumps, hatches, and vent mast."""
    children = [
        *_build_catwalk(),
        *_build_crude_pipelines_and_manifolds(),
        *_build_tank_deck_equipment(),
    ]
    return bd.Compound(children=children, label="cargo_system_static")


@model
def cargo_system():
    """Standalone preview assembly of the crude oil cargo system including twin hose-handling cranes."""
    static = cargo_system_static().shape
    ped_s = crane_pedestal().shape
    tur_s = crane_turret().shape
    boom_s = crane_boom().shape

    children = [static]
    for side, sname in ((1, "port"), (-1, "stbd")):
        loc = bd.Pos(X_CRANE_PED, side * Y_CRANE_PED, 0)
        p = loc * ped_s
        p.label = f"crane_pedestal_{sname}"
        t = loc * tur_s
        t.label = f"crane_turret_{sname}"
        b = loc * boom_s
        b.label = f"crane_boom_{sname}"
        children.extend([p, t, b])

    return bd.Compound(children=children, label="cargo_system")


if __name__ == "__main__":
    crane_pedestal()
    crane_turret()
    crane_boom()
    cargo_system_static()
    cargo_system()
