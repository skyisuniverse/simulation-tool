"""Humanoid Robot Quick-Swap Torso Battery Pack — Root Assembly (50.4 V / 40 Ah / 2.02 kWh).

Composes all mechanical, electrical, thermal, and kinematic subsystems:
- Structural CNC 6061-T6 aluminum exoskeleton chassis + IP67 breather/burst vent
- 14S8P (112 x 21700) cell stack, dual PC-ABS honeycomb holders, 15 serpentine copper busbars,
  insulated B-/B+ 48 mm^2 copper risers, vertical balance sense PCB, and front/rear TIM pads
- Top-bay Smart BMS / Solid-State MOSFET PDU (12x MOSFETs, 0.25 mOhm shunt, 200 A HV fuse,
  precharge & DC-link caps, AFE/MCU/CAN-FD, MOSFET thermal bridge, and copper PDU busbar bridges)
- Front (-Y) blind-mate 160 A power + 8-pin signal/HVIL docking connector with chamfered guide pins
- Front thermal mating plate & Rear sculpted CNC heatsink armor cover with 5-LED SoC light-pipe,
  illuminated wake button, sealed USB-C/charge port plug, and 36x recessed M4 fasteners
- Articulated top quick-release bail handle coupled via `rack_and_pinion_pair` to dual retractable
  stainless steel side locking pawls (`locked` = 0 deg / +8 mm engaged, `unlocked` = 90 deg / retracted)
"""

import build123d as bd
from cad import model
from cad.build123d import (
    configuration_sequence,
    mechanism_state,
    rack_and_pinion_pair,
)

from bms_assembly import bms_assembly
from cell_module import cell_module
from chassis import chassis
from connector_dock import connector_dock
from covers import build_cover_fasteners, front_cover, rear_armor_cover
from latch_mechanism import (
    handle_pivot_axle,
    locking_pawl_left,
    locking_pawl_right,
    release_handle,
)
from lib.spec import (
    HANDLE_ANGLE_LOCKED,
    HANDLE_ANGLE_UNLOCKED,
    HANDLE_PIVOT_Y,
    HANDLE_PIVOT_Z,
    PAWL_RATIO,
    PAWL_STROKE,
    PAWL_Y,
    PAWL_Z,
)


@model
def battery_pack():
    """Complete 50.4 V 2.02 kWh humanoid robot quick-swap torso battery pack assembly."""
    # Static sub-assemblies (grounded to chassis frame)
    chassis_asm = chassis().shape
    cells_asm = cell_module().shape
    bms_asm = bms_assembly().shape
    dock_asm = connector_dock().shape
    front_asm = front_cover().shape
    rear_asm = rear_armor_cover().shape
    fasteners_asm = build_cover_fasteners()
    axle_part = handle_pivot_axle().shape

    # Moving latch mechanism sub-assemblies
    handle_asm = release_handle().shape
    pawl_l = locking_pawl_left().shape
    pawl_r = locking_pawl_right().shape

    # Kinematic joints anchored on the stationary chassis_asm
    # 1. Bail handle revolute pivot: +angle lifts grip bar from Y=-22 (flush locked) up to Z=409 (carry)
    handle_axis = bd.Axis((0.0, HANDLE_PIVOT_Y, HANDLE_PIVOT_Z), (-1.0, 0.0, 0.0))
    j_handle = bd.RevoluteJoint(
        "handle",
        chassis_asm,
        axis=handle_axis,
        angular_range=(HANDLE_ANGLE_LOCKED, HANDLE_ANGLE_UNLOCKED),
    )
    bd.RigidJoint("handle", handle_asm, j_handle.location)
    j_handle.connect_to(handle_asm.joints["handle"], angle=HANDLE_ANGLE_LOCKED)

    # 2. Left locking pawl linear slide: +position retracts inward (+X) by 9.0 mm
    left_slide_axis = bd.Axis((-104.0, PAWL_Y, PAWL_Z), (1.0, 0.0, 0.0))
    j_pawl_l = bd.LinearJoint(
        "left_pawl_slide",
        chassis_asm,
        axis=left_slide_axis,
        linear_range=(0.0, PAWL_STROKE),
    )
    bd.RigidJoint("left_pawl_slide", pawl_l, bd.Location(left_slide_axis.position))
    j_pawl_l.connect_to(pawl_l.joints["left_pawl_slide"], position=0.0)

    # 3. Right locking pawl linear slide: +position retracts inward (-X) by 9.0 mm
    right_slide_axis = bd.Axis((104.0, PAWL_Y, PAWL_Z), (-1.0, 0.0, 0.0))
    j_pawl_r = bd.LinearJoint(
        "right_pawl_slide",
        chassis_asm,
        axis=right_slide_axis,
        linear_range=(0.0, PAWL_STROKE),
    )
    bd.RigidJoint("right_pawl_slide", pawl_r, bd.Location(right_slide_axis.position))
    j_pawl_r.connect_to(pawl_r.joints["right_pawl_slide"], position=0.0)

    pack = bd.Compound(
        children=[
            chassis_asm,
            cells_asm,
            bms_asm,
            dock_asm,
            front_asm,
            rear_asm,
            fasteners_asm,
            axle_part,
            handle_asm,
            pawl_l,
            pawl_r,
        ],
        label="humanoid_battery_pack",
    )

    # Couple handle lift (0..90 deg) directly to dual pawl retraction (0..9.0 mm)
    rack_and_pinion_pair(
        pack,
        "latch",
        handle=1.0,
        left_pawl_slide=PAWL_RATIO,
        right_pawl_slide=PAWL_RATIO,
    )

    mechanism_state(pack, "locked", latch=0.0)
    mechanism_state(pack, "unlocked", latch=HANDLE_ANGLE_UNLOCKED)
    configuration_sequence(
        pack,
        "unlock_cycle",
        [
            (0.0, "locked"),
            (1.5, "unlocked"),
            (3.0, "unlocked"),
            (4.5, "locked"),
        ],
    )
    return pack


if __name__ == "__main__":
    battery_pack()
