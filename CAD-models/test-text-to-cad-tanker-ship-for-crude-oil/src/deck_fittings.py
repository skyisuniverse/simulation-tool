"""Marine deck fittings, mooring gear, forecastle windlasses, breakwater, foam fire monitors, and railings.

All fittings rest cleanly on Z_DECK_TOP (153.0 mm) or Z_FC_DECK_TOP (180.0 mm) with verified
clearances around the cargo piping, catwalk, battery bays, cranes, and superstructure.
"""

import build123d as bd
from cad import model

from spec import (
    COL_DECK_SLATE,
    COL_EV_CYAN,
    COL_HULL_NAVY,
    COL_PIPE_FOAM,
    COL_SAFETY_YEL,
    COL_SUPER_WHITE,
    COL_TRIM_DARK,
    HALF_BEAM,
    Z_DECK_TOP,
    Z_FC_TOP,
    apply_marine_paint,
    apply_metal,
    hull_deck_half_beam,
)

Z_FC_DECK_TOP = Z_FC_TOP + 2.0  # 180.0 mm (top of forecastle_deck plate)


def _bollard(x: float, y: float, z: float, yaw_deg: float = 0.0) -> bd.Solid:
    """Twin-post marine mooring bollard resting at Z=z."""
    base = bd.Box(11.0, 5.0, 1.4, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    p1 = bd.Pos(-3.0, 0, 1.2) * bd.Cylinder(
        radius=1.5, height=4.4, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    p2 = bd.Pos(3.0, 0, 1.2) * bd.Cylinder(
        radius=1.5, height=4.4, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    cap1 = bd.Pos(-3.0, 0, 5.4) * bd.Cylinder(
        radius=1.9, height=0.8, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    cap2 = bd.Pos(3.0, 0, 5.4) * bd.Cylinder(
        radius=1.9, height=0.8, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    bol = base + p1 + p2 + cap1 + cap2
    return bd.Pos(x, y, z) * bd.Rot(0, 0, yaw_deg) * bol


def _mooring_winch(x: float, y: float, z: float, yaw_deg: float = 0.0) -> tuple[bd.Solid, bd.Solid]:
    """Electric twin-drum marine mooring winch / windlass (returns steel frame + EV cyan motor cap)."""
    bed = bd.Box(16.0, 22.0, 2.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    cheek_a = bd.Pos(0, -8.5, 2.0) * bd.Box(12.0, 1.8, 9.5, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    cheek_b = bd.Pos(0, 0.0, 2.0) * bd.Box(12.0, 1.8, 9.5, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    cheek_c = bd.Pos(0, 8.5, 2.0) * bd.Box(12.0, 1.8, 9.5, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    drum = (
        bd.Pos(0, 0, 7.2)
        * bd.Rot(90, 0, 0)
        * bd.Cylinder(radius=4.2, height=19.0)
    )
    warp_a = bd.Pos(0, -11.5, 7.2) * bd.Rot(90, 0, 0) * bd.Cylinder(radius=2.6, height=3.8)
    warp_b = bd.Pos(0, 11.5, 7.2) * bd.Rot(90, 0, 0) * bd.Cylinder(radius=2.6, height=3.8)
    frame = bed + cheek_a + cheek_b + cheek_c + drum + warp_a + warp_b

    # Electric drive motor housing beside winch bed (cleanly outside bed X=+8.0)
    motor = (
        bd.Pos(-10.8, 0, 6.2)
        * bd.Rot(90, 0, 0)
        * bd.Cylinder(radius=3.2, height=9.0)
    )
    loc = bd.Pos(x, y, z) * bd.Rot(0, 0, yaw_deg)
    return loc * frame, loc * motor


def _build_forecastle_gear() -> list[bd.Shape]:
    """Build forecastle anchor windlasses, chains, forward mast, emergency towing bracket, and bollards."""
    parts: list[bd.Shape] = []
    winch_frames = []
    winch_motors = []

    # Twin electric anchor windlasses & mooring winches on forecastle deck (Z = 180.0)
    for side in (1, -1):
        wf, wm = _mooring_winch(644.0, side * 32.0, Z_FC_DECK_TOP, yaw_deg=0.0)
        winch_frames.append(wf)
        winch_motors.append(wm)

        # Anchor chain stopper & hawsepipe chain run forward to deck spurling pipes
        chain = (
            bd.Pos(668.0, side * 26.0, Z_FC_DECK_TOP + 1.4)
            * bd.Box(34.0, 3.0, 2.2)
        )
        hawse = (
            bd.Pos(686.0, side * 26.0, Z_FC_DECK_TOP)
            * bd.Cylinder(radius=3.4, height=3.2, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
        )
        winch_frames.extend([chain, hawse])

    # Aft poop electric mooring winches (X = -752, Y = +-52, safely clear of centerline lifeboat ramp)
    for side in (1, -1):
        wf, wm = _mooring_winch(-752.0, side * 52.0, Z_DECK_TOP, yaw_deg=180.0)
        winch_frames.append(wf)
        winch_motors.append(wm)

    # Emergency Towing Bracket (ETB) at bow stem (mandatory on crude tankers > 20,000 DWT)
    etb = (
        bd.Pos(742.0, 0.0, Z_FC_DECK_TOP)
        * bd.Box(12.0, 8.0, 5.5, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    )
    winch_frames.append(etb)

    all_winches = winch_frames[0]
    for w in winch_frames[1:]:
        all_winches = all_winches + w
    all_winches.label = "mooring_winches_and_windlasses"
    apply_marine_paint(all_winches, COL_TRIM_DARK, roughness=0.45, metalness=0.25)
    parts.append(all_winches)

    all_motors = winch_motors[0]
    for m in winch_motors[1:]:
        all_motors = all_motors + m
    all_motors.label = "electric_winch_drives"
    apply_marine_paint(all_motors, COL_EV_CYAN, roughness=0.28, metalness=0.18)
    parts.append(all_motors)

    # Forward Navigation & Steaming Mast on Forecastle (X = 720, Y = 0, Z = 180..252)
    fm_base = bd.Pos(720.0, 0.0, Z_FC_DECK_TOP) * bd.Cylinder(
        radius=3.8, height=3.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    fm_pole = bd.Pos(720.0, 0.0, Z_FC_DECK_TOP + 3.0) * bd.Cone(
        bottom_radius=2.6,
        top_radius=1.1,
        height=68.0,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    fm_yard = bd.Pos(720.0, 0.0, Z_FC_DECK_TOP + 54.0) * bd.Box(1.8, 22.0, 1.4)
    fm_crow = bd.Pos(722.0, 0.0, Z_FC_DECK_TOP + 42.0) * bd.Box(6.0, 5.0, 1.6)
    fwd_mast = fm_base + fm_pole + fm_yard + fm_crow
    fwd_mast.label = "forward_steaming_mast"
    apply_marine_paint(fwd_mast, COL_SUPER_WHITE, roughness=0.30, metalness=0.14)
    parts.append(fwd_mast)

    return parts


def _build_breakwater_and_access() -> list[bd.Shape]:
    """Build V-shaped green-water wave breakwater and forecastle companionway stair."""
    parts: list[bd.Shape] = []
    bw_solids = []
    for side in (1, -1):
        # Swept V-wall flanking the elevated catwalk (Y = +-11 out to +-92, X = 532..560)
        pts = [
            bd.Vector(560.0, side * 12.0, Z_DECK_TOP),
            bd.Vector(555.0, side * 12.0, Z_DECK_TOP),
            bd.Vector(528.0, side * 90.0, Z_DECK_TOP),
            bd.Vector(533.0, side * 90.0, Z_DECK_TOP),
        ]
        wall = bd.extrude(bd.Face(bd.Wire.make_polygon(pts)), amount=19.0, dir=(0, 0, 1))
        bw_solids.append(wall)
        # Triangular stiffening gussets behind breakwater wall
        for frac in (0.28, 0.62, 0.88):
            gx = 556.0 - frac * 27.0 - 4.0
            gy = side * (12.0 + frac * 78.0)
            gusset = (
                bd.Pos(gx, gy, Z_DECK_TOP)
                * bd.Box(7.0, 2.0, 14.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
            )
            bw_solids.append(gusset)
    bw = bw_solids[0]
    for s in bw_solids[1:]:
        bw = bw + s
    bw.label = "bow_wave_breakwater"
    apply_marine_paint(bw, COL_HULL_NAVY, roughness=0.38, metalness=0.16)
    parts.append(bw)

    # Sloped access ramp/stairs linking catwalk end (X=573, Z=172.8) up to forecastle deck (X=575, Z=180)
    # Placed at X=559..574, Y=0, cleanly atop catwalk top Z=172.8 up to Z=180.0
    stair_pts = [
        bd.Vector(559.0, 0.0, Z_DECK_TOP + 19.8),
        bd.Vector(574.0, 0.0, Z_DECK_TOP + 19.8),
        bd.Vector(574.0, 0.0, Z_FC_DECK_TOP),
    ]
    stairs = bd.extrude(bd.Face(bd.Wire.make_polygon(stair_pts)), amount=5.5, dir=(0, 1, 0), both=True)
    stairs.label = "forecastle_access_stairs"
    apply_marine_paint(stairs, COL_DECK_SLATE, roughness=0.55)
    parts.append(stairs)

    return parts


def _build_safety_and_mooring_fittings() -> list[bd.Shape]:
    """Build fire-fighting foam monitor towers, helicopter winching pad, bollards, and deck railings."""
    parts: list[bd.Shape] = []

    # 1. Four Deck Fire-Fighting Foam Monitor Towers (classic crude oil tanker safety gear!)
    # Placed cleanly along Y = +48 mm (clear of red foam main at Y=+39 and tank domes at Y=+76)
    foam_xs = (-205.0, -25.0, 175.0, 375.0)
    tower_peds = []
    cannon_heads = []
    for fx in foam_xs:
        ped = bd.Pos(fx, 49.0, Z_DECK_TOP) * bd.Cylinder(
            radius=2.2, height=22.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
        )
        plat = bd.Pos(fx, 49.0, Z_DECK_TOP + 22.0) * bd.Cylinder(
            radius=4.5, height=1.2, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
        )
        tower_peds.extend([ped, plat])

        turret = bd.Pos(fx, 49.0, Z_DECK_TOP + 23.2) * bd.Cylinder(
            radius=1.6, height=4.5, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
        )
        nozzle = (
            bd.Pos(fx + 3.0, 49.0, Z_DECK_TOP + 27.5)
            * bd.Rot(0, 72, 0)
            * bd.Cylinder(radius=1.0, height=8.5)
        )
        cannon_heads.extend([turret, nozzle])

    f_peds = tower_peds[0]
    for p in tower_peds[1:]:
        f_peds = f_peds + p
    f_peds.label = "foam_monitor_towers"
    apply_marine_paint(f_peds, COL_SUPER_WHITE, roughness=0.35, metalness=0.15)
    parts.append(f_peds)

    f_heads = cannon_heads[0]
    for h in cannon_heads[1:]:
        f_heads = f_heads + h
    f_heads.label = "foam_monitor_cannons"
    apply_marine_paint(f_heads, COL_PIPE_FOAM, roughness=0.30, metalness=0.14)
    parts.append(f_heads)

    # 2. Helicopter Emergency Winching Zone Pad (open forward starboard deck X=478, Y=-60)
    wx, wy = 478.0, -60.0
    winch_pad = bd.Pos(wx, wy, Z_DECK_TOP) * bd.Cylinder(
        radius=26.0, height=0.8, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    winch_pad.label = "heli_winching_pad"
    apply_marine_paint(winch_pad, COL_DECK_SLATE, roughness=0.65, metalness=0.05)
    parts.append(winch_pad)

    # Safety-yellow winching zone ring & "H" emblem on top of pad (Z = 153.8..154.3)
    ring = bd.Pos(wx, wy, Z_DECK_TOP + 0.8) * (
        bd.Cylinder(radius=24.0, height=0.5, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
        - bd.Cylinder(radius=21.2, height=0.8, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    )
    h_l = bd.Pos(wx, wy - 6.5, Z_DECK_TOP + 0.8) * bd.Box(
        18.0, 2.4, 0.5, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    h_r = bd.Pos(wx, wy + 6.5, Z_DECK_TOP + 0.8) * bd.Box(
        18.0, 2.4, 0.5, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    h_c = bd.Pos(wx, wy, Z_DECK_TOP + 0.8) * bd.Box(
        2.4, 13.0, 0.5, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    winch_mark = ring + h_l + h_r + h_c
    winch_mark.label = "heli_winching_marking"
    apply_marine_paint(winch_mark, COL_SAFETY_YEL, roughness=0.45, metalness=0.05)
    parts.append(winch_mark)

    # 3. Double Mooring Bollards along Main Deck, Poop Deck, and Forecastle
    bol_list = []
    # Main deck midships & quarter bollards (clear of MCS shore chargers at X=-486..-454)
    for bx in (-515.0, -260.0, 230.0, 485.0):
        w_deck = hull_deck_half_beam(bx)
        for side in (1, -1):
            bol_list.append(_bollard(bx, side * (w_deck - 9.0), Z_DECK_TOP))
    # Aft poop mooring deck bollards
    for bx in (-780.0, -736.0):
        w_deck = hull_deck_half_beam(bx)
        for side in (1, -1):
            bol_list.append(_bollard(bx, side * (w_deck - 10.0), Z_DECK_TOP))
    # Forecastle deck bollards
    for bx, by in ((602.0, 82.0), (674.0, 50.0)):
        for side in (1, -1):
            bol_list.append(_bollard(bx, side * by, Z_FC_DECK_TOP))

    bollards = bol_list[0]
    for b in bol_list[1:]:
        bollards = bollards + b
    bollards.label = "mooring_bollards"
    apply_marine_paint(bollards, COL_TRIM_DARK, roughness=0.45, metalness=0.25)
    parts.append(bollards)

    # 4. Perimeter Deck Safety Guardrails along Parallel Midbody Cargo Deck & Aft Poop Deck
    rail_solids = []
    # Main cargo deck straight runs (Y = +-137.8 sitting cleanly on spill_coaming top Z=157.2!)
    z_coam_top = Z_DECK_TOP + 4.2  # 157.2
    for side in (1, -1):
        ry = side * (HALF_BEAM - 2.2)  # matches spill_coaming center
        # Top rail & mid rail (X = -295..+435, clear of manifold flanges which stop at Y=+-124)
        for rz in (z_coam_top + 8.5, z_coam_top + 4.5):
            rail_solids.append(
                bd.Pos(-295.0, ry, rz)
                * bd.Rot(0, 90, 0)
                * bd.Cylinder(
                    radius=0.45,
                    height=730.0,
                    align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
                )
            )
        # Stanchions every 48 mm along the coaming
        sx = -292.0
        while sx <= 434.0:
            rail_solids.append(
                bd.Pos(sx, ry, z_coam_top)
                * bd.Cylinder(
                    radius=0.45,
                    height=8.6,
                    align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
                )
            )
            sx += 48.0

    # Transom stern guardrails flanking the centerline lifeboat overhang (Y = -92..-20 and +20..+92)
    for side in (1, -1):
        y0, y1 = (20.0, 90.0) if side > 0 else (-90.0, -20.0)
        for rz in (Z_DECK_TOP + 9.0, Z_DECK_TOP + 5.0):
            rail_solids.append(
                bd.Pos(-792.0, y0, rz)
                * bd.Rot(-90, 0, 0)
                * bd.Cylinder(
                    radius=0.45,
                    height=y1 - y0,
                    align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
                )
            )
        for sy in (22.0, 44.0, 66.0, 88.0):
            rail_solids.append(
                bd.Pos(-792.0, side * sy, Z_DECK_TOP)
                * bd.Cylinder(
                    radius=0.45,
                    height=9.2,
                    align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
                )
            )

    guardrails = rail_solids[0]
    for r in rail_solids[1:]:
        guardrails = guardrails + r
    guardrails.label = "deck_guardrails"
    apply_marine_paint(guardrails, COL_SUPER_WHITE, roughness=0.35, metalness=0.18)
    parts.append(guardrails)

    return parts


@model
def deck_fittings():
    """Complete forecastle gear, wave breakwater, fire foam monitors, winching pad, bollards, and guardrails."""
    children = [
        *_build_forecastle_gear(),
        *_build_breakwater_and_access(),
        *_build_safety_and_mooring_fittings(),
    ]
    return bd.Compound(children=children, label="deck_fittings")


if __name__ == "__main__":
    deck_fittings()
