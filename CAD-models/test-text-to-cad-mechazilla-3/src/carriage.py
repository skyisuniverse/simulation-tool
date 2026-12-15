"""Mechazilla Translating Carriage Assembly (Open -Y C-Frame Collar).

Wraps the Front (+X), Port (+Y), and Back (-X) faces of the 146 m lattice tower, riding on
all 4 vertical T-section guide rails via 8 precision rail-skate bogies with bronze wear pads.
The Starboard (-Y) side between X = -6.9 m and +6.9 m is deliberately open so the carriage
glides cleanly past the fixed Ship Quick Disconnect (SQD) mounting pedestal over its entire
83.5-meter vertical travel.

Built in world coordinates at its as-built elevation (CARRIAGE_UPPER_Z0 = 112,000 mm).
"""

import math
import build123d as bd
from cad import model

import spec as S


def _make_truss_beam(length, depth, height, num_bays):
    """Build a welded open-web horizontal box-truss girder centered at origin (span along X, depth Y, height Z)."""
    chord_h = 300.0
    z_top = height / 2.0 - chord_h / 2.0
    z_bot = -z_top

    # Top and bottom continuous box chords
    top = bd.Pos(0.0, 0.0, z_top) * bd.Box(length, depth, chord_h)
    bot = bd.Pos(0.0, 0.0, z_bot) * bd.Box(length, depth, chord_h)
    frame = top + bot

    bay_len = (length - 400.0) / num_bays
    post_h = height - 2.0 * chord_h + 60.0
    diag_dx = bay_len
    diag_dz = height - chord_h
    diag_len = math.hypot(diag_dx, diag_dz) - 120.0
    diag_ang = math.degrees(math.atan2(diag_dz, diag_dx))

    # Vertical posts and alternating Warren diagonals on both front/back faces of truss
    x_start = -length / 2.0 + 200.0
    for i in range(num_bays + 1):
        px = x_start + i * bay_len
        post = bd.Pos(px, 0.0, 0.0) * bd.Box(240.0, depth - 80.0, post_h)
        frame = frame + post
        if i < num_bays:
            xm = px + bay_len / 2.0
            sign = 1.0 if (i % 2 == 0) else -1.0
            rot_y = sign * (90.0 - diag_ang)
            diag = (
                bd.Pos(xm, 0.0, 0.0)
                * bd.Rot(0.0, rot_y, 0.0)
                * bd.Box(210.0, depth - 160.0, diag_len)
            )
            frame = frame + diag

    # End closure plates
    for sx in (-1.0, 1.0):
        cap = bd.Pos(sx * (length / 2.0 - 120.0), 0.0, 0.0) * bd.Box(240.0, depth, height)
        frame = frame + cap

    return frame


def _make_rail_bogie_prototype():
    """Machined C-pocket guide bogie clasping a tower T-rail with 20 mm running clearance.

    Built facing +X (tower column is toward -X, carriage bridge is toward +X):
    Tower front rail sits at X_world in [6915, 7580], Y_local in [-270, +270].
    In local coords with origin at X_world = 7620 (front collar inner face):
      - Rail T-head occupies X_local in [-340, -40], Y_local in [-270, +270]
      - Rail web occupies X_local in [-705, -340], Y_local in [-130, +130]
    Bogie pocket wraps around the T-head with >= 20 mm running clearance everywhere.
    """
    h = 1760.0
    # Outer bogie housing block spanning X_local in [-500, 0], Y_local in [-490, +490]
    block = bd.Pos(-250.0, 0.0, 0.0) * bd.Box(500.0, 980.0, h)
    # Cut T-head running cavity: X_local in [-365, -20], Y_local in [-295, +295]
    head_slot = bd.Pos(-192.5, 0.0, 0.0) * bd.Box(345.0, 590.0, h + 100.0)
    # Cut web passage throat: X_local in [-520, -350], Y_local in [-165, +165]
    web_slot = bd.Pos(-435.0, 0.0, 0.0) * bd.Box(170.0, 330.0, h + 100.0)
    housing = block - [head_slot, web_slot]
    return housing


def _make_clevis_pair(z_center):
    """Double-shear horizontal clevis ear pair projecting forward from X=8420 to hinge at X=9100."""
    # Two horizontal lug plates at z_center +- 680 mm (thickness 400 mm -> clear inner pocket +-480 mm!)
    # Ear extends from X = 8420 to X = 9100 + 550 = 9650 mm, width Y = 1100 mm with rounded front nose
    ear_h = 400.0
    ear_r = 550.0
    rect_len = S.ARM_PIVOT_X - 8420.0  # 680 mm
    ear_rect = bd.Pos(8420.0 + rect_len / 2.0, 0.0, 0.0) * bd.Box(rect_len, 2.0 * ear_r, ear_h)
    ear_nose = bd.Pos(S.ARM_PIVOT_X, 0.0, 0.0) * bd.Cylinder(ear_r, ear_h)
    bore = bd.Pos(S.ARM_PIVOT_X, 0.0, 0.0) * bd.Cylinder(242.0, ear_h + 100.0)
    single_ear = (ear_rect + ear_nose) - bore

    top_ear = bd.Pos(0.0, 0.0, z_center + 680.0) * single_ear
    bot_ear = bd.Pos(0.0, 0.0, z_center - 680.0) * single_ear
    return top_ear + bot_ear


def _build_carriage_frame():
    """Welded C-frame carriage structure (upper collar, lower collar, corner spines, bracing, clevises)."""
    parts = []
    collar_h = 1800.0
    x_bridge_c = 8020.0    # Front & Back bridge beams span |X| in [7620, 8420] (depth 800 mm)
    x_bridge_d = 800.0
    y_port_c = 7800.0      # Port side beam spans Y in [7350, 8250] (depth 900 mm, outside 7080 splice collars)
    y_port_d = 900.0

    # Front & Back bridge span along Y: from Y = -6800 (just past stbd pivot/rail) to Y = +7350 (meets port beam)
    bridge_y_min = -6800.0
    bridge_y_max = 7350.0
    bridge_len_y = bridge_y_max - bridge_y_min  # 14150 mm
    bridge_y_mid = 0.5 * (bridge_y_min + bridge_y_max)  # +275 mm

    # Port side beam spans along X: from X = -8420 to +8420 (16840 mm, flush with front & back bridges)
    port_len_x = 2.0 * 8420.0  # 16840 mm

    bridge_proto = _make_truss_beam(bridge_len_y, x_bridge_d, collar_h, num_bays=7)
    port_proto = _make_truss_beam(port_len_x, y_port_d, collar_h, num_bays=8)

    for z_c, cname in ((S.CARRIAGE_UPPER_Z0, "upper"), (S.CARRIAGE_LOWER_Z0, "lower")):
        # Front (+X) bridge collar
        front = bd.Pos(x_bridge_c, bridge_y_mid, z_c) * bd.Rot(0.0, 0.0, 90.0) * bridge_proto
        parts.append(S.apply_look(front, f"carriage_{cname}_bridge_front", S.mat_dark_steel))

        # Back (-X) spine collar
        back = bd.Pos(-x_bridge_c, bridge_y_mid, z_c) * bd.Rot(0.0, 0.0, 90.0) * bridge_proto
        parts.append(S.apply_look(back, f"carriage_{cname}_bridge_back", S.mat_dark_steel))

        # Port (+Y) connecting side truss collar (Starboard -Y stays completely open for SQD bracket!)
        port = bd.Pos(0.0, y_port_c, z_c) * port_proto
        parts.append(S.apply_look(port, f"carriage_{cname}_truss_port", S.mat_dark_steel))

    # --- Vertical Corner Spine Columns & Cross-Bracing between Upper and Lower Collars ---
    span_z = S.CARRIAGE_COLLAR_SPAN_Z - collar_h  # 10200 mm clear between collars (Z = 100900 to 111100)
    z_mid = 0.5 * (S.CARRIAGE_UPPER_Z0 + S.CARRIAGE_LOWER_Z0)  # 106000 mm

    # 4 vertical corner spine box columns linking upper & lower collars cleanly
    for sx, nx in ((-1.0, "back"), (1.0, "front")):
        # Port outer corner column aligned flush with port side collars (Y = 7800)
        p_col = bd.Pos(sx * x_bridge_c, y_port_c, z_mid) * bd.Box(760.0, 860.0, span_z)
        parts.append(S.apply_look(p_col, f"carriage_spine_{nx}_port", S.mat_dark_steel))

        # Starboard corner column sits right behind the starboard pivot/rail
        s_col = bd.Pos(sx * x_bridge_c, -6350.0, z_mid) * bd.Box(760.0, 760.0, span_z)
        parts.append(S.apply_look(s_col, f"carriage_spine_{nx}_stbd", S.mat_dark_steel))

    # Front (+X) and Back (-X) vertical X-bracing frames linking upper & lower collars (fused once, placed twice)
    fb_span_y = 6950.0 - (-6350.0) - 820.0  # 12480 mm
    fb_y_mid = 0.5 * (6950.0 - 6350.0)      # +300 mm
    diag_len_fb = math.hypot(fb_span_y, span_z) - 600.0
    diag_ang_fb = math.degrees(math.atan2(span_z, fb_span_y))
    d1 = bd.Rot(90.0 - diag_ang_fb, 0.0, 0.0) * bd.Box(420.0, 420.0, diag_len_fb)
    d2 = bd.Rot(-(90.0 - diag_ang_fb), 0.0, 0.0) * bd.Box(420.0, 420.0, diag_len_fb)
    mid_tie = bd.Box(460.0, fb_span_y - 100.0, 460.0)
    fb_clip = bd.Box(680.0, fb_span_y - 80.0, span_z - 40.0)
    fb_brace_proto = (d1 + d2 + mid_tie) & fb_clip

    for sx, nx in ((-1.0, "back"), (1.0, "front")):
        br = bd.Pos(sx * x_bridge_c, fb_y_mid, z_mid) * fb_brace_proto
        parts.append(S.apply_look(br, f"carriage_xbrace_{nx}", S.mat_dark_steel))

    # Port (+Y) side vertical X-bracing between upper & lower port collars
    port_span_x = 2.0 * (x_bridge_c - 420.0)  # 15200 mm
    diag_len_p = math.hypot(port_span_x, span_z) - 600.0
    diag_ang_p = math.degrees(math.atan2(span_z, port_span_x))
    pd1 = bd.Rot(0.0, 90.0 - diag_ang_p, 0.0) * bd.Box(420.0, 420.0, diag_len_p)
    pd2 = bd.Rot(0.0, -(90.0 - diag_ang_p), 0.0) * bd.Box(420.0, 420.0, diag_len_p)
    p_mid = bd.Box(port_span_x - 100.0, 460.0, 460.0)
    p_clip = bd.Box(port_span_x - 80.0, 680.0, span_z - 40.0)
    port_brace = bd.Pos(0.0, y_port_c, z_mid) * ((pd1 + pd2 + p_mid) & p_clip)
    parts.append(S.apply_look(port_brace, "carriage_xbrace_port", S.mat_dark_steel))

    # --- 8 Machined Rail Guide Bogies (4 upper, 4 lower) ---
    bogie_proto = _make_rail_bogie_prototype()
    for z_c, cname in ((S.CARRIAGE_UPPER_Z0, "upper"), (S.CARRIAGE_LOWER_Z0, "lower")):
        for sx, nx in ((-1.0, "back"), (1.0, "front")):
            rot_z = 0.0 if sx > 0 else 180.0
            for sy, ny in ((-1.0, "stbd"), (1.0, "port")):
                bg = (
                    bd.Pos(sx * 7620.0, sy * S.TOWER_HALF, z_c)
                    * bd.Rot(0.0, 0.0, rot_z)
                    * bogie_proto
                )
                parts.append(S.apply_look(bg, f"rail_bogie_{cname}_{nx}_{ny}", S.mat_gunmetal_steel))

                # Bronze wear cap accents mounted cleanly on the solid bogie side walls (outside +-295 rail slot!)
                for dy_cap, cap_s in ((-390.0, "a"), (390.0, "b")):
                    pad = bd.Pos(sx * 7370.0, sy * S.TOWER_HALF + dy_cap, z_c + 905.0) * bd.Box(440.0, 180.0, 45.0)
                    parts.append(S.apply_look(pad, f"rail_wear_cap_{cname}_{nx}_{ny}_{cap_s}", S.mat_bronze))

    # --- Double-Shear Chopstick Hinge Clevises & Forged Kingpins (Port & Starboard, Upper & Lower) ---
    for sy, ny in ((-1.0, "stbd"), (1.0, "port")):
        py = sy * S.ARM_PIVOT_Y
        for z_c, cname in ((S.CARRIAGE_UPPER_Z0, "upper"), (S.CARRIAGE_LOWER_Z0, "lower")):
            clevis = bd.Pos(0.0, py, 0.0) * _make_clevis_pair(z_c)
            parts.append(S.apply_look(clevis, f"chopstick_clevis_{cname}_{ny}", S.mat_dark_steel))

            # Forged stainless vertical hinge kingpin passing through both ears & arm knuckle bore (R=240 < R_bore=260)
            pin = bd.Pos(S.ARM_PIVOT_X, py, z_c) * bd.Cylinder(240.0, 1960.0)
            parts.append(S.apply_look(pin, f"chopstick_kingpin_{cname}_{ny}", S.mat_machined_steel))

            # Top & bottom machined retention caps on kingpin
            for sz, cap_name in ((-1.0, "bot"), (1.0, "top")):
                cap = bd.Pos(S.ARM_PIVOT_X, py, z_c + sz * 1010.0) * bd.Cylinder(320.0, 60.0)
                parts.append(S.apply_look(cap, f"kingpin_cap_{cname}_{ny}_{cap_name}", S.mat_bronze))

    return bd.Compound(children=parts, label="carriage_chassis")


def _build_carriage_hoist_and_hydraulics():
    """Top hoist pulley sheave assemblies & hydraulic arm-swing actuator mounts."""
    parts = []
    z_top = S.CARRIAGE_UPPER_Z0 + 900.0  # 112900 mm (top face of upper collar)

    # 4 heavy hoist pulley sheaves perched on the upper front (+X) & back (-X) bridges (visible in Image 1 right!)
    axle_bore = bd.Rot(90.0, 0.0, 0.0) * bd.Cylinder(226.0, 1200.0)
    cheek_proto = (
        bd.Box(1300.0, 140.0, 1650.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
        - bd.Pos(0.0, 0.0, 1150.0) * axle_bore
    )
    wheel_proto = bd.Rot(90.0, 0.0, 0.0) * (bd.Cylinder(880.0, 440.0) - bd.Cylinder(226.0, 600.0))

    for sx, nx in ((-1.0, "back"), (1.0, "front")):
        bx = sx * 8020.0
        for sy, ny in ((-1.0, "stbd"), (1.0, "port")):
            by = sy * 4400.0
            # Twin steel cheek support brackets sitting flush on top of upper collar (bored for axle)
            for dy, ck in ((-320.0, "a"), (320.0, "b")):
                cheek = bd.Pos(bx, by + dy, z_top) * cheek_proto
                parts.append(S.apply_look(cheek, f"hoist_sheave_cheek_{nx}_{ny}_{ck}", S.mat_dark_steel))

            # Large grooved steel pulley wheel between the cheeks (R = 880 mm, bored for axle)
            wheel = bd.Pos(bx, by, z_top + 1150.0) * wheel_proto
            parts.append(S.apply_look(wheel, f"hoist_sheave_wheel_{nx}_{ny}", S.mat_machined_steel))

            # Central axle hub passing cleanly through bored cheeks & wheel (R = 220 < 226)
            axle = (
                bd.Pos(bx, by, z_top + 1150.0)
                * bd.Rot(90.0, 0.0, 0.0)
                * bd.Cylinder(220.0, 860.0)
            )
            parts.append(S.apply_look(axle, f"hoist_sheave_axle_{nx}_{ny}", S.mat_bronze))

    # Twin hydraulic swing drive manifolds & accumulator cylinders mounted cleanly on the front bridge face
    for sy, ny in ((-1.0, "stbd"), (1.0, "port")):
        # Hydraulic power unit / accumulator pack tucked cleanly inside the front bridge center span
        hpu = bd.Pos(8420.0, sy * 2200.0, S.CARRIAGE_UPPER_Z0) * bd.Box(
            750.0, 1800.0, 1300.0,
            align=(bd.Align.MIN, bd.Align.CENTER, bd.Align.CENTER),
        )
        parts.append(S.apply_look(hpu, f"hydraulic_power_pack_{ny}", S.mat_gunmetal_steel))

        # Heavy hydraulic swing cylinder barrel pointing outward from center toward each arm pivot
        cyl_barrel = (
            bd.Pos(8780.0, sy * 3800.0, S.CARRIAGE_UPPER_Z0 - 200.0)
            * bd.Rot(90.0, 0.0, 0.0)
            * bd.Cylinder(260.0, 1350.0)
        )
        parts.append(S.apply_look(cyl_barrel, f"swing_actuator_cylinder_{ny}", S.mat_safety_accent))

    return bd.Compound(children=parts, label="carriage_hoist_hydraulics")


@model
def carriage():
    """Mechazilla translating carriage collar assembly (as-built at Z_upper = 112.0 m)."""
    children = [
        _build_carriage_frame(),
        _build_carriage_hoist_and_hydraulics(),
    ]
    asm = bd.Compound(children=children, label="carriage")
    return asm


if __name__ == "__main__":
    carriage()
