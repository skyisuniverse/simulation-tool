"""Root Assembly: HELIOS-F3 Direct Fusion Drive Engine for SpaceX Starship Block 3.

Composes all 8 engineering stations into the complete 100 MWth D-He3 Field-Reversed
Configuration Direct Fusion Drive (FRC-DFD):
- Station 7: Starship Block 3 Thrust-Puck Adapter & Cryo QD Manifolds (Z = 4,700..5,400)
- Station 6: 3-Layer Tungsten / B4C-LiH / Ti Radiation Shadow Shield (Z = 4,340..4,700)
- Station 5: 3x Closed-Cycle He-Xe Brayton Turbines, 3x RF PPUs & 3x 20 K Cryocoolers
- Station 4: Gas-Box Propellant Swirl Plenum & 14 T Forward Mirror Plug Coil
- Station 3: FRC First-Wall Blanket, Dielectric RF Window, 4x RMF Saddle Antennas & 4x HTS Solenoids
- Station 2: 12 T Aft Mirror Throat Coil, Aft Nozzle Structural Ring & 6x Axial Load Columns
- Station 1: 3x Expanding HTS Nozzle Coils (2.68-3.92 m), Swept Aero-Truss, C-C Bell & 6x M-TVC Pods
- Station 8: 3x Coupled Articulated C-C Heat-Pipe Radiator Wings (0 deg stowed -> 88 deg deployed).
"""

import math

import build123d as bd
from cad import model
from cad.build123d import (
    animation,
    configuration_sequence,
    gear_pair,
    mechanism_state,
    posed,
)

import spec
from fusion_chamber import fusion_chamber
from magnet_cage import magnet_cage
from magnetic_nozzle import magnetic_nozzle
from power_core import power_core
from thermal_radiators import radiator_wing
from thrust_interface import thrust_interface


@model
def helios_f3_engine():
    """Complete HELIOS-F3 Direct Fusion Drive with coupled articulated radiator wings."""
    ti = thrust_interface().shape
    pc = power_core().shape
    fc = fusion_chamber().shape
    mc = magnet_cage().shape
    mn = magnetic_nozzle().shape
    wing_proto = radiator_wing().shape

    engine_core = bd.Compound(
        children=[ti, pc, fc, mc, mn],
        label="engine_core",
    )

    wings = []
    for idx, ang in enumerate(spec.RADIATOR_ANGLES_DEG, start=1):
        wing = bd.Rot(0, 0, ang) * wing_proto
        wing.label = f"radiator_wing_{idx}"

        hx, hy = spec.polar_xy(spec.RADIATOR_HINGE_R, ang)
        rad = math.radians(ang)
        # Tangential axis: right-hand positive angle swings stowed +Z outward radially
        axis_dir = (-math.sin(rad), math.cos(rad), 0.0)
        hinge_axis = bd.Axis((hx, hy, spec.RADIATOR_HINGE_Z), axis_dir)

        jname = f"radiator_{idx}"
        j = bd.RevoluteJoint(
            jname,
            engine_core,
            axis=hinge_axis,
            angular_range=(0.0, spec.RADIATOR_DEPLOY_MAX_DEG),
        )
        bd.RigidJoint(jname, wing, j.location)
        j.connect_to(wing.joints[jname], angle=0.0)
        wings.append(wing)

    assembly = bd.Compound(
        children=[engine_core, *wings],
        label="helios_f3_engine",
    )

    # Couple all 3 radiator wing hinges into a single synchronized deployment control (0 -> 1)
    gear_pair(
        assembly,
        "radiator_deploy",
        radiator_1=spec.RADIATOR_DEPLOY_MAX_DEG,
        radiator_2=spec.RADIATOR_DEPLOY_MAX_DEG,
        radiator_3=spec.RADIATOR_DEPLOY_MAX_DEG,
    )
    mechanism_state(assembly, "stowed", radiator_deploy=0.0)
    mechanism_state(assembly, "half_deployed", radiator_deploy=0.5)
    mechanism_state(assembly, "deployed", radiator_deploy=1.0)
    configuration_sequence(
        assembly,
        "deploy_radiators",
        [(0.0, "stowed"), (2.5, "deployed"), (5.0, "stowed")],
    )

    # Showcase GLB animation: deploy radiators cleanly outward
    show = animation(assembly, "showcase", duration=4.0)
    show.pose(at={0.0: "stowed", 2.0: "deployed", 4.0: "stowed"})

    bb = assembly.bounding_box()
    assert abs(bb.min.Z - 0.0) < 1e-3, bb
    assert abs(bb.max.Z - spec.ENGINE_TOTAL_HEIGHT) < 1e-3, bb
    return assembly


@model
def helios_f3_deployed():
    """HELIOS-F3 Fusion Engine posed in deep-space cruise configuration (radiators deployed 88 deg)."""
    return posed(helios_f3_engine(), "deployed")


if __name__ == "__main__":
    helios_f3_engine()
    helios_f3_deployed()
