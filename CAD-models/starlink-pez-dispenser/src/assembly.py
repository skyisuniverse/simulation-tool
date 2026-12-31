"""SpaceX Starship Starlink "Pez Dispenser" Payload Deployment System — Root Assemblies.

Models:
    - starlink_pez_dispenser          : Primary 9m Starship payload bay cutaway with articulated
                                        inward-retracting Pez door, 12-satellite stack, vertical
                                        ball-screw elevator, horizontal pusher chute, and hold-down latches.
    - starlink_pez_dispenser_enclosed : Complete 360-degree Starship payload bay barrel with full
                                        windward TPS ceramic heatshield and articulated Pez dispenser.
    - pez_dispenser_mechanism         : Standalone internal dispenser tower, elevator, satellite stack,
                                        deployment chute, pusher, and latches without the outer hull.
"""

import build123d as bd
from cad import model
from cad.build123d import configuration_sequence, gear_pair, mechanism_state

from elevator_rack import (
    build_elevator_rack_structure,
    elevator_platen,
    elevator_rack_structure,
    satellite_stack,
)
from lib.spec import (
    ACTIVE_SAT_Z_BOT,
    AS_BUILT,
    DOOR_LIFT_MAX,
    DOOR_RETRACT_MAX,
    ELEV_STROKE_MAX,
    LATCH_OPEN_DEG,
    LATCH_PIVOT_X,
    LATCH_PIVOT_Z,
    LATCH_Y_POSITIONS,
    PUSHER_STROKE_MAX,
    SAT_DEPLOY_MAX,
    SAT_PITCH_Z,
    SAT_Y_CENTER,
    SLOT_Z_CENTER,
)
from payload_hull import payload_bay_hull_cutaway, payload_bay_hull_full
from pez_door import door_lift_carriage, door_track_frame, pez_door_panel
from pusher_chute import (
    deployment_chute,
    pusher_carriage,
    retention_latch_port,
    retention_latch_stbd,
)
from starlink_sat import starlink_satellite


def _attach_dispenser_assembly(
    label,
    hull_shape=None,
    include_door=True,
    include_cutaway_braces=False,
):
    """Compose the full articulated Starlink Pez Dispenser assembly with kinematics."""
    # Ground structural modules
    if hull_shape is None:
        rack = build_elevator_rack_structure(include_hull_braces=False, include_cutaway_braces=False)
    elif include_cutaway_braces:
        rack = build_elevator_rack_structure(include_hull_braces=True, include_cutaway_braces=True)
    else:
        rack = elevator_rack_structure().shape
    chute = deployment_chute().shape

    # Moving links (all built at their zero/stowed datum)
    platen = elevator_platen().shape
    stack = satellite_stack().shape
    elev_unit = bd.Compound(children=[platen, stack], label="elevator_and_stack")

    pusher = pusher_carriage().shape

    sat_proto = starlink_satellite().shape
    active_sat = bd.Pos(0, SAT_Y_CENTER, ACTIVE_SAT_Z_BOT) * sat_proto
    active_sat.label = "starlink_active_deploy"

    # 1. Vertical ball-screw elevator joint (+Z)
    elev_axis = bd.Axis((0, SAT_Y_CENTER, 1800.0), (0, 0, 1))
    j_elev = bd.LinearJoint("elevator", rack, axis=elev_axis, linear_range=(0.0, ELEV_STROKE_MAX))
    bd.RigidJoint("elevator", elev_unit, bd.Location(elev_axis.position))
    j_elev.connect_to(elev_unit.joints["elevator"], position=AS_BUILT["elevator"])

    # 2. Horizontal pusher carriage joint (+Y)
    push_axis = bd.Axis((0, -2885.0, 4900.0), (0, 1, 0))
    j_push = bd.LinearJoint("pusher", chute, axis=push_axis, linear_range=(0.0, PUSHER_STROKE_MAX))
    bd.RigidJoint("pusher", pusher, bd.Location(push_axis.position))
    j_push.connect_to(pusher.joints["pusher"], position=AS_BUILT["pusher"])

    # 3. Active Starlink V3 deployment glide joint (+Y)
    sat_origin = (0.0, SAT_Y_CENTER, ACTIVE_SAT_Z_BOT)
    sat_axis = bd.Axis(sat_origin, (0, 1, 0))
    j_sat = bd.LinearJoint("sat_deploy", chute, axis=sat_axis, linear_range=(0.0, SAT_DEPLOY_MAX))
    bd.RigidJoint("sat_deploy", active_sat, bd.Location(sat_axis.position))
    j_sat.connect_to(active_sat.joints["sat_deploy"], position=AS_BUILT["sat_deploy"])

    # Verify active_sat world placement matches expectation exactly
    sat_bb = active_sat.bounding_box()
    expected_y_min = SAT_Y_CENTER - 2600.0 + AS_BUILT["sat_deploy"]
    assert abs(sat_bb.min.Y - expected_y_min) < 2.0, f"active_sat Y mismatch: {sat_bb.min.Y} vs {expected_y_min}"
    assert abs(sat_bb.min.Z - ACTIVE_SAT_Z_BOT) < 2.0, f"active_sat Z mismatch: {sat_bb.min.Z}"

    # 4. Four hold-down retention latches (2 port, 2 starboard), coupled symmetrically
    latch_port_proto = retention_latch_port().shape
    latch_stbd_proto = retention_latch_stbd().shape
    latches = []
    latch_specs = [
        ("latch_port_aft", -1, LATCH_Y_POSITIONS[0], (0, -1, 0), latch_port_proto),
        ("latch_port_fore", -1, LATCH_Y_POSITIONS[1], (0, -1, 0), latch_port_proto),
        ("latch_stbd_aft", 1, LATCH_Y_POSITIONS[0], (0, 1, 0), latch_stbd_proto),
        ("latch_stbd_fore", 1, LATCH_Y_POSITIONS[1], (0, 1, 0), latch_stbd_proto),
    ]
    for jname, sx, ly, axis_dir, proto in latch_specs:
        pivot = (sx * LATCH_PIVOT_X, ly, LATCH_PIVOT_Z)
        latch = bd.Pos(*pivot) * proto
        latch.label = jname
        hinge = bd.RevoluteJoint(
            jname, chute, axis=bd.Axis(pivot, axis_dir), angular_range=(0.0, LATCH_OPEN_DEG)
        )
        bd.RigidJoint(jname, latch, hinge.location)
        hinge.connect_to(latch.joints[jname], angle=AS_BUILT["latch_open"])
        l_bb = latch.bounding_box()
        assert l_bb.max.Z > LATCH_PIVOT_Z + 120.0, f"{jname} did not swing upward: {l_bb}"
        latches.append(latch)

    children = []
    if hull_shape is not None:
        children.append(hull_shape)

    # 5. Two-stage inward-retracting & upward-stowing Pez Door mechanism
    if include_door:
        tracks = door_track_frame().shape
        carriage = door_lift_carriage().shape
        door = pez_door_panel().shape

        # Stage 1 (outer): door_lift (+Z) on fixed vertical pocket tracks
        lift_axis = bd.Axis((0.0, 3455.0, SLOT_Z_CENTER), (0, 0, 1))
        j_lift = bd.LinearJoint("door_lift", tracks, axis=lift_axis, linear_range=(0.0, DOOR_LIFT_MAX))
        bd.RigidJoint("door_lift", carriage, bd.Location(lift_axis.position))

        # Stage 2 (inner): door_retract (-Y) on moving vertical lift carriage
        retract_axis = bd.Axis((0.0, 3560.0, SLOT_Z_CENTER), (0, -1, 0))
        j_retract = bd.LinearJoint(
            "door_retract", carriage, axis=retract_axis, linear_range=(0.0, DOOR_RETRACT_MAX)
        )
        bd.RigidJoint("door_retract", door, bd.Location(retract_axis.position))

        # Connect top-down from ground so composed position is exact
        j_lift.connect_to(carriage.joints["door_lift"], position=AS_BUILT["door_lift"])
        j_retract.connect_to(door.joints["door_retract"], position=AS_BUILT["door_retract"])

        # Sanity-check door world elevation in open as-built state
        door_bb = door.bounding_box()
        expected_door_z_min = 4408.0 + AS_BUILT["door_lift"]
        assert abs(door_bb.min.Z - expected_door_z_min) < 5.0, (
            f"pez_door Z mismatch: {door_bb.min.Z} vs {expected_door_z_min}"
        )

        children.extend([tracks, carriage, door])

    children.extend([rack, chute, elev_unit, pusher, active_sat, *latches])
    asm = bd.Compound(children=children, label=label)

    # Couple all 4 hold-down latches into one symmetric control:
    # 0.0 = open (as-built, 105 deg), 1.0 = clamped locked (0 deg)
    gear_pair(
        asm,
        "latch_clamp",
        latch_port_aft=-LATCH_OPEN_DEG,
        latch_port_fore=-LATCH_OPEN_DEG,
        latch_stbd_aft=-LATCH_OPEN_DEG,
        latch_stbd_fore=-LATCH_OPEN_DEG,
    )

    # Named mechanism states
    if include_door:
        mechanism_state(
            asm,
            "stowed",
            door_retract=0.0,
            door_lift=0.0,
            latch_clamp=1.0,
            pusher=0.0,
            sat_deploy=0.0,
            elevator=0.0,
        )
        mechanism_state(
            asm,
            "door_retracted",
            door_retract=DOOR_RETRACT_MAX,
            door_lift=0.0,
            latch_clamp=1.0,
            pusher=0.0,
            sat_deploy=0.0,
            elevator=0.0,
        )
        mechanism_state(
            asm,
            "door_open",
            door_retract=DOOR_RETRACT_MAX,
            door_lift=DOOR_LIFT_MAX,
            latch_clamp=0.0,
            pusher=0.0,
            sat_deploy=0.0,
            elevator=0.0,
        )
        mechanism_state(
            asm,
            "deploying",
            door_retract=DOOR_RETRACT_MAX,
            door_lift=DOOR_LIFT_MAX,
            latch_clamp=0.0,
            pusher=AS_BUILT["pusher"],
            sat_deploy=AS_BUILT["sat_deploy"],
            elevator=0.0,
        )
        mechanism_state(
            asm,
            "deployed",
            door_retract=DOOR_RETRACT_MAX,
            door_lift=DOOR_LIFT_MAX,
            latch_clamp=0.0,
            pusher=PUSHER_STROKE_MAX,
            sat_deploy=7400.0,
            elevator=0.0,
        )
        mechanism_state(
            asm,
            "pusher_retracted",
            door_retract=DOOR_RETRACT_MAX,
            door_lift=DOOR_LIFT_MAX,
            latch_clamp=0.0,
            pusher=0.0,
            sat_deploy=7400.0,
            elevator=0.0,
        )
        mechanism_state(
            asm,
            "reindexed",
            door_retract=DOOR_RETRACT_MAX,
            door_lift=DOOR_LIFT_MAX,
            latch_clamp=0.0,
            pusher=0.0,
            sat_deploy=7400.0,
            elevator=SAT_PITCH_Z,
        )
        configuration_sequence(
            asm,
            "deploy_cycle",
            [
                (0.0, "stowed"),
                (1.5, "door_retracted"),
                (3.5, "door_open"),
                (6.5, "deploying"),
                (8.5, "deployed"),
                (10.5, "pusher_retracted"),
                (12.5, "reindexed"),
                (14.0, "reindexed"),
            ],
        )
    else:
        mechanism_state(asm, "stowed", latch_clamp=1.0, pusher=0.0, sat_deploy=0.0, elevator=0.0)
        mechanism_state(asm, "ready", latch_clamp=0.0, pusher=0.0, sat_deploy=0.0, elevator=0.0)
        mechanism_state(
            asm,
            "deploying",
            latch_clamp=0.0,
            pusher=AS_BUILT["pusher"],
            sat_deploy=AS_BUILT["sat_deploy"],
            elevator=0.0,
        )
        mechanism_state(
            asm,
            "deployed",
            latch_clamp=0.0,
            pusher=PUSHER_STROKE_MAX,
            sat_deploy=7400.0,
            elevator=0.0,
        )
        mechanism_state(
            asm,
            "pusher_retracted",
            latch_clamp=0.0,
            pusher=0.0,
            sat_deploy=7400.0,
            elevator=0.0,
        )
        mechanism_state(
            asm,
            "reindexed",
            latch_clamp=0.0,
            pusher=0.0,
            sat_deploy=7400.0,
            elevator=SAT_PITCH_Z,
        )
        configuration_sequence(
            asm,
            "deploy_cycle",
            [
                (0.0, "stowed"),
                (1.5, "ready"),
                (4.5, "deploying"),
                (6.5, "deployed"),
                (8.5, "pusher_retracted"),
                (10.5, "reindexed"),
                (12.0, "reindexed"),
            ],
        )

    return asm


@model
def starlink_pez_dispenser():
    """Primary cutaway Starship 9m payload bay & articulated Starlink Pez Dispenser."""
    hull = payload_bay_hull_cutaway().shape
    return _attach_dispenser_assembly(
        label="starlink_pez_dispenser",
        hull_shape=hull,
        include_door=True,
        include_cutaway_braces=False,
    )


@model
def starlink_pez_dispenser_enclosed():
    """Complete 360-degree Starship 9m payload bay with TPS heatshield & Pez Dispenser."""
    hull = payload_bay_hull_full().shape
    return _attach_dispenser_assembly(
        label="starlink_pez_dispenser_enclosed",
        hull_shape=hull,
        include_door=True,
        include_cutaway_braces=True,
    )


@model
def pez_dispenser_mechanism():
    """Standalone internal Pez Dispenser rack, ball-screw elevator, pusher chute & Starlink stack."""
    return _attach_dispenser_assembly(
        label="pez_dispenser_mechanism",
        hull_shape=None,
        include_door=False,
        include_cutaway_braces=False,
    )


if __name__ == "__main__":
    starlink_pez_dispenser()
    starlink_pez_dispenser_enclosed()
    pez_dispenser_mechanism()
