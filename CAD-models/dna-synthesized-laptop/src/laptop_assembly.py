"""Root articulated 16-inch DNA-Synthesized Laptop assembly.

Combines all five subsystems:
  1. Aluminum-Graphene unibody chassis, removable bottom cover, sapphire Unchip window, feet & titanium hinge lugs
  2. Postage-stamp 3D monolithic CNTFET / 64 TB NRAM Unchip core, gold macro-interposer & passive graphene thermal bus
  3. Structural graphene-weave rib skeleton & 85%-volume Nano-Silicon battery pool (~550 g, 1-month runtime)
  4. 78-key ANSI scissor keyboard, haptic Force-Touch glass trackpad, 6-speaker acoustics & macro I/O modules
  5. 16.0-inch MLD IGZO OLED display lid with flush 24K-gold DNA double-helix emblem & rotating clutch barrel

Features a native build123d RevoluteJoint hinge (0..135 deg), named mechanism states
(closed, working, presentation, open_max), an open_close motion sequence, and a GLB
exploded_reveal showcase animation.
"""

from __future__ import annotations

import build123d as bd
from cad import model
from cad.build123d import animation, configuration_sequence, mechanism_state

import spec
from battery_and_ribs import energy_and_structure
from chassis import chassis_assembly
from display_lid import display_lid_assembly
from human_interface import human_interface_assembly
from unchip_core import unchip_core_assembly

OPEN_ANGLE = model.param("open_angle", 105.0, min=0.0, max=135.0, unit="deg")


@model
def dna_laptop():
    """Full articulated 16-inch DNA-Synthesized Carbon-Nanotube Laptop."""
    base_group = bd.Compound(
        children=[
            chassis_assembly().shape,
            unchip_core_assembly().shape,
            energy_and_structure().shape,
            human_interface_assembly().shape,
        ],
        label="base_group",
    )

    lid_group = display_lid_assembly().shape
    lid_group.label = "lid_group"

    # Native precision torque hinge (axis along -X so +angle opens the lid upward/backward)
    hinge_axis = bd.Axis((0.0, spec.HINGE_Y, spec.HINGE_Z), (-1.0, 0.0, 0.0))
    hinge = bd.RevoluteJoint(
        "lid_hinge",
        base_group,
        axis=hinge_axis,
        angular_range=(spec.HINGE_MIN_DEG, spec.HINGE_MAX_DEG),
    )
    bd.RigidJoint("lid_hinge", lid_group, hinge.location)
    hinge.connect_to(lid_group.joints["lid_hinge"], angle=OPEN_ANGLE)

    laptop = bd.Compound(children=[base_group, lid_group], label="dna_laptop")

    # Sanity-check closed-to-open envelope width (356 mm)
    bbox = laptop.bounding_box()
    assert abs(bbox.size.X - spec.LAPTOP_W) < 0.5, f"Unexpected width {bbox.size.X}"

    # Named mechanism poses
    mechanism_state(laptop, "closed", lid_hinge=spec.HINGE_MIN_DEG)
    mechanism_state(laptop, "working", lid_hinge=spec.HINGE_WORKING_DEG)
    mechanism_state(laptop, "presentation", lid_hinge=spec.HINGE_PRESENTATION_DEG)
    mechanism_state(laptop, "open_max", lid_hinge=spec.HINGE_MAX_DEG)

    # Smooth hinge articulation sequence for the viewer & GLB
    configuration_sequence(
        laptop,
        "open_close",
        [
            (0.0, "closed"),
            (1.8, "working"),
            (3.2, "open_max"),
            (5.0, "closed"),
        ],
    )

    # GLB showcase exploded reveal: opens lid, drops underside cover & battery bays to showcase the postage-stamp Unchip
    show = animation(laptop, "exploded_reveal", duration=7.0)
    show.pose(at={0.0: "closed", 1.2: "working", 5.6: "working", 7.0: "closed"})
    show.translation("base_group/chassis_assembly/rubber_feet", by=(0, 0, -72), start=1.4, end=2.6)
    show.translation("base_group/chassis_assembly/bottom_cover", by=(0, 0, -56), start=1.5, end=2.7)
    show.translation("base_group/chassis_assembly/sapphire_window_assembly", by=(0, 0, -56), start=1.5, end=2.7)
    show.translation("base_group/energy_and_structure/nano_silicon_battery_pool", by=(0, 0, -32), start=1.8, end=3.0)
    show.translation("base_group/energy_and_structure/graphene_rib_frame", by=(0, 0, -16), start=2.0, end=3.1)
    show.translation("base_group/human_interface_assembly/keyboard_assembly", by=(0, 0, 26), start=2.0, end=3.1)
    show.translation("base_group/human_interface_assembly/trackpad_assembly", by=(0, 0, 22), start=2.0, end=3.1)
    show.translation("base_group/unchip_core_assembly/unchip_cnt_die", by=(0, 0, -10), start=2.4, end=3.4)
    # Reassemble smoothly
    show.translation("base_group/unchip_core_assembly/unchip_cnt_die", by=(0, 0, 10), start=4.3, end=5.2)
    show.translation("base_group/human_interface_assembly/trackpad_assembly", by=(0, 0, -22), start=4.4, end=5.4)
    show.translation("base_group/human_interface_assembly/keyboard_assembly", by=(0, 0, -26), start=4.4, end=5.4)
    show.translation("base_group/energy_and_structure/graphene_rib_frame", by=(0, 0, 16), start=4.4, end=5.4)
    show.translation("base_group/energy_and_structure/nano_silicon_battery_pool", by=(0, 0, 32), start=4.5, end=5.5)
    show.translation("base_group/chassis_assembly/sapphire_window_assembly", by=(0, 0, 56), start=4.7, end=5.7)
    show.translation("base_group/chassis_assembly/bottom_cover", by=(0, 0, 56), start=4.7, end=5.7)
    show.translation("base_group/chassis_assembly/rubber_feet", by=(0, 0, 72), start=4.8, end=5.8)

    return laptop


if __name__ == "__main__":
    dna_laptop()
