"""Root assembly for the Thor-class Edge AI GPU Developer Kit with articulated cooling fan and debug cap."""

import build123d as bd
from cad import model
from cad.build123d import animation, configuration_sequence, mechanism_state

import specs as S
from carrier_board import carrier_board
from compute_module import compute_module
from lower_chassis import lower_chassis
from thermal_system import cooling_fan_rotor, thermal_system
from upper_shell import debug_cap, upper_shell


@model
def ai_gpu_thor():
    """Complete Thor-class Edge AI GPU assembly (243.2 x 112.4 x 56.9 mm)."""
    chassis = lower_chassis().shape
    carrier = carrier_board().shape
    som = compute_module().shape
    thermal = thermal_system().shape
    rotor = cooling_fan_rotor().shape
    shell = upper_shell().shape
    cap = debug_cap().shape

    # Kinematic Joint 1: Rotating 9-blade axial cooling fan rotor inside stationary thermal shroud
    fan_axis = bd.Axis((S.FAN_X_CENTER, S.FAN_Y_CENTER, 46.2), (0, 0, 1))
    fan_joint = bd.RevoluteJoint("fan_spin", thermal, axis=fan_axis, angular_range=(-360.0, 360.0))
    bd.RigidJoint("fan_spin", rotor, fan_joint.location)
    fan_joint.connect_to(rotor.joints["fan_spin"], angle=0.0)

    # Kinematic Joint 2: Removable bead-blasted silver Debug Cap sliding vertically to reveal Debug USB-C & thumbscrews
    cap_axis = bd.Axis((94.0, 0.0, 50.0), (0, 0, 1))
    cap_joint = bd.LinearJoint("debug_cap_lift", shell, axis=cap_axis, linear_range=(0.0, 48.0))
    bd.RigidJoint("debug_cap_lift", cap, bd.Location(cap_axis.position))
    cap_joint.connect_to(cap.joints["debug_cap_lift"], position=0.0)

    assembly = bd.Compound(
        children=[chassis, carrier, som, thermal, rotor, shell, cap],
        label="ai_gpu_thor",
    )

    # Verify outer physical envelope matches Thor-class specification (243.2 x 112.4 x 56.9 mm)
    bb = assembly.bounding_box()
    assert abs(bb.size.X - S.LENGTH) < 0.15, f"Length mismatch: {bb.size.X}"
    assert abs(bb.size.Y - S.WIDTH) < 0.15, f"Width mismatch: {bb.size.Y}"
    assert abs(bb.size.Z - S.HEIGHT) < 0.15, f"Height mismatch: {bb.size.Z}"

    # Named mechanism states for live viewer inspection
    mechanism_state(assembly, "closed", debug_cap_lift=0.0, fan_spin=0.0)
    mechanism_state(assembly, "debug_open", debug_cap_lift=44.0, fan_spin=120.0)

    # Interactive motion sequence: lift debug cap while spinning cooling fan
    configuration_sequence(
        assembly,
        "service_inspect",
        [
            (0.0, {"debug_cap_lift": 0.0, "fan_spin": 0.0}),
            (1.5, {"debug_cap_lift": 44.0, "fan_spin": 180.0}),
            (3.0, {"debug_cap_lift": 44.0, "fan_spin": 360.0}),
            (4.5, {"debug_cap_lift": 0.0, "fan_spin": 360.0}),
        ],
    )

    # Showcase explode animation for GLB exports
    show = animation(assembly, "exploded_showcase", duration=6.0)
    show.translation("upper_shell", by=(0, 0, 62), start=0.5, end=2.2)
    show.translation("debug_cap", by=(0, 0, 86), start=0.5, end=2.2)
    show.translation("cooling_fan_rotor", by=(0, 0, 46), start=0.8, end=2.4)
    show.translation("thermal_system", by=(0, 0, 32), start=1.0, end=2.6)
    show.translation("compute_module", by=(0, 0, 16), start=1.2, end=2.8)
    show.translation("lower_chassis", by=(0, 0, -24), start=1.2, end=2.8)
    show.translation("upper_shell", by=(0, 0, -62), start=4.0, end=5.5)
    show.translation("debug_cap", by=(0, 0, -86), start=4.0, end=5.5)
    show.translation("cooling_fan_rotor", by=(0, 0, -46), start=4.0, end=5.5)
    show.translation("thermal_system", by=(0, 0, -32), start=4.0, end=5.5)
    show.translation("compute_module", by=(0, 0, -16), start=4.0, end=5.5)
    show.translation("lower_chassis", by=(0, 0, 24), start=4.0, end=5.5)

    return assembly


if __name__ == "__main__":
    ai_gpu_thor()
