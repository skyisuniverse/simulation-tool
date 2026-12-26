"""Flagship standalone Tesla Megapack 3 (latest generation, ~5 MWh) articulated CAD assembly.

Dimensions: 8,500 mm (L) x 1,650 mm (D) x 2,800 mm (H) enclosure envelope (nominal body),
with recessed built-in structural steel foundation skid, penetration-free flush roof,
7-bay front facade (6 battery/inverter doors + center double-leaf perforated thermal mesh bay
under the raised TESLA wordmark), full internal LFP battery racks, SiC bidirectional inverters,
center Model-Y-derived heat-pump thermal bay, AC main breaker/customer interface, and
8 articulated RevoluteJoint service doors with named poses and an inspection sequence.
"""

import build123d as bd
from cad import model
from cad.build123d import configuration_sequence, mechanism_state, memo

import spec
from battery_power import battery_inverter_bay, customer_switchgear_bay
from doors import (
    bay_door,
    fixed_hinge_knuckles,
    tesla_wordmark,
    thermal_mesh_door_left,
    thermal_mesh_door_right,
)
from foundation_chassis import foundation_and_chassis
from thermal_bay import thermal_bay


def _build_fixed_internals_and_shell() -> tuple[bd.Compound, list[bd.Shape]]:
    """Build the stationary Megapack 3 chassis, hardware, and all 7 populated internal bays."""
    chassis = foundation_and_chassis().shape
    wordmark = tesla_wordmark().shape
    knuckles = fixed_hinge_knuckles().shape
    thermal = thermal_bay().shape

    std_bay_proto = battery_inverter_bay().shape
    swg_bay_proto = customer_switchgear_bay().shape

    placed_bays = [thermal]
    for bay_name in ("bay1", "bay2", "bay3", "bay5", "bay6"):
        x0, x1 = spec.BAYS[bay_name]
        xc = (x0 + x1) / 2.0
        placed = bd.Pos(xc, 0.0, 0.0) * std_bay_proto
        placed.label = f"{bay_name}_lfp_sic"
        placed_bays.append(placed)

    x0_7, x1_7 = spec.BAYS["bay7"]
    placed_bay7 = bd.Pos((x0_7 + x1_7) / 2.0, 0.0, 0.0) * swg_bay_proto
    placed_bay7.label = "bay7_switchgear"
    placed_bays.append(placed_bay7)

    return chassis, [chassis, wordmark, knuckles, *placed_bays]


@model
def megapack3():
    """Standalone Tesla Megapack 3 assembly with 8 articulated hinged doors and full internals."""
    chassis, stationary_children = _build_fixed_internals_and_shell()

    # 1. Six articulated battery & inverter bay doors (left-hinged, outward swing about -Z)
    articulated_doors = []
    for door_name, (x_left, _x_right) in spec.DOOR_X_RANGES.items():
        door = bd.Pos(x_left, spec.FRONT_Y, spec.DOOR_Z_MIN) * bay_door().shape
        door.label = door_name
        hinge_axis = bd.Axis(
            (x_left - spec.HINGE_X_OFFSET, spec.HINGE_AXIS_Y, spec.HINGE_Z_LEVELS[1]),
            (0, 0, -1),
        )
        joint = bd.RevoluteJoint(
            f"hinge_{door_name}",
            chassis,
            axis=hinge_axis,
            angular_range=(0, 108),
        )
        bd.RigidJoint(f"hinge_{door_name}", door, joint.location)
        joint.connect_to(door.joints[f"hinge_{door_name}"], angle=0)
        articulated_doors.append(door)

    # 2. Center thermal bay double-leaf perforated mesh doors (French doors swinging outward)
    mesh_l = bd.Pos(-518.0, spec.FRONT_Y, spec.THERMAL_DOOR_Z_MIN) * thermal_mesh_door_left().shape
    mesh_l.label = "thermal_mesh_left"
    axis_ml = bd.Axis(
        (-518.0 - spec.HINGE_X_OFFSET, spec.HINGE_AXIS_Y, spec.THERMAL_HINGE_Z_LEVELS[1]),
        (0, 0, -1),
    )
    j_ml = bd.RevoluteJoint("hinge_mesh_left", chassis, axis=axis_ml, angular_range=(0, 112))
    bd.RigidJoint("hinge_mesh_left", mesh_l, j_ml.location)
    j_ml.connect_to(mesh_l.joints["hinge_mesh_left"], angle=0)
    articulated_doors.append(mesh_l)

    mesh_r = bd.Pos(6.0, spec.FRONT_Y, spec.THERMAL_DOOR_Z_MIN) * thermal_mesh_door_right().shape
    mesh_r.label = "thermal_mesh_right"
    axis_mr = bd.Axis(
        (518.0 + spec.HINGE_X_OFFSET, spec.HINGE_AXIS_Y, spec.THERMAL_HINGE_Z_LEVELS[1]),
        (0, 0, 1),
    )
    j_mr = bd.RevoluteJoint("hinge_mesh_right", chassis, axis=axis_mr, angular_range=(0, 112))
    bd.RigidJoint("hinge_mesh_right", mesh_r, j_mr.location)
    j_mr.connect_to(mesh_r.joints["hinge_mesh_right"], angle=0)
    articulated_doors.append(mesh_r)

    assembly = bd.Compound(children=[*stationary_children, *articulated_doors], label="megapack3")

    # Verify nominal overall envelope bounds against Megapack 3 spec
    bb = assembly.bounding_box()
    assert 8500.0 <= bb.size.X <= 8700.0, f"Unexpected length X: {bb.size.X}"
    assert 1650.0 <= bb.size.Y <= 1780.0, f"Unexpected depth Y: {bb.size.Y}"
    assert 2800.0 <= bb.size.Z <= 2860.0, f"Unexpected height Z: {bb.size.Z}"
    assert abs(bb.min.Z) < 1e-3, f"Foundation skid should sit on Z=0, got {bb.min.Z}"

    # Named mechanism states for live inspection in the CAD viewer
    mechanism_state(
        assembly,
        "closed",
        hinge_door1=0,
        hinge_door2=0,
        hinge_door3=0,
        hinge_mesh_left=0,
        hinge_mesh_right=0,
        hinge_door5=0,
        hinge_door6=0,
        hinge_door7=0,
    )
    mechanism_state(
        assembly,
        "thermal_service",
        hinge_mesh_left=105,
        hinge_mesh_right=105,
    )
    mechanism_state(
        assembly,
        "service_open",
        hinge_door2=95,
        hinge_mesh_left=105,
        hinge_mesh_right=105,
        hinge_door7=95,
    )
    mechanism_state(
        assembly,
        "all_open",
        hinge_door1=84,
        hinge_door2=84,
        hinge_door3=84,
        hinge_mesh_left=82,
        hinge_mesh_right=82,
        hinge_door5=82,
        hinge_door6=84,
        hinge_door7=84,
    )

    return configuration_sequence(
        assembly,
        "inspection_cycle",
        [
            (0.0, "closed"),
            (2.0, "thermal_service"),
            (4.5, "service_open"),
            (7.0, "all_open"),
            (9.0, "closed"),
        ],
    )


@memo
def megapack3_static_unit() -> bd.Compound:
    """Static (closed-door, unjointed) Megapack 3 unit shared across multi-unit Megablock layouts."""
    _chassis, stationary_children = _build_fixed_internals_and_shell()
    door_proto = bay_door().shape
    doors = []
    for door_name, (x_left, _x_right) in spec.DOOR_X_RANGES.items():
        d = bd.Pos(x_left, spec.FRONT_Y, spec.DOOR_Z_MIN) * door_proto
        d.label = door_name
        doors.append(d)

    mesh_l = bd.Pos(-518.0, spec.FRONT_Y, spec.THERMAL_DOOR_Z_MIN) * thermal_mesh_door_left().shape
    mesh_l.label = "thermal_mesh_left"
    mesh_r = bd.Pos(6.0, spec.FRONT_Y, spec.THERMAL_DOOR_Z_MIN) * thermal_mesh_door_right().shape
    mesh_r.label = "thermal_mesh_right"
    return bd.Compound(children=[*stationary_children, *doors, mesh_l, mesh_r], label="megapack3_unit")


if __name__ == "__main__":
    megapack3()
