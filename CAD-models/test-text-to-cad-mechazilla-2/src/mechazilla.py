"""SpaceX Starship Mechazilla (Latest Generation — Starbase Pad B / Tower 2 / OLM-B).

Root articulated CAD assembly composing:
- pad_foundation: Pad B concrete apron, excavated bidirectional flame trench, water-cooled V-diverter & tower plinths
- launch_mount:   Latest-gen square OLM-B launch table, 20 hold-down clamps, water deluge & armored BQD bunker
- tower_structure: 146.0 m OLIT-B Tower 2 lattice, lower blast cladding, guide rails, cryo risers, drawworks & crown
- carriage:       Heavy-duty 12-roller vertical carriage with electromechanical arm drives
- chopstick_port / chopstick_starboard: Gen-2 shorter, low-inertia chopsticks with 12 shock dampers & catch rails
- catch_trolley_port / catch_trolley_starboard: Translating booster catch-pin trolleys
- sqd_arm:        Articulated Ship Quick Disconnect arm at Z = 86.5 m with curved Starship V3 stabilizer claws

Articulation:
- carriage_lift (LinearJoint):  -54,000 mm (Z=24 m) to +34,000 mm (Z=112 m), as-built 0 mm (Z=78 m)
- chopsticks_open (gear_pair):  0 deg (parallel catch) to 48 deg (wide launch clearance)
- trolley_port / trolley_starboard (LinearJoints): +/-2,400 mm horizontal fine alignment along catch rails
- sqd_swing (RevoluteJoint):    -115 deg (stowed clear for carriage pass) to 0 deg (mated to Starship V3)
"""

import build123d as bd
from cad import model
from cad.build123d import configuration_sequence, gear_pair, mechanism_state

from carriage import carriage
from chopstick_arm import (
    catch_trolley_port,
    catch_trolley_starboard,
    chopstick_port,
    chopstick_starboard,
)
from launch_mount import launch_mount
from lib import dims as D
from pad_foundation import pad_foundation
from sqd_arm import sqd_arm
from tower_structure import tower_structure


@model
def mechazilla():
    """Complete articulated latest-generation SpaceX Starship Mechazilla launch & catch tower."""
    pad = pad_foundation().shape
    olm = launch_mount().shape
    tower = tower_structure().shape
    carr = carriage().shape
    arm_p = chopstick_port().shape
    arm_s = chopstick_starboard().shape
    trol_p = catch_trolley_port().shape
    trol_s = catch_trolley_starboard().shape
    sqd = sqd_arm().shape

    pad.label = "pad_foundation"
    olm.label = "launch_mount"
    tower.label = "tower_structure"
    carr.label = "carriage"
    arm_p.label = "chopstick_port"
    arm_s.label = "chopstick_starboard"
    trol_p.label = "catch_trolley_port"
    trol_s.label = "catch_trolley_starboard"
    sqd.label = "sqd_arm"

    # 1. Vertical carriage lift along Tower 2 front guide rails (as-built Z = 78,000 mm -> position = 0)
    lift_origin = (D.ARM_PIVOT_X, 0.0, D.CARRIAGE_AS_BUILT_Z)
    lift_axis = bd.Axis(lift_origin, (0.0, 0.0, 1.0))
    lift_joint = bd.LinearJoint(
        "carriage_lift",
        tower,
        axis=lift_axis,
        linear_range=D.CARRIAGE_LIFT_RANGE,
    )
    bd.RigidJoint("carriage_lift", carr, bd.Location(lift_origin))
    lift_joint.connect_to(carr.joints["carriage_lift"], position=0.0)

    # 2. Port (+Y) and Starboard (-Y) Gen-2 Chopstick Arms hinged on the carriage
    # Positive angle opens BOTH arms symmetrically outward away from rocket centerline!
    port_axis = bd.Axis((D.ARM_PIVOT_X, D.ARM_PIVOT_Y, D.ARM_PIVOT_Z), (0.0, 0.0, 1.0))
    port_hinge = bd.RevoluteJoint(
        "arm_port",
        carr,
        axis=port_axis,
        angular_range=D.ARM_OPEN_RANGE,
    )
    bd.RigidJoint("arm_port", arm_p, port_hinge.location)
    port_hinge.connect_to(arm_p.joints["arm_port"], angle=0.0)

    stbd_axis = bd.Axis((D.ARM_PIVOT_X, -D.ARM_PIVOT_Y, D.ARM_PIVOT_Z), (0.0, 0.0, -1.0))
    stbd_hinge = bd.RevoluteJoint(
        "arm_starboard",
        carr,
        axis=stbd_axis,
        angular_range=D.ARM_OPEN_RANGE,
    )
    bd.RigidJoint("arm_starboard", arm_s, stbd_hinge.location)
    stbd_hinge.connect_to(arm_s.joints["arm_starboard"], angle=0.0)

    # 3. Translating Booster Catch-Pin Trolleys riding on top of each chopstick catch rail
    tp_origin = (D.TROLLEY_CENTER_X, D.ARM_RAIL_Y, D.TROLLEY_BASE_Z)
    tp_joint = bd.LinearJoint(
        "trolley_port",
        arm_p,
        axis=bd.Axis(tp_origin, (1.0, 0.0, 0.0)),
        linear_range=D.TROLLEY_TRAVEL,
    )
    bd.RigidJoint("trolley_port", trol_p, bd.Location(tp_origin))
    tp_joint.connect_to(trol_p.joints["trolley_port"], position=0.0)

    ts_origin = (D.TROLLEY_CENTER_X, -D.ARM_RAIL_Y, D.TROLLEY_BASE_Z)
    ts_joint = bd.LinearJoint(
        "trolley_starboard",
        arm_s,
        axis=bd.Axis(ts_origin, (1.0, 0.0, 0.0)),
        linear_range=D.TROLLEY_TRAVEL,
    )
    bd.RigidJoint("trolley_starboard", trol_s, bd.Location(ts_origin))
    ts_joint.connect_to(trol_s.joints["trolley_starboard"], position=0.0)

    # 4. Ship Quick Disconnect (SQD) Arm hinged on Tower 2's Starboard (-Y) bracket at Z = 86.5 m
    sqd_axis = bd.Axis((D.SQD_PIVOT_X, D.SQD_PIVOT_Y, D.SQD_PIVOT_Z), (0.0, 0.0, 1.0))
    sqd_hinge = bd.RevoluteJoint(
        "sqd_swing",
        tower,
        axis=sqd_axis,
        angular_range=D.SQD_SWING_RANGE,
    )
    bd.RigidJoint("sqd_swing", sqd, sqd_hinge.location)
    sqd_hinge.connect_to(sqd.joints["sqd_swing"], angle=0.0)

    assembly = bd.Compound(
        children=[pad, olm, tower, carr, arm_p, arm_s, trol_p, trol_s, sqd],
        label="mechazilla",
    )

    # Synchronized symmetric chopstick opening/closing coupling (0 deg = parallel catch, 48 deg = wide launch clear)
    gear_pair(assembly, "chopsticks_open", arm_port=1.0, arm_starboard=1.0)

    # Operational Mechanism States (Presets in CAD Viewer Position panel)
    mechanism_state(
        assembly,
        "catch_locked",
        carriage_lift=0.0,
        chopsticks_open=0.0,
        trolley_port=0.0,
        trolley_starboard=0.0,
        sqd_swing=0.0,
    )
    mechanism_state(
        assembly,
        "launch_clear",
        carriage_lift=0.0,
        chopsticks_open=46.0,
        trolley_port=-1600.0,
        trolley_starboard=-1600.0,
        sqd_swing=-82.0,
    )
    mechanism_state(
        assembly,
        "catch_approach",
        carriage_lift=4000.0,
        chopsticks_open=26.0,
        trolley_port=1200.0,
        trolley_starboard=1200.0,
        sqd_swing=-115.0,
    )
    mechanism_state(
        assembly,
        "ship_stacking",
        carriage_lift=34000.0,
        chopsticks_open=0.0,
        trolley_port=1000.0,
        trolley_starboard=1000.0,
        sqd_swing=-115.0,
    )
    mechanism_state(
        assembly,
        "pad_service",
        carriage_lift=-54000.0,
        chopsticks_open=20.0,
        trolley_port=-1000.0,
        trolley_starboard=-1000.0,
        sqd_swing=-115.0,
    )

    # Configuration Sequence 1: Super Heavy Booster Mid-Air Catch & Lower onto OLM-B
    configuration_sequence(
        assembly,
        "booster_catch_cycle",
        [
            (0.0, "launch_clear"),
            (2.5, "catch_approach"),
            (
                4.5,
                {
                    "carriage_lift": 4000.0,
                    "chopsticks_open": 0.0,
                    "trolley_port": 600.0,
                    "trolley_starboard": 600.0,
                    "sqd_swing": -115.0,
                },
            ),
            (
                7.5,
                {
                    "carriage_lift": -4000.0,
                    "chopsticks_open": 0.0,
                    "trolley_port": 0.0,
                    "trolley_starboard": 0.0,
                    "sqd_swing": -115.0,
                },
            ),
            (
                9.5,
                {
                    "carriage_lift": -4000.0,
                    "chopsticks_open": 28.0,
                    "trolley_port": -1000.0,
                    "trolley_starboard": -1000.0,
                    "sqd_swing": -115.0,
                },
            ),
            (12.0, "launch_clear"),
        ],
    )

    # Configuration Sequence 2: Full Starship V3 Lift, Stack past stowed SQD & Propellant Mate
    configuration_sequence(
        assembly,
        "full_stack_sequence",
        [
            (0.0, "pad_service"),
            (
                1.5,
                {
                    "carriage_lift": -54000.0,
                    "chopsticks_open": 0.0,
                    "trolley_port": 0.0,
                    "trolley_starboard": 0.0,
                    "sqd_swing": -115.0,
                },
            ),
            (5.5, "ship_stacking"),
            (
                7.0,
                {
                    "carriage_lift": 34000.0,
                    "chopsticks_open": 26.0,
                    "trolley_port": 0.0,
                    "trolley_starboard": 0.0,
                    "sqd_swing": -115.0,
                },
            ),
            (
                9.5,
                {
                    "carriage_lift": 0.0,
                    "chopsticks_open": 26.0,
                    "trolley_port": 0.0,
                    "trolley_starboard": 0.0,
                    "sqd_swing": -115.0,
                },
            ),
            (
                11.0,
                {
                    "carriage_lift": 0.0,
                    "chopsticks_open": 26.0,
                    "trolley_port": 0.0,
                    "trolley_starboard": 0.0,
                    "sqd_swing": 0.0,
                },
            ),
            (
                12.5,
                {
                    "carriage_lift": 0.0,
                    "chopsticks_open": 26.0,
                    "trolley_port": 0.0,
                    "trolley_starboard": 0.0,
                    "sqd_swing": -115.0,
                },
            ),
            (14.0, "pad_service"),
        ],
    )

    # Key envelope verification inside the model body
    bb = assembly.bounding_box()
    assert abs(bb.max.Z - D.TOWER_TOTAL_HEIGHT) < 1.0, f"Tower height mismatch: {bb.max.Z}"
    assert abs(bb.min.Z - D.PAD_SLAB_BOTTOM_Z) < 1.0, f"Foundation bottom mismatch: {bb.min.Z}"
    return assembly


if __name__ == "__main__":
    mechazilla()
