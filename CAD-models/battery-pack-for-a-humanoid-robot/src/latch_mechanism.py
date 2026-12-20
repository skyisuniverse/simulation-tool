"""Top quick-release articulated carry/release bail handle and dual retractable stainless locking pawls.

Kinematics (connected in root assembly):
- `release_handle` pivots 0..90 deg about X-axis at (Y=+20.0, Z=367.0), dir=(-1, 0, 0):
  - 0 deg (locked): flush recessed inside top crown pocket (Z <= 372 mm)
  - 90 deg (unlocked/carry): stands straight up (+Z) at Z = 409 mm with full gloved 4-finger clearance
- `locking_pawl_left` & `locking_pawl_right` retract 9.0 mm inward along +/-X when handle lifts 0->90 deg:
  - Locked (0 mm): tips protrude 8.0 mm beyond +/-118 mm frame walls to +/-126.0 mm into torso strike pockets
  - Unlocked (9.0 mm): tips retract flush inside +/-118 mm frame walls to +/-117.0 mm
"""

import build123d as bd
from bd_materials import metals, plastics
from cad import model
from cad.build123d import materials

from lib.spec import (
    HANDLE_ARM_LEN,
    HANDLE_ARM_X,
    HANDLE_PIVOT_Y,
    HANDLE_PIVOT_Z,
    PAWL_H_Z,
    PAWL_LEN,
    PAWL_LOCKED_OUTER_X,
    PAWL_W_Y,
    PAWL_Y,
    PAWL_Z,
)


@model
def release_handle():
    """Ergonomic CNC-machined anodized bail handle with HV-orange tactile grip insert (built in locked 0 deg pose)."""
    py = HANDLE_PIVOT_Y   # +20.0
    pz = HANDLE_PIVOT_Z   # +367.0
    gy = py - HANDLE_ARM_LEN  # -22.0 (grip bar center when locked)

    # 1. Twin side pivot arms at X = +/-59.0 (10 mm wide each, rounded pivot hub R=6.5, bar H=10.0)
    arm_parts = []
    for sx in (-1.0, 1.0):
        ax = sx * HANDLE_ARM_X
        hub = (
            bd.Pos(ax, py, pz)
            * bd.Rot(0, 90, 0)
            * bd.Cylinder(6.5, 10.0)
        )
        # Straight arm link from pivot (Y=+20) to grip bar (Y=-22)
        bar = bd.Pos(ax, (py + gy) / 2.0, pz) * bd.Box(10.0, HANDLE_ARM_LEN, 10.0)
        arm_parts.append(hub + bar)

    # 2. Crossbar grip (X in [-64, +64], Y in [-28, -16], Z in [362, 372]) with rounded YZ profile
    grip_yz = bd.Pos(0, gy, pz) * (bd.Plane.YZ * bd.RectangleRounded(12.0, 10.0, 3.5))
    grip = bd.extrude(bd.Pos(-64.0, 0, 0) * grip_yz, amount=128.0, dir=(1, 0, 0))

    # Fuse arms and grip, then cut pivot axle bores (D=6.4 mm) and center tactile inlay slot
    handle_body = arm_parts[0] + arm_parts[1] + grip
    axle_bore = (
        bd.Pos(0, py, pz)
        * bd.Rot(0, 90, 0)
        * bd.Cylinder(3.2, 140.0)
    )
    # Recessed grip insert pocket on top (+Z) face of crossbar (visible when locked & faces user when lifted)
    inlay_slot = bd.Pos(0, gy, pz + 4.2) * bd.Box(88.0, 5.4, 2.0)
    handle_body = handle_body - [axle_bore, inlay_slot]
    handle_body.label = "handle_bail_body"
    handle_body.material = materials.anodized("#8A94A6")

    # 3. High-visibility HV-orange TPU tactile pull-grip insert seated inside the top grip bar recess
    inlay = bd.Pos(0, gy, pz + 4.3) * bd.Box(87.4, 5.0, 1.6)
    inlay.label = "handle_grip_inlay"
    inlay.material = plastics.tpu()
    inlay.color = "#E85D04"

    return bd.Compound(children=[handle_body, inlay], label="release_handle")


@model
def handle_pivot_axle():
    """Coaxial 6 mm stainless steel pivot axle journaled in the chassis crown shoulders."""
    axle = (
        bd.Pos(0, HANDLE_PIVOT_Y, HANDLE_PIVOT_Z)
        * bd.Rot(0, 90, 0)
        * bd.Cylinder(3.0, 164.0)
    )
    axle.label = "handle_pivot_axle"
    axle.material = metals.stainless()
    return axle


def _build_single_pawl(side: float):
    """Build one stainless locking pawl (side = -1 left, +1 right) in its locked (+8 mm extended) pose.

    Includes a 45-degree slam-latch lead-in chamfer on the front (-Y) insertion face of the strike tip.
    """
    x_outer = PAWL_LOCKED_OUTER_X          # 126.0
    x_inner = x_outer - PAWL_LEN           # 82.0
    hy = PAWL_W_Y / 2.0                    # 6.1
    cham_x = 7.0                           # 45 deg slam-latch bevel over the 8 mm protruding nose
    cham_y = 6.5

    # Build 2D XY profile on +X side (then mirror for -X side)
    if side > 0:
        pts = [
            (x_inner, -hy),
            (x_outer - cham_x, -hy),
            (x_outer, -hy + cham_y),
            (x_outer, hy),
            (x_inner, hy),
        ]
    else:
        pts = [
            (-x_inner, hy),
            (-x_outer, hy),
            (-x_outer, -hy + cham_y),
            (-(x_outer - cham_x), -hy),
            (-x_inner, -hy),
        ]

    prof = bd.Face(bd.Wire.make_polygon(pts, close=True))
    pawl = bd.extrude(
        bd.Pos(0, PAWL_Y, PAWL_Z - PAWL_H_Z / 2.0) * prof,
        amount=PAWL_H_Z,
        dir=(0, 0, 1),
    )
    pawl.label = "locking_pawl_right" if side > 0 else "locking_pawl_left"
    pawl.material = metals.stainless()
    return pawl


@model
def locking_pawl_left():
    """Left (-X) retractable stainless steel side locking pawl."""
    return _build_single_pawl(side=-1.0)


@model
def locking_pawl_right():
    """Right (+X) retractable stainless steel side locking pawl."""
    return _build_single_pawl(side=1.0)


if __name__ == "__main__":
    release_handle()
    handle_pivot_axle()
    locking_pawl_left()
    locking_pawl_right()
