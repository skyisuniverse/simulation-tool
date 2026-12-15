"""Latest-Generation V2 Chopstick Catch & Lift Arms (Port & Starboard).

Features the iconic deep tapered space-truss silhouette seen on Starbase Tower 2 / Pad B:
- Upper & lower forged hinge knuckles straddling the 12 m vertical carriage kingpin axis
- Deep triangular compression knee-brace haunch transitioning into a stiff cantilevered outer boom
- Double-plane 3D Warren/Pratt welded steel space truss (inboard plane offset to yield an exact
  9.4 m catch gap around the 9.0 m Starship / Super Heavy fuselage when closed!)
- Twin brushed-stainless top linear catch-trolley rails
- Inboard rubberized shock-absorbing catch bumper rail & angled guide cheek
- Nose tip radar/LiDAR guidance pod and cushioned end bumper.

Built in arm-local coordinates with origin (0, 0, 0) at the upper hinge pin axis,
+X extending outward toward the OLM catch zone, +Z up.
"""

import math
import build123d as bd
from cad import model

import spec as S


def _make_strut(p1, p2, width, height=None):
    """Build a rectangular or cylindrical structural member connecting 3D points p1 -> p2."""
    dx = p2[0] - p1[0]
    dy = p2[1] - p1[1]
    dz = p2[2] - p1[2]
    length = math.sqrt(dx * dx + dy * dy + dz * dz)
    if length < 1e-3:
        raise ValueError("Zero-length strut")

    # Local Z along p1 -> p2
    uz = bd.Vector(dx / length, dy / length, dz / length)
    ref = bd.Vector(0, 1, 0) if abs(uz.Y) < 0.9 else bd.Vector(1, 0, 0)
    ux = ref.cross(uz).normalized()
    uy = uz.cross(ux).normalized()

    plane = bd.Plane(
        origin=bd.Vector(0.5 * (p1[0] + p2[0]), 0.5 * (p1[1] + p2[1]), 0.5 * (p1[2] + p2[2])),
        x_dir=ux,
        z_dir=uz,
    )
    if height is None:
        # Circular tubular steel member (radius = width / 2)
        return bd.Location(plane) * bd.Cylinder(width / 2.0, length)
    return bd.Location(plane) * bd.Box(width, height, length)


def _build_chopstick(side_sign, label_prefix):
    """Build one V2 Chopstick arm. side_sign = +1 for Port (+Y), -1 for Starboard (-Y)."""
    parts = []
    # Inboard truss plane is shifted toward the rocket centerline (Y = 0 in world):
    # Port (+1): inboard is -Y (-1400 mm); Starboard (-1): inboard is +Y (+1400 mm)
    y_out = 0.0
    y_in = -side_sign * S.ARM_INBOARD_SPAN_Y  # -1400 for Port, +1400 for Starboard
    y_mid = 0.5 * (y_out + y_in)

    z_top = 560.0       # Centerline of upper box chord (480 mm tall -> top at Z = +800 mm!)
    z_low_root = -S.CARRIAGE_COLLAR_SPAN_Z  # -12000 mm (coaxial with lower carriage hinge!)
    z_knee = -S.ARM_OUTER_DEPTH_Z           # -3600 mm at X = 10800 mm

    # --- 1. Welded Monolithic Space-Truss Girder (fused cleanly into one structural steel Solid) ---
    # Upper & Lower Forged Hinge Knuckles at X = 0, Y = 0 (fit inside +-480 mm clevis pocket with 40 mm clearance)
    knuckle_h = 880.0
    knuckle_r = 560.0
    bore_r = 260.0  # Clears 240 mm carriage kingpin by 20 mm radially!

    def _hinge_eye(z_c):
        eye = bd.Pos(0.0, 0.0, z_c) * bd.Cylinder(knuckle_r, knuckle_h)
        shank = bd.Pos(680.0, 0.0, z_c) * bd.Box(1360.0, 860.0, knuckle_h)
        return eye + shank

    truss = _hinge_eye(0.0) + _hinge_eye(z_low_root)

    # Root Crosshead Box Girders at X = 1200 mm transferring loads from hinge knuckles (Y=0) to inboard plane (Y_in)
    x_root = 1200.0
    truss = truss + bd.Pos(x_root, y_mid, 0.0) * bd.Box(680.0, S.ARM_INBOARD_SPAN_Y + 460.0, 920.0)
    truss = truss + bd.Pos(x_root, y_mid, z_low_root) * bd.Box(680.0, S.ARM_INBOARD_SPAN_Y + 460.0, 920.0)
    # Angled root hip strut connecting hinge eye directly to inboard root corner
    truss = truss + _make_strut((250.0, 0.0, 0.0), (1400.0, y_in, 0.0), 460.0, 560.0)
    truss = truss + _make_strut((250.0, 0.0, z_low_root), (1400.0, y_in, z_low_root), 460.0, 560.0)

    # Node stations along X from root (1200) -> knee (10800) -> outer boom (21600) -> tapered tip (24200)
    stations = [
        (1200.0, z_low_root),          # 0: Lower hinge root (-12000)
        (4400.0, -9200.0),             # 1: Haunch bay 1
        (7600.0, -6400.0),             # 2: Haunch bay 2
        (S.ARM_KNEE_X, z_knee),        # 3: Knee node (10800, -3600)
        (13500.0, -3500.0),            # 4: Outer boom bay 1
        (16200.0, -3400.0),            # 5: Outer boom bay 2
        (18900.0, -3250.0),            # 6: Outer boom bay 3
        (21600.0, -3050.0),            # 7: Outer boom end
        (S.ARM_LENGTH, -900.0),        # 8: Tapered nose tip (24200, -900)
    ]

    # Build BOTH parallel truss planes (outboard at y_out, inboard at y_in)
    for y_plane in (y_out, y_in):
        # Continuous heavy top box-girder chord (Z = +320 to +800 mm)
        top_chord = bd.Pos(0.5 * (x_root + S.ARM_LENGTH), y_plane, z_top) * bd.Box(
            S.ARM_LENGTH - x_root, 440.0, 480.0
        )
        truss = truss + top_chord

        # Lower chord segments (massive diagonal compression knee brace + cantilevered lower boom + tip taper)
        for i in range(len(stations) - 1):
            x1, z1 = stations[i]
            x2, z2 = stations[i + 1]
            # Extra-heavy box/tube chord along deep haunch (bays 0..2), slightly lighter outward
            chord_d = 460.0 if i < 3 else 380.0
            truss = truss + _make_strut((x1, y_plane, z1), (x2, y_plane, z2), chord_d)

        # Vertical posts and alternating Warren diagonals between top chord & lower chord
        for i, (xi, zi) in enumerate(stations):
            post_d = 380.0 if i <= 3 else 300.0
            truss = truss + _make_strut((xi, y_plane, zi), (xi, y_plane, z_top), post_d)

            if i < len(stations) - 1:
                xn, zn = stations[i + 1]
                # Alternating compression/tension diagonals matching Image 1 right & Image 3
                if i % 2 == 0:
                    p_a, p_b = (xi, y_plane, zi), (xn, y_plane, z_top)
                else:
                    p_a, p_b = (xi, y_plane, z_top), (xn, y_plane, zn)
                diag_d = 340.0 if i < 3 else 270.0
                truss = truss + _make_strut(p_a, p_b, diag_d)

    # Transverse Lateral Cross-Ties & Bottom Bracing linking the outboard & inboard truss planes
    for i, (xi, zi) in enumerate(stations):
        # Top deck cross-beam every station (flush beneath top rail plane Z = +800)
        if i > 0:
            truss = truss + bd.Pos(xi, y_mid, z_top) * bd.Box(340.0, S.ARM_INBOARD_SPAN_Y, 420.0)
            # Bottom chord lateral cross-tie
            truss = truss + _make_strut((xi, y_out, zi), (xi, y_in, zi), 280.0)
        # Diagonal lateral plan bracing on top deck & bottom plane between consecutive stations
        if i < len(stations) - 1:
            xn, zn = stations[i + 1]
            truss = truss + _make_strut((xi, y_out, z_top), (xn, y_in, z_top), 210.0)
            truss = truss + _make_strut((xi, y_in, zi), (xn, y_out, zn), 210.0)

    # Clean nose tip vertical bulkhead closure plate
    truss = truss + bd.Pos(S.ARM_LENGTH - 120.0, y_mid, -150.0) * bd.Box(
        240.0, S.ARM_INBOARD_SPAN_Y + 440.0, 1900.0
    )

    # Bore clean hinge pin holes through upper & lower knuckles and flush-trim nose cap at X = ARM_LENGTH
    bore_upper = bd.Pos(0.0, 0.0, 0.0) * bd.Cylinder(bore_r, knuckle_h + 200.0)
    bore_lower = bd.Pos(0.0, 0.0, z_low_root) * bd.Cylinder(bore_r, knuckle_h + 200.0)
    nose_trim = bd.Pos(S.ARM_LENGTH + 500.0, y_mid, 0.0) * bd.Box(1000.0, 4000.0, 6000.0)
    truss = truss - [bore_upper, bore_lower, nose_trim]
    parts.append(S.apply_look(truss, f"{label_prefix}_truss_girder", S.mat_dark_steel))

    # --- 2. Twin Brushed-Stainless Top Linear Catch-Trolley Rails (Z = +800 to +1350 mm) ---
    # Running from X = 4200 to X = 23200 mm directly on top of both upper chords (clears tip camera mast!)
    rail_x0 = 4200.0
    rail_x1 = 23200.0
    rail_len = rail_x1 - rail_x0
    rail_xm = 0.5 * (rail_x0 + rail_x1)
    # Inverted-T / flat-top precision linear rail profile (base 320 mm, top head 260 mm, height 550 mm)
    rail_pts = [
        (-160.0, 0.0), (160.0, 0.0),
        (160.0, 180.0), (105.0, 180.0),
        (105.0, 370.0), (135.0, 370.0),
        (135.0, 550.0), (-135.0, 550.0),
        (-135.0, 370.0), (-105.0, 370.0),
        (-105.0, 180.0), (-160.0, 180.0),
    ]
    rail_face = bd.Face(bd.Wire.make_polygon([bd.Vector(0.0, p[0], p[1]) for p in rail_pts], close=True))
    rail_proto = bd.extrude(rail_face, amount=rail_len, dir=(1, 0, 0))

    for y_r, rname in ((y_out, "outboard"), (y_in, "inboard")):
        r_inst = bd.Pos(rail_x0, y_r, S.ARM_TOP_CHORD_Z) * rail_proto
        parts.append(S.apply_look(r_inst, f"{label_prefix}_trolley_rail_{rname}", S.mat_machined_steel))

        # Hydraulic trolley drive end-stops at both ends of each track
        for xe, ename in ((rail_x0 - 260.0, "rear"), (rail_x1 + 260.0, "front")):
            stop = bd.Pos(xe, y_r, S.ARM_TOP_CHORD_Z) * bd.Box(
                420.0, 340.0, 520.0,
                align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
            )
            parts.append(S.apply_look(stop, f"{label_prefix}_rail_stop_{rname}_{ename}", S.mat_safety_accent))

    # --- 3. Inboard Shock-Absorbing Catch Cushion Rail & Angled Fuselage Bumper ---
    # Mounted cleanly on the rocket-facing inboard face of the inboard top chord (clear of +-220 chord half-w)
    # Inner face reaches Y_local = -side_sign * (1400 + 360) -> world Y = +-(6200 - 1760) -> wait:
    # Let's keep inner face at Y_local = -side_sign * 1560 mm -> world Y = +-(6200 - 1560) = +-4640 mm (9.28 m gap!)
    y_bumper_base = y_in - side_sign * 225.0  # Flush outside the 440 mm top chord (which ends at +-220)
    bumper_len = 16200.0
    bumper_xm = 15200.0
    backing = bd.Pos(bumper_xm, y_bumper_base - side_sign * 55.0, z_top) * bd.Box(
        bumper_len, 110.0, 520.0
    )
    parts.append(S.apply_look(backing, f"{label_prefix}_bumper_carrier", S.mat_gunmetal_steel))

    cushion = bd.Pos(bumper_xm, y_bumper_base - side_sign * 145.0, z_top) * bd.Box(
        bumper_len - 200.0, 70.0, 440.0
    )
    parts.append(S.apply_look(cushion, f"{label_prefix}_catch_cushion_pad", S.mat_rubber))

    # --- 4. Tip Radar/LiDAR Guidance Pod & Optical Catch Camera Mast ---
    pod = bd.Pos(S.ARM_LENGTH + 15.0, y_mid, 100.0) * bd.Box(
        520.0, 960.0, 720.0,
        align=(bd.Align.MIN, bd.Align.CENTER, bd.Align.CENTER),
    )
    parts.append(S.apply_look(pod, f"{label_prefix}_guidance_sensor_pod", S.mat_cryo_white))

    # Optical camera/LiDAR mast turret perched atop the nose bulkhead
    cam_mast = bd.Pos(S.ARM_LENGTH - 120.0, y_out, S.ARM_TOP_CHORD_Z) * bd.Cylinder(
        110.0, 950.0,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    parts.append(S.apply_look(cam_mast, f"{label_prefix}_catch_camera_mast", S.mat_machined_steel))

    cam_head = bd.Pos(S.ARM_LENGTH - 120.0, y_out, S.ARM_TOP_CHORD_Z + 950.0) * bd.Box(
        340.0, 280.0, 240.0,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    parts.append(S.apply_look(cam_head, f"{label_prefix}_catch_camera_head", S.mat_dark_steel))

    return bd.Compound(children=parts, label=label_prefix)


@model
def chopstick_port():
    """Port (+Y) latest-generation V2 Chopstick catch & lift arm."""
    return _build_chopstick(+1.0, "chopstick_port")


@model
def chopstick_starboard():
    """Starboard (-Y) latest-generation V2 Chopstick catch & lift arm."""
    return _build_chopstick(-1.0, "chopstick_starboard")


if __name__ == "__main__":
    chopstick_port()
    chopstick_starboard()
