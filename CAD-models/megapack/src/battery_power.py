"""Modular LFP battery racks, SiC bidirectional inverters, AC switchgear, and fire suppression.

Built in local bay coordinates centered at X = 0 (spans strictly inside X in [-585, +585],
Y in [-745, +745], Z in [260, 2645]) so each bay drops cleanly into Bays 1-3 and 5-7 with
zero interference against bulkheads, floor, roof, or closed/open doors.

- battery_inverter_bay(): Used in Bays 1, 2, 3, 5, 6 (4 stacked 2.8L-cell LFP battery modules +
  top finned SiC bidirectional inverter power stage aligned behind the upper door storm louver +
  HV orange DC busbar trunk + liquid-coolant riser manifolds + safety-red fire suppression canister)
- customer_switchgear_bay(): Used in Bay 7 (2 lower LFP battery modules + mid-height AC Main
  Breaker / 3-phase copper collector busbars / Tesla Field Communicator interface panel +
  top master SiC inverter + fire suppression)
"""

import build123d as bd
from bd_materials import metals
from cad import model
from cad.build123d import materials

import spec


def _box_range(x0: float, x1: float, y0: float, y1: float, z0: float, z1: float) -> bd.Solid:
    return bd.Pos((x0 + x1) / 2.0, (y0 + y1) / 2.0, (z0 + z1) / 2.0) * bd.Box(
        x1 - x0, y1 - y0, z1 - z0
    )


def _build_lfp_module(z_bottom: float, tier_idx: int) -> bd.Compound:
    """One slide-in high-density LFP battery module (1020 W x 1340 D x 405 H mm)."""
    x0, x1 = -510.0, 510.0
    y_front = -665.0
    y_back = 675.0
    h = 405.0

    # Extruded aluminum liquid-cooled module chassis
    body = _box_range(x0, x1, y_front, y_back, z_bottom, z_bottom + h)
    body = body.chamfer(4.0, None, body.edges().filter_by(lambda e: abs(e.center().X) > 505.0))
    body.label = f"lfp_module_chassis_{tier_idx}"
    body.material = materials.anodized(spec.COLOR_ALUMINUM)

    # Dark anodized service faceplate (Y in [-690, -665])
    face = _box_range(x0 + 10.0, x1 - 10.0, y_front - 25.0, y_front, z_bottom + 12.0, z_bottom + h - 12.0)
    face.label = f"lfp_module_faceplate_{tier_idx}"
    face.material = materials.powder_coat(spec.COLOR_MODULE_FACE, finish="satin")

    # Twin brushed stainless pull-out D-handles on left & right of faceplate
    handles = []
    for hx in (-430.0, 430.0):
        hbar = _box_range(hx - 12.0, hx + 12.0, y_front - 58.0, y_front - 44.0, z_bottom + 115.0, z_bottom + 290.0)
        h_top = _box_range(hx - 12.0, hx + 12.0, y_front - 44.0, y_front - 25.0, z_bottom + 266.0, z_bottom + 290.0)
        h_bot = _box_range(hx - 12.0, hx + 12.0, y_front - 44.0, y_front - 25.0, z_bottom + 115.0, z_bottom + 139.0)
        handles.append((hbar + h_top + h_bot).solid())
    handle_grp = bd.Compound(children=handles, label=f"lfp_handles_{tier_idx}")
    for hc in handle_grp.children:
        hc.material = materials.brushed()

    # HV Safety Orange quick-disconnect DC power plug & interlock shroud (left-center)
    hv_plug = _box_range(-340.0, -170.0, y_front - 56.0, y_front - 25.0, z_bottom + 145.0, z_bottom + 255.0)
    hv_plug.label = f"lfp_hv_connector_{tier_idx}"
    hv_plug.material = materials.connector_housing(spec.COLOR_HV_ORANGE)

    # BMS telemetry status bar & green operational LED lens (center)
    bms_bezel = _box_range(-90.0, 150.0, y_front - 35.0, y_front - 25.0, z_bottom + 175.0, z_bottom + 240.0)
    bms_bezel.label = f"lfp_bms_module_{tier_idx}"
    bms_bezel.material = materials.anodized_black()

    led = _box_range(-65.0, -25.0, y_front - 40.0, y_front - 35.0, z_bottom + 196.0, z_bottom + 220.0)
    led.label = f"lfp_status_led_{tier_idx}"
    led.material = materials.led_lens("green")

    # Quick-disconnect liquid-coolant ports (right-center: supply blue + return metallic)
    c_sup = bd.Pos(245.0, y_front - 42.0, z_bottom + 180.0) * bd.Rot(90, 0, 0) * bd.Cylinder(20.0, 34.0)
    c_sup.label = f"lfp_coolant_supply_{tier_idx}"
    c_sup.material = materials.powder_coat(spec.COLOR_COOLANT_BLUE, finish="satin")

    c_ret = bd.Pos(325.0, y_front - 42.0, z_bottom + 180.0) * bd.Rot(90, 0, 0) * bd.Cylinder(20.0, 34.0)
    c_ret.label = f"lfp_coolant_return_{tier_idx}"
    c_ret.material = materials.brushed()

    return bd.Compound(
        children=[body, face, handle_grp, hv_plug, bms_bezel, led, c_sup, c_ret],
        label=f"lfp_battery_module_{tier_idx}",
    )


def _build_sic_inverter_drawer(z_bottom: float = 2175.0) -> bd.Compound:
    """Top-mounted SiC bidirectional inverter power stage with forward-facing finned heatsink.

    Positioned at Z in [2175, 2545] right behind the recessed upper door storm louver pocket!
    """
    h = 370.0
    # Main brushed aluminum power-electronics chassis (Y in [-540, +620])
    chassis = _box_range(-515.0, 515.0, -540.0, 620.0, z_bottom, z_bottom + h)
    chassis.label = "sic_inverter_chassis"
    chassis.material = metals.aluminum()

    # Black anodized extruded heatsink baseplate + 17 vertical cooling fins facing -Y (Y in [-705, -540])
    base = _box_range(-495.0, 495.0, -575.0, -540.0, z_bottom + 16.0, z_bottom + h - 16.0)
    heatsink = base
    n_fins = 17
    for i in range(n_fins):
        fx = -465.0 + i * (930.0 / (n_fins - 1))
        fin = _box_range(fx - 7.0, fx + 7.0, -700.0, -575.0, z_bottom + 24.0, z_bottom + h - 24.0)
        heatsink = heatsink + fin
    heatsink = heatsink.solid()
    heatsink.label = "sic_inverter_heatsink"
    heatsink.material = materials.anodized_black()

    # Three-phase bare copper AC output busbars along the top-right front face
    ac_bars = []
    for idx, bx in enumerate((260.0, 340.0, 420.0), start=1):
        bar = _box_range(bx - 16.0, bx + 16.0, -560.0, 640.0, z_bottom + h, z_bottom + h + 16.0)
        bar.label = f"sic_ac_busbar_{idx}"
        bar.material = materials.bare_copper()
        ac_bars.append(bar)

    return bd.Compound(children=[chassis, heatsink, *ac_bars], label="sic_inverter_drawer")


def _build_bay_rack_and_utilities(tier_zs: tuple[float, ...]) -> bd.Compound:
    """Side structural rack guide rails, HV orange DC bus trunk, coolant risers, and fire canister."""
    z0 = spec.BAY_Z_MIN   # 260.0
    parts = []

    # Left and right slotted steel rack uprights & shelf L-ledges (supporting module bottoms cleanly)
    for side, x_in, x_out, ledge_in in (("left", -530.0, -580.0, -475.0), ("right", 530.0, 580.0, 475.0)):
        xl, xr = min(x_in, x_out), max(x_in, x_out)
        l_xl, l_xr = min(ledge_in, x_out), max(ledge_in, x_out)
        post_f = _box_range(xl, xr, -660.0, -610.0, z0, 2560.0)
        post_r = _box_range(xl, xr, 620.0, 670.0, z0, 2560.0)
        rack_side = post_f + post_r
        # Longitudinal support shelf L-rails directly beneath every module tier + inverter tier
        for tz in (*tier_zs, 2175.0):
            rail = _box_range(l_xl, l_xr, -660.0, 670.0, tz - 24.0, tz)
            rack_side = rack_side + rail
        rack_side = rack_side.solid()
        rack_side.label = f"rack_frame_{side}"
        rack_side.material = materials.zinc_plated(passivation="clear")
        parts.append(rack_side)

    # Vertical HV Safety Orange DC busbar trunk along front-left channel (clear of posts & modules)
    dc_trunk = _box_range(-576.0, -534.0, -726.0, -672.0, z0 + 30.0, 2500.0)
    dc_trunk.label = "hv_dc_bus_trunk"
    dc_trunk.material = materials.connector_housing(spec.COLOR_HV_ORANGE)
    parts.append(dc_trunk)

    # Dual vertical liquid-coolant riser manifolds along front-right channel (clear of posts & modules)
    sup_riser = bd.Pos(555.0, -718.0, 1410.0) * bd.Cylinder(15.0, 2260.0)
    sup_riser.label = "coolant_supply_riser"
    sup_riser.material = materials.powder_coat(spec.COLOR_COOLANT_BLUE, finish="satin")
    parts.append(sup_riser)

    ret_riser = bd.Pos(555.0, -680.0, 1410.0) * bd.Cylinder(15.0, 2260.0)
    ret_riser.label = "coolant_return_riser"
    ret_riser.material = materials.brushed()
    parts.append(ret_riser)

    # Overhead safety-red fire suppression aerosol cylinder + dark saddle brackets mounted on SiC chassis
    fire_cyl = bd.Pos(-140.0, -420.0, 2600.0) * bd.Rot(0, 90, 0) * bd.Cylinder(34.0, 620.0)
    fire_cyl.label = "fire_suppression_canister"
    fire_cyl.material = materials.powder_coat(spec.COLOR_SAFETY_RED, finish="gloss")
    parts.append(fire_cyl)

    saddle_cut = bd.Pos(-140.0, -420.0, 2600.0) * bd.Rot(0, 90, 0) * bd.Cylinder(34.5, 640.0)
    saddles = []
    for idx, sx in enumerate((-320.0, 40.0), start=1):
        blk = _box_range(sx - 18.0, sx + 18.0, -458.0, -382.0, 2545.0, 2595.0)
        sd = (blk - saddle_cut).solid()
        sd.label = f"fire_canister_saddle_{idx}"
        sd.material = materials.powder_coat(spec.COLOR_CHARCOAL, finish="matte")
        saddles.append(sd)
    parts.extend(saddles)

    return bd.Compound(children=parts, label="bay_rack_utilities")


def _build_ac_switchgear_module() -> bd.Compound:
    """Mid-bay AC Main Breaker, 3-phase copper busbars & Tesla Customer Interface (Z in [1230, 2130])."""
    parts = []

    # Main insulated steel switchgear enclosure cabinet (X in [-505, +505], Y in [-640, +640], Z in [1235, 2120])
    cabinet = _box_range(-505.0, 505.0, -640.0, 640.0, 1235.0, 2120.0)
    cabinet.label = "ac_switchgear_cabinet"
    cabinet.material = materials.powder_coat("#D4DBE3", finish="satin")
    parts.append(cabinet)

    # Molded-case 480V AC Main Breaker front unit (left half, X in [-450, -60], Z in [1340, 1980])
    breaker_body = _box_range(-445.0, -65.0, -700.0, -640.0, 1345.0, 1980.0)
    breaker_body.label = "ac_main_breaker"
    breaker_body.material = materials.powder_coat(spec.COLOR_CHARCOAL, finish="matte")
    parts.append(breaker_body)

    # Heavy red rotary/toggle breaker operating handle (protruding front at Y in [-738, -700])
    brk_handle = _box_range(-295.0, -215.0, -736.0, -700.0, 1615.0, 1745.0)
    brk_handle.label = "breaker_operating_handle"
    brk_handle.material = materials.powder_coat(spec.COLOR_SAFETY_RED, finish="gloss")
    parts.append(brk_handle)

    # Three vertical bare-copper 3-phase AC collector busbars visible on right-mid switchgear face
    for idx, bx in enumerate((250.0, 330.0, 410.0), start=1):
        bar = _box_range(bx - 18.0, bx + 18.0, -675.0, -640.0, 1320.0, 2040.0)
        bar.label = f"switchgear_copper_bus_{idx}"
        bar.material = materials.bare_copper()
        parts.append(bar)

    # Insulated ceramic/polymer busbar standoff bridges across the 3 copper phases
    for idx, bz in enumerate((1460.0, 1900.0), start=1):
        ins = _box_range(215.0, 445.0, -692.0, -675.0, bz - 16.0, bz + 16.0)
        ins.label = f"busbar_insulator_{idx}"
        ins.material = materials.connector_housing(spec.COLOR_HV_ORANGE)
        parts.append(ins)

    # Tesla Site Controller / Field Communicator Touch-Safe Interface Panel (center X in [-30, +185])
    ctrl_panel = _box_range(-25.0, 185.0, -685.0, -640.0, 1520.0, 1960.0)
    ctrl_panel.label = "site_controller_module"
    ctrl_panel.material = materials.anodized_black()
    parts.append(ctrl_panel)

    # Diagnostic OLED screen bezel & status LED bar
    screen = _box_range(-5.0, 165.0, -692.0, -685.0, 1680.0, 1910.0)
    screen.label = "diagnostic_display"
    screen.material = materials.powder_coat("#141920", finish="gloss")
    parts.append(screen)

    led_ok = _box_range(10.0, 50.0, -693.0, -685.0, 1580.0, 1606.0)
    led_ok.label = "controller_status_led"
    led_ok.material = materials.led_lens("green")
    parts.append(led_ok)

    # Yellow/dark high-voltage arc-flash warning placard below controller
    placard = _box_range(-20.0, 180.0, -662.0, -640.0, 1345.0, 1465.0)
    placard.label = "hv_warning_placard"
    placard.material = materials.powder_coat("#E0B020", finish="satin")
    parts.append(placard)

    return bd.Compound(children=parts, label="ac_switchgear_assembly")


@model
def battery_inverter_bay():
    """Standard Megapack 3 bay: 4 stacked LFP battery modules + top SiC bidirectional inverter."""
    tier_zs = (290.0, 755.0, 1220.0, 1685.0)
    children = [
        _build_bay_rack_and_utilities(tier_zs),
        *[_build_lfp_module(tz, i + 1) for i, tz in enumerate(tier_zs)],
        _build_sic_inverter_drawer(2175.0),
    ]
    return bd.Compound(children=children, label="battery_inverter_bay")


@model
def customer_switchgear_bay():
    """Megapack 3 Bay 7: 2 LFP modules + AC Main Breaker & Customer Interface + top SiC inverter."""
    tier_zs = (290.0, 755.0, 1235.0)
    children = [
        _build_bay_rack_and_utilities(tier_zs),
        _build_lfp_module(290.0, 1),
        _build_lfp_module(755.0, 2),
        _build_ac_switchgear_module(),
        _build_sic_inverter_drawer(2175.0),
    ]
    return bd.Compound(children=children, label="customer_switchgear_bay")


if __name__ == "__main__":
    battery_inverter_bay()
    customer_switchgear_bay()
