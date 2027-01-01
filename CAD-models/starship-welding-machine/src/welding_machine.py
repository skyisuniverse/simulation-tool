"""SRWM-9000: SpaceX Starship 9m Automated Circumferential & Longitudinal Ring
Welding Machine — Root Articulated Assembly.

Combines:
- Fixed heavy steel bedframe, twin servo-pinion slew drives, and rotating 9m index
  turntable platen with 12 radial base clamping dogs (`turntable_rot`)
- Internal Expanding Copper-Backed Mandrel ("Starship Spider Jig") with vertical
  elevation (`mandrel_z`) and 8 synchronously coupled telescoping water-cooled
  copper backing shoes (`mandrel_retract`)
- Twin-Column Heavy Welding Gantry, Overhead Box-Girder Bridge, Fume Plenum,
  Maintenance Catwalk with OSHA Handrails, and Caged Ladder
- +X Primary 15 kW Fiber-Laser Hybrid + Tandem Wire-Feed Welding Station
  (`weld_z`, `weld_x`)
- -X Opposing 120 kN Hydraulic Weld Planishing Roller & PAUT/Laser NDT Station
  (`planish_z`, `planish_x`)
- Workcell Support Equipment (20 kW Laser Rack, Water Chiller / HEPA Extractor,
  Argon Gas & 250 kg Wire Drum Skid, Operator HMI Console, Laser-Safety Bollards)
- SpaceX Starship 9m x 4mm 304L Stainless Steel 2-Ring Stack Workpiece
"""

import math

import build123d as bd
from cad import model
from cad.build123d import (
    configuration_sequence,
    mechanism_state,
    rack_and_pinion_pair,
)

from gantry import gantry_structure
from lib import spec
from mandrel import build_backing_shoe_arm, mandrel_mast, mandrel_spider_hub
from planisher import planish_head_unit, planish_z_carriage
from starship_rings import starship_ring_stack
from turntable import turntable_base, turntable_platen
from utilities import workcell_utilities
from weld_head import weld_head_unit, weld_z_carriage


def _assemble_machine(include_rings: bool, root_label: str):
    """Build the complete articulated SRWM-9000 Starship Ring Welding Machine."""
    # 1. Fixed Machine Ground (floor-mounted structural frame & utilities)
    bed = turntable_base().shape
    mast = mandrel_mast().shape
    gantry = gantry_structure().shape
    utils = workcell_utilities().shape
    ground = bd.Compound(
        children=[bed, mast, gantry, utils],
        label="machine_ground",
    )

    # 2. Rotating 9m Index Turntable (+ optional Starship 2-Ring Stack clamped on deck)
    platen = turntable_platen().shape
    if include_rings:
        rings = starship_ring_stack().shape
        rotary_stage = bd.Compound(
            children=[platen, rings],
            label="rotary_turntable_and_rings",
        )
    else:
        rotary_stage = bd.Compound(
            children=[platen],
            label="rotary_turntable",
        )

    j_turn = bd.RevoluteJoint(
        "turntable_rot",
        ground,
        axis=bd.Axis((0.0, 0.0, spec.SLEW_Z_TOP), (0.0, 0.0, 1.0)),
        angular_range=(-180.0, 180.0),
    )
    bd.RigidJoint("turntable_rot", rotary_stage, j_turn.location)
    j_turn.connect_to(rotary_stage.joints["turntable_rot"], angle=0.0)

    # 3. Internal Expanding Copper-Backed Mandrel ("Starship Spider Jig")
    spider_hub = mandrel_spider_hub().shape
    j_mz = bd.LinearJoint(
        "mandrel_z",
        ground,
        axis=bd.Axis((0.0, 0.0, spec.Z_SEAM), (0.0, 0.0, 1.0)),
        linear_range=spec.MANDREL_Z_RANGE,
    )
    bd.RigidJoint("mandrel_z", spider_hub, bd.Location((0.0, 0.0, spec.Z_SEAM)))
    j_mz.connect_to(spider_hub.joints["mandrel_z"], position=0.0)

    # 8 Radially telescoping copper backing shoes coupled via reference pinion
    shoes = []
    shoe_ratios = {"mandrel_pinion": 1.0}
    for i in range(spec.MANDREL_ARMS):
        ang = 360.0 * i / spec.MANDREL_ARMS
        rad = math.radians(ang)
        shoe = build_backing_shoe_arm(ang, i)
        # Positive slide retracts INWARD toward center (-cos, -sin, 0)
        slide_pt = (4000.0 * math.cos(rad), 4000.0 * math.sin(rad), spec.Z_SEAM)
        dir_in = (-math.cos(rad), -math.sin(rad), 0.0)
        j_name = f"shoe_{i}"
        j_shoe = bd.LinearJoint(
            j_name,
            spider_hub,
            axis=bd.Axis(slide_pt, dir_in),
            linear_range=(0.0, spec.MANDREL_RETRACT_MAX),
        )
        bd.RigidJoint(j_name, shoe, bd.Location(slide_pt))
        j_shoe.connect_to(shoe.joints[j_name], position=0.0)
        shoes.append(shoe)
        shoe_ratios[j_name] = 1.0

    # Reference pinion axis on spider hub (drives all 8 copper shoes synchronously)
    bd.RevoluteJoint(
        "mandrel_pinion",
        spider_hub,
        axis=bd.Axis((0.0, 0.0, spec.Z_SEAM), (0.0, 0.0, 1.0)),
        angular_range=(0.0, spec.MANDREL_RETRACT_MAX),
    )

    # 4. +X Primary Laser-Hybrid & Tandem Wire-Feed Welding Station
    w_car = weld_z_carriage().shape
    w_head = weld_head_unit().shape

    j_wz = bd.LinearJoint(
        "weld_z",
        ground,
        axis=bd.Axis((spec.RAIL_X_FACE, 0.0, spec.Z_SEAM), (0.0, 0.0, 1.0)),
        linear_range=spec.CARRIAGE_Z_RANGE,
    )
    bd.RigidJoint("weld_z", w_car, bd.Location((spec.RAIL_X_FACE, 0.0, spec.Z_SEAM)))
    j_wz.connect_to(w_car.joints["weld_z"], position=0.0)

    j_wx = bd.LinearJoint(
        "weld_x",
        w_car,
        axis=bd.Axis((4800.0, 0.0, spec.Z_SEAM), (1.0, 0.0, 0.0)),
        linear_range=(0.0, spec.RADIAL_RETRACT_MAX),
    )
    bd.RigidJoint("weld_x", w_head, bd.Location((4800.0, 0.0, spec.Z_SEAM)))
    j_wx.connect_to(w_head.joints["weld_x"], position=0.0)

    # 5. -X Opposing Hydraulic Planishing Roller & PAUT/Laser NDT Station
    p_car = planish_z_carriage().shape
    p_head = planish_head_unit().shape

    j_pz = bd.LinearJoint(
        "planish_z",
        ground,
        axis=bd.Axis((-spec.RAIL_X_FACE, 0.0, spec.Z_SEAM), (0.0, 0.0, 1.0)),
        linear_range=spec.CARRIAGE_Z_RANGE,
    )
    bd.RigidJoint("planish_z", p_car, bd.Location((-spec.RAIL_X_FACE, 0.0, spec.Z_SEAM)))
    j_pz.connect_to(p_car.joints["planish_z"], position=0.0)

    j_px = bd.LinearJoint(
        "planish_x",
        p_car,
        axis=bd.Axis((-4800.0, 0.0, spec.Z_SEAM), (-1.0, 0.0, 0.0)),
        linear_range=(0.0, spec.RADIAL_RETRACT_MAX),
    )
    bd.RigidJoint("planish_x", p_head, bd.Location((-4800.0, 0.0, spec.Z_SEAM)))
    j_px.connect_to(p_head.joints["planish_x"], position=0.0)

    # 6. Top-Level Assembly Compound
    assembly = bd.Compound(
        children=[
            ground,
            rotary_stage,
            spider_hub,
            *shoes,
            w_car,
            w_head,
            p_car,
            p_head,
        ],
        label=root_label,
    )

    # Synchronous radial expansion/retraction coupling for all 8 internal copper shoes
    rack_and_pinion_pair(assembly, "mandrel_retract", **shoe_ratios)

    # Named Mechanism States (clickable live in the CAD Viewer)
    mechanism_state(
        assembly,
        "welding_circ",
        turntable_rot=0.0,
        mandrel_z=0.0,
        mandrel_retract=0.0,
        weld_z=0.0,
        weld_x=0.0,
        planish_z=0.0,
        planish_x=0.0,
    )
    mechanism_state(
        assembly,
        "welding_mid_pass",
        turntable_rot=120.0,
        mandrel_z=0.0,
        mandrel_retract=0.0,
        weld_z=0.0,
        weld_x=0.0,
        planish_z=0.0,
        planish_x=0.0,
    )
    mechanism_state(
        assembly,
        "welding_longitudinal",
        turntable_rot=0.0,
        mandrel_z=0.0,
        mandrel_retract=0.0,
        weld_z=1200.0,
        weld_x=0.0,
        planish_z=900.0,
        planish_x=340.0,
    )
    mechanism_state(
        assembly,
        "loading_retracted",
        turntable_rot=0.0,
        mandrel_z=1300.0,
        mandrel_retract=240.0,
        weld_z=1200.0,
        weld_x=340.0,
        planish_z=1200.0,
        planish_x=340.0,
    )

    # Full Automated Circumferential Seam Welding & Planishing Cycle Motion
    configuration_sequence(
        assembly,
        "circumferential_weld_cycle",
        [
            (0.0, "loading_retracted"),
            (
                2.0,
                {
                    "turntable_rot": 0.0,
                    "mandrel_z": 0.0,
                    "mandrel_retract": 240.0,
                    "weld_z": 0.0,
                    "weld_x": 340.0,
                    "planish_z": 0.0,
                    "planish_x": 340.0,
                },
            ),
            (3.5, "welding_circ"),
            (
                8.5,
                {
                    "turntable_rot": 180.0,
                    "mandrel_z": 0.0,
                    "mandrel_retract": 0.0,
                    "weld_z": 0.0,
                    "weld_x": 0.0,
                    "planish_z": 0.0,
                    "planish_x": 0.0,
                },
            ),
            (
                10.0,
                {
                    "turntable_rot": 180.0,
                    "mandrel_z": 0.0,
                    "mandrel_retract": 240.0,
                    "weld_z": 0.0,
                    "weld_x": 340.0,
                    "planish_z": 0.0,
                    "planish_x": 340.0,
                },
            ),
            (
                12.0,
                {
                    "turntable_rot": 180.0,
                    "mandrel_z": 1300.0,
                    "mandrel_retract": 240.0,
                    "weld_z": 1200.0,
                    "weld_x": 340.0,
                    "planish_z": 1200.0,
                    "planish_x": 340.0,
                },
            ),
        ],
    )

    return assembly


@model
def starship_welding_machine():
    """SRWM-9000 Starship 9m Ring Welding Machine with 2-Ring Stainless Stack loaded."""
    return _assemble_machine(include_rings=True, root_label="starship_welding_machine")


@model
def welding_machine_empty():
    """SRWM-9000 Starship 9m Ring Welding Machine (unloaded — open tooling view)."""
    return _assemble_machine(include_rings=False, root_label="welding_machine_empty")


if __name__ == "__main__":
    starship_welding_machine()
    welding_machine_empty()
