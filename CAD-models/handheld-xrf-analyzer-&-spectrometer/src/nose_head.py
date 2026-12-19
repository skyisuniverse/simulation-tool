"""Front measurement probe head (nose wear plate, safety window, sensors, sample camera).

Mounts directly on the 12-deg downward-tilted front shoulder of the clamshell housing
(u = 3.0 mm behind SAMPLE_SPOT). Contains:
  - Brushed 316L stainless steel front wear faceplate with 4x M2.5 countersunk screws
  - Tool-free quick-change black-anodized safety window bezel ring
  - Translucent amber Kapton/Prolene X-ray measurement protective window film
  - Dual IR optical proximity safety interlock sensors (stay strictly in u <= 4.2 mm,
    clear of the internal iCAL shutter bay at u = 4.8..8.2 mm)
  - Integrated micro sample-positioning camera with optical lens and dual LED spotlights
"""

import build123d as bd
from bd_materials import glass, metals, plastics
from cad import model
from cad.build123d import materials

from lib.spec import (
    COLOR_HOUSING_DARK,
    COLOR_KAPTON,
    COLOR_STAINLESS,
    NOSE_FACE_HEIGHT_W,
    NOSE_FACE_WIDTH_Y,
    NOSE_OUT,
    NOSE_PLATE_THICKNESS,
    WINDOW_APERTURE_W,
    WINDOW_APERTURE_Y,
    nose_point,
)


def _nose_out_plane(u: float) -> bd.Plane:
    """Plane on the nose face at inward depth u.

    Local +X = +Y (left), local +Y = NOSE_UP (+w), local +Z = NOSE_OUT (-u).
    Positive extrusion goes OUTWARD toward sample; negative extrusion goes INWARD (+u).
    """
    return bd.Plane(origin=nose_point(u), x_dir=(0.0, 1.0, 0.0), z_dir=NOSE_OUT)


def build_nose_head() -> bd.Compound:
    """Build the complete front measurement nose probe subassembly."""
    # ------------------------------------------------------------------
    # 1. Brushed 316L Stainless Steel Front Wear Plate (u = 0.0 to 3.0 mm)
    # ------------------------------------------------------------------
    pl_front = _nose_out_plane(0.0)
    plate = bd.extrude(
        pl_front * bd.RectangleRounded(NOSE_FACE_WIDTH_Y, NOSE_FACE_HEIGHT_W, 5.5),
        -NOSE_PLATE_THICKNESS,
    )
    # Subtle front outer bevel for smooth glide over rough metal / welds
    front_outer_edges = plate.faces().sort_by(bd.Axis(nose_point(0.0), NOSE_OUT))[-1].edges()
    plate = plate.chamfer(0.7, None, front_outer_edges)

    # Central X-ray window pass-through aperture (16 x 14 mm)
    win_through = bd.extrude(
        _nose_out_plane(-0.5) * bd.RectangleRounded(WINDOW_APERTURE_Y, WINDOW_APERTURE_W, 3.8),
        -(NOSE_PLATE_THICKNESS + 1.5),
    )
    # Front recess step (u = 0..1.4) for quick-change bezel ring
    win_recess = bd.extrude(
        _nose_out_plane(-0.5) * bd.RectangleRounded(20.4, 18.4, 4.8),
        -1.9,
    )

    # Micro sample-positioning camera bore & dual white LED spotlight bores (w = +13.5)
    cam_pos = (0.0, 13.5)
    led_positions = [(-7.5, 13.5), (7.5, 13.5)]
    prox_positions = [(-9.5, -13.5), (9.5, -13.5)]
    screw_positions = [(-16.5, -15.5), (16.5, -15.5), (-16.5, 15.5), (16.5, 15.5)]

    cuts = [win_through, win_recess]
    cuts.append(
        bd.extrude(_nose_out_plane(-0.5) * bd.Pos(*cam_pos) * bd.Circle(3.25), -4.5)
    )
    for lx, ly in led_positions:
        cuts.append(bd.extrude(_nose_out_plane(-0.5) * bd.Pos(lx, ly) * bd.Circle(1.7), -4.5))
    for px, py in prox_positions:
        cuts.append(bd.extrude(_nose_out_plane(-0.5) * bd.Pos(px, py) * bd.Circle(2.6), -4.5))
    for sx, sy in screw_positions:
        cuts.append(bd.extrude(_nose_out_plane(-0.5) * bd.Pos(sx, sy) * bd.Circle(2.3), -2.2))
        cuts.append(bd.extrude(_nose_out_plane(-0.5) * bd.Pos(sx, sy) * bd.Circle(1.35), -4.5))

    plate = plate - cuts
    plate.label = "nose_wear_plate"
    plate.material = materials.brushed(substrate=metals.stainless())
    plate.color = COLOR_STAINLESS

    # ------------------------------------------------------------------
    # 2. Tool-Free Quick-Change Safety Window Bezel Ring (u = -0.5 to 1.25)
    # ------------------------------------------------------------------
    bezel_outer = bd.extrude(
        _nose_out_plane(-0.5) * bd.RectangleRounded(19.8, 17.8, 4.5),
        -1.75,
    )
    bezel_inner = bd.extrude(
        _nose_out_plane(-1.0) * bd.RectangleRounded(14.0, 12.0, 3.2),
        -3.0,
    )
    window_bezel = bezel_outer - bezel_inner
    window_bezel.label = "window_bezel_ring"
    window_bezel.material = materials.anodized_black()
    window_bezel.color = COLOR_HOUSING_DARK

    # ------------------------------------------------------------------
    # 3. Translucent Amber Kapton / Prolene Protective X-Ray Film (u = 1.4 to 1.8)
    #    Clear of bezel (u <= 1.25) and iCAL shutter (u >= 4.8)
    # ------------------------------------------------------------------
    kapton_film = bd.extrude(
        _nose_out_plane(1.45) * bd.RectangleRounded(15.6, 13.6, 3.6),
        -0.35,
    )
    kapton_film.label = "kapton_window_film"
    kapton_film.material = plastics.pmma()
    kapton_film.material.pbr = kapton_film.material.pbr.override(
        transmission=0.68, roughness=0.12
    )
    kapton_film.color = COLOR_KAPTON

    # ------------------------------------------------------------------
    # 4. Dual IR Proximity Safety Interlock Sensors (u = 0.2 to 4.1 mm)
    # ------------------------------------------------------------------
    prox_parts = []
    for idx, (px, py) in enumerate(prox_positions):
        side = "right" if px < 0 else "left"
        body = bd.extrude(
            _nose_out_plane(0.2) * bd.Pos(px, py) * bd.Circle(2.3),
            -3.9,
        )
        body.label = f"proximity_sensor_{side}"
        body.material = materials.led_lens("red", diffused=False)
        body.color = "#1F1215"
        prox_parts.append(body)

    # ------------------------------------------------------------------
    # 5. Integrated Micro Sample-Positioning Camera & Dual LED Spotlights
    # ------------------------------------------------------------------
    cam_barrel = bd.extrude(
        _nose_out_plane(0.6) * bd.Pos(*cam_pos) * bd.Circle(2.95),
        -9.5,  # u = 0.6 to 10.1 mm (clears 34x34 nose aperture and SDD snout)
    )
    cam_barrel.label = "sample_camera_barrel"
    cam_barrel.material = materials.anodized_black()

    cam_lens = bd.extrude(
        _nose_out_plane(0.2) * bd.Pos(*cam_pos) * bd.Circle(2.4),
        -0.35,
    )
    cam_lens.label = "sample_camera_lens"
    cam_lens.material = glass.borosilicate()
    cam_lens.color = "#4B6B8A"

    led_parts = []
    for lx, ly in led_positions:
        side = "right" if lx < 0 else "left"
        led = bd.extrude(
            _nose_out_plane(0.2) * bd.Pos(lx, ly) * bd.Circle(1.45),
            -3.8,
        )
        led.label = f"spot_led_{side}"
        led.material = materials.led_lens("white", diffused=True)
        led.color = "#F8FAFC"
        led_parts.append(led)

    # ------------------------------------------------------------------
    # 6. 4x M2.5 Socket-Head Stainless Faceplate Screws
    # ------------------------------------------------------------------
    screws = []
    for i, (sx, sy) in enumerate(screw_positions):
        head = bd.extrude(
            _nose_out_plane(0.15) * bd.Pos(sx, sy) * bd.Circle(2.05),
            -1.45,
        )
        hex_socket = bd.extrude(
            _nose_out_plane(0.0) * bd.Pos(sx, sy) * bd.RegularPolygon(1.0, 6),
            -1.0,
        )
        screw = head - hex_socket
        screw.label = f"nose_screw_{i + 1}"
        screw.material = metals.stainless()
        screw.color = "#AEB6BF"
        screws.append(screw)

    return bd.Compound(
        children=[
            plate,
            window_bezel,
            kapton_film,
            *prox_parts,
            cam_barrel,
            cam_lens,
            *led_parts,
            *screws,
        ],
        label="nose_head",
    )


@model
def nose_head():
    """Front measurement probe head subassembly."""
    return build_nose_head()


if __name__ == "__main__":
    nose_head()
