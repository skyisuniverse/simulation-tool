"""Heavy steel annular bedframe, crossed-roller slew bearing, twin servo-pinion
drives, and rotating 9m index turntable platen with 12 radial base clamping dogs.
"""

import math

import build123d as bd
from cad import model

from lib import spec


def _annulus(r_out: float, r_in: float, height: float, z_bot: float):
    outer = bd.Cylinder(r_out, height, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    inner = bd.Cylinder(r_in, height, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    return bd.Pos(0, 0, z_bot) * (outer - inner)


def _slew_drive_unit(angle_deg: float, idx: int):
    """Heavy planetary servo-pinion drive module meshing with the slew ring bull gear."""
    rad = math.radians(angle_deg)
    # Bull gear outer radius is SLEW_R_OUT + 15 = 4665 mm (Z = 490..559.5).
    # Pinion center sits at R = 4825 mm, radius 159 mm -> pitch at R = 4666 mm (1 mm clearance).
    # Bedframe top flange ends at R = 4680 mm, leaving an open mounting shelf on bed_bottom_flange!
    r_pin = 4825.0
    px = r_pin * math.cos(rad)
    py = r_pin * math.sin(rad)

    parts = []
    # Vertical mounting pedestal bracket bolted to bed_bottom_flange top (Z = 45.5..180.0)
    bracket = (
        bd.Pos(4845.0 * math.cos(rad), 4845.0 * math.sin(rad), 45.5)
        * bd.Rot(0, 0, angle_deg)
        * bd.Box(310.0, 340.0, 134.5, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    )
    parts.append(spec.apply_look(bracket, spec.mat_frame_mid(), label=f"drive_bracket_{idx}"))

    # Planetary gearbox housing bolted atop pedestal (Z = 180.5..424.0, R = 4695..4955)
    gearbox = bd.Pos(px, py, 180.5) * bd.Cylinder(
        130.0, 243.5, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    parts.append(spec.apply_look(gearbox, spec.mat_frame_dark(), label=f"gearbox_{idx}"))

    # Pinion gear wheel atop gearbox meshing with slew bull gear (Z = 424.5..552.0, below platen Z=560)
    pinion = bd.Pos(px, py, 424.5) * bd.Cylinder(
        159.0, 127.5, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    parts.append(spec.apply_look(pinion, spec.mat_machined_steel(), color="#8C96A0", label=f"pinion_{idx}"))

    # High-torque AC Servo motor mounted radially outward from gearbox (R = 4960..5440, Z = 300)
    r_mot = 5200.0
    mx = r_mot * math.cos(rad)
    my = r_mot * math.sin(rad)
    motor_body = (
        bd.Pos(mx, my, 300.0)
        * bd.Rot(0, 0, angle_deg)
        * bd.Rot(0, 90, 0)
        * bd.Cylinder(115.0, 480.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.CENTER))
    )
    parts.append(spec.apply_look(motor_body, spec.mat_servo_teal(), label=f"servo_motor_{idx}"))

    # Junction box atop servo motor (Z = 416..516, clears platen)
    jbox = (
        bd.Pos((r_mot + 60.0) * math.cos(rad), (r_mot + 60.0) * math.sin(rad), 416.0)
        * bd.Rot(0, 0, angle_deg)
        * bd.Box(170.0, 140.0, 100.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    )
    parts.append(spec.apply_look(jbox, spec.mat_anodized_black(), label=f"motor_jbox_{idx}"))

    return bd.Compound(children=parts, label=f"slew_drive_{idx}")


@model
def turntable_base():
    """Fixed annular heavy steel bedframe, anchor pads, fixed slew race, and twin servo drives."""
    parts = []

    # Bottom heavy flange ring on floor (Z = 0..45, extends out to R = 5000 as drive shelf)
    bot_flange = _annulus(spec.BED_R_OUT, spec.BED_R_IN, 45.0, 0.0)
    parts.append(spec.apply_look(bot_flange, spec.mat_frame_dark(), label="bed_bottom_flange"))

    # Top machined mounting ring for slew bearing (Z = 375..420, R = 2520..4680 -> clears slew drives)
    top_flange = _annulus(4680.0, spec.BED_R_IN + 120.0, 45.0, 375.0)
    parts.append(spec.apply_look(top_flange, spec.mat_frame_dark(), label="bed_top_flange"))

    # Inner and outer cylindrical structural webs (Z = 45.5..374.5)
    outer_web = _annulus(4640.0, 4580.0, 329.0, 45.5)
    inner_web = _annulus(spec.BED_R_IN + 220.0, spec.BED_R_IN + 160.0, 329.0, 45.5)
    parts.append(spec.apply_look(outer_web, spec.mat_frame_mid(), label="bed_outer_web"))
    parts.append(spec.apply_look(inner_web, spec.mat_frame_mid(), label="bed_inner_web"))

    # 16 Radial structural gusset ribs + exterior anchor leveling pads
    rib_len = 4575.0 - (spec.BED_R_IN + 225.0)
    rib_rmid = (4575.0 + (spec.BED_R_IN + 225.0)) / 2.0
    ribs = []
    pads = []
    for i in range(16):
        ang = 360.0 * i / 16.0 + 11.25
        rad = math.radians(ang)
        rib = (
            bd.Pos(rib_rmid * math.cos(rad), rib_rmid * math.sin(rad), 45.5)
            * bd.Rot(0, 0, ang)
            * bd.Box(rib_len, 45.0, 329.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
        )
        ribs.append(spec.apply_look(rib, spec.mat_frame_mid(), label=f"bed_rib_{i}"))

        # Floor anchor leveling pad lug protruding around perimeter (R = 5002..5252, clear of flange)
        pad_r = spec.BED_R_OUT + 127.0
        pad = (
            bd.Pos(pad_r * math.cos(rad), pad_r * math.sin(rad), 0.0)
            * bd.Rot(0, 0, ang)
            * bd.Box(248.0, 260.0, 42.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
        )
        pads.append(spec.apply_look(pad, spec.mat_safety_yellow(), label=f"anchor_pad_{i}"))

    parts.append(bd.Compound(children=ribs, label="bed_radial_ribs"))
    parts.append(bd.Compound(children=pads, label="floor_anchor_pads"))

    # Fixed lower inner race of crossed-roller slew bearing (Z = 420.5..488)
    slew_lower = _annulus(spec.SLEW_R_OUT - 20.0, spec.SLEW_R_IN, 67.5, 420.5)
    parts.append(
        spec.apply_look(slew_lower, spec.mat_machined_steel(), color="#66707A", label="slew_fixed_race")
    )

    # Twin servo-pinion slew drives positioned at rear-right (60 deg) and rear-left (120 deg)
    # Completely clear of gantry columns (0 / 180 deg) and front loading bay (270 deg)!
    parts.append(_slew_drive_unit(60.0, 1))
    parts.append(_slew_drive_unit(120.0, 2))

    # Yellow safety toe-kick skirt around outer web perimeter (R = 4642..4672, clears drive bracket at 4690)
    skirt = _annulus(4672.0, 4642.0, 90.0, 46.0)
    parts.append(spec.apply_look(skirt, spec.mat_safety_yellow(), label="safety_toe_band"))

    return bd.Compound(children=parts, label="turntable_base")


def _clamping_dog(angle_deg: float, idx: int):
    """Precision radial base clamp locking the bottom edge of the lower Starship ring."""
    rad = math.radians(angle_deg)
    parts = []

    # Outer clamp slide housing bolted to platen top (R = 4560..4860, Z = 780.5..930)
    housing = (
        bd.Pos(4710.0 * math.cos(rad), 4710.0 * math.sin(rad), spec.PLATEN_Z_TOP + 0.5)
        * bd.Rot(0, 0, angle_deg)
        * bd.Box(300.0, 180.0, 150.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    )
    parts.append(spec.apply_look(housing, spec.mat_frame_dark(), label=f"clamp_body_{idx}"))

    # Hydraulic clamping jaw pressing against outer surface of ring (R = 4501.5..4559.5)
    outer_jaw = (
        bd.Pos(4530.5 * math.cos(rad), 4530.5 * math.sin(rad), spec.Z_RING_BOT + 15.0)
        * bd.Rot(0, 0, angle_deg)
        * bd.Box(58.0, 150.0, 165.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    )
    parts.append(spec.apply_look(outer_jaw, spec.mat_safety_yellow(), label=f"outer_jaw_{idx}"))

    # Inner centering stop finger inside ring wall (R = 4420..4494.5, Z = 821..975)
    inner_stop = (
        bd.Pos(4457.0 * math.cos(rad), 4457.0 * math.sin(rad), spec.Z_RING_BOT + 1.0)
        * bd.Rot(0, 0, angle_deg)
        * bd.Box(74.0, 130.0, 155.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    )
    parts.append(spec.apply_look(inner_stop, spec.mat_bronze(), label=f"inner_stop_{idx}"))

    # Inner backing gusset bolted to platen (R = 4260..4419, Z = 780.5..910)
    inner_base = (
        bd.Pos(4339.5 * math.cos(rad), 4339.5 * math.sin(rad), spec.PLATEN_Z_TOP + 0.5)
        * bd.Rot(0, 0, angle_deg)
        * bd.Box(159.0, 150.0, 130.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    )
    parts.append(spec.apply_look(inner_base, spec.mat_frame_mid(), label=f"inner_base_{idx}"))

    return bd.Compound(children=parts, label=f"ring_clamp_{idx}")


@model
def turntable_platen():
    """Rotating 9m annular index platen, upper slew bull gear, datum pads, and 12 ring clamps."""
    parts = []

    # Rotating upper race & external bull gear ring of slew bearing (Z = 490..559.5)
    slew_upper = _annulus(spec.SLEW_R_OUT + 15.0, spec.SLEW_R_IN + 20.0, 69.5, 490.0)
    parts.append(
        spec.apply_look(slew_upper, spec.mat_machined_steel(), color="#8C96A0", label="slew_bull_gear")
    )

    # Rotating platen bottom ring plate (Z = 560..595)
    platen_bot = _annulus(spec.PLATEN_R_OUT, spec.PLATEN_R_IN, 35.0, 560.0)
    parts.append(spec.apply_look(platen_bot, spec.mat_frame_mid(), label="platen_lower_ring"))

    # Rotating platen top precision machined deck (Z = 735..780)
    platen_top = _annulus(spec.PLATEN_R_OUT, spec.PLATEN_R_IN, 45.0, 735.0)
    parts.append(
        spec.apply_look(platen_top, spec.mat_machined_steel(), color="#9AA3AC", label="platen_deck")
    )

    # Platen structural ring webs (Z = 595.5..734.5)
    p_outer_web = _annulus(spec.PLATEN_R_OUT - 120.0, spec.PLATEN_R_OUT - 170.0, 139.0, 595.5)
    p_inner_web = _annulus(spec.PLATEN_R_IN + 170.0, spec.PLATEN_R_IN + 120.0, 139.0, 595.5)
    parts.append(spec.apply_look(p_outer_web, spec.mat_frame_dark(), label="platen_outer_web"))
    parts.append(spec.apply_look(p_inner_web, spec.mat_frame_dark(), label="platen_inner_web"))

    # 24 radial platen stiffening ribs + outer degree-scale index rim
    rib_len = (spec.PLATEN_R_OUT - 175.0) - (spec.PLATEN_R_IN + 175.0)
    rib_rmid = ((spec.PLATEN_R_OUT - 175.0) + (spec.PLATEN_R_IN + 175.0)) / 2.0
    p_ribs = []
    for i in range(24):
        ang = 360.0 * i / 24.0
        rad = math.radians(ang)
        rib = (
            bd.Pos(rib_rmid * math.cos(rad), rib_rmid * math.sin(rad), 595.5)
            * bd.Rot(0, 0, ang)
            * bd.Box(rib_len, 35.0, 139.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
        )
        p_ribs.append(spec.apply_look(rib, spec.mat_frame_mid(), label=f"platen_rib_{i}"))
    parts.append(bd.Compound(children=p_ribs, label="platen_ribs"))

    # Continuous bronze/copper ring datum seating rail (Z = 780.5..819.5) right under R=4500 mm
    datum_ring = _annulus(spec.RING_R_OUT + 55.0, spec.RING_R_IN - 55.0, spec.DATUM_PAD_H - 1.0, 780.5)
    parts.append(spec.apply_look(datum_ring, spec.mat_bronze(), label="ring_datum_rail"))

    # 12 Precision radial base clamping dogs spaced every 30 deg (offset by 15 deg so X=0/180
    # directly beneath the weld & planish heads stays completely clear!)
    clamps = []
    for i in range(spec.CLAMP_COUNT):
        ang = 360.0 * i / spec.CLAMP_COUNT + 15.0
        clamps.append(_clamping_dog(ang, i))
    parts.append(bd.Compound(children=clamps, label="base_ring_clamps"))

    return bd.Compound(children=parts, label="turntable_platen")


@model
def turntable_assembly():
    """Standalone preview of fixed bedframe + rotating 9m turntable platen."""
    base = turntable_base().shape
    platen = turntable_platen().shape
    return bd.Compound(children=[base, platen], label="turntable_assembly")


if __name__ == "__main__":
    starship_ring_stack_test = False
    turntable_base()
    turntable_platen()
    turntable_assembly()
