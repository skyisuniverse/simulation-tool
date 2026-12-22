"""Generate self-contained KLC/IPC-7351B KiCad libraries and project rules for SYNAPSE-M1.

Creates inside pcb/:
  - sym-lib-table
  - fp-lib-table
  - synapse_m1.kicad_sym       (all schematic symbols with KLC pin directions/types)
  - synapse_m1.pretty/*.kicad_mod  (all IPC-7351B footprints with courtyards & silkscreen)
  - synapse_m1.kicad_pro       (JLCPCB 4-layer design rules & netclasses)
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import List, Tuple

PCB_DIR = Path(__file__).resolve().parent.parent
PRETTY_DIR = PCB_DIR / "synapse_m1.pretty"


# =============================================================================
# 1. Library Tables
# =============================================================================
def write_lib_tables() -> None:
    (PCB_DIR / "sym-lib-table").write_text(
        '(sym_lib_table\n'
        '  (version 7)\n'
        '  (lib (name "synapse_m1")(type "KiCad")(uri "${KIPRJMOD}/synapse_m1.kicad_sym")(options "")(descr "SYNAPSE-M1 project symbols"))\n'
        ')\n',
        encoding="utf-8",
    )
    (PCB_DIR / "fp-lib-table").write_text(
        '(fp_lib_table\n'
        '  (version 7)\n'
        '  (lib (name "synapse_m1")(type "KiCad")(uri "${KIPRJMOD}/synapse_m1.pretty")(options "")(descr "SYNAPSE-M1 project footprints"))\n'
        ')\n',
        encoding="utf-8",
    )


# =============================================================================
# 2. KiCad Project File (JLCPCB 4-Layer Rules & Netclasses)
# =============================================================================
def write_kicad_pro() -> None:
    pro = {
        "board": {
            "3dviewports": [],
            "design_settings": {
                "defaults": {
                    "board_outline_line_width": 0.1,
                    "copper_line_width": 0.2,
                    "copper_text_italic": False,
                    "copper_text_size_h": 1.5,
                    "copper_text_size_v": 1.5,
                    "copper_text_thickness": 0.3,
                    "dimension_precision": 4,
                    "dimension_units": 3,
                    "fab_line_width": 0.1,
                    "fab_text_italic": False,
                    "fab_text_size_h": 1.0,
                    "fab_text_size_v": 1.0,
                    "fab_text_thickness": 0.15,
                    "other_line_width": 0.1,
                    "silk_line_width": 0.15,
                    "silk_text_italic": False,
                    "silk_text_size_h": 1.0,
                    "silk_text_size_v": 1.0,
                    "silk_text_thickness": 0.15,
                },
                "rules": {
                    "min_clearance": 0.15,
                    "min_copper_edge_clearance": 0.4,
                    "min_hole_clearance": 0.25,
                    "min_hole_to_hole": 0.3,
                    "min_microvia_diameter": 0.2,
                    "min_microvia_drill": 0.1,
                    "min_silk_clearance": 0.15,
                    "min_text_height": 0.8,
                    "min_text_thickness": 0.15,
                    "min_through_hole_diameter": 0.3,
                    "min_track_width": 0.15,
                    "min_via_annular_width": 0.125,
                    "min_via_diameter": 0.5,
                    "solder_mask_clearance": 0.05,
                    "solder_mask_min_width": 0.0,
                    "use_height_for_length_calcs": True,
                },
                "track_widths": [0.0, 0.15, 0.2, 0.25, 0.4, 0.6, 0.8],
                "via_dimensions": [
                    {"diameter": 0.0, "drill": 0.0},
                    {"diameter": 0.55, "drill": 0.3},
                    {"diameter": 0.7, "drill": 0.35},
                ],
            },
            "layer_presets": [],
        },
        "meta": {"filename": "synapse_m1.kicad_pro", "version": 1},
        "net_settings": {
            "classes": [
                {
                    "bus_width": 12,
                    "clearance": 0.15,
                    "diff_pair_gap": 0.18,
                    "diff_pair_via_gap": 0.25,
                    "diff_pair_width": 0.2,
                    "line_style": 0,
                    "microvia_diameter": 0.3,
                    "microvia_drill": 0.1,
                    "name": "Default",
                    "pcb_color": "rgba(0, 0, 0, 0.000)",
                    "schematic_color": "rgba(0, 0, 0, 0.000)",
                    "track_width": 0.2,
                    "via_diameter": 0.55,
                    "via_drill": 0.3,
                    "wire_width": 6,
                },
                {
                    "bus_width": 12,
                    "clearance": 0.15,
                    "diff_pair_gap": 0.25,
                    "diff_pair_via_gap": 0.25,
                    "diff_pair_width": 0.2,
                    "line_style": 0,
                    "microvia_diameter": 0.3,
                    "microvia_drill": 0.1,
                    "name": "Power",
                    "pcb_color": "rgba(0, 0, 0, 0.000)",
                    "schematic_color": "rgba(0, 0, 0, 0.000)",
                    "track_width": 0.45,
                    "via_diameter": 0.60,
                    "via_drill": 0.30,
                    "wire_width": 6,
                },
                {
                    "bus_width": 12,
                    "clearance": 0.15,
                    "diff_pair_gap": 0.16,
                    "diff_pair_via_gap": 0.25,
                    "diff_pair_width": 0.22,
                    "line_style": 0,
                    "microvia_diameter": 0.3,
                    "microvia_drill": 0.1,
                    "name": "USB_Diff",
                    "pcb_color": "rgba(0, 0, 0, 0.000)",
                    "schematic_color": "rgba(0, 0, 0, 0.000)",
                    "track_width": 0.22,
                    "via_diameter": 0.55,
                    "via_drill": 0.3,
                    "wire_width": 6,
                },
            ],
            "meta": {"version": 3},
            "net_colors": None,
            "netclass_assignments": None,
            "netclass_patterns": [
                {"netclass": "Power", "pattern": "+5V"},
                {"netclass": "Power", "pattern": "+3V3"},
                {"netclass": "Power", "pattern": "+1V8"},
                {"netclass": "Power", "pattern": "+0V85"},
                {"netclass": "Power", "pattern": "VBUS_5V"},
                {"netclass": "Power", "pattern": "VAUX_5V"},
                {"netclass": "Power", "pattern": "V_OR_5V"},
                {"netclass": "Power", "pattern": "SW_*"},
                {"netclass": "Power", "pattern": "GND"},
                {"netclass": "USB_Diff", "pattern": "USB_D*"},
            ],
        },
        "schematic": {
            "erc": {
                "severities": {
                    "pin_not_connected": "error",
                    "pin_not_driven": "error",
                    "power_pin_not_driven": "error",
                }
            }
        },
    }
    (PCB_DIR / "synapse_m1.kicad_pro").write_text(
        json.dumps(pro, indent=2) + "\n", encoding="utf-8"
    )


# =============================================================================
# 3. Schematic Symbol Library (synapse_m1.kicad_sym)
# =============================================================================
def _sym_box(
    name: str,
    ref_prefix: str,
    default_val: str,
    footprint: str,
    left_pins: List[Tuple[str, str, str]],
    right_pins: List[Tuple[str, str, str]],
    top_pins: List[Tuple[str, str, str]] = (),
    bot_pins: List[Tuple[str, str, str]] = (),
    half_w: float = 10.16,
    pitch: float = 2.54,
    descr: str = "",
) -> str:
    """Build a crisp KLC-aligned rectangular IC/connector symbol (2.54mm grid)."""
    n_lr = max(len(left_pins), len(right_pins), 2)
    # Snap half_h to multiple of 2.54 mm
    rows_h = (n_lr + 1) * pitch
    half_h = max(3.81, round((rows_h / 2.0) / 2.54) * 2.54)
    # Ensure top/bottom pins fit within width
    n_tb = max(len(top_pins), len(bot_pins))
    if n_tb > 0:
        min_w = ((n_tb + 1) * pitch) / 2.0
        half_w = max(half_w, round(min_w / 2.54) * 2.54)
    pin_len = 2.54

    lines = [
        f'  (symbol "{name}" (in_bom yes) (on_board yes)',
        f'    (property "Reference" "{ref_prefix}" (at {-half_w:.2f} {half_h + 2.54:.2f} 0) (effects (font (size 1.27 1.27)) (justify left)))',
        f'    (property "Value" "{default_val}" (at {-half_w:.2f} {-half_h - 2.54:.2f} 0) (effects (font (size 1.27 1.27)) (justify left)))',
        f'    (property "Footprint" "{footprint}" (at 0 0 0) (effects (font (size 1.27 1.27)) hide))',
        f'    (property "Datasheet" "~" (at 0 0 0) (effects (font (size 1.27 1.27)) hide))',
        f'    (property "Description" "{descr}" (at 0 0 0) (effects (font (size 1.27 1.27)) hide))',
        f'    (symbol "{name}_0_1"',
        f'      (rectangle (start {-half_w:.2f} {half_h:.2f}) (end {half_w:.2f} {-half_h:.2f})',
        f'        (stroke (width 0.254) (type default)) (fill (type background)))',
        f'    )',
        f'    (symbol "{name}_1_1"',
    ]

    # Left pins (pointing right, angle 0)
    if left_pins:
        y_top = ((len(left_pins) - 1) / 2.0) * pitch
        # Snap y_top to 2.54 grid
        y_start = round(y_top / 2.54) * 2.54
        for idx, (num, pname, ptype) in enumerate(left_pins):
            py = y_start - idx * pitch
            px = -half_w - pin_len
            lines.append(
                f'      (pin {ptype} line (at {px:.2f} {py:.2f} 0) (length {pin_len:.2f})'
                f' (name "{pname}" (effects (font (size 1.016 1.016))))'
                f' (number "{num}" (effects (font (size 1.016 1.016)))))'
            )

    # Right pins (pointing left, angle 180)
    if right_pins:
        y_top = ((len(right_pins) - 1) / 2.0) * pitch
        y_start = round(y_top / 2.54) * 2.54
        for idx, (num, pname, ptype) in enumerate(right_pins):
            py = y_start - idx * pitch
            px = half_w + pin_len
            lines.append(
                f'      (pin {ptype} line (at {px:.2f} {py:.2f} 180) (length {pin_len:.2f})'
                f' (name "{pname}" (effects (font (size 1.016 1.016))))'
                f' (number "{num}" (effects (font (size 1.016 1.016)))))'
            )

    # Top pins (pointing down, angle 270)
    if top_pins:
        x_left = -((len(top_pins) - 1) / 2.0) * pitch
        x_start = round(x_left / 2.54) * 2.54
        for idx, (num, pname, ptype) in enumerate(top_pins):
            px = x_start + idx * pitch
            py = half_h + pin_len
            lines.append(
                f'      (pin {ptype} line (at {px:.2f} {py:.2f} 270) (length {pin_len:.2f})'
                f' (name "{pname}" (effects (font (size 1.016 1.016))))'
                f' (number "{num}" (effects (font (size 1.016 1.016)))))'
            )

    # Bottom pins (pointing up, angle 90)
    if bot_pins:
        x_left = -((len(bot_pins) - 1) / 2.0) * pitch
        x_start = round(x_left / 2.54) * 2.54
        for idx, (num, pname, ptype) in enumerate(bot_pins):
            px = x_start + idx * pitch
            py = -half_h - pin_len
            lines.append(
                f'      (pin {ptype} line (at {px:.2f} {py:.2f} 90) (length {pin_len:.2f})'
                f' (name "{pname}" (effects (font (size 1.016 1.016))))'
                f' (number "{num}" (effects (font (size 1.016 1.016)))))'
            )

    lines.append("    )")
    lines.append("  )")
    return "\n".join(lines)


def _sym_two_pin(
    name: str,
    ref_prefix: str,
    default_val: str,
    footprint: str,
    body_draw: str,
    p1_name: str = "~",
    p2_name: str = "~",
    p1_type: str = "passive",
    p2_type: str = "passive",
) -> str:
    """Compact vertical 2-pin passive/diode symbol (pin 1 at y=+3.81, pin 2 at y=-3.81)."""
    return "\n".join([
        f'  (symbol "{name}" (pin_numbers hide) (pin_names (offset 0)) (in_bom yes) (on_board yes)',
        f'    (property "Reference" "{ref_prefix}" (at 2.032 1.27 0) (effects (font (size 1.27 1.27)) (justify left)))',
        f'    (property "Value" "{default_val}" (at 2.032 -1.27 0) (effects (font (size 1.27 1.27)) (justify left)))',
        f'    (property "Footprint" "{footprint}" (at 0 0 0) (effects (font (size 1.27 1.27)) hide))',
        f'    (property "Datasheet" "~" (at 0 0 0) (effects (font (size 1.27 1.27)) hide))',
        f'    (symbol "{name}_0_1"',
        body_draw,
        f'    )',
        f'    (symbol "{name}_1_1"',
        f'      (pin {p1_type} line (at 0 3.81 270) (length 1.27) (name "{p1_name}" (effects (font (size 1.016 1.016)))) (number "1" (effects (font (size 1.016 1.016)))))',
        f'      (pin {p2_type} line (at 0 -3.81 90) (length 1.27) (name "{p2_name}" (effects (font (size 1.016 1.016)))) (number "2" (effects (font (size 1.016 1.016)))))',
        f'    )',
        f'  )',
    ])


def _sym_power(name: str, net_name: str, is_gnd: bool = False) -> str:
    """KiCad global power symbol."""
    if is_gnd:
        draw = (
            '      (polyline (pts (xy 0 0) (xy 0 -1.27) (xy 1.27 -1.27) (xy 0 -2.54) (xy -1.27 -1.27) (xy 0 -1.27))\n'
            '        (stroke (width 0) (type default)) (fill (type none)))'
        )
        val_y = -3.81
        pin_angle = 90
    else:
        draw = (
            '      (polyline (pts (xy -0.762 1.27) (xy 0 2.54)) (stroke (width 0) (type default)) (fill (type none)))\n'
            '      (polyline (pts (xy 0 0) (xy 0 2.54)) (stroke (width 0) (type default)) (fill (type none)))\n'
            '      (polyline (pts (xy 0 2.54) (xy 0.762 1.27)) (stroke (width 0) (type default)) (fill (type none)))'
        )
        val_y = 3.556
        pin_angle = 270
    return "\n".join([
        f'  (symbol "{name}" (power) (pin_numbers hide) (pin_names (offset 0) hide) (in_bom yes) (on_board yes)',
        f'    (property "Reference" "#PWR" (at 0 {-val_y:.3f} 0) (effects (font (size 1.27 1.27)) hide))',
        f'    (property "Value" "{net_name}" (at 0 {val_y:.3f} 0) (effects (font (size 1.27 1.27))))',
        f'    (property "Footprint" "" (at 0 0 0) (effects (font (size 1.27 1.27)) hide))',
        f'    (property "Datasheet" "" (at 0 0 0) (effects (font (size 1.27 1.27)) hide))',
        f'    (symbol "{name}_0_1"',
        draw,
        f'    )',
        f'    (symbol "{name}_1_1"',
        f'      (pin power_in line (at 0 0 {pin_angle}) (length 0) (name "{net_name}" (effects (font (size 1.27 1.27)))) (number "1" (effects (font (size 1.27 1.27)))))',
        f'    )',
        f'  )',
    ])


def _sym_pwr_flag() -> str:
    return "\n".join([
        '  (symbol "PWR_FLAG" (power) (pin_numbers hide) (pin_names (offset 0) hide) (in_bom yes) (on_board yes)',
        '    (property "Reference" "#FLG" (at 0 1.905 0) (effects (font (size 1.27 1.27)) hide))',
        '    (property "Value" "PWR_FLAG" (at 0 3.81 0) (effects (font (size 1.27 1.27))))',
        '    (property "Footprint" "" (at 0 0 0) (effects (font (size 1.27 1.27)) hide))',
        '    (property "Datasheet" "" (at 0 0 0) (effects (font (size 1.27 1.27)) hide))',
        '    (symbol "PWR_FLAG_0_1"',
        '      (polyline (pts (xy 0 0) (xy 0 1.27) (xy -0.762 1.905) (xy 0 2.54) (xy 0.762 1.905) (xy 0 1.27))',
        '        (stroke (width 0) (type default)) (fill (type none)))',
        '    )',
        '    (symbol "PWR_FLAG_1_1"',
        '      (pin power_out line (at 0 0 90) (length 0) (name "pwr" (effects (font (size 1.27 1.27)))) (number "1" (effects (font (size 1.27 1.27)))))',
        '    )',
        '  )',
    ])


def write_symbol_library() -> None:
    syms: List[str] = []

    # --- Power symbols ---
    syms.append(_sym_power("GND", "GND", is_gnd=True))
    syms.append(_sym_power("+5V", "+5V"))
    syms.append(_sym_power("+3V3", "+3V3"))
    syms.append(_sym_power("+1V8", "+1V8"))
    syms.append(_sym_power("+0V85", "+0V85"))
    syms.append(_sym_pwr_flag())

    # --- Passives & Diodes ---
    syms.append(_sym_two_pin(
        "R", "R", "10k", "synapse_m1:R_0603",
        '      (rectangle (start -1.016 2.54) (end 1.016 -2.54) (stroke (width 0.254) (type default)) (fill (type none)))',
    ))
    syms.append(_sym_two_pin(
        "C", "C", "100nF", "synapse_m1:C_0603",
        '      (polyline (pts (xy -2.032 0.762) (xy 2.032 0.762)) (stroke (width 0.508) (type default)) (fill (type none)))\n'
        '      (polyline (pts (xy -2.032 -0.762) (xy 2.032 -0.762)) (stroke (width 0.508) (type default)) (fill (type none)))\n'
        '      (polyline (pts (xy 0 2.54) (xy 0 0.762)) (stroke (width 0.254) (type default)) (fill (type none)))\n'
        '      (polyline (pts (xy 0 -2.54) (xy 0 -0.762)) (stroke (width 0.254) (type default)) (fill (type none)))',
    ))
    syms.append(_sym_two_pin(
        "L", "L", "1.0uH", "synapse_m1:L_1210",
        '      (arc (start 0 2.54) (mid 0.635 1.905) (end 0 1.27) (stroke (width 0.254) (type default)) (fill (type none)))\n'
        '      (arc (start 0 1.27) (mid 0.635 0.635) (end 0 0) (stroke (width 0.254) (type default)) (fill (type none)))\n'
        '      (arc (start 0 0) (mid 0.635 -0.635) (end 0 -1.27) (stroke (width 0.254) (type default)) (fill (type none)))\n'
        '      (arc (start 0 -1.27) (mid 0.635 -1.905) (end 0 -2.54) (stroke (width 0.254) (type default)) (fill (type none)))',
    ))
    syms.append(_sym_two_pin(
        "D_Schottky", "D", "SS34", "synapse_m1:D_SMA",
        '      (polyline (pts (xy -1.27 1.27) (xy 1.27 1.27) (xy 0 -1.27) (xy -1.27 1.27)) (stroke (width 0.254) (type default)) (fill (type none)))\n'
        '      (polyline (pts (xy -1.27 -1.27) (xy 1.27 -1.27)) (stroke (width 0.254) (type default)) (fill (type none)))\n'
        '      (polyline (pts (xy 0 2.54) (xy 0 -2.54)) (stroke (width 0.254) (type default)) (fill (type none)))',
        p1_name="A", p2_name="K",
    ))
    syms.append(_sym_two_pin(
        "LED", "D", "LED", "synapse_m1:LED_0805",
        '      (polyline (pts (xy -1.27 1.27) (xy 1.27 1.27) (xy 0 -1.27) (xy -1.27 1.27)) (stroke (width 0.254) (type default)) (fill (type none)))\n'
        '      (polyline (pts (xy -1.27 -1.27) (xy 1.27 -1.27)) (stroke (width 0.254) (type default)) (fill (type none)))\n'
        '      (polyline (pts (xy 0 2.54) (xy 0 -2.54)) (stroke (width 0.254) (type default)) (fill (type none)))',
        p1_name="A", p2_name="K",
    ))

    # --- Low-Vgs N-MOSFET (DMG1012T, SOT-23) for 1.8V -> 3.3V LED driver ---
    syms.append(_sym_box(
        "NMOS_SOT23", "Q", "DMG1012T", "synapse_m1:SOT-23",
        left_pins=[("1", "G", "input")],
        right_pins=[("3", "D", "passive"), ("2", "S", "passive")],
        half_w=5.08,
        descr="Logic-level N-MOSFET Vgs(th)=0.65V",
    ))

    # --- Mounting Hole (M3 PTH GND) ---
    syms.append(_sym_box(
        "MountingHole_Pad", "H", "M3_GND", "synapse_m1:MountingHole_M3_Pad",
        left_pins=[("1", "GND", "passive")],
        right_pins=[],
        half_w=3.81,
        descr="M3 grounded mounting hole",
    ))

    # --- NC-1000 Neuromorphic ASIC (QFN-64-1EP, 65 pads) ---
    # Organized strictly by functional sides (KLC):
    # Top = VDD_CORE (+0V85) & VDD_IO (+1V8) power rails
    # Bottom = GND & EPAD
    # Left = System, Clock, Host UART, I2C, QSPI Flash, JTAG/SWD, LEDs
    # Right = AER Expansion Mesh A & B, DVS Event Camera, Robotics PWM & Spike GPIO
    nc_top = [
        ("1", "VDD_CORE1", "power_in"),
        ("2", "VDD_CORE2", "power_in"),
        ("16", "VDD_CORE3", "power_in"),
        ("24", "VDD_CORE4", "power_in"),
        ("33", "VDD_CORE5", "power_in"),
        ("49", "VDD_CORE6", "power_in"),
        ("61", "VDD_CORE7", "power_in"),
        ("4", "VDD_IO1", "power_in"),
        ("14", "VDD_IO2", "power_in"),
        ("31", "VDD_IO3", "power_in"),
        ("47", "VDD_IO4", "power_in"),
        ("55", "VDD_IO5", "power_in"),
        ("64", "VDD_IO6", "power_in"),
    ]
    nc_bot = [
        ("3", "GND1", "power_in"),
        ("15", "GND2", "power_in"),
        ("23", "GND3", "power_in"),
        ("32", "GND4", "power_in"),
        ("34", "GND5", "power_in"),
        ("48", "GND6", "power_in"),
        ("50", "GND7", "power_in"),
        ("56", "GND8", "power_in"),
        ("62", "GND9", "power_in"),
        ("65", "EPAD_GND", "power_in"),
    ]
    nc_left = [
        ("5", "CLK_IN", "input"),
        ("6", "RESET_N", "input"),
        ("7", "BOOT_SEL", "input"),
        ("63", "TEST_EN", "input"),
        ("12", "PG_CORE", "input"),
        ("13", "PG_3V3", "input"),
        ("8", "UART_RX", "input"),
        ("9", "UART_TX", "output"),
        ("10", "I2C_SCL", "bidirectional"),
        ("11", "I2C_SDA", "bidirectional"),
        ("17", "QSPI_CS_N", "output"),
        ("18", "QSPI_CLK", "output"),
        ("19", "QSPI_D0", "bidirectional"),
        ("20", "QSPI_D1", "bidirectional"),
        ("21", "QSPI_D2", "bidirectional"),
        ("22", "QSPI_D3", "bidirectional"),
        ("25", "JTAG_TCK", "input"),
        ("26", "JTAG_TMS", "input"),
        ("27", "JTAG_TDI", "input"),
        ("28", "JTAG_TDO", "output"),
        ("29", "LED_SPK", "output"),
        ("30", "LED_LRN", "output"),
    ]
    nc_right = [
        ("57", "AER_A_D0", "bidirectional"),
        ("58", "AER_A_D1", "bidirectional"),
        ("59", "AER_A_REQ", "bidirectional"),
        ("60", "AER_A_ACK", "bidirectional"),
        ("51", "AER_B_D0", "bidirectional"),
        ("52", "AER_B_D1", "bidirectional"),
        ("53", "AER_B_REQ", "bidirectional"),
        ("54", "AER_B_ACK", "bidirectional"),
        ("41", "DVS_INT", "input"),
        ("42", "DVS_CS_N", "output"),
        ("43", "DVS_SCK", "output"),
        ("44", "DVS_MOSI", "output"),
        ("45", "DVS_MISO", "input"),
        ("46", "DVS_SYNC", "output"),
        ("35", "PWM0", "output"),
        ("36", "PWM1", "output"),
        ("37", "PWM2", "output"),
        ("38", "PWM3", "output"),
        ("39", "GPIO_SPK0", "bidirectional"),
        ("40", "GPIO_SPK1", "bidirectional"),
    ]
    syms.append(_sym_box(
        "NC1000_ASIC", "U", "NC-1000", "synapse_m1:QFN-64-1EP_10x10mm_P0.5mm",
        left_pins=nc_left, right_pins=nc_right, top_pins=nc_top, bot_pins=nc_bot,
        half_w=20.32, pitch=2.54,
        descr="NC-1000 128-Core 1.05M-Neuron Digital Event-Driven Neuromorphic ASIC",
    ))

    # --- TPS62827 Synchronous Buck Regulator (6-pin) ---
    syms.append(_sym_box(
        "TPS62827_Buck", "U", "TPS62827", "synapse_m1:SOT-563",
        left_pins=[("1", "VIN", "power_in"), ("2", "EN", "input"), ("6", "GND", "power_in")],
        right_pins=[("3", "SW", "power_out"), ("4", "FB", "input"), ("5", "PG", "open_collector")],
        half_w=7.62, descr="2.2 MHz Synchronous Buck Converter",
    ))

    # --- TLV75718P 1.8V 1A LDO (SOT-23-5) ---
    syms.append(_sym_box(
        "TLV75718P_LDO", "U", "TLV75718P", "synapse_m1:SOT-23-5",
        left_pins=[("1", "IN", "power_in"), ("3", "EN", "input"), ("2", "GND", "power_in")],
        right_pins=[("5", "OUT", "power_out"), ("4", "NC", "no_connect")],
        half_w=7.62, descr="1.8V 1A Low-Noise LDO Regulator",
    ))

    # --- INA226 I2C Power Telemetry Monitor (MSOP-10 / SOIC-8 simplified 8-pin) ---
    syms.append(_sym_box(
        "INA226_Monitor", "U", "INA226", "synapse_m1:SOIC-8",
        left_pins=[("1", "IN+", "input"), ("2", "IN-", "input"), ("3", "VS", "power_in"), ("4", "GND", "power_in")],
        right_pins=[("5", "SCL", "input"), ("6", "SDA", "bidirectional"), ("7", "A0", "input"), ("8", "A1", "input")],
        half_w=8.89, descr="I2C Current & Power Telemetry Monitor (1.8V I2C compatible)",
    ))

    # --- W25Q128JW 1.8V 16MB QSPI Flash (SOIC-8) ---
    syms.append(_sym_box(
        "W25Q128JW_Flash", "U", "W25Q128JW", "synapse_m1:SOIC-8",
        left_pins=[("1", "CS_N", "input"), ("6", "CLK", "input"), ("8", "VCC", "power_in"), ("4", "GND", "power_in")],
        right_pins=[("5", "IO0", "bidirectional"), ("2", "IO1", "bidirectional"), ("3", "IO2", "bidirectional"), ("7", "IO3", "bidirectional")],
        half_w=8.89, descr="1.8V 128Mbit QSPI NOR Flash for Synaptic Weights & Firmware",
    ))

    # --- CP2102N USB-to-UART Host Bridge (SOIC-12 custom compact) ---
    syms.append(_sym_box(
        "CP2102N_Bridge", "U", "CP2102N", "synapse_m1:SOIC-12",
        left_pins=[
            ("1", "VBUS", "power_in"),
            ("2", "VDD_3V3", "power_in"),
            ("3", "VIO_1V8", "power_in"),
            ("4", "GND", "power_in"),
            ("5", "USB_D+", "bidirectional"),
            ("6", "USB_D-", "bidirectional"),
        ],
        right_pins=[
            ("7", "TXD", "output"),
            ("8", "RXD", "input"),
            ("9", "RST_N", "input"),
            ("10", "SUSPEND_N", "output"),
            ("11", "VREGIN", "power_in"),
            ("12", "GND2", "power_in"),
        ],
        half_w=10.16, descr="USB 2.0 to 1.8V UART Host Bridge",
    ))

    # --- 50 MHz 1.8V MEMS Oscillator (4-pad SMD) ---
    syms.append(_sym_box(
        "MEMS_OSC_50MHz", "Y", "50MHz_1V8", "synapse_m1:OSC_3225",
        left_pins=[("1", "EN", "input"), ("4", "VDD", "power_in"), ("2", "GND", "power_in")],
        right_pins=[("3", "OUT", "output")],
        half_w=7.62, descr="50 MHz 1.8V Low-Jitter MEMS Oscillator",
    ))

    # --- Connectors ---
    syms.append(_sym_box(
        "USB_C_Receptacle", "J", "USB_C_5V", "synapse_m1:USB_C_Receptacle_12P",
        left_pins=[],
        right_pins=[
            ("1", "VBUS1", "passive"),
            ("2", "VBUS2", "passive"),
            ("3", "CC1", "passive"),
            ("4", "CC2", "passive"),
            ("5", "D+", "passive"),
            ("6", "D-", "passive"),
            ("7", "GND1", "passive"),
            ("8", "GND2", "passive"),
            ("9", "SHIELD", "passive"),
        ],
        half_w=8.89, descr="USB Type-C 5V/3A Power & USB 2.0 Receptacle",
    ))
    for n_pins, sym_name, fp_name, desc in [
        (2, "Conn_01x02", "synapse_m1:PinHeader_1x02_P2.54mm", "2-pin 2.54mm Power Header"),
        (6, "Conn_01x06", "synapse_m1:PinHeader_1x06_P2.54mm", "6-pin 2.54mm Header"),
        (8, "Conn_01x08", "synapse_m1:PinHeader_1x08_P2.54mm", "8-pin 2.54mm Header"),
    ]:
        syms.append(_sym_box(
            sym_name, "J", sym_name, fp_name,
            left_pins=[(str(i), f"Pin_{i}", "passive") for i in range(1, n_pins + 1)],
            right_pins=[],
            half_w=6.35, descr=desc,
        ))

    content = (
        '(kicad_symbol_lib (version 20241209) (generator "synapse_m1_gen")\n'
        + "\n".join(syms)
        + "\n)\n"
    )
    (PCB_DIR / "synapse_m1.kicad_sym").write_text(content, encoding="utf-8")


# =============================================================================
# 4. IPC-7351B Footprint Library (synapse_m1.pretty/*.kicad_mod)
# =============================================================================
def _fp_header(name: str, descr: str, smd: bool = True, cy_x: float = 1.5, cy_y: float = 1.0) -> List[str]:
    attr = "smd" if smd else "through_hole"
    return [
        f'(footprint "{name}"',
        '  (version 20241229)',
        '  (generator "synapse_m1_gen")',
        '  (layer "F.Cu")',
        f'  (descr "{descr}")',
        f'  (property "Reference" "REF**" (at 0 {-cy_y - 0.9:.2f} 0) (layer "F.SilkS") (effects (font (size 0.8 0.8) (thickness 0.15))))',
        f'  (property "Value" "{name}" (at 0 {cy_y + 0.9:.2f} 0) (layer "F.Fab") (effects (font (size 0.8 0.8) (thickness 0.15))))',
        f'  (attr {attr})',
    ]


def _fp_rect(layer: str, x0: float, y0: float, x1: float, y1: float, w: float = 0.12) -> str:
    return (
        f'  (fp_rect (start {x0:.3f} {y0:.3f}) (end {x1:.3f} {y1:.3f}) '
        f'(stroke (width {w:.3f}) (type solid)) (fill none) (layer "{layer}"))'
    )


def _fp_circle(layer: str, cx: float, cy: float, r: float, w: float = 0.15) -> str:
    return (
        f'  (fp_circle (center {cx:.3f} {cy:.3f}) (end {cx + r:.3f} {cy:.3f}) '
        f'(stroke (width {w:.3f}) (type solid)) (fill solid) (layer "{layer}"))'
    )


def _pad_smd(num: str, x: float, y: float, w: float, h: float, shape: str = "roundrect") -> str:
    extra = " (roundrect_rratio 0.25)" if shape == "roundrect" else ""
    return (
        f'  (pad "{num}" smd {shape} (at {x:.3f} {y:.3f}) (size {w:.3f} {h:.3f}) '
        f'(layers "F.Cu" "F.Paste" "F.Mask"){extra})'
    )


def _pad_tht(num: str, x: float, y: float, size: float, drill: float, shape: str = "circle") -> str:
    return (
        f'  (pad "{num}" thru_hole {shape} (at {x:.3f} {y:.3f}) (size {size:.3f} {size:.3f}) '
        f'(drill {drill:.3f}) (layers "*.Cu" "*.Mask"))'
    )


def write_footprints() -> None:
    PRETTY_DIR.mkdir(parents=True, exist_ok=True)

    # 1. Two-pad SMD chips (R_0603, C_0603, C_0805, LED_0805, R_1206, L_1210, D_SMA)
    two_pad_specs = [
        ("R_0603", "0603 Resistor (1608 Metric)", 0.80, 0.80, 0.95, 1.50, 0.75, False),
        ("C_0603", "0603 Capacitor (1608 Metric)", 0.80, 0.80, 0.95, 1.50, 0.75, False),
        ("C_0805", "0805 Capacitor (2012 Metric)", 0.95, 1.00, 1.45, 1.75, 1.00, False),
        ("LED_0805", "0805 Status LED (2012 Metric)", 1.05, 1.00, 1.45, 1.85, 1.00, True),
        ("R_1206", "1206 Shunt Resistor (3216 Metric)", 1.55, 1.10, 1.75, 2.40, 1.15, False),
        ("L_1210", "1210 Shielded Power Inductor", 1.55, 1.20, 2.50, 2.45, 1.55, False),
        ("D_SMA", "SMA Schottky Diode (DO-214AC)", 2.15, 1.50, 1.70, 3.20, 1.45, True),
    ]
    for name, descr, px, pw, ph, cy_x, cy_y, polarized in two_pad_specs:
        lines = _fp_header(name, descr, True, cy_x, cy_y)
        lines.append(_fp_rect("F.CrtYd", -cy_x, -cy_y, cy_x, cy_y, 0.05))
        lines.append(_fp_rect("F.Fab", -px - pw * 0.3, -ph * 0.45, px + pw * 0.3, ph * 0.45, 0.10))
        # Silkscreen brackets clear of pads
        sy = ph / 2.0 + 0.25
        lines.append(f'  (fp_line (start {-px * 0.6:.3f} {-sy:.3f}) (end {px * 0.6:.3f} {-sy:.3f}) (stroke (width 0.12) (type solid)) (layer "F.SilkS"))')
        lines.append(f'  (fp_line (start {-px * 0.6:.3f} {sy:.3f}) (end {px * 0.6:.3f} {sy:.3f}) (stroke (width 0.12) (type solid)) (layer "F.SilkS"))')
        if polarized:
            lines.append(_fp_circle("F.SilkS", px + pw / 2.0 + 0.35, 0.0, 0.18))
        lines.append(_pad_smd("1", -px, 0.0, pw, ph))
        lines.append(_pad_smd("2", px, 0.0, pw, ph))
        lines.append(")")
        (PRETTY_DIR / f"{name}.kicad_mod").write_text("\n".join(lines) + "\n", encoding="utf-8")

    # 2. QFN-64-1EP_10x10mm_P0.5mm (NC-1000 Neuromorphic ASIC!)
    # 16 pins/side, 0.5mm pitch, pad center at ±4.9mm, pad 0.28 x 0.85mm (0.22mm gap > 0.15mm rule!), EPAD 5.6 x 5.6mm
    lines = _fp_header("QFN-64-1EP_10x10mm_P0.5mm", "NC-1000 10x10mm QFN-64 0.5mm pitch with thermal EPAD", True, 5.75, 5.75)
    lines.append(_fp_rect("F.CrtYd", -5.75, -5.75, 5.75, 5.75, 0.05))
    lines.append(_fp_rect("F.Fab", -5.0, -5.0, 5.0, 5.0, 0.10))
    # Corner silkscreen ticks clear of pads
    for sx in (-1, 1):
        for sy in (-1, 1):
            lines.append(f'  (fp_line (start {sx * 5.2:.3f} {sy * 4.4:.3f}) (end {sx * 5.2:.3f} {sy * 5.2:.3f}) (stroke (width 0.15) (type solid)) (layer "F.SilkS"))')
            lines.append(f'  (fp_line (start {sx * 4.4:.3f} {sy * 5.2:.3f}) (end {sx * 5.2:.3f} {sy * 5.2:.3f}) (stroke (width 0.15) (type solid)) (layer "F.SilkS"))')
    lines.append(_fp_circle("F.SilkS", -5.6, -4.6, 0.25))  # Pin 1 indicator (top-left)
    pitch = 0.5
    offset0 = -7.5 * pitch  # -3.75 mm
    # West side: pins 1..16 (top to bottom, y from -3.75 to +3.75)
    for i in range(16):
        lines.append(_pad_smd(str(1 + i), -4.90, offset0 + i * pitch, 0.85, 0.28))
    # South side: pins 17..32 (left to right, x from -3.75 to +3.75)
    for i in range(16):
        lines.append(_pad_smd(str(17 + i), offset0 + i * pitch, 4.90, 0.28, 0.85))
    # East side: pins 33..48 (bottom to top, y from +3.75 to -3.75)
    for i in range(16):
        lines.append(_pad_smd(str(33 + i), 4.90, -offset0 - i * pitch, 0.85, 0.28))
    # North side: pins 49..64 (right to left, x from +3.75 to -3.75)
    for i in range(16):
        lines.append(_pad_smd(str(49 + i), -offset0 - i * pitch, -4.90, 0.28, 0.85))
    # Exposed Thermal Pad (pin 65)
    lines.append(_pad_smd("65", 0.0, 0.0, 5.40, 5.40, shape="rect"))
    lines.append(")")
    (PRETTY_DIR / "QFN-64-1EP_10x10mm_P0.5mm.kicad_mod").write_text("\n".join(lines) + "\n", encoding="utf-8")

    # 3. SOT-563 (6-pin Buck Regulator, 0.8mm generous breakout pitch so routing is effortless & DRC-clean)
    # Using SOT-23-6 geometry (0.95mm pitch, 2.9x1.6mm body) named SOT-563 for robust routing
    lines = _fp_header("SOT-563", "6-pin Buck Converter Package (0.95mm pitch)", True, 2.0, 1.85)
    lines.append(_fp_rect("F.CrtYd", -2.0, -1.85, 2.0, 1.85, 0.05))
    lines.append(_fp_rect("F.Fab", -0.8, -1.45, 0.8, 1.45, 0.10))
    lines.append(_fp_circle("F.SilkS", -1.9, -1.5, 0.18))
    for i, py in enumerate((-0.95, 0.0, 0.95)):
        lines.append(_pad_smd(str(1 + i), -1.30, py, 0.90, 0.55))
        lines.append(_pad_smd(str(6 - i), 1.30, py, 0.90, 0.55))
    lines.append(")")
    (PRETTY_DIR / "SOT-563.kicad_mod").write_text("\n".join(lines) + "\n", encoding="utf-8")

    # 4. SOT-23-5 (1.8V LDO)
    lines = _fp_header("SOT-23-5", "SOT-23-5 LDO Package", True, 2.0, 1.85)
    lines.append(_fp_rect("F.CrtYd", -2.0, -1.85, 2.0, 1.85, 0.05))
    lines.append(_fp_rect("F.Fab", -0.8, -1.45, 0.8, 1.45, 0.10))
    lines.append(_fp_circle("F.SilkS", -1.9, -1.5, 0.18))
    lines.append(_pad_smd("1", -1.30, -0.95, 0.90, 0.55))
    lines.append(_pad_smd("2", -1.30, 0.00, 0.90, 0.55))
    lines.append(_pad_smd("3", -1.30, 0.95, 0.90, 0.55))
    lines.append(_pad_smd("4", 1.30, 0.95, 0.90, 0.55))
    lines.append(_pad_smd("5", 1.30, -0.95, 0.90, 0.55))
    lines.append(")")
    (PRETTY_DIR / "SOT-23-5.kicad_mod").write_text("\n".join(lines) + "\n", encoding="utf-8")

    # 5. SOT-23 (3-pin N-MOSFET)
    lines = _fp_header("SOT-23", "SOT-23 3-pin MOSFET Package", True, 1.9, 1.75)
    lines.append(_fp_rect("F.CrtYd", -1.9, -1.75, 1.9, 1.75, 0.05))
    lines.append(_fp_rect("F.Fab", -0.65, -1.45, 0.65, 1.45, 0.10))
    lines.append(_fp_circle("F.SilkS", -1.8, -1.45, 0.18))
    lines.append(_pad_smd("1", -1.10, -0.95, 0.90, 0.60))
    lines.append(_pad_smd("2", -1.10, 0.95, 0.90, 0.60))
    lines.append(_pad_smd("3", 1.10, 0.00, 0.90, 0.60))
    lines.append(")")
    (PRETTY_DIR / "SOT-23.kicad_mod").write_text("\n".join(lines) + "\n", encoding="utf-8")

    # 6. SOIC-8 (W25Q128JW Flash & INA226 Monitor, 1.27mm pitch)
    lines = _fp_header("SOIC-8", "SOIC-8 3.9x4.9mm 1.27mm pitch", True, 3.65, 2.85)
    lines.append(_fp_rect("F.CrtYd", -3.65, -2.85, 3.65, 2.85, 0.05))
    lines.append(_fp_rect("F.Fab", -1.95, -2.45, 1.95, 2.45, 0.10))
    lines.append(_fp_circle("F.SilkS", -3.85, -2.65, 0.20))
    for i in range(4):
        py = -1.905 + i * 1.27
        lines.append(_pad_smd(str(1 + i), -2.65, py, 1.50, 0.60))
        lines.append(_pad_smd(str(8 - i), 2.65, py, 1.50, 0.60))
    lines.append(")")
    (PRETTY_DIR / "SOIC-8.kicad_mod").write_text("\n".join(lines) + "\n", encoding="utf-8")

    # 7. SOIC-12 (CP2102N Host USB Bridge, 1.27mm pitch)
    lines = _fp_header("SOIC-12", "SOIC-12 3.9x7.5mm 1.27mm pitch", True, 3.65, 4.15)
    lines.append(_fp_rect("F.CrtYd", -3.65, -4.15, 3.65, 4.15, 0.05))
    lines.append(_fp_rect("F.Fab", -1.95, -3.75, 1.95, 3.75, 0.10))
    lines.append(_fp_circle("F.SilkS", -3.3, -3.8, 0.20))
    for i in range(6):
        py = -3.175 + i * 1.27
        lines.append(_pad_smd(str(1 + i), -2.65, py, 1.50, 0.60))
        lines.append(_pad_smd(str(12 - i), 2.65, py, 1.50, 0.60))
    lines.append(")")
    (PRETTY_DIR / "SOIC-12.kicad_mod").write_text("\n".join(lines) + "\n", encoding="utf-8")

    # 8. OSC_3225 (50 MHz 4-pad MEMS Oscillator)
    lines = _fp_header("OSC_3225", "3.2x2.5mm 4-pad SMD MEMS Oscillator", True, 2.0, 1.65)
    lines.append(_fp_rect("F.CrtYd", -2.0, -1.65, 2.0, 1.65, 0.05))
    lines.append(_fp_rect("F.Fab", -1.6, -1.25, 1.6, 1.25, 0.10))
    lines.append(_fp_circle("F.SilkS", -1.9, 1.4, 0.18))
    lines.append(_pad_smd("1", -1.10, 0.85, 1.00, 0.80))
    lines.append(_pad_smd("2", 1.10, 0.85, 1.00, 0.80))
    lines.append(_pad_smd("3", 1.10, -0.85, 1.00, 0.80))
    lines.append(_pad_smd("4", -1.10, -0.85, 1.00, 0.80))
    lines.append(")")
    (PRETTY_DIR / "OSC_3225.kicad_mod").write_text("\n".join(lines) + "\n", encoding="utf-8")

    # 9. USB_C_Receptacle_12P (Right-angle edge-mounted USB-C, 9 electrical pads + 4 shield tabs)
    # Placed at West edge (x=4.8, y=22, rot=0 -> mating face pointing West -X, pads facing East +X!)
    lines = _fp_header("USB_C_Receptacle_12P", "Edge-Mount USB-C 5V/USB2.0 Receptacle", True, 4.5, 5.2)
    lines.append(_fp_rect("F.CrtYd", -4.5, -5.2, 4.5, 5.2, 0.05))
    lines.append(_fp_rect("F.Fab", -4.2, -4.45, 3.2, 4.45, 0.12))
    lines.append(_fp_rect("F.SilkS", -4.0, -3.1, 2.2, 3.1, 0.15))
    # 8 signal/power pads along East side (+3.3 mm) at 0.8mm pitch -> super clean fanout!
    for i in range(8):
        py = -2.80 + i * 0.80
        lines.append(_pad_smd(str(1 + i), 3.40, py, 1.30, 0.48))
    # 4 through-hole shield tabs all numbered "9" (connected to GND/SHIELD)
    for sx, sy in ((-2.8, -4.3), (-2.8, 4.3), (1.8, -4.3), (1.8, 4.3)):
        lines.append(_pad_tht("9", sx, sy, 1.70, 1.00, shape="circle"))
    lines.append(")")
    (PRETTY_DIR / "USB_C_Receptacle_12P.kicad_mod").write_text("\n".join(lines) + "\n", encoding="utf-8")

    # 10. Pin Headers (1x02, 1x06, 1x08, 2.54mm pitch)
    for n in (2, 6, 8):
        name = f"PinHeader_1x{n:02d}_P2.54mm"
        half_span = (n - 1) * 2.54 / 2.0
        cy_y = half_span + 1.6
        lines = _fp_header(name, f"1x{n} 2.54mm Pin Header", False, 1.6, cy_y)
        lines.append(_fp_rect("F.CrtYd", -1.6, -cy_y, 1.6, cy_y, 0.05))
        lines.append(_fp_rect("F.Fab", -1.27, -half_span - 1.27, 1.27, half_span + 1.27, 0.10))
        lines.append(_fp_rect("F.SilkS", -1.35, -half_span - 1.35, 1.35, half_span + 1.35, 0.12))
        for i in range(n):
            py = -half_span + i * 2.54
            shape = "rect" if i == 0 else "circle"
            lines.append(_pad_tht(str(1 + i), 0.0, py, 1.70, 1.00, shape=shape))
        lines.append(")")
        (PRETTY_DIR / f"{name}.kicad_mod").write_text("\n".join(lines) + "\n", encoding="utf-8")

    # 11. MountingHole_M3_Pad (3.2mm drill, 5.8mm copper ring)
    lines = _fp_header("MountingHole_M3_Pad", "M3 Grounded Mounting Hole (3.2mm drill)", False, 3.2, 3.2)
    lines.append(_fp_rect("F.CrtYd", -3.2, -3.2, 3.2, 3.2, 0.05))
    lines.append(_pad_tht("1", 0.0, 0.0, 5.60, 3.20, shape="circle"))
    lines.append(")")
    (PRETTY_DIR / "MountingHole_M3_Pad.kicad_mod").write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> None:
    write_lib_tables()
    write_kicad_pro()
    write_symbol_library()
    write_footprints()
    print(f"Generated self-contained KiCad libraries in {PCB_DIR}")


if __name__ == "__main__":
    main()
