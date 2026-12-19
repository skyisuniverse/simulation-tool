"""Articulated mechanisms for the Handheld ED-XRF Analyzer.

Provides three independently articulated mechanism links built at their exact
as-built ('standby') world coordinates so the root assembly connects each via
build123d RevoluteJoint at angle = 0:
  1. trigger_lever       - High-vis yellow ergonomic glove-friendly pistol trigger
  2. ical_shutter_arm    - Automated stainless iCAL calibration & safety shutter blade
                           with inlaid certified alloy reference target disc
  3. filter_wheel_rotor  - Motorized 6-position primary X-ray beam filter wheel (Ti, Al,
                           Cu, Open, Zr, Mo)
"""

import math

import build123d as bd
from bd_materials import metals, plastics
from cad import model
from cad.build123d import materials

from lib.spec import (
    COLOR_COPPER,
    COLOR_GOLD_PIN,
    COLOR_SPECTRO_YELLOW,
    COLOR_STAINLESS,
    FILTER_WHEEL_D,
    FILTER_WHEEL_OFFSET_V,
    FILTER_WHEEL_PCD,
    FILTER_WHEEL_RADIUS,
    FILTER_WHEEL_THICKNESS,
    NOSE_OUT,
    SHUTTER_DISK_RADIUS,
    SHUTTER_PIVOT_V,
    SHUTTER_PIVOT_W,
    SHUTTER_PLANE_U,
    TRIGGER_PIVOT,
    TUBE_ANGLE_DEG,
    nose_point,
    nose_ray_dir,
    nose_ray_point,
)


def build_trigger_lever() -> bd.Compound:
    """Ergonomic light-squeeze pistol trigger pivoted at TRIGGER_PIVOT about +Y."""
    px, _, pz = TRIGGER_PIVOT
    # Profile in XZ plane (width 13.6 mm -> clears 17.5 mm housing trigger slot!)
    pts = [
        (px - 4.0, pz + 3.0),
        (px + 5.0, pz + 3.0),
        (px + 17.5, pz - 4.0),   # upper finger hook tip
        (px + 13.5, pz - 15.0),  # concave finger cradle
        (px + 16.0, pz - 28.0),  # lower finger lip
        (px + 10.5, pz - 32.0),  # bottom toe
        (px + 1.5, pz - 24.0),   # rear sweep inside trigger slot
        (px - 3.5, pz - 6.0),
    ]
    face = bd.Plane.XZ * bd.Polygon(*pts)
    face = bd.fillet(face.vertices(), 2.2)
    blade = bd.extrude(face, 6.8, both=True)  # 13.6 mm wide in Y
    side_faces = blade.faces().sort_by(bd.Axis.Y)
    blade = blade.fillet(1.2, side_faces[0].edges() + side_faces[-1].edges())
    # Bore pivot pin hole through trigger blade so blade & pin have zero overlap
    pin_hole = bd.Pos(px, 0.0, pz) * bd.Rot(90.0, 0.0, 0.0) * bd.Cylinder(2.05, 16.0)
    blade = blade - pin_hole
    blade.label = "trigger_blade"
    blade.material = plastics.abs_()
    blade.material.pbr = blade.material.pbr.override(roughness=0.38)
    blade.color = COLOR_SPECTRO_YELLOW

    # Stainless pivot pin passing cleanly through trigger bore
    pin = bd.Pos(px, 0.0, pz) * bd.Rot(90.0, 0.0, 0.0) * bd.Cylinder(1.95, 15.6)
    pin.label = "trigger_pivot_pin"
    pin.material = metals.stainless()
    pin.color = COLOR_STAINLESS

    return bd.Compound(children=[blade, pin], label="trigger_lever")


def build_ical_shutter() -> bd.Compound:
    """Automated SPECTRO iCAL calibration & radiation-protection shutter arm.

    Built in the closed ('standby') pose at u = SHUTTER_PLANE_U (6.3 mm), covering
    the central measurement window at (v=0, w=0). Pivots clockwise (+58 deg about NOSE_IN)
    around (v=0, w=-12.5) to clear the window completely during active measurements.
    """
    pl = bd.Plane(
        origin=nose_point(SHUTTER_PLANE_U),
        x_dir=(0.0, 1.0, 0.0),
        z_dir=NOSE_OUT,
    )
    # Pivot boss at (0, -12.5) + target disc at (0, 0) joined by tapered arm
    disc = pl * bd.Circle(SHUTTER_DISK_RADIUS)
    boss = pl * bd.Pos(SHUTTER_PIVOT_V, SHUTTER_PIVOT_W) * bd.Circle(2.6)
    bar = pl * bd.Pos(0.0, 0.5 * SHUTTER_PIVOT_W) * bd.Rectangle(4.4, abs(SHUTTER_PIVOT_W))

    arm_face = disc + boss + bar
    arm_body = bd.extrude(arm_face, -1.1, both=True)  # 2.2 mm thick: u in [5.2, 7.4]

    # Shallow pocket on the INNER face (-Z of NOSE_OUT = +u side) for certified iCAL alloy puck
    puck_cut = bd.extrude(
        bd.Plane(origin=nose_point(SHUTTER_PLANE_U + 0.35), x_dir=(0.0, 1.0, 0.0), z_dir=NOSE_OUT)
        * bd.Circle(3.9),
        -1.2,
    )
    # Pivot pin bore through shutter boss so arm_body and pivot_pin have zero overlap
    pin_bore = bd.extrude(
        bd.Plane(origin=nose_point(SHUTTER_PLANE_U - 2.0), x_dir=(0.0, 1.0, 0.0), z_dir=NOSE_OUT)
        * bd.Pos(SHUTTER_PIVOT_V, SHUTTER_PIVOT_W)
        * bd.Circle(1.35),
        -6.0,
    )
    arm_body = arm_body - [puck_cut, pin_bore]
    arm_body.label = "ical_shutter_blade"
    arm_body.material = metals.stainless()
    arm_body.color = COLOR_STAINLESS

    # Certified iCAL calibration alloy reference disk inlaid in inner face (u = 6.6..7.35)
    ical_target = bd.extrude(
        bd.Plane(origin=nose_point(SHUTTER_PLANE_U + 0.45), x_dir=(0.0, 1.0, 0.0), z_dir=NOSE_OUT)
        * bd.Circle(3.7),
        -0.75,
    )
    ical_target.label = "ical_reference_target"
    ical_target.material = metals.brass()
    ical_target.color = COLOR_GOLD_PIN

    # Small stainless shutter pivot pin (extends cleanly through boss bore)
    pivot_pin = bd.extrude(
        bd.Plane(origin=nose_point(SHUTTER_PLANE_U - 1.0), x_dir=(0.0, 1.0, 0.0), z_dir=NOSE_OUT)
        * bd.Pos(SHUTTER_PIVOT_V, SHUTTER_PIVOT_W)
        * bd.Circle(1.25),
        -4.0,  # u = 5.3 to 9.3
    )
    pivot_pin.label = "ical_shutter_pin"
    pivot_pin.material = metals.stainless()
    pivot_pin.color = "#8A94A0"

    return bd.Compound(
        children=[arm_body, ical_target, pivot_pin],
        label="ical_shutter_arm",
    )


def build_filter_wheel() -> bd.Compound:
    """Motorized 6-position primary X-ray beam filter wheel centered at v = -11.0 mm."""
    wheel_origin = nose_ray_point(TUBE_ANGLE_DEG, FILTER_WHEEL_D, v=FILTER_WHEEL_OFFSET_V)
    ray_dir = nose_ray_dir(TUBE_ANGLE_DEG)
    pl = bd.Plane(origin=wheel_origin, x_dir=(0.0, 1.0, 0.0), z_dir=ray_dir)

    # Aluminum carrier disc with 6 circular filter bores on PCD = 7.5 mm
    # Angle 0 deg points along local +X = +v -> lands dead-center on beam (v = 0)!
    disc = bd.extrude(pl * bd.Circle(FILTER_WHEEL_RADIUS), FILTER_WHEEL_THICKNESS / 2.0, both=True)
    center_bore = bd.extrude(pl * bd.Circle(1.9), FILTER_WHEEL_THICKNESS, both=True)

    filter_holes = []
    for k in range(6):
        ang = math.radians(k * 60.0)
        fx = FILTER_WHEEL_PCD * math.cos(ang)
        fy = FILTER_WHEEL_PCD * math.sin(ang)
        filter_holes.append(
            bd.extrude(pl * bd.Pos(fx, fy) * bd.Circle(1.65), FILTER_WHEEL_THICKNESS, both=True)
        )

    rotor = disc - [center_bore, *filter_holes]
    rotor.label = "filter_wheel_carrier"
    rotor.material = materials.anodized_black()

    # 5 metallic primary-beam filter foils (index 3 at 180 deg stays OPEN for light elements!)
    foil_specs = [
        (0, "filter_foil_ti", metals.titanium(), "#8B95A5"),
        (1, "filter_foil_al", metals.aluminum(), "#D1D5DB"),
        (2, "filter_foil_cu", metals.copper(), COLOR_COPPER),
        (4, "filter_foil_zr", metals.stainless(), "#94A3B8"),
        (5, "filter_foil_mo", metals.alloy_steel(), "#64748B"),
    ]
    foils = []
    for k, fname, fmat, fcol in foil_specs:
        ang = math.radians(k * 60.0)
        fx = FILTER_WHEEL_PCD * math.cos(ang)
        fy = FILTER_WHEEL_PCD * math.sin(ang)
        foil = bd.extrude(pl * bd.Pos(fx, fy) * bd.Circle(1.5), 0.35, both=True)
        foil.label = fname
        foil.material = fmat
        foil.color = fcol
        foils.append(foil)

    return bd.Compound(children=[rotor, *foils], label="filter_wheel_rotor")


@model
def trigger_lever():
    """Articulated light-squeeze pistol trigger."""
    return build_trigger_lever()


@model
def ical_shutter():
    """Articulated SPECTRO iCAL automated calibration & safety shutter arm."""
    return build_ical_shutter()


@model
def filter_wheel():
    """Articulated 6-position primary X-ray beam filter wheel."""
    return build_filter_wheel()


if __name__ == "__main__":
    trigger_lever()
    ical_shutter()
    filter_wheel()
