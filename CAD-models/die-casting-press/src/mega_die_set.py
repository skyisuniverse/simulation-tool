"""9,000-Ton EV Rear-Underbody Mega-Casting Die Set (Cover Die Half & Ejector Die Half),
Hydraulic Core-Puller Slides, Vacuum Chill-Vent Manifolds, and a Sculpted Single-Piece
Cast Aluminum EV Rear Underbody Megacasting.

All coordinates are defined at the CLAMPED (stroke = 0) datum with parting plane at X = 0.
"""

import math
import build123d as bd
from cad import model
from cad.build123d import paint

import spec


def _box_xyz(x0, x1, y0, y1, z0, z1):
    return bd.Pos((x0 + x1) / 2.0, (y0 + y1) / 2.0, (z0 + z1) / 2.0) * bd.Box(
        x1 - x0, y1 - y0, z1 - z0
    )


def _core_puller_cylinder(x_pos: float, y_base: float, z_pos: float, direction: str):
    """Build a compact heavy hydraulic side/top core-puller cylinder mounted on a die face.
    `direction` is '+Y', '-Y', or '+Z'.
    """
    cyl_len = 520.0
    if direction in ("+Y", "-Y"):
        sy = 1.0 if direction == "+Y" else -1.0
        mount = _box_xyz(x_pos - 160, x_pos + 160, min(y_base, y_base + sy * 80), max(y_base, y_base + sy * 80), z_pos - 160, z_pos + 160)
        standoffs = [
            _box_xyz(x_pos + sx * 115 - 24, x_pos + sx * 115 + 24, min(y_base + sy * 80, y_base + sy * 230), max(y_base + sy * 80, y_base + sy * 230), z_pos + sz * 115 - 24, z_pos + sz * 115 + 24)
            for sx in (-1, 1) for sz in (-1, 1)
        ]
        barrel = bd.Pos(x_pos, y_base + sy * (230 + cyl_len / 2.0), z_pos) * bd.Rot(90, 0, 0) * bd.Cylinder(135.0, cyl_len)
        cap = bd.Pos(x_pos, y_base + sy * (230 + cyl_len + 25), z_pos) * bd.Rot(90, 0, 0) * bd.Cylinder(165.0, 50.0)
        rod = bd.Pos(x_pos, y_base + sy * 155.0, z_pos) * bd.Rot(90, 0, 0) * bd.Cylinder(58.0, 148.0)
        body = mount + barrel + cap
        for st in standoffs:
            body = body + st
        return body, rod
    else:  # '+Z'
        mount = _box_xyz(x_pos - 160, x_pos + 160, y_base - 160, y_base + 160, z_pos, z_pos + 80)
        standoffs = [
            _box_xyz(x_pos + sx * 115 - 24, x_pos + sx * 115 + 24, y_base + sy * 115 - 24, y_base + sy * 115 + 24, z_pos + 80, z_pos + 220)
            for sx in (-1, 1) for sy in (-1, 1)
        ]
        barrel = bd.Pos(x_pos, y_base, z_pos + 220 + cyl_len / 2.0) * bd.Cylinder(135.0, cyl_len)
        cap = bd.Pos(x_pos, y_base, z_pos + 220 + cyl_len + 25) * bd.Cylinder(165.0, 50.0)
        rod = bd.Pos(x_pos, y_base, z_pos + 150.0) * bd.Cylinder(58.0, 138.0)
        body = mount + barrel + cap
        for st in standoffs:
            body = body + st
        return body, rod


@model
def cover_die_half():
    """Stationary Cover Die Half bolted to Fixed Platen (X = -1,050 .. -0.5 mm).
    Features sculpted EV rear-underbody cavity pocket, fan runner gate, shot-sleeve sprue,
    corner guide bushings, hydraulic side core-pullers, and top vacuum chill-vent manifold.
    """
    x0 = -spec.COVER_DIE_T         # -1,050.0 mm
    x1 = -spec.DIE_PARTING_GAP / 2.0  # -0.5 mm
    zc = spec.Z_CENTER
    hw = spec.DIE_W / 2.0          # 1,230.0 mm
    hh = spec.DIE_H / 2.0          # 1,190.0 mm

    # Back clamping flange plate (X = -1050 .. -870) + main H13 bolster block (X = -870 .. -0.5)
    back_plate = _box_xyz(x0, x0 + 180.0, -hw, hw, zc - hh, zc + hh)
    bolster = _box_xyz(x0 + 180.0, x1, -hw + 55.0, hw - 55.0, zc - hh + 55.0, zc + hh - 55.0)
    die = back_plate + bolster

    # Sculpted Mega-Casting Cavity Recess on the parting face (X = -175 .. -0.5 mm)
    # Sized generously around the EV Megacasting envelope so the casting fits cleanly inside with >= 5 mm clearance
    main_cav = _box_xyz(-175.0, x1 + 5.0, -940.0, 940.0, zc - 560.0, zc + 900.0)
    # Twin upper suspension shock-tower deep dome recesses
    tower_l = bd.Pos(-230.0, -640.0, zc + 460.0) * bd.Rot(0, 90, 0) * bd.Cylinder(235.0, 470.0)
    tower_r = bd.Pos(-230.0, 640.0, zc + 460.0) * bd.Rot(0, 90, 0) * bd.Cylinder(235.0, 470.0)
    # Lower biscuit & fan-gate channel connecting SHOT_Z (2,550) upward into cavity
    sprue_bore = (
        bd.Pos((x0 + x1) / 2.0, 0.0, spec.SHOT_Z)
        * bd.Rot(0, 90, 0)
        * bd.Cylinder(spec.SHOT_SLEEVE_ID / 2.0 + 4.0, spec.COVER_DIE_T + 20.0)
    )
    fan_gate = _box_xyz(-175.0, x1 + 5.0, -340.0, 340.0, spec.SHOT_Z - 170.0, zc - 520.0)

    # 4x Corner Leader Pin Bushing Bores (Ø126 mm) + Counterbores (Ø178 mm x 46 mm deep) for bronze bushings
    pin_bores = [
        bd.Pos(-200.0, sy * 980.0, zc + sz * 940.0) * bd.Rot(0, 90, 0) * bd.Cylinder(63.0, 420.0)
        for sy in (-1, 1) for sz in (-1, 1)
    ] + [
        bd.Pos(-22.0, sy * 980.0, zc + sz * 940.0) * bd.Rot(0, 90, 0) * bd.Cylinder(89.0, 46.0)
        for sy in (-1, 1) for sz in (-1, 1)
    ]

    die = die - ([main_cav, tower_l, tower_r, sprue_bore, fan_gate] + pin_bores)

    # Raised internal die-cavity core islands (between crash rails, clearing the casting ribs)
    # Kept recessed at X <= -155 so casting stays completely clear!
    die.label = "cover_die_block"
    die.material = spec.mat_tool_steel()

    # Paint parting face & cavity recess bright polished H13 tool steel
    cavity_faces = [
        f for f in die.faces()
        if f.center().X > -185.0 and abs(f.normal_at().X) > 0.7
    ]
    if cavity_faces:
        paint(die, cavity_faces, spec.mat_tool_cavity())

    # 4x Brass Corner Guide Bushings recessed flush at parting plane
    bushings = []
    for sy in (-1, 1):
        for sz in (-1, 1):
            b = (
                bd.Pos(-22.0, sy * 980.0, zc + sz * 940.0) * bd.Rot(0, 90, 0) * bd.Cylinder(88.0, 42.0)
                - bd.Pos(-22.0, sy * 980.0, zc + sz * 940.0) * bd.Rot(0, 90, 0) * bd.Cylinder(63.0, 50.0)
            )
            bushings.append(b)
    bushing_grp = bd.Compound(children=bushings, label="cover_die_guide_bushings")
    bushing_grp.material = spec.mat_brass_fitting()

    # Left & Right Hydraulic Side Core-Pullers (at Z = Z_CENTER, right in the 2,600 mm gap between tie bars!)
    cp_bodies, cp_rods = [], []
    for d_str, yb in (("-Y", -(hw - 55.0)), ("+Y", +(hw - 55.0))):
        b, r = _core_puller_cylinder(-480.0, yb, zc + 120.0, d_str)
        cp_bodies.append(b)
        cp_rods.append(r)

    # Top Vacuum Chill-Vent Blocks & Suction Valve Manifold (clear between upper tie bars Y in [-1300, +1300])
    vac_x = -460.0
    vac_z0 = zc + hh - 55.0
    chill_l = _box_xyz(vac_x - 210, vac_x + 210, -680, -280, vac_z0, vac_z0 + 240)
    chill_r = _box_xyz(vac_x - 210, vac_x + 210, 280, 680, vac_z0, vac_z0 + 240)
    vac_pipe = bd.Pos(vac_x, 0, vac_z0 + 360) * bd.Rot(90, 0, 0) * bd.Cylinder(85.0, 1280.0)
    vac_drop_l = bd.Pos(vac_x, -480, vac_z0 + 300) * bd.Cylinder(65.0, 140.0)
    vac_drop_r = bd.Pos(vac_x, 480, vac_z0 + 300) * bd.Cylinder(65.0, 140.0)
    vac_valve = bd.Pos(vac_x, 0, vac_z0 + 520) * bd.Cylinder(130.0, 260.0)
    vac_manifold = chill_l + chill_r + vac_pipe + vac_drop_l + vac_drop_r + vac_valve
    vac_manifold.label = "cover_die_vacuum_manifold"
    vac_manifold.material = spec.mat_machined_steel()

    # Thermal oil / cooling water distribution bars along lower-side cheeks
    cool_bars = [
        _box_xyz(-780, -220, -(hw + 65.0), -(hw - 55.0), zc - 680, zc - 440),
        _box_xyz(-780, -220, hw - 55.0, hw + 65.0, zc - 680, zc - 440),
    ]
    cooling = bd.Compound(children=cool_bars, label="cover_die_cooling_manifolds")
    cooling.material = spec.mat_brass_fitting()

    cp_body_grp = bd.Compound(children=cp_bodies, label="cover_die_core_pullers")
    cp_body_grp.material = spec.mat_idra_blue()
    cp_rod_grp = bd.Compound(children=cp_rods, label="cover_die_core_rods")
    cp_rod_grp.material = spec.mat_chrome_rod()

    return bd.Compound(
        children=[die, bushing_grp, cp_body_grp, cp_rod_grp, vac_manifold, cooling],
        label="cover_die_half",
    )


@model
def ejector_die_half():
    """Moving Ejector Die Half bolted to Moving Platen (X = +0.5 .. +1,050 mm at clamped datum).
    Features hollow internal ejector pocket (X = 150 .. 600 mm) and 8 ejector pin passages so
    the articulated ejector plate and pins stroke 340 mm cleanly with zero interference.
    """
    x0 = spec.DIE_PARTING_GAP / 2.0  # +0.5 mm
    x1 = spec.EJECTOR_DIE_T          # +1,050.0 mm
    zc = spec.Z_CENTER
    hw = spec.DIE_W / 2.0            # 1,230.0 mm
    hh = spec.DIE_H / 2.0            # 1,190.0 mm

    back_plate = _box_xyz(x1 - 180.0, x1, -hw, hw, zc - hh, zc + hh)
    bolster = _box_xyz(x0, x1 - 180.0, -hw + 55.0, hw - 55.0, zc - hh + 55.0, zc + hh - 55.0)
    die = back_plate + bolster

    # Shallow parting-face core relief matching EV megacasting perimeter (X = 0.5 .. 45 mm)
    core_relief = _box_xyz(x0 - 5.0, 45.0, -930.0, 930.0, zc - 630.0, zc + 850.0)
    # Hollow internal ejector pocket (X = 150 .. 600 mm) housing die_ej_plate [-620,620] x [zc-560,zc+560]
    ej_pocket = _box_xyz(150.0, 600.0, -650.0, 650.0, zc - 590.0, zc + 590.0)
    # 4x Push-rod clearance bores (Ø124 mm for Ø100 mm chrome push rods from X=580..1060)
    push_bores = [
        bd.Pos(820.0, sy * 440.0, zc + sz * 380.0) * bd.Rot(0, 90, 0) * bd.Cylinder(62.0, 500.0)
        for sy in (-1, 1) for sz in (-1, 1)
    ]
    # 8x Ejector pin through-bores (Ø44 mm for Ø36 mm chrome ejector pins from X=0..160)
    pin_passages = [
        bd.Pos(80.0, py, zc + pz) * bd.Rot(0, 90, 0) * bd.Cylinder(22.0, 180.0)
        for py in (-520.0, -180.0, 180.0, 520.0)
        for pz in (-380.0, 380.0)
    ]

    die = die - ([core_relief, ej_pocket] + push_bores + pin_passages)

    # Sculpted positive H13 steel core islands inside the ejector relief (avoiding pin passages at +/-520,+/-180, +/-380)
    # Trunk floor core island + twin wheel-arch core bolsters (stop at X = 12 mm so casting at X <= -6 mm stays clear!)
    core_mid = _box_xyz(14.0, 50.0, -340.0, 340.0, zc - 260.0, zc + 260.0)
    die = die + core_mid
    die.label = "ejector_die_block"
    die.material = spec.mat_tool_steel()

    cavity_faces = [
        f for f in die.faces()
        if f.center().X < 65.0 and abs(f.normal_at().X) > 0.7
    ]
    if cavity_faces:
        paint(die, cavity_faces, spec.mat_tool_cavity())

    # 4x Hardened Chrome Corner Leader Pins (Ø120 mm, projecting -X from X=+0.5 to X=-310 mm)
    # Fit cleanly inside Cover Die's Ø126 mm corner guide bushings when clamped!
    leader_pins = []
    for sy in (-1, 1):
        for sz in (-1, 1):
            p = bd.Pos(-155.0, sy * 980.0, zc + sz * 940.0) * bd.Rot(0, 90, 0) * bd.Cylinder(60.0, 310.0)
            leader_pins.append(p)
    leaders = bd.Compound(children=leader_pins, label="ejector_die_leader_pins")
    leaders.material = spec.mat_chrome_rod()

    # Left, Right & Top Hydraulic Core-Puller Cylinders on Ejector Die
    cp_bodies, cp_rods = [], []
    for d_str, yb in (("-Y", -(hw - 55.0)), ("+Y", +(hw - 55.0))):
        b, r = _core_puller_cylinder(480.0, yb, zc - 140.0, d_str)
        cp_bodies.append(b)
        cp_rods.append(r)
    b_top, r_top = _core_puller_cylinder(460.0, 0.0, zc + hh - 55.0, "+Z")
    cp_bodies.append(b_top)
    cp_rods.append(r_top)

    cp_body_grp = bd.Compound(children=cp_bodies, label="ejector_die_core_pullers")
    cp_body_grp.material = spec.mat_idra_blue()
    cp_rod_grp = bd.Compound(children=cp_rods, label="ejector_die_core_rods")
    cp_rod_grp.material = spec.mat_chrome_rod()

    # Brass thermal cooling distribution bars on both sides
    cool_bars = [
        _box_xyz(240, 780, -(hw + 65.0), -(hw - 55.0), zc + 360, zc + 600),
        _box_xyz(240, 780, hw - 55.0, hw + 65.0, zc + 360, zc + 600),
    ]
    cooling = bd.Compound(children=cool_bars, label="ejector_die_cooling_manifolds")
    cooling.material = spec.mat_brass_fitting()

    return bd.Compound(
        children=[die, leaders, cp_body_grp, cp_rod_grp, cooling],
        label="ejector_die_half",
    )


@model
def ev_megacasting():
    """Sculpted Single-Piece Cast Aluminum EV Rear Underbody Megacasting
    complete with twin longitudinal crash rails, twin rear suspension shock towers,
    cross-car structural waffle-ribbed floor pan, lower shot biscuit + fan runner gate,
    and upper overflow pockets.

    Sits cleanly inside Cover Die's recessed cavity (X = -155 .. -8 mm) with >= 5 mm clearance
    when clamped, and mounts to the Ejector Knockout assembly so it ejects forward into the
    open daylight on the ejector pins!
    """
    zc = spec.Z_CENTER
    x_back = -8.0     # Faces Ejector Die (clears X = +0.5 by 8.5 mm!)
    x_front = -142.0  # Faces Cover Die cavity floor (clears X = -175 by 33 mm!)

    # 1. Twin heavy longitudinal rear frame / crash rails (Y = +/- 720 mm)
    rail_l = _box_xyz(x_front + 20, x_back, -860, -560, zc - 520, zc + 800)
    rail_r = _box_xyz(x_front + 20, x_back, 560, 860, zc - 520, zc + 800)
    # Lightening pockets along crash rails
    rail_cuts = [
        _box_xyz(x_front, x_back - 24, sy * 710 - 90, sy * 710 + 90, zc + z0, zc + z1)
        for sy in (-1, 1)
        for z0, z1 in ((-460, -200), (-120, 140), (600, 750))
    ]

    # 2. Cross-car structural beams (rear bumper beam, central crossmember, front battery bulkhead)
    beam_bot = _box_xyz(x_front + 35, x_back, -860, 860, zc - 520, zc - 340)
    beam_mid = _box_xyz(x_front + 35, x_back, -860, 860, zc - 40, zc + 130)
    beam_top = _box_xyz(x_front + 35, x_back, -860, 860, zc + 660, zc + 800)

    # 3. Thin ribbed structural floor pan skin + orthogonal structural stiffening ribs
    floor_pan = _box_xyz(x_back - 22.0, x_back, -840, 840, zc - 500, zc + 780)
    ribs = []
    for yr in (-380, -190, 0, 190, 380):
        ribs.append(_box_xyz(x_back - 78.0, x_back - 18.0, yr - 14, yr + 14, zc - 500, zc + 780))
    for zr in (-200, 260, 460):
        ribs.append(_box_xyz(x_back - 78.0, x_back - 18.0, -840, 840, zc + zr - 14, zc + zr + 14))

    # 4. Twin High-Rise Rear Suspension Shock Towers (cylindrical cast domes with spring-mount holes)
    towers = []
    tower_bores = []
    for sy in (-1, 1):
        ty = sy * 640.0
        tz = zc + 460.0
        dome = bd.Pos((x_front - 55 + x_back) / 2.0, ty, tz) * bd.Rot(0, 90, 0) * bd.Cylinder(205.0, x_back - (x_front - 55))
        bore = bd.Pos((x_front - 60 + x_back) / 2.0, ty, tz) * bd.Rot(0, 90, 0) * bd.Cylinder(125.0, x_back - (x_front - 70))
        towers.append(dome)
        tower_bores.append(bore)

    # 5. Lower Shot Biscuit (Ø288 mm) & Fan Runner Gate rising from SHOT_Z (2,550) into lower beam (2,830)
    biscuit = bd.Pos(-65.0, 0.0, spec.SHOT_Z) * bd.Rot(0, 90, 0) * bd.Cylinder(144.0, 114.0)
    runner = _box_xyz(-85.0, x_back, -270.0, 270.0, spec.SHOT_Z, zc - 490.0)

    # 6. Top Overflow Vacuum Pockets (typical HPDC cast scrap overflows above top beam)
    overflows = [
        _box_xyz(-65.0, x_back, -620.0, -280.0, zc + 800.0, zc + 865.0),
        _box_xyz(-65.0, x_back, 280.0, 620.0, zc + 800.0, zc + 865.0),
    ]

    casting = rail_l + rail_r + beam_bot + beam_mid + beam_top + floor_pan + biscuit + runner
    for p in ribs + towers + overflows:
        casting = casting + p
    casting = casting - (rail_cuts + tower_bores)

    # Weight-saving rear motor bay opening cut through the lower-center trunk pan
    motor_bay = _box_xyz(x_front - 40, x_back + 20, -300, 300, zc - 350, zc - 120)
    casting = casting - motor_bay

    casting.label = "ev_rear_underbody_megacasting"
    casting.material = spec.mat_cast_aluminum()
    return casting


if __name__ == "__main__":
    cover_die_half()
    ejector_die_half()
    ev_megacasting()
