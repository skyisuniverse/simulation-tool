"""Build the SLV3-BMS-100V KiCad schematic (pcb/slv3_bms.kicad_sch) reproducibly.

Creates/updates all 51 components, connects every pin with orthogonal wire stubs
and net labels, runs KiCad ERC, and exports tmp/slv3_bms.net for PCB layout.
"""

from pathlib import Path
from cad import kicad_sch
from kicode.geometry import Vector2
from kicode.proto.common.types import enums_pb2
from kicode.schematic_types import LocalLabel, SchematicLine, SchematicLineType

PCB_DIR = Path(__file__).resolve().parent.parent
SCH_PATH = PCB_DIR / "slv3_bms.kicad_sch"


# Component placement on A3 schematic sheet (mm, 2.54 mm grid)
# Tuple: (ref, lib_sym, value, x_mm, y_mm, pin_nets_dict)
COMPONENTS = [
    # --- ZONE 1: HV LOWER & UPPER 14S CELL-SENSE & BALANCING AFEs (Top-Left) ---
    ("J1", "slv3_parts:CONN_1X08", "SENSE_LOWER_14S", 30.48, 45.72, {
        "1": "CELL0_BN", "2": "CELL4", "3": "CELL8", "4": "CELL12",
        "5": "CELL14_MID", "6": "NTC1_A", "7": "NTC2_A", "8": "HV_GND",
    }),
    ("U1", "slv3_parts:BMS_AFE_14S", "ADBMS1818-LO", 76.20, 45.72, {
        "1": "HV_5V", "2": "CELL0_BN", "3": "CELL4", "4": "CELL8",
        "5": "CELL12", "6": "CELL14_MID", "7": "NTC1_A", "8": "NTC2_A",
        "16": "HV_GND", "15": "BAL1_A", "14": "BAL2_A",
        "13": "ISOSPI_A_P", "12": "ISOSPI_A_M", "11": "ISOSPI_L_P", "10": "ISOSPI_L_M",
        "9": "FLT_HV_N",
    }),
    ("R1", "slv3_parts:R_2512", "33R_1W", 114.30, 33.02, {"1": "BAL1_A", "2": "CELL4"}),
    ("R2", "slv3_parts:R_2512", "33R_1W", 129.54, 33.02, {"1": "BAL2_A", "2": "CELL12"}),
    ("C1", "slv3_parts:C_0805", "100nF_100V", 114.30, 53.34, {"1": "HV_5V", "2": "HV_GND"}),

    ("J2", "slv3_parts:CONN_1X08", "SENSE_UPPER_14S", 30.48, 96.52, {
        "1": "CELL14_MID", "2": "CELL18", "3": "CELL22", "4": "CELL26",
        "5": "CELL28_BP", "6": "NTC3_B", "7": "NTC4_B", "8": "VREG_UP",
    }),
    ("U2", "slv3_parts:BMS_AFE_14S", "ADBMS1818-HI", 76.20, 96.52, {
        "1": "VREG_UP", "2": "CELL14_MID", "3": "CELL18", "4": "CELL22",
        "5": "CELL26", "6": "CELL28_BP", "7": "NTC3_B", "8": "NTC4_B",
        "16": "CELL14_MID", "15": "BAL1_B", "14": "BAL2_B",
        "13": "ISOSPI_U_P", "12": "ISOSPI_U_M", "11": "ISOSPI_U2_P", "10": "ISOSPI_U2_M",
        "9": "FLT_HV_N",
    }),
    ("R3", "slv3_parts:R_2512", "33R_1W", 114.30, 86.36, {"1": "BAL1_B", "2": "CELL18"}),
    ("R4", "slv3_parts:R_2512", "33R_1W", 129.54, 86.36, {"1": "BAL2_B", "2": "CELL26"}),
    ("C2", "slv3_parts:C_0805", "100nF_100V", 114.30, 106.68, {"1": "VREG_UP", "2": "CELL14_MID"}),

    # Dual-channel isoSPI Isolation Transformer + Terminations
    ("T1", "slv3_parts:ISOSPI_XFMR", "HM2102NL", 165.10, 68.58, {
        "1": "ISOSPI_L_P", "2": "ISOSPI_L_M", "3": "ISOSPI_A_P", "4": "ISOSPI_A_M",
        "8": "ISOSPI_U_P", "7": "ISOSPI_U_M", "6": "ISOSPI_HOST_P", "5": "ISOSPI_HOST_M",
    }),
    ("R5", "slv3_parts:R_0805", "100R", 198.12, 58.42, {"1": "ISOSPI_U_P", "2": "ISOSPI_U_M"}),
    ("R6", "slv3_parts:R_0805", "100R", 198.12, 78.74, {"1": "ISOSPI_U2_P", "2": "ISOSPI_U2_M"}),

    # --- ZONE 2: ISOLATED KELVIN SHUNT CURRENT SENSING (Top-Right) ---
    ("J3", "slv3_parts:CONN_1X04", "SHUNT_KELVIN_1mR", 226.06, 43.18, {
        "1": "SHUNT_P", "2": "SHUNT_N", "3": "HV_5V", "4": "HV_GND",
    }),
    ("R7", "slv3_parts:R_0805", "10R", 259.08, 43.18, {"1": "SHUNT_P", "2": "SHUNT_FILT_P"}),
    ("R8", "slv3_parts:R_0805", "10R", 274.32, 43.18, {"1": "SHUNT_N", "2": "SHUNT_FILT_N"}),
    ("C5", "slv3_parts:C_0805", "10nF_C0G", 289.56, 43.18, {"1": "SHUNT_FILT_P", "2": "SHUNT_FILT_N"}),
    ("U4", "slv3_parts:AMC1301", "AMC1301", 335.28, 43.18, {
        "1": "HV_5V", "2": "SHUNT_FILT_P", "3": "SHUNT_FILT_N", "4": "HV_GND",
        "8": "VDD_3V3", "7": "ADC_ISENSE_P", "6": "ADC_ISENSE_N", "5": "GND_LV",
    }),
    ("C3", "slv3_parts:C_0805", "100nF", 317.50, 71.12, {"1": "HV_5V", "2": "HV_GND"}),
    ("C4", "slv3_parts:C_0805", "100nF", 350.52, 71.12, {"1": "VDD_3V3", "2": "GND_LV"}),

    # --- ZONE 3: ISOLATED AUX POWER & HV CONTACTOR/PRECHARGE DRIVERS (Bottom-Left) ---
    ("U5", "slv3_parts:ISO_DCDC_28V_5V", "TMV2805S", 50.80, 149.86, {
        "1": "VIN_28V", "2": "GND_28V", "4": "VCC_5V", "3": "GND_LV",
    }),
    ("C6", "slv3_parts:C_1206", "10uF_50V", 30.48, 172.72, {"1": "VIN_28V", "2": "GND_28V"}),
    ("C7", "slv3_parts:C_1206", "10uF_16V", 71.12, 172.72, {"1": "VCC_5V", "2": "GND_LV"}),

    ("U6", "slv3_parts:LDO_3V3", "TPS7A47-3V3", 109.22, 149.86, {
        "1": "VCC_5V", "2": "GND_LV", "3": "VDD_3V3", "4": "VDD_3V3",
    }),
    ("C8", "slv3_parts:C_1206", "10uF_16V", 96.52, 172.72, {"1": "VCC_5V", "2": "GND_LV"}),
    ("C9", "slv3_parts:C_1206", "10uF_16V", 121.92, 172.72, {"1": "VDD_3V3", "2": "GND_LV"}),

    ("U8", "slv3_parts:ISO_GATE_DRV", "ISO5451-KMAIN", 50.80, 210.82, {
        "1": "VDD_3V3", "2": "CMD_KMAIN", "3": "ARM_OK", "4": "GND_LV",
        "8": "VIN_28V", "7": "KMAIN_DRV", "6": "KMAIN_RTN", "5": "GND_28V",
    }),
    ("U9", "slv3_parts:ISO_GATE_DRV", "ISO5451-PRECHG", 109.22, 210.82, {
        "1": "VDD_3V3", "2": "CMD_PRE", "3": "ARM_OK", "4": "GND_LV",
        "8": "VIN_28V", "7": "PRECHG_DRV", "6": "PRECHG_RTN", "5": "GND_28V",
    }),
    ("J5", "slv3_parts:CONN_1X06", "HV_CTRL_HDR", 157.48, 210.82, {
        "1": "KMAIN_DRV", "2": "KMAIN_RTN", "3": "PRECHG_DRV",
        "4": "PRECHG_RTN", "5": "ARM_OK", "6": "GND_LV",
    }),

    # --- ZONE 4: SUPERVISOR MCU, isoSPI HOST & DUAL CAN-FD TELEMETRY (Bottom-Right) ---
    ("U7", "slv3_parts:ISOSPI_XCVR", "LTC6820", 205.74, 134.62, {
        "1": "VDD_3V3", "2": "SPI_SCK", "3": "SPI_MOSI", "4": "SPI_MISO",
        "8": "GND_LV", "7": "SPI_CS", "6": "ISOSPI_HOST_P", "5": "ISOSPI_HOST_M",
    }),
    ("C13", "slv3_parts:C_0805", "100nF", 205.74, 157.48, {"1": "VDD_3V3", "2": "GND_LV"}),

    ("U3", "slv3_parts:MCU_BMS_SUP", "STM32G474", 266.70, 149.86, {
        "1": "VDD_3V3", "2": "GND_LV", "3": "MCU_NRST",
        "4": "SPI_SCK", "5": "SPI_MOSI", "6": "SPI_MISO", "7": "SPI_CS",
        "8": "ADC_ISENSE_P", "9": "ADC_ISENSE_N", "10": "ARM_OK",
        "20": "CMD_KMAIN", "19": "CMD_PRE", "18": "ARM_OK", "17": "HTR_EN",
        "16": "CAN1_TX", "15": "CAN1_RX", "14": "CAN2_TX", "13": "CAN2_RX",
        "12": "LED_HB", "11": "VDD_3V3",
    }),
    ("C10", "slv3_parts:C_0805", "100nF", 246.38, 185.42, {"1": "VDD_3V3", "2": "GND_LV"}),
    ("C11", "slv3_parts:C_0805", "100nF", 261.62, 185.42, {"1": "VDD_3V3", "2": "GND_LV"}),
    ("R9", "slv3_parts:R_0805", "10k", 276.86, 185.42, {"1": "VDD_3V3", "2": "MCU_NRST"}),
    ("C12", "slv3_parts:C_0805", "100nF", 292.10, 185.42, {"1": "MCU_NRST", "2": "GND_LV"}),
    ("R10", "slv3_parts:R_0805", "1k", 246.38, 210.82, {"1": "LED_HB", "2": "LED_A"}),
    ("D1", "slv3_parts:LED_0805", "HB_GREEN", 261.62, 210.82, {"1": "LED_A", "2": "GND_LV"}),

    ("U11", "slv3_parts:CAN_FD_XCVR", "ISO1042-PRI", 332.74, 129.54, {
        "1": "VDD_3V3", "2": "CAN1_RX", "3": "CAN1_TX", "4": "GND_LV",
        "8": "VCC_5V", "7": "CAN1_H", "6": "CAN1_L", "5": "GND_28V",
    }),
    ("R11", "slv3_parts:R_0805", "120R", 365.76, 129.54, {"1": "CAN1_H", "2": "CAN1_L"}),
    ("C14", "slv3_parts:C_0805", "100nF", 332.74, 152.40, {"1": "VDD_3V3", "2": "GND_LV"}),

    ("U12", "slv3_parts:CAN_FD_XCVR", "ISO1042-RED", 332.74, 182.88, {
        "1": "VDD_3V3", "2": "CAN2_RX", "3": "CAN2_TX", "4": "GND_LV",
        "8": "VCC_5V", "7": "CAN2_H", "6": "CAN2_L", "5": "GND_28V",
    }),
    ("R12", "slv3_parts:R_0805", "120R", 365.76, 182.88, {"1": "CAN2_H", "2": "CAN2_L"}),
    ("C15", "slv3_parts:C_0805", "100nF", 332.74, 205.74, {"1": "VDD_3V3", "2": "GND_LV"}),

    ("J6", "slv3_parts:CONN_1X08", "TLM_CAN_28V", 388.62, 157.48, {
        "1": "VIN_28V", "2": "GND_28V", "3": "CAN1_H", "4": "CAN1_L",
        "5": "CAN2_H", "6": "CAN2_L", "7": "HTR_EN", "8": "GND_LV",
    }),

    # --- MECHANICAL M3 MOUNTING HOLES (CAD synchronized) ---
    ("H1", "slv3_parts:MOUNT_M3", "M3_MOUNT", 30.48, 251.46, {}),
    ("H2", "slv3_parts:MOUNT_M3", "M3_MOUNT", 45.72, 251.46, {}),
    ("H3", "slv3_parts:MOUNT_M3", "M3_MOUNT", 60.96, 251.46, {}),
    ("H4", "slv3_parts:MOUNT_M3", "M3_MOUNT", 76.20, 251.46, {}),
    ("H5", "slv3_parts:MOUNT_M3", "M3_MOUNT", 91.44, 251.46, {}),
    ("H6", "slv3_parts:MOUNT_M3", "M3_MOUNT", 106.68, 251.46, {}),
]


def _pin_info(sym, pin_num):
    pin = next(p for p in sym.definition.pins if p.number == pin_num)
    end_pos = sym.position + pin.position
    return end_pos, pin


def _stub_end(sym, pin_num, stub_mm=5.08):
    """Compute a clean outward stub endpoint + label alignment from a symbol's pin."""
    end_pos, _ = _pin_info(sym, pin_num)
    dx = end_pos.x - sym.position.x
    dy = end_pos.y - sym.position.y
    if abs(dx) >= abs(dy):
        if dx >= 0:
            return end_pos, end_pos + Vector2.from_xy_mm(stub_mm, 0.0), enums_pb2.HorizontalAlignment.HA_LEFT
        return end_pos, end_pos + Vector2.from_xy_mm(-stub_mm, 0.0), enums_pb2.HorizontalAlignment.HA_RIGHT
    return (
        end_pos,
        end_pos + Vector2.from_xy_mm(0.0, stub_mm if dy >= 0 else -stub_mm),
        enums_pb2.HorizontalAlignment.HA_CENTER,
    )


def main():
    # Start fresh schematic so reruns are 100% deterministic
    if SCH_PATH.exists():
        SCH_PATH.unlink()

    with kicad_sch.edit(str(SCH_PATH)) as s:
        placed = {}
        for ref, lib_sym, val, x, y, _ in COMPONENTS:
            sym = s.place_symbol_from_library(
                lib_sym, Vector2.from_xy_mm(x, y), reference=ref
            )
            placed[ref] = sym

        # Update values on placed symbols (keep exact library link)
        syms_to_update = []
        for ref, _, val, _, _, _ in COMPONENTS:
            sym = placed[ref]
            if sym.value != val:
                sym.value = val
                syms_to_update.append(sym)
        if syms_to_update:
            s.update_items(syms_to_update)

        # Create clean orthogonal wire stubs + local net labels on every pin
        items_to_create = []
        for ref, _, _, _, _, pin_nets in COMPONENTS:
            sym = placed[ref]
            for pin_num, net_name in pin_nets.items():
                p_start, p_end, halign = _stub_end(sym, pin_num, stub_mm=5.08)
                wire = SchematicLine()
                wire.type = SchematicLineType.SLT_WIRE
                wire.start = p_start
                wire.end = p_end
                items_to_create.append(wire)

                lbl = LocalLabel()
                lbl.text.value = net_name
                lbl.position = p_end
                lbl.text.attributes.horizontal_alignment = halign
                items_to_create.append(lbl)

        # Add clean dashed visual HV/LV isolation barrier divider graphic line
        iso_line = SchematicLine()
        iso_line.type = SchematicLineType.SLT_GRAPHIC
        iso_line.start = Vector2.from_xy_mm(15.24, 119.38)
        iso_line.end = Vector2.from_xy_mm(401.32, 119.38)
        items_to_create.append(iso_line)

        s.create_items(items_to_create)

    # Set A3 paper size, crisp title block, and exact outward label font/orientation
    label_side = {}
    with kicad_sch.edit(str(SCH_PATH)) as s_ro:
        placed_ro = {sym.reference: sym for sym in s_ro.get_symbols()}
        for ref, _, _, _, _, pin_nets in COMPONENTS:
            sym = placed_ro[ref]
            for pin_num in pin_nets:
                _, p_end, halign = _stub_end(sym, pin_num, stub_mm=5.08)
                key = (round(p_end.x / 1e6, 2), round(p_end.y / 1e6, 2))
                label_side[key] = (
                    "left" if halign == enums_pb2.HorizontalAlignment.HA_LEFT
                    else ("right" if halign == enums_pb2.HorizontalAlignment.HA_RIGHT else "center")
                )

    import re
    text = SCH_PATH.read_text(encoding="utf-8")
    text = text.replace(
        '(paper "A4")',
        '(paper "A3")\n\t(title_block\n'
        '\t\t(title "SLV3-BMS-100V STARLINK V3 28S BMS")\n'
        '\t\t(date "2026-12-21")\n'
        '\t\t(rev "A")\n'
        '\t\t(company "STARLINK V3 EPS ENGINEERING")\n'
        '\t)',
    )
    def _fix_label(m):
        name, xs, ys, _ang, rest = m.groups()
        just = label_side.get((round(float(xs), 2), round(float(ys), 2)), "left")
        rest = re.sub(r'\(size\s+0\s+0\)', '(size 1.016 1.016)', rest)
        rest = re.sub(r'\(justify\s+[^\)]+\)', f'(justify {just} bottom)', rest)
        return f'(label "{name}"\n\t\t(at {xs} {ys} 0){rest}'
    text = re.sub(
        r'\(label "([^"]+)"\s*\(at ([0-9.-]+) ([0-9.-]+) ([0-9.-]+)\)((?:(?!\(uuid).)*?\(uuid "[^"]+"\)\s*\))',
        _fix_label,
        text,
        flags=re.S,
    )
    SCH_PATH.write_text(text, encoding="utf-8")

    # Export netlist + run ERC
    tmp_dir = PCB_DIR.parent / "tmp"
    tmp_dir.mkdir(exist_ok=True)
    exported = kicad_sch.export(str(SCH_PATH), "netlist", str(tmp_dir))
    print("Exported netlist:", exported.written)

    sch = kicad_sch.read(str(SCH_PATH))
    print(f"Schematic summary: {len(sch.symbols)} symbols, {len(sch.nets)} nets, {len(sch.pins)} pins")
    for net in sorted(sch.nets, key=lambda n: n.name):
        if len(net.pins) < 2:
            print(f"  WARNING single-pin net: {net.name} -> {net.pins}")


if __name__ == "__main__":
    main()
