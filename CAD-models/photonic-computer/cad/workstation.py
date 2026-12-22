"""Top-level parametric 3D CAD assembly for the LUMA-8P Desktop Photonic AI Workstation.

Composes all mechanical, optical, photonic, electronic, and thermal sub-assemblies,
defines the hinged top viewing lid mechanism (RevoluteJoint: closed 0° -> service_open 85°),
and attaches a GLB explode/reveal showcase animation.
"""

from __future__ import annotations

import build123d as bd
from cad import model
from cad.build123d import animation, configuration_sequence, mechanism_state

import params as P
from chassis import front_and_rear_panel_hardware, isolation_feet, lower_unibody_chassis
from control_board import control_pcb_assembly
from laser_and_thermal import cw_comb_laser_module, rear_thermal_cooling_assembly
from photonic_core import optical_fiber_harness, siph_pic_assembly, tec_thermal_stack
from top_lid import top_lid_assembly

# Rear hinge axis along the exact rear-top edge (-X) so the lid opens 0..85° with zero tub interference!
LID_HINGE_AXIS = ((0.0, P.CHASSIS_D / 2.0, P.Z_TUB_TOP), (-1.0, 0.0, 0.0))


@model
def luma8p_workstation():
    """Complete LUMA-8P Desktop Photonic AI Workstation with hinged AR-glass viewing lid."""
    feet = isolation_feet().shape
    chassis = lower_unibody_chassis().shape
    panels = front_and_rear_panel_hardware().shape
    tec_stack = tec_thermal_stack().shape
    pic_core = siph_pic_assembly().shape
    fibers = optical_fiber_harness().shape
    laser = cw_comb_laser_module().shape
    thermal = rear_thermal_cooling_assembly().shape
    pcb = control_pcb_assembly().shape
    lid = top_lid_assembly().shape

    # Hinged viewing lid mechanism (0 deg closed -> 85 deg service open)
    hinge = bd.RevoluteJoint(
        "lid_hinge",
        chassis,
        axis=bd.Axis(*LID_HINGE_AXIS),
        angular_range=(0.0, 85.0),
    )
    bd.RigidJoint("lid_hinge", lid, hinge.location)
    hinge.connect_to(lid.joints["lid_hinge"], angle=0.0)

    assy = bd.Compound(
        children=[
            feet,
            chassis,
            panels,
            tec_stack,
            pic_core,
            fibers,
            laser,
            thermal,
            pcb,
            lid,
        ],
        label="luma8p_workstation",
    )

    mechanism_state(assy, "closed", lid_hinge=0.0)
    mechanism_state(assy, "service_open", lid_hinge=85.0)
    configuration_sequence(
        assy,
        "service_access",
        [(0.0, "closed"), (2.0, "service_open"), (3.5, "service_open"), (5.5, "closed")],
    )

    # GLB architectural showcase & internal subsystem reveal animation
    show = animation(assy, "explode_showcase", duration=6.0)
    show.pose(at={0.0: "closed", 1.5: "service_open", 4.5: "service_open", 6.0: "closed"})
    show.translation("siph_pic_assembly", by=(0, 0, 32), start=1.5, end=2.7)
    show.translation("siph_pic_assembly", by=(0, 0, -32), start=3.4, end=4.5)
    show.translation("cw_comb_laser_module", by=(-28, 0, 18), start=1.7, end=2.8)
    show.translation("cw_comb_laser_module", by=(28, 0, -18), start=3.4, end=4.4)
    show.translation("rear_thermal_cooling", by=(0, 26, 22), start=1.8, end=2.9)
    show.translation("rear_thermal_cooling", by=(0, -26, -22), start=3.4, end=4.4)

    return assy


if __name__ == "__main__":
    luma8p_workstation()
