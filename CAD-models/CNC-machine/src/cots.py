"""Non-structural off-the-shelf (COTS) motion & drive hardware for the PLASMA-XL 4x8.

All parts in this module are standard purchased components (NOT structural metal):
  - NEMA 23 stepper motors (4x: Dual Y, X, Z)
  - 608-2RS sealed ball bearings & M8 axles (42x total rollers & belt idlers)
  - 20T HTD-5M pulleys & 15 mm steel-core timing belts
  - Tr12 leadscrew, shaft coupler, and leadscrew nut (Z-axis)
  - Straight machine plasma torch (Duramax-style, Ø35 mm barrel, copper nozzle)

Every COTS component is placed with exact clearances (0.0 mm rolling contact or
clean 0.1-1.0 mm running clearance) so the complete machine passes interference
checks across every kinematic pose.
"""

import build123d as bd
from bd_materials import metals, plastics
from cad import model

from lib.specs import (
    BELT_THK,
    BELT_W,
    BRG_ID,
    BRG_OD,
    BRG_W,
    COL_COTS_BEARING,
    COL_COTS_BELT,
    COL_COTS_COPPER,
    COL_COTS_MOTOR,
    COL_COTS_PULLEY,
    COL_COTS_TORCH,
    NEMA23_LEN,
    NEMA23_SHAFT_D,
    NEMA23_SHAFT_LEN,
    NEMA23_SQ,
    PULLEY_FLANGE_OD,
    PULLEY_OD,
    PULLEY_W,
    TORCH_BODY_D,
    TORCH_BODY_L,
    TORCH_NOZZLE_L,
    TORCH_TIP_Z_AT_HOME,
    TORCH_Y,
    X_BELT_IDLER_DX,
    X_BELT_IDLER_Z,
    X_BELT_PULLEY_Z,
    X_BELT_Y_CENTER,
    X_BOT_BRG_Z,
    X_CAR_FRONT_Y1,
    X_CAR_REAR_Y0,
    X_CAR_REAR_Y1,
    X_TB_BRG_DX,
    X_TB_BRG_DY,
    X_THRUST_BRG_DX,
    X_THRUST_BRG_DY,
    X_THRUST_BRG_Z,
    X_TOP_BRG_Z,
    Y_BELT_IDLER_DY,
    Y_BELT_IDLER_Z,
    Y_BELT_PULLEY_Z,
    Y_BELT_X_CENTER,
    Y_BOT_BRG_Z,
    Y_CAR_IN_OUTER,
    Y_CAR_OUT_INNER,
    Y_CAR_OUT_OUTER,
    Y_CAR_Y_OFFSET,
    Y_RAIL_LEN,
    Y_RAIL_X,
    Y_SIDE_BRG_DX,
    Y_SIDE_BRG_DY,
    Y_SIDE_BRG_Z,
    Y_TB_BRG_DY,
    Y_TB_BRG_DX,
    Y_TOP_BRG_Z,
    Z_BACK_BRG_Y,
    Z_CAR_SIDE_INNER_X,
    Z_CAR_TOP_MID_Z,
    Z_FB_BRG_DZ,
    Z_FB_BRG_X,
    Z_FRONT_BRG_Y,
    Z_SCREW_D,
    Z_SCREW_Y,
    Z_SIDE_BRG_X,
    Z_SIDE_BRG_Y,
    Z_SPINE_Z0,
    Z_SPINE_Z1,
    T_STRUCT,
)


def _cots_finish(solid, label: str, mat, color_hex: str, roughness: float = 0.45):
    solid.label = label
    mat.pbr = mat.pbr.override(roughness=roughness)
    solid.material = mat
    solid.color = color_hex
    return solid


# ===========================================================================
# Reusable COTS part primitives
# ===========================================================================

@model
def nema23_motor():
    """Standard NEMA 23 stepper motor (mounting face at Z=0, body Z=0..76, shaft Z=-24..0)."""
    # Body (Z = 0..76 mm)
    with bd.BuildSketch() as sk:
        bd.RectangleRounded(NEMA23_SQ, NEMA23_SQ, radius=5.0)
    body = bd.extrude(sk.face(), amount=NEMA23_LEN)
    # Front centering boss (Ø38 mm x 1.6 mm protruding into pilot bore, Z = -1.6..0)
    boss = bd.Pos(0, 0, -1.6) * bd.Cylinder(18.9, 1.6, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    body = body + boss
    body = _cots_finish(body, "motor_body", metals.aluminum(), COL_COTS_MOTOR, roughness=0.55)

    # Shaft (Z = -24..-1.6, stops flush with boss so single solid overlap is zero)
    shaft = bd.Pos(0, 0, -NEMA23_SHAFT_LEN) * bd.Cylinder(
        NEMA23_SHAFT_D / 2.0,
        NEMA23_SHAFT_LEN - 1.6,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    shaft = _cots_finish(shaft, "motor_shaft", metals.stainless(), COL_COTS_BEARING, roughness=0.22)
    return bd.Compound(children=[body, shaft], label="nema23_motor")


@model
def bearing_608():
    """Standard 608-2RS roller bearing (OD 22, ID 8, W 7 mm, centered at origin, axis Z)."""
    outer = bd.Cylinder(BRG_OD / 2.0, BRG_W)
    bore = bd.Cylinder(BRG_ID / 2.0, BRG_W + 2.0)
    ring = outer - bore
    return _cots_finish(ring, "bearing_608", metals.stainless(), COL_COTS_BEARING, roughness=0.18)


@model
def pulley_htd5m_20t():
    """20T HTD-5M aluminum timing pulley (OD 31.8, flange OD 36, W 20 mm, axis Z)."""
    core = bd.Cylinder(PULLEY_OD / 2.0, PULLEY_W - 3.0)
    f1 = bd.Pos(0, 0, -(PULLEY_W / 2.0 - 0.75)) * bd.Cylinder(PULLEY_FLANGE_OD / 2.0, 1.5)
    f2 = bd.Pos(0, 0, PULLEY_W / 2.0 - 0.75) * bd.Cylinder(PULLEY_FLANGE_OD / 2.0, 1.5)
    bore = bd.Cylinder(NEMA23_SHAFT_D / 2.0 + 0.05, PULLEY_W + 2.0)
    pulley = (core + f1 + f2) - bore
    return _cots_finish(pulley, "pulley_htd5m_20t", metals.aluminum(), COL_COTS_PULLEY, roughness=0.28)


@model
def plasma_torch_machine():
    """Straight machine plasma torch (Duramax style, tip at Z=0, barrel Z=55..235)."""
    # Tapered copper shield cap & nozzle (Z = 0..55 mm, exact Ø35 mm at shoulder)
    tip_cone = bd.Cone(
        2.5, 10.5, 22.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    cap_cone = bd.Pos(0, 0, 22.0) * bd.Cone(
        10.5, TORCH_BODY_D / 2.0, TORCH_NOZZLE_L - 22.0,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    nozzle = tip_cone + cap_cone
    nozzle = _cots_finish(nozzle, "torch_nozzle_copper", metals.copper(), COL_COTS_COPPER, roughness=0.28)

    # Main Ø35 mm machine torch barrel (Z = 55..235 mm) + top cable strain-relief cone
    barrel = bd.Pos(0, 0, TORCH_NOZZLE_L) * bd.Cylinder(
        TORCH_BODY_D / 2.0,
        TORCH_BODY_L,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    barrel = _cots_finish(barrel, "torch_barrel", plastics.abs_(), COL_COTS_TORCH, roughness=0.45)

    strain = bd.Pos(0, 0, TORCH_NOZZLE_L + TORCH_BODY_L) * bd.Cone(
        13.0, 8.5, 42.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    strain = _cots_finish(strain, "torch_lead_boot", plastics.rubber(), "#181B20", roughness=0.75)

    return bd.Compound(children=[nozzle, barrel, strain], label="plasma_torch")


# ===========================================================================
# Sub-group COTS hardware assemblies (matched to each kinematic link!)
# ===========================================================================

def _axle_pin(length: float, radius: float = 3.9, label: str = "axle"):
    """M8 bearing axle pin (radius 3.9 mm -> 0.1 mm radial clearance inside 8 mm bearing bore)."""
    pin = bd.Cylinder(radius, length)
    return _cots_finish(pin, label, metals.stainless(), "#9AA4B0", roughness=0.32)


@model
def cots_frame_belts():
    """Fixed Y-axis HTD-5M belt runs anchored along the outboard sides of both Y-rails."""
    # Straight belt runs along Y = -1458..+1458, centered at |X| = Y_BELT_X_CENTER (874), Z = 773.5
    # (1.6 mm clear below moving idler rims at Z = 777 so zero overlap at any Y pose!)
    belt_len = Y_RAIL_LEN - 4.0  # 2916 mm
    children = []
    for side, sx in (("left", -1.0), ("right", 1.0)):
        b = bd.Pos(sx * Y_BELT_X_CENTER, 0.0, 773.5) * bd.Box(BELT_W, belt_len, BELT_THK)
        b = _cots_finish(b, f"y_belt_{side}", plastics.rubber(), COL_COTS_BELT, roughness=0.80)
        children.append(b)
    return bd.Compound(children=children, label="cots_frame_belts")


@model
def cots_gantry_hardware():
    """COTS hardware riding on the Y-gantry bridge: 2 Y-motors, pulleys, 28 bearings & X-belt."""
    brg = bearing_608().shape
    motor = nema23_motor().shape
    pulley = pulley_htd5m_20t().shape
    children = []

    # 1. Twin Y-carriage rollers, axles, NEMA 23 Y-motors, pulleys & omega belt idlers
    # Lower carriage base is centered at Y = Y_CAR_Y_OFFSET (-80 mm)
    y0 = Y_CAR_Y_OFFSET
    for side, sx in (("left", -1.0), ("right", 1.0)):
        rx = sx * Y_RAIL_X
        # 4 Top + 4 Bottom rollers (axes along X)
        for z_tag, bz in (("top", Y_TOP_BRG_Z), ("bot", Y_BOT_BRG_Z)):
            for dy_tag, dy in (("front", y0 - Y_TB_BRG_DY), ("rear", y0 + Y_TB_BRG_DY)):
                for s_tag, dx in (("in", -sx * Y_TB_BRG_DX), ("out", sx * Y_TB_BRG_DX)):
                    p = bd.Pos(rx + dx, dy, bz) * bd.Rot(0, 90, 0) * brg
                    p.label = f"y_brg_{side}_{z_tag}_{dy_tag}_{s_tag}"
                    children.append(p)
                    if z_tag == "bot":
                        # Bottom anti-lift rollers use individual M8 stub axles (clear Y-rail neck!)
                        sign_x = 1.0 if dx > 0 else -1.0
                        ax = bd.Pos(rx + sign_x * 47.0, dy, bz) * bd.Rot(0, 90, 0) * _axle_pin(
                            32.0, label=f"y_axle_{side}_bot_{dy_tag}_{s_tag}"
                        )
                        children.append(ax)
                if z_tag == "top":
                    # Top rollers sit above Z=895 flange, so a single spanning M8 axle ties both cheeks
                    ax = bd.Pos(rx, dy, bz) * bd.Rot(0, 90, 0) * _axle_pin(
                        115.6, label=f"y_axle_{side}_top_{dy_tag}"
                    )
                    children.append(ax)

        # 4 Side lateral-guide rollers (axes along Z, under y_car_side_shelf at Z=870)
        for dy_tag, dy in (("front", y0 - Y_SIDE_BRG_DY), ("rear", y0 + Y_SIDE_BRG_DY)):
            for s_tag, dx in (("in", -sx * Y_SIDE_BRG_DX), ("out", sx * Y_SIDE_BRG_DX)):
                p = bd.Pos(rx + dx, dy, Y_SIDE_BRG_Z) * brg
                p.label = f"y_side_brg_{side}_{dy_tag}_{s_tag}"
                children.append(p)
                ax = bd.Pos(rx + dx, dy, Y_SIDE_BRG_Z + 3.0) * _axle_pin(
                    14.0, label=f"y_side_axle_{side}_{dy_tag}_{s_tag}"
                )
                children.append(ax)

        # NEMA 23 Y-axis stepper motor (bolted on outboard cheek outer face |X| = 888, Y = y0)
        m_rot = bd.Rot(0, 90, 0) if sx > 0 else bd.Rot(0, -90, 0)
        m = bd.Pos(sx * Y_CAR_OUT_OUTER, y0, Y_BELT_PULLEY_Z) * m_rot * motor
        m.label = f"y_motor_{side}"
        children.append(m)

        # 20T HTD-5M drive pulley on motor shaft inside belt channel (|X| = Y_BELT_X_CENTER = 874)
        pl = bd.Pos(sx * Y_BELT_X_CENTER, y0, Y_BELT_PULLEY_Z) * bd.Rot(0, 90, 0) * pulley
        pl.label = f"y_pulley_{side}"
        children.append(pl)

        # 2 Omega belt idler rollers + M8 axles (|X| = Y_BELT_X_CENTER, Y = y0 +/- 44, Z = 788)
        for dy_tag, dy in (("front", y0 - Y_BELT_IDLER_DY), ("rear", y0 + Y_BELT_IDLER_DY)):
            idl = bd.Pos(sx * Y_BELT_X_CENTER, dy, Y_BELT_IDLER_Z) * bd.Rot(0, 90, 0) * brg
            idl.label = f"y_idler_{side}_{dy_tag}"
            children.append(idl)
            iax = bd.Pos(sx * (Y_CAR_OUT_INNER - 4.0), dy, Y_BELT_IDLER_Z) * bd.Rot(0, 90, 0) * _axle_pin(
                22.0, label=f"y_idler_axle_{side}_{dy_tag}"
            )
            children.append(iax)

    # 2. Fixed X-axis HTD-5M timing belt run along rear of X-gantry (X = -742..+742, Y = 58, Z = 1070)
    # Sits 1.1 mm below moving X-idler rims (1084 - 11 = 1073) for zero kinematic interference!
    x_belt = bd.Pos(0.0, X_BELT_Y_CENTER, 1070.0) * bd.Box(1484.0, BELT_W, BELT_THK)
    x_belt = _cots_finish(x_belt, "x_belt", plastics.rubber(), COL_COTS_BELT, roughness=0.80)
    children.append(x_belt)

    return bd.Compound(children=children, label="cots_gantry_hardware")


@model
def cots_x_carriage_hardware():
    """COTS hardware riding on X-carriage + Z-spine: 12 X-rollers, X-motor, Z-motor & Tr12 screw."""
    brg = bearing_608().shape
    motor = nema23_motor().shape
    pulley = pulley_htd5m_20t().shape
    children = []

    # 1. X-carriage Top & Bottom rollers (8x 608-2RS, axes along Y)
    for z_tag, bz in (("top", X_TOP_BRG_Z), ("bot", X_BOT_BRG_Z)):
        for dx_tag, dx in (("left", -X_TB_BRG_DX), ("right", X_TB_BRG_DX)):
            for dy_tag, dy in (("front", -X_TB_BRG_DY), ("rear", X_TB_BRG_DY)):
                p = bd.Pos(dx, dy, bz) * bd.Rot(90, 0, 0) * brg
                p.label = f"x_brg_{z_tag}_{dx_tag}_{dy_tag}"
                children.append(p)
            # Spanning M8 axle between front/rear cheeks (Y = -75..+75 -> 149.6 mm)
            ax = bd.Pos(dx, 0.0, bz) * bd.Rot(90, 0, 0) * _axle_pin(
                149.6, label=f"x_axle_{z_tag}_{dx_tag}"
            )
            children.append(ax)

    # 2. X-carriage front & rear lateral thrust rollers (4x 608-2RS, axes along Z, Z = 1048)
    for dx_tag, dx in (("left", -X_THRUST_BRG_DX), ("right", X_THRUST_BRG_DX)):
        for dy_tag, dy in (("front", -X_THRUST_BRG_DY), ("rear", X_THRUST_BRG_DY)):
            p = bd.Pos(dx, dy, X_THRUST_BRG_Z) * brg
            p.label = f"x_thrust_brg_{dx_tag}_{dy_tag}"
            children.append(p)
            ax = bd.Pos(dx, dy, X_THRUST_BRG_Z - 3.0) * _axle_pin(
                14.0, label=f"x_thrust_axle_{dx_tag}_{dy_tag}"
            )
            children.append(ax)

    # 3. NEMA 23 X-axis stepper motor (rear face Y = +80, shaft points -Y into belt channel)
    xm = bd.Pos(0.0, X_CAR_REAR_Y1, X_BELT_PULLEY_Z) * bd.Rot(-90, 0, 0) * motor
    xm.label = "x_motor"
    children.append(xm)

    # 20T HTD-5M X-drive pulley (Y = X_BELT_Y_CENTER = +58, Z = 1106)
    xpl = bd.Pos(0.0, X_BELT_Y_CENTER, X_BELT_PULLEY_Z) * bd.Rot(90, 0, 0) * pulley
    xpl.label = "x_pulley"
    children.append(xpl)

    # 2 Omega X-belt idler rollers + M8 axles (X = +/-44, Y = +58, Z = 1084)
    for dx_tag, dx in (("left", -X_BELT_IDLER_DX), ("right", X_BELT_IDLER_DX)):
        idl = bd.Pos(dx, X_BELT_Y_CENTER, X_BELT_IDLER_Z) * bd.Rot(90, 0, 0) * brg
        idl.label = f"x_idler_{dx_tag}"
        children.append(idl)
        iax = bd.Pos(dx, X_CAR_REAR_Y0 - 7.0, X_BELT_IDLER_Z) * bd.Rot(90, 0, 0) * _axle_pin(
            26.0, label=f"x_idler_axle_{dx_tag}"
        )
        children.append(iax)

    # 4. NEMA 23 Z-axis stepper motor on top of z_spine_motor_plate (Z = 1245, shaft down -Z to 1221)
    zm = bd.Pos(0.0, Z_SCREW_Y, Z_SPINE_Z1 + T_STRUCT) * motor
    zm.label = "z_motor"
    children.append(zm)

    # 5. Flexible shaft coupler (Z = 1212..1238, hollow bore for motor shaft above Z=1220.5) & Tr12 screw
    c_body = bd.Cylinder(9.5, 26.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    c_bore = bd.Pos(0.0, 0.0, 8.5) * bd.Cylinder(
        NEMA23_SHAFT_D / 2.0 + 0.15, 20.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    coupler = bd.Pos(0.0, Z_SCREW_Y, 1212.0) * (c_body - c_bore)
    coupler = _cots_finish(coupler, "z_coupler", metals.aluminum(), COL_COTS_PULLEY, roughness=0.25)

    screw = bd.Pos(0.0, Z_SCREW_Y, Z_SPINE_Z0 - T_STRUCT) * bd.Cylinder(
        Z_SCREW_D / 2.0,
        1212.0 - (Z_SPINE_Z0 - T_STRUCT),
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    screw = _cots_finish(screw, "z_leadscrew", metals.stainless(), COL_COTS_BEARING, roughness=0.25)
    children.extend([coupler, screw])

    return bd.Compound(children=children, label="cots_x_carriage_hardware")


@model
def cots_z_carriage_hardware():
    """COTS hardware riding on Z-carriage: 10 Z-rollers (front, back, side) & bronze leadscrew nut."""
    brg = bearing_608().shape
    children = []

    # 8 Front/Back Z-rollers (axes along X, riding on z_spine_rail_plate Y=-125 & Y=-120)
    for y_tag, by in (("front", Z_FRONT_BRG_Y), ("back", Z_BACK_BRG_Y)):
        for dz_tag, dz in (("low", -Z_FB_BRG_DZ), ("high", Z_FB_BRG_DZ)):
            bz = Z_CAR_TOP_MID_Z + dz
            for sx_tag, sx in (("left", -1.0), ("right", 1.0)):
                p = bd.Pos(sx * Z_FB_BRG_X, by, bz) * bd.Rot(0, 90, 0) * brg
                p.label = f"z_brg_{y_tag}_{dz_tag}_{sx_tag}"
                children.append(p)
                # Stub axle from side cheek (|X|=76) through bore into roller (|X|=50) -> 30 mm at 60.5
                ax = bd.Pos(sx * 60.5, by, bz) * bd.Rot(0, 90, 0) * _axle_pin(
                    30.0, label=f"z_axle_{y_tag}_{dz_tag}_{sx_tag}"
                )
                children.append(ax)

    # 2 Side lateral-guide rollers (axes along Y, riding on z_spine_web X=+/-35 at Z=1150)
    for sx_tag, sx in (("left", -1.0), ("right", 1.0)):
        p = bd.Pos(sx * Z_SIDE_BRG_X, Z_SIDE_BRG_Y, Z_CAR_TOP_MID_Z) * bd.Rot(90, 0, 0) * brg
        p.label = f"z_side_brg_{sx_tag}"
        children.append(p)
        ax = bd.Pos(sx * Z_SIDE_BRG_X, Z_SIDE_BRG_Y + 3.0, Z_CAR_TOP_MID_Z) * bd.Rot(90, 0, 0) * _axle_pin(
            14.0, label=f"z_side_axle_{sx_tag}"
        )
        children.append(ax)

    # Bronze Tr12 leadscrew nut flange seated under z_car_nut_plate (Z = 1152..1168, bore 12.4 > 12.0)
    nut_outer = bd.Cylinder(12.0, 16.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    nut_bore = bd.Cylinder(Z_SCREW_D / 2.0 + 0.2, 18.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    nut = bd.Pos(0.0, Z_SCREW_Y, 1152.0) * (nut_outer - nut_bore)
    nut = _cots_finish(nut, "z_leadscrew_nut", metals.bronze(), "#B88A44", roughness=0.30)
    children.append(nut)

    return bd.Compound(children=children, label="cots_z_carriage_hardware")


@model
def cots_torch_hardware():
    """Machine plasma torch gripped in z_float_head (tip at Z = 980.0 when z_axis = 0)."""
    torch = bd.Pos(0.0, TORCH_Y, TORCH_TIP_Z_AT_HOME) * plasma_torch_machine().shape
    torch.label = "machine_plasma_torch"
    return bd.Compound(children=[torch], label="cots_torch_hardware")


if __name__ == "__main__":
    nema23_motor()
    plasma_torch_machine()
    cots_gantry_hardware()
    cots_x_carriage_hardware()
    cots_z_carriage_hardware()
    cots_torch_hardware()
