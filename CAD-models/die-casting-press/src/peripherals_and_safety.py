"""Industrial Giga Press Safety Guarding, Articulated Dual Sliding Safety Doors,
Overhead Die-Change Portal Gantry, Accumulator Service Catwalk & Stairs,
4,500 L Hydraulic Power Unit (HPU) Skid, Vacuum Surge Tank, Electrical PLC Cabinets,
and Dual-Screen Operator HMI Control Console.
"""

import math
import build123d as bd
from cad import model

import spec


def _box_xyz(x0, x1, y0, y1, z0, z1):
    return bd.Pos((x0 + x1) / 2.0, (y0 + y1) / 2.0, (z0 + z1) / 2.0) * bd.Box(
        x1 - x0, y1 - y0, z1 - z0
    )


def _fuse_all(parts):
    res = parts[0]
    for p in parts[1:]:
        res = res + p
    return res


def _sliding_door_side(side: int):
    """Build one massive articulated sliding industrial safety door (side=+1 operator, -1 rear).
    Built in its CLOSED position covering the full die daylight zone (X = -1,150 .. +3,350 mm),
    at lateral plane Y = side * 3,320 mm (clears 4,100 mm platens AND full 3,135 mm toggle swing!).
    Slides +X by up to 4,400 mm when open to expose the die zone for robotic extraction.
    """
    yc = side * 3320.0
    y0, y1 = yc - 55.0, yc + 55.0
    x0, x1 = -1150.0, 3350.0
    z0, z1 = 1250.0, 5550.0

    # Outer welded steel door frame with twin large viewing window cutouts
    frame = _box_xyz(x0, x1, y0, y1, z0, z1)
    win1 = _box_xyz(-800.0, 950.0, y0 - 20.0, y1 + 20.0, 2150.0, 4850.0)
    win2 = _box_xyz(1250.0, 3000.0, y0 - 20.0, y1 + 20.0, 2150.0, 4850.0)
    frame = frame - [win1, win2]

    # Top roller hanger carriages (2x) riding inside the upper track at Z = 5550..5660
    hangers = [
        _box_xyz(xh - 180.0, xh + 180.0, yc - 40.0, yc + 40.0, z1, z1 + 105.0)
        for xh in (-600.0, 2800.0)
    ]
    for h in hangers:
        frame = frame + h

    side_name = "right" if side > 0 else "left"
    frame.label = f"safety_door_frame_{side_name}"
    frame.material = spec.mat_safety_white()

    # Safety-Yellow lower kickplate hazard stripe & top warning header
    y_out0 = yc + (55.0 if side > 0 else -75.0)
    y_out1 = yc + (75.0 if side > 0 else -55.0)
    stripe_bot = _box_xyz(x0 + 40.0, x1 - 40.0, y_out0, y_out1, z0 + 60.0, z0 + 260.0)
    stripe_top = _box_xyz(x0 + 40.0, x1 - 40.0, y_out0, y_out1, z1 - 240.0, z1 - 80.0)
    trim = bd.Compound(children=[stripe_bot, stripe_top], label=f"safety_door_trim_{side_name}")
    trim.material = spec.mat_safety_yellow()

    # Armored Polycarbonate Viewing Panes (inset with 4 mm air gap all around inside window cutouts)
    pane1 = _box_xyz(-794.0, 944.0, yc - 12.0, yc + 12.0, 2156.0, 4844.0)
    pane2 = _box_xyz(1256.0, 2994.0, yc - 12.0, yc + 12.0, 2156.0, 4844.0)
    glass = bd.Compound(children=[pane1, pane2], label=f"safety_door_windows_{side_name}")
    glass.material = spec.mat_safety_glass()
    glass.color = "#8AA4B8"

    # Heavy Stainless Steel Grab Handle Bar on outer face (stays at |Y| <= 3,425 mm, flush at door face 55 mm)
    y_hdl = yc + side * 88.0
    handle_bar = bd.Pos(x0 + 220.0, y_hdl, 2650.0) * bd.Cylinder(18.0, 680.0)
    st_top = bd.Pos(x0 + 220.0, yc + side * 72.0, 2950.0) * bd.Rot(90, 0, 0) * bd.Cylinder(16.0, 33.0)
    st_bot = bd.Pos(x0 + 220.0, yc + side * 72.0, 2350.0) * bd.Rot(90, 0, 0) * bd.Cylinder(16.0, 33.0)
    handle = handle_bar + st_top + st_bot
    handle.label = f"safety_door_handle_{side_name}"
    handle.material = spec.mat_chrome_rod()

    return bd.Compound(children=[frame, trim, glass, handle], label=f"safety_door_{side_name}")


@model
def safety_door_right():
    return _sliding_door_side(+1)


@model
def safety_door_left():
    return _sliding_door_side(-1)


@model
def safety_gantry_and_catwalk():
    """Stationary Perimeter Safety Portal Frame, Sliding Door Tracks, Overhead Bridge Gantry
    (with open crane hatch above die zone!), Rear Toggle Cage, and Accumulator Service Catwalk
    with Safety-Yellow Handrails and Access Stairs.
    """
    frame_parts = []

    # -------------------------------------------------------------------------
    # 1. Perimeter Safety Portal Columns & Sliding Door Track Beams (Y = +/- 3,560 mm)
    # -------------------------------------------------------------------------
    # Columns span Y in [+/-3,460 .. +/-3,660], clearing sliding door handles (|Y| <= 3,426) by 34 mm!
    col_xs = (-1420.0, 3360.0, 8150.0, 9150.0)
    for sy in (-1, 1):
        yc_col = sy * 3560.0
        for xc in col_xs:
            # Main H-column from Z = 0 to Z = 5,920 mm
            frame_parts.append(_box_xyz(xc - 100.0, xc + 100.0, yc_col - 100.0, yc_col + 100.0, 0.0, 5920.0))
            # Bolted floor base plate
            frame_parts.append(_box_xyz(xc - 200.0, xc + 200.0, yc_col - 200.0, yc_col + 200.0, 0.0, 55.0))

        # Upper longitudinal gantry beam carrying the sliding door hanger track (X = -1,520 .. +9,250)
        frame_parts.append(_box_xyz(-1520.0, 9250.0, yc_col - 100.0, yc_col + 100.0, 5660.0, 5940.0))
        # Cantilevered upper door track shelf extending inward over door rollers (Z = 5,665 .. 5,745)
        y_sh0 = min(sy * 3240.0, sy * 3460.0)
        y_sh1 = max(sy * 3240.0, sy * 3460.0)
        frame_parts.append(_box_xyz(-1450.0, 8250.0, y_sh0, y_sh1, 5665.0, 5745.0))

        # Lower floor guide wall / kick curb under the sliding door path (Z = 0 .. 1,235 mm)
        y_lw0 = min(sy * 3260.0, sy * 3620.0)
        y_lw1 = max(sy * 3260.0, sy * 3620.0)
        frame_parts.append(_box_xyz(-1320.0, 8050.0, y_lw0, y_lw1, 0.0, 1235.0))

        # Rear fixed toggle/tail safety guard frame with large viewing cutout (exposes die-height gear ring!)
        rear_panel = (
            _box_xyz(8250.0, 9050.0, yc_col - 45.0, yc_col + 45.0, 1235.0, 5660.0)
            - _box_xyz(8370.0, 8930.0, yc_col - 80.0, yc_col + 80.0, 1850.0, 5150.0)
        )
        frame_parts.append(rear_panel)

    # Overhead Cross-Machine Portal Bridge Trusses at X = -1,420 and X = +8,150 (Z = 5,860 .. 6,160 mm)
    for xb in (-1420.0, 8150.0):
        frame_parts.append(_box_xyz(xb - 110.0, xb + 110.0, -3660.0, 3660.0, 5860.0, 6160.0))
    frame_parts.append(_box_xyz(9050.0, 9250.0, -3660.0, 3660.0, 5860.0, 6160.0))

    portal_frame = _fuse_all(frame_parts)
    portal_frame.label = "safety_portal_gantry"
    portal_frame.material = spec.mat_bed_anthracite()

    # -------------------------------------------------------------------------
    # 2. Rear Injection & Accumulator Service Catwalk Platform (+Y side, Z = 3,450 mm)
    # -------------------------------------------------------------------------
    # Inner stanchions placed at Y = 1,800 (1,730..1,870) clearing injection bed flange (Y<=1,700) by 30 mm!
    cw_z = 3450.0
    deck_parts = [
        # Main steel walkway deck plate
        _box_xyz(-13450.0, -7400.0, 1650.0, 2720.0, cw_z - 90.0, cw_z),
        # 4x pairs of vertical support stanchions down to factory floor Z = 0
        *[_box_xyz(xs - 70.0, xs + 70.0, ys - 70.0, ys + 70.0, 0.0, cw_z - 90.0)
          for xs in (-13350.0, -11400.0, -9400.0, -7500.0)
          for ys in (1800.0, 2620.0)],
        # Longitudinal stringers under walkway
        _box_xyz(-13350.0, -7500.0, 2570.0, 2670.0, cw_z - 220.0, cw_z - 90.0),
        _box_xyz(-13350.0, -7500.0, 1750.0, 1850.0, cw_z - 220.0, cw_z - 90.0),
    ]

    # Industrial Access Staircase descending from catwalk front (X = -7,400, Z = 3,450) down to Z = 0 at X = -4,400
    # Positioned at Y = +1,750 .. +2,620 mm (well outside injection bed Y <= 1,700!)
    n_steps = 12
    st_x0, st_x1 = -7400.0, -4550.0
    for i in range(n_steps):
        frac = (i + 0.5) / n_steps
        sx = st_x0 + frac * (st_x1 - st_x0)
        sz = cw_z * (1.0 - (i + 0.5) / n_steps)
        deck_parts.append(_box_xyz(sx - 115.0, sx + 115.0, 1800.0, 2580.0, sz - 35.0, sz))
    # Two inclined stair stringers along Y = 1765 and Y = 2615, trimmed cleanly flush at Z = 0 and Z = cw_z
    stair_dx = st_x1 - st_x0
    stair_dz = -cw_z
    stair_len = math.hypot(stair_dx, stair_dz)
    stair_ang = math.degrees(math.atan2(stair_dz, stair_dx))
    floor_trim = _box_xyz(st_x0 - 500.0, st_x1 + 500.0, 1600.0, 2800.0, -500.0, 0.0)
    top_trim = _box_xyz(st_x0 - 500.0, st_x1 + 500.0, 1600.0, 2800.0, cw_z, cw_z + 500.0)
    for ys in (1765.0, 2615.0):
        strg = (
            bd.Pos((st_x0 + st_x1) / 2.0, ys, cw_z / 2.0 - 90.0)
            * bd.Rot(0, -stair_ang, 0)
            * bd.Box(stair_len + 200.0, 55.0, 220.0)
        ) - [floor_trim, top_trim]
        deck_parts.append(strg)

    catwalk_struct = _fuse_all(deck_parts)
    catwalk_struct.label = "service_catwalk_and_stairs"
    catwalk_struct.material = spec.mat_toggle_gunmetal()

    # -------------------------------------------------------------------------
    # 3. Safety-Yellow Handrails on Catwalk (Both Outer & Inner Edges) & Stairs
    # -------------------------------------------------------------------------
    rail_parts = []
    # Vertical handrail posts along outer edge (Y = 2,680) and inner edge (Y = 1,685)
    for xp in (-13400.0, -12200.0, -11000.0, -9800.0, -8600.0, -7450.0):
        rail_parts.append(bd.Pos(xp, 2680.0, cw_z + 550.0) * bd.Cylinder(24.0, 1100.0))
        rail_parts.append(bd.Pos(xp, 1685.0, cw_z + 550.0) * bd.Cylinder(24.0, 1100.0))
    # Rear end mid post at X = -13,400
    rail_parts.append(bd.Pos(-13400.0, 2180.0, cw_z + 550.0) * bd.Cylinder(24.0, 1100.0))
    # Horizontal top & mid rails along outer (Y=2680), inner (Y=1685), and rear (X=-13400)
    for rz in (cw_z + 550.0, cw_z + 1080.0):
        rail_parts.append(bd.Pos(-10425.0, 2680.0, rz) * bd.Rot(0, 90, 0) * bd.Cylinder(24.0, 5980.0))
        rail_parts.append(bd.Pos(-10425.0, 1685.0, rz) * bd.Rot(0, 90, 0) * bd.Cylinder(24.0, 5980.0))
        rail_parts.append(bd.Pos(-13400.0, 2182.5, rz) * bd.Rot(90, 0, 0) * bd.Cylinder(24.0, 1020.0))
    # Kickboard toe-plate along outer edge
    rail_parts.append(_box_xyz(-13430.0, -7420.0, 2655.0, 2705.0, cw_z, cw_z + 140.0))
    # Inclined stair handrails on both sides of staircase connecting seamlessly to top catwalk posts!
    for ys in (1765.0, 2615.0):
        # Top transition post at stair landing X = -7,420
        rail_parts.append(bd.Pos(-7420.0, ys, cw_z + 550.0) * bd.Cylinder(24.0, 1100.0))
        # Bottom post sits on floor at X = st_x1 + 120, mid post sits cleanly above stringer top
        rail_parts.append(bd.Pos(st_x1 + 120.0, ys, 550.0) * bd.Cylinder(24.0, 1100.0))
        z_mid_top = cw_z / 2.0 + 165.0
        rail_parts.append(bd.Pos((st_x0 + st_x1) / 2.0, ys, z_mid_top + 450.0) * bd.Cylinder(24.0, 900.0))
        hr = (
            bd.Pos((st_x0 + st_x1 + 100.0) / 2.0, ys, cw_z / 2.0 + 1075.0)
            * bd.Rot(0, -stair_ang, 0)
            * bd.Rot(0, 90, 0)
            * bd.Cylinder(24.0, stair_len + 180.0)
        )
        rail_parts.append(hr)
    # Short top connector bars linking catwalk outer/inner rails to stair landing posts
    for rz in (cw_z + 550.0, cw_z + 1080.0):
        rail_parts.append(bd.Pos(-7435.0, 2647.5, rz) * bd.Rot(90, 0, 0) * bd.Cylinder(22.0, 90.0))
        rail_parts.append(bd.Pos(-7435.0, 1725.0, rz) * bd.Rot(90, 0, 0) * bd.Cylinder(22.0, 100.0))

    handrails = _fuse_all(rail_parts)
    handrails.label = "catwalk_safety_handrails"
    handrails.material = spec.mat_safety_yellow()

    # Overhead Giga Press Nameplate / Structural Header Signboard on Front Portal Bridge
    sign_plate = _box_xyz(-1545.0, -1530.0, -1650.0, 1650.0, 5890.0, 6130.0)
    sign_plate.label = "portal_header_sign_plate"
    sign_plate.material = spec.mat_idra_blue()

    return bd.Compound(
        children=[portal_frame, catwalk_struct, handrails, sign_plate],
        label="safety_gantry_and_catwalk",
    )


@model
def hpu_and_vacuum_skid():
    """Main 4,500-Litre Hydraulic Power Unit (HPU) Skid with 4x 110 kW Servo Motor-Pumps,
    Shell-and-Tube Oil Coolers, Filtration Towers, and High-Capacity Vacuum Surge Tank.
    Positioned cleanly along the non-operator -Y flank (Y = -4,100 .. -2,100 mm, X = -13,200 .. -4,600 mm).
    """
    # -------------------------------------------------------------------------
    # 1. 4,500-Litre Hydraulic Oil Reservoir Tank (X = -13,100 .. -7,700, Y = -3,950 .. -2,150)
    # -------------------------------------------------------------------------
    feet = [
        _box_xyz(xf - 160, xf + 160, yf - 160, yf + 160, 0.0, 180.0)
        for xf in (-12850.0, -10400.0, -7950.0)
        for yf in (-3750.0, -2350.0)
    ]
    tank_box = _box_xyz(-13100.0, -7700.0, -3950.0, -2150.0, 180.0, 1680.0)
    tank_lip = _box_xyz(-13180.0, -7620.0, -4030.0, -2070.0, 1620.0, 1710.0)
    tank = tank_box + tank_lip
    for f in feet:
        tank = tank + f
    tank.label = "hpu_hydraulic_reservoir_tank"
    tank.material = spec.mat_bed_anthracite()

    # 4x 110 kW Electric Servo-Pump Motor Units spaced cleanly between filters (-12,750) and oil coolers (-8,250)
    motors = []
    for xm in (-12050.0, -11150.0, -10250.0, -9350.0):
        ped = _box_xyz(xm - 240, xm + 240, -3500.0, -2550.0, 1710.0, 1860.0)
        body = bd.Pos(xm, -3050.0, 2190.0) * bd.Rot(90, 0, 0) * bd.Cylinder(280.0, 880.0)
        jbox = _box_xyz(xm - 120, xm + 120, -3200.0, -2900.0, 2450.0, 2640.0)
        pump = bd.Pos(xm, -2420.0, 2190.0) * bd.Rot(90, 0, 0) * bd.Cylinder(170.0, 380.0)
        motors.append(ped + body + jbox + pump)
    motor_grp = bd.Compound(children=motors, label="hpu_servo_motor_pumps")
    motor_grp.material = spec.mat_idra_blue()

    # Twin Shell-and-Tube Hydraulic Oil Coolers & Duplex Filter Towers (clear of all 4 motor units!)
    coolers = []
    for yc in (-3480.0, -2620.0):
        c_unit = (
            bd.Pos(-8280.0, yc, 2220.0) * bd.Rot(0, 90, 0) * bd.Cylinder(210.0, 1080.0)
            + _box_xyz(-8660.0, -8540.0, yc - 180, yc + 180, 1710.0, 2050.0)
            + _box_xyz(-8020.0, -7900.0, yc - 180, yc + 180, 1710.0, 2050.0)
        )
        coolers.append(c_unit)
    # Vertical duplex filtration housings at rear -X corner (-12,780, >450 mm clear of Motor 1!)
    for yf in (-3550.0, -2980.0):
        coolers.append(bd.Pos(-12780.0, yf, 2470.0) * bd.Cylinder(135.0, 1520.0))
    cooler_grp = bd.Compound(children=coolers, label="hpu_coolers_and_filters")
    cooler_grp.material = spec.mat_machined_steel()

    # High-Pressure Supply & Return Steel Header Pipes stopping flush at accumulator rack bulkhead (Y = -1,520 mm)
    hpu_pipes = [
        (
            bd.Pos(xp, -2250.0, 2295.0) * bd.Cylinder(68.0, 1170.0)
            + bd.Pos(xp, -2250.0, 2880.0) * bd.Sphere(68.0)
            + bd.Pos(xp, -1886.0, 2880.0) * bd.Rot(90, 0, 0) * bd.Cylinder(68.0, 728.0)
        )
        for xp in (-10800.0, -10000.0)
    ]
    pipe_grp = bd.Compound(children=hpu_pipes, label="hpu_interconnect_piping")
    pipe_grp.material = spec.mat_dark_pipe()

    # -------------------------------------------------------------------------
    # 2. High-Capacity Vacuum Die-Casting Surge Tank & Rotary Pump Skid
    #    Tank shifted slightly toward -Y (vt_y = -3,260, R=560) leaving front shelf Y in [-2,600..-2,200] wide open for pumps!
    # -------------------------------------------------------------------------
    vac_skid = _box_xyz(-6450.0, -4750.0, -3980.0, -2160.0, 0.0, 180.0)
    vt_x, vt_y = -5600.0, -3280.0
    vac_cyl = (
        bd.Pos(vt_x, vt_y, 1950.0) * bd.Cylinder(560.0, 1900.0)
        + bd.Pos(vt_x, vt_y, 1000.0) * bd.Sphere(560.0)
        + bd.Pos(vt_x, vt_y, 2900.0) * bd.Sphere(560.0)
    )
    vac_legs = [
        _box_xyz(vt_x + sx * 380 - 60, vt_x + sx * 380 + 60, vt_y + sy * 380 - 60, vt_y + sy * 380 + 60, 180.0, 1220.0)
        for sx in (-1, 1) for sy in (-1, 1)
    ]
    vac_tank = vac_skid + vac_cyl
    for lg in vac_legs:
        vac_tank = vac_tank + lg
    vac_tank.label = "vacuum_surge_tank_unit"
    vac_tank.material = spec.mat_safety_white()

    # Twin Vacuum Pump Motors seated cleanly on the front skid shelf (Y = -2,400, R = 190 -> [-2590,-2210], 130 mm clear of tank!)
    vp_solids = [
        bd.Pos(-6080.0, -2400.0, 400.0) * bd.Rot(0, 90, 0) * bd.Cylinder(190.0, 580.0),
        bd.Pos(-5120.0, -2400.0, 400.0) * bd.Rot(0, 90, 0) * bd.Cylinder(190.0, 580.0),
    ]
    vac_pumps = bd.Compound(children=vp_solids, label="vacuum_pumps")
    vac_pumps.material = spec.mat_n2_teal()

    # Heavy Stainless Overhead Vacuum Extraction Header bridging Vacuum Tank top dome (Z=3,460)
    # straight into the Fixed Platen -Y vacuum port (X=-1,920, Y=-2,050, Z=3,950 — clear of safety portal at X=-1,420!)
    vac_line = _fuse_all(
        [
            bd.Pos(vt_x, vt_y, 3705.0) * bd.Cylinder(85.0, 490.0),
            bd.Pos(vt_x, vt_y, 3950.0) * bd.Sphere(85.0),
            bd.Pos((vt_x - 1920.0) / 2.0, vt_y, 3950.0) * bd.Rot(0, 90, 0) * bd.Cylinder(85.0, abs(-1920.0 - vt_x)),
            bd.Pos(-1920.0, vt_y, 3950.0) * bd.Sphere(85.0),
            bd.Pos(-1920.0, (vt_y - 2050.0) / 2.0, 3950.0) * bd.Rot(90, 0, 0) * bd.Cylinder(85.0, abs(-2050.0 - vt_y)),
        ]
    )
    vac_line.label = "vacuum_extraction_line"
    vac_line.material = spec.mat_chrome_rod()

    return bd.Compound(
        children=[tank, motor_grp, cooler_grp, pipe_grp, vac_tank, vac_pumps, vac_line],
        label="hpu_and_vacuum_skid",
    )


@model
def operator_hmi_and_plc():
    """Main Electrical PLC Control Cabinets and Dual-Screen Giga Press Operator HMI Desk
    with Industrial Status Light Tower, positioned on the +Y operator side.
    """
    # -------------------------------------------------------------------------
    # 1. Twin Main Electrical / PLC Drive Cabinets (X = -4,100 .. -2,100, Y = +2,550 .. +3,450, Z = 0..2,350)
    #    Clears Fixed Platen (Y <= 2,050) by 500 mm and Safety Portal Column (X = -1,420) by 680 mm!
    # -------------------------------------------------------------------------
    cab_base = _box_xyz(-4100.0, -2100.0, 2550.0, 3450.0, 0.0, 160.0)
    cab_body = _box_xyz(-4080.0, -2120.0, 2570.0, 3430.0, 160.0, 2220.0)
    # Rooftop closed-loop cabinet air-conditioner unit
    ac_unit = _box_xyz(-3600.0, -2600.0, 2700.0, 3300.0, 2220.0, 2580.0)
    plc_cab = cab_body + ac_unit
    plc_cab.label = "main_plc_control_cabinet"
    plc_cab.material = spec.mat_safety_white()

    cab_plinth = cab_base
    cab_plinth.label = "plc_cabinet_plinth"
    cab_plinth.material = spec.mat_bed_anthracite()

    # -------------------------------------------------------------------------
    # 2. Ergonomic Operator HMI Control Console (X = -1,750 .. -750, Y = +3,820 .. +4,380, Z = 0..1,820)
    #    Placed cleanly outside the +Y Safety Portal Frame (Y = 3,620) by 200 mm!
    # -------------------------------------------------------------------------
    desk_ped = _box_xyz(-1650.0, -850.0, 3850.0, 4250.0, 0.0, 1020.0)
    desk_top = _box_xyz(-1750.0, -750.0, 3820.0, 4380.0, 1020.0, 1180.0)
    monitor_hood = _box_xyz(-1720.0, -780.0, 3840.0, 4120.0, 1180.0, 1820.0)
    console_body = desk_ped + desk_top + monitor_hood
    console_body.label = "operator_hmi_console"
    console_body.material = spec.mat_bed_anthracite()

    # Twin Glowing Industrial 24-inch Touchscreen HMI Displays facing operator (+Y)
    scr1 = _box_xyz(-1640.0, -1280.0, 4120.0, 4145.0, 1280.0, 1740.0)
    scr2 = _box_xyz(-1220.0, -860.0, 4120.0, 4145.0, 1280.0, 1740.0)
    screens = bd.Compound(children=[scr1, scr2], label="hmi_touchscreens")
    screens.material = spec.mat_hmi_screen()

    # Mushroom E-Stop Button (Red) + Start Pushbuttons on console shelf
    estop = bd.Pos(-860.0, 4260.0, 1215.0) * bd.Cylinder(38.0, 70.0)
    estop.label = "emergency_stop_button"
    estop.material = spec.mat_accum_red()

    # 3-Tier Industrial Status Light Tower (Andon Stack Light) mounted atop HMI Console (Z = 1,820..2,620)
    pole = bd.Pos(-1660.0, 3960.0, 2060.0) * bd.Cylinder(24.0, 480.0)
    pole.label = "andon_tower_pole"
    pole.material = spec.mat_chrome_rod()

    light_g = bd.Pos(-1660.0, 3960.0, 2360.0) * bd.Cylinder(55.0, 110.0)
    light_g.label = "andon_light_green"
    light_g.material = spec.mat_n2_teal()
    light_y = bd.Pos(-1660.0, 3960.0, 2475.0) * bd.Cylinder(55.0, 110.0)
    light_y.label = "andon_light_amber"
    light_y.material = spec.mat_safety_yellow()
    light_r = bd.Pos(-1660.0, 3960.0, 2590.0) * bd.Cylinder(55.0, 110.0)
    light_r.label = "andon_light_red"
    light_r.material = spec.mat_accum_red()

    return bd.Compound(
        children=[plc_cab, cab_plinth, console_body, screens, estop, pole, light_g, light_y, light_r],
        label="operator_hmi_and_plc",
    )


if __name__ == "__main__":
    safety_door_right()
    safety_door_left()
    safety_gantry_and_catwalk()
    hpu_and_vacuum_skid()
    operator_hmi_and_plc()
