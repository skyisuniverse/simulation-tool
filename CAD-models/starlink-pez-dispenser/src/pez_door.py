"""Inward-retracting, upward-stowing Starship Pez door and pocket track mechanism.

Kinematic chain (closed = 0, 0):
    door_track_frame (fixed to hull)
      --[door_lift: +Z, 0..1150 mm]--> door_lift_carriage
        --[door_retract: -Y, 0..260 mm]--> pez_door_panel

All three sub-assemblies are built in their CLOSED (0, 0) datum coordinates so
LinearJoints connect cleanly with zero offsets and zero interference across all poses.
"""

import math

import build123d as bd
from cad import model

from lib.spec import (
    DOOR_BRIDGE_Z,
    DOOR_CORNER_R,
    DOOR_H,
    DOOR_RIB_R_IN,
    DOOR_TRACK_X,
    DOOR_TRACK_Y,
    DOOR_TRACK_Z_BOT,
    DOOR_TRACK_Z_TOP,
    DOOR_W,
    HULL_R_IN,
    HULL_R_OUT,
    RING_R_IN,
    SLOT_Z_CENTER,
    apply_material,
    hull_y_at_x,
    mat_accent_orange,
    mat_dark_anodized,
    mat_gold_mli,
    mat_stainless_hull,
    mat_steel_rail,
    mat_titanium_frame,
)


def _rounded_y_prism(w, h, corner_r, y_start, y_end, z_center=SLOT_Z_CENTER):
    with bd.BuildPart() as bp:
        plane = bd.Plane(origin=(0, y_start, z_center), x_dir=(1, 0, 0), z_dir=(0, 1, 0))
        with bd.BuildSketch(plane):
            bd.RectangleRounded(w, h, corner_r)
        bd.extrude(amount=y_end - y_start)
    return bp.part


def _arc_beam(r_in, r_out, z_bot, z_top, x_limit):
    """Curved circular arc tie-beam on +Y spanning X in [-x_limit, +x_limit]."""
    half_ang = math.degrees(math.asin(x_limit / r_out))
    deg_s = 90.0 - half_ang
    deg_e = 90.0 + half_ang
    a0, a1 = math.radians(deg_s), math.radians(deg_e)
    am = math.radians(90.0)

    p_in0 = (r_in * math.cos(a0), r_in * math.sin(a0))
    p_out0 = (r_out * math.cos(a0), r_out * math.sin(a0))
    p_outm = (r_out * math.cos(am), r_out * math.sin(am))
    p_out1 = (r_out * math.cos(a1), r_out * math.sin(a1))
    p_in1 = (r_in * math.cos(a1), r_in * math.sin(a1))
    p_inm = (r_in * math.cos(am), r_in * math.sin(am))

    with bd.BuildPart() as bp:
        with bd.BuildSketch(bd.Plane.XY.offset(z_bot)):
            with bd.BuildLine():
                bd.Line(p_in0, p_out0)
                bd.ThreePointArc(p_out0, p_outm, p_out1)
                bd.Line(p_out1, p_in1)
                bd.ThreePointArc(p_in1, p_inm, p_in0)
            bd.make_face()
        bd.extrude(amount=z_top - z_bot)
    return bp.part


def build_door_track_frame(label="door_track_frame"):
    """Fixed leeward vertical pocket guide columns, ball screws, tie-backs, and drive motors."""
    track_h = DOOR_TRACK_Z_TOP - DOOR_TRACK_Z_BOT
    z_mid = (DOOR_TRACK_Z_BOT + DOOR_TRACK_Z_TOP) / 2.0

    # 1. Twin vertical heavy guide columns + hull ring tie-back brackets (X = +/-2320, Y = 3560)
    col_parts = []
    for sx in (-1, 1):
        cx = sx * DOOR_TRACK_X
        # Main vertical guide spine (X: +/-2265..+/-2375, Y: 3505..3615) -> max r = 4322 < 4360
        spine = bd.Pos(cx, DOOR_TRACK_Y, z_mid) * bd.Box(110.0, 110.0, track_h)
        col_parts.append(spine)

        # Top & bottom end pillow-block caps (Z = 4220..4290 and 6770..6840)
        for cap_z in (DOOR_TRACK_Z_BOT + 35.0, DOOR_TRACK_Z_TOP - 35.0):
            cap = bd.Pos(cx, DOOR_TRACK_Y - 35.0, cap_z) * bd.Box(160.0, 190.0, 70.0)
            col_parts.append(cap)

        # Hull-wall tie-back gusset pads reaching toward ring frames at Z=4280, 5520, 6400
        y_ring_clear = hull_y_at_x(DOOR_TRACK_X + 55.0, RING_R_IN - 4.0)
        gusset_y_len = max(20.0, y_ring_clear - (DOOR_TRACK_Y + 55.0))
        gusset_y_mid = (DOOR_TRACK_Y + 55.0) + gusset_y_len / 2.0
        for gz in (4280.0, 5520.0, 6400.0):
            g = bd.Pos(cx, gusset_y_mid, gz) * bd.Box(110.0, gusset_y_len, 120.0)
            col_parts.append(g)

    columns = col_parts[0].fuse(*col_parts[1:])
    columns.label = "door_track_columns"
    apply_material(columns, mat_dark_anodized)

    # 2. Twin precision vertical lift ball screws + guide strips strictly between end caps (Z = 4294..6766)
    rail_len = (DOOR_TRACK_Z_TOP - 74.0) - (DOOR_TRACK_Z_BOT + 74.0)
    rail_parts = []
    for sx in (-1, 1):
        cx = sx * DOOR_TRACK_X
        # Ball screw at Y = 3455 (radius 24 -> Y: 3431..3479, 26mm clear of spine at 3505)
        screw = bd.Pos(cx, 3455.0, z_mid) * bd.Cylinder(24.0, rail_len)
        rail_parts.append(screw)
        # Precision guide strip on front face of spine (Y = 3490..3502, 3mm clear of spine at 3505)
        guide = bd.Pos(cx, 3496.0, z_mid) * bd.Box(32.0, 12.0, rail_len)
        rail_parts.append(guide)
    rails = rail_parts[0].fuse(*rail_parts[1:])
    rails.label = "door_lift_screws"
    apply_material(rails, mat_steel_rail)

    # 3. Twin top vertical servo drive motors + gearboxes (Z = 6844..7080)
    motors = []
    for sx in (-1, 1):
        cx = sx * DOOR_TRACK_X
        gb = bd.Pos(cx, DOOR_TRACK_Y - 40.0, DOOR_TRACK_Z_TOP + 54.0) * bd.Box(160.0, 170.0, 100.0)
        mot = bd.Pos(cx, 3455.0, DOOR_TRACK_Z_TOP + 174.0) * bd.Cylinder(68.0, 140.0)
        motors.extend([gb, mot])
    drive_units = motors[0].fuse(*motors[1:])
    drive_units.label = "door_lift_drives"
    apply_material(drive_units, mat_titanium_frame)

    return bd.Compound(children=[columns, rails, drive_units], label=label)


def build_door_lift_carriage(label="door_lift_carriage"):
    """Moving vertical lift yoke carrying hollow horizontal retract actuator barrels (at lift=0)."""
    body_parts = []
    barrel_bores = []
    for sx in (-1, 1):
        cx = sx * DOOR_TRACK_X
        # Vertical carriage block riding cleanly INBOARD of guide strip (Y = 3308..3484, 6mm clear of 3490)
        block = bd.Pos(cx, 3396.0, SLOT_Z_CENTER) * bd.Box(176.0, 176.0, 520.0)
        # Upper leg rising from Z=5160 up to arched upper bridge beam at DOOR_BRIDGE_Z (5520)
        upper_leg = bd.Pos(cx, 3370.0, 5340.0) * bd.Box(120.0, 124.0, 420.0)
        body_parts.extend([block, upper_leg])

        # Vertical screw clearance bore through full carriage height (R=30 around R=24 screw -> 6mm gap)
        v_bore = bd.Pos(cx, 3455.0, 5150.0) * bd.Cylinder(30.0, 1200.0)
        barrel_bores.append(v_bore)

        # Twin horizontal retract actuator barrels at X = +/-2180, Z = 4780 & 5020, Y = 3100..3380
        # Front face at Y = 3380 leaves 10mm clean clearance from retracted door lat_bar (Y = 3390..3450)
        bx = sx * 2180.0
        for bz in (SLOT_Z_CENTER - 120.0, SLOT_Z_CENTER + 120.0):
            barrel = (
                bd.Pos(bx, 3240.0, bz)
                * bd.Rot(90, 0, 0)
                * bd.Cylinder(44.0, 280.0)
            )
            # Ribbed lug tying barrel to vertical carriage block (stops at Y=3380)
            web = bd.Pos(sx * 2250.0, 3340.0, bz) * bd.Box(140.0, 80.0, 84.0)
            body_parts.extend([barrel, web])

            # Hollow bore (R=32) for door's 26mm-radius telescoping retract shaft (6mm radial clearance)
            h_bore = (
                bd.Pos(bx, 3240.0, bz)
                * bd.Rot(90, 0, 0)
                * bd.Cylinder(32.0, 290.0)
            )
            barrel_bores.append(h_bore)

    # Arched upper structural tie-beam at Z = 5495..5575 (at lift=1150 -> Z = 6645..6725, 45mm below top cap!)
    # Radius 4030..4120 gives Y = 3295..3405 at X = +/-2320, staying completely clear of screw (Y=3455) & guide (3490)
    bridge = _arc_beam(4030.0, 4120.0, DOOR_BRIDGE_Z - 25.0, DOOR_BRIDGE_Z + 55.0, DOOR_TRACK_X)
    body_parts.append(bridge)

    carriage_body = body_parts[0].fuse(*body_parts[1:]) - barrel_bores
    carriage_body.label = "door_lift_yoke"
    apply_material(carriage_body, mat_titanium_frame)

    # 2. Horizontal retract drive motor caps mounted aft of barrels (Y = 2986..3096, 4mm clear of barrel)
    retract_motors = []
    for sx in (-1, 1):
        bx = sx * 2180.0
        for bz in (SLOT_Z_CENTER - 120.0, SLOT_Z_CENTER + 120.0):
            m_cap = (
                bd.Pos(bx, 3041.0, bz)
                * bd.Rot(90, 0, 0)
                * bd.Cylinder(38.0, 110.0)
            )
            retract_motors.append(m_cap)
    retract_drives = retract_motors[0].fuse(*retract_motors[1:])
    retract_drives.label = "door_retract_actuators"
    apply_material(retract_drives, mat_gold_mli)

    return bd.Compound(children=[carriage_body, retract_drives], label=label)


def build_pez_door_panel(label="pez_door_panel"):
    """Curved stainless Pez door skin, internal waffle ribs, shear latches, and retract shafts (closed)."""
    # 1. Outer curved 304L stainless steel door skin (R = HULL_R_IN..HULL_R_OUT, 8mm gap inside slot)
    skin_cyl = bd.Pos(0, 0, SLOT_Z_CENTER) * (
        bd.Cylinder(HULL_R_OUT, DOOR_H + 80.0) - bd.Cylinder(HULL_R_IN, DOOR_H + 84.0)
    )
    door_mask = _rounded_y_prism(DOOR_W, DOOR_H, DOOR_CORNER_R, 3400.0, 4650.0)
    door_skin = skin_cyl & door_mask
    door_skin.label = "pez_door_skin"
    apply_material(door_skin, mat_stainless_hull)

    # 2. Internal machined waffle stiffening rib cage (R = 4412..HULL_R_IN-2) trimmed inside door
    rib_cyl = bd.Pos(0, 0, SLOT_Z_CENTER) * (
        bd.Cylinder(HULL_R_IN - 2.0, DOOR_H) - bd.Cylinder(DOOR_RIB_R_IN, DOOR_H + 4.0)
    )
    rib_outer_mask = _rounded_y_prism(
        DOOR_W - 64.0, DOOR_H - 64.0, DOOR_CORNER_R - 32.0, 3400.0, 4600.0
    )
    pockets = []
    col_xs = (-1620.0, -1080.0, -540.0, 0.0, 540.0, 1080.0, 1620.0)
    row_zs = (SLOT_Z_CENTER - 210.0, SLOT_Z_CENTER + 210.0)
    for px in col_xs:
        for pz in row_zs:
            p = bd.Pos(px, 4150.0, pz) * bd.Box(450.0, 1100.0, 330.0)
            pockets.append(p)
    waffle_ribs = (rib_cyl & rib_outer_mask) - pockets
    waffle_ribs.label = "pez_door_waffle_ribs"
    apply_material(waffle_ribs, mat_dark_anodized)

    # 3. Eight aerospace-orange shear-pin locking dogs cleanly inboard of DOOR_RIB_R_IN (zero overlap)
    dogs = []
    for dx in (-1350.0, -450.0, 450.0, 1350.0):
        # Compute cylinder Y at outer corner |dx| + 80 so box sits strictly inside R = DOOR_RIB_R_IN - 4
        dy_max = hull_y_at_x(abs(dx) + 80.0, DOOR_RIB_R_IN - 4.0)
        dy_mid = dy_max - 16.0
        for sz in (-1, 1):
            dz = SLOT_Z_CENTER + sz * (DOOR_H / 2.0 - 65.0)
            dog = bd.Pos(dx, dy_mid, dz) * bd.Box(160.0, 32.0, 56.0)
            dogs.append(dog)
    shear_dogs = dogs[0].fuse(*dogs[1:])
    shear_dogs.label = "door_shear_latch_dogs"
    apply_material(shear_dogs, mat_accent_orange)

    # 4. Twin gooseneck retract brackets & telescoping chrome shafts (ride inside carriage bores)
    arm_parts = []
    for sx in (-1, 1):
        # Stop fore strut cleanly inside curved inner rib face at outer corner x = 1940 + 38 = 1978
        y_rib_clear = hull_y_at_x(1978.0, DOOR_RIB_R_IN - 4.0)  # ~3939
        # Lateral dog-leg bar at Y = 3680 (3650..3710 closed -> 3390..3450 retracted: 10mm clear of barrel!)
        y_bar = 3680.0
        for bz in (SLOT_Z_CENTER - 120.0, SLOT_Z_CENTER + 120.0):
            fore_len = y_rib_clear - (y_bar + 30.0)
            fore_strut = bd.Pos(sx * 1940.0, y_bar + 30.0 + fore_len / 2.0, bz) * bd.Box(
                76.0, fore_len, 72.0
            )
            lat_bar = bd.Pos(sx * 2060.0, y_bar, bz) * bd.Box(316.0, 60.0, 72.0)
            # Telescoping chrome retract shaft (R=26 inside R=32 barrel bore)
            # Spans Y = 3364..3650 closed -> moves to Y = 3104..3390 when retracted (-260 mm),
            # staying completely inside the hollow Y=3100..3380 barrel with 6mm radial clearance!
            shaft = (
                bd.Pos(sx * 2180.0, 3507.0, bz)
                * bd.Rot(90, 0, 0)
                * bd.Cylinder(26.0, 286.0)
            )
            arm_parts.extend([fore_strut, lat_bar, shaft])
        v_tie = bd.Pos(sx * 1940.0, y_bar + 36.0, SLOT_Z_CENTER) * bd.Box(72.0, 64.0, 240.0)
        arm_parts.append(v_tie)

    retract_arms = arm_parts[0].fuse(*arm_parts[1:])
    retract_arms.label = "door_retract_arms"
    apply_material(retract_arms, mat_steel_rail)

    return bd.Compound(children=[door_skin, waffle_ribs, shear_dogs, retract_arms], label=label)


@model
def door_track_frame():
    return build_door_track_frame()


@model
def door_lift_carriage():
    return build_door_lift_carriage()


@model
def pez_door_panel():
    return build_pez_door_panel()


if __name__ == "__main__":
    door_track_frame()
    door_lift_carriage()
    pez_door_panel()
