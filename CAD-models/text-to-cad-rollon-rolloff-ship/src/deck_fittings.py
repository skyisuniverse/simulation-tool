"""Marine deck & safety fittings: twin SOLAS enclosed orange lifeboats in side alcoves,
bow stockless anchors, forecastle mooring windlasses, aft rescue helideck pad, and
weather deck perimeter safety bulwarks/railings.
"""

import build123d as bd
from bd_materials import metals, plastics
from cad import model
from cad.build123d import memo

import spec as S

M = S.M


def _paint(shape, label: str, mat, color_hex: str, roughness: float = 0.40, metalness: float = 0.25):
    mat.pbr = mat.pbr.override(roughness=roughness, metalness=metalness)
    shape.label = label
    shape.material = mat
    shape.color = color_hex
    return shape


def _build_lifeboat(label_prefix: str) -> list:
    """Enclosed SOLAS motor lifeboat (8.1 m L x 2.0 m W x 1.9 m H) built centered on origin."""
    # Loft 5 clean elliptical hull/canopy cross-sections along X from -4.05 m to +4.05 m
    stations = [
        (-4.05 * M, 0.22 * M, 0.20 * M, 0.05 * M),
        (-2.80 * M, 0.82 * M, 0.78 * M, 0.0),
        (0.00 * M, 0.98 * M, 0.92 * M, 0.0),
        (2.80 * M, 0.80 * M, 0.76 * M, 0.0),
        (4.05 * M, 0.20 * M, 0.18 * M, 0.08 * M),
    ]
    faces = []
    for x, ry, rz, dz in stations:
        w = bd.Wire.make_ellipse(ry, rz)
        # Ellipse is in XY plane -> rotate to YZ plane (normal along +X)
        f = bd.Pos(x, 0, dz) * bd.Rot(0, 90, 0) * bd.Face(w)
        faces.append(f)
    boat = bd.loft(faces, ruled=False)
    _paint(boat, f"{label_prefix}_hull", plastics.abs_(), S.COLOR_LIFEBOAT, roughness=0.28, metalness=0.10)

    # Top cockpit observation blister trimmed exact-surface-flush onto lifeboat crown (zero overlap!)
    dome_raw = bd.Pos(0.8 * M, 0, 0.82 * M) * bd.Box(
        1.8 * M, 0.98 * M, 0.40 * M, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    dome = dome_raw - boat
    _paint(dome, f"{label_prefix}_cockpit", plastics.abs_(), "#1D2A38", roughness=0.12, metalness=0.30)
    return [boat, dome]


@memo
def _build_fittings_parts():
    items = []

    # 1. Twin SOLAS Enclosed Orange Lifeboats inside Port & Stbd Side Alcoves
    # Hull alcove spans X = 20.0..31.0 m, Y = ±11.05..±12.0 m, Z = 19.0..21.9 m
    # Center lifeboats at X = 25.5 m, Y = ±11.85 m (half-nested cleanly inside alcove, clear of alcove floor/ceiling!)
    for side, y_sign in (("port", 1.0), ("stbd", -1.0)):
        lb_parts = _build_lifeboat(f"lifeboat_{side}")
        for p in lb_parts:
            p_placed = bd.Pos(25.5 * M, y_sign * 12.02 * M, 20.42 * M) * p
            items.append(p_placed)

        # Twin gravity davit launch frames flanking lifeboat cleanly (X = 21.1 m & 29.9 m, clear of 21.45..29.55 boat!)
        for tag, dx in (("aft", 21.1 * M), ("fwd", 29.9 * M)):
            davit = bd.Pos(dx, y_sign * 11.48 * M, 20.45 * M) * bd.Box(0.36 * M, 0.65 * M, 2.65 * M)
            _paint(davit, f"lifeboat_davit_{side}_{tag}", metals.mild_steel(), S.COLOR_WHITE_TRIM, roughness=0.40)
            items.append(davit)

    # 2. Forward Bow Mooring Forecastle Gear (X = 56.5 -> 66.8 m, Z = 22.80 m)
    z_wd = S.WEATHER_DECK_Z
    # Twin electric anchor windlasses (X = 59.5 m, Y = ±2.5 m)
    for side, y_sign in (("port", 1.0), ("stbd", -1.0)):
        yc = y_sign * 2.5 * M
        base = bd.Pos(59.5 * M, yc, z_wd) * bd.Box(
            2.4 * M, 1.5 * M, 0.90 * M, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
        )
        drum = (
            bd.Pos(59.5 * M, yc, z_wd + 1.15 * M)
            * bd.Rot(90, 0, 0)
            * bd.Cylinder(radius=0.58 * M, height=1.25 * M)
        )
        windlass = base + drum
        _paint(windlass, f"bow_windlass_{side}", metals.mild_steel(), S.COLOR_HULL_NAVY, roughness=0.45, metalness=0.35)
        items.append(windlass)

        # Heavy twin mooring bollards forward
        bol = bd.Pos(63.2 * M, y_sign * 2.2 * M, z_wd) * (
            bd.Box(1.4 * M, 0.65 * M, 0.22 * M, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
            + bd.Pos(-0.36 * M, 0, 0.22 * M) * bd.Cylinder(radius=0.20 * M, height=0.72 * M, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
            + bd.Pos(0.36 * M, 0, 0.22 * M) * bd.Cylinder(radius=0.20 * M, height=0.72 * M, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
        )
        _paint(bol, f"bow_bollard_{side}", metals.mild_steel(), S.COLOR_SAFETY_YELLOW, roughness=0.42, metalness=0.35)
        items.append(bol)

    # Bow Jackstaff (flagpole at stem tip X = 67.5 m, Z = 22.80 -> 26.80 m)
    jack = bd.Pos(67.4 * M, 0.0, z_wd) * bd.Cylinder(
        radius=0.09 * M, height=4.0 * M, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    _paint(jack, "bow_jackstaff", metals.stainless(), S.COLOR_WHITE_TRIM, roughness=0.25, metalness=0.75)
    items.append(jack)

    # 3. Twin Stockless Hall-Type Marine Anchors Mounted Flush on Bow Flanks (X = 56.5 m, Z = 13.5 m)
    # Compute outer flank Y at X=56.5 m, Z=13.5 m (~7.9 m) and place anchor cleanly proud outside hull!
    for side, y_sign in (("port", 1.0), ("stbd", -1.0)):
        # Stylized heavy stockless anchor: shank + twin flukes + crown
        shank = bd.Box(0.38 * M, 0.32 * M, 2.2 * M)
        crown = bd.Pos(0, 0, -1.05 * M) * bd.Box(1.55 * M, 0.36 * M, 0.45 * M)
        fluke_l = bd.Pos(-0.62 * M, 0, -0.35 * M) * bd.Rot(0, -12, 0) * bd.Box(0.36 * M, 0.32 * M, 1.35 * M)
        fluke_r = bd.Pos(0.62 * M, 0, -0.35 * M) * bd.Rot(0, 12, 0) * bd.Box(0.36 * M, 0.32 * M, 1.35 * M)
        anchor = shank + crown + fluke_l + fluke_r
        # Angle to align with flared bow hull (~26 deg yaw) and sit flush outside plating (Y ≈ ±8.55 m)
        anchor = bd.Pos(56.2 * M, y_sign * 8.65 * M, 13.8 * M) * bd.Rot(0, 0, y_sign * -27.0) * anchor
        _paint(anchor, f"bow_anchor_{side}", metals.mild_steel(), "#202832", roughness=0.52, metalness=0.55)
        items.append(anchor)

    # 4. Aft Rescue Helideck / Winch-Only Marking Pad (X = -61.5 m, Y = 0, Z = 22.90 m)
    z_plate = S.WEATHER_DECK_Z + 0.10 * M  # Top of weather_deck_plating
    heli_pad = bd.Pos(-61.2 * M, 0.0, z_plate) * bd.Cylinder(
        radius=5.2 * M, height=0.05 * M, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    _paint(heli_pad, "aft_helideck_pad", metals.mild_steel(), "#2D4739", roughness=0.72, metalness=0.10)

    # Yellow outer aiming circle ring (sits flush on heli_pad top at z_plate + 0.05 m)
    ring = bd.Pos(-61.2 * M, 0.0, z_plate + 0.05 * M) * (
        bd.Cylinder(radius=4.7 * M, height=0.04 * M, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
        - bd.Cylinder(radius=4.1 * M, height=0.06 * M, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    )
    _paint(ring, "aft_helideck_ring", plastics.pc(), S.COLOR_SAFETY_YELLOW, roughness=0.45, metalness=0.10)

    # Crisp white "H" helideck marking
    h_left = bd.Pos(-61.2 * M, 1.35 * M, z_plate + 0.05 * M) * bd.Box(
        3.6 * M, 0.55 * M, 0.04 * M, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    h_right = bd.Pos(-61.2 * M, -1.35 * M, z_plate + 0.05 * M) * bd.Box(
        3.6 * M, 0.55 * M, 0.04 * M, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    h_cross = bd.Pos(-61.2 * M, 0.0, z_plate + 0.05 * M) * bd.Box(
        0.55 * M, 2.15 * M, 0.04 * M, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    h_mark = h_left + h_right + h_cross
    _paint(h_mark, "aft_helideck_h", plastics.pc(), S.COLOR_WHITE_TRIM, roughness=0.45, metalness=0.08)
    items.extend([heli_pad, ring, h_mark])

    # 5. Aft Mooring Winches flanking Helideck (X = -64.5 m, Y = ±8.2 m)
    for side, y_sign in (("port", 1.0), ("stbd", -1.0)):
        w_aft = bd.Pos(-64.5 * M, y_sign * 8.2 * M, z_plate) * (
            bd.Box(2.2 * M, 1.4 * M, 0.85 * M, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
            + bd.Pos(0, 0, 1.05 * M) * bd.Rot(90, 0, 0) * bd.Cylinder(radius=0.52 * M, height=1.15 * M)
        )
        _paint(w_aft, f"aft_mooring_winch_{side}", metals.mild_steel(), S.COLOR_HULL_NAVY, roughness=0.45, metalness=0.35)
        items.append(w_aft)

    # 6. Weather Deck Perimeter Safety Bulwark Coaming Rails (Port & Starboard along X = -44 -> +33.5 m)
    for side, y_sign in (("port", 1.0), ("stbd", -1.0)):
        yc = y_sign * 11.15 * M
        # Low solid safety rail parapet (Z = 22.80 -> 23.85 m, cleanly outside weather_deck_plating at Y = ±10.8 m!)
        rail = bd.Pos(-5.25 * M, yc, z_wd) * bd.Box(
            77.5 * M, 0.22 * M, 1.05 * M, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
        )
        _paint(rail, f"weather_deck_bulwark_{side}", metals.mild_steel(), S.COLOR_GARAGE_WHITE, roughness=0.38, metalness=0.14)
        items.append(rail)

    return items


@model
def deck_fittings():
    """Marine safety & deck equipment: lifeboats, anchors, windlasses, helideck, and bulwarks."""
    return bd.Compound(children=_build_fittings_parts(), label="deck_fittings")


if __name__ == "__main__":
    deck_fittings()
