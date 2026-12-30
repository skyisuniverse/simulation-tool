"""Modular 800V Aerospace High-Voltage Smart Li-Ion Battery Pack.

Used in distributed arrays across both Super Heavy Booster (Aft ETVC bay & Forward
Grid Fin bay) and Starship Upper Stage (Aft Flap bay, Primary Payload Deck, Forward
Nosecone bay).

Local coordinate convention:
- Bottom mounting face rests flush on Z = 0.
- Front connector & service face points toward -Y (radially inward when mounted on hull decks).
- Envelope: ~1280 mm (X, across mounting ears) x 860 mm (Y, incl. HV ports) x 460 mm (Z).
"""

import build123d as bd
from bd_materials import metals, plastics
from cad import model

import spec

PACK_LEN_X = 1180.0
PACK_DEP_Y = 700.0
COLD_PLATE_H = 45.0
HOUSING_H = 340.0
LID_H = 60.0


def _rounded_rect_prism(length_x: float, width_y: float, height_z: float, fillet_r: float) -> bd.Solid:
    """Extrude a centered XY rounded rectangle from Z=0 to Z=height_z."""
    face = bd.RectangleRounded(length_x, width_y, fillet_r)
    return bd.extrude(face, height_z)


def build_hv_battery_pack(label: str = "hv_battery_pack") -> bd.Compound:
    """Construct a detailed 800V aerospace smart battery pack with zero internal overlaps."""
    # 1. Machined 6061-T6 aluminum liquid cold plate base with 4 mounting lugs (Z = 0..45)
    plate_core = _rounded_rect_prism(PACK_LEN_X + 20.0, PACK_DEP_Y + 20.0, COLD_PLATE_H, 22.0)
    ears = []
    for sx in (-1, 1):
        for sy in (-1, 1):
            ear = bd.Pos(sx * (PACK_LEN_X / 2.0 + 35.0), sy * (PACK_DEP_Y / 2.0 - 110.0), 0.0) * _rounded_rect_prism(
                90.0, 130.0, 32.0, 14.0
            )
            ears.append(ear)
    cold_plate = plate_core
    for ear in ears:
        cold_plate = cold_plate + ear
    bolt_holes = [
        bd.Pos(sx * (PACK_LEN_X / 2.0 + 50.0), sy * (PACK_DEP_Y / 2.0 - 110.0), 0.0)
        * bd.Cylinder(14.0, 40.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
        for sx in (-1, 1)
        for sy in (-1, 1)
    ]
    cold_plate = cold_plate - bolt_holes
    cold_plate.label = "cold_plate_base"
    cold_plate.material = metals.aluminum()
    cold_plate.color = spec.COLOR_HEATSINK_ALU

    # 2. Cryo-teal coolant quick-connect manifold on front edge of cold plate (Y = -360..-425)
    manifold_y = -(PACK_DEP_Y / 2.0 + 10.0)
    manifold_bar = bd.Pos(-320.0, manifold_y - 18.0, 6.0) * bd.Box(
        220.0, 36.0, 33.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    inlet_stub = (
        bd.Pos(-375.0, manifold_y - 36.0, 22.5)
        * bd.Rot(90, 0, 0)
        * bd.Cylinder(12.0, 34.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    )
    outlet_stub = (
        bd.Pos(-265.0, manifold_y - 36.0, 22.5)
        * bd.Rot(90, 0, 0)
        * bd.Cylinder(12.0, 34.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    )
    coolant_manifold = manifold_bar + inlet_stub + outlet_stub
    coolant_manifold.label = "coolant_manifold"
    coolant_manifold.material = metals.aluminum()
    coolant_manifold.color = spec.COLOR_THERMAL_TEAL

    # 3. Structural anodized battery cell enclosure with integral side heat-sink ribs (Z = 45..385)
    z_body = COLD_PLATE_H
    enclosure = bd.Pos(0.0, 0.0, z_body) * _rounded_rect_prism(PACK_LEN_X, PACK_DEP_Y, HOUSING_H, 28.0)

    # Integral vertical stiffening/cooling fins on left & right ends (+/-X)
    fin_list = []
    for sx in (-1, 1):
        for i in range(-4, 5):
            fy = i * 62.0
            fin = bd.Pos(sx * (PACK_LEN_X / 2.0 + 14.0), fy, z_body + 24.0) * bd.Box(
                28.0, 20.0, HOUSING_H - 48.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
            )
            fin_list.append(fin)
    # Rear cooling ribs (+Y face)
    for i in range(-6, 7):
        fx = i * 82.0
        fin = bd.Pos(fx, PACK_DEP_Y / 2.0 + 14.0, z_body + 24.0) * bd.Box(
            24.0, 28.0, HOUSING_H - 48.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
        )
        fin_list.append(fin)
    for fin in fin_list:
        enclosure = enclosure + fin
    enclosure.label = "battery_enclosure"
    enclosure.material = metals.aluminum()
    enclosure.color = spec.COLOR_HV_HOUSING

    # 4. Top BMS controller & cell-balancing cover (Z = 385..445)
    z_lid = z_body + HOUSING_H
    bms_lid = bd.Pos(0.0, 0.0, z_lid) * _rounded_rect_prism(PACK_LEN_X - 80.0, PACK_DEP_Y - 80.0, LID_H, 22.0)
    # Raised structural X-rib bosses on BMS cover
    rib_a = bd.Pos(-260.0, 0.0, z_lid + LID_H) * _rounded_rect_prism(380.0, 440.0, 14.0, 12.0)
    rib_b = bd.Pos(260.0, 0.0, z_lid + LID_H) * _rounded_rect_prism(380.0, 440.0, 14.0, 12.0)
    bms_lid = bms_lid + rib_a + rib_b
    bms_lid.label = "bms_controller_lid"
    bms_lid.material = metals.aluminum()
    bms_lid.color = spec.COLOR_HV_LID

    # 5. Top HV Warning & Status Strip (flush on lid Z = 445..459)
    hv_stripe = bd.Pos(0.0, -(PACK_DEP_Y / 2.0 - 90.0), z_lid + LID_H) * bd.Box(
        820.0, 46.0, 10.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    hv_stripe.label = "hv_warning_strip"
    hv_stripe.material = plastics.abs_()
    hv_stripe.color = spec.COLOR_HV_ORANGE

    # 6. Front 800V HV Safety-Orange Terminal Shroud & Dual-Pole Turrets (Y = -350..-455)
    front_y = -PACK_DEP_Y / 2.0
    shroud = bd.Pos(-180.0, front_y - 32.0, z_body + 80.0) * bd.Box(
        420.0, 64.0, 180.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    pos_turret = (
        bd.Pos(-280.0, front_y - 64.0, z_body + 170.0)
        * bd.Rot(90, 0, 0)
        * bd.Cylinder(44.0, 56.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    )
    neg_turret = (
        bd.Pos(-80.0, front_y - 64.0, z_body + 170.0)
        * bd.Rot(90, 0, 0)
        * bd.Cylinder(44.0, 56.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    )
    hv_terminals = shroud + pos_turret + neg_turret
    hv_terminals.label = "hv_terminal_block"
    hv_terminals.material = plastics.peek()
    hv_terminals.color = spec.COLOR_HV_ORANGE

    # Copper high-current busbar pins projecting out of HV turrets (Y = -470..-505)
    pin_pos = (
        bd.Pos(-280.0, front_y - 120.0, z_body + 170.0)
        * bd.Rot(90, 0, 0)
        * bd.Cylinder(18.0, 32.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    )
    pin_neg = (
        bd.Pos(-80.0, front_y - 120.0, z_body + 170.0)
        * bd.Rot(90, 0, 0)
        * bd.Cylinder(18.0, 32.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    )
    hv_pins = bd.Compound(children=[pin_pos, pin_neg], label="hv_copper_pins")
    for p, nm in ((pin_pos, "hv_pin_pos"), (pin_neg, "hv_pin_neg")):
        p.label = nm
        p.material = metals.copper()
        p.color = spec.COLOR_MOTOR_COPPER

    # 7. Front 48V BMS Telemetry & Pyro-Disconnect Header (Electric Blue, right side)
    bms_bezel = bd.Pos(290.0, front_y - 24.0, z_body + 100.0) * bd.Box(
        260.0, 48.0, 140.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    bms_plug_a = (
        bd.Pos(230.0, front_y - 48.0, z_body + 170.0)
        * bd.Rot(90, 0, 0)
        * bd.Cylinder(30.0, 36.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    )
    bms_plug_b = (
        bd.Pos(350.0, front_y - 48.0, z_body + 170.0)
        * bd.Rot(90, 0, 0)
        * bd.Cylinder(24.0, 36.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    )
    lv_bms_port = bms_bezel + bms_plug_a + bms_plug_b
    lv_bms_port.label = "lv_bms_connector"
    lv_bms_port.material = metals.aluminum()
    lv_bms_port.color = spec.COLOR_LV_BLUE

    # 8. Front Healthy Status Bar (Green LED bezel)
    status_led = bd.Pos(290.0, front_y - 12.0, z_body + 265.0) * bd.Box(
        180.0, 24.0, 24.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    status_led.label = "status_indicator"
    status_led.material = plastics.abs_()
    status_led.color = spec.COLOR_STATUS_GREEN

    return bd.Compound(
        children=[
            cold_plate,
            coolant_manifold,
            enclosure,
            bms_lid,
            hv_stripe,
            hv_terminals,
            hv_pins,
            lv_bms_port,
            status_led,
        ],
        label=label,
    )


@model
def hv_battery_pack():
    """Standalone 800V Smart Li-Ion Aerospace Battery Pack document."""
    return build_hv_battery_pack("hv_battery_pack")


if __name__ == "__main__":
    hv_battery_pack()
