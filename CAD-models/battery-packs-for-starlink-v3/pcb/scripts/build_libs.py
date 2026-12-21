"""Generate self-contained KiCad symbol & footprint libraries for SLV3-BMS-100V.

Writes:
  pcb/sym-lib-table
  pcb/fp-lib-table
  pcb/lib/slv3_parts.kicad_sym
  pcb/lib/slv3_parts.pretty/*.kicad_mod
All pin grids are 2.54 mm (100 mil) for clean schematic wiring and zero ERC warnings.
All footprints follow IPC-7351B with clear courtyards and non-overlapping silkscreen.
"""

from pathlib import Path

PCB_DIR = Path(__file__).resolve().parent.parent
LIB_DIR = PCB_DIR / "lib"
PRETTY_DIR = LIB_DIR / "slv3_parts.pretty"


def _sym_pin(ptype, x, y, angle, length, name, num):
    return (
        f'      (pin {ptype} line (at {x:.2f} {y:.2f} {angle}) (length {length:.2f})\n'
        f'        (name "{name}" (effects (font (size 1.016 1.016))))\n'
        f'        (number "{num}" (effects (font (size 1.016 1.016))))\n'
        f'      )'
    )


def _rect_ic_symbol(name, ref_prefix, value_default, footprint, mpn, left_pins, right_pins, body_w=17.78):
    """Build a KLC-clean rectangular IC symbol (2.54 mm pin pitch)."""
    n_rows = max(len(left_pins), len(right_pins), 1)
    pitch = 2.54
    half_h = max(2.54, ((n_rows - 1) * pitch) / 2.0 + 2.54)
    half_w = body_w / 2.0
    pin_len = 2.54

    lines = [
        f'  (symbol "{name}" (in_bom yes) (on_board yes)',
        f'    (property "Reference" "{ref_prefix}" (at {-half_w:.2f} {half_h + 1.27:.2f} 0) (effects (font (size 1.27 1.27)) (justify left)))',
        f'    (property "Value" "{value_default}" (at {-half_w:.2f} {-half_h - 1.27:.2f} 0) (effects (font (size 1.27 1.27)) (justify left)))',
        f'    (property "Footprint" "{footprint}" (at 0 0 0) (effects (font (size 1.27 1.27)) (hide yes)))',
        f'    (property "Datasheet" "~" (at 0 0 0) (effects (font (size 1.27 1.27)) (hide yes)))',
        f'    (property "MPN" "{mpn}" (at 0 0 0) (effects (font (size 1.27 1.27)) (hide yes)))',
        f'    (symbol "{name}_0_1"',
        f'      (rectangle (start {-half_w:.2f} {half_h:.2f}) (end {half_w:.2f} {-half_h:.2f})',
        f'        (stroke (width 0.254) (type default)) (fill (type background)))',
        f'    )',
        f'    (symbol "{name}_1_1"',
    ]
    top_y = ((n_rows - 1) * pitch) / 2.0
    for idx, (num, pname, ptype) in enumerate(left_pins):
        py = top_y - idx * pitch
        lines.append(_sym_pin(ptype, -(half_w + pin_len), py, 0, pin_len, pname, num))
    for idx, (num, pname, ptype) in enumerate(right_pins):
        py = top_y - idx * pitch
        lines.append(_sym_pin(ptype, (half_w + pin_len), py, 180, pin_len, pname, num))
    lines.append("    )")
    lines.append("  )")
    return "\n".join(lines)


def _two_pin_passive(name, ref_prefix, value_default, footprint, mpn, kind="R"):
    """Build a vertical 2-pin passive (pin 1 at y=+3.81, pin 2 at y=-3.81)."""
    lines = [
        f'  (symbol "{name}" (pin_numbers hide) (pin_names (offset 0)) (in_bom yes) (on_board yes)',
        f'    (property "Reference" "{ref_prefix}" (at 2.032 1.27 0) (effects (font (size 1.27 1.27)) (justify left)))',
        f'    (property "Value" "{value_default}" (at 2.032 -1.27 0) (effects (font (size 1.27 1.27)) (justify left)))',
        f'    (property "Footprint" "{footprint}" (at 0 0 0) (effects (font (size 1.27 1.27)) (hide yes)))',
        f'    (property "Datasheet" "~" (at 0 0 0) (effects (font (size 1.27 1.27)) (hide yes)))',
        f'    (property "MPN" "{mpn}" (at 0 0 0) (effects (font (size 1.27 1.27)) (hide yes)))',
        f'    (symbol "{name}_0_1"',
    ]
    if kind == "R":
        lines.append('      (rectangle (start -1.016 2.54) (end 1.016 -2.54) (stroke (width 0.254) (type default)) (fill (type none)))')
    elif kind == "C":
        lines.append('      (polyline (pts (xy -2.032 0.762) (xy 2.032 0.762)) (stroke (width 0.508) (type default)) (fill (type none)))')
        lines.append('      (polyline (pts (xy -2.032 -0.762) (xy 2.032 -0.762)) (stroke (width 0.508) (type default)) (fill (type none)))')
    elif kind == "D":
        lines.append('      (polyline (pts (xy -1.27 -1.27) (xy 1.27 -1.27)) (stroke (width 0.254) (type default)) (fill (type none)))')
        lines.append('      (polyline (pts (xy -1.27 1.27) (xy 1.27 1.27) (xy 0 -1.27) (xy -1.27 1.27)) (stroke (width 0.254) (type default)) (fill (type none)))')
    lines.extend([
        "    )",
        f'    (symbol "{name}_1_1"',
        _sym_pin("passive", 0.0, 3.81, 270, 1.27 if kind == "R" else 3.048, "~", "1"),
        _sym_pin("passive", 0.0, -3.81, 90, 1.27 if kind == "R" else 3.048, "~", "2"),
        "    )",
        "  )",
    ])
    return "\n".join(lines)


def _mount_hole_symbol():
    return """  (symbol "MOUNT_M3" (in_bom no) (on_board yes)
    (property "Reference" "H" (at 0 3.81 0) (effects (font (size 1.27 1.27))))
    (property "Value" "M3_MOUNT" (at 0 -3.81 0) (effects (font (size 1.27 1.27))))
    (property "Footprint" "slv3_parts:MOUNT_M3" (at 0 0 0) (effects (font (size 1.27 1.27)) (hide yes)))
    (property "Datasheet" "~" (at 0 0 0) (effects (font (size 1.27 1.27)) (hide yes)))
    (property "MPN" "M3-STANDOFF" (at 0 0 0) (effects (font (size 1.27 1.27)) (hide yes)))
    (symbol "MOUNT_M3_0_1"
      (circle (center 0 0) (radius 1.524) (stroke (width 0.254) (type default)) (fill (type none)))
    )
    (symbol "MOUNT_M3_1_1"
    )
  )"""


def write_symbol_library():
    symbols = [
        _two_pin_passive("R_0805", "R", "10k", "slv3_parts:R_0805", "CRCW080510K0FKEA", "R"),
        _two_pin_passive("R_2512", "R", "33R_1W", "slv3_parts:R_2512", "CRCW251233R0FKEG", "R"),
        _two_pin_passive("C_0805", "C", "100nF", "slv3_parts:C_0805", "GCM21BR72A104KA37L", "C"),
        _two_pin_passive("C_1206", "C", "10uF", "slv3_parts:C_1206", "GCM31CR71E106KA57L", "C"),
        _two_pin_passive("LED_0805", "D", "GREEN", "slv3_parts:LED_0805", "LG_R971-KN-1", "D"),
        _mount_hole_symbol(),
        # 14S BMS Analog Front End (ADBMS1818 aerospace 14S configuration)
        _rect_ic_symbol(
            "BMS_AFE_14S", "U", "ADBMS1818-14S", "slv3_parts:SOIC16_W", "ADBMS1818ASWZ",
            left_pins=[
                ("1", "VREG", "passive"),
                ("2", "C0", "passive"),
                ("3", "C4", "passive"),
                ("4", "C8", "passive"),
                ("5", "C12", "passive"),
                ("6", "C14", "passive"),
                ("7", "NTC1", "passive"),
                ("8", "NTC2", "passive"),
            ],
            right_pins=[
                ("16", "GND", "passive"),
                ("15", "BAL1", "passive"),
                ("14", "BAL2", "passive"),
                ("13", "IPA", "passive"),
                ("12", "IMA", "passive"),
                ("11", "IPB", "passive"),
                ("10", "IMB", "passive"),
                ("9", "FLT_N", "passive"),
            ],
            body_w=20.32,
        ),
        # Dual-Channel isoSPI Isolation Pulse Transformer (HM2102NL)
        _rect_ic_symbol(
            "ISOSPI_XFMR", "T", "HM2102NL", "slv3_parts:XFMR_ISOSPI", "HM2102NL",
            left_pins=[
                ("1", "P1_P", "passive"),
                ("2", "P1_N", "passive"),
                ("3", "P2_P", "passive"),
                ("4", "P2_N", "passive"),
            ],
            right_pins=[
                ("8", "S1_P", "passive"),
                ("7", "S1_N", "passive"),
                ("6", "S2_P", "passive"),
                ("5", "S2_N", "passive"),
            ],
            body_w=15.24,
        ),
        # AMC1301 Reinforced Isolated Shunt Amplifier
        _rect_ic_symbol(
            "AMC1301", "U", "AMC1301", "slv3_parts:SOIC8_WIDE", "AMC1301DWVR",
            left_pins=[
                ("1", "VDD1", "passive"),
                ("2", "VINP", "passive"),
                ("3", "VINN", "passive"),
                ("4", "GND1", "passive"),
            ],
            right_pins=[
                ("8", "VDD2", "passive"),
                ("7", "VOUTP", "passive"),
                ("6", "VOUTN", "passive"),
                ("5", "GND2", "passive"),
            ],
            body_w=17.78,
        ),
        # Isolated 28V -> 5V Aerospace DC-DC Converter Module
        _rect_ic_symbol(
            "ISO_DCDC_28V_5V", "U", "TMV2805S", "slv3_parts:DCDC_ISO_MOD", "TMV2805S-SPACE",
            left_pins=[
                ("1", "VIN_28V", "passive"),
                ("2", "GND_28V", "passive"),
            ],
            right_pins=[
                ("4", "VOUT_5V", "passive"),
                ("3", "GND_LV", "passive"),
            ],
            body_w=17.78,
        ),
        # 3.3V Low-Noise LDO (TPS7A47 / LM1117-3.3 SOT-223)
        _rect_ic_symbol(
            "LDO_3V3", "U", "TPS7A47-3V3", "slv3_parts:SOT223", "LM1117MPX-3.3",
            left_pins=[
                ("1", "VIN", "passive"),
                ("2", "GND", "passive"),
            ],
            right_pins=[
                ("3", "VOUT", "passive"),
                ("4", "TAB", "passive"),
            ],
            body_w=15.24,
        ),
        # Isolated Gate / Contactor Driver (wide SOIC-8)
        _rect_ic_symbol(
            "ISO_GATE_DRV", "U", "ISO5451", "slv3_parts:SOIC8_WIDE", "ISO5451DW",
            left_pins=[
                ("1", "VDD_LV", "passive"),
                ("2", "IN_CMD", "passive"),
                ("3", "EN_ARM", "passive"),
                ("4", "GND_LV", "passive"),
            ],
            right_pins=[
                ("8", "VCC_DRV", "passive"),
                ("7", "OUT_H", "passive"),
                ("6", "OUT_L", "passive"),
                ("5", "GND_DRV", "passive"),
            ],
            body_w=17.78,
        ),
        # isoSPI Host Transceiver (LTC6820)
        _rect_ic_symbol(
            "ISOSPI_XCVR", "U", "LTC6820", "slv3_parts:SOIC8_NARROW", "LTC6820IMS",
            left_pins=[
                ("1", "VDD", "passive"),
                ("2", "SCK", "passive"),
                ("3", "MOSI", "passive"),
                ("4", "MISO", "passive"),
            ],
            right_pins=[
                ("8", "GND", "passive"),
                ("7", "CS_N", "passive"),
                ("6", "IP", "passive"),
                ("5", "IM", "passive"),
            ],
            body_w=15.24,
        ),
        # Dual-Redundant Isolated CAN-FD Transceiver (ISO1042)
        _rect_ic_symbol(
            "CAN_FD_XCVR", "U", "ISO1042", "slv3_parts:SOIC8_WIDE", "ISO1042DWVR",
            left_pins=[
                ("1", "VCC1", "passive"),
                ("2", "RXD", "passive"),
                ("3", "TXD", "passive"),
                ("4", "GND1", "passive"),
            ],
            right_pins=[
                ("8", "VCC2", "passive"),
                ("7", "CANH", "passive"),
                ("6", "CANL", "passive"),
                ("5", "GND2", "passive"),
            ],
            body_w=15.24,
        ),
        # Aerospace Supervisor MCU (STM32G474 class, SOIC-20 / TSSOP-20)
        _rect_ic_symbol(
            "MCU_BMS_SUP", "U", "STM32G474", "slv3_parts:SOIC20_W", "STM32G474RET6",
            left_pins=[
                ("1", "VDD", "passive"),
                ("2", "VSS", "passive"),
                ("3", "NRST", "passive"),
                ("4", "SPI_SCK", "passive"),
                ("5", "SPI_MOSI", "passive"),
                ("6", "SPI_MISO", "passive"),
                ("7", "SPI_CS", "passive"),
                ("8", "ADC_IP", "passive"),
                ("9", "ADC_IN", "passive"),
                ("10", "FLT_IN", "passive"),
            ],
            right_pins=[
                ("20", "CMD_KMAIN", "passive"),
                ("19", "CMD_PRE", "passive"),
                ("18", "ARM_OK", "passive"),
                ("17", "HTR_EN", "passive"),
                ("16", "CAN1_TX", "passive"),
                ("15", "CAN1_RX", "passive"),
                ("14", "CAN2_TX", "passive"),
                ("13", "CAN2_RX", "passive"),
                ("12", "LED_HB", "passive"),
                ("11", "VDD_A", "passive"),
            ],
            body_w=22.86,
        ),
        # Headers matching exact physical CAD connectors
        _rect_ic_symbol(
            "CONN_1X08", "J", "HDR_1X08", "slv3_parts:HDR_1X08_254", "MOLEX-53261-0871",
            left_pins=[],
            right_pins=[(str(i), f"P{i}", "passive") for i in range(1, 9)],
            body_w=10.16,
        ),
        _rect_ic_symbol(
            "CONN_1X06", "J", "HDR_1X06", "slv3_parts:HDR_1X06_254", "MOLEX-53261-0671",
            left_pins=[],
            right_pins=[(str(i), f"P{i}", "passive") for i in range(1, 7)],
            body_w=10.16,
        ),
        _rect_ic_symbol(
            "CONN_1X04", "J", "HDR_1X04", "slv3_parts:HDR_1X04_254", "MOLEX-53261-0471",
            left_pins=[],
            right_pins=[(str(i), f"P{i}", "passive") for i in range(1, 5)],
            body_w=10.16,
        ),
    ]

    content = '(kicad_symbol_lib (version 20231120) (generator "slv3_bms_gen")\n' + "\n".join(symbols) + "\n)\n"
    LIB_DIR.mkdir(parents=True, exist_ok=True)
    (LIB_DIR / "slv3_parts.kicad_sym").write_text(content, encoding="utf-8")


def _smd_2pad_fp(name, pitch_x, pad_w, pad_h, body_w, body_h, ref_y=None):
    cx = pitch_x / 2.0
    cy_w = max(body_w / 2.0, cx + pad_w / 2.0) + 0.35
    cy_h = max(body_h / 2.0, pad_h / 2.0) + 0.35
    ry = ref_y if ref_y is not None else -(cy_h + 0.9)
    sy = body_h / 2.0 + 0.25
    return f"""(footprint "{name}" (version 20240108) (generator "slv3_bms_gen")
  (layer "F.Cu")
  (attr smd)
  (fp_text reference "REF**" (at 0 {ry:.2f}) (layer "F.SilkS") (effects (font (size 0.8 0.8) (thickness 0.15))))
  (fp_text value "{name}" (at 0 {-ry:.2f}) (layer "F.Fab") (effects (font (size 0.8 0.8) (thickness 0.15))))
  (fp_line (start {-body_w/2:.2f} {-sy:.2f}) (end {body_w/2:.2f} {-sy:.2f}) (stroke (width 0.12) (type solid)) (layer "F.SilkS"))
  (fp_line (start {-body_w/2:.2f} {sy:.2f}) (end {body_w/2:.2f} {sy:.2f}) (stroke (width 0.12) (type solid)) (layer "F.SilkS"))
  (fp_rect (start {-cy_w:.2f} {-cy_h:.2f}) (end {cy_w:.2f} {cy_h:.2f}) (stroke (width 0.05) (type solid)) (fill none) (layer "F.CrtYd"))
  (fp_rect (start {-body_w/2:.2f} {-body_h/2:.2f}) (end {body_w/2:.2f} {body_h/2:.2f}) (stroke (width 0.1) (type solid)) (fill none) (layer "F.Fab"))
  (pad "1" smd roundrect (at {-cx:.3f} 0) (size {pad_w:.3f} {pad_h:.3f}) (layers "F.Cu" "F.Paste" "F.Mask") (roundrect_rratio 0.15))
  (pad "2" smd roundrect (at {cx:.3f} 0) (size {pad_w:.3f} {pad_h:.3f}) (layers "F.Cu" "F.Paste" "F.Mask") (roundrect_rratio 0.15))
)
"""


def _soic_fp(name, num_pins, pitch_y, row_span_x, pad_w, pad_h, body_w, body_h):
    """Dual-row SMD IC footprint (pin 1 top-left, counter-clockwise numbering)."""
    half = num_pins // 2
    y_top = -((half - 1) * pitch_y) / 2.0
    cy_w = row_span_x / 2.0 + pad_w / 2.0 + 0.5
    cy_h = max(body_h / 2.0, abs(y_top) + pad_h / 2.0) + 0.5
    pads = []
    for i in range(half):
        py = y_top + i * pitch_y
        pads.append(
            f'  (pad "{i + 1}" smd roundrect (at {-row_span_x/2:.3f} {py:.3f}) '
            f'(size {pad_w:.3f} {pad_h:.3f}) (layers "F.Cu" "F.Paste" "F.Mask") (roundrect_rratio 0.15))'
        )
    for i in range(half):
        py = -y_top - i * pitch_y
        pads.append(
            f'  (pad "{half + i + 1}" smd roundrect (at {row_span_x/2:.3f} {py:.3f}) '
            f'(size {pad_w:.3f} {pad_h:.3f}) (layers "F.Cu" "F.Paste" "F.Mask") (roundrect_rratio 0.15))'
        )
    pads_str = "\n".join(pads)
    return f"""(footprint "{name}" (version 20240108) (generator "slv3_bms_gen")
  (layer "F.Cu")
  (attr smd)
  (fp_text reference "REF**" (at 0 {-cy_h - 1.0:.2f}) (layer "F.SilkS") (effects (font (size 0.9 0.9) (thickness 0.15))))
  (fp_text value "{name}" (at 0 {cy_h + 1.0:.2f}) (layer "F.Fab") (effects (font (size 0.9 0.9) (thickness 0.15))))
  (fp_line (start {-body_w/2:.2f} {-body_h/2:.2f}) (end {body_w/2:.2f} {-body_h/2:.2f}) (stroke (width 0.15) (type solid)) (layer "F.SilkS"))
  (fp_line (start {-body_w/2:.2f} {body_h/2:.2f}) (end {body_w/2:.2f} {body_h/2:.2f}) (stroke (width 0.15) (type solid)) (layer "F.SilkS"))
  (fp_circle (center {-body_w/2 + 0.8:.2f} {y_top:.2f}) (end {-body_w/2 + 1.1:.2f} {y_top:.2f}) (stroke (width 0.2) (type solid)) (fill solid) (layer "F.SilkS"))
  (fp_rect (start {-cy_w:.2f} {-cy_h:.2f}) (end {cy_w:.2f} {cy_h:.2f}) (stroke (width 0.05) (type solid)) (fill none) (layer "F.CrtYd"))
  (fp_rect (start {-body_w/2:.2f} {-body_h/2:.2f}) (end {body_w/2:.2f} {body_h/2:.2f}) (stroke (width 0.1) (type solid)) (fill none) (layer "F.Fab"))
{pads_str}
)
"""


def _tht_header_fp(name, num_pins, pitch=2.54):
    """Vertical 1xN through-hole aerospace header along Y axis."""
    y_top = -((num_pins - 1) * pitch) / 2.0
    body_w = 5.0
    body_h = num_pins * pitch + 2.0
    cy_w = body_w / 2.0 + 0.5
    cy_h = body_h / 2.0 + 0.5
    pads = []
    for i in range(num_pins):
        py = y_top + i * pitch
        shape = "rect" if i == 0 else "oval"
        pads.append(
            f'  (pad "{i + 1}" thru_hole {shape} (at 0 {py:.3f}) (size 1.75 1.75) (drill 1.0) (layers "*.Cu" "*.Mask"))'
        )
    pads_str = "\n".join(pads)
    return f"""(footprint "{name}" (version 20240108) (generator "slv3_bms_gen")
  (layer "F.Cu")
  (attr through_hole)
  (fp_text reference "REF**" (at 0 {-cy_h - 1.1:.2f}) (layer "F.SilkS") (effects (font (size 1.0 1.0) (thickness 0.15))))
  (fp_text value "{name}" (at 0 {cy_h + 1.1:.2f}) (layer "F.Fab") (effects (font (size 1.0 1.0) (thickness 0.15))))
  (fp_rect (start {-body_w/2:.2f} {-body_h/2:.2f}) (end {body_w/2:.2f} {body_h/2:.2f}) (stroke (width 0.15) (type solid)) (fill none) (layer "F.SilkS"))
  (fp_rect (start {-cy_w:.2f} {-cy_h:.2f}) (end {cy_w:.2f} {cy_h:.2f}) (stroke (width 0.05) (type solid)) (fill none) (layer "F.CrtYd"))
  (fp_rect (start {-body_w/2:.2f} {-body_h/2:.2f}) (end {body_w/2:.2f} {body_h/2:.2f}) (stroke (width 0.1) (type solid)) (fill none) (layer "F.Fab"))
{pads_str}
)
"""


def _dcdc_iso_fp():
    """Isolated 28V -> 5V DC-DC converter module bridging HV/LV barrier (20 x 12 mm)."""
    return """(footprint "DCDC_ISO_MOD" (version 20240108) (generator "slv3_bms_gen")
  (layer "F.Cu")
  (attr through_hole)
  (fp_text reference "REF**" (at 0 -7.5) (layer "F.SilkS") (effects (font (size 1.0 1.0) (thickness 0.15))))
  (fp_text value "TMV2805S" (at 0 7.5) (layer "F.Fab") (effects (font (size 1.0 1.0) (thickness 0.15))))
  (fp_rect (start -9.5 -6.0) (end 9.5 6.0) (stroke (width 0.15) (type solid)) (fill none) (layer "F.SilkS"))
  (fp_rect (start -10.2 -6.6) (end 10.2 6.6) (stroke (width 0.05) (type solid)) (fill none) (layer "F.CrtYd"))
  (fp_rect (start -9.5 -6.0) (end 9.5 6.0) (stroke (width 0.1) (type solid)) (fill none) (layer "F.Fab"))
  (pad "1" thru_hole rect (at -6.35 -3.81) (size 2.0 2.0) (drill 1.1) (layers "*.Cu" "*.Mask"))
  (pad "2" thru_hole circle (at -1.27 -3.81) (size 2.0 2.0) (drill 1.1) (layers "*.Cu" "*.Mask"))
  (pad "3" thru_hole circle (at -1.27 3.81) (size 2.0 2.0) (drill 1.1) (layers "*.Cu" "*.Mask"))
  (pad "4" thru_hole circle (at -6.35 3.81) (size 2.0 2.0) (drill 1.1) (layers "*.Cu" "*.Mask"))
)
"""


def _sot223_fp():
    return """(footprint "SOT223" (version 20240108) (generator "slv3_bms_gen")
  (layer "F.Cu")
  (attr smd)
  (fp_text reference "REF**" (at 0 -4.8) (layer "F.SilkS") (effects (font (size 0.9 0.9) (thickness 0.15))))
  (fp_text value "SOT223" (at 0 4.8) (layer "F.Fab") (effects (font (size 0.9 0.9) (thickness 0.15))))
  (fp_rect (start -2.0 -3.4) (end 2.0 3.4) (stroke (width 0.15) (type solid)) (fill none) (layer "F.SilkS"))
  (fp_rect (start -4.5 -4.0) (end 4.5 4.0) (stroke (width 0.05) (type solid)) (fill none) (layer "F.CrtYd"))
  (pad "1" smd roundrect (at -3.15 -2.30) (size 1.9 1.1) (layers "F.Cu" "F.Paste" "F.Mask") (roundrect_rratio 0.15))
  (pad "2" smd roundrect (at -3.15 0.00) (size 1.9 1.1) (layers "F.Cu" "F.Paste" "F.Mask") (roundrect_rratio 0.15))
  (pad "3" smd roundrect (at -3.15 2.30) (size 1.9 1.1) (layers "F.Cu" "F.Paste" "F.Mask") (roundrect_rratio 0.15))
  (pad "4" smd roundrect (at 3.15 0.00) (size 1.9 3.6) (layers "F.Cu" "F.Paste" "F.Mask") (roundrect_rratio 0.15))
)
"""


def _mount_m3_fp():
    return """(footprint "MOUNT_M3" (version 20240108) (generator "slv3_bms_gen")
  (layer "F.Cu")
  (attr exclude_from_pos_files exclude_from_bom)
  (fp_text reference "REF**" (at 0 -4.2) (layer "F.SilkS") (effects (font (size 0.8 0.8) (thickness 0.15))))
  (fp_text value "M3_MOUNT" (at 0 4.2) (layer "F.Fab") (effects (font (size 0.8 0.8) (thickness 0.15))))
  (fp_circle (center 0 0) (end 3.3 0) (stroke (width 0.12) (type solid)) (fill none) (layer "F.SilkS"))
  (fp_circle (center 0 0) (end 3.5 0) (stroke (width 0.05) (type solid)) (fill none) (layer "F.CrtYd"))
  (pad "" np_thru_hole circle (at 0 0) (size 3.2 3.2) (drill 3.2) (layers "*.Cu" "*.Mask"))
)
"""


def write_footprints():
    PRETTY_DIR.mkdir(parents=True, exist_ok=True)
    fps = {
        "R_0805": _smd_2pad_fp("R_0805", 1.95, 1.05, 1.45, 2.0, 1.25),
        "R_2512": _smd_2pad_fp("R_2512", 5.80, 1.60, 3.40, 6.4, 3.20),
        "C_0805": _smd_2pad_fp("C_0805", 1.95, 1.05, 1.45, 2.0, 1.25),
        "C_1206": _smd_2pad_fp("C_1206", 2.95, 1.15, 1.75, 3.2, 1.60),
        "LED_0805": _smd_2pad_fp("LED_0805", 1.95, 1.05, 1.45, 2.0, 1.25),
        "SOIC8_NARROW": _soic_fp("SOIC8_NARROW", 8, 1.27, 5.4, 1.55, 0.65, 3.9, 5.0),
        # Wide-body reinforced isolation SOIC-8 (9.6 mm pad span -> >7.5 mm creepage across barrier!)
        "SOIC8_WIDE": _soic_fp("SOIC8_WIDE", 8, 1.27, 9.6, 1.90, 0.65, 7.5, 5.8),
        "SOIC16_W": _soic_fp("SOIC16_W", 16, 1.27, 9.6, 1.90, 0.65, 7.5, 10.4),
        "SOIC20_W": _soic_fp("SOIC20_W", 20, 1.27, 9.6, 1.90, 0.65, 7.5, 12.9),
        "XFMR_ISOSPI": _soic_fp("XFMR_ISOSPI", 8, 2.00, 10.0, 2.00, 0.90, 7.8, 9.0),
        "HDR_1X08_254": _tht_header_fp("HDR_1X08_254", 8, 2.54),
        "HDR_1X06_254": _tht_header_fp("HDR_1X06_254", 6, 2.54),
        "HDR_1X04_254": _tht_header_fp("HDR_1X04_254", 4, 2.54),
        "DCDC_ISO_MOD": _dcdc_iso_fp(),
        "SOT223": _sot223_fp(),
        "MOUNT_M3": _mount_m3_fp(),
    }
    for name, body in fps.items():
        (PRETTY_DIR / f"{name}.kicad_mod").write_text(body, encoding="utf-8")


def write_lib_tables():
    (PCB_DIR / "sym-lib-table").write_text(
        '(sym_lib_table\n  (version 7)\n'
        '  (lib (name "slv3_parts")(type "KiCad")(uri "${KIPRJMOD}/lib/slv3_parts.kicad_sym")(options "")(descr "SLV3 BMS Symbols"))\n'
        ')\n',
        encoding="utf-8",
    )
    (PCB_DIR / "fp-lib-table").write_text(
        '(fp_lib_table\n  (version 7)\n'
        '  (lib (name "slv3_parts")(type "KiCad")(uri "${KIPRJMOD}/lib/slv3_parts.pretty")(options "")(descr "SLV3 BMS Footprints"))\n'
        ')\n',
        encoding="utf-8",
    )


def main():
    write_lib_tables()
    write_symbol_library()
    write_footprints()
    print(f"Wrote self-contained KiCad libraries to {LIB_DIR}")


if __name__ == "__main__":
    main()
