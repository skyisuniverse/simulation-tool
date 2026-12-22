"""Build the SYNAPSE-M1 KiCad schematic (pcb/synapse_m1.kicad_sch) cleanly on an A2 sheet.

Reads symbol definitions verbatim from pcb/synapse_m1.kicad_sym so embedded
lib_symbols match the project library with zero ERC lib_symbol_mismatch warnings.
Every symbol, wire stub, power symbol, PWR_FLAG, no_connect, and label is placed
on the 2.54 mm grid with deterministic UUIDs and full MPN BOM metadata.
"""

from __future__ import annotations

import math
import re
import uuid
from pathlib import Path
from typing import Dict, List, Optional, Tuple

PCB_DIR = Path(__file__).resolve().parent.parent
SYM_LIB_PATH = PCB_DIR / "synapse_m1.kicad_sym"
SCH_PATH = PCB_DIR / "synapse_m1.kicad_sch"

NS_UUID = uuid.UUID("71f8953a-6f4b-4b64-a31a-8a05d110e901")


def det_uuid(tag: str) -> str:
    return str(uuid.uuid5(NS_UUID, tag))


def parse_lib_symbols(lib_text: str) -> Tuple[Dict[str, str], Dict[str, Dict[str, Tuple[float, float, float]]]]:
    """Extract raw symbol S-expressions and pin local coordinates (x, y, angle) from .kicad_sym."""
    symbols_raw: Dict[str, str] = {}
    pins_map: Dict[str, Dict[str, Tuple[float, float, float]]] = {}

    # Walk balanced parens for top-level (symbol "NAME" ...)
    idx = 0
    n = len(lib_text)
    while True:
        m = re.search(r'\n  \(symbol "([^"]+)"', lib_text[idx:])
        if not m:
            break
        start = idx + m.start() + 1  # at "  (symbol"
        name = m.group(1)
        depth = 0
        pos = start
        in_str = False
        while pos < n:
            ch = lib_text[pos]
            if ch == '"' and (pos == 0 or lib_text[pos - 1] != '\\'):
                in_str = not in_str
            elif not in_str:
                if ch == '(':
                    depth += 1
                elif ch == ')':
                    depth -= 1
                    if depth == 0:
                        end = pos + 1
                        break
            pos += 1
        block = lib_text[start:end]
        # Rename outer symbol name to "synapse_m1:<name>" for embedded lib_symbols
        prefixed = block.replace(f'(symbol "{name}"', f'(symbol "synapse_m1:{name}"', 1)
        symbols_raw[name] = prefixed

        # Extract pin coordinates: (pin TYPE SHAPE (at X Y ANG) ... (number "NUM" ...))
        pdict: Dict[str, Tuple[float, float, float]] = {}
        for pm in re.finditer(
            r'\(pin\s+\S+\s+\S+\s+\(at\s+([-\d.]+)\s+([-\d.]+)\s+([-\d.]+)\).*?\(number\s+"([^"]+)"',
            block,
        ):
            pdict[pm.group(4)] = (float(pm.group(1)), float(pm.group(2)), float(pm.group(3)))
        pins_map[name] = pdict
        idx = end

    return symbols_raw, pins_map


class SchematicBuilder:
    def __init__(self, symbols_raw: Dict[str, str], pins_map: Dict[str, Dict[str, Tuple[float, float, float]]]) -> None:
        self.symbols_raw = symbols_raw
        self.pins_map = pins_map
        self.root_uuid = det_uuid("root_sheet")
        self.used_libs: List[str] = []
        self.elements: List[str] = []
        self.placed_pins: Dict[Tuple[str, str], Tuple[float, float, float]] = {}
        self._pwr_idx = 1
        self._flg_idx = 1
        self._wire_idx = 1
        self._lbl_idx = 1
        self._nc_idx = 1
        self._txt_idx = 1

    def _pin_world(
        self, sx: float, sy: float, rot_deg: float, px: float, py: float, pang: float
    ) -> Tuple[float, float, float]:
        """Transform symbol-local pin (Y-up) into sheet coordinates (Y-down)."""
        rad = math.radians(rot_deg)
        cos_a = round(math.cos(rad), 6)
        sin_a = round(math.sin(rad), 6)
        # KiCad symbol transform: rotate CCW by rot_deg in symbol frame, then negate Y for sheet
        rx = px * cos_a - py * sin_a
        ry = px * sin_a + py * cos_a
        wx = round(sx + rx, 3)
        wy = round(sy - ry, 3)
        wang = (pang + rot_deg) % 360
        return wx, wy, wang

    def add_section_box(self, title: str, x0: float, y0: float, x1: float, y1: float) -> None:
        self._txt_idx += 1
        uid_r = det_uuid(f"box_{self._txt_idx}")
        uid_t = det_uuid(f"box_txt_{self._txt_idx}")
        self.elements.append(
            f'  (rectangle (start {x0:.2f} {y0:.2f}) (end {x1:.2f} {y1:.2f})\n'
            f'    (stroke (width 0.254) (type dash) (color 80 110 150 1))\n'
            f'    (fill (type none)) (uuid "{uid_r}"))'
        )
        self.elements.append(
            f'  (text "{title}" (at {x0 + 2.54:.2f} {y0 + 3.81:.2f} 0)\n'
            f'    (effects (font (size 2.54 2.54) bold) (justify left top)) (uuid "{uid_t}"))'
        )

    def place_symbol(
        self,
        lib_sym: str,
        ref: str,
        val: str,
        x: float,
        y: float,
        rot: float = 0.0,
        footprint: Optional[str] = None,
        mpn: str = "",
        ref_offset: Optional[Tuple[float, float]] = None,
        val_offset: Optional[Tuple[float, float]] = None,
    ) -> None:
        if lib_sym not in self.used_libs:
            self.used_libs.append(lib_sym)

        uid = det_uuid(f"sym_{ref}")
        is_pwr = lib_sym in {"GND", "+5V", "+3V3", "+1V8", "+0V85", "PWR_FLAG"}
        in_bom = "no" if is_pwr else "yes"
        on_board = "no" if is_pwr else "yes"

        # Default footprint from library if not overridden
        if footprint is None:
            m = re.search(r'\(property "Footprint" "([^"]*)"', self.symbols_raw[lib_sym])
            footprint = m.group(1) if m else ""

        rx, ry = (x + ref_offset[0], y + ref_offset[1]) if ref_offset else (x + 2.54, y - 2.54)
        vx, vy = (x + val_offset[0], y + val_offset[1]) if val_offset else (x + 2.54, y + 0.0)
        ref_hide = " hide" if is_pwr else ""
        if lib_sym == "GND":
            vx, vy = x, y + 3.81
        elif is_pwr:
            vx, vy = x, y - 3.81

        pin_entries = []
        for pnum, (px, py, pang) in self.pins_map[lib_sym].items():
            puid = det_uuid(f"pin_{ref}_{pnum}")
            pin_entries.append(f'    (pin "{pnum}" (uuid "{puid}"))')
            wx, wy, wang = self._pin_world(x, y, rot, px, py, pang)
            self.placed_pins[(ref, pnum)] = (wx, wy, wang)

        val_just = "" if is_pwr else " (justify left)"
        lines = [
            f'  (symbol (lib_id "synapse_m1:{lib_sym}") (at {x:.3f} {y:.3f} {rot:.0f}) (unit 1)',
            f'    (exclude_from_sim no) (in_bom {in_bom}) (on_board {on_board}) (dnp no)',
            f'    (uuid "{uid}")',
            f'    (property "Reference" "{ref}" (at {rx:.3f} {ry:.3f} 0) (effects (font (size 1.27 1.27)) (justify left){ref_hide}))',
            f'    (property "Value" "{val}" (at {vx:.3f} {vy:.3f} 0) (effects (font (size 1.27 1.27)){val_just}))',
            f'    (property "Footprint" "{footprint}" (at {x:.3f} {y:.3f} 0) (effects (font (size 1.27 1.27)) hide))',
            f'    (property "Datasheet" "~" (at {x:.3f} {y:.3f} 0) (effects (font (size 1.27 1.27)) hide))',
        ]
        if mpn:
            lines.append(
                f'    (property "MPN" "{mpn}" (at {x:.3f} {y:.3f} 0) (effects (font (size 1.27 1.27)) hide))'
            )
        lines.extend(pin_entries)
        lines.append(
            f'    (instances (project "synapse_m1" (path "/{self.root_uuid}" (reference "{ref}") (unit 1))))'
        )
        lines.append("  )")
        self.elements.append("\n".join(lines))

    def wire(self, x0: float, y0: float, x1: float, y1: float) -> None:
        if abs(x0 - x1) < 1e-4 and abs(y0 - y1) < 1e-4:
            return
        uid = det_uuid(f"wire_{self._wire_idx}")
        self._wire_idx += 1
        self.elements.append(
            f'  (wire (pts (xy {x0:.3f} {y0:.3f}) (xy {x1:.3f} {y1:.3f}))\n'
            f'    (stroke (width 0) (type default)) (uuid "{uid}"))'
        )

    def label(self, net: str, x: float, y: float, angle: float = 0.0, justify: str = "left") -> None:
        uid = det_uuid(f"lbl_{self._lbl_idx}_{net}")
        self._lbl_idx += 1
        self.elements.append(
            f'  (label "{net}" (at {x:.3f} {y:.3f} {angle:.0f})\n'
            f'    (effects (font (size 1.143 1.143)) (justify {justify} bottom)) (uuid "{uid}"))'
        )

    def no_connect(self, ref: str, pnum: str) -> None:
        wx, wy, _ = self.placed_pins[(ref, pnum)]
        uid = det_uuid(f"nc_{self._nc_idx}_{ref}_{pnum}")
        self._nc_idx += 1
        self.elements.append(f'  (no_connect (at {wx:.3f} {wy:.3f}) (uuid "{uid}"))')

    def tie_pin(self, ref: str, pnum: str, net: str, stub_len: float = 3.81) -> None:
        """Attach a short clean wire stub from a pin outward and place a power symbol or net label."""
        wx, wy, wang = self.placed_pins[(ref, pnum)]
        # Pin orientation angle points INTO symbol body; outward direction is opposite (+180 deg)
        # In KiCad sheet coords (Y-down): 0=right, 90=up(-Y), 180=left, 270=down(+Y)
        out_ang = (wang + 180) % 360
        dx, dy = 0.0, 0.0
        if out_ang == 0:
            dx = stub_len
            lbl_ang, just = 0, "left"
        elif out_ang == 180:
            dx = -stub_len
            lbl_ang, just = 0, "right"
        elif out_ang == 90:
            dy = -stub_len
            lbl_ang, just = 90, "left"
        else:  # 270 -> down (+Y)
            dy = stub_len
            lbl_ang, just = 90, "right"

        ex = round(wx + dx, 3)
        ey = round(wy + dy, 3)
        self.wire(wx, wy, ex, ey)

        if net in {"GND", "+5V", "+3V3", "+1V8", "+0V85"}:
            # Place power symbol directly at stub end (no vertical elbow that could touch an adjacent 2.54mm pin!)
            if net == "GND" and out_ang == 90:
                ex2, ey2 = round(ex + 2.54, 3), round(ey + 2.54, 3)
                self.wire(ex, ey, ex2, ey)
                self.wire(ex2, ey, ex2, ey2)
                px, py = ex2, ey2
            elif net != "GND" and out_ang == 270:
                ex2, ey2 = round(ex + 2.54, 3), round(ey - 2.54, 3)
                self.wire(ex, ey, ex2, ey)
                self.wire(ex2, ey, ex2, ey2)
                px, py = ex2, ey2
            else:
                px, py = ex, ey
            pref = f"#PWR{self._pwr_idx:03d}"
            self._pwr_idx += 1
            self.place_symbol(net, pref, net, px, py)
        else:
            self.label(net, ex, ey, angle=lbl_ang, justify=just)

    def junction(self, x: float, y: float) -> None:
        uid = det_uuid(f"junc_{self._wire_idx}_{x:.2f}_{y:.2f}")
        self._wire_idx += 1
        self.elements.append(
            f'  (junction (at {x:.3f} {y:.3f}) (diameter 0) (color 0 0 0 0) (uuid "{uid}"))'
        )

    def tie_pin_group_bus(self, ref: str, pnums: Tuple[str, ...], net: str, stub_len: float = 5.08) -> None:
        """Bus a row of adjacent top or bottom power pins cleanly to one single power symbol."""
        pts = [self.placed_pins[(ref, p)] for p in pnums]
        _, wy0, wang0 = pts[0]
        out_ang = (wang0 + 180) % 360
        dy = -stub_len if out_ang == 90 else stub_len
        bus_y = round(wy0 + dy, 3)
        xs = sorted(p[0] for p in pts)
        # Draw horizontal bus line across all pins in group
        self.wire(xs[0], bus_y, xs[-1], bus_y)
        for idx, px in enumerate(xs):
            self.wire(px, wy0, px, bus_y)
            if 0 < idx < len(xs) - 1:
                self.junction(px, bus_y)
        # Attach single power symbol at middle pin x
        mid_x = xs[len(xs) // 2]
        if len(xs) % 2 == 0:
            self.junction(mid_x, bus_y)
        p_y = round(bus_y + (-2.54 if out_ang == 90 else 2.54), 3)
        self.wire(mid_x, bus_y, mid_x, p_y)
        pref = f"#PWR{self._pwr_idx:03d}"
        self._pwr_idx += 1
        self.place_symbol(net, pref, net, mid_x, p_y)

    def place_power_flag(self, net: str, x: float, y: float) -> None:
        """Place a PWR_FLAG tied cleanly to a power symbol or net label at (x, y)."""
        fref = f"#FLG{self._flg_idx:02d}"
        self._flg_idx += 1
        self.place_symbol("PWR_FLAG", fref, "PWR_FLAG", x, y)
        if net in {"GND", "+5V", "+3V3", "+1V8", "+0V85"}:
            pref = f"#PWR{self._pwr_idx:03d}"
            self._pwr_idx += 1
            if net == "GND":
                self.wire(x, y, x, y + 3.81)
                self.place_symbol("GND", pref, "GND", x, y + 3.81)
            else:
                self.wire(x, y, x + 5.08, y)
                self.place_symbol(net, pref, net, x + 5.08, y)
        else:
            self.wire(x, y, x + 5.08, y)
            self.label(net, x + 5.08, y, 0, "left")

    def place_vertical_two_pin(
        self,
        lib_sym: str,
        ref: str,
        val: str,
        x: float,
        y: float,
        net1: str,
        net2: str,
        footprint: Optional[str] = None,
        mpn: str = "",
    ) -> None:
        self.place_symbol(lib_sym, ref, val, x, y, rot=0, footprint=footprint, mpn=mpn, ref_offset=(2.54, -1.27), val_offset=(2.54, 1.27))
        self.tie_pin(ref, "1", net1, stub_len=2.54)
        self.tie_pin(ref, "2", net2, stub_len=2.54)

    def place_horiz_two_pin(
        self,
        lib_sym: str,
        ref: str,
        val: str,
        x: float,
        y: float,
        net1: str,
        net2: str,
        footprint: Optional[str] = None,
        mpn: str = "",
    ) -> None:
        # rot=90 puts pin 1 at left (x-3.81, y) and pin 2 at right (x+3.81, y)
        self.place_symbol(lib_sym, ref, val, x, y, rot=90, footprint=footprint, mpn=mpn, ref_offset=(-2.54, -3.81), val_offset=(-2.54, 3.81))
        self.tie_pin(ref, "1", net1, stub_len=3.81)
        self.tie_pin(ref, "2", net2, stub_len=3.81)

    def render(self) -> str:
        lib_section = "\n".join(self.symbols_raw[k] for k in self.used_libs)
        body = "\n".join(self.elements)
        return (
            f'(kicad_sch\n'
            f'  (version 20231120)\n'
            f'  (generator "eeschema")\n'
            f'  (generator_version "8.0")\n'
            f'  (uuid "{self.root_uuid}")\n'
            f'  (paper "A2")\n'
            f'  (title_block\n'
            f'    (title "SYNAPSE-M1 Edge Neuromorphic Computer Carrier Board")\n'
            f'    (date "2026-12-22")\n'
            f'    (rev "1.0")\n'
            f'    (company "SYNAPSE-M1 Hardware Architecture")\n'
            f'    (comment 1 "NC-1000 128-Core 1.05M-Neuron Digital Event-Driven ASIC")\n'
            f'    (comment 2 "4-Layer FR-4 86x62mm | <5W Peak | +0V85 Core / +1V8 IO / +3V3 Aux")\n'
            f'  )\n'
            f'  (lib_symbols\n'
            f'{lib_section}\n'
            f'  )\n'
            f'{body}\n'
            f'  (sheet_instances (path "/" (page "1")))\n'
            f')\n'
        )


def build_synapse_m1_schematic() -> None:
    lib_text = SYM_LIB_PATH.read_text(encoding="utf-8")
    symbols_raw, pins_map = parse_lib_symbols(lib_text)
    sb = SchematicBuilder(symbols_raw, pins_map)

    # =========================================================================
    # SECTION 1: POWER INPUT, OR-ING & TELEMETRY (Top-Left: x=25..195, y=25..185)
    # =========================================================================
    sb.add_section_box("1. POWER INPUT, PROTECTION & I2C TELEMETRY", 25.4, 25.4, 198.12, 182.88)

    # J1: USB-C Receptacle
    sb.place_symbol("USB_C_Receptacle", "J1", "USB_C_5V", 45.72, 66.04, mpn="USB4105-GF-A", ref_offset=(-8.89, -15.24), val_offset=(-8.89, 15.24))
    for p, net in [
        ("1", "VBUS_5V"), ("2", "VBUS_5V"), ("3", "USB_CC1"), ("4", "USB_CC2"),
        ("5", "USB_D+"), ("6", "USB_D-"), ("7", "GND"), ("8", "GND"), ("9", "GND"),
    ]:
        sb.tie_pin("J1", p, net, stub_len=5.08)

    # CC1/CC2 5.1k pulldowns
    sb.place_vertical_two_pin("R", "R1", "5.1k", 78.74, 58.42, "USB_CC1", "GND", "synapse_m1:R_0603", "RC0603FR-075K1L")
    sb.place_vertical_two_pin("R", "R2", "5.1k", 93.98, 58.42, "USB_CC2", "GND", "synapse_m1:R_0603", "RC0603FR-075K1L")

    # J2: 5V Robotics Aux Power
    sb.place_symbol("Conn_01x02", "J2", "AUX_5V_IN", 45.72, 114.3, mpn="B2B-XH-A", ref_offset=(-6.35, -7.62), val_offset=(-6.35, 7.62))
    sb.tie_pin("J2", "1", "VAUX_5V", stub_len=5.08)
    sb.tie_pin("J2", "2", "GND", stub_len=5.08)

    # D4, D5 Schottky OR-ing diodes & R7 0.05R Shunt
    sb.place_horiz_two_pin("D_Schottky", "D4", "SS34", 121.92, 55.88, "VBUS_5V", "V_OR_5V", "synapse_m1:D_SMA", "SS34-E3")
    sb.place_horiz_two_pin("D_Schottky", "D5", "SS34", 121.92, 76.20, "VAUX_5V", "V_OR_5V", "synapse_m1:D_SMA", "SS34-E3")
    sb.place_horiz_two_pin("R", "R7", "0.05R", 162.56, 66.04, "V_OR_5V", "+5V", "synapse_m1:R_1206", "CSR1206FKR050")

    # U5: INA226 I2C Power Telemetry Monitor
    sb.place_symbol("INA226_Monitor", "U5", "INA226", 127.0, 127.0, mpn="INA226AIDGSR", ref_offset=(-8.89, -10.16), val_offset=(-8.89, 10.16))
    for p, net, sl in [
        ("1", "V_OR_5V", 5.08), ("2", "+5V", 5.08), ("3", "+3V3", 12.70), ("4", "GND", 5.08),
        ("5", "I2C_SCL", 5.08), ("6", "I2C_SDA", 5.08), ("7", "GND", 5.08), ("8", "GND", 12.70),
    ]:
        sb.tie_pin("U5", p, net, stub_len=sl)
    sb.place_vertical_two_pin("C", "C7", "100nF", 167.64, 127.0, "+3V3", "GND", "synapse_m1:C_0603", "CL10B104KB8NNNC")

    # Power Flags (ensuring ERC sees valid power_out sources on all passive/inductor rails)
    sb.place_power_flag("GND", 40.64, 154.94)
    sb.place_power_flag("+5V", 63.50, 154.94)
    sb.place_power_flag("+3V3", 86.36, 154.94)
    sb.place_power_flag("+0V85", 109.22, 154.94)
    sb.place_power_flag("VBUS_5V", 132.08, 154.94)

    # =========================================================================
    # SECTION 2: DC-DC REGULATORS (+3V3, +0V85 CORE, +1V8 IO) (Bottom-Left)
    # =========================================================================
    sb.add_section_box("2. MULTI-RAIL POWER REGULATION (+3V3 / +0V85 CORE / +1V8 IO)", 25.4, 190.5, 198.12, 386.08)

    # U2: +3V3 Sync Buck (TPS62827)
    sb.place_symbol("TPS62827_Buck", "U2", "TPS62827_3V3", 71.12, 226.06, mpn="TPS62827DMQR", ref_offset=(-7.62, -7.62), val_offset=(-7.62, 7.62))
    for p, net in [("1", "+5V"), ("2", "+5V"), ("6", "GND"), ("3", "SW_3V3"), ("4", "FB_3V3"), ("5", "PG_3V3")]:
        sb.tie_pin("U2", p, net, stub_len=5.08)
    sb.place_vertical_two_pin("C", "C1", "10uF", 40.64, 226.06, "+5V", "GND", "synapse_m1:C_0805", "CL21A106KAYNNNE")
    sb.place_horiz_two_pin("L", "L1", "1.0uH", 111.76, 218.44, "SW_3V3", "+3V3", "synapse_m1:L_1210", "XFL3012-102ME")
    sb.place_vertical_two_pin("C", "C2", "22uF", 139.70, 226.06, "+3V3", "GND", "synapse_m1:C_0805", "CL21A226MAQNNNE")
    sb.place_vertical_two_pin("R", "R3", "100k", 157.48, 218.44, "+3V3", "FB_3V3", "synapse_m1:R_0603", "RC0603FR-07100KL")
    sb.place_vertical_two_pin("R", "R4", "22.1k", 157.48, 238.76, "FB_3V3", "GND", "synapse_m1:R_0603", "RC0603FR-0722K1L")
    sb.place_vertical_two_pin("R", "R17", "10k", 180.34, 226.06, "+1V8", "PG_3V3", "synapse_m1:R_0603", "RC0603FR-0710KL")

    # U3: +0V85 VDD_CORE Sync Buck (TPS62827)
    sb.place_symbol("TPS62827_Buck", "U3", "TPS62827_0V85", 71.12, 287.02, mpn="TPS62827DMQR", ref_offset=(-7.62, -7.62), val_offset=(-7.62, 7.62))
    for p, net in [("1", "+5V"), ("2", "+5V"), ("6", "GND"), ("3", "SW_0V85"), ("4", "FB_0V85"), ("5", "PG_CORE")]:
        sb.tie_pin("U3", p, net, stub_len=5.08)
    sb.place_vertical_two_pin("C", "C3", "10uF", 40.64, 287.02, "+5V", "GND", "synapse_m1:C_0805", "CL21A106KAYNNNE")
    sb.place_horiz_two_pin("L", "L2", "0.47uH", 111.76, 279.40, "SW_0V85", "+0V85", "synapse_m1:L_1210", "XFL3012-471ME")
    sb.place_vertical_two_pin("C", "C4", "22uF", 139.70, 287.02, "+0V85", "GND", "synapse_m1:C_0805", "CL21A226MAQNNNE")
    sb.place_vertical_two_pin("R", "R5", "41.2k", 157.48, 279.40, "+0V85", "FB_0V85", "synapse_m1:R_0603", "RC0603FR-0741K2L")
    sb.place_vertical_two_pin("R", "R6", "100k", 157.48, 299.72, "FB_0V85", "GND", "synapse_m1:R_0603", "RC0603FR-07100KL")
    sb.place_vertical_two_pin("R", "R18", "10k", 180.34, 287.02, "+1V8", "PG_CORE", "synapse_m1:R_0603", "RC0603FR-0710KL")

    # U4: +1V8 VDD_IO Low-Noise LDO (TLV75718P)
    sb.place_symbol("TLV75718P_LDO", "U4", "TLV75718P_1V8", 71.12, 347.98, mpn="TLV75718PDBVR", ref_offset=(-7.62, -7.62), val_offset=(-7.62, 7.62))
    for p, net in [("1", "+3V3"), ("3", "+3V3"), ("2", "GND"), ("5", "+1V8")]:
        sb.tie_pin("U4", p, net, stub_len=5.08)
    sb.no_connect("U4", "4")
    sb.place_vertical_two_pin("C", "C5", "4.7uF", 40.64, 347.98, "+3V3", "GND", "synapse_m1:C_0603", "CL10A475KO8NNNC")
    sb.place_vertical_two_pin("C", "C6", "4.7uF", 114.30, 347.98, "+1V8", "GND", "synapse_m1:C_0603", "CL10A475KO8NNNC")

    # =========================================================================
    # SECTION 3: NC-1000 NEUROMORPHIC ASIC, CLOCK, FLASH & DECOUPLING (Center)
    # =========================================================================
    sb.add_section_box("3. NC-1000 128-CORE NEUROMORPHIC ASIC, CLOCK & QSPI FLASH", 205.74, 25.4, 419.1, 386.08)

    # U1: NC-1000 ASIC
    sb.place_symbol("NC1000_ASIC", "U1", "NC-1000", 312.42, 134.62, mpn="NC1000-QFN64-ES1", ref_offset=(-20.32, -35.56), val_offset=(-20.32, 35.56))
    # Bus top power groups and bottom GND group cleanly to single power symbols
    sb.tie_pin_group_bus("U1", ("1", "2", "16", "24", "33", "49", "61"), "+0V85", stub_len=5.08)
    sb.tie_pin_group_bus("U1", ("4", "14", "31", "47", "55", "64"), "+1V8", stub_len=5.08)
    sb.tie_pin_group_bus("U1", ("3", "15", "23", "32", "34", "48", "50", "56", "62", "65"), "GND", stub_len=5.08)
    u1_sig_map = {
        "5": "CLK_IN", "6": "RESET_N", "7": "BOOT_SEL", "63": "TEST_EN",
        "12": "PG_CORE", "13": "PG_3V3", "8": "HOST_TX_TO_NC", "9": "NC_TX_TO_HOST",
        "10": "I2C_SCL", "11": "I2C_SDA", "17": "QSPI_CS_N", "18": "QSPI_CLK",
        "19": "QSPI_D0", "20": "QSPI_D1", "21": "QSPI_D2", "22": "QSPI_D3",
        "25": "JTAG_TCK", "26": "JTAG_TMS", "27": "JTAG_TDI", "28": "JTAG_TDO",
        "29": "LED_SPK", "30": "LED_LRN",
        "57": "AER_A_D0", "58": "AER_A_D1", "59": "AER_A_REQ", "60": "AER_A_ACK",
        "51": "AER_B_D0", "52": "AER_B_D1", "53": "AER_B_REQ", "54": "AER_B_ACK",
        "41": "DVS_INT", "42": "DVS_CS_N", "43": "DVS_SCK", "44": "DVS_MOSI",
        "45": "DVS_MISO", "46": "DVS_SYNC",
        "35": "PWM0", "36": "PWM1", "37": "PWM2", "38": "PWM3",
        "39": "GPIO_SPK0", "40": "GPIO_SPK1",
    }
    for p, net in u1_sig_map.items():
        sb.tie_pin("U1", p, net, stub_len=7.62)

    # Core & I/O Decoupling Bank
    for idx, (cref, cval, cfp, cmpn, cnet) in enumerate([
        ("C12", "100nF", "synapse_m1:C_0603", "CL10B104KB8NNNC", "+0V85"),
        ("C13", "100nF", "synapse_m1:C_0603", "CL10B104KB8NNNC", "+0V85"),
        ("C15", "100nF", "synapse_m1:C_0603", "CL10B104KB8NNNC", "+0V85"),
        ("C16", "100nF", "synapse_m1:C_0603", "CL10B104KB8NNNC", "+0V85"),
        ("C19", "10uF",  "synapse_m1:C_0805", "CL21A106KAYNNNE", "+0V85"),
        ("C17", "100nF", "synapse_m1:C_0603", "CL10B104KB8NNNC", "+1V8"),
        ("C18", "100nF", "synapse_m1:C_0603", "CL10B104KB8NNNC", "+1V8"),
    ]):
        sb.place_vertical_two_pin("C", cref, cval, 226.06 + idx * 17.78, 226.06, cnet, "GND", cfp, cmpn)

    # Y1: 50 MHz 1.8V MEMS Clock + R16 Series Damping + C11
    sb.place_symbol("MEMS_OSC_50MHz", "Y1", "50MHz_1V8", 241.30, 279.40, mpn="DSC6001CI2A-050.0000", ref_offset=(-7.62, -7.62), val_offset=(-7.62, 7.62))
    for p, net in [("1", "+1V8"), ("4", "+1V8"), ("2", "GND"), ("3", "CLK_50M_RAW")]:
        sb.tie_pin("Y1", p, net, stub_len=5.08)
    sb.place_horiz_two_pin("R", "R16", "33R", 279.40, 279.40, "CLK_50M_RAW", "CLK_IN", "synapse_m1:R_0603", "RC0603FR-0733RL")
    sb.place_vertical_two_pin("C", "C11", "100nF", 220.98, 279.40, "+1V8", "GND", "synapse_m1:C_0603", "CL10B104KB8NNNC")

    # Reset RC, Boot/Test straps, I2C pull-ups
    sb.place_vertical_two_pin("R", "R8",  "10k",  312.42, 266.70, "+1V8", "RESET_N", "synapse_m1:R_0603", "RC0603FR-0710KL")
    sb.place_vertical_two_pin("C", "C14", "100nF", 312.42, 292.10, "RESET_N", "GND", "synapse_m1:C_0603", "CL10B104KB8NNNC")
    sb.place_vertical_two_pin("R", "R9",  "10k",  332.74, 279.40, "BOOT_SEL", "GND", "synapse_m1:R_0603", "RC0603FR-0710KL")
    sb.place_vertical_two_pin("R", "R15", "10k",  353.06, 279.40, "TEST_EN", "GND", "synapse_m1:R_0603", "RC0603FR-0710KL")
    sb.place_vertical_two_pin("R", "R10", "4.7k", 373.38, 279.40, "+1V8", "I2C_SCL", "synapse_m1:R_0603", "RC0603FR-074K7L")
    sb.place_vertical_two_pin("R", "R11", "4.7k", 393.70, 279.40, "+1V8", "I2C_SDA", "synapse_m1:R_0603", "RC0603FR-074K7L")

    # U6: W25Q128JW 1.8V 16MB QSPI Flash
    sb.place_symbol("W25Q128JW_Flash", "U6", "W25Q128JW", 266.70, 345.44, mpn="W25Q128JWSSIQ", ref_offset=(-8.89, -10.16), val_offset=(-8.89, 10.16))
    for p, net in [
        ("1", "QSPI_CS_N"), ("6", "QSPI_CLK"), ("8", "+1V8"), ("4", "GND"),
        ("5", "QSPI_D0"), ("2", "QSPI_D1"), ("3", "QSPI_D2"), ("7", "QSPI_D3"),
    ]:
        sb.tie_pin("U6", p, net, stub_len=5.08)
    sb.place_vertical_two_pin("C", "C8", "100nF", 226.06, 345.44, "+1V8", "GND", "synapse_m1:C_0603", "CL10B104KB8NNNC")

    # Mounting Holes H1..H4
    for idx, href in enumerate(("H1", "H2", "H3", "H4")):
        hx = 335.28 + idx * 20.32
        sb.place_symbol("MountingHole_Pad", href, "M3_GND", hx, 347.98, mpn="M3_PTH_GND", ref_offset=(-3.81, -5.08), val_offset=(-3.81, 5.08))
        sb.tie_pin(href, "1", "GND", stub_len=2.54)

    # =========================================================================
    # SECTION 4: HOST BRIDGE, AER EXPANSION, DVS, ROBOTICS & LEDS (Right)
    # =========================================================================
    sb.add_section_box("4. HOST BRIDGE, AER MESH PORTS, DVS CAMERA, PWM & LEDS", 426.72, 25.4, 574.04, 386.08)

    # U7: CP2102N USB-to-1.8V UART Bridge
    sb.place_symbol("CP2102N_Bridge", "U7", "CP2102N", 472.44, 68.58, mpn="CP2102N-A02-GQFN20", ref_offset=(-10.16, -12.70), val_offset=(-10.16, 12.70))
    for p, net, sl in [
        ("1", "VBUS_5V", 5.08), ("2", "+3V3", 5.08), ("3", "+1V8", 12.70), ("4", "GND", 5.08),
        ("5", "USB_D+", 5.08), ("6", "USB_D-", 5.08), ("7", "HOST_TX_TO_NC", 5.08), ("8", "NC_TX_TO_HOST", 5.08),
        ("9", "RESET_N", 5.08), ("11", "+5V", 5.08), ("12", "GND", 10.16),
    ]:
        sb.tie_pin("U7", p, net, stub_len=sl)
    sb.no_connect("U7", "10")
    sb.place_vertical_two_pin("C", "C9",  "100nF", 528.32, 63.50, "+3V3", "GND", "synapse_m1:C_0603", "CL10B104KB8NNNC")
    sb.place_vertical_two_pin("C", "C10", "100nF", 548.64, 63.50, "+1V8", "GND", "synapse_m1:C_0603", "CL10B104KB8NNNC")

    # J5: AER Mesh Port A (6-pin)
    sb.place_symbol("Conn_01x06", "J5", "AER_MESH_A", 472.44, 132.08, mpn="M20-9990646", ref_offset=(-6.35, -10.16), val_offset=(-6.35, 10.16))
    for p, net in [("1", "+1V8"), ("2", "AER_A_D0"), ("3", "AER_A_D1"), ("4", "AER_A_REQ"), ("5", "AER_A_ACK"), ("6", "GND")]:
        sb.tie_pin("J5", p, net, stub_len=5.08)

    # J6: AER Mesh Port B (6-pin)
    sb.place_symbol("Conn_01x06", "J6", "AER_MESH_B", 538.48, 132.08, mpn="M20-9990646", ref_offset=(-6.35, -10.16), val_offset=(-6.35, 10.16))
    for p, net in [("1", "+1V8"), ("2", "AER_B_D0"), ("3", "AER_B_D1"), ("4", "AER_B_REQ"), ("5", "AER_B_ACK"), ("6", "GND")]:
        sb.tie_pin("J6", p, net, stub_len=5.08)

    # J3: DVS Event Camera (8-pin)
    sb.place_symbol("Conn_01x08", "J3", "DVS_CAMERA", 472.44, 200.66, mpn="M20-9990846", ref_offset=(-6.35, -12.70), val_offset=(-6.35, 12.70))
    for p, net in [
        ("1", "+3V3"), ("2", "DVS_CS_N"), ("3", "DVS_SCK"), ("4", "DVS_MOSI"),
        ("5", "DVS_MISO"), ("6", "DVS_INT"), ("7", "DVS_SYNC"), ("8", "GND"),
    ]:
        sb.tie_pin("J3", p, net, stub_len=5.08)

    # J4: Robotics PWM & Spike GPIO (8-pin)
    sb.place_symbol("Conn_01x08", "J4", "ROBOTICS_PWM", 538.48, 200.66, mpn="M20-9990846", ref_offset=(-6.35, -12.70), val_offset=(-6.35, 12.70))
    for p, net in [
        ("1", "+5V"), ("2", "PWM0"), ("3", "PWM1"), ("4", "PWM2"),
        ("5", "PWM3"), ("6", "GPIO_SPK0"), ("7", "GPIO_SPK1"), ("8", "GND"),
    ]:
        sb.tie_pin("J4", p, net, stub_len=5.08)

    # J7: JTAG / SWD Debug Header (6-pin)
    sb.place_symbol("Conn_01x06", "J7", "JTAG_DEBUG", 472.44, 274.32, mpn="M20-9990646", ref_offset=(-6.35, -10.16), val_offset=(-6.35, 10.16))
    for p, net in [("1", "+1V8"), ("2", "JTAG_TCK"), ("3", "JTAG_TMS"), ("4", "JTAG_TDI"), ("5", "JTAG_TDO"), ("6", "GND")]:
        sb.tie_pin("J7", p, net, stub_len=5.08)

    # Status LEDs: D1 (PWR Green), D2 (SPK Cyan via Q1), D3 (LRN Amber via Q2)
    sb.place_vertical_two_pin("R",   "R12", "1k",      449.58, 330.20, "+3V3", "LED_PWR_A", "synapse_m1:R_0603", "RC0603FR-071KL")
    sb.place_vertical_two_pin("LED", "D1",  "PWR_GRN", 449.58, 355.60, "LED_PWR_A", "GND",  "synapse_m1:LED_0805", "LTST-C170KGKT")

    sb.place_vertical_two_pin("R",   "R13", "330R",    482.60, 322.58, "+3V3", "LED_SPK_A", "synapse_m1:R_0603", "RC0603FR-07330RL")
    sb.place_vertical_two_pin("LED", "D2",  "SPK_CYN", 482.60, 345.44, "LED_SPK_A", "LED_SPK_K", "synapse_m1:LED_0805", "LTST-C170TBKT")
    sb.place_symbol("NMOS_SOT23", "Q1", "DMG1012T", 502.92, 368.30, mpn="DMG1012T-7", ref_offset=(-5.08, -6.35), val_offset=(-5.08, 6.35))
    sb.tie_pin("Q1", "1", "LED_SPK", stub_len=5.08)
    sb.tie_pin("Q1", "3", "LED_SPK_K", stub_len=5.08)
    sb.tie_pin("Q1", "2", "GND", stub_len=5.08)

    sb.place_vertical_two_pin("R",   "R14", "330R",    535.94, 322.58, "+3V3", "LED_LRN_A", "synapse_m1:R_0603", "RC0603FR-07330RL")
    sb.place_vertical_two_pin("LED", "D3",  "LRN_AMB", 535.94, 345.44, "LED_LRN_A", "LED_LRN_K", "synapse_m1:LED_0805", "LTST-C170KSKT")
    sb.place_symbol("NMOS_SOT23", "Q2", "DMG1012T", 556.26, 368.30, mpn="DMG1012T-7", ref_offset=(-5.08, -6.35), val_offset=(-5.08, 6.35))
    sb.tie_pin("Q2", "1", "LED_LRN", stub_len=5.08)
    sb.tie_pin("Q2", "3", "LED_LRN_K", stub_len=5.08)
    sb.tie_pin("Q2", "2", "GND", stub_len=5.08)

    SCH_PATH.write_text(sb.render(), encoding="utf-8")
    print(f"Wrote {SCH_PATH} ({len(sb.placed_pins)} placed pins across {len(sb.used_libs)} unique symbols)")


if __name__ == "__main__":
    build_synapse_m1_schematic()
