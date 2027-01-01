"""Opposing Hydraulic Weld Planishing Roller & PAUT/Laser NDT Inspection Station.

Mounts on the -X Gantry Column vertical linear rails via planish_z_carriage, and
presses/retracts radially along -X via planish_head_unit to roll-flatten the
circumferential weld bead flush against the internal mandrel at X = -4500 mm
and inspect 100% of the seam via phased-array ultrasonics and laser profilometry.
"""

import build123d as bd
from cad import model

from lib import spec


@model
def planish_z_carriage():
    """Vertical Z-axis carriage riding on -X column rails, with radial hydraulic press slide bed."""
    parts = []
    zc = spec.Z_SEAM

    # Heavy CNC-machined steel saddle backplate (X = -5338..-5222)
    backplate = bd.Pos(-5280.0, 0.0, zc) * bd.Box(
        116.0, 980.0, 1040.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.CENTER)
    )
    parts.append(spec.apply_look(backplate, spec.mat_carriage_light(), label="planish_z_backplate"))

    # 4 Yellow Linear Guide Runner Blocks flanking -X column rails (X = -5399..-5341, Y = +/-360)
    runners = []
    for ytag, ry in (("front", -360.0), ("back", 360.0)):
        for ztag, dz in (("top", 380.0), ("bot", -380.0)):
            for stag, sy in (("lo", -52.0), ("hi", 52.0)):
                blk = bd.Pos(-5365.0, ry + sy, zc + dz) * bd.Box(
                    52.0, 32.0, 190.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.CENTER)
                )
                runners.append(
                    spec.apply_look(blk, spec.mat_safety_yellow(), label=f"p_runner_{ytag}_{ztag}_{stag}")
                )
    parts.append(bd.Compound(children=runners, label="planish_z_runners"))

    # Upper & Lower Cantilever Horizontal X-Slide Shelf Plates (X = -5220..-4780, Z = zc +/- 265)
    for tag, dz in (("top", 265.0), ("bot", -265.0)):
        shelf = bd.Pos(-5000.0, 0.0, zc + dz) * bd.Box(
            440.0, 880.0, 56.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.CENTER)
        )
        parts.append(spec.apply_look(shelf, spec.mat_frame_dark(), label=f"px_slide_shelf_{tag}"))

    # Twin Side Cheek Webs (Y = +/-415)
    for tag, dy in (("front", -415.0), ("back", 415.0)):
        cheek = bd.Pos(-5000.0, dy, zc) * bd.Box(
            436.0, 44.0, 470.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.CENTER)
        )
        parts.append(spec.apply_look(cheek, spec.mat_frame_mid(), label=f"px_slide_cheek_{tag}"))

    # 4 Hard-Chrome Horizontal Radial Guide Rails (Z = zc +/- 224, Y = +/-260)
    rails = []
    for ytag, ry in (("front", -260.0), ("back", 260.0)):
        for ztag, dz in (("top", 224.0), ("bot", -224.0)):
            rail = bd.Pos(-5000.0, ry, zc + dz) * bd.Box(
                432.0, 38.0, 24.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.CENTER)
            )
            rails.append(spec.apply_look(rail, spec.mat_chrome_rod(), label=f"px_rail_{ytag}_{ztag}"))
    parts.append(bd.Compound(children=rails, label="planish_x_guide_rails"))

    # Hydraulic Power Pack / Press Servo Pump Unit atop upper shelf
    hyd_pack = bd.Pos(-5030.0, 0.0, zc + 385.0) * bd.Box(
        300.0, 560.0, 180.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.CENTER)
    )
    parts.append(spec.apply_look(hyd_pack, spec.mat_servo_teal(), label="planish_hyd_pack"))

    return bd.Compound(children=parts, label="planish_z_carriage")


@model
def planish_head_unit():
    """Heavy 120 kN Hydraulic Planishing Roller Head + PAUT/Laser NDT Inspection Pod.

    Envelope at planish_x = 0: X in [-4840, -4501], Y in [-340, +340], Z in [Z_SEAM - 208, Z_SEAM + 208].
    Retracts outward -X by up to 360 mm (rear reaches X = -5200, clearing backplate at X = -5222 by 22 mm!).
    """
    parts = []
    zc = spec.Z_SEAM

    # 1. Heavy Forged Steel Press Platen Chassis (X = -4840..-4725, Y = -335..+335, Z = zc +/- 195)
    chassis = bd.Pos(-4782.5, 0.0, zc) * bd.Box(
        115.0, 670.0, 390.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.CENTER)
    )
    parts.append(spec.apply_look(chassis, spec.mat_carriage_light(), label="planish_chassis"))

    # 4 Horizontal Linear Slide Runner Saddles (Z = zc +/- 203, Y = +/-260)
    for ytag, ry in (("front", -260.0), ("back", 260.0)):
        for ztag, dz in (("top", 203.0), ("bot", -203.0)):
            shoe = bd.Pos(-4782.5, ry, zc + dz) * bd.Box(
                115.0, 68.0, 14.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.CENTER)
            )
            parts.append(spec.apply_look(shoe, spec.mat_safety_yellow(), label=f"px_shoe_{ytag}_{ztag}"))

    # 2. Twin High-Force Hydraulic Press Cylinders flanking roller wheel (Y = +/-158, R = 46 -> clears R=105 wheel)
    for tag, dy in (("front", -158.0), ("back", 158.0)):
        cyl = (
            bd.Pos(-4670.0, dy, zc)
            * bd.Rot(0, 90, 0)
            * bd.Cylinder(46.0, 106.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.CENTER))
        )
        parts.append(spec.apply_look(cyl, spec.mat_servo_teal(), label=f"press_cyl_{tag}"))

    # 3. Heavy Forged Roller Yoke Clevis (upper & lower cheek arms holding the planishing wheel)
    for tag, dz in (("upper", 76.0), ("lower", -76.0)):
        yoke_arm = bd.Pos(-4655.0, 0.0, zc + dz) * bd.Box(
            135.0, 165.0, 56.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.CENTER)
        )
        parts.append(spec.apply_look(yoke_arm, spec.mat_frame_dark(), label=f"roller_yoke_{tag}"))

    # 4. Hardened Tool-Steel Crown-Profiled Planishing Roller Wheel (R = 105 mm, H = 84 mm)
    # Centered at X = -4607.5 -> inner tangent at X = -4502.5 (1.0 mm clear of 1.5 mm raised weld bead!)
    roller = bd.Pos(-4607.5, 0.0, zc) * bd.Cylinder(
        105.0, 84.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.CENTER)
    )
    parts.append(spec.apply_look(roller, spec.mat_chrome_rod(), label="planishing_roller_wheel"))

    # Heavy vertical bronze-bushed spindle axle pin through yoke & roller (recessed inside yoke)
    axle_top = bd.Pos(-4607.5, 0.0, zc + 112.0) * bd.Cylinder(
        34.0, 15.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.CENTER)
    )
    axle_bot = bd.Pos(-4607.5, 0.0, zc - 112.0) * bd.Cylinder(
        34.0, 15.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.CENTER)
    )
    parts.append(spec.apply_look(axle_top, spec.mat_bronze(), label="roller_axle_cap_top"))
    parts.append(spec.apply_look(axle_bot, spec.mat_bronze(), label="roller_axle_cap_bot"))

    # Safety-yellow pinch-guard hood bolted straight back to press platen chassis
    for tag, dz in (("top", 136.0), ("bot", -136.0)):
        guard = bd.Pos(-4624.0, 0.0, zc + dz) * bd.Box(
            198.0, 210.0, 18.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.CENTER)
        )
        parts.append(spec.apply_look(guard, spec.mat_safety_yellow(), label=f"pinch_guard_{tag}"))

    # 5. PAUT (Phased-Array Ultrasonic) + 3D Laser Profilometer NDT Inspection Pod (Y = +265, clears cyl at +204)
    ndt_arm = bd.Pos(-4649.0, 265.0, zc) * bd.Box(
        148.0, 96.0, 145.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.CENTER)
    )
    parts.append(spec.apply_look(ndt_arm, spec.mat_anodized_black(), label="ndt_inspection_pod"))

    # Ultrasonic wheel probe & forked mounting bracket + laser window facing Starship hull
    paut_wheel = bd.Pos(-4536.0, 265.0, zc - 28.0) * bd.Cylinder(
        34.0, 44.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.CENTER)
    )
    parts.append(spec.apply_look(paut_wheel, spec.mat_servo_teal(), label="paut_ultrasonic_probe"))

    for ctag, cdz in (("u", -2.0), ("l", -54.0)):
        p_yoke = bd.Pos(-4555.0, 265.0, zc + cdz) * bd.Box(
            38.0, 36.0, 7.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.CENTER)
        )
        parts.append(spec.apply_look(p_yoke, spec.mat_frame_mid(), label=f"paut_yoke_{ctag}"))

    laser_win = bd.Pos(-4570.0, 265.0, zc + 38.0) * bd.Box(
        6.0, 58.0, 36.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.CENTER)
    )
    parts.append(spec.apply_look(laser_win, spec.mat_laser_orange(), label="ndt_laser_profilometer"))

    # 6. Pre-Planish Induction/IR Thermal Monitor Pod (Y = -265, clears press_cyl_front at -204)
    ir_pod = bd.Pos(-4649.0, -265.0, zc) * bd.Box(
        140.0, 88.0, 96.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.CENTER)
    )
    parts.append(spec.apply_look(ir_pod, spec.mat_frame_mid(), label="ir_thermal_sensor"))

    return bd.Compound(children=parts, label="planish_head_unit")


@model
def planish_station_preview():
    """Standalone preview of the -X Planishing & NDT Station."""
    car = planish_z_carriage().shape
    head = planish_head_unit().shape
    return bd.Compound(children=[car, head], label="planish_station_preview")


if __name__ == "__main__":
    planish_z_carriage()
    planish_head_unit()
    planish_station_preview()
