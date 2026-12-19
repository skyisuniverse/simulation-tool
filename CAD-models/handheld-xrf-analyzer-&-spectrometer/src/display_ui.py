"""Rear operator interface: angled 5-inch HD touchscreen, glove-friendly keypad, and LED beacons.

Seats cleanly into the 46-deg inclined rear display bay (s = 10..122, Y = -32..+32 mm,
n = -14..+2 mm) framed by the rugged yellow protective side bumpers.
Contains:
  - Molded gunmetal display bezel frame with protective recessed screen lip
  - 5-inch HD IPS display module & aluminum backlight chassis
  - Tempered anti-glare Gorilla Glass cover (separated by 1.0 mm air gap from LCD)
  - Glove-friendly silicone tactile keypad: 4-way D-pad ring + OK center button +
    dedicated Power, Back/Home, Camera/Spot, and Mode/Menu raised hard keys
  - Twin high-visibility 360-deg amber/orange X-ray emission warning LED beacons
"""

import build123d as bd
from bd_materials import glass, metals, plastics
from cad import model
from cad.build123d import materials

from lib.spec import (
    COLOR_DISPLAY_GLASS,
    COLOR_HOUSING_DARK,
    COLOR_HOUSING_MID,
    COLOR_KEYPAD_BASE,
    COLOR_KEYPAD_BTN,
    COLOR_KEYPAD_PWR,
    COLOR_LED_AMBER,
    COLOR_SPECTRO_YELLOW,
    DISPLAY_NORMAL,
    DISPLAY_UP,
    display_point,
)


def _disp_plane(n: float, s: float = 0.0) -> bd.Plane:
    """Plane parallel to the 46-deg inclined display face.

    Local +X = DISPLAY_UP (+s), local +Y = +Y (left), local +Z = DISPLAY_NORMAL (+n).
    """
    return bd.Plane(origin=display_point(s, 0.0, n), x_dir=DISPLAY_UP, z_dir=DISPLAY_NORMAL)


def build_display_ui() -> bd.Compound:
    """Build the 5-inch HD touchscreen, tactile keypad, and X-ray warning LED beacons."""
    # ------------------------------------------------------------------
    # 1. Molded Display Bezel Frame (seats cleanly inside 112 x 64 disp_bay)
    #    s = 10.5..121.5 (len 111.0), Y = -31.6..+31.6 (width 63.2)
    # ------------------------------------------------------------------
    bezel = bd.extrude(
        _disp_plane(-2.0, s=66.0) * bd.RectangleRounded(111.0, 63.2, 5.2),
        4.4,  # n = -2.0 to +2.4 (sits slightly recessed beneath +2.5 yellow side bumpers!)
    )
    # Cut viewing window opening for 5-inch display (s = 39..114 -> 75 mm tall x 54 mm wide)
    screen_cut = bd.extrude(
        _disp_plane(-3.0, s=76.5) * bd.RectangleRounded(75.0, 54.0, 3.5),
        7.0,
    )
    # Cut keypad recess pocket below screen (s = 14..35 -> 21 mm tall x 54 mm wide)
    keypad_cut = bd.extrude(
        _disp_plane(-3.0, s=24.5) * bd.RectangleRounded(21.0, 54.0, 3.5),
        7.0,
    )
    # Cut twin top status LED beacon pockets (s = 117.5, y = ±16.5)
    led_cut_l = bd.extrude(
        _disp_plane(-1.0, s=117.5) * bd.Pos(0.0, 16.5) * bd.RectangleRounded(3.6, 17.5, 1.5),
        5.0,
    )
    led_cut_r = bd.extrude(
        _disp_plane(-1.0, s=117.5) * bd.Pos(0.0, -16.5) * bd.RectangleRounded(3.6, 17.5, 1.5),
        5.0,
    )
    bezel = bezel - [screen_cut, keypad_cut, led_cut_l, led_cut_r]
    bezel.label = "display_bezel"
    bezel.material = plastics.abs_()
    bezel.material.pbr = bezel.material.pbr.override(roughness=0.45)
    bezel.color = COLOR_HOUSING_MID

    # ------------------------------------------------------------------
    # 2. 5-Inch HD IPS LCD Display Panel + Backlight Aluminum Carrier
    #    Sits behind bezel at n = -8.5 to -0.8 mm (leaves 1.0 mm air gap before glass!)
    # ------------------------------------------------------------------
    lcd_carrier = bd.extrude(
        _disp_plane(-8.5, s=76.5) * bd.RectangleRounded(80.0, 58.0, 3.0),
        6.0,  # n = -8.5 to -2.5
    )
    lcd_carrier.label = "display_lcd_carrier"
    lcd_carrier.material = metals.aluminum()
    lcd_carrier.color = "#8D96A0"

    lcd_active = bd.extrude(
        _disp_plane(-2.4, s=76.5) * bd.RectangleRounded(74.4, 53.4, 3.2),
        1.6,  # n = -2.4 to -0.8
    )
    lcd_active.label = "display_lcd_panel"
    lcd_active.material = plastics.abs_()
    lcd_active.material.pbr = lcd_active.material.pbr.override(roughness=0.20)
    lcd_active.color = COLOR_DISPLAY_GLASS

    # Subtle colored XRF spectrum & status header graphic strips recessed flush on LCD face
    # (gives crisp visual readability in CAD snapshots without protruding into air gap!)
    ui_header = bd.extrude(
        _disp_plane(-0.75, s=109.5) * bd.RectangleRounded(5.5, 49.0, 1.0),
        0.15,  # n = -0.75 to -0.60
    )
    ui_header.label = "display_ui_header_bar"
    ui_header.material = plastics.abs_()
    ui_header.color = "#1E3A5F"

    ui_grade_card = bd.extrude(
        _disp_plane(-0.75, s=93.5) * bd.RectangleRounded(18.0, 49.0, 1.5),
        0.15,
    )
    ui_grade_card.label = "display_ui_alloy_badge"
    ui_grade_card.material = plastics.abs_()
    ui_grade_card.color = "#15803D"  # Green alloy pass/match card (e.g. SS 316L)

    # Stylized ED-XRF elemental peak bars (Cr, Fe, Ni, Mo peaks on the dark spectrum canvas)
    peak_specs = [
        (-16.0, 12.0, "#38BDF8"),
        (-10.0, 26.0, "#FACC15"),
        (-4.0, 34.0, "#F97316"),
        (2.0, 19.0, "#4ADE80"),
        (8.0, 14.0, "#A78BFA"),
        (14.0, 9.0, "#38BDF8"),
    ]
    peaks = []
    for idx, (py, ph, pcol) in enumerate(peak_specs):
        bar = bd.extrude(
            _disp_plane(-0.75, s=44.0 + 0.5 * ph) * bd.Pos(0.0, py) * bd.Rectangle(ph, 3.2),
            0.15,
        )
        bar.label = f"display_spectrum_peak_{idx + 1}"
        bar.material = plastics.abs_()
        bar.color = pcol
        peaks.append(bar)

    # ------------------------------------------------------------------
    # 3. Recessed Anti-Glare Gorilla Glass Cover (n = +0.4 to +1.6 mm)
    #    1.0 mm clear air gap above LCD face (-0.60 -> +0.40) avoids mesh z-fighting
    # ------------------------------------------------------------------
    cover_glass = bd.extrude(
        _disp_plane(0.4, s=76.5) * bd.RectangleRounded(74.4, 53.4, 3.2),
        1.2,
    )
    cover_glass.label = "display_cover_glass"
    cover_glass.material = glass.soda_lime()
    cover_glass.material.pbr = cover_glass.material.pbr.override(
        transmission=0.92, roughness=0.06
    )
    cover_glass.color = "#CBD5E1"

    # ------------------------------------------------------------------
    # 4. Glove-Friendly Silicone Tactile Keypad (s = 14..35 mm, below screen)
    # ------------------------------------------------------------------
    keypad_mat = bd.extrude(
        _disp_plane(-3.5, s=24.5) * bd.RectangleRounded(20.4, 53.4, 3.2),
        4.3,  # n = -3.5 to +0.8
    )
    keypad_mat.label = "keypad_silicone_base"
    keypad_mat.material = plastics.tpu()
    keypad_mat.material.pbr = keypad_mat.material.pbr.override(roughness=0.72)
    keypad_mat.color = COLOR_KEYPAD_BASE

    # Central tactile 4-way navigation ring + elevated yellow OK button
    dpad_outer = bd.extrude(_disp_plane(0.85, s=24.5) * bd.Circle(8.4), 1.8)
    dpad_hole = bd.extrude(_disp_plane(0.7, s=24.5) * bd.Circle(4.4), 2.5)
    dpad_ring = dpad_outer - dpad_hole
    dpad_ring = dpad_ring.chamfer(0.35, None, dpad_ring.faces().sort_by(bd.Axis(display_point(24.5, 0, 2.65), DISPLAY_NORMAL))[-1].edges())
    dpad_ring.label = "keypad_dpad_ring"
    dpad_ring.material = plastics.tpu()
    dpad_ring.color = COLOR_KEYPAD_BTN

    ok_btn = bd.extrude(_disp_plane(0.85, s=24.5) * bd.Circle(3.8), 2.2)
    ok_btn = ok_btn.chamfer(0.4, None, ok_btn.faces().sort_by(bd.Axis(display_point(24.5, 0, 3.05), DISPLAY_NORMAL))[-1].edges())
    ok_btn.label = "keypad_ok_button"
    ok_btn.material = plastics.tpu()
    ok_btn.color = COLOR_SPECTRO_YELLOW

    # 4 widely spaced glove-friendly side function buttons
    fn_specs = [
        ("keypad_btn_power", 29.0, 18.5, COLOR_KEYPAD_PWR),
        ("keypad_btn_back", 19.5, 18.5, COLOR_KEYPAD_BTN),
        ("keypad_btn_camera", 29.0, -18.5, COLOR_KEYPAD_BTN),
        ("keypad_btn_menu", 19.5, -18.5, COLOR_KEYPAD_BTN),
    ]
    fn_buttons = []
    for lbl, bs, by, bcol in fn_specs:
        btn = bd.extrude(
            _disp_plane(0.85, s=bs) * bd.Pos(0.0, by) * bd.RectangleRounded(6.6, 11.5, 2.0),
            2.0,
        )
        top_f = btn.faces().sort_by(bd.Axis(display_point(bs, by, 2.85), DISPLAY_NORMAL))[-1]
        btn = btn.chamfer(0.4, None, top_f.edges())
        btn.label = lbl
        btn.material = plastics.tpu()
        btn.color = bcol
        fn_buttons.append(btn)

    # ------------------------------------------------------------------
    # 5. Twin High-Visibility X-Ray Active Warning LED Beacons (top of bezel)
    # ------------------------------------------------------------------
    beacons = []
    for side, sy in (("left", 16.5), ("right", -16.5)):
        led = bd.extrude(
            _disp_plane(-0.6, s=117.5) * bd.Pos(0.0, sy) * bd.RectangleRounded(3.0, 16.8, 1.2),
            4.2,  # protrudes cleanly to n = +3.6 mm for wide-angle visibility
        )
        led.label = f"xray_warning_led_{side}"
        led.material = materials.led_lens("amber", diffused=True)
        led.material.pbr = led.material.pbr.override(
            emissive="#FF5500", emissive_intensity=0.8
        )
        led.color = COLOR_LED_AMBER
        beacons.append(led)

    return bd.Compound(
        children=[
            bezel,
            lcd_carrier,
            lcd_active,
            ui_header,
            ui_grade_card,
            *peaks,
            cover_glass,
            keypad_mat,
            dpad_ring,
            ok_btn,
            *fn_buttons,
            *beacons,
        ],
        label="display_ui",
    )


@model
def display_ui():
    """Angled 5-inch HD touchscreen, tactile glove keypad, and X-ray warning beacons."""
    return build_display_ui()


if __name__ == "__main__":
    display_ui()
