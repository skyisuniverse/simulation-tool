"""SpaceX Mechazilla (Latest Generation — Starbase Tower 2 / Pad B) Root Articulated Assembly.

Combines all Stage Zero subsystems at 1:1 full engineering scale (mm, +Z up):
- Pad B concrete foundation, dual-chute bidirectional flame trench, water-cooled wedge flame
  diverter, and rear electric hoist drawworks bunker (`pad_foundation`)
- Latest-gen square water-cooled Orbital Launch Mount B (`launch_mount`) with 20 hold-down
  clamps and armored Booster Quick Disconnect (BQD) bunker
- 146 m modular 9-segment steel lattice tower (`tower_structure`) with vertical T-section
  carriage rails, lower blast armor skirt, internal elevator/cryo core, and enclosed
  corrugated Segment 9 machinery penthouse + lightning spires (to 152.5 m)
- Open-starboard C-frame vertical translating carriage (`carriage`) riding on all 4 rails
- Pair of latest-gen V2 space-truss chopstick catch & lift arms (`chopstick_port`,
  `chopstick_starboard`) coupled via `chopstick_spread`
- Pair of translating shock-damped catch & lift trolleys (`catch_trolley_port`,
  `catch_trolley_starboard`) riding atop each chopstick arm
- Cantilevered Starboard Ship Quick Disconnect mount (`sqd_mount`) and pivoting 17.3 m
  SQD swing boom (`sqd_swing_arm`)

Kinematic Mechanism:
- `carriage_lift` (LinearJoint, -68,000 to +15,500 mm): 83.5 m vertical hoist travel
- `chopstick_spread` (gear_pair coupling `arm_port_swing` & `arm_starboard_swing`, -2 to +36 deg):
  symmetric chopstick open/close motion around the 9.0 m Starship / Super Heavy catch corridor
- `trolley_port_slide` / `trolley_starboard_slide` (LinearJoint, -4,200 to +5,400 mm):
  horizontal alignment translation along each chopstick arm over the OLM
- `sqd_swing` (RevoluteJoint, -135 to +5 deg): Ship Quick Disconnect connect / rapid liftoff retract
"""

import build123d as bd
from cad import model
from cad.build123d import configuration_sequence, gear_pair, limits, mechanism_state

import spec as S
from carriage import carriage
from catch_trolley import catch_trolley_port, catch_trolley_starboard
from chopstick_arm import chopstick_port, chopstick_starboard
from launch_mount import launch_mount
from pad_foundation import pad_foundation
from sqd_arm import sqd_mount, sqd_swing_arm
from tower_structure import tower_structure


@model
def mechazilla():
    """Complete articulated latest-generation SpaceX Mechazilla Launch & Catch Tower (Pad B)."""
    # --- Fixed Stage Zero Ground Subsystems (world coordinates) ---
    pad = pad_foundation().shape
    olm = launch_mount().shape
    tower = tower_structure().shape
    sqd_ped = sqd_mount().shape

    # --- Articulated Moving Subsystems (placed at as-built zero coordinates before joining) ---
    carr = carriage().shape

    arm_port = (
        bd.Pos(S.ARM_PIVOT_X, +S.ARM_PIVOT_Y, S.ARM_PIVOT_UPPER_Z0)
        * chopstick_port().shape
    )
    arm_stbd = (
        bd.Pos(S.ARM_PIVOT_X, -S.ARM_PIVOT_Y, S.ARM_PIVOT_UPPER_Z0)
        * chopstick_starboard().shape
    )

    trolley_port = (
        bd.Pos(S.ARM_PIVOT_X + S.TROLLEY_X0_LOCAL, +S.ARM_PIVOT_Y, S.ARM_PIVOT_UPPER_Z0)
        * catch_trolley_port().shape
    )
    trolley_stbd = (
        bd.Pos(S.ARM_PIVOT_X + S.TROLLEY_X0_LOCAL, -S.ARM_PIVOT_Y, S.ARM_PIVOT_UPPER_Z0)
        * catch_trolley_starboard().shape
    )

    sqd_boom = (
        bd.Pos(S.SQD_PIVOT_X, S.SQD_PIVOT_Y, S.SQD_MOUNT_Z)
        * bd.Rot(0.0, 0.0, S.SQD_CONNECTED_AZ_DEG)
        * sqd_swing_arm().shape
    )

    # --- Kinematic Joint Tree (connect all joints BEFORE composing root Compound!) ---
    # 1. Carriage vertical hoist along tower guide rails (+Z)
    lift_axis = bd.Axis((0.0, 0.0, S.CARRIAGE_UPPER_Z0), (0.0, 0.0, 1.0))
    j_lift = bd.LinearJoint(
        "carriage_lift",
        tower,
        axis=lift_axis,
        linear_range=(S.CARRIAGE_LIFT_MIN, S.CARRIAGE_LIFT_MAX),
    )
    bd.RigidJoint("carriage_lift", carr, bd.Location(lift_axis.position))
    j_lift.connect_to(carr.joints["carriage_lift"], position=0.0)

    # 2. Port (+Y) V2 Chopstick arm vertical kingpin hinge (+angle opens arm outward to +Y)
    port_hinge_axis = bd.Axis((S.ARM_PIVOT_X, +S.ARM_PIVOT_Y, S.ARM_PIVOT_UPPER_Z0), (0.0, 0.0, 1.0))
    j_arm_port = bd.RevoluteJoint(
        "arm_port_swing",
        carr,
        axis=port_hinge_axis,
        angular_range=(S.ARM_SWING_MIN_DEG, S.ARM_SWING_MAX_DEG),
    )
    bd.RigidJoint("arm_port_swing", arm_port, j_arm_port.location)
    j_arm_port.connect_to(arm_port.joints["arm_port_swing"], angle=0.0)

    # 3. Starboard (-Y) V2 Chopstick arm vertical kingpin hinge (-angle opens arm outward to -Y)
    stbd_hinge_axis = bd.Axis((S.ARM_PIVOT_X, -S.ARM_PIVOT_Y, S.ARM_PIVOT_UPPER_Z0), (0.0, 0.0, 1.0))
    j_arm_stbd = bd.RevoluteJoint(
        "arm_starboard_swing",
        carr,
        axis=stbd_hinge_axis,
        angular_range=(-S.ARM_SWING_MAX_DEG, -S.ARM_SWING_MIN_DEG),
    )
    bd.RigidJoint("arm_starboard_swing", arm_stbd, j_arm_stbd.location)
    j_arm_stbd.connect_to(arm_stbd.joints["arm_starboard_swing"], angle=0.0)

    # 4. Port catch trolley linear translation along port chopstick top rails (+X_arm)
    trolley_port_axis = bd.Axis(
        (S.ARM_PIVOT_X + S.TROLLEY_X0_LOCAL, +S.ARM_PIVOT_Y, S.ARM_PIVOT_UPPER_Z0),
        (1.0, 0.0, 0.0),
    )
    j_tr_port = bd.LinearJoint(
        "trolley_port_slide",
        arm_port,
        axis=trolley_port_axis,
        linear_range=(S.TROLLEY_SLIDE_MIN, S.TROLLEY_SLIDE_MAX),
    )
    bd.RigidJoint("trolley_port_slide", trolley_port, bd.Location(trolley_port_axis.position))
    j_tr_port.connect_to(trolley_port.joints["trolley_port_slide"], position=0.0)

    # 5. Starboard catch trolley linear translation along starboard chopstick top rails (+X_arm)
    trolley_stbd_axis = bd.Axis(
        (S.ARM_PIVOT_X + S.TROLLEY_X0_LOCAL, -S.ARM_PIVOT_Y, S.ARM_PIVOT_UPPER_Z0),
        (1.0, 0.0, 0.0),
    )
    j_tr_stbd = bd.LinearJoint(
        "trolley_starboard_slide",
        arm_stbd,
        axis=trolley_stbd_axis,
        linear_range=(S.TROLLEY_SLIDE_MIN, S.TROLLEY_SLIDE_MAX),
    )
    bd.RigidJoint("trolley_starboard_slide", trolley_stbd, bd.Location(trolley_stbd_axis.position))
    j_tr_stbd.connect_to(trolley_stbd.joints["trolley_starboard_slide"], position=0.0)

    # 6. Ship Quick Disconnect (SQD) swing arm vertical hinge (0 = connected, -130 = retracted clear)
    sqd_axis = bd.Axis((S.SQD_PIVOT_X, S.SQD_PIVOT_Y, S.SQD_MOUNT_Z), (0.0, 0.0, 1.0))
    j_sqd = bd.RevoluteJoint(
        "sqd_swing",
        sqd_ped,
        axis=sqd_axis,
        angular_range=(S.SQD_SWING_MIN_DEG, S.SQD_SWING_MAX_DEG),
    )
    bd.RigidJoint("sqd_swing", sqd_boom, j_sqd.location)
    j_sqd.connect_to(sqd_boom.joints["sqd_swing"], angle=0.0)

    # --- Root Assembly Compound ---
    assembly = bd.Compound(
        children=[
            pad,
            olm,
            tower,
            sqd_ped,
            carr,
            arm_port,
            arm_stbd,
            trolley_port,
            trolley_stbd,
            sqd_boom,
        ],
        label="mechazilla",
    )

    # Symmetric chopstick open/close coupling: +deg swings port (+Y) and starboard (-Y) outward together
    gear_pair(assembly, "chopstick_spread", arm_port_swing=1.0, arm_starboard_swing=-1.0)

    # Actuator limits (SI units: N, m/s for slides; N*m, rad/s for revolutes)
    limits(assembly, "carriage_lift", effort=5.0e6, velocity=2.0)
    limits(assembly, "arm_port_swing", effort=8.0e6, velocity=0.35)
    limits(assembly, "arm_starboard_swing", effort=8.0e6, velocity=0.35)
    limits(assembly, "trolley_port_slide", effort=2.5e6, velocity=1.5)
    limits(assembly, "trolley_starboard_slide", effort=2.5e6, velocity=1.5)
    limits(assembly, "sqd_swing", effort=1.2e6, velocity=0.5)

    # --- Named Operational Mechanism States ---
    # 1. Ship stacking (as-built): chopsticks closed high at 112 m, SQD mated to Starship
    mechanism_state(
        assembly,
        "ship_stacking",
        carriage_lift=0.0,
        chopstick_spread=0.0,
        trolley_port_slide=0.0,
        trolley_starboard_slide=0.0,
        sqd_swing=0.0,
    )
    # 2. Catch ready (Super Heavy booster approach): arms open wide at Z_upper=92 m, SQD stowed
    mechanism_state(
        assembly,
        "catch_ready",
        carriage_lift=-20000.0,
        chopstick_spread=28.0,
        trolley_port_slide=0.0,
        trolley_starboard_slide=0.0,
        sqd_swing=-130.0,
    )
    # 3. Booster caught: arms snapped closed gripping Super Heavy catch pins at Z_upper=92 m
    mechanism_state(
        assembly,
        "booster_caught",
        carriage_lift=-20000.0,
        chopstick_spread=0.0,
        trolley_port_slide=0.0,
        trolley_starboard_slide=0.0,
        sqd_swing=-130.0,
    )
    # 4. Launch ready (propellant load): carriage parked low with arms open wide, SQD mated
    mechanism_state(
        assembly,
        "launch_ready",
        carriage_lift=-50000.0,
        chopstick_spread=34.0,
        trolley_port_slide=0.0,
        trolley_starboard_slide=0.0,
        sqd_swing=0.0,
    )
    # 5. Liftoff clear (T-0 ignition): carriage parked low, arms max open, SQD swung back clear
    mechanism_state(
        assembly,
        "liftoff_clear",
        carriage_lift=-55000.0,
        chopstick_spread=36.0,
        trolley_port_slide=0.0,
        trolley_starboard_slide=0.0,
        sqd_swing=-130.0,
    )
    # 6. Ground pickup / maintenance: carriage at lowest stop (Z_upper=44 m), trolleys extended
    mechanism_state(
        assembly,
        "ground_pickup",
        carriage_lift=-66000.0,
        chopstick_spread=22.0,
        trolley_port_slide=3500.0,
        trolley_starboard_slide=3500.0,
        sqd_swing=-130.0,
    )
    # 7. Ship catch high (V3 Starship upper-stage catch): max elevation (Z_upper=127 m), arms open
    mechanism_state(
        assembly,
        "ship_catch_high",
        carriage_lift=15000.0,
        chopstick_spread=26.0,
        trolley_port_slide=0.0,
        trolley_starboard_slide=0.0,
        sqd_swing=-130.0,
    )

    # --- Operational Configuration Sequences (playable motions in CAD Viewer & GLB) ---
    # Sequence 1: Iconic Super Heavy mid-air catch, precision trolley centering & OLM seating
    configuration_sequence(
        assembly,
        "booster_catch_and_mount",
        [
            (0.0, "catch_ready"),
            (2.2, {
                "carriage_lift": -20000.0,
                "chopstick_spread": 0.0,
                "trolley_port_slide": 1800.0,
                "trolley_starboard_slide": 1800.0,
                "sqd_swing": -130.0,
            }),
            (4.2, "booster_caught"),
            (7.2, {
                "carriage_lift": -26000.0,
                "chopstick_spread": 0.0,
                "trolley_port_slide": 0.0,
                "trolley_starboard_slide": 0.0,
                "sqd_swing": -130.0,
            }),
            (9.2, {
                "carriage_lift": -26000.0,
                "chopstick_spread": 22.0,
                "trolley_port_slide": 0.0,
                "trolley_starboard_slide": 0.0,
                "sqd_swing": -130.0,
            }),
            (11.5, "catch_ready"),
        ],
    )

    # Sequence 2: Full launch cycle — unclamp Ship, retract SQD to clear carriage descent, launch & catch ready
    configuration_sequence(
        assembly,
        "full_launch_sequence",
        [
            (0.0, "ship_stacking"),
            (2.0, {
                "carriage_lift": 0.0,
                "chopstick_spread": 34.0,
                "trolley_port_slide": 0.0,
                "trolley_starboard_slide": 0.0,
                "sqd_swing": -130.0,
            }),
            (5.5, {
                "carriage_lift": -50000.0,
                "chopstick_spread": 34.0,
                "trolley_port_slide": 0.0,
                "trolley_starboard_slide": 0.0,
                "sqd_swing": -130.0,
            }),
            (7.5, "launch_ready"),
            (9.5, "liftoff_clear"),
            (12.5, "catch_ready"),
        ],
    )

    bb = assembly.bounding_box()
    assert abs(bb.min.Z) < 1.0, f"Expected Pad base on Z=0, got {bb.min.Z}"
    assert abs(bb.max.Z - S.TOWER_MAST_Z_TOP) < 5.0, f"Expected spire tip {S.TOWER_MAST_Z_TOP}, got {bb.max.Z}"
    return assembly


if __name__ == "__main__":
    mechazilla()
