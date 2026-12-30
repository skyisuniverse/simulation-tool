"""Cryogenic Umbilical & Service Tower with Dual Articulated Quick Disconnect (QD) Swing Arms.

Positioned on the East flank of the Main Stand (X = +13,200, Y = 0), spanning Z = 0..44,000 mm:
  - 6-bay heavy structural steel lattice space-frame tower (36 m tall) + lightning finial to 44 m.
  - Steel service access bridge connecting directly to the Main Test Mount Ring catwalk at Z = 12.5 m.
  - Insulated LOX & LCH4 vertical cryo pipe risers inside the shielded South-West bay.
  - Two independently articulated QD Swing Arms:
      * bqd_swing (Z = 15,800 mm): Booster Quick Disconnect arm (0° mated to 72° retracted toward -Y).
      * sqd_swing (Z = 21,800 mm): Starship Upper Stage QD arm (0° mated to 72° retracted toward -Y).

Models:
  - umbilical_tower: Complete tower structure with articulated BQD and SQD swing arms.
"""

import build123d as bd
from cad import model
from cad.build123d import configuration_sequence, mechanism_state

from lib import dimensions as D
from lib import materials as M
from lib.geo import box_between, cylinder_between, fuse_many


def _make_lattice_tower():
    """6-level Starbase-style steel space-frame lattice tower (Z = 400..36,000 mm)."""
    cx, cy = D.TOWER_X, D.TOWER_Y
    hx = D.TOWER_WIDTH_X / 2.0 - D.TOWER_COL_SIZE / 2.0
    hy = D.TOWER_WIDTH_Y / 2.0 - D.TOWER_COL_SIZE / 2.0
    z0 = 400.0
    z_top = D.TOWER_HEIGHT
    col_h = z_top - z0

    corners = [
        (cx - hx, cy - hy),
        (cx + hx, cy - hy),
        (cx + hx, cy + hy),
        (cx - hx, cy + hy),
    ]

    parts = []
    # 4 massive corner square welded steel columns
    for x, y in corners:
        parts.append(
            bd.Pos(x, y, z0)
            * bd.Box(
                D.TOWER_COL_SIZE,
                D.TOWER_COL_SIZE,
                col_h,
                align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
            )
        )

    # 6 structural bay levels (ring girders + X-bracing diagonals on all 4 faces)
    bay_h = col_h / D.TOWER_LEVELS
    for lvl in range(D.TOWER_LEVELS + 1):
        zl = z0 + lvl * bay_h
        # Horizontal perimeter box girders
        for i in range(4):
            p1 = (corners[i][0], corners[i][1], zl)
            p2 = (corners[(i + 1) % 4][0], corners[(i + 1) % 4][1], zl)
            parts.append(box_between(p1, p2, 340.0, 420.0))

        # Diagonal X-bracing inside each bay
        if lvl < D.TOWER_LEVELS:
            z_next = z0 + (lvl + 1) * bay_h
            for i in range(4):
                x1, y1 = corners[i]
                x2, y2 = corners[(i + 1) % 4]
                # Skip lower X-brace on West face at level 2 (bridge entry at Z=12.5 m)
                if i == 3 and lvl == 2:
                    continue
                parts.append(cylinder_between((x1, y1, zl), (x2, y2, z_next), 145.0))
                parts.append(cylinder_between((x2, y2, zl), (x1, y1, z_next), 145.0))

    # Central service elevator/stair core framing on East-North quadrant
    core_x = cx + 1150.0
    core_y = cy + 950.0
    core = bd.Pos(core_x, core_y, z0) * bd.Box(
        2200.0, 2200.0, col_h - 400.0,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    parts.append(core)

    # Top communications deck crown + twin lightning arrestor finials (Z = 36,000..44,000)
    crown = bd.Pos(cx, cy, z_top) * bd.Box(
        D.TOWER_WIDTH_X + 600.0, D.TOWER_WIDTH_Y + 600.0, 420.0,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    mast = bd.Pos(cx, cy, z_top + 420.0) * bd.Cone(
        bottom_radius=320.0, top_radius=80.0, height=7600.0,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    parts.extend([crown, mast])

    # Trim bottom flush at Z = 400
    tower = fuse_many(parts)
    trim = bd.Pos(cx, cy, z0) * bd.Box(
        D.TOWER_WIDTH_X + 1200.0, D.TOWER_WIDTH_Y + 1200.0, 45000.0,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    tower = tower & trim
    M.apply_look(tower, M.structural_steel_dark, label="umbilical_tower_frame")
    return tower


def _make_tower_decks_and_bridge():
    """Concrete base plinth, steel grating service decks, and access bridge to Main Mount Ring."""
    cx, cy = D.TOWER_X, D.TOWER_Y

    # Concrete tower foundation plinth (Z = 0..400, strictly clear of East leg plinths at X <= 9,100)
    plinth = bd.Pos(cx, cy, 0.0) * bd.Box(
        D.TOWER_WIDTH_X + 1000.0, D.TOWER_WIDTH_Y + 1000.0, 400.0,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    M.apply_look(plinth, M.concrete_trench, label="umbilical_tower_plinth")

    # Steel access bridge from Tower West face (X = 10,200) to Main Mount Catwalk (X = 8,400) at Z = 12,340..12,500
    bridge_x0 = D.MOUNT_CATWALK_RADIUS       # 8,400
    bridge_x1 = cx - D.TOWER_WIDTH_X / 2.0   # 10,200
    bridge_len = bridge_x1 - bridge_x0       # 1,800 mm
    bridge_cx = (bridge_x0 + bridge_x1) / 2.0

    bridge_deck = bd.Pos(bridge_cx, 0.0, D.MOUNT_RING_Z_TOP - 160.0) * bd.Box(
        bridge_len, 2200.0, 160.0,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    M.apply_look(bridge_deck, M.structural_steel_grey, label="tower_access_bridge_deck")

    # Bridge yellow safety railings on +Y and -Y sides (Z = 12,500..13,600)
    rail_parts = []
    for sy in (-1.0, 1.0):
        ry = sy * 1040.0
        for zr in (D.MOUNT_RING_Z_TOP + 550.0, D.MOUNT_RING_Z_TOP + 1100.0):
            rail_parts.append(
                bd.Pos(bridge_cx, ry, zr) * bd.Rot(0, 90, 0) * bd.Cylinder(
                    32.0, bridge_len, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.CENTER)
                )
            )
        for xp in (bridge_x0 + 120.0, bridge_cx, bridge_x1 - 120.0):
            rail_parts.append(
                bd.Pos(xp, ry, D.MOUNT_RING_Z_TOP) * bd.Cylinder(
                    35.0, 1120.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
                )
            )
    bridge_rails = fuse_many(rail_parts)
    M.apply_look(bridge_rails, M.safety_yellow, label="tower_access_bridge_railings")

    return plinth, bridge_deck, bridge_rails


def _make_tower_cryo_risers():
    """Vertical vacuum-jacketed LOX and LCH4 cryogenic riser pipes inside the tower's South-West bay."""
    # Placed inside tower footprint cleanly away from columns (X = 11,400..12,400, Y = -1,750)
    # Bottom ends at Z = 2,200 to mate cleanly with horizontal Cryo Pipe Rack from South Tank Farm!
    lox_riser = bd.Pos(11600.0, -1750.0, 2200.0) * bd.Cylinder(
        210.0, 20400.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    M.apply_look(lox_riser, M.lox_blue, label="tower_lox_cryo_riser")

    lch4_riser = bd.Pos(12600.0, -1750.0, 2200.0) * bd.Cylinder(
        210.0, 20400.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    M.apply_look(lch4_riser, M.lch4_amber, label="tower_lch4_cryo_riser")

    return lox_riser, lch4_riser


def _make_qd_swing_arm(hinge_x, hinge_y, hinge_z, arm_len, label_prefix):
    """Articulated Quick Disconnect (QD) Cryogenic Swing Arm with armored clamshell coupler hood.

    Built in the mated pose (angle = 0°): extending along -X from hinge_x toward the vehicle hull.
    Tip coupler stops at X = hinge_x - arm_len - 340 mm (4,660 mm -> 160 mm clear of R=4,500 hull,
    mating right up to the Booster/Ship QD receptacle box without volumetric overlap!).
    """
    # Hinge pivot barrel centered cleanly just West of the tower face (hinge_x - 350 mm clear of column)
    # Wait: tower West face is at X = 10,200; hinge_x is 9,850 (offset West by 350 mm on a bracket)
    # so the arm barrel never collides with tower columns at any swing angle!
    hx = hinge_x
    hy = hinge_y
    hz = hinge_z

    pivot_barrel = bd.Pos(hx, hy, hz) * bd.Cylinder(
        240.0, 1300.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.CENTER)
    )

    # Twin tapered heavy box truss boom arms extending along -X
    x_tip = hx - arm_len
    upper_chord = box_between((hx - 120.0, hy, hz + 440.0), (x_tip, hy, hz + 300.0), 220.0, 220.0)
    lower_chord = box_between((hx - 120.0, hy, hz - 440.0), (x_tip, hy, hz - 300.0), 220.0, 220.0)

    # Internal truss diagonals along boom
    truss_parts = [pivot_barrel, upper_chord, lower_chord]
    n_seg = 4
    for s in range(n_seg):
        f0 = s / n_seg
        f1 = (s + 1) / n_seg
        xa = (hx - 120.0) + (x_tip - (hx - 120.0)) * f0
        xb = (hx - 120.0) + (x_tip - (hx - 120.0)) * f1
        za_u = hz + 440.0 - 140.0 * f0
        za_l = hz - 440.0 + 140.0 * f0
        zb_u = hz + 440.0 - 140.0 * f1
        zb_l = hz - 440.0 + 140.0 * f1
        truss_parts.append(cylinder_between((xa, hy, za_l), (xb, hy, zb_u), 75.0))
        truss_parts.append(cylinder_between((xb, hy, zb_l), (xb, hy, zb_u), 75.0))

    # Armored cryogenic QD clamshell coupler hood at tip (X = x_tip - 320 .. x_tip + 360)
    hood = bd.Pos(x_tip - 160.0, hy, hz) * bd.Box(
        640.0, 1080.0, 1180.0,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.CENTER),
    )
    # Twin insulated cryo umbilical flex-hoses tucked along the South side of the boom
    hose1 = cylinder_between((hx - 200.0, hy - 260.0, hz + 120.0), (x_tip - 80.0, hy - 260.0, hz + 120.0), 115.0)
    hose2 = cylinder_between((hx - 200.0, hy - 260.0, hz - 120.0), (x_tip - 80.0, hy - 260.0, hz - 120.0), 115.0)

    arm_solid = fuse_many([*truss_parts, hood, hose1, hose2])
    M.apply_look(arm_solid, M.structural_steel_grey, label=f"{label_prefix}_swing_arm")
    return arm_solid


@model
def umbilical_tower():
    """Complete 36 m Umbilical Tower with dual articulated Booster & Ship QD swing arms."""
    tower = _make_lattice_tower()
    plinth, bridge_deck, bridge_rails = _make_tower_decks_and_bridge()
    lox_riser, lch4_riser = _make_tower_cryo_risers()

    # Offset hinge center 360 mm West of tower West face (10,200 - 360 = 9,840) via heavy welded clevis brackets
    # so the swing arms clear the tower columns cleanly across their entire 0°..72° travel!
    hinge_x = D.TOWER_X - D.TOWER_WIDTH_X / 2.0 - 360.0  # 9,840 mm
    arm_len = 4720.0  # Tip face reaches X = 9,840 - 4,720 - 480 = 4,640 mm (140 mm outside R=4,500 hull, kissing QD box!)

    # Weld cantilevered hinge clevis brackets directly to the tower frame
    brackets = []
    for hz in (D.BQD_HINGE_Z, D.SQD_HINGE_Z):
        for dz in (-740.0, 740.0):
            brackets.append(
                bd.Pos(hinge_x + 280.0, D.BQD_HINGE_Y, hz + dz)
                * bd.Box(580.0, 520.0, 160.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.CENTER))
            )
    tower_with_brackets = fuse_many([tower, *brackets])
    M.apply_look(tower_with_brackets, M.structural_steel_dark, label="umbilical_tower_frame")

    # Articulated Lower Booster QD Swing Arm (Z = 15,800 mm)
    bqd_arm = _make_qd_swing_arm(hinge_x, D.BQD_HINGE_Y, D.BQD_HINGE_Z, arm_len, "bqd")
    bqd_joint = bd.RevoluteJoint(
        "bqd_swing",
        tower_with_brackets,
        axis=bd.Axis((hinge_x, D.BQD_HINGE_Y, D.BQD_HINGE_Z), (0, 0, 1)),
        angular_range=(0.0, D.BQD_RETRACT_ANGLE),
    )
    bd.RigidJoint("bqd_swing", bqd_arm, bqd_joint.location)
    bqd_joint.connect_to(bqd_arm.joints["bqd_swing"], angle=0.0)  # As built: mated (0 deg)

    # Articulated Upper Ship QD Swing Arm (Z = 21,800 mm)
    sqd_arm = _make_qd_swing_arm(hinge_x, D.SQD_HINGE_Y, D.SQD_HINGE_Z, arm_len, "sqd")
    sqd_joint = bd.RevoluteJoint(
        "sqd_swing",
        tower_with_brackets,
        axis=bd.Axis((hinge_x, D.SQD_HINGE_Y, D.SQD_HINGE_Z), (0, 0, 1)),
        angular_range=(0.0, D.SQD_RETRACT_ANGLE),
    )
    bd.RigidJoint("sqd_swing", sqd_arm, sqd_joint.location)
    sqd_joint.connect_to(sqd_arm.joints["sqd_swing"], angle=D.SQD_RETRACT_ANGLE)  # As built: retracted

    assembly = bd.Compound(
        children=[
            plinth,
            tower_with_brackets,
            bridge_deck,
            bridge_rails,
            lox_riser,
            lch4_riser,
            bqd_arm,
            sqd_arm,
        ],
        label="umbilical_tower",
    )

    mechanism_state(assembly, "booster_mated", bqd_swing=0.0, sqd_swing=D.SQD_RETRACT_ANGLE)
    mechanism_state(assembly, "ship_mated", bqd_swing=D.BQD_RETRACT_ANGLE, sqd_swing=0.0)
    mechanism_state(assembly, "all_retracted", bqd_swing=D.BQD_RETRACT_ANGLE, sqd_swing=D.SQD_RETRACT_ANGLE)
    configuration_sequence(
        assembly,
        "qd_retract_demo",
        [(0.0, "booster_mated"), (2.5, "all_retracted"), (5.0, "ship_mated"), (7.5, "booster_mated")],
    )
    return assembly


if __name__ == "__main__":
    umbilical_tower()
