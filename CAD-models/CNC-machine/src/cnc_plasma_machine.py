"""PLASMA-XL 4x8: Articulated CNC Plasma Cutting Machine (100% Plasma-Cut Structural Metal).

All 219 structural metal components (base frame, 6 interlocking box-column legs,
twin T-topped Y-rail torsion boxes, water table pan, 3 comb racks, 27 sacrificial
slats, splash shields, twin Y-carriages & gantry risers, X-gantry torsion box,
X-carriage, Z-axis spine, Z-carriage, floating IHS torch head, torch clamps,
drag-chain trays, and operator console mount) are flat mild steel plates in just
two standard gauges (5 mm and 3 mm) with ZERO bends, ZERO structural tubing,
ZERO aluminum extrusions, and ZERO 3D-printed structural parts.

Models:
  - plasma_xl_4x8: Complete articulated CNC machine (structural plates + COTS motion hardware)
  - plasma_xl_structure_only: Pure 100% CNC-plasma-cut structural steel weldment/boltment

Check (structure DFM):
  cad model dfm "$STRUCT_ID" --process sheet --material mild_steel --kerf 1.5
Check (full kinematics interference):
  cad model interference "$ID" --pose home --pose center_ready --pose pierce_touch --pose far_corner
"""

import build123d as bd
from cad import model
from cad.build123d import configuration_sequence, frame, limits, mechanism_state

from cots import (
    cots_frame_belts,
    cots_gantry_hardware,
    cots_torch_hardware,
    cots_x_carriage_hardware,
    cots_z_carriage_hardware,
)
from frame import base_frame
from gantry import gantry_bridge, x_carriage_frame
from lib.specs import (
    TORCH_TIP_Z_AT_HOME,
    TORCH_Y,
    X_JOINT_MAX,
    X_JOINT_MIN,
    Y_JOINT_MAX,
    Y_JOINT_MIN,
    Z_FLOAT_MAX,
    Z_FLOAT_MIN,
    Z_JOINT_MAX,
    Z_JOINT_MIN,
)
from water_table import water_table
from z_axis import z_carriage_assembly, z_float_head_assembly, z_spine_assembly


def _build_machine(include_cots: bool, label: str):
    """Assemble the 4-DOF articulated CNC plasma table (with or without COTS hardware)."""
    # Link 0: Ground (base frame + water table + optional Y-belts)
    ground_children = [base_frame().shape, water_table().shape]
    if include_cots:
        ground_children.append(cots_frame_belts().shape)
    ground = bd.Compound(children=ground_children, label="ground_table")

    # Link 1: Y-Gantry Bridge (slides along +Y on twin Y-rails)
    y_children = [gantry_bridge().shape]
    if include_cots:
        y_children.append(cots_gantry_hardware().shape)
    y_link = bd.Compound(children=y_children, label="y_gantry_assembly")

    # Link 2: X-Carriage + Fixed Z-Spine (slides along +X on X-gantry beam)
    x_children = [x_carriage_frame().shape, z_spine_assembly().shape]
    if include_cots:
        x_children.append(cots_x_carriage_hardware().shape)
    x_link = bd.Compound(children=x_children, label="x_carriage_assembly")

    # Link 3: Moving Z-Carriage (slides DOWN along -Z for plunge)
    z_children = [z_carriage_assembly().shape]
    if include_cots:
        z_children.append(cots_z_carriage_hardware().shape)
    z_link = bd.Compound(children=z_children, label="z_carriage_assembly")

    # Link 4: Floating Plasma Torch Head (slides UP along +Z on IHS touch-off)
    f_children = [z_float_head_assembly().shape]
    if include_cots:
        torch_grp = cots_torch_hardware().shape
        f_children.append(torch_grp)
    f_link = bd.Compound(children=f_children, label="z_float_head_assembly")

    # Named tool-tip frame on float_back_plate? Attach to the root compound or child leaf
    # Define 4 serial prismatic (LinearJoint) axes in exact world coordinates (as-built = 0)
    y_axis = bd.Axis((0.0, 0.0, 895.0), (0.0, 1.0, 0.0))
    x_axis = bd.Axis((0.0, 0.0, 1075.0), (1.0, 0.0, 0.0))
    z_axis = bd.Axis((0.0, -125.0, 1150.0), (0.0, 0.0, -1.0))
    fl_axis = bd.Axis((0.0, -172.5, 1150.0), (0.0, 0.0, 1.0))

    # Build joints and connect in top-down order BEFORE assembling root Compound
    j_y = bd.LinearJoint("y_gantry", ground, axis=y_axis, linear_range=(Y_JOINT_MIN, Y_JOINT_MAX))
    bd.RigidJoint("y_gantry", y_link, bd.Location(y_axis.position))
    j_y.connect_to(y_link.joints["y_gantry"], position=0.0)

    j_x = bd.LinearJoint("x_carriage", y_link, axis=x_axis, linear_range=(X_JOINT_MIN, X_JOINT_MAX))
    bd.RigidJoint("x_carriage", x_link, bd.Location(x_axis.position))
    j_x.connect_to(x_link.joints["x_carriage"], position=0.0)

    j_z = bd.LinearJoint("z_axis", x_link, axis=z_axis, linear_range=(Z_JOINT_MIN, Z_JOINT_MAX))
    bd.RigidJoint("z_axis", z_link, bd.Location(z_axis.position))
    j_z.connect_to(z_link.joints["z_axis"], position=0.0)

    j_fl = bd.LinearJoint("z_float", z_link, axis=fl_axis, linear_range=(Z_FLOAT_MIN, Z_FLOAT_MAX))
    bd.RigidJoint("z_float", f_link, bd.Location(fl_axis.position))
    j_fl.connect_to(f_link.joints["z_float"], position=0.0)

    asm = bd.Compound(children=[ground, y_link, x_link, z_link, f_link], label=label)

    # Declare realistic actuator drive limits (effort in N, speed in m/s)
    limits(asm, "y_gantry", effort=450.0, velocity=0.35)
    limits(asm, "x_carriage", effort=240.0, velocity=0.35)
    limits(asm, "z_axis", effort=300.0, velocity=0.08)
    limits(asm, "z_float", effort=25.0, velocity=0.05)

    # Named mechanism states covering the entire 1250 x 2450 x 120 mm cutting envelope
    mechanism_state(asm, "home", y_gantry=Y_JOINT_MIN, x_carriage=X_JOINT_MIN, z_axis=0.0, z_float=0.0)
    mechanism_state(asm, "center_ready", y_gantry=0.0, x_carriage=0.0, z_axis=50.0, z_float=0.0)
    mechanism_state(asm, "pierce_touch", y_gantry=-400.0, x_carriage=-250.0, z_axis=120.0, z_float=8.0)
    mechanism_state(asm, "cutting_pass", y_gantry=350.0, x_carriage=280.0, z_axis=114.0, z_float=0.0)
    mechanism_state(asm, "far_corner", y_gantry=Y_JOINT_MAX, x_carriage=X_JOINT_MAX, z_axis=120.0, z_float=0.0)

    # Realistic CNC plasma cutting cycle animation:
    # Home -> Rapid to start -> IHS Touch-off (floating head lifts!) -> Cut rectangle -> Retract & Home
    configuration_sequence(
        asm,
        "cut_cycle",
        [
            (0.0, "home"),
            (1.5, {"y_gantry": -600.0, "x_carriage": -350.0, "z_axis": 0.0, "z_float": 0.0}),
            (2.2, {"y_gantry": -600.0, "x_carriage": -350.0, "z_axis": 120.0, "z_float": 8.0}),
            (2.6, {"y_gantry": -600.0, "x_carriage": -350.0, "z_axis": 114.0, "z_float": 0.0}),
            (4.0, {"y_gantry": -600.0, "x_carriage": 350.0, "z_axis": 114.0, "z_float": 0.0}),
            (6.0, {"y_gantry": 600.0, "x_carriage": 350.0, "z_axis": 114.0, "z_float": 0.0}),
            (7.4, {"y_gantry": 600.0, "x_carriage": -350.0, "z_axis": 114.0, "z_float": 0.0}),
            (9.4, {"y_gantry": -600.0, "x_carriage": -350.0, "z_axis": 114.0, "z_float": 0.0}),
            (10.0, {"y_gantry": -600.0, "x_carriage": -350.0, "z_axis": 0.0, "z_float": 0.0}),
            (11.5, "home"),
        ],
        ease="linear",
    )
    return asm


@model
def plasma_xl_4x8():
    """Complete articulated PLASMA-XL 4x8 CNC Plasma Table (structural plates + COTS hardware)."""
    return _build_machine(include_cots=True, label="plasma_xl_4x8")


@model
def plasma_xl_structure_only():
    """Pure 100% CNC-plasma-cut structural metal assembly (219 flat mild steel plates, zero COTS)."""
    return _build_machine(include_cots=False, label="plasma_xl_structure_only")


if __name__ == "__main__":
    plasma_xl_4x8()
    plasma_xl_structure_only()
