"""Marine deck outfitting: anchors, windlasses, winches, bollards, foremast, and safety rails.

Every fitting seats flush on Z_MAIN_DECK (11,500 mm) or Z_FORECASTLE_DECK
(14,200 mm) — or inside the sculpted bow anchor pockets — with exact clearances
around cargo coamings, midships manifolds, BESS bay, MCS tower, and superstructure.
"""

from __future__ import annotations

import build123d as bd
from cad import model
from cad.build123d import materials, paint

from lib.params import (
    COL_DARK_STEEL,
    COL_EV_CYAN,
    COL_LIGHT_GREY,
    COL_SAFETY_ORANGE,
    COL_SAFETY_YELLOW,
    COL_WALKWAY,
    COL_WHITE,
    HALF_BEAM,
    MANIFOLD_X,
    Z_FORECASTLE_DECK,
    Z_MAIN_DECK,
    apply_finish,
    hull_half_beam_at,
    marine_aluminum,
    marine_steel,
)


def _make_foremast() -> list[bd.Solid]:
    """Forward navigation mast on forecastle centerline with masthead light & radar reflector."""
    fx = 55_600.0
    z0 = Z_FORECASTLE_DECK
    mast_h = 8_400.0  # Reaches Z = 22,600 mm

    pole = (
        bd.Pos(fx, 0.0, z0)
        * bd.Cone(
            bottom_radius=240.0,
            top_radius=110.0,
            height=mast_h,
            align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
        )
    )
    yard = (
        bd.Pos(fx, 0.0, z0 + 6_200.0)
        * bd.Box(160.0, 2_800.0, 150.0)
    )
    crows_nest = (
        bd.Pos(fx + 260.0, 0.0, z0 + 4_400.0)
        * bd.Box(520.0, 920.0, 820.0)
    )
    mast = (pole + yard + crows_nest).solids()[0]
    mast = apply_finish(
        mast,
        marine_aluminum(COL_WHITE, roughness=0.35, metalness=0.22),
        "forward_foremast",
    )
    # Forward masthead navigation light lantern at top
    light = (
        bd.Pos(fx, 0.0, z0 + mast_h)
        * bd.Cylinder(
            radius=130.0,
            height=340.0,
            align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
        )
    )
    light = apply_finish(
        light,
        marine_aluminum(COL_EV_CYAN, roughness=0.18, metalness=0.15),
        "foremast_masthead_light",
    )
    return [mast, light]


def _make_windlass(xc: float, yc: float, z0: float, label: str) -> bd.Solid:
    """Electric marine mooring winch / anchor windlass unit."""
    bed = (
        bd.Pos(xc, yc, z0)
        * bd.Box(
            2_100.0,
            1_450.0,
            260.0,
            align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
        )
    )
    # Twin side frame stanchions
    for dy in (-580.0, 580.0):
        st = (
            bd.Pos(xc, yc + dy, z0 + 260.0)
            * bd.Box(
                1_650.0,
                220.0,
                1_100.0,
                align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
            )
        )
        bed = bed + st
    # Central rope / cable drum cylinder
    drum = (
        bd.Pos(xc, yc, z0 + 960.0)
        * bd.Rot(90.0, 0.0, 0.0)
        * bd.Cylinder(radius=480.0, height=960.0)
    )
    # Electric drive motor housing on inboard end
    motor = (
        bd.Pos(xc - 420.0, yc, z0 + 820.0)
        * bd.Cylinder(radius=340.0, height=740.0)
    )
    winch = (bed + drum + motor).solids()[0]
    winch.label = label
    winch.material = materials.powder_coat(COL_DARK_STEEL, finish="satin")
    return winch


def _make_bollard_pair(xc: float, yc: float, z0: float, label: str) -> bd.Solid:
    """Heavy marine twin mooring bitts (bollards) on a bolted deck baseplate."""
    plate = (
        bd.Pos(xc, yc, z0)
        * bd.Box(
            1_350.0,
            580.0,
            120.0,
            align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
        )
    )
    for dx in (-380.0, 380.0):
        post = (
            bd.Pos(xc + dx, yc, z0 + 120.0)
            * bd.Cylinder(
                radius=175.0,
                height=680.0,
                align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
            )
        )
        cap = (
            bd.Pos(xc + dx, yc, z0 + 780.0)
            * bd.Cylinder(
                radius=215.0,
                height=90.0,
                align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
            )
        )
        plate = plate + post + cap
    return apply_finish(
        plate.solids()[0],
        marine_steel(COL_DARK_STEEL, roughness=0.45, metalness=0.40),
        label,
    )


def _make_bower_anchors() -> list[bd.Solid]:
    """Twin Hall-type stockless bower anchors nestled cleanly inside bow hull pockets."""
    parts: list[bd.Solid] = []
    ax = 50_000.0
    az = 9_400.0
    ay = hull_half_beam_at(ax, az)
    # Pocket in hull.py is centered at (50_000, sign*(ay - 150), 9_400), box (2100, 1150, 2200)
    # rotated by -sign * 19.5 deg -> inner recess wall sits ~725 mm inside hull skin.
    # Place anchor centered at sign*(ay - 200) with 380 mm depth -> clears pocket walls cleanly.
    for sign, sname in ((1.0, "port"), (-1.0, "stbd")):
        shank = bd.Box(240.0, 240.0, 1_350.0)
        crown = bd.Pos(0.0, 0.0, -680.0) * bd.Box(1_250.0, 320.0, 340.0)
        fluke_f = bd.Pos(540.0, 0.0, -240.0) * bd.Rot(0.0, -14.0, 0.0) * bd.Box(240.0, 280.0, 960.0)
        fluke_a = bd.Pos(-540.0, 0.0, -240.0) * bd.Rot(0.0, 14.0, 0.0) * bd.Box(240.0, 280.0, 960.0)
        anchor = (shank + crown + fluke_f + fluke_a).solids()[0]
        anchor = (
            bd.Pos(ax, sign * (ay - 160.0), az)
            * bd.Rot(0.0, 0.0, -sign * 19.5)
            * anchor
        )
        parts.append(
            apply_finish(
                anchor,
                marine_steel(COL_DARK_STEEL, roughness=0.50, metalness=0.45),
                f"bower_anchor_{sname}",
            )
        )
    return parts


def _make_deck_railings_and_stairs() -> list[bd.Solid]:
    """Sheer safety handrails, aft deck markings, and forecastle access stairs."""
    parts: list[bd.Solid] = []

    # 1. Cargo weather-deck sheer safety handrails (port & starboard, clear of manifolds & MCS)
    # Gunwale coamings are at Y = +-10,870 (width 260 -> inner edge at Y = +-10,740)
    # Place handrails cleanly inboard at Y = +-10,560
    rail_h = 1_100.0
    rail_segments = [
        # (x0, x1, sides, tag)
        (-21_200.0, MANIFOLD_X - 3_300.0, (1.0, -1.0), "aft_cargo"),
        (MANIFOLD_X + 3_300.0, 23_800.0, (1.0, -1.0), "fwd_cargo"),
    ]
    for x0, x1, sides, tag in rail_segments:
        length = x1 - x0
        xc = (x0 + x1) / 2.0
        for sign in sides:
            ry = sign * 10_560.0
            sname = "port" if sign > 0 else "stbd"
            top_r = bd.Pos(xc, ry, Z_MAIN_DECK + rail_h - 45.0) * bd.Box(length, 55.0, 55.0)
            mid_r = bd.Pos(xc, ry, Z_MAIN_DECK + rail_h * 0.52) * bd.Box(length, 45.0, 45.0)
            rail = top_r + mid_r
            n_posts = max(int(length / 3_500.0) + 1, 3)
            for i in range(n_posts):
                px = x0 + 120.0 + i * ((length - 240.0) / (n_posts - 1))
                post = (
                    bd.Pos(px, ry, Z_MAIN_DECK)
                    * bd.Box(
                        60.0,
                        55.0,
                        rail_h,
                        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
                    )
                )
                rail = rail + post
            parts.append(
                apply_finish(
                    rail.solids()[0],
                    marine_steel(COL_WHITE, roughness=0.38, metalness=0.18),
                    f"deck_handrail_{tag}_{sname}",
                )
            )

    # 2. Forecastle Deck Access Companionway Stairs (port & stbd at X = 34,200..37,450)
    # Rises cleanly from Z_MAIN_DECK (11,500) to Z_FORECASTLE_DECK (14,200)
    stair_h = Z_FORECASTLE_DECK - Z_MAIN_DECK  # 2,700 mm
    stair_run = 3_150.0
    for sign, sname in ((1.0, "port"), (-1.0, "stbd")):
        sy = sign * 5_600.0
        # Inclined stair stringer ramp profile in XZ plane
        s_pts = [
            bd.Vector(34_250.0, 0.0, Z_MAIN_DECK),
            bd.Vector(34_950.0, 0.0, Z_MAIN_DECK),
            bd.Vector(37_420.0, 0.0, Z_FORECASTLE_DECK - 280.0),
            bd.Vector(37_420.0, 0.0, Z_FORECASTLE_DECK),
            bd.Vector(36_750.0, 0.0, Z_FORECASTLE_DECK),
        ]
        stair = (
            bd.Pos(0.0, sy, 0.0)
            * bd.extrude(bd.Face(bd.Wire.make_polygon(s_pts, close=True)), amount=550.0, both=True)
        )
        parts.append(
            apply_finish(
                stair,
                marine_steel(COL_LIGHT_GREY, roughness=0.48, metalness=0.28),
                f"forecastle_stair_{sname}",
            )
        )

    # 3. Aft Mooring Deck Safety Winching Zone Pad & EV Status Pillars
    winch_pad = (
        bd.Pos(-53_600.0, 0.0, Z_MAIN_DECK)
        * bd.Cylinder(
            radius=2_650.0,
            height=30.0,
            align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
        )
    )
    parts.append(
        apply_finish(
            winch_pad,
            marine_steel(COL_WALKWAY, roughness=0.65, metalness=0.05),
            "aft_winching_zone_pad",
        )
    )
    # Yellow outer ring on winching zone pad
    winch_ring = (
        bd.Pos(-53_600.0, 0.0, Z_MAIN_DECK + 30.0)
        * (
            bd.Cylinder(
                radius=2_650.0,
                height=18.0,
                align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
            )
            - bd.Cylinder(
                radius=2_350.0,
                height=50.0,
                align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
            )
        )
    )
    parts.append(
        apply_finish(
            winch_ring,
            marine_steel(COL_SAFETY_YELLOW, roughness=0.40, metalness=0.08),
            "aft_winching_zone_ring",
        )
    )
    return parts


@model
def deck_fittings():
    """Complete marine deck outfitting assembly for the E-Cryo 120 EV Gas Carrier."""
    parts: list[bd.Solid] = []

    # Forward navigation foremast
    parts.extend(_make_foremast())

    # Forecastle twin electric anchor windlasses & forward mooring winches
    for sign, sname in ((1.0, "port"), (-1.0, "stbd")):
        parts.append(_make_windlass(48_400.0, sign * 2_050.0, Z_FORECASTLE_DECK, f"anchor_windlass_{sname}"))
        parts.append(_make_windlass(44_200.0, sign * 3_250.0, Z_FORECASTLE_DECK, f"fwd_mooring_winch_{sname}"))
        parts.append(_make_bollard_pair(46_200.0, sign * 4_600.0, Z_FORECASTLE_DECK, f"fwd_bollard_{sname}"))

    # Twin bower anchors stowed in sculpted hull anchor pockets
    parts.extend(_make_bower_anchors())

    # Aft mooring deck winches & mooring bollards
    for sign, sname in ((1.0, "port"), (-1.0, "stbd")):
        parts.append(_make_windlass(-53_800.0, sign * 4_650.0, Z_MAIN_DECK, f"aft_mooring_winch_{sname}"))
        parts.append(_make_bollard_pair(-55_400.0, sign * 6_450.0, Z_MAIN_DECK, f"aft_bollard_1_{sname}"))
        parts.append(_make_bollard_pair(-51_600.0, sign * 7_150.0, Z_MAIN_DECK, f"aft_bollard_2_{sname}"))

    # Cargo-deck quarter mooring bollards along side decks
    for sign, sname in ((1.0, "port"), (-1.0, "stbd")):
        parts.append(_make_bollard_pair(16_650.0, sign * 9_750.0, Z_MAIN_DECK, f"cargo_bollard_fwd_{sname}"))
        parts.append(_make_bollard_pair(-18_400.0, sign * 9_750.0, Z_MAIN_DECK, f"cargo_bollard_aft_{sname}"))

    # Safety handrails, forecastle stairs & aft deck markings
    parts.extend(_make_deck_railings_and_stairs())

    return bd.Compound(children=parts, label="deck_fittings")


if __name__ == "__main__":
    deck_fittings()
