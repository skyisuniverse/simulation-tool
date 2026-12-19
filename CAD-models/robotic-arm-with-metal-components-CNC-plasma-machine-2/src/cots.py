"""COTS motion, bearing, drive, and CNC machine plasma torch components.

All structural metal components live in the link modules (base.py, turret.py,
lower_arm.py, forearm.py, wrist.py) and are 100% flat CNC-plasma-cut steel plates.
This module provides only standard off-the-shelf mechanical hardware (slewing
bearings, flanged bearings, planetary gearboxes + steppers, HTD pulleys & belts,
ground steel shafts, flanged shaft hubs, and a CNC machine plasma torch).
"""

import math
import build123d as bd
from bd_materials import metals, plastics
from cad import model

from lib.spec import (
    COLOR_BELT_RUBBER,
    COLOR_CAST_IRON,
    COLOR_COPPER,
    COLOR_GEARBOX_SLV,
    COLOR_MOTOR_BLK,
    COLOR_PULLEY_ALU,
    COLOR_SHAFT_CHROME,
    COLOR_TORCH_BODY,
    J1_PINION_PD,
    J1_SLEW_BODY_OD,
    J1_SLEW_GEAR_OD,
    J1_SLEW_H,
    J1_SLEW_ID,
    J1_SLEW_IN_BCD,
    J1_SLEW_OUT_BCD,
    J2_UCF_BOLT_SQ,
    J2_UCF_H,
    J2_UCF_HOUSING_SQ,
    J2_SHAFT_D,
    J3_UCF_BOLT_SQ,
    J3_UCF_H,
    J3_UCF_HOUSING_SQ,
    J3_SHAFT_D,
    J4_SLEW_H,
    J4_SLEW_ID,
    J4_SLEW_IN_BCD,
    J4_SLEW_OD,
    J4_SLEW_OUT_BCD,
    J5_SHAFT_D,
    J5_UCFL_H,
    J5_UCFL_PITCH,
    NEMA23_FLANGE,
    NEMA23_LEN,
    NEMA34_FLANGE,
    NEMA34_LEN,
    PLF060_BOLT_SQ,
    PLF060_BOX_LEN,
    PLF060_FLANGE,
    PLF060_PILOT_D,
    PLF060_SHAFT_D,
    PLF060_SHAFT_L,
    PLF090_BOLT_SQ,
    PLF090_BOX_LEN,
    PLF090_FLANGE,
    PLF090_PILOT_D,
    PLF090_SHAFT_D,
    PLF090_SHAFT_L,
    TORCH_BARREL_D,
    TORCH_LEN,
)


def _mat(shape, material, color, label):
    shape.material = material
    shape.color = color
    shape.label = label
    return shape


def _bolt_circle_cyls(bcd, count, hole_d, z0, z1, start_deg=0.0):
    r = bcd / 2.0
    h = z1 - z0
    cyls = []
    for i in range(count):
        ang = math.radians(start_deg + i * 360.0 / count)
        cyls.append(
            bd.Pos(r * math.cos(ang), r * math.sin(ang), z0)
            * bd.Cylinder(hole_d / 2.0, h, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
        )
    return cyls


# ==============================================================================
# Slewing Bearings (J1 External-Gear Slew Ring & J4 Crossed-Roller Ring)
# ==============================================================================
@model
def j1_slew_ring():
    """J1 external-gear slewing ring bearing (Z=0 to J1_SLEW_H)."""
    # Inner stationary ring (bolts to Base Top Ring, Z=0..38)
    inner = bd.Cylinder(
        (J1_SLEW_IN_BCD / 2.0 + 18.0),
        J1_SLEW_H - 4.0,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    ) - bd.Cylinder(
        J1_SLEW_ID / 2.0,
        J1_SLEW_H,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    inner = inner - _bolt_circle_cyls(J1_SLEW_IN_BCD, 12, 10.5, -1.0, J1_SLEW_H)
    inner = _mat(inner, metals.alloy_steel(), "#3c434a", "j1_slew_inner_ring")

    # Outer rotating geared ring (bolts to Turret Floor, Z=4..44, gear band Z=6..40)
    r_in_outer = J1_SLEW_IN_BCD / 2.0 + 20.0
    outer_body = bd.Pos(0, 0, 4.0) * (
        bd.Cylinder(
            J1_SLEW_BODY_OD / 2.0,
            J1_SLEW_H - 4.0,
            align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
        )
        - bd.Cylinder(
            r_in_outer,
            J1_SLEW_H,
            align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
        )
    )
    # Representative external gear ring band (clean cylindrical pitch/tip ring)
    gear_ring = bd.Pos(0, 0, 6.0) * (
        bd.Cylinder(
            J1_SLEW_GEAR_OD / 2.0 - 0.5,
            J1_SLEW_H - 10.0,
            align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
        )
        - bd.Cylinder(
            J1_SLEW_BODY_OD / 2.0 - 1.0,
            J1_SLEW_H,
            align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
        )
    )
    outer = (outer_body + gear_ring) - _bolt_circle_cyls(
        J1_SLEW_OUT_BCD, 12, 10.5, 0.0, J1_SLEW_H + 2.0
    )
    outer = _mat(outer, metals.alloy_steel(), COLOR_CAST_IRON, "j1_slew_outer_gear_ring")

    return bd.Compound(children=[inner, outer], label="j1_slew_ring")


@model
def j1_spur_pinion():
    """J1 drive spur pinion (mounted on J1 gearbox shaft, Z=0..34)."""
    body = bd.Cylinder(
        J1_PINION_PD / 2.0 - 0.5,
        34.0,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    ) - bd.Cylinder(
        PLF090_SHAFT_D / 2.0,
        36.0,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    return _mat(body, metals.alloy_steel(), COLOR_GEARBOX_SLV, "j1_spur_pinion")


@model
def j4_slew_ring():
    """J4 crossed-roller turntable bearing (axis along +Z, Z=0..J4_SLEW_H)."""
    r_split = (J4_SLEW_IN_BCD + J4_SLEW_OUT_BCD) / 4.0  # 58.0 mm
    inner = bd.Cylinder(
        r_split - 1.0,
        J4_SLEW_H - 2.0,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    ) - bd.Cylinder(
        J4_SLEW_ID / 2.0,
        J4_SLEW_H,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    inner = inner - _bolt_circle_cyls(J4_SLEW_IN_BCD, 8, 6.6, -1.0, J4_SLEW_H)
    inner = _mat(inner, metals.alloy_steel(), "#4b545e", "j4_slew_inner")

    outer = bd.Pos(0, 0, 2.0) * (
        bd.Cylinder(
            J4_SLEW_OD / 2.0,
            J4_SLEW_H - 2.0,
            align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
        )
        - bd.Cylinder(
            r_split + 1.0,
            J4_SLEW_H,
            align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
        )
    )
    outer = outer - _bolt_circle_cyls(J4_SLEW_OUT_BCD, 8, 9.0, 0.0, J4_SLEW_H + 2.0)
    outer = _mat(outer, metals.alloy_steel(), COLOR_CAST_IRON, "j4_slew_outer")

    return bd.Compound(children=[inner, outer], label="j4_slew_ring")


# ==============================================================================
# Flanged Bearing Units (UCF208, UCF206, UCFL204)
# Back mounting face at Z=0, bearing protrudes along +Z to Z=H.
# ==============================================================================
def _ucf_square_bearing(sq_size, bolt_sq, hole_d, shaft_d, total_h, label):
    flange_t = 14.0 if sq_size > 115 else 12.0
    boss_r = shaft_d * 0.92
    with bd.BuildSketch() as sk:
        bd.RectangleRounded(sq_size, sq_size, 14.0)
    flange = bd.extrude(sk.face(), flange_t, dir=(0, 0, 1))
    boss = bd.Pos(0, 0, flange_t) * bd.Cylinder(
        boss_r,
        total_h - flange_t - 6.0,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    housing = flange + boss
    # 4 corner mounting holes + central bore
    cuts = [
        bd.Cylinder(
            shaft_d / 2.0 + 3.0,
            total_h + 2.0,
            align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
        )
    ]
    h = bolt_sq / 2.0
    for sx in (-h, h):
        for sy in (-h, h):
            cuts.append(
                bd.Pos(sx, sy, -1.0)
                * bd.Cylinder(
                    hole_d / 2.0,
                    flange_t + 4.0,
                    align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
                )
            )
    housing = _mat(housing - cuts, metals.mild_steel(), COLOR_CAST_IRON, f"{label}_housing")

    # Inner bearing race + set-screw collar protruding to total_h
    race = bd.Pos(0, 0, 2.0) * (
        bd.Cylinder(
            shaft_d / 2.0 + 2.8,
            total_h - 2.0,
            align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
        )
        - bd.Cylinder(
            shaft_d / 2.0 + 0.15,
            total_h,
            align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
        )
    )
    race = _mat(race, metals.alloy_steel(), COLOR_SHAFT_CHROME, f"{label}_race")
    return bd.Compound(children=[housing, race], label=label)


@model
def bearing_ucf208():
    """UCF208 4-bolt square flanged bearing unit (40 mm bore, J2 shoulder)."""
    return _ucf_square_bearing(
        J2_UCF_HOUSING_SQ, J2_UCF_BOLT_SQ, 13.0, J2_SHAFT_D, J2_UCF_H, "ucf208"
    )


@model
def bearing_ucf206():
    """UCF206 4-bolt square flanged bearing unit (30 mm bore, J3 elbow)."""
    return _ucf_square_bearing(
        J3_UCF_HOUSING_SQ, J3_UCF_BOLT_SQ, 11.0, J3_SHAFT_D, J3_UCF_H, "ucf206"
    )


@model
def bearing_ucfl204():
    """UCFL204 2-bolt oval flanged bearing unit (20 mm bore, J5 wrist)."""
    flange_t = 10.0
    with bd.BuildSketch() as sk:
        bd.SlotOverall(113.0, 44.0)
        bd.Circle(29.0)
    flange = bd.extrude(sk.face(), flange_t, dir=(0, 0, 1))
    boss = bd.Pos(0, 0, flange_t) * bd.Cylinder(
        22.0,
        J5_UCFL_H - flange_t - 4.0,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    cuts = [
        bd.Cylinder(
            J5_SHAFT_D / 2.0 + 2.5,
            J5_UCFL_H + 2.0,
            align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
        )
    ]
    for sx in (-J5_UCFL_PITCH / 2.0, J5_UCFL_PITCH / 2.0):
        cuts.append(
            bd.Pos(sx, 0, -1.0)
            * bd.Cylinder(
                5.5,
                flange_t + 4.0,
                align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
            )
        )
    housing = _mat((flange + boss) - cuts, metals.mild_steel(), COLOR_CAST_IRON, "ucfl204_housing")
    race = bd.Pos(0, 0, 2.0) * (
        bd.Cylinder(
            J5_SHAFT_D / 2.0 + 2.3,
            J5_UCFL_H - 2.0,
            align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
        )
        - bd.Cylinder(
            J5_SHAFT_D / 2.0 + 0.15,
            J5_UCFL_H,
            align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
        )
    )
    race = _mat(race, metals.alloy_steel(), COLOR_SHAFT_CHROME, "ucfl204_race")
    return bd.Compound(children=[housing, race], label="ucfl204")


# ==============================================================================
# Planetary Gearbox + Stepper Drive Assemblies
# Mounting flange face sits at Z=0:
#   - Output pilot & shaft protrude along +Z
#   - Gearbox body & stepper motor extend along -Z
# ==============================================================================
def _gearbox_motor_unit(
    gb_flange, gb_pilot_d, gb_len, mot_flange, mot_len, shaft_d, shaft_l, label
):
    # Gearbox front square flange (Z = -12 .. 0) + cylindrical gear barrel
    flange_t = 12.0 if gb_flange >= 80 else 10.0
    with bd.BuildSketch() as sk_f:
        bd.RectangleRounded(gb_flange, gb_flange, 6.0)
    flange = bd.Pos(0, 0, -flange_t) * bd.extrude(sk_f.face(), flange_t, dir=(0, 0, 1))
    barrel = bd.Pos(0, 0, -gb_len) * bd.Cylinder(
        gb_flange * 0.48,
        gb_len - flange_t,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    pilot = bd.Cylinder(
        gb_pilot_d / 2.0 - 0.3,
        4.5,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    gearbox = _mat(flange + barrel + pilot, metals.aluminum(), COLOR_GEARBOX_SLV, f"{label}_gearbox")

    # Stepper motor body (Z = -(gb_len + mot_len) .. -gb_len)
    with bd.BuildSketch() as sk_m:
        bd.RectangleRounded(mot_flange, mot_flange, 5.0)
    motor_body = bd.Pos(0, 0, -(gb_len + mot_len)) * bd.extrude(
        sk_m.face(), mot_len, dir=(0, 0, 1)
    )
    # Rear encoder cap
    cap = bd.Pos(0, 0, -(gb_len + mot_len + 12.0)) * bd.Cylinder(
        mot_flange * 0.32,
        12.0,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    motor = _mat(motor_body + cap, metals.mild_steel(), COLOR_MOTOR_BLK, f"{label}_motor")

    # Output shaft (+Z)
    shaft = bd.Pos(0, 0, 4.5) * bd.Cylinder(
        shaft_d / 2.0,
        shaft_l,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    shaft = _mat(shaft, metals.alloy_steel(), COLOR_SHAFT_CHROME, f"{label}_shaft")

    return bd.Compound(children=[gearbox, motor, shaft], label=label)


@model
def drive_nema34_plf090():
    """NEMA 34 stepper + PLF090 planetary gearbox (J1, J2, J3 drives)."""
    return _gearbox_motor_unit(
        PLF090_FLANGE,
        PLF090_PILOT_D,
        PLF090_BOX_LEN,
        NEMA34_FLANGE,
        NEMA34_LEN,
        PLF090_SHAFT_D,
        PLF090_SHAFT_L,
        "drive_nema34_plf090",
    )


@model
def drive_nema23_plf060():
    """NEMA 23 stepper + PLF060 planetary gearbox (J4, J5, J6 drives)."""
    return _gearbox_motor_unit(
        PLF060_FLANGE,
        PLF060_PILOT_D,
        PLF060_BOX_LEN,
        NEMA23_FLANGE,
        NEMA23_LEN,
        PLF060_SHAFT_D,
        PLF060_SHAFT_L,
        "drive_nema23_plf060",
    )


# ==============================================================================
# HTD Pulley & Timing Belt Builders (plain helpers for exact belt runs)
# ==============================================================================
def make_htd_pulley(pitch_d, belt_w, bore_d, label):
    """Flanged HTD timing pulley centered on Z=0 (extends -w/2 to +w/2)."""
    flange_t = 2.5
    total_w = belt_w + 2.0 * flange_t
    r_pitch = pitch_d / 2.0 - 0.6
    r_flange = pitch_d / 2.0 + 3.5
    body = bd.Cylinder(r_pitch, belt_w)
    f1 = bd.Pos(0, 0, belt_w / 2.0 + flange_t / 2.0) * bd.Cylinder(r_flange, flange_t)
    f2 = bd.Pos(0, 0, -(belt_w / 2.0 + flange_t / 2.0)) * bd.Cylinder(r_flange, flange_t)
    pulley = (body + f1 + f2) - bd.Cylinder(bore_d / 2.0 + 0.15, total_w + 2.0)
    return _mat(pulley, metals.aluminum(), COLOR_PULLEY_ALU, label)


def make_timing_belt(p1, r1, p2, r2, width, thickness, label):
    """Build a closed-loop HTD timing belt wrapping two pulleys in the XY plane.

    Pulley centers ``p1=(x1,y1)`` and ``p2=(x2,y2)``, pitch radii ``r1, r2``;
    belt is centered on Z=0 with thickness ``thickness`` outside the pulley rim.
    """
    x1, y1 = p1
    x2, y2 = p2
    dx, dy = x2 - x1, y2 - y1
    cd = math.hypot(dx, dy)
    base_ang = math.atan2(dy, dx)

    def _hull_face(rad1, rad2):
        # Tangent angle offset from center-to-center line
        cos_a = max(-0.99, min(0.99, (rad1 - rad2) / cd))
        alpha = math.acos(cos_a)
        a1_hi = base_ang + alpha
        a1_lo = base_ang - alpha
        t1_hi = (x1 + rad1 * math.cos(a1_hi), y1 + rad1 * math.sin(a1_hi))
        t2_hi = (x2 + rad2 * math.cos(a1_hi), y2 + rad2 * math.sin(a1_hi))
        t2_lo = (x2 + rad2 * math.cos(a1_lo), y2 + rad2 * math.sin(a1_lo))
        t1_lo = (x1 + rad1 * math.cos(a1_lo), y1 + rad1 * math.sin(a1_lo))
        # Midpoints on outer arcs
        m1 = (x1 - rad1 * math.cos(base_ang), y1 - rad1 * math.sin(base_ang))
        m2 = (x2 + rad2 * math.cos(base_ang), y2 + rad2 * math.sin(base_ang))
        with bd.BuildSketch() as sk:
            with bd.BuildLine():
                bd.Line(t1_hi, t2_hi)
                bd.ThreePointArc(t2_hi, m2, t2_lo)
                bd.Line(t2_lo, t1_lo)
                bd.ThreePointArc(t1_lo, m1, t1_hi)
            bd.make_face()
        return sk.face()

    outer_f = _hull_face(r1 + thickness, r2 + thickness)
    inner_f = _hull_face(r1 + 0.2, r2 + 0.2)
    belt_face = outer_f - inner_f
    belt = bd.Pos(0, 0, -width / 2.0) * bd.extrude(belt_face, width, dir=(0, 0, 1))
    return _mat(belt, plastics.rubber(), COLOR_BELT_RUBBER, label)


def make_shaft(diameter, length, label):
    """Hardened ground steel shaft along Z from -length/2 to +length/2."""
    s = bd.Cylinder(diameter / 2.0, length)
    return _mat(s, metals.alloy_steel(), COLOR_SHAFT_CHROME, label)


def make_shaft_collar(inner_d, outer_d, width, label):
    """Clamped shaft hub / thrust collar centered on Z=0."""
    c = bd.Cylinder(outer_d / 2.0, width) - bd.Cylinder(inner_d / 2.0 + 0.15, width + 2.0)
    return _mat(c, metals.mild_steel(), COLOR_CAST_IRON, label)


# ==============================================================================
# COTS CNC Machine Plasma Torch (PrimeWeld Cut 60 / Hypertherm style)
# Rear cable gland at X=0, torch extends along +X to nozzle tip at X=TORCH_LEN.
# ==============================================================================
@model
def cnc_plasma_torch():
    """CNC machine plasma torch (35 mm barrel, rack sleeve, copper nozzle/shield)."""
    r_barrel = TORCH_BARREL_D / 2.0
    # Main insulated machine barrel (X = 0 .. 162 mm)
    barrel = bd.Rot(0, 90, 0) * bd.Cylinder(
        r_barrel,
        162.0,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    # Rear strain-relief boot (X = -32 .. 0 mm)
    boot = bd.Pos(-32.0, 0, 0) * bd.Rot(0, 90, 0) * bd.Cone(
        11.0,
        15.0,
        32.0,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    body = _mat(barrel + boot, plastics.abs_(), COLOR_TORCH_BODY, "torch_barrel")

    # Retaining cap ring (X = 162 .. 182 mm)
    retainer = bd.Pos(162.0, 0, 0) * bd.Rot(0, 90, 0) * bd.Cone(
        r_barrel,
        14.5,
        20.0,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    retainer = _mat(retainer, metals.brass(), "#4c535c", "torch_retaining_cap")

    # Copper shield & tapered plasma nozzle tip (X = 182 .. TORCH_LEN=215 mm)
    nozzle = bd.Pos(182.0, 0, 0) * bd.Rot(0, 90, 0) * bd.Cone(
        13.0,
        4.2,
        TORCH_LEN - 182.0,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    nozzle = _mat(nozzle, metals.copper(), COLOR_COPPER, "torch_copper_nozzle")

    return bd.Compound(children=[body, retainer, nozzle], label="cnc_plasma_torch")


if __name__ == "__main__":
    j1_slew_ring()
    j1_spur_pinion()
    j4_slew_ring()
    bearing_ucf208()
    bearing_ucf206()
    bearing_ucfl204()
    drive_nema34_plf090()
    drive_nema23_plf060()
    cnc_plasma_torch()
