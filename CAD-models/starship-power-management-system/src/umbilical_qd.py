"""Ground & Interstage Electrical Umbilical Quick Disconnect Assemblies:
- quick_disconnect_panel: Booster Quick Disconnect (BQD) / Ship Quick Disconnect (SQD / "SQUID")
  ground shore-power (800V + 48V), telemetry, and purge umbilical interface panel.
- interstage_umbilical: Hot-stage breakaway electrical umbilical bridging Booster & Ship
  power/data buses prior to stage separation.

Local coordinate convention:
- quick_disconnect_panel: Hull-mounting back plane at Y = 0, extending outward along +Y (or rotated onto hull);
  vertically centered on Z = 0.
- interstage_umbilical: Base flange rests on Z = 0, extending upward to Z = 440 mm.
"""

import build123d as bd
from bd_materials import metals, plastics
from cad import model

import spec


@model
def quick_disconnect_panel():
    """Machined BQD / SQD ground-power & telemetry blind-mate quick disconnect panel."""
    wx, wz = 1160.0, 880.0
    plate_t = 70.0

    # Heavy stainless/titanium hull-mounted bulkhead flange (Y = 0..70)
    flange = (
        bd.Pos(0.0, plate_t / 2.0, 0.0)
        * bd.Rot(90, 0, 0)
        * bd.extrude(bd.RectangleRounded(wx, wz, 48.0), plate_t, both=False)
    )
    # Wait: Rot(90, 0, 0) maps local +Z to world -Y! Let's extrude cleanly along +Y using Plane.XZ!
    # Using Box or Plane.XZ keeps Y strictly in [0, plate_t]. Let's build cleanly on Plane.XZ -> extrude along -Y or +Y.
    # Let's check: Plane.XZ has normal (0, -1, 0), so extruding positive goes along -Y!
    # To extrude cleanly from Y=0 to Y=+plate_t, build on XY (Z=0..plate_t) then Rot(-90, 0, 0) -> local +Z maps to +Y!
    flange = (
        bd.Rot(-90, 0, 0)
        * bd.extrude(bd.RectangleRounded(wx, wz, 48.0), plate_t)
    )
    flange.label = "qd_bulkhead_flange"
    flange.material = metals.stainless()
    flange.color = spec.COLOR_RING_FRAME

    # Recessed umbilical carrier block (Y = 70..230)
    carrier = bd.Pos(0.0, plate_t, 0.0) * bd.Box(
        wx - 180.0, 160.0, wz - 180.0, align=(bd.Align.CENTER, bd.Align.MIN, bd.Align.CENTER)
    )
    carrier.label = "qd_carrier_block"
    carrier.material = metals.aluminum()
    carrier.color = spec.COLOR_ACTUATOR_BODY

    # Twin conical tower-arm alignment guide pins at X = +/-410 (Y = 230..440)
    guides = []
    for idx, sx in enumerate((-1, 1)):
        base_cyl = (
            bd.Pos(sx * 410.0, plate_t + 160.0, 0.0)
            * bd.Rot(-90, 0, 0)
            * bd.Cylinder(48.0, 120.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
        )
        cone_tip = (
            bd.Pos(sx * 410.0, plate_t + 280.0, 0.0)
            * bd.Rot(-90, 0, 0)
            * bd.Cone(48.0, 14.0, 90.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
        )
        pin = base_cyl + cone_tip
        pin.label = f"qd_guide_pin_{idx + 1}"
        pin.material = metals.titanium()
        pin.color = spec.COLOR_TITANIUM
        guides.append(pin)

    # Upper Row (Z = +160): Twin 800V DC Shore-Power Blind-Mate Receptacles (HV Orange)
    hv_shroud = bd.Pos(0.0, plate_t + 160.0, 160.0) * bd.Box(
        520.0, 80.0, 210.0, align=(bd.Align.CENTER, bd.Align.MIN, bd.Align.CENTER)
    )
    for sx in (-130.0, 130.0):
        hv_shroud = hv_shroud + (
            bd.Pos(sx, plate_t + 240.0, 160.0)
            * bd.Rot(-90, 0, 0)
            * bd.Cylinder(64.0, 85.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
        )
    hv_shroud.label = "qd_800v_shore_power"
    hv_shroud.material = plastics.peek()
    hv_shroud.color = spec.COLOR_HV_ORANGE

    # Copper high-current shore pins projecting slightly inside/past shroud
    hv_pins = []
    for idx, sx in enumerate((-130.0, 130.0)):
        pin = (
            bd.Pos(sx, plate_t + 325.0, 160.0)
            * bd.Rot(-90, 0, 0)
            * bd.Cylinder(28.0, 32.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
        )
        pin.label = f"qd_hv_pin_{idx + 1}"
        pin.material = metals.copper()
        pin.color = spec.COLOR_MOTOR_COPPER
        hv_pins.append(pin)

    # Lower-Left (X = -150, Z = -150): 48V Housekeeping Ground Power Receptacle (Electric Blue)
    lv_port = (
        bd.Pos(-150.0, plate_t + 160.0, -150.0)
        * bd.Rot(-90, 0, 0)
        * bd.Cylinder(68.0, 120.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    )
    lv_port.label = "qd_48v_ground_power"
    lv_port.material = metals.aluminum()
    lv_port.color = spec.COLOR_LV_BLUE

    # Lower-Right (X = +150, Z = -150): Fiber/Ethernet Telemetry Umbilical Port (Data Yellow)
    data_port = (
        bd.Pos(150.0, plate_t + 160.0, -150.0)
        * bd.Rot(-90, 0, 0)
        * bd.Cylinder(62.0, 120.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    )
    data_port.label = "qd_telemetry_umbilical"
    data_port.material = metals.aluminum()
    data_port.color = spec.COLOR_DATA_YELLOW

    # Top Thermal/Blast Deflector Hood overhanging Y = 70..460 above Z = +390
    hood_back = bd.Pos(0.0, plate_t, 380.0) * bd.Box(
        wx - 60.0, 360.0, 48.0, align=(bd.Align.CENTER, bd.Align.MIN, bd.Align.MIN)
    )
    hood_left = bd.Pos(-(wx / 2.0 - 54.0), plate_t, 120.0) * bd.Box(
        48.0, 310.0, 260.0, align=(bd.Align.CENTER, bd.Align.MIN, bd.Align.MIN)
    )
    hood_right = bd.Pos(wx / 2.0 - 54.0, plate_t, 120.0) * bd.Box(
        48.0, 310.0, 260.0, align=(bd.Align.CENTER, bd.Align.MIN, bd.Align.MIN)
    )
    hood = hood_back + hood_left + hood_right
    hood.label = "qd_blast_hood"
    hood.material = metals.stainless()
    hood.color = spec.COLOR_HULL_STEEL

    return bd.Compound(
        children=[flange, carrier, *guides, hv_shroud, *hv_pins, lv_port, data_port, hood],
        label="quick_disconnect_panel",
    )


@model
def interstage_umbilical():
    """Hot-stage breakaway electrical umbilical coupler (Booster-to-Ship power & data bridge).

    Rests at Z = 0, extends up to Z = 440 mm (cleanly meets Ship aft mating face at Z = 440 mm).
    """
    base = bd.extrude(bd.RectangleRounded(620.0, 320.0, 24.0), 48.0)
    base.label = "interstage_umbilical_flange"
    base.material = metals.titanium()
    base.color = spec.COLOR_TITANIUM

    # Spring-retracted central housing (Z = 48..320)
    body = bd.Pos(0.0, 0.0, 48.0) * bd.extrude(bd.RectangleRounded(520.0, 240.0, 20.0), 272.0)
    body.label = "interstage_breakaway_housing"
    body.material = metals.aluminum()
    body.color = spec.COLOR_HV_HOUSING

    # Twin 800V DC zero-insertion-force breakaway turrets (Z = 320..440)
    hv_plugs = []
    for idx, sx in enumerate((-150.0, 150.0)):
        turret = bd.Pos(sx, 0.0, 320.0) * bd.Cylinder(
            52.0, 120.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
        )
        turret.label = f"interstage_hv_plug_{idx + 1}"
        turret.material = plastics.peek()
        turret.color = spec.COLOR_HV_ORANGE
        hv_plugs.append(turret)

    # Center 48V + Telemetry breakaway bridge connector (Z = 320..440)
    data_plug = bd.Pos(0.0, 0.0, 320.0) * bd.Cylinder(
        44.0, 120.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    data_plug.label = "interstage_data_lv_plug"
    data_plug.material = metals.aluminum()
    data_plug.color = spec.COLOR_LV_BLUE

    return bd.Compound(
        children=[base, body, *hv_plugs, data_plug],
        label="interstage_umbilical",
    )


if __name__ == "__main__":
    quick_disconnect_panel()
    interstage_umbilical()
