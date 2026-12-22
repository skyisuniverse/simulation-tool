"""Q-Core One — Personal Desktop Quantum Computer Root Assembly.

Composes all subsystems with articulated real mechanisms:
- Coupled symmetric retractable mu-metal magnetic shield clamshell doors (`shields`)
- Slide-out hot-swappable RFSoC / AWG microwave quantum control drawer (`control_drawer`)
- Ergonomically tilting front OLED qubit-telemetry display (`display_tilt`)

States: `operating`, `showcase` (as built), `inspection`, `service`
Motion: `reveal_cycle` (8.0 s interactive configuration sequence)
"""

import build123d as bd
from cad import model
from cad.build123d import (
    animation,
    configuration_sequence,
    gear_pair,
    mechanism_state,
)

import spec
from base_plinth import base_plinth
from control_drawer import control_drawer
from cryo_chandelier import cryo_chandelier
from cryo_frame import cryo_frame
from magnetic_shields import shield_door_left, shield_door_right
from telemetry_display import telemetry_display


@model
def personal_quantum_computer():
    # Build child sub-assemblies (each keeps its own document & ID)
    plinth = base_plinth().shape
    frame = cryo_frame().shape
    chandelier = cryo_chandelier().shape
    door_r = shield_door_right().shape
    door_l = shield_door_left().shape
    drawer = control_drawer().shape
    display = telemetry_display().shape

    # Grounded rigid chassis structure
    fixed_chassis = bd.Compound(
        children=[plinth, frame, chandelier],
        label="fixed_chassis",
    )

    # 1. Right magnetic shield clamshell hinge (+Z axis: +angle swings right door outward)
    j_sr = bd.RevoluteJoint(
        "shield_right",
        fixed_chassis,
        axis=bd.Axis((spec.SHIELD_HINGE_X, spec.SHIELD_HINGE_Y, 255.0), (0, 0, 1)),
        angular_range=(0.0, spec.SHIELD_OPEN_MAX),
    )
    bd.RigidJoint("shield_right", door_r, j_sr.location)
    j_sr.connect_to(door_r.joints["shield_right"], angle=spec.SHIELD_OPEN_AS_BUILT)

    # 2. Left magnetic shield clamshell hinge (-Z axis: +angle swings left door outward symmetrically)
    j_sl = bd.RevoluteJoint(
        "shield_left",
        fixed_chassis,
        axis=bd.Axis((-spec.SHIELD_HINGE_X, spec.SHIELD_HINGE_Y, 255.0), (0, 0, -1)),
        angular_range=(0.0, spec.SHIELD_OPEN_MAX),
    )
    bd.RigidJoint("shield_left", door_l, j_sl.location)
    j_sl.connect_to(door_l.joints["shield_left"], angle=spec.SHIELD_OPEN_AS_BUILT)

    # 3. Front slide-out RFSoC Quantum Control Drawer (+position slides forward along -Y)
    slide_axis = bd.Axis(spec.DRAWER_SLIDE_ORIGIN, (0, -1, 0))
    j_drawer = bd.LinearJoint(
        "control_drawer",
        fixed_chassis,
        axis=slide_axis,
        linear_range=(0.0, spec.DRAWER_TRAVEL_MAX),
    )
    bd.RigidJoint("control_drawer", drawer, bd.Location(slide_axis.position))
    j_drawer.connect_to(drawer.joints["control_drawer"], position=0.0)

    # 4. Front tilting OLED Telemetry Display (-X axis at top edge: +angle tilts bottom outward / face up)
    j_disp = bd.RevoluteJoint(
        "display_tilt",
        fixed_chassis,
        axis=bd.Axis(spec.DISP_HINGE_POS, (-1, 0, 0)),
        angular_range=(0.0, spec.DISP_TILT_MAX),
    )
    bd.RigidJoint("display_tilt", display, j_disp.location)
    j_disp.connect_to(display.joints["display_tilt"], angle=18.0)

    assembly = bd.Compound(
        children=[fixed_chassis, door_r, door_l, drawer, display],
        label="personal_quantum_computer",
    )

    # Symmetric gear coupling so both magnetic shield clamshell wings open/close together
    # Coupling value c is offset from as-built (58 deg): c = -58 -> closed (0 deg), c = 0 -> showcase (58 deg), c = +47 -> service (105 deg)
    gear_pair(assembly, "shields", shield_right=1.0, shield_left=1.0)

    # Named mechanism states (available in the live CAD Viewer & --pose)
    mechanism_state(
        assembly,
        "operating",
        shields=-spec.SHIELD_OPEN_AS_BUILT,
        control_drawer=0.0,
        display_tilt=0.0,
    )
    mechanism_state(
        assembly,
        "showcase",
        shields=0.0,
        control_drawer=0.0,
        display_tilt=18.0,
    )
    mechanism_state(
        assembly,
        "inspection",
        shields=0.0,
        control_drawer=48.0,
        display_tilt=22.0,
    )
    mechanism_state(
        assembly,
        "service",
        shields=spec.SHIELD_OPEN_MAX - spec.SHIELD_OPEN_AS_BUILT,
        control_drawer=88.0,
        display_tilt=26.0,
    )

    # Interactive mechanism motion sequence
    configuration_sequence(
        assembly,
        "reveal_cycle",
        [
            (0.0, "operating"),
            (2.2, "showcase"),
            (4.8, "service"),
            (6.0, "service"),
            (8.2, "operating"),
        ],
    )

    # GLB presentation animation
    show = animation(assembly, "showcase_reveal", duration=7.0)
    show.pose(at={0.0: "operating", 2.0: "showcase", 4.5: "service", 7.0: "showcase"})

    return assembly


if __name__ == "__main__":
    personal_quantum_computer()
