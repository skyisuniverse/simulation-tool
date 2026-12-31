"""Upper horizontal Starlink deployment chute, exit roller bridge, pusher carriage, and hold-down latches.

Components:
    - deployment_chute  : Twin longitudinal side guide beams (X=+/-1980), inner horizontal
                          ball screws & aft servo drive motors, cantilevered exit roller bridge
                          (strictly forward of stack & inboard of door arms), knee-braces.
    - pusher_carriage   : Transverse aerospace pusher truss riding along inner horizontal
                          ball screws from Y=-2704 to Y=+2096 (stroke 4800 mm).
    - retention_latch   : Single articulated hold-down clamp arm (instantiated 4x around chute).
"""

import build123d as bd
from cad import model

from lib.spec import (
    ACTIVE_SAT_Z_BOT,
    CHUTE_BEAM_W,
    CHUTE_BEAM_X,
    CHUTE_BEAM_Z_BOT,
    CHUTE_BEAM_Z_TOP,
    CHUTE_Y_AFT,
    CHUTE_Y_FORE,
    COL_X,
    COL_Y_AFT,
    COL_Y_FORE,
    LATCH_PIVOT_X,
    LATCH_PIVOT_Z,
    LATCH_Y_POSITIONS,
    PUSHER_DEPTH,
    PUSHER_FACE_Y0,
    PUSHER_SCREW_R,
    PUSHER_SCREW_X,
    PUSHER_SCREW_Z,
    ROLLER_ARM_X,
    ROLLER_ARM_Y_END,
    ROLLER_ARM_Y_START,
    ROLLER_TOP_Z,
    SAT_W,
    apply_material,
    mat_accent_orange,
    mat_aluminum_struct,
    mat_dark_anodized,
    mat_gold_mli,
    mat_steel_rail,
    mat_titanium_frame,
)


def _strut_between(p1, p2, radius):
    v1 = bd.Vector(*p1)
    v2 = bd.Vector(*p2)
    diff = v2 - v1
    length = diff.length
    mid = (v1 + v2) * 0.5
    z_dir = diff.normalized()
    ref = bd.Vector(1, 0, 0) if abs(z_dir.X) < 0.9 else bd.Vector(0, 1, 0)
    x_dir = ref.cross(z_dir).normalized()
    plane = bd.Plane(origin=mid, x_dir=x_dir, z_dir=z_dir)
    return bd.Location(plane) * bd.Cylinder(radius, length)


def build_deployment_chute(label="deployment_chute"):
    """Fixed upper horizontal deployment side rails, exit roller bridge, screws & aft drives."""
    beam_len = CHUTE_Y_FORE - CHUTE_Y_AFT       # 6820 mm (-3620..+3200)
    beam_y_mid = (CHUTE_Y_AFT + CHUTE_Y_FORE) / 2.0
    beam_h = CHUTE_BEAM_Z_TOP - CHUTE_BEAM_Z_BOT  # 320 mm (4740..5060)
    beam_z_mid = (CHUTE_BEAM_Z_BOT + CHUTE_BEAM_Z_TOP) / 2.0

    # 1. Port & Starboard main horizontal C-channel beams + aft/fore knee-braces + hinge clevises
    beam_parts = []
    for sx in (-1, 1):
        bx = sx * CHUTE_BEAM_X
        # Main longitudinal side beam (|x| = 1900..2060)
        main_beam = bd.Pos(bx, beam_y_mid, beam_z_mid) * bd.Box(CHUTE_BEAM_W, beam_len, beam_h)
        beam_parts.append(main_beam)

        # End bearing blocks supporting the horizontal pusher ball screw at Y=-3580 & Y=+3160
        # Centered at |x|=1868 (|x|=1828..1908 -> 28mm clear of satellite skids at |x|=1800!)
        for ey in (CHUTE_Y_AFT + 40.0, CHUTE_Y_FORE - 40.0):
            brg = bd.Pos(sx * 1868.0, ey, PUSHER_SCREW_Z) * bd.Box(80.0, 80.0, 180.0)
            beam_parts.append(brg)

        # Aft & Fore diagonal knee-braces tying cantilevered beam ends cleanly to outer column faces
        # Stop 4 mm shy of aft/fore column & cross-brace envelopes so zero volume overlap with rack tower
        aft_brace = _strut_between(
            (sx * COL_X, CHUTE_Y_AFT + 180.0, CHUTE_BEAM_Z_BOT),
            (sx * COL_X, COL_Y_AFT - 165.0, CHUTE_BEAM_Z_BOT - 820.0),
            34.0,
        )
        fore_brace = _strut_between(
            (sx * COL_X, CHUTE_Y_FORE - 140.0, CHUTE_BEAM_Z_BOT),
            (sx * COL_X, COL_Y_FORE + 165.0, CHUTE_BEAM_Z_BOT - 620.0),
            34.0,
        )
        beam_parts.extend([aft_brace, fore_brace])

        # Twin hinge clevis pedestals on top of side beam (Z = 5060..5144, centered on LATCH_PIVOT_Z=5106)
        for ly in LATCH_Y_POSITIONS:
            for dy in (-95.0, 95.0):
                ear = bd.Pos(sx * LATCH_PIVOT_X, ly + dy, CHUTE_BEAM_Z_TOP + 42.0) * bd.Box(
                    84.0, 34.0, 84.0
                )
                beam_parts.append(ear)

    # Bore clean hinge pin holes (R=25 for R=22 latch pins) through all clevis ears
    clevis_bores = []
    for sx in (-1, 1):
        for ly in LATCH_Y_POSITIONS:
            clevis_bores.append(
                bd.Pos(sx * LATCH_PIVOT_X, ly, LATCH_PIVOT_Z)
                * bd.Rot(90, 0, 0)
                * bd.Cylinder(25.0, 260.0)
            )

    # Transverse structural cross-beam strictly FORWARD of fore rack truss (Y > 2736) & BELOW chute
    # Ties directly up into chute side beams at X = +/-1980, Z = 4740
    exit_crossbar = bd.Pos(0, 2820.0, 4652.0) * bd.Box(4040.0, 140.0, 174.0)
    beam_parts.append(exit_crossbar)

    # Twin cantilevered exit roller support beams (X = +/-1540, Y = +2550..+3660, Z = 4630..4736)
    arm_len = ROLLER_ARM_Y_END - ROLLER_ARM_Y_START
    arm_y_mid = (ROLLER_ARM_Y_START + ROLLER_ARM_Y_END) / 2.0
    for sx in (-1, 1):
        r_arm = bd.Pos(sx * ROLLER_ARM_X, arm_y_mid, 4684.0) * bd.Box(240.0, arm_len, 108.0)
        beam_parts.append(r_arm)
        # Upper anti-tip guide bridge strictly ABOVE satellite corner stacking cones (Z_max=5036)
        # Placed at Z = 5062..5110 (26 mm clear headroom above cones & flush on top of chute beam 5060!)
        u_arm = bd.Pos(sx * ROLLER_ARM_X, arm_y_mid + 60.0, 5086.0) * bd.Box(160.0, arm_len - 180.0, 48.0)
        u_tie = bd.Pos(sx * 1760.0, 2820.0, 5086.0) * bd.Box(480.0, 120.0, 48.0)
        beam_parts.extend([u_arm, u_tie])

    # Aft cross-tie behind the pusher home position (Y = -3560..-3420, Z = 4640..4738)
    aft_crossbar = bd.Pos(0, CHUTE_Y_AFT + 130.0, 4689.0) * bd.Box(4040.0, 140.0, 98.0)
    beam_parts.append(aft_crossbar)

    chute_frame = beam_parts[0].fuse(*beam_parts[1:]) - clevis_bores
    chute_frame.label = "deployment_chute_frame"
    apply_material(chute_frame, mat_aluminum_struct)

    # 2. Twin horizontal pusher ball screws (X = +/-1855, Z = 4900, Y = -3538..+3118) + exit rollers
    steel_parts = []
    screw_len = (CHUTE_Y_FORE - 82.0) - (CHUTE_Y_AFT + 82.0)
    for sx in (-1, 1):
        screw = (
            bd.Pos(sx * PUSHER_SCREW_X, beam_y_mid, PUSHER_SCREW_Z)
            * bd.Rot(90, 0, 0)
            * bd.Cylinder(PUSHER_SCREW_R - 2.0, screw_len)
        )
        steel_parts.append(screw)

        # Upper & lower precision linear guide rails along inner face of side beam (|x| = 1888..1899)
        for rz in (CHUTE_BEAM_Z_BOT + 40.0, CHUTE_BEAM_Z_TOP - 40.0):
            rail = bd.Pos(sx * 1893.5, beam_y_mid, rz) * bd.Box(11.0, beam_len - 180.0, 32.0)
            steel_parts.append(rail)

        # 6 machined cylindrical exit conveyor rollers per side (tops at ROLLER_TOP_Z = 4778)
        r_rad = 26.0
        r_z = ROLLER_TOP_Z - r_rad  # 4752 -> roller bottom = 4726 (sits cleanly above r_arm top 4738? Wait: 4726 < 4738!)
        # Keep roller bottom at 4740 (r_rad = 19 mm -> z = 4759, bottom = 4740, top = 4778 -> 2mm above r_arm top 4738!)
        r_rad = 19.0
        r_z = ROLLER_TOP_Z - r_rad  # 4759.0 (bottom 4740, top 4778: 2mm clear of r_arm 4738 & 2mm clear of sat 4780!)
        for k in range(6):
            ry = ROLLER_ARM_Y_START + 90.0 + k * 185.0
            roller = (
                bd.Pos(sx * ROLLER_ARM_X, ry, r_z)
                * bd.Rot(0, 90, 0)
                * bd.Cylinder(r_rad, 220.0)
            )
            steel_parts.append(roller)

    screws_and_rollers = steel_parts[0].fuse(*steel_parts[1:])
    screws_and_rollers.label = "chute_screws_and_exit_rollers"
    apply_material(screws_and_rollers, mat_steel_rail)

    # 3. Twin aft horizontal servo drive motors (Y = -3840..-3624, X = +/-1855, Z = 4900)
    motors = []
    caps = []
    for sx in (-1, 1):
        mot = (
            bd.Pos(sx * PUSHER_SCREW_X, CHUTE_Y_AFT - 110.0, PUSHER_SCREW_Z)
            * bd.Rot(90, 0, 0)
            * bd.Cylinder(88.0, 212.0)
        )
        cap = (
            bd.Pos(sx * PUSHER_SCREW_X, CHUTE_Y_AFT - 226.0, PUSHER_SCREW_Z)
            * bd.Rot(90, 0, 0)
            * bd.Cylinder(76.0, 14.0)
        )
        motors.append(mot)
        caps.append(cap)
    aft_drives = motors[0].fuse(*motors[1:])
    aft_drives.label = "pusher_servo_drives"
    apply_material(aft_drives, mat_titanium_frame)

    aft_caps = caps[0].fuse(*caps[1:])
    aft_caps.label = "pusher_drive_endcaps"
    apply_material(aft_caps, mat_gold_mli)

    return bd.Compound(
        children=[chute_frame, screws_and_rollers, aft_drives, aft_caps],
        label=label,
    )


def build_pusher_carriage(label="pusher_carriage"):
    """Horizontal pusher truss bridge at pusher=0 (front bumper pads at Y = -2704)."""
    # Main truss spans X in [-1880, +1880], Y in [-3024, -2746], Z in [4780, 5000]
    y_back = PUSHER_FACE_Y0 - PUSHER_DEPTH      # -3024
    y_beam_fore = PUSHER_FACE_Y0 - 42.0         # -2746
    y_mid = (y_back + y_beam_fore) / 2.0        # -2885
    beam_d = y_beam_fore - y_back               # 278 mm
    z_mid = PUSHER_SCREW_Z                      # 4900

    # 1. Transverse machined aerospace pusher bridge + twin bored ball-nut carriage blocks
    main_bar = bd.Pos(0, y_mid, z_mid) * bd.Box(SAT_W + 80.0, beam_d, 176.0)
    # Lightening windows through transverse truss
    cutouts = []
    for cx in (-1180.0, -400.0, 400.0, 1180.0):
        cutouts.append(bd.Pos(cx, y_mid, z_mid) * bd.Box(540.0, beam_d + 40.0, 96.0))
    truss = main_bar - cutouts

    parts = [truss]
    bores = []
    for sx in (-1, 1):
        # Inner ball-nut drive block centered on horizontal ball screw (X = +/-1855, Z = 4900)
        # Spans |x| = 1825..1885 (3mm clear of inner rails at 1888 & 25mm clear of satellites at 1800)
        nut_block = bd.Pos(sx * PUSHER_SCREW_X, y_mid, z_mid) * bd.Box(60.0, beam_d + 60.0, 196.0)
        parts.append(nut_block)
        # Clean cylindrical bore (R = 24) around the 20mm-radius screw (4mm radial clearance)
        bore = (
            bd.Pos(sx * PUSHER_SCREW_X, y_mid, z_mid)
            * bd.Rot(90, 0, 0)
            * bd.Cylinder(PUSHER_SCREW_R + 2.0, beam_d + 100.0)
        )
        bores.append(bore)

    carriage = parts[0].fuse(*parts[1:]) - bores
    carriage.label = "pusher_truss_carriage"
    apply_material(carriage, mat_dark_anodized)

    # 2. Twin high-visibility aerospace-orange elastomeric strike bumper pads (Y = -2744..-2704)
    # Aligns squarely with active satellite's stainless aft strike plate (Y = -2700, 4mm gap!)
    pads = []
    for sx in (-1, 1):
        pad = bd.Pos(sx * 360.0, PUSHER_FACE_Y0 - 20.0, ACTIVE_SAT_Z_BOT + 72.0) * bd.Box(
            420.0, 38.0, 112.0
        )
        pads.append(pad)
    # Secondary outer soft-touch guide bumpers
    for sx in (-1, 1):
        pad_out = bd.Pos(sx * 1350.0, PUSHER_FACE_Y0 - 20.0, ACTIVE_SAT_Z_BOT + 72.0) * bd.Box(
            260.0, 38.0, 96.0
        )
        pads.append(pad_out)

    bumpers = pads[0].fuse(*pads[1:])
    bumpers.label = "pusher_contact_bumpers"
    apply_material(bumpers, mat_accent_orange)

    return bd.Compound(children=[carriage, bumpers], label=label)


def build_retention_latch(side="port", label="retention_latch"):
    """Articulated hold-down retention clamp arm built in its local pivot frame at (0, 0, 0).

    Local origin is the hinge pivot axis (parallel to Y):
        side="port" : arm reaches +X (+210 mm inboard) and down -Z (-150 mm) over satellite snubber.
        side="stbd" : mirrored to reach -X (-210 mm inboard) and down -Z (-150 mm).
    """
    sx = 1.0 if side == "port" else -1.0  # Direction toward satellite centerline

    # Build L-shaped aerospace clamp arm profile in XZ plane, extruded symmetrically in Y (-70..+70)
    # Heel radius around pivot (0, 0) stays <= 36 mm so full 0..180 deg sweep stays >= 10 mm above Z=5060 beam!
    pts = [
        (-sx * 24.0, -24.0),
        (-sx * 24.0, 32.0),
        (sx * 245.0, 32.0),
        (sx * 245.0, -162.0),
        (sx * 165.0, -162.0),
        (sx * 165.0, -24.0),
        (sx * 24.0, -24.0),
    ]
    with bd.BuildPart() as bp:
        with bd.BuildSketch(bd.Plane.XZ):
            with bd.BuildLine():
                ordered = pts if sx > 0 else list(reversed(pts))
                bd.Polyline(*ordered, close=True)
            bd.make_face()
        bd.extrude(amount=70.0, both=True)

    # Hinge pin boss along Y (clean cylinder fitting inside clevis ears at y = +/-95)
    pin = bd.Rot(90, 0, 0) * bd.Cylinder(22.0, 236.0)
    arm = bp.part.fuse(pin)
    arm.label = f"{label}_arm"
    apply_material(arm, mat_accent_orange)
    return arm


@model
def deployment_chute():
    return build_deployment_chute()


@model
def pusher_carriage():
    return build_pusher_carriage()


@model
def retention_latch_port():
    return build_retention_latch(side="port", label="retention_latch_port")


@model
def retention_latch_stbd():
    return build_retention_latch(side="stbd", label="retention_latch_stbd")


if __name__ == "__main__":
    deployment_chute()
    pusher_carriage()
    retention_latch_port()
    retention_latch_stbd()
