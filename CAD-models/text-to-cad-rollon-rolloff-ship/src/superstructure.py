"""Forward panoramic Navigation Bridge, 2-tier crew accommodation block, overhanging
docking wings, integrated radar/communications mast, and aft EV thermal cooling pods.

Sits cleanly on the Weather Deck (Z = 22.80 m) forward of X = +34.0 m, leaving the aft
80% of the weather deck open for the marine solar PV array and aft rescue/mooring zone.
Zero exhaust funnel — unmistakably zero-emission all-electric architecture.
"""

import build123d as bd
from bd_materials import metals, plastics
from cad import model
from cad.build123d import memo

import spec as S

M = S.M


def _paint(shape, label: str, mat, color_hex: str, roughness: float = 0.35, metalness: float = 0.20):
    mat.pbr = mat.pbr.override(roughness=roughness, metalness=metalness)
    shape.label = label
    shape.material = mat
    shape.color = color_hex
    return shape


def _tapered_tier(x_aft: float, x_fwd_bot: float, x_fwd_top: float, y_aft: float, y_fwd: float, z0: float, z1: float) -> bd.Solid:
    """Loft a sleek tapered ship superstructure tier with faceted modern Scandinavian bow front."""
    def _poly(xf: float, z: float) -> bd.Face:
        pts = [
            (x_aft, -y_aft),
            (x_aft + (xf - x_aft) * 0.52, -y_aft * 0.95),
            (xf - 1.2 * M, -y_fwd),
            (xf, -y_fwd * 0.78),
            (xf, y_fwd * 0.78),
            (xf - 1.2 * M, y_fwd),
            (x_aft + (xf - x_aft) * 0.52, y_aft * 0.95),
            (x_aft, y_aft),
        ]
        return bd.Face(bd.Wire.make_polygon([bd.Vector(x, y, z) for x, y in pts]))

    return bd.loft([_poly(x_fwd_bot, z0), _poly(x_fwd_top, z1)], ruled=True)


@memo
def _build_accommodation_and_bridge():
    """Construct 2-tier streamlined accommodation block, overhanging bridge & wings, and glazing."""
    items = []

    # 1. Two-tier forward crew accommodation block (Z = 22.80 -> 29.20 m, X = 34.0 -> 55.2 m)
    accom = _tapered_tier(
        x_aft=34.0 * M,
        x_fwd_bot=54.2 * M,
        x_fwd_top=52.2 * M,
        y_aft=9.8 * M,
        y_fwd=4.6 * M,
        z0=S.WEATHER_DECK_Z,
        z1=S.BRIDGE_DECK_Z,
    )

    # Cut clean horizontal cabin window recesses along Port, Starboard, and Forward accommodation walls
    win_cuts = []
    win_panes = []
    for tier_idx, zc in enumerate((24.75 * M, 27.45 * M), start=1):
        # Side cabin window bands along Port & Starboard (X = 36.2 -> 44.0 m)
        for side, y_sign in (("port", 1.0), ("stbd", -1.0)):
            cut = bd.Pos(40.0 * M, y_sign * 9.55 * M, zc) * bd.Box(8.2 * M, 1.30 * M, 0.95 * M)
            win_cuts.append(cut)
            pane = bd.Pos(40.0 * M, y_sign * 8.95 * M, zc) * bd.Box(7.9 * M, 0.14 * M, 0.88 * M)
            _paint(pane, f"accom_win_{side}_t{tier_idx}", plastics.abs_(), "#172738", roughness=0.06, metalness=0.45)
            win_panes.append(pane)

        # Crisp flat-faced forward cabin panorama window strip
        xf_win = (53.6 - (tier_idx - 1) * 0.85) * M
        fcut = bd.Pos(xf_win + 0.15 * M, 0.0, zc) * bd.Box(1.4 * M, 6.2 * M, 0.95 * M)
        win_cuts.append(fcut)
        fpane = bd.Pos(xf_win - 0.45 * M, 0.0, zc) * bd.Box(0.16 * M, 6.0 * M, 0.88 * M)
        _paint(fpane, f"accom_win_fwd_t{tier_idx}", plastics.abs_(), "#172738", roughness=0.06, metalness=0.45)
        win_panes.append(fpane)

    accom = accom - win_cuts
    _paint(accom, "accommodation_block", metals.mild_steel(), S.COLOR_WHITE_TRIM, roughness=0.34, metalness=0.14)
    items.append(accom)
    items.extend(win_panes)

    # EV Cyan architectural collar band along accommodation aft & upper sides (X = 33.92 m)
    aft_trim = bd.Pos(33.92 * M, 0.0, 28.75 * M) * bd.Box(0.16 * M, 19.2 * M, 0.45 * M)
    _paint(aft_trim, "bridge_aft_ev_trim", plastics.pc(), S.COLOR_EV_CYAN, roughness=0.26, metalness=0.18)
    items.append(aft_trim)

    # 2. Navigation Bridge Deck & Full-Width Overhanging Docking Wings (Z = 29.20 -> 32.60 m)
    # Wing span = 30.4 m (Y = -15.2 -> +15.2 m), overhanging 3.2 m past hull beam on each side!
    # Lower solid bridge sill & wing deck slab (Z = 29.20 -> 30.35 m)
    wing_pts_bot = [
        (40.2 * M, -10.0 * M),
        (44.2 * M, -S.BRIDGE_WING_HALF_SPAN),
        (48.8 * M, -S.BRIDGE_WING_HALF_SPAN),
        (52.8 * M, -7.2 * M),
        (54.2 * M, 0.0),
        (52.8 * M, 7.2 * M),
        (48.8 * M, S.BRIDGE_WING_HALF_SPAN),
        (44.2 * M, S.BRIDGE_WING_HALF_SPAN),
        (40.2 * M, 10.0 * M),
    ]
    bridge_base_face = bd.Face(bd.Wire.make_polygon([bd.Vector(x, y, S.BRIDGE_DECK_Z) for x, y in wing_pts_bot]))
    bridge_base = bd.extrude(bridge_base_face, amount=1.15 * M)

    # Aft enclosed wheelhouse core behind panoramic glazing (Z = 30.35 -> 32.15 m, X = 40.2 -> 46.8 m)
    core_pts = [
        (40.2 * M, -9.8 * M),
        (44.4 * M, -14.6 * M),
        (46.8 * M, -14.6 * M),
        (46.8 * M, 14.6 * M),
        (44.4 * M, 14.6 * M),
        (40.2 * M, 9.8 * M),
    ]
    core_face = bd.Face(bd.Wire.make_polygon([bd.Vector(x, y, 30.35 * M) for x, y in core_pts]))
    bridge_core = bd.extrude(core_face, amount=1.80 * M)

    # Cantilevered bridge roof / compass deck with forward anti-glare sun brow (Z = 32.15 -> 32.65 m)
    wing_pts_top = [
        (40.0 * M, -10.1 * M),
        (44.0 * M, -S.BRIDGE_WING_HALF_SPAN - 0.15 * M),
        (49.4 * M, -S.BRIDGE_WING_HALF_SPAN - 0.15 * M),
        (53.6 * M, -7.4 * M),
        (55.0 * M, 0.0),
        (53.6 * M, 7.4 * M),
        (49.4 * M, S.BRIDGE_WING_HALF_SPAN + 0.15 * M),
        (44.0 * M, S.BRIDGE_WING_HALF_SPAN + 0.15 * M),
        (40.0 * M, 10.1 * M),
    ]
    roof_face = bd.Face(bd.Wire.make_polygon([bd.Vector(x, y, 32.15 * M) for x, y in wing_pts_top]))
    bridge_roof = bd.extrude(roof_face, amount=0.50 * M)

    # Angled wing support knee braces beneath overhanging port & stbd bridge wings (Z = 27.6 -> 29.2 m)
    braces = []
    for y_sign in (1.0, -1.0):
        b_pts = [
            (y_sign * 9.5 * M, 27.5 * M),
            (y_sign * 14.3 * M, S.BRIDGE_DECK_Z),
            (y_sign * 9.5 * M, S.BRIDGE_DECK_Z),
        ]
        # Ensure anticlockwise winding regardless of y_sign
        if y_sign < 0:
            b_pts = list(reversed(b_pts))
        bf = bd.Face(bd.Wire.make_polygon([bd.Vector(0, y, z) for y, z in b_pts]))
        br = bd.Pos(46.5 * M, 0, 0) * bd.extrude(bf, amount=1.8 * M, both=True)
        braces.append(br)

    bridge_shell = bridge_base + bridge_core + bridge_roof + braces
    _paint(bridge_shell, "navigation_bridge", metals.mild_steel(), S.COLOR_WHITE_TRIM, roughness=0.32, metalness=0.14)
    items.append(bridge_shell)

    # 3. Reverse-Raked Anti-Glare Panoramic Bridge Windows (Z = 30.35 -> 32.15 m)
    # Lofted cleanly between bottom windowsill (inset 0.15 m) and forward-overhanging top window header!
    def _glass_poly(z: float, fwd_shift: float) -> bd.Face:
        pts = [
            (46.85 * M, -14.70 * M),
            (48.65 * M + fwd_shift, -14.95 * M),
            (52.55 * M + fwd_shift, -7.05 * M),
            (53.95 * M + fwd_shift, 0.0),
            (52.55 * M + fwd_shift, 7.05 * M),
            (48.65 * M + fwd_shift, 14.95 * M),
            (46.85 * M, 14.70 * M),
        ]
        return bd.Face(bd.Wire.make_polygon([bd.Vector(x, y, z) for x, y in pts]))

    glazing = bd.loft([_glass_poly(30.36 * M, 0.0), _glass_poly(32.14 * M, 0.55 * M)], ruled=True)
    # Glossy deep-tinted marine bridge glazing (opaque glossy finish avoids hollow corner artifacts)
    _paint(glazing, "bridge_panoramic_glazing", plastics.abs_(), "#162638", roughness=0.06, metalness=0.48)
    items.append(glazing)

    # Bridge Wing Navigation Sidelight Housings (Port = Red #D93829, Starboard = Green #1E9E49)
    for side, y_sign, col in (("port", 1.0, "#D93829"), ("stbd", -1.0, "#1E9E49")):
        nav = bd.Pos(47.2 * M, y_sign * (S.BRIDGE_WING_HALF_SPAN + 0.22 * M), 30.8 * M) * bd.Box(
            0.90 * M, 0.40 * M, 0.55 * M
        )
        _paint(nav, f"nav_sidelight_{side}", plastics.abs_(), col, roughness=0.18, metalness=0.10)
        items.append(nav)

    return items


@memo
def _build_radar_mast_and_aft_pods():
    """Swept aerodynamic integrated radar/satcom mast on bridge roof + aft EV thermal pods."""
    items = []

    # 1. Swept Composite Navigation & Radar Mast (Z = 32.65 -> 41.0 m, X = 44.5 m)
    z0 = 32.65 * M
    mast_pts = [
        (43.2 * M, z0),
        (46.4 * M, z0),
        (45.2 * M, 39.2 * M),
        (43.6 * M, 39.2 * M),
    ]
    mf = bd.Face(bd.Wire.make_polygon([bd.Vector(x, 0, z) for x, z in mast_pts]))
    pylon = bd.extrude(mf, amount=0.95 * M, both=True)

    # Lower radar yardarm wing (Z = 36.0 m, span 7.6 m)
    yard1 = bd.Pos(45.5 * M, 0.0, 36.0 * M) * bd.Box(1.1 * M, 7.6 * M, 0.36 * M)
    # Upper radar platform (Z = 38.6 m, span 4.8 m)
    yard2 = bd.Pos(44.8 * M, 0.0, 38.6 * M) * bd.Box(0.95 * M, 4.8 * M, 0.30 * M)
    # Top masthead spire (Z = 39.2 -> 41.0 m)
    spire = bd.Pos(44.4 * M, 0.0, 39.2 * M) * bd.Cylinder(
        radius=0.18 * M, height=1.8 * M, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    mast = pylon + yard1 + yard2 + spire
    _paint(mast, "radar_mast", metals.aluminum(), S.COLOR_WHITE_TRIM, roughness=0.30, metalness=0.22)
    items.append(mast)

    # X-Band & S-Band Rotating Marine Radar Scanners (sit cleanly on yardarms)
    for idx, (rx, ry, rz, span) in enumerate((
        (45.5 * M, 2.6 * M, 36.18 * M, 2.8 * M),
        (45.5 * M, -2.6 * M, 36.18 * M, 2.2 * M),
        (44.8 * M, 0.0, 38.75 * M, 3.6 * M),
    ), start=1):
        ped = bd.Pos(rx, ry, rz) * bd.Cylinder(
            radius=0.24 * M, height=0.38 * M, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
        )
        bar = bd.Pos(rx, ry, rz + 0.38 * M) * bd.Box(
            0.28 * M, span, 0.22 * M, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
        )
        radar = ped + bar
        _paint(radar, f"marine_radar_{idx}", plastics.abs_(), S.COLOR_EV_CYAN, roughness=0.32, metalness=0.15)
        items.append(radar)

    # Twin Marine Satcom / VSAT Radomes flanking bridge roof (X = 42.2 m, Y = ±4.4 m, Z = 32.65 m)
    for side, y_sign in (("port", 1.0), ("stbd", -1.0)):
        yc = y_sign * 4.4 * M
        base = bd.Pos(42.2 * M, yc, z0) * bd.Cylinder(
            radius=0.55 * M, height=0.90 * M, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
        )
        dome = bd.Pos(42.2 * M, yc, z0 + 1.55 * M) * bd.Sphere(radius=0.95 * M)
        sat = base + dome
        _paint(sat, f"satcom_radome_{side}", plastics.abs_(), S.COLOR_WHITE_TRIM, roughness=0.24, metalness=0.08)
        items.append(sat)

    # 2. Twin Aft EV Thermal-Management & Battery Ventilation Pods (Zero-Emission — NO Exhaust Funnel!)
    # Placed on aft weather deck flanks (X = -54.5 m, Y = ±8.3 m, Z = 22.90 -> 26.2 m)
    z_wd = S.WEATHER_DECK_Z + 0.10 * M  # Flush on top of weather_deck_plating!
    for side, y_sign in (("port", 1.0), ("stbd", -1.0)):
        yc = y_sign * 8.3 * M
        pod_pts = [
            (-56.8 * M, z_wd),
            (-52.2 * M, z_wd),
            (-53.0 * M, z_wd + 3.2 * M),
            (-56.4 * M, z_wd + 3.2 * M),
        ]
        pf = bd.Face(bd.Wire.make_polygon([bd.Vector(x, 0, z) for x, z in pod_pts]))
        pod = bd.Pos(0, yc, 0) * bd.extrude(pf, amount=1.35 * M, both=True)
        _paint(pod, f"ev_thermal_pod_{side}", metals.mild_steel(), S.COLOR_WHITE_TRIM, roughness=0.35, metalness=0.18)

        # Top cyan cooling louver cap (sits cleanly on top of pod)
        cap = bd.Pos(-54.7 * M, yc, z_wd + 3.2 * M) * bd.Box(
            3.1 * M, 2.4 * M, 0.28 * M, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
        )
        _paint(cap, f"ev_thermal_cap_{side}", metals.aluminum(), S.COLOR_EV_CYAN, roughness=0.30, metalness=0.35)
        items.extend([pod, cap])

    return items


@model
def superstructure():
    """Forward panoramic bridge, accommodation block, integrated radar mast, and aft EV thermal pods."""
    parts = _build_accommodation_and_bridge() + _build_radar_mast_and_aft_pods()
    return bd.Compound(children=parts, label="superstructure")


if __name__ == "__main__":
    superstructure()
