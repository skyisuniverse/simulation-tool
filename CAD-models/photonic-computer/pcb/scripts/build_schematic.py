#!/usr/bin/env python3
"""Build the complete LUMA-8P Electro-Optic Control Board schematic via KiCad IPC API.

Clean A3 sheet layout with zero label overlaps, bus-tied multi-pin power rails,
proper PWR_FLAG wiring for zero-error/zero-warning ERC, and exact MPN/Footprint metadata.
"""

from __future__ import annotations

import uuid
from pathlib import Path
from typing import Dict, List

from cad import kicad_sch
from kicode.geometry import Vector2
from kicode.schematic_types import (
    Junction,
    LocalLabel,
    NoConnectMarker,
    SchematicLine,
    SchematicLineType,
    SchematicText,
)

PCB_DIR = Path(__file__).resolve().parents[1]
SCH_PATH = PCB_DIR / "luma8p_ctrl.kicad_sch"


def _snap(mm: float) -> float:
    return round(mm / 2.54) * 2.54


def _v(x_mm: float, y_mm: float) -> Vector2:
    return Vector2.from_xy_mm(x_mm, y_mm)


def _offset(p: Vector2, dx_mm: float = 0.0, dy_mm: float = 0.0) -> Vector2:
    return Vector2.from_xy(
        p.x + int(round(dx_mm * 1_000_000)),
        p.y + int(round(dy_mm * 1_000_000)),
    )


def _pin_pos(sym, pin_num: str) -> Vector2:
    for p in sym.definition.pins:
        if p.number == pin_num:
            return sym.position + p.position
    raise KeyError(f"Pin {pin_num!r} not found on {sym.reference}")


def _write_blank_a3_schematic() -> None:
    sch_uuid = str(uuid.uuid5(uuid.NAMESPACE_DNS, "luma8p.ctrl.schematic.v1"))
    text = f"""(kicad_sch
  (version 20250114)
  (generator "eeschema")
  (generator_version "10.0")
  (uuid "{sch_uuid}")
  (paper "A3")
  (title_block
    (title "LUMA-8P Desktop Photonic AI Workstation — Electro-Optic Control Board")
    (date "2026-12-22")
    (rev "1.0")
    (company "LUMA Photonics Architecture")
    (comment 1 "160x110 mm 2-Layer Mixed-Signal Control PCB (STM32G474 + DAC80508 + OPA4380 + DRV8871)")
    (comment 2 "Matched to cad/params.py (M3 Mounting Holes at 8,8 / 152,8 / 8,102 / 152,102)")
  )
  (lib_symbols)
  (sheet_instances
    (path "/"
      (page "1")
    )
  )
  (embedded_fonts no)
)
"""
    SCH_PATH.write_text(text, encoding="utf-8")


def main() -> None:
    _write_blank_a3_schematic()

    with kicad_sch.edit(str(SCH_PATH)) as s:
        syms: Dict[str, object] = {}
        new_items: List[object] = []
        pwr_idx = [0]

        def place(lib_sym: str, ref: str, x: float, y: float, val: str | None = None):
            inst = s.place_symbol_from_library(f"luma8p:{lib_sym}", _v(_snap(x), _snap(y)), reference=ref)
            if val is not None:
                inst.value = val
                s.update_items(inst)
            syms[ref] = inst
            return inst

        def add_wire(p1: Vector2, p2: Vector2) -> None:
            if abs(p1.x - p2.x) < 10 and abs(p1.y - p2.y) < 10:
                return
            w = SchematicLine()
            w.type = SchematicLineType.SLT_WIRE
            w.start = p1
            w.end = p2
            new_items.append(w)

        def add_junction(pos: Vector2) -> None:
            j = Junction()
            j.position = pos
            new_items.append(j)

        def add_label(name: str, pos: Vector2) -> None:
            lbl = LocalLabel()
            lbl.text.value = name
            lbl.position = pos
            new_items.append(lbl)

        def add_pwr(net_name: str, pos: Vector2) -> None:
            pwr_idx[0] += 1
            s.place_symbol_from_library(f"luma8p:{net_name}", pos, reference=f"#PWR{pwr_idx[0]:03d}")

        def add_nc(pos: Vector2) -> None:
            nc = NoConnectMarker()
            nc.position = pos
            new_items.append(nc)

        def add_banner(title: str, cx: float, y: float) -> None:
            t = SchematicText()
            t.value = title
            t.position = _v(_snap(cx), _snap(y))
            new_items.append(t)

        def stub_left(sym_ref: str, pin: str, net_name: str, length_mm: float = 12.70) -> None:
            """Wire left from a left-side pin; label placed far left so text stays clear of pin."""
            p0 = _pin_pos(syms[sym_ref], pin)
            if net_name in ("GND", "+24V_IN", "+12V_SYS", "+5V_ANA", "+3V3_DIG", "+3V3_ANA"):
                p1 = _offset(p0, dx_mm=-5.08)
                add_wire(p0, p1)
                add_pwr(net_name, p1)
            else:
                p1 = _offset(p0, dx_mm=-length_mm)
                add_wire(p0, p1)
                add_label(net_name, p1)

        def stub_right(sym_ref: str, pin: str, net_name: str, length_mm: float = 7.62) -> None:
            """Wire right from a right-side pin; label runs further right, clear of IC body."""
            p0 = _pin_pos(syms[sym_ref], pin)
            p1 = _offset(p0, dx_mm=length_mm)
            add_wire(p0, p1)
            if net_name in ("GND", "+24V_IN", "+12V_SYS", "+5V_ANA", "+3V3_DIG", "+3V3_ANA"):
                add_pwr(net_name, p1)
            else:
                add_label(net_name, p1)

        def stub_vert(sym_ref: str, pin: str, net_name: str, dy_mm: float) -> None:
            p0 = _pin_pos(syms[sym_ref], pin)
            p1 = _offset(p0, dy_mm=dy_mm)
            add_wire(p0, p1)
            if net_name in ("GND", "+24V_IN", "+12V_SYS", "+5V_ANA", "+3V3_DIG", "+3V3_ANA"):
                add_pwr(net_name, p1)
            else:
                add_label(net_name, p1)

        def tie_pins_bus(sym_ref: str, pins: List[str], net_name: str, dy_mm: float) -> None:
            """Tie multiple top/bottom power or ground pins onto one horizontal bus rail with one symbol."""
            pts = [_pin_pos(syms[sym_ref], p) for p in pins]
            pts.sort(key=lambda v: v.x)
            bus_y = pts[0].y + int(round(dy_mm * 1_000_000))
            bus_pts = [Vector2.from_xy(p.x, bus_y) for p in pts]
            for p0, bp in zip(pts, bus_pts):
                add_wire(p0, bp)
            for i in range(len(bus_pts) - 1):
                add_wire(bus_pts[i], bus_pts[i + 1])
            for bp in bus_pts[1:-1]:
                add_junction(bp)
            mid = bus_pts[len(bus_pts) // 2]
            if len(bus_pts) >= 3 and len(bus_pts) % 2 == 1:
                pass  # mid already has a junction
            elif len(bus_pts) == 2:
                # Attach power symbol on the rightmost bus end
                mid = bus_pts[-1]
            tail = _offset(mid, dy_mm=(2.54 if dy_mm > 0 else -2.54))
            add_wire(mid, tail)
            if mid not in (bus_pts[0], bus_pts[-1]):
                add_junction(mid)
            add_pwr(net_name, tail)

        def nc_pin(sym_ref: str, pin: str) -> None:
            add_nc(_pin_pos(syms[sym_ref], pin))

        def passive(lib_sym: str, ref: str, val: str, x: float, y: float, net1: str, net2: str) -> None:
            """Place vertical 2-pin passive (pin 1 top, pin 2 bottom) with clean 2.54 mm stubs."""
            place(lib_sym, ref, x, y, val=val)
            stub_vert(ref, "1", net1, dy_mm=-2.54)
            stub_vert(ref, "2", net2, dy_mm=2.54)

        # =====================================================================
        # SECTION 1: POWER ENTRY & MULTI-RAIL REGULATORS (Top-Left)
        # =====================================================================
        add_banner("1. POWER ENTRY (24V DC) & MULTI-RAIL REGULATION (+12V_SYS, +5V_ANA, +3V3_DIG, +3V3_ANA)", 104.14, 15.24)

        # Proper wired PWR_FLAGs for passive-fed power rails (+24V_IN, +12V_SYS, +5V_ANA, GND)
        for idx, (rail, fx) in enumerate([
            ("GND", 27.94), ("+24V_IN", 45.72), ("+12V_SYS", 66.04), ("+5V_ANA", 86.36)
        ], start=1):
            p_top = _v(_snap(fx), _snap(22.86))
            p_bot = _v(_snap(fx), _snap(27.94))
            add_wire(p_top, p_bot)
            if rail == "GND":
                s.place_symbol_from_library("luma8p:PWR_FLAG", p_top, reference=f"#FLG{idx:02d}")
                s.place_symbol_from_library("luma8p:GND", p_bot, reference=f"#PWRF{idx:02d}")
            else:
                s.place_symbol_from_library(f"luma8p:{rail}", p_top, reference=f"#PWRF{idx:02d}")
                s.place_symbol_from_library("luma8p:PWR_FLAG", p_bot, reference=f"#FLG{idx:02d}")

        # J1: 24V Input + F1 + D1 + C1, C2
        place("Conn_01x02_Pwr", "J1", 25.40, 48.26, val="24V_IN")
        stub_right("J1", "1", "VIN_RAW", length_mm=5.08)
        stub_right("J1", "2", "GND", length_mm=5.08)

        passive("Fuse", "F1", "5A", 48.26, 48.26, "VIN_RAW", "+24V_IN")
        passive("D_TVS", "D1", "SMBJ28A", 60.96, 48.26, "GND", "+24V_IN")
        passive("C", "C1", "10uF_50V", 73.66, 48.26, "+24V_IN", "GND")
        passive("C", "C2", "100nF_50V", 86.36, 48.26, "+24V_IN", "GND")

        # U3 (+3V3_DIG) & U4 (+3V3_ANA) Ultra-Low-Noise LDOs side-by-side in top-center
        place("ADM7150_3V3", "U3", 119.38, 45.72, val="ADM7150-3.3")
        stub_left("U3", "8", "+5V_ANA")
        stub_left("U3", "5", "+5V_ANA")
        stub_left("U3", "7", "U3_VREG", length_mm=10.16)
        stub_left("U3", "6", "U3_REF", length_mm=10.16)
        stub_right("U3", "1", "+3V3_DIG")
        stub_right("U3", "2", "+3V3_DIG")
        stub_right("U3", "3", "U3_BYP")
        tie_pins_bus("U3", ["4", "9"], "GND", dy_mm=2.54)
        passive("C", "C11", "10uF", 154.94, 45.72, "U3_VREG", "GND")
        passive("C", "C12", "1uF", 165.10, 45.72, "U3_REF", "GND")
        passive("C", "C13", "10uF", 175.26, 45.72, "+3V3_DIG", "GND")
        passive("C", "C14", "1uF", 185.42, 45.72, "U3_BYP", "GND")

        # U1: TPS54560B (24V -> +12V_SYS)
        place("TPS54560B", "U1", 43.18, 81.28, val="TPS54560B")
        stub_left("U1", "2", "+24V_IN")
        stub_left("U1", "3", "U1_EN", length_mm=10.16)
        stub_left("U1", "4", "U1_RT", length_mm=10.16)
        stub_left("U1", "6", "U1_COMP", length_mm=10.16)
        stub_right("U1", "1", "U1_BOOT")
        stub_right("U1", "8", "U1_SW")
        stub_right("U1", "5", "U1_FB")
        tie_pins_bus("U1", ["7", "9"], "GND", dy_mm=2.54)

        passive("R", "R1", "100k", 71.12, 81.28, "+24V_IN", "U1_EN")
        passive("R", "R2", "100k", 81.28, 81.28, "U1_RT", "GND")
        passive("C", "C3", "10nF", 91.44, 81.28, "U1_COMP", "GND")
        passive("C", "C4", "100nF", 101.60, 81.28, "U1_BOOT", "U1_SW")
        passive("L_Power7", "L1", "15uH", 114.30, 81.28, "U1_SW", "+12V_SYS")
        passive("D_Schottky", "D2", "SS54", 127.00, 81.28, "GND", "U1_SW")
        passive("R", "R3", "100k", 139.70, 81.28, "+12V_SYS", "U1_FB")
        passive("R", "R4", "7.15k", 149.86, 81.28, "U1_FB", "GND")
        passive("C", "C5", "22uF", 162.56, 81.28, "+12V_SYS", "GND")
        passive("C", "C6", "100nF", 175.26, 81.28, "+12V_SYS", "GND")

        # U2: LMR14030 (+12V_SYS -> +5V_ANA) + U4 (+3V3_ANA LDO)
        place("BUCK_12V_5V", "U2", 43.18, 116.84, val="LMR14030")
        stub_left("U2", "2", "+12V_SYS")
        stub_left("U2", "3", "+12V_SYS")
        stub_left("U2", "4", "U2_SS", length_mm=10.16)
        stub_right("U2", "1", "U2_BOOT")
        stub_right("U2", "8", "U2_SW")
        stub_right("U2", "5", "U2_FB")
        stub_right("U2", "6", "PWR_OK")
        stub_vert("U2", "7", "GND", dy_mm=2.54)

        passive("C", "C7", "10uF", 68.58, 116.84, "+12V_SYS", "GND")
        passive("C", "C8", "10nF", 78.74, 116.84, "U2_SS", "GND")
        passive("C", "C9", "100nF", 88.90, 116.84, "U2_BOOT", "U2_SW")
        passive("L_Power5", "L2", "4.7uH", 99.06, 116.84, "U2_SW", "+5V_ANA")
        passive("R", "R5", "47k", 109.22, 116.84, "+5V_ANA", "U2_FB")
        passive("R", "R6", "8.45k", 119.38, 116.84, "U2_FB", "GND")
        passive("C", "C10", "22uF", 129.54, 116.84, "+5V_ANA", "GND")

        place("ADM7150_3V3", "U4", 162.56, 116.84, val="ADM7150-3.3")
        stub_left("U4", "8", "+5V_ANA")
        stub_left("U4", "5", "+5V_ANA")
        stub_left("U4", "7", "U4_VREG", length_mm=10.16)
        stub_left("U4", "6", "U4_REF", length_mm=10.16)
        stub_right("U4", "1", "+3V3_ANA")
        stub_right("U4", "2", "+3V3_ANA")
        stub_right("U4", "3", "U4_BYP")
        tie_pins_bus("U4", ["4", "9"], "GND", dy_mm=2.54)
        passive("C", "C15", "10uF", 195.58, 116.84, "U4_VREG", "GND")
        passive("C", "C16", "1uF", 205.74, 116.84, "U4_REF", "GND")
        passive("C", "C17", "10uF", 215.90, 116.84, "+3V3_ANA", "GND")
        passive("C", "C18", "1uF", 226.06, 116.84, "U4_BYP", "GND")

        # =====================================================================
        # SECTION 2: MCU CONTROLLER, USB-C, CLOCK, SWD, OLED & STATUS (Bottom-Left)
        # =====================================================================
        add_banner("2. SUPERVISORY MCU (STM32G474), USB-C HOST, 16MHz CLOCK, SWD & OLED TELEMETRY", 104.14, 144.78)

        place("STM32G474_LQFP48", "U5", 116.84, 210.82, val="STM32G474CBT6")
        # Clean top power buses
        tie_pins_bus("U5", ["1", "24", "36", "48"], "+3V3_DIG", dy_mm=-5.08)
        stub_vert("U5", "9", "+3V3_ANA", dy_mm=-10.16)
        tie_pins_bus("U5", ["8", "23", "35", "47"], "GND", dy_mm=5.08)
        for p in ("2", "3", "4", "30", "31", "45", "46"):
            nc_pin("U5", p)

        for p, net in [
            ("5", "OSC_IN"), ("6", "OSC_OUT"), ("7", "NRST"), ("44", "BOOT0"),
            ("32", "USB_D-"), ("33", "USB_D+"), ("34", "SWDIO"), ("37", "SWCLK"),
            ("42", "UART_TX"), ("43", "UART_RX"), ("10", "NTC_ADC"),
            ("11", "INTERLOCK_N"), ("12", "LASER_FLT"), ("13", "PWR_OK"),
        ]:
            stub_left("U5", p, net, length_mm=15.24)

        for p, net in [
            ("15", "SPI1_SCK"), ("16", "SPI1_MISO"), ("17", "SPI1_MOSI"),
            ("14", "DAC_CS_N"), ("18", "DAC_LDAC"),
            ("25", "SPI2_SCK"), ("26", "SPI2_MISO"), ("27", "SPI2_MOSI"),
            ("28", "ADC_CS_N"), ("29", "EXP_CS_N"),
            ("38", "I2C1_SCL"), ("39", "I2C1_SDA"),
            ("40", "TEC_PWM_A"), ("41", "TEC_PWM_B"),
            ("19", "LASER_EN"), ("20", "FAN_PWM"), ("21", "LED_STAT"), ("22", "FAN_TACH"),
        ]:
            stub_right("U5", p, net, length_mm=5.08)

        # MCU decoupling, 16MHz crystal, reset, boot, I2C pull-ups, status LEDs
        passive("C", "C19", "100nF", 22.86, 162.56, "+3V3_DIG", "GND")
        passive("C", "C20", "100nF", 33.02, 162.56, "+3V3_DIG", "GND")
        passive("C", "C21", "100nF", 43.18, 162.56, "+3V3_ANA", "GND")
        passive("Crystal", "Y1", "16MHz", 55.88, 162.56, "OSC_IN", "OSC_OUT")
        passive("C", "C22", "18pF", 66.04, 162.56, "OSC_IN", "GND")
        passive("C", "C23", "18pF", 76.20, 162.56, "OSC_OUT", "GND")
        passive("R", "R7", "10k", 22.86, 187.96, "+3V3_DIG", "NRST")
        passive("C", "C24", "100nF", 33.02, 187.96, "NRST", "GND")
        passive("R", "R8", "10k", 43.18, 187.96, "BOOT0", "GND")
        passive("R", "R11", "4.7k", 55.88, 187.96, "+3V3_DIG", "I2C1_SCL")
        passive("R", "R12", "4.7k", 68.58, 187.96, "+3V3_DIG", "I2C1_SDA")
        passive("R", "R13", "1k", 157.48, 162.56, "+3V3_DIG", "LED_PWR_A")
        passive("LED", "LD1", "GREEN", 167.64, 162.56, "LED_PWR_A", "GND")
        passive("R", "R14", "1k", 180.34, 162.56, "LED_STAT", "LED_STAT_A")
        passive("LED", "LD2", "AMBER", 190.50, 162.56, "LED_STAT_A", "GND")

        # J2: USB-C Host + R9/R10 CC pull-downs
        place("USB_C_Receptacle", "J2", 27.94, 233.68, val="USB_C_HOST")
        for p, net in [
            ("1", "GND"), ("2", "USB_VBUS"), ("3", "USB_CC1"), ("4", "USB_D+"),
            ("5", "USB_D-"), ("8", "USB_D-"), ("9", "USB_D+"), ("10", "USB_CC2"),
            ("11", "USB_VBUS"), ("12", "GND"), ("13", "GND"),
        ]:
            stub_right("J2", p, net, length_mm=5.08)
        nc_pin("J2", "6")
        nc_pin("J2", "7")
        passive("R", "R9", "5.1k", 58.42, 233.68, "USB_CC1", "GND")
        passive("R", "R10", "5.1k", 68.58, 233.68, "USB_CC2", "GND")

        # J3 (SWD/UART) & J4 (OLED I2C)
        place("Conn_01x06", "J3", 182.88, 200.66, val="SWD_UART")
        for p, net in [("1", "+3V3_DIG"), ("2", "SWDIO"), ("3", "SWCLK"), ("4", "GND"), ("5", "UART_TX"), ("6", "UART_RX")]:
            stub_left("J3", p, net, length_mm=12.70)

        place("Conn_01x04", "J4", 182.88, 231.14, val="OLED_I2C")
        for p, net in [("1", "+3V3_DIG"), ("2", "GND"), ("3", "I2C1_SCL"), ("4", "I2C1_SDA")]:
            stub_left("J4", p, net, length_mm=12.70)

        # M3 Mounting Holes H1..H4
        for idx, mx in enumerate([25.40, 40.64, 55.88, 71.12], start=1):
            place("MountingHole_M3", f"H{idx}", mx, 271.78, val="M3_Hole")

        # =====================================================================
        # SECTION 3: PRECISION MZI PHASE-SHIFTER DAC STAGE (Top-Right)
        # =====================================================================
        add_banner("3. MZI PHASE-SHIFTER 16-BIT DAC STAGE (REF5025 + DAC80508 -> MZI_CH0..7)", 309.88, 15.24)

        place("REF5025", "U7", 241.30, 45.72, val="REF5025_2.5V")
        stub_left("U7", "2", "+5V_ANA")
        stub_right("U7", "6", "VREF_2V5")
        stub_vert("U7", "4", "GND", dy_mm=2.54)
        nc_pin("U7", "3")
        nc_pin("U7", "5")
        passive("C", "C25", "1uF", 274.32, 45.72, "VREF_2V5", "GND")
        passive("C", "C26", "100nF", 287.02, 45.72, "+5V_ANA", "GND")

        place("DAC80508", "U6", 332.74, 48.26, val="DAC80508")
        stub_vert("U6", "7", "+5V_ANA", dy_mm=-2.54)
        stub_vert("U6", "8", "GND", dy_mm=2.54)
        for p, net in [
            ("1", "VREF_2V5"), ("2", "SPI1_SCK"), ("3", "SPI1_MOSI"),
            ("4", "DAC_CS_N"), ("5", "DAC_LDAC"), ("6", "+3V3_DIG"),
        ]:
            stub_left("U6", p, net, length_mm=12.70)
        for ch in range(8):
            stub_right("U6", str(9 + ch), f"MZI_CH{ch}", length_mm=5.08)

        # =====================================================================
        # SECTION 4: BALANCED Ge-PD TIA & SPI ADC READOUT STAGE (Middle-Right)
        # =====================================================================
        add_banner("4. Ge-PD QUAD TRANSIMPEDANCE AMPLIFIER (OPA4380) & 4-CH SPI ADC (MCP3204)", 309.88, 86.36)

        place("OPA4380_QUAD", "U8", 264.16, 121.92, val="OPA4380")
        stub_vert("U8", "4", "+3V3_ANA", dy_mm=-2.54)
        stub_vert("U8", "11", "GND", dy_mm=2.54)
        for p, net in [
            ("2", "PD_IN0"), ("3", "GND"),
            ("6", "PD_IN1"), ("5", "GND"),
            ("9", "PD_IN2"), ("10", "GND"),
            ("13", "PD_IN3"), ("12", "GND"),
        ]:
            stub_left("U8", p, net, length_mm=10.16)
        for p, net in [("1", "TIA_OUT0"), ("7", "TIA_OUT1"), ("8", "TIA_OUT2"), ("14", "TIA_OUT3")]:
            stub_right("U8", p, net, length_mm=5.08)
        passive("C", "C27", "100nF", 241.30, 149.86, "+3V3_ANA", "GND")

        for ch in range(4):
            rx = 299.72 + ch * 10.16
            passive("R", f"R{15 + ch}", "10k_0.1%", rx, 106.68, f"PD_IN{ch}", f"TIA_OUT{ch}")
            passive("C", f"C{28 + ch}", "1pF_C0G", rx, 132.08, f"PD_IN{ch}", f"TIA_OUT{ch}")

        place("MCP3204", "U9", 373.38, 121.92, val="MCP3204")
        stub_vert("U9", "14", "+3V3_ANA", dy_mm=-2.54)
        tie_pins_bus("U9", ["7", "12"], "GND", dy_mm=2.54)
        for p, net in [("1", "TIA_OUT0"), ("2", "TIA_OUT1"), ("3", "TIA_OUT2"), ("4", "TIA_OUT3"), ("13", "VREF_2V5")]:
            stub_left("U9", p, net, length_mm=12.70)
        for p, net in [("8", "ADC_CS_N"), ("9", "SPI2_MOSI"), ("10", "SPI2_MISO"), ("11", "SPI2_SCK")]:
            stub_right("U9", p, net, length_mm=5.08)
        passive("C", "C32", "100nF", 355.60, 149.86, "+3V3_ANA", "GND")

        # =====================================================================
        # SECTION 5: TEC THERMAL LOOP, LASER INTERLOCK, FANS & PIC MEZZANINE
        # (Kept strictly clear of the bottom-right KiCad title block!)
        # =====================================================================
        add_banner("5. PELTIER TEC DRIVER, NTC SENSOR, LASER SAFETY INTERLOCK, FANS & PIC MEZZANINE", 304.80, 162.56)

        # U10: DRV8871 H-Bridge TEC Driver -> J6 (TEC 40x40)
        place("DRV8871", "U10", 226.06, 187.96, val="DRV8871")
        stub_vert("U10", "5", "+12V_SYS", dy_mm=-2.54)
        tie_pins_bus("U10", ["1", "7", "9"], "GND", dy_mm=2.54)
        stub_left("U10", "3", "TEC_PWM_A", length_mm=12.70)
        stub_left("U10", "2", "TEC_PWM_B", length_mm=12.70)
        stub_left("U10", "4", "TEC_ILIM", length_mm=12.70)
        stub_right("U10", "6", "TEC_OUT_A")
        stub_right("U10", "8", "TEC_OUT_B")
        passive("R", "R19", "30k", 259.08, 182.88, "TEC_ILIM", "GND")
        passive("C", "C33", "10uF", 269.24, 182.88, "+12V_SYS", "GND")

        place("Conn_01x02_TEC", "J6", 302.26, 182.88, val="TEC_40x40")
        stub_left("J6", "1", "TEC_OUT_A", length_mm=12.70)
        stub_left("J6", "2", "TEC_OUT_B", length_mm=12.70)

        # J7: 10k NTC Thermistor + R20 + C34
        place("Conn_01x02", "J7", 302.26, 205.74, val="NTC_10K")
        stub_left("J7", "1", "NTC_ADC", length_mm=12.70)
        stub_left("J7", "2", "GND")
        passive("R", "R20", "10k_0.1%", 259.08, 208.28, "+3V3_ANA", "NTC_ADC")
        passive("C", "C34", "100nF", 269.24, 208.28, "NTC_ADC", "GND")

        # J8 (Lid Interlock), Q1 (Laser Enable MOSFET), J9 (CW Laser), J10 (Dual Fans)
        place("Conn_01x02", "J8", 226.06, 228.60, val="LID_INTERLOCK")
        stub_left("J8", "1", "INTERLOCK_N", length_mm=15.24)
        stub_left("J8", "2", "GND")
        passive("R", "R21", "10k", 243.84, 233.68, "+3V3_DIG", "INTERLOCK_N")

        place("NMOS_SOT23", "Q1", 279.40, 233.68, val="AO3400A")
        stub_left("Q1", "1", "LASER_EN", length_mm=12.70)
        stub_right("Q1", "3", "LASER_EN_OD")
        stub_right("Q1", "2", "GND")
        passive("R", "R22", "10k", 215.90, 264.16, "LASER_EN", "GND")
        passive("R", "R23", "10k", 226.06, 264.16, "+3V3_DIG", "LASER_FLT")
        passive("R", "R24", "10k", 236.22, 264.16, "+3V3_DIG", "FAN_TACH")

        place("Conn_01x06", "J9", 279.40, 264.16, val="CW_LASER_CTRL")
        for p, net in [
            ("1", "+12V_SYS"), ("2", "GND"), ("3", "LASER_EN_OD"),
            ("4", "INTERLOCK_N"), ("5", "LASER_FLT"), ("6", "+5V_ANA"),
        ]:
            stub_left("J9", p, net, length_mm=15.24)

        place("Conn_01x04", "J10", 182.88, 264.16, val="FANS_60MM")
        for p, net in [("1", "+12V_SYS"), ("2", "GND"), ("3", "FAN_PWM"), ("4", "FAN_TACH")]:
            stub_left("J10", p, net, length_mm=12.70)

        # J5: 2x10 PIC Optical Interposer Mezzanine Header (cleanly above Title Block!)
        place("PIC_Mezzanine_2x10", "J5", 365.76, 200.66, val="PIC_MEZZ_20P")
        for ch in range(8):
            stub_left("J5", str(2 * ch + 1), f"MZI_CH{ch}", length_mm=12.70)
        stub_left("J5", "17", "+5V_ANA")
        stub_left("J5", "19", "+3V3_ANA")
        stub_right("J5", "2", "GND")
        stub_right("J5", "4", "PD_IN0")
        stub_right("J5", "6", "PD_IN1")
        stub_right("J5", "8", "PD_IN2")
        stub_right("J5", "10", "PD_IN3")
        stub_right("J5", "12", "SPI1_SCK")
        stub_right("J5", "14", "SPI1_MOSI")
        stub_right("J5", "16", "SPI1_MISO")
        stub_right("J5", "18", "EXP_CS_N")
        stub_right("J5", "20", "GND")

        s.create_items(new_items)

    print(f"Built schematic: {SCH_PATH}")


if __name__ == "__main__":
    main()
