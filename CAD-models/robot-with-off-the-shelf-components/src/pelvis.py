"""Pelvis structural assembly for Forge-H1.

Combines:
  - Off-the-shelf 4040 T-slot central core beam + front/rear 2040 T-slot structural rails
  - CNC plasma-cut 3 mm A36 steel top/bottom octagonal chassis plates, end bulkheads, and skirts
  - Dual internal hip_yaw QDD-76 actuators (X = ±115 mm) and top-mounted waist_yaw QDD-76 actuator
"""

from __future__ import annotations

import math

import build123d as bd
from cad import model

from lib.actuators import build_qdd_stator
from lib.extrusions import extrusion_2040, extrusion_4040
from lib.materials import apply_plasma_steel
from lib.specs import (
    EXT_4040,
    HOLE_M6,
    HOLE_M8,
    PELVIS_HALF_D,
    PELVIS_HALF_W,
    QDD_76,
    T_STEEL,
    X_HIP,
    Z_PELVIS_BOT,
    Z_PELVIS_CORE_Z0,
    Z_PELVIS_CORE_Z1,
    Z_PELVIS_TOP,
)


def _pelvis_deck_plate(is_bottom: bool, label: str) -> bd.Part:
    """3 mm plasma-cut steel octagonal deck plate (Z = 0 .. T_STEEL in local frame)."""
    hw = PELVIS_HALF_W
    hd = PELVIS_HALF_D
    ch = 26.0
    pts = [
        (-hw + ch, -hd),
        (hw - ch, -hd),
        (hw, -hd + ch),
        (hw, hd - ch),
        (hw - ch, hd),
        (-hw + ch, hd),
        (-hw, hd - ch),
        (-hw, -hd + ch),
    ]
    with bd.BuildSketch() as sk:
        bd.Polygon(*pts, align=None)
        bd.fillet(sk.vertices(), 6.0)

        # Front & rear 2040 T-slot M6 bolt lines (Y = ±56 mm)
        rail_holes = [(x, y) for x in (-125.0, -55.0, 0.0, 55.0, 125.0) for y in (-56.0, 56.0)]
        with bd.Locations(*rail_holes):
            bd.Circle(HOLE_M6 / 2.0, mode=bd.Mode.SUBTRACT)

        # Central 4040 T-slot M8 bolt holes
        core_holes = [(-50.0, 0.0), (50.0, 0.0)]
        with bd.Locations(*core_holes):
            bd.Circle(HOLE_M8 / 2.0, mode=bd.Mode.SUBTRACT)

        # Hip yaw bores & stator mounting bolt circles at X = ±X_HIP
        for sx in (-X_HIP, X_HIP):
            if is_bottom:
                with bd.Locations((sx, 0.0)):
                    bd.Circle(QDD_76["bore_od"] / 2.0, mode=bd.Mode.SUBTRACT)
                ring_pts = [
                    (sx + 33.0 * math.cos(2.0 * math.pi * i / 6), 33.0 * math.sin(2.0 * math.pi * i / 6))
                    for i in range(6)
                ]
                with bd.Locations(*ring_pts):
                    bd.Circle(HOLE_M6 / 2.0, mode=bd.Mode.SUBTRACT)
            else:
                # Top inspection / cable access port above each hip_yaw actuator
                with bd.Locations((sx, 0.0)):
                    bd.Circle(20.0, mode=bd.Mode.SUBTRACT)

        # Waist yaw bolt circle on top plate / cable access hole on bottom plate
        with bd.Locations((0.0, 0.0)):
            bd.Circle(14.0, mode=bd.Mode.SUBTRACT)
        if not is_bottom:
            w_pts = [
                (33.0 * math.cos(2.0 * math.pi * i / 6), 33.0 * math.sin(2.0 * math.pi * i / 6))
                for i in range(6)
            ]
            with bd.Locations(*w_pts):
                bd.Circle(HOLE_M6 / 2.0, mode=bd.Mode.SUBTRACT)

        # Plasma truss lightening windows between core and hip bays
        for sx in (-62.0, 62.0):
            for sy in (-32.0, 32.0):
                with bd.Locations((sx, sy)):
                    bd.RectangleRounded(32.0, 14.0, 4.0, mode=bd.Mode.SUBTRACT)

    solid = bd.extrude(sk.sketch, amount=T_STEEL)
    solid.label = label
    return apply_plasma_steel(solid)


def _pelvis_end_plate(label: str) -> bd.Part:
    """3 mm plasma-cut steel lateral end bulkhead capping front/rear 2040 rails (YZ profile)."""
    w = 132.0  # Y = -66 .. +66
    h = EXT_4040
    with bd.BuildSketch() as sk:
        bd.RectangleRounded(w, h, 3.0)
        # M6 end-tap holes into 2040 rails (Y = ±56, Z = ±10)
        with bd.Locations((-56.0, -10.0), (-56.0, 10.0), (56.0, -10.0), (56.0, 10.0)):
            bd.Circle(HOLE_M6 / 2.0, mode=bd.Mode.SUBTRACT)
        # Central wire/vent cutout
        bd.RectangleRounded(64.0, 18.0, 5.0, mode=bd.Mode.SUBTRACT)
    solid = bd.extrude(sk.sketch, amount=T_STEEL)
    solid.label = label
    return apply_plasma_steel(solid)


def _pelvis_skirt_plate(label: str) -> bd.Part:
    """3 mm plasma-cut steel front/rear pelvic skirt armor plate bolted to 2040 outer T-slots."""
    w = 276.0
    h = EXT_4040
    with bd.BuildSketch() as sk:
        bd.RectangleRounded(w, h, 4.0)
        # M6 bolts into 2040 outer T-slots
        for x in (-115.0, -45.0, 45.0, 115.0):
            with bd.Locations((x, -10.0), (x, 10.0)):
                bd.Circle(HOLE_M6 / 2.0, mode=bd.Mode.SUBTRACT)
        # Stylized plasma-cut ventilation slots
        for x in (-80.0, 0.0, 80.0):
            with bd.Locations((x, 0.0)):
                bd.RectangleRounded(42.0, 14.0, 4.0, mode=bd.Mode.SUBTRACT)
    solid = bd.extrude(sk.sketch, amount=T_STEEL)
    solid.label = label
    return apply_plasma_steel(solid)


def build_pelvis_parts() -> list[bd.Part]:
    """Return all placed parts belonging to the pelvis link in world coordinates."""
    z_mid = (Z_PELVIS_CORE_Z0 + Z_PELVIS_CORE_Z1) / 2.0

    # 1. Central 4040 T-slot core block (X = -70 .. +70)
    core_4040 = (
        bd.Pos(-70.0, 0.0, z_mid)
        * bd.Rot(0, 90, 0)
        * extrusion_4040(140.0, label="pelvis_core_4040")
    )

    # 2. Front & Rear 2040 T-slot rails (X = -155 .. +155, Y = ±56, Z = 921..961)
    # extrusion_2040 has X=20, Y=40, along +Z -> Rot(0, 90, 0) maps local Z->+X, local X->-Z, local Y->+Y
    # We want 20 mm along Y and 40 mm along Z!
    # Start with local X=20, Y=40, Z=310 -> Rot(0, 0, 90) gives X=40, Y=20 -> Rot(0, 90, 0) gives X=310, Y=20, Z=40!
    rail_proto = bd.Rot(0, 90, 0) * bd.Rot(0, 0, 90) * extrusion_2040(310.0, label="pelvis_rail_2040")
    front_rail = bd.Pos(-155.0, -56.0, z_mid) * rail_proto
    front_rail.label = "pelvis_front_rail_2040"
    rear_rail = bd.Pos(-155.0, 56.0, z_mid) * rail_proto
    rear_rail.label = "pelvis_rear_rail_2040"

    # 3. Plasma-cut 3 mm steel Top & Bottom deck plates
    bot_plate = bd.Pos(0, 0, Z_PELVIS_BOT) * _pelvis_deck_plate(True, "pelvis_bottom_plate")
    top_plate = bd.Pos(0, 0, Z_PELVIS_CORE_Z1) * _pelvis_deck_plate(False, "pelvis_top_plate")

    # 4. Left & Right end bulkhead plates (X = +155..+158 and X = -158..-155)
    # Explicit basis: local X -> +Y, local Y -> +Z, local Z -> +X
    end_proto = _pelvis_end_plate("pelvis_end_plate")
    end_left = bd.Location(bd.Plane(origin=(155.0, 0.0, z_mid), x_dir=(0, 1, 0), z_dir=(1, 0, 0))) * end_proto
    end_left.label = "pelvis_end_plate_left"
    end_right = bd.Location(bd.Plane(origin=(-155.0 - T_STEEL, 0.0, z_mid), x_dir=(0, 1, 0), z_dir=(1, 0, 0))) * end_proto
    end_right.label = "pelvis_end_plate_right"

    # 5. Front & Rear skirt plates (Y = -69..-66 and Y = +66..+69)
    skirt_proto = _pelvis_skirt_plate("pelvis_skirt_plate")
    # Rotate local XY so local X->X, local Y->Z, local Z->-Y: Rot(90, 0, 0) maps (x,y,z)->(x,-z,y)
    # Thickness runs from y=-T_STEEL..0 -> place at Y = -66 for front (-69..-66) and Y = +69 for rear (+66..+69)
    skirt_rot = bd.Rot(90, 0, 0) * skirt_proto
    skirt_front = bd.Pos(0.0, -66.0, z_mid) * skirt_rot
    skirt_front.label = "pelvis_skirt_front"
    skirt_rear = bd.Pos(0.0, 66.0 + T_STEEL, z_mid) * skirt_rot
    skirt_rear.label = "pelvis_skirt_rear"

    parts: list[bd.Part] = [
        core_4040,
        front_rail,
        rear_rail,
        bot_plate,
        top_plate,
        end_left,
        end_right,
        skirt_front,
        skirt_rear,
    ]

    # 6. Waist yaw QDD-76 stator mounted flush on pelvis top plate (Z = 964 .. 994)
    z_waist_c = Z_PELVIS_TOP + QDD_76["stator_len"] / 2.0
    for p in build_qdd_stator(QDD_76, label="waist_yaw_actuator"):
        parts.append(bd.Pos(0.0, 0.0, z_waist_c) * p)

    # 7. Left & Right hip_yaw QDD-76 stators mounted inside pelvis on bottom plate (Z = 921 .. 951)
    z_hy_c = Z_PELVIS_CORE_Z0 + QDD_76["stator_len"] / 2.0
    for tag, sx in (("l", X_HIP), ("r", -X_HIP)):
        for p in build_qdd_stator(QDD_76, label=f"{tag}_hip_yaw_actuator"):
            parts.append(bd.Pos(sx, 0.0, z_hy_c) * p)

    return parts


def get_pelvis_plasma_plates() -> list[tuple[str, str, int, bd.Part]]:
    """Return unique plasma-cut plate templates `(name, stock, qty, flat_solid)` for DXF nesting."""
    return [
        ("pelvis_bottom_plate", "steel_3mm", 1, _pelvis_deck_plate(True, "pelvis_bottom_plate")),
        ("pelvis_top_plate", "steel_3mm", 1, _pelvis_deck_plate(False, "pelvis_top_plate")),
        ("pelvis_end_plate", "steel_3mm", 2, _pelvis_end_plate("pelvis_end_plate")),
        ("pelvis_skirt_plate", "steel_3mm", 2, _pelvis_skirt_plate("pelvis_skirt_plate")),
    ]


@model
def pelvis_assembly():
    """Standalone Pelvis structural assembly."""
    return bd.Compound(children=build_pelvis_parts(), label="pelvis")


if __name__ == "__main__":
    pelvis_assembly()
