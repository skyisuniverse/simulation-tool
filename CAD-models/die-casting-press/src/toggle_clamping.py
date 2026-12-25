"""5-Point Horizontal Double-Toggle Clamping Mechanism, Guided Crosshead,
Central Hydraulic Clamping Cylinder, and Moving-Platen Hydraulic Ejector System.

All parts are built in their exact canonical CLAMPED (platen_open = 0 mm) world coordinates
so assembly joints connect directly at zero offset and articulate smoothly through the full
2,200 mm clamping stroke with exact analytical pin alignment and zero part interference.
"""

import math
import build123d as bd
from cad import model

import spec


def _box_xyz(x0, x1, y0, y1, z0, z1):
    return bd.Pos((x0 + x1) / 2.0, (y0 + y1) / 2.0, (z0 + z1) / 2.0) * bd.Box(
        x1 - x0, y1 - y0, z1 - z0
    )


def _link_bar_2d(p1, p2, r1: float, r2: float, w_mid: float, z0: float, z1: float):
    """Build a heavy forged link slab connecting 2D points p1=(x1,y1) and p2=(x2,y2),
    spanning [z0, z1] with cylindrical end bosses of radii r1, r2 and web width w_mid.
    """
    x1, y1 = p1
    x2, y2 = p2
    dx, dy = x2 - x1, y2 - y1
    length = math.hypot(dx, dy)
    ang_deg = math.degrees(math.atan2(dy, dx))
    h = z1 - z0
    zm = (z0 + z1) / 2.0

    # Tapered web + two end bosses constructed cleanly in local frame along +X
    web = bd.Pos(length / 2.0, 0, zm) * bd.Box(length, w_mid, h)
    b1 = bd.Pos(0, 0, zm) * bd.Cylinder(r1, h)
    b2 = bd.Pos(length, 0, zm) * bd.Cylinder(r2, h)
    local_bar = web + b1 + b2
    return bd.Pos(x1, y1, 0) * bd.Rot(0, 0, ang_deg) * local_bar


def _deck_pin(x: float, y: float, r: float, z_lo: float, z_hi: float, cap_extra: float = 35.0):
    """Forged chrome vertical toggle pin with flanged grease-retaining end caps."""
    h = z_hi - z_lo
    zm = (z_lo + z_hi) / 2.0
    shaft = bd.Pos(x, y, zm) * bd.Cylinder(r, h)
    cap_top = bd.Pos(x, y, z_hi + 22.0) * bd.Cylinder(r + cap_extra, 44.0)
    cap_bot = bd.Pos(x, y, z_lo - 22.0) * bd.Cylinder(r + cap_extra, 44.0)
    return shaft + cap_top + cap_bot


def _rear_toggle_arm_side(side: int):
    """Build one twin-deck 3-pin bellcrank Rear Toggle Arm (side=+1 right, -1 left)
    at the clamped datum (s = 0).

    Occupies center slab layers Z in [2460, 2740] (lower) and [3960, 4240] (upper),
    fitting inside Tail Platen clevises with 20 mm axial clearance and straddled by
    Front Link cheeks at K and Cross Link cheeks at P.
    """
    k0 = spec.CLAMPED_KIN
    pt_t = (spec.TOGGLE_XT, side * spec.TOGGLE_HINGE_Y)
    pt_k = (k0["xk"], side * k0["yk"])
    pt_p = (k0["xp"], side * k0["yp"])

    r_main = 235.0
    r_p = 185.0
    bore_main = (spec.TOGGLE_PIN_DIA + 4.0) / 2.0
    bore_p = (190.0 + 4.0) / 2.0

    arm = None
    for z0, z1 in ((2460.0, 2740.0), (3960.0, 4240.0)):
        h = z1 - z0
        zm = (z0 + z1) / 2.0
        # Main beam T -> K
        main_bar = _link_bar_2d(pt_t, pt_k, r_main, r_main, 340.0, z0, z1)
        # Bellcrank drive ear T -> P
        ear_bar = _link_bar_2d(pt_t, pt_p, r_main, r_p, 260.0, z0, z1)
        # Diagonal gusset web bracing P -> midpoint of T-K (rigid triangular bellcrank truss!)
        pt_mid = (0.45 * pt_t[0] + 0.55 * pt_k[0], 0.45 * pt_t[1] + 0.55 * pt_k[1])
        brace = _link_bar_2d(pt_p, pt_mid, r_p * 0.85, 160.0, 210.0, z0, z1)
        deck = main_bar + ear_bar + brace
        # Subtract precision pin bores at T, K, and P
        bores = [
            bd.Pos(pt_t[0], pt_t[1], zm) * bd.Cylinder(bore_main, h + 40.0),
            bd.Pos(pt_k[0], pt_k[1], zm) * bd.Cylinder(bore_main, h + 40.0),
            bd.Pos(pt_p[0], pt_p[1], zm) * bd.Cylinder(bore_p, h + 40.0),
        ]
        deck = deck - bores
        arm = deck if arm is None else (arm + deck)

    # Heavy vertical tie-column joining lower & upper decks toward Knee K (0.32 T + 0.68 K)
    # Well clear of bellcrank boss P (crosshead link) and clevis noses at all toggle angles!
    px_col = 0.32 * pt_t[0] + 0.68 * pt_k[0]
    py_col = 0.32 * pt_t[1] + 0.68 * pt_k[1]
    ang_tk = math.degrees(math.atan2(pt_k[1] - pt_t[1], pt_k[0] - pt_t[0]))
    tie_col = (
        bd.Pos(px_col, py_col, spec.Z_CENTER)
        * bd.Rot(0, 0, ang_tk)
        * bd.Box(560.0, 220.0, 3960.0 - 2740.0 + 40.0)
    )
    tie_pocket = (
        bd.Pos(px_col, py_col, spec.Z_CENTER)
        * bd.Rot(0, 0, ang_tk)
        * bd.Box(320.0, 280.0, 680.0)
    )
    arm = arm + (tie_col - tie_pocket)
    side_name = "right" if side > 0 else "left"
    arm.label = f"rear_toggle_arm_{side_name}"
    arm.material = spec.mat_toggle_gunmetal()

    # Forged chrome pins carried cleanly inside K and P bores (2 mm radial gap -> zero interference)
    pins = []
    for z_lo, z_hi in ((2240.0, 2960.0), (3740.0, 4460.0)):
        pins.append(_deck_pin(pt_k[0], pt_k[1], spec.TOGGLE_PIN_R, z_lo, z_hi))
        pins.append(_deck_pin(pt_p[0], pt_p[1], 95.0, z_lo + 10.0, z_hi - 10.0, cap_extra=28.0))
    pin_grp = bd.Compound(children=pins, label=f"rear_arm_pins_{side_name}")
    pin_grp.material = spec.mat_chrome_rod()

    return bd.Compound(children=[arm, pin_grp], label=f"rear_toggle_link_{side_name}")


def _front_toggle_arm_side(side: int):
    """Build one twin-deck fork-cheek Front Toggle Arm (M -> K) at clamped datum (s = 0).

    Cheeks occupy Z in [2260, 2440], [2760, 2940] (lower) and [3760, 3940], [4260, 4440] (upper),
    straddling both Moving Platen clevis tongues at M and Rear Toggle Arm at K with 20 mm gap.
    """
    k0 = spec.CLAMPED_KIN
    pt_m = (spec.TOGGLE_XM0, side * spec.TOGGLE_HINGE_Y)
    pt_k = (k0["xk"], side * k0["yk"])

    r_boss = 235.0
    bore_r = (spec.TOGGLE_PIN_DIA + 4.0) / 2.0

    arm = None
    for z0, z1 in ((2260.0, 2440.0), (2760.0, 2940.0), (3760.0, 3940.0), (4260.0, 4440.0)):
        h = z1 - z0
        zm = (z0 + z1) / 2.0
        cheek = _link_bar_2d(pt_m, pt_k, r_boss, r_boss, 330.0, z0, z1)
        bores = [
            bd.Pos(pt_m[0], pt_m[1], zm) * bd.Cylinder(bore_r, h + 40.0),
            bd.Pos(pt_k[0], pt_k[1], zm) * bd.Cylinder(bore_r, h + 40.0),
        ]
        cheek = cheek - bores
        arm = cheek if arm is None else (arm + cheek)

    # Central structural bridge connecting the two cheeks of each deck AND linking upper & lower decks
    # Placed cleanly between r=320 mm from M and r=320 mm from K so it never contacts platen/rear arm noses!
    px_mid = 0.5 * (pt_m[0] + pt_k[0])
    py_mid = 0.5 * (pt_m[1] + pt_k[1])
    ang_mk = math.degrees(math.atan2(pt_k[1] - pt_m[1], pt_k[0] - pt_m[0]))
    span_len = spec.TOGGLE_L1 - 680.0  # 1,420 mm clear center section

    # Solid core bridging cheeks inside lower deck & upper deck
    for zm in (2600.0, 4100.0):
        core = bd.Pos(px_mid, py_mid, zm) * bd.Rot(0, 0, ang_mk) * bd.Box(span_len, 270.0, 360.0)
        arm = arm + core

    # Vertical column joining lower and upper decks at mid-span (|Y| >= 1,120 mm, always clear)
    vert = (
        bd.Pos(px_mid, py_mid, spec.Z_CENTER)
        * bd.Rot(0, 0, ang_mk)
        * bd.Box(780.0, 240.0, 3960.0 - 2740.0 + 40.0)
    )
    pocket = (
        bd.Pos(px_mid, py_mid, spec.Z_CENTER)
        * bd.Rot(0, 0, ang_mk)
        * bd.Box(480.0, 300.0, 680.0)
    )
    arm = arm + (vert - pocket)

    side_name = "right" if side > 0 else "left"
    arm.label = f"front_toggle_arm_{side_name}"
    arm.material = spec.mat_toggle_gunmetal()
    return arm


def _crosshead_link_side(side: int):
    """Build one twin-deck fork-cheek Crosshead Drive Link (C -> P) at clamped datum (s = 0).

    Cheeks occupy Z in [2280, 2440], [2760, 2920] (lower) and [3780, 3940], [4260, 4420] (upper),
    straddling Crosshead central tongue at C and Rear Arm bellcrank lug at P.
    """
    k0 = spec.CLAMPED_KIN
    pt_c = (k0["xc"], side * spec.CROSSHEAD_PIN_Y)
    pt_p = (k0["xp"], side * k0["yp"])

    r_boss = 175.0
    bore_r = (190.0 + 4.0) / 2.0

    arm = None
    for z0, z1 in ((2280.0, 2440.0), (2760.0, 2920.0), (3780.0, 3940.0), (4260.0, 4420.0)):
        h = z1 - z0
        zm = (z0 + z1) / 2.0
        cheek = _link_bar_2d(pt_c, pt_p, r_boss, r_boss, 240.0, z0, z1)
        bores = [
            bd.Pos(pt_c[0], pt_c[1], zm) * bd.Cylinder(bore_r, h + 40.0),
            bd.Pos(pt_p[0], pt_p[1], zm) * bd.Cylinder(bore_r, h + 40.0),
        ]
        cheek = cheek - bores
        arm = cheek if arm is None else (arm + cheek)

    # Vertical bridge joining lower deck top cheek [2760,2920] to upper deck bottom cheek [3780,3940]
    # Stays strictly OUTSIDE the [2460,2740] and [3960,4240] center-slab bands so it NEVER intersects
    # the Rear Toggle Arm or Crosshead tongues at any toggle angle!
    px_mid = 0.5 * (pt_c[0] + pt_p[0])
    py_mid = 0.5 * (pt_c[1] + pt_p[1])
    ang_cp = math.degrees(math.atan2(pt_p[1] - pt_c[1], pt_p[0] - pt_c[0]))
    vert = (
        bd.Pos(px_mid, py_mid, spec.Z_CENTER)
        * bd.Rot(0, 0, ang_cp)
        * bd.Box(480.0, 140.0, 3780.0 - 2920.0 + 40.0)
    )
    arm = arm + vert

    side_name = "right" if side > 0 else "left"
    arm.label = f"crosshead_link_{side_name}"
    arm.material = spec.mat_platen_light()
    return arm


@model
def rear_toggle_link_right():
    return _rear_toggle_arm_side(+1)


@model
def rear_toggle_link_left():
    return _rear_toggle_arm_side(-1)


@model
def front_toggle_link_right():
    return _front_toggle_arm_side(+1)


@model
def front_toggle_link_left():
    return _front_toggle_arm_side(-1)


@model
def crosshead_link_right():
    return _crosshead_link_side(+1)


@model
def crosshead_link_left():
    return _crosshead_link_side(-1)


@model
def toggle_crosshead():
    """Heavy cast-steel Toggle Crosshead riding on the inner bed linear rails,
    with integral clevis tongues at C and the Ø340 mm hard-chrome hydraulic clamping piston rod.
    Built at clamped datum (Xc = 4,798.0 mm).
    """
    xc0 = spec.CLAMPED_KIN["xc"]
    x0 = xc0 - 210.0  # 4,588 mm
    x1 = xc0 + 210.0  # 5,008 mm

    # Central heavy vertical casting (Y in [-180,+180] clears cross-link bosses |Y|>=205 & pin caps |Y|>=259!)
    # Lower guide saddle skirt stays strictly below lower pin caps (Z <= 2,180 mm vs pin cap bottom 2,206 mm)
    core = _box_xyz(x0, x1, -180.0, 180.0, 2140.0, 4340.0)
    skirt = _box_xyz(x0 - 40.0, x1 + 40.0, -680.0, 680.0, spec.PLATEN_BOTTOM_Z, 2170.0)
    # Cut lightening arch in skirt center
    arch = _box_xyz(x0 - 60.0, x1 + 60.0, -240.0, 240.0, 1450.0, 1980.0)
    body = core + (skirt - arch)

    # Four horizontal clevis tongues at C (Y = +/- 380 mm, Z in [2460,2740] and [3960,4240])
    bore_r = (190.0 + 4.0) / 2.0
    bores = []
    for sy in (-1, 1):
        yc = sy * spec.CROSSHEAD_PIN_Y
        for z0, z1 in ((2460.0, 2740.0), (3960.0, 4240.0)):
            h = z1 - z0
            zm = (z0 + z1) / 2.0
            lug_box = _box_xyz(xc0 - 180.0, xc0 + 180.0, min(0.0, yc), max(0.0, yc), z0, z1)
            lug_end = bd.Pos(xc0, yc, zm) * bd.Cylinder(180.0, h)
            body = body + lug_box + lug_end
            bores.append(bd.Pos(xc0, yc, zm) * bd.Cylinder(bore_r, h + 40.0))

    # Rear piston rod flange boss
    flange = bd.Pos(x1 + 55.0, 0, spec.Z_CENTER) * bd.Rot(0, 90, 0) * bd.Cylinder(290.0, 110.0)
    body = (body + flange) - bores
    body.label = "crosshead_casting"
    body.material = spec.mat_bed_anthracite()

    # Twin Inner Linear Guideway Shoes riding on inner bed rails (Y = +/- 520 mm, rail width 220 mm, Z = 1230 mm)
    shoe_solids = []
    for sy in (-1, 1):
        ys = sy * 520.0
        pad = _box_xyz(x0 - 80.0, x1 + 80.0, ys - 160.0, ys + 160.0, 1230.0, spec.PLATEN_BOTTOM_Z)
        lip_in = _box_xyz(x0 - 80.0, x1 + 80.0, ys - 160.0, ys - 113.0, 1175.0, 1230.0)
        lip_out = _box_xyz(x0 - 80.0, x1 + 80.0, ys + 113.0, ys + 160.0, 1175.0, 1230.0)
        shoe_solids.append(pad + lip_in + lip_out)
    shoes = bd.Compound(children=shoe_solids, label="crosshead_guide_shoes")
    shoes.material = spec.mat_brass_fitting()

    # Four forged chrome pins at C (Ø190 mm inside Ø194 mm bores)
    c_pins = []
    for sy in (-1, 1):
        yc = sy * spec.CROSSHEAD_PIN_Y
        for z_lo, z_hi in ((2250.0, 2950.0), (3750.0, 4450.0)):
            c_pins.append(_deck_pin(xc0, yc, 95.0, z_lo, z_hi, cap_extra=26.0))
    pin_grp = bd.Compound(children=c_pins, label="crosshead_pins")
    pin_grp.material = spec.mat_chrome_rod()

    # Massive Ø340 mm Hard-Chrome Clamping Piston Rod extending from crosshead flange (X=5118) into clamping cylinder (X=9450)
    rod_x0 = x1 + 110.0
    rod_x1 = 9450.0
    rod_len = rod_x1 - rod_x0
    rod = bd.Pos((rod_x0 + rod_x1) / 2.0, 0, spec.Z_CENTER) * bd.Rot(0, 90, 0) * bd.Cylinder(spec.CLAMP_ROD_DIA / 2.0, rod_len)
    # Piston head inside hollow clamping cylinder bore (OD 660 mm inside ID 680 mm -> 10 mm radial clearance)
    piston = bd.Pos(rod_x1 + 110.0, 0, spec.Z_CENTER) * bd.Rot(0, 90, 0) * bd.Cylinder(330.0, 220.0)
    piston_rod = rod + piston
    piston_rod.label = "clamping_piston_rod"
    piston_rod.material = spec.mat_chrome_rod()

    return bd.Compound(children=[body, shoes, pin_grp, piston_rod], label="toggle_crosshead_unit")


@model
def toggle_stationary_pins():
    """Chrome vertical toggle hinge pins seated at Tail Platen (T) and Moving Platen (M).
    Wait: Moving Platen pins move with Moving Platen, so we export separate models for each!
    """
    pins = []
    for sy in (-1, 1):
        yh = sy * spec.TOGGLE_HINGE_Y
        for z_lo, z_hi in ((2240.0, 2960.0), (3740.0, 4460.0)):
            pins.append(_deck_pin(spec.TOGGLE_XT, yh, spec.TOGGLE_PIN_R, z_lo, z_hi))
    grp = bd.Compound(children=pins, label="tail_platen_toggle_pins")
    grp.material = spec.mat_chrome_rod()
    return grp


@model
def moving_platen_toggle_pins():
    """Chrome vertical toggle hinge pins seated in Moving Platen clevis tongues (M)."""
    pins = []
    for sy in (-1, 1):
        yh = sy * spec.TOGGLE_HINGE_Y
        for z_lo, z_hi in ((2240.0, 2960.0), (3740.0, 4460.0)):
            pins.append(_deck_pin(spec.TOGGLE_XM0, yh, spec.TOGGLE_PIN_R, z_lo, z_hi))
    grp = bd.Compound(children=pins, label="moving_platen_toggle_pins")
    grp.material = spec.mat_chrome_rod()
    return grp


@model
def clamping_cylinder():
    """Central 9,000-ton Hydraulic Clamping Cylinder mounted on the rear face of the Tail Platen
    (X = 8,440 .. 11,540 mm), hollowed internally so the Ø340 mm piston rod + Ø660 mm piston travel cleanly inside.
    """
    x0 = spec.CLAMP_CYL_X0
    x1 = spec.CLAMP_CYL_X1
    length = x1 - x0
    xc = (x0 + x1) / 2.0

    # Mounting square-flange head bolted to Tail Platen rear face (clears sun gear inner ID=1510 -> max radius < 740 mm)
    front_flange = bd.Pos(x0 + 130.0, 0, spec.Z_CENTER) * bd.Rot(0, 90, 0) * bd.Cylinder(580.0, 260.0)
    barrel = bd.Pos(xc, 0, spec.Z_CENTER) * bd.Rot(0, 90, 0) * bd.Cylinder(spec.CLAMP_CYL_OD / 2.0, length)
    rear_flange = bd.Pos(x1 - 150.0, 0, spec.Z_CENTER) * bd.Rot(0, 90, 0) * bd.Cylinder(540.0, 300.0)
    # Hollow hydraulic cylinder bore (ID 680 mm from X=x0+260 to X=x1-200) + rod gland passage (ID 370 mm at front)
    main_bore = bd.Pos((x0 + 260 + x1 - 200) / 2.0, 0, spec.Z_CENTER) * bd.Rot(0, 90, 0) * bd.Cylinder(340.0, length - 460.0)
    rod_gland = bd.Pos(x0 + 140.0, 0, spec.Z_CENTER) * bd.Rot(0, 90, 0) * bd.Cylinder(185.0, 320.0)

    cyl_body = (front_flange + barrel + rear_flange) - [main_bore, rod_gland]
    cyl_body.label = "clamping_cylinder_barrel"
    cyl_body.material = spec.mat_idra_blue()

    # 8 Heavy external steel tie-rods spanning cleanly between inner faces of front & rear flanges
    # (X = x0 + 260 .. x1 - 300), plus protruding hex clamping nuts on the outer flange faces!
    rod_span = length - 560.0
    rod_xc = (x0 + 260.0 + x1 - 300.0) / 2.0
    tie_rods = []
    for i in range(8):
        ang = math.radians(i * 45.0 + 22.5)
        ry = 490.0 * math.cos(ang)
        rz = spec.Z_CENTER + 490.0 * math.sin(ang)
        tie_rods.append(bd.Pos(rod_xc, ry, rz) * bd.Rot(0, 90, 0) * bd.Cylinder(32.0, rod_span))
        tie_rods.append(bd.Pos(x1 + 35.0, ry, rz) * bd.Rot(0, 90, 0) * bd.Cylinder(48.0, 70.0))
    tie_grp = bd.Compound(children=tie_rods, label="clamping_cylinder_tie_rods")
    tie_grp.material = spec.mat_machined_steel()

    # Top High-Flow Proportional Cartridge Valve Manifold Block mounted on a narrow pedestal
    # passing cleanly between the top two tie rods (|Y| <= 145 mm vs tie rods at Y = +/- 187.5 - 32 = 155.5 mm!)
    man_ped = _box_xyz(x0 + 550.0, x0 + 1950.0, -140.0, 140.0, spec.Z_CENTER + 430.0, spec.Z_CENTER + 505.0)
    manifold = man_ped + _box_xyz(x0 + 550.0, x0 + 1950.0, -280.0, 280.0, spec.Z_CENTER + 505.0, spec.Z_CENTER + 830.0)
    valve_caps = [
        bd.Pos(xv, sy * 130.0, spec.Z_CENTER + 900.0) * bd.Cylinder(72.0, 140.0)
        for xv in (x0 + 820.0, x0 + 1250.0, x0 + 1680.0)
        for sy in (-1, 1)
    ]
    for vc in valve_caps:
        manifold = manifold + vc
    manifold.label = "clamping_valve_manifold"
    manifold.material = spec.mat_machined_steel()

    # Rear Support Pedestal A-frame positioned cleanly ahead of rear flange (X = x1 - 760 .. x1 - 360)
    # with concave saddle arc clearing both cylinder barrel (R=432) and lower tie rods (R=40)!
    ped_x = x1 - 560.0
    ped_foot = _box_xyz(ped_x - 320.0, ped_x + 320.0, -650.0, 650.0, 0.0, 140.0)
    ped_col_l = _box_xyz(ped_x - 180.0, ped_x + 180.0, -520.0, -280.0, 140.0, spec.Z_CENTER - 360.0)
    ped_col_r = _box_xyz(ped_x - 180.0, ped_x + 180.0, 280.0, 520.0, 140.0, spec.Z_CENTER - 360.0)
    ped_cradle = _box_xyz(ped_x - 200.0, ped_x + 200.0, -520.0, 520.0, spec.Z_CENTER - 580.0, spec.Z_CENTER - 360.0)
    cradle_cut = bd.Pos(ped_x, 0, spec.Z_CENTER) * bd.Rot(0, 90, 0) * bd.Cylinder(spec.CLAMP_CYL_OD / 2.0 + 3.0, 500.0)
    tie_cuts = [
        bd.Pos(ped_x, 490.0 * math.cos(math.radians(a)), spec.Z_CENTER + 490.0 * math.sin(math.radians(a)))
        * bd.Rot(0, 90, 0)
        * bd.Cylinder(42.0, 500.0)
        for a in (202.5, 247.5, 292.5, 337.5)
    ]
    pedestal = (ped_foot + ped_col_l + ped_col_r + ped_cradle) - ([cradle_cut] + tie_cuts)
    pedestal.label = "clamping_cylinder_support_stand"
    pedestal.material = spec.mat_bed_anthracite()

    return bd.Compound(
        children=[cyl_body, tie_grp, manifold, pedestal],
        label="clamping_cylinder_unit",
    )


@model
def ejector_housing():
    """Hydraulic Ejector Box Housing bolted directly to rear face of Moving Platen
    (X = +2,300 .. +2,820 mm at clamped datum). Moves rigidly with Moving Platen.
    """
    x0 = spec.MOVING_PLATEN_X1_CLAMPED
    x1 = x0 + spec.EJECTOR_BOX_DEPTH  # 2,820 mm
    zc = spec.Z_CENTER

    # Heavy open-box steel frame housing 4 outer corner columns + central hydraulic ejector cylinder
    rear_plate = _box_xyz(x1 - 100.0, x1, -640.0, 640.0, zc - 580.0, zc + 580.0)
    # 4 corner standoff pillars OUTSIDE [-495, 495] x [zc-435, zc+435] so ejector cross-plate slides freely inside!
    pillars = [
        _box_xyz(x0, x1 - 100.0, sy * 565.0 - 65.0, sy * 565.0 + 65.0, zc + sz * 505.0 - 65.0, zc + sz * 505.0 + 65.0)
        for sy in (-1, 1) for sz in (-1, 1)
    ]
    # Central hydraulic cylinder barrel projecting slightly inward from rear_plate (X = x1 - 100 .. x1 + 110, still 280+ mm clear of crosshead!)
    ej_cyl = bd.Pos(x1 + 5.0, 0, zc) * bd.Rot(0, 90, 0) * bd.Cylinder(230.0, 210.0)
    ej_bore = bd.Pos(x1 - 20.0, 0, zc) * bd.Rot(0, 90, 0) * bd.Cylinder(145.0, 220.0)

    box = rear_plate + ej_cyl
    for p in pillars:
        box = box + p
    box = box - ej_bore
    box.label = "hydraulic_ejector_housing"
    box.material = spec.mat_idra_blue()
    return box


@model
def ejector_knockout_plate():
    """Articulated Hydraulic Ejector Knockout Plate & 4x Chrome Push Rods.
    Built at retracted (stroke = 0) position inside the ejector box; slides -X by up to 340 mm.
    """
    x0 = spec.MOVING_PLATEN_X1_CLAMPED  # 2,300 mm
    zc = spec.Z_CENTER

    # Rectangular ejector cross-plate (Y in [-490, 490], Z in [zc-430, zc+430], X in [x0+360, x0+420])
    # Retracted X = 2,660..2,720; extended (-340 mm) X = 2,320..2,380 (20 mm clear of Moving Platen!)
    plate = _box_xyz(x0 + 360.0, x0 + 420.0, -490.0, 490.0, zc - 430.0, zc + 430.0)
    # Central hydraulic piston ram running from plate into the hollow ejector cylinder bore (Ø290 bore -> Ø240 ram)
    ram = bd.Pos(x0 + 500.0, 0, zc) * bd.Rot(0, 90, 0) * bd.Cylinder(120.0, 160.0)
    plate_body = plate + ram
    plate_body.label = "ejector_cross_plate"
    plate_body.material = spec.mat_machined_steel()

    # 4x Chrome Ejector Push Rods (Ø100 mm inside Ø130 mm platen bores) extending forward to die ejector plate (X = 560 mm)
    rod_x0 = 560.0
    rod_x1 = x0 + 360.0
    rod_len = rod_x1 - rod_x0
    rod_xc = (rod_x0 + rod_x1) / 2.0
    rods = [
        bd.Pos(rod_xc, sy * 440.0, zc + sz * 380.0) * bd.Rot(0, 90, 0) * bd.Cylinder(50.0, rod_len)
        for sy in (-1, 1) for sz in (-1, 1)
    ]
    # Forward die-ejector backup plate inside Ejector Die pocket (X = 500 .. 560 mm, Y in [-620, 620], Z in [zc-560, zc+560])
    die_ej_plate = _box_xyz(500.0, 560.0, -620.0, 620.0, zc - 560.0, zc + 560.0)
    # 8x Ejector pins reaching forward from die_ej_plate (X=500) to cavity floor (X=160)
    ej_pins = [
        bd.Pos(330.0, py, zc + pz) * bd.Rot(0, 90, 0) * bd.Cylinder(18.0, 340.0)
        for py in (-520.0, -180.0, 180.0, 520.0)
        for pz in (-380.0, 380.0)
    ]
    rod_grp = bd.Compound(children=rods + [die_ej_plate] + ej_pins, label="ejector_push_rods_and_pins")
    rod_grp.material = spec.mat_chrome_rod()

    return bd.Compound(children=[plate_body, rod_grp], label="ejector_knockout_unit")


if __name__ == "__main__":
    rear_toggle_link_right()
    rear_toggle_link_left()
    front_toggle_link_right()
    front_toggle_link_left()
    crosshead_link_right()
    crosshead_link_left()
    toggle_crosshead()
    toggle_stationary_pins()
    moving_platen_toggle_pins()
    clamping_cylinder()
    ejector_housing()
    ejector_knockout_plate()
