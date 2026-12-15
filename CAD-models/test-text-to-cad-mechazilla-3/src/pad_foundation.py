"""Pad B Reinforced Concrete Foundation, Dual-Chute Flame Trench, Water-Cooled Diverter & Drawworks Bunker.

Built to 1:1 engineering scale (mm) for latest-generation Starbase Pad B / Tower 2.
The flame trench vents Raptor exhaust bidirectionally along +/-Y (perpendicular to the
tower-to-OLM line) so the tower base is shielded behind a 4.2 m reinforced concrete blast pier.
"""

import build123d as bd
from cad import model

import spec as S


def _build_pad_apron():
    """Continuous concrete pad apron resting cleanly on Z = 0."""
    w_x = S.PAD_X_MAX - S.PAD_X_MIN
    w_y = 2.0 * S.PAD_Y_HALF
    cx = 0.5 * (S.PAD_X_MIN + S.PAD_X_MAX)
    slab = bd.Pos(cx, 0.0, 0.0) * bd.Box(
        w_x, w_y, S.PAD_SLAB_H,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    return S.apply_look(slab, "pad_concrete_apron", S.mat_concrete)


def _build_tower_pedestal():
    """Stepped concrete tower foundation pile cap with 4 heavy steel anchor baseplates."""
    parts = []
    ped_h = S.TOWER_PEDESTAL_Z_TOP - S.PAD_SLAB_H  # 3500 mm
    # Lower stepped plinth
    lower_h = 1500.0
    lower = bd.Pos(0.0, 0.0, S.PAD_SLAB_H) * bd.Box(
        2.0 * (S.TOWER_PEDESTAL_HALF + 700.0),
        2.0 * (S.TOWER_PEDESTAL_HALF + 700.0),
        lower_h,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    parts.append(S.apply_look(lower, "tower_pedestal_lower", S.mat_concrete_dark))

    # Upper main tower pedestal (recessed slightly for architectural step)
    upper_h = ped_h - lower_h  # 2000 mm
    upper = bd.Pos(0.0, 0.0, S.PAD_SLAB_H + lower_h) * bd.Box(
        2.0 * S.TOWER_PEDESTAL_HALF,
        2.0 * S.TOWER_PEDESTAL_HALF,
        upper_h - 250.0,  # Leave 250 mm for steel anchor baseplates under columns
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    parts.append(S.apply_look(upper, "tower_pedestal_upper", S.mat_concrete))

    # Central elevated plinth deck between the 4 baseplates (flush to Z = 5500)
    center_cap = bd.Pos(0.0, 0.0, S.TOWER_PEDESTAL_Z_TOP - 250.0) * bd.Box(
        9000.0, 9000.0, 250.0,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    parts.append(S.apply_look(center_cap, "tower_pedestal_core_cap", S.mat_concrete_dark))

    # 4 heavy machined steel column anchor baseplates (Z = 5250 to 5500 mm)
    plate_z = S.TOWER_PEDESTAL_Z_TOP - 250.0
    for sx, nx in ((-1, "back"), (1, "front")):
        for sy, ny in ((-1, "stbd"), (1, "port")):
            px = sx * S.TOWER_HALF
            py = sy * S.TOWER_HALF
            bp = bd.Pos(px, py, plate_z) * bd.Box(
                2800.0, 2800.0, 250.0,
                align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
            )
            parts.append(S.apply_look(bp, f"column_baseplate_{nx}_{ny}", S.mat_gunmetal_steel))

    return bd.Compound(children=parts, label="tower_foundation")


def _build_flame_trench_piers():
    """Massive concrete retaining piers flanking the bidirectional Y-axis Pad B flame trench."""
    parts = []
    pier_h = S.TRENCH_PIER_Z_TOP - S.PAD_SLAB_H  # 10000 mm
    y_len = 2.0 * S.TRENCH_WALL_Y_HALF           # 32000 mm

    # Tower-side (-X) and Far-side (+X) main vertical piers with sloped outer buttress profiles
    for side_sign, side_name in ((-1, "tower_side"), (1, "far_side")):
        x_inner = S.OLM_X + side_sign * S.TRENCH_HALF_W_X
        x_outer_top = x_inner + side_sign * S.TRENCH_WALL_THK_X
        buttress_flare = 1900.0 if side_sign < 0 else 2600.0
        x_outer_bot = x_outer_top + side_sign * buttress_flare  # Sloped outer buttress foot

        # Extrude trapezoidal profile in XZ along Y from -TRENCH_WALL_Y_HALF to +TRENCH_WALL_Y_HALF
        if side_sign < 0:
            pts = [
                (x_outer_bot, S.PAD_SLAB_H),
                (x_inner, S.PAD_SLAB_H),
                (x_inner, S.TRENCH_PIER_Z_TOP),
                (x_outer_top, S.TRENCH_PIER_Z_TOP),
            ]
        else:
            pts = [
                (x_inner, S.PAD_SLAB_H),
                (x_outer_bot, S.PAD_SLAB_H),
                (x_outer_top, S.TRENCH_PIER_Z_TOP),
                (x_inner, S.TRENCH_PIER_Z_TOP),
            ]
        # Build polygon on XZ plane (normal = -Y) and extrude cleanly along +Y
        face = bd.Plane.XZ * bd.Face(bd.Wire.make_polygon([bd.Vector(p[0], p[1], 0.0) for p in pts], close=True))
        pier = bd.Pos(0.0, -S.TRENCH_WALL_Y_HALF, 0.0) * bd.extrude(face, amount=y_len, dir=(0, 1, 0))
        parts.append(S.apply_look(pier, f"trench_pier_{side_name}", S.mat_concrete))

        # Armored steel heat-shield liner plates on the inner trench wall faces
        liner_thk = 200.0
        x_liner = x_inner - side_sign * (liner_thk / 2.0)
        liner = bd.Pos(x_liner, 0.0, S.PAD_SLAB_H) * bd.Box(
            liner_thk, y_len - 800.0, pier_h - 400.0,
            align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
        )
        parts.append(S.apply_look(liner, f"trench_blast_liner_{side_name}", S.mat_charred_steel))

    # Refractory concrete trench floor slab (sits cleanly between inner blast liners)
    trench_floor_w_x = 2.0 * (S.TRENCH_HALF_W_X - 200.0)
    trench_floor = bd.Pos(S.OLM_X, 0.0, S.PAD_SLAB_H) * bd.Box(
        trench_floor_w_x, 2.0 * S.PAD_Y_HALF - 400.0, 400.0,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    parts.append(S.apply_look(trench_floor, "trench_refractory_floor", S.mat_concrete_dark))

    # Low concrete blast curbing extending out along +/-Y trench exits
    for sy, ny in ((-1, "stbd"), (1, "port")):
        y_start = sy * S.TRENCH_WALL_Y_HALF
        y_len_exit = S.PAD_Y_HALF - S.TRENCH_WALL_Y_HALF  # 9000 mm
        y_mid = y_start + sy * (y_len_exit / 2.0)
        for sx, nx in ((-1, "tower"), (1, "far")):
            x_curb = S.OLM_X + sx * (S.TRENCH_HALF_W_X + 1200.0)
            curb = bd.Pos(x_curb, y_mid, S.PAD_SLAB_H) * bd.Box(
                2400.0, y_len_exit, 3600.0,
                align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
            )
            parts.append(S.apply_look(curb, f"trench_exit_wall_{ny}_{nx}", S.mat_concrete))

    return bd.Compound(children=parts, label="flame_trench_structure")


def _build_flame_diverter():
    """Bidirectional water-cooled steel wedge flame diverter centered under OLM-B."""
    parts = []
    z_floor = S.PAD_SLAB_H + 400.0  # 2400 mm (sits squarely on trench refractory floor)
    div_w_x = 2.0 * (S.TRENCH_HALF_W_X - 300.0)  # 13800 mm (clears blast liners by 100 mm/side)
    div_half_y = 11500.0  # Extends +-11.5 m along +/-Y

    # Smooth concave/faceted dual-chute deflector wedge in YZ plane, extruded along X
    # Points in (Y, Z) coordinates
    pts_yz = [
        (-div_half_y, z_floor),
        (div_half_y, z_floor),
        (div_half_y, z_floor + 650.0),
        (7200.0, z_floor + 1700.0),
        (3600.0, z_floor + 3800.0),
        (900.0, S.DIVERTER_RIDGE_Z - 250.0),
        (0.0, S.DIVERTER_RIDGE_Z),
        (-900.0, S.DIVERTER_RIDGE_Z - 250.0),
        (-3600.0, z_floor + 3800.0),
        (-7200.0, z_floor + 1700.0),
        (-div_half_y, z_floor + 650.0),
    ]
    # Build on YZ plane and extrude along +X
    wire = bd.Wire.make_polygon([bd.Vector(0.0, p[0], p[1]) for p in pts_yz], close=True)
    face = bd.Face(wire)
    wedge = bd.Pos(S.OLM_X - div_w_x / 2.0, 0.0, 0.0) * bd.extrude(face, amount=div_w_x, dir=(1, 0, 0))
    parts.append(S.apply_look(wedge, "water_cooled_flame_diverter", S.mat_charred_steel))

    # Heavy replaceable stainless ridge nose cap running along X at top of diverter
    cap = bd.Pos(S.OLM_X, 0.0, S.DIVERTER_RIDGE_Z) * bd.Box(
        div_w_x - 200.0, 700.0, 350.0,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    parts.append(S.apply_look(cap, "diverter_ridge_armor_cap", S.mat_machined_steel))

    # High-pressure water deluge header pipes flanking the diverter exit chutes
    for sy, ny in ((-1, "stbd"), (1, "port")):
        y_hdr = sy * (div_half_y + 900.0)
        hdr = (
            bd.Pos(S.OLM_X, y_hdr, z_floor + 550.0)
            * bd.Rot(0.0, 90.0, 0.0)
            * bd.Cylinder(420.0, div_w_x - 400.0)
        )
        parts.append(S.apply_look(hdr, f"deluge_trench_header_{ny}", S.mat_cryo_white))

    return bd.Compound(children=parts, label="flame_diverter_system")


def _build_drawworks_bunker():
    """Rear (-X) electric hoist drawworks machinery bunker, cable drum & drive motors."""
    parts = []
    cx = 0.5 * (S.DRAWWORKS_X_MIN + S.DRAWWORKS_X_MAX)  # -15250 mm
    len_x = S.DRAWWORKS_X_MAX - S.DRAWWORKS_X_MIN       # 8500 mm
    w_y = 2.0 * S.DRAWWORKS_Y_HALF                      # 13000 mm
    h_base = 1200.0

    # Reinforced concrete equipment pad
    pad = bd.Pos(cx, 0.0, S.PAD_SLAB_H) * bd.Box(
        len_x, w_y, h_base,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    parts.append(S.apply_look(pad, "drawworks_plinth", S.mat_concrete_dark))

    z_deck = S.PAD_SLAB_H + h_base  # 3200 mm

    # Armored steel side blast walls & rear roof housing (leaving front open toward tower cables)
    wall_h = S.DRAWWORKS_Z_TOP - z_deck  # 5300 mm
    for sy, ny in ((-1, "stbd"), (1, "port")):
        side = bd.Pos(cx, sy * (S.DRAWWORKS_Y_HALF - 400.0), z_deck) * bd.Box(
            len_x - 400.0, 600.0, wall_h,
            align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
        )
        parts.append(S.apply_look(side, f"drawworks_wall_{ny}", S.mat_gunmetal_steel))

    rear_wall = bd.Pos(S.DRAWWORKS_X_MIN + 500.0, 0.0, z_deck) * bd.Box(
        600.0, w_y - 1400.0, wall_h,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    parts.append(S.apply_look(rear_wall, "drawworks_wall_rear", S.mat_gunmetal_steel))

    # Sloped blast roof hood over rear half (leaves front hoist drum top visible)
    roof = bd.Pos(cx - 1200.0, 0.0, S.DRAWWORKS_Z_TOP) * bd.Box(
        len_x - 2800.0, w_y - 200.0, 450.0,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    parts.append(S.apply_look(roof, "drawworks_blast_roof", S.mat_dark_steel))

    # Main Grooved Hoist Winch Drum (axis along Y, diameter 3.2 m, length 5.6 m)
    drum_x = cx + 1000.0  # -14250 mm
    drum_z = z_deck + 2200.0  # 5400 mm
    drum = (
        bd.Pos(drum_x, 0.0, drum_z)
        * bd.Rot(90.0, 0.0, 0.0)
        * bd.Cylinder(1550.0, 5600.0)
    )
    parts.append(S.apply_look(drum, "drawworks_winch_drum", S.mat_machined_steel))

    # Heavy drum end flanges
    for sy, ny in ((-1, "stbd"), (1, "port")):
        flange = (
            bd.Pos(drum_x, sy * 2950.0, drum_z)
            * bd.Rot(90.0, 0.0, 0.0)
            * bd.Cylinder(2050.0, 300.0)
        )
        parts.append(S.apply_look(flange, f"drawworks_drum_flange_{ny}", S.mat_safety_accent))

        # Pillow-block bearing pedestals & dual electric drive motor pods on +/-Y ends
        ped = bd.Pos(drum_x, sy * 3650.0, z_deck) * bd.Box(
            2400.0, 900.0, 2600.0,
            align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
        )
        parts.append(S.apply_look(ped, f"drawworks_bearing_pedestal_{ny}", S.mat_dark_steel))

        motor = (
            bd.Pos(drum_x, sy * 4850.0, drum_z)
            * bd.Rot(90.0, 0.0, 0.0)
            * bd.Cylinder(950.0, 1500.0)
        )
        parts.append(S.apply_look(motor, f"drawworks_drive_motor_{ny}", S.mat_gunmetal_steel))

    # Twin redirect sheave pedestals at front edge of bunker feeding cables straight up tower -X face
    for sy, ny in ((-1, "stbd"), (1, "port")):
        y_sh = sy * 2000.0
        sh_x = S.DRAWWORKS_X_MAX - 900.0  # -11900 mm
        frame = bd.Pos(sh_x, y_sh, z_deck) * bd.Box(
            1200.0, 700.0, 1400.0,
            align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
        )
        parts.append(S.apply_look(frame, f"redirect_sheave_base_{ny}", S.mat_dark_steel))
        sheave = (
            bd.Pos(sh_x, y_sh, z_deck + 2150.0)
            * bd.Rot(90.0, 0.0, 0.0)
            * bd.Cylinder(750.0, 350.0)
        )
        parts.append(S.apply_look(sheave, f"redirect_sheave_wheel_{ny}", S.mat_bronze))

    return bd.Compound(children=parts, label="drawworks_bunker")


@model
def pad_foundation():
    """Pad B concrete apron, tower pedestal, flame trench piers, water-cooled diverter, and drawworks."""
    children = [
        _build_pad_apron(),
        _build_tower_pedestal(),
        _build_flame_trench_piers(),
        _build_flame_diverter(),
        _build_drawworks_bunker(),
    ]
    asm = bd.Compound(children=children, label="pad_foundation")
    bb = asm.bounding_box()
    assert abs(bb.min.Z) < 1e-3, f"Expected foundation base on Z=0, got {bb.min.Z}"
    return asm


if __name__ == "__main__":
    pad_foundation()
