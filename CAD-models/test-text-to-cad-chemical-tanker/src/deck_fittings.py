"""Forecastle ground tackle, stowed bow anchors, fire-fighting foam monitors,
liferaft canisters, electric mooring winches, bollards, and contoured perimeter railings.

All coordinates are analytically derived from lib.spec hull contour functions so every
fitting seats flush on deck (Z=86 main deck or Z=104 forecastle) with zero interference.
"""

import math

import build123d as bd
from bd_materials import metals
from cad import model
from cad.build123d import materials, memo

from lib import spec


@memo
def _build_forecastle_machinery() -> list[bd.Solid]:
    """Build twin electric anchor windlasses, chain stoppers, bow mast, and stowed bower anchors."""
    mat_steel = materials.powder_coat(spec.COLOR_STEEL_DARK, finish="satin", substrate=metals.mild_steel())
    mat_teal = materials.powder_coat(spec.COLOR_EV_TEAL, finish="gloss", substrate=metals.aluminum())
    mat_white = materials.powder_coat(spec.COLOR_SUPER_WHITE, finish="satin", substrate=metals.mild_steel())
    mat_anchor = materials.powder_coat("#2C3238", finish="matte", substrate=metals.mild_steel())

    parts: list[bd.Solid] = []
    z_fc = spec.Z_FCASTLE_DECK  # 104.0

    # 1. Twin Electric Anchor Windlasses & Mooring Winches (X = +394, Y = +/-19, Z = 104..112.5)
    for side, s_tag in ((1.0, "port"), (-1.0, "stbd")):
        wy = side * 19.0
        base = bd.Pos(394.0, wy, z_fc + 0.8) * bd.Box(15.0, 12.0, 1.6)
        side_l = bd.Pos(394.0, wy - 4.8, z_fc + 4.4) * bd.Box(12.0, 1.4, 5.6)
        side_r = bd.Pos(394.0, wy + 4.8, z_fc + 4.4) * bd.Box(12.0, 1.4, 5.6)
        drum = bd.Pos(394.0, wy, z_fc + 5.0) * bd.Rot(90, 0, 0) * bd.Cylinder(3.2, 8.6)
        warping_end = bd.Pos(394.0, wy + side * 6.8, z_fc + 5.0) * bd.Rot(90, 0, 0) * bd.Cylinder(2.1, 2.8)
        windlass = (base + side_l + side_r + drum + warping_end).solids()[0]
        windlass.label = f"anchor_windlass_{s_tag}"
        windlass.material = mat_steel
        windlass.color = spec.COLOR_STEEL_DARK
        parts.append(windlass)

        # EV Teal electric drive motor mounted cleanly aft of windlass gearbox (X = 384.5)
        motor = bd.Pos(384.5, wy, z_fc + 3.6) * bd.Rot(0, 90, 0) * bd.Cylinder(2.5, 4.0)
        motor.label = f"windlass_ev_motor_{s_tag}"
        motor.material = mat_teal
        motor.color = spec.COLOR_EV_TEAL
        parts.append(motor)

        # Anchor chain stopper & deck hawsepipe lip forward of windlass (X = 415)
        stopper = bd.Pos(415.0, wy, z_fc + 1.6) * bd.Box(8.5, 4.0, 3.2)
        stopper.label = f"chain_stopper_{s_tag}"
        stopper.material = mat_steel
        stopper.color = spec.COLOR_STEEL_DARK
        parts.append(stopper)

    # 2. Forecastle Forward Navigation Mast (X = +454, Y = 0, Z = 104..144)
    def _mast_rect(z: float, x0: float, x1: float, hy: float) -> bd.Face:
        pts = [(x0, -hy, z), (x1, -hy, z), (x1, hy, z), (x0, hy, z)]
        return bd.Face(bd.Wire([bd.Edge.make_line(pts[i], pts[(i + 1) % 4]) for i in range(4)]))

    f_mast_col = bd.loft(
        [_mast_rect(z_fc, 452.5, 456.0, 1.5), _mast_rect(142.0, 450.5, 452.5, 0.8)],
        ruled=True,
    )
    f_cross = bd.Pos(451.8, 0.0, 134.0) * bd.Box(1.2, 11.0, 1.0)
    f_lamp = bd.Pos(451.5, 0.0, 143.5) * bd.Cylinder(1.0, 3.0)
    f_mast = (f_mast_col + f_cross + f_lamp).solids()[0]
    f_mast.label = "forecastle_mast"
    f_mast.material = mat_white
    f_mast.color = spec.COLOR_SUPER_WHITE
    parts.append(f_mast)

    # 3. Stowed Hall-Type Stockless Bower Anchors nested cleanly inside bow pockets (X = 434, Z = 94.5)
    # Pocket in hull.py spans X=426.5..441.5, Z=89.0..100.0, |Y| from hb-3.5 to hb+5.5
    hb_anchor = spec.hull_half_beam_at_deck(434.0)  # ~38.0 mm
    for side, s_tag in ((1.0, "port"), (-1.0, "stbd")):
        ay = side * (hb_anchor - 0.8)  # 2.7 mm clear of pocket inner wall (hb - 3.5)
        crown = bd.Pos(434.0, ay, 91.5) * bd.Box(7.2, 2.8, 2.2)
        shank = bd.Pos(434.0, ay, 95.2) * bd.Box(2.0, 1.8, 6.2)
        fluke_f = bd.Pos(436.6, ay, 94.2) * bd.Rot(0, -14, 0) * bd.Box(1.6, 2.4, 5.2)
        fluke_a = bd.Pos(431.4, ay, 94.2) * bd.Rot(0, 14, 0) * bd.Box(1.6, 2.4, 5.2)
        anchor = (crown + shank + fluke_f + fluke_a).solids()[0]
        anchor.label = f"bower_anchor_{s_tag}"
        anchor.material = mat_anchor
        anchor.color = "#2C3238"
        parts.append(anchor)

    return parts


@memo
def _build_safety_and_mooring_equipment() -> list[bd.Solid]:
    """Build fire-fighting foam monitors, liferaft canisters, aft electric mooring winches, and bollards."""
    mat_red = materials.powder_coat(spec.COLOR_FIRE_RED, finish="gloss", substrate=metals.mild_steel())
    mat_white = materials.powder_coat(spec.COLOR_SUPER_WHITE, finish="satin", substrate=metals.mild_steel())
    mat_steel = materials.powder_coat(spec.COLOR_STEEL_DARK, finish="satin", substrate=metals.mild_steel())
    mat_teal = materials.powder_coat(spec.COLOR_EV_TEAL, finish="gloss", substrate=metals.aluminum())

    parts: list[bd.Solid] = []
    z_deck = spec.Z_MAIN_DECK  # 86.0

    # 1. Four IMO Chemical-Tanker Fire-Fighting Foam Monitor Towers (flanking midships manifold)
    # Placed strictly outboard at Y = +/-70.0, X = -40.0 and X = +18.0 (clear of girders, domes, P/V, rails!)
    mon_base = bd.Pos(0.0, 0.0, z_deck + 4.5) * bd.Cylinder(1.6, 9.0)
    mon_head = bd.Pos(0.0, 0.0, z_deck + 9.8) * bd.Sphere(1.9)
    mon_barrel = bd.Pos(0.0, 0.0, z_deck + 10.6) * bd.Rot(0, 65, 0) * bd.Cylinder(0.9, 6.5)
    monitor_proto = (mon_base + mon_head + mon_barrel).solids()[0]

    for idx, (mx, yaw_fwd) in enumerate(((-40.0, 0.0), (18.0, 180.0)), start=1):
        for side, s_tag in ((1.0, "port"), (-1.0, "stbd")):
            # Aim slightly inboard toward the midships cargo manifold!
            aim_z = (-25.0 * side) if yaw_fwd == 0.0 else (180.0 + 25.0 * side)
            mon = bd.Pos(mx, side * 70.0, 0.0) * bd.Rot(0, 0, aim_z) * monitor_proto
            mon.label = f"fire_foam_monitor_{idx}_{s_tag}"
            mon.material = mat_red
            mon.color = spec.COLOR_FIRE_RED
            parts.append(mon)

    # 2. Four SOLAS Inflatable Liferaft Canisters in Cradles beside Tier 1 accommodation (X=-356, -374, Y=+/-61)
    cradle_base = bd.Pos(0.0, 0.0, z_deck + 1.2) * bd.Box(9.0, 5.2, 2.4)
    canister = bd.Pos(0.0, 0.0, z_deck + 4.6) * bd.Rot(0, 90, 0) * bd.Cylinder(2.5, 8.6)
    raft_proto = (cradle_base + canister).solids()[0]

    for idx, rx in enumerate((-356.0, -374.0), start=1):
        for side, s_tag in ((1.0, "port"), (-1.0, "stbd")):
            raft = bd.Pos(rx, side * 61.5, 0.0) * raft_proto
            raft.label = f"solas_liferaft_{idx}_{s_tag}"
            raft.material = mat_white
            raft.color = spec.COLOR_SUPER_WHITE
            parts.append(raft)

    # 3. Twin Aft Electric Mooring Winches on stern poop deck (X = -454, Y = +/-32, Z = 86..93)
    # Flanking the central stern free-fall lifeboat launch skid (|Y| <= 6) and inside stern bulwark (|Y| <= 57)
    for side, s_tag in ((1.0, "port"), (-1.0, "stbd")):
        wy = side * 32.0
        w_base = bd.Pos(-454.0, wy, z_deck + 0.8) * bd.Box(12.0, 11.0, 1.6)
        w_l = bd.Pos(-454.0, wy - 4.2, z_deck + 3.8) * bd.Box(9.5, 1.2, 4.4)
        w_r = bd.Pos(-454.0, wy + 4.2, z_deck + 3.8) * bd.Box(9.5, 1.2, 4.4)
        w_drum = bd.Pos(-454.0, wy, z_deck + 4.2) * bd.Rot(90, 0, 0) * bd.Cylinder(2.6, 7.6)
        winch = (w_base + w_l + w_r + w_drum).solids()[0]
        winch.label = f"aft_mooring_winch_{s_tag}"
        winch.material = mat_steel
        winch.color = spec.COLOR_STEEL_DARK
        parts.append(winch)

        w_mot = bd.Pos(-446.5, wy, z_deck + 3.2) * bd.Rot(0, 90, 0) * bd.Cylinder(2.1, 3.0)
        w_mot.label = f"aft_winch_ev_motor_{s_tag}"
        w_mot.material = mat_teal
        w_mot.color = spec.COLOR_EV_TEAL
        parts.append(w_mot)

    # 4. Double-Bitt Marine Mooring Bollards along gunwales (main deck + forecastle)
    bol_plate = bd.Pos(0.0, 0.0, 0.4) * bd.Box(8.0, 3.6, 0.8)
    bol_p1 = bd.Pos(-2.2, 0.0, 2.2) * bd.Cylinder(1.05, 3.2)
    bol_p2 = bd.Pos(2.2, 0.0, 2.2) * bd.Cylinder(1.05, 3.2)
    bol_c1 = bd.Pos(-2.2, 0.0, 3.9) * bd.Cylinder(1.3, 0.4)
    bol_c2 = bd.Pos(2.2, 0.0, 3.9) * bd.Cylinder(1.3, 0.4)
    bollard_proto = (bol_plate + bol_p1 + bol_p2 + bol_c1 + bol_c2).solids()[0]

    # Main deck bollards (strictly clear of girders, manifold, railings, and liferafts)
    main_bollard_xs = (-462.0, -334.0, -245.0, -118.0, 96.0, 222.0, 316.0)
    for idx, bx in enumerate(main_bollard_xs, start=1):
        hb = spec.hull_half_beam_at_deck(bx)
        by = hb - 5.2
        for side, s_tag in ((1.0, "port"), (-1.0, "stbd")):
            bol = bd.Pos(bx, side * by, z_deck) * bollard_proto
            bol.label = f"mooring_bollard_{idx}_{s_tag}"
            bol.material = mat_steel
            bol.color = spec.COLOR_STEEL_DARK
            parts.append(bol)

    # Forecastle deck bollards (Z = 104.0)
    for idx, (bx, by) in enumerate(((366.0, 44.0), (426.0, 24.0)), start=1):
        for side, s_tag in ((1.0, "port"), (-1.0, "stbd")):
            bol = bd.Pos(bx, side * by, spec.Z_FCASTLE_DECK) * bollard_proto
            bol.label = f"forecastle_bollard_{idx}_{s_tag}"
            bol.material = mat_steel
            bol.color = spec.COLOR_STEEL_DARK
            parts.append(bol)

    return parts


def _build_contoured_rail_segment(
    x_points: list[float], side: float, z_base: float, rail_h: float = 4.6
) -> bd.Solid:
    """Build a continuous contoured gunwale safety guardrail (top rail, mid rail, stanchions)
    following hull_half_beam_at_deck(x) - 1.8 along x_points.
    """
    pts_top = []
    pts_mid = []
    stanchions = []

    for x in x_points:
        y = side * (spec.hull_half_beam_at_deck(x) - 1.8)
        pts_top.append((x, y, z_base + rail_h))
        pts_mid.append((x, y, z_base + rail_h * 0.52))
        stanchions.append(bd.Pos(x, y, z_base + rail_h / 2.0) * bd.Box(0.65, 0.65, rail_h))

    # Build continuous segmented rails between consecutive stanchions (clean box beams, fast & solid!)
    assy = stanchions[0]
    for st in stanchions[1:]:
        assy = assy + st

    for i in range(len(x_points) - 1):
        for pts, thick in ((pts_top, 0.65), (pts_mid, 0.48)):
            p0, p1 = pts[i], pts[i + 1]
            dx, dy = p1[0] - p0[0], p1[1] - p0[1]
            seg_len = math.hypot(dx, dy)
            ang_z = math.degrees(math.atan2(dy, dx))
            mx, my, mz = (p0[0] + p1[0]) / 2.0, (p0[1] + p1[1]) / 2.0, p0[2]
            bar = bd.Pos(mx, my, mz) * bd.Rot(0.0, 0.0, ang_z) * bd.Box(seg_len + 0.3, thick, thick)
            assy = assy + bar

    return assy.solids()[0]


@memo
def _build_deck_perimeter_railings() -> list[bd.Solid]:
    """Build port & starboard perimeter safety guardrails along the main deck (split cleanly at manifold)."""
    mat_rail = materials.powder_coat("#E2E7EC", finish="satin", substrate=metals.stainless())
    parts: list[bd.Solid] = []
    z_deck = spec.Z_MAIN_DECK

    # Aft-to-Manifold section: from stern bulwark end (X=-434) to manifold aft edge (X=-26)
    aft_xs = [-433.0, -400.0, -365.0, -330.0, -295.0, -260.0, -220.0, -180.0, -140.0, -100.0, -60.0, -26.0]
    # Manifold-to-Forecastle section: from manifold fwd edge (X=+4) to forecastle break (X=+348)
    fwd_xs = [4.0, 44.0, 84.0, 124.0, 164.0, 204.0, 244.0, 278.0, 312.0, 348.0]

    for side, s_tag in ((1.0, "port"), (-1.0, "stbd")):
        r_aft = _build_contoured_rail_segment(aft_xs, side, z_deck)
        r_aft.label = f"deck_guardrail_aft_{s_tag}"
        r_aft.material = mat_rail
        r_aft.color = "#E2E7EC"
        parts.append(r_aft)

        r_fwd = _build_contoured_rail_segment(fwd_xs, side, z_deck)
        r_fwd.label = f"deck_guardrail_fwd_{s_tag}"
        r_fwd.material = mat_rail
        r_fwd.color = "#E2E7EC"
        parts.append(r_fwd)

    return parts


@model
def deck_fittings():
    """Complete forecastle ground tackle, safety equipment, mooring gear, and deck railings."""
    fc_parts = _build_forecastle_machinery()
    safety_parts = _build_safety_and_mooring_equipment()
    rail_parts = _build_deck_perimeter_railings()

    return bd.Compound(
        children=[
            bd.Compound(children=fc_parts, label="forecastle_ground_tackle"),
            bd.Compound(children=safety_parts, label="deck_safety_and_mooring"),
            bd.Compound(children=rail_parts, label="deck_perimeter_railings"),
        ],
        label="deck_fittings",
    )


if __name__ == "__main__":
    deck_fittings()
