# 01 — System Architecture & Vehicle Topology

## 1. Design Philosophy & Architectural Drivers

Designing avionics for SpaceX's **Starship** (Super Heavy Booster + Upper Stage Ship) differs fundamentally from expendable launch vehicles (Atlas V, Ariane 6, SLS) due to five coupled drivers:

1. **Extreme Engine & Actuator Count**: Controlling **33 Raptor engines** (13 dual-axis gimbaled via electric TVC, 20 fixed outer ring) plus **4 electric grid fins** on the Booster, and **6 Raptor engines** (3 SL gimbaled, 3 RVac fixed) plus **4 large electric aerodynamic flaps** on the Ship eliminates heavy hydraulic power units (HPUs) in favor of **400 Vdc automotive-heritage traction powertrains**.
2. **Rapid Reusability & Zero-Refurbishment Turnaround**: Commercial-aerospace (COTS+ screened) silicon combined with **Triple-Modular Redundancy (TMR) + hardware lockstep** replaces bespoke, low-throughput radiation-hardened legacy processors while maintaining $> 99.99999\%$ compute reliability ($P_{\text{loss}} < 10^{-7}$). Conduction-cooled ruggedized LRUs mount to quick-swap wedge-lock cold-plate racks.
3. **Hot-Staging Separation**: The Upper Stage ignites its 6 Raptors while still mated to the Booster's Hot-Stage Ring (HSR). Avionics must coordinate a deterministic, 3-of-3 voted separation interlock and transition Ship GNC from monitored slave to full autonomous authority within **< 5 ms** while surviving intense acoustic/thermal shock (> 165 dB OASPL).
4. **Hypersonic Reentry & Plasma Blackout Mitigation**: Unlike blunt capsules, Ship flies a controlled 4-flap belly-flop from Mach 25 to subsonic terminal velocity. Conformal leeward **Starlink phased-array terminals** exploit the wake shadow behind the windward heatshield to sustain continuous telemetry and video through peak plasma.
5. **Precision Mechazilla Tower Catch**: Both stages execute autonomous propulsive return to the launch tower chopsticks, fusing quad-redundant IMUs, RTK GNSS, plume-penetrating **77 GHz W-band FMCW landing radar**, and **1550 nm solid-state catch LiDAR** for centimeter-scale relative pose accuracy.

---

## 2. Stacked Vehicle Avionics Topology

```mermaid
flowchart TB
    subgraph SHIP["UPPER STAGE SHIP (S-STAGE · 6 Raptors · 4 Aero Flaps)"]
        direction TB
        subgraph S_FWD["Nosecone Avionics Bay (Leeward, Shock-Isolated Cold Plate + PCM)"]
            S_FCU["3× S-FCU (TMR Lockstep + PolarFire Voter)<br/>1 Gbps LVDS CCDL Mesh"]
            S_SW["2× S-SW (TTEthernet 1000BASE-T1 Core Switch A/B)"]
            S_PDU["2× S-PDU-LV (48V Smart eFuse) + 3× 12 kWh LV Packs"]
            S_IMU["Quad IMU Bench (3× FOG + 1× MEMS) + Star Trackers"]
            S_RF["2× Leeward Starlink Arrays + 2× S-Band Transceivers"]
            S_AFTS["2× Segregated AFTS Vaults (Independent 28V Bat + IMU/GNSS + EBW)"]
        end
        subgraph S_ACT["Ship Distributed I/O, Propulsion & 400V Actuation"]
            S_RIO["5× S-RIO (Nose ×2, Mid ×1, Aft ×2)"]
            S_HV["4× 400V HV Packs (92 kWh) + 2× HV Contactor Boxes"]
            S_FLAP["2× 65 kW Fwd Flap + 2× 110 kW Aft Flap Dual SiC Inverters"]
            S_RECU["6× Ship Raptor ECUs (3 Zones Dual CAN-FD 5 Mbps) + 3× e-TVC"]
            S_TERM["2× 77 GHz W-Band Radar + 2× 1550 nm Catch LiDAR"]
        end
        S_FCU <--> S_SW
        S_SW <--> S_RIO
        S_SW <--> S_IMU
        S_SW <--> S_RF
        S_SW <--> S_TERM
        S_RIO <--> S_RECU
        S_RIO <--> S_FLAP
        S_HV --> S_FLAP
        S_HV --> S_RECU
        S_PDU --> S_FCU
    end

    BSI["HOT-STAGE RING (HSR) BLIND-MATE UMBILICAL (4-Quadrant BSI)<br/>Dual 1000BASE-T1 · 3-of-3 Separation Interlock · 48V Trickle Bus"]

    subgraph BOOSTER["SUPER HEAVY BOOSTER (B-STAGE · 33 Raptors · 4 Grid Fins)"]
        direction TB
        subgraph B_FWD["Forward Avionics Bay (Below Interstage, Cold-Plate Rack)"]
            B_FCU["3× B-FCU (TMR Lockstep + PolarFire Voter)<br/>1 Gbps LVDS CCDL Mesh"]
            B_SW["2× B-SW (TTEthernet 1000BASE-T1 Core Switch A/B)"]
            B_PDU["2× B-PDU-LV (48V Smart eFuse) + 2× 6 kWh LV Packs"]
            B_IMU["Quad IMU Bench (3× FOG + 1× MEMS) + 2× RTK GNSS"]
            B_RF["2× Starlink Terminals + 2× S-Band Transceivers"]
            B_AFTS["2× Segregated AFTS Vaults (Independent 28V Bat + IMU/GNSS + EBW)"]
        end
        subgraph B_DIST["Booster Distributed I/O, Grid Fins & 33-Raptor Thrust Dome"]
            B_RIO["6× B-RIO (Fwd ×2, Mid ×2, Aft ×2)"]
            B_HV["4× 400V HV Packs (88 kWh: 2×20 Fwd + 2×24 Aft)"]
            B_GF["4× 75 kW Grid-Fin SiC Inverters"]
            B_RECU["33× Booster Raptor ECUs (6 Fault Zones Dual CAN-FD) + 13× e-TVC"]
            B_TERM["2× 77 GHz W-Band Radar + 2× 1550 nm Catch LiDAR"]
        end
        B_FCU <--> B_SW
        B_SW <--> B_RIO
        B_SW <--> B_IMU
        B_SW <--> B_RF
        B_SW <--> B_TERM
        B_RIO <--> B_GF
        B_RIO <--> B_RECU
        B_HV --> B_GF
        B_HV --> B_RECU
        B_PDU --> B_FCU
    end

    S_SW <==>|"Active until T+165s"| BSI
    BSI <==>|"Clean Sep @ 3.2 ms"| B_SW
```

---

## 3. Fault-Containment & Redundancy Zones

The architecture enforces strict **Fail-Operational / Fail-Safe (FO/FS)** isolation across both stages so no single mechanical impact, short circuit, single-event upset (SEU), or bus failure causes Loss of Vehicle (LOV):

| Domain | Redundancy Class | Physical Separation Strategy | Failure Behavior |
| :--- | :--- | :--- | :--- |
| **Flight Compute (FCU)** | **TMR (3-of-3) + Lockstep** | 3 isolated conduction-cooled chassis (`FCU-A/B/C`) with independent 48 V feeds & CCDL LVDS mesh | Survives 1 Byzantine/permanent failure with zero glitch; survives 2nd failure via lockstep fail-silent relay |
| **Backbone Network** | **Dual Active-Active A/B** | Port & Starboard hull raceways (180° circumferential separation on 9 m hull) | Seamless zero-ms failover via IEEE 802.1CB / TTEthernet frame replication & elimination |
| **48 V Avionics Power** | **Dual A/B Bus + N-1 Packs** | Booster: 2×6 kWh; Ship: 3×12 kWh; active ideal-diode OR-ing & per-channel eFuses in dual PDUs | Single pack or PDU failure leaves > 46% usable mission energy reserve on both stages |
| **400 V Actuation Power** | **Dual Segregated HV Buses** | Forward & Aft HV battery bays; cross-tie HV pyro-fuses isolate short circuits in < 2 ms | Single pack failure leaves > 28% (Ship) / > 47% (Booster) usable actuation energy |
| **Raptor Propulsion** | **6-Zone (Booster) / 3-Zone (Ship)** | Dual CAN-FD 5 Mbps buses per zone; engine ECUs carry internal dual-channel lockstep MCUs | Single bus zone fault affects at most 5–6 outer engines on Booster (ascent continues) or 1 engine on Ship |
| **Inertial Navigation** | **Quad Dissimilar (3×FOG + 1×MEMS)** | Single precision-machined optical bench in Fwd Bay + 2 aft structural rate gyros | Mid-value select rejects any single gyro drift; dissimilar MEMS eliminates common-mode optical failure |
| **AFTS (Flight Termination)** | **Dual Independent A/B** | Hermetically segregated vaults, dedicated 28 V thermal/Li-Ion batteries, zero shared flight bus | 1-of-2 voting for destruct command; completely immune to primary avionics lockup or power loss |

---

## 4. Master Equipment List (MEL) & Verified Mass Rollup

Derived directly from [`models/budgets.py`](../models/budgets.py):

### 4.1 Super Heavy Booster (B-Stage) — 90 LRU Units
| Subsystem | Key LRUs | CBE Mass (kg) | % of Stage |
| :--- | :--- | ---: | ---: |
| **Power (48V + 400V Packs & PDUs)** | 2× B-PDU-LV, 2× B-PDU-HV, 2× 6 kWh LV, 4× HV Packs (88 kWh) | 573.8 | 49.7% |
| **Harness, Rack & Thermal** | Vibration-isolated rack/cold-plate (48 kg) + dual split raceway harness (215 kg) | 263.0 | 22.8% |
| **Actuation Electronics** | 4× 75 kW Grid-Fin SiC Inverters + 13× Dual-Axis e-TVC SiC Drives | 100.4 | 8.7% |
| **Propulsion Electronics** | 33× Dual-Channel Raptor ECUs + 4× Pressurization/Vent Valve Drivers | 81.0 | 7.0% |
| **GNC & Sensors** | 3× FOG IMU, 3× MEMS/Flex Gyros, 2× RTK GNSS, 2× W-Band Radar, 2× LiDAR, Cryo Suite | 52.9 | 4.6% |
| **Compute & Networking** | 3× TMR FCU Chassis, 2× TTEthernet Core Switches, 6× RIO Concentrators | 43.0 | 3.7% |
| **RF / Comms / Video** | 2× Starlink Terminals, 2× S-Band Transceivers + Patches, 8× 4K Cameras | 21.0 | 1.8% |
| **AFTS (Segregated)** | 2× Independent AFTS Vaults (Batteries, IMU, GNSS, EBW Initiators) | 19.2 | 1.7% |
| **Booster Total (CBE)** | **90 Units** | **1,154.3 kg** | **100.0%** |
| **Booster Total (+15% Margin)** | | **1,327.4 kg** | |

### 4.2 Upper Stage Ship (S-Stage) — 63 LRU Units
| Subsystem | Key LRUs | CBE Mass (kg) | % of Stage |
| :--- | :--- | ---: | ---: |
| **Power (48V + 400V Packs & PDUs)** | 2× S-PDU-LV, 2× S-PDU-HV, 3× 12 kWh LV, 4× HV Packs (92 kWh) | 711.8 | 61.4% |
| **Harness, Rack & Thermal** | Nosecone rack/cold-plate + 5.5 kg PCM (56 kg) + leeward cryo harness (165 kg) | 221.0 | 19.1% |
| **Actuation Electronics** | 2× 65 kW Fwd Flap + 2× 110 kW Aft Flap Dual SiC Inv + 3× e-TVC Drives | 67.6 | 5.8% |
| **GNC & Sensors** | 3× FOG IMU, 2× MEMS+Star Tracker, 2× GNSS, 2× Radar, 2× LiDAR, 120× TPS TC Suite | 58.2 | 5.0% |
| **Compute & Networking** | 3× TMR FCU Chassis, 2× TTEthernet Core Switches, 5× RIO Concentrators | 40.2 | 3.5% |
| **RF / Comms / Video** | 2× Leeward Conformal Starlink Arrays, 2× S-Band, 10× Plasma-Shielded Cameras | 23.7 | 2.0% |
| **AFTS (Segregated)** | 2× Independent AFTS Vaults | 19.2 | 1.7% |
| **Propulsion Electronics** | 6× Dual-Channel Raptor ECUs + 2× Hot-Gas Ullage/Header Valve Drivers | 17.8 | 1.5% |
| **Ship Total (CBE)** | **63 Units** | **1,159.5 kg** | **100.0%** |
| **Ship Total (+15% Margin)** | | **1,333.4 kg** | |

> **Combined Stack Avionics CBE**: **2,313.8 kg** (2,660.8 kg with 15% engineering growth margin), representing < 0.05% of the ~5,000-ton full-stack wet liftoff mass while eliminating ~1,400 kg of legacy hydraulic reservoirs, pumps, and stainless hydraulic plumbing.

---

## 5. Architectural Alignment Across Repository Artifacts

- **Electrical Hardware**: The core `B-FCU`/`S-FCU` hardware voter & bus interface PCB is designed natively in KiCad at [`hardware/fcu_tmr_node/`](../hardware/fcu_tmr_node/); the `B-PDU-LV`/`S-PDU-LV` smart 48 V eFuse PDU & RIO interface PCB is designed in [`hardware/pdu_rio_node/`](../hardware/pdu_rio_node/).
- **Mechanical Layout**: The curved 9 m hull Forward Avionics Bay rack housing 3× FCU chassis, 2× Switches, 2× PDUs, optical IMU bench, Starlink modem, and segregated AFTS vault is modeled parametrically in [`cad/avionics_rack.py`](../cad/avionics_rack.py).
- **Interactive Explorer**: Every LRU, bus, voltage rail, and mission phase is browsable live in [`explorer/index.html`](../explorer/index.html).
