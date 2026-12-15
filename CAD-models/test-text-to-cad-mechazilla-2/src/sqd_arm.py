"""Articulated Ship Quick Disconnect (SQD) Arm for Starship V3 on Tower 2 (Z = 86.5 m).

Built in its exact Mated (0 deg) coordinates, hinged on Tower 2's Starboard (-Y) SQD bracket
at (X = 4800, Y = -7100, Z = 86500):
- Monolithic hinge knuckle barrel (Ø 1040 OD, Ø 560 bore) + dogleg root leg clearing tower column
- Angled Warren-truss main umbilical boom with insulated stainless LOX/LCH4 cryogenic pipes
- Armored blast-shielded Ship QD coupler hood facing Starship V3's aft QD port (X = 17000)
- Twin curved Ship Stabilizer Claws embracing the 9.0 m Starship hull with safety-yellow pads
"""

import math

import build123d as bd
from cad import model

from lib import dims as D
from lib import materials as M
from lib.truss import box_beam_between, strut_between


def _build_sqd_root_and_boom():
    """Pivot knuckle barrel, dogleg root arm, angled lattice boom & stainless cryo lines."""
    parts = []
    px, py, pz = D.SQD_PIVOT_X, D.SQD_PIVOT_Y, D.SQD_PIVOT_Z  # (4800, -7100, 86500)
    ex, ey = D.SQD_ELBOW_X, D.SQD_PIVOT_Y                     # (9400, -7100)
    hx, hy = D.SQD_HEAD_X, 0.0                                # (16500, 0)

    kn_r = D.SQD_KNUCKLE_OD / 2.0      # 520 mm
    bore_r = D.SQD_KNUCKLE_BORE / 2.0  # 280 mm
    kn_h = D.SQD_KNUCKLE_H             # 3,400 mm (Z in [84800, 88200])
    z_kn_bot = pz - kn_h / 2.0

    # 1. Hinge knuckle barrel fused seamlessly with the root box leg out to elbow (9400, -7100)
    barrel = bd.Pos(px, py, z_kn_bot) * bd.Cylinder(
        radius=kn_r,
        height=kn_h,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    root_leg = bd.Pos(px, py, pz - 1350.0) * bd.Box(
        ex - px + 400.0,
        800.0,
        2700.0,
        align=(bd.Align.MIN, bd.Align.CENTER, bd.Align.MIN),
    )
    bore_cut = bd.Pos(px, py, z_kn_bot - 50.0) * bd.Cylinder(
        radius=bore_r,
        height=kn_h + 100.0,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    root_weldment = (barrel + root_leg) - bore_cut
    root_weldment.label = "sqd_root_hinge_leg"
    M.apply_look(root_weldment, M.arm_structural_steel())
    parts.append(root_weldment)

    # 2. Angled Main Lattice Boom sweeping from elbow (9400, -7100) to QD head (16350, 0)
    p_start = (ex + 350.0, ey)
    p_end = (hx - 150.0, hy)
    dx = p_end[0] - p_start[0]
    dy = p_end[1] - p_start[1]
    boom_len = math.hypot(dx, dy)
    ux, uy = dx / boom_len, dy / boom_len
    # Horizontal normal perpendicular to boom axis (pointing to outer +X/-Y side)
    nx, ny = uy, -ux

    z_top = pz + 1150.0
    z_bot = pz - 1150.0

    # Upper & lower twin chord box girders (left & right rails spaced +/-360 mm laterally)
    # Trim cleanly past the root leg face and before the QD hood rear wall (X = 16150)
    for c_tag, lat in (("inner", -360.0), ("outer", 360.0)):
        for z_tag, zv in (("top", z_top), ("bot", z_bot)):
            a = (p_start[0] + nx * lat, p_start[1] + ny * lat, zv)
            b = (p_end[0] + nx * lat, p_end[1] + ny * lat, zv)
            chord = box_beam_between(a, b, width=220.0, height=240.0, trim_start=720.0, trim_end=1050.0)
            chord.label = f"sqd_boom_chord_{c_tag}_{z_tag}"
            M.apply_look(chord, M.arm_structural_steel())
            parts.append(chord)

        # 5-bay Warren diagonal web struts along both sides of the SQD boom
        n_bays = 5
        t_min, t_max = 0.11, 0.87
        t_span = t_max - t_min
        for i in range(n_bays):
            t0 = t_min + (i + 0.06) * (t_span / n_bays)
            t1 = t_min + (i + 0.94) * (t_span / n_bays)
            za, zb = (z_bot + 140.0, z_top - 140.0) if i % 2 == 0 else (z_top - 140.0, z_bot + 140.0)
            pa = (p_start[0] + dx * t0 + nx * lat, p_start[1] + dy * t0 + ny * lat, za)
            pb = (p_start[0] + dx * t1 + nx * lat, p_start[1] + dy * t1 + ny * lat, zb)
            st = strut_between(pa, pb, radius=80.0, trim_start=150.0, trim_end=150.0)
            st.label = f"sqd_boom_web_{c_tag}_{i + 1}"
            M.apply_look(st, M.tower_steel())
            parts.append(st)

    # 3. Twin insulated stainless cryogenic propellant umbilical pipes (LOX & LCH4) inside boom core
    for p_tag, zv in (("lox", pz + 320.0), ("lch4", pz - 320.0)):
        a = (p_start[0], p_start[1], zv)
        b = (p_end[0], p_end[1], zv)
        pipe = strut_between(a, b, radius=165.0, trim_start=500.0, trim_end=680.0)
        pipe.label = f"sqd_cryo_pipe_{p_tag}"
        M.apply_look(pipe, M.cryo_stainless())
        parts.append(pipe)

    return bd.Compound(children=parts, label="sqd_boom_structure")


def _build_sqd_head_and_stabilizer_claws():
    """Armored Ship QD coupler hood & twin curved Starship V3 stabilizer embrace claws."""
    parts = []
    hx, pz = D.SQD_HEAD_X, D.SQD_PIVOT_Z  # X=16500, Z=86500
    cx = D.OLM_CENTER_X                   # 21,500 mm (Starship centerline)

    # 1. Armored Ship QD Coupler Hood facing Starship near skin (X = 16150..16920, Y in [-1150, +1150])
    hood_outer = bd.Pos(hx - 350.0, 0, pz) * bd.Box(
        770.0,
        2300.0,
        2600.0,
        align=(bd.Align.MIN, bd.Align.CENTER, bd.Align.CENTER),
    )
    hood_cavity = bd.Pos(hx + 80.0, 0, pz) * bd.Box(
        400.0,
        1650.0,
        1850.0,
        align=(bd.Align.MIN, bd.Align.CENTER, bd.Align.CENTER),
    )
    hood = hood_outer - hood_cavity
    hood.label = "sqd_armored_coupler_hood"
    M.apply_look(hood, M.dark_armor_steel())
    parts.append(hood)

    # Stainless Ship QD cryogenic mate plate & twin LOX/LCH4 disconnect probes inside hood
    plate = bd.Pos(hx + 90.0, 0, pz) * bd.Box(
        140.0,
        1350.0,
        1450.0,
        align=(bd.Align.MIN, bd.Align.CENTER, bd.Align.CENTER),
    )
    plate.label = "sqd_coupler_mate_plate"
    M.apply_look(plate, M.machined_rail_steel())
    parts.append(plate)

    for tag, dz in (("lox", 350.0), ("lch4", -350.0)):
        probe = (
            bd.Pos(hx + 230.0, 0, pz + dz)
            * bd.Rot(0, 90, 0)
            * bd.Cylinder(radius=175.0, height=340.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
        )
        probe.label = f"sqd_coupler_probe_{tag}"
        M.apply_look(probe, M.cryo_stainless())
        parts.append(probe)

    # 2. Twin curved Ship Stabilizer Claws embracing the 9.0 m Starship hull (centered at X=21500, Y=0)
    # Inner arc radius = 4720 mm (220 mm clean standoff from R=4500 hull); outer arc = 5200 mm
    # Start cleanly outside the hood side walls (|Y| = 1200 -> theta = asin(1200/4950) ~ 14 deg from -X)
    r_in, r_out = 4720.0, 5200.0
    claw_h = 1100.0
    n_arc = 10
    for side, y_sign in (("port", 1.0), ("stbd", -1.0)):
        ang_start = 15.0   # degrees away from -X axis (180 deg)
        ang_end = 56.0
        pts_in = []
        pts_out = []
        for k in range(n_arc + 1):
            a_deg = 180.0 - y_sign * (ang_start + (ang_end - ang_start) * (k / n_arc))
            rad = math.radians(a_deg)
            pts_in.append((cx + r_in * math.cos(rad), r_in * math.sin(rad)))
            pts_out.append((cx + r_out * math.cos(rad), r_out * math.sin(rad)))
        poly = pts_in + list(reversed(pts_out))
        if y_sign > 0:
            poly = list(reversed(poly))
        claw_face = bd.Face(bd.Wire.make_polygon([bd.Vector(x, y, 0) for x, y in poly], close=True))
        claw = bd.Pos(0, 0, pz - claw_h / 2.0) * bd.extrude(claw_face, amount=claw_h, dir=(0, 0, 1))
        claw.label = f"sqd_stabilizer_claw_{side}"
        M.apply_look(claw, M.arm_structural_steel())
        parts.append(claw)

        # Safety-yellow elastomeric hull-contact stabilizer bumper pad near claw tip
        # Seated cleanly inside the inner claw chord (r_in - 135 mm, thickness 120 mm -> zero chord overlap)
        pad_deg = 180.0 - y_sign * 49.0
        pad_rad = math.radians(pad_deg)
        pad_x = cx + (r_in - 135.0) * math.cos(pad_rad)
        pad_y = (r_in - 135.0) * math.sin(pad_rad)
        pad = (
            bd.Pos(pad_x, pad_y, pz)
            * bd.Rot(0, 0, pad_deg)
            * bd.Box(120.0, 880.0, 820.0)
        )
        pad.label = f"sqd_stabilizer_pad_{side}"
        M.apply_look(pad, M.safety_yellow())
        parts.append(pad)

    return bd.Compound(children=parts, label="sqd_coupler_head")


@model
def sqd_arm():
    """Articulated Ship Quick Disconnect (SQD) arm at Z = 86.5 m (built in Mated 0 deg pose)."""
    boom = _build_sqd_root_and_boom()
    head = _build_sqd_head_and_stabilizer_claws()
    return bd.Compound(children=[boom, head], label="sqd_arm")


if __name__ == "__main__":
    sqd_arm()
