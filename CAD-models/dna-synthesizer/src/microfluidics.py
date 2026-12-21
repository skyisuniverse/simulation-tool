"""Station 2: Programmable Microfluidic Logic Chip, 8-Ch Pneumatic Microvalve Bank, and Micro-Thermal Cycler."""

import build123d as bd
from bd_materials import glass, metals, plastics
from cad import model
from cad.build123d import materials

import specs as S


def _make_microfluidic_logic_stage():
    """Backlit stage holding the borosilicate/PDMS programmable microfluidic logic chip."""
    cx, cy = S.MICROFLUIDIC_CX, S.MICROFLUIDIC_CY   # -59.0, +44.0
    w = S.MICROFLUIDIC_X1 - S.MICROFLUIDIC_X0       # 110.0
    d = S.MICROFLUIDIC_Y1 - S.MICROFLUIDIC_Y0       # 56.0

    # Machined anodized pedestal stage (Z: 64 .. 82)
    pedestal_raw = bd.Pos(cx, cy, S.DECK_Z1) * bd.Box(
        w, d, 18.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    backlight_recess = bd.Pos(cx, cy, S.DECK_Z1 + 15.0) * bd.Box(
        92.0, 40.0, 4.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    pedestal = pedestal_raw - backlight_recess
    pedestal.material = materials.anodized("#252C36")
    pedestal.label = "microfluidic_stage_base"

    # Dark-field LED illumination plate recessed cleanly (Z: 79.2 .. 81.8)
    backlight = bd.Pos(cx, cy, S.DECK_Z1 + 15.2) * bd.Box(
        90.0, 38.0, 2.6, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    backlight.material = materials.led_lens("cyan", diffused=True)
    backlight.color = "#1C4F66"
    backlight.label = "stage_backlight_panel"

    # Crystal-clear Borosilicate/PDMS Programmable Microfluidic Logic Chip (Z: 83.0 .. 89.0)
    chip_w, chip_d, chip_h = 98.0, 46.0, 6.0
    chip_z0 = S.DECK_Z1 + 19.0   # 83.0
    chip_raw = bd.Pos(cx, cy, chip_z0) * bd.Box(
        chip_w, chip_d, chip_h, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )

    # Etch genuine recessed 3D serpentine mixer & 4x4 logic router channels on top of chip (Z: 87.2 .. 89.2)
    grooves = []
    # 4 horizontal bus lanes across center/right
    for row_dy in (-12.0, -4.0, 4.0, 12.0):
        grooves.append(
            bd.Pos(cx + 6.0, cy + row_dy, chip_z0 + chip_h - 1.6)
            * bd.Box(68.0, 2.2, 2.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
        )
    # 5 vertical serpentine/logic switching cross-channels
    for col_dx in (-32.0, -22.0, -12.0, 4.0, 20.0, 32.0):
        grooves.append(
            bd.Pos(cx + col_dx, cy, chip_z0 + chip_h - 1.6)
            * bd.Box(2.2, 28.0, 2.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
        )
    # 4 circular micro-reaction mixing chambers at intersections
    for mx, my in ((-12.0, -4.0), (-12.0, 4.0), (20.0, -4.0), (20.0, 4.0)):
        grooves.append(
            bd.Pos(cx + mx, cy + my, chip_z0 + chip_h - 1.8)
            * bd.Cylinder(3.2, 2.2, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
        )
    chip = chip_raw - grooves
    chip.material = glass.borosilicate()
    chip.material.pbr = chip.material.pbr.override(transmission=1.0, roughness=0.05, ior=1.47)
    chip.color = "#C6E2F5"
    chip.label = "microfluidic_logic_chip"

    # Glowing cyan-blue DNA fluid traces seated inside the etched grooves (0.25 mm clear of walls)
    fluid_bars = []
    for row_dy in (-12.0, -4.0, 4.0, 12.0):
        fluid_bars.append(
            bd.Pos(cx + 6.0, cy + row_dy, chip_z0 + chip_h - 1.35)
            * bd.Box(66.5, 1.5, 1.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
        )
    for col_dx in (-32.0, -22.0, -12.0, 4.0, 20.0, 32.0):
        fluid_bars.append(
            bd.Pos(cx + col_dx, cy, chip_z0 + chip_h - 1.35)
            * bd.Box(1.5, 26.5, 1.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
        )
    fluid_trace = fluid_bars[0]
    for bar in fluid_bars[1:]:
        fluid_trace = fluid_trace + bar
    fluid_trace.material = materials.led_lens("cyan")
    fluid_trace.color = "#00C8E8"
    fluid_trace.label = "microfluidic_dna_channels"

    # Perimeter PEEK/anodized quick-clamp bezel frame (Z: 89.4 .. 96.4)
    clamp_outer = bd.Pos(cx, cy, chip_z0 + chip_h + 0.4) * bd.Box(
        w - 2.0, d - 2.0, 7.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    clamp_window = bd.Pos(cx, cy, chip_z0 + chip_h) * bd.Box(
        82.0, 34.0, 9.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    clamp = clamp_outer - clamp_window
    clamp.material = materials.anodized("silver")
    clamp.label = "chip_clamping_bezel"

    parts = [pedestal, backlight, chip, fluid_trace, clamp]

    # 4 corner knurled stainless thumbscrews clamping bezel to pedestal
    for idx, (sx, sy) in enumerate(
        (
            (cx - 48.0, cy - 22.0),
            (cx + 48.0, cy - 22.0),
            (cx - 48.0, cy + 22.0),
            (cx + 48.0, cy + 22.0),
        ),
        start=1,
    ):
        knob = bd.Pos(sx, sy, chip_z0 + chip_h + 7.5) * bd.Cylinder(
            4.0, 7.5, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
        )
        knob.material = metals.stainless()
        knob.label = f"chip_clamp_thumbscrew_{idx}"
        parts.append(knob)

    # Left 4-port reagent inlet union nuts (matching Station 1 tubes at Y = 30, 39, 48, 57, Z = 108)
    for idx, py in enumerate((30.0, 39.0, 48.0, 57.0), start=1):
        in_nut = bd.Pos(S.MICROFLUIDIC_X0 + 5.0, py, chip_z0 + chip_h + 7.5) * bd.Cylinder(
            3.0, 10.5, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
        )
        in_nut.material = metals.brass()
        in_nut.label = f"chip_inlet_port_{idx}"
        parts.append(in_nut)

    # Right 2-port outlet union nuts feeding Micro-Thermal Cycler
    for idx, py in enumerate((36.0, 52.0), start=1):
        out_nut = bd.Pos(S.MICROFLUIDIC_X1 - 5.0, py, chip_z0 + chip_h + 7.5) * bd.Cylinder(
            3.0, 10.5, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
        )
        out_nut.material = metals.brass()
        out_nut.label = f"chip_outlet_port_{idx}"
        parts.append(out_nut)

    # Overhead Optical Bubble & Pressure Sensor Arch spanning Y across chip center
    pillar_f = bd.Pos(cx - 2.0, S.MICROFLUIDIC_Y0 + 3.5, chip_z0 + chip_h + 7.5) * bd.Box(
        12.0, 6.0, 21.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    pillar_b = bd.Pos(cx - 2.0, S.MICROFLUIDIC_Y1 - 3.5, chip_z0 + chip_h + 7.5) * bd.Box(
        12.0, 6.0, 21.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    bridge = bd.Pos(cx - 2.0, cy, chip_z0 + chip_h + 28.5) * bd.Box(
        14.0, d - 1.0, 7.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    sensor_arch = pillar_f + pillar_b + bridge
    sensor_arch.material = materials.anodized("#1F2630")
    sensor_arch.label = "optical_bubble_sensor_arch"

    sensor_lens = bd.Pos(cx - 2.0, cy, chip_z0 + chip_h + 23.0) * bd.Cylinder(
        4.5, 5.4, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    sensor_lens.material = metals.stainless()
    sensor_lens.label = "bubble_sensor_optic"

    parts.extend([sensor_arch, sensor_lens])
    return bd.Compound(children=parts, label="microfluidic_logic_stage")


def _make_pneumatic_valve_bank():
    """8-channel high-speed solenoid microvalve manifold + pressure regulator gauge."""
    w = S.VALVE_BANK_X1 - S.VALVE_BANK_X0           # 110.0
    d = S.VALVE_BANK_Y1 - S.VALVE_BANK_Y0           # 44.0
    cx = (S.VALVE_BANK_X0 + S.VALVE_BANK_X1) / 2.0  # -59.0
    cy = (S.VALVE_BANK_Y0 + S.VALVE_BANK_Y1) / 2.0  # 104.0

    # Satin anodized aluminum pneumatic distribution manifold rail (Z: 64 .. 84)
    rail = bd.Pos(cx, cy, S.DECK_Z1) * bd.Box(
        w, d, 20.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    rail.material = materials.anodized("silver")
    rail.label = "pneumatic_manifold_rail"
    parts = [rail]

    # 8 compact solenoid microvalves arrayed across X with brass front ports & PTFE control tubes
    valve_xs = [S.VALVE_BANK_X0 + 9.5 + i * 13.0 for i in range(8)]
    for idx, vx in enumerate(valve_xs, start=1):
        coil = bd.Pos(vx, cy + 2.0, S.DECK_Z1 + 20.2) * bd.Box(
            9.5, 26.0, 32.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
        )
        coil.material = materials.connector_housing("black")
        coil.label = f"solenoid_valve_{idx}"

        led_cap = bd.Pos(vx, cy + 2.0, S.DECK_Z1 + 52.3) * bd.Box(
            6.5, 8.0, 2.5, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
        )
        led_cap.material = materials.led_lens("green" if idx % 2 else "cyan")
        led_cap.label = f"valve_led_{idx}"

        port = (
            bd.Pos(vx, S.VALVE_BANK_Y0 - 6.0, S.DECK_Z1 + 11.0)
            * bd.Rot(-90.0, 0.0, 0.0)
            * bd.Cylinder(2.4, 5.8, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
        )
        port.material = metals.brass()
        port.label = f"valve_pneumatic_port_{idx}"

        # Short pneumatic control tube looping from valve front port to rear of microfluidic bezel
        path = bd.Spline(
            (vx, S.VALVE_BANK_Y0 - 6.8, S.DECK_Z1 + 11.0),
            (vx, 74.5, S.DECK_Z1 + 15.0),
            (vx, 73.0, S.DECK_Z1 + 26.5),
            (vx, 71.4, S.DECK_Z1 + 28.0),
        )
        plane = bd.Plane(origin=path @ 0, z_dir=path % 0)
        tube = bd.sweep(plane * bd.Circle(0.75), path)
        tube.material = plastics.ptfe()
        tube.color = "#4CB8D8"
        tube.label = f"pneumatic_ctrl_line_{idx}"

        parts.extend([coil, led_cap, port, tube])

    # Compact Pressure Regulator Dial Gauge mounted cleanly behind valve 1 on rear rail shelf
    g_x, g_y = S.VALVE_BANK_X0 + 14.0, S.VALVE_BANK_Y1 - 4.0
    g_z = S.DECK_Z1 + 69.0
    stem = bd.Pos(g_x, g_y, S.DECK_Z1 + 20.0) * bd.Cylinder(
        3.0, 38.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    stem.material = metals.brass()
    stem.label = "regulator_gauge_stem"

    bezel = (
        bd.Pos(g_x, g_y - 6.0, g_z)
        * bd.Rot(-90.0, 0.0, 0.0)
        * bd.Cylinder(11.0, 12.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    )
    bezel.material = metals.stainless()
    bezel.label = "regulator_gauge_body"

    dial = (
        bd.Pos(g_x, g_y - 6.8, g_z)
        * bd.Rot(-90.0, 0.0, 0.0)
        * bd.Cylinder(9.2, 0.7, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    )
    dial.material = plastics.abs_()
    dial.color = "#F4F6F8"
    dial.label = "regulator_gauge_dial"

    needle = (
        bd.Pos(g_x + 1.8, g_y - 7.3, g_z + 1.8)
        * bd.Rot(0.0, 40.0, 0.0)
        * bd.Box(1.2, 0.4, 7.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.CENTER))
    )
    needle.material = plastics.abs_()
    needle.color = "#D92D20"
    needle.label = "regulator_gauge_needle"

    parts.extend([stem, bezel, dial, needle])
    return bd.Compound(children=parts, label="pneumatic_valve_bank")


def _make_micro_thermal_cycler():
    """Phase 2: Rapid-ramp Peltier micro-thermal cycler (95 C to 20 C DNA origami folding)."""
    cx, cy = S.THERMAL_CYCLER_CX, S.THERMAL_CYCLER_CY  # +52.0, +69.0
    w = S.THERMAL_CYCLER_X1 - S.THERMAL_CYCLER_X0      # 84.0
    d = S.THERMAL_CYCLER_Y1 - S.THERMAL_CYCLER_Y0      # 102.0

    # Extruded finned aluminum heatsink base (Z: 64 .. 90)
    hs_base = bd.Pos(cx, cy, S.DECK_Z1) * bd.Box(
        w, d, 6.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    hs_top = bd.Pos(cx, cy, S.DECK_Z1 + 22.0) * bd.Box(
        w - 6.0, d - 6.0, 4.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    fins = [
        bd.Pos(S.THERMAL_CYCLER_X0 + 6.0 + i * 8.0, cy, S.DECK_Z1 + 6.0)
        * bd.Box(3.0, d - 4.0, 16.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
        for i in range(10)
    ]
    heatsink = hs_base + hs_top + fins
    heatsink.material = materials.anodized("#232931")
    heatsink.label = "cycler_finned_heatsink"

    # Solid-state Ceramic Peltier TEC Sandwich (Z: 90.2 .. 95.2)
    tec_bot = bd.Pos(cx, cy, S.DECK_Z1 + 26.2) * bd.Box(
        60.0, 60.0, 1.3, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    tec_bot.material = materials.ceramic("white")
    tec_bot.label = "peltier_ceramic_bottom"

    tec_core = bd.Pos(cx, cy, S.DECK_Z1 + 27.6) * bd.Box(
        56.0, 56.0, 2.4, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    tec_core.material = materials.anodized("#1C2026")
    tec_core.label = "peltier_bismuth_core"

    tec_top = bd.Pos(cx, cy, S.DECK_Z1 + 30.1) * bd.Box(
        60.0, 60.0, 1.3, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    tec_top.material = materials.ceramic("white")
    tec_top.label = "peltier_ceramic_top"

    # Gleaming bare-copper rapid-ramp thermal block (Z: 95.6 .. 109.6)
    cu_z0 = S.DECK_Z1 + 31.6   # 95.6
    cu_raw = bd.Pos(cx, cy, cu_z0) * bd.Box(
        68.0, 74.0, 14.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    # Recessed DNA folding serpentine cavity on top of copper block
    cu_cav = bd.Pos(cx, cy, cu_z0 + 10.5) * bd.Box(
        48.0, 52.0, 4.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    cu_block = cu_raw - cu_cav
    cu_block.material = materials.bare_copper()
    cu_block.label = "copper_thermal_block"

    # Embedded RTD temperature sensor stainless probe entering left face of copper block
    rtd = (
        bd.Pos(cx - 42.0, cy + 20.0, cu_z0 + 7.0)
        * bd.Rot(0.0, 90.0, 0.0)
        * bd.Cylinder(2.5, 7.8, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    )
    rtd.material = metals.stainless()
    rtd.label = "cycler_rtd_probe"

    # 4 PEEK corner thermal-isolation standoffs + heated insulated clamping lid (Z: 110.5 .. 126.5)
    parts = [heatsink, tec_bot, tec_core, tec_top, cu_block, rtd]
    for idx, (px, py) in enumerate(
        (
            (cx - 28.0, cy - 31.0),
            (cx + 28.0, cy - 31.0),
            (cx - 28.0, cy + 31.0),
            (cx + 28.0, cy + 31.0),
        ),
        start=1,
    ):
        post = bd.Pos(px, py, cu_z0 + 14.1) * bd.Cylinder(
            3.2, 2.4, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
        )
        post.material = plastics.peek()
        post.color = "#C8B896"
        post.label = f"cycler_lid_spacer_{idx}"
        parts.append(post)

    lid_z0 = cu_z0 + 16.6   # 112.2
    lid_raw = bd.Pos(cx, cy, lid_z0) * bd.Box(
        68.0, 74.0, 15.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    lid_ribs = [
        bd.Pos(cx - 24.0 + i * 8.0, cy, lid_z0 + 12.5)
        * bd.Box(3.5, 68.0, 3.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
        for i in range(7)
    ]
    lid = lid_raw - lid_ribs
    lid.material = materials.anodized("#2B333E")
    lid.label = "cycler_heated_lid"

    # Brushed aluminum cam-lock clamping handle bar across top of lid (Z: 127.4 .. 138.0)
    cam_posts = [
        bd.Pos(cx + dx, cy, lid_z0 + 15.2)
        * bd.Cylinder(3.8, 6.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
        for dx in (-22.0, 22.0)
    ]
    cam_bar = bd.Pos(cx, cy, lid_z0 + 21.2) * bd.Box(
        56.0, 10.0, 5.5, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    cam_handle = cam_bar + cam_posts
    cam_handle.material = materials.anodized("silver")
    cam_handle.label = "cycler_cam_lock_handle"

    # Front thermal status LED bar (amber = active thermal ramp)
    therm_led = bd.Pos(cx, cy - 37.2, lid_z0 + 6.0) * bd.Box(
        42.0, 1.5, 3.0, align=(bd.Align.CENTER, bd.Align.MAX, bd.Align.MIN)
    )
    therm_led.material = materials.led_lens("amber")
    therm_led.label = "cycler_thermal_led"

    # Two PTFE inlet transfer capillaries bridging Microfluidic Chip outlets (X=-9, Y=36/52, Z=107.2)
    # into copper block side ports (X=17.5, Y=52/64, Z=102.5)
    for idx, (y_src, y_dst) in enumerate(((36.0, 52.0), (52.0, 64.0)), start=1):
        in_fit = (
            bd.Pos(cx - 38.0, y_dst, cu_z0 + 7.0)
            * bd.Rot(0.0, 90.0, 0.0)
            * bd.Cylinder(2.6, 3.8, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
        )
        in_fit.material = metals.brass()
        in_fit.label = f"cycler_inlet_fitting_{idx}"

        path = bd.Spline(
            (S.MICROFLUIDIC_X1 - 5.0, y_src, 107.4),
            (S.MICROFLUIDIC_X1 - 5.0, y_src, 114.5 + idx * 1.8),
            (3.0, (y_src + y_dst) / 2.0, 112.0 + idx * 1.5),
            (cx - 41.0, y_dst, cu_z0 + 7.0),
            (cx - 38.3, y_dst, cu_z0 + 7.0),
        )
        plane = bd.Plane(origin=path @ 0, z_dir=path % 0)
        tube = bd.sweep(plane * bd.Circle(0.95), path)
        tube.material = plastics.ptfe()
        tube.color = "#E8EEF2"
        tube.label = f"chip_to_cycler_tube_{idx}"
        parts.extend([in_fit, tube])

    # Outlet brass fitting on front face of copper block (routing folded DNA to Station 3 Deposition)
    out_fit = (
        bd.Pos(cx - 12.0, cy - 41.0, cu_z0 + 7.0)
        * bd.Rot(-90.0, 0.0, 0.0)
        * bd.Cylinder(2.6, 3.8, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    )
    out_fit.material = metals.brass()
    out_fit.label = "cycler_outlet_fitting"

    parts.extend([lid, cam_handle, therm_led, out_fit])
    return bd.Compound(children=parts, label="micro_thermal_cycler")


@model
def microfluidics_module():
    """Station 2 assembly: Microfluidic Logic Chip, Pneumatic Valve Bank, and Micro-Thermal Cycler."""
    stage = _make_microfluidic_logic_stage()
    valves = _make_pneumatic_valve_bank()
    cycler = _make_micro_thermal_cycler()
    return bd.Compound(
        children=[stage, valves, cycler],
        label="microfluidics_module",
    )


if __name__ == "__main__":
    microfluidics_module()
