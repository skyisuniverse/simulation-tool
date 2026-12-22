# LUMA-8P Desktop Photonic AI Workstation — Bill of Materials (BOM)

**Project:** LUMA-8P Hybrid Silicon Photonics AI Accelerator  
**Revision:** `1.0`  
**Currency:** USD (engineering estimates for Qty 1 Lab Prototype vs. Qty 100 Pilot Production)

---

## 1. Photonic Integrated Circuit & Optical Sub-Assemblies

| Item | Ref / Sub-Assy | Description | Representative Part / Foundry | Qty | Unit Cost (Qty 1) | Unit Cost (Qty 100) |
|---|---|---|---|---:|---:|---:|
| OPT-01 | `PIC1` | 220 nm SOI Silicon Photonics Die (`16 × 16 mm`, 64-MZI Clements Mesh, 8×8 MRM, 8-ch AWG, 64 Ge-PD) | AIM Photonics / AMF / IMEC MPW Shuttle | 1 | \$4,200.00 | \$380.00 |
| OPT-02 | `SUB1` | 2.5D Photonic Interposer Substrate (`36 × 36 × 1.2 mm`, organic/glass-core, ENIG, flip-chip C4 + 128-ch DAC/TIA chiplets) | Custom High-Density Interposer + Assembly | 1 | \$1,450.00 | \$240.00 |
| OPT-03 | `FAU1` | 16-Channel Quartz V-Groove Fiber Array Unit, $127\ \mu\text{m}$ pitch, PM-1550, AR-coated $0^\circ$/$8^\circ$ facet | OZ Optics / Senko Custom FAU-16-PM | 1 | \$380.00 | \$115.00 |
| OPT-04 | `LASER1` | 8-Channel C-Band CW DWDM Comb Laser Module (1544.53–1555.75 nm, 200 GHz, +18 dBm/ch, PM-1550, integrated TEC) | Coherent / Ayar Labs / Freedom Photonics CW-WDM8 | 1 | \$3,600.00 | \$920.00 |
| OPT-05 | `P_FC1..8` | Panel-Mount FC/APC Simplex Optical Bulkhead Adapter (Green, Ceramic Sleeve, PM Keyed) | Thorlabs ADAFC4 / Senko | 8 | \$14.50 | \$6.20 |
| OPT-06 | `P_MPO1` | Panel-Mount MPO-16 APC Optical Bulkhead Adapter + Internal PM-1550 Breakout | US Conec / Senko MPO16-APC | 1 | \$85.00 | \$32.00 |
| OPT-07 | `FIB1` | Internal PM-1550 Yellow-Jacketed 900 µm Loose-Tube Fiber Harness (FC/APC & Splice Boots) | Corning PM1550-XP Harness | 1 | \$160.00 | \$55.00 |
| | | **Subtotal — Photonic & Optical Subsystem** | | | **\$9,991.00** | **\$1,791.60** |

---

## 2. Electro-Optic Control PCB (`pcb/luma8p_ctrl.kicad_pcb`, `160 × 110 mm`)

*All reference designators below correspond 1:1 to `pcb/luma8p_ctrl.kicad_sch` and `pcb/luma8p_ctrl.kicad_pcb`.*

| RefDes | Qty | Value / Part | Package / Footprint | MPN (Representative) | Function | Unit Cost (Qty 1) |
|---|---:|---|---|---|---|---:|
| `PCB1` | 1 | 2-Layer FR-4, 1.6 mm, 1 oz Cu, ENIG, Matte Black | `160.0 × 110.0 mm` | JLCPCB / PCBWay Standard | Main Electro-Optic Control Board | \$28.00 |
| `U1` | 1 | TPS54560B (60V, 5A Step-Down Buck) | `SOIC-8-EP` | `TPS54560BDDAR` | 24 V → +12V_SYS Power Regulator | \$4.20 |
| `U2` | 1 | TPS563201 / Buck (17V, 3A Step-Down) | `SOIC-8` | `TPS563201DDCR` (SOIC-8 alt: `LMR14030SDDA`) | +12V_SYS → +5V_ANA Pre-Regulator | \$2.80 |
| `U3` | 1 | ADM7150 (800 mA Ultra-Low-Noise LDO, 3.3V) | `SOIC-8-EP` | `ADM7150ARDZ-3.3` | +5V_ANA → +3V3_DIG Logic Rail | \$6.50 |
| `U4` | 1 | ADM7150 (800 mA Ultra-Low-Noise LDO, 3.3V) | `SOIC-8-EP` | `ADM7150ARDZ-3.3` | +5V_ANA → +3V3_ANA Precision Analog Rail | \$6.50 |
| `U5` | 1 | STM32G474CBT6 (170 MHz Cortex-M4F MCU) | `LQFP-48 (7×7 mm)` | `STM32G474CBT6` | System Controller, TEC PID, USB-C, SPI/I2C | \$6.90 |
| `U6` | 1 | DAC80508 (8-Ch 16-Bit Precision SPI DAC) | `TSSOP-16` | `DAC80508ZRTER` (16-pin equiv) | 8-Ch MZI Phase-Shifter Precision DAC | \$14.50 |
| `U7` | 1 | REF5025 (2.500 V, 3 ppm/°C Voltage Ref) | `SOIC-8` | `REF5025AIDR` | Precision Reference for DAC (`U6`) & ADC (`U9`) | \$4.10 |
| `U8` | 1 | OPA4380 / Quad Low-Noise TIA Op-Amp | `SOIC-14` | `OPA4380AIDR` | 4-Ch Ge-PD Transimpedance Amplifier Stage | \$8.40 |
| `U9` | 1 | MCP3204 / ADS8684-Class 4-Ch SPI ADC | `SOIC-14` | `MCP3204-BI/SL` | 4-Ch Photodiode Voltage Digitizer | \$3.90 |
| `U10` | 1 | DRV8871 (3.6A H-Bridge Brushed/TEC Driver) | `SOIC-8-EP` | `DRV8871DDAR` | Bi-Directional 20 kHz PWM Peltier TEC Driver | \$3.10 |
| `Q1` | 1 | Si2302 / AO3400A Logic-Level N-MOSFET | `SOT-23` | `AO3400A` | Interlock-Gated Laser Enable Switch | \$0.35 |
| `D1` | 1 | SMBJ28A 28V Unidirectional TVS Diode | `DO-214AA (SMB)` | `SMBJ28A` | 24 V Input Surge & ESD Protection | \$0.55 |
| `D2` | 1 | SS54 40V 5A Schottky Catch Diode | `DO-214AB (SMC)` | `SS54` | Buck Freewheeling Diode for `U1` | \$0.45 |
| `F1` | 1 | 5A 63V Slow-Blow SMD Fuse | `2410 SMD` | `0452005.MRL` | Primary 24 V Overcurrent Protection | \$0.95 |
| `L1` | 1 | 15 µH 5.5A Shielded Power Inductor | `SMD 7×7 mm` | `SRP7050TA-150M` | `U1` 24V→12V Buck Inductor | \$1.60 |
| `L2` | 1 | 4.7 µH 3.5A Shielded Power Inductor | `SMD 5×5 mm` | `XAL5030-472MEB` | `U2` 12V→5V Buck Inductor | \$1.35 |
| `Y1` | 1 | 16.000 MHz ±10 ppm SMD Crystal | `3225 2-pad` | `ABM8-16.000MHZ-B2-T` | MCU Precision Clock Source | \$0.90 |
| `J1` | 1 | 2-Pin 5.08 mm High-Current Power Terminal | `THT 2×1 5.08 mm` | `Phoenix 1729128` | +24V DC System Power Input | \$1.80 |
| `J2` | 1 | USB Type-C Receptacle (USB 2.0) | `USB-C 12-pin SMD` | `GCT USB4105-GF-A` | Host Telemetry & Matrix Programming | \$1.65 |
| `J3` | 1 | 1×6 Pin Header (2.54 mm) | `PinHeader 1×6` | `Amphenol 68000-106HLF` | SWD Debug & UART Console | \$0.45 |
| `J4` | 1 | 1×4 Pin Header (2.54 mm) | `PinHeader 1×4` | `JST XH B4B-XH-A` | Front 2.4" OLED Telemetry Display (I2C) | \$0.40 |
| `J5` | 1 | 2×10 Pin Precision Header (2.54 mm) | `PinHeader 2×10` | `Samtec TSW-110-07-G-D` | PIC Interposer Mezzanine Interface | \$2.60 |
| `J6` | 1 | 2-Pin 3.50 mm Terminal Block | `THT 2×1 3.50 mm` | `Phoenix 1984617` | 40×40 mm Peltier TEC Drive Output | \$1.20 |
| `J7` | 1 | 2-Pin 2.54 mm Sensor Header | `PinHeader 1×2` | `JST XH B2B-XH-A` | 10 kΩ NTC Copper Pedestal Thermistor | \$0.30 |
| `J8` | 1 | 2-Pin 2.54 mm Safety Interlock Header | `PinHeader 1×2` | `JST XH B2B-XH-A` | Top Lid Magnetic Reed Optical Safety Interlock | \$0.30 |
| `J9` | 1 | 1×6 Pin Laser Control/Power Header | `PinHeader 1×6` | `Molex 22-23-2061` | CW Comb Laser Power, Enable & Fault Monitor | \$0.65 |
| `J10` | 1 | 1×4 Pin PWM Fan Header | `PinHeader 1×4` | `Molex 47053-1000` | Dual 60 mm Exhaust Fan Power & PWM Control | \$0.55 |
| `R1`–`R20` | 20 | 0805 0.1% / 1% Thin-Film Resistors | `R_0805` | Susumu / Yageo | Feedback dividers, 10 kΩ TIA gain, 10 kΩ NTC ref, I2C pull-ups, current limit | \$3.40 |
| `C1`–`C24` | 24 | 0805 X7R / C0G MLCC Capacitors | `C_0805` | Murata GRM21 | Bulk, decoupling, 18 pF XTAL load, 1 pF C0G TIA feedback | \$4.80 |
| `LD1`–`LD2` | 2 | 0805 Green / Amber Status LEDs | `LED_0805` | Wurth 150080GS75000 | +3.3V Power Good & Laser Armed Indicators | \$0.40 |
| | | **Subtotal — Control PCB & Electronics (PCBA)** | | | | **\$113.55** (Qty 100: **\$58.00**) |

---

## 3. Thermal & Cooling Subsystem

| Item | Ref | Description | Representative Part | Qty | Unit Cost (Qty 1) | Unit Cost (Qty 100) |
|---|---|---|---|---:|---:|---:|
| THM-01 | `PED1` | CNC Machined OFHC C10100 Copper Optical Thermal Pedestal (`42 × 42 × 18 mm`, lapped flat $\le 5\ \mu\text{m}$) | Custom CNC Copper | 1 | \$95.00 | \$24.00 |
| THM-02 | `TEC1` | High-Reliability Single-Stage Peltier Module (`40 × 40 × 3.8 mm`, $Q_{\max} = 52\text{ W}$, $I_{\max} = 6\text{ A}$) | Same Sky / CUI `CP60440` | 1 | \$34.00 | \$16.50 |
| THM-03 | `HS1` | Rear Finned 6063 Aluminum Heatsink (`150 × 28 × 46 mm`) + 3× Ø6 mm Sintered Copper Heatpipes | Custom Heatpipe Coldplate Assembly | 1 | \$185.00 | \$42.00 |
| THM-04 | `FAN1..2` | 60 × 60 × 15 mm Low-Noise 12V PWM Axial Exhaust Fan (< 22 dBA, 14 CFM ea.) | Noctua `NF-A6x15 PWM` (12V) | 2 | \$17.95 | \$11.50 |
| THM-05 | `NTC1` | 10 kΩ ±0.1% Glass-Bead Precision NTC Thermistor (Embedded in Copper Pedestal) | TE Connectivity `GA10K3A1B` | 1 | \$14.00 | \$5.50 |
| THM-06 | `TIM1` | Indium Foil / Phase-Change Thermal Interface Pads (PIC–Pedestal–TEC–Coldplate) | Indium Corp / Honeywell PTM7950 | 1 | \$22.00 | \$6.00 |
| | | **Subtotal — Thermal & Cooling Subsystem** | | | **\$385.90** | **\$117.00** |

---

## 4. Mechanical Enclosure, Display & Accessories

| Item | Ref | Description | Material / Finish | Qty | Unit Cost (Qty 1) | Unit Cost (Qty 100) |
|---|---|---|---|---:|---:|---:|
| MEC-01 | `CHS1` | CNC Milled Lower Unibody Chassis (`240 × 200 × 68 mm`), integrated M3 standoffs & side intake louvers | 6061-T6 Al, Bead-Blast Dark Anodized (`#252b34`) | 1 | \$420.00 | \$92.00 |
| MEC-02 | `LID1` | CNC Milled Hinged Top Bezel Frame with Recessed Window Rabbet & Rear Friction Hinges | 6061-T6 Al, Bead-Blast Slate Anodized (`#2B313B`) | 1 | \$210.00 | \$48.00 |
| MEC-03 | `WIN1` | Anti-Reflective Optical Inspection Window (`150 × 116 × 3.0 mm`, beveled edge, VIS AR coated) | Schott Borofloat 33 Borosilicate Glass | 1 | \$75.00 | \$18.00 |
| MEC-04 | `FRT1` | Front Instrument Sub-Bezel + 2.4" Monochrome/Amber OLED Module (`SSD1309` I2C) + Illuminated Pushbutton | Anodized Al + Glass OLED | 1 | \$68.00 | \$26.00 |
| MEC-05 | `SPOOL1` | CNC Machined Minimum-Bend-Radius ($R \ge 25\text{ mm}$) Fiber Management Spool & Retention Clips | 6061-T6 Al, Clear/Gold Anodized | 1 | \$45.00 | \$9.50 |
| MEC-06 | `FT1..4` | Machined Aluminum + Sorbothane Elastomer Optical Vibration-Isolation Feet (`Ø22 × 6 mm`) | 6061-T6 + 50A Sorbothane | 4 | \$8.00 | \$2.80 |
| MEC-07 | `ILK1` | Hermetic Magnetic Reed Lid Interlock Switch + Rear Laser Key Switch + 2× SMA Bulkheads | Littelfuse `59025` + Keylock + Amphenol SMA | 1 | \$38.00 | \$15.00 |
| MEC-08 | `PSU1` | External Medical/Lab Grade 24 V DC 150 W Power Adapter (UL/CE, Locking Output) | Mean Well `GST160A24-R7B` | 1 | \$62.00 | \$38.00 |
| MEC-09 | `HW1` | Stainless Steel Fastener Kit (M3×6, M3×10 socket head, M2.5 interposer screws, hinge pins) | 304 Stainless Black Oxide | 1 | \$18.00 | \$4.50 |
| | | **Subtotal — Mechanical Enclosure & Power** | | | **\$968.00** | **\$262.20** |

---

## 5. System Cost Roll-Up

| Subsystem | Prototype (Qty 1) | Pilot Run (Qty 100) | Share (Qty 100) |
|---|---:|---:|---:|
| **1. Silicon Photonics PIC, Interposer & 8-λ Laser** | \$9,991.00 | \$1,791.60 | 80.4% |
| **2. Electro-Optic Control PCB & Electronics** | \$113.55 | \$58.00 | 2.6% |
| **3. Thermal & Active TEC Cooling** | \$385.90 | \$117.00 | 5.2% |
| **4. CNC Aluminum Enclosure, Optics Window & PSU** | \$968.00 | \$262.20 | 11.8% |
| **Total Hardware BOM** | **\$11,458.45** | **\$2,228.80** | **100.0%** |

> [!NOTE]
> The dominant prototype cost driver (>87% at Qty 1) is the custom Silicon Photonics MPW die shuttle and 8-channel CW DWDM comb laser module; both drop by ~4–10× at pilot wafer volume, bringing the per-unit workstation BOM into the ~\$2.2k tier while keeping the electronic control, thermal, and CNC mechanical BOM under \$440.
