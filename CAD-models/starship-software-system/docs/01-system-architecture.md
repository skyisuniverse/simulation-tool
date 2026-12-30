# 01 — System Architecture & Avionics Topology

This document defines the overall hardware-software boundary, compute topology, deterministic networking fabric, and layered software architecture shared across the **Super Heavy Booster** and **Starship Upper Stage**.

---

## 1. Unified Platform Strategy (`StarFSW`)

Building two bespoke flight software stacks for Booster and Ship would double verification cost and introduce divergence bugs during coupled flight (pad operations, liftoff, Max-Q, and hot-staging). Instead, both stages execute a single core platform — **`StarFSW`** — configured at build and mission-load time:

- **Shared Core (~82% of codebase)**:
  - Stripped `PREEMPT_RT` Linux kernel, bootloader, rootfs immutability, and cryptographic image verification.
  - Deterministic cyclic scheduler, static memory arena allocator, and zero-copy lock-free publish-subscribe IPC (`StarBus`).
  - 3×2 String Cross-Check & Rehydration Service, Health Monitor, and Watchdog Supervisor.
  - Navigation Estimator framework (ESKF), Powered Explicit Guidance (PEG), Sequential Convex Programming (SCP) landing solver, and Constrained Control Allocator.
  - Raptor 3 ECU protocol driver, Valve/RIO abstraction, Battery/Power Management, and Telemetry/Command framing.
- **Stage-Specific Modules (~18% of codebase)**:
  - **Booster Package**: 33-engine staggered ignition & cluster health manager, hot-staging handover master/slave role, boostback flip controller, supersonic/subsonic grid-fin aerodynamic model, and Mechazilla catch alignment guidance.
  - **Ship Package**: 6-engine (SL + RVac) sequencing, Main-to-Header tank transfer & ullage boil-off controller, orbital attitude/rendezvous/cryo-transfer manager, hypersonic heat-shield thermal corridor guidance, 4-flap belly-flop allocator, and terminal flip-and-burn maneuver controller.

---

## 2. Physical & Logical Avionics Topology

Each stage houses a pressurized/thermally managed **Avionics Bay** containing three physically separated Flight Computer (FC) strings (`FC-A`, `FC-B`, `FC-C`), positioned for common-cause thermal/vibration resilience and powered by isolated high-voltage-to-28V DC-DC power buses backed by dual-redundant flight batteries.

```mermaid
flowchart LR
    subgraph Power["Isolated Power Buses"]
        PWR_A["Bus A (28V + HV Pack A)"]
        PWR_B["Bus B (28V + HV Pack B)"]
        PWR_C["Bus C (28V + HV Pack C)"]
    end

    subgraph TMR["Triple-Modular Redundant Flight Computers (Per Stage)"]
        FCA["FC-A (x86-64 Dual-Core Lockstep)"]
        FCB["FC-B (x86-64 Dual-Core Lockstep)"]
        FCC["FC-C (x86-64 Dual-Core Lockstep)"]
        FCA <-->|"Cross-Link Sync"| FCB
        FCB <-->|"Cross-Link Sync"| FCC
        FCC <-->|"Cross-Link Sync"| FCA
    end

    subgraph Network["Dual-Plane Deterministic Ethernet (TSN / TTE)"]
        SW1["Deterministic Switch Plane 1"]
        SW2["Deterministic Switch Plane 2"]
    end

    subgraph Sensors["Redundant Sensor Suite"]
        IMU["3x Tactical/Nav-Grade IMUs"]
        GNSS["3x Multi-Band GNSS + 1PPS"]
        BARO["Air Data / Static Ports / Thermal Probes"]
        OPT["Optical / Radar Altimeter & Catch Trackers"]
    end

    subgraph SmartNodes["Distributed Smart Actuators & Controllers"]
        ECU["Raptor 3 ECUs (33 Booster / 6 Ship)"]
        TVC["TVC Gimbal Drives (13 Booster / 3 Ship)"]
        AERO["Grid Fin Drives (Booster) / 4 Flap Drives (Ship)"]
        RIO["Propellant & Pressurization RIOs"]
        COMMS["Starlink + S-Band + Catch RF Modems"]
    end

    subgraph AFSS_BOX["Air-Gapped Flight Safety"]
        AFSS_A["AFSS Unit A (Own IMU/GPS/Power)"]
        AFSS_B["AFSS Unit B (Own IMU/GPS/Power)"]
        FTS["FTS Pyro Initiators"]
        AFSS_A --> FTS
        AFSS_B --> FTS
    end

    PWR_A --> FCA
    PWR_B --> FCB
    PWR_C --> FCC

    FCA <--> SW1
    FCA <--> SW2
    FCB <--> SW1
    FCB <--> SW2
    FCC <--> SW1
    FCC <--> SW2

    Sensors --> SW1
    Sensors --> SW2

    SW1 <--> SmartNodes
    SW2 <--> SmartNodes

    AFSS_A -.->|"1-Way Optical/Isolated Health Tap"| SW1
    AFSS_B -.->|"1-Way Optical/Isolated Health Tap"| SW2
```

### 2.1 Compute Node Specifications

| Node Type | Quantity (Booster / Ship) | Processor Class | OS / Runtime | Responsibilities |
| :--- | :--- | :--- | :--- | :--- |
| **Flight Computer String (`FC-A/B/C`)** | 3 / 3 | Industrial x86-64 multi-core (ECC RAM, dual NICs with HW PTP) | Stripped Linux + `PREEMPT_RT`, C++20 | Full GNC, mission state machine, propulsion orchestration, control allocation, FDIR, telemetry |
| **Raptor 3 Engine Control Unit (ECU)** | 33 / 6 | Dual-lockstep automotive/aerospace safety MCU + FPGA/DSP | Bare-metal / deterministic RTOS | 1–2 kHz turbopump speed, chamber pressure, mixture ratio (O/F), main/preburner valve servos, ignition/shutdown sequences, redline protection |
| **Actuator Motor Controller** | 16–17 / 7 | High-power SiC inverter + dual-core safety MCU | Bare-metal FOC servo | 1–2 kHz Field-Oriented Control (FOC) for electric TVC gimbals, grid fins (Booster), and 4 flaps (Ship); local MVS voting on FC commands |
| **Propellant / Utility RIO** | 8–12 / 6–8 | Dual-redundant safety MCU | Bare-metal | Solenoid/pneumatic valve actuation, pressure/temperature/level ADC sampling (400 Hz), autogenous pressurization valve loops |
| **Comms & Payload Processor** | 2 / 2 | Embedded Linux ARM/x86 | Hardened Linux | Starlink phased-array steering, H.265 multi-camera video encoding, telemetry compression, RF framing (non-flight-critical isolated domain) |
| **AFSS Units (`AFSS-A/B`)** | 2 / 2 | Certified independent MCU/FPGA | Independent certified firmware | Range safety geofence & IIP calculation, autonomous FTS detonation; completely independent power, sensors, and wiring |

---

## 3. On-Vehicle & Interstage Network Architecture

Starship eliminates heavy, fragile point-to-point analog harnesses in favor of a **Dual-Plane Time-Triggered Deterministic Ethernet** backbone (1 Gbps copper/fiber per plane, 10 Gbps trunk for telemetry/video aggregation).

### 3.1 Traffic Classes & Bandwidth Partitioning

Using IEEE 802.1Qbv-style Time-Aware Shaper (TAS) gate schedules on deterministic switches, network frames are strictly isolated into non-interfering slots within every **5 ms (200 Hz) minor network cycle**:

| Priority Class | Slot Allocation | Max Latency | Traffic Examples |
| :--- | :--- | :--- | :--- |
| **Class A (Hard Real-Time Control)** | 0.0 – 1.8 ms | `< 400 µs` deterministic | IMU samples, FC-to-ECU thrust commands, TVC/flap/grid-fin setpoints, inter-string voting digests |
| **Class B (Synchronized Status & RIO)** | 1.8 – 3.0 ms | `< 1.2 ms` deterministic | ECU status frames, valve/tank sensor bundles, actuator feedback, hot-stage handshake frames |
| **Class C (Mission Comms & Sync)** | 3.0 – 3.8 ms | `< 5 ms` | PTPv2 sync packets, Stage 0 catch guidance packets, GNSS solutions, ground command uplinks |
| **Class D (Best-Effort Telemetry / Video)** | 3.8 – 5.0 ms (guarded) | Best-effort (preempted at guard band) | High-rate diagnostic logging, compressed camera feeds routed to Starlink/flash storage |

### 3.2 Interstage Umbilical Bridge (Coupled Stack)

While Ship is mated atop Super Heavy's vented hot-staging ring, an umbilical connector provides:
1. **Dual-Plane Deterministic Ethernet Bridge**: Connects Booster Switch Planes 1/2 to Ship Switch Planes 1/2 via firewall/rate-limiting bridge ports so a fault on one stage cannot saturate the other's network.
2. **Hardwired Discrete Interlock Lines** (triple-redundant):
   - `STACK_MATED_SENSE` (loopback continuity across separation plane)
   - `BOOSTER_HOTSTAGE_READY` (Booster -> Ship discrete + digital confirmation)
   - `SHIP_IGNITION_COMMIT` (Ship -> Booster discrete + digital confirmation)
   - `CLAMP_RELEASE_CMD` / `CLAMP_RELEASED_SENSE` (separation latches)
3. **Clean Break-Away Isolation**: Separation physically pulls the zero-force lanyard/umbilical connectors; switch ports immediately detect link-loss without throwing fault alerts once the mission state transitions past `HOT_STAGE_SEPARATION`.

---

## 4. Layered Flight Software Architecture

Each Flight Computer string runs a clean, strictly layered software stack with unidirectional dependencies (upper layers depend on lower abstractions; lower layers never depend on mission logic).

```mermaid
flowchart TB
    L6["Layer 6: Telemetry, Logging & Ground/Tower Comms (Non-Blocking Ring Buffers)"]
    L5["Layer 5: Mission Executive & DSL Sequencer (Coupled / Booster / Ship FSMs + I-Load Params)"]
    L4["Layer 4: Flight Control Domains (Navigation ESKF | Guidance PEG/SCP | Control Allocator | Propulsion Mgr | Propellant/Thermal | FDIR)"]
    L3["Layer 3: Redundancy & Synchronization Plane (Dual-Core Lockstep Checker | Inter-String State Rehydrator | Frame Voter)"]
    L2["Layer 2: Deterministic Middleware (StarBus Zero-Copy Pub/Sub | Cyclic Executive Scheduler | PTP Time Service | Static Arena Allocator)"]
    L1["Layer 1: Platform & Hardware Abstraction (Stripped PREEMPT_RT Linux | Raw Socket/TSN NIC Driver | Watchdog | Secure Boot)"]

    L6 --> L2
    L5 --> L4
    L5 --> L3
    L4 --> L3
    L4 --> L2
    L3 --> L2
    L2 --> L1
```

### 4.1 `StarBus` — Zero-Copy Deterministic Pub/Sub

Instead of arbitrary thread-to-thread mutex locking (which risks priority inversion and non-deterministic latency), all flight modules communicate over **`StarBus`**, an in-memory, statically typed, double-buffered blackboard / pub-sub bus:

- **Static Topic Registry**: Every topic (e.g., `nav/state_estimate`, `gnc/tvc_cmd`, `prop/raptor_status[33]`) has a fixed compile-time ID, fixed byte size, and single-writer ownership within each scheduling slot.
- **Deterministic Read/Write Semantics**: Because the cyclic executive runs modules in a fixed topological DAG within each 5 ms / 20 ms tick, writers publish outputs at the end of their slot and downstream readers consume immutable snapshots from the completed slot — eliminating locks, race conditions, and execution-order nondeterminism.
- **Automatic Telemetry Mirroring**: Every `StarBus` topic schema automatically generates serialization metadata for onboard flight recorder logging, Starlink telemetry downlinking, and SIL/HITL replay inspection.

---

## 5. Immutable Code vs. Mission Data Load (MDL)

SpaceX iterates rapidly on vehicle hardware (Block 1 -> Block 2 -> Block 3, Raptor 2 -> Raptor 3) and adjusts trajectories right up to launch for upper-level winds. Separating code from configuration preserves flight software qualification:

1. **Flight Software Image (`starfsw.img`)**:
   - Compiled, statically analyzed, HITL-certified read-only SquashFS image signed with offline Ed25519 release keys.
   - Identical binary deployed across Booster and Ship (vehicle role selected at boot via hardware strap pins + signed Vehicle Manifest).
2. **Vehicle Manifest (`vehicle_manifest.bin`)**:
   - Defines engine count & geometric coordinates, TVC hinge moments, grid fin / flap aerodynamic tables, tank geometry, dry mass/inertia properties, and sensor lever arms.
3. **Mission Data Load (`mission_data_load.bin` — "I-Load")**:
   - Uploaded hours before launch (with final wind-profile I-Load patch up to `T-30 min`).
   - Contains target orbit parameters, ascent pitch/yaw tables, upper-altitude wind shear profile, hot-staging trigger thresholds, boostback target coordinates, Mechazilla tower reference frame, and catch Go/No-Go limit envelopes.
   - **Hard Safety Bounds**: Core C++ flight code enforces compiled-in physical sanity bounds on all MDL parameters (e.g., max dynamic pressure `Q`, max structural angle of attack `alpha`, minimum propellant reserve floor) so a misconfigured MDL cannot command structurally unsafe states.
