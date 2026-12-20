"""Front (-Y) blind-mate high-current power + signal docking connector assembly.

Features:
- PBT-GF30 finger-safe (IP2X) shrouded housing with internal BMS-bay mounting flange
- Twin silver-plated 42 mm^2 copper power blades (B- at X=-15, B+ at X=+15; 160 A cont / 300 A peak)
- 8x gold-plated signal pins (CAN-FD H/L, wake, 5V aux, SMBus, plus 2x shorter last-mate/first-break HVIL)
- Twin chamfered stainless steel blind-mate guide pins (engage 5 mm prior to shroud, 9 mm prior to power)
- High-visibility HV orange contact insert collars and EPDM perimeter sealing gasket
"""

import build123d as bd
from bd_materials import metals, plastics
from cad import model
from cad.build123d import materials

from lib.spec import (
    DOCK_BLADE_X,
    DOCK_CENTER_Z,
    DOCK_HEIGHT,
    DOCK_HOUSING_Y_BACK,
    DOCK_HOUSING_Y_FRONT,
    DOCK_PIN_DIAM,
    DOCK_PIN_TIP_Y,
    DOCK_PIN_X,
    DOCK_WIDTH,
    FRAME_HALF_Y,
    FRONT_OUTER_Y,
)


def _build_dock_housing():
    """Construct the PBT-GF30 shrouded blind-mate connector housing with mounting flange."""
    zc = DOCK_CENTER_Z

    # 1. Rear internal mounting flange inside BMS bay: Y in [-39.3, -34.3], 88 x 40 mm
    flange_2d = bd.Pos(0, 0, zc) * (bd.Plane.XZ * bd.RectangleRounded(88.0, 40.0, 3.0))
    flange = bd.extrude(bd.Pos(0, -FRAME_HALF_Y, 0) * flange_2d, amount=5.0, dir=(0, 1, 0))

    # 2. Main connector body spanning from rear (-18.0) through cover cutout to front shroud (-48.5)
    body_len = DOCK_HOUSING_Y_BACK - DOCK_HOUSING_Y_FRONT  # 30.5 mm
    body_2d = bd.Pos(0, 0, zc) * (
        bd.Plane.XZ * bd.RectangleRounded(DOCK_WIDTH, DOCK_HEIGHT, 3.0)
    )
    body = bd.extrude(
        bd.Pos(0, DOCK_HOUSING_Y_FRONT, 0) * body_2d,
        amount=body_len,
        dir=(0, 1, 0),
    )
    housing = flange + body

    # 3. Cut recessed mating shrouds, blade/pin pass-through slots, guide-pin sockets, and flange holes
    cuts = []

    # Front finger-safe shrouded mating pockets: Y in [-49.0, -36.5]
    shroud_depth = -36.5 - (DOCK_HOUSING_Y_FRONT - 1.0)
    shroud_yc = (DOCK_HOUSING_Y_FRONT - 1.0 + -36.5) / 2.0
    # Left & right power cavities
    for sx in (-1.0, 1.0):
        cuts.append(
            bd.Pos(sx * DOCK_BLADE_X, shroud_yc, zc)
            * bd.Box(14.0, shroud_depth, 18.0)
        )
        # Rear pass-through slot for 3.5 x 12.0 mm power blade (0.2 mm clearance -> 3.9 x 12.4)
        cuts.append(
            bd.Pos(sx * DOCK_BLADE_X, (-36.5 + DOCK_HOUSING_Y_BACK) / 2.0, zc)
            * bd.Box(3.9, abs(DOCK_HOUSING_Y_BACK - (-36.5)) + 2.0, 12.4)
        )

    # Center signal pin mating cavity
    cuts.append(bd.Pos(0.0, shroud_yc, zc) * bd.Box(11.0, shroud_depth, 18.0))
    # 8x signal pin pass-through holes (D = 1.8 mm for 1.4 mm pins)
    for px in (-2.2, 2.2):
        for pz in (zc - 6.0, zc - 2.0, zc + 2.0, zc + 6.0):
            cuts.append(
                bd.Pos(px, (-36.5 + DOCK_HOUSING_Y_BACK) / 2.0, pz)
                * bd.Rot(90, 0, 0)
                * bd.Cylinder(0.9, abs(DOCK_HOUSING_Y_BACK - (-36.5)) + 2.0)
            )

    # Guide pin sockets at X = +/-31.0 (D = 6.2 mm for 6.0 mm stainless pins, Y = -49 .. -33.8)
    for sx in (-1.0, 1.0):
        cuts.append(
            bd.Pos(sx * DOCK_PIN_X, (-49.5 + -33.8) / 2.0, zc)
            * bd.Rot(90, 0, 0)
            * bd.Cylinder(DOCK_PIN_DIAM / 2.0 + 0.1, 15.7)
        )

    # 4x M3 flange mounting holes at (+/-41, zc +/- 16)
    for sx in (-1.0, 1.0):
        for sz in (-16.0, 16.0):
            cuts.append(
                bd.Pos(sx * 41.0, -FRAME_HALF_Y + 2.5, zc + sz)
                * bd.Rot(90, 0, 0)
                * bd.Cylinder(1.7, 7.0)
            )

    housing = housing - cuts
    housing.label = "dock_housing"
    housing.material = materials.connector_housing("black")
    return housing


def _build_power_blades():
    """Construct twin silver-plated 42 mm^2 copper power blades (B- at -15, B+ at +15)."""
    zc = DOCK_CENTER_Z
    y_rear = -12.0    # Protrudes 6 mm behind housing (-18.0) to bolt to BMS copper bridges
    y_front = -46.0   # Recessed 2.5 mm behind shroud lip (-48.5) for IP2X finger safety
    y_tip = 2.0       # Chamfered nose length

    # Build blade profile in XY plane (X = width 3.5 mm, Y = length) and extrude 12 mm along Z
    hw = 1.75
    pts = [
        (-hw, y_rear),
        (hw, y_rear),
        (hw, y_front + y_tip),
        (hw - 0.9, y_front),
        (-hw + 0.9, y_front),
        (-hw, y_front + y_tip),
    ]
    prof = bd.Face(bd.Wire.make_polygon(pts, close=True))
    proto = bd.extrude(bd.Pos(0, 0, zc - 6.0) * prof, amount=12.0, dir=(0, 0, 1))
    proto.material = metals.silver()
    proto.material.pbr = proto.material.pbr.override(metalness=0.95, roughness=0.18)

    blade_minus = bd.Pos(-DOCK_BLADE_X, 0, 0) * proto
    blade_minus.label = "dock_blade_b_minus"
    blade_plus = bd.Pos(DOCK_BLADE_X, 0, 0) * proto
    blade_plus.label = "dock_blade_b_plus"
    return [blade_minus, blade_plus]


def _build_signal_pins():
    """Construct 8x gold-plated signal pins (top 2 are recessed HVIL last-mate/first-break)."""
    zc = DOCK_CENTER_Z
    y_rear = -14.0
    pins = []
    idx = 1
    for r_i, dz in enumerate((-6.0, -2.0, 2.0, 6.0)):
        # Top row (r_i == 3) are HVIL interlock pins: 2.0 mm shorter for last-mate/first-break
        y_front = -42.5 if (r_i == 3) else -44.5
        length = y_rear - y_front
        yc = (y_rear + y_front) / 2.0
        for px in (-2.2, 2.2):
            pin = (
                bd.Pos(px, yc, zc + dz)
                * bd.Rot(90, 0, 0)
                * bd.Cylinder(0.7, length)
            )
            pin.label = f"dock_signal_pin_{idx}"
            pin.material = metals.gold()
            pins.append(pin)
            idx += 1
    return bd.Compound(children=pins, label="dock_signal_pins")


def _build_guide_pins():
    """Construct twin chamfered stainless steel blind-mate alignment guide pins."""
    zc = DOCK_CENTER_Z
    y_base = -34.0
    y_tip = DOCK_PIN_TIP_Y  # -53.5
    r = DOCK_PIN_DIAM / 2.0  # 3.0 mm
    taper_len = 4.5

    # Revolve pin profile about Z (Z=0 at base, Z=total_len at nose), then rotate +90 about X (+Z -> -Y)
    total_len = y_base - y_tip  # 19.5 mm
    pts = [
        (0.0, 0.0),
        (r, 0.0),
        (r, total_len - taper_len),
        (1.0, total_len),
        (0.0, total_len),
    ]
    prof = bd.Plane.XZ * bd.Face(bd.Wire.make_polygon(pts, close=True))
    proto = bd.revolve(prof, axis=bd.Axis.Z, revolution_arc=360)
    # Rotate +90 about X maps +Z -> -Y
    proto = bd.Pos(0, y_base, zc) * bd.Rot(90, 0, 0) * proto
    proto.material = metals.stainless()

    pin_l = bd.Pos(-DOCK_PIN_X, 0, 0) * proto
    pin_l.label = "dock_guide_pin_left"
    pin_r = bd.Pos(DOCK_PIN_X, 0, 0) * proto
    pin_r.label = "dock_guide_pin_right"
    return [pin_l, pin_r]


def _build_sealing_bezel():
    """Construct HV-orange EPDM/silicone sealing bezel seated on the Front Cover face (-44.8)."""
    zc = DOCK_CENTER_Z
    outer = bd.Pos(0, 0, zc) * (
        bd.Plane.XZ * bd.RectangleRounded(DOCK_WIDTH + 6.0, DOCK_HEIGHT + 6.0, 4.0)
    )
    inner = bd.Pos(0, 0, zc) * (
        bd.Plane.XZ * bd.RectangleRounded(DOCK_WIDTH + 0.4, DOCK_HEIGHT + 0.4, 3.0)
    )
    bezel = bd.extrude(
        bd.Pos(0, FRONT_OUTER_Y, 0) * (outer - inner),
        amount=1.4,
        dir=(0, -1, 0),
    )
    bezel.label = "dock_seal_bezel"
    bezel.material = plastics.rubber()
    bezel.color = "#E85D04"
    return bezel


@model
def connector_dock():
    """Complete blind-mate high-current power & signal docking connector assembly."""
    housing = _build_dock_housing()
    blades = _build_power_blades()
    signal_pins = _build_signal_pins()
    guide_pins = _build_guide_pins()
    seal = _build_sealing_bezel()
    return bd.Compound(
        children=[housing, *blades, signal_pins, *guide_pins, seal],
        label="connector_dock",
    )


if __name__ == "__main__":
    connector_dock()
