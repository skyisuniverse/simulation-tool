"""Lower plinth sub-assembly: anti-vibration feet, machined aluminum chassis,
side heat-exchanger louvers, internal pulse-tube compressor core, and rear I/O bay.
"""

import math

import build123d as bd
from bd_materials import metals, plastics
from cad import model
from cad.build123d import materials

import spec


def _rounded_rect_prism(width: float, depth: float, radius: float, height: float, z0: float):
    sk = bd.RectangleRounded(width, depth, radius)
    return bd.Pos(0, 0, z0) * bd.extrude(sk, height)


def _build_isolator_feet():
    pads = []
    bodies = []
    collars = []
    for idx, (fx, fy) in enumerate(spec.FOOT_POSITIONS, start=1):
        # Elastomer sorbothane desk pad (Z = 0 .. 4)
        pad = bd.Pos(fx, fy, 0.0) * bd.Cylinder(
            spec.FOOT_R - 1.2, 4.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
        )
        pad.label = f"foot_pad_{idx}"
        pad.material = plastics.rubber()
        pad.color = spec.COL_RUBBER
        pads.append(pad)

        # Machined titanium vibration-isolation body (Z = 4 .. 12)
        body = bd.Pos(fx, fy, 4.0) * bd.Cylinder(
            spec.FOOT_R, 8.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
        )
        groove = bd.Pos(fx, fy, 7.0) * (
            bd.Cylinder(spec.FOOT_R + 0.5, 2.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
            - bd.Cylinder(spec.FOOT_R - 1.8, 2.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
        )
        body = body - groove
        body = body.chamfer(0.8, None, body.edges().filter_by(bd.GeomType.CIRCLE).sort_by(bd.Axis.Z)[0:1])
        body.label = f"foot_body_{idx}"
        body.material = materials.anodized(spec.COL_CHASSIS_DARK)
        bodies.append(body)

        # Brass leveling collar (Z = 12 .. 14, seats flush under plinth skirt)
        collar = bd.Pos(fx, fy, 12.0) * bd.Cylinder(
            spec.FOOT_R - 3.5, 2.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
        )
        collar.label = f"foot_collar_{idx}"
        collar.material = metals.brass()
        collar.color = spec.COL_BRASS
        collars.append(collar)

    return bd.Compound(children=pads + bodies + collars, label="isolator_feet")


def _build_plinth_chassis():
    # Recessed lower intake skirt (Z = 14 .. 22)
    skirt = _rounded_rect_prism(
        spec.PLINTH_W - 18.0,
        spec.PLINTH_D - 18.0,
        spec.PLINTH_CORNER_R - 9.0,
        spec.PLINTH_SKIRT_H,
        spec.PLINTH_Z0,
    )
    # Intake vent notches on front/back and left/right of skirt
    vent_cuts = []
    for x in (-48, -32, -16, 0, 16, 32, 48):
        vent_cuts.append(
            bd.Pos(x, 0, spec.PLINTH_Z0 + 2.0)
            * bd.Box(9.0, spec.PLINTH_D, 3.8, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
        )
    for y in (-48, -32, -16, 0, 16, 32, 48):
        vent_cuts.append(
            bd.Pos(0, y, spec.PLINTH_Z0 + 2.0)
            * bd.Box(spec.PLINTH_W, 9.0, 3.8, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
        )
    skirt = skirt - vent_cuts
    skirt.label = "plinth_skirt"
    skirt.material = materials.anodized(spec.COL_CHASSIS_MID)

    # Main outer squircle chassis (Z = 22 .. 124)
    main = _rounded_rect_prism(
        spec.PLINTH_W,
        spec.PLINTH_D,
        spec.PLINTH_CORNER_R,
        spec.PLINTH_TOP_Z - spec.PLINTH_MAIN_Z0,
        spec.PLINTH_MAIN_Z0,
    )

    # Edge chamfers on outer perimeter top and bottom
    top_edges = main.edges().filter_by_position(bd.Axis.Z, spec.PLINTH_TOP_Z - 0.1, spec.PLINTH_TOP_Z + 0.1)
    bot_edges = main.edges().filter_by_position(bd.Axis.Z, spec.PLINTH_MAIN_Z0 - 0.1, spec.PLINTH_MAIN_Z0 + 0.1)
    main = main.chamfer(2.8, None, top_edges)
    main = main.chamfer(2.0, None, bot_edges)

    cuts = []

    # 1. Front Control Drawer cavity (X in [-74, +74], Y in [-122, +2], Z in [28, 74])
    cuts.append(
        bd.Pos(0, (-spec.PLINTH_D / 2.0 - 2.0 + spec.DRAWER_CAV_Y_BACK) / 2.0, spec.DRAWER_CAV_Z0)
        * bd.Box(
            spec.DRAWER_CAV_W,
            spec.DRAWER_CAV_Y_BACK - (-spec.PLINTH_D / 2.0 - 2.0),
            spec.DRAWER_CAV_H,
            align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
        )
    )

    # 2. Front OLED Telemetry Display recess (X in [-66, +66], Y in [-122, -108], Z in [82, 114])
    cuts.append(
        bd.Pos(0, -spec.PLINTH_D / 2.0 + (spec.DISP_CAV_DEPTH - 2.0) / 2.0, spec.DISP_CAV_Z0)
        * bd.Box(
            spec.DISP_CAV_W,
            spec.DISP_CAV_DEPTH + 2.0,
            spec.DISP_CAV_H,
            align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
        )
    )

    # 3. Internal Rear Compressor & Heat-Exchanger chamber (X in [-108, +108], Y in [+10, +106], Z in [28, 114])
    cuts.append(
        bd.Pos(0, 58.0, 28.0)
        * bd.Box(216.0, 96.0, 86.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    )

    # 4. Left & right side acoustic-damped horizontal cooling louvers (9 slots per side)
    for i in range(9):
        lz = 35.0 + i * 8.2
        cuts.append(
            bd.Pos(0, 55.0, lz)
            * bd.Box(spec.PLINTH_W + 4.0, 74.0, 4.2, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
        )

    # 5. Rear I/O recessed bay (+Y face: X in [-82, +82], Y in [111, 122], Z in [30, 108])
    cuts.append(
        bd.Pos(0, 116.5, 30.0)
        * bd.Box(164.0, 11.0, 78.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    )

    # 6. Top circular decorative reveal groove (R = 99 .. 101.5, Z = 122.8 .. 124.5)
    groove = bd.Pos(0, 0, spec.PLINTH_TOP_Z - 1.2) * (
        bd.Cylinder(101.5, 2.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
        - bd.Cylinder(99.0, 2.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    )
    cuts.append(groove)

    main = main - cuts
    main.label = "plinth_chassis"
    main.material = materials.anodized(spec.COL_CHASSIS_DARK)

    # Decorative brushed titanium front accent trim bezel around top of plinth
    trim_ring = bd.Pos(0, 0, spec.PLINTH_TOP_Z - 1.1) * (
        bd.Cylinder(101.1, 1.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
        - bd.Cylinder(99.4, 1.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    )
    trim_ring.label = "deck_trim_ring"
    trim_ring.material = metals.brass()
    trim_ring.color = spec.COL_GOLD_PLATE

    return bd.Compound(children=[skirt, main, trim_ring], label="plinth_shell")


def _build_compressor_core():
    """Internal closed-cycle pulse-tube compressor drum and twin copper fin radiators."""
    parts = []

    # Central pulse-tube compressor drum (Y = 58, Z = 32 .. 106)
    drum = bd.Pos(0, 58.0, 32.0) * bd.Cylinder(
        30.0, 74.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    # Cooling rings on drum
    ring_cuts = []
    for i in range(7):
        rz = 40.0 + i * 8.5
        ring_cuts.append(
            bd.Pos(0, 58.0, rz)
            * (
                bd.Cylinder(31.0, 3.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
                - bd.Cylinder(27.0, 3.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
            )
        )
    drum = drum - ring_cuts
    drum.label = "pulse_tube_compressor"
    drum.material = materials.anodized(spec.COL_CHASSIS_MID)
    parts.append(drum)

    # Twin copper radiator fin stacks behind left & right louvers (X in [-105,-80] & [80,105])
    for side, sx in (("left", -92.5), ("right", 92.5)):
        fins = []
        for j in range(11):
            fy = 22.0 + j * 6.8
            fin = bd.Pos(sx, fy, 33.0) * bd.Box(
                22.0, 2.2, 74.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
            )
            fins.append(fin)
        # Manifold tubes running through the fins
        tube_top = bd.Pos(sx, 56.0, 96.0) * bd.Rot(90, 0, 0) * bd.Cylinder(4.0, 74.0)
        tube_bot = bd.Pos(sx, 56.0, 44.0) * bd.Rot(90, 0, 0) * bd.Cylinder(4.0, 74.0)
        hx = fins[0]
        for f in fins[1:]:
            hx = hx + f
        hx = hx + tube_top + tube_bot
        hx.label = f"copper_radiator_{side}"
        hx.material = metals.copper()
        hx.color = spec.COL_COPPER
        parts.append(hx)

    return bd.Compound(children=parts, label="compressor_core")


def _build_rear_io_panel():
    """Recessed rear I/O panel with power, optical Q-Link, USB4, helium service port, and KF16 vacuum port."""
    parts = []
    y_back = 111.5  # seated 0.5 mm clear of rear bay back wall (111.0)
    plate_t = 2.5
    y_face = y_back + plate_t  # 114.0

    plate = bd.Pos(0, y_back + plate_t / 2.0, 31.0) * bd.Box(
        162.0, plate_t, 76.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    plate.label = "io_backplate"
    plate.material = materials.brushed(substrate=metals.titanium())
    parts.append(plate)

    # IEC C14 Power inlet housing (left bottom: X = -58, Z = 54)
    iec = bd.Pos(-58.0, y_face + 2.0, 54.0) * bd.Box(26.0, 4.0, 18.0)
    iec_pocket = bd.Pos(-58.0, y_face + 3.0, 54.0) * bd.Box(21.0, 3.0, 13.0)
    iec = iec - iec_pocket
    iec.label = "iec_power_inlet"
    iec.material = materials.connector_housing("black")
    parts.append(iec)

    # 3 IEC brass prongs (seated cleanly on inner back face Y = y_face + 1.5)
    for px, pz in ((-63.0, 52.0), (-53.0, 52.0), (-58.0, 57.0)):
        prong = bd.Pos(px, y_face + 2.75, pz) * bd.Box(2.2, 2.5, 3.2)
        prong.label = f"iec_prong_{int(px)}"
        prong.material = metals.brass()
        parts.append(prong)

    # Power rocker switch (left top: X = -58, Z = 84)
    sw = bd.Pos(-58.0, y_face + 2.0, 84.0) * bd.Box(16.0, 4.0, 22.0)
    sw.label = "power_switch"
    sw.material = materials.connector_housing("black")
    parts.append(sw)

    # Dual LC Duplex Optical Q-Link cages (center top: X = -18, +8, Z = 84)
    for idx, ox in enumerate((-18.0, 8.0), start=1):
        cage = bd.Pos(ox, y_face + 2.2, 84.0) * bd.Box(18.0, 4.4, 12.0)
        cage_cut = bd.Pos(ox, y_face + 3.2, 84.0) * bd.Box(14.5, 3.0, 8.5)
        cage = cage - cage_cut
        cage.label = f"qlink_optical_port_{idx}"
        cage.material = metals.stainless()
        parts.append(cage)

    # Dual USB4 + 10GbE Ethernet ports (center bottom: Z = 54)
    for idx, ux in enumerate((-24.0, -8.0), start=1):
        usb = bd.Pos(ux, y_face + 1.5, 54.0) * bd.Box(10.0, 3.0, 4.2)
        usb.label = f"usb4_port_{idx}"
        usb.material = metals.stainless()
        parts.append(usb)

    eth = bd.Pos(14.0, y_face + 2.0, 54.0) * bd.Box(16.0, 4.0, 14.0)
    eth_cut = bd.Pos(14.0, y_face + 3.0, 54.0) * bd.Box(12.5, 3.0, 10.5)
    eth = eth - eth_cut
    eth.label = "ethernet_10gbe"
    eth.material = metals.stainless()
    parts.append(eth)

    # High-Pressure Helium Charging Valve Brass Hex Cap (right top: X = +54, Z = 84)
    he_collar = (
        bd.Pos(54.0, y_face, 84.0)
        * bd.Rot(-90, 0, 0)
        * bd.Cylinder(11.0, 2.5, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    )
    he_hex = bd.extrude(bd.RegularPolygon(radius=8.5, side_count=6), 4.0)
    he_hex = bd.Pos(54.0, y_face + 2.5, 84.0) * bd.Rot(-90, 0, 0) * he_hex
    he_port = he_collar + he_hex
    he_port.label = "helium_service_port"
    he_port.material = metals.brass()
    he_port.color = spec.COL_BRASS
    parts.append(he_port)

    # KF16 Vacuum Roughing Blank Flange (right bottom: X = +54, Z = 50)
    kf_base = (
        bd.Pos(54.0, y_face, 50.0)
        * bd.Rot(-90, 0, 0)
        * bd.Cylinder(15.0, 3.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    )
    kf_cap = (
        bd.Pos(54.0, y_face + 3.0, 50.0)
        * bd.Rot(-90, 0, 0)
        * bd.Cone(15.0, 11.5, 2.5, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    )
    kf = kf_base + kf_cap
    kf.label = "kf16_vacuum_port"
    kf.material = metals.stainless()
    parts.append(kf)

    return bd.Compound(children=parts, label="rear_io_panel")


@model
def base_plinth():
    feet = _build_isolator_feet()
    shell = _build_plinth_chassis()
    compressor = _build_compressor_core()
    rear_io = _build_rear_io_panel()
    asm = bd.Compound(children=[feet, shell, compressor, rear_io], label="base_plinth")
    bb = asm.bounding_box()
    assert abs(bb.min.Z - 0.0) < 0.05, bb
    assert abs(bb.max.Z - spec.PLINTH_TOP_Z) < 0.05, bb
    assert abs(bb.size.X - spec.PLINTH_W) < 0.1, bb
    return asm


if __name__ == "__main__":
    base_plinth()
