"""SpaceX Raptor 3 (Sea Level) Rocket Engine for Starship — Root Parametric Assembly.

Full-scale (1:1, mm, +Z up) parametric CAD assembly of SpaceX's third-generation
Full-Flow Staged Combustion (FFSC) methalox sea-level engine:
  - Overall Envelope : 1,300 mm exit OD x 3,100 mm height
  - Expansion Ratio  : ~34.4:1 (212 mm throat ID -> 1,244 mm exit ID, Rao parabolic bell)
  - Architecture     : Regeneratively-cooled GRCop-42 inner liner + monolithic SX500 superalloy
                       jacket, 61-element coaxial gas-gas main injector, coaxial LOX turbopump
                       and side-mounted CH4 turbopump with internalized/flush manifolds, armored
                       avionics controller pod, 2-DOF Ti-6Al-4V Cardan gimbal (+/-15 deg), and
                       dual orthogonal Starship electromechanical TVC linear actuators.
  - Kinematics       : Articulated 2-DOF Cardan gimbal + analytically synchronized 3-DOF TVC
                       actuators with named states (neutral, pitch_pos/neg, yaw_pos/neg,
                       starship_flip) and a 48-waypoint 'gimbal_wiggle' pre-flight TVC sweep.
"""

from __future__ import annotations

import math

import build123d as bd
from cad import model
from cad.build123d import animation, configuration_sequence, mechanism_state

import specs
from chamber import chamber
from gimbal_tvc import (
    build_engine_thrust_saddle,
    build_gimbal_cardan_ring,
    build_thrust_puck_adapter,
    build_tvc_actuator_parts,
)
from nozzle import nozzle
from turbopumps import turbopumps


def _gimbal_wiggle_waypoints() -> list[tuple[float, dict[str, float]]]:
    """Generate 49 analytically solved waypoints for an 8-second Starship Raptor TVC pre-flight check.

    Profile:
      0.0 - 1.5 s : Neutral -> +12 deg Pitch
      1.5 - 3.5 s : Smooth 360-deg circular 10 deg coning sweep around the gimbal axis
      3.5 - 5.5 s : Star-point Starship belly-flop flip deflection (+14 deg pitch, -8 deg yaw)
      5.5 - 7.0 s : Counter-deflection (-10 deg pitch, +10 deg yaw)
      7.0 - 8.0 s : Return cleanly to neutral (0, 0)
    """
    n_steps = 48
    duration = 8.0
    waypoints: list[tuple[float, dict[str, float]]] = []

    def _lerp(a: float, b: float, s: float) -> float:
        e = 3.0 * s * s - 2.0 * s * s * s
        return a + (b - a) * e

    for i in range(n_steps + 1):
        t = duration * (i / n_steps)
        if t <= 1.5:
            s = t / 1.5
            pitch, yaw = _lerp(0.0, 10.0, s), 0.0
        elif t <= 4.5:
            ang = 2.0 * math.pi * ((t - 1.5) / 3.0)
            pitch = 10.0 * math.cos(ang)
            yaw = 10.0 * math.sin(ang)
        elif t <= 6.0:
            s = (t - 4.5) / 1.5
            pitch = _lerp(10.0, 14.0, s)
            yaw = _lerp(0.0, -8.0, s)
        elif t <= 7.0:
            s = (t - 6.0) / 1.0
            pitch = _lerp(14.0, -8.0, s)
            yaw = _lerp(-8.0, 8.0, s)
        else:
            s = (t - 7.0) / 1.0
            pitch = _lerp(-8.0, 0.0, s)
            yaw = _lerp(8.0, 0.0, s)

        waypoints.append((round(t, 4), specs.solve_tvc_pose(pitch, yaw)))
    return waypoints


@model
def raptor3_sea_level():
    """Complete SpaceX Raptor 3 (Sea Level) Starship Rocket Engine Assembly."""
    # Child propulsion subsystem models (each keeps its own document & id)
    nozzle_shape = nozzle().shape
    chamber_shape = chamber().shape
    turbopumps_shape = turbopumps().shape

    # Gimbal thrust mount & dual electromechanical TVC actuator components (built in world frame)
    adapter = build_thrust_puck_adapter()
    cardan = build_gimbal_cardan_ring()
    saddle = build_engine_thrust_saddle()
    p_yoke, p_cyl, p_rod = build_tvc_actuator_parts("pitch")
    y_yoke, y_cyl, y_rod = build_tvc_actuator_parts("yaw")

    # Rigid moving engine core sub-assembly (moves as one rigid body under gimbal_pitch)
    engine_core = bd.Compound(
        children=[saddle, turbopumps_shape, chamber_shape, nozzle_shape],
        label="engine_core",
    )

    # --- 1. Central 2-DOF Cardan Universal Gimbal Kinematics ---
    g_origin = (0.0, 0.0, specs.Z_GIMBAL_CENTER)
    g_max = float(specs.GIMBAL_MAX_DEG)

    # Vehicle thrust_puck_adapter (ground) -> gimbal_cardan_ring (yaw about Y)
    j_yaw = bd.RevoluteJoint(
        "gimbal_yaw",
        adapter,
        axis=bd.Axis(g_origin, (0, 1, 0)),
        angular_range=(-g_max, g_max),
    )
    bd.RigidJoint("gimbal_yaw", cardan, j_yaw.location)
    j_yaw.connect_to(cardan.joints["gimbal_yaw"], angle=0.0)

    # gimbal_cardan_ring -> engine_core (pitch about X)
    j_pitch = bd.RevoluteJoint(
        "gimbal_pitch",
        cardan,
        axis=bd.Axis(g_origin, (1, 0, 0)),
        angular_range=(-g_max, g_max),
    )
    bd.RigidJoint("gimbal_pitch", engine_core, j_pitch.location)
    j_pitch.connect_to(engine_core.joints["gimbal_pitch"], angle=0.0)

    # --- 2. Dual Electromechanical TVC Actuator 3-DOF Chains (Ground -> Yoke -> Cylinder -> Rod) ---
    tvc_groups = []
    for side, yoke, cyl, rod in (
        ("pitch", p_yoke, p_cyl, p_rod),
        ("yaw", y_yoke, y_cyl, y_rod),
    ):
        p_up, et, er, ez0, _ = specs.tvc_local_basis(side)

        # Swivel A: thrust_puck_adapter -> yoke about horizontal tangent axis et
        j_a = bd.RevoluteJoint(
            f"tvc_{side}_swivel_a",
            adapter,
            axis=bd.Axis(p_up, et),
            angular_range=(-25.0, 25.0),
        )
        bd.RigidJoint(f"tvc_{side}_swivel_a", yoke, j_a.location)
        j_a.connect_to(yoke.joints[f"tvc_{side}_swivel_a"], angle=0.0)

        # Swivel B: yoke -> cylinder about radial-Z orthogonal axis er
        j_b = bd.RevoluteJoint(
            f"tvc_{side}_swivel_b",
            yoke,
            axis=bd.Axis(p_up, er),
            angular_range=(-25.0, 25.0),
        )
        bd.RigidJoint(f"tvc_{side}_swivel_b", cyl, j_b.location)
        j_b.connect_to(cyl.joints[f"tvc_{side}_swivel_b"], angle=0.0)

        # Linear Stroke: cylinder -> rod along actuator axis ez0 (RigidJoint at p_up, no rotation!)
        j_s = bd.LinearJoint(
            f"tvc_{side}_stroke",
            cyl,
            axis=bd.Axis(p_up, ez0),
            linear_range=(-160.0, 160.0),
        )
        bd.RigidJoint(f"tvc_{side}_stroke", rod, bd.Location(p_up))
        j_s.connect_to(rod.joints[f"tvc_{side}_stroke"], position=0.0)

        tvc_groups.append(bd.Compound(children=[yoke, cyl, rod], label=f"tvc_{side}"))

    assembly = bd.Compound(
        children=[adapter, cardan, engine_core] + tvc_groups,
        label="raptor3_sea_level",
    )

    # Verify top-level real-world envelope dimensions (1300 x 1300 x 3100 mm)
    bb = assembly.bounding_box()
    assert abs(bb.size.X - specs.EXIT_DIAMETER) < 0.5, f"Engine X envelope mismatch: {bb.size}"
    assert abs(bb.size.Y - specs.EXIT_DIAMETER) < 0.5, f"Engine Y envelope mismatch: {bb.size}"
    assert abs(bb.size.Z - specs.TOTAL_HEIGHT) < 0.5, f"Engine Z height mismatch: {bb.size}"

    # --- 3. Analytically Synchronized Named Mechanism States ---
    mechanism_state(assembly, "neutral", **specs.solve_tvc_pose(0.0, 0.0))
    mechanism_state(assembly, "pitch_pos", **specs.solve_tvc_pose(12.0, 0.0))
    mechanism_state(assembly, "pitch_neg", **specs.solve_tvc_pose(-12.0, 0.0))
    mechanism_state(assembly, "yaw_pos", **specs.solve_tvc_pose(0.0, 12.0))
    mechanism_state(assembly, "yaw_neg", **specs.solve_tvc_pose(0.0, -12.0))
    mechanism_state(assembly, "starship_flip", **specs.solve_tvc_pose(14.0, -8.0))

    # --- 4. Pre-Flight TVC Gimbal Check Sequence ('gimbal_wiggle') ---
    configuration_sequence(
        assembly,
        "gimbal_wiggle",
        _gimbal_wiggle_waypoints(),
        ease="linear",
    )

    # --- 5. GLB Exploded Showcase Animation ---
    show = animation(assembly, "exploded_showcase", duration=6.0)
    show.translation("thrust_puck_adapter", by=(0, 0, 420), start=0.5, end=2.5)
    show.translation("gimbal_cardan_ring", by=(0, 0, 260), start=0.5, end=2.5)
    show.translation("tvc_pitch", by=(-220, 220, 200), start=0.7, end=2.7)
    show.translation("tvc_yaw", by=(-220, -220, 200), start=0.7, end=2.7)
    show.translation("engine_core/turbopumps", by=(0, 0, 140), start=0.8, end=2.8)
    show.translation("engine_core/nozzle", by=(0, 0, -340), start=0.8, end=2.8)
    # Reassemble smoothly
    show.translation("thrust_puck_adapter", by=(0, 0, -420), start=3.5, end=5.5)
    show.translation("gimbal_cardan_ring", by=(0, 0, -260), start=3.5, end=5.5)
    show.translation("tvc_pitch", by=(220, -220, -200), start=3.3, end=5.3)
    show.translation("tvc_yaw", by=(220, 220, -200), start=3.3, end=5.3)
    show.translation("engine_core/turbopumps", by=(0, 0, -140), start=3.2, end=5.2)
    show.translation("engine_core/nozzle", by=(0, 0, 340), start=3.2, end=5.2)

    return assembly


if __name__ == "__main__":
    raptor3_sea_level()
