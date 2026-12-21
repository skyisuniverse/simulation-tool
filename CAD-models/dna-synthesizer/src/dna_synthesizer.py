"""Complete Benchtop Automated DNA Synthesizer & DNA-Guided Computer Fabricator Assembly.

Composes all four automated production stations onto the benchtop chassis with articulated
build123d kinematics:
  - canopy_lid    (RevoluteJoint, 0..68 deg): 3-sided panoramic access canopy
  - flowcell_lid  (RevoluteJoint, 0..75 deg): wet deposition & N2 dry-blow seal hood
  - furnace_gate  (LinearJoint, 0..32 mm):    motorized vacuum furnace load-lock gate valve
  - loader_x      (LinearJoint, 0..160 mm):   robotic wafer transfer shuttle (Deposition -> QC -> Furnace)
"""

import build123d as bd
from cad import model
from cad.build123d import configuration_sequence, mechanism_state

import specs as S
from chassis import canopy_lid, chassis_frame
from deposition_loader import deposition_station, flowcell_lid, wafer_shuttle
from microfluidics import microfluidics_module
from reagent_bay import reagent_bay
from vacuum_furnace import furnace_gate, vacuum_furnace_station


@model
def dna_synthesizer():
    """Root articulated assembly of the Benchtop DNA Synthesizer (DNA-FAB X1)."""
    # Stationary sub-assemblies mounted on Z = 64.0 mm optical deck
    chassis = chassis_frame().shape
    station1 = reagent_bay().shape
    station2 = microfluidics_module().shape
    station3 = deposition_station().shape
    station4 = vacuum_furnace_station().shape

    # Moving articulated sub-assemblies (built in closed/home zero-pose)
    canopy = canopy_lid().shape
    fc_lid = flowcell_lid().shape
    shuttle = wafer_shuttle().shape
    gate = furnace_gate().shape

    # 1. Hinged panoramic canopy (RevoluteJoint on rear spine top hinge)
    j_canopy = bd.RevoluteJoint(
        "canopy_lid",
        chassis,
        axis=bd.Axis(*S.CANOPY_HINGE_AXIS),
        angular_range=(0.0, S.CANOPY_OPEN_MAX_DEG),
    )
    bd.RigidJoint("canopy_lid", canopy, j_canopy.location)
    j_canopy.connect_to(canopy.joints["canopy_lid"], angle=0.0)

    # 2. Hinged wet deposition & N2 dry-blow flow cell seal hood
    j_flowcell = bd.RevoluteJoint(
        "flowcell_lid",
        station3,
        axis=bd.Axis(*S.FLOWCELL_HINGE_AXIS),
        angular_range=(0.0, S.FLOWCELL_OPEN_DEG),
    )
    bd.RigidJoint("flowcell_lid", fc_lid, j_flowcell.location)
    j_flowcell.connect_to(fc_lid.joints["flowcell_lid"], angle=0.0)

    # 3. Linear robotic wafer transfer shuttle (Deposition X=22 -> QC X=88 -> Furnace X=182)
    loader_axis = bd.Axis(*S.LOADER_JOINT_AXIS)
    j_loader = bd.LinearJoint(
        "loader_x",
        station3,
        axis=loader_axis,
        linear_range=(0.0, S.LOADER_STROKE),
    )
    bd.RigidJoint("loader_x", shuttle, bd.Location(loader_axis.position))
    j_loader.connect_to(shuttle.joints["loader_x"], position=0.0)

    # 4. Motorized vertical vacuum furnace load-lock gate valve
    gate_axis = bd.Axis(*S.GATE_JOINT_AXIS)
    j_gate = bd.LinearJoint(
        "furnace_gate",
        station4,
        axis=gate_axis,
        linear_range=(0.0, S.GATE_STROKE_Z),
    )
    bd.RigidJoint("furnace_gate", gate, bd.Location(gate_axis.position))
    j_gate.connect_to(gate.joints["furnace_gate"], position=0.0)

    assembly = bd.Compound(
        children=[
            chassis,
            station1,
            station2,
            station3,
            station4,
            canopy,
            fc_lid,
            shuttle,
            gate,
        ],
        label="dna_synthesizer",
    )

    # Verify global envelope bounds match the benchtop target form-factor
    bb = assembly.bounding_box()
    assert 575.0 <= bb.size.X <= 585.0, f"Unexpected width: {bb.size.X}"
    assert 420.0 <= bb.size.Y <= 440.0, f"Unexpected depth: {bb.size.Y}"
    assert 270.0 <= bb.size.Z <= 280.0, f"Unexpected height: {bb.size.Z}"

    # Named mechanism states
    mechanism_state(
        assembly,
        "closed",
        canopy_lid=0.0,
        flowcell_lid=0.0,
        loader_x=0.0,
        furnace_gate=0.0,
    )
    mechanism_state(
        assembly,
        "service",
        canopy_lid=64.0,
        flowcell_lid=0.0,
        loader_x=0.0,
        furnace_gate=0.0,
    )
    mechanism_state(
        assembly,
        "transfer_ready",
        canopy_lid=0.0,
        flowcell_lid=S.FLOWCELL_OPEN_DEG,
        loader_x=0.0,
        furnace_gate=S.GATE_STROKE_Z,
    )
    mechanism_state(
        assembly,
        "qc_inspect",
        canopy_lid=0.0,
        flowcell_lid=S.FLOWCELL_OPEN_DEG,
        loader_x=S.QC_SCOPE_X - S.DEPOSITION_CX,  # 66.0 mm
        furnace_gate=S.GATE_STROKE_Z,
    )
    mechanism_state(
        assembly,
        "furnace_load",
        canopy_lid=0.0,
        flowcell_lid=S.FLOWCELL_OPEN_DEG,
        loader_x=S.LOADER_STROKE,                 # 160.0 mm
        furnace_gate=S.GATE_STROKE_Z,
    )
    mechanism_state(
        assembly,
        "showcase_open",
        canopy_lid=62.0,
        flowcell_lid=S.FLOWCELL_OPEN_DEG,
        loader_x=S.QC_SCOPE_X - S.DEPOSITION_CX,  # 66.0 mm
        furnace_gate=S.GATE_STROKE_Z,
    )

    # Automated closed-hood Phase 3 -> Phase 4 wafer transfer & optical QC sequence
    configuration_sequence(
        assembly,
        "automated_fab_cycle",
        [
            (0.0, "closed"),
            (1.5, "transfer_ready"),
            (3.0, "qc_inspect"),
            (4.0, "qc_inspect"),
            (5.5, "furnace_load"),
            (7.0, "furnace_load"),
            (8.5, "qc_inspect"),
            (10.0, "transfer_ready"),
            (11.5, "closed"),
        ],
    )

    # Interactive open-canopy showcase motion sequence
    configuration_sequence(
        assembly,
        "open_canopy_showcase",
        [
            (0.0, "closed"),
            (2.0, "service"),
            (3.5, {"canopy_lid": 62.0, "flowcell_lid": S.FLOWCELL_OPEN_DEG, "loader_x": 0.0, "furnace_gate": S.GATE_STROKE_Z}),
            (5.0, "showcase_open"),
            (6.5, {"canopy_lid": 62.0, "flowcell_lid": S.FLOWCELL_OPEN_DEG, "loader_x": S.LOADER_STROKE, "furnace_gate": S.GATE_STROKE_Z}),
            (8.0, "showcase_open"),
            (9.5, "service"),
            (11.5, "closed"),
        ],
    )

    return assembly


if __name__ == "__main__":
    dna_synthesizer()
