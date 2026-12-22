"""Upper cryostat frame: bottom/top 300 K vacuum flanges, optical borosilicate bell cylinder,
rear monolith cryo-spine, pulse-tube cold-head turret, hermetic SMA feedthroughs,
and upper/lower magnetic-shield hinge yokes.
"""

import math

import build123d as bd
from bd_materials import glass, metals, plastics
from cad import model
from cad.build123d import materials

import spec


def _build_bottom_flange():
    parts = []
    z0 = spec.FLANGE_BOT_Z0  # 124.0
    z1 = spec.FLANGE_BOT_Z1  # 136.0
    h = z1 - z0  # 12.0

    # Main CNC titanium vacuum base flange ring (outer R=92, recessed floor pocket R=76.5)
    flange = bd.Pos(0, 0, z0) * bd.Cylinder(
        spec.FLANGE_R_OUTER, h, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    # Recessed cryo chamber floor pocket (Z = 132.5 .. 136.0, R = 76.5)
    pocket = bd.Pos(0, 0, z1 - 3.5) * bd.Cylinder(
        76.5, 4.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    flange = flange - pocket
    top_outer = flange.edges().filter_by(bd.GeomType.CIRCLE).filter_by_position(bd.Axis.Z, z1 - 0.1, z1 + 0.1)
    # Chamfer only the outermost top circle edge (max radius)
    outer_e = sorted(top_outer, key=lambda e: e.radius)[-1:]
    flange = flange.chamfer(1.2, None, outer_e)
    flange.label = "bottom_vacuum_flange"
    flange.material = materials.brushed(substrate=metals.titanium())
    parts.append(flange)

    # Polished dark-gold thermal radiation mirror dish seated in pocket (Z = 132.6 .. 135.2, R = 75.8)
    mirror = bd.Pos(0, 0, z1 - 3.4) * bd.Cylinder(
        75.8, 2.6, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    ring_groove = bd.Pos(0, 0, z1 - 1.4) * (
        bd.Cylinder(38.0, 1.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
        - bd.Cylinder(35.0, 1.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    )
    mirror = mirror - ring_groove
    mirror.label = "chamber_floor_reflector"
    mirror.material = metals.copper()
    mirror.material.pbr = mirror.material.pbr.override(roughness=0.14)
    mirror.color = spec.COL_GOLD_PLATE
    parts.append(mirror)

    # Bottom Viton vacuum seal ring (Z = 136.0 .. 136.5, supporting glass bell)
    seal = bd.Pos(0, 0, z1) * (
        bd.Cylinder(spec.GLASS_R_OUTER - 0.3, 0.5, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
        - bd.Cylinder(spec.GLASS_R_INNER + 0.3, 0.5, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    )
    seal.label = "bottom_viton_seal"
    seal.material = plastics.rubber()
    seal.color = spec.COL_RUBBER
    parts.append(seal)

    # 12 perimeter M4 titanium socket-head cap bolts (Z = 136.0 .. 139.2, below doors Z >= 142)
    bolts = []
    for i in range(spec.FLANGE_BOLT_COUNT):
        ang = i * (360.0 / spec.FLANGE_BOLT_COUNT) + 15.0
        bx, by = spec.polar_xy(spec.FLANGE_BOLT_R, ang)
        head = bd.Pos(bx, by, z1) * bd.Cylinder(
            3.2, 3.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
        )
        hex_cut = bd.Pos(bx, by, z1 + 1.4) * bd.extrude(bd.RegularPolygon(radius=1.7, side_count=6), 2.0)
        bolts.append(head - hex_cut)
    bolt_grp = bolts[0]
    for b in bolts[1:]:
        bolt_grp = bolt_grp + b
    bolt_grp.label = "bottom_flange_bolts"
    bolt_grp.material = metals.stainless()
    parts.append(bolt_grp)

    return bd.Compound(children=parts, label="bottom_flange_assembly")


def _build_borosilicate_bell():
    bell = bd.Pos(0, 0, spec.GLASS_Z0) * (
        bd.Cylinder(spec.GLASS_R_OUTER, spec.GLASS_H, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
        - bd.Cylinder(spec.GLASS_R_INNER, spec.GLASS_H, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    )
    bell.label = "borosilicate_vacuum_bell"
    bell.material = glass.borosilicate()
    bell.material.pbr = bell.material.pbr.override(transmission=1.0, roughness=0.04, ior=1.47)
    bell.color = spec.COL_GLASS_TINT
    return bell


def _build_top_crown():
    parts = []
    z0 = spec.FLANGE_TOP_Z0  # 374.0
    z1 = spec.FLANGE_TOP_Z1  # 388.0
    h = z1 - z0  # 14.0

    # Top Viton vacuum seal ring (Z = 373.5 .. 374.0)
    seal = bd.Pos(0, 0, spec.GLASS_Z1) * (
        bd.Cylinder(spec.GLASS_R_OUTER - 0.3, 0.5, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
        - bd.Cylinder(spec.GLASS_R_INNER + 0.3, 0.5, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    )
    seal.label = "top_viton_seal"
    seal.material = plastics.rubber()
    seal.color = spec.COL_RUBBER
    parts.append(seal)

    # 300 K Top Vacuum Flange Plate (Z = 374.0 .. 388.0, R = 92.0)
    flange = bd.Pos(0, 0, z0) * bd.Cylinder(
        spec.FLANGE_R_OUTER, h, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    top_e = flange.edges().filter_by(bd.GeomType.CIRCLE).filter_by_position(bd.Axis.Z, z1 - 0.1, z1 + 0.1)
    bot_e = flange.edges().filter_by(bd.GeomType.CIRCLE).filter_by_position(bd.Axis.Z, z0 - 0.1, z0 + 0.1)
    flange = flange.chamfer(1.5, None, top_e)
    flange = flange.chamfer(1.0, None, bot_e)
    flange.label = "top_300k_flange"
    flange.material = materials.brushed(substrate=metals.titanium())
    parts.append(flange)

    # 12 perimeter M4 cap bolts on top flange (Z = 388.0 .. 391.2)
    bolts = []
    for i in range(spec.FLANGE_BOLT_COUNT):
        ang = i * (360.0 / spec.FLANGE_BOLT_COUNT) + 15.0
        bx, by = spec.polar_xy(spec.FLANGE_BOLT_R, ang)
        head = bd.Pos(bx, by, z1) * bd.Cylinder(
            3.2, 3.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
        )
        hex_cut = bd.Pos(bx, by, z1 + 1.4) * bd.extrude(bd.RegularPolygon(radius=1.7, side_count=6), 2.0)
        bolts.append(head - hex_cut)
    bolt_grp = bolts[0]
    for b in bolts[1:]:
        bolt_grp = bolt_grp + b
    bolt_grp.label = "top_flange_bolts"
    bolt_grp.material = metals.stainless()
    parts.append(bolt_grp)

    # 8 Gold Hermetic SMA Cryo-Feedthrough Bulkheads aligned over internal coax looms
    r_coax = spec.COAX_STAGE_RADII[0]  # 60.0
    for idx, ang in enumerate(spec.COAX_ANGLES_DEG, start=1):
        cx, cy = spec.polar_xy(r_coax, ang)
        hex_nut = bd.Pos(cx, cy, z1) * bd.extrude(bd.RegularPolygon(radius=5.2, side_count=6), 4.0)
        barrel = bd.Pos(cx, cy, z1 + 4.0) * bd.Cylinder(
            3.2, 7.5, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
        )
        cap = bd.Pos(cx, cy, z1 + 11.5) * bd.Cylinder(
            2.1, 2.5, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
        )
        sma = hex_nut + barrel + cap
        sma.label = f"cryo_feedthrough_{idx}"
        sma.material = metals.brass()
        sma.color = spec.COL_GOLD_PLATE
        parts.append(sma)

    # Central Pulse-Tube Cold-Head & Rotary Valve Turret (Z = 388.0 .. 414.0)
    turret = bd.Pos(0, 0, z1) * bd.Cylinder(
        33.0, 20.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    rib_cuts = []
    for i in range(3):
        rz = z1 + 4.0 + i * 5.0
        rib_cuts.append(
            bd.Pos(0, 0, rz)
            * (
                bd.Cylinder(34.0, 2.2, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
                - bd.Cylinder(30.5, 2.2, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
            )
        )
    turret = turret - rib_cuts
    turret.label = "pulse_tube_turret"
    turret.material = materials.anodized(spec.COL_CHASSIS_DARK)
    parts.append(turret)

    # Gold crown collar (Z = 408.0 .. 411.5)
    collar = bd.Pos(0, 0, z1 + 20.0) * bd.Cylinder(
        29.5, 3.5, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    collar.label = "turret_gold_collar"
    collar.material = materials.anodized(spec.COL_GOLD_PLATE)
    parts.append(collar)

    # Brushed titanium top medallion cap (Z = 411.5 .. 414.0)
    cap = bd.Pos(0, 0, z1 + 23.5) * bd.Cylinder(
        24.0, 2.5, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    cap_e = cap.edges().filter_by(bd.GeomType.CIRCLE).sort_by(bd.Axis.Z)[-1:]
    cap = cap.chamfer(0.9, None, cap_e)
    cap.label = "turret_cap_medallion"
    cap.material = materials.brushed(substrate=metals.titanium())
    parts.append(cap)

    # Twin stainless helium transfer pipes bridging turret rear -> rear monolith spine
    turret_trim = bd.Pos(0, 0, z1 - 1.0) * bd.Cylinder(
        33.05, 25.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    for side, px in (("left", -12.0), ("right", 12.0)):
        pipe = (
            bd.Pos(px, 28.0, z1 + 10.0)
            * bd.Rot(-90, 0, 0)
            * bd.Cylinder(3.8, 63.9, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
        )
        nut1 = (
            bd.Pos(px, 33.5, z1 + 10.0)
            * bd.Rot(-90, 0, 0)
            * bd.extrude(bd.RegularPolygon(radius=5.8, side_count=6), 4.0)
        )
        nut2 = (
            bd.Pos(px, 87.5, z1 + 10.0)
            * bd.Rot(-90, 0, 0)
            * bd.extrude(bd.RegularPolygon(radius=5.8, side_count=6), 4.0)
        )
        line = (pipe + nut1 + nut2) - turret_trim
        line.label = f"helium_transfer_line_{side}"
        line.material = metals.stainless()
        parts.append(line)

    return bd.Compound(children=parts, label="top_crown_assembly")


def _build_rear_spine_and_yokes():
    parts = []
    # Main vertical rear monolith spine (X in [-36, +36], Y in [+92, +118], Z in [124, 402])
    spine_h = spec.SPINE_Z1 - spec.SPINE_Z0  # 278.0
    spine_d = spec.SPINE_Y1 - spec.SPINE_Y0  # 26.0
    spine_ym = (spec.SPINE_Y0 + spec.SPINE_Y1) / 2.0  # 105.0

    sk = bd.RectangleRounded(spec.SPINE_W, spine_d, 8.0)
    spine = bd.Pos(0, spine_ym, spec.SPINE_Z0) * bd.extrude(sk, spine_h)

    # Upper and lower curved cradle webs bridging spine cleanly up to flange radius R=92.05
    bridge_top = bd.Pos(0, 88.0, spec.FLANGE_TOP_Z0) * bd.Box(
        56.0, 14.0, spec.FLANGE_TOP_Z1 - spec.FLANGE_TOP_Z0,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    bridge_bot = bd.Pos(0, 88.0, spec.FLANGE_BOT_Z0) * bd.Box(
        56.0, 14.0, spec.FLANGE_BOT_Z1 - spec.FLANGE_BOT_Z0,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    spine = spine + bridge_top + bridge_bot
    # Trim cylinder cutout so spine hugs R=92 flanges with 0.1 mm clearance (zero overlap!)
    flange_clear = bd.Pos(0, 0, spec.FLANGE_BOT_Z0 - 1.0) * bd.Cylinder(
        spec.FLANGE_R_OUTER + 0.1, 300.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    spine = spine - flange_clear

    # Subtle rear recessed channel for titanium inlay panel
    rear_recess = bd.Pos(0, spec.SPINE_Y1 - 0.8, 140.0) * bd.Box(
        34.0, 2.5, 246.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    spine = spine - rear_recess
    top_e = spine.edges().filter_by_position(bd.Axis.Z, spec.SPINE_Z1 - 0.1, spec.SPINE_Z1 + 0.1)
    spine = spine.chamfer(2.0, None, top_e)
    spine.label = "rear_monolith_spine"
    spine.material = materials.anodized(spec.COL_CHASSIS_DARK)
    parts.append(spine)

    # Brushed titanium rear spine accent inlay plate
    inlay = bd.Pos(0, spec.SPINE_Y1 - 0.8, 142.0) * bd.Box(
        31.0, 1.4, 242.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    inlay.label = "spine_rear_inlay"
    inlay.material = materials.brushed(substrate=metals.titanium())
    parts.append(inlay)

    # 4 CNC Hinge Yoke Arms (bottom left/right at Z=126..138, top left/right at Z=372..384)
    # Connect cleanly from spine flanks (+/-36, +98) out to hinge pivot axes (+/-72.83, +65.58)
    hx = spec.SHIELD_HINGE_X
    hy = spec.SHIELD_HINGE_Y
    for level, z0, z1 in (
        ("bot", spec.SHIELD_YOKE_BOT_Z0, spec.SHIELD_YOKE_BOT_Z1),
        ("top", spec.SHIELD_YOKE_TOP_Z0, spec.SHIELD_YOKE_TOP_Z1),
    ):
        yh = z1 - z0
        for side, sx in (("right", 1.0), ("left", -1.0)):
            ax, ay = sx * 35.8, 101.0
            bx, by = sx * hx, hy
            dx, dy = bx - ax, by - ay
            arm_len = math.hypot(dx, dy)
            arm_ang = math.degrees(math.atan2(dy, dx))
            mid_x, mid_y = (ax + bx) / 2.0, (ay + by) / 2.0

            bar = (
                bd.Pos(mid_x, mid_y, z0)
                * bd.Rot(0, 0, arm_ang)
                * bd.Box(arm_len, 10.5, yh, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
            )
            boss = bd.Pos(bx, by, z0) * bd.Cylinder(
                spec.SHIELD_KNUCKLE_R, yh, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
            )
            yoke = bar + boss
            # Trim away any slight overlap with rear spine X in [-36, +36]
            spine_trim = bd.Pos(0, spine_ym, z0 - 1.0) * bd.extrude(
                bd.RectangleRounded(spec.SPINE_W + 0.1, spine_d + 0.1, 8.0), yh + 2.0
            )
            yoke = yoke - spine_trim
            yoke.label = f"hinge_yoke_{level}_{side}"
            yoke.material = materials.brushed(substrate=metals.titanium())
            parts.append(yoke)

            # Vertical stainless hinge pivot pin + brass thrust washer
            if level == "bot":
                pin = bd.Pos(bx, by, z1) * bd.Cylinder(
                    spec.SHIELD_PIN_R, 14.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
                )
                washer = bd.Pos(bx, by, z1) * (
                    bd.Cylinder(6.5, 3.6, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
                    - bd.Cylinder(spec.SHIELD_PIN_R + 0.15, 3.6, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
                )
            else:
                pin = bd.Pos(bx, by, z0 - 14.0) * bd.Cylinder(
                    spec.SHIELD_PIN_R, 14.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
                )
                washer = bd.Pos(bx, by, z0 - 3.6) * (
                    bd.Cylinder(6.5, 3.6, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
                    - bd.Cylinder(spec.SHIELD_PIN_R + 0.15, 3.6, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
                )
            pin.label = f"hinge_pin_{level}_{side}"
            pin.material = metals.stainless()
            washer.label = f"hinge_washer_{level}_{side}"
            washer.material = metals.brass()
            washer.color = spec.COL_BRASS
            parts.extend([pin, washer])

    return bd.Compound(children=parts, label="spine_and_yokes")


@model
def cryo_frame():
    bot = _build_bottom_flange()
    bell = _build_borosilicate_bell()
    top = _build_top_crown()
    spine = _build_rear_spine_and_yokes()
    asm = bd.Compound(children=[bot, bell, top, spine], label="cryo_frame")
    bb = asm.bounding_box()
    assert abs(bb.min.Z - spec.PLINTH_TOP_Z) < 0.1, bb
    assert abs(bb.max.Z - spec.CROWN_TOP_Z) < 0.1, bb
    return asm


if __name__ == "__main__":
    cryo_frame()
