"""Three massive 4,100 x 4,100 mm cast-steel platens (Fixed, Moving, Tail),
four 550 mm hard-chrome alloy-steel tie bars, front hydraulic lock nuts,
and rear motorized die-height adjustment gear ring.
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


def _platen_blank(x0: float, x1: float, die_face_is_max_x: bool):
    """Build a realistic ribbed 4,100 x 4,100 mm cast-steel platen with corner chamfers,
    deep structural rear pockets/webs, T-slot grooves on die face, and 4x tie bar bores.
    """
    t = x1 - x0
    xc = (x0 + x1) / 2.0
    yc = 0.0
    zc = spec.Z_CENTER

    # Outer octagonal-chamfered 4,100 x 4,100 slab (220 mm corner bevels)
    hw = spec.PLATEN_W / 2.0
    hh = spec.PLATEN_H / 2.0
    ch = 210.0
    pts = [
        (-hw + ch, -hh), (hw - ch, -hh),
        (hw, -hh + ch), (hw, hh - ch),
        (hw - ch, hh), (-hw + ch, hh),
        (-hw, hh - ch), (-hw, -hh + ch),
    ]
    prof = bd.Plane.YZ.offset(x0) * bd.Face(bd.Wire.make_polygon([(y, z + zc) for y, z in pts], close=True))
    body = bd.extrude(prof, amount=t, dir=(1, 0, 0))

    # Cut weight-saving structural casting recesses on the NON-die face leaving heavy cruciform & perimeter ribs
    recess_depth = min(560.0, t * 0.44)
    rx0 = x0 if die_face_is_max_x else (x1 - recess_depth)
    rx1 = (x0 + recess_depth) if die_face_is_max_x else x1

    # Four large ribbed side/corner bays between the central core and the tie-bar bosses
    recesses = []
    # Top, bottom, left, right mid-span casting pockets (avoiding tie bars at +/-1575 and central hub +/-950)
    recesses.append(_box_xyz(rx0 - 5, rx1 + 5, -960, 960, zc + 1080, zc + 1840))   # Top center bay
    recesses.append(_box_xyz(rx0 - 5, rx1 + 5, -960, 960, zc - 1840, zc - 1080))   # Bottom center bay
    recesses.append(_box_xyz(rx0 - 5, rx1 + 5, -1840, -1080, zc - 960, zc + 960))  # Left center bay
    recesses.append(_box_xyz(rx0 - 5, rx1 + 5, 1080, 1840, zc - 960, zc + 960))    # Right center bay

    # Tie bar bores (Ø556 mm for 3 mm radial clearance around Ø550 mm tie bars)
    tb_bores = []
    for yt, zt in spec.TIE_BAR_CENTERS_YZ:
        tb_bores.append(
            bd.Pos(xc, yt, zt) * bd.Rot(0, 90, 0) * bd.Cylinder(spec.TIE_BAR_BORE_DIA / 2.0, t + 40.0)
        )

    # Machined T-slot grooves across the die mounting face (for hydraulic die clamps)
    tslots = []
    face_x = x1 if die_face_is_max_x else x0
    gx0 = face_x - 36.0 if die_face_is_max_x else face_x - 4.0
    gx1 = face_x + 4.0 if die_face_is_max_x else face_x + 36.0
    for off in (-1100, -700, 700, 1100):
        # Horizontal grooves
        tslots.append(_box_xyz(gx0, gx1, -1250, 1250, zc + off - 22, zc + off + 22))
        # Vertical grooves
        tslots.append(_box_xyz(gx0, gx1, off - 22, off + 22, zc - 1250, zc + 1250))

    body = body - (recesses + tb_bores + tslots)

    # Add cast vertical/horizontal stiffening web ribs inside the 4 recessed bays
    webs = []
    web_x0 = rx0 + 120.0 if die_face_is_max_x else rx0
    web_x1 = rx1 if die_face_is_max_x else rx1 - 120.0
    for y_rib in (-380, 380):
        webs.append(_box_xyz(web_x0, web_x1, y_rib - 55, y_rib + 55, zc + 1080, zc + 1840))
        webs.append(_box_xyz(web_x0, web_x1, y_rib - 55, y_rib + 55, zc - 1840, zc - 1080))
    for z_rib in (-380, 380):
        webs.append(_box_xyz(web_x0, web_x1, -1840, -1080, zc + z_rib - 55, zc + z_rib + 55))
        webs.append(_box_xyz(web_x0, web_x1, 1080, 1840, zc + z_rib - 55, zc + z_rib + 55))

    for w in webs:
        body = body + w

    # Top forged lifting eyes (2x per platen)
    for sy in (-1, 1):
        eye = _box_xyz(xc - 180, xc + 180, sy * 920 - 80, sy * 920 + 80, spec.PLATEN_TOP_Z - 10, spec.PLATEN_TOP_Z + 240)
        hole = bd.Pos(xc, sy * 920, spec.PLATEN_TOP_Z + 130) * bd.Rot(90, 0, 0) * bd.Cylinder(65, 220)
        body = body + (eye - hole)

    return body


def _paint_platen_face(solid, target_x: float, mat_face):
    """Paint the precision-machined platen face at x == target_x with bright machined steel."""
    faces = [
        f for f in solid.faces()
        if abs(f.center().X - target_x) < 1.5 and abs(abs(f.normal_at().X) - 1.0) < 0.05
    ]
    if faces:
        paint(solid, faces, mat_face)


@model
def fixed_platen():
    """Stationary Front Platen (X = -2,400 .. -1,050 mm) with cold-chamber shot sleeve bore."""
    body = _platen_blank(spec.FIXED_PLATEN_X0, spec.FIXED_PLATEN_X1, die_face_is_max_x=True)

    xc = (spec.FIXED_PLATEN_X0 + spec.FIXED_PLATEN_X1) / 2.0
    t = spec.FIXED_PLATEN_T

    # Shot sleeve mounting bore centered at (Y=0, Z=SHOT_Z=2900 mm), Ø468 mm (4 mm radial clearance for Ø460 sleeve)
    shot_bore = (
        bd.Pos(xc, 0, spec.SHOT_Z)
        * bd.Rot(0, 90, 0)
        * bd.Cylinder((spec.SHOT_SLEEVE_OD + 8.0) / 2.0, t + 60.0)
    )
    # Recessed stepped locating register on the -X injection side for shot-sleeve clamp flange
    shot_register = (
        bd.Pos(spec.FIXED_PLATEN_X0 + 60.0, 0, spec.SHOT_Z)
        * bd.Rot(0, 90, 0)
        * bd.Cylinder(380.0, 140.0)
    )
    body = body - [shot_bore, shot_register]
    body.label = "fixed_platen"
    body.material = spec.mat_platen_light()
    _paint_platen_face(body, spec.FIXED_PLATEN_X1, spec.mat_machined_steel())

    # Four machined bronze/steel tie-bar guide collars on the front face
    collars = []
    for yt, zt in spec.TIE_BAR_CENTERS_YZ:
        c = (
            bd.Pos(spec.FIXED_PLATEN_X1 + 25.0, yt, zt) * bd.Rot(0, 90, 0) * bd.Cylinder(340.0, 50.0)
            - bd.Pos(spec.FIXED_PLATEN_X1 + 25.0, yt, zt) * bd.Rot(0, 90, 0) * bd.Cylinder(spec.TIE_BAR_BORE_DIA / 2.0, 60.0)
        )
        collars.append(c)
    collar_grp = bd.Compound(children=collars, label="fixed_platen_bushings")
    collar_grp.material = spec.mat_brass_fitting()

    return bd.Compound(children=[body, collar_grp], label="fixed_platen_unit")


@model
def moving_platen():
    """Moving Center Platen built at clamped datum (X = +1,050 .. +2,300 mm),
    with integral rear toggle clevis tongues, hydraulic ejector bores, and linear guideway shoes.
    """
    x0 = spec.MOVING_PLATEN_X0_CLAMPED
    x1 = spec.MOVING_PLATEN_X1_CLAMPED
    xc = (x0 + x1) / 2.0
    t = spec.MOVING_PLATEN_T

    body = _platen_blank(x0, x1, die_face_is_max_x=False)

    # Integral Rear Toggle Clevis Tongues (4x: left/right x lower/upper decks)
    # Center tongues occupy Z in [2460, 2740] (lower) and [3960, 4240] (upper)
    # Pin center at X = TOGGLE_XM0 (+2,650 mm), Y = +/- TOGGLE_HINGE_Y (+/- 1,050 mm)
    lug_x_end = spec.TOGGLE_XM0
    lug_r = 250.0
    tongues = []
    pin_bores = []
    for sy in (-1, 1):
        yh = sy * spec.TOGGLE_HINGE_Y
        for z0, z1 in ((2460.0, 2740.0), (3960.0, 4240.0)):
            h = z1 - z0
            zm = (z0 + z1) / 2.0
            # Rectangular stem from platen back face + cylindrical lug nose centered at pin
            stem = _box_xyz(x1 - 40.0, lug_x_end, yh - lug_r, yh + lug_r, z0, z1)
            nose = bd.Pos(lug_x_end, yh, zm) * bd.Cylinder(lug_r, h)
            tongues.append(stem + nose)
            pin_bores.append(bd.Pos(lug_x_end, yh, zm) * bd.Cylinder((spec.TOGGLE_PIN_DIA + 4.0) / 2.0, h + 40.0))

    for tg in tongues:
        body = body + tg

    # Central ejector piston passage & 4 ejector push-rod holes
    ej_center = bd.Pos(xc, 0, spec.Z_CENTER) * bd.Rot(0, 90, 0) * bd.Cylinder(260.0, t + 60.0)
    ej_rods = [
        bd.Pos(xc, sy * 440.0, spec.Z_CENTER + sz * 380.0) * bd.Rot(0, 90, 0) * bd.Cylinder(65.0, t + 60.0)
        for sy in (-1, 1) for sz in (-1, 1)
    ]

    body = body - (pin_bores + [ej_center] + ej_rods)
    body.label = "moving_platen"
    body.material = spec.mat_platen_light()
    _paint_platen_face(body, x0, spec.mat_machined_steel())

    # Precision Bronze Tie-Bar Guide Bushings (extended rearward sleeves for rigid platen guidance!)
    bushing_solids = []
    for yt, zt in spec.TIE_BAR_CENTERS_YZ:
        # Rear extended bronze-lined guide housing (X = 2300 .. 2780 mm)
        b = (
            bd.Pos(x1 + 240.0, yt, zt) * bd.Rot(0, 90, 0) * bd.Cylinder(365.0, 480.0)
            - bd.Pos(x1 + 240.0, yt, zt) * bd.Rot(0, 90, 0) * bd.Cylinder(spec.TIE_BAR_BORE_DIA / 2.0, 520.0)
        )
        bushing_solids.append(b)
    bushings = bd.Compound(children=bushing_solids, label="moving_platen_guide_sleeves")
    bushings.material = spec.mat_toggle_gunmetal()

    # Heavy Linear Guideway Shoes under Moving Platen (Z = 1230 .. 1300 mm, riding on outer bed rails at Y = +/-1650)
    shoe_solids = []
    for sy in (-1, 1):
        yc = sy * 1650.0
        # Main base shoe riding on rail top Z = 1230 mm, plus side guide flanges straddling the 360 mm wide rail
        top_pad = _box_xyz(x0 - 160.0, x1 + 260.0, yc - 240.0, yc + 240.0, 1230.0, spec.PLATEN_BOTTOM_Z)
        lip_in = _box_xyz(x0 - 160.0, x1 + 260.0, yc - 240.0, yc - 183.0, 1170.0, 1230.0)
        lip_out = _box_xyz(x0 - 160.0, x1 + 260.0, yc + 183.0, yc + 240.0, 1170.0, 1230.0)
        shoe_solids.append(top_pad + lip_in + lip_out)
    shoes = bd.Compound(children=shoe_solids, label="moving_platen_guide_shoes")
    shoes.material = spec.mat_brass_fitting()

    return bd.Compound(children=[body, bushings, shoes], label="moving_platen_unit")


@model
def tail_platen():
    """Rear Reaction Tail Platen (X = +7,190 .. +8,440 mm) with integral front twin-cheek
    toggle clevises, linear support shoes, and rear motorized die-height adjustment gear ring.
    """
    x0 = spec.TAIL_PLATEN_X0
    x1 = spec.TAIL_PLATEN_X1
    xc = (x0 + x1) / 2.0
    t = spec.TAIL_PLATEN_T

    body = _platen_blank(x0, x1, die_face_is_max_x=False)

    # Integral Front Twin-Cheek Toggle Clevises (4x pairs: left/right x lower/upper decks)
    # Cheeks occupy Z in [2260, 2440], [2760, 2940] (lower) and [3760, 3940], [4260, 4440] (upper)
    # Pin center at X = TOGGLE_XT (+6,840 mm), Y = +/- TOGGLE_HINGE_Y (+/- 1,050 mm)
    lug_x = spec.TOGGLE_XT
    lug_r = 250.0
    cheeks = []
    pin_bores = []
    for sy in (-1, 1):
        yh = sy * spec.TOGGLE_HINGE_Y
        for z0, z1 in ((2260.0, 2440.0), (2760.0, 2940.0), (3760.0, 3940.0), (4260.0, 4440.0)):
            h = z1 - z0
            zm = (z0 + z1) / 2.0
            stem = _box_xyz(lug_x, x0 + 40.0, yh - lug_r, yh + lug_r, z0, z1)
            nose = bd.Pos(lug_x, yh, zm) * bd.Cylinder(lug_r, h)
            cheeks.append(stem + nose)
            pin_bores.append(bd.Pos(lug_x, yh, zm) * bd.Cylinder((spec.TOGGLE_PIN_DIA + 4.0) / 2.0, h + 40.0))

    for ck in cheeks:
        body = body + ck

    # Central bore for the Ø340 mm clamping cylinder rod (Ø390 mm bore -> 25 mm radial clearance)
    rod_bore = bd.Pos(xc, 0, spec.Z_CENTER) * bd.Rot(0, 90, 0) * bd.Cylinder(195.0, t + 60.0)
    body = body - (pin_bores + [rod_bore])
    body.label = "tail_platen"
    body.material = spec.mat_platen_light()

    # Heavy Linear Support Shoes riding on outer bed rails (Z = 1230 .. 1300 mm)
    shoe_solids = []
    for sy in (-1, 1):
        yc = sy * 1650.0
        top_pad = _box_xyz(x0 - 150.0, x1, yc - 240.0, yc + 240.0, 1230.0, spec.PLATEN_BOTTOM_Z)
        lip_in = _box_xyz(x0 - 150.0, x1, yc - 240.0, yc - 183.0, 1170.0, 1230.0)
        lip_out = _box_xyz(x0 - 150.0, x1, yc + 183.0, yc + 240.0, 1170.0, 1230.0)
        shoe_solids.append(top_pad + lip_in + lip_out)
    shoes = bd.Compound(children=shoe_solids, label="tail_platen_support_shoes")
    shoes.material = spec.mat_brass_fitting()

    # Rear Motorized Die-Height Adjustment Mechanism (4x geared tie-bar nuts + large central sun gear ring)
    # Placed cleanly on X = x1 .. x1 + 420 mm around the tie bars & central clamping cylinder collar
    nut_solids = []
    for yt, zt in spec.TIE_BAR_CENTERS_YZ:
        nut_barrel = bd.Pos(x1 + 210.0, yt, zt) * bd.Rot(0, 90, 0) * bd.Cylinder(405.0, 420.0)
        nut_gear = bd.Pos(x1 + 140.0, yt, zt) * bd.Rot(0, 90, 0) * bd.Cylinder(470.0, 160.0)
        nut_bore = bd.Pos(x1 + 210.0, yt, zt) * bd.Rot(0, 90, 0) * bd.Cylinder(spec.TIE_BAR_BORE_DIA / 2.0, 460.0)
        nut_solids.append((nut_barrel + nut_gear) - nut_bore)
    rear_nuts = bd.Compound(children=nut_solids, label="die_height_tie_bar_nuts")
    rear_nuts.material = spec.mat_toggle_gunmetal()

    # Central Die-Height Ring Gear (OD 3,508 mm -> R=1754 mm, meshes cleanly with R=470 nut gears at dist=2227.4 mm)
    ring_x = x1 + 140.0
    sun_ring = (
        bd.Pos(ring_x, 0, spec.Z_CENTER) * bd.Rot(0, 90, 0) * bd.Cylinder(1754.0, 140.0)
        - bd.Pos(ring_x, 0, spec.Z_CENTER) * bd.Rot(0, 90, 0) * bd.Cylinder(1510.0, 180.0)
    )
    # Supporting guide rollers inside sun gear ring inner bore (ID = 1510 mm -> r=1395 + R=110 = 1505 mm, 5 mm clearance)
    roller_solids = []
    for ang_deg in (0, 90, 180, 270):
        ang = math.radians(ang_deg)
        ry = 1395.0 * math.cos(ang)
        rz = spec.Z_CENTER + 1395.0 * math.sin(ang)
        roller_solids.append(bd.Pos(x1 + 110.0, ry, rz) * bd.Rot(0, 90, 0) * bd.Cylinder(110.0, 220.0))
    sun_ring.label = "die_height_sun_gear_ring"
    sun_ring.material = spec.mat_machined_steel()

    rollers = bd.Compound(children=roller_solids, label="die_height_guide_rollers")
    rollers.material = spec.mat_idra_blue()

    # Die-Height Hydraulic Drive Motor + Pinion mounted at Top Center (Y=0, Z=Z_CENTER+1872 mm) meshing with Sun Ring
    pinion = bd.Pos(ring_x, 0.0, spec.Z_CENTER + 1872.0) * bd.Rot(0, 90, 0) * bd.Cylinder(112.0, 140.0)
    motor_body = bd.Pos(x1 + 490.0, 0.0, spec.Z_CENTER + 1872.0) * bd.Rot(0, 90, 0) * bd.Cylinder(175.0, 540.0)
    motor_mount = _box_xyz(x1, x1 + 220.0, -200.0, 200.0, spec.Z_CENTER + 1765.0, spec.PLATEN_TOP_Z)
    dh_motor = pinion + motor_body + motor_mount
    dh_motor.label = "die_height_drive_motor"
    dh_motor.material = spec.mat_idra_blue()

    return bd.Compound(
        children=[body, shoes, rear_nuts, sun_ring, rollers, dh_motor],
        label="tail_platen_unit",
    )


@model
def tie_bars_and_nuts():
    """Four 550 mm hard-chrome alloy steel tie bars spanning 12.52 m,
    plus massive front hydraulic tensioning lock nuts.
    """
    tb_len = spec.TIE_BAR_X1 - spec.TIE_BAR_X0
    tb_xc = (spec.TIE_BAR_X0 + spec.TIE_BAR_X1) / 2.0

    bars = []
    for idx, (yt, zt) in enumerate(spec.TIE_BAR_CENTERS_YZ):
        bar = bd.Pos(tb_xc, yt, zt) * bd.Rot(0, 90, 0) * bd.Cylinder(spec.TIE_BAR_R, tb_len)
        # Sculpted thread grooves on the rear die-height zone (visual acme bands, recessed into Ø550)
        grooves = []
        for xg in range(int(spec.TAIL_PLATEN_X1 + 450), int(spec.TIE_BAR_X1 - 60), 90):
            g = (
                bd.Pos(xg, yt, zt) * bd.Rot(0, 90, 0) * bd.Cylinder(spec.TIE_BAR_R + 5.0, 26.0)
                - bd.Pos(xg, yt, zt) * bd.Rot(0, 90, 0) * bd.Cylinder(spec.TIE_BAR_R - 18.0, 32.0)
            )
            grooves.append(g)
        bar = bar - grooves
        bar.label = f"tie_bar_{idx + 1}"
        bar.material = spec.mat_chrome_rod()
        bars.append(bar)

    # Four massive front hydraulic tie-bar lock nuts on -X face of Fixed Platen (X = -2820 .. -2400 mm)
    nuts = []
    nut_xc = (spec.FRONT_NUT_X0 + spec.FIXED_PLATEN_X0) / 2.0
    for idx, (yt, zt) in enumerate(spec.TIE_BAR_CENTERS_YZ):
        nut = (
            bd.Pos(nut_xc, yt, zt) * bd.Rot(0, 90, 0) * bd.Cylinder(425.0, spec.FRONT_NUT_T)
            - bd.Pos(nut_xc, yt, zt) * bd.Rot(0, 90, 0) * bd.Cylinder(spec.TIE_BAR_BORE_DIA / 2.0, spec.FRONT_NUT_T + 20.0)
        )
        # Spanner wrench slots around perimeter
        slots = []
        for a_deg in (0, 60, 120, 180, 240, 300):
            a = math.radians(a_deg)
            sy = yt + 415.0 * math.cos(a)
            sz = zt + 415.0 * math.sin(a)
            slots.append(bd.Pos(nut_xc, sy, sz) * bd.Rot(a_deg, 0, 0) * bd.Box(spec.FRONT_NUT_T + 10, 65, 55))
        nut = nut - slots
        nut.label = f"front_lock_nut_{idx + 1}"
        nut.material = spec.mat_toggle_gunmetal()
        nuts.append(nut)

    return bd.Compound(children=bars + nuts, label="tie_bars_and_nuts")


if __name__ == "__main__":
    fixed_platen()
    moving_platen()
    tail_platen()
    tie_bars_and_nuts()
