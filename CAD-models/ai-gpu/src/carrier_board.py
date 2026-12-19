"""Reference carrier board PCB, +X I/O port bank, debug USB-C, VRMs, and underside bay."""

import build123d as bd
from bd_materials import metals, plastics
from cad import model
from cad.build123d import materials

import specs as S


def _box_bounds(x0, x1, y0, y1, z0, z1):
    """Create an axis-aligned box from explicit min/max bounds."""
    return bd.Pos((x0 + x1) / 2.0, (y0 + y1) / 2.0, (z0 + z1) / 2.0) * bd.Box(
        x1 - x0, y1 - y0, z1 - z0
    )


def _build_carrier_pcb():
    """2.0 mm matte-black multi-layer FR4 carrier PCB with mounting bores and fasteners."""
    cx = (S.PCB_X_MIN + S.PCB_X_MAX) / 2.0
    lx = S.PCB_X_MAX - S.PCB_X_MIN
    ly = S.PCB_Y_MAX - S.PCB_Y_MIN
    with bd.BuildSketch(bd.Plane.XY.offset(S.Z_PCB_BOT)) as sk:
        with bd.Locations((cx, 0.0)):
            bd.RectangleRounded(lx, ly, 2.0)
        for sx, sy in S.PCB_STANDOFFS:
            with bd.Locations((sx, sy)):
                bd.Circle(1.3, mode=bd.Mode.SUBTRACT)
    pcb = bd.extrude(sk.sketch.face(), S.Z_PCB_THICK)
    pcb.label = "carrier_pcb"
    pcb.material = materials.soldermask_matte_black()

    screws = []
    for idx, (sx, sy) in enumerate(S.PCB_STANDOFFS, 1):
        head = bd.Pos(sx, sy, S.Z_PCB_TOP) * bd.Cylinder(
            2.1, 1.1, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
        )
        head = head.chamfer(0.25, None, [head.edges().sort_by(bd.Axis.Z)[-1]])
        head.label = f"pcb_screw_{idx}"
        head.material = metals.stainless()
        screws.append(head)

    return bd.Compound(children=[pcb, *screws], label="carrier_pcb_group")


def _build_io_ports():
    """Complete +X main I/O connector bank matching Thor-class layout."""
    ports = []

    # 1. DC Power Supply (2x2 Micro-Fit 4-pin jack) at Y = -45.7
    py = S.IO_PORTS["dc_power"][0]
    dc_body = _box_bounds(109.0, 120.2, py - 4.6, py + 4.6, 16.0, 25.4)
    dc_cuts = []
    dc_pins = []
    for dy in (-2.0, 2.0):
        for dz in (18.8, 22.8):
            dc_cuts.append(_box_bounds(114.0, 121.0, py + dy - 1.35, py + dy + 1.35, dz - 1.35, dz + 1.35))
            pin = _box_bounds(114.2, 118.8, py + dy - 0.35, py + dy + 0.35, dz - 0.35, dz + 0.35)
            pin.material = materials.enig()
            dc_pins.append(pin)
    dc_body = dc_body - dc_cuts
    dc_body.label = "dc_power_housing"
    dc_body.material = materials.connector_housing("black")
    dc_pin_grp = bd.Compound(children=dc_pins, label="dc_power_pins")
    ports.append(bd.Compound(children=[dc_body, dc_pin_grp], label="port_dc_power"))

    # 2. QSFP28 Cage (4x25GbE) at Y = -28.3
    py = S.IO_PORTS["qsfp28"][0]
    qsfp_shell = _box_bounds(74.0, 120.4, py - 9.2, py + 9.2, 16.0, 27.6)
    qsfp_cav = _box_bounds(82.0, 121.2, py - 8.2, py + 8.2, 17.0, 26.6)
    # Top ventilation perforations along the long EMI cage
    qsfp_vents = [
        _box_bounds(78.0 + i * 5.2, 81.2 + i * 5.2, py - 6.8, py + 6.8, 26.4, 28.0)
        for i in range(6)
    ]
    qsfp_shell = qsfp_shell - [qsfp_cav, *qsfp_vents]
    qsfp_shell.label = "qsfp28_cage"
    qsfp_shell.material = metals.stainless()
    qsfp_shell.color = "#B8BEC6"
    # Internal PCB guide tongue & gold contact edge inside QSFP28 bay
    qsfp_tongue = _box_bounds(82.0, 96.0, py - 6.8, py + 6.8, 21.0, 22.6)
    qsfp_tongue.label = "qsfp28_connector_tongue"
    qsfp_tongue.material = materials.connector_housing("black")
    ports.append(bd.Compound(children=[qsfp_shell, qsfp_tongue], label="port_qsfp28"))

    # 3 & 4. Dual Vertical USB Type-C Receptacles (Power PD + Recovery/Flash)
    for key, label in (("usbc_pwr", "port_usbc_power"), ("usbc_flash", "port_usbc_recovery")):
        py = S.IO_PORTS[key][0]
        with bd.BuildSketch(bd.Plane.YZ.offset(110.2)) as sk_o:
            with bd.Locations((py, 21.7)):
                bd.RectangleRounded(3.8, 9.2, 1.4)
        with bd.BuildSketch(bd.Plane.YZ.offset(112.0)) as sk_i:
            with bd.Locations((py, 21.7)):
                bd.RectangleRounded(2.8, 8.2, 1.0)
        shell = bd.extrude(sk_o.sketch.face(), 10.0) - bd.extrude(sk_i.sketch.face(), 9.0)
        # Base foot down to PCB Z=16.0
        foot = _box_bounds(110.2, 118.2, py - 1.9, py + 1.9, 16.0, 17.5)
        shell = shell + foot
        shell.label = f"{label}_shell"
        shell.material = metals.stainless()
        shell.color = "#C4C9D0"

        tongue = _box_bounds(112.2, 118.8, py - 0.4, py + 0.4, 18.2, 25.2)
        tongue.label = f"{label}_tongue"
        tongue.material = materials.connector_housing("black")
        ports.append(bd.Compound(children=[shell, tongue], label=label))

    # 5. Stacked DisplayPort (bottom) + HDMI (top) Dual-Deck Tower at Y = +7.1
    py = S.IO_PORTS["display"][0]
    disp_body = _box_bounds(103.5, 118.4, py - 8.0, py + 8.0, 16.0, 33.6)
    # Protruding EMI collars reaching cleanly into the separate DP and HDMI bezel cutouts
    dp_collar = _box_bounds(118.4, 120.2, py - 7.9, py + 7.9, 17.2, 22.4)
    hdmi_collar = _box_bounds(118.4, 120.2, py - 7.4, py + 7.4, 27.0, 31.8)
    disp_shell = disp_body + dp_collar + hdmi_collar
    dp_cav = _box_bounds(110.0, 121.0, py - 7.2, py + 7.2, 17.9, 21.7)
    hdmi_cav = _box_bounds(110.0, 121.0, py - 6.7, py + 6.7, 27.7, 31.1)
    disp_shell = disp_shell - [dp_cav, hdmi_cav]
    disp_shell.label = "display_dual_shell"
    disp_shell.material = metals.stainless()
    disp_shell.color = "#BEC4CC"

    dp_tongue = _box_bounds(110.2, 118.8, py - 6.2, py + 6.2, 19.3, 20.3)
    dp_tongue.label = "dp_tongue"
    dp_tongue.material = materials.connector_housing("black")

    hdmi_tongue = _box_bounds(110.2, 118.8, py - 5.6, py + 5.6, 29.0, 29.9)
    hdmi_tongue.label = "hdmi_tongue"
    hdmi_tongue.material = materials.connector_housing("black")
    ports.append(bd.Compound(children=[disp_shell, dp_tongue, hdmi_tongue], label="port_hdmi_dp_stack"))

    # 6. 5GbE RJ45 Ethernet Jack at Y = +26.1
    py = S.IO_PORTS["rj45"][0]
    rj_shell = _box_bounds(98.5, 120.2, py - 7.6, py + 7.6, 16.0, 29.8)
    rj_cav_main = _box_bounds(106.0, 121.0, py - 6.0, py + 6.0, 17.4, 25.4)
    rj_cav_latch = _box_bounds(106.0, 121.0, py - 2.6, py + 2.6, 25.0, 27.8)
    rj_led_cuts = [
        _box_bounds(117.0, 121.0, py - 6.6, py - 4.4, 27.2, 28.8),
        _box_bounds(117.0, 121.0, py + 4.4, py + 6.6, 27.2, 28.8),
    ]
    rj_shell = rj_shell - [rj_cav_main, rj_cav_latch, *rj_led_cuts]
    rj_shell.label = "rj45_shield"
    rj_shell.material = metals.stainless()
    rj_shell.color = "#C2C8D0"

    rj_pins = []
    for i in range(8):
        pin_y = py - 3.5 + i * 1.0
        p = _box_bounds(106.5, 114.5, pin_y - 0.18, pin_y + 0.18, 17.8, 18.6)
        p.material = materials.enig()
        rj_pins.append(p)
    rj_led_amber = _box_bounds(117.2, 120.2, py - 6.4, py - 4.6, 27.4, 28.6)
    rj_led_amber.label = "rj45_led_amber"
    rj_led_amber.material = materials.led_lens("amber", diffused=True)
    rj_led_green = _box_bounds(117.2, 120.2, py + 4.6, py + 6.4, 27.4, 28.6)
    rj_led_green.label = "rj45_led_green"
    rj_led_green.material = materials.led_lens("green", diffused=True)
    ports.append(
        bd.Compound(
            children=[rj_shell, bd.Compound(children=rj_pins, label="rj45_pins"), rj_led_amber, rj_led_green],
            label="port_rj45_5gbe",
        )
    )

    # 7. Stacked Dual USB Type-A 3.2 Gen 2 Cage at Y = +43.8
    py = S.IO_PORTS["usba_dual"][0]
    ua_shell = _box_bounds(103.0, 120.2, py - 7.1, py + 7.1, 16.0, 32.0)
    ua_cav_bot = _box_bounds(108.0, 121.0, py - 6.2, py + 6.2, 17.4, 22.8)
    ua_cav_top = _box_bounds(108.0, 121.0, py - 6.2, py + 6.2, 25.4, 30.8)
    ua_shell = ua_shell - [ua_cav_bot, ua_cav_top]
    ua_shell.label = "usba_dual_cage"
    ua_shell.material = metals.stainless()
    ua_shell.color = "#C4C9D0"

    tongues = []
    for idx, tz in enumerate((21.4, 29.4), 1):
        t = _box_bounds(108.2, 119.0, py - 5.6, py + 5.6, tz - 0.9, tz + 0.9)
        t.label = f"usba_tongue_{idx}"
        t.material = materials.connector_housing("#1565C0")
        tongues.append(t)
    ports.append(bd.Compound(children=[ua_shell, *tongues], label="port_usba_dual"))

    return bd.Compound(children=ports, label="io_port_bank")


def _build_top_electronics():
    """699-pin B2B connector, SoM standoffs, internal Debug USB-C, VRM bank, and front switches."""
    parts = []

    # 1. 699-pin High-Density B2B Mezzanine Connector under SoM (Z = 16.0..19.5)
    b2b = _box_bounds(S.SOM_X_CENTER - 29.0, S.SOM_X_CENTER + 29.0, -9.0, 9.0, S.Z_PCB_TOP, S.Z_B2B_TOP)
    b2b_slot_l = _box_bounds(S.SOM_X_CENTER - 27.0, S.SOM_X_CENTER + 27.0, -6.5, -1.5, S.Z_PCB_TOP + 1.0, S.Z_B2B_TOP + 0.5)
    b2b_slot_r = _box_bounds(S.SOM_X_CENTER - 27.0, S.SOM_X_CENTER + 27.0, 1.5, 6.5, S.Z_PCB_TOP + 1.0, S.Z_B2B_TOP + 0.5)
    b2b = b2b - [b2b_slot_l, b2b_slot_r]
    b2b.label = "b2b_699pin_connector"
    b2b.material = materials.connector_housing("black")
    parts.append(b2b)

    # 4x SoM brass mounting standoffs (Z = 16.0..19.5)
    som_posts = []
    for idx, (sx, sy) in enumerate(
        [
            (S.SOM_X_MIN + 4.5, -S.SOM_WIDTH / 2.0 + 4.5),
            (S.SOM_X_MIN + 4.5,  S.SOM_WIDTH / 2.0 - 4.5),
            (S.SOM_X_MAX - 4.5, -S.SOM_WIDTH / 2.0 + 4.5),
            (S.SOM_X_MAX - 4.5,  S.SOM_WIDTH / 2.0 - 4.5),
        ],
        1,
    ):
        post = bd.Pos(sx, sy, S.Z_PCB_TOP) * (
            bd.Cylinder(2.6, S.Z_SOM_BOT - S.Z_PCB_TOP, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
            - bd.Cylinder(1.1, S.Z_SOM_BOT - S.Z_PCB_TOP + 1.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
        )
        post.label = f"som_standoff_{idx}"
        post.material = metals.brass()
        som_posts.append(post)
    parts.append(bd.Compound(children=som_posts, label="som_standoffs"))

    # 2. Internal Debug USB-C Port (vertical/upward-facing in the open Debug Cap bay!)
    dbg_x, dbg_y = 82.0, 36.0
    with bd.BuildSketch(bd.Plane.XY.offset(S.Z_PCB_TOP)) as sk_do:
        with bd.Locations((dbg_x, dbg_y)):
            bd.RectangleRounded(3.8, 9.2, 1.4)
    with bd.BuildSketch(bd.Plane.XY.offset(S.Z_PCB_TOP + 2.0)) as sk_di:
        with bd.Locations((dbg_x, dbg_y)):
            bd.RectangleRounded(2.8, 8.2, 1.0)
    dbg_shell = bd.extrude(sk_do.sketch.face(), 9.5) - bd.extrude(sk_di.sketch.face(), 8.5)
    dbg_shell.label = "debug_usbc_shell"
    dbg_shell.material = metals.stainless()
    dbg_shell.color = "#C8CDD4"
    dbg_tongue = _box_bounds(dbg_x - 0.4, dbg_x + 0.4, dbg_y - 3.4, dbg_y + 3.4, S.Z_PCB_TOP + 2.0, S.Z_PCB_TOP + 8.6)
    dbg_tongue.label = "debug_usbc_tongue"
    dbg_tongue.material = materials.connector_housing("black")
    parts.append(bd.Compound(children=[dbg_shell, dbg_tongue], label="debug_usbc_port"))

    # 3. 12V PWM Fan Header (4-pin JST-style shrouded connector in Debug bay)
    fan_hdr = _box_bounds(74.0, 81.0, 15.5, 26.5, S.Z_PCB_TOP, S.Z_PCB_TOP + 7.2)
    fan_hdr = fan_hdr - _box_bounds(75.0, 80.0, 16.5, 25.5, S.Z_PCB_TOP + 1.5, S.Z_PCB_TOP + 8.0)
    fan_hdr.label = "fan_pwm_header"
    fan_hdr.material = materials.connector_housing("white")
    parts.append(fan_hdr)

    # 4. Carrier Board VRM Inductors, Polymer Capacitors & PD Controller IC (visible in Debug bay)
    vrms = []
    for i in range(4):
        iy = -13.0 + i * 7.4
        ind = _box_bounds(73.0, 80.0, iy - 3.1, iy + 3.1, S.Z_PCB_TOP, S.Z_PCB_TOP + 4.2)
        ind.label = f"carrier_inductor_{i + 1}"
        ind.material = materials.mold_compound()
        ind.color = "#353940"
        vrms.append(ind)

        cap = bd.Pos(86.5, iy, S.Z_PCB_TOP) * bd.Cylinder(
            3.0, 6.2, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
        )
        cap.label = f"carrier_cap_{i + 1}"
        cap.material = metals.aluminum()
        cap.color = "#CFD5DC"
        vrms.append(cap)

    pd_ic = _box_bounds(88.5, 97.0, 20.0, 28.5, S.Z_PCB_TOP, S.Z_PCB_TOP + 1.4)
    pd_ic.label = "usb_pd_controller_ic"
    pd_ic.material = materials.mold_compound()
    vrms.append(pd_ic)
    parts.append(bd.Compound(children=vrms, label="carrier_vrm_components"))

    # 5. Front (-X) Tactile Switch Cluster & Status LED SMD aligned behind front bezel buttons
    sw_parts = []
    for name, by in S.CTRL_BUTTON_Y.items():
        sw = _box_bounds(-115.8, -112.4, by - 2.6, by + 2.6, S.Z_PCB_TOP, 23.4)
        sw.label = f"tact_switch_{name}"
        sw.material = materials.connector_housing("black")
        sw_parts.append(sw)
    smd_led = _box_bounds(-115.6, -113.2, S.CTRL_LED_Y - 1.2, S.CTRL_LED_Y + 1.2, S.Z_PCB_TOP, 21.8)
    smd_led.label = "status_led_smd"
    smd_led.material = materials.ceramic("white")
    sw_parts.append(smd_led)
    parts.append(bd.Compound(children=sw_parts, label="front_switch_cluster"))

    return bd.Compound(children=parts, label="carrier_top_components")


def _build_underside_bay_components():
    """Exposed underside bay: 1 TB M.2 NVMe SSD + finned heatsink, Wi-Fi 6E card, CAN/Audio/JTAG/RTC."""
    parts = []

    # 1. M.2 Key-M 2280 1 TB NVMe SSD + Black Finned Heatsink (Y in [-36, -14], X in [23, 108])
    m2_sock = _box_bounds(22.5, 28.5, -36.5, -13.5, 10.2, S.Z_PCB_BOT) - _box_bounds(
        26.5, 29.0, -36.2, -13.8, 10.7, 11.9
    )
    m2_sock.label = "m2_keym_socket"
    m2_sock.material = materials.connector_housing("black")

    ssd_pcb = _box_bounds(27.0, 107.0, -36.0, -14.0, 10.8, 11.8)
    ssd_pcb.label = "nvme_ssd_pcb"
    ssd_pcb.material = materials.soldermask("blue", finish="matte")

    # Black extruded finned SSD heatsink on underside (Z = 6.8..10.8, 7 longitudinal fins)
    ssd_hs = _box_bounds(33.0, 102.0, -35.2, -14.8, 9.2, 10.8)
    fin_ribs = []
    for i in range(7):
        fy = -34.2 + i * 3.06
        fin_ribs.append(_box_bounds(33.0, 102.0, fy - 0.65, fy + 0.65, 6.8, 9.2))
    ssd_hs = ssd_hs + fin_ribs
    ssd_hs.label = "nvme_ssd_heatsink"
    ssd_hs.material = materials.anodized_black()

    ssd_post = bd.Pos(107.0, -25.0, 11.8) * bd.Cylinder(
        2.0, S.Z_PCB_BOT - 11.8, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    ssd_post.label = "nvme_retention_post"
    ssd_post.material = metals.brass()
    parts.append(bd.Compound(children=[m2_sock, ssd_pcb, ssd_hs, ssd_post], label="nvme_1tb_ssd"))

    # 2. M.2 Key-E 2230 Wi-Fi 6E / BT 5.3 Card (X in [24, 59], Y in [-6, +16])
    wf_sock = _box_bounds(24.0, 29.5, -6.5, 16.5, 10.5, S.Z_PCB_BOT) - _box_bounds(
        27.5, 30.0, -6.2, 16.2, 11.1, 12.1
    )
    wf_sock.label = "m2_keye_socket"
    wf_sock.material = materials.connector_housing("black")

    wf_pcb = _box_bounds(28.5, 58.5, -6.0, 16.0, 11.2, 12.0)
    wf_pcb.label = "wifi6e_pcb"
    wf_pcb.material = materials.soldermask_green()

    wf_can = _box_bounds(34.0, 54.0, -3.5, 13.5, 9.2, 11.2)
    wf_can.label = "wifi6e_rf_shield"
    wf_can.material = metals.stainless()
    wf_can.color = "#C8CDD3"

    ufl_1 = bd.Pos(56.5, 1.0, 9.8) * bd.Cylinder(1.2, 1.4, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    ufl_2 = bd.Pos(56.5, 9.0, 9.8) * bd.Cylinder(1.2, 1.4, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    ufl_1.label, ufl_2.label = "wifi_ufl_main", "wifi_ufl_aux"
    ufl_1.material = materials.enig()
    ufl_2.material = materials.enig()
    parts.append(bd.Compound(children=[wf_sock, wf_pcb, wf_can, ufl_1, ufl_2], label="wifi6e_module"))

    # 3. Industrial Shrouded Pin Headers (2x 13-pin CAN, 12-pin Automation, 10-pin Audio, 10-pin JTAG, 2-pin RTC)
    def _make_shrouded_header(label, x0, x1, y0, y1, z_bot, cols, rows, color="black"):
        box = _box_bounds(x0, x1, y0, y1, z_bot, S.Z_PCB_BOT)
        cav = _box_bounds(x0 + 1.0, x1 - 1.0, y0 + 1.0, y1 - 1.0, z_bot - 0.2, S.Z_PCB_BOT - 1.2)
        shroud = box - cav
        shroud.label = f"{label}_shroud"
        shroud.material = materials.connector_housing(color)
        pins = []
        pitch_x = (x1 - x0 - 4.0) / max(cols - 1, 1)
        pitch_y = (y1 - y0 - 4.0) / max(rows - 1, 1) if rows > 1 else 0.0
        for cx_i in range(cols):
            px = x0 + 2.0 + cx_i * pitch_x
            for ry_i in range(rows):
                py = (y0 + y1) / 2.0 if rows == 1 else (y0 + 2.0 + ry_i * pitch_y)
                p = _box_bounds(px - 0.3, px + 0.3, py - 0.3, py + 0.3, z_bot + 0.6, S.Z_PCB_BOT - 1.2)
                p.material = materials.enig()
                pins.append(p)
        return bd.Compound(children=[shroud, bd.Compound(children=pins, label=f"{label}_pins")], label=label)

    parts.append(_make_shrouded_header("can_header_1", 70.0, 105.0, 0.5, 6.5, 7.6, 13, 1))
    parts.append(_make_shrouded_header("can_header_2", 70.0, 105.0, 10.5, 16.5, 7.6, 13, 1))
    parts.append(_make_shrouded_header("automation_12pin_header", 70.0, 88.0, 24.0, 31.5, 8.2, 6, 2))
    parts.append(_make_shrouded_header("audio_10pin_header", 28.0, 44.0, 24.5, 32.0, 8.2, 5, 2))
    parts.append(_make_shrouded_header("jtag_10pin_header", 49.0, 65.0, 24.5, 32.0, 8.2, 5, 2))
    parts.append(_make_shrouded_header("rtc_2pin_header", 93.0, 101.0, 25.0, 30.5, 9.0, 2, 1, color="white"))

    return bd.Compound(children=parts, label="underside_bay_components")


@model
def carrier_board():
    """Complete reference carrier board assembly."""
    return bd.Compound(
        children=[
            _build_carrier_pcb(),
            _build_io_ports(),
            _build_top_electronics(),
            _build_underside_bay_components(),
        ],
        label="carrier_board",
    )


if __name__ == "__main__":
    carrier_board()
