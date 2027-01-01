"""Articulated Compliant Vacuum-Anchor Perching Outrigger Legs.

Four telescoping carbon/titanium outriggers extend forward from the drone's front
bulkhead around the central work bay, terminating in gimballed soft-silicone
vacuum suction pads (Ø144 mm) sized to seat gently onto intact Starship hex tiles
adjacent to the target service tile.

Each leg has two rigid sub-groups:
- Fixed outer carbon barrel + bulkhead clevis mount + pneumatic lock collar.
- Telescoping inner titanium piston rod + compliant wrist bellows + wide silicone
  vacuum cup oriented perpendicular to Starship's curved R=4500 mm hull.
"""

from __future__ import annotations

import math

import build123d as bd
from cad import model

from lib.specs import (
    PERCH_PAD_R,
    PERCH_STROKE,
    STARSHIP_RADIUS,
    mat_alu_dark,
    mat_alu_machined,
    mat_carbon,
    mat_pneumatic_blue,
    mat_safety_orange,
    mat_silicone_pad,
    mat_titanium,
    perch_leg_endpoints,
)


def _align_z_to_dir(origin: tuple[float, float, float], direction: tuple[float, float, float]) -> bd.Location:
    """Create a world Location at `origin` whose local +Z axis points along `direction`."""
    z_ax = bd.Vector(*direction).normalized()
    ref = bd.Vector(0, 0, 1) if abs(z_ax.Z) < 0.92 else bd.Vector(1, 0, 0)
    x_ax = ref.cross(z_ax).normalized()
    y_ax = z_ax.cross(x_ax).normalized()
    pln = bd.Plane(origin=bd.Vector(*origin), x_dir=x_ax, z_dir=z_ax)
    return pln.location


def make_perch_leg_pair(
    name: str,
    mount_pt: tuple[float, float, float],
    pad_wall_pt: tuple[float, float, float],
) -> tuple[bd.Compound, bd.Compound, tuple[float, float, float]]:
    """Build one telescoping perching leg in world coordinates (as-built: fully extended
    so the suction cup face lands right on Starship's curved hull at `pad_wall_pt`).

    Returns (outer_fixed_compound, inner_slider_compound, unit_axis_tuple).
    """
    p0 = bd.Vector(*mount_pt)
    p1 = bd.Vector(*pad_wall_pt)
    delta = p1 - p0
    total_len = delta.length  # ~587..591 mm
    u = delta.normalized()
    u_tuple = (u.X, u.Y, u.Z)

    leg_loc = _align_z_to_dir(mount_pt, u_tuple)

    # ------------------------------------------------------------------
    # 1. Fixed Outer Barrel Assembly (anchored flush on front chassis bulkhead at Y=205.2)
    # ------------------------------------------------------------------
    # Mitered bulkhead flange boss cut flat at Y <= 205.2 so it bolts flush against front_bulkhead!
    flange = bd.Pos(0, 0, -14.0) * bd.Cylinder(24.0, 40.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    flange_ear = bd.Pos(0, 0, 10.0) * bd.Box(42.0, 42.0, 16.0)
    mount_raw = leg_loc * (flange + flange_ear)
    back_trim = bd.Pos(mount_pt[0], 205.2, mount_pt[2]) * bd.Box(
        140.0, 140.0, 140.0, align=(bd.Align.CENTER, bd.Align.MAX, bd.Align.CENTER)
    )
    mount_boss = mount_raw - back_trim
    mount_boss.material = mat_alu_machined()
    mount_boss.color = "#a5aeb8"
    mount_boss.label = f"{name}_mount"

    # Outer hollow carbon telescoping sleeve (s in [26.2, 300.0 mm], OD 34, ID 26)
    outer_len = 273.8
    outer_tube = leg_loc * bd.Pos(0, 0, 26.2) * (
        bd.Cylinder(17.0, outer_len, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
        - bd.Cylinder(13.0, outer_len + 2.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    )
    outer_tube.material = mat_carbon()
    outer_tube.color = "#242830"
    outer_tube.label = f"{name}_outer_tube"

    # Pneumatic locking & wiper collar at outer tube nose (s in [300.2, 326.0 mm])
    collar = leg_loc * bd.Pos(0, 0, 300.2) * (
        bd.Cylinder(21.5, 25.8, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
        - bd.Cylinder(13.0, 28.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    )
    collar.material = mat_pneumatic_blue()
    collar.color = "#1e6bb8"
    collar.label = f"{name}_lock_collar"

    outer_asm = bd.Compound(
        children=[mount_boss, outer_tube, collar],
        label=f"{name}_outer",
    )

    # ------------------------------------------------------------------
    # 2. Telescoping Inner Piston Rod & Compliant Vacuum Suction Pad
    # ------------------------------------------------------------------
    # Inner titanium rod starts at s = 205 mm (at -175 mm retract -> s = 30 mm, clear of flange at 26!)
    # and extends to s = total_len - 76.0 mm (wrist ball center at total_len - 66.0)
    rod_start = 205.0
    rod_end = total_len - 76.0
    rod_len = rod_end - rod_start
    inner_rod = leg_loc * bd.Pos(0, 0, rod_start) * bd.Cylinder(
        12.4, rod_len, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    inner_rod.material = mat_titanium()
    inner_rod.color = "#868f9a"
    inner_rod.label = f"{name}_inner_rod"

    # Spherical compliance gimbal knuckle at rod tip (centered at s = rod_end + 10)
    wrist_pt = p0 + u * (rod_end + 10.0)
    wrist_ball = bd.Pos(wrist_pt.X, wrist_pt.Y, wrist_pt.Z) * bd.Sphere(16.0)
    wrist_ball = wrist_ball - (
        leg_loc * bd.Pos(0, 0, rod_start - 1.0) * bd.Cylinder(
            12.6, rod_len + 1.2, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
        )
    )
    wrist_ball.material = mat_alu_dark()
    wrist_ball.color = "#2f3640"
    wrist_ball.label = f"{name}_gimbal_joint"

    # Orient vacuum suction pad perpendicular to Starship's curved cylindrical hull at pad_wall_pt!
    # Hull cylinder center is at (0, HULL_WALL_Y + STARSHIP_RADIUS, Z); inward normal from pad
    # into Starship's center points (-x_pad / R, +sqrt(1 - (x_pad/R)^2), 0).
    sin_a = -pad_wall_pt[0] / STARSHIP_RADIUS
    cos_a = math.sqrt(max(0.0, 1.0 - sin_a**2))
    hull_dir = (sin_a, cos_a, 0.0)  # points from drone squarely INTO Starship tile face
    # Place pad frame at `pad_wall_pt` with local +Z pointing INTO hull (so cup extends backward in -Z)
    pad_loc = _align_z_to_dir(pad_wall_pt, hull_dir)

    # Rigid anodized aluminum vacuum backing plate (local z in [-34, -22])
    back_plate = pad_loc * bd.Pos(0, 0, -34.0) * bd.Cylinder(
        PERCH_PAD_R * 0.78, 12.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    # Optical wall-proximity sensor accent ring around backing plate
    sensor_ring = pad_loc * bd.Pos(0, 0, -30.0) * (
        bd.Cylinder(PERCH_PAD_R * 0.84, 5.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
        - bd.Cylinder(PERCH_PAD_R * 0.78 + 0.2, 6.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    )
    back_plate.material = mat_alu_machined()
    back_plate.color = "#a8b2bd"
    back_plate.label = f"{name}_pad_plate"

    sensor_ring.material = mat_safety_orange()
    sensor_ring.color = "#e05a1e"
    sensor_ring.label = f"{name}_prox_ring"

    # Compliant dual-lip soft silicone vacuum cup (local z in [-21.8, 0.0], touching hull at z=0!)
    r_top = PERCH_PAD_R * 0.72
    r_rim = PERCH_PAD_R
    cup_pts = [
        (r_top - 10.0, -21.8),
        (r_top, -21.8),
        (r_rim, -4.0),
        (r_rim, 0.0),
        (r_rim - 9.0, 0.0),
        (r_rim - 13.0, -7.0),
        (r_top - 10.0, -15.0),
    ]
    cup_face = bd.make_face(bd.Polyline(*cup_pts, close=True))
    cup_xz = bd.Rot(90, 0, 0) * cup_face
    suction_cup = pad_loc * bd.revolve(cup_xz, axis=bd.Axis.Z, revolution_arc=360.0)
    assert suction_cup.volume > 0, f"Suction cup inverted for {name}"
    suction_cup.material = mat_silicone_pad()
    suction_cup.color = "#262b33"
    suction_cup.label = f"{name}_vacuum_cup"

    # Short neck link bridging gimbal sphere to vacuum backing plate cleanly without overlapping either
    p_back_center = (pad_loc * bd.Pos(0, 0, -34.0)).position
    neck_vec = p_back_center - wrist_pt
    neck_dir = neck_vec.normalized()
    neck_start = wrist_pt + neck_dir * 15.8
    neck_len = neck_vec.length - 15.0
    neck_loc = _align_z_to_dir(
        (neck_start.X, neck_start.Y, neck_start.Z),
        (neck_dir.X, neck_dir.Y, neck_dir.Z),
    )
    neck = neck_loc * bd.Cylinder(
        11.0, neck_len, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    # Trim both ends cleanly against gimbal sphere and pad backing plate (0.2 mm clearance)
    plate_keepout = pad_loc * bd.Pos(0, 0, -34.2) * bd.Cylinder(
        PERCH_PAD_R, 20.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    sphere_keepout = bd.Pos(wrist_pt.X, wrist_pt.Y, wrist_pt.Z) * bd.Sphere(16.15)
    neck = neck - [plate_keepout, sphere_keepout]
    neck.material = mat_titanium()
    neck.color = "#6e7680"
    neck.label = f"{name}_wrist_neck"
    slider_children = [inner_rod, wrist_ball, neck, back_plate, sensor_ring, suction_cup]

    slider_asm = bd.Compound(children=slider_children, label=f"{name}_slider")
    return outer_asm, slider_asm, u_tuple


@model
def perch_leg_unit():
    """Standalone upper-starboard compliant vacuum-anchor perching outrigger with LinearJoint."""
    name, p0, p1 = perch_leg_endpoints()[1]  # perch_top_stbd
    outer, slider, axis_dir = make_perch_leg_pair(name, p0, p1)
    slide = bd.LinearJoint(
        "perch_slide",
        outer,
        axis=bd.Axis(p0, axis_dir),
        linear_range=(-PERCH_STROKE, 0.0),
    )
    bd.RigidJoint("perch_slide", slider, bd.Location(p0))
    slide.connect_to(slider.joints["perch_slide"], position=0.0)
    return bd.Compound(children=[outer, slider], label="perch_leg_unit")


if __name__ == "__main__":
    perch_leg_unit()
