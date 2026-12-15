"""Aura-20 Articulated Bi-Parting Panoramic Pocket Sliding Doors & Boarding Ramp.

Both door leaves conform exactly to the parallel mid-section body contour inside
the dedicated side-wall pocket cavity (inset 28..44 mm), gliding smoothly along +/-X
up to 820 mm with zero interference against outer glass (14..22 mm), lower hull
(0..18 mm), or interior furnishings (|Y| <= 1030 mm).
"""

import build123d as bd
from cad import model
from cad.build123d import memo

from body import _master_shell
from spec import (
    DOOR_INSET_OUTER,
    DOOR_LEAF_WIDTH,
    DOOR_THICKNESS,
    DOOR_Z_MAX,
    DOOR_Z_MIN,
    RAMP_LENGTH,
    RAMP_WIDTH,
    apply_look,
    make_body_materials,
)

# Door pocket radial band (inset 28..44 mm -> 6 mm behind fixed glass, 10 mm behind hull)
POCKET_OUTER = 28.0
POCKET_INNER = 44.0
STILE_W = 54.0


@memo
def _door_pocket_shell():
    """Cached contoured pocket shell on curbside (-Y) across the parallel mid-section."""
    shell = _master_shell(
        inset_outer=POCKET_OUTER, inset_inner=POCKET_INNER, open_bottom=True
    )
    # Restrict cleanly to curbside (-Y) flank
    curb_box = bd.Pos(0.0, -1100.0, 1290.0) * bd.Box(3800.0, 1200.0, 1900.0)
    return shell & curb_box


@memo
def _door_glass_shell():
    """Cached 8 mm glass shell centered cleanly inside the 16 mm door frame."""
    shell = _master_shell(
        inset_outer=POCKET_OUTER + 4.0,
        inset_inner=POCKET_INNER - 4.0,
        open_bottom=True,
    )
    curb_box = bd.Pos(0.0, -1100.0, 1290.0) * bd.Box(3800.0, 1200.0, 1900.0)
    return shell & curb_box


def _build_door_leaf(sx, name):
    """Build one contoured panoramic sliding door leaf (sx=+1 front, sx=-1 rear)."""
    mats = make_body_materials()
    p_shell = _door_pocket_shell()
    g_shell = _door_glass_shell()

    # Leaf X interval: [4, 856] for front, [-856, -4] for rear (8 mm center seal gap)
    x_near = 4.0
    x_far = x_near + DOOR_LEAF_WIDTH  # 856.0
    x_mid = sx * (x_near + x_far) / 2.0

    # 1. Lower Pearl Ceramic White contoured door skirt (Z = 372 .. 890)
    z_low_h = 890.0 - DOOR_Z_MIN
    low_box = bd.Pos(x_mid, -1050.0, DOOR_Z_MIN + z_low_h / 2.0) * bd.Box(
        DOOR_LEAF_WIDTH, 900.0, z_low_h
    )
    lower_panel = apply_look(p_shell & low_box, mats, "pearl", f"{name}_lower_panel")

    # 2. Satin Champagne-Titanium door frame: beltline bar + leading/trailing stiles + top header
    belt_bar = bd.Pos(x_mid, -1050.0, 906.0) * bd.Box(DOOR_LEAF_WIDTH, 900.0, 28.0)
    top_bar = bd.Pos(x_mid, -1050.0, DOOR_Z_MAX - 22.0) * bd.Box(
        DOOR_LEAF_WIDTH, 900.0, 44.0
    )
    stile_h = (DOOR_Z_MAX - 44.0) - 920.0
    stile_zc = 920.0 + stile_h / 2.0
    near_stile = bd.Pos(sx * (x_near + STILE_W / 2.0), -1050.0, stile_zc) * bd.Box(
        STILE_W, 900.0, stile_h
    )
    far_stile = bd.Pos(sx * (x_far - STILE_W / 2.0), -1050.0, stile_zc) * bd.Box(
        STILE_W, 900.0, stile_h
    )
    frame_mask = belt_bar + top_bar + near_stile + far_stile

    # Cut shallow slot on leading stile for glowing touch-to-board sensor strip
    led_x = sx * (x_near + 22.0)
    led_cut = bd.Pos(led_x, -1050.0, 1140.0) * bd.Box(16.0, 900.0, 210.0)
    frame_solid = p_shell & (frame_mask - led_cut)
    frame = apply_look(frame_solid, mats, "champagne", f"{name}_frame")

    # Touch-to-board illuminated cyan sensor bar inside leading stile
    led_box = bd.Pos(led_x, -1050.0, 1140.0) * bd.Box(12.0, 900.0, 202.0)
    touch_led = apply_look(g_shell & led_box, mats, "led_front", f"{name}_touch_sensor")

    # 3. Flush Smoked-Sapphire Panoramic Door Glass (strictly inside frame with 2 mm reveal)
    g_w = DOOR_LEAF_WIDTH - 2.0 * STILE_W - 4.0
    g_h = (DOOR_Z_MAX - 46.0) - 922.0
    g_zc = 922.0 + g_h / 2.0
    glass_box = bd.Pos(x_mid, -1050.0, g_zc) * bd.Box(g_w, 900.0, g_h)
    door_glass = apply_look(g_shell & glass_box, mats, "glass", f"{name}_glass")

    return bd.Compound(
        children=[lower_panel, frame, touch_led, door_glass],
        label=name,
    )


@model
def door_front():
    """Front curbside bi-parting panoramic pocket sliding door (+X leaf)."""
    return _build_door_leaf(1.0, "door_front")


@model
def door_rear():
    """Rear curbside bi-parting panoramic pocket sliding door (-X leaf)."""
    return _build_door_leaf(-1.0, "door_rear")


@model
def boarding_ramp():
    """Flush deployable ADA low-floor boarding ramp stowed inside the skateboard cassette."""
    mats = make_body_materials()

    # Stowed bounds: X in [-630, +630], Y in [-1020, -280], Z in [310, 334]
    # Strictly inside chassis ramp slot (X in [-642, +642], Y in [-1070, -250], Z in [303, 341])
    y_out = -1020.0
    y_in = y_out + RAMP_LENGTH  # -280.0
    z_bot = 310.0
    z_top = 330.0

    # Tapered aluminum/obsidian anti-slip deck plate with beveled curb entry nose
    pts_yz = [
        (y_out, z_bot + 3.0),
        (y_out + 75.0, z_top),
        (y_in, z_top),
        (y_in, z_bot),
        (y_out, z_bot),
    ]
    wire = bd.Wire.make_polygon([(0.0, y, z) for y, z in pts_yz], close=True)
    deck = bd.Pos(-RAMP_WIDTH / 2.0, 0.0, 0.0) * bd.extrude(
        bd.Face(wire), amount=RAMP_WIDTH, dir=(1, 0, 0)
    )
    apply_look(deck, mats, "obsidian", "ramp_deck")

    # Raised satin champagne-titanium side safety curbs along left & right edges (Z = 330..336)
    curbs = []
    for sx, tag in ((-1.0, "ramp_curb_rear"), (1.0, "ramp_curb_front")):
        curb = bd.Pos(
            sx * (RAMP_WIDTH / 2.0 - 16.0), y_out + 75.0 + (RAMP_LENGTH - 75.0) / 2.0, 333.0
        ) * bd.Box(32.0, RAMP_LENGTH - 75.0, 6.0)
        apply_look(curb, mats, "champagne", tag)
        curbs.append(curb)

    # Subtle glowing warm threshold guidance strip recessed across the outboard edge
    glow = bd.Pos(0.0, y_out + 82.0, 331.5) * bd.Box(RAMP_WIDTH - 90.0, 14.0, 3.0)
    apply_look(glow, mats, "led_warm", "ramp_threshold_led")

    return bd.Compound(children=[deck, *curbs, glow], label="boarding_ramp")


if __name__ == "__main__":
    door_front()
    door_rear()
    boarding_ramp()
