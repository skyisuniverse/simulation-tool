"""2-DOF Neck and Faceted CNC Plasma Exo-Frame Head assembly for Forge-H1.

Combines:
  - 3 mm plasma-cut A36 steel neck yoke and faceted skull exo-frame ribs (crown, side profiles, rear occipital, chin tray)
  - 3D-printed PETG-CF front sensor visor bezel framing a smoked polycarbonate stereo depth-camera lens
  - Twin recessed optical stereo camera barrels & cyan status LED bar
"""

from __future__ import annotations

import math

import build123d as bd
from cad import model

from lib.actuators import build_qdd_output_hubs, build_qdd_stator
from lib.materials import (
    apply_electronics,
    apply_led_strip,
    apply_plasma_steel,
    apply_printed_lug,
    apply_visor_glass,
)
from lib.plasma_plate import make_plasma_cheek_plate
from lib.specs import (
    CHEEK_AXIAL_GAP,
    HOLE_M6,
    QDD_56,
    T_STEEL,
    Y_NECK,
    Z_NECK_PITCH,
    Z_NECK_YAW_OUT,
    Z_NECK_YAW_Z0,
)


# ---------------------------------------------------------------------------
# Plasma-Cut Flat Plate Factories (in XY plane, Z = 0..t, reused for DXF nesting!)
# ---------------------------------------------------------------------------
def _neck_yoke_base() -> bd.Part:
    """3 mm plasma steel horizontal base bolted to neck_yaw output hub (Z = 1442 .. 1445)."""
    with bd.BuildSketch() as sk:
        bd.RectangleRounded(36.0, 44.0, 6.0)
        bd.Circle(8.0, mode=bd.Mode.SUBTRACT)
        ring = [(13.0 * math.cos(2 * math.pi * i / 6), 13.0 * math.sin(2 * math.pi * i / 6)) for i in range(6)]
        with bd.Locations(*ring):
            bd.Circle(HOLE_M6 / 2.0, mode=bd.Mode.SUBTRACT)
    solid = bd.extrude(sk.sketch, amount=T_STEEL)
    solid.label = "neck_yoke_base"
    return apply_plasma_steel(solid)


def _neck_pitch_parent_cheek() -> bd.Part:
    """3 mm plasma steel vertical cheek rising from yoke base (Z=1445) to neck_pitch QDD_56 (Z=1480)."""
    return make_plasma_cheek_plate(
        joint_r=30.0,
        arm_len=Z_NECK_PITCH - (Z_NECK_YAW_OUT + T_STEEL),  # 35.0 mm
        arm_w=38.0,
        bore_d=QDD_56["bore_od"],
        thickness=T_STEEL,
        bolt_ring_r=24.0,
        bolt_ring_n=6,
        bolt_ring_d=HOLE_M6,
        arm_holes=[],
        material="steel",
        label="neck_pitch_parent_cheek",
    )


def _head_inner_cheek() -> bd.Part:
    """3 mm plasma steel inner neck-to-skull cheek rising from neck_pitch (Z=1480) to skull floor (Z=1515)."""
    return make_plasma_cheek_plate(
        joint_r=22.0,
        arm_len=35.0,
        arm_w=38.0,
        bore_d=10.0,
        thickness=T_STEEL,
        bolt_ring_r=14.0,
        bolt_ring_n=6,
        bolt_ring_d=HOLE_M6,
        arm_holes=[],
        material="steel",
        label="head_inner_cheek",
    )


def _head_side_rib() -> bd.Part:
    """3 mm plasma steel angular faceted skull profile side rib (Z = 1515 .. 1612, Y = -86 .. +72)."""
    # Local X = world Y (-86 front .. +72 back), Local Y = Z relative to Z=1515 (0 .. 97)
    pts = [
        (-68.0, 0.0),
        (56.0, 0.0),
        (72.0, 26.0),
        (68.0, 78.0),
        (42.0, 97.0),
        (-52.0, 97.0),
        (-84.0, 74.0),
        (-86.0, 26.0),
    ]
    with bd.BuildSketch() as sk:
        bd.Polygon(*pts, align=None)
        bd.fillet(sk.vertices(), 8.0)
        # Ear/temple plasma truss cutout
        with bd.Locations((10.0, 48.0)):
            bd.RectangleRounded(52.0, 32.0, 8.0, mode=bd.Mode.SUBTRACT)
        with bd.Locations((-46.0, 48.0)):
            bd.Circle(10.0, mode=bd.Mode.SUBTRACT)
    solid = bd.extrude(sk.sketch, amount=T_STEEL)
    solid.label = "head_side_rib"
    return apply_plasma_steel(solid)


def _head_floor_plate() -> bd.Part:
    """3 mm plasma steel skull floor deck (Z = 1515 .. 1518, spans X = -64..+64, Y = -66..+54)."""
    with bd.BuildSketch() as sk:
        with bd.Locations((0.0, -6.0)):
            bd.RectangleRounded(128.0, 120.0, 12.0)
        # Central wire routing port
        with bd.Locations((0.0, Y_NECK)):
            bd.Circle(12.0, mode=bd.Mode.SUBTRACT)
        # Lightening cutouts on left/right wings
        for sx in (-40.0, 40.0):
            with bd.Locations((sx, -6.0)):
                bd.RectangleRounded(24.0, 62.0, 6.0, mode=bd.Mode.SUBTRACT)
    solid = bd.extrude(sk.sketch, amount=T_STEEL)
    solid.label = "head_floor_plate"
    return apply_plasma_steel(solid)


def _head_crown_plate() -> bd.Part:
    """3 mm plasma steel top skull crown plate (Z = 1612 .. 1615, spans X = -64..+64, Y = -50..+40)."""
    with bd.BuildSketch() as sk:
        with bd.Locations((0.0, -5.0)):
            bd.RectangleRounded(128.0, 92.0, 12.0)
        # Cooling vents across crown
        for cy in (-26.0, -5.0, 16.0):
            with bd.Locations((0.0, cy)):
                bd.RectangleRounded(76.0, 10.0, 4.0, mode=bd.Mode.SUBTRACT)
    solid = bd.extrude(sk.sketch, amount=T_STEEL)
    solid.label = "head_crown_plate"
    return apply_plasma_steel(solid)


def _head_rear_plate() -> bd.Part:
    """3 mm plasma steel rear occipital armor plate (Y = +68 .. +71, Z = 1541 .. 1593)."""
    with bd.BuildSketch() as sk:
        bd.RectangleRounded(128.0, 52.0, 8.0)
        bd.RectangleRounded(72.0, 18.0, 6.0, mode=bd.Mode.SUBTRACT)
    solid = bd.extrude(sk.sketch, amount=T_STEEL)
    solid.label = "head_rear_plate"
    return apply_plasma_steel(solid)


# ---------------------------------------------------------------------------
# Neck & Head Link Builders
# ---------------------------------------------------------------------------
def build_head_links() -> dict[str, list[bd.Part]]:
    """Build `neck_yoke` and `head` links in world standing coordinates."""
    # --- 1. neck_yoke (Child of neck_yaw, Parent of neck_pitch) ---
    ny_parts: list[bd.Part] = []
    z_ny_c = Z_NECK_YAW_Z0 + QDD_56["stator_len"] / 2.0  # 1424.0
    for h in build_qdd_output_hubs(QDD_56, parent_cheek_t=5.0, double_shear=False, label="neck_yaw_hub"):
        ny_parts.append(bd.Pos(0.0, Y_NECK, z_ny_c) * h)

    # Horizontal yoke base plate (Z = 1442 .. 1445)
    ny_parts.append(bd.Pos(0.0, Y_NECK, Z_NECK_YAW_OUT) * _neck_yoke_base())

    # Twin neck_pitch parent cheeks (X = ±(12..15), extending down from Z=1480 to Z=1445)
    # Explicit basis: local X -> -Y, local Y -> -Z, local Z -> +X
    x_np_in = QDD_56["stator_len"] / 2.0  # 12.0
    np_proto = _neck_pitch_parent_cheek()
    np_pos = bd.Location(bd.Plane(origin=(x_np_in, Y_NECK, Z_NECK_PITCH), x_dir=(0, -1, 0), z_dir=(1, 0, 0))) * np_proto
    np_pos.label = "neck_pitch_parent_cheek_pos"
    np_neg = bd.Location(bd.Plane(origin=(-x_np_in - T_STEEL, Y_NECK, Z_NECK_PITCH), x_dir=(0, -1, 0), z_dir=(1, 0, 0))) * np_proto
    np_neg.label = "neck_pitch_parent_cheek_neg"
    ny_parts.extend([np_pos, np_neg])

    # neck_pitch QDD-56 stator (axis along +X, centered at (0, Y_NECK, Z_NECK_PITCH))
    for p in build_qdd_stator(QDD_56, label="neck_pitch_actuator"):
        ny_parts.append(bd.Pos(0.0, Y_NECK, Z_NECK_PITCH) * bd.Rot(0, 90, 0) * p)

    # --- 2. head (Child of neck_pitch) ---
    hd_parts: list[bd.Part] = []
    for h in build_qdd_output_hubs(QDD_56, T_STEEL, double_shear=True, label="neck_pitch_hub"):
        hd_parts.append(bd.Pos(0.0, Y_NECK, Z_NECK_PITCH) * bd.Rot(0, 90, 0) * h)

    # Twin inner skull cheeks (X = ±(16..19), rising from Z=1480 to Z=1515)
    # Explicit basis: local X -> +Y, local Y -> +Z, local Z -> +X
    x_np_child = x_np_in + T_STEEL + CHEEK_AXIAL_GAP  # 16.0
    hc_proto = _head_inner_cheek()
    hc_pos = bd.Location(bd.Plane(origin=(x_np_child, Y_NECK, Z_NECK_PITCH), x_dir=(0, 1, 0), z_dir=(1, 0, 0))) * hc_proto
    hc_pos.label = "head_inner_cheek_pos"
    hc_neg = bd.Location(bd.Plane(origin=(-x_np_child - T_STEEL, Y_NECK, Z_NECK_PITCH), x_dir=(0, 1, 0), z_dir=(1, 0, 0))) * hc_proto
    hc_neg.label = "head_inner_cheek_neg"
    hd_parts.extend([hc_pos, hc_neg])

    # Skull floor plate (Z = 1515 .. 1518) and top crown plate (Z = 1612 .. 1615)
    hd_parts.append(bd.Pos(0.0, 0.0, 1515.0) * _head_floor_plate())
    hd_parts.append(bd.Pos(0.0, 0.0, 1612.0) * _head_crown_plate())

    # Outer faceted plasma steel side ribs (X = +64..+67 and -67..-64, Z = 1515..1612)
    srib_proto = _head_side_rib()
    sr_l = bd.Location(bd.Plane(origin=(64.0, 0.0, 1515.0), x_dir=(0, 1, 0), z_dir=(1, 0, 0))) * srib_proto
    sr_l.label = "head_side_rib_left"
    sr_r = bd.Location(bd.Plane(origin=(-64.0 - T_STEEL, 0.0, 1515.0), x_dir=(0, 1, 0), z_dir=(1, 0, 0))) * srib_proto
    sr_r.label = "head_side_rib_right"
    hd_parts.extend([sr_l, sr_r])

    # Rear occipital plate (Y = +68..+71, Z = 1541..1593)
    rear_loc = bd.Location(bd.Plane(origin=(0.0, 68.0, 1567.0), x_dir=(1, 0, 0), z_dir=(0, 1, 0)))
    hd_parts.append(rear_loc * _head_rear_plate())

    # 3D-Printed PETG-CF Front Sensor Visor Frame (fits cleanly between X = -64..+64, Z = 1520..1606, Y = -84..-62)
    with bd.BuildSketch() as sk_bezel:
        bd.RectangleRounded(124.0, 82.0, 12.0)
        bd.RectangleRounded(104.0, 52.0, 8.0, mode=bd.Mode.SUBTRACT)
    bezel = (
        bd.Location(bd.Plane(origin=(0.0, -64.0, 1563.0), x_dir=(1, 0, 0), z_dir=(0, -1, 0)))
        * bd.extrude(sk_bezel.sketch, amount=18.0)
    )
    bezel.label = "head_visor_bezel_printed"
    apply_printed_lug(bezel)
    hd_parts.append(bezel)

    # Internal Stereo Depth-Camera Sensor Core Box (X = -52..+52, Y = -63..-18, Z = 1536..1590)
    cam_core = bd.Pos(0.0, -40.5, 1563.0) * bd.Box(104.0, 45.0, 54.0)
    cam_core.label = "head_stereo_sensor_core"
    apply_electronics(cam_core)
    hd_parts.append(cam_core)

    # Twin Stereo Camera Optical Barrels (protruding forward Y = -76..-63, clearly behind smoked visor Y = -80..-77!)
    for c_tag, cx in (("left", 30.0), ("right", -30.0)):
        lens = (
            bd.Pos(cx, -63.0, 1566.0)
            * bd.Rot(90, 0, 0)
            * bd.Cylinder(11.0, 12.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
        )
        lens.label = f"head_camera_lens_{c_tag}"
        apply_electronics(lens)
        hd_parts.append(lens)

    # Glowing Cyan Status LED Bar below camera lenses (Y = -75..-71, Z = 1545..1549)
    led = bd.Pos(0.0, -73.0, 1547.0) * bd.Box(86.0, 4.0, 5.0)
    led.label = "head_status_led_bar"
    apply_led_strip(led)
    hd_parts.append(led)

    # Smoked Polycarbonate Visor Shield (Y = -81..-78, 2 mm air gap in front of lenses & LEDs!)
    with bd.BuildSketch() as sk_v:
        bd.RectangleRounded(102.0, 50.0, 7.0)
    visor = (
        bd.Location(bd.Plane(origin=(0.0, -78.0, 1563.0), x_dir=(1, 0, 0), z_dir=(0, -1, 0)))
        * bd.extrude(sk_v.sketch, amount=3.0)
    )
    visor.label = "head_visor_lens"
    apply_visor_glass(visor)
    hd_parts.append(visor)

    return {
        "neck_yoke": ny_parts,
        "head": hd_parts,
    }


def get_head_plasma_plates() -> list[tuple[str, str, int, bd.Part]]:
    """Return unique neck & head plasma-cut plates `(name, stock, qty, flat_solid)` for DXF nesting."""
    return [
        ("neck_yoke_base", "steel_3mm", 1, _neck_yoke_base()),
        ("neck_pitch_parent_cheek", "steel_3mm", 2, _neck_pitch_parent_cheek()),
        ("head_inner_cheek", "steel_3mm", 2, _head_inner_cheek()),
        ("head_side_rib", "steel_3mm", 2, _head_side_rib()),
        ("head_floor_plate", "steel_3mm", 1, _head_floor_plate()),
        ("head_crown_plate", "steel_3mm", 1, _head_crown_plate()),
        ("head_rear_plate", "steel_3mm", 1, _head_rear_plate()),
    ]


@model
def head_and_neck_preview():
    """Standalone 2-DOF Neck & Faceted Exo-Frame Head preview."""
    children = [bd.Compound(children=p, label=k) for k, p in build_head_links().items()]
    return bd.Compound(children=children, label="head_and_neck")


if __name__ == "__main__":
    head_and_neck_preview()
