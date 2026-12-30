# 03 — Power Distribution, Energy Storage & High-Power Actuation

## 1. Dual-Voltage Electrical Power System (EPS) Architecture

Replacing legacy aerospace hydraulic actuation with **all-electric Thrust Vector Control (e-TVC)**, **electric grid fins**, and **electric aerodynamic flaps** creates two radically different electrical load profiles:
- **Steady, ultra-clean avionics logic, compute, sensors, and Raptor ECUs**: ~2–4 kW continuous, requiring uninterrupted dual-redundant low-voltage power.
- **High-power impulsive mechanical actuation**: 200–353 kW peak transient surges during Max-Q gimbal slews, transonic belly-flop flap holding, and flip-and-catch maneuvers.

Using a single 28 V aerospace bus for 350 kW would demand **> 12,500 A** (impossibly heavy copper cables). Therefore, Starship uses a **segregated Dual-Voltage Architecture**:
1. **400 Vdc High-Voltage Actuation Bus** (320–420 V operating window, floating isolated IT topology with continuous Insulation Monitoring Devices [IMD]): Cuts conductor current by 14× (~880 A peak total, < 250 A per feed) and directly leverages automotive-scale SiC inverters and high-discharge 2170/4680 Li-Ion cell packs.
2. **48 Vdc Primary Avionics Bus** (42–56 V operating window, Dual A/B redundant): Reduces distribution mass by 3× compared to 28 V while staying safely below SELV touch-hazard limits (60 Vdc) for rapid pad turnaround maintenance.
3. **28 Vdc Segregated AFTS Bus**: Completely isolated internal thermal/Li-Ion batteries dedicated solely to the dual Autonomous Flight Termination vaults.

```mermaid
flowchart TB
    subgraph LV["48 Vdc PRIMARY AVIONICS EPS (Dual A/B Redundant)"]
        direction LR
        BAT_A["48V LV Pack A<br/>Booster: 6 kWh | Ship: 12 kWh"]
        BAT_B["48V LV Pack B (+C on Ship)<br/>Booster: 6 kWh | Ship: 24 kWh"]
        PDU_A["Smart PDU-A<br/>Ideal-Diode OR-ing + Smart eFuses"]
        PDU_B["Smart PDU-B<br/>Ideal-Diode OR-ing + Smart eFuses"]
        LOADS_LV["Critical Dual-Fed Loads:<br/>3× FCU · 2× Switches · 4× IMUs · RIOs<br/>33/6 Raptor ECUs · Starlink · Radars"]
        BAT_A --> PDU_A
        BAT_B --> PDU_B
        PDU_A <-->|"Active Cross-Tie eFuse"| PDU_B
        PDU_A --> LOADS_LV
        PDU_B --> LOADS_LV
    end

    subgraph HV["400 Vdc HIGH-VOLTAGE ACTUATION EPS (Segregated Fwd & Aft Buses)"]
        direction LR
        HV_FWD["2× Fwd 400V HV Packs<br/>Booster: 40 kWh | Ship: 36 kWh"]
        HV_AFT["2× Aft 400V HV Packs<br/>Booster: 48 kWh | Ship: 56 kWh"]
        JB_FWD["Fwd HV Contactor & Precharge Box<br/>Pyro-Fuse + IMD"]
        JB_AFT["Aft HV Contactor & Precharge Box<br/>Pyro-Fuse + IMD"]
        ACT_FWD["Fwd SiC Inverters:<br/>Booster: 4× 75 kW Grid Fins<br/>Ship: 2× 65 kW Fwd Flaps"]
        ACT_AFT["Aft SiC Inverters:<br/>Booster: 13× 28 kW e-TVC<br/>Ship: 2× 110 kW Aft Flaps + 3× e-TVC"]
        HV_FWD --> JB_FWD --> ACT_FWD
        HV_AFT --> JB_AFT --> ACT_AFT
        JB_FWD -.->|"Isolated Emergency Cross-Tie (Pyro-Protected)"| JB_AFT
    end

    subgraph AFTS_PWR["ISOLATED 28 Vdc AFTS POWER"]
        AFTS_A["AFTS-A Internal Pack -> Vault A + EBW-A"]
        AFTS_B["AFTS-B Internal Pack -> Vault B + EBW-B"]
    end
```

---

## 2. Verified Phase-by-Phase Power & Battery Sizing

Derived from [`models/budgets.py`](../models/budgets.py) (assuming 85% usable Depth of Discharge [DoD] for Li-Ion cell longevity and voltage sag margin):

### 2.1 Super Heavy Booster Energy Budget
| Mission Phase | Duration (s) | 48 V Load (kW) | 400 V Load (kW) | 48 V Energy (kWh) | 400 V Energy (kWh) |
| :--- | ---: | ---: | ---: | ---: | ---: |
| Pre-Launch Hold (Internal Power) | 1,800 | 1.88 | 10.7 | 0.938 | 5.342 |
| Liftoff & Max-Q Ascent | 160 | 3.58 | 170.2 | 0.159 | 7.564 |
| MECO & Hot-Stage Separation | 12 | 3.92 | 215.6 | 0.013 | 0.719 |
| Flip & Boostback Burn | 62 | 3.75 | 282.0 | 0.065 | 4.857 |
| Ballistic Coast & Grid-Fin Entry | 140 | 3.24 | 142.7 | 0.126 | 5.549 |
| Landing Burn & Mechazilla Catch | 45 | 4.09 | **352.5** | 0.051 | 4.406 |
| Post-Catch Safeing & Detank | 1,800 | 1.71 | 0.4 | 0.853 | 0.197 |
| **Booster Mission Total** | **4,019 s** | **4.09 kW peak** | **352.5 kW peak** | **2.20 kWh** | **28.63 kWh** |
| **Installed / Usable (85% DoD)** | | | | **12.0 / 10.2 kWh** | **88.0 / 74.8 kWh** |
| **Nominal Margin / N-1 Pack Failure Margin** | | | | **+78.4% / +56.9%** | **+61.7% / +47.4%** |

### 2.2 Upper Stage Ship Energy Budget (4-Orbit Baseline Mission)
| Mission Phase | Duration (s) | 48 V Load (kW) | 400 V Load (kW) | 48 V Energy (kWh) | 400 V Energy (kWh) |
| :--- | ---: | ---: | ---: | ---: | ---: |
| Pre-Launch & Booster Ascent (Slave) | 1,965 | 1.05 | 4.5 | 0.576 | 2.473 |
| Hot-Staging & Orbital Insertion Burn | 365 | 2.32 | 36.6 | 0.235 | 3.708 |
| On-Orbit Cargo / Tanker Ops (4 Orbits) | 21,600 | 1.43 | 0.2 | 8.604 | 1.440 |
| Deorbit Burn & Entry Interface Prep | 900 | 2.00 | 49.2 | 0.501 | 12.309 |
| Hypersonic Reentry (Plasma Regime) | 720 | 2.43 | 49.2 | 0.485 | 9.848 |
| Subsonic Belly-Flop, Flip & Catch | 160 | 2.64 | **207.7** | 0.117 | 9.230 |
| Post-Catch Safeing Reserve | 1,800 | 0.95 | 0.1 | 0.474 | 0.032 |
| **Ship Mission Total** | **27,510 s** | **2.64 kW peak** | **207.7 kW peak** | **10.98 kWh** | **39.04 kWh** |
| **Installed / Usable (85% DoD)** | | | | **36.0 / 30.6 kWh** | **92.0 / 78.2 kWh** |
| **Nominal Margin / N-1 Pack Failure Margin** | | | | **+64.1% / +46.2%** | **+50.1% / +28.2%** |

*(Note: For multi-day orbital tanker/depot missions exceeding 12 hours on orbit, Ship interfaces a modular 8 kW deployable solar array wing to the 48 V MPPT bus via `S-RIO-MID`.)*

---

## 3. Smart Power Distribution Unit (PDU) & Solid-State Protection

Detailed schematic & 4-layer PCB implementation in [`hardware/pdu_rio_node/`](../hardware/pdu_rio_node/).

- **Dual-Bus Ideal Diode OR-ing**: Back-to-back 100 V N-channel SiC/MOSFET controllers (LM74800-Q1 class) eliminate Schottky diode power dissipation (< 8 W loss at 80 A) while preventing reverse current back-feeding into a faulted battery pack.
- **Programmable Solid-State eFuses (SSPCs)**: Every downstream channel (FCUs, Switches, Raptor ECU zones, Starlink, Valve Drivers) is protected by a smart MOSFET eFuse with:
  - Precision high-side shunt monitoring (`INA240` + 16-bit SAR ADC at 10 kHz).
  - Programmable $I^2 t$ thermal trip curve + **< 10 µs hard short-circuit / SEL latchup trip**.
  - Autonomous single-shot auto-retry for transient SEL trips vs. permanent latch-off for dead shorts.
- **Point-of-Load (POL) Voltage Tree**:
  - `48 V` Primary Distribution -> `28 V` isolated regulated rails for cryo solenoid valves & Raptor torch igniters.
  - `48 V` -> `12 V` synchronous buck rails for Starlink phased arrays, W-band radars, LiDARs, and cold-plate pumps.
  - `48 V` -> `5.0 V` -> `3.3 V` / `1.8 V` / `1.2 V` / `1.0 V` local POL converters inside each FCU and RIO.

---

## 4. High-Power 400 V SiC Actuation Drives

| Actuator System | Vehicle | Qty | Peak Power / Unit | Motor & Inverter Topology | Feedback & Fail-Safe |
| :--- | :--- | :---: | :---: | :--- | :--- |
| **Grid-Fin Drives** | Booster | 4 | **75 kW** | Dual-stator PMSM + 650 V / 300 A SiC 3-phase inverter + planetary gearbox | Dual redundant inductive resolvers; regenerative braking into HV pack (limited by brake resistor bank) |
| **Raptor e-TVC** | Booster / Ship | 13 / 3 | **28 kW** (2×14 kW axes) | Dual-axis electromechanical linear ballscrew actuators driven by dual SiC FOC inverters | 1 kHz position/force loop; mechanical brake locks gimbal neutral on loss of HV power |
| **Forward Aero Flaps** | Ship | 2 | **65 kW** | Dual-motor redundant torque-summed PMSM + Dual SiC inverters (can hold trim on 1 motor) | Dual absolute magnetic encoders + hinge strain gauges; continuous thermal derating telemetry |
| **Aft Aero Flaps** | Ship | 2 | **110 kW** | Dual-motor redundant torque-summed PMSM + Dual SiC inverters (peak flip torque) | 400 V active bus precharge + pyro-disconnect; peak 85°/s slew rate during landing flip |

### 4.1 High-Voltage Safety & Precharge Sequencing
- All 400 V HV batteries remain physically isolated via dual-pole **hermetically sealed vacuum HV contactors** until `T-10 min` automated precharge.
- **Precharge Circuit**: 40 Ω / 500 W pulse-rated resistor charges inverter DC-link capacitance (~12 mF per bay) to > 95% bus voltage in 1.2 s before closing main contactors, preventing contact welding.
- **Pyro-Fuse Fault Interruption**: Each HV pack carries a 1,500 A pyrotechnic disconnect triggered autonomously in **< 1.5 ms** upon catastrophic short circuit or battery thermal runaway, plus an Insulation Monitoring Device (IMD) reporting chassis isolation resistance (fault threshold < 500 Ω/V = 200 kΩ).

---

## 5. Pyro, Stage Clamp & Safe/Arm Architecture

- **Zero Single-Point Firing**: All pyrotechnic and non-explosive actuator (NEA) circuits (stage-separation clamps, HV pyro-fuses, payload fairing/door latches) require **three independent series barriers**:
  1. Software/ground **Master Arm** command (voted 3-of-3 across TMR FCUs).
  2. Hardware **High-Side Arm Switch** controlled by discrete safety-island enable.
  3. **Low-Side Fire MOSFET** energized only for a deterministic 25 ms capacitive-discharge pulse.
- **AFTS Detonators**: Exploding Bridgewire (EBW) / Low-Voltage Detonators (LVD) are powered exclusively from the independent 28 V AFTS vaults via high-voltage capacitive discharge units (CDUs) isolated from the 48 V / 400 V vehicle grounds.
