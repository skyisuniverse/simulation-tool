"""SpaceX Starbase Starship Self-Propelled Modular Transporter (SPMT) Master Assemblies.

Provides three complete articulated configurations:
1. starship_spmt_booster : Primary Super Heavy Booster & Full-Stack vertical transporter
   (96-wheel Twin-Train Scheuerle SPMT + Twin Z390 PPUs + Open-Compound Crossbeams +
   120 t Counterweight Ballast + SpaceX Booster Transport Stand with 20 articulated OLM
   hold-down clamps, 4 corner telescoping parking legs, 360-deg catwalk & rear ladder,
   and twin GN2 ullage purge bottle racks).
2. starship_spmt_ship : Upper-Stage Starship vertical transporter (same 96-wheel SPMT &
   Transport Stand base fitted with the removable SpaceX Upper-Stage Starship Aft-Skirt
   Adapter Ring with 6 padded aft-skirt clamps and wide aft-flap clearance bays).
3. spmt_open_compound : Bare 96-wheel Twin-Train Scheuerle SPMT Open-Compound + Twin
   Z390 PPUs + Crossbeams + Counterweight Ballast (for unobstructed chassis inspection).

Kinematics (all 96 tires stay planted at Z = 0.0 mm across every pose):
- hydraulic_lift   : ±300 mm vertical deck stroke (1,200 mm lowered -> 1,500 mm ride -> 1,800 mm raised)
- 48 wheel bogies  : ±130 deg electronic steering (Highway 0°, Crab 45°, Transverse 90°, Carousel Spin)
- parking_legs     : 4 coupled corner outrigger legs (-900 mm grounded at Z=0 to 0 mm road clearance)
- hold_down_clamps : 20 coupled OLM-style hold-down clamps (0° clamped to 35° open/retracted)
"""

import math
import build123d as bd
from cad import model
from cad.build123d import (
    configuration_sequence,
    gear_pair,
    mechanism_state,
    memo,
    rack_and_pinion_pair,
)

from bogie import bogie_axle_assembly, suspension_piston_rod
from compound_hardware import (
    bolster_mat_beam,
    counterweight_ballast_stack,
    open_compound_crossbeam,
)
from lib import specs
from ppu import ppu_z390
from ship_adapter import ship_transport_adapter
from spmt_module import spmt_6axle_module
from transport_stand import (
    build_stand_structure,
    hold_down_clamp_arm,
    outrigger_leg_ram,
)


@memo
def _build_spmt_deck_subassembly():
    """Build the twin-train 4-module Scheuerle SPMT deck, twin Z390 PPUs, crossbeams, and ballast."""
    mod_shape = spmt_6axle_module().shape
    ppu_shape = ppu_z390().shape
    cross_shape = open_compound_crossbeam().shape
    ballast_shape = counterweight_ballast_stack().shape
    bolster_shape = bolster_mat_beam().shape

    children = []

    # 4 x Scheuerle 6-axle SPMT modules (2 coupled end-to-end on Port +Y, 2 on Starboard -Y)
    for side_name, sy in (("port", 1.0), ("stbd", -1.0)):
        y_pos = sy * specs.TRAIN_Y_OFFSET
        for pos_name, sx in (("rear", -1.0), ("front", 1.0)):
            x_pos = sx * (specs.MODULE_LENGTH / 2.0)  # ±4,200 mm -> seamless 16,800 mm train
            m = bd.Pos(x_pos, y_pos, 0.0) * mod_shape
            m.label = f"spmt_mod_{side_name}_{pos_name}"
            children.append(m)

        # Scheuerle Z390 Diesel-Hydraulic PPU coupled at front (+X = +8,400 mm) of each train
        p = bd.Pos(specs.PPU_MOUNT_X, y_pos, 0.0) * ppu_shape
        p.label = f"ppu_z390_{side_name}"
        children.append(p)

        # Hardwood load-distribution bolster beam under the Transport Stand skid girders
        bol = bd.Pos(0.0, y_pos, specs.DECK_HEIGHT_NOMINAL) * bolster_shape
        bol.label = f"bolster_mat_{side_name}"
        children.append(bol)

        # Front & Rear Modular Counterweight Ballast Stacks (4 stacks = ~120 t low-CG ballast)
        for b_name, bx in (("front", specs.BALLAST_X_OFFSET), ("rear", -specs.BALLAST_X_OFFSET)):
            bal = bd.Pos(bx, y_pos, specs.DECK_HEIGHT_NOMINAL) * ballast_shape
            bal.label = f"ballast_{side_name}_{b_name}"
            children.append(bal)

    # 2 x Heavy Open-Compound Transverse Spacer Cross-Beams at front & rear (X = ±7,000 mm)
    for c_name, cx in (("rear", specs.CROSSBEAM_X_POSITIONS[0]), ("front", specs.CROSSBEAM_X_POSITIONS[1])):
        cb = bd.Pos(cx, 0.0, 0.0) * cross_shape
        cb.label = f"crossbeam_{c_name}"
        children.append(cb)

    return bd.Compound(children=children, label="spmt_deck_superstructure")


@memo
def _build_stand_fixed_compound():
    """Cached SpaceX Booster Transport Stand fixed weldment structure."""
    return bd.Compound(children=build_stand_structure(), label="transport_stand_structure")


def _assemble_transporter(label: str, include_stand: bool, include_ship_adapter: bool):
    """Build the complete articulated Starship SPMT assembly with joints, states, and rollout sequence."""
    bogie_specs = specs.bogie_world_positions()
    rod_shape = suspension_piston_rod().shape
    axle_shape = bogie_axle_assembly().shape

    # ------------------------------------------------------------------
    # 1. Ground Link: 48 Vertical Chrome Suspension Piston Rods (Z = 465..1,140 mm)
    #    Anchored to wheel elevation Z=0 so all 96 tires stay planted on the ground!
    # ------------------------------------------------------------------
    rod_children = []
    for b_name, _t, _m, _a, _s, bx, by in bogie_specs:
        r = bd.Pos(bx, by, 0.0) * rod_shape
        r.label = f"rod_{b_name}"
        rod_children.append(r)
    ground_rods = bd.Compound(children=rod_children, label="suspension_rods_ground")

    # ------------------------------------------------------------------
    # 2. 48 Steerable Dual-Wheel Bogies (RevoluteJoint ±130 deg around each rod's Z axis)
    # ------------------------------------------------------------------
    bogie_links = []
    for b_name, _t, _m, _a, _s, bx, by in bogie_specs:
        bogie = bd.Pos(bx, by, 0.0) * axle_shape
        bogie.label = f"bogie_{b_name}"
        steer_j = bd.RevoluteJoint(
            b_name,
            ground_rods,
            axis=bd.Axis((bx, by, specs.ROD_BASE_Z), (0, 0, 1)),
            angular_range=(-specs.STEER_LIMIT_DEG, specs.STEER_LIMIT_DEG),
        )
        bd.RigidJoint(b_name, bogie, steer_j.location)
        steer_j.connect_to(bogie.joints[b_name], angle=0.0)
        bogie_links.append(bogie)

    # ------------------------------------------------------------------
    # 3. Upper Lifting Link: Twin-Train SPMT Deck + PPUs + Crossbeams + Ballast (+ Stand / Ship Adapter)
    #    Slides vertically along Z by ±300 mm via hydraulic_lift LinearJoint!
    # ------------------------------------------------------------------
    upper_children = [_build_spmt_deck_subassembly()]
    if include_stand:
        upper_children.append(_build_stand_fixed_compound())
    if include_ship_adapter:
        adapter = ship_transport_adapter().shape
        adapter.label = "ship_transport_adapter"
        upper_children.append(adapter)
    upper_chassis = bd.Compound(children=upper_children, label="upper_spmt_chassis")

    lift_axis = bd.Axis((0.0, 0.0, specs.DECK_HEIGHT_NOMINAL), (0, 0, 1))
    lift_j = bd.LinearJoint(
        "hydraulic_lift",
        ground_rods,
        axis=lift_axis,
        linear_range=(-specs.SUSPENSION_STROKE_HALF, specs.SUSPENSION_STROKE_HALF),
    )
    bd.RigidJoint("hydraulic_lift", upper_chassis, bd.Location((0.0, 0.0, specs.DECK_HEIGHT_NOMINAL)))
    lift_j.connect_to(upper_chassis.joints["hydraulic_lift"], position=0.0)

    # ------------------------------------------------------------------
    # 4. Articulated Stand Mechanisms (4 Corner Parking Legs + 20 OLM Hold-Down Clamps)
    # ------------------------------------------------------------------
    leg_links = []
    clamp_links = []
    if include_stand:
        # 4 Corner Telescoping Outrigger Parking Legs (coupled via "parking_legs" in [-900, 0] mm)
        leg_shape = outrigger_leg_ram().shape
        leg_specs = (
            ("leg_FL", specs.OUTRIGGER_X, specs.OUTRIGGER_Y),
            ("leg_FR", specs.OUTRIGGER_X, -specs.OUTRIGGER_Y),
            ("leg_RL", -specs.OUTRIGGER_X, specs.OUTRIGGER_Y),
            ("leg_RR", -specs.OUTRIGGER_X, -specs.OUTRIGGER_Y),
        )
        for l_name, lx, ly in leg_specs:
            leg = bd.Pos(lx, ly, 0.0) * leg_shape
            leg.label = l_name
            slide_j = bd.LinearJoint(
                l_name,
                upper_chassis,
                axis=bd.Axis((lx, ly, specs.LEG_RETRACTED_Z), (0, 0, 1)),
                linear_range=(-specs.LEG_STROKE, 0.0),
            )
            bd.RigidJoint(l_name, leg, bd.Location((lx, ly, specs.LEG_RETRACTED_Z)))
            slide_j.connect_to(leg.joints[l_name], position=0.0)
            leg_links.append(leg)

        # Virtual master reference pinion to couple all 4 hydraulic parking legs together (1 mm per unit)
        bd.RevoluteJoint(
            "leg_pinion",
            upper_chassis,
            axis=bd.Axis((0.0, 0.0, specs.STAND_BASE_TOP_Z), (0, 0, 1)),
            angular_range=(-specs.LEG_STROKE, 0.0),
        )

        # 20 OLM-Style Hold-Down Clamp Arms (coupled via "hold_down_clamps" in [0, 35] deg)
        arm_shape = hold_down_clamp_arm().shape
        clamp_default_deg = specs.CLAMP_OPEN_ANGLE_DEG if include_ship_adapter else 0.0
        for k in range(specs.CLAMP_COUNT):
            ang_deg = k * (360.0 / specs.CLAMP_COUNT)
            rad = math.radians(ang_deg)
            hx = 4900.0 * math.cos(rad)
            hy = 4900.0 * math.sin(rad)
            hz = 6620.0
            # Tangential hinge axis: +rotation swings inward clamp nose UP & OUTWARD!
            axis_dir = (-math.sin(rad), math.cos(rad), 0.0)

            c_name = f"clamp_{k + 1:02d}"
            arm = bd.Rot(0, 0, ang_deg) * bd.Pos(4900.0, 0.0, hz) * arm_shape
            arm.label = c_name
            hinge_j = bd.RevoluteJoint(
                c_name,
                upper_chassis,
                axis=bd.Axis((hx, hy, hz), axis_dir),
                angular_range=(0.0, specs.CLAMP_OPEN_ANGLE_DEG),
            )
            bd.RigidJoint(c_name, arm, hinge_j.location)
            hinge_j.connect_to(arm.joints[c_name], angle=clamp_default_deg)
            clamp_links.append(arm)

    # ------------------------------------------------------------------
    # 5. Assemble Top-Level Compound + Couplings + Mechanism States + Motion Sequence
    # ------------------------------------------------------------------
    all_children = [ground_rods, *bogie_links, upper_chassis, *leg_links, *clamp_links]
    assembly = bd.Compound(children=all_children, label=label)

    if include_stand:
        rack_and_pinion_pair(
            assembly,
            "parking_legs",
            leg_pinion=1.0,
            leg_FL=1.0,
            leg_FR=1.0,
            leg_RL=1.0,
            leg_RR=1.0,
        )
        clamp_ratios = {f"clamp_{k + 1:02d}": 1.0 for k in range(specs.CLAMP_COUNT)}
        gear_pair(assembly, "hold_down_clamps", **clamp_ratios)

    # Build steering angle dictionaries for all 4 real Scheuerle SPMT steering modes
    steer_straight = {b[0]: 0.0 for b in bogie_specs}
    steer_crab45 = {b[0]: 45.0 for b in bogie_specs}
    steer_trans90 = {b[0]: 90.0 for b in bogie_specs}
    steer_carousel = {b[0]: specs.carousel_angle_deg(b[5], b[6]) for b in bogie_specs}

    # Named Mechanism States
    if include_stand:
        clamp_as_built = 0.0  # Coupling value 0 is always as-built!
        clamp_other = -specs.CLAMP_OPEN_ANGLE_DEG if include_ship_adapter else specs.CLAMP_OPEN_ANGLE_DEG

        mechanism_state(
            assembly, "highway_rollout",
            hydraulic_lift=0.0, parking_legs=0.0, hold_down_clamps=clamp_as_built, **steer_straight
        )
        mechanism_state(
            assembly, "crab_diagonal_45",
            hydraulic_lift=0.0, parking_legs=0.0, hold_down_clamps=clamp_as_built, **steer_crab45
        )
        mechanism_state(
            assembly, "transverse_bay_entry_90",
            hydraulic_lift=0.0, parking_legs=0.0, hold_down_clamps=clamp_as_built, **steer_trans90
        )
        mechanism_state(
            assembly, "carousel_spin",
            hydraulic_lift=0.0, parking_legs=0.0, hold_down_clamps=clamp_as_built, **steer_carousel
        )
        mechanism_state(
            assembly, "parked_on_outriggers",
            hydraulic_lift=0.0, parking_legs=-specs.LEG_STROKE, hold_down_clamps=clamp_as_built, **steer_straight
        )
        mechanism_state(
            assembly, "lowered_deck_disengage",
            hydraulic_lift=-specs.SUSPENSION_STROKE_HALF, parking_legs=-600.0, hold_down_clamps=clamp_as_built, **steer_straight
        )
        mechanism_state(
            assembly, "high_lift_clearance",
            hydraulic_lift=specs.SUSPENSION_STROKE_HALF, parking_legs=0.0, hold_down_clamps=clamp_as_built, **steer_straight
        )
        if not include_ship_adapter:
            mechanism_state(
                assembly, "clamps_open_loading",
                hydraulic_lift=0.0, parking_legs=-specs.LEG_STROKE, hold_down_clamps=clamp_other, **steer_straight
            )
            configuration_sequence(
                assembly,
                "starbase_rollout_cycle",
                [
                    (0.0, "clamps_open_loading"),
                    (2.0, "parked_on_outriggers"),
                    (4.0, "highway_rollout"),
                    (6.0, "high_lift_clearance"),
                    (8.0, "crab_diagonal_45"),
                    (10.0, "transverse_bay_entry_90"),
                    (12.0, "carousel_spin"),
                    (14.0, "highway_rollout"),
                ],
            )
        else:
            configuration_sequence(
                assembly,
                "ship_rollout_cycle",
                [
                    (0.0, "parked_on_outriggers"),
                    (2.0, "highway_rollout"),
                    (4.0, "crab_diagonal_45"),
                    (6.0, "transverse_bay_entry_90"),
                    (8.0, "carousel_spin"),
                    (10.0, "highway_rollout"),
                ],
            )
    else:
        mechanism_state(assembly, "highway_ride", hydraulic_lift=0.0, **steer_straight)
        mechanism_state(assembly, "lowered_approach", hydraulic_lift=-specs.SUSPENSION_STROKE_HALF, **steer_straight)
        mechanism_state(assembly, "raised_lift", hydraulic_lift=specs.SUSPENSION_STROKE_HALF, **steer_straight)
        mechanism_state(assembly, "crab_diagonal_45", hydraulic_lift=0.0, **steer_crab45)
        mechanism_state(assembly, "transverse_90", hydraulic_lift=0.0, **steer_trans90)
        mechanism_state(assembly, "carousel_spin", hydraulic_lift=0.0, **steer_carousel)
        configuration_sequence(
            assembly,
            "spmt_maneuver_demo",
            [
                (0.0, "lowered_approach"),
                (2.0, "raised_lift"),
                (4.0, "highway_ride"),
                (6.0, "crab_diagonal_45"),
                (8.0, "transverse_90"),
                (10.0, "carousel_spin"),
                (12.0, "highway_ride"),
            ],
        )

    bb = assembly.bounding_box()
    assert abs(bb.min.Z - 0.0) < 1.0, f"Tires must sit at Z=0, got {bb.min.Z}"
    return assembly


@model
def starship_spmt_booster():
    """SpaceX Starbase Starship SPMT — Super Heavy Booster & Full-Stack Configuration."""
    return _assemble_transporter("starship_spmt_booster", include_stand=True, include_ship_adapter=False)


@model
def starship_spmt_ship():
    """SpaceX Starbase Starship SPMT — Upper-Stage Starship Configuration (with Ship Adapter)."""
    return _assemble_transporter("starship_spmt_ship", include_stand=True, include_ship_adapter=True)


@model
def spmt_open_compound():
    """Bare 96-Wheel Twin-Train Scheuerle SPMT Open-Compound + Twin Z390 PPUs + Ballast."""
    return _assemble_transporter("spmt_open_compound", include_stand=False, include_ship_adapter=False)


if __name__ == "__main__":
    starship_spmt_booster()
    starship_spmt_ship()
    spmt_open_compound()
