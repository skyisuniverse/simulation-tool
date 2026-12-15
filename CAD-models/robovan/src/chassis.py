"""Aura-20 Structural EV Skateboard Chassis, Diffusers & 4WD Suspension."""

import build123d as bd
from cad import model

from spec import (
    AXLE_X,
    FLOOR_Z,
    GROUND_Z,
    RAMP_LENGTH,
    RAMP_WIDTH,
    TIRE_RADIUS,
    WHEEL_CENTER_Y,
    WHEELHOUSE_INNER_Y,
    WHEELHOUSE_R,
    apply_look,
    make_body_materials,
    section_wire,
)
from wheels import HUB_BORE_R, ROTOR_R_OUTER, ROTOR_Y_MAX, ROTOR_Y_MIN


def _build_skateboard_deck():
    """Structural low-floor EV battery skateboard (Z = 210 .. 346 mm).

    Follows the underbody contour inset by 52 mm, with four clean wheelhouse
    cutouts and a curbside recessed cassette bay for the boarding ramp.
    """
    z_bot = GROUND_Z  # 210 mm
    z_top = FLOOR_Z - 14.0  # 346 mm (14 mm oak floor deck sits above)
    thick = z_top - z_bot  # 136 mm

    base_face = bd.Face(section_wire(z_bot, 3420.0, 1040.0, inset=52.0))
    slab = bd.extrude(base_face, amount=thick, dir=(0, 0, 1))

    # Cutouts for all 4 wheelhouses (|Y| >= WHEELHOUSE_INNER_Y, radius WHEELHOUSE_R around axles)
    cutters = []
    for sx in (-1.0, 1.0):
        ax = sx * AXLE_X
        for sy in (-1.0, 1.0):
            box = bd.Box(
                2.0 * WHEELHOUSE_R + 40.0,
                500.0,
                thick + 40.0,
                align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.CENTER),
            )
            yc = sy * (WHEELHOUSE_INNER_Y + 250.0)
            cutters.append(bd.Pos(ax, yc, z_bot + thick / 2.0) * box)

        # Transverse e-axle bay cutout so portal e-axle sits cleanly inside its frame pocket
        axle_bay = bd.Pos(ax, 0.0, z_bot + thick / 2.0) * bd.Box(
            200.0, 2.0 * WHEELHOUSE_INNER_Y + 20.0, thick + 20.0
        )
        cutters.append(axle_bay)

        # Front & rear underbody diffuser wedge recess so aero diffusers mount flush underneath
        diff_cut = _xz_extrude(
            [
                (sx * 2750.0, GROUND_Z - 10.0),
                (sx * 2750.0, GROUND_Z + 28.0),
                (sx * 3450.0, GROUND_Z + 145.0),
                (sx * 3450.0, GROUND_Z - 10.0),
            ],
            -600.0,
            600.0,
        )
        cutters.append(diff_cut)

    # Recessed pocket slot for the deployable curbside boarding ramp (-Y side, centered at X=0)
    ramp_slot = bd.Pos(0.0, -1040.0 + 380.0, 322.0) * bd.Box(
        RAMP_WIDTH + 24.0, 820.0, 38.0
    )
    cutters.append(ramp_slot)

    return slab - cutters


def _xz_extrude(pts_xz, y_min, y_max):
    """Build a solid from a closed 2D (x, z) polygon extruded over [y_min, y_max]."""
    wire = bd.Wire.make_polygon([(x, 0.0, z) for x, z in pts_xz], close=True)
    face = bd.Face(wire)
    thick = y_max - y_min
    solid = bd.extrude(face, amount=thick, dir=(0, 1, 0))
    return bd.Pos(0.0, y_min, 0.0) * solid


def _build_aero_diffusers():
    """Front & rear sculpted Venturi underbody aero diffusers trimmed to nose contour."""
    # Plan-view envelope to keep diffusers strictly inside the lower nose curve
    plan_env = bd.extrude(
        bd.Face(section_wire(GROUND_Z - 40.0, 3420.0, 1040.0, inset=60.0)),
        amount=220.0,
        dir=(0, 0, 1),
    )
    parts = []
    for sx, name in ((1.0, "front_diffuser"), (-1.0, "rear_diffuser")):
        pts_pan = [
            (sx * 2770.0, GROUND_Z - 4.0),
            (sx * 3340.0, GROUND_Z + 98.0),
            (sx * 3340.0, GROUND_Z + 114.0),
            (sx * 2770.0, GROUND_Z + 12.0),
        ]
        pan = _xz_extrude(pts_pan, -560.0, 560.0)

        pts_fin = [
            (sx * 2810.0, GROUND_Z - 26.0),
            (sx * 3310.0, GROUND_Z + 58.0),
            (sx * 3310.0, GROUND_Z + 102.0),
            (sx * 2810.0, GROUND_Z - 2.0),
        ]
        strakes = [
            _xz_extrude(pts_fin, y_fin - 7.0, y_fin + 7.0)
            for y_fin in (-420.0, -210.0, 0.0, 210.0, 420.0)
        ]

        diff = (pan + strakes) & plan_env
        diff.label = name
        parts.append(diff)

    return parts


def _build_suspension_and_drives():
    """Dual e-axle drive units, portal knuckles & anodized bronze calipers."""
    drive_parts = []
    caliper_parts = []

    axle_z = TIRE_RADIUS  # 360 mm

    for sx, end_tag in ((1.0, "front"), (-1.0, "rear")):
        ax = sx * AXLE_X

        # Inverted portal e-axle crossbeam tucked cleanly beneath cabin floor (Z = 226..304)
        # Extends cleanly out to |Y| = 812 mm strictly below wheel_liner (Z >= 352) & oak_floor (Z >= 348)
        beam = bd.Pos(ax, 0.0, 265.0) * bd.Box(145.0, 1624.0, 78.0)
        motor_pod = (
            bd.Pos(ax, 0.0, 272.0)
            * bd.Rot(90, 0, 0)
            * bd.Cylinder(70.0, 560.0)
        )
        axle_unit = beam + motor_pod
        axle_unit.label = f"e_axle_{end_tag}"
        drive_parts.append(axle_unit)

        for sy, side_tag in ((-1.0, "right"), (1.0, "left")):
            # Stationary portal upright strictly outboard of wheelhouse inner liner (|Y| = 814..892)
            # so it never touches wheel_liner (|Y| = 795..807), oak_floor, or side_plinth!
            knuckle_y_inner = 814.0
            knuckle_y_outer = 892.0
            knuckle_w = knuckle_y_outer - knuckle_y_inner
            knuckle_yc = sy * (knuckle_y_inner + knuckle_w / 2.0)

            upright = bd.Pos(ax, knuckle_yc, 326.0) * bd.Box(132.0, knuckle_w, 166.0)
            # Horizontal caliper mounting ear extending cleanly toward caliper (inboard of rotor |Y| <= 885)
            ear_x = ax - sx * 102.0
            ear_yc = sy * 852.0
            ear = bd.Pos(ear_x, ear_yc, axle_z) * bd.Box(108.0, 66.0, 52.0)

            spindle_len = 76.0
            spindle_yc = sy * (knuckle_y_outer + spindle_len / 2.0 - 4.0)
            spindle = (
                bd.Pos(ax, spindle_yc, axle_z)
                * bd.Rot(90, 0, 0)
                * bd.Cylinder(HUB_BORE_R - 5.0, spindle_len)
            )
            knuckle = upright + ear + spindle
            knuckle.label = f"knuckle_{end_tag}_{side_tag}"
            drive_parts.append(knuckle)

            # Compact forged 4-piston bronze caliper straddling rotor horizontally (r = 132..214 < 230 barrel!)
            # Rotor outer radius = 192, |Y| = 900..922. Bridge sits strictly outside rotor at dx = 197..215!
            cal_x = ax - sx * 164.0
            cal_y_mid = sy * 911.0
            outer_block = bd.Pos(cal_x, cal_y_mid, axle_z) * bd.Box(72.0, 48.0, 108.0)
            rotor_slot = bd.Pos(cal_x, cal_y_mid, axle_z) * bd.Box(90.0, 28.0, 120.0)
            bridge = bd.Pos(ax - sx * 206.0, cal_y_mid, axle_z) * bd.Box(18.0, 48.0, 102.0)
            caliper = (outer_block - rotor_slot) + bridge
            caliper.label = f"caliper_{end_tag}_{side_tag}"
            caliper_parts.append(caliper)

    return drive_parts, caliper_parts


@model
def chassis():
    """Complete Aura-20 structural skateboard chassis, diffusers & portal e-axles."""
    mats = make_body_materials()

    deck = apply_look(_build_skateboard_deck(), mats, "chassis", "skateboard_deck")
    diffusers = [apply_look(p, mats, "obsidian") for p in _build_aero_diffusers()]
    drives, calipers = _build_suspension_and_drives()
    drives = [apply_look(p, mats, "chassis") for p in drives]
    calipers = [apply_look(p, mats, "caliper") for p in calipers]

    return bd.Compound(
        children=[
            deck,
            bd.Compound(children=diffusers, label="aero_diffusers"),
            bd.Compound(children=drives, label="portal_axles"),
            bd.Compound(children=calipers, label="brake_calipers"),
        ],
        label="chassis",
    )


if __name__ == "__main__":
    chassis()
