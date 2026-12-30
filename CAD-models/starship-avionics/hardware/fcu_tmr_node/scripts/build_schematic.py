#!/usr/bin/env python3
"""
Builds the native KiCad schematic for the Starship TMR Flight Computer
Voter & Bus Interface Card (hardware/fcu_tmr_node/starship_fcu_voter.kicad_sch)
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
SCH_PATH = PROJ_DIR / "starship_fcu_voter.kicad_sch"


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
    # SLSS_RIGHT extends text right (for right-going stubs); SLSS_LEFT extends text left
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


# Engineering component values & aerospace-grade part numbers
COMPONENT_VALUES = {
    "J1": "48V_DUAL_IN",
    "J2": "CCDL_LVDS_1G",
    "J3": "1000BASE_T1_AB",
    "J4": "CANFD_5M_AB",
    "J5": "INTERLOCK_JTAG",
    "U1": "LM74800-Q1_OR",
    "U2": "LM5164-Q1_5V",
    "U3": "TPS7A47_3V3",
    "U4": "TPS745_1V2",
    "U5": "MPF300T_VOTER",
    "U6": "ADN4654_LVDS",
    "U7": "DP83TG720_A",
    "U8": "DP83TG720_B",
    "U9": "ISO1042_CAN_A",
    "U10": "ISO1042_CAN_B",
    "U11": "TPS3850-Q1_WD",
    "Y1": "25MHz_10ppm",
    "Q1": "2N7002-Q1",
    "D1": "SMBJ58CA_TVS",
    "D2": "SMBJ58CA_TVS",
    "D3": "LED_GRN_OK",
    "D4": "LED_RED_FLT",
    "L1": "22uH_4A",
    "R1": "100k",
    "R2": "100k",
    "R3": "31.6k",
    "R4": "10k",
    "R5": "10k",
    "R6": "10k",
    "R7": "1k",
    "R8": "1k",
    "R9": "100R",
    "R10": "100R",
    "R11": "120R",
    "R12": "120R",
    "C1": "10uF_100V",
    "C2": "22uF_16V",
    "C3": "100nF",
    "C4": "10nF",
    "C5": "10uF",
    "C6": "10nF",
    "C7": "10uF",
    "C8": "100nF",
    "C9": "100nF",
    "C10": "100nF",
    "C11": "100nF",
    "C12": "100nF",
    "C13": "100nF",
    "C14": "100nF",
    "C15": "100nF",
    "C16": "100nF_AC",
    "C17": "100nF_AC",
    "C18": "100nF_AC",
    "C19": "100nF_AC",
    "C20": "100nF",
    "C21": "100nF",
    "H1": "M3_GND_HOLE",
    "H2": "M3_GND_HOLE",
    "H3": "M3_GND_HOLE",
    "H4": "M3_GND_HOLE",
}


def apply_sheet_metadata_and_values(path: Path) -> None:
    """Safely updates paper size to A3, title block, and symbol Value properties while preserving all UUIDs & lib_ids."""
    txt = path.read_text()
    txt = txt.replace('(paper "A4")', '(paper "A3")', 1)
    title_block = (
        '\t(title_block\n'
        '\t\t(title "Starship TMR Flight Computer - PolarFire Voter & Bus Interface")\n'
        '\t\t(date "2026-12-30")\n'
        '\t\t(rev "1.0")\n'
        '\t\t(company "SpaceX Starship Avionics Systems Design")\n'
        '\t\t(comment 1 "3U Conduction-Cooled 4-Layer PCB | 1000BASE-T1 / CAN-FD / 1G LVDS CCDL")\n'
        '\t)\n'
    )
    if "(title_block" not in txt:
        txt = txt.replace('(paper "A3")\n', '(paper "A3")\n' + title_block, 1)

    # Update Value property for each placed symbol by matching Reference property in its block
    # Split cleanly on "\n\t(symbol\n" (top-level placed symbols)
    parts = txt.split("\n\t(symbol\n")
    for idx in range(1, len(parts)):
        block = parts[idx]
        m_ref = re.search(r'\(property "Reference" "([^"]+)"', block)
        if m_ref:
            ref = m_ref.group(1)
            if ref in COMPONENT_VALUES:
                new_val = COMPONENT_VALUES[ref]
                block = re.sub(
                    r'(\(property "Value" )"[^"]+"',
                    rf'\1"{new_val}"',
                    block,
                    count=1,
                )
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

        # ==================== 0. EXTERNAL POWER ENTRY FLAGS (ZERO OVERLAP) ====================
        for i, (rail, fx) in enumerate([("+48V_A", 30.48), ("+48V_B", 45.72), ("GND", 60.96)]):
            p_sym = attach_pwr(rail, mm(fx, 30.48))
            p_flg = attach_pwr("PWR_FLAG", mm(fx + 5.08, 30.48))
            items.append(wire(mm(fx, 30.48), mm(fx + 5.08, 30.48)))

        # ==================== 1. POWER ENTRY, OR-ING & POL ====================
        j1 = place("CONN_PWR_1x04", 35.56, 60.96, "J1")
        attach_pwr("+48V_A", pin_pos(j1, "1"), dx=7.62, dy=0.0)
        attach_pwr("+48V_B", pin_pos(j1, "2"), dx=15.24, dy=0.0)
        attach_pwr("GND", pin_pos(j1, "3"), dx=7.62, dy=0.0)
        attach_pwr("GND", pin_pos(j1, "4"), dx=15.24, dy=0.0)

        # TVS Protection Diodes D1 (+48V_A), D2 (+48V_B)
        d1 = place("D_TVS", 68.58, 53.34, "D1")
        attach_pwr("+48V_A", pin_pos(d1, "1"), dy=-2.54)
        attach_pwr("GND", pin_pos(d1, "2"), dy=2.54)

        d2 = place("D_TVS", 81.28, 53.34, "D2")
        attach_pwr("+48V_B", pin_pos(d2, "1"), dy=-2.54)
        attach_pwr("GND", pin_pos(d2, "2"), dy=2.54)

        # U1: Dual 48V Ideal-Diode OR-ing Controller
        u1 = place("IDEAL_DIODE_OR", 109.22, 60.96, "U1")
        attach_pwr("+48V_A", pin_pos(u1, "1"), dx=-7.62, dy=0.0)
        attach_pwr("+48V_B", pin_pos(u1, "2"), dx=-15.24, dy=0.0)
        r1 = place("R", 88.90, 76.20, "R1")
        attach_pwr("+48V_A", pin_pos(r1, "1"), dy=-2.54)
        wire_l_route(items, pin_pos(r1, "2"), pin_pos(u1, "3"), horiz_first=False)
        attach_pwr("GND", pin_pos(u1, "4"), dx=-7.62, dy=0.0)
        attach_pwr("+48V_BUS", pin_pos(u1, "8"), dx=7.62, dy=0.0)
        items.append(nc(pin_pos(u1, "7")))
        items.append(nc(pin_pos(u1, "6")))
        attach_pwr("GND", pin_pos(u1, "5"), dx=7.62, dy=0.0)

        # U2: 48V -> 5V Synchronous Buck
        u2 = place("BUCK_48V_5V", 152.40, 60.96, "U2")
        attach_pwr("+48V_BUS", pin_pos(u2, "1"), dx=-7.62, dy=0.0)
        r2 = place("R", 132.08, 76.20, "R2")
        attach_pwr("+48V_BUS", pin_pos(r2, "1"), dy=-2.54)
        wire_l_route(items, pin_pos(r2, "2"), pin_pos(u2, "2"), horiz_first=False)
        wire_stub_label(items, pin_pos(u2, "3"), -7.62, "BUCK_FB")
        attach_pwr("GND", pin_pos(u2, "4"), dx=-7.62, dy=0.0)

        # Buck inductor L1 connected directly to +5V (no duplicate SW_OUT name!)
        l1 = place("L_PWR", 177.80, 53.34, "L1")
        wire_l_route(items, pin_pos(u2, "8"), pin_pos(l1, "1"), horiz_first=True)
        attach_pwr("+5V", pin_pos(l1, "2"), dy=2.54)
        attach_pwr("+5V", pin_pos(u2, "7"), dx=7.62, dy=0.0)
        items.append(nc(pin_pos(u2, "6")))
        c3 = place("C", 177.80, 76.20, "C3")
        wire_l_route(items, pin_pos(u2, "5"), pin_pos(c3, "1"), horiz_first=True)
        attach_pwr("GND", pin_pos(c3, "2"), dy=2.54)

        # Feedback divider R3/R4 + Bulk caps C1, C2
        r3 = place("R", 119.38, 101.60, "R3")
        r4 = place("R", 119.38, 116.84, "R4")
        attach_pwr("+5V", pin_pos(r3, "1"), dy=-2.54)
        items.append(wire(pin_pos(r3, "2"), pin_pos(r4, "1")))
        wire_stub_label(items, pin_pos(r3, "2"), 7.62, "BUCK_FB")
        attach_pwr("GND", pin_pos(r4, "2"), dy=2.54)

        c1 = place("C", 96.52, 101.60, "C1")
        attach_pwr("+48V_BUS", pin_pos(c1, "1"), dy=-2.54)
        attach_pwr("GND", pin_pos(c1, "2"), dy=2.54)
        c2 = place("C", 142.24, 101.60, "C2")
        attach_pwr("+5V", pin_pos(c2, "1"), dy=-2.54)
        attach_pwr("GND", pin_pos(c2, "2"), dy=2.54)

        # U3: 5V -> 3.3V LDO
        u3 = place("LDO_REG", 55.88, 144.78, "U3")
        attach_pwr("+5V", pin_pos(u3, "1"), dx=-7.62, dy=0.0)
        attach_pwr("+5V", pin_pos(u3, "2"), dx=-15.24, dy=0.0)
        attach_pwr("GND", pin_pos(u3, "3"), dx=-7.62, dy=0.0)
        attach_pwr("+3V3", pin_pos(u3, "6"), dx=7.62, dy=0.0)
        items.append(nc(pin_pos(u3, "5")))
        c4 = place("C", 78.74, 154.94, "C4")
        wire_l_route(items, pin_pos(u3, "4"), pin_pos(c4, "1"), horiz_first=True)
        attach_pwr("GND", pin_pos(c4, "2"), dy=2.54)
        c5 = place("C", 91.44, 144.78, "C5")
        attach_pwr("+3V3", pin_pos(c5, "1"), dy=-2.54)
        attach_pwr("GND", pin_pos(c5, "2"), dy=2.54)

        # U4: 3.3V -> 1.2V Core LDO
        u4 = place("LDO_REG", 124.46, 144.78, "U4")
        attach_pwr("+3V3", pin_pos(u4, "1"), dx=-7.62, dy=0.0)
        attach_pwr("+3V3", pin_pos(u4, "2"), dx=-15.24, dy=0.0)
        attach_pwr("GND", pin_pos(u4, "3"), dx=-7.62, dy=0.0)
        attach_pwr("+1V2", pin_pos(u4, "6"), dx=7.62, dy=0.0)
        items.append(nc(pin_pos(u4, "5")))
        c6 = place("C", 147.32, 154.94, "C6")
        wire_l_route(items, pin_pos(u4, "4"), pin_pos(c6, "1"), horiz_first=True)
        attach_pwr("GND", pin_pos(c6, "2"), dy=2.54)
        c7 = place("C", 160.02, 144.78, "C7")
        attach_pwr("+1V2", pin_pos(c7, "1"), dy=-2.54)
        attach_pwr("GND", pin_pos(c7, "2"), dy=2.54)

        # ==================== 2. POLARFIRE VOTER FPGA & SUPPORT ====================
        u5 = place("POLARFIRE_VOTER", 226.06, 114.30, "U5")
        attach_pwr("+1V2", pin_pos(u5, "1"), dx=-7.62, dy=0.0)
        attach_pwr("+1V2", pin_pos(u5, "2"), dx=-15.24, dy=0.0)
        attach_pwr("+3V3", pin_pos(u5, "3"), dx=-7.62, dy=0.0)
        attach_pwr("+3V3", pin_pos(u5, "4"), dx=-15.24, dy=0.0)
        wire_stub_label(items, pin_pos(u5, "5"), -7.62, "CLK_25M")
        wire_stub_label(items, pin_pos(u5, "6"), -7.62, "RST_N")
        wire_stub_label(items, pin_pos(u5, "7"), -7.62, "WD_KICK")
        wire_stub_label(items, pin_pos(u5, "8"), -7.62, "FAIL_SIL_EN")
        wire_stub_label(items, pin_pos(u5, "9"), -7.62, "SEP_ARM_IN")
        wire_stub_label(items, pin_pos(u5, "10"), -7.62, "SEP_VOTE_OUT")
        wire_stub_label(items, pin_pos(u5, "11"), -7.62, "JTAG_TCK")
        wire_stub_label(items, pin_pos(u5, "12"), -7.62, "JTAG_TMS")
        wire_stub_label(items, pin_pos(u5, "13"), -7.62, "JTAG_TDI")
        wire_stub_label(items, pin_pos(u5, "14"), -7.62, "JTAG_TDO")
        attach_pwr("GND", pin_pos(u5, "15"), dx=-7.62, dy=0.0)
        attach_pwr("GND", pin_pos(u5, "16"), dx=-15.24, dy=0.0)

        wire_stub_label(items, pin_pos(u5, "32"), 7.62, "CCDL_AB_TX")
        wire_stub_label(items, pin_pos(u5, "31"), 7.62, "CCDL_AB_RX")
        wire_stub_label(items, pin_pos(u5, "30"), 7.62, "CCDL_AC_TX")
        wire_stub_label(items, pin_pos(u5, "29"), 7.62, "CCDL_AC_RX")
        wire_stub_label(items, pin_pos(u5, "28"), 7.62, "ETH_A_TX")
        wire_stub_label(items, pin_pos(u5, "27"), 7.62, "ETH_A_RX")
        wire_stub_label(items, pin_pos(u5, "26"), 7.62, "ETH_B_TX")
        wire_stub_label(items, pin_pos(u5, "25"), 7.62, "ETH_B_RX")
        wire_stub_label(items, pin_pos(u5, "24"), 7.62, "CAN_A_TX")
        wire_stub_label(items, pin_pos(u5, "23"), 7.62, "CAN_A_RX")
        wire_stub_label(items, pin_pos(u5, "22"), 7.62, "CAN_B_TX")
        wire_stub_label(items, pin_pos(u5, "21"), 7.62, "CAN_B_RX")
        wire_stub_label(items, pin_pos(u5, "20"), 7.62, "LED_OK")
        wire_stub_label(items, pin_pos(u5, "19"), 7.62, "LED_FLT")
        attach_pwr("GND", pin_pos(u5, "18"), dx=7.62, dy=0.0)
        attach_pwr("GND", pin_pos(u5, "17"), dx=15.24, dy=0.0)

        # FPGA Decoupling Capacitors C8-C11
        for idx, (cx, rail) in enumerate([(198.12, "+1V2"), (210.82, "+1V2"), (223.52, "+3V3"), (236.22, "+3V3")], start=8):
            c = place("C", cx, 180.34, f"C{idx}")
            attach_pwr(rail, pin_pos(c, "1"), dy=-2.54)
            attach_pwr("GND", pin_pos(c, "2"), dy=2.54)

        # 25 MHz Oscillator Y1 + C12
        y1 = place("OSC_25MHZ", 55.88, 193.04, "Y1")
        attach_pwr("+3V3", pin_pos(y1, "1"), dx=-7.62, dy=0.0)
        attach_pwr("GND", pin_pos(y1, "2"), dx=-7.62, dy=0.0)
        attach_pwr("+3V3", pin_pos(y1, "4"), dx=7.62, dy=0.0)
        wire_stub_label(items, pin_pos(y1, "3"), 7.62, "CLK_25M")
        c12 = place("C", 86.36, 193.04, "C12")
        attach_pwr("+3V3", pin_pos(c12, "1"), dy=-2.54)
        attach_pwr("GND", pin_pos(c12, "2"), dy=2.54)

        # Window Watchdog U11 + R5 + Fail-Silent MOSFET Q1 + R6
        u11 = place("WD_SUPERVISOR", 119.38, 193.04, "U11")
        attach_pwr("+3V3", pin_pos(u11, "1"), dx=-7.62, dy=0.0)
        wire_stub_label(items, pin_pos(u11, "2"), -7.62, "WD_KICK")
        attach_pwr("GND", pin_pos(u11, "3"), dx=-7.62, dy=0.0)
        wire_stub_label(items, pin_pos(u11, "6"), 7.62, "RST_N")
        items.append(nc(pin_pos(u11, "5")))
        r5 = place("R", 142.24, 198.12, "R5")
        attach_pwr("+3V3", pin_pos(r5, "1"), dy=-2.54)
        wire_l_route(items, pin_pos(r5, "2"), pin_pos(u11, "4"), horiz_first=False)

        q1 = place("Q_NMOS", 172.72, 193.04, "Q1")
        wire_stub_label(items, pin_pos(q1, "1"), -7.62, "FAIL_SIL_EN")
        attach_pwr("GND", pin_pos(q1, "3"), dx=7.62, dy=0.0)
        r6 = place("R", 187.96, 180.34, "R6")
        attach_pwr("+3V3", pin_pos(r6, "1"), dy=-2.54)
        wire_l_route(items, pin_pos(r6, "2"), pin_pos(q1, "2"), horiz_first=False)
        wire_stub_label(items, pin_pos(q1, "2"), 7.62, "FAIL_SIL_OUT_N")

        # J5: Staging Interlock & JTAG Connector (8-pin)
        j5 = place("CONN_1x08", 55.88, 243.84, "J5")
        j5_nets = ["SEP_ARM_IN", "SEP_VOTE_OUT", "FAIL_SIL_OUT_N", "JTAG_TCK", "JTAG_TMS", "JTAG_TDI", "JTAG_TDO"]
        for i, net_name in enumerate(j5_nets, start=1):
            wire_stub_label(items, pin_pos(j5, str(i)), 7.62, net_name)
        attach_pwr("GND", pin_pos(j5, "8"), dx=7.62, dy=0.0)

        # Status LEDs D3 (OK), D4 (FLT)
        r7 = place("R", 119.38, 236.22, "R7")
        d3 = place("LED", 119.38, 251.46, "D3")
        wire_stub_label(items, pin_pos(r7, "1"), -5.08, "LED_OK")
        items.append(wire(pin_pos(r7, "2"), pin_pos(d3, "1")))
        attach_pwr("GND", pin_pos(d3, "2"), dy=2.54)

        r8 = place("R", 142.24, 236.22, "R8")
        d4 = place("LED", 142.24, 251.46, "D4")
        wire_stub_label(items, pin_pos(r8, "1"), -5.08, "LED_FLT")
        items.append(wire(pin_pos(r8, "2"), pin_pos(d4, "1")))
        attach_pwr("GND", pin_pos(d4, "2"), dy=2.54)

        # 4x M3 Chassis Ground Mounting Holes
        for i, hx in enumerate([175.26, 193.04, 210.82, 228.60], start=1):
            h = place("MOUNT_M3", hx, 243.84, f"H{i}")
            attach_pwr("GND", pin_pos(h, "1"), dx=-2.54, dy=2.54)

        # ==================== 3. 1 Gbps LVDS CCDL INTER-LANE MESH ====================
        u6 = place("LVDS_CCDL_XCVR", 304.80, 50.80, "U6")
        attach_pwr("+3V3", pin_pos(u6, "1"), dx=-7.62, dy=0.0)
        wire_stub_label(items, pin_pos(u6, "2"), -7.62, "CCDL_AB_TX")
        wire_stub_label(items, pin_pos(u6, "3"), -7.62, "CCDL_AB_RX")
        wire_stub_label(items, pin_pos(u6, "4"), -7.62, "CCDL_AC_TX")
        wire_stub_label(items, pin_pos(u6, "5"), -7.62, "CCDL_AC_RX")
        attach_pwr("GND", pin_pos(u6, "6"), dx=-7.62, dy=0.0)

        attach_pwr("+3V3", pin_pos(u6, "12"), dx=7.62, dy=0.0)
        wire_stub_label(items, pin_pos(u6, "11"), 7.62, "CCDL_AB_P")
        wire_stub_label(items, pin_pos(u6, "10"), 7.62, "CCDL_AB_N")
        wire_stub_label(items, pin_pos(u6, "9"), 7.62, "CCDL_AC_P")
        wire_stub_label(items, pin_pos(u6, "8"), 7.62, "CCDL_AC_N")
        attach_pwr("GND", pin_pos(u6, "7"), dx=7.62, dy=0.0)

        c13 = place("C", 281.94, 71.12, "C13")
        attach_pwr("+3V3", pin_pos(c13, "1"), dy=-2.54)
        attach_pwr("GND", pin_pos(c13, "2"), dy=2.54)

        r9 = place("R", 355.60, 43.18, "R9")
        wire_stub_label(items, pin_pos(r9, "1"), -5.08, "CCDL_AB_P")
        wire_stub_label(items, pin_pos(r9, "2"), -5.08, "CCDL_AB_N")
        r10 = place("R", 355.60, 63.50, "R10")
        wire_stub_label(items, pin_pos(r10, "1"), -5.08, "CCDL_AC_P")
        wire_stub_label(items, pin_pos(r10, "2"), -5.08, "CCDL_AC_N")

        j2 = place("CONN_1x06", 381.00, 50.80, "J2")
        wire_stub_label(items, pin_pos(j2, "1"), 7.62, "CCDL_AB_P")
        wire_stub_label(items, pin_pos(j2, "2"), 7.62, "CCDL_AB_N")
        attach_pwr("GND", pin_pos(j2, "3"), dx=7.62, dy=0.0)
        wire_stub_label(items, pin_pos(j2, "4"), 7.62, "CCDL_AC_P")
        wire_stub_label(items, pin_pos(j2, "5"), 7.62, "CCDL_AC_N")
        attach_pwr("GND", pin_pos(j2, "6"), dx=7.62, dy=0.0)

        # ==================== 4. DUAL 1000BASE-T1 TTETHERNET PHYs ====================
        for ref, uy, prefix, cap_idx, ac_start in [
            ("U7", 111.76, "ETH_A", 14, 16),
            ("U8", 152.40, "ETH_B", 15, 18),
        ]:
            u = place("ETH_1000T1_PHY", 304.80, uy, ref)
            attach_pwr("+3V3", pin_pos(u, "1"), dx=-7.62, dy=0.0)
            wire_stub_label(items, pin_pos(u, "2"), -7.62, "CLK_25M")
            wire_stub_label(items, pin_pos(u, "3"), -7.62, "RST_N")
            wire_stub_label(items, pin_pos(u, "4"), -7.62, f"{prefix}_TX")
            wire_stub_label(items, pin_pos(u, "5"), -7.62, f"{prefix}_RX")
            attach_pwr("GND", pin_pos(u, "6"), dx=-7.62, dy=0.0)

            attach_pwr("+3V3", pin_pos(u, "12"), dx=7.62, dy=0.0)
            wire_stub_label(items, pin_pos(u, "11"), 7.62, f"{prefix}_PHY_P")
            wire_stub_label(items, pin_pos(u, "10"), 7.62, f"{prefix}_PHY_N")
            items.append(nc(pin_pos(u, "9")))
            items.append(nc(pin_pos(u, "8")))
            attach_pwr("GND", pin_pos(u, "7"), dx=7.62, dy=0.0)

            c_dec = place("C", 281.94, uy + 15.24, f"C{cap_idx}")
            attach_pwr("+3V3", pin_pos(c_dec, "1"), dy=-2.54)
            attach_pwr("GND", pin_pos(c_dec, "2"), dy=2.54)

            ca = place("C", 355.60, uy - 5.08, f"C{ac_start}")
            wire_stub_label(items, pin_pos(ca, "1"), -5.08, f"{prefix}_PHY_P")
            wire_stub_label(items, pin_pos(ca, "2"), 5.08, f"{prefix}_MDI_P")
            cb = place("C", 355.60, uy + 10.16, f"C{ac_start + 1}")
            wire_stub_label(items, pin_pos(cb, "1"), -5.08, f"{prefix}_PHY_N")
            wire_stub_label(items, pin_pos(cb, "2"), 5.08, f"{prefix}_MDI_N")

        j3 = place("CONN_1x06", 381.00, 132.08, "J3")
        wire_stub_label(items, pin_pos(j3, "1"), 7.62, "ETH_A_MDI_P")
        wire_stub_label(items, pin_pos(j3, "2"), 7.62, "ETH_A_MDI_N")
        attach_pwr("GND", pin_pos(j3, "3"), dx=7.62, dy=0.0)
        wire_stub_label(items, pin_pos(j3, "4"), 7.62, "ETH_B_MDI_P")
        wire_stub_label(items, pin_pos(j3, "5"), 7.62, "ETH_B_MDI_N")
        attach_pwr("GND", pin_pos(j3, "6"), dx=7.62, dy=0.0)

        # ==================== 5. DUAL ISOLATED CAN-FD (5 Mbps) ====================
        for ref, uy, prefix, c_idx, r_idx in [
            ("U9", 205.74, "CAN_A", 20, 11),
            ("U10", 241.30, "CAN_B", 21, 12),
        ]:
            u = place("CANFD_ISO_XCVR", 304.80, uy, ref)
            attach_pwr("+3V3", pin_pos(u, "1"), dx=-7.62, dy=0.0)
            wire_stub_label(items, pin_pos(u, "2"), -7.62, f"{prefix}_RX")
            wire_stub_label(items, pin_pos(u, "3"), -7.62, f"{prefix}_TX")
            attach_pwr("GND", pin_pos(u, "4"), dx=-7.62, dy=0.0)

            attach_pwr("+5V", pin_pos(u, "8"), dx=7.62, dy=0.0)
            wire_stub_label(items, pin_pos(u, "7"), 7.62, f"{prefix}_H")
            wire_stub_label(items, pin_pos(u, "6"), 7.62, f"{prefix}_L")
            attach_pwr("GND", pin_pos(u, "5"), dx=7.62, dy=0.0)

            c_dec = place("C", 281.94, uy + 10.16, f"C{c_idx}")
            attach_pwr("+5V", pin_pos(c_dec, "1"), dy=-2.54)
            attach_pwr("GND", pin_pos(c_dec, "2"), dy=2.54)

            r_term = place("R", 355.60, uy, f"R{r_idx}")
            wire_stub_label(items, pin_pos(r_term, "1"), -5.08, f"{prefix}_H")
            wire_stub_label(items, pin_pos(r_term, "2"), -5.08, f"{prefix}_L")

        j4 = place("CONN_1x06", 381.00, 223.52, "J4")
        wire_stub_label(items, pin_pos(j4, "1"), 7.62, "CAN_A_H")
        wire_stub_label(items, pin_pos(j4, "2"), 7.62, "CAN_A_L")
        attach_pwr("GND", pin_pos(j4, "3"), dx=7.62, dy=0.0)
        wire_stub_label(items, pin_pos(j4, "4"), 7.62, "CAN_B_H")
        wire_stub_label(items, pin_pos(j4, "5"), 7.62, "CAN_B_L")
        attach_pwr("GND", pin_pos(j4, "6"), dx=7.62, dy=0.0)

        s.create_items(items)

    apply_sheet_metadata_and_values(SCH_PATH)
    print(f"FCU Voter A3 schematic written to {SCH_PATH}")


if __name__ == "__main__":
    build()
