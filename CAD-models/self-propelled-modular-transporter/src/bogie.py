"""Scheuerle SPMT dual-wheel pendulum-axle bogie assembly (355/65-15 tires).

Split cleanly into:
- bogie_axle_assembly : dual tires, 15-in steel rims, planetary hubs, 10 lug nuts, and forged
                        pendulum axle saddle (Z = 0 to 465 mm; rotates ±130 deg around Z)
- suspension_piston_rod : hard-chrome Ø104 mm vertical hydraulic piston rod (Z = 465 to 1,140 mm)
- wheel_bogie : complete standalone bogie combining both for single-unit inspection
"""

import math
import build123d as bd
from cad import model

from lib import materials as mat
from lib import specs


def _make_tire_and_rim(side_sign: float):
    """Build one heavy-duty 355/65-15 radial tire + 15-in steel rim + planetary hub."""
    y_center = side_sign * specs.WHEEL_CENTER_Y
    r_outer = specs.TIRE_RADIUS          # 410 mm
    r_rim = specs.RIM_OD / 2.0           # 190.5 mm
    half_w = specs.TIRE_WIDTH / 2.0      # 155 mm
    tread_half_w = half_w - 22.0         # 133 mm shoulder chamfer
    groove_depth = 14.0

    pts = [
        (-half_w + 18.0, r_rim + 0.5),
        (-half_w, r_rim + 38.0),
        (-half_w, r_outer - 42.0),
        (-tread_half_w, r_outer),
        (-82.0, r_outer),
        (-77.0, r_outer - groove_depth),
        (-62.0, r_outer - groove_depth),
        (-57.0, r_outer),
        (-28.0, r_outer),
        (-23.0, r_outer - groove_depth),
        (-8.0, r_outer - groove_depth),
        (-3.0, r_outer),
        (3.0, r_outer),
        (8.0, r_outer - groove_depth),
        (23.0, r_outer - groove_depth),
        (28.0, r_outer),
        (57.0, r_outer),
        (62.0, r_outer - groove_depth),
        (77.0, r_outer - groove_depth),
        (82.0, r_outer),
        (tread_half_w, r_outer),
        (half_w, r_outer - 42.0),
        (half_w, r_rim + 38.0),
        (half_w - 18.0, r_rim + 0.5),
    ]
    wire = bd.Wire.make_polygon([bd.Vector(x, y, 0) for x, y in pts], close=True)
    tire = bd.revolve(bd.Face(wire), axis=bd.Axis.X, revolution_arc=360)
    tire = bd.Pos(0, y_center, specs.AXLE_SHAFT_Z) * bd.Rot(0, 0, 90) * tire
    tire.label = "tire_L" if side_sign > 0 else "tire_R"
    tire.material = mat.tire_rubber()
    tire.color = "#1f2328"

    rim_half_w = half_w - 22.0           # 133 mm
    web_outer_x = rim_half_w - 28.0      # 105 mm
    hub_back_x = 28.0
    rim_pts = [
        (-rim_half_w, 52.0),
        (-rim_half_w, r_rim),
        (rim_half_w, r_rim),
        (rim_half_w, r_rim - 24.0),
        (web_outer_x, r_rim - 24.0),
        (web_outer_x, 95.0),
        (hub_back_x, 95.0),
        (hub_back_x, 52.0),
    ]
    rim_wire = bd.Wire.make_polygon([bd.Vector(x, y, 0) for x, y in rim_pts], close=True)
    rim_base = bd.revolve(bd.Face(rim_wire), axis=bd.Axis.X, revolution_arc=360)
    rot_z = 90.0 if side_sign > 0 else -90.0
    rim = bd.Pos(0, y_center, specs.AXLE_SHAFT_Z) * bd.Rot(0, 0, rot_z) * rim_base
    rim.label = "rim_L" if side_sign > 0 else "rim_R"
    rim.material = mat.galvanized_steel()
    rim.color = "#b8c0c8"

    hub_len = 104.0
    hub_y = y_center + side_sign * (hub_back_x + hub_len / 2.0 + 1.0)
    hub = bd.Pos(0, hub_y, specs.AXLE_SHAFT_Z) * bd.Rot(90, 0, 0) * bd.Cylinder(
        radius=84.0, height=hub_len
    )
    hub.label = "planetary_hub_L" if side_sign > 0 else "planetary_hub_R"
    hub.material = mat.scheuerle_dark_grey()

    lug_h = 20.0
    lug_y = y_center + side_sign * (web_outer_x + lug_h / 2.0 + 0.5)
    lug_solids = []
    for k in range(10):
        ang = math.radians(k * 36.0)
        lx = 132.0 * math.cos(ang)
        lz = specs.AXLE_SHAFT_Z + 132.0 * math.sin(ang)
        lug = bd.Pos(lx, lug_y, lz) * bd.Rot(90, 0, 0) * bd.Cylinder(radius=11.0, height=lug_h)
        lug.material = mat.dark_charcoal_steel()
        lug_solids.append(lug)
    lugs = bd.Compound(children=lug_solids, label="lugs_L" if side_sign > 0 else "lugs_R")

    return [tire, rim, hub, lugs]


@model
def bogie_axle_assembly():
    """Steerable dual-wheel pendulum-axle subassembly (rests at Z=0, saddle top at Z=465 mm)."""
    parts = []
    parts.extend(_make_tire_and_rim(1.0))
    parts.extend(_make_tire_and_rim(-1.0))

    axle_tube = (
        bd.Pos(0, 0, specs.AXLE_SHAFT_Z)
        * bd.Rot(90, 0, 0)
        * bd.Cylinder(radius=specs.AXLE_TUBE_OD / 2.0, height=specs.WHEEL_CENTER_Y * 2.0 - 50.0)
    )
    saddle_h = specs.ROD_BASE_Z - (specs.AXLE_SHAFT_Z - 65.0)
    saddle = bd.Pos(0, 0, specs.AXLE_SHAFT_Z - 65.0) * bd.Box(
        168.0, 144.0, saddle_h, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    drive_motor = (
        bd.Pos(-140.0, 0, specs.AXLE_SHAFT_Z)
        * bd.Rot(0, 90, 0)
        * bd.Cylinder(radius=62.0, height=130.0)
    )
    front_clevis = bd.Pos(124.0, 0, specs.AXLE_SHAFT_Z) * bd.Box(90.0, 110.0, 92.0)
    bogie_housing = saddle + drive_motor + front_clevis + axle_tube
    bogie_housing.label = "pendulum_housing"
    bogie_housing.material = mat.scheuerle_dark_grey()
    parts.append(bogie_housing)

    comp = bd.Compound(children=parts, label="bogie_axle_assembly")
    bb = comp.bounding_box()
    assert abs(bb.min.Z - 0.0) < 0.5, f"Bogie must sit at Z=0, got {bb.min.Z}"
    return comp


@model
def suspension_piston_rod():
    """Hard-chrome vertical hydraulic suspension piston rod (Z = 465 to 1,140 mm)."""
    rod_len = specs.ROD_TOP_Z - specs.ROD_BASE_Z
    rod = bd.Pos(0, 0, specs.ROD_BASE_Z) * bd.Cylinder(
        radius=specs.ROD_OD / 2.0,
        height=rod_len,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    rod.label = "suspension_piston_rod"
    rod.material = mat.chrome_rod()
    return rod


@model
def wheel_bogie():
    """Complete standalone Scheuerle dual-wheel pendulum-axle bogie assembly."""
    axle = bogie_axle_assembly().shape
    rod = suspension_piston_rod().shape
    comp = bd.Compound(children=[axle, rod], label="wheel_bogie")
    bb = comp.bounding_box()
    assert abs(bb.min.Z - 0.0) < 0.5, f"Bogie must sit at Z=0, got {bb.min.Z}"
    assert abs(bb.max.Z - specs.ROD_TOP_Z) < 0.5, f"Rod top mismatch: {bb.max.Z}"
    return comp


if __name__ == "__main__":
    bogie_axle_assembly()
    suspension_piston_rod()
    wheel_bogie()
