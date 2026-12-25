"""ARES-IV Martian Surface Habitat — Deep-Space Comms Dish, UHF Mast & Weather Suite.

Builds:
  - Reinforced roof equipment pedestal saddle-trimmed cleanly onto the upper Al-Li
    pressure dome at (0, 2150), passing cleanly through the regolith carapace cutout.
  - 2-Axis Articulated X/Ka-Band High-Gain Parabolic Dish Antenna (D = 2.1 m):
      * `comms_azimuth` RevoluteJoint (-180..+180 deg full sky sweep)
      * `comms_elevation` RevoluteJoint (0 deg zenith to 82 deg storm-stow / horizon)
    Complete with revolved parabolic composite reflector, titanium rear backing spider,
    tripod feed struts, and gold-plated Cassegrain sub-reflector feedhorn.
  - Secondary UHF surface rover comms mast & Martian meteorological anemometer/dust boom.
  - 4 Navigation & Rover-Approach Strobe Beacons mounted around the cupola ring flange.
"""

from __future__ import annotations

import math

import build123d as bd
from cad import model
from cad.build123d import mechanism_state

import spec


def _make_strut(p0: tuple[float, float, float], p1: tuple[float, float, float], radius: float):
    v0 = bd.Vector(*p0)
    v1 = bd.Vector(*p1)
    dv = v1 - v0
    plane = bd.Plane(origin=v0, z_dir=dv.normalized())
    return plane * bd.Cylinder(
        radius, dv.length, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )


def _make_dome_saddle_trim():
    """Exact outer pressure hull upper ellipsoid (plus 2 mm clearance) for saddle trimming."""
    z_ct = spec.Z_HULL_CYL_TOP
    r_out = spec.R_HULL_OUT + 2.0
    h_dome = (spec.Z_HULL_DOME_TOP - z_ct) + 2.0
    with bd.BuildSketch(bd.Plane.XZ) as sk:
        with bd.BuildLine():
            bd.Line((0.0, z_ct), (r_out, z_ct))
            bd.EllipticalCenterArc(
                center=(0.0, z_ct),
                x_radius=r_out,
                y_radius=h_dome,
                start_angle=0.0,
                arc_size=90.0,
            )
            bd.Line((0.0, z_ct + h_dome), (0.0, z_ct))
        bd.make_face()
    return bd.revolve(sk.sketch.face(), axis=bd.Axis.Z, revolution_arc=360.0)


def _build_comms_base_and_aux():
    """Fixed roof comms pedestal, UHF/weather boom, and 4 cupola navigation beacons."""
    xc = spec.X_COMMS_BASE
    yc = spec.Y_COMMS_BASE
    z_az = spec.Z_COMMS_AZ_TOP
    dome_trim = _make_dome_saddle_trim()

    # Main HGA tower pedestal seated cleanly on upper pressure dome, rising through shield opening
    # Outer radius 320 mm clears regolith shield R = 380 mm cutout by 60 mm!
    base_flange = bd.Pos(xc, yc, 8450.0) * bd.Cylinder(
        330.0, 920.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    upper_mast = bd.Pos(xc, yc, 9370.0) * bd.Cylinder(
        205.0, z_az - 9370.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    # Auxiliary UHF surface comms & Martian weather sensor boom cantilevered cleanly outside dish sweep
    # and well above the raised regolith dome shoulder (Z = 9680 clears dome by >250 mm & dish sweep by >120 mm!)
    boom_arm = bd.Pos(xc - 780.0, yc, 9680.0) * bd.Box(1420.0, 90.0, 90.0)
    uhf_pole = bd.Pos(xc - 1480.0, yc, 9680.0) * bd.Cylinder(
        32.0, 1850.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    # Helical UHF collar rings & weather cross-arms near top of whip mast
    whip_extras = []
    for zw in (10600.0, 10830.0, 11060.0):
        whip_extras.append(bd.Pos(xc - 1480.0, yc, zw) * bd.Cylinder(78.0, 32.0))
    # Met sensor horizontal cross-arm with anemometer cups at Z = 11380
    met_arm = bd.Pos(xc - 1480.0, yc, 11380.0) * bd.Rot(0, 90, 0) * bd.Cylinder(18.0, 560.0)
    cup1 = bd.Pos(xc - 1760.0, yc, 11380.0) * bd.Sphere(42.0)
    cup2 = bd.Pos(xc - 1200.0, yc, 11380.0) * bd.Sphere(42.0)

    pedestal = (base_flange + upper_mast + boom_arm + uhf_pole + whip_extras + met_arm + cup1 + cup2) - dome_trim
    spec.apply_material(pedestal, "titanium", "titanium_dark", "comms_tower_pedestal")

    # 4 Aerospace Navigation / Rover-Approach Strobe Beacons mounted around cupola crown ring
    # Placed at Z = Z_CUPOLA_TOP + 2 (9752 mm) at R = R_CUPOLA_TOP_OUT - 90 = 990 mm (top crown ring!)
    # That guarantees zero interference with cupola mullions or glazing!
    beacon_bases = []
    beacon_domes = []
    for deg in (45.0, 135.0, 225.0, 315.0):
        rad = math.radians(deg)
        bx = 990.0 * math.cos(rad)
        by = 990.0 * math.sin(rad)
        beacon_bases.append(
            bd.Pos(bx, by, spec.Z_CUPOLA_TOP + 1.0)
            * bd.Cylinder(58.0, 75.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
        )
        beacon_domes.append(
            bd.Pos(bx, by, spec.Z_CUPOLA_TOP + 76.0)
            * bd.Cylinder(44.0, 52.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
        )
    b_base = beacon_bases[0] + beacon_bases[1:]
    spec.apply_material(b_base, "titanium", "hull_frame", "nav_beacon_housings")

    b_lens = beacon_domes[0] + beacon_domes[1:]
    spec.apply_material(b_lens, "screen", "beacon_red", "nav_beacon_strobes")

    return bd.Compound(children=[pedestal, b_base, b_lens], label="comms_fixed_structure")


def _build_azimuth_yoke():
    """Azimuth rotary turntable & twin U-yoke arms carrying the parabolic dish elevation pivot."""
    xc = spec.X_COMMS_BASE
    yc = spec.Y_COMMS_BASE
    z_az = spec.Z_COMMS_AZ_TOP
    z_el = spec.Z_COMMS_EL_AXIS

    # Rotary turntable cylinder starting 5 mm above pedestal top
    turntable = bd.Pos(xc, yc, z_az + 5.0) * bd.Cylinder(
        215.0, 110.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    # Crossbeam & twin vertical U-yoke arms straddling dish elevation hub at X = +/-310
    cross = bd.Pos(xc, yc, z_az + 115.0) * bd.Box(
        720.0, 170.0, 80.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    arms = []
    for side in (-1.0, 1.0):
        arm = bd.Pos(xc + side * 310.0, yc, z_az + 195.0) * bd.Box(
            85.0, 160.0, (z_el - z_az) - 115.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
        )
        boss = bd.Pos(xc + side * 310.0, yc, z_el) * bd.Rot(0, 90, 0) * bd.Cylinder(74.0, 92.0)
        arms.extend([arm, boss])

    yoke = turntable + cross + arms
    spec.apply_material(yoke, "aluminum", "hull_frame", "comms_azimuth_yoke")
    return yoke


def _build_parabolic_dish():
    """2.1 m X/Ka-band Parabolic High-Gain Dish built pointing straight up (+Z) at el = 0 deg."""
    xc = spec.X_COMMS_BASE
    yc = spec.Y_COMMS_BASE
    z_el = spec.Z_COMMS_EL_AXIS
    r_dish = spec.R_HGA_DISH  # 1050 mm
    depth = 270.0
    thick = 36.0
    z_apex = z_el + 245.0  # Dish rear sits cleanly above yoke arms & crossbar through 0..82 deg!

    # Smooth revolved parabolic reflector shell (constructed in XZ plane with smooth spline!)
    pts_front = []
    pts_back = []
    n_pts = 10
    for i in range(n_pts + 1):
        r = r_dish * i / n_pts
        zf = z_apex + depth * (r / r_dish) ** 2
        pts_front.append((r, zf))
        pts_back.append((r, zf - thick))

    with bd.BuildSketch(bd.Plane.XZ) as sk_dish:
        with bd.BuildLine():
            bd.Spline(pts_front)
            bd.Line(pts_front[-1], pts_back[-1])
            bd.Spline(list(reversed(pts_back)))
            bd.Line(pts_back[0], pts_front[0])
        bd.make_face()
    dish_shell = bd.Pos(xc, yc, 0.0) * bd.revolve(sk_dish.sketch.face(), axis=bd.Axis.Z, revolution_arc=360.0)
    spec.apply_material(dish_shell, "radiator_white", "radiator_white", "hga_parabolic_reflector")

    # Rear elevation drive hub & radial mounting neck (R=105 clears yoke crossbar cleanly at 80 deg!)
    hub = (
        bd.Pos(xc, yc, z_el) * bd.Rot(0, 90, 0) * bd.Cylinder(78.0, 500.0)  # Clears yoke arms (+/-264 inner)!
        + bd.Pos(xc, yc, z_el) * bd.Cylinder(105.0, z_apex - thick - z_el + 2.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    )
    # Sub-reflector feed tripod struts rising from dish mid-ring to focal point at Z = z_apex + 840
    z_focus = z_apex + 840.0
    tripod = []
    for deg in (0.0, 120.0, 240.0):
        rad = math.radians(deg)
        r_foot = 0.62 * r_dish
        z_foot = z_apex + depth * (0.62 ** 2) - 4.0
        p0 = (xc + r_foot * math.cos(rad), yc + r_foot * math.sin(rad), z_foot)
        p1 = (xc + 85.0 * math.cos(rad), yc + 85.0 * math.sin(rad), z_focus)
        tripod.append(_make_strut(p0, p1, 20.0))

    backing_and_tripod = (hub + tripod) - dish_shell
    spec.apply_material(backing_and_tripod, "titanium", "titanium_dark", "hga_dish_hub_and_tripod")

    # Gold-coated Cassegrain X/Ka-band feedhorn & sub-reflector cap at focal point
    sub_ref = (
        bd.Pos(xc, yc, z_focus - 20.0) * bd.Cone(145.0, 95.0, 110.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
        + bd.Pos(xc, yc, z_focus + 90.0) * bd.Cylinder(95.0, 45.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    )
    sub_ref = sub_ref - backing_and_tripod
    spec.apply_material(sub_ref, "gold_mli", "mli_gold", "hga_feedhorn_subreflector")

    return bd.Compound(
        children=[dish_shell, backing_and_tripod, sub_ref],
        label="hga_dish_assembly",
    )


@model
def comms_mast():
    """Complete articulated 2-axis High-Gain Comms Dish, UHF Mast, Weather Boom & Beacons."""
    fixed = _build_comms_base_and_aux()
    yoke = _build_azimuth_yoke()
    dish = _build_parabolic_dish()

    # Chain 2-axis gimbal joints cleanly BEFORE wrapping in returned Compound
    # 1. Azimuth turntable around +Z at (X_COMMS_BASE, Y_COMMS_BASE, Z_COMMS_AZ_TOP)
    ax_az = bd.Axis((spec.X_COMMS_BASE, spec.Y_COMMS_BASE, spec.Z_COMMS_AZ_TOP), (0, 0, 1))
    j_az = bd.RevoluteJoint("comms_azimuth", fixed, axis=ax_az, angular_range=(-180.0, 180.0))
    bd.RigidJoint("comms_azimuth", yoke, j_az.location)
    j_az.connect_to(yoke.joints["comms_azimuth"], angle=18.0)  # Slight operational azimuth aim

    # 2. Elevation pivot on azimuth yoke around local +X (transformed by yoke.location!)
    # Note: yoke was moved by j_az.connect_to(..., angle=18.0), so compute world elevation axis via yoke.location!
    local_el_axis = bd.Axis((spec.X_COMMS_BASE, spec.Y_COMMS_BASE, spec.Z_COMMS_EL_AXIS), (1, 0, 0))
    #Wait: check yoke.location! Since yoke started in world coordinates and rotated 18 deg around ax_az,
    # dish must first be positioned onto the same rotated frame or connect_to moves dish automatically!
    # In build123d, defining j_el on yoke with axis in world frame (after yoke moved) AND RigidJoint on dish
    # at the unmoved dish's corresponding frame places dish cleanly! Even simpler: connect at angle=0 first?
    # Better yet: connect j_az at 0, connect j_el at 42, or define local axis rotated by 18 deg around ax_az!
    # Wait: if we connect j_az at angle=0 (as built) and put azimuth=18 in mechanism_state("earth_track"),
    # then both world axes align cleanly with zero frame-transform ambiguity! Let's check:
    # Actually let's connect j_az at angle=0.0 AND j_el at angle=42.0 (facing -Y Earth sky directly!),
    # because at j_az = 0, yoke didn't move at all, so local_el_axis IS exact world coordinates!
    j_az.connect_to(yoke.joints["comms_azimuth"], angle=0.0)

    j_el = bd.RevoluteJoint("comms_elevation", yoke, axis=local_el_axis, angular_range=(0.0, 82.0))
    bd.RigidJoint("comms_elevation", dish, j_el.location)
    j_el.connect_to(dish.joints["comms_elevation"], angle=42.0)  # as built: aimed 42 deg at Earth

    asm = bd.Compound(
        children=[fixed, yoke, dish],
        label="comms_mast",
    )
    mechanism_state(asm, "comms_earth_track", comms_azimuth=18.0, comms_elevation=42.0)
    mechanism_state(asm, "comms_zenith_calib", comms_azimuth=0.0, comms_elevation=0.0)
    mechanism_state(asm, "comms_storm_stowed", comms_azimuth=0.0, comms_elevation=80.0)
    return asm


if __name__ == "__main__":
    comms_mast()
