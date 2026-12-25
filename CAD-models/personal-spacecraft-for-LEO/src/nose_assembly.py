"""Vesper-1 Panoramic Nose Cupola, Docking/Sensor Ring & Hinged Aerodynamic Nose Cone."""

import build123d as bd
from bd_materials import glass, metals, plastics
from cad import model

from lib.spec import (
    COL_CARBON,
    COL_DARK_TPS,
    COL_GLASS,
    COL_GOLD_MLI,
    COL_TITANIUM,
    COL_WHITE_TPS,
    CUPOLA_APEX_Z,
    CUPOLA_CLEAR_R,
    NOSE_SPLIT_Z,
    NOSE_TIP_Z,
    SHOULDER_R,
    SHOULDER_Z,
)

# Hinge pin sits cleanly above & outside the shoulder ring so nose cone clears everything
NOSE_HINGE_Y = SHOULDER_R + 18.0
NOSE_HINGE_Z = NOSE_SPLIT_Z + 14.0


def build_nose_cupola():
    """Fixed upper panoramic borosilicate observation dome & titanium docking/sensor ring."""
    z0 = SHOULDER_Z + 1.0  # 2251 mm: 1 mm clear above aeroshell top face!
    r_in = CUPOLA_CLEAR_R
    r_dock_out = 608.0     # Clean 24+ mm radial clearance inside closed nose cone wall

    # Machined titanium docking / soft-capture collar surrounding the cupola
    with bd.BuildSketch() as sk_ring:
        with bd.BuildLine():
            bd.Polyline(
                (r_in, z0),
                (r_dock_out, z0),
                (r_dock_out, z0 + 24.0),
                (r_in + 62.0, z0 + 40.0),
                (r_in, z0 + 40.0),
                close=True,
            )
        bd.make_face()
    dock_ring = bd.revolve(bd.Plane.XZ * sk_ring.face(), bd.Axis.Z, 360.0)

    # 4x soft-capture alignment petals & docking latches around the collar
    petals = []
    for ang in (45.0, 135.0, 225.0, 315.0):
        petal = (
            bd.Rot(0, 0, ang)
            * bd.Pos(540.0, 0, z0 + 42.0)
            * bd.Rot(0, -14.0, 0)
            * bd.Box(34.0, 100.0, 36.0)
        )
        petals.append(petal)
    dock_ring = dock_ring + petals
    dock_ring.label = "cupola_docking_ring"
    dock_ring.material = metals.titanium()
    dock_ring.material.pbr = dock_ring.material.pbr.override(roughness=0.32)
    dock_ring.color = COL_TITANIUM

    # Rendezvous LiDAR + dual star-tracker optics pods seated cleanly ON TOP of ring deck
    sensors = []
    for name, ang in (("star_tracker_port", 180.0), ("star_tracker_stbd", 0.0), ("rendezvous_lidar", 270.0)):
        housing = (
            bd.Rot(0, 0, ang)
            * bd.Pos(542.0, 0, z0 + 68.0)
            * bd.Box(58.0, 66.0, 50.0)
        )
        lens = (
            bd.Rot(0, 0, ang)
            * bd.Pos(542.0, 0, z0 + 98.0)
            * bd.Cylinder(20.0, 14.0)
        )
        s = (housing + lens) - dock_ring
        s.label = name
        s.material = plastics.cfrp()
        s.material.pbr = s.material.pbr.override(roughness=0.4)
        s.color = COL_CARBON
        sensors.append(s)

    # Panoramic Borosilicate Glass Cupola Dome (3 mm radial clearance inside titanium ring)
    r_dome = r_in - 3.0
    z_base = z0 + 26.0
    z_apex = CUPOLA_APEX_Z
    h_dome = z_apex - z_base
    t_glass = 20.0
    r_m = r_dome * 0.68
    z_m = z_base + h_dome * 0.72
    r_in_d = r_dome - t_glass
    r_in_m = r_in_d * 0.68
    z_in_m = z_base + (h_dome - t_glass) * 0.72

    with bd.BuildSketch() as sk_dome:
        with bd.BuildLine():
            bd.ThreePointArc((0.0, z_apex), (r_m, z_m), (r_dome, z_base))
            bd.Line((r_dome, z_base), (r_in_d, z_base))
            bd.ThreePointArc(
                (r_in_d, z_base),
                (r_in_m, z_in_m),
                (0.0, z_apex - t_glass),
            )
            bd.Line((0.0, z_apex - t_glass), (0.0, z_apex))
        bd.make_face()
    cupola_glass = bd.revolve(bd.Plane.XZ * sk_dome.face(), bd.Axis.Z, 360.0)
    cupola_glass.label = "panoramic_cupola_dome"
    cupola_glass.material = glass.borosilicate()
    cupola_glass.material.pbr = cupola_glass.material.pbr.override(
        transmission=1.0, roughness=0.04, ior=1.47
    )
    cupola_glass.color = COL_GLASS

    # Fixed hinge clevis base: twin outboard ear towers at X = +-56 (open center channel for arm & shroud!)
    ears = []
    for x_sign in (-1.0, 1.0):
        foot = (
            bd.Pos(x_sign * 56.0, SHOULDER_R + 18.0, z0 + 6.0)
            * bd.Box(24.0, 26.0, 12.0)
        )
        ear = (
            bd.Pos(x_sign * 56.0, NOSE_HINGE_Y, NOSE_HINGE_Z)
            * bd.Box(22.0, 26.0, 34.0)
        )
        ears.append(foot + ear)
    pin_bore = (
        bd.Pos(0, NOSE_HINGE_Y, NOSE_HINGE_Z)
        * bd.Rot(0, 90, 0)
        * bd.Cylinder(9.5, 180.0)
    )
    hinge_mount = (ears[0] + ears[1]) - pin_bore
    hinge_mount.label = "nose_hinge_base"
    hinge_mount.material = metals.titanium()
    hinge_mount.material.pbr = hinge_mount.material.pbr.override(roughness=0.35)
    hinge_mount.color = COL_TITANIUM

    return bd.Compound(
        children=[dock_ring, cupola_glass, hinge_mount, *sensors],
        label="nose_cupola_assembly",
    )


def build_nose_cone():
    """Hinged aerodynamic ogive nose cone with dark RCC thermal tip and hinge arm."""
    z0 = NOSE_SPLIT_Z
    z_tip = NOSE_TIP_Z
    r0 = SHOULDER_R - 1.0  # 660.3 mm flush with capsule shoulder
    z_cap_split = 2715.0
    wall = 28.0

    outer_pts = [
        (r0, z0),
        (595.0, 2445.0),
        (468.0, 2635.0),
        (338.0, z_cap_split),
        (195.0, 2810.0),
        (0.0, z_tip),
    ]
    inner_pts = [
        (r0 - wall, z0),
        (595.0 - wall, 2445.0),
        (468.0 - wall, 2635.0),
        (338.0 - wall, z_cap_split - 8.0),
        (195.0 - wall, 2810.0 - wall * 0.8),
        (0.0, z_tip - wall),
    ]

    with bd.BuildSketch() as sk_full:
        with bd.BuildLine():
            bd.Spline(outer_pts)
            bd.Line((0.0, z_tip), (0.0, z_tip - wall))
            bd.Spline(list(reversed(inner_pts)))
            bd.Line((r0 - wall, z0), (r0, z0))
        bd.make_face()
    full_cone = bd.revolve(bd.Plane.XZ * sk_full.face(), bd.Axis.Z, 360.0)

    split_box_upper = bd.Pos(0, 0, z_cap_split + 200.0) * bd.Box(1600.0, 1600.0, 400.0)
    split_box_lower = bd.Pos(0, 0, z_cap_split - 300.0) * bd.Box(1600.0, 1600.0, 600.0)

    lower_shroud = full_cone & split_box_lower
    lower_shroud.label = "nose_cone_tps_shroud"
    lower_shroud.material = plastics.peek()
    lower_shroud.material.pbr = lower_shroud.material.pbr.override(roughness=0.5)
    lower_shroud.color = COL_WHITE_TPS

    rcc_tip = full_cone & split_box_upper
    rcc_tip.label = "nose_cone_rcc_tip"
    rcc_tip.material = plastics.phenolic()
    rcc_tip.material.pbr = rcc_tip.material.pbr.override(roughness=0.78, metalness=0.06)
    rcc_tip.color = COL_DARK_TPS

    # Conical gold MLI thermal blanket liner tucked cleanly 2 mm INSIDE the nose cone wall
    r_m0 = r0 - wall - 2.0
    r_m1 = 616.0 - 2.0
    with bd.BuildSketch() as sk_mli:
        with bd.BuildLine():
            bd.Polyline(
                (r_m0 - 8.0, z0 + 4.0),
                (r_m0, z0 + 4.0),
                (r_m1, z0 + 52.0),
                (r_m1 - 8.0, z0 + 52.0),
                close=True,
            )
        bd.make_face()
    mli_ring = bd.revolve(bd.Plane.XZ * sk_mli.face(), bd.Axis.Z, 360.0) - lower_shroud
    mli_ring.label = "nose_cone_mli_liner"
    mli_ring.material = metals.gold()
    mli_ring.material.pbr = mli_ring.material.pbr.override(roughness=0.35, metalness=0.92)
    mli_ring.color = COL_GOLD_MLI

    # Movable titanium hinge arm strictly OUTSIDE shroud (Y >= r0) & inside ear gap (X = +-38)
    arm = (
        bd.Pos(0, SHOULDER_R + 7.0, NOSE_HINGE_Z)
        * bd.Box(74.0, 26.0, 28.0)
    )
    # Hinge pin fits inside the 9.5 mm bore with 1 mm radial running clearance (R = 8.5 mm)
    pin = (
        bd.Pos(0, NOSE_HINGE_Y, NOSE_HINGE_Z)
        * bd.Rot(0, 90, 0)
        * bd.Cylinder(8.5, 146.0)
    )
    hinge_arm = (arm + pin) - lower_shroud
    hinge_arm.label = "nose_cone_hinge_arm"
    hinge_arm.material = metals.titanium()
    hinge_arm.material.pbr = hinge_arm.material.pbr.override(roughness=0.32)
    hinge_arm.color = COL_TITANIUM

    return bd.Compound(
        children=[lower_shroud, rcc_tip, mli_ring, hinge_arm],
        label="nose_cone",
    )


@model
def nose_cupola():
    return build_nose_cupola()


@model
def nose_cone():
    return build_nose_cone()


if __name__ == "__main__":
    nose_cupola()
    nose_cone()
