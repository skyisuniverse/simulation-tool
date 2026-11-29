"""All-Electric 35-Tonne Pedestal Bulk Cargo Cranes for the EV-140 Bulker Ship.

Each crane consists of 4 cleanly articulated solid links with zero overlap across motion:
  1. Fixed cylindrical pedestal + flanged base collar + slewing ring (on main deck)
  2. Slewing electric winch/inverter machinery house + panoramic operator cab + A-frame gantry
  3. Luffing tapered box-girder jib boom (16.2 m outreach, as-built 40 deg elevation)
  4. Counter-balanced clamshell bulk grab bucket suspended vertically via hoist wires
     (coupled by gear_pair so the grab hangs plumb vertical at every luff angle!)
"""

from __future__ import annotations

import math

import build123d as bd
from bd_materials import metals
from cad import model
from cad.build123d import configuration_sequence, gear_pair, materials, mechanism_state, paint

import spec

JIB_LEN = 16_200.0
JIB_HEEL_DX = 2_380.0     # Cleanly forward of turret front wall (xc + 1,950)
JIB_HEEL_Z = spec.CRANE_SLEW_Z + 1_300.0  # 24,500 mm
JIB_AS_BUILT_DEG = 40.0   # As-built stowed/ready elevation (>1.0 m clear of next crane)
GRAB_DROP_Z = 5_400.0     # Vertical hoist cable length from jib tip to grab head


def _steel_mat(hex_color: str, roughness: float = 0.42):
    mat = materials.powder_coat(hex_color, finish="satin", substrate=metals.mild_steel())
    mat.pbr = mat.pbr.override(roughness=roughness)
    return mat


def _build_pedestal(xc: float, idx: int) -> bd.Solid:
    """Fixed cylindrical crane pedestal standing on main deck Z = 13,500 to Z = 23,180."""
    z0 = spec.DECK_Z
    h_ped = spec.CRANE_PEDESTAL_H - 20.0  # 20 mm bearing clearance below turret
    r = spec.CRANE_PEDESTAL_R

    column = bd.Pos(xc, 0.0, z0) * bd.Cylinder(
        radius=r,
        height=h_ped,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    base_collar = bd.Pos(xc, 0.0, z0) * bd.Cylinder(
        radius=r + 220.0,
        height=620.0,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    top_flange = bd.Pos(xc, 0.0, z0 + h_ped - 320.0) * bd.Cylinder(
        radius=r + 190.0,
        height=320.0,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    door_frame = bd.Pos(xc, -(r + 60.0), z0 + 200.0) * bd.Box(
        850.0,
        240.0,
        2_000.0,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )

    ped = column + base_collar + top_flange + door_frame
    sol = ped.solids()[0]
    sol.label = f"crane_{idx}_pedestal"
    sol.material = _steel_mat(spec.COLOR_CRANE_DARK, roughness=0.50)

    mat_amber = _steel_mat(spec.COLOR_CRANE, roughness=0.38)
    ring_faces = [f for f in sol.faces() if f.bounding_box().min.Z >= z0 + h_ped - 340.0]
    if ring_faces:
        paint(sol, ring_faces, mat_amber)
    return sol


def _build_turret(xc: float, idx: int) -> bd.Solid:
    """Slewing electric machinery house, panoramic operator cab, A-frame top tower, and boom lugs."""
    z0 = spec.CRANE_SLEW_Z + 10.0  # 30 mm clean air gap above pedestal top (23,180)

    turntable = bd.Pos(xc, 0.0, z0) * bd.Cylinder(
        radius=spec.CRANE_PEDESTAL_R + 170.0,
        height=380.0,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )

    # Machinery house spans xc - 2,750 .. xc + 1,850 (length 4,600 mm -> 530 mm behind jib heel!)
    house_l = 4_600.0
    house_w = 2_900.0
    house_h = 4_400.0
    house_xc = xc - 450.0
    house = bd.Pos(house_xc, 0.0, z0 + 360.0) * bd.Box(
        house_l,
        house_w,
        house_h,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )

    # Tapered upper A-frame gantry tower for luffing sheaves
    a_pts = [
        (xc - 2_350.0, z0 + 360.0 + house_h - 60.0),
        (xc + 1_050.0, z0 + 360.0 + house_h - 60.0),
        (xc - 450.0, z0 + 7_000.0),
        (xc - 1_450.0, z0 + 7_000.0),
    ]
    a_face = bd.Face(bd.Wire.make_polygon([bd.Vector(x, 0.0, z) for x, z in a_pts]))
    if a_face.normal_at().Y < 0:
        a_face = -a_face
    a_legs = [
        bd.Pos(0.0, y_sign * 950.0, 0.0) * bd.extrude(a_face, amount=240.0, both=True)
        for y_sign in (-1.0, 1.0)
    ]
    top_sheave_bar = bd.Pos(xc - 950.0, 0.0, z0 + 6_750.0) * bd.Box(
        950.0,
        2_300.0,
        420.0,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.CENTER),
    )

    # Cantilevered panoramic operator cab on starboard side (-Y)
    cab = bd.Pos(xc + 650.0, -(house_w / 2.0 + 580.0), z0 + 950.0) * bd.Box(
        2_050.0,
        1_250.0,
        2_350.0,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )

    # Twin forward jib heel clevis lugs at Y = ±640 (inner clear span = 1,040 mm > jib 800 mm!)
    lugs = []
    for y_sign in (-1.0, 1.0):
        lug = bd.Pos(xc + 2_180.0, y_sign * 640.0, JIB_HEEL_Z) * bd.Box(
            980.0,
            240.0,
            920.0,
            align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.CENTER),
        )
        lugs.append(lug)

    turret = turntable + house + top_sheave_bar + cab
    for p in a_legs + lugs:
        turret = turret + p

    sol = turret.solids()[0]
    sol.label = f"crane_{idx}_turret"
    sol.material = _steel_mat(spec.COLOR_CRANE, roughness=0.38)

    mat_dark = _steel_mat(spec.COLOR_CRANE_DARK, roughness=0.46)
    mat_glass = _steel_mat(spec.COLOR_GLASS, roughness=0.14)
    cab_front_faces = [
        f
        for f in sol.faces()
        if f.center().Y < -(house_w / 2.0 + 100.0) and f.normal_at().X > 0.85
    ]
    if cab_front_faces:
        paint(sol, cab_front_faces, mat_glass)

    base_faces = [f for f in sol.faces() if f.bounding_box().max.Z <= z0 + 400.0]
    if base_faces:
        paint(sol, base_faces, mat_dark)

    return sol


def _build_jib(xc: float, idx: int) -> bd.Solid:
    """Tapered marine box-girder jib boom built horizontally along +X from heel (0 deg)."""
    x_heel = xc + JIB_HEEL_DX
    z_heel = JIB_HEEL_Z

    # Root sits strictly inside the ±520 inner clevis span (width 800 mm -> 120 mm clear each side)
    # and starts at x_heel + 160 (well forward of turret front wall at xc + 1,850!)
    f0 = bd.Plane.YZ.offset(x_heel + 120.0) * bd.Pos(0.0, z_heel) * bd.Rectangle(800.0, 1_050.0)
    f1 = bd.Plane.YZ.offset(x_heel + JIB_LEN) * bd.Pos(0.0, z_heel) * bd.Rectangle(520.0, 580.0)
    boom = bd.loft([f0, f1], ruled=True)

    # Boom heel hinge pin barrel (width 980 mm -> clears inner lug faces ±520 by 30 mm each side)
    heel_hub = (
        bd.Pos(x_heel, 0.0, z_heel)
        * bd.Rot(90.0, 0.0, 0.0)
        * bd.Cylinder(radius=330.0, height=980.0)
    )

    # Sleek rounded boom head sheave nose projecting cleanly forward to clear vertical cables
    head_block = bd.Pos(x_heel + JIB_LEN + 220.0, 0.0, z_heel) * bd.Box(
        480.0,
        580.0,
        560.0,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.CENTER),
    )
    sheave = (
        bd.Pos(x_heel + JIB_LEN + 540.0, 0.0, z_heel)
        * bd.Rot(90.0, 0.0, 0.0)
        * bd.Cylinder(radius=300.0, height=440.0)
    )

    jib = boom + heel_hub + head_block + sheave
    sol = jib.solids()[0]
    sol.label = f"crane_{idx}_jib"
    sol.material = _steel_mat(spec.COLOR_CRANE, roughness=0.38)

    mat_dark = _steel_mat(spec.COLOR_CRANE_DARK, roughness=0.45)
    head_faces = [f for f in sol.faces() if f.bounding_box().min.X >= x_heel + JIB_LEN - 100.0]
    if head_faces:
        paint(sol, head_faces, mat_dark)
    return sol


def _build_bulk_grab(xc: float, idx: int) -> bd.Solid:
    """Hoist cables + 4-rope clamshell dry-bulk grab bucket suspended vertically from jib sheave."""
    x_tip = xc + JIB_HEEL_DX + JIB_LEN + 540.0
    z_tip = JIB_HEEL_Z

    # Start cables cleanly below rotated boom head clearance circle for all luff angles 22..72 deg
    cable_top_offset = 920.0
    cable_h = GRAB_DROP_Z - cable_top_offset
    cables = [
        bd.Pos(x_tip, y_sign * 140.0, z_tip - GRAB_DROP_Z)
        * bd.Cylinder(
            radius=32.0,
            height=cable_h,
            align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
        )
        for y_sign in (-1.0, 1.0)
    ]

    # Small equalizer spreader bar right below sheave clearance
    spreader = bd.Pos(x_tip, 0.0, z_tip - cable_top_offset - 120.0) * bd.Box(
        160.0,
        400.0,
        120.0,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )

    # Grab head block
    z_head = z_tip - GRAB_DROP_Z
    head = bd.Pos(x_tip, 0.0, z_head - 450.0) * bd.Box(
        1_050.0,
        920.0,
        500.0,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )

    # Sculpted closed clamshell dry-bulk grab bucket
    jaw_pts = [
        (x_tip - 1_050.0, z_head - 1_100.0),
        (x_tip - 880.0, z_head - 2_250.0),
        (x_tip, z_head - 2_550.0),
        (x_tip + 880.0, z_head - 2_250.0),
        (x_tip + 1_050.0, z_head - 1_100.0),
        (x_tip + 520.0, z_head - 430.0),
        (x_tip - 520.0, z_head - 430.0),
    ]
    jaw_face = bd.Face(bd.Wire.make_polygon([bd.Vector(x, 0.0, z) for x, z in jaw_pts]))
    if jaw_face.normal_at().Y < 0:
        jaw_face = -jaw_face
    bucket = bd.extrude(jaw_face, amount=1_000.0, both=True)

    grab = head + bucket + spreader
    for c in cables:
        grab = grab + c

    sol = grab.solids()[0]
    sol.label = f"crane_{idx}_grab"
    sol.material = _steel_mat(spec.COLOR_CRANE_DARK, roughness=0.52)

    mat_accent = _steel_mat(spec.COLOR_HV_ORANGE, roughness=0.45)
    jaw_faces = [f for f in sol.faces() if f.bounding_box().max.Z <= z_head - 1_000.0]
    if jaw_faces:
        paint(sol, jaw_faces, mat_accent)
    return sol


def build_single_crane(
    xc: float,
    idx: int,
    as_built_slew: float = 0.0,
    as_built_luff: float = JIB_AS_BUILT_DEG,
) -> tuple[bd.Compound, tuple[str, str, str]]:
    """Build one complete articulated electric deck crane at longitudinal position xc.

    Returns (crane_compound, (luff_coupling_name, jib_joint_name, grab_joint_name)).
    """
    pedestal = _build_pedestal(xc, idx)
    turret = _build_turret(xc, idx)
    jib = _build_jib(xc, idx)
    grab = _build_bulk_grab(xc, idx)

    # 1. Slew joint: pedestal -> turret (360 deg around +Z)
    slew_name = f"crane_{idx}_slew"
    j_slew = bd.RevoluteJoint(
        slew_name,
        pedestal,
        axis=bd.Axis((xc, 0.0, spec.CRANE_SLEW_Z), (0.0, 0.0, 1.0)),
        angular_range=(-180.0, 180.0),
    )
    bd.RigidJoint(slew_name, turret, j_slew.location)
    j_slew.connect_to(turret.joints[slew_name], angle=as_built_slew)

    rad_s = math.radians(as_built_slew)
    cos_s, sin_s = math.cos(rad_s), math.sin(rad_s)

    heel_world = (
        xc + JIB_HEEL_DX * cos_s,
        JIB_HEEL_DX * sin_s,
        JIB_HEEL_Z,
    )
    luff_dir = (sin_s, -cos_s, 0.0)

    if abs(as_built_slew) > 1e-6:
        slew_xf = bd.Pos(xc, 0.0, 0.0) * bd.Rot(0.0, 0.0, as_built_slew) * bd.Pos(-xc, 0.0, 0.0)
        jib = slew_xf * jib
        grab = slew_xf * grab

    # 2. Luff joint: turret -> jib (22..72 deg elevation around rotated -Y axis)
    luff_name = f"crane_{idx}_jib_luff"
    j_luff = bd.RevoluteJoint(
        luff_name,
        turret,
        axis=bd.Axis(heel_world, luff_dir),
        angular_range=(22.0, 72.0),
    )
    bd.RigidJoint(luff_name, jib, j_luff.location)
    j_luff.connect_to(jib.joints[luff_name], angle=as_built_luff)

    # 3. Counter-rotating grab pendulum joint at jib sheave pin
    tip_dx_local = JIB_LEN + 540.0
    rad_l = math.radians(as_built_luff)
    cos_l, sin_l = math.cos(rad_l), math.sin(rad_l)

    tip_horiz = JIB_HEEL_DX + tip_dx_local * cos_l
    tip_world = (
        xc + tip_horiz * cos_s,
        tip_horiz * sin_s,
        JIB_HEEL_Z + tip_dx_local * sin_l,
    )
    tip0_horiz = JIB_HEEL_DX + tip_dx_local
    tip0_world = (
        xc + tip0_horiz * cos_s,
        tip0_horiz * sin_s,
        JIB_HEEL_Z,
    )
    grab = bd.Pos(
        tip_world[0] - tip0_world[0],
        tip_world[1] - tip0_world[1],
        tip_world[2] - tip0_world[2],
    ) * grab

    grab_name = f"crane_{idx}_grab_level"
    j_grab = bd.RevoluteJoint(
        grab_name,
        jib,
        axis=bd.Axis(tip_world, luff_dir),
        angular_range=(-(72.0 - as_built_luff), as_built_luff - 22.0),
    )
    bd.RigidJoint(grab_name, grab, j_grab.location)
    j_grab.connect_to(grab.joints[grab_name], angle=0.0)

    comp = bd.Compound(children=[pedestal, turret, jib, grab], label=f"crane_{idx}")
    return comp, (f"crane_{idx}_luff", luff_name, grab_name)


@model
def deck_cranes() -> bd.Compound:
    """All 3 articulated all-electric pedestal bulk cargo cranes."""
    crane_comps = []
    couplings = []
    for idx, xc in spec.CRANE_XS:
        comp, cspec = build_single_crane(xc, idx)
        crane_comps.append(comp)
        couplings.append(cspec)

    asm = bd.Compound(children=crane_comps, label="deck_cranes")
    for cname, luff_j, grab_j in couplings:
        gear_pair(asm, cname, **{luff_j: 1.0, grab_j: -1.0})

    mechanism_state(
        asm,
        "stowed",
        crane_1_slew=0.0,
        crane_2_slew=0.0,
        crane_3_slew=0.0,
        crane_1_luff=0.0,
        crane_2_luff=0.0,
        crane_3_luff=0.0,
    )
    mechanism_state(
        asm,
        "working",
        crane_1_slew=-62.0,
        crane_2_slew=-75.0,
        crane_3_slew=-55.0,
        crane_1_luff=14.0,
        crane_2_luff=18.0,
        crane_3_luff=10.0,
    )
    return configuration_sequence(
        asm,
        "crane_swing",
        [(0.0, "stowed"), (3.0, "working"), (5.0, "working"), (8.0, "stowed")],
    )


if __name__ == "__main__":
    deck_cranes()
