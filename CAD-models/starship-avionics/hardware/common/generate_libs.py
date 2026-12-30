#!/usr/bin/env python3
"""
Generates self-contained KiCad symbol libraries (.kicad_sym), IPC-7351B/KLC-compliant
footprint libraries (.pretty/*.kicad_mod), sym-lib-table, fp-lib-table, and 4-layer
JLCPCB-compliant .kicad_pro project files for both Starship avionics boards:
  1. hardware/fcu_tmr_node/  (starship_fcu_voter)
  2. hardware/pdu_rio_node/  (starship_pdu_rio)
"""

from __future__ import annotations

import json
import math
from pathlib import Path
from typing import List, Tuple


# =============================================================================
# 1. KICAD SYMBOL LIBRARY GENERATOR (starship_avionics.kicad_sym)
# =============================================================================

def sym_prop(name: str, val: str, x: float, y: float, hide: bool = False) -> str:
    h = " (hide yes)" if hide else ""
    return (
        f'    (property "{name}" "{val}" (at {x:.2f} {y:.2f} 0)\n'
        f'      (effects (font (size 1.27 1.27)){h})\n'
        f'    )'
    )


def make_power_symbol(name: str, is_gnd: bool = False, is_flag: bool = False) -> str:
    ref = "#FLG" if is_flag else "#PWR"
    ptype = "power_out" if is_flag else "power_in"
    pname = "pwr" if is_flag else name
    if is_gnd:
        draw = (
            '      (polyline (pts (xy 0 0) (xy 0 -1.27) (xy 1.27 -1.27) (xy 0 -2.54) (xy -1.27 -1.27) (xy 0 -1.27))\n'
            '        (stroke (width 0) (type default)) (fill (type none))\n'
            '      )'
        )
        pin_ang = 270
        val_y = -3.81
    elif is_flag:
        draw = (
            '      (polyline (pts (xy 0 0) (xy 0 1.27) (xy -1.016 2.286) (xy 0 3.302) (xy 1.016 2.286) (xy 0 1.27))\n'
            '        (stroke (width 0) (type default)) (fill (type none))\n'
            '      )'
        )
        pin_ang = 90
        val_y = 4.572
    else:
        draw = (
            '      (polyline (pts (xy -0.762 1.27) (xy 0 2.54) (xy 0.762 1.27))\n'
            '        (stroke (width 0) (type default)) (fill (type none))\n'
            '      )\n'
            '      (polyline (pts (xy 0 0) (xy 0 2.54))\n'
            '        (stroke (width 0) (type default)) (fill (type none))\n'
            '      )'
        )
        pin_ang = 90
        val_y = 3.81

    return f"""  (symbol "{name}"
    (power)
    (pin_numbers (hide yes))
    (pin_names (offset 0) (hide yes))
    (exclude_from_sim no)
    (in_bom yes)
    (on_board yes)
{sym_prop("Reference", ref, 0, -5.08 if is_gnd else 5.08, hide=True)}
{sym_prop("Value", name, 0, val_y, hide=False)}
{sym_prop("Footprint", "", 0, 0, hide=True)}
{sym_prop("Datasheet", "", 0, 0, hide=True)}
    (symbol "{name}_0_1"
{draw}
    )
    (symbol "{name}_1_1"
      (pin {ptype} line (at 0 0 {pin_ang}) (length 0)
        (name "{pname}" (effects (font (size 1.27 1.27))))
        (number "1" (effects (font (size 1.27 1.27))))
      )
    )
  )"""


def make_2pin_passive(name: str, ref: str, fp: str, kind: str) -> str:
    if kind == "R":
        body = (
            '      (rectangle (start -1.016 2.54) (end 1.016 -2.54)\n'
            '        (stroke (width 0.254) (type default)) (fill (type none))\n'
            '      )'
        )
    elif kind == "C":
        body = (
            '      (polyline (pts (xy -2.032 0.762) (xy 2.032 0.762)) (stroke (width 0.508) (type default)) (fill (type none)))\n'
            '      (polyline (pts (xy -2.032 -0.762) (xy 2.032 -0.762)) (stroke (width 0.508) (type default)) (fill (type none)))\n'
            '      (polyline (pts (xy 0 2.54) (xy 0 0.762)) (stroke (width 0.254) (type default)) (fill (type none)))\n'
            '      (polyline (pts (xy 0 -2.54) (xy 0 -0.762)) (stroke (width 0.254) (type default)) (fill (type none)))'
        )
    elif kind == "L":
        body = (
            '      (rectangle (start -1.27 2.54) (end 1.27 -2.54)\n'
            '        (stroke (width 0.254) (type default)) (fill (type background))\n'
            '      )'
        )
    else:  # Diode / TVS / LED
        body = (
            '      (polyline (pts (xy -1.27 1.27) (xy 1.27 1.27) (xy 0 -1.27) (xy -1.27 1.27))\n'
            '        (stroke (width 0.254) (type default)) (fill (type none))\n'
            '      )\n'
            '      (polyline (pts (xy -1.27 -1.27) (xy 1.27 -1.27))\n'
            '        (stroke (width 0.254) (type default)) (fill (type none))\n'
            '      )'
        )
    return f"""  (symbol "{name}"
    (pin_numbers (hide yes))
    (pin_names (offset 0.508) (hide yes))
    (exclude_from_sim no)
    (in_bom yes)
    (on_board yes)
{sym_prop("Reference", ref, 2.54, 1.27)}
{sym_prop("Value", name, 2.54, -1.27)}
{sym_prop("Footprint", f"starship_avionics:{fp}", 0, -5.08, hide=True)}
{sym_prop("Datasheet", "~", 0, 0, hide=True)}
    (symbol "{name}_0_1"
{body}
    )
    (symbol "{name}_1_1"
      (pin passive line (at 0 3.81 270) (length 1.27)
        (name "1" (effects (font (size 1.27 1.27))))
        (number "1" (effects (font (size 1.27 1.27))))
      )
      (pin passive line (at 0 -3.81 90) (length 1.27)
        (name "2" (effects (font (size 1.27 1.27))))
        (number "2" (effects (font (size 1.27 1.27))))
      )
    )
  )"""


def make_ic_symbol(
    name: str,
    ref: str,
    fp: str,
    left_pins: List[Tuple[str, str, str]],
    right_pins: List[Tuple[str, str, str]],
    half_w: float = 10.16,
) -> str:
    """Create a clean rectangular IC or connector symbol on a 2.54 mm grid.
    Each pin tuple: (pin_num, pin_name, electrical_type).
    """
    n_rows = max(len(left_pins), len(right_pins), 1)
    pitch = 2.54
    half_h = max(2.54, math.ceil((n_rows * pitch) / 2.0 / 2.54) * 2.54 + 1.27)
    # Snap top pin y to 2.54 mm grid
    top_y = ((n_rows - 1) / 2.0) * pitch
    # Round to 2.54 multiple when even/odd handled neatly: use exact integer grid
    y_start = int(n_rows // 2) * pitch

    pin_lines = []
    for idx, (pnum, pname, ptype) in enumerate(left_pins):
        py = y_start - idx * pitch
        px = -(half_w + 2.54)
        pin_lines.append(
            f'      (pin {ptype} line (at {px:.2f} {py:.2f} 0) (length 2.54)\n'
            f'        (name "{pname}" (effects (font (size 1.15 1.15))))\n'
            f'        (number "{pnum}" (effects (font (size 1.15 1.15))))\n'
            f'      )'
        )
    for idx, (pnum, pname, ptype) in enumerate(right_pins):
        py = y_start - idx * pitch
        px = half_w + 2.54
        pin_lines.append(
            f'      (pin {ptype} line (at {px:.2f} {py:.2f} 180) (length 2.54)\n'
            f'        (name "{pname}" (effects (font (size 1.15 1.15))))\n'
            f'        (number "{pnum}" (effects (font (size 1.15 1.15))))\n'
            f'      )'
        )

    box_top = y_start + 2.54
    box_bot = y_start - (n_rows - 1) * pitch - 2.54

    return f"""  (symbol "{name}"
    (pin_names (offset 1.016))
    (exclude_from_sim no)
    (in_bom yes)
    (on_board yes)
{sym_prop("Reference", ref, -half_w, box_top + 1.5)}
{sym_prop("Value", name, 0, box_bot - 1.8)}
{sym_prop("Footprint", f"starship_avionics:{fp}", 0, box_bot - 4.0, hide=True)}
{sym_prop("Datasheet", "~", 0, 0, hide=True)}
    (symbol "{name}_0_1"
      (rectangle (start {-half_w:.2f} {box_top:.2f}) (end {half_w:.2f} {box_bot:.2f})
        (stroke (width 0.254) (type default)) (fill (type background))
      )
    )
    (symbol "{name}_1_1"
{chr(10).join(pin_lines)}
    )
  )"""


def generate_symbol_library() -> str:
    symbols: List[str] = []

    # Power symbols
    for pwr in ("+48V_A", "+48V_B", "+48V_BUS", "+5V", "+3V3", "+1V2"):
        symbols.append(make_power_symbol(pwr, is_gnd=False))
    symbols.append(make_power_symbol("GND", is_gnd=True))
    symbols.append(make_power_symbol("PWR_FLAG", is_flag=True))

    # Passives & Discretes
    symbols.append(make_2pin_passive("R", "R", "R_0805", "R"))
    symbols.append(make_2pin_passive("R_SHUNT", "R", "R_2512_Shunt", "R"))
    symbols.append(make_2pin_passive("C", "C", "C_0805", "C"))
    symbols.append(make_2pin_passive("L_PWR", "L", "L_SMD_10x10", "L"))
    symbols.append(make_2pin_passive("D_TVS", "D", "D_SMA_TVS", "D"))
    symbols.append(make_2pin_passive("LED", "D", "LED_0805", "D"))

    symbols.append(make_ic_symbol(
        "Q_NMOS", "Q", "SOT23_3",
        left_pins=[("1", "G", "input")],
        right_pins=[("2", "D", "passive"), ("3", "S", "passive")],
        half_w=5.08,
    ))

    # Mounting Hole (Chassis Ground Bond)
    symbols.append(make_ic_symbol(
        "MOUNT_M3", "H", "MountingHole_M3_Pad",
        left_pins=[("1", "GND", "passive")],
        right_pins=[],
        half_w=3.81,
    ))

    # Power ICs
    symbols.append(make_ic_symbol(
        "IDEAL_DIODE_OR", "U", "SOIC_8",
        left_pins=[
            ("1", "IN_A", "power_in"),
            ("2", "IN_B", "power_in"),
            ("3", "EN", "input"),
            ("4", "GND", "power_in"),
        ],
        right_pins=[
            ("8", "OUT", "power_out"),
            ("7", "VSNS", "output"),
            ("6", "FLT_N", "output"),
            ("5", "MODE", "input"),
        ],
        half_w=7.62,
    ))

    symbols.append(make_ic_symbol(
        "BUCK_48V_5V", "U", "SOIC_8",
        left_pins=[
            ("1", "VIN", "power_in"),
            ("2", "EN", "input"),
            ("3", "FB", "input"),
            ("4", "GND", "power_in"),
        ],
        right_pins=[
            ("8", "SW", "output"),
            ("7", "VOUT_S", "power_out"),
            ("6", "PGOOD", "output"),
            ("5", "BOOT", "passive"),
        ],
        half_w=7.62,
    ))

    symbols.append(make_ic_symbol(
        "LDO_REG", "U", "SOT23_6",
        left_pins=[
            ("1", "VIN", "power_in"),
            ("2", "EN", "input"),
            ("3", "GND", "power_in"),
        ],
        right_pins=[
            ("6", "VOUT", "power_out"),
            ("5", "PG", "output"),
            ("4", "BYP", "passive"),
        ],
        half_w=7.62,
    ))

    # PolarFire Voter FPGA (32-pin QFP functional breakout)
    symbols.append(make_ic_symbol(
        "POLARFIRE_VOTER", "U", "QFP_32_7x7_P0.8",
        left_pins=[
            ("1", "VDD_1V2_A", "power_in"),
            ("2", "VDD_1V2_B", "power_in"),
            ("3", "VDDIO_3V3_A", "power_in"),
            ("4", "VDDIO_3V3_B", "power_in"),
            ("5", "CLK_25M", "input"),
            ("6", "RST_N", "input"),
            ("7", "WD_KICK", "output"),
            ("8", "FAIL_SIL_EN", "output"),
            ("9", "SEP_ARM_IN", "input"),
            ("10", "SEP_VOTE_OUT", "output"),
            ("11", "JTAG_TCK", "input"),
            ("12", "JTAG_TMS", "input"),
            ("13", "JTAG_TDI", "input"),
            ("14", "JTAG_TDO", "output"),
            ("15", "GND_A", "power_in"),
            ("16", "GND_B", "power_in"),
        ],
        right_pins=[
            ("32", "CCDL_AB_TX", "output"),
            ("31", "CCDL_AB_RX", "input"),
            ("30", "CCDL_AC_TX", "output"),
            ("29", "CCDL_AC_RX", "input"),
            ("28", "ETH_A_TX", "output"),
            ("27", "ETH_A_RX", "input"),
            ("26", "ETH_B_TX", "output"),
            ("25", "ETH_B_RX", "input"),
            ("24", "CAN_A_TX", "output"),
            ("23", "CAN_A_RX", "input"),
            ("22", "CAN_B_TX", "output"),
            ("21", "CAN_B_RX", "input"),
            ("20", "LED_OK", "output"),
            ("19", "LED_FLT", "output"),
            ("18", "GND_C", "power_in"),
            ("17", "GND_D", "power_in"),
        ],
        half_w=12.70,
    ))

    # Isolated LVDS CCDL Transceiver
    symbols.append(make_ic_symbol(
        "LVDS_CCDL_XCVR", "U", "SOIC_12",
        left_pins=[
            ("1", "VDD", "power_in"),
            ("2", "TX_AB", "input"),
            ("3", "RX_AB", "output"),
            ("4", "TX_AC", "input"),
            ("5", "RX_AC", "output"),
            ("6", "GND", "power_in"),
        ],
        right_pins=[
            ("12", "VDD_ISO", "power_in"),
            ("11", "CCDL_AB_P", "bidirectional"),
            ("10", "CCDL_AB_N", "bidirectional"),
            ("9", "CCDL_AC_P", "bidirectional"),
            ("8", "CCDL_AC_N", "bidirectional"),
            ("7", "GND_ISO", "power_in"),
        ],
        half_w=10.16,
    ))

    # 1000BASE-T1 Automotive/Aero Ethernet PHY
    symbols.append(make_ic_symbol(
        "ETH_1000T1_PHY", "U", "SOIC_12",
        left_pins=[
            ("1", "VDD", "power_in"),
            ("2", "CLK_IN", "input"),
            ("3", "RST_N", "input"),
            ("4", "MII_TX", "input"),
            ("5", "MII_RX", "output"),
            ("6", "GND", "power_in"),
        ],
        right_pins=[
            ("12", "VDD_IO", "power_in"),
            ("11", "MDI_P", "bidirectional"),
            ("10", "MDI_N", "bidirectional"),
            ("9", "LINK_LED", "output"),
            ("8", "INT_N", "output"),
            ("7", "GND_A", "power_in"),
        ],
        half_w=10.16,
    ))

    # Galvanically Isolated CAN-FD 5 Mbps Transceiver
    symbols.append(make_ic_symbol(
        "CANFD_ISO_XCVR", "U", "SOIC_8W_ISO",
        left_pins=[
            ("1", "VCC1", "power_in"),
            ("2", "RXD", "output"),
            ("3", "TXD", "input"),
            ("4", "GND1", "power_in"),
        ],
        right_pins=[
            ("8", "VCC2", "power_in"),
            ("7", "CANH", "bidirectional"),
            ("6", "CANL", "bidirectional"),
            ("5", "GND2", "power_in"),
        ],
        half_w=8.89,
    ))

    # Window Watchdog & Oscillator
    symbols.append(make_ic_symbol(
        "WD_SUPERVISOR", "U", "SOT23_6",
        left_pins=[
            ("1", "VDD", "power_in"),
            ("2", "WDI", "input"),
            ("3", "GND", "power_in"),
        ],
        right_pins=[
            ("6", "RST_N", "output"),
            ("5", "WDO_N", "output"),
            ("4", "MR_N", "input"),
        ],
        half_w=7.62,
    ))

    symbols.append(make_ic_symbol(
        "OSC_25MHZ", "Y", "OSC_3225",
        left_pins=[
            ("1", "EN", "input"),
            ("2", "GND", "power_in"),
        ],
        right_pins=[
            ("4", "VDD", "power_in"),
            ("3", "OUT", "output"),
        ],
        half_w=6.35,
    ))

    # PDU Smart eFuse + Cortex-R52 RIO MCU + Cryo 24-bit ADC
    symbols.append(make_ic_symbol(
        "EFUSE_48V", "U", "SOIC_8",
        left_pins=[
            ("1", "VIN", "power_in"),
            ("2", "EN", "input"),
            ("3", "ISNS_P", "passive"),
            ("4", "GND", "power_in"),
        ],
        right_pins=[
            ("8", "VOUT", "passive"),
            ("7", "ISNS_N", "passive"),
            ("6", "FLT_N", "output"),
            ("5", "IMON", "output"),
        ],
        half_w=7.62,
    ))

    symbols.append(make_ic_symbol(
        "RIO_MCU_R52", "U", "QFP_32_7x7_P0.8",
        left_pins=[
            ("1", "VDD_A", "power_in"),
            ("2", "VDD_B", "power_in"),
            ("3", "CLK_25M", "input"),
            ("4", "RST_N", "input"),
            ("5", "EF1_EN", "output"),
            ("6", "EF2_EN", "output"),
            ("7", "EF3_EN", "output"),
            ("8", "EF4_EN", "output"),
            ("9", "EF1_FLT", "input"),
            ("10", "EF2_FLT", "input"),
            ("11", "EF3_FLT", "input"),
            ("12", "EF4_FLT", "input"),
            ("13", "EF1_IMON", "input"),
            ("14", "EF2_IMON", "input"),
            ("15", "GND_A", "power_in"),
            ("16", "GND_B", "power_in"),
        ],
        right_pins=[
            ("32", "EF3_IMON", "input"),
            ("31", "EF4_IMON", "input"),
            ("30", "SPI_SCK", "output"),
            ("29", "SPI_MOSI", "output"),
            ("28", "SPI_MISO", "input"),
            ("27", "SPI_CS_N", "output"),
            ("26", "CAN_A_TX", "output"),
            ("25", "CAN_A_RX", "input"),
            ("24", "CAN_B_TX", "output"),
            ("23", "CAN_B_RX", "input"),
            ("22", "OR_FLT", "input"),
            ("21", "LED_OK", "output"),
            ("20", "LED_FLT", "output"),
            ("19", "PG_IN", "input"),
            ("18", "GND_C", "power_in"),
            ("17", "GND_D", "power_in"),
        ],
        half_w=12.70,
    ))

    symbols.append(make_ic_symbol(
        "ADC_CRYO_24B", "U", "TSSOP_10",
        left_pins=[
            ("1", "AVDD", "power_in"),
            ("2", "AIN0_P", "input"),
            ("3", "AIN0_N", "input"),
            ("4", "AIN1_P", "input"),
            ("5", "GND", "power_in"),
        ],
        right_pins=[
            ("10", "AIN1_N", "input"),
            ("9", "SPI_SCK", "input"),
            ("8", "SPI_MOSI", "input"),
            ("7", "SPI_MISO", "output"),
            ("6", "SPI_CS_N", "input"),
        ],
        half_w=8.89,
    ))

    # Connectors (passive pins)
    for n, cname, fp in [
        (4, "CONN_1x04", "Conn_1x04_P2.54"),
        (4, "CONN_PWR_1x04", "Conn_Power_1x04_P5.08"),
        (6, "CONN_1x06", "Conn_1x06_P2.54"),
        (8, "CONN_1x08", "Conn_1x08_P2.54"),
    ]:
        pins = [(str(i + 1), f"P{i + 1}", "passive") for i in range(n)]
        symbols.append(make_ic_symbol(cname, "J", fp, left_pins=[], right_pins=pins, half_w=5.08))

    return (
        '(kicad_symbol_lib\n'
        '  (version 20241209)\n'
        '  (generator "starship_avionics_gen")\n'
        '  (generator_version "1.0")\n'
        + "\n".join(symbols)
        + "\n)\n"
    )


# =============================================================================
# 2. IPC-7351B / KLC FOOTPRINT LIBRARY GENERATOR (*.kicad_mod)
# =============================================================================

def fp_wrap(name: str, descr: str, pads: List[str], bw: float, bh: float, cw: float, ch: float, smd: bool = True) -> str:
    attr = "smd" if smd else "through_hole"
    hx, hy = bw / 2.0, bh / 2.0
    cx, cy = cw / 2.0, ch / 2.0
    # Silkscreen placed safely outside courtyard/pads (top & bottom horizontal ticks)
    sy = cy + 0.25
    ref_y = -(cy + 1.2)
    val_y = cy + 1.2
    pad_txt = "\n".join(pads)
    return f"""(footprint "{name}"
  (version 20241229)
  (generator "starship_avionics_gen")
  (generator_version "1.0")
  (layer "F.Cu")
  (descr "{descr}")
  (attr {attr})
  (property "Reference" "REF**" (at 0 {ref_y:.3f} 0) (layer "F.SilkS") (effects (font (size 1 1) (thickness 0.15))))
  (property "Value" "{name}" (at 0 {val_y:.3f} 0) (layer "F.Fab") (effects (font (size 1 1) (thickness 0.15))))
  (fp_rect (start {-hx:.3f} {-hy:.3f}) (end {hx:.3f} {hy:.3f}) (stroke (width 0.1) (type solid)) (fill none) (layer "F.Fab"))
  (fp_rect (start {-cx:.3f} {-cy:.3f}) (end {cx:.3f} {cy:.3f}) (stroke (width 0.05) (type solid)) (fill none) (layer "F.CrtYd"))
  (fp_line (start {-hx:.3f} {-sy:.3f}) (end {hx:.3f} {-sy:.3f}) (stroke (width 0.12) (type solid)) (layer "F.SilkS"))
  (fp_line (start {-hx:.3f} {sy:.3f}) (end {hx:.3f} {sy:.3f}) (stroke (width 0.12) (type solid)) (layer "F.SilkS"))
{pad_txt}
)
"""


def smd_pad(num: str, x: float, y: float, w: float, h: float) -> str:
    return f'  (pad "{num}" smd roundrect (at {x:.3f} {y:.3f}) (size {w:.3f} {h:.3f}) (layers "F.Cu" "F.Paste" "F.Mask") (roundrect_rratio 0.25))'


def tht_pad(num: str, x: float, y: float, d: float, drill: float, rect: bool = False) -> str:
    shape = "rect" if rect else "circle"
    return f'  (pad "{num}" thru_hole {shape} (at {x:.3f} {y:.3f}) (size {d:.3f} {d:.3f}) (drill {drill:.3f}) (layers "*.Cu" "*.Mask"))'


def make_soic(name: str, n_pins: int, pitch: float, row_span: float, pad_w: float, pad_h: float, body_w: float) -> str:
    half = n_pins // 2
    pads = []
    y0 = -((half - 1) * pitch) / 2.0
    for i in range(half):
        y = y0 + i * pitch
        pads.append(smd_pad(str(i + 1), -row_span / 2.0, y, pad_w, pad_h))
    for i in range(half):
        y = y0 + (half - 1 - i) * pitch
        pads.append(smd_pad(str(half + i + 1), row_span / 2.0, y, pad_w, pad_h))
    bh = (half - 1) * pitch + 1.4
    cw = row_span + pad_w + 0.6
    ch = max(bh, (half - 1) * pitch + pad_h) + 0.6
    return fp_wrap(name, f"{name} IPC-7351B", pads, body_w, bh, cw, ch, smd=True)


def make_qfp32() -> str:
    # 32-pin QFP 7x7 mm body, 0.8 mm pitch -> 8 pins per side
    pitch = 0.8
    span = 8.4  # pad center-to-center across package
    pw, ph = 1.45, 0.45
    pads = []
    off = -3.5 * pitch
    # Left 1..8 (top to bottom)
    for i in range(8):
        pads.append(smd_pad(str(i + 1), -span / 2.0, off + i * pitch, pw, ph))
    # Bottom 9..16 (left to right)
    for i in range(8):
        pads.append(smd_pad(str(9 + i), off + i * pitch, span / 2.0, ph, pw))
    # Right 17..24 (bottom to top)
    for i in range(8):
        pads.append(smd_pad(str(17 + i), span / 2.0, -off - i * pitch, pw, ph))
    # Top 25..32 (right to left)
    for i in range(8):
        pads.append(smd_pad(str(25 + i), -off - i * pitch, -span / 2.0, ph, pw))
    return fp_wrap("QFP_32_7x7_P0.8", "32-pin QFP 7x7mm 0.8mm pitch", pads, 7.0, 7.0, 10.6, 10.6, smd=True)


def make_tht_conn(name: str, n: int, pitch: float, pad_d: float, drill: float) -> str:
    pads = []
    y0 = -((n - 1) * pitch) / 2.0
    for i in range(n):
        pads.append(tht_pad(str(i + 1), 0.0, y0 + i * pitch, pad_d, drill, rect=(i == 0)))
    bw = pitch + 0.6
    bh = n * pitch + 0.6
    return fp_wrap(name, f"{n}-pin THT Header P={pitch}mm", pads, bw, bh, bw + 0.8, bh + 0.8, smd=False)


def generate_footprints() -> dict[str, str]:
    fps: dict[str, str] = {}
    # 0805 passives
    p_0805 = [smd_pad("1", -0.95, 0.0, 1.0, 1.3), smd_pad("2", 0.95, 0.0, 1.0, 1.3)]
    fps["R_0805"] = fp_wrap("R_0805", "0805 SMD Resistor", p_0805, 2.0, 1.25, 3.5, 1.9)
    fps["C_0805"] = fp_wrap("C_0805", "0805 SMD Capacitor", p_0805, 2.0, 1.25, 3.5, 1.9)
    fps["LED_0805"] = fp_wrap("LED_0805", "0805 SMD LED", p_0805, 2.0, 1.25, 3.5, 1.9)

    # 2512 Precision High-Current Shunt
    p_2512 = [smd_pad("1", -2.85, 0.0, 1.6, 3.2), smd_pad("2", 2.85, 0.0, 1.6, 3.2)]
    fps["R_2512_Shunt"] = fp_wrap("R_2512_Shunt", "2512 5mOhm Current Sense Shunt", p_2512, 6.4, 3.2, 8.0, 3.9)

    # 10x10 mm Power Inductor
    p_ind = [smd_pad("1", -4.2, 0.0, 2.8, 4.0), smd_pad("2", 4.2, 0.0, 2.8, 4.0)]
    fps["L_SMD_10x10"] = fp_wrap("L_SMD_10x10", "10x10mm Shielded Power Inductor", p_ind, 10.0, 10.0, 12.0, 10.8)

    # SMA TVS Diode
    p_sma = [smd_pad("1", -2.1, 0.0, 1.6, 1.8), smd_pad("2", 2.1, 0.0, 1.6, 1.8)]
    fps["D_SMA_TVS"] = fp_wrap("D_SMA_TVS", "SMA 600W TVS Diode", p_sma, 4.5, 2.6, 6.4, 3.2)

    # SOT23-3 & SOT23-6
    p_sot3 = [smd_pad("1", -1.1, -0.95, 1.0, 0.6), smd_pad("2", 1.1, 0.0, 1.0, 0.6), smd_pad("3", -1.1, 0.95, 1.0, 0.6)]
    fps["SOT23_3"] = fp_wrap("SOT23_3", "SOT-23-3 MOSFET", p_sot3, 1.4, 2.9, 3.8, 3.4)
    fps["SOT23_6"] = make_soic("SOT23_6", 6, 0.95, 2.6, 1.1, 0.55, 1.6)

    # SOIC & TSSOP & QFP
    fps["SOIC_8"] = make_soic("SOIC_8", 8, 1.27, 5.4, 1.55, 0.6, 3.9)
    fps["SOIC_8W_ISO"] = make_soic("SOIC_8W_ISO", 8, 1.27, 9.2, 1.8, 0.6, 7.5)
    fps["SOIC_12"] = make_soic("SOIC_12", 12, 1.27, 5.4, 1.55, 0.6, 3.9)
    fps["TSSOP_10"] = make_soic("TSSOP_10", 10, 0.65, 4.6, 1.25, 0.35, 3.0)
    fps["QFP_32_7x7_P0.8"] = make_qfp32()

    # 3225 Oscillator
    p_osc = [
        smd_pad("1", -1.1, 0.85, 1.0, 0.8),
        smd_pad("2", 1.1, 0.85, 1.0, 0.8),
        smd_pad("3", 1.1, -0.85, 1.0, 0.8),
        smd_pad("4", -1.1, -0.85, 1.0, 0.8),
    ]
    fps["OSC_3225"] = fp_wrap("OSC_3225", "3.2x2.5mm 25MHz CMOS Oscillator", p_osc, 3.2, 2.5, 4.0, 3.2)

    # Rugged THT Headers & Power Connectors
    fps["Conn_1x04_P2.54"] = make_tht_conn("Conn_1x04_P2.54", 4, 2.54, 1.7, 1.0)
    fps["Conn_1x06_P2.54"] = make_tht_conn("Conn_1x06_P2.54", 6, 2.54, 1.7, 1.0)
    fps["Conn_1x08_P2.54"] = make_tht_conn("Conn_1x08_P2.54", 8, 2.54, 1.7, 1.0)
    fps["Conn_Power_1x04_P5.08"] = make_tht_conn("Conn_Power_1x04_P5.08", 4, 5.08, 3.2, 1.8)

    # M3 Plated Mounting Hole (EMI Chassis Bond)
    fps["MountingHole_M3_Pad"] = fp_wrap(
        "MountingHole_M3_Pad", "M3 Plated Chassis Ground Mounting Hole",
        [tht_pad("1", 0.0, 0.0, 6.2, 3.2, rect=False)],
        6.2, 6.2, 7.0, 7.0, smd=False
    )
    return fps


def make_project_json(proj_name: str, copper_oz: int = 1) -> dict:
    """JLCPCB 4-layer standard service compliant KiCad project settings & netclasses."""
    return {
        "board": {
            "design_settings": {
                "defaults": {
                    "board_outline_line_width": 0.15,
                    "copper_line_width": 0.2,
                    "copper_text_size_h": 1.5,
                    "copper_text_size_v": 1.5,
                    "copper_text_thickness": 0.3,
                    "other_line_width": 0.15,
                    "silk_line_width": 0.12,
                    "silk_text_size_h": 1.0,
                    "silk_text_size_v": 1.0,
                    "silk_text_thickness": 0.15,
                },
                "rules": {
                    "min_clearance": 0.18,
                    "min_copper_edge_clearance": 0.5,
                    "min_hole_clearance": 0.25,
                    "min_hole_to_hole": 0.5,
                    "min_microvia_diameter": 0.2,
                    "min_microvia_drill": 0.1,
                    "min_resolved_spokes": 2,
                    "min_silk_clearance": 0.15,
                    "min_text_height": 0.8,
                    "min_text_thickness": 0.12,
                    "min_through_hole_diameter": 0.3,
                    "min_track_width": 0.15,
                    "min_via_annular_width": 0.15,
                    "min_via_diameter": 0.6,
                    "solder_mask_clearance": 0.05,
                    "solder_mask_min_width": 0.1,
                },
            }
        },
        "meta": {"filename": f"{proj_name}.kicad_pro", "version": 3},
        "net_settings": {
            "classes": [
                {
                    "bus_width": 12,
                    "clearance": 0.2,
                    "diff_pair_gap": 0.2,
                    "diff_pair_via_gap": 0.25,
                    "diff_pair_width": 0.2,
                    "line_style": 0,
                    "microvia_diameter": 0.3,
                    "microvia_drill": 0.1,
                    "name": "Default",
                    "pcb_color": "rgba(0, 0, 0, 0.000)",
                    "priority": 2147483647,
                    "schematic_color": "rgba(0, 0, 0, 0.000)",
                    "track_width": 0.25,
                    "via_diameter": 0.6,
                    "via_drill": 0.3,
                    "wire_width": 6,
                },
                {
                    "bus_width": 12,
                    "clearance": 0.30,
                    "diff_pair_gap": 0.25,
                    "diff_pair_via_gap": 0.25,
                    "diff_pair_width": 0.25,
                    "line_style": 0,
                    "microvia_diameter": 0.3,
                    "microvia_drill": 0.1,
                    "name": "Power_48V",
                    "pcb_color": "rgba(220, 60, 40, 0.800)",
                    "priority": 1,
                    "schematic_color": "rgba(0, 0, 0, 0.000)",
                    "track_width": 0.8 if copper_oz == 1 else 0.9,
                    "via_diameter": 0.8,
                    "via_drill": 0.4,
                    "wire_width": 8,
                },
                {
                    "bus_width": 12,
                    "clearance": 0.25,
                    "diff_pair_gap": 0.2,
                    "diff_pair_via_gap": 0.25,
                    "diff_pair_width": 0.2,
                    "line_style": 0,
                    "microvia_diameter": 0.3,
                    "microvia_drill": 0.1,
                    "name": "Power_LV",
                    "pcb_color": "rgba(240, 160, 30, 0.800)",
                    "priority": 2,
                    "schematic_color": "rgba(0, 0, 0, 0.000)",
                    "track_width": 0.5,
                    "via_diameter": 0.7,
                    "via_drill": 0.35,
                    "wire_width": 6,
                },
            ],
            "netclass_patterns": [
                {"netclass": "Power_48V", "pattern": "*48V*"},
                {"netclass": "Power_48V", "pattern": "*CH?_OUT*"},
                {"netclass": "Power_LV", "pattern": "+5V"},
                {"netclass": "Power_LV", "pattern": "+3V3"},
                {"netclass": "Power_LV", "pattern": "+1V2"},
                {"netclass": "Power_LV", "pattern": "GND"},
            ],
        },
        "schematic": {
            "legacy_lib_dir": "",
            "legacy_lib_list": [],
        },
    }


def install_libs(project_dir: Path, proj_name: str, copper_oz: int = 1) -> None:
    project_dir.mkdir(parents=True, exist_ok=True)
    (project_dir / "starship_avionics.kicad_sym").write_text(generate_symbol_library())

    fp_dir = project_dir / "starship_avionics.pretty"
    fp_dir.mkdir(exist_ok=True)
    for fp_name, content in generate_footprints().items():
        (fp_dir / f"{fp_name}.kicad_mod").write_text(content)

    (project_dir / "sym-lib-table").write_text(
        '(sym_lib_table\n'
        '  (version 7)\n'
        '  (lib (name "starship_avionics")(type "KiCad")(uri "${KIPRJMOD}/starship_avionics.kicad_sym")(options "")(descr "Starship Avionics Local Symbols"))\n'
        ')\n'
    )
    (project_dir / "fp-lib-table").write_text(
        '(fp_lib_table\n'
        '  (version 7)\n'
        '  (lib (name "starship_avionics")(type "KiCad")(uri "${KIPRJMOD}/starship_avionics.pretty")(options "")(descr "Starship Avionics Local Footprints"))\n'
        ')\n'
    )
    (project_dir / f"{proj_name}.kicad_pro").write_text(
        json.dumps(make_project_json(proj_name, copper_oz=copper_oz), indent=2) + "\n"
    )
    print(f"Installed self-contained KiCad libraries into {project_dir}")


def main() -> None:
    hw_root = Path(__file__).resolve().parent.parent
    install_libs(hw_root / "fcu_tmr_node", "starship_fcu_voter", copper_oz=1)
    install_libs(hw_root / "pdu_rio_node", "starship_pdu_rio", copper_oz=2)


if __name__ == "__main__":
    main()
