#!/usr/bin/env python3
"""
Builds the native KiCad schematic for the Starship 48V Smart Power Distribution
Unit & Remote I/O Concentrator (hardware/pdu_rio_node/starship_pdu_rio.kicad_sch)
using KiCad's IPC API (cad.kicad_sch.edit) and project-local symbol library.
Target: 0 ERC errors, 0 ERC warnings, clean A3 landscape layout with full values/MPNs.
"""

from __future__ import annotations

import re
from pathlib import Path
from cad import kicad_sch
from kicode.geometry import Vector2
from kicode.schematic_types import (
    LocalLabel,
    NoConnectMarker,
    SchematicLabelSpinStyle,
    SchematicLine,
    SchematicLineType,
)

PROJ_DIR = Path(__file__).resolve().parent.parent
SCH_PATH = PROJ_DIR / "starship_pdu_rio.kicad_sch"


def mm(x: float, y: float) -> Vector2:
    gx = round(x / 1.27) * 1.27
    gy = round(y / 1.27) * 1.27
    return Vector2.from_xy_mm(gx, gy)


def pin_pos(sym, pin_num: str) -> Vector2:
    pin = next(p for p in sym.definition.pins if p.number == str(pin_num))
    return Vector2.from_xy_mm(
        (sym.position.x + pin.position.x) / 1e6,
        (sym.position.y + pin.position.y) / 1e6,
    )


def wire(p1: Vector2, p2: Vector2) -> SchematicLine:
    w = SchematicLine()
    w.type = SchematicLineType.SLT_WIRE
    w.start = p1
    w.end = p2
    return w


def label(name: str, pos: Vector2, pointing_right: bool) -> LocalLabel:
    lbl = LocalLabel()
    lbl.position = pos
    lbl.text.value = name
    lbl.spin_style = (
        SchematicLabelSpinStyle.SLSS_RIGHT if pointing_right else SchematicLabelSpinStyle.SLSS_LEFT
    )
    return lbl


def nc(pos: Vector2) -> NoConnectMarker:
    m = NoConnectMarker()
    m.position = pos
    return m


def wire_stub_label(items: list, p: Vector2, dx_mm: float, name: str) -> None:
    p2 = Vector2.from_xy_mm(p.x / 1e6 + dx_mm, p.y / 1e6)
    items.append(wire(p, p2))
    items.append(label(name, p2, pointing_right=(dx_mm > 0)))


def wire_l_route(items: list, p1: Vector2, p2: Vector2, horiz_first: bool = True) -> None:
    x1, y1 = p1.x / 1e6, p1.y / 1e6
    x2, y2 = p2.x / 1e6, p2.y / 1e6
    if abs(x1 - x2) < 0.01 or abs(y1 - y2) < 0.01:
        items.append(wire(p1, p2))
    else:
        mid = Vector2.from_xy_mm(x2, y1) if horiz_first else Vector2.from_xy_mm(x1, y2)
        items.append(wire(p1, mid))
        items.append(wire(mid, p2))


COMPONENT_VALUES = {
    "J1": "48V_BAT_AB_IN",
    "J3": "48V_EFUSE_OUT",
    "J4": "CANFD_5M_AB",
    "J5": "CRYO_RTD_PT",
    "U1": "LM74800-Q1_OR",
    "U2": "TPS1663_CH1",
    "U3": "TPS1663_CH2",
    "U4": "TPS1663_CH3",
    "U5": "TPS1663_CH4",
    "U6": "LM5164-Q1_5V",
    "U7": "TPS7A47_3V3",
    "U8": "CORTEX-R52_RIO",
    "U9": "ADS124S08_24B",
    "U10": "ISO1042_CAN_A",
    "U11": "ISO1042_CAN_B",
    "U12": "TPS3850_RST",
    "Y1": "25MHz_10ppm",
    "D1": "SMBJ58CA_TVS",
    "D2": "SMBJ58CA_TVS",
    "D3": "LED_GRN_OK",
    "D4": "LED_RED_FLT",
    "L1": "22uH_4A",
    "R1": "5mR_3W_SHUNT",
    "R2": "5mR_3W_SHUNT",
    "R3": "5mR_3W_SHUNT",
    "R4": "5mR_3W_SHUNT",
    "R5": "100k",
    "R6": "100k",
    "R7": "31.6k",
    "R8": "10k",
    "R9": "1k",
    "R10": "1k",
    "R11": "120R",
    "R12": "120R",
    "R13": "10k",
    "C1": "10uF_100V",
    "C2": "22uF_16V",
    "C3": "100nF",
    "C4": "10nF",
    "C5": "10uF",
    "C6": "100nF",
    "C7": "100nF",
    "C8": "100nF",
    "C9": "100nF",
    "C10": "100nF",
    "C11": "100nF",
    "H1": "M3_GND_HOLE",
    "H2": "M3_GND_HOLE",
    "H3": "M3_GND_HOLE",
    "H4": "M3_GND_HOLE",
}


def apply_sheet_metadata_and_values(path: Path) -> None:
    txt = path.read_text()
    txt = txt.replace('(paper "A4")', '(paper "A3")', 1)
    title_block = (
        '\t(title_block\n'
        '\t\t(title "Starship 48V Smart PDU & Remote I/O Concentrator")\n'
        '\t\t(date "2026-12-30")\n'
        '\t\t(rev "1.0")\n'
        '\t\t(company "SpaceX Starship Avionics Systems Design")\n'
        '\t\t(comment 1 "4-Layer 2 oz Copper PCB | Ideal-Diode OR-ing | 4-Ch eFuse | Cryo 24-bit ADC | Dual CAN-FD")\n'
        '\t)\n'
    )
    if "(title_block" not in txt:
        txt = txt.replace('(paper "A3")\n', '(paper "A3")\n' + title_block, 1)

    parts = txt.split("\n\t(symbol\n")
    for idx in range(1, len(parts)):
        block = parts[idx]
        m_ref = re.search(r'\(property "Reference" "([^"]+)"', block)
        if m_ref and m_ref.group(1) in COMPONENT_VALUES:
            new_val = COMPONENT_VALUES[m_ref.group(1)]
            block = re.sub(r'(\(property "Value" )"[^"]+"', rf'\1"{new_val}"', block, count=1)
            parts[idx] = block
    path.write_text("\n\t(symbol\n".join(parts))


def build() -> None:
    if SCH_PATH.exists():
        SCH_PATH.unlink()

    with kicad_sch.edit(str(SCH_PATH)) as s:
        items = []

        def place(lib_sym: str, x: float, y: float, ref: str):
            return s.place_symbol_from_library(f"starship_avionics:{lib_sym}", mm(x, y), reference=ref)

        pwr_idx = [1]
        flg_idx = [1]

        def attach_pwr(rail: str, p: Vector2, dx: float = 0.0, dy: float = 0.0):
            p2 = Vector2.from_xy_mm(p.x / 1e6 + dx, p.y / 1e6 + dy)
            if abs(dx) > 0.01 or abs(dy) > 0.01:
                wire_l_route(items, p, p2, horiz_first=True)
            if rail == "PWR_FLAG":
                ref = f"#FLG{flg_idx[0]:02d}"
                flg_idx[0] += 1
            else:
                ref = f"#PWR{pwr_idx[0]:02d}"
                pwr_idx[0] += 1
            return s.place_symbol_from_library(f"starship_avionics:{rail}", p2, reference=ref)

        # ==================== 0. EXTERNAL POWER ENTRY FLAGS ====================
        for rail, fx in [("+48V_A", 30.48), ("+48V_B", 45.72), ("GND", 60.96)]:
            attach_pwr(rail, mm(fx, 30.48))
            attach_pwr("PWR_FLAG", mm(fx + 5.08, 30.48))
            items.append(wire(mm(fx, 30.48), mm(fx + 5.08, 30.48)))

        # ==================== 1. 48V DUAL BATTERY ENTRY & IDEAL-DIODE OR-ING ====================
        j1 = place("CONN_PWR_1x04", 35.56, 60.96, "J1")
        attach_pwr("+48V_A", pin_pos(j1, "1"), dx=7.62, dy=0.0)
        attach_pwr("+48V_B", pin_pos(j1, "2"), dx=15.24, dy=0.0)
        attach_pwr("GND", pin_pos(j1, "3"), dx=7.62, dy=0.0)
        attach_pwr("GND", pin_pos(j1, "4"), dx=15.24, dy=0.0)

        d1 = place("D_TVS", 68.58, 53.34, "D1")
        attach_pwr("+48V_A", pin_pos(d1, "1"), dy=-2.54)
        attach_pwr("GND", pin_pos(d1, "2"), dy=2.54)
        d2 = place("D_TVS", 81.28, 53.34, "D2")
        attach_pwr("+48V_B", pin_pos(d2, "1"), dy=-2.54)
        attach_pwr("GND", pin_pos(d2, "2"), dy=2.54)

        u1 = place("IDEAL_DIODE_OR", 109.22, 60.96, "U1")
        attach_pwr("+48V_A", pin_pos(u1, "1"), dx=-7.62, dy=0.0)
        attach_pwr("+48V_B", pin_pos(u1, "2"), dx=-15.24, dy=0.0)
        r5 = place("R", 88.90, 76.20, "R5")
        attach_pwr("+48V_A", pin_pos(r5, "1"), dy=-2.54)
        wire_l_route(items, pin_pos(r5, "2"), pin_pos(u1, "3"), horiz_first=False)
        attach_pwr("GND", pin_pos(u1, "4"), dx=-7.62, dy=0.0)
        attach_pwr("+48V_BUS", pin_pos(u1, "8"), dx=7.62, dy=0.0)
        items.append(nc(pin_pos(u1, "7")))
        wire_stub_label(items, pin_pos(u1, "6"), 7.62, "OR_FLT")
        attach_pwr("GND", pin_pos(u1, "5"), dx=7.62, dy=0.0)

        # ==================== 2. 4-CHANNEL SMART 48V EFUSES + 5 mOhm SHUNTS ====================
        for ch, uy in [(1, 106.68), (2, 139.70), (3, 172.72), (4, 205.74)]:
            ef = place("EFUSE_48V", 58.42, uy, f"U{ch + 1}")
            attach_pwr("+48V_BUS", pin_pos(ef, "1"), dx=-7.62, dy=0.0)
            wire_stub_label(items, pin_pos(ef, "2"), -7.62, f"EF{ch}_EN")
            wire_stub_label(items, pin_pos(ef, "3"), -7.62, f"CH{ch}_SHUNT_P")
            attach_pwr("GND", pin_pos(ef, "4"), dx=-7.62, dy=0.0)

            wire_stub_label(items, pin_pos(ef, "8"), 7.62, f"CH{ch}_SHUNT_P")
            wire_stub_label(items, pin_pos(ef, "7"), 7.62, f"CH{ch}_OUT")
            wire_stub_label(items, pin_pos(ef, "6"), 7.62, f"EF{ch}_FLT")
            wire_stub_label(items, pin_pos(ef, "5"), 7.62, f"EF{ch}_IMON")

            shunt = place("R_SHUNT", 104.14, uy, f"R{ch}")
            wire_stub_label(items, pin_pos(shunt, "1"), -5.08, f"CH{ch}_SHUNT_P")
            wire_stub_label(items, pin_pos(shunt, "2"), 5.08, f"CH{ch}_OUT")

        # J3: 4-Channel Switched 48V Output Power Header
        j3 = place("CONN_PWR_1x04", 137.16, 154.94, "J3")
        for ch in range(1, 5):
            wire_stub_label(items, pin_pos(j3, str(ch)), 7.62, f"CH{ch}_OUT")

        # ==================== 3. LOCAL TELEMETRY POL (48V -> 5V -> 3.3V) ====================
        u6 = place("BUCK_48V_5V", 172.72, 60.96, "U6")
        attach_pwr("+48V_BUS", pin_pos(u6, "1"), dx=-7.62, dy=0.0)
        r6 = place("R", 152.40, 76.20, "R6")
        attach_pwr("+48V_BUS", pin_pos(r6, "1"), dy=-2.54)
        wire_l_route(items, pin_pos(r6, "2"), pin_pos(u6, "2"), horiz_first=False)
        wire_stub_label(items, pin_pos(u6, "3"), -7.62, "BUCK_FB")
        attach_pwr("GND", pin_pos(u6, "4"), dx=-7.62, dy=0.0)

        l1 = place("L_PWR", 198.12, 53.34, "L1")
        wire_l_route(items, pin_pos(u6, "8"), pin_pos(l1, "1"), horiz_first=True)
        attach_pwr("+5V", pin_pos(l1, "2"), dy=2.54)
        attach_pwr("+5V", pin_pos(u6, "7"), dx=7.62, dy=0.0)
        wire_stub_label(items, pin_pos(u6, "6"), 7.62, "PG_IN")
        c3 = place("C", 198.12, 76.20, "C3")
        wire_l_route(items, pin_pos(u6, "5"), pin_pos(c3, "1"), horiz_first=True)
        attach_pwr("GND", pin_pos(c3, "2"), dy=2.54)

        c1 = place("C", 137.16, 101.60, "C1")
        attach_pwr("+48V_BUS", pin_pos(c1, "1"), dy=-2.54)
        attach_pwr("GND", pin_pos(c1, "2"), dy=2.54)
        r7 = place("R", 154.94, 101.60, "R7")
        r8 = place("R", 154.94, 116.84, "R8")
        attach_pwr("+5V", pin_pos(r7, "1"), dy=-2.54)
        items.append(wire(pin_pos(r7, "2"), pin_pos(r8, "1")))
        wire_stub_label(items, pin_pos(r7, "2"), 7.62, "BUCK_FB")
        attach_pwr("GND", pin_pos(r8, "2"), dy=2.54)
        c2 = place("C", 177.80, 101.60, "C2")
        attach_pwr("+5V", pin_pos(c2, "1"), dy=-2.54)
        attach_pwr("GND", pin_pos(c2, "2"), dy=2.54)

        u7 = place("LDO_REG", 236.22, 60.96, "U7")
        attach_pwr("+5V", pin_pos(u7, "1"), dx=-7.62, dy=0.0)
        attach_pwr("+5V", pin_pos(u7, "2"), dx=-15.24, dy=0.0)
        attach_pwr("GND", pin_pos(u7, "3"), dx=-7.62, dy=0.0)
        attach_pwr("+3V3", pin_pos(u7, "6"), dx=7.62, dy=0.0)
        items.append(nc(pin_pos(u7, "5")))
        c4 = place("C", 259.08, 71.12, "C4")
        wire_l_route(items, pin_pos(u7, "4"), pin_pos(c4, "1"), horiz_first=True)
        attach_pwr("GND", pin_pos(c4, "2"), dy=2.54)
        c5 = place("C", 271.78, 60.96, "C5")
        attach_pwr("+3V3", pin_pos(c5, "1"), dy=-2.54)
        attach_pwr("GND", pin_pos(c5, "2"), dy=2.54)

        # ==================== 4. CORTEX-R52 LOCKSTEP RIO MCU ====================
        u8 = place("RIO_MCU_R52", 226.06, 152.40, "U8")
        attach_pwr("+3V3", pin_pos(u8, "1"), dx=-7.62, dy=0.0)
        attach_pwr("+3V3", pin_pos(u8, "2"), dx=-15.24, dy=0.0)
        wire_stub_label(items, pin_pos(u8, "3"), -7.62, "CLK_25M")
        wire_stub_label(items, pin_pos(u8, "4"), -7.62, "RST_N")
        for i in range(4):
            wire_stub_label(items, pin_pos(u8, str(5 + i)), -7.62, f"EF{i + 1}_EN")
            wire_stub_label(items, pin_pos(u8, str(9 + i)), -7.62, f"EF{i + 1}_FLT")
        wire_stub_label(items, pin_pos(u8, "13"), -7.62, "EF1_IMON")
        wire_stub_label(items, pin_pos(u8, "14"), -7.62, "EF2_IMON")
        attach_pwr("GND", pin_pos(u8, "15"), dx=-7.62, dy=0.0)
        attach_pwr("GND", pin_pos(u8, "16"), dx=-15.24, dy=0.0)

        wire_stub_label(items, pin_pos(u8, "32"), 7.62, "EF3_IMON")
        wire_stub_label(items, pin_pos(u8, "31"), 7.62, "EF4_IMON")
        wire_stub_label(items, pin_pos(u8, "30"), 7.62, "SPI_SCK")
        wire_stub_label(items, pin_pos(u8, "29"), 7.62, "SPI_MOSI")
        wire_stub_label(items, pin_pos(u8, "28"), 7.62, "SPI_MISO")
        wire_stub_label(items, pin_pos(u8, "27"), 7.62, "SPI_CS_N")
        wire_stub_label(items, pin_pos(u8, "26"), 7.62, "CAN_A_TX")
        wire_stub_label(items, pin_pos(u8, "25"), 7.62, "CAN_A_RX")
        wire_stub_label(items, pin_pos(u8, "24"), 7.62, "CAN_B_TX")
        wire_stub_label(items, pin_pos(u8, "23"), 7.62, "CAN_B_RX")
        wire_stub_label(items, pin_pos(u8, "22"), 7.62, "OR_FLT")
        wire_stub_label(items, pin_pos(u8, "21"), 7.62, "LED_OK")
        wire_stub_label(items, pin_pos(u8, "20"), 7.62, "LED_FLT")
        wire_stub_label(items, pin_pos(u8, "19"), 7.62, "PG_IN")
        attach_pwr("GND", pin_pos(u8, "18"), dx=7.62, dy=0.0)
        attach_pwr("GND", pin_pos(u8, "17"), dx=15.24, dy=0.0)

        # MCU Decoupling + Clock + Reset Supervisor + LEDs + Mounting Holes
        for idx, cx in [(6, 200.66), (7, 213.36)]:
            c = place("C", cx, 213.36, f"C{idx}")
            attach_pwr("+3V3", pin_pos(c, "1"), dy=-2.54)
            attach_pwr("GND", pin_pos(c, "2"), dy=2.54)

        y1 = place("OSC_25MHZ", 55.88, 251.46, "Y1")
        attach_pwr("+3V3", pin_pos(y1, "1"), dx=-7.62, dy=0.0)
        attach_pwr("GND", pin_pos(y1, "2"), dx=-7.62, dy=0.0)
        attach_pwr("+3V3", pin_pos(y1, "4"), dx=7.62, dy=0.0)
        wire_stub_label(items, pin_pos(y1, "3"), 7.62, "CLK_25M")
        c8 = place("C", 83.82, 251.46, "C8")
        attach_pwr("+3V3", pin_pos(c8, "1"), dy=-2.54)
        attach_pwr("GND", pin_pos(c8, "2"), dy=2.54)

        u12 = place("WD_SUPERVISOR", 116.84, 251.46, "U12")
        attach_pwr("+3V3", pin_pos(u12, "1"), dx=-7.62, dy=0.0)
        attach_pwr("+3V3", pin_pos(u12, "2"), dx=-15.24, dy=0.0)
        attach_pwr("GND", pin_pos(u12, "3"), dx=-7.62, dy=0.0)
        wire_stub_label(items, pin_pos(u12, "6"), 7.62, "RST_N")
        items.append(nc(pin_pos(u12, "5")))
        r13 = place("R", 139.70, 256.54, "R13")
        attach_pwr("+3V3", pin_pos(r13, "1"), dy=-2.54)
        wire_l_route(items, pin_pos(r13, "2"), pin_pos(u12, "4"), horiz_first=False)

        r9 = place("R", 162.56, 241.30, "R9")
        d3 = place("LED", 162.56, 256.54, "D3")
        wire_stub_label(items, pin_pos(r9, "1"), -5.08, "LED_OK")
        items.append(wire(pin_pos(r9, "2"), pin_pos(d3, "1")))
        attach_pwr("GND", pin_pos(d3, "2"), dy=2.54)

        r10 = place("R", 182.88, 241.30, "R10")
        d4 = place("LED", 182.88, 256.54, "D4")
        wire_stub_label(items, pin_pos(r10, "1"), -5.08, "LED_FLT")
        items.append(wire(pin_pos(r10, "2"), pin_pos(d4, "1")))
        attach_pwr("GND", pin_pos(d4, "2"), dy=2.54)

        for i, hx in enumerate([208.28, 226.06, 243.84, 261.62], start=1):
            h = place("MOUNT_M3", hx, 251.46, f"H{i}")
            attach_pwr("GND", pin_pos(h, "1"), dx=-2.54, dy=2.54)

        # ==================== 5. 24-BIT CRYO PT/RTD ADC FRONT-END ====================
        u9 = place("ADC_CRYO_24B", 312.42, 76.20, "U9")
        attach_pwr("+3V3", pin_pos(u9, "1"), dx=-7.62, dy=0.0)
        wire_stub_label(items, pin_pos(u9, "2"), -7.62, "CRYO_PT_P")
        wire_stub_label(items, pin_pos(u9, "3"), -7.62, "CRYO_PT_N")
        wire_stub_label(items, pin_pos(u9, "4"), -7.62, "CRYO_RTD_P")
        attach_pwr("GND", pin_pos(u9, "5"), dx=-7.62, dy=0.0)

        wire_stub_label(items, pin_pos(u9, "10"), 7.62, "CRYO_RTD_N")
        wire_stub_label(items, pin_pos(u9, "9"), 7.62, "SPI_SCK")
        wire_stub_label(items, pin_pos(u9, "8"), 7.62, "SPI_MOSI")
        wire_stub_label(items, pin_pos(u9, "7"), 7.62, "SPI_MISO")
        wire_stub_label(items, pin_pos(u9, "6"), 7.62, "SPI_CS_N")

        c9 = place("C", 312.42, 106.68, "C9")
        attach_pwr("+3V3", pin_pos(c9, "1"), dy=-2.54)
        attach_pwr("GND", pin_pos(c9, "2"), dy=2.54)

        j5 = place("CONN_1x06", 378.46, 76.20, "J5")
        wire_stub_label(items, pin_pos(j5, "1"), 7.62, "CRYO_PT_P")
        wire_stub_label(items, pin_pos(j5, "2"), 7.62, "CRYO_PT_N")
        attach_pwr("GND", pin_pos(j5, "3"), dx=7.62, dy=0.0)
        wire_stub_label(items, pin_pos(j5, "4"), 7.62, "CRYO_RTD_P")
        wire_stub_label(items, pin_pos(j5, "5"), 7.62, "CRYO_RTD_N")
        attach_pwr("GND", pin_pos(j5, "6"), dx=7.62, dy=0.0)

        # ==================== 6. DUAL ISOLATED CAN-FD (5 Mbps) ====================
        for ref, uy, prefix, c_idx, r_idx in [
            ("U10", 162.56, "CAN_A", 10, 11),
            ("U11", 205.74, "CAN_B", 11, 12),
        ]:
            u = place("CANFD_ISO_XCVR", 312.42, uy, ref)
            attach_pwr("+3V3", pin_pos(u, "1"), dx=-7.62, dy=0.0)
            wire_stub_label(items, pin_pos(u, "2"), -7.62, f"{prefix}_RX")
            wire_stub_label(items, pin_pos(u, "3"), -7.62, f"{prefix}_TX")
            attach_pwr("GND", pin_pos(u, "4"), dx=-7.62, dy=0.0)

            attach_pwr("+5V", pin_pos(u, "8"), dx=7.62, dy=0.0)
            wire_stub_label(items, pin_pos(u, "7"), 7.62, f"{prefix}_H")
            wire_stub_label(items, pin_pos(u, "6"), 7.62, f"{prefix}_L")
            attach_pwr("GND", pin_pos(u, "5"), dx=7.62, dy=0.0)

            c_dec = place("C", 289.56, uy + 10.16, f"C{c_idx}")
            attach_pwr("+5V", pin_pos(c_dec, "1"), dy=-2.54)
            attach_pwr("GND", pin_pos(c_dec, "2"), dy=2.54)

            r_term = place("R", 355.60, uy, f"R{r_idx}")
            wire_stub_label(items, pin_pos(r_term, "1"), -5.08, f"{prefix}_H")
            wire_stub_label(items, pin_pos(r_term, "2"), -5.08, f"{prefix}_L")

        j4 = place("CONN_1x06", 378.46, 182.88, "J4")
        wire_stub_label(items, pin_pos(j4, "1"), 7.62, "CAN_A_H")
        wire_stub_label(items, pin_pos(j4, "2"), 7.62, "CAN_A_L")
        attach_pwr("GND", pin_pos(j4, "3"), dx=7.62, dy=0.0)
        wire_stub_label(items, pin_pos(j4, "4"), 7.62, "CAN_B_H")
        wire_stub_label(items, pin_pos(j4, "5"), 7.62, "CAN_B_L")
        attach_pwr("GND", pin_pos(j4, "6"), dx=7.62, dy=0.0)

        s.create_items(items)

    apply_sheet_metadata_and_values(SCH_PATH)
    print(f"Smart PDU/RIO A3 schematic written to {SCH_PATH}")


if __name__ == "__main__":
    build()
