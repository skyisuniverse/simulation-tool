"""Mechazilla Gen-2 Shorter Low-Inertia Chopstick Catch/Stack Arms & Translating Catch Trolleys.

Built in their exact as-built parallel-catch coordinates (at Z = 78.0 m, arm angle = 0 deg):
- chopstick_port / chopstick_starboard:
  * Monolithic welded hinge knuckle barrel (Ø 1260 OD, Ø 650 bore) + angled root elbow
  * Shorter, stiffer Gen-2 tapered steel box-truss boom (22.6 m pivot-to-tip)
  * 12 hydraulic/elastomer shock-absorber damper canisters supporting a continuous machined catch rail
  * Aerodynamic tapered nose fairing, safety-yellow guide bumper & tip LiDAR catch sensor pod
- catch_trolley_port / catch_trolley_starboard:
  * Translating catch-pin saddle carriages riding cleanly atop each arm's catch rail (+/-2.4 m travel)
"""

import build123d as bd
from cad import model

from lib import dims as D
from lib import materials as M
from lib.truss import strut_between


def _bottom_chord_z(x):
    """Linearly tapered bottom chord centerline Z along the Gen-2 chopstick boom."""
    x0, x1 = 12400.0, 29800.0
    z0, z1 = D.ARM_PIVOT_Z - 1450.0, D.ARM_PIVOT_Z - 150.0  # 76,550 -> 77,850 mm
    t = max(0.0, min(1.0, (x - x0) / (x1 - x0)))
    return z0 + t * (z1 - z0)


def _build_chopstick(side_sign, label):
    """Build either Port (side_sign=+1) or Starboard (side_sign=-1) Gen-2 Chopstick Arm."""
    parts = []
    px = D.ARM_PIVOT_X          # 7,600 mm
    py = side_sign * D.ARM_PIVOT_Y  # +/-6,050 mm
    pz = D.ARM_PIVOT_Z          # 78,000 mm
    ry = side_sign * D.ARM_RAIL_Y   # +/-5,100 mm (main arm & catch rail centerline)

    knuckle_r = D.ARM_KNUCKLE_OD / 2.0      # 630 mm
    knuckle_bore_r = D.ARM_KNUCKLE_BORE / 2.0  # 325 mm
    knuckle_h = D.ARM_KNUCKLE_H             # 3,400 mm (Z in [76300, 79700])
    z_kn_bot = pz - knuckle_h / 2.0         # 76,300 mm

    # 1. Monolithic welded Hinge Knuckle Barrel + Angled Root Transition Elbow (X = 7600..12400)
    # Build barrel and lofted/extruded elbow, fuse them, then cut the precision Ø 650 mm pivot bore!
    barrel = bd.Pos(px, py, z_kn_bot) * bd.Cylinder(
        radius=knuckle_r,
        height=knuckle_h,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )

    # Plan-view polygon for angled root transition from pivot (7600, +/-6050) to boom start (12400, +/-5100)
    # Keep outer edge strictly inside R <= 620 mm near hinge so +48 deg swing clears carriage rear step X=6900!
    y_out_0 = py + side_sign * 420.0
    y_in_0 = py - side_sign * 460.0
    y_out_1 = ry + side_sign * 440.0
    y_in_1 = ry - side_sign * 440.0
    elbow_pts = [
        (px + 200.0, y_in_0),
        (12400.0, y_in_1),
        (12400.0, y_out_1),
        (px + 200.0, y_out_0),
    ]
    if side_sign < 0:
        elbow_pts = list(reversed(elbow_pts))
    elbow_face = bd.Face(bd.Wire.make_polygon([bd.Vector(x, y, 0) for x, y in elbow_pts], close=True))
    # Height of root transition matches chord envelope Z in [76350, 79480]
    elbow = bd.Pos(0, 0, pz - 1650.0) * bd.extrude(elbow_face, amount=3130.0, dir=(0, 0, 1))

    bore_cut = bd.Pos(px, py, z_kn_bot - 50.0) * bd.Cylinder(
        radius=knuckle_bore_r,
        height=knuckle_h + 100.0,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    root_weldment = (barrel + elbow) - bore_cut
    root_weldment.label = f"{label}_root_knuckle_elbow"
    M.apply_look(root_weldment, M.arm_structural_steel())
    parts.append(root_weldment)

    # 2. Gen-2 Tapered Structural Steel Box-Truss Main Boom (X = 12400..29800, centered on Y = ry)
    x_start, x_end = 12400.0, 29800.0
    boom_w = 860.0
    top_chord_z0 = pz + 1060.0  # 79,060 mm
    top_chord_h = 420.0         # top face at 79,480 mm

    top_chord = bd.Pos(x_start, ry, top_chord_z0) * bd.Box(
        x_end - x_start,
        boom_w,
        top_chord_h,
        align=(bd.Align.MIN, bd.Align.CENTER, bd.Align.MIN),
    )
    top_chord.label = f"{label}_top_chord"
    M.apply_look(top_chord, M.arm_structural_steel())
    parts.append(top_chord)

    # Tapered bottom chord (extruded profile in XZ plane, width = boom_w along Y)
    bc_h = 400.0
    z_bc_start = _bottom_chord_z(x_start)
    z_bc_end = _bottom_chord_z(x_end)
    bc_pts = [
        (x_start, z_bc_start - bc_h / 2.0),
        (x_end, z_bc_end - bc_h / 2.0),
        (x_end, z_bc_end + bc_h / 2.0),
        (x_start, z_bc_start + bc_h / 2.0),
    ]
    bc_face = bd.Plane.XZ * bd.Face(
        bd.Wire.make_polygon([bd.Vector(x, z, 0) for x, z in bc_pts], close=True)
    )
    bot_chord = bd.Pos(0, ry - boom_w / 2.0, 0) * bd.extrude(bc_face, amount=boom_w, dir=(0, 1, 0))
    bot_chord.label = f"{label}_bottom_chord"
    M.apply_look(bot_chord, M.arm_structural_steel())
    parts.append(bot_chord)

    # 7-Bay Warren-truss diagonal web struts on BOTH inner & outer side planes of the boom
    # (sleeker, fewer-bay Tower 2 Gen-2 truss silhouette with zero chord/strut overlaps!)
    n_bays = 7
    bay_dx = (x_end - x_start) / n_bays
    strut_r = 115.0
    y_planes = (("in", ry - side_sign * 305.0), ("out", ry + side_sign * 305.0))
    for w_tag, wy in y_planes:
        for b in range(n_bays):
            xa = x_start + b * bay_dx + 140.0
            xb = x_start + (b + 1) * bay_dx - 140.0
            za_bot = _bottom_chord_z(xa) + bc_h / 2.0 + 30.0
            zb_bot = _bottom_chord_z(xb) + bc_h / 2.0 + 30.0
            z_top = top_chord_z0 - 30.0
            if b % 2 == 0:
                p1, p2 = (xa, wy, za_bot), (xb, wy, z_top)
            else:
                p1, p2 = (xa, wy, z_top), (xb, wy, zb_bot)
            # Compute slope-aware end trim so cylindrical strut ends never graze chords even at narrow tip
            dx_s = p2[0] - p1[0]
            dz_s = abs(p2[2] - p1[2])
            seg_len = (dx_s * dx_s + dz_s * dz_s) ** 0.5
            sin_a = max(0.25, dz_s / seg_len)
            end_trim = strut_r / sin_a + 45.0
            st = strut_between(p1, p2, radius=strut_r, trim_start=end_trim, trim_end=end_trim)
            st.label = f"{label}_web_{w_tag}_{b + 1}"
            M.apply_look(st, M.tower_steel())
            parts.append(st)

    # Internal transverse stiffener diaphragms at every 2nd bay node (strictly between inner & outer webs)
    for b in (1, 3, 5):
        xb = x_start + b * bay_dx
        zb = _bottom_chord_z(xb) + bc_h / 2.0 + 20.0
        dia_h = (top_chord_z0 - 20.0) - zb
        dia = bd.Pos(xb, ry, zb) * bd.Box(
            200.0,
            340.0,
            dia_h,
            align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
        )
        dia.label = f"{label}_diaphragm_{b}"
        M.apply_look(dia, M.dark_armor_steel())
        parts.append(dia)

    # 3. Tapered Nose Fairing, Safety-Yellow Bumper & Optical/LiDAR Catch Sensor Pod (X = 29800..30600)
    z_nose_bot_0 = z_bc_end - bc_h / 2.0
    z_nose_top_0 = top_chord_z0 + top_chord_h
    nose_pts = [
        (x_end, z_nose_bot_0),
        (D.ARM_TIP_X + 200.0, z_nose_bot_0 + 420.0),
        (D.ARM_TIP_X + 200.0, z_nose_top_0 - 180.0),
        (x_end, z_nose_top_0),
    ]
    nose_face = bd.Plane.XZ * bd.Face(
        bd.Wire.make_polygon([bd.Vector(x, z, 0) for x, z in nose_pts], close=True)
    )
    nose_cap = bd.Pos(0, ry - boom_w / 2.0, 0) * bd.extrude(nose_face, amount=boom_w, dir=(0, 1, 0))
    nose_cap.label = f"{label}_nose_fairing"
    M.apply_look(nose_cap, M.dark_armor_steel())
    parts.append(nose_cap)

    # Safety-yellow tip alignment bumper & forward LiDAR sensor pod
    tip_bumper = bd.Pos(D.ARM_TIP_X + 200.0, ry, z_nose_bot_0 + 480.0) * bd.Box(
        180.0,
        720.0,
        (z_nose_top_0 - 240.0) - (z_nose_bot_0 + 480.0),
        align=(bd.Align.MIN, bd.Align.CENTER, bd.Align.MIN),
    )
    tip_bumper.label = f"{label}_tip_bumper"
    M.apply_look(tip_bumper, M.safety_yellow())
    parts.append(tip_bumper)

    # 4. Top Shock-Absorbing Catch Rail & 12 Hydraulic/Elastomer Damper Canisters (X = 13200..28600)
    damper_z0 = top_chord_z0 + top_chord_h  # 79,480 mm
    damper_h = 150.0                        # Z = 79480..79630 mm
    rail_z0 = damper_z0 + damper_h          # 79,630 mm
    rail_h = D.ARM_RAIL_TOP_Z - rail_z0     # 120 mm -> exact top at 79,750 mm!

    damper_proto = bd.Cylinder(
        radius=165.0,
        height=damper_h,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    M.apply_look(damper_proto, M.actuator_housing())

    n_dampers = 12
    for i in range(n_dampers):
        dx = D.ARM_RAIL_X0 + 400.0 + i * ((D.ARM_RAIL_X1 - D.ARM_RAIL_X0 - 800.0) / (n_dampers - 1))
        dp = bd.Pos(dx, ry, damper_z0) * damper_proto
        dp.label = f"{label}_shock_damper_{i + 1:02d}"
        parts.append(dp)

    catch_rail = bd.Pos(D.ARM_RAIL_X0, ry, rail_z0) * bd.Box(
        D.ARM_RAIL_X1 - D.ARM_RAIL_X0,
        D.ARM_RAIL_WIDTH,
        rail_h,
        align=(bd.Align.MIN, bd.Align.CENTER, bd.Align.MIN),
    )
    catch_rail.label = f"{label}_catch_rail"
    M.apply_look(catch_rail, M.machined_rail_steel())
    parts.append(catch_rail)

    # Inward rocket-facing soft-contact yellow alignment rub-rail (clears 9.0 m Starship skin Y=+/-4500 by 100 mm!)
    y_rub = ry - side_sign * (boom_w / 2.0 + 35.0)  # +/-4635 mm (width 70 -> inner face +/-4600 mm)
    rub_rail = bd.Pos(16200.0, y_rub, top_chord_z0 + 80.0) * bd.Box(
        10600.0,
        70.0,
        260.0,
        align=(bd.Align.MIN, bd.Align.CENTER, bd.Align.MIN),
    )
    rub_rail.label = f"{label}_guide_rub_rail"
    M.apply_look(rub_rail, M.safety_yellow())
    parts.append(rub_rail)

    return bd.Compound(children=parts, label=label)


def _build_catch_trolley(side_sign, label):
    """Build translating shock-damped Catch Pin Trolley riding atop the chopstick catch rail."""
    parts = []
    cx = D.TROLLEY_CENTER_X      # 21,500 mm (directly over Starship centerline)
    ry = side_sign * D.ARM_RAIL_Y  # +/-5,100 mm
    z_base = D.TROLLEY_BASE_Z    # 79,775 mm (25 mm air clearance above catch rail top 79,750)
    t_len = D.TROLLEY_LENGTH     # 4,200 mm

    # Main heavy steel trolley saddle deck (Z = 79775..80295, width 880 mm)
    deck_h = 520.0
    deck = bd.Pos(cx, ry, z_base) * bd.Box(
        t_len,
        880.0,
        deck_h,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    deck.label = f"{label}_saddle_deck"
    M.apply_look(deck, M.dark_armor_steel())
    parts.append(deck)

    # Side rail-keeper cheek skirts straddling the catch rail with 35 mm lateral air gap
    # Rail Y in [+/-4850, +/-5350], Z in [79630, 79750]; cheeks sit outside at +/-285..+/-440 from ry
    cheek_proto = bd.Box(t_len - 300.0, 145.0, 210.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MAX))
    M.apply_look(cheek_proto, M.arm_structural_steel())
    for cside, dy in (("in", -side_sign * 365.0), ("out", side_sign * 365.0)):
        ck = bd.Pos(cx, ry + dy, z_base) * cheek_proto
        ck.label = f"{label}_rail_keeper_{cside}"
        parts.append(ck)

    # Twin sloped V-cradle Catch-Pin Capture Ramps with safety-yellow impact cushions on top
    z_deck_top = z_base + deck_h  # 80,295 mm
    ramp_pts = [
        (-1950.0, 0.0),
        (-650.0, 0.0),
        (-650.0, 320.0),
        (-1450.0, 780.0),
        (-1950.0, 780.0),
    ]
    ramp_face_a = bd.Plane.XZ * bd.Face(
        bd.Wire.make_polygon([bd.Vector(x, z, 0) for x, z in ramp_pts], close=True)
    )
    ramp_a = bd.Pos(cx, ry - 360.0, z_deck_top) * bd.extrude(ramp_face_a, amount=720.0, dir=(0, 1, 0))
    ramp_a.label = f"{label}_catch_horn_aft"
    M.apply_look(ramp_a, M.arm_structural_steel())
    parts.append(ramp_a)

    ramp_pts_b = [(-x, z) for x, z in reversed(ramp_pts)]
    ramp_face_b = bd.Plane.XZ * bd.Face(
        bd.Wire.make_polygon([bd.Vector(x, z, 0) for x, z in ramp_pts_b], close=True)
    )
    ramp_b = bd.Pos(cx, ry - 360.0, z_deck_top) * bd.extrude(ramp_face_b, amount=720.0, dir=(0, 1, 0))
    ramp_b.label = f"{label}_catch_horn_fwd"
    M.apply_look(ramp_b, M.arm_structural_steel())
    parts.append(ramp_b)

    # Central elastomeric safety-yellow Booster Catch-Pin Seat Pad right between the twin ramps
    pad = bd.Pos(cx, ry, z_deck_top) * bd.Box(
        1260.0,
        740.0,
        240.0,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    pad.label = f"{label}_pin_cushion_pad"
    M.apply_look(pad, M.safety_yellow())
    parts.append(pad)

    return bd.Compound(children=parts, label=label)


@model
def chopstick_port():
    """Port (+Y) Mechazilla Gen-2 shorter, low-inertia chopstick catch/stack arm."""
    return _build_chopstick(1.0, "chopstick_port")


@model
def chopstick_starboard():
    """Starboard (-Y) Mechazilla Gen-2 shorter, low-inertia chopstick catch/stack arm."""
    return _build_chopstick(-1.0, "chopstick_starboard")


@model
def catch_trolley_port():
    """Port (+Y) translating booster catch-pin trolley."""
    return _build_catch_trolley(1.0, "catch_trolley_port")


@model
def catch_trolley_starboard():
    """Starboard (-Y) translating booster catch-pin trolley."""
    return _build_catch_trolley(-1.0, "catch_trolley_starboard")


if __name__ == "__main__":
    chopstick_port()
    chopstick_starboard()
    catch_trolley_port()
    catch_trolley_starboard()
