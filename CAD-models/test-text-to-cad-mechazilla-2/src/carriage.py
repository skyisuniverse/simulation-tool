"""Mechazilla Gen-2 Vertical Lifting Carriage assembly.

Built at its as-built Booster Catch elevation (Z = 78.0 m) so local == world coordinates.
Includes:
- Heavy welded steel box-girder spine frame & diagonal bracing
- 12 precision C-channel roller skate guides straddling Tower 2's front vertical rails
- Double-shear upper/lower chopstick hinge clevises & machined Ø 600 mm main pivot pins
- Dual upper hoist cable equalizer blocks aligned with Tower 2's front crown sheaves
- Latest-gen high-speed electromechanical linear arm-drive actuator housings
"""

import build123d as bd
from cad import model

from lib import dims as D
from lib import materials as M
from lib.truss import strut_between


def _build_carriage_backbone():
    """Heavy front steel box-girder spine frame, side wing pillars, and diagonal X-bracing."""
    parts = []
    zc = D.CARRIAGE_AS_BUILT_Z
    z_bot = zc - D.CARRIAGE_HALF_H  # 73,200 mm
    z_top = zc + D.CARRIAGE_HALF_H  # 82,800 mm

    x0 = D.CARRIAGE_SPINE_X0        # 6,630 mm (80 mm clear of tower rail front 6,550)
    x1 = D.CARRIAGE_SPINE_X1        # 7,900 mm
    x_step = D.CARRIAGE_CORNER_STEP_X  # 6,900 mm (clears chopstick hinge knuckle R=630 -> X>=6,970)

    # Upper & lower heavy horizontal box cross-beams spanning center bay Y in [-4900, +4900]
    beam_h = 2250.0
    for tag, z_start in (("lower", z_bot), ("upper", z_top - beam_h)):
        beam = bd.Pos(x0, 0, z_start) * bd.Box(
            x1 - x0,
            9800.0,
            beam_h,
            align=(bd.Align.MIN, bd.Align.CENTER, bd.Align.MIN),
        )
        beam.label = f"carriage_crossbeam_{tag}"
        M.apply_look(beam, M.arm_structural_steel())
        parts.append(beam)

    # 4 vertical spine columns tying upper and lower cross-beams (Z = 75450..80550)
    mid_z0 = z_bot + beam_h
    mid_h = (z_top - beam_h) - mid_z0  # 5100 mm
    col_proto = bd.Box(
        x1 - x0 - 140.0,
        520.0,
        mid_h,
        align=(bd.Align.MIN, bd.Align.CENTER, bd.Align.MIN),
    )
    M.apply_look(col_proto, M.arm_structural_steel())
    for tag, y_pos in (("port_out", 4550.0), ("port_in", 1550.0), ("stbd_in", -1550.0), ("stbd_out", -4550.0)):
        c = bd.Pos(x0 + 70.0, y_pos, mid_z0) * col_proto
        c.label = f"carriage_spine_col_{tag}"
        parts.append(c)

    # Internal chevron diagonal bracing struts inside the carriage mid-window
    cx = (x0 + x1) / 2.0
    diag_specs = [
        ("center_l", (cx, -1080.0, mid_z0 + 80.0), (cx, -180.0, mid_z0 + mid_h - 80.0)),
        ("center_r", (cx, 1080.0, mid_z0 + 80.0), (cx, 180.0, mid_z0 + mid_h - 80.0)),
        ("port_d", (cx, 1850.0, mid_z0 + 80.0), (cx, 4250.0, mid_z0 + mid_h - 80.0)),
        ("stbd_d", (cx, -1850.0, mid_z0 + 80.0), (cx, -4250.0, mid_z0 + mid_h - 80.0)),
    ]
    for tag, p1, p2 in diag_specs:
        st = strut_between(p1, p2, radius=145.0, trim_start=360.0, trim_end=360.0)
        st.label = f"carriage_diag_{tag}"
        M.apply_look(st, M.tower_steel())
        parts.append(st)

    # Side wing structural boxes behind the hinge zones (|Y| in [4900, 6550], X strictly in [6630, 6900])
    wing_proto = bd.Box(
        x_step - x0,
        1650.0,
        2.0 * D.CARRIAGE_HALF_H,
        align=(bd.Align.MIN, bd.Align.MIN, bd.Align.MIN),
    )
    M.apply_look(wing_proto, M.arm_structural_steel())
    for side, y_start in (("port", 4900.0), ("stbd", -6550.0)):
        w = bd.Pos(x0, y_start, z_bot) * wing_proto
        w.label = f"carriage_side_wing_{side}"
        parts.append(w)

    # Twin upper hoist cable equalizer blocks aligned directly beneath Tower 2 front crown sheaves (X=7600, Y=+/-4200)
    eq_proto = bd.Box(1150.0, 1250.0, 1350.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    M.apply_look(eq_proto, M.dark_armor_steel())
    sheave_proto = bd.Rot(90, 0, 0) * bd.Cylinder(radius=520.0, height=460.0)
    M.apply_look(sheave_proto, M.machined_rail_steel())
    for side, y_pos in (("port", 4200.0), ("stbd", -4200.0)):
        eq = bd.Pos(7450.0, y_pos, z_top) * eq_proto
        eq.label = f"carriage_hoist_block_{side}"
        parts.append(eq)
        sh = bd.Pos(7450.0, y_pos, z_top + 1350.0 + 520.0) * sheave_proto
        sh.label = f"carriage_hoist_sheave_{side}"
        parts.append(sh)

    return bd.Compound(children=parts, label="carriage_backbone")


def _build_roller_skates():
    """6 C-channel rail-guide skate assemblies (3 per side, 12 roller pods) gripping Tower 2 rails.

    Tower rail head occupies X in [6200, 6550], Y in [+/-5190, +/-5710]; rail web occupies
    X in [6000, 6200], Y in [+/-5300, +/-5600]. Skates maintain >= 30 mm clean air gap everywhere.
    """
    parts = []
    zc = D.CARRIAGE_AS_BUILT_Z
    skate_h = 1450.0

    # Build one canonical C-shaped skate body in local Y centered at 0 (placed at Y = +/-5450)
    # Front plate spans X in [6580, 6630] (flushing to carriage spine at X=6630, 30 mm clear of rail X=6550)
    # Side cheeks span X in [6060, 6580], Y in [+/-295, +/-465] (35 mm clear of rail Y=+/-260)
    # Rear keeper lips span X in [6060, 6165], Y in [+/-265, +/-465] (clears web Y=+/-150 by 115 mm & rail back by 35 mm)
    pts = [
        (6630.0, -465.0),
        (6630.0, 465.0),
        (6060.0, 465.0),
        (6060.0, 265.0),
        (6165.0, 265.0),
        (6165.0, 295.0),
        (6580.0, 295.0),
        (6580.0, -295.0),
        (6165.0, -295.0),
        (6165.0, -265.0),
        (6060.0, -265.0),
        (6060.0, -465.0),
    ]
    c_face = bd.Face(bd.Wire.make_polygon([bd.Vector(x, y, 0) for x, y in pts], close=True))
    skate_proto = bd.extrude(c_face, amount=skate_h, dir=(0, 0, 1))
    M.apply_look(skate_proto, M.dark_armor_steel())

    # Visible external machined roller bearing caps on each skate flank
    cap_proto = bd.Rot(90, 0, 0) * bd.Cylinder(radius=190.0, height=85.0)
    M.apply_look(cap_proto, M.machined_rail_steel())

    z_levels = [
        ("bot", zc - D.CARRIAGE_HALF_H + 150.0),
        ("mid", zc - skate_h / 2.0),
        ("top", zc + D.CARRIAGE_HALF_H - skate_h - 150.0),
    ]
    for side, y_rail in (("port", D.TOWER_COL_OFFSET), ("stbd", -D.TOWER_COL_OFFSET)):
        for lvl, z0 in z_levels:
            sk = bd.Pos(0, y_rail, z0) * skate_proto
            sk.label = f"rail_skate_{side}_{lvl}"
            parts.append(sk)
            for iz, dz in (("a", 360.0), ("b", skate_h - 360.0)):
                for fside, dy in (("out", 510.0), ("in", -510.0)):
                    rc = bd.Pos(6360.0, y_rail + dy, z0 + dz) * cap_proto
                    rc.label = f"skate_roller_cap_{side}_{lvl}_{iz}_{fside}"
                    parts.append(rc)

    return bd.Compound(children=parts, label="carriage_roller_skates")


def _build_arm_hinge_clevises():
    """Double-shear upper/lower chopstick hinge clevis plates & Ø 600 mm vertical pivot pins."""
    parts = []
    px = D.ARM_PIVOT_X               # 7,600 mm
    py = D.ARM_PIVOT_Y               # 6,050 mm
    pz = D.ARM_PIVOT_Z               # 78,000 mm
    gap_half = D.ARM_CLEVIS_Z_GAP / 2.0  # 1,750 mm
    thk = D.ARM_CLEVIS_THICK         # 450 mm
    pin_r = D.ARM_PIN_DIAMETER / 2.0  # 300 mm

    # Clevis ear extends forward from side wing X = 6900 to X = 8340 (strictly X >= 6900 -> zero wing overlap)
    ear_rect = bd.Pos(-700.0, 0, 0) * bd.Box(
        700.0,
        1480.0,
        thk,
        align=(bd.Align.MIN, bd.Align.CENTER, bd.Align.MIN),
    )
    ear_nose = bd.Cylinder(
        radius=740.0,
        height=thk,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    clip_fwd = bd.Pos(-700.0, 0, -20.0) * bd.Box(
        1600.0,
        1600.0,
        thk + 40.0,
        align=(bd.Align.MIN, bd.Align.CENTER, bd.Align.MIN),
    )
    pin_bore = bd.Pos(0, 0, -20.0) * bd.Cylinder(
        radius=pin_r + 5.0,
        height=thk + 40.0,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    clevis_proto = ((ear_rect + ear_nose) & clip_fwd) - pin_bore
    M.apply_look(clevis_proto, M.arm_structural_steel())

    # Machined vertical main hinge pin (extends slightly above upper and below lower clevis)
    pin_h = D.ARM_CLEVIS_Z_GAP + 2.0 * thk + 360.0
    pin_proto = bd.Cylinder(radius=pin_r, height=pin_h)
    M.apply_look(pin_proto, M.machined_rail_steel())

    for side, y_sign in (("port", 1.0), ("stbd", -1.0)):
        cy = y_sign * py
        upper = bd.Pos(px, cy, pz + gap_half) * clevis_proto
        upper.label = f"hinge_clevis_{side}_upper"
        parts.append(upper)

        lower = bd.Pos(px, cy, pz - gap_half - thk) * clevis_proto
        lower.label = f"hinge_clevis_{side}_lower"
        parts.append(lower)

        pin = bd.Pos(px, cy, pz) * pin_proto
        pin.label = f"hinge_main_pin_{side}"
        parts.append(pin)

    return bd.Compound(children=parts, label="carriage_hinge_clevises")


def _build_electromechanical_actuators():
    """Latest-gen Tower 2 high-speed electromechanical linear arm-drive actuator assemblies."""
    parts = []
    zc = D.CARRIAGE_AS_BUILT_Z
    x_mount = D.CARRIAGE_SPINE_X1  # 7,900 mm (front face of carriage spine)

    # Central servo-motor & planetary gearbox manifold housing on front face of carriage
    drive_box_proto = bd.Box(780.0, 2200.0, 1050.0, align=(bd.Align.MIN, bd.Align.CENTER, bd.Align.CENTER))
    M.apply_look(drive_box_proto, M.actuator_housing())

    # Twin horizontal electromechanical ball-screw actuator barrels extending symmetrically toward +/-Y
    # Kept inside |Y| <= 4650 mm so they never interfere with the chopsticks across 0..48 deg sweep!
    barrel_proto = bd.Rot(90, 0, 0) * bd.Cylinder(
        radius=230.0, height=2300.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    M.apply_look(barrel_proto, M.actuator_housing())

    rod_proto = bd.Rot(90, 0, 0) * bd.Cylinder(
        radius=145.0, height=1200.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    M.apply_look(rod_proto, M.machined_rail_steel())

    for lvl, z_pos in (("upper", zc + 3450.0), ("lower", zc - 3450.0)):
        box = bd.Pos(x_mount, 0, z_pos) * drive_box_proto
        box.label = f"em_drive_manifold_{lvl}"
        parts.append(box)

        for side, y_sign in (("port", 1.0), ("stbd", -1.0)):
            # Note Rot(90,0,0) maps local +Z to -Y! So use Rot(-90,0,0) for +Y and Rot(90,0,0) for -Y
            rot_x = -90.0 if y_sign > 0 else 90.0
            bar = bd.Pos(x_mount + 390.0, y_sign * 1100.0, z_pos) * bd.Rot(rot_x, 0, 0) * bd.Cylinder(
                radius=230.0, height=2250.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
            )
            bar.label = f"em_actuator_barrel_{lvl}_{side}"
            M.apply_look(bar, M.actuator_housing())
            parts.append(bar)

            rod = bd.Pos(x_mount + 390.0, y_sign * 3350.0, z_pos) * bd.Rot(rot_x, 0, 0) * bd.Cylinder(
                radius=140.0, height=1150.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
            )
            rod.label = f"em_actuator_rod_{lvl}_{side}"
            M.apply_look(rod, M.machined_rail_steel())
            parts.append(rod)

    return bd.Compound(children=parts, label="carriage_em_actuators")


@model
def carriage():
    """Mechazilla Gen-2 vertical lifting carriage with 12-roller rail skates & electromechanical drives."""
    backbone = _build_carriage_backbone()
    skates = _build_roller_skates()
    clevises = _build_arm_hinge_clevises()
    actuators = _build_electromechanical_actuators()
    return bd.Compound(
        children=[backbone, skates, clevises, actuators],
        label="carriage",
    )


if __name__ == "__main__":
    carriage()
