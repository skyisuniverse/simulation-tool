# Starship Avionics System

[Starship Avionics System - CAD Model](../../../../../../../../CAD-models/starship-avionics) (generated with [text-to-cad](ideas/techstack/text-to-cad/text-to-cad.md))

[Starship Avionics System (Forward Avionics Bay Rack) - CAD Model - Screenshots](../../../../../../../../CAD-models/starship-avionics/avionics-system-img/avionics-rack-img)

[Starship Avionics System (TMR FCU Conduction-Cooled Chassis) - CAD Model - Screenshots](../../../../../../../../CAD-models/starship-avionics/avionics-system-img/fcu-chassis-img)

[Starship Avionics System (48 V Smart PDU Enclosure) - CAD Model - Screenshots](../../../../../../../../CAD-models/starship-avionics/avionics-system-img/pdu-enclosure-img)

Complete Starship Avionics System (Super Heavy Booster + Upper Stage Ship — Reusable Cargo/Tanker Baseline: 33-Raptor Booster, 6-Raptor Ship, hot-staging, Mechazilla tower catch, leeward Starlink telemetry, and dual-independent AFTS).

## Key Verified System Metrics

| Parameter | Super Heavy Booster | Upper Stage Ship | Combined Stack |
| --- | :---: | :---: | :---: |
| **Propulsion & Aero Scope** | 33 Raptors (13 e-TVC) · 4 Grid Fins | 6 Raptors (3 e-TVC) · 4 Aero Flaps | 39 Raptor ECUs · 8 e-Actuators |
| **Avionics Mass (CBE / +15%)** | 1,154.3 kg / 1,327.4 kg | 1,159.5 kg / 1,333.4 kg | **2,313.8 kg / 2,660.8 kg** |
| **48 V LV Power & Storage** | 3.41 kW nom · 12.0 kWh (78.4% / 56.9% N-1) | 2.11 kW nom · 36.0 kWh (64.1% / 46.2% N-1) | **48.0 kWh LV** |
| **400 V HV Power & Storage** | 352.5 kW peak · 88.0 kWh (61.7% / 47.4% N-1) | 207.7 kW peak · 92.0 kWh (50.1% / 28.2% N-1) | **180.0 kWh HV** |
| **Deterministic Buses** | TTEthernet 4.23% crit (14.26% total) · CAN-FD 26.69% · LVDS CCDL 1.08% | < 4.0% crit | Dual-Ring 1000BASE-T1 |
| **TMR Compute PlossP_{\\text{loss}}Ploss​** | 3.38×10−133.38 \\times 10^{-13}3.38×10−13 (15 min) | 2.29×10−102.29 \\times 10^{-10}2.29×10−10 (6.5 hr) | 0.002° error · 0 glitches · 3.2 ms handover |
| **RF / Radar Margins** | S-Band +9.53 dB · 77 GHz Radar +20.25 dB | Starlink Peak-Plasma ACM (20 Mbps): +7.99 dB | Continuous Reentry Telemetry |
| **Peak Reentry Thermal** | < 42 °C cold plate | 44.01 °C cold plate (35.6% PCM melt) · 60.01 °C TjT_jTj​ · 37.19 °C HV bat | Limit: 65 °C / 85 °C / 60 °C |

## Deliverables Created & Verified

### 1. Systems Engineering Design Package

- [Starship Avionics System Design](../../../../../../../../CAD-models/starship-avionics/README.md) ([README.md](../../../../../../../../CAD-models/starship-avionics/README.md)) — Executive summary, verified system matrix, and verification commands
- [01 — System Architecture & Vehicle Topology](../../../../../../../../CAD-models/starship-avionics/docs/01_system_architecture.md) ([01_system_architecture.md](../../../../../../../../CAD-models/starship-avionics/docs/01_system_architecture.md)) — Stacked Booster + Ship topology, fault-containment zones, and Master Equipment List (MEL)
- [02 — Flight Compute, Redundancy, Software & FDIR Architecture](../../../../../../../../CAD-models/starship-avionics/docs/02_compute_fdir_software.md) ([02_compute_fdir_software.md](../../../../../../../../CAD-models/starship-avionics/docs/02_compute_fdir_software.md)) — TMR Flight Computers (FCU-A/B/C), PolarFire FPGA hardware voting, lockstep safety islands, ARINC-653 / PREEMPT_RT partitioning, radiation mitigation, and 3.2 ms hot-staging handover
- [03 — Power Distribution, Energy Storage & High-Power Actuation](../../../../../../../../CAD-models/starship-avionics/docs/03_power_and_actuation.md) ([03_power_and_actuation.md](../../../../../../../../CAD-models/starship-avionics/docs/03_power_and_actuation.md)) — Dual-voltage EPS (400 V HV + 48 V LV + isolated 28 V AFTS), phase energy budgets, smart eFuse PDUs, SiC inverters, and pyro/EBW barriers
- [04 — Data Buses, Networking & Interface Control Documents (ICDs)](../../../../../../../../CAD-models/starship-avionics/docs/04_data_buses_and_icds.md) ([04_data_buses_and_icds.md](../../../../../../../../CAD-models/starship-avionics/docs/04_data_buses_and_icds.md)) — TTEthernet 1000BASE-T1, 6-zone interleaved dual CAN-FD 5 Mbps Raptor buses, 1 Gbps LVDS CCDL mesh, 4-quadrant BSI umbilical pinout, and packed C binary packet ICDs
- [05 — GNC Sensors, Propulsion Control & Cryogenic Instrumentation](../../../../../../../../CAD-models/starship-avionics/docs/05_gnc_sensors_and_propulsion.md) ([05_gnc_sensors_and_propulsion.md](../../../../../../../../CAD-models/starship-avionics/docs/05_gnc_sensors_and_propulsion.md)) — Quad FOG+MEMS optical IMU bench, RTK GNSS, 77 GHz plume-penetrating radar, 1550 nm catch LiDAR, 33+6 Raptor ECU 1 kHz control loops, and cryo instrumentation
- [06 — RF Communications, Starlink Plasma-Wake Telemetry & AFTS](../../../../../../../../CAD-models/starship-avionics/docs/06_rf_comms_telemetry_afts.md) ([06_rf_comms_telemetry_afts.md](../../../../../../../../CAD-models/starship-avionics/docs/06_rf_comms_telemetry_afts.md)) — Leeward conformal Starlink plasma-wake ACM telemetry, S-band ground backup, RF link budgets, and dual-independent RCC-319 AFTS vaults
- [07 — Thermal Control, EMI/EMC, Mechanical Packaging & Harnessing](../../../../../../../../CAD-models/starship-avionics/docs/07_thermal_emi_harnessing.md) ([07_thermal_emi_harnessing.md](../../../../../../../../CAD-models/starship-avionics/docs/07_thermal_emi_harnessing.md)) — Conduction-cooled VPX chassis, glycol/5.5 kg paraffin PCM cold plate, DO-160G/MIL-STD-461G EMI & lightning protection, and split cryo-rated harnessing
- [08 — Concept of Operations (ConOps) & Avionics Flight Timeline](../../../../../../../../CAD-models/starship-avionics/docs/08_conops_and_flight_timeline.md) ([08_conops_and_flight_timeline.md](../../../../../../../../CAD-models/starship-avionics/docs/08_conops_and_flight_timeline.md)) — End-to-end ConOps sequence diagram, flight timeline, and FDIR anomaly/abort matrix

## 2. Verified Python Engineering Models & Simulations

- [verify_all.py](../../../../../../../../CAD-models/starship-avionics/models/verify_all.py) — Master verification runner (all checks passed, outputting [summary_verified.json](../../../../../../../../CAD-models/starship-avionics/models/reports/summary_verified.json))
- [budgets.py](../../../../../../../../CAD-models/starship-avionics/models/budgets.py) — MEL mass rollup, phase-by-phase LV/HV power & N-1 battery sizing, and bus utilization
- [tmr_fdir_sim.py](../../../../../../../../CAD-models/starship-avionics/models/tmr_fdir_sim.py) — 200 Hz discrete-time TMR voter simulation (SEU, Byzantine drift, duplex lockstep rollback, hot-staging handover) + Markov reliability
- [link_budget.py](../../../../../../../../CAD-models/starship-avionics/models/link_budget.py) — Starlink Ku peak-plasma ACM, S-band horizon backup, and 77 GHz W-band landing radar budgets
- [thermal_power_sim.py](../../../../../../../../CAD-models/starship-avionics/models/thermal_power_sim.py) — 1,800 s reentry transient thermal simulation (cold plate, PCM melt fraction, HV battery)

## 3. Native 4-Layer KiCad Schematics & PCB Layouts (Self-Contained Libraries)

Both boards carry project-local symbol and IPC-7351B/KLC footprint libraries (`generate_libs.py`) and passed 0 ERC errors/warnings, 0 DRC errors/warnings, 100% schematic-to-PCB pin parity (439 pads), strict octolinear routing, IPC-2221 ampacity, unbroken `In1.Cu` GND reference planes under differential pairs, and BOM export via [verify_hardware.py](../../../../../../../../CAD-models/starship-avionics/hardware/common/verify_hardware.py):

- **TMR FCU Voter & Bus Interface (160 × 100 mm, 4-layer 1 oz)**:
  - **Schematic**: [starship_fcu_voter.kicad_sch](../../../../../../../../CAD-models/starship-avionics/hardware/fcu_tmr_node/starship_fcu_voter.kicad_sch) · Open in CAD Viewer
    ![](../../../../../../../../CAD-models/starship-avionics/hardware/fcu_tmr_node/starship_fcu_voter.svg)
  - **PCB**: [starship_fcu_voter.kicad_pcb](../../../../../../../../CAD-models/starship-avionics/hardware/fcu_tmr_node/starship_fcu_voter.kicad_pcb) · Open in CAD Viewer
    ![](../../../../../../../../CAD-models/starship-avionics/hardware/fcu_tmr_node/starship_fcu_voter.kicad_pcb.png)
  - **BOM**: [starship_fcu_voter.csv](../../../../../../../../CAD-models/starship-avionics/hardware/fcu_tmr_node/fab/starship_fcu_voter-bom.csv)
- **48 V Smart PDU & Remote I/O Concentrator (140 × 100 mm, 4-layer 2 oz)**:
  - **Schematic**: [starship_pdu_rio.kicad_sch](../../../../../../../../CAD-models/starship-avionics/hardware/pdu_rio_node/starship_pdu_rio.kicad_sch) · Open in CAD Viewer
    ![](../../../../../../../../CAD-models/starship-avionics/hardware/pdu_rio_node/starship_pdu_rio.svg)
  - **PCB**: [starship_pdu_rio.kicad_pcb](../../../../../../../../CAD-models/starship-avionics/hardware/pdu_rio_node/starship_pdu_rio.kicad_pcb) · Open in CAD Viewer
    ![](../../../../../../../../CAD-models/starship-avionics/hardware/pdu_rio_node/starship_pdu_rio.kicad_pcb.png)
  - **BOM**: [starship_pdu_rio.csv](../../../../../../../../CAD-models/starship-avionics/hardware/pdu_rio_node/fab/starship_pdu_rio-bom.csv)

- *Note on routing*: Differential pairs (`CCDL_AB/AC`, `ETH_A/B`, `CRYO_PT/RTD`) and internal plane fan-outs were placed explicitly as geometry; remaining single-ended power and digital nets were routed via `cad.kicad.route`. Boards were saved by KiCad nightly `10.99` (format `20261031`); 3D STEP component models are not embedded in the project footprints.

## 4. Parametric 3D CAD Mechanical Layout (Zero Interference Verified)

Verified by [check_assembly.py](../../../../../../../../CAD-models/starship-avionics/cad/check_assembly.py) (0 overlapping solid pairs across all assemblies, 55.5 mm physical segregation between both AFTS vaults and the primary cold plate, PCB-envelope fits confirmed):

- **Forward Avionics Bay Rack (9.0 m Curved Hull Segment, 114 parts)**: [avionics_rack.py](../../../../../../../../CAD-models/starship-avionics/cad/avionics_rack.py) · Open in CAD Viewer · Exports: [STEP](../../../../../../../../CAD-models/starship-avionics/cad/exports/starship_forward_avionics_bay.step), [GLB](../../../../../../../../CAD-models/starship-avionics/cad/exports/starship_forward_avionics_bay.glb)
- **TMR FCU Conduction-Cooled Chassis (233 × 154 × 52 mm)**: [fcu_chassis.py](../../../../../../../../CAD-models/starship-avionics/cad/fcu_chassis.py) · Open in CAD Viewer · Exports: [STEP](../../../../../../../../CAD-models/starship-avionics/cad/exports/starship_fcu_chassis.step), [GLB](../../../../../../../../CAD-models/starship-avionics/cad/exports/starship_fcu_chassis.glb)
- **48 V Smart PDU Enclosure (234 × 158 × 62 mm)**: [pdu_enclosure.py](../../../../../../../../CAD-models/starship-avionics/cad/pdu_enclosure.py) · Open in CAD Viewer · Exports: [STEP](../../../../../../../../CAD-models/starship-avionics/cad/exports/starship_pdu_enclosure.step), [GLB](../../../../../../../../CAD-models/starship-avionics/cad/exports/starship_pdu_enclosure.glb)

## 5. Interactive Visual Architecture Explorer

- [explorer/index.html](../../../../../../../../CAD-models/starship-avionics/explorer/index.html) — Self-contained interactive explorer (verified clean JS syntax) with clickable Booster + Ship LRUs, subsystem/bus layer toggles, 7-phase flight telemetry simulator (including animated hot-staging BSI separation), a live 200 Hz PolarFire TMR fault-injection oscilloscope, and verified mass/power/RF/thermal budget dashboards.

Starship avionics system architecture explorer: **Stacked Vehicle Topology & Flight Phases**

![](../../../../../../../../CAD-models/starship-avionics/explorer/starship-avionics-system-architecture-explorer-Stacked-Vehicle-Topology-&-Flight-Phases.png)

Starship avionics system architecture explorer: **Live TMR PolarFire Voter Fault Injection Sandbox**

![](../../../../../../../../CAD-models/starship-avionics/explorer/starship-avionics-system-architecture-explorer-Live-TMR-PolarFire-Voter-Fault-Injection-Sandbox.png)

Starship avionics system architecture explorer: **Verified Mass Power Bus RF & Thermal Budgets**

![](../../../../../../../../CAD-models/starship-avionics/explorer/starship-avionics-system-architecture-explorer-Verified-Mass-Power-Bus-RF-&-Thermal-Budgets.png)

---

## Forward Avionics Bay Rack (9.0 m Curved Hull Segment, 114 parts)

avionics-rack-exploded-view
![](../../../../../../../../CAD-models/starship-avionics/avionics-system-img/avionics-rack-img/avionics-rack-exploded-view.jpg)

avionics-rack-iso-left-view
![](../../../../../../../../CAD-models/starship-avionics/avionics-system-img/avionics-rack-img/avionics-rack-iso-left-view.jpg)

avionics-rack-iso-right-view
![](../../../../../../../../CAD-models/starship-avionics/avionics-system-img/avionics-rack-img/avionics-rack-iso-right-view.jpg)

avionics-rack-left-view
![](../../../../../../../../CAD-models/starship-avionics/avionics-system-img/avionics-rack-img/avionics-rack-left-view.jpg)

avionics-rack-right-view
![](../../../../../../../../CAD-models/starship-avionics/avionics-system-img/avionics-rack-img/avionics-rack-right-view.jpg)

avionics-rack-right-view-2
![](../../../../../../../../CAD-models/starship-avionics/avionics-system-img/avionics-rack-img/avionics-rack-right-view-2.jpg)

## TMR FCU Conduction-Cooled Chassis (233 × 154 × 52 mm)

fcu-chassis-iso
![](../../../../../../../../CAD-models/starship-avionics/avionics-system-img/fcu-chassis-img/fcu-chassis-iso.jpg)

fcu-chassis-iso-exploded-view
![](../../../../../../../../CAD-models/starship-avionics/avionics-system-img/fcu-chassis-img/fcu-chassis-iso-exploded-view.jpg)

fcu-chassis-iso-top
![](../../../../../../../../CAD-models/starship-avionics/avionics-system-img/fcu-chassis-img/fcu-chassis-iso-top.jpg)

fcu-chassis-preview
![](../../../../../../../../CAD-models/starship-avionics/avionics-system-img/fcu-chassis-img/fcu-chassis-preview.jpg)

fcu-chassis-preview-back
![](../../../../../../../../CAD-models/starship-avionics/avionics-system-img/fcu-chassis-img/fcu-chassis-preview-back.jpg)

fcu-chassis-preview-top
![](../../../../../../../../CAD-models/starship-avionics/avionics-system-img/fcu-chassis-img/fcu-chassis-preview-top.jpg)

## 48 V Smart PDU Enclosure (234 × 158 × 62 mm)

pdu_enclosure-exploded-view
![](../../../../../../../../CAD-models/starship-avionics/avionics-system-img/pdu-enclosure-img/pdu_enclosure-exploded-view.jpg)

pdu_enclosure-iso
![](../../../../../../../../CAD-models/starship-avionics/avionics-system-img/pdu-enclosure-img/pdu_enclosure-iso.jpg)

pdu_enclosure-iso-top
![](../../../../../../../../CAD-models/starship-avionics/avionics-system-img/pdu-enclosure-img/pdu_enclosure-iso-top.jpg)

pdu_enclosure-preview-back
![](../../../../../../../../CAD-models/starship-avionics/avionics-system-img/pdu-enclosure-img/pdu_enclosure-preview-back.jpg)

pdu_enclosure-preview-front
![](../../../../../../../../CAD-models/starship-avionics/avionics-system-img/pdu-enclosure-img/pdu_enclosure-preview-front.jpg)

pdu_enclosure-preview-top
![](../../../../../../../../CAD-models/starship-avionics/avionics-system-img/pdu-enclosure-img/pdu_enclosure-preview-top.jpg)
