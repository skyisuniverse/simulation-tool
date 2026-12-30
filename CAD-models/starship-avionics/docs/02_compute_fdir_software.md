# 02 — Flight Compute, Redundancy, Software & FDIR Architecture

## 1. Triple-Modular Redundant (TMR) Flight Computer Architecture

Each stage (Booster and Ship) carries **three identical, physically isolated Flight Computer Units (`FCU-A`, `FCU-B`, `FCU-C`)** mounted in separate conduction-cooled chassis slots on the Forward Avionics Bay cold plate. Rather than relying on slow, low-performance heritage rad-hard single-core processors (e.g., RAD750), Starship employs a **COTS+ Silicon-in-TMR + Radiation-Tolerant Hardware Voter** architecture pioneered on Falcon 9 / Dragon and scaled for 39-engine real-time convex optimization guidance.

### 1.1 Internal FCU Module Architecture (Per Chassis)

Each 6.8 kg conduction-cooled chassis houses three 3U VPX-class boards over a rigid passive backplane:

1. **Main Compute Blade (Dual-Lockstep Safety Island + High-Performance GNC SoC)**:
   - **Primary GNC Processor**: Multi-core aerospace-screened x86-64 / ARMv9 SoC (8 cores @ 2.4 GHz, ECC LPDDR5-6400 16 GB, dual redundant MRAM 64 MB immutable boot flash + 128 GB pSLC radiation-scrubbed NVMe black-box recorder). Runs real-time convex optimization (CVXGEN/ECOS-class) for pinpoint tower-catch trajectory re-planning at 20 Hz and full 6-DOF GNC/flex-filter loops at 200 Hz.
   - **Hard Real-Time Lockstep Safety Island**: Dual-core ARM Cortex-R52+ running in **cycle-by-cycle hardware lockstep** (with 2-cycle temporal stagger to reject common-mode clock/supply glitches) managing the 1 kHz inner TVC actuation loop, discrete pyro/staging interlocks, and watchdog heartbeat.
   - **Internal Self-Check Coverage**: Hardware lockstep comparator + ECC SECDED memory scrubbing achieves $C_{\text{ls}} = 99.2\%$ immediate fault detection. If an internal lockstep mismatch occurs, the lane immediately opens its solid-state fail-silent output relay within **< 50 µs** and executes a warm checkpoint rollback in **10 ms**.
2. **Deterministic Hardware Voter & Bus Interface Card** *(Detailed KiCad Schematic & PCB in [`hardware/fcu_tmr_node/`](../hardware/fcu_tmr_node/))* :
   - **Voter Silicon**: **Microchip PolarFire MPF300T (or RT PolarFire RTPF500T)** flash-based FPGA. Unlike SRAM FPGAs, flash configuration cells are **immune to Single-Event Upsets (SEU)** in LEO/Van Allen environments—zero configuration scrubbing overhead and deterministic instant-on boot.
   - **Inter-Lane Cross-Channel Data Link (CCDL)**: Dedicated point-to-point **1 Gbps full-duplex LVDS mesh** (`A<->B`, `B<->C`, `C<->A`) isolated via capacitive/magnetic barriers. Exchanges voted command vectors and frame-sync heartbeats in **< 8 µs**.
   - **Network & Propulsion Interfaces**: Dual-redundant **1000BASE-T1 TTEthernet PHYs** (Switch A & Switch B), dual galvanically isolated **5 Mbps CAN-FD** channels, and hardware discrete staging/engine-cutoff interlocks.
   - **Independent Hardware Watchdog**: Dissimilar window-watchdog IC (TPS3850-class) requiring cryptographic rolling challenge-response tokens from the Safety Island every 5 ms; expiry trips the lane's fail-silent output disconnect.
3. **Dual-Input Isolated Power Supply Card**:
   - Dual 48 Vdc inputs (Bus A & Bus B) through active ideal-diode OR-ing and surge/EMI filtering, producing isolated 12 V, 5 V, 3.3 V, 1.8 V, and 1.0 V POL rails with telemetry over PMBus.

---

## 2. TMR Hardware Voting & Fault Isolation Logic

```mermaid
flowchart LR
    subgraph LANES["3× Independent FCU Lanes"]
        A["FCU-A<br/>Lockstep CPU + ECC"]
        B["FCU-B<br/>Lockstep CPU + ECC"]
        C["FCU-C<br/>Lockstep CPU + ECC"]
    end

    CCDL["1 Gbps Isolated LVDS<br/>Cross-Channel Data Link (CCDL)<br/>8 µs Frame Exchange"]

    subgraph VOTER["PolarFire FPGA Hardware Voter (Replicated in Every Lane + RIO Gatekeepers)"]
        MVS["Analog/Vector Commands:<br/>Mid-Value Select (MVS)<br/>median(A, B, C)"]
        BIT["Discrete/Pyro/Staging:<br/>Bit-Exact 2-of-3 Majority<br/>(A&B) | (B&C) | (A&C)"]
        STRIKE["Divergence Monitor<br/>|Lane - Voted| > 0.15°<br/>3 Strikes (15 ms) -> Isolate"]
    end

    OUT["Actuators, Raptor ECUs & RIOs<br/>(Accept Validated CRC + Voter Signature)"]

    A <--> CCDL
    B <--> CCDL
    C <--> CCDL
    CCDL --> MVS
    CCDL --> BIT
    MVS --> STRIKE
    BIT --> STRIKE
    MVS --> OUT
    BIT --> OUT
    STRIKE -.->|"Fail-Silent Relay Trip + Auto-Reboot"| LANES
```

### 2.1 Voting Algorithms by Signal Type
- **Continuous Control Commands (e-TVC gimbal angles, flap/grid-fin deflections, throttle targets)**: **Mid-Value Select (MVS)** (`median(cmd_A, cmd_B, cmd_C)`). Because each FCU samples slightly different noise/quantization from redundant IMUs (bounded to < 0.003°), bit-exact voting would trigger false disagreements on floating-point outputs; MVS guarantees that any single wild spike (SEU) or unbounded Byzantine ramp is mathematically rejected with **zero output glitch**.
- **Critical Discretes (Hot-Stage Ignition, Separation Interlock, Raptor Cutoffs, Landing Gear/Catch Lock)**: **Bit-Exact 2-of-3 Majority** (escalated to **3-of-3 unanimous** for irreversible pre-committed Hot-Stage Separation at T+165 s, unless one lane was previously declared isolated and acknowledged by ground/autonomy).
- **Degraded Mode (Duplex + Lockstep Fail-Silent)**: If one lane is isolated due to a persistent fault (3 consecutive 5 ms frames > 0.15° divergence = 15 ms isolation), the voter seamlessly transitions to **DUPLEX-2** mode, averaging the two agreeing lanes. If a *second* fault occurs in either surviving lane, its internal **hardware lockstep comparator** immediately flags `LOCKSTEP_FAULT` and opens its output relay, allowing the single healthy surviving lane (`SIMPLEX-FAIL-SAFE`) to carry the vehicle safely to landing/orbit!

---

## 3. Verified FDIR Simulation & Reliability Results

From [`models/tmr_fdir_sim.py`](../models/tmr_fdir_sim.py) (200 Hz closed-loop simulation over 4,000 frames / 20.0 s):

| Fault Injection Scenario | Injected Time | Fault Signature | Voter Response & Latency | Output Tracking Error |
| :--- | :---: | :--- | :--- | :---: |
| **1. Transient SEU Spike** | `t = 4.000 s` | FCU-B +14.8° single-frame corruption | Rejected instantaneously by MVS; 1 strike auto-cleared next frame | **0.0020°** (0 glitches) |
| **2. Persistent Byzantine Runaway** | `t = 8.000 s` | FCU-C continuous ramp drift | Rejected by MVS; isolated after 3 strikes (**15 ms**); FCU-C watchdog reboots, scrubs RAM, and re-syncs at `t = 12.0 s` | **0.0020°** (0 glitches) |
| **3. Duplex + Lockstep Double Fault** | `t = 10.500 s` | FCU-A internal lockstep fault (-9.5°) *while FCU-C is already isolated* | FCU-A fail-silent relay drops out in < 50 µs; FCU-B holds simplex; FCU-A rolls back in **10 ms** | **0.0020°** (0 glitches) |
| **4. Hot-Staging Authority Handover** | `t = 15.000 s` (`T+165s`) | 3-of-3 voted separation + BSI umbilical disconnect | Deterministic transfer from Booster master to Ship autonomous GNC in **3.2 ms** | **0.0020°** (0 glitches) |

### 3.1 Analytical Mission Reliability (Markov / Combinatorial)
Assuming conservatively screened aerospace COTS+ lane $\text{MTBF} = 66,667\text{ hr}$ ($\lambda = 1.5 \times 10^{-5}\text{ hr}^{-1}$) and lockstep coverage $C_{\text{ls}} = 0.992$:

$$P_{\text{fail, TMR+LS}}(T) = 3 p^2 (1 - p)(1 - C_{\text{ls}}) + p^3, \quad p = 1 - e^{-\lambda T}$$

| Mission Profile | Duration ($T$) | Single Lane $P_{\text{fail}}$ | Pure TMR $P_{\text{fail}}$ | **TMR + Lockstep $P_{\text{fail}}$** | Requirement ($< 10^{-7}$) |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **Super Heavy Booster Flight** | 0.25 hr (15 min) | $3.75 \times 10^{-6}$ | $4.22 \times 10^{-11}$ | **$3.38 \times 10^{-13}$** | **PASS** (5.5 orders margin) |
| **Ship Baseline 4-Orbit Cargo** | 6.50 hr | $9.75 \times 10^{-5}$ | $2.85 \times 10^{-8}$ | **$2.29 \times 10^{-10}$** | **PASS** (2.6 orders margin) |
| **Ship 7-Day Orbital Tanker** | 168.0 hr | $2.52 \times 10^{-3}$ | $1.90 \times 10^{-5}$ | **$1.68 \times 10^{-7}$** | *Requires scheduled orbital scrubbing/reboot* |

---

## 4. Flight Software (FSW) Partitioning & Real-Time Scheduling

Starship Flight Software runs on a hardened, deterministic **Linux `PREEMPT_RT` + Separation Hypervisor (ARINC-653 style Time & Space Partitioning)** on the main SoC, paired with bare-metal/FreeRTOS-Safe on the Cortex-R52+ lockstep safety island. All flight-critical code is written in **C++20 (MISRA/AUTOSAR safety subset)** with static memory allocation (zero heap `malloc`/`new` after boot).

### 4.1 Deterministic Minor/Major Frame Schedule (200 Hz = 5.0 ms Major Frame)

| Partition | Core Affinity | Rate | WCET Budget | Responsibilities |
| :--- | :--- | :---: | :---: | :--- |
| **P0: Inner Control & Voter I/O** | Cortex-R52+ Lockstep | 1000 Hz (1 ms) | 0.38 ms | IMU delta-V/theta ingestion, CCDL voting, 13/3 e-TVC inner PID, discrete interlocks |
| **P1: Navigation & Sensor Fusion** | Cores 0–1 (Isolated) | 200 Hz (5 ms) | 1.10 ms | Error-State Extended Kalman Filter (ES-EKF) fusing 4× IMU, RTK GNSS, Radar, LiDAR, Star Trackers |
| **P2: Guidance & Flex Control** | Cores 2–3 (Isolated) | 200 Hz / 20 Hz | 1.85 ms | 200 Hz attitude/structural bending notch filters + 20 Hz convex powered-descent / catch guidance |
| **P3: Propulsion & Tank Manager** | Core 4 | 200 Hz (5 ms) | 0.90 ms | 33+6 Raptor ECU orchestration, autogenous pressurization, engine-out re-allocation matrix |
| **P4: FDIR & Autonomy Sequencer** | Core 5 | 50 Hz (20 ms) | 1.20 ms | Vehicle state machine, fault isolation tables, battery/thermal health, safeing automation |
| **P5: Telemetry, Video & Storage** | Cores 6–7 (Best Effort) | 50 Hz / Async | Non-critical | Starlink/S-band CCSDS framing, H.265 video mux, black-box logging (cannot preempt P0–P4) |

---

## 5. Radiation Mitigation Strategy (LEO & Polar Orbits)

- **SEU (Single-Event Upset)**: Hardware ECC (SECDED) on all LPDDR5 and L1/L2/L3 caches; periodic background memory scrubbing (every 10 s); flash-based PolarFire Voter FPGA (zero configuration-RAM upsets); MVS voting eliminates transient data corruptions across lanes.
- **SEL (Single-Event Latchup)**: Every non-rad-hard IC supply rail is monitored by a high-speed latchup current limiter (eFuse inside PDU/POL) that detects overcurrent > 130% in **< 10 µs**, power-cycles the affected lane cleanly, and allows TMR peers to hold flight control seamlessly during the 4 s reboot & state re-sync.
- **TID (Total Ionizing Dose)**: 3 mm CNC Al 6061-T6 chassis walls + 4 mm stainless-steel 304L outer hull provide > 1.8 g/cm² equivalent aluminum shielding, limiting LEO orbital dose to **< 1.5 krad(Si)/year**—well below the 30 krad(Si) screened lot acceptance threshold for commercial-aerospace silicon.

---

## 6. Hot-Staging Authority Handover Sequence (T+162s to T+167s)

1. **`T+162.0 s` (`MECO_PREP`)**: Booster FCU verifies Ship health packet over BSI 1000BASE-T1 (`SHIP_TMR_HEALTHY = 3/3`, Ship header/main tank ullage pressures nominal, 6 Ship Raptor ECUs pre-chilled and armed).
2. **`T+163.5 s` (`OUTER_MECO`)**: Booster throttles down 30 outer/middle Raptors; retains 3 center Raptors at 50% thrust for positive ullage acceleration (~0.25 g).
3. **`T+164.8 s` (`HOT_STAGE_ARM`)**: Booster TMR voter transmits 3-of-3 voted `HOT_STAGE_IGNITE_ENABLE` over both TTEthernet and hardwired discrete interlock lines in the 4-quadrant BSI umbilical.
4. **`T+165.0 s` (`SHIP_IGNITION_AND_HANDOVER`)**: Ship FCU independently votes 3-of-3 on `ENABLE` + accelerometer onset, ignites all 6 Raptors, asserts `SHIP_AUTONOMOUS_MASTER`, and triggers stage clamp release. **Total handover latency = 3.2 ms**.
5. **`T+165.2 s` (`BSI_SEPARATION`)**: Spring-retracted blind-mate BSI connectors separate cleanly with zero live-pin arcing (48 V trickle bus opens via solid-state MOSFETs 50 ms prior to mechanical unmate). Booster executes immediate pitch flip & 13-engine boostback burn.
