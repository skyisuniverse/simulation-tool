"""Integrated Starship Heatshield Servicing Drone (SHSD-01 "TileHawk").

Complete articulated 3D CAD assembly combining:
- Central carbon-fiber & CNC 7075 aluminum monocoque chassis, SpaceX-white avionics
  canopy, forward TPS stereo/thermal inspection bar, 360° LiDAR mast, dual RTK
  localization antennas, twin hot-swap finned batteries, aft brushless vacuum pump
  with twin carbon-wrapped vacuum accumulator tanks & blue solenoid manifold, swept
  thruster booms with harmonic tilt drives, and twin carbon landing skids.
- 4 Coaxial Shrouded Tilting Ducted-Fan Propulsion Pods (8 counter-rotating rotors),
  coupled synchronously via `thrust_tilt` (-25° wall-pressing to +15° reverse).
- 4 Articulated Telescoping Vacuum-Anchor Perching Outriggers with compliant gimbal
  suction pads angled to match Starship's curved R=4500 mm barrel, coupled via
  `perch_deploy` (-1.0 flight retracted to 0.0 wall perched).
- Underslung 4-Tile Hexagonal TPS Cassette Magazine & Motorized Handover Shuttle
  (`tile_shuttle`, 0..375 mm slide forward to present fresh tiles to the arm).
- 5-DOF Precision Tile-Servicing Robotic Manipulator Arm (`arm_yaw`, `arm_shoulder`,
  `arm_elbow`, `arm_wrist_pitch`, `arm_wrist_roll`) with Multi-Mode Hex End-Effector
  (3 silicone vacuum cups, 3 coupled titanium edge-pry claws via `gripper_claws`,
  6-axis force/torque sensor, alignment camera & pin-cleaning air-knife nozzle).
"""

from __future__ import annotations

import build123d as bd
from cad import model
from cad.build123d import (
    configuration_sequence,
    free,
    gear_pair,
    mechanism_state,
    rack_and_pinion_pair,
)

from chassis import drone_chassis
from lib.specs import (
    ARM_SHOULDER_Z,
    HULL_WALL_Y,
    MAG_SHUTTLE_STROKE,
    MAG_TILE_TOP_Z,
    MAG_Y_PICK,
    PERCH_STROKE,
    POD_TILT_RANGE,
    POD_X,
    POD_Y_AFT,
    POD_Y_FORE,
    POD_Z,
    perch_leg_endpoints,
    solve_arm_ik,
)
from manipulator import servicing_manipulator
from perch_legs import make_perch_leg_pair
from propulsion import thruster_nacelle
from tile_magazine import tile_magazine


@model
def starship_tps_drone():
    """Complete articulated SpaceX Starship Heatshield Servicing Drone (SHSD-01)."""
    # 1. Ground Airframe Chassis (child model)
    chassis = drone_chassis().shape
    chassis.label = "chassis"

    # 2. Four Coaxial Tilting Ducted-Fan Propulsion Pods (reusing instanced nacelle shape)
    nacelle_proto = thruster_nacelle().shape
    pod_specs = [
        ("pod_fore_port", -POD_X, POD_Y_FORE, 180.0),
        ("pod_fore_stbd", POD_X, POD_Y_FORE, 0.0),
        ("pod_aft_port", -POD_X, POD_Y_AFT, 180.0),
        ("pod_aft_stbd", POD_X, POD_Y_AFT, 0.0),
    ]
    pods: list[bd.Shape] = []
    pod_tilt_joints: dict[str, float] = {}
    as_built_tilt = -18.0  # wall-pressing vector angle in hero perched state

    for pname, px, py, rot_z in pod_specs:
        pod = bd.Pos(px, py, POD_Z) * bd.Rot(0, 0, rot_z) * nacelle_proto
        pod.label = pname
        jname = f"{pname}_tilt"
        hinge = bd.RevoluteJoint(
            jname,
            chassis,
            axis=bd.Axis((px, py, POD_Z), (1.0, 0.0, 0.0)),
            angular_range=POD_TILT_RANGE,
        )
        bd.RigidJoint(jname, pod, hinge.location)
        hinge.connect_to(pod.joints[jname], angle=as_built_tilt)
        pods.append(pod)
        pod_tilt_joints[jname] = 1.0

    # 3. Four Articulated Vacuum-Anchor Perching Outriggers (coupled via `perch_deploy`)
    perch_outers: list[bd.Shape] = []
    perch_sliders: list[bd.Shape] = []
    perch_slide_ratios: dict[str, float] = {}

    for leg_name, p0, p1 in perch_leg_endpoints():
        outer, slider, axis_dir = make_perch_leg_pair(leg_name, p0, p1)
        jname = f"{leg_name}_slide"
        slide = bd.LinearJoint(
            jname,
            outer,
            axis=bd.Axis(p0, axis_dir),
            linear_range=(-PERCH_STROKE, 0.0),
        )
        bd.RigidJoint(jname, slider, bd.Location(p0))
        slide.connect_to(slider.joints[jname], position=0.0)  # as-built: fully deployed!
        perch_outers.append(outer)
        perch_sliders.append(slider)
        perch_slide_ratios[jname] = PERCH_STROKE  # coupling: 0.0 = perched, -1.0 = retracted!

    # Reference pinion for synchronous 4-leg telescoping actuation
    bd.RevoluteJoint(
        "perch_deploy_pinion",
        chassis,
        axis=bd.Axis((0.0, 206.0, 20.0), (0.0, 1.0, 0.0)),
        angular_range=(-200.0, 200.0),
    )

    # 4. Underslung 4-Tile Hex Magazine & Handover Shuttle (child model with `tile_shuttle` joint)
    magazine = tile_magazine().shape
    magazine.label = "tile_magazine"

    # 5. 5-DOF Precision Tile-Servicing Manipulator Arm & Multi-Mode Hex End-Effector
    # (child model with `arm_yaw`..`arm_wrist_roll` and `gripper_claws` coupling)
    manipulator = servicing_manipulator().shape
    manipulator.label = "servicing_manipulator"

    drone = bd.Compound(
        children=[
            chassis,
            *pods,
            *perch_outers,
            *perch_sliders,
            magazine,
            manipulator,
        ],
        label="starship_tps_drone",
    )

    # Declare synchronous couplings
    gear_pair(drone, "thrust_tilt", **pod_tilt_joints)
    rack_and_pinion_pair(drone, "perch_deploy", perch_deploy_pinion=180.0, **perch_slide_ratios)

    # Compute exact IK poses for all operational states
    sz = ARM_SHOULDER_Z
    s_inst = solve_arm_ik(HULL_WALL_Y - 0.3, sz, 0.0)         # suction platen 0.3 mm to wall Y=740
    s_retr = solve_arm_ik(HULL_WALL_Y - 140.0, sz, 0.0)       # 140 mm pull-back off pins
    s_ready = solve_arm_ik(HULL_WALL_Y - 190.0, sz + 25.0, 0.0)  # perched inspection standoff
    s_pick = solve_arm_ik(MAG_Y_PICK, MAG_TILE_TOP_Z + 0.4, -90.0)  # grab fresh tile off shuttle

    # Register named operational mechanism states
    # Note: thrust_tilt coupling value is delta from as-built (-18 deg):
    #   thrust_tilt = 0.0  -> -18 deg (wall-pressing)
    #   thrust_tilt = +18.0 -> 0 deg (level hover/cruise)
    #   thrust_tilt = -7.0  -> -25 deg (maximum wall-push preload)
    mechanism_state(
        drone,
        "wall_install",
        thrust_tilt=0.0,        # -18 deg wall preload
        perch_deploy=0.0,       # legs extended against Starship hull
        tile_shuttle=0.0,       # shuttle stowed
        arm_yaw=0.0,
        arm_shoulder=s_inst[0],
        arm_elbow=s_inst[1],
        arm_wrist_pitch=s_inst[2],
        arm_wrist_roll=0.0,
        gripper_claws=0.0,      # vacuum seating / jaws open
    )
    mechanism_state(
        drone,
        "tile_extract",
        thrust_tilt=4.0,        # -14 deg gentle hold
        perch_deploy=0.0,
        tile_shuttle=0.0,
        arm_yaw=0.0,
        arm_shoulder=s_inst[0],
        arm_elbow=s_inst[1],
        arm_wrist_pitch=s_inst[2],
        arm_wrist_roll=0.0,
        gripper_claws=1.0,      # 3 titanium edge-pry claws clamped on broken tile!
    )
    mechanism_state(
        drone,
        "wall_retract",
        thrust_tilt=6.0,        # -12 deg hold
        perch_deploy=0.0,
        tile_shuttle=0.0,
        arm_yaw=0.0,
        arm_shoulder=s_retr[0],
        arm_elbow=s_retr[1],
        arm_wrist_pitch=s_retr[2],
        arm_wrist_roll=0.0,
        gripper_claws=1.0,
    )
    mechanism_state(
        drone,
        "wall_perch",
        thrust_tilt=0.0,        # -18 deg wall hold
        perch_deploy=0.0,
        tile_shuttle=0.0,
        arm_yaw=0.0,
        arm_shoulder=s_ready[0],
        arm_elbow=s_ready[1],
        arm_wrist_pitch=s_ready[2],
        arm_wrist_roll=0.0,
        gripper_claws=0.0,
    )
    mechanism_state(
        drone,
        "tile_pick",
        thrust_tilt=4.0,        # -14 deg wall hold while picking fresh tile
        perch_deploy=0.0,
        tile_shuttle=MAG_SHUTTLE_STROKE,  # shuttle extended forward +375 mm
        arm_yaw=0.0,
        arm_shoulder=s_pick[0],
        arm_elbow=s_pick[1],
        arm_wrist_pitch=s_pick[2],
        arm_wrist_roll=0.0,
        gripper_claws=1.0,      # gripping fresh spare tile from shuttle cradle!
    )
    mechanism_state(
        drone,
        "flight_cruise",
        thrust_tilt=18.0,       # 0 deg vertical level hover/cruise
        perch_deploy=-1.0,      # perch legs retracted -175 mm for flight
        tile_shuttle=0.0,
        arm_yaw=0.0,
        arm_shoulder=62.0,
        arm_elbow=-130.0,
        arm_wrist_pitch=68.0,
        arm_wrist_roll=0.0,
        gripper_claws=0.0,
    )

    # Full autonomous tile-servicing configuration sequence (12 s loop)
    configuration_sequence(
        drone,
        "service_cycle",
        [
            (0.0, "flight_cruise"),
            (2.0, "wall_perch"),
            (4.2, "tile_pick"),
            (6.4, "wall_retract"),
            (8.2, "wall_install"),
            (9.8, "wall_perch"),
            (12.0, "flight_cruise"),
        ],
    )

    free(drone)
    return drone


if __name__ == "__main__":
    starship_tps_drone()
