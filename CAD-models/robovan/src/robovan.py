"""Aura-20 Futuristic Autonomous 20-Passenger Robovan — Root Assembly & Kinematics.

Combines all six engineered subsystems into one interactive, zero-interference
parametric assembly:
  - EV Skateboard Chassis, Venturi Diffusers & Inverted Portal 4WD Axles
  - Four Articulated Directional Aero-Turbine Wheels (coupled drive rotation)
  - Sculpted Organic-Aero Body, Champagne-Titanium Exoskeleton & Autonomous LiDAR Pods
  - Wraparound Smoked-Sapphire Panoramic Glazing & Overhead Skylight
  - Articulated Bi-Parting Panoramic Pocket Sliding Doors & Deployable ADA Ramp
  - 20-Passenger Architectural Lounge Interior with Oak Deck & Holographic Totem

Interactive poses in the CAD Viewer:
  - driving      : Doors closed, ramp stowed (default / as-built)
  - door_preview : Doors half-open (410 mm), ramp half-deployed (330 mm)
  - boarding     : Doors fully retracted into pockets (820 mm), ADA ramp extended (660 mm)
  - boarding_cycle : 7-second passenger stop configuration sequence
"""

import build123d as bd
from cad import model
from cad.build123d import (
    animation,
    configuration_sequence,
    gear_pair,
    mechanism_state,
    rack_and_pinion_pair,
)

from body import body
from chassis import chassis
from doors import boarding_ramp, door_front, door_rear
from glazing import glazing
from interior import interior
from spec import (
    AXLE_X,
    DOOR_TRAVEL,
    RAMP_TRAVEL,
    TIRE_RADIUS,
    WHEEL_CENTER_Y,
)
from wheels import aero_wheel


@model
def aura_20_robovan():
    """Complete Aura-20 Futuristic 20-Passenger Autonomous Robovan Assembly."""
    ch = chassis().shape
    bd_shell = body().shape
    gl = glazing().shape
    cabin = interior().shape
    wheel_proto = aero_wheel().shape
    d_front = door_front().shape
    d_rear = door_rear().shape
    ramp = boarding_ramp().shape

    # ------------------------------------------------------------------
    # 1. Place and articulate the 4 Directional Aero-Turbine Wheels
    #    (+angle about +Y rolls forward toward +X)
    # ------------------------------------------------------------------
    wheels = []
    wheel_specs = (
        ("wheel_front_right", AXLE_X, -WHEEL_CENTER_Y, 0.0),
        ("wheel_front_left", AXLE_X, WHEEL_CENTER_Y, 180.0),
        ("wheel_rear_right", -AXLE_X, -WHEEL_CENTER_Y, 0.0),
        ("wheel_rear_left", -AXLE_X, WHEEL_CENTER_Y, 180.0),
    )
    for w_name, wx, wy, yaw in wheel_specs:
        w = bd.Pos(wx, wy, TIRE_RADIUS) * bd.Rot(0, 0, yaw) * wheel_proto
        w.label = w_name
        ax = bd.Axis((wx, wy, TIRE_RADIUS), (0, 1, 0))
        j = bd.RevoluteJoint(w_name, ch, axis=ax, angular_range=(-720, 720))
        bd.RigidJoint(w_name, w, j.location)
        j.connect_to(w.joints[w_name], angle=0)
        wheels.append(w)

    # ------------------------------------------------------------------
    # 2. Articulate Bi-Parting Panoramic Pocket Sliding Doors (+/-X)
    #    Coupled through a virtual drive pinion (`doors`: 0=closed .. 100=open)
    # ------------------------------------------------------------------
    slide_f_pos = (0.0, -1100.0, 1290.0)
    jf = bd.LinearJoint(
        "door_front_slide",
        ch,
        axis=bd.Axis(slide_f_pos, (1, 0, 0)),
        linear_range=(0, DOOR_TRAVEL),
    )
    bd.RigidJoint("door_front_slide", d_front, bd.Location(slide_f_pos))
    jf.connect_to(d_front.joints["door_front_slide"], position=0)

    jr = bd.LinearJoint(
        "door_rear_slide",
        ch,
        axis=bd.Axis(slide_f_pos, (-1, 0, 0)),
        linear_range=(0, DOOR_TRAVEL),
    )
    bd.RigidJoint("door_rear_slide", d_rear, bd.Location(slide_f_pos))
    jr.connect_to(d_rear.joints["door_rear_slide"], position=0)

    # Reference pinion coupling both door leaves smoothly together (0..100%)
    bd.RevoluteJoint(
        "door_drive_pinion",
        ch,
        axis=bd.Axis((0.0, -1100.0, 2230.0), (0, 1, 0)),
        angular_range=(0, 100),
    )

    # ------------------------------------------------------------------
    # 3. Articulate Deployable ADA Low-Floor Boarding Ramp (-Y)
    # ------------------------------------------------------------------
    ramp_pos = (0.0, -650.0, 320.0)
    j_ramp = bd.LinearJoint(
        "ramp_extend",
        ch,
        axis=bd.Axis(ramp_pos, (0, -1, 0)),
        linear_range=(0, RAMP_TRAVEL),
    )
    bd.RigidJoint("ramp_extend", ramp, bd.Location(ramp_pos))
    j_ramp.connect_to(ramp.joints["ramp_extend"], position=0)

    # Assemble root compound (all joints connected before Compound construction)
    robovan = bd.Compound(
        children=[
            ch,
            bd_shell,
            gl,
            cabin,
            *wheels,
            d_front,
            d_rear,
            ramp,
        ],
        label="aura_20_robovan",
    )

    # ------------------------------------------------------------------
    # 4. Couplings, Mechanism States, Boarding Sequence & GLB Showcase
    # ------------------------------------------------------------------
    gear_pair(
        robovan,
        "drive_wheels",
        wheel_front_right=1.0,
        wheel_front_left=1.0,
        wheel_rear_right=1.0,
        wheel_rear_left=1.0,
    )
    rack_and_pinion_pair(
        robovan,
        "doors",
        door_drive_pinion=1.0,
        door_front_slide=DOOR_TRAVEL / 100.0,
        door_rear_slide=DOOR_TRAVEL / 100.0,
    )

    mechanism_state(robovan, "driving", doors=0, ramp_extend=0, drive_wheels=0)
    mechanism_state(robovan, "door_preview", doors=50, ramp_extend=330, drive_wheels=0)
    mechanism_state(
        robovan, "boarding", doors=100, ramp_extend=RAMP_TRAVEL, drive_wheels=0
    )

    configuration_sequence(
        robovan,
        "boarding_cycle",
        [
            (0.0, {"doors": 0, "ramp_extend": 0, "drive_wheels": -180}),
            (1.2, {"doors": 0, "ramp_extend": 0, "drive_wheels": 0}),
            (2.6, {"doors": 100, "ramp_extend": RAMP_TRAVEL, "drive_wheels": 0}),
            (4.4, {"doors": 100, "ramp_extend": RAMP_TRAVEL, "drive_wheels": 0}),
            (5.8, {"doors": 0, "ramp_extend": 0, "drive_wheels": 0}),
            (7.0, {"doors": 0, "ramp_extend": 0, "drive_wheels": 180}),
        ],
    )

    # Exportable GLB showcase animation: glides doors & ramp open while gently lifting roof canopy to reveal lounge!
    show = animation(robovan, "lounge_reveal", duration=7.0)
    show.pose(
        at={
            0.0: "driving",
            1.8: "boarding",
            5.2: "boarding",
            7.0: "driving",
        }
    )

    # Quantitative geometry assertions directly inside the model body
    bb = robovan.bounding_box()
    assert abs(bb.min.Z) < 0.5, f"Tires must rest on Z=0 road plane, got min Z={bb.min.Z}"
    assert 7380.0 <= bb.size.X <= 7440.0, f"Unexpected length: {bb.size.X}"
    assert 2380.0 <= bb.size.Y <= 2430.0, f"Unexpected width: {bb.size.Y}"
    assert 2580.0 <= bb.size.Z <= 2650.0, f"Unexpected height: {bb.size.Z}"

    return robovan


if __name__ == "__main__":
    aura_20_robovan()
