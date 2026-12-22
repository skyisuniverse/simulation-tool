#!/usr/bin/env python3
"""Generate self-contained KLC & IPC-7351B KiCad symbol and footprint libraries for LUMA-8P."""

from __future__ import annotations

from pathlib import Path
from typing import List, Tuple

PCB_DIR = Path(__file__).resolve().parents[1]
LIB_DIR = PCB_DIR / "libs"
SYM_PATH = LIB_DIR / "luma8p.kicad_sym"
FP_DIR = LIB_DIR / "luma8p.pretty"


# =============================================================================
# 1. SYMBOL LIBRARY GENERATOR (KLC S4.2 compliant, KiCad 8/9/10 s-expr format)
# =============================================================================

def _prop(name: str, val: str, x: float, y: float, hide: bool = False, size: float = 1.27) -> str:
    h = " (hide yes)" if hide else ""
    return (
        f'    (property "{name}" "{val}" (at {x:.2f} {y:.2f} 0)\n'
        f'      (effects (font (size {size} {size})){h})\n'
        f'    )'
    )


def _pin(etype: str, x: float, y: float, angle: int, length: float, name: str, num: str) -> str:
    return (
        f'      (pin {etype} line (at {x:.2f} {y:.2f} {angle}) (length {length:.2f})\n'
        f'        (name "{name}" (effects (font (size 1.016 1.016))))\n'
        f'        (number "{num}" (effects (font (size 1.016 1.016))))\n'
        f'      )'
    )


def make_box_symbol(
    name: str,
    ref_prefix: str,
    default_val: str,
    footprint: str,
    left_pins: List[Tuple[str, str, str]],   # (num, pin_name, etype)
    right_pins: List[Tuple[str, str, str]],
    top_pins: List[Tuple[str, str, str]] | None = None,
    bot_pins: List[Tuple[str, str, str]] | None = None,
    width: float = 20.32,
) -> str:
    """Create a KLC-compliant rectangular IC/connector symbol on a 2.54 mm grid."""
    top_pins = top_pins or []
    bot_pins = bot_pins or []
    pitch = 2.54
    n_side = max(len(left_pins), len(right_pins), 1)
    half_h = ((n_side - 1) * pitch) / 2.0 + 2.54
    # Snap half_h to 2.54 mm grid
    half_h = round(half_h / 2.54) * 2.54
    half_w = round((width / 2.0) / 2.54) * 2.54
    pin_len = 2.54

    # Place pins symmetrically on 2.54 mm grid
    def side_ys(count: int) -> List[float]:
        if count == 0:
            return []
        start = ((count - 1) / 2.0) * pitch
        # Snap to 2.54 grid if even count -> shift by 1.27? No, keep exact 2.54 grid!
        top_idx = count // 2
        return [(top_idx - i) * pitch for i in range(count)]

    def horz_xs(count: int) -> List[float]:
        if count == 0:
            return []
        left_idx = -(count // 2)
        return [(left_idx + i) * pitch for i in range(count)]

    # Expand box if needed to fit all snapped pins
    l_ys = side_ys(len(left_pins))
    r_ys = side_ys(len(right_pins))
    all_y = l_ys + r_ys
    if all_y:
        half_h = max(half_h, max(abs(v) for v in all_y) + 2.54)
    t_xs = horz_xs(len(top_pins))
    b_xs = horz_xs(len(bot_pins))
    all_x = t_xs + b_xs
    if all_x:
        half_w = max(half_w, max(abs(v) for v in all_x) + 2.54)

    lines = [
        f'  (symbol "{name}" (pin_names (offset 1.016)) (exclude_from_sim no) (in_bom yes) (on_board yes)',
        _prop("Reference", ref_prefix, -half_w, half_h + 2.54),
        _prop("Value", default_val, -half_w, -half_h - 2.54),
        _prop("Footprint", footprint, 0, -half_h - 5.08, hide=True),
        _prop("Datasheet", "~", 0, 0, hide=True),
        f'    (symbol "{name}_0_1"',
        f'      (rectangle (start {-half_w:.2f} {half_h:.2f}) (end {half_w:.2f} {-half_h:.2f})',
        f'        (stroke (width 0.254) (type default)) (fill (type background))',
        f'      )',
        f'    )',
        f'    (symbol "{name}_1_1"',
    ]

    for (num, pname, etype), y in zip(left_pins, l_ys):
        lines.append(_pin(etype, -half_w - pin_len, y, 0, pin_len, pname, num))
    for (num, pname, etype), y in zip(right_pins, r_ys):
        lines.append(_pin(etype, half_w + pin_len, y, 180, pin_len, pname, num))
    for (num, pname, etype), x in zip(top_pins, t_xs):
        lines.append(_pin(etype, x, half_h + pin_len, 270, pin_len, pname, num))
    for (num, pname, etype), x in zip(bot_pins, b_xs):
        lines.append(_pin(etype, x, -half_h - pin_len, 90, pin_len, pname, num))

    lines.append("    )")
    lines.append("  )")
    return "\n".join(lines)


def make_two_pin_passive(
    name: str, ref_prefix: str, default_val: str, footprint: str, shape: str
) -> str:
    """Compact vertical 2-pin passive (R, C, L, D, LED, F, XTAL) on exact 2.54 mm grid."""
    body = ""
    if shape == "R":
        body = (
            '      (rectangle (start -1.016 2.54) (end 1.016 -2.54)\n'
            '        (stroke (width 0.254) (type default)) (fill (type none)))'
        )
    elif shape == "C":
        body = (
            '      (polyline (pts (xy -2.032 0.762) (xy 2.032 0.762)) (stroke (width 0.3048) (type default)) (fill (type none)))\n'
            '      (polyline (pts (xy -2.032 -0.762) (xy 2.032 -0.762)) (stroke (width 0.3048) (type default)) (fill (type none)))'
        )
    elif shape == "L":
        body = (
            '      (rectangle (start -1.016 2.54) (end 1.016 -2.54)\n'
            '        (stroke (width 0.254) (type default)) (fill (type background)))'
        )
    elif shape in ("D", "LED"):
        body = (
            '      (polyline (pts (xy -1.27 1.27) (xy 1.27 1.27) (xy 0 -1.27) (xy -1.27 1.27))\n'
            '        (stroke (width 0.254) (type default)) (fill (type none)))\n'
            '      (polyline (pts (xy -1.27 -1.27) (xy 1.27 -1.27))\n'
            '        (stroke (width 0.254) (type default)) (fill (type none)))'
        )
    elif shape == "F":
        body = (
            '      (rectangle (start -1.016 2.54) (end 1.016 -2.54)\n'
            '        (stroke (width 0.254) (type default)) (fill (type none)))\n'
            '      (polyline (pts (xy 0 2.54) (xy 0 -2.54)) (stroke (width 0.1524) (type default)) (fill (type none)))'
        )
    elif shape == "Y":
        body = (
            '      (rectangle (start -1.27 1.27) (end 1.27 -1.27)\n'
            '        (stroke (width 0.254) (type default)) (fill (type none)))\n'
            '      (polyline (pts (xy -1.778 2.032) (xy 1.778 2.032)) (stroke (width 0.254) (type default)) (fill (type none)))\n'
            '      (polyline (pts (xy -1.778 -2.032) (xy 1.778 -2.032)) (stroke (width 0.254) (type default)) (fill (type none)))'
        )
    pin1_name, pin2_name = ("A", "K") if shape in ("D", "LED") else ("1", "2")
    pin_len = 2.54 if shape not in ("C", "D", "LED") else 3.81 if shape == "C" else 3.81
    # Keep pin endpoints strictly at (0, +5.08) and (0, -5.08) so all passives snap cleanly on 2.54 mm grid!
    return "\n".join([
        f'  (symbol "{name}" (pin_numbers (hide yes)) (pin_names (offset 0) (hide yes)) (exclude_from_sim no) (in_bom yes) (on_board yes)',
        _prop("Reference", ref_prefix, 2.54, 1.27),
        _prop("Value", default_val, 2.54, -1.27),
        _prop("Footprint", footprint, 0, -5.08, hide=True),
        _prop("Datasheet", "~", 0, 0, hide=True),
        f'    (symbol "{name}_0_1"',
        body,
        f'    )',
        f'    (symbol "{name}_1_1"',
        _pin("passive", 0, 5.08, 270, 2.54 if shape in ("R", "L", "F") else 4.318 if shape == "C" else 3.81, pin1_name, "1"),
        _pin("passive", 0, -5.08, 90, 2.54 if shape in ("R", "L", "F") else 4.318 if shape == "C" else 3.81, pin2_name, "2"),
        f'    )',
        f'  )',
    ])


def make_power_symbol(name: str, is_gnd: bool = False) -> str:
    """KiCad power net symbol (global power rail or GND)."""
    if is_gnd:
        draw = (
            '      (polyline (pts (xy 0 0) (xy 0 -1.27) (xy 1.27 -1.27) (xy 0 -2.54) (xy -1.27 -1.27) (xy 0 -1.27))\n'
            '        (stroke (width 0.254) (type default)) (fill (type none)))'
        )
        val_y = -3.81
    else:
        draw = (
            '      (polyline (pts (xy -0.762 1.27) (xy 0 2.54) (xy 0.762 1.27))\n'
            '        (stroke (width 0.254) (type default)) (fill (type none)))\n'
            '      (polyline (pts (xy 0 0) (xy 0 2.54))\n'
            '        (stroke (width 0.254) (type default)) (fill (type none)))'
        )
        val_y = 3.81
    return "\n".join([
        f'  (symbol "{name}" (power) (pin_numbers (hide yes)) (pin_names (offset 0) (hide yes)) (exclude_from_sim no) (in_bom no) (on_board no)',
        _prop("Reference", "#PWR", 0, -6.35, hide=True),
        _prop("Value", name, 0, val_y),
        _prop("Footprint", "", 0, 0, hide=True),
        _prop("Datasheet", "", 0, 0, hide=True),
        f'    (symbol "{name}_0_1"',
        draw,
        f'    )',
        f'    (symbol "{name}_1_1"',
        f'      (pin power_in line (at 0 0 90) (length 0) (hide yes)',
        f'        (name "{name}" (effects (font (size 1.016 1.016))))',
        f'        (number "1" (effects (font (size 1.016 1.016))))',
        f'      )',
        f'    )',
        f'  )',
    ])


def make_pwr_flag() -> str:
    """Standard KiCad PWR_FLAG symbol to satisfy ERC power_pin_not_driven checks."""
    return "\n".join([
        '  (symbol "PWR_FLAG" (power) (pin_numbers (hide yes)) (pin_names (offset 0) (hide yes)) (exclude_from_sim no) (in_bom no) (on_board no)',
        _prop("Reference", "#FLG", 0, 1.905, hide=True),
        _prop("Value", "PWR_FLAG", 0, 3.81),
        _prop("Footprint", "", 0, 0, hide=True),
        _prop("Datasheet", "~", 0, 0, hide=True),
        '    (symbol "PWR_FLAG_0_1"',
        '      (polyline (pts (xy 0 0) (xy 0 1.27) (xy -1.016 1.905) (xy 0 2.54) (xy 1.016 1.905) (xy 0 1.27))',
        '        (stroke (width 0.254) (type default)) (fill (type none)))',
        '    )',
        '    (symbol "PWR_FLAG_1_1"',
        '      (pin power_out line (at 0 0 90) (length 0)',
        '        (name "pwr" (effects (font (size 1.016 1.016))))',
        '        (number "1" (effects (font (size 1.016 1.016))))',
        '      )',
        '    )',
        '  )',
    ])


def make_mounting_hole_symbol() -> str:
    """Single-pad mechanical mounting hole symbol (NPTH M3)."""
    return "\n".join([
        '  (symbol "MountingHole_M3" (pin_numbers (hide yes)) (pin_names (offset 0) (hide yes)) (exclude_from_sim no) (in_bom no) (on_board yes)',
        _prop("Reference", "H", 0, 3.81),
        _prop("Value", "M3_Hole", 0, -3.81),
        _prop("Footprint", "luma8p:MountingHole_3.2mm_M3", 0, -5.08, hide=True),
        _prop("Datasheet", "~", 0, 0, hide=True),
        '    (symbol "MountingHole_M3_0_1"',
        '      (circle (center 0 0) (radius 1.778) (stroke (width 0.254) (type default)) (fill (type none)))',
        '      (circle (center 0 0) (radius 0.889) (stroke (width 0.254) (type default)) (fill (type none)))',
        '    )',
        '    (symbol "MountingHole_M3_1_1"',
        '    )',
        '  )',
    ])


def build_symbol_library() -> None:
    symbols: List[str] = [
        # Power & Flag symbols
        make_power_symbol("GND", is_gnd=True),
        make_power_symbol("+24V_IN"),
        make_power_symbol("+12V_SYS"),
        make_power_symbol("+5V_ANA"),
        make_power_symbol("+3V3_DIG"),
        make_power_symbol("+3V3_ANA"),
        make_pwr_flag(),
        make_mounting_hole_symbol(),

        # Basic passives & protection
        make_two_pin_passive("R", "R", "10k", "luma8p:R_0805", "R"),
        make_two_pin_passive("C", "C", "100nF", "luma8p:C_0805", "C"),
        make_two_pin_passive("L_Power7", "L", "15uH", "luma8p:L_7x7mm", "L"),
        make_two_pin_passive("L_Power5", "L", "4.7uH", "luma8p:L_5x5mm", "L"),
        make_two_pin_passive("D_TVS", "D", "SMBJ28A", "luma8p:DO-214AA", "D"),
        make_two_pin_passive("D_Schottky", "D", "SS54", "luma8p:DO-214AB", "D"),
        make_two_pin_passive("Fuse", "F", "5A", "luma8p:Fuse_2410", "F"),
        make_two_pin_passive("LED", "LD", "GREEN", "luma8p:LED_0805", "LED"),
        make_two_pin_passive("Crystal", "Y", "16MHz", "luma8p:Crystal_3225_2Pin", "Y"),

        # Q1: AO3400A Logic-Level N-MOSFET (SOT-23: 1=G, 2=S, 3=D)
        make_box_symbol(
            "NMOS_SOT23", "Q", "AO3400A", "luma8p:SOT-23",
            left_pins=[("1", "G", "input")],
            right_pins=[("3", "D", "passive"), ("2", "S", "passive")],
            width=10.16,
        ),

        # U1: TPS54560B (SOIC-8-EP: 1=BOOT, 2=VIN, 3=EN, 4=RT, 5=FB, 6=COMP, 7=GND, 8=SW, 9=EP)
        make_box_symbol(
            "TPS54560B", "U", "TPS54560B", "luma8p:SOIC-8-EP",
            left_pins=[("2", "VIN", "power_in"), ("3", "EN", "input"), ("4", "RT", "passive"), ("6", "COMP", "passive")],
            right_pins=[("1", "BOOT", "passive"), ("8", "SW", "output"), ("5", "FB", "input")],
            bot_pins=[("7", "GND", "power_in"), ("9", "EP", "power_in")],
            width=20.32,
        ),

        # U2: TPS563201 / LMR14030 (SOIC-8: 1=BOOT, 2=VIN, 3=EN, 4=SS, 5=FB, 6=PG, 7=GND, 8=SW)
        make_box_symbol(
            "BUCK_12V_5V", "U", "LMR14030", "luma8p:SOIC-8",
            left_pins=[("2", "VIN", "power_in"), ("3", "EN", "input"), ("4", "SS", "passive")],
            right_pins=[("1", "BOOT", "passive"), ("8", "SW", "output"), ("5", "FB", "input"), ("6", "PG", "output")],
            bot_pins=[("7", "GND", "power_in")],
            width=20.32,
        ),

        # U3, U4: ADM7150 800mA Ultra-Low-Noise 3.3V LDO (SOIC-8-EP)
        make_box_symbol(
            "ADM7150_3V3", "U", "ADM7150-3.3", "luma8p:SOIC-8-EP",
            left_pins=[("8", "VIN", "power_in"), ("5", "EN", "input"), ("7", "VREG", "passive"), ("6", "REF", "passive")],
            right_pins=[("1", "VOUT", "power_out"), ("2", "VOUT_S", "input"), ("3", "BYP", "passive")],
            bot_pins=[("4", "GND", "power_in"), ("9", "EP", "power_in")],
            width=20.32,
        ),

        # U7: REF5025 Precision 2.500V Reference (SOIC-8)
        make_box_symbol(
            "REF5025", "U", "REF5025", "luma8p:SOIC-8",
            left_pins=[("2", "VIN", "power_in"), ("1", "DNC1", "no_connect"), ("7", "DNC7", "no_connect"), ("8", "DNC8", "no_connect")],
            right_pins=[("6", "VOUT", "output"), ("5", "TRIM", "passive"), ("3", "TEMP", "output")],
            bot_pins=[("4", "GND", "power_in")],
            width=17.78,
        ),

        # U6: DAC80508 8-Ch 16-Bit SPI DAC (TSSOP-16)
        make_box_symbol(
            "DAC80508", "U", "DAC80508", "luma8p:TSSOP-16",
            left_pins=[
                ("1", "VREF", "input"),
                ("2", "SCLK", "input"),
                ("3", "SDI", "input"),
                ("4", "CS_N", "input"),
                ("5", "LDAC_N", "input"),
                ("6", "CLR_N", "input"),
            ],
            right_pins=[
                ("9", "OUT0", "output"),
                ("10", "OUT1", "output"),
                ("11", "OUT2", "output"),
                ("12", "OUT3", "output"),
                ("13", "OUT4", "output"),
                ("14", "OUT5", "output"),
                ("15", "OUT6", "output"),
                ("16", "OUT7", "output"),
            ],
            top_pins=[("7", "VDD", "power_in")],
            bot_pins=[("8", "GND", "power_in")],
            width=22.86,
        ),

        # U8: OPA4380 Quad Low-Noise TIA Op-Amp (SOIC-14)
        make_box_symbol(
            "OPA4380_QUAD", "U", "OPA4380", "luma8p:SOIC-14",
            left_pins=[
                ("2", "IN0-", "input"), ("3", "IN0+", "input"),
                ("6", "IN1-", "input"), ("5", "IN1+", "input"),
                ("9", "IN2-", "input"), ("10", "IN2+", "input"),
                ("13", "IN3-", "input"), ("12", "IN3+", "input"),
            ],
            right_pins=[
                ("1", "OUT0", "output"),
                ("7", "OUT1", "output"),
                ("8", "OUT2", "output"),
                ("14", "OUT3", "output"),
            ],
            top_pins=[("4", "V+", "power_in")],
            bot_pins=[("11", "V-", "power_in")],
            width=22.86,
        ),

        # U9: MCP3204 4-Ch Precision SPI ADC (SOIC-14)
        make_box_symbol(
            "MCP3204", "U", "MCP3204", "luma8p:SOIC-14",
            left_pins=[
                ("1", "CH0", "input"),
                ("2", "CH1", "input"),
                ("3", "CH2", "input"),
                ("4", "CH3", "input"),
                ("13", "VREF", "input"),
            ],
            right_pins=[
                ("8", "CS_N", "input"),
                ("9", "DIN", "input"),
                ("10", "DOUT", "output"),
                ("11", "CLK", "input"),
                ("5", "NC5", "no_connect"),
                ("6", "NC6", "no_connect"),
            ],
            top_pins=[("14", "VDD", "power_in")],
            bot_pins=[("7", "DGND", "power_in"), ("12", "AGND", "power_in")],
            width=22.86,
        ),

        # U10: DRV8871 3.6A H-Bridge TEC Driver (SOIC-8-EP)
        make_box_symbol(
            "DRV8871", "U", "DRV8871", "luma8p:SOIC-8-EP",
            left_pins=[("2", "IN2", "input"), ("3", "IN1", "input"), ("4", "ILIM", "passive")],
            right_pins=[("6", "OUT1", "output"), ("8", "OUT2", "output")],
            top_pins=[("5", "VM", "power_in")],
            bot_pins=[("1", "GND", "power_in"), ("7", "PGND", "power_in"), ("9", "EP", "power_in")],
            width=20.32,
        ),

        # U5: STM32G474CBT6 (LQFP-48) - Cleanly grouped photonic controller pinout
        make_box_symbol(
            "STM32G474_LQFP48", "U", "STM32G474CBT6", "luma8p:LQFP-48_7x7mm_P0.5mm",
            left_pins=[
                ("5", "OSC_IN", "input"),
                ("6", "OSC_OUT", "output"),
                ("7", "NRST", "input"),
                ("44", "BOOT0", "input"),
                ("32", "USB_DM", "bidirectional"),
                ("33", "USB_DP", "bidirectional"),
                ("34", "SWDIO", "bidirectional"),
                ("37", "SWCLK", "input"),
                ("42", "UART_TX", "output"),
                ("43", "UART_RX", "input"),
                ("10", "NTC_ADC", "input"),
                ("11", "INTERLOCK", "input"),
                ("12", "LASER_FLT", "input"),
                ("13", "PWR_OK", "input"),
            ],
            right_pins=[
                ("15", "SPI1_SCK", "output"),
                ("16", "SPI1_MISO", "input"),
                ("17", "SPI1_MOSI", "output"),
                ("14", "DAC_CS_N", "output"),
                ("18", "DAC_LDAC", "output"),
                ("25", "SPI2_SCK", "output"),
                ("26", "SPI2_MISO", "input"),
                ("27", "SPI2_MOSI", "output"),
                ("28", "ADC_CS_N", "output"),
                ("29", "EXP_CS_N", "output"),
                ("38", "I2C1_SCL", "bidirectional"),
                ("39", "I2C1_SDA", "bidirectional"),
                ("40", "TEC_PWM_A", "output"),
                ("41", "TEC_PWM_B", "output"),
                ("19", "LASER_EN", "output"),
                ("20", "FAN_PWM", "output"),
                ("21", "LED_STAT", "output"),
                ("22", "FAN_TACH", "input"),
            ],
            top_pins=[
                ("1", "VBAT", "power_in"),
                ("9", "VDDA", "power_in"),
                ("24", "VDD1", "power_in"),
                ("36", "VDD2", "power_in"),
                ("48", "VDD3", "power_in"),
            ],
            bot_pins=[
                ("8", "VSSA", "power_in"),
                ("23", "VSS1", "power_in"),
                ("35", "VSS2", "power_in"),
                ("47", "VSS3", "power_in"),
                # Remaining GPIO spare pins on bottom (explicitly NC or spare)
                ("2", "PC13", "bidirectional"),
                ("3", "PC14", "bidirectional"),
                ("4", "PC15", "bidirectional"),
                ("30", "PA9", "bidirectional"),
                ("31", "PA10", "bidirectional"),
                ("45", "PB8", "bidirectional"),
                ("46", "PB9", "bidirectional"),
            ],
            width=35.56,
        ),

        # Connectors
        make_box_symbol(
            "Conn_01x02_Pwr", "J", "24V_IN", "luma8p:TermBlock_1x02_P5.08mm",
            left_pins=[],
            right_pins=[("1", "+24V", "passive"), ("2", "GND", "passive")],
            width=12.70,
        ),
        make_box_symbol(
            "Conn_01x02_TEC", "J", "TEC_40x40", "luma8p:TermBlock_1x02_P3.50mm",
            left_pins=[("1", "TEC+", "passive"), ("2", "TEC-", "passive")],
            right_pins=[],
            width=12.70,
        ),
        make_box_symbol(
            "Conn_01x02", "J", "Conn_1x2", "luma8p:PinHeader_1x02_P2.54mm",
            left_pins=[("1", "P1", "passive"), ("2", "P2", "passive")],
            right_pins=[],
            width=10.16,
        ),
        make_box_symbol(
            "Conn_01x04", "J", "Conn_1x4", "luma8p:PinHeader_1x04_P2.54mm",
            left_pins=[("1", "P1", "passive"), ("2", "P2", "passive"), ("3", "P3", "passive"), ("4", "P4", "passive")],
            right_pins=[],
            width=12.70,
        ),
        make_box_symbol(
            "Conn_01x06", "J", "Conn_1x6", "luma8p:PinHeader_1x06_P2.54mm",
            left_pins=[(str(i), f"P{i}", "passive") for i in range(1, 7)],
            right_pins=[],
            width=12.70,
        ),
        make_box_symbol(
            "USB_C_Receptacle", "J", "USB_C", "luma8p:USB_C_12Pin_SMD",
            left_pins=[],
            right_pins=[
                ("1", "GND1", "passive"),
                ("2", "VBUS1", "passive"),
                ("3", "CC1", "passive"),
                ("4", "DP1", "passive"),
                ("5", "DN1", "passive"),
                ("6", "SBU1", "passive"),
                ("7", "SBU2", "passive"),
                ("8", "DN2", "passive"),
                ("9", "DP2", "passive"),
                ("10", "CC2", "passive"),
                ("11", "VBUS2", "passive"),
                ("12", "GND2", "passive"),
                ("13", "SHLD", "passive"),
            ],
            width=17.78,
        ),
        make_box_symbol(
            "PIC_Mezzanine_2x10", "J", "PIC_MEZZ_20P", "luma8p:PinHeader_2x10_P2.54mm",
            left_pins=[
                ("1", "MZI_CH0", "passive"),
                ("3", "MZI_CH1", "passive"),
                ("5", "MZI_CH2", "passive"),
                ("7", "MZI_CH3", "passive"),
                ("9", "MZI_CH4", "passive"),
                ("11", "MZI_CH5", "passive"),
                ("13", "MZI_CH6", "passive"),
                ("15", "MZI_CH7", "passive"),
                ("17", "+5V_ANA", "passive"),
                ("19", "+3V3_ANA", "passive"),
            ],
            right_pins=[
                ("2", "GND1", "passive"),
                ("4", "PD_IN0", "passive"),
                ("6", "PD_IN1", "passive"),
                ("8", "PD_IN2", "passive"),
                ("10", "PD_IN3", "passive"),
                ("12", "EXP_SCK", "passive"),
                ("14", "EXP_MOSI", "passive"),
                ("16", "EXP_MISO", "passive"),
                ("18", "EXP_CS_N", "passive"),
                ("20", "GND2", "passive"),
            ],
            width=25.40,
        ),
    ]

    content = (
        '(kicad_symbol_lib (version 20231120) (generator "luma8p_build_libs")\n'
        + "\n".join(symbols)
        + "\n)\n"
    )
    LIB_DIR.mkdir(parents=True, exist_ok=True)
    SYM_PATH.write_text(content, encoding="utf-8")
    print(f"Wrote symbol library: {SYM_PATH} ({len(symbols)} symbols)")


# =============================================================================
# 2. FOOTPRINT LIBRARY GENERATOR (IPC-7351B + KLC F-rules compliant)
# =============================================================================

def _fp_header(name: str, descr: str, smd: bool = True, cy_w: float = 4.0, cy_h: float = 4.0,
               fab_w: float = 3.0, fab_h: float = 3.0, silk_box: bool = True, pin1_dot: Tuple[float, float] | None = None) -> List[str]:
    attr = "smd" if smd else "through_hole"
    lines = [
        f'(footprint "{name}"',
        f'  (version 20240108)',
        f'  (generator "luma8p_build_libs")',
        f'  (layer "F.Cu")',
        f'  (descr "{descr}")',
        f'  (attr {attr})',
        f'  (property "Reference" "REF**" (at 0 {-cy_h/2 - 1.1:.3f} 0) (layer "F.SilkS") (effects (font (size 0.8 0.8) (thickness 0.15))))',
        f'  (property "Value" "{name}" (at 0 {cy_h/2 + 1.1:.3f} 0) (layer "F.Fab") (effects (font (size 0.8 0.8) (thickness 0.15))))',
        f'  (fp_rect (start {-cy_w/2:.3f} {-cy_h/2:.3f}) (end {cy_w/2:.3f} {cy_h/2:.3f}) (stroke (width 0.05) (type default)) (fill none) (layer "F.CrtYd"))',
        f'  (fp_rect (start {-fab_w/2:.3f} {-fab_h/2:.3f}) (end {fab_w/2:.3f} {fab_h/2:.3f}) (stroke (width 0.10) (type default)) (fill none) (layer "F.Fab"))',
    ]
    if silk_box:
        # Keep silkscreen strictly outside pads / body outline
        sw, sh = fab_w / 2.0 + 0.15, fab_h / 2.0 + 0.15
        lines.append(f'  (fp_line (start {-sw:.3f} {-sh:.3f}) (end {sw:.3f} {-sh:.3f}) (stroke (width 0.12) (type default)) (layer "F.SilkS"))')
        lines.append(f'  (fp_line (start {-sw:.3f} {sh:.3f}) (end {sw:.3f} {sh:.3f}) (stroke (width 0.12) (type default)) (layer "F.SilkS"))')
    if pin1_dot is not None:
        dx, dy = pin1_dot
        lines.append(f'  (fp_circle (center {dx:.3f} {dy:.3f}) (end {dx + 0.25:.3f} {dy:.3f}) (stroke (width 0.15) (type default)) (fill solid) (layer "F.SilkS"))')
    return lines


def _smd_pad(num: str, x: float, y: float, w: float, h: float) -> str:
    return f'  (pad "{num}" smd roundrect (at {x:.3f} {y:.3f}) (size {w:.3f} {h:.3f}) (layers "F.Cu" "F.Paste" "F.Mask") (roundrect_rratio 0.15))'


def _tht_pad(num: str, x: float, y: float, size: float, drill: float, rect: bool = False) -> str:
    shape = "rect" if rect else "circle"
    return f'  (pad "{num}" thru_hole {shape} (at {x:.3f} {y:.3f}) (size {size:.3f} {size:.3f}) (drill {drill:.3f}) (layers "*.Cu" "*.Mask"))'


def _write_fp(name: str, lines: List[str]) -> None:
    lines.append(")")
    (FP_DIR / f"{name}.kicad_mod").write_text("\n".join(lines) + "\n", encoding="utf-8")


def build_footprint_library() -> None:
    FP_DIR.mkdir(parents=True, exist_ok=True)
    count = 0

    # 1. Two-pad chip parts (R_0805, C_0805, LED_0805, Fuse_2410, DO-214AA, DO-214AB, L_5x5, L_7x7, Crystal_3225)
    two_pad_specs = [
        ("R_0805", "0805 SMD Resistor", 0.95, 1.0, 1.35, 2.0, 1.25, 3.3, 1.9),
        ("C_0805", "0805 SMD Capacitor", 0.95, 1.0, 1.35, 2.0, 1.25, 3.3, 1.9),
        ("LED_0805", "0805 SMD LED", 1.05, 1.0, 1.35, 2.0, 1.25, 3.5, 1.9),
        ("Fuse_2410", "2410 SMD Slow-Blow Fuse", 2.55, 1.8, 2.6, 6.1, 2.5, 7.6, 3.3),
        ("DO-214AA", "SMB Diode (SMBJ28A)", 2.15, 1.7, 2.2, 4.6, 3.6, 6.6, 4.3),
        ("DO-214AB", "SMC Schottky Diode (SS54)", 3.25, 2.2, 3.1, 7.1, 5.9, 9.4, 6.5),
        ("L_5x5mm", "5x5mm Shielded Power Inductor", 1.95, 1.8, 4.4, 5.2, 5.2, 6.4, 5.9),
        ("L_7x7mm", "7x7mm Shielded Power Inductor", 2.85, 2.2, 5.6, 7.2, 7.2, 8.6, 7.9),
        ("Crystal_3225_2Pin", "3225 SMD Crystal", 1.15, 1.2, 2.0, 3.2, 2.5, 4.1, 3.1),
    ]
    for name, descr, px, pw, ph, fw, fh, cw, ch in two_pad_specs:
        # Keep silkscreen top/bottom lines clear of pads (outside max(ph, fh)/2 + 0.25)
        lines = _fp_header(name, descr, smd=True, cy_w=cw, cy_h=ch, fab_w=fw, fab_h=fh, silk_box=False,
                           pin1_dot=(-px - pw/2 - 0.45, 0.0) if name in ("LED_0805", "DO-214AA", "DO-214AB") else None)
        sy = max(ph, fh) / 2.0 + 0.22
        sx = max(px - pw / 2.0 - 0.1, fw / 2.0 - 0.5)
        lines.append(f'  (fp_line (start {-sx:.3f} {-sy:.3f}) (end {sx:.3f} {-sy:.3f}) (stroke (width 0.12) (type default)) (layer "F.SilkS"))')
        lines.append(f'  (fp_line (start {-sx:.3f} {sy:.3f}) (end {sx:.3f} {sy:.3f}) (stroke (width 0.12) (type default)) (layer "F.SilkS"))')
        lines.append(_smd_pad("1", -px, 0.0, pw, ph))
        lines.append(_smd_pad("2", px, 0.0, pw, ph))
        _write_fp(name, lines)
        count += 1

    # 2. SOT-23 (Q1: AO3400A)
    lines = _fp_header("SOT-23", "SOT-23 3-pin MOSFET", smd=True, cy_w=3.8, cy_h=3.6, fab_w=1.4, fab_h=2.9, silk_box=False, pin1_dot=(-2.15, -1.50))
    lines.append(_smd_pad("1", -1.1, -0.95, 1.0, 0.65))
    lines.append(_smd_pad("2", -1.1, 0.95, 1.0, 0.65))
    lines.append(_smd_pad("3", 1.1, 0.0, 1.0, 0.65))
    _write_fp("SOT-23", lines)
    count += 1

    # 3. Dual-row SMD IC packages (SOIC-8, SOIC-8-EP, SOIC-14, TSSOP-16)
    ic_specs = [
        ("SOIC-8", "SOIC-8 1.27mm Pitch", 8, 1.27, 2.70, 1.55, 0.60, 3.9, 5.0, 7.6, 5.8, None),
        ("SOIC-8-EP", "SOIC-8 Exposed Thermal Pad", 8, 1.27, 2.70, 1.55, 0.60, 3.9, 5.0, 7.6, 5.8, (2.2, 3.0)),
        ("SOIC-14", "SOIC-14 1.27mm Pitch", 14, 1.27, 2.70, 1.55, 0.60, 3.9, 8.7, 7.6, 9.6, None),
        ("TSSOP-16", "TSSOP-16 0.65mm Pitch (DAC80508)", 16, 0.65, 2.90, 1.45, 0.38, 4.4, 5.1, 7.9, 5.9, None),
    ]
    for name, descr, npins, pitch, px, pw, ph, fw, fh, cw, ch, ep in ic_specs:
        half_n = npins // 2
        lines = _fp_header(name, descr, smd=True, cy_w=cw, cy_h=ch, fab_w=fw, fab_h=fh, silk_box=True,
                           pin1_dot=(-px - pw/2 - 0.5, -((half_n - 1) * pitch) / 2.0))
        y_start = -((half_n - 1) * pitch) / 2.0
        for i in range(half_n):
            y = y_start + i * pitch
            lines.append(_smd_pad(str(i + 1), -px, y, pw, ph))
        for i in range(half_n):
            y = -y_start - i * pitch
            lines.append(_smd_pad(str(half_n + i + 1), px, y, pw, ph))
        if ep is not None:
            lines.append(_smd_pad(str(npins + 1), 0.0, 0.0, ep[0], ep[1]))
        _write_fp(name, lines)
        count += 1

    # 4. LQFP-48 (7x7 mm body, 0.50 mm pitch, 12 pins per side -> STM32G474CBT6)
    n_side = 12
    pitch = 0.50
    span = (n_side - 1) * pitch  # 5.5 mm
    pad_off = 4.30               # pad center at +/- 4.30 mm (body +/-3.5 mm)
    pw, ph = 1.25, 0.28          # gap = 0.50 - 0.28 = 0.22 mm (> 0.15 mm clearance!)
    lines = _fp_header("LQFP-48_7x7mm_P0.5mm", "LQFP-48 7x7mm 0.5mm pitch", smd=True,
                       cy_w=10.6, cy_h=10.6, fab_w=7.0, fab_h=7.0, silk_box=False, pin1_dot=(-4.2, -3.5))
    # Corner silkscreen ticks
    for sx, sy in ((-3.6, -3.6), (3.6, -3.6), (3.6, 3.6), (-3.6, 3.6)):
        dx = 0.5 if sx < 0 else -0.5
        dy = 0.5 if sy < 0 else -0.5
        lines.append(f'  (fp_line (start {sx:.3f} {sy:.3f}) (end {sx+dx:.3f} {sy:.3f}) (stroke (width 0.12) (type default)) (layer "F.SilkS"))')
        lines.append(f'  (fp_line (start {sx:.3f} {sy:.3f}) (end {sx:.3f} {sy+dy:.3f}) (stroke (width 0.12) (type default)) (layer "F.SilkS"))')
    # Pins 1..12 left (top to bottom)
    for i in range(n_side):
        lines.append(_smd_pad(str(i + 1), -pad_off, -span/2 + i * pitch, pw, ph))
    # Pins 13..24 bottom (left to right)
    for i in range(n_side):
        lines.append(_smd_pad(str(13 + i), -span/2 + i * pitch, pad_off, ph, pw))
    # Pins 25..36 right (bottom to top)
    for i in range(n_side):
        lines.append(_smd_pad(str(25 + i), pad_off, span/2 - i * pitch, pw, ph))
    # Pins 37..48 top (right to left)
    for i in range(n_side):
        lines.append(_smd_pad(str(37 + i), span/2 - i * pitch, -pad_off, ph, pw))
    _write_fp("LQFP-48_7x7mm_P0.5mm", lines)
    count += 1

    # 5. USB-C 12-pin Edge-Mount Receptacle (clean 0.60 mm pitch -> 0.28 mm gap > 0.15 mm!)
    lines = _fp_header("USB_C_12Pin_SMD", "USB Type-C 12-pin USB2.0 Receptacle", smd=True,
                       cy_w=10.6, cy_h=8.6, fab_w=9.0, fab_h=7.3, silk_box=False, pin1_dot=(-4.2, 3.6))
    lines.append('  (fp_line (start -4.5 -3.65) (end 4.5 -3.65) (stroke (width 0.15) (type default)) (layer "F.SilkS"))')
    for i in range(12):
        x = (-5.5 + i) * 0.60
        lines.append(_smd_pad(str(i + 1), x, 3.25, 0.32, 1.20))
    # 4 THT shield anchor tabs (all pad "13")
    for sx, sy in ((-4.32, -1.8), (4.32, -1.8), (-4.32, 2.2), (4.32, 2.2)):
        lines.append(_tht_pad("13", sx, sy, 1.50, 0.90))
    _write_fp("USB_C_12Pin_SMD", lines)
    count += 1

    # 6. Terminal blocks & Pin headers (THT)
    for name, npins, pitch, pad_d, drill_d, body_d in [
        ("TermBlock_1x02_P5.08mm", 2, 5.08, 2.60, 1.30, 8.2),
        ("TermBlock_1x02_P3.50mm", 2, 3.50, 2.10, 1.10, 7.0),
        ("PinHeader_1x02_P2.54mm", 2, 2.54, 1.70, 1.00, 2.6),
        ("PinHeader_1x04_P2.54mm", 4, 2.54, 1.70, 1.00, 2.6),
        ("PinHeader_1x06_P2.54mm", 6, 2.54, 1.70, 1.00, 2.6),
    ]:
        span_x = (npins - 1) * pitch
        fw = span_x + pitch
        cw, ch = fw + 1.0, body_d + 1.0
        lines = _fp_header(name, f"{name} THT connector", smd=False, cy_w=cw, cy_h=ch, fab_w=fw, fab_h=body_d,
                           silk_box=False, pin1_dot=(-span_x/2, -body_d/2 - 0.55))
        lines.append(f'  (fp_rect (start {-fw/2:.3f} {-body_d/2:.3f}) (end {fw/2:.3f} {body_d/2:.3f}) (stroke (width 0.12) (type default)) (fill none) (layer "F.SilkS"))')
        for i in range(npins):
            x = -span_x / 2.0 + i * pitch
            lines.append(_tht_pad(str(i + 1), x, 0.0, pad_d, drill_d, rect=(i == 0)))
        _write_fp(name, lines)
        count += 1

    # 7. 2x10 Pin Header (PIC Interposer Mezzanine J5)
    cols, pitch = 10, 2.54
    span_x = (cols - 1) * pitch
    fw, fh = span_x + pitch, 5.2
    lines = _fp_header("PinHeader_2x10_P2.54mm", "2x10 2.54mm PIC Mezzanine Header", smd=False,
                       cy_w=fw + 1.2, cy_h=fh + 1.2, fab_w=fw, fab_h=fh, silk_box=False, pin1_dot=(-span_x/2, -fh/2 - 0.55))
    lines.append(f'  (fp_rect (start {-fw/2:.3f} {-fh/2:.3f}) (end {fw/2:.3f} {fh/2:.3f}) (stroke (width 0.12) (type default)) (fill none) (layer "F.SilkS"))')
    for i in range(cols):
        x = -span_x / 2.0 + i * pitch
        lines.append(_tht_pad(str(2 * i + 1), x, -pitch / 2.0, 1.65, 1.00, rect=(i == 0)))
        lines.append(_tht_pad(str(2 * i + 2), x, pitch / 2.0, 1.65, 1.00, rect=False))
    _write_fp("PinHeader_2x10_P2.54mm", lines)
    count += 1

    # 8. MountingHole_3.2mm_M3 (NPTH)
    lines = [
        '(footprint "MountingHole_3.2mm_M3"',
        '  (version 20240108)',
        '  (generator "luma8p_build_libs")',
        '  (layer "F.Cu")',
        '  (descr "M3 Mechanical Mounting Hole (3.2mm NPTH, 6.0mm Keepout)")',
        '  (attr exclude_from_pos_files exclude_from_bom)',
        '  (property "Reference" "H**" (at 0 -3.9 0) (layer "F.SilkS") (effects (font (size 0.8 0.8) (thickness 0.15))))',
        '  (property "Value" "M3_Hole" (at 0 3.9 0) (layer "F.Fab") (effects (font (size 0.8 0.8) (thickness 0.15))))',
        '  (fp_circle (center 0 0) (end 3.0 0) (stroke (width 0.05) (type default)) (fill none) (layer "F.CrtYd"))',
        '  (fp_circle (center 0 0) (end 3.0 0) (stroke (width 0.12) (type default)) (fill none) (layer "F.SilkS"))',
        '  (pad "" np_thru_hole circle (at 0 0) (size 3.2 3.2) (drill 3.2) (layers "*.Mask"))',
        ')',
    ]
    (FP_DIR / "MountingHole_3.2mm_M3.kicad_mod").write_text("\n".join(lines) + "\n", encoding="utf-8")
    count += 1

    print(f"Wrote footprint library: {FP_DIR} ({count} footprints)")


if __name__ == "__main__":
    build_symbol_library()
    build_footprint_library()
