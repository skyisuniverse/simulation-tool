# Starship Avionics System Design
### Super Heavy Booster (33-Raptor) & Upper Stage Ship (6-Raptor) — Reusable Cargo / Tanker Baseline

This repository contains an end-to-end aerospace systems engineering design package for the **Starship Super Heavy Booster** and **Upper Stage Ship** avionics architecture, engineered for rapid reusability, hot-staging separation, hypersonic reentry through plasma blackout, and Mechazilla tower catch.

---

## Key Verified System Metrics

All metrics below are generated and verified by [`models/verify_all.py`](models/verify_all.py) (see [`models/reports/summary_verified.json`](models/reports/summary_verified.json)):

| Parameter | Super Heavy Booster (B-Stage) | Upper Stage Ship (S-Stage) | Combined Stack |
| :--- | :---: | :---: | :---: |
| **Propulsion Control Scope** | 33 Raptor (13 e-TVC, 20 fixed) | 6 Raptor (3 SL e-TVC, 3 RVac) | 39 Raptor ECUs |
| **Aero Control Surfaces** | 4 × 75 kW Electric Grid Fins | 2 × 65 kW Fwd + 2 × 110 kW Aft Flaps | 8 High-Power e-Actuators |
| **Flight Compute Redundancy** | TMR (3 × Lockstep FCU + PolarFire Voter) | TMR (3 × Lockstep FCU + PolarFire Voter) | 6 Ruggedized FCU Chassis |
| **Avionics Mass (CBE / +15% Margin)** | 1,154.3 kg / 1,327.4 kg | 1,159.5 kg / 1,333.4 kg | 2,313.8 kg / 2,660.8 kg |
| **48 V Avionics Bus (Nom / Installed)** | 3.41 kW nom / 12.0 kWh (2 packs) | 2.11 kW nom / 36.0 kWh (3 packs) | 48.0 kWh LV Storage |
| **400 V Actuation Bus (Peak / Installed)** | 352.5 kW peak / 88.0 kWh (4 packs) | 207.7 kW peak / 92.0 kWh (4 packs) | 180.0 kWh HV Storage |
| **Energy Margin (Nominal / N-1 Pack Loss)** | LV 78.4% / HV 61.7% (N-1 > 47%) | LV 64.1% / HV 50.1% (N-1 > 28%) | 228.0 kWh Total |
| **Deterministic Backbone Utilization** | 4.23% Critical / 14.26% Total (1000BASE-T1) | < 4.0% Critical / < 13.0% Total | 1 Gbps Dual-Ring TTEthernet |
| **P(Loss of Compute) per Mission** | $3.38 \times 10^{-13}$ (15 min flight) | $2.29 \times 10^{-10}$ (6.5 hr orbital) | Exceeds $< 10^{-7}$ req |
| **Peak Reentry Starlink Link Margin** | N/A (Suborbital) | +7.99 dB @ 20 Mbps ACM (11.5 dB wake loss) | Continuous Plasma Telemetry |
| **Peak Cold-Plate / FCU Junction Temp** | < 42 °C / < 58 °C | 44.01 °C / 60.01 °C (35.6% PCM melt) | Limit: 65 °C / 85 °C |

---

## Repository Structure

### 1. Systems Engineering Design Package (`docs/`)
- [`docs/01_system_architecture.md`](docs/01_system_architecture.md) — End-to-end Booster + Ship architecture, LRU catalog, fault-containment zones, and hot-staging umbilical topology.
- [`docs/02_compute_fdir_software.md`](docs/02_compute_fdir_software.md) — Triple-Modular Redundant (TMR) flight computers, PolarFire FPGA hardware voting, lockstep safety islands, RTOS/ARINC-653 partitioning, radiation mitigation, FDIR state machines, and 3.2 ms hot-staging authority handover.
- [`docs/03_power_and_actuation.md`](docs/03_power_and_actuation.md) — Dual-voltage EPS (400 V HV actuation + 48 V LV avionics + isolated 28 V AFTS), Li-Ion battery packs, smart eFuse PDUs, SiC inverters for e-TVC/grid fins/flaps, and pyro/EBW initiation.
- [`docs/04_data_buses_and_icds.md`](docs/04_data_buses_and_icds.md) — TTEthernet (1000BASE-T1), 6-zone dual CAN-FD 5 Mbps Raptor buses, 1 Gbps LVDS CCDL inter-voter mesh, hot-staging BSI umbilical pinout, and binary packet ICDs.
- [`docs/05_gnc_sensors_and_propulsion.md`](docs/05_gnc_sensors_and_propulsion.md) — Quad-redundant FOG+MEMS IMU optical bench, RTK GNSS, 77 GHz W-band plume-penetrating landing radar, 1550 nm tower-catch LiDAR, 33+6 Raptor ECU inner control loop, and cryogenic tank gauging.
- [`docs/06_rf_comms_telemetry_afts.md`](docs/06_rf_comms_telemetry_afts.md) — Leeward conformal Starlink phased arrays for reentry plasma-wake telemetry, S-band backup ground stations, link budgets, and dual-independent Autonomous Flight Termination System (AFTS).
- [`docs/07_thermal_emi_harnessing.md`](docs/07_thermal_emi_harnessing.md) — Conduction-cooled VPX chassis, glycol-water cold plate + paraffin PCM reentry thermal buffer, DO-160G / MIL-STD-461G EMI/EMC & lightning protection, and split-raceway cryo-rated harnessing.
- [`docs/08_conops_and_flight_timeline.md`](docs/08_conops_and_flight_timeline.md) — Full mission ConOps from T-0 countdown through hot-staging, Booster catch, Ship orbital ops, Mach 25 reentry, belly-flop flip, and tower catch.

### 2. Executable Python Engineering Models (`models/`)
- [`models/budgets.py`](models/budgets.py) — Full Master Equipment List (MEL), mass rollup, phase-by-phase power/energy & N-1 battery failure sizing, and deterministic bus bandwidth analysis.
- [`models/tmr_fdir_sim.py`](models/tmr_fdir_sim.py) — 200 Hz discrete-time TMR voter simulation with SEU, Byzantine drift, duplex lockstep rollback, and hot-staging handover fault injection + Markov reliability model.
- [`models/link_budget.py`](models/link_budget.py) — Closed-form RF link budgets for Starlink Ku plasma-wake ACM, S-band horizon backup, and 77 GHz W-band FMCW landing radar.
- [`models/thermal_power_sim.py`](models/thermal_power_sim.py) — Transient 1800 s reentry thermal simulation of the cold plate, paraffin PCM capacitor, and Aft 400 V HV battery pack.
- [`models/verify_all.py`](models/verify_all.py) — Master verification runner generating [`models/reports/summary_verified.json`](models/reports/summary_verified.json).

### 3. Reference Hardware Schematics & PCBs (`hardware/`)
Native, self-contained KiCad projects (ERC & DRC verified with project-local symbol and footprint libraries):
- [`hardware/fcu_tmr_node/`](hardware/fcu_tmr_node/) — **Starship TMR FCU Voter & Bus Interface Card** (`starship_fcu_voter.kicad_sch` / `.kicad_pcb`): 4-layer conduction-cooled 3U VPX-class board featuring the PolarFire Voter FPGA, 3-lane LVDS CCDL transceivers, dual 1000BASE-T1 PHYs, dual isolated CAN-FD transceivers, hardware watchdog relay, and dual-redundant 48 V -> 5 V / 3.3 V / 1.2 V POL regulation.
- [`hardware/pdu_rio_node/`](hardware/pdu_rio_node/) — **Starship 48 V Smart PDU & Remote I/O Node** (`starship_pdu_rio.kicad_sch` / `.kicad_pcb`): 4-layer high-current board featuring dual A/B 48 V ideal-diode OR-ing, 4-channel smart eFuse switching with INA240 current sensing, Cortex-R52 RIO MCU, dual isolated CAN-FD, and RTD/pressure-transducer ADC conditioning.

### 4. Parametric 3D CAD Mechanical Layout (`cad/`)
Modular `build123d` CAD assemblies built with `cad run`, interference-checked, and exported to STEP/GLB:
- [`cad/fcu_chassis.py`](cad/fcu_chassis.py) — Conduction-cooled CNC 6061-T6 TMR Flight Computer Chassis with cooling fins, wedge-lock rails, EMI lid, and MIL-DTL-38999 circular connectors.
- [`cad/pdu_enclosure.py`](cad/pdu_enclosure.py) — Smart PDU & HV Junction Enclosure with copper busbar feedthroughs and base cold-plate flange.
- [`cad/avionics_rack.py`](cad/avionics_rack.py) — Forward Avionics Bay curved 9 m hull segment rack assembly with shock-isolated mounts, glycol/PCM cold plate, 3 × FCU chassis, 2 × Core Switches, 2 × PDUs, FOG/MEMS IMU optical bench, Starlink modem, segregated AFTS vault, and dual harness raceways.

### 5. Interactive Visual Architecture Explorer (`explorer/`)
- [`explorer/index.html`](explorer/index.html) — Self-contained interactive visual explorer showing the stacked Booster + Ship avionics topology, filterable power/data/RF/AFTS layers, clickable LRU inspector with verified specs and ICDs, mission-phase simulator, and live TMR fault-injection sandbox.

---

## Quick Verification Commands

```bash
# 1. Run all Python engineering models & assertions
python3 models/verify_all.py

# 2. Verify KiCad ERC and DRC on both avionics PCBs
cad kicad_sch erc hardware/fcu_tmr_node/starship_fcu_voter.kicad_sch
cad kicad_pcb drc hardware/fcu_tmr_node/starship_fcu_voter.kicad_pcb
cad kicad_sch erc hardware/pdu_rio_node/starship_pdu_rio.kicad_sch
cad kicad_pcb drc hardware/pdu_rio_node/starship_pdu_rio.kicad_pcb

# 3. Rebuild 3D CAD avionics bay & run automated clearance/interference checks
cad run cad/avionics_rack.py
cad run cad/check_assembly.py
```
