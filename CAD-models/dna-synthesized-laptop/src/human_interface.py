"""Human-interface subsystems: 78-key ANSI scissor keyboard, haptic Force-Touch trackpad,
force-cancelling acoustic speaker modules & grilles, and left/right macro I/O port modules.
"""

from __future__ import annotations

import build123d as bd
from cad import model

import spec


def _rrect(cx: float, cy: float, w: float, d: float, r: float, z0: float, z1: float) -> bd.Solid:
    face = bd.RectangleRounded(w, d, r)
    solid = bd.extrude(face, amount=z1 - z0)
    return bd.Pos(cx, cy, z0) * solid


@model
def keyboard_assembly():
    """78-key ANSI island scissor-switch keyboard with sapphire-ring biometric power key."""
    # Rigid dark-anodized keyboard chassis plate (Z = 9.60 .. 10.65)
    plate = _rrect(0.0, spec.KB_Y, spec.KB_W, spec.KB_D, spec.KB_R, spec.KB_PLATE_Z0, spec.KB_PLATE_Z1)
    plate.label = "keyboard_well_plate"
    plate.material = spec.mat_al_graphene_dark()

    # Keycap grid parameters: 14.5 U total width at U = 19.0 mm -> 275.5 mm centered in 284 mm well
    U = 19.0
    gap = 2.4
    x_start = -(14.5 * U) / 2.0  # -137.75 mm
    kz0 = spec.KEYCAP_Z0 + 0.03  # 10.68 mm (0.03 mm clean separation from plate)
    kz1 = spec.KEYCAP_Z1         # 11.92 mm

    # Row specifications: (y_center, key_depth, list_of_unit_widths)
    rows = [
        # Row 5: Function row (Esc 1.5U + F1..F12 12x1U + Biometric Power 1U)
        (95.5, 11.2, [1.5] + [1.0] * 12 + [1.0]),
        # Row 4: Number row (13x1U + Delete 1.5U)
        (78.0, 15.4, [1.0] * 13 + [1.5]),
        # Row 3: QWERTY (Tab 1.5U + 13x1U)
        (60.0, 15.4, [1.5] + [1.0] * 13),
        # Row 2: ASDF (Caps 1.75U + 11x1U + Return 1.75U)
        (42.0, 15.4, [1.75] + [1.0] * 11 + [1.75]),
        # Row 1: ZXCV (LShift 2.25U + 10x1U + RShift 2.25U)
        (24.0, 15.4, [2.25] + [1.0] * 10 + [2.25]),
        # Row 0: Modifiers + Spacebar + Arrows (inverted-T handled for Up/Down!)
        (6.0, 15.4, [1.0, 1.0, 1.0, 1.25, 5.0, 1.25, 1.0, 1.0, -1.0, 1.0]),
    ]

    key_solids = []
    bio_ring = None
    bio_cap = None

    for row_idx, (ry, kd, widths) in enumerate(rows):
        cursor = x_start
        for col_idx, uw in enumerate(widths):
            actual_u = abs(uw)
            kw = actual_u * U - gap
            cx = cursor + (actual_u * U) / 2.0
            cursor += actual_u * U

            if row_idx == 0 and col_idx == len(widths) - 1:
                # Top-right Biometric Power / DNA-Auth Key with subtle recessed sapphire sensor + gold ring
                cap = _rrect(cx, ry, kw, kd, 1.2, kz0, kz1 - 0.15)
                bio_cap = cap
                ring_out = bd.Pos(cx, ry, kz1 - 0.08) * bd.Cylinder(4.3, 0.14)
                ring_in = bd.Pos(cx, ry, kz1 - 0.08) * bd.Cylinder(3.5, 0.20)
                bio_ring = (ring_out - ring_in).solids()[0]
                continue

            if uw < 0:
                # Split Up / Down half-height arrow keys (inverted-T)
                half_d = (kd - 1.6) / 2.0
                for sy in (-1.0, 1.0):
                    ay = ry + sy * (half_d / 2.0 + 0.8)
                    key_solids.append(_rrect(cx, ay, kw, half_d, 0.9, kz0, kz1))
                continue

            # Standard sculpted low-profile keycap
            key_solids.append(_rrect(cx, ry, kw, kd, 1.1, kz0, kz1))

    keycaps = bd.Compound(children=key_solids, label="keycaps")
    for s in keycaps.solids():
        s.material = spec.mat_keycap()
    keycaps.material = spec.mat_keycap()

    bio_cap.label = "biometric_power_key"
    bio_cap.material = spec.mat_display_glass()

    bio_ring.label = "biometric_gold_ring"
    bio_ring.material = spec.mat_gold_metallized()

    return bd.Compound(children=[plate, keycaps, bio_cap, bio_ring], label="keyboard_assembly")


@model
def trackpad_assembly():
    """Large seamless haptic Force-Touch glass trackpad (156 x 98 mm)."""
    # Haptic piezoelectric actuator base frame (Z = 9.95 .. 10.75 -> slim 0.80 mm carrier)
    frame = _rrect(0.0, spec.TRACKPAD_Y, spec.TRACKPAD_W - 2.0, spec.TRACKPAD_D - 2.0, 2.5, 9.95, 10.75)
    frame.label = "trackpad_haptic_frame"
    frame.material = spec.mat_al_graphene_dark()

    # Etched satin Force-Touch glass surface (Z = 10.80 .. 11.70 -> 0.30 mm crisp recess below palm rest)
    glass = _rrect(0.0, spec.TRACKPAD_Y, spec.TRACKPAD_W, spec.TRACKPAD_D, 3.0, 10.80, spec.TRACKPAD_Z1)
    top_e = glass.edges().filter_by(lambda e: abs(e.center().Z - spec.TRACKPAD_Z1) < 0.05)
    glass = glass.chamfer(0.20, None, top_e)
    glass.label = "trackpad_glass"
    glass.material = spec.mat_trackpad_glass()

    return bd.Compound(children=[frame, glass], label="trackpad_assembly")


@model
def speakers_and_grilles():
    """Left & right 6-speaker force-cancelling acoustic chambers and precision micro-slotted grilles."""
    children = []
    for side, sx in (("left", -1.0), ("right", 1.0)):
        # Top-deck dark anodized micro-slotted grille plate (Z = 11.45 .. 11.96 inside 11.40..12.00 pocket)
        gx = sx * spec.SPK_GRILLE_X
        grille = _rrect(gx, spec.SPK_GRILLE_Y, spec.SPK_GRILLE_W, spec.SPK_GRILLE_D, 2.0, 11.45, 11.96)

        # Clean horizontal acoustic micro-slot grooves along the grille surface (18 crisp grooves)
        slot_cuts = []
        for i in range(18):
            sy = spec.SPK_GRILLE_Y - 46.75 + i * 5.5
            slot_cuts.append(bd.Pos(gx, sy, 11.88) * bd.Box(16.0, 1.1, 0.24))
        grille = (grille - slot_cuts).solids()[0]
        grille.label = f"speaker_grille_{side}"
        grille.material = spec.mat_al_graphene_dark()

        # Internal force-cancelling acoustic chamber nestled in outer front-mid bay
        # X: +-147.2 .. +-166.8 (clear of X_RIB_OUT=+-144.0 and cavity outer rib), Y: -12.0 .. +28.0, Z: 2.60 .. 8.60
        cx_ch = sx * 157.0
        chamber = _rrect(cx_ch, 8.0, 19.2, 40.0, 3.0, 2.60, 8.60)
        # Dual acoustic driver bosses on top of chamber (clear of top deck 10.6 by 1.4 mm)
        d1 = bd.Pos(cx_ch, -2.0, 8.90) * bd.Cylinder(6.5, 0.60)
        d2 = bd.Pos(cx_ch, 18.0, 8.90) * bd.Cylinder(6.5, 0.60)
        chamber = (chamber + d1 + d2).solids()[0]
        chamber.label = f"speaker_chamber_{side}"
        chamber.material = spec.mat_speaker_chamber()

        children.extend([grille, chamber])

    return bd.Compound(children=children, label="speakers_and_grilles")


@model
def io_port_modules():
    """Left and right shielded macro I/O port modules with internal gold contact tongues.

    Bridges external macro peripherals (Mag-Power, 3x USB4, HDMI 2.1, SDXC, 3.5 mm audio,
    and Optical DNA-Bus Diagnostic port) to the copper-gold micro-flex ribbons.
    """
    children = []

    # --- LEFT I/O MODULE (X: -169.4 .. -148.0, Y: +40.0 .. +102.0, Z: 3.30 .. 8.55) ---
    l_housing = _rrect(-158.7, 71.0, 21.4, 62.0, 2.0, 3.30, 8.55)
    l_housing.label = "io_housing_left"
    l_housing.material = spec.mat_io_housing()
    children.append(l_housing)

    # Recessed internal port contact tongues protruding cleanly into Left unibody wall cutouts
    l_tongues = []
    # Mag-Power gold 5-pin magnetic contact bar (Y=92)
    for k in range(5):
        l_tongues.append(bd.Pos(-173.0, 92.0 - 4.0 + k * 2.0, spec.PORT_Z) * bd.Box(7.0, 0.9, 1.4))
    # USB4 #1 & #2 central gold-plated tongues (Y=75, Y=61)
    for py in (75.0, 61.0):
        l_tongues.append(bd.Pos(-172.8, py, spec.PORT_Z) * bd.Box(6.6, 6.4, 0.7))
    # 3.5 mm audio gold internal sleeve ring (Y=48)
    aud_out = bd.Pos(-172.8, 48.0, spec.PORT_Z) * bd.Rot(0, 90, 0) * bd.Cylinder(1.85, 6.2)
    aud_in = bd.Pos(-172.8, 48.0, spec.PORT_Z) * bd.Rot(0, 90, 0) * bd.Cylinder(1.35, 7.0)
    l_tongues.append((aud_out - aud_in).solids()[0])

    l_contacts = bd.Compound(children=l_tongues, label="io_contacts_left")
    for s in l_contacts.solids():
        s.material = spec.mat_gold_metallized()
    l_contacts.material = spec.mat_gold_metallized()
    children.append(l_contacts)

    # --- RIGHT I/O MODULE (X: +148.0 .. +169.4, Y: +33.0 .. +100.0, Z: 3.30 .. 8.55) ---
    r_housing = _rrect(158.7, 66.5, 21.4, 67.0, 2.0, 3.30, 8.55)
    r_housing.label = "io_housing_right"
    r_housing.material = spec.mat_io_housing()
    children.append(r_housing)

    r_tongues = []
    # HDMI 2.1 internal contact blade (Y=90)
    r_tongues.append(bd.Pos(172.8, 90.0, spec.PORT_Z) * bd.Box(6.6, 11.4, 1.0))
    # USB4 #3 central contact tongue (Y=72)
    r_tongues.append(bd.Pos(172.8, 72.0, spec.PORT_Z) * bd.Box(6.6, 6.4, 0.7))
    # SDXC gold spring-pin contact strip (Y=55, recessed deeper)
    r_tongues.append(bd.Pos(171.6, 55.0, spec.PORT_Z - 0.3) * bd.Box(4.0, 20.0, 0.6))
    # Optical DNA-Bus diagnostic twin micro-ferrule pins (Y=38)
    for dy in (-1.3, 1.3):
        r_tongues.append(bd.Pos(173.0, 38.0 + dy, spec.PORT_Z) * bd.Rot(0, 90, 0) * bd.Cylinder(0.65, 6.2))

    r_contacts = bd.Compound(children=r_tongues, label="io_contacts_right")
    for s in r_contacts.solids():
        s.material = spec.mat_gold_metallized()
    r_contacts.material = spec.mat_gold_metallized()
    children.append(r_contacts)

    return bd.Compound(children=children, label="io_port_modules")


@model
def human_interface_assembly():
    """All top-deck human-interface, acoustic, and macro I/O modules."""
    return bd.Compound(
        children=[
            keyboard_assembly().shape,
            trackpad_assembly().shape,
            speakers_and_grilles().shape,
            io_port_modules().shape,
        ],
        label="human_interface_assembly",
    )


if __name__ == "__main__":
    human_interface_assembly()
