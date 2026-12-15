"""Ship Quick Disconnect (SQD) Swing Arm & Cantilevered Tower Mounting Pedestal.

Two child models compose the articulated SQD mechanism:
1. `sqd_mount`: Fixed cantilevered black-steel triangular truss bracket mounted on the
   tower's Starboard (-Y) face between Z = 83.0 m and Z = 90.75 m, cleanly inside the
   carriage's open -Y passage window (X in [-1.0 m, +4.8 m], >2.3 m clear of carriage).
2. `sqd_swing_arm`: 17.3 m pivoting open-truss swing boom with insulated LOX/CH4 cryogenic
   transfer lines, flexible bellows manifold, and armored Starship quick-disconnect capture
   claw/hood at the tip.

`sqd_mount` is built in world coordinates; `sqd_swing_arm` is built in hinge-local
coordinates with origin (0, 0, 0) at the vertical hinge axis and +X along the boom.
"""

import math
import build123d as bd
from cad import model

import spec as S


def _make_strut(p1, p2, d):
    """Build a cylindrical structural tube connecting 3D points p1 -> p2."""
    dx, dy, dz = p2[0] - p1[0], p2[1] - p1[1], p2[2] - p1[2]
    length = math.sqrt(dx * dx + dy * dy + dz * dz)
    uz = bd.Vector(dx / length, dy / length, dz / length)
    ref = bd.Vector(0, 1, 0) if abs(uz.Y) < 0.9 else bd.Vector(1, 0, 0)
    ux = ref.cross(uz).normalized()
    plane = bd.Plane(
        origin=bd.Vector(0.5 * (p1[0] + p2[0]), 0.5 * (p1[1] + p2[1]), 0.5 * (p1[2] + p2[2])),
        x_dir=ux,
        z_dir=uz,
    )
    return bd.Location(plane) * bd.Cylinder(d / 2.0, length)


@model
def sqd_mount():
    """Fixed cantilevered Starboard (-Y) SQD hinge bracket & cryogenic valve manifold (world coords)."""
    parts = []
    # Tower -Y girders/X-brace end at Y = -6260 mm; mount wall sits cleanly outboard at Y <= -6300 mm!
    y_wall = -6300.0
    y_piv = S.SQD_PIVOT_Y     # -10200 mm
    x_piv = S.SQD_PIVOT_X     # +4500 mm
    x_back = -800.0           # Anchors over 5.3 m span on -Y face, >2.3 m clear of carriage bridges!
    z_c = S.SQD_MOUNT_Z       # 86800 mm
    z_hi = z_c + 1800.0       # 88600 mm (upper clevis ear centerline)
    z_lo = z_c - 1800.0       # 85000 mm (lower clevis ear centerline)
    z_bot_anchor = z_c - 3800.0  # 83000 mm (matches tower horizontal girder level m=10!)
    z_top_anchor = z_c + 3950.0  # 90750 mm (matches tower horizontal girder level m=11!)

    # --- 1. Welded Cantilevered Triangular Bracket Frame (fused monolithically) ---
    # Heavy vertical wall anchor plates bolted to the -Y tower face at X = x_back and X = x_piv
    frame = bd.Pos(x_piv, y_wall - 180.0, z_c) * bd.Box(720.0, 360.0, 7600.0)
    frame = frame + bd.Pos(x_back, y_wall - 180.0, z_c) * bd.Box(720.0, 360.0, 7600.0)
    # Horizontal wall tie girders at top & bottom anchor levels
    x_mid = 0.5 * (x_back + x_piv)
    span_x = x_piv - x_back
    frame = frame + bd.Pos(x_mid, y_wall - 200.0, z_top_anchor - 250.0) * bd.Box(span_x, 400.0, 500.0)
    frame = frame + bd.Pos(x_mid, y_wall - 200.0, z_bot_anchor + 250.0) * bd.Box(span_x, 400.0, 500.0)

    # Upper & Lower Horizontal Cantilever Arms projecting out from y_wall (-6300) to y_piv (-10200)
    # Keep pivot area (R=720 around (x_piv, y_piv)) strictly clear between z_lo+220 and z_hi-220!
    cant_len = abs(y_piv - y_wall)  # 3900 mm
    y_cant_mid = 0.5 * (y_wall + y_piv)
    for z_ear in (z_hi, z_lo):
        # Main straight cantilever box beam along -Y at X = x_piv
        frame = frame + bd.Pos(x_piv, y_cant_mid, z_ear) * bd.Box(680.0, cant_len, 380.0)
        # Heavy horizontal diagonal sway brace from (x_back, y_wall) out to (x_piv, y_piv + 450)
        frame = frame + _make_strut((x_back, y_wall - 200.0, z_ear), (x_piv, y_piv + 300.0, z_ear), 340.0)
        # Rounded double-shear clevis lug nose centered at (x_piv, y_piv)
        frame = frame + bd.Pos(x_piv, y_piv, z_ear) * bd.Cylinder(480.0, 380.0)

    # Diagonal tension/compression struts transferring cantilever vertical load into top/bottom tower girders
    frame = frame + _make_strut((x_piv, y_wall - 200.0, z_top_anchor - 250.0), (x_piv, y_piv + 450.0, z_hi), 360.0)
    frame = frame + _make_strut((x_piv, y_wall - 200.0, z_bot_anchor + 250.0), (x_piv, y_piv + 450.0, z_lo), 380.0)
    frame = frame + _make_strut((x_back, y_wall - 200.0, z_bot_anchor + 250.0), (x_piv, y_piv + 500.0, z_lo), 320.0)
    frame = frame + _make_strut((x_back, y_wall - 200.0, z_top_anchor - 250.0), (x_piv, y_piv + 500.0, z_hi), 320.0)

    # Vertical stiffener column set back from hinge at Y = -8100 mm (clears rotating swing arm!)
    frame = frame + bd.Pos(x_piv, -8050.0, z_c) * bd.Box(520.0, 520.0, z_hi - z_lo)

    # Bore hinge pin holes through upper & lower clevis ears (R = 205 mm -> clears R = 195 mm kingpin)
    pin_bore = bd.Pos(x_piv, y_piv, z_c) * bd.Cylinder(205.0, 4600.0)
    frame = frame - pin_bore
    parts.append(S.apply_look(frame, "sqd_cantilever_bracket", S.mat_dark_steel))

    # --- 2. Forged Vertical SQD Hinge Kingpin & Bearing Caps ---
    kingpin = bd.Pos(x_piv, y_piv, z_c) * bd.Cylinder(195.0, (z_hi - z_lo) + 520.0)
    parts.append(S.apply_look(kingpin, "sqd_hinge_kingpin", S.mat_machined_steel))

    for sz, cname in ((-1.0, "bot"), (1.0, "top")):
        cap = bd.Pos(x_piv, y_piv, z_c + sz * ((z_hi - z_lo) / 2.0 + 290.0)) * bd.Cylinder(270.0, 60.0)
        parts.append(S.apply_look(cap, f"sqd_kingpin_cap_{cname}", S.mat_bronze))

    # --- 3. Fixed Cryogenic Valve Skid & Service Platform tucked cleanly above lower brace ---
    # Sits strictly between y_wall-400 (-6700) and y_piv+2600 (-7600) -> X in [-150, +3350]
    skid = bd.Pos(x_mid - 200.0, y_wall - 1150.0, z_lo + 220.0) * bd.Box(
        3200.0, 1400.0, 220.0,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    parts.append(S.apply_look(skid, "sqd_valve_platform", S.mat_gunmetal_steel))

    # Cryogenic LOX / CH4 valve manifold headers perched cleanly on the valve platform
    for dz, cname in ((820.0, "ch4"), (1550.0, "lox")):
        hdr = (
            bd.Pos(x_mid - 200.0, y_wall - 1150.0, z_lo + dz)
            * bd.Rot(0.0, 90.0, 0.0)
            * bd.Cylinder(240.0, 2700.0)
        )
        parts.append(S.apply_look(hdr, f"sqd_cryo_manifold_{cname}", S.mat_cryo_white))

    return bd.Compound(children=parts, label="sqd_mount")


@model
def sqd_swing_arm():
    """Pivoting 17.3 m Ship Quick Disconnect (SQD) swing boom, cryo lines & capture hood (local coords).

    Origin (0, 0, 0) is the hinge axis center; +X extends along the boom toward the Starship aft skirt.
    """
    parts = []
    # Total reach from hinge pivot to Starship aft skin = S.SQD_REACH (~17322 mm)
    # Boom truss runs X = 0 to X = 15600 mm; articulated QD capture hood spans X = 15600 to 17300 mm!
    boom_end_x = S.SQD_REACH - 1720.0  # ~15600 mm
    z_hi = 1380.0   # Fits cleanly inside sqd_mount clevis ears (+-1610 clear -> 60 mm gap top & bottom!)
    z_lo = -1380.0
    knuckle_h = 340.0
    knuckle_r = 420.0
    bore_r = 215.0  # Clears 195 mm kingpin by 20 mm radially!

    # --- 1. Welded Open-Truss Tapered Swing Boom (fused monolithically) ---
    # Upper & lower hinge knuckles + vertical root torsion column
    boom = bd.Pos(0.0, 0.0, z_hi) * bd.Cylinder(knuckle_r, knuckle_h)
    boom = boom + bd.Pos(0.0, 0.0, z_lo) * bd.Cylinder(knuckle_r, knuckle_h)
    boom = boom + bd.Pos(480.0, 0.0, 0.0) * bd.Box(520.0, 760.0, (z_hi - z_lo) + knuckle_h)
    # Short shanks connecting hinge eyes to root column
    boom = boom + bd.Pos(240.0, 0.0, z_hi) * bd.Box(480.0, 680.0, knuckle_h)
    boom = boom + bd.Pos(240.0, 0.0, z_lo) * bd.Box(480.0, 680.0, knuckle_h)

    # Tapered 3D space truss (8 bays from X=650 to boom_end_x=15600):
    # Width tapers gently from +-580 mm at root to +-460 mm at tip; height tapers from +-1420 to +-680 mm!
    num_bays = 7
    x_nodes = [650.0 + i * (boom_end_x - 650.0) / num_bays for i in range(num_bays + 1)]

    def _section(xi):
        t = (xi - x_nodes[0]) / (x_nodes[-1] - x_nodes[0])
        hw = 560.0 * (1.0 - t) + 440.0 * t
        hh = 1380.0 * (1.0 - t) + 640.0 * t
        return hw, hh

    for i in range(num_bays):
        x1, x2 = x_nodes[i], x_nodes[i + 1]
        w1, h1 = _section(x1)
        w2, h2 = _section(x2)
        # 4 longitudinal chords
        for sy in (-1.0, 1.0):
            for sz in (-1.0, 1.0):
                boom = boom + _make_strut((x1, sy * w1, sz * h1), (x2, sy * w2, sz * h2), 200.0)
        # Side vertical posts & alternating Warren diagonals on both +-Y truss planes
        for sy in (-1.0, 1.0):
            boom = boom + _make_strut((x2, sy * w2, -h2), (x2, sy * w2, h2), 160.0)
            if i % 2 == 0:
                boom = boom + _make_strut((x1, sy * w1, -h1), (x2, sy * w2, h2), 150.0)
            else:
                boom = boom + _make_strut((x1, sy * w1, h1), (x2, sy * w2, -h2), 150.0)
        # Top & bottom cross-ties and horizontal plan diagonals
        for sz in (-1.0, 1.0):
            boom = boom + _make_strut((x2, -w2, sz * h2), (x2, w2, sz * h2), 150.0)
            boom = boom + _make_strut((x1, -w1, sz * h1), (x2, w2, sz * h2), 130.0)

    # Tip mounting bulkhead plate at X = boom_end_x
    w_tip, h_tip = _section(boom_end_x)
    boom = boom + bd.Pos(boom_end_x, 0.0, 0.0) * bd.Box(220.0, 2.0 * w_tip + 180.0, 2.0 * h_tip + 180.0)

    # Bore crisp hinge pin holes after fusion (clears 195 mm kingpin)
    bore = bd.Pos(0.0, 0.0, 0.0) * bd.Cylinder(bore_r, 4200.0)
    boom = boom - bore
    parts.append(S.apply_look(boom, "sqd_boom_truss", S.mat_dark_steel))

    # --- 2. Insulated Cryogenic LOX / CH4 Propellant Transfer Lines stacked cleanly down truss core ---
    pipe_x0 = 1100.0
    pipe_len = boom_end_x - pipe_x0 - 150.0
    pipe_xm = pipe_x0 + pipe_len / 2.0
    for sz, pname, pr in ((-1.0, "ch4", 165.0), (1.0, "lox", 165.0)):
        line = (
            bd.Pos(pipe_xm, 0.0, sz * 215.0)
            * bd.Rot(0.0, 90.0, 0.0)
            * bd.Cylinder(pr, pipe_len)
        )
        parts.append(S.apply_look(line, f"sqd_cryo_line_{pname}", S.mat_cryo_white))

    # --- 3. Articulated Armored Quick-Disconnect (QD) Capture Hood & Umbilical Claw at Tip ---
    hood_x0 = boom_end_x + 120.0
    hood_len = 1150.0
    hood_h = 1650.0
    hood_w = 1380.0
    # Main armored shroud box (recessed open mouth facing Starship at +X)
    hood_outer = bd.Pos(hood_x0, 0.0, 0.0) * bd.Box(
        hood_len, hood_w, hood_h,
        align=(bd.Align.MIN, bd.Align.CENTER, bd.Align.CENTER),
    )
    hood_cavity = bd.Pos(hood_x0 + 380.0, 0.0, 0.0) * bd.Box(
        hood_len, hood_w - 280.0, hood_h - 280.0,
        align=(bd.Align.MIN, bd.Align.CENTER, bd.Align.CENTER),
    )
    hood = hood_outer - hood_cavity
    parts.append(S.apply_look(hood, "sqd_capture_hood", S.mat_gunmetal_steel))

    # Twin multi-port stainless cryogenic quick-disconnect coupler nozzles inside the hood
    for sy, pname in ((-1.0, "ch4"), (1.0, "lox")):
        coupler = (
            bd.Pos(hood_x0 + 385.0, sy * 240.0, 0.0)
            * bd.Rot(0.0, 90.0, 0.0)
            * bd.Cylinder(175.0, 620.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
        )
        parts.append(S.apply_look(coupler, f"sqd_umbilical_coupler_{pname}", S.mat_machined_steel))

    # Rubberized alignment guide bumper pads on the front rim of the capture hood (mating with Starship hull)
    for sy, sname in ((-1.0, "stbd"), (1.0, "port")):
        bumper = bd.Pos(hood_x0 + hood_len + 10.0, sy * (hood_w / 2.0 - 70.0), 0.0) * bd.Box(
            260.0, 140.0, hood_h - 100.0,
            align=(bd.Align.MIN, bd.Align.CENTER, bd.Align.CENTER),
        )
        parts.append(S.apply_look(bumper, f"sqd_hull_bumper_{sname}", S.mat_rubber))

    return bd.Compound(children=parts, label="sqd_swing_arm")


if __name__ == "__main__":
    sqd_mount()
    sqd_swing_arm()
