"""Torso spine structural assembly for Forge-H1.

Combines:
  - Off-the-shelf dual vertical 4040 T-slot aluminum spine columns (400 mm tall)
  - Off-the-shelf horizontal 2040 T-slot modular mounting rails (front electronics & rear battery)
  - CNC plasma-cut 6 mm 6061-T6 aluminum lower/mid/upper bulkheads, shoulder gantries & V-braces
  - CNC plasma-cut 3 mm A36 steel chest exo-ribs, sternum louver plate & quick-swap battery cradle
  - 48V Li-ion battery pack, onboard compute module (Jetson Orin class), PDB, and shoulder/neck actuators
"""

from __future__ import annotations

import math

import build123d as bd
from cad import model

from lib.actuators import build_qdd_output_hubs, build_qdd_stator
from lib.extrusions import extrusion_2040, extrusion_4040
from lib.materials import (
    apply_battery_band,
    apply_battery_pack,
    apply_electronics,
    apply_plasma_aluminum,
    apply_plasma_steel,
)
from lib.plasma_plate import make_plasma_cheek_plate
from lib.specs import (
    EXT_4040,
    HOLE_M6,
    HOLE_M8,
    QDD_56,
    QDD_76,
    SPINE_LEN,
    SPINE_X,
    SPINE_Y,
    T_ALU,
    T_STEEL,
    X_SHOULDER_INNER,
    X_SHOULDER_OUTER,
    Y_NECK,
    Z_NECK_YAW_Z0,
    Z_PELVIS_TOP,
    Z_SHOULDER,
    Z_SPINE_Z0,
    Z_SPINE_Z1,
    Z_TORSO_MID,
    Z_TORSO_TOP,
    Z_TORSO_Z0,
)


# ---------------------------------------------------------------------------
# Plasma-Cut Flat Plate Factories (in XY plane, Z = 0..t, reused for DXF nesting!)
# ---------------------------------------------------------------------------
def _torso_lower_bulkhead() -> bd.Part:
    """6 mm plasma Al lower torso bulkhead (Z = 1000 .. 1006), bolts to waist_yaw hub & 4040 columns."""
    pts = [
        (-95.0, -78.0),
        (95.0, -78.0),
        (115.0, -40.0),
        (115.0, 48.0),
        (85.0, 74.0),
        (-85.0, 74.0),
        (-115.0, 48.0),
        (-115.0, -40.0),
    ]
    with bd.BuildSketch() as sk:
        bd.Polygon(*pts, align=None)
        bd.fillet(sk.vertices(), 10.0)
        # Waist output hub bolt pattern at (0, 0)
        bd.Circle(10.0, mode=bd.Mode.SUBTRACT)
        ring = [(18.0 * math.cos(2 * math.pi * i / 6), 18.0 * math.sin(2 * math.pi * i / 6)) for i in range(6)]
        with bd.Locations(*ring):
            bd.Circle(HOLE_M6 / 2.0, mode=bd.Mode.SUBTRACT)
        # Dual 4040 column end-tap M8 mounting holes at (±SPINE_X, SPINE_Y)
        with bd.Locations((-SPINE_X, SPINE_Y), (SPINE_X, SPINE_Y)):
            bd.Circle(HOLE_M8 / 2.0, mode=bd.Mode.SUBTRACT)
        # Plasma truss lightening cutouts
        with bd.Locations((0.0, -48.0)):
            bd.RectangleRounded(74.0, 22.0, 6.0, mode=bd.Mode.SUBTRACT)
        with bd.Locations((0.0, 48.0)):
            bd.RectangleRounded(66.0, 20.0, 6.0, mode=bd.Mode.SUBTRACT)
    solid = bd.extrude(sk.sketch, amount=T_ALU)
    solid.label = "torso_lower_bulkhead"
    return apply_plasma_aluminum(solid)


def _torso_mid_bulkhead() -> bd.Part:
    """6 mm plasma Al mid electronics deck (Z = 1200 .. 1206) with 40.4x40.4 pass-through windows for 4040 columns."""
    # Fits cleanly inside X = -85..+85 (between chest exo-ribs) and Y = -78..+48 (clears rear battery bay!)
    with bd.BuildSketch() as sk:
        bd.RectangleRounded(170.0, 126.0, 8.0)
        # Shift polygon/sketch? Build explicitly centered at Y = -15 (spans Y = -78 .. +48)
    with bd.BuildSketch() as sk:
        with bd.Locations((0.0, -15.0)):
            bd.RectangleRounded(170.0, 126.0, 8.0)
        # Clean open side-notches for the dual vertical 4040 columns (X = ±(44.7..85.0), 0.3 mm slip fit, zero edge slivers!)
        for sx in (-1.0, 1.0):
            with bd.Locations((sx * 69.85, SPINE_Y)):
                bd.RectangleRounded(50.3, EXT_4040 + 0.6, 3.0, mode=bd.Mode.SUBTRACT)
        # Cable routing & cooling cutouts between spine columns
        with bd.Locations((0.0, 10.0)):
            bd.RectangleRounded(52.0, 38.0, 8.0, mode=bd.Mode.SUBTRACT)
        with bd.Locations((0.0, -48.0)):
            bd.RectangleRounded(100.0, 24.0, 6.0, mode=bd.Mode.SUBTRACT)
    solid = bd.extrude(sk.sketch, amount=T_ALU)
    solid.label = "torso_mid_bulkhead"
    return apply_plasma_aluminum(solid)


def _torso_upper_bulkhead() -> bd.Part:
    """6 mm plasma Al upper shoulder gantry bulkhead (Z = 1406 .. 1412, spans X = -204..+204)."""
    pts = [
        (-135.0, -72.0),
        (135.0, -72.0),
        (204.0, -44.0),
        (204.0, 44.0),
        (135.0, 68.0),
        (-135.0, 68.0),
        (-204.0, 44.0),
        (-204.0, -44.0),
    ]
    with bd.BuildSketch() as sk:
        bd.Polygon(*pts, align=None)
        bd.fillet(sk.vertices(), 10.0)
        # Dual 4040 column end-tap M8 holes at (±SPINE_X, SPINE_Y)
        with bd.Locations((-SPINE_X, SPINE_Y), (SPINE_X, SPINE_Y)):
            bd.Circle(HOLE_M8 / 2.0, mode=bd.Mode.SUBTRACT)
        # Neck yaw actuator bolt ring & cable bore at (0, Y_NECK)
        with bd.Locations((0.0, Y_NECK)):
            bd.Circle(10.0, mode=bd.Mode.SUBTRACT)
        n_ring = [
            (24.0 * math.cos(2 * math.pi * i / 6), Y_NECK + 24.0 * math.sin(2 * math.pi * i / 6))
            for i in range(6)
        ]
        with bd.Locations(*n_ring):
            bd.Circle(HOLE_M6 / 2.0, mode=bd.Mode.SUBTRACT)
        # Shoulder wing plasma truss lightening cutouts
        for sx in (-130.0, 130.0):
            with bd.Locations((sx, 0.0)):
                bd.RectangleRounded(48.0, 38.0, 8.0, mode=bd.Mode.SUBTRACT)
        # Shoulder gantry vertical cheek tab/bolt holes (X = ±161 and ±197)
        for sx in (-161.0, 161.0, -197.0, 197.0):
            with bd.Locations((sx, -24.0), (sx, 24.0)):
                bd.Circle(HOLE_M6 / 2.0, mode=bd.Mode.SUBTRACT)
    solid = bd.extrude(sk.sketch, amount=T_ALU)
    solid.label = "torso_upper_bulkhead"
    return apply_plasma_aluminum(solid)


def _shoulder_gantry_cheek() -> bd.Part:
    """6 mm plasma Al vertical cheek hanging from upper bulkhead (Z=1406) around shoulder_pitch QDD_76 (Z=1355)."""
    # Local Y = upward (+Z from Z=1355 to Z=1406 -> arm_len = 51.0 mm)
    return make_plasma_cheek_plate(
        joint_r=43.0,
        arm_len=Z_SPINE_Z1 - Z_SHOULDER,  # 51.0 mm
        arm_w=82.0,
        bore_d=QDD_76["bore_od"],
        thickness=T_ALU,
        bolt_ring_r=33.0,
        bolt_ring_n=6,
        bolt_ring_d=HOLE_M6,
        arm_holes=[(-24.0, 42.0, HOLE_M6), (24.0, 42.0, HOLE_M6)],
        material="aluminum",
        label="shoulder_gantry_cheek",
    )


def _shoulder_v_brace() -> bd.Part:
    """6 mm plasma Al diagonal V-brace truss linking 4040 spine outer rib (X=88) to shoulder inner cheek (X=158)."""
    # Local X = radial span 0..70 mm (X=88..158), Local Y = Z relative to Z=1260 (0..146 -> Z=1260..1406)
    pts = [
        (0.0, 0.0),
        (16.0, 0.0),
        (70.0, 82.0),
        (70.0, 146.0),
        (0.0, 146.0),
    ]
    with bd.BuildSketch() as sk:
        bd.Polygon(*pts, align=None)
        bd.fillet(sk.vertices(), 5.0)
        # Triangular weight-relief pocket (generous plasma corners R6)
        tri = [(14.0, 40.0), (54.0, 96.0), (54.0, 130.0), (14.0, 130.0)]
        bd.Polygon(*tri, align=None, mode=bd.Mode.SUBTRACT)
    # Re-build cleanly with filleted inner pocket
    with bd.BuildSketch() as sk_out:
        bd.Polygon(*pts, align=None)
        bd.fillet(sk_out.vertices(), 5.0)
    with bd.BuildSketch() as sk_in:
        bd.Polygon((16.0, 48.0), (54.0, 98.0), (54.0, 128.0), (16.0, 128.0), align=None)
        bd.fillet(sk_in.vertices(), 6.0)
    solid = bd.extrude(sk_out.sketch.face() - sk_in.sketch.face(), amount=T_ALU)
    solid.label = "shoulder_v_brace"
    return apply_plasma_aluminum(solid)


def _chest_exo_rib() -> bd.Part:
    """3 mm plasma steel profiled vertical chest exo-rib flanking the 4040 columns (Z = 1006 .. 1406)."""
    # Local X = world Y (-92 .. +30), Local Y = height above Z_SPINE_Z0=1006 (0 .. 400)
    pts = [
        (-74.0, 0.0),
        (30.0, 0.0),
        (30.0, 400.0),
        (-72.0, 400.0),
        (-92.0, 350.0),
        (-92.0, 210.0),
        (-76.0, 140.0),
    ]
    with bd.BuildSketch() as sk_out:
        bd.Polygon(*pts, align=None)
        bd.fillet(sk_out.vertices(), 8.0)
    # Three aerospace truss lightening cutouts along the rib
    cutouts = []
    for y_c, h_c, x_c, w_c in [
        (68.0, 80.0, -48.0, 28.0),
        (195.0, 92.0, -52.0, 36.0),
        (320.0, 92.0, -52.0, 36.0),
    ]:
        with bd.BuildSketch() as sk_c:
            with bd.Locations((x_c, y_c)):
                bd.RectangleRounded(w_c, h_c, 8.0)
        cutouts.append(sk_c.sketch.face())
    # M8 mounting holes into the 4040 column side T-slot (Y = SPINE_Y = +10)
    with bd.BuildSketch() as sk_h:
        for hz in (35.0, 125.0, 245.0, 365.0):
            with bd.Locations((SPINE_Y, hz)):
                bd.Circle(HOLE_M8 / 2.0)
    face = sk_out.sketch.face() - (cutouts + list(sk_h.sketch.faces()))
    solid = bd.extrude(face, amount=T_STEEL)
    solid.label = "chest_exo_rib"
    return apply_plasma_steel(solid)


def _sternum_guard_plate() -> bd.Part:
    """3 mm plasma steel front chest armor / ventilation louver plate bridging chest exo-ribs."""
    # X = -85..+85 (170 mm), Z = 1225..1365 (140 mm)
    pts = [
        (-85.0, -70.0),
        (85.0, -70.0),
        (85.0, 50.0),
        (65.0, 70.0),
        (-65.0, 70.0),
        (-85.0, 50.0),
    ]
    with bd.BuildSketch() as sk:
        bd.Polygon(*pts, align=None)
        bd.fillet(sk.vertices(), 8.0)
        # Bold horizontal plasma-cut louver cooling vents
        for yv, wv in ((34.0, 96.0), (10.0, 112.0), (-14.0, 102.0), (-38.0, 82.0)):
            with bd.Locations((0.0, yv)):
                bd.RectangleRounded(wv, 10.0, 4.0, mode=bd.Mode.SUBTRACT)
        # Corner mounting holes
        for hx, hy in ((-72.0, -54.0), (72.0, -54.0), (-72.0, 36.0), (72.0, 36.0)):
            with bd.Locations((hx, hy)):
                bd.Circle(HOLE_M6 / 2.0, mode=bd.Mode.SUBTRACT)
    solid = bd.extrude(sk.sketch, amount=T_STEEL)
    solid.label = "sternum_guard_plate"
    return apply_plasma_steel(solid)


def _battery_back_plate() -> bd.Part:
    """3 mm plasma steel quick-swap battery cradle backplate bolted to rear 2040 T-slot rails."""
    with bd.BuildSketch() as sk:
        bd.RectangleRounded(164.0, 240.0, 8.0)
        # Weight relief cutouts
        for cy in (-55.0, 0.0, 55.0):
            with bd.Locations((0.0, cy)):
                bd.RectangleRounded(92.0, 34.0, 8.0, mode=bd.Mode.SUBTRACT)
        # M6 T-nut mounting holes matching rear 2040 rails
        for hx in (-62.0, 0.0, 62.0):
            for hy in (-100.0, 100.0):
                with bd.Locations((hx, hy)):
                    bd.Circle(HOLE_M6 / 2.0, mode=bd.Mode.SUBTRACT)
    solid = bd.extrude(sk.sketch, amount=T_STEEL)
    solid.label = "battery_cradle_back"
    return apply_plasma_steel(solid)


def _battery_shelf_plate() -> bd.Part:
    """3 mm plasma steel horizontal bottom battery support tray."""
    with bd.BuildSketch() as sk:
        bd.RectangleRounded(156.0, 68.0, 6.0)
        bd.RectangleRounded(96.0, 30.0, 6.0, mode=bd.Mode.SUBTRACT)
    solid = bd.extrude(sk.sketch, amount=T_STEEL)
    solid.label = "battery_cradle_shelf"
    return apply_plasma_steel(solid)


def _battery_side_flange() -> bd.Part:
    """3 mm plasma steel side retention flange for quick-swap battery pack."""
    # Local X = Y span (0..68), Local Y = Z height (0..185)
    pts = [
        (0.0, 0.0),
        (68.0, 0.0),
        (68.0, 145.0),
        (36.0, 185.0),
        (0.0, 185.0),
    ]
    with bd.BuildSketch() as sk:
        bd.Polygon(*pts, align=None)
        bd.fillet(sk.vertices(), 6.0)
        with bd.Locations((34.0, 75.0)):
            bd.RectangleRounded(32.0, 86.0, 8.0, mode=bd.Mode.SUBTRACT)
    solid = bd.extrude(sk.sketch, amount=T_STEEL)
    solid.label = "battery_cradle_side"
    return apply_plasma_steel(solid)


# ---------------------------------------------------------------------------
# Torso Link Builder
# ---------------------------------------------------------------------------
def build_torso_parts() -> list[bd.Part]:
    """Return all placed parts belonging to the torso link in world coordinates."""
    parts: list[bd.Part] = []

    # 1. Waist yaw output hub (spans Z = 994.5 .. 1000.0, mating flush under Torso Lower Bulkhead!)
    z_waist_c = Z_PELVIS_TOP + QDD_76["stator_len"] / 2.0  # 979.0
    for h in build_qdd_output_hubs(QDD_76, parent_cheek_t=5.0, double_shear=False, label="waist_yaw_hub"):
        parts.append(bd.Pos(0.0, 0.0, z_waist_c) * h)

    # 2. 6 mm Plasma Al Lower, Mid, and Upper Bulkheads
    parts.append(bd.Pos(0.0, 0.0, Z_TORSO_Z0) * _torso_lower_bulkhead())
    parts.append(bd.Pos(0.0, 0.0, Z_TORSO_MID) * _torso_mid_bulkhead())
    parts.append(bd.Pos(0.0, 0.0, Z_SPINE_Z1) * _torso_upper_bulkhead())

    # 3. Dual Vertical 4040 T-Slot Aluminum Spine Columns (X = ±65, Y = +10, Z = 1006 .. 1406)
    col_proto = extrusion_4040(SPINE_LEN, label="spine_4040")
    col_l = bd.Pos(SPINE_X, SPINE_Y, Z_SPINE_Z0) * col_proto
    col_l.label = "torso_spine_4040_left"
    col_r = bd.Pos(-SPINE_X, SPINE_Y, Z_SPINE_Z0) * col_proto
    col_r.label = "torso_spine_4040_right"
    parts.extend([col_l, col_r])

    # 4. Four Horizontal 2040 T-Slot Modular Rails (X = -85 .. +85, flush to front/rear of 4040 columns!)
    # extrusion_2040 has X=20, Y=40, Z=L -> map local X->Y (20 mm), local Y->Z (40 mm), local Z->+X (170 mm)
    rail_proto = extrusion_2040(170.0, label="torso_rail_2040")
    rail_loc = lambda y_c, z_c: bd.Location(bd.Plane(origin=(-85.0, y_c, z_c), x_dir=(0, 1, 0), z_dir=(1, 0, 0)))
    for name, yc, zc in (
        ("torso_front_rail_lower", -20.0, 1100.0),   # Y = -30..-10, Z = 1080..1120
        ("torso_front_rail_upper", -20.0, 1320.0),   # Y = -30..-10, Z = 1300..1340
        ("torso_rear_rail_lower", 40.0, 1090.0),     # Y = +30..+50, Z = 1070..1110
        ("torso_rear_rail_upper", 40.0, 1310.0),     # Y = +30..+50, Z = 1290..1330
    ):
        r = rail_loc(yc, zc) * rail_proto
        r.label = name
        parts.append(r)

    # 5. Twin 3 mm Plasma Steel Chest Exo-Ribs (X = +85..+88 and -88..-85, flush against 4040 columns!)
    # Explicit basis: local X -> +Y, local Y -> +Z, local Z -> +X
    rib_proto = _chest_exo_rib()
    rib_l = bd.Location(bd.Plane(origin=(85.0, 0.0, Z_SPINE_Z0), x_dir=(0, 1, 0), z_dir=(1, 0, 0))) * rib_proto
    rib_l.label = "chest_exo_rib_left"
    rib_r = bd.Location(bd.Plane(origin=(-85.0 - T_STEEL, 0.0, Z_SPINE_Z0), x_dir=(0, 1, 0), z_dir=(1, 0, 0))) * rib_proto
    rib_r.label = "chest_exo_rib_right"
    parts.extend([rib_l, rib_r])

    # 6. Front Sternum Guard Plate (Y = -95..-92, Z = 1225..1365, bridging between chest exo-ribs)
    sternum_loc = bd.Location(bd.Plane(origin=(0.0, -92.0, 1295.0), x_dir=(1, 0, 0), z_dir=(0, -1, 0)))
    sternum = sternum_loc * _sternum_guard_plate()
    parts.append(sternum)

    # 7. Onboard Compute Module (upper front bay) & Power Distribution Box (lower front bay)
    # Mounted flush on front face of front 2040 rails (Y = -30.0 -> spans Y = -68..-30)
    compute = bd.Pos(0.0, -49.0, 1272.0) * bd.Box(136.0, 38.0, 118.0)
    compute.label = "compute_module_orin"
    apply_electronics(compute)

    pdb = bd.Pos(0.0, -49.0, 1132.0) * bd.Box(136.0, 38.0, 110.0)
    pdb.label = "power_distribution_box"
    apply_electronics(pdb)
    parts.extend([compute, pdb])

    # 8. Quick-Swap 48V Li-Ion Battery Pack + 3 mm Plasma Steel Cradle (mounted on rear 2040 rails Y = +50)
    bat_back_loc = bd.Location(bd.Plane(origin=(0.0, 50.0, 1200.0), x_dir=(1, 0, 0), z_dir=(0, 1, 0)))
    parts.append(bat_back_loc * _battery_back_plate())  # Y = +50 .. +53

    # Bottom shelf (Z = 1101 .. 1104, Y = +53 .. +121)
    parts.append(bd.Pos(0.0, 87.0, 1101.0) * _battery_shelf_plate())

    # Side retention flanges (X = +75..+78 and -78..-75, Y = +53..+121, Z = 1104..1289)
    flange_proto = _battery_side_flange()
    fl_l = bd.Location(bd.Plane(origin=(75.0, 53.0, 1104.0), x_dir=(0, 1, 0), z_dir=(1, 0, 0))) * flange_proto
    fl_l.label = "battery_cradle_side_left"
    fl_r = bd.Location(bd.Plane(origin=(-75.0 - T_STEEL, 53.0, 1104.0), x_dir=(0, 1, 0), z_dir=(1, 0, 0))) * flange_proto
    fl_r.label = "battery_cradle_side_right"
    parts.extend([fl_l, fl_r])

    # 48V Li-Ion Battery Pack Brick (X = -74..+74, Y = +53.5..+118.5, Z = 1104.5..1304.5 -> 0.5 mm slip clearance!)
    bat_body = bd.Pos(0.0, 86.0, 1204.5) * bd.Box(148.0, 65.0, 200.0)
    bat_body.label = "battery_pack_48v"
    apply_battery_pack(bat_body)
    bat_band = bd.Pos(0.0, 118.5 + 1.0, 1260.0) * bd.Box(132.0, 2.0, 22.0)
    bat_band.label = "battery_hv_band"
    apply_battery_band(bat_band)
    parts.extend([bat_body, bat_band])

    # 9. Left & Right Shoulder Gantry Cantilevers (6 mm Plasma Al Cheeks + V-Braces + Shoulder Pitch QDD-76)
    sh_cheek_proto = _shoulder_gantry_cheek()
    brace_proto = _shoulder_v_brace()
    for tag, s in (("l", 1), ("r", -1)):
        # Inner cheek X = s*(158..164), Outer cheek X = s*(194..200)
        # Explicit basis: local X -> +Y, local Y -> +Z, local Z -> +X
        x_in_0 = X_SHOULDER_INNER if s > 0 else -(X_SHOULDER_INNER + T_ALU)
        x_out_0 = X_SHOULDER_OUTER if s > 0 else -(X_SHOULDER_OUTER + T_ALU)
        c_in = bd.Location(bd.Plane(origin=(x_in_0, 0.0, Z_SHOULDER), x_dir=(0, 1, 0), z_dir=(1, 0, 0))) * sh_cheek_proto
        c_in.label = f"{tag}_shoulder_gantry_inner"
        c_out = bd.Location(bd.Plane(origin=(x_out_0, 0.0, Z_SHOULDER), x_dir=(0, 1, 0), z_dir=(1, 0, 0))) * sh_cheek_proto
        c_out.label = f"{tag}_shoulder_gantry_outer"
        parts.extend([c_in, c_out])

        # Front & rear diagonal V-braces (Y = -44..-38 and Y = +38..+44, spanning X = s*88..s*158)
        for y_tag, y_orig, z_dir in (("front", -38.0, (0, -1, 0)), ("rear", 38.0, (0, 1, 0))):
            # Explicit basis: local X -> s*X (outward), local Y -> +Z, local Z -> z_dir
            # Check right-hand rule: if x_dir = (s, 0, 0) and z_dir = (0, d, 0), then y_dir = z_dir x x_dir = (0,0,-s*d)!
            # To guarantee local Y -> +Z, choose z_dir and offset so extrusion goes cleanly into [-44..-38] or [+38..+44]!
            if s > 0:
                # x_dir = (+1, 0, 0), y_dir = (0, 0, +1) -> z_dir = x_dir x y_dir = (0, -1, 0)
                y_start = -38.0 if y_tag == "front" else 44.0
                loc_b = bd.Location(bd.Plane(origin=(88.0, y_start, 1260.0), x_dir=(1, 0, 0), z_dir=(0, -1, 0)))
            else:
                # x_dir = (-1, 0, 0), y_dir = (0, 0, +1) -> z_dir = x_dir x y_dir = (0, +1, 0)
                y_start = -44.0 if y_tag == "front" else 38.0
                loc_b = bd.Location(bd.Plane(origin=(-88.0, y_start, 1260.0), x_dir=(-1, 0, 0), z_dir=(0, 1, 0)))
            b = loc_b * brace_proto
            b.label = f"{tag}_shoulder_v_brace_{y_tag}"
            parts.append(b)

        # Shoulder pitch QDD-76 stator (centered at X = s*179.0, axis outward along s*X)
        x_sp_c = s * (X_SHOULDER_INNER + T_ALU + QDD_76["stator_len"] / 2.0)  # s*179.0
        for p in build_qdd_stator(QDD_76, label=f"{tag}_shoulder_pitch_actuator"):
            rot_sp = bd.Rot(0, 90 * s, 0)
            parts.append(bd.Pos(x_sp_c, 0.0, Z_SHOULDER) * rot_sp * p)

    # 10. Neck yaw QDD-56 stator mounted flush on Torso Upper Bulkhead (Z = 1412 .. 1436)
    z_ny_c = Z_NECK_YAW_Z0 + QDD_56["stator_len"] / 2.0  # 1424.0
    for p in build_qdd_stator(QDD_56, label="neck_yaw_actuator"):
        parts.append(bd.Pos(0.0, Y_NECK, z_ny_c) * p)

    return parts


def get_torso_plasma_plates() -> list[tuple[str, str, int, bd.Part]]:
    """Return unique torso plasma-cut plates `(name, stock, qty, flat_solid)` for DXF nesting."""
    return [
        # 6 mm aluminum plates
        ("torso_lower_bulkhead", "alu_6mm", 1, _torso_lower_bulkhead()),
        ("torso_mid_bulkhead", "alu_6mm", 1, _torso_mid_bulkhead()),
        ("torso_upper_bulkhead", "alu_6mm", 1, _torso_upper_bulkhead()),
        ("shoulder_gantry_cheek", "alu_6mm", 4, _shoulder_gantry_cheek()),
        ("shoulder_v_brace", "alu_6mm", 4, _shoulder_v_brace()),
        # 3 mm steel plates
        ("chest_exo_rib", "steel_3mm", 2, _chest_exo_rib()),
        ("sternum_guard_plate", "steel_3mm", 1, _sternum_guard_plate()),
        ("battery_cradle_back", "steel_3mm", 1, _battery_back_plate()),
        ("battery_cradle_shelf", "steel_3mm", 1, _battery_shelf_plate()),
        ("battery_cradle_side", "steel_3mm", 2, _battery_side_flange()),
    ]


@model
def torso_assembly():
    """Standalone Torso Spine & Shoulder Gantry assembly."""
    return bd.Compound(children=build_torso_parts(), label="torso")


if __name__ == "__main__":
    torso_assembly()
