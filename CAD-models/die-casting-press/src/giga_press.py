"""9,000-Ton Class Ultra-Large High-Pressure Die-Casting (HPDC) Giga Press — Root Assembly.

Composes all sub-assemblies into a 1:1 parametric articulated machine with:
  - Exact analytical 5-point horizontal double-toggle clamping kinematics (2,200 mm stroke)
  - Articulated hydraulic ejector box & knockout pins carrying the sculpted EV megacasting
  - Articulated cold-chamber 5S beryllium-copper injection plunger (1,800 mm stroke)
  - Synchronized dual sliding armored safety doors (4,400 mm stroke, coupled via rack_and_pinion_pair)
  - Named mechanism states: "as_built_open", "clamped", "injection", "open", "ejection"
  - Full industrial HPDC "casting_cycle" configuration sequence with solved dense waypoints
  - Showcase GLB animation ("giga_press_showcase")
"""

import math
import build123d as bd
from cad import model
from cad.build123d import (
    animation,
    configuration_sequence,
    mechanism_state,
    rack_and_pinion_pair,
)

import spec
from bed_frame import bed_frame
from injection_unit import injection_plunger, injection_unit_stationary
from mega_die_set import cover_die_half, ejector_die_half, ev_megacasting
from peripherals_and_safety import (
    hpu_and_vacuum_skid,
    operator_hmi_and_plc,
    safety_door_left,
    safety_door_right,
    safety_gantry_and_catwalk,
)
from platens_and_tiebars import fixed_platen, moving_platen, tail_platen, tie_bars_and_nuts
from toggle_clamping import (
    clamping_cylinder,
    crosshead_link_left,
    crosshead_link_right,
    ejector_housing,
    ejector_knockout_plate,
    front_toggle_link_left,
    front_toggle_link_right,
    moving_platen_toggle_pins,
    rear_toggle_link_left,
    rear_toggle_link_right,
    toggle_crosshead,
    toggle_stationary_pins,
)

# Tunable top-level viewer parameters for the as-built display pose
OPEN_STROKE = model.param("open_stroke", spec.AS_BUILT_CLAMP_STROKE, min=0.0, max=spec.MAX_CLAMP_STROKE, unit="mm")
DOORS_OPEN = model.param("doors_open", spec.AS_BUILT_DOOR_OPEN, min=0.0, max=spec.DOOR_STROKE_MAX, unit="mm")


def _pose_dict(platen_open: float, ejector: float = 0.0, plunger: float = 0.0, doors_mm: float = 0.0) -> dict:
    """Build a complete synchronized joint/coupling target dictionary for any press state."""
    d = spec.toggle_joint_deltas(platen_open)
    # Coupling 'safety_doors' is relative to as-built DOORS_OPEN (1 coupling unit = 4400 mm)
    door_c = (doors_mm - DOORS_OPEN) / spec.DOOR_STROKE_MAX
    d.update(
        {
            "ejector_stroke": ejector,
            "plunger_stroke": plunger,
            "safety_doors": door_c,
        }
    )
    return d


def _build_casting_cycle_waypoints():
    """Generate dense exact kinematic waypoints for a full 16-second HPDC Giga Press cycle:
      0.0s .. 1.5s : Safety doors slide shut (press open at 2,200 mm)
      1.5s .. 4.5s : 5-point double toggle extends & clamps Moving Platen smoothly (2,200 -> 0 mm)
      4.5s .. 6.2s : Slow-shot + explosive fast-shot + intensifier hold (plunger 0 -> 1,800 mm)
      6.2s .. 7.8s : Aluminum solidification & vacuum hold dwell
      7.8s .. 10.8s: Toggle folds & Moving Platen retracts open (0 -> 2,200 mm), plunger retracts
      10.8s .. 12.2s: Safety doors slide open (0 -> 4,400 mm)
      12.2s .. 13.8s: Hydraulic Ejector pushes EV Megacasting forward (0 -> 340 mm)
      13.8s .. 14.8s: Part extraction dwell
      14.8s .. 16.0s: Hydraulic Ejector retracts home (340 -> 0 mm)
    """
    wps = []

    def add_seg(t0, t1, n_steps, s0, s1, ej0, ej1, pl0, pl1, dr0, dr1, smooth=True):
        for i in range(n_steps + 1):
            if i == 0 and wps:
                continue
            u = i / n_steps
            f = (3 * u * u - 2 * u * u * u) if smooth else u
            t = t0 + u * (t1 - t0)
            s = s0 + f * (s1 - s0)
            ej = ej0 + f * (ej1 - ej0)
            pl = pl0 + f * (pl1 - pl0)
            dr = dr0 + f * (dr1 - dr0)
            wps.append((round(t, 4), _pose_dict(s, ej, pl, dr)))

    s_max = spec.MAX_CLAMP_STROKE
    d_max = spec.DOOR_STROKE_MAX
    ej_max = spec.EJECTOR_STROKE_MAX
    pl_max = spec.PLUNGER_STROKE_MAX

    # Start open with doors open -> close doors
    add_seg(0.0, 1.5, 6, s_max, s_max, 0.0, 0.0, 0.0, 0.0, d_max, 0.0)
    # Close toggle & clamp dies (dense samples keep 5-point toggle pin alignment exact!)
    add_seg(1.5, 4.5, 24, s_max, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0)
    # Cold-chamber shot: slow-shot (0..800 mm) then fast-shot (800..1800 mm)
    add_seg(4.5, 5.6, 6, 0.0, 0.0, 0.0, 0.0, 0.0, 800.0, 0.0, 0.0)
    add_seg(5.6, 6.2, 6, 0.0, 0.0, 0.0, 0.0, 800.0, pl_max, 0.0, 0.0)
    # Solidification dwell under 9,000-ton clamp + intensifier pressure
    add_seg(6.2, 7.8, 2, 0.0, 0.0, 0.0, 0.0, pl_max, pl_max, 0.0, 0.0, smooth=False)
    # Open toggle & Moving Platen while plunger retracts
    add_seg(7.8, 10.8, 24, 0.0, s_max, 0.0, 0.0, pl_max, 0.0, 0.0, 0.0)
    # Slide safety doors wide open
    add_seg(10.8, 12.2, 6, s_max, s_max, 0.0, 0.0, 0.0, 0.0, 0.0, d_max)
    # Eject EV Megacasting forward into open daylight
    add_seg(12.2, 13.8, 8, s_max, s_max, 0.0, ej_max, 0.0, 0.0, d_max, d_max)
    # Extraction hold
    add_seg(13.8, 14.8, 2, s_max, s_max, ej_max, ej_max, 0.0, 0.0, d_max, d_max, smooth=False)
    # Retract ejector home
    add_seg(14.8, 16.0, 6, s_max, s_max, ej_max, 0.0, 0.0, 0.0, d_max, d_max)
    return wps


@model
def giga_press():
    """Complete 9,000-Ton Class Giga Press Ultra-Large HPDC Assembly."""
    # -------------------------------------------------------------------------
    # 1. Load Stationary Sub-Assemblies (all built in canonical clamped world frame)
    # -------------------------------------------------------------------------
    bed = bed_frame().shape
    fp = fixed_platen().shape
    tp = tail_platen().shape
    tie_bars = tie_bars_and_nuts().shape
    tail_pins = toggle_stationary_pins().shape
    clamp_cyl = clamping_cylinder().shape
    cover_die = cover_die_half().shape
    inj_stat = injection_unit_stationary().shape
    gantry = safety_gantry_and_catwalk().shape
    hpu = hpu_and_vacuum_skid().shape
    hmi = operator_hmi_and_plc().shape

    # -------------------------------------------------------------------------
    # 2. Load Articulated Sub-Assemblies (each built at clamped s=0 world frame)
    # -------------------------------------------------------------------------
    moving_core = bd.Compound(
        children=[
            moving_platen().shape,
            moving_platen_toggle_pins().shape,
            ejector_die_half().shape,
            ejector_housing().shape,
        ],
        label="moving_platen_carriage",
    )
    ejector_asm = bd.Compound(
        children=[
            ejector_knockout_plate().shape,
            ev_megacasting().shape,
        ],
        label="ejector_and_ev_megacasting",
    )
    fl_right = front_toggle_link_right().shape
    fl_left = front_toggle_link_left().shape
    rl_right = rear_toggle_link_right().shape
    rl_left = rear_toggle_link_left().shape
    crosshead = toggle_crosshead().shape
    cl_right = crosshead_link_right().shape
    cl_left = crosshead_link_left().shape
    plunger = injection_plunger().shape
    door_r = safety_door_right().shape
    door_l = safety_door_left().shape

    # -------------------------------------------------------------------------
    # 3. Declare All Joints in Canonical Clamped Coordinates BEFORE connect_to
    # -------------------------------------------------------------------------
    k0 = spec.CLAMPED_KIN
    d_built = spec.toggle_joint_deltas(OPEN_STROKE)
    max_crosshead_slide = spec.OPEN_KIN["xc"] - k0["xc"]

    # Ground (bed) -> Moving Platen Carriage (+X linear slide)
    ax_platen = bd.Axis((0.0, 0.0, spec.Z_CENTER), (1.0, 0.0, 0.0))
    j_platen = bd.LinearJoint("platen_open", bed, axis=ax_platen, linear_range=(0.0, spec.MAX_CLAMP_STROKE))
    bd.RigidJoint("platen_open", moving_core, bd.Location(ax_platen.position))

    # Moving Platen Carriage -> Ejector + EV Megacasting (-X linear slide)
    ax_ej = bd.Axis((spec.MOVING_PLATEN_X0_CLAMPED, 0.0, spec.Z_CENTER), (-1.0, 0.0, 0.0))
    j_ej = bd.LinearJoint("ejector_stroke", moving_core, axis=ax_ej, linear_range=(0.0, spec.EJECTOR_STROKE_MAX))
    bd.RigidJoint("ejector_stroke", ejector_asm, bd.Location(ax_ej.position))

    # Moving Platen Carriage -> Front Toggle Links (Right & Left Revolute about +Z at M)
    ax_fl_r = bd.Axis((spec.TOGGLE_XM0, +spec.TOGGLE_HINGE_Y, spec.Z_CENTER), (0.0, 0.0, 1.0))
    j_fl_r = bd.RevoluteJoint("front_link_right", moving_core, axis=ax_fl_r, angular_range=(-2.0, 62.0))
    bd.RigidJoint("front_link_right", fl_right, j_fl_r.location)

    ax_fl_l = bd.Axis((spec.TOGGLE_XM0, -spec.TOGGLE_HINGE_Y, spec.Z_CENTER), (0.0, 0.0, 1.0))
    j_fl_l = bd.RevoluteJoint("front_link_left", moving_core, axis=ax_fl_l, angular_range=(-62.0, 2.0))
    bd.RigidJoint("front_link_left", fl_left, j_fl_l.location)

    # Ground (bed) -> Rear Toggle Links (Right & Left Revolute about +Z at Tail Platen T)
    ax_rl_r = bd.Axis((spec.TOGGLE_XT, +spec.TOGGLE_HINGE_Y, spec.Z_CENTER), (0.0, 0.0, 1.0))
    j_rl_r = bd.RevoluteJoint("rear_link_right", bed, axis=ax_rl_r, angular_range=(-62.0, 2.0))
    bd.RigidJoint("rear_link_right", rl_right, j_rl_r.location)

    ax_rl_l = bd.Axis((spec.TOGGLE_XT, -spec.TOGGLE_HINGE_Y, spec.Z_CENTER), (0.0, 0.0, 1.0))
    j_rl_l = bd.RevoluteJoint("rear_link_left", bed, axis=ax_rl_l, angular_range=(-2.0, 62.0))
    bd.RigidJoint("rear_link_left", rl_left, j_rl_l.location)

    # Ground (bed) -> Toggle Crosshead (+X linear slide)
    ax_ch = bd.Axis((k0["xc"], 0.0, spec.Z_CENTER), (1.0, 0.0, 0.0))
    j_ch = bd.LinearJoint("crosshead_slide", bed, axis=ax_ch, linear_range=(0.0, max_crosshead_slide + 10.0))
    bd.RigidJoint("crosshead_slide", crosshead, bd.Location(ax_ch.position))

    # Toggle Crosshead -> Crosshead Connecting Links (Right & Left Revolute about +Z at C)
    ax_cl_r = bd.Axis((k0["xc"], +spec.CROSSHEAD_PIN_Y, spec.Z_CENTER), (0.0, 0.0, 1.0))
    j_cl_r = bd.RevoluteJoint("cross_link_right", crosshead, axis=ax_cl_r, angular_range=(-2.0, 50.0))
    bd.RigidJoint("cross_link_right", cl_right, j_cl_r.location)

    ax_cl_l = bd.Axis((k0["xc"], -spec.CROSSHEAD_PIN_Y, spec.Z_CENTER), (0.0, 0.0, 1.0))
    j_cl_l = bd.RevoluteJoint("cross_link_left", crosshead, axis=ax_cl_l, angular_range=(-50.0, 2.0))
    bd.RigidJoint("cross_link_left", cl_left, j_cl_l.location)

    # Ground (bed) -> Injection Plunger (+X linear slide along SHOT_Z)
    ax_pl = bd.Axis((-4060.0, 0.0, spec.SHOT_Z), (1.0, 0.0, 0.0))
    j_pl = bd.LinearJoint("plunger_stroke", bed, axis=ax_pl, linear_range=(0.0, spec.PLUNGER_STROKE_MAX))
    bd.RigidJoint("plunger_stroke", plunger, bd.Location(ax_pl.position))

    # Ground (bed) -> Dual Sliding Safety Doors (+X linear slide, coupled via reference pinion)
    ax_dr = bd.Axis((0.0, +3320.0, spec.Z_CENTER), (1.0, 0.0, 0.0))
    j_dr = bd.LinearJoint("door_right_open", bed, axis=ax_dr, linear_range=(0.0, spec.DOOR_STROKE_MAX))
    bd.RigidJoint("door_right_open", door_r, bd.Location(ax_dr.position))

    ax_dl = bd.Axis((0.0, -3320.0, spec.Z_CENTER), (1.0, 0.0, 0.0))
    j_dl = bd.LinearJoint("door_left_open", bed, axis=ax_dl, linear_range=(0.0, spec.DOOR_STROKE_MAX))
    bd.RigidJoint("door_left_open", door_l, bd.Location(ax_dl.position))

    # Reference pinion for synchronous dual sliding door coupling
    bd.RevoluteJoint("door_pinion", bed, axis=bd.Axis((0.0, 0.0, 5600.0), (0.0, 0.0, 1.0)), angular_range=(-720.0, 720.0))

    # -------------------------------------------------------------------------
    # 4. Connect Joints Strictly TOP-DOWN at As-Built Showcase Pose
    # -------------------------------------------------------------------------
    # Tier 1: Ground -> Primary Moving Assemblies
    j_platen.connect_to(moving_core.joints["platen_open"], position=d_built["platen_open"])
    j_ch.connect_to(crosshead.joints["crosshead_slide"], position=d_built["crosshead_slide"])
    j_rl_r.connect_to(rl_right.joints["rear_link_right"], angle=d_built["rear_link_right"])
    j_rl_l.connect_to(rl_left.joints["rear_link_left"], angle=d_built["rear_link_left"])
    j_pl.connect_to(plunger.joints["plunger_stroke"], position=0.0)
    j_dr.connect_to(door_r.joints["door_right_open"], position=DOORS_OPEN)
    j_dl.connect_to(door_l.joints["door_left_open"], position=DOORS_OPEN)

    # Tier 2: Moving Assemblies -> Their Child Links (after parents are placed!)
    j_ej.connect_to(ejector_asm.joints["ejector_stroke"], position=0.0)
    j_fl_r.connect_to(fl_right.joints["front_link_right"], angle=d_built["front_link_right"])
    j_fl_l.connect_to(fl_left.joints["front_link_left"], angle=d_built["front_link_left"])
    j_cl_r.connect_to(cl_right.joints["cross_link_right"], angle=d_built["cross_link_right"])
    j_cl_l.connect_to(cl_left.joints["cross_link_left"], angle=d_built["cross_link_left"])

    # -------------------------------------------------------------------------
    # 5. Compose Root Assembly, Coupling, Mechanism States & Casting Cycle Motion
    # -------------------------------------------------------------------------
    assembly = bd.Compound(
        children=[
            bed,
            fp,
            tp,
            tie_bars,
            tail_pins,
            clamp_cyl,
            cover_die,
            inj_stat,
            gantry,
            hpu,
            hmi,
            moving_core,
            ejector_asm,
            fl_right,
            fl_left,
            rl_right,
            rl_left,
            crosshead,
            cl_right,
            cl_left,
            plunger,
            door_r,
            door_l,
        ],
        label="giga_press",
    )

    # Couple both safety doors into one synchronized control ('safety_doors')
    rack_and_pinion_pair(
        assembly,
        "safety_doors",
        door_pinion=360.0,
        door_right_open=spec.DOOR_STROKE_MAX,
        door_left_open=spec.DOOR_STROKE_MAX,
    )

    # Named Mechanism States
    mechanism_state(assembly, "as_built_showcase", **_pose_dict(OPEN_STROKE, 0.0, 0.0, DOORS_OPEN))
    mechanism_state(assembly, "clamped", **_pose_dict(0.0, 0.0, 0.0, 0.0))
    mechanism_state(assembly, "injection", **_pose_dict(0.0, 0.0, spec.PLUNGER_STROKE_MAX, 0.0))
    mechanism_state(assembly, "open", **_pose_dict(spec.MAX_CLAMP_STROKE, 0.0, 0.0, spec.DOOR_STROKE_MAX))
    mechanism_state(
        assembly,
        "ejection",
        **_pose_dict(spec.MAX_CLAMP_STROKE, spec.EJECTOR_STROKE_MAX, 0.0, spec.DOOR_STROKE_MAX),
    )

    # Full Synchronized 16-Second Industrial HPDC Casting Cycle Configuration Sequence
    configuration_sequence(
        assembly,
        "casting_cycle",
        _build_casting_cycle_waypoints(),
        ease="linear",
    )

    # GLB Showcase Animation driving the complete casting cycle
    show = animation(assembly, "giga_press_showcase", duration=12.0)
    show.pose(
        at={
            0.0: "open",
            1.5: _pose_dict(spec.MAX_CLAMP_STROKE, 0.0, 0.0, 0.0),
            4.0: "clamped",
            5.5: "injection",
            7.0: "clamped",
            9.5: "open",
            11.0: "ejection",
            12.0: "open",
        }
    )

    bb = assembly.bounding_box()
    assert abs(bb.min.Z - spec.FLOOR_Z) < 1.0, f"Assembly floor min Z expected ~0, got {bb.min.Z}"
    return assembly


if __name__ == "__main__":
    giga_press()
