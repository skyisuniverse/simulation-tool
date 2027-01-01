"""Primary Laser-Hybrid & Tandem Wire-Feed Circumferential/Longitudinal Welding Head.

Mounts on the +X Gantry Column vertical linear rails via weld_z_carriage, and
plunges/retracts radially along +X via weld_head_unit to track the 9m Starship
outer hull at X = +4500 mm (as-built engaged on Z = Z_SEAM = 2649 mm).
"""

import math

import build123d as bd
from cad import model

from lib import spec


@model
def weld_z_carriage():
    """Vertical Z-axis saddle carriage riding on +X column rails, with horizontal X-slide bed."""
    parts = []
    zc = spec.Z_SEAM

    # Heavy CNC-machined steel saddle backplate (X = 5222..5338, Y = -490..+490, Z = zc +/- 520)
    backplate = bd.Pos(5280.0, 0.0, zc) * bd.Box(
        116.0, 980.0, 1040.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.CENTER)
    )
    parts.append(spec.apply_look(backplate, spec.mat_carriage_light(), label="weld_z_backplate"))

    # 4 Yellow Linear Bearing Guide Runner Blocks straddling column rails (Y = +/-360)
    # Column rails sit at X = 5341..5399; runner shoulders sit cleanly at X = 5339..5385 flanking +/-Y of rail (Y=+/-360, rail width 68 -> Y in [326..394])
    runners = []
    for ytag, ry in (("front", -360.0), ("back", 360.0)):
        for ztag, dz in (("top", 380.0), ("bot", -380.0)):
            # Left/right wrap flanges around the 68 mm rail without touching it (gap 2 mm)
            for stag, sy in (("lo", -52.0), ("hi", 52.0)):
                blk = bd.Pos(5365.0, ry + sy, zc + dz) * bd.Box(
                    52.0, 32.0, 190.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.CENTER)
                )
                runners.append(
                    spec.apply_look(blk, spec.mat_safety_yellow(), label=f"z_runner_{ytag}_{ztag}_{stag}")
                )
    parts.append(bd.Compound(children=runners, label="weld_z_runners"))

    # Upper & Lower Cantilever Horizontal X-Slide Shelf Plates (X = 4780..5220, Z = zc +/- 265)
    # Leaves central slot Z = zc - 220..+220 wide open for moving weld_head_unit!
    for tag, dz in (("top", 265.0), ("bot", -265.0)):
        shelf = bd.Pos(5000.0, 0.0, zc + dz) * bd.Box(
            440.0, 880.0, 56.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.CENTER)
        )
        parts.append(spec.apply_look(shelf, spec.mat_frame_dark(), label=f"x_slide_shelf_{tag}"))

    # Twin Outer Side Cheek Stiffener Webs tying shelves to backplate (Y = +/-415, outside moving head Y=+/-340)
    for tag, dy in (("front", -415.0), ("back", 415.0)):
        cheek = bd.Pos(5000.0, dy, zc) * bd.Box(
            436.0, 44.0, 470.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.CENTER)
        )
        parts.append(spec.apply_look(cheek, spec.mat_frame_mid(), label=f"x_slide_cheek_{tag}"))

    # 4 Precision Hard-Chrome Horizontal Radial Guide Rails mounted on inner faces of shelves
    # Placed at Y = +/-260, Z = zc +/- 225 (rails occupy Z = zc +/- [212..236]; moving carriage stays inside +/-205)
    rails = []
    for ytag, ry in (("front", -260.0), ("back", 260.0)):
        for ztag, dz in (("top", 224.0), ("bot", -224.0)):
            rail = bd.Pos(5000.0, ry, zc + dz) * bd.Box(
                432.0, 38.0, 24.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.CENTER)
            )
            rails.append(spec.apply_look(rail, spec.mat_chrome_rod(), label=f"x_rail_{ytag}_{ztag}"))
    parts.append(bd.Compound(children=rails, label="weld_x_guide_rails"))

    # Radial X-Feed Servo Drive Motor & Ball-Screw Housing mounted atop upper shelf (Z = zc + 296..432)
    x_motor = (
        bd.Pos(5060.0, 220.0, zc + 365.0)
        * bd.Rot(0, 90, 0)
        * bd.Cylinder(68.0, 280.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.CENTER))
    )
    parts.append(spec.apply_look(x_motor, spec.mat_servo_teal(), label="weld_x_servo"))

    # Wire-Feed Spool Buffer / Local Control Junction Box atop upper shelf (Y = -220)
    jbox = bd.Pos(5040.0, -220.0, zc + 375.0) * bd.Box(
        280.0, 260.0, 160.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.CENTER)
    )
    parts.append(spec.apply_look(jbox, spec.mat_frame_mid(), label="weld_local_plc_box"))

    return bd.Compound(children=parts, label="weld_z_carriage")


@model
def weld_head_unit():
    """Articulated 15 kW Fiber-Laser + Tandem Cold-Wire Hybrid Welding Head (engaged at X = 4501 mm).

    Envelope at weld_x = 0: X in [4501, 4840], Y in [-350, +370], Z in [Z_SEAM - 208, Z_SEAM + 208].
    Retracts outward +X by up to 360 mm (rear reaches X = 5200, clearing backplate at X = 5222 by 22 mm!).
    """
    parts = []
    zc = spec.Z_SEAM

    # 1. CNC Machined Head Mounting Chassis Block (X = 4725..4840, Y = -335..+335, Z = zc +/- 195)
    chassis = bd.Pos(4782.5, 0.0, zc) * bd.Box(
        115.0, 670.0, 390.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.CENTER)
    )
    parts.append(spec.apply_look(chassis, spec.mat_carriage_light(), label="weld_head_chassis"))

    # 4 Horizontal Linear Slide Runner Saddles atop/below chassis (Z = zc +/- 203, Y = +/-260)
    # Fits cleanly against Z-carriage X-rails (Z = zc +/- 212) with 1 mm clearance!
    for ytag, ry in (("front", -260.0), ("back", 260.0)):
        for ztag, dz in (("top", 203.0), ("bot", -203.0)):
            shoe = bd.Pos(4782.5, ry, zc + dz) * bd.Box(
                115.0, 68.0, 14.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.CENTER)
            )
            parts.append(spec.apply_look(shoe, spec.mat_safety_yellow(), label=f"x_shoe_{ytag}_{ztag}"))

    # 2. 15 kW Fiber-Laser Processing Optics Head (centered on Y = 0, Z = zc)
    # Optics collimation/focusing barrel (X = 4585..4724)
    optics_body = (
        bd.Pos(4654.5, 0.0, zc)
        * bd.Rot(0, 90, 0)
        * bd.Cylinder(54.0, 138.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.CENTER))
    )
    parts.append(spec.apply_look(optics_body, spec.mat_servo_teal(), label="laser_optics_barrel"))

    # Top QBH armored fiber-optic receiver neck + orange laser-active ring (X = 4660, Z = zc + 55..185)
    qbh_neck = bd.Pos(4660.0, 0.0, zc + 55.0) * bd.Cylinder(
        26.0, 110.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    parts.append(spec.apply_look(qbh_neck, spec.mat_anodized_black(), label="qbh_fiber_receiver"))

    qbh_ring = bd.Pos(4660.0, 0.0, zc + 166.0) * bd.Cylinder(
        30.0, 24.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    parts.append(spec.apply_look(qbh_ring, spec.mat_laser_orange(), label="qbh_warning_collar"))

    # Coaxial Copper Focusing Nozzle Cone pointing straight at Starship seam (X = 4518..4584, 18 mm standoff!)
    nozzle = (
        bd.Pos(4584.0, 0.0, zc)
        * bd.Rot(0, -90, 0)
        * bd.Cone(42.0, 14.0, 66.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    )
    parts.append(spec.apply_look(nozzle, spec.mat_copper(), label="laser_copper_nozzle"))

    # Protective Cover-Glass Cassette & Cross-Jet Air Knife Manifold on optics side (clears R=54 barrel)
    air_knife = bd.Pos(4605.0, -76.0, zc) * bd.Box(
        68.0, 32.0, 74.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.CENTER)
    )
    parts.append(spec.apply_look(air_knife, spec.mat_brass(), label="cross_jet_manifold"))

    # 3. Tandem Hybrid Arc/Wire Welding Torch + Dual-Roll Servo Wire Feeder (+Y trailing laser pool)
    # Servo wire drive unit mounted on front of chassis at Y = +215, Z = zc + 80 (X = 4610..4720)
    wire_drive = bd.Pos(4665.0, 215.0, zc + 80.0) * bd.Box(
        110.0, 130.0, 115.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.CENTER)
    )
    parts.append(spec.apply_look(wire_drive, spec.mat_frame_dark(), label="wire_feeder_drive"))

    # Visible brass dual drive rollers mounted in front of wire drive (X = 4586..4608)
    wire_roller = (
        bd.Pos(4597.0, 215.0, zc + 80.0)
        * bd.Rot(0, 90, 0)
        * bd.Cylinder(24.0, 22.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.CENTER))
    )
    parts.append(spec.apply_look(wire_roller, spec.mat_brass(), label="wire_drive_roller"))

    # Angled Hybrid GTAW/GMAW Torch Barrel mounted on chassis bracket aimed cleanly at weld pool
    # Torch center (4602, 114), length 128 along (cos28, sin28) -> rear end at (4658.5, 144.0)
    torch_mount = bd.Pos(4700.0, 156.0, zc - 20.0) * bd.Box(
        46.0, 62.0, 56.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.CENTER)
    )
    parts.append(spec.apply_look(torch_mount, spec.mat_frame_mid(), label="hybrid_torch_bracket"))

    torch_body = (
        bd.Pos(4602.0, 114.0, zc - 20.0)
        * bd.Rot(0, 0, 28)
        * bd.Rot(0, 90, 0)
        * bd.Cylinder(20.0, 128.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.CENTER))
    )
    parts.append(spec.apply_look(torch_body, spec.mat_anodized_black(), label="hybrid_arc_torch"))

    # Coaxial copper gas cup sitting right on the tip of hybrid_arc_torch (along -cos28, -sin28 by 82 mm)
    torch_cup = (
        bd.Pos(4529.6, 75.5, zc - 20.0)
        * bd.Rot(0, 0, 28)
        * bd.Rot(0, -90, 0)
        * bd.Cone(19.0, 9.0, 34.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.CENTER))
    )
    parts.append(spec.apply_look(torch_cup, spec.mat_copper(), label="hybrid_gas_cup"))

    # 4. Leading Laser-Line Optical Seam Tracker Pod (ahead of weld zone at Y = -215, Z = zc)
    tracker = bd.Pos(4645.0, -215.0, zc) * bd.Box(
        152.0, 96.0, 104.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.CENTER)
    )
    parts.append(spec.apply_look(tracker, spec.mat_anodized_black(), label="optical_seam_tracker"))

    tracker_lens = bd.Pos(4566.0, -215.0, zc) * bd.Box(
        6.0, 62.0, 56.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.CENTER)
    )
    parts.append(spec.apply_look(tracker_lens, spec.mat_servo_teal(), label="seam_tracker_window"))

    # 5. Trailing Curved Argon Shielding Gas Shoe (Y = +190..+350, hugging R = 4500 mm hull)
    argon_shoe = (
        bd.Pos(4528.0, 265.0, zc - 65.0)
        * bd.Rot(0, 0, 3.5)
        * bd.Box(34.0, 165.0, 68.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.CENTER))
    )
    parts.append(spec.apply_look(argon_shoe, spec.mat_copper(), label="trailing_argon_shoe"))

    argon_arm = bd.Pos(4635.0, 265.0, zc - 65.0) * bd.Box(
        176.0, 34.0, 34.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.CENTER)
    )
    parts.append(spec.apply_look(argon_arm, spec.mat_frame_mid(), label="argon_shoe_bracket"))

    # 6. Upper & Lower Spring-Loaded External Seam-Stabilizing Pressure Rollers (Z = zc +/- 142)
    # Roller wheels (R = 48 mm, H = 44 mm) centered at X = 4549.5 mm -> inner tangent at X = 4501.5 mm!
    for tag, dz in (("upper", 142.0), ("lower", -142.0)):
        wheel = bd.Pos(4549.5, -105.0, zc + dz) * bd.Cylinder(
            48.0, 44.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.CENTER)
        )
        parts.append(spec.apply_look(wheel, spec.mat_bronze(), label=f"pressure_roller_{tag}"))

        # Rear clevis block bolted to chassis (X = 4602..4724)
        fork = bd.Pos(4663.0, -105.0, zc + dz) * bd.Box(
            122.0, 56.0, 68.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.CENTER)
        )
        parts.append(spec.apply_look(fork, spec.mat_frame_mid(), label=f"roller_fork_{tag}"))

        # Upper & lower clevis yoke tongues extending over wheel axle (X = 4532..4601, Z = dz +/- 29)
        for ctag, cdz in (("u", 29.0), ("l", -29.0)):
            tongue = bd.Pos(4566.5, -105.0, zc + dz + cdz) * bd.Box(
                69.0, 46.0, 11.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.CENTER)
            )
            parts.append(spec.apply_look(tongue, spec.mat_frame_dark(), label=f"roller_yoke_{tag}_{ctag}"))

    # 7. Warning-Orange Laser-Safety Shroud Wing Plates bolted straight to chassis & Fume Hood
    for tag, dz in (("top", 104.0), ("bot", -104.0)):
        baffle = bd.Pos(4620.0, 15.0, zc + dz) * bd.Box(
            208.0, 175.0, 10.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.CENTER)
        )
        if tag == "top":
            # Clearance bore for vertical QBH fiber-optic receiver tower (X=4660, Y=0, R=26)
            qbh_cut = bd.Pos(4660.0, 0.0, zc + dz) * bd.Cylinder(
                30.0, 20.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.CENTER)
            )
            baffle = baffle - qbh_cut
        parts.append(spec.apply_look(baffle, spec.mat_laser_orange(), label=f"laser_shroud_{tag}"))

    fume_hood = bd.Pos(4648.0, 102.0, zc + 150.0) * bd.Box(
        152.0, 96.0, 72.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.CENTER)
    )
    parts.append(spec.apply_look(fume_hood, spec.mat_machined_steel(), color="#8A949E", label="local_fume_hood"))

    return bd.Compound(children=parts, label="weld_head_unit")


@model
def weld_station_preview():
    """Standalone preview of the +X Welding Carriage & Laser-Hybrid Head."""
    car = weld_z_carriage().shape
    head = weld_head_unit().shape
    return bd.Compound(children=[car, head], label="weld_station_preview")


if __name__ == "__main__":
    weld_z_carriage()
    weld_head_unit()
    weld_station_preview()
