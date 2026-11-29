"""Deck outfitting, forecastle anchoring/mooring gear, foremast, HV deck cable trays,
and perimeter safety guardrails for the EV-140 Bulker Ship.
"""

from __future__ import annotations

import build123d as bd
from bd_materials import metals
from cad import model
from cad.build123d import materials, paint

import spec


def _steel_mat(hex_color: str, roughness: float = 0.48):
    mat = materials.powder_coat(hex_color, finish="satin", substrate=metals.mild_steel())
    mat.pbr = mat.pbr.override(roughness=roughness)
    return mat


def _build_forecastle_gear() -> bd.Compound:
    """Wave breakwater, twin electric anchor windlasses, bollards, foremast, and hull-stowed anchors."""
    mat_dark = _steel_mat(spec.COLOR_DARK_STEEL, roughness=0.52)
    mat_navy = _steel_mat(spec.COLOR_HULL_NAVY, roughness=0.42)
    mat_white = _steel_mat(spec.COLOR_SUPERSTRUCTURE, roughness=0.36)
    mat_hv = _steel_mat(spec.COLOR_HV_ORANGE, roughness=0.38)
    z0 = spec.FCASTLE_DECK_Z  # 15,700 mm

    parts: list[bd.Shape] = []

    # 1. V-shaped forward wave breakwater wall across forecastle deck (X = 54,500..56,200)
    #    Centered at sy * 2,950 so the two angled wings intersect solidly on centerline Y = 0!
    bw_parts = []
    for sy in (-1.0, 1.0):
        wing = (
            bd.Pos(55_350.0, sy * 2_950.0, z0)
            * bd.Rot(0.0, 0.0, -sy * 20.0)
            * bd.Box(380.0, 6_400.0, 1_350.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
        )
        bw_parts.append(wing)
    bw = (bw_parts[0] + bw_parts[1]).solids()[0]
    bw.label = "forecastle_breakwater"
    bw.material = mat_navy
    parts.append(bw)

    # 2. Twin Electric Anchor Windlasses & Mooring Drums (X = 59,200, Y = ±2,400)
    for sy, side in ((-1.0, "stbd"), (1.0, "port")):
        wx, wy = 59_200.0, sy * 2_450.0
        base = bd.Pos(wx, wy, z0) * bd.Box(
            2_600.0, 2_100.0, 320.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
        )
        motor = bd.Pos(wx - 450.0, wy, z0 + 300.0) * bd.Box(
            1_350.0, 1_450.0, 1_250.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
        )
        drum = (
            bd.Pos(wx + 550.0, wy, z0 + 950.0)
            * bd.Rot(90.0, 0.0, 0.0)
            * bd.Cylinder(radius=540.0, height=1_800.0)
        )
        chain_chute = bd.Pos(wx + 1_900.0, wy - sy * 150.0, z0) * bd.Box(
            1_650.0, 420.0, 680.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
        )
        wl = (base + motor + drum + chain_chute).solids()[0]
        wl.label = f"anchor_windlass_{side}"
        wl.material = mat_dark
        motor_faces = [f for f in wl.faces() if f.center().X < wx - 100.0 and f.center().Z > z0 + 400.0]
        if motor_faces:
            paint(wl, motor_faces, mat_hv)
        parts.append(wl)

    # 3. Port & Starboard Stockless Hall Anchors angled along flared bow sides (strictly outboard -> zero overlap!)
    for sy, side in ((-1.0, "stbd"), (1.0, "port")):
        ax = 62_200.0
        az = 11_400.0
        ay_hull = max(
            spec.hull_half_beam_at(ax - 950.0, az + 1_300.0),
            spec.hull_half_beam_at(ax, az + 1_300.0),
        )
        ay = sy * (ay_hull + 320.0)
        shank = bd.Box(260.0, 260.0, 2_200.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.CENTER))
        crown = bd.Pos(0.0, 0.0, -1_050.0) * bd.Box(
            1_450.0, 380.0, 480.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.CENTER)
        )
        fluke_f = bd.Pos(520.0, 0.0, -350.0) * bd.Rot(0.0, -14.0, 0.0) * bd.Box(
            360.0, 340.0, 1_450.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.CENTER)
        )
        fluke_a = bd.Pos(-520.0, 0.0, -350.0) * bd.Rot(0.0, 14.0, 0.0) * bd.Box(
            360.0, 340.0, 1_450.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.CENTER)
        )
        anchor = (
            bd.Pos(ax, ay, az)
            * bd.Rot(0.0, 0.0, -sy * 26.0)
            * (shank + crown + fluke_f + fluke_a)
        ).solids()[0]
        anchor.label = f"bow_anchor_{side}"
        anchor.material = mat_dark
        parts.append(anchor)

    # 4. Forward Jackstaff / Foremast at bow tip (X = 65,400, Y = 0, Z = 15,700..25,100)
    fm_shaft = bd.Pos(65_400.0, 0.0, z0) * bd.Cone(
        bottom_radius=240.0, top_radius=105.0, height=9_400.0,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    fm_yard = bd.Pos(65_400.0, 0.0, z0 + 7_800.0) * bd.Box(
        180.0, 2_800.0, 160.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    fm_light = bd.Pos(65_600.0, 0.0, z0 + 8_800.0) * bd.Cylinder(
        radius=160.0, height=340.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    foremast = (fm_shaft + fm_yard + fm_light).solids()[0]
    foremast.label = "foremast"
    foremast.material = mat_white
    parts.append(foremast)

    return bd.Compound(children=parts, label="forecastle_gear")


def _build_deck_cable_trays_and_mooring() -> bd.Compound:
    """Longitudinal side-deck HV service cable trays + aft electric mooring winches & bollards."""
    mat_hv = _steel_mat(spec.COLOR_HV_ORANGE, roughness=0.38)
    mat_dark = _steel_mat(spec.COLOR_DARK_STEEL, roughness=0.52)
    z0 = spec.DECK_Z

    parts: list[bd.Shape] = []

    # 1. Port & Starboard longitudinal armored HV power & service cable trays along cargo deck
    #    Run cleanly outside coamings (±8,400) and inside guardrails (±11,700) at Y = ±10,650!
    for sy, side in ((-1.0, "stbd"), (1.0, "port")):
        tray_x0 = -29_400.0
        tray_x1 = 47_500.0
        tray_l = tray_x1 - tray_x0
        tray_xc = 0.5 * (tray_x0 + tray_x1)
        tray = bd.Pos(tray_xc, sy * 10_600.0, z0 + 180.0) * bd.Box(
            tray_l, 420.0, 220.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
        )
        # Support brackets down to main deck every 6.4 m
        legs = [
            bd.Pos(tray_x0 + 1_200.0 + i * 6_400.0, sy * 10_600.0, z0)
            * bd.Box(160.0, 480.0, 200.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
            for i in range(12)
        ]
        all_t = tray
        for lg in legs:
            all_t = all_t + lg
        sol = all_t.solids()[0]
        sol.label = f"deck_hv_tray_{side}"
        sol.material = mat_hv
        leg_faces = [f for f in sol.faces() if f.bounding_box().max.Z <= z0 + 190.0]
        if leg_faces:
            paint(sol, leg_faces, mat_dark)
        parts.append(sol)

    # 2. Aft Mooring Deck Electric Winches & Twin Bollards (X = -68,500 .. -64,500, flanking lifeboat!)
    for sy, side in ((-1.0, "stbd"), (1.0, "port")):
        # Aft mooring winch at X = -65,800, Y = ±5,600 (well clear of lifeboat at Y = ±1,500)
        wx, wy = -65_800.0, sy * 5_600.0
        w_base = bd.Pos(wx, wy, z0) * bd.Box(
            2_400.0, 2_000.0, 300.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
        )
        w_drum = (
            bd.Pos(wx, wy, z0 + 880.0)
            * bd.Rot(90.0, 0.0, 0.0)
            * bd.Cylinder(radius=480.0, height=1_650.0)
        )
        w_motor = bd.Pos(wx + 750.0, wy, z0 + 280.0) * bd.Box(
            800.0, 1_100.0, 1_050.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
        )
        winch = (w_base + w_drum + w_motor).solids()[0]
        winch.label = f"aft_mooring_winch_{side}"
        winch.material = mat_dark
        parts.append(winch)

        # Heavy twin mooring bollards along stern & midship deck edges
        for b_idx, (bx, by) in enumerate(
            [(-68_200.0, sy * 7_400.0), (-28_200.0, sy * 11_150.0), (49_500.0, sy * 9_400.0)],
            start=1,
        ):
            plate = bd.Pos(bx, by, z0) * bd.Box(
                1_650.0, 620.0, 140.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
            )
            post1 = bd.Pos(bx - 420.0, by, z0 + 120.0) * bd.Cylinder(
                radius=190.0, height=760.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
            )
            post2 = bd.Pos(bx + 420.0, by, z0 + 120.0) * bd.Cylinder(
                radius=190.0, height=760.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
            )
            bollard = (plate + post1 + post2).solids()[0]
            bollard.label = f"bollard_{side}_{b_idx}"
            bollard.material = mat_dark
            parts.append(bollard)

    return bd.Compound(children=parts, label="deck_trays_and_mooring")


def _build_deck_guardrails() -> bd.Compound:
    """Perimeter marine safety guardrails (stanchions + top/mid rails) along main deck sheer & stern."""
    mat_white = _steel_mat(spec.COLOR_SUPERSTRUCTURE, roughness=0.40)
    z0 = spec.DECK_Z
    rail_h = 1_120.0

    rails_out: list[bd.Shape] = []

    for sy, side in ((-1.0, "stbd"), (1.0, "port")):
        # Sample deck sheer curve from stern (-69,600) to forecastle break (+48,600)
        xs = [
            -69_600.0, -64_000.0, -58_000.0, -52_000.0, -46_000.0, -40_000.0, -32_000.0,
            -20_000.0, -8_000.0, 4_000.0, 16_000.0, 28_000.0, 38_000.0, 43_500.0, 48_600.0,
        ]
        pts_xy = [
            (x, sy * (spec.hull_section_params(x)["half_beam_deck"] - 220.0))
            for x in xs
        ]

        # Build continuous upper & middle rail segments + stanchions fused into ONE clean solid per side!
        segs: list[bd.Solid] = []
        for x, y in pts_xy:
            segs.append(
                bd.Pos(x, y, z0)
                * bd.Cylinder(radius=45.0, height=rail_h, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
            )
        # Add intermediate stanchions every ~4 m along parallel midbody
        for x_mid in range(-28_000, 38_000, 4_000):
            y_mid = sy * (spec.HALF_BEAM - 220.0)
            segs.append(
                bd.Pos(float(x_mid), y_mid, z0)
                * bd.Cylinder(radius=45.0, height=rail_h, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
            )

        for rz in (z0 + rail_h - 45.0, z0 + rail_h * 0.52):
            path_wire = bd.Wire.make_polygon([bd.Vector(x, y, rz) for x, y in pts_xy])
            # Sweep 90 x 90 mm square bar cleanly along rail path
            # Easier & fast in OCCT: straight extruded segments between consecutive points!
            for (x1, y1), (x2, y2) in zip(pts_xy[:-1], pts_xy[1:]):
                v = bd.Vector(x2 - x1, y2 - y1, 0.0)
                seg_len = v.length
                ang = bd.Vector(1.0, 0.0, 0.0).get_signed_angle(v, bd.Vector(0.0, 0.0, 1.0))
                bar = (
                    bd.Pos(0.5 * (x1 + x2), 0.5 * (y1 + y2), rz)
                    * bd.Rot(0.0, 0.0, ang)
                    * bd.Box(seg_len + 60.0, 75.0, 75.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.CENTER))
                )
                segs.append(bar)

        rail_solid = segs[0]
        for s in segs[1:]:
            rail_solid = rail_solid + s
        sol = rail_solid.solids()[0]
        sol.label = f"guardrail_{side}"
        sol.material = mat_white
        rails_out.append(sol)

    # Stern transom perimeter safety rail (port & stbd wings, 140 mm inside corner post to avoid overlap)
    for sy, side in ((-1.0, "stbd"), (1.0, "port")):
        y_outer = spec.hull_section_params(-69_600.0)["half_beam_deck"] - 360.0
        y_inner = 2_200.0  # Keep ±2.2 m centerline clear beneath lifeboat launch trajectory!
        span = y_outer - y_inner
        ym = sy * 0.5 * (y_outer + y_inner)
        r_top = bd.Pos(-69_600.0, ym, z0 + rail_h - 45.0) * bd.Box(75.0, span, 75.0)
        r_mid = bd.Pos(-69_600.0, ym, z0 + rail_h * 0.52) * bd.Box(75.0, span, 75.0)
        p1 = bd.Pos(-69_600.0, sy * y_inner, z0) * bd.Cylinder(
            radius=45.0, height=rail_h, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
        )
        p2 = bd.Pos(-69_600.0, ym, z0) * bd.Cylinder(
            radius=45.0, height=rail_h, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
        )
        s_rail = (r_top + r_mid + p1 + p2).solids()[0]
        s_rail.label = f"stern_guardrail_{side}"
        s_rail.material = mat_white
        rails_out.append(s_rail)

    return bd.Compound(children=rails_out, label="deck_guardrails")


@model
def deck_fittings() -> bd.Compound:
    """Complete deck outfitting: forecastle gear, anchors, foremast, HV cable trays, mooring, guardrails."""
    fc = _build_forecastle_gear()
    trays_moor = _build_deck_cable_trays_and_mooring()
    rails = _build_deck_guardrails()
    return bd.Compound(children=[fc, trays_moor, rails], label="deck_fittings")


if __name__ == "__main__":
    deck_fittings()
