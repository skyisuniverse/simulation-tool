# 02 — Fault Tolerance, Real-Time Execution & Safety Architecture

Orbital rockets operate in extreme vibration, acoustic, thermal, and cosmic radiation environments where single-bit flips, sensor glitches, or individual engine failures are expected events rather than anomalies. This document specifies how Starship achieves **fail-operational** flight reliability on COTS silicon while maintaining hard real-time determinism and range-safety independence.

---

## 1. Fault Model & Design Requirements

| Fault Category | Expected Manifestation | Architectural Mitigation | Maximum Allowed Disruption |
| :--- | :--- | :--- | :--- |
| **Radiation SEU / CPU Fault** | Bit flip in cache/registers, silent math corruption, kernel panic | 3×2 TMR strings + ECC DRAM + dual-core lockstep cross-check + fail-silent fencing + fast rehydration | **0 dropped control frames** (2 healthy strings maintain authority) |
| **Sensor Fault** | IMU bias jump, frozen packet, GNSS jamming/plasma blackout, pressure transducer short | Triple-redundant sensors, innovation-gated ESKF outlier rejection, inertial coast holdover | `< 10 ms` isolation |
| **Network / Bus Fault** | Cable sever, switch port drop, babbling node | Dual-plane TSN Ethernet, ingress rate-policing on switches, dual-homed nodes | **0 dropped control frames** (transparent failover to Plane 2) |
| **Actuator / Engine Fault** | Raptor flameout/turbopump overspeed, TVC actuator jam, flap motor overheat | Local ECU/driver fault containment, 33-engine / 6-engine dynamic thrust & TVC reallocation | `< 50 ms` reallocation |
| **Flight Computer Common-Cause Loss** | Catastrophic structural breakup or total FSW loss of control | Physically air-gapped Dual-Redundant AFSS (independent power, sensors, software) | Autonomous FTS termination within FAA range safety bounds |

---

## 2. The 3×2 Redundancy & Voting Architecture

Starship uses **Triple Modular Redundancy (TMR)** across three independent Flight Computers (`FC-A`, `FC-B`, `FC-C`), augmented by **dual-core internal cross-checking** inside each computer ("3×2" architecture):

### 2.1 Intra-String Fail-Silent Cross-Check

Each Flight Computer contains a multi-core x86-64 CPU partitioned into:
- **Lane 0 (Primary Compute Core)** & **Lane 1 (Shadow Cross-Check Core)**: Both receive identical frame-aligned sensor inputs at tick `k` and execute the exact same deterministic flight control step independently.
- **Lane 2 (I/O & Network Framing Core)**: Manages TSN NIC DMA rings, PTP sync, and inter-string cross-link packets.
- **Lane 3 (Telemetry & Flash Logging Core)**: Handles non-critical ring-buffer telemetry compression and storage.

Before Lane 2 transmits string `X`'s actuator commands onto the dual-plane Ethernet:
1. Lane 0 and Lane 1 compute a **CRC-32C + frame counter digest** of the entire output command bundle (`tvc_cmd`, `ecu_cmd`, `aero_cmd`, `valve_cmd`, `fsm_state`).
2. A lightweight lock-free barrier compares `digest_lane0 == digest_lane1`.
3. **If equal**: Lane 2 signs the frame with the string's monotonic sequence ID + HMAC-truncated integrity tag and transmits to all downstream smart controllers on Plane 1 and Plane 2.
4. **If mismatched (SEU detected!)**: The string immediately **self-fences** (suppresses command output — converting an arbitrary Byzantine fault into a clean crash/fail-silent fault), logs the mismatch context to non-volatile FRAM, and triggers a fast software restart + state rehydration.

### 2.2 Downstream Actuator & ECU Voting

Every smart node (Raptor 3 ECU, TVC drive, Grid Fin / Flap controller, Propellant RIO) maintains a 3-slot command inbox (`FC-A`, `FC-B`, `FC-C`) indexed by `frame_seq`:

- **Continuous Commands** (throttle %, gimbal pitch/yaw angle, flap angle):
  - **3 valid strings**: **Mid-Value Select (MVS)** — picks the median value (`median(A, B, C)`), rejecting any single outlier without needing to know which string is corrupt.
  - **2 valid strings**: If `|A - B| <= epsilon_tol`, use `(A + B) / 2`; if divergent beyond tolerance, prefer the string reporting higher cross-link quorum health (verified via signed quorum bitmap from the last valid 3-string frame), else hold last safe value / execute local safe ramp.
  - **1 valid string**: Execute valid command while raising `DEGRADED_SINGLE_STRING` health flag (triggers Catch No-Go / mission abort evaluation).
- **Discrete Commands** (engine ignition, engine cutoff, hot-stage clamp release, valve open/close):
  - **2-of-3 Majority Vote** within a synchronized frame window (`±1 frame`). A single rogue string cannot trigger ignition, shut down an engine, or release stage clamps.

### 2.3 Fast Rehydration Without Frame Loss

```mermaid
sequenceDiagram
    participant SENS as Redundant Sensors
    participant FCA as FC-A (Lane 0/1)
    participant FCB as FC-B (Lane 0/1)
    participant FCC as FC-C (Lane 0/1)
    participant ACT as Smart Actuators / ECUs (MVS Voter)

    Note over FCA,FCC: Frame k (5 ms cycle) — Nominal 3-String Operation
    SENS->>FCA: Frame k Sensor Bundle
    SENS->>FCB: Frame k Sensor Bundle
    SENS->>FCC: Frame k Sensor Bundle
    FCA->>ACT: Cmd_A(k) [Lane0==Lane1 OK]
    FCB->>ACT: Cmd_B(k) [Lane0==Lane1 OK]
    FCC->>ACT: Cmd_C(k) [Lane0==Lane1 OK]
    ACT->>ACT: MVS(A, B, C) & 2-of-3 Discrete Vote -> Actuate

    Note over FCB: Cosmic Ray SEU hits FC-B Lane 0 during Frame k+1
    SENS->>FCA: Frame k+1 Sensor Bundle
    SENS->>FCB: Frame k+1 Sensor Bundle
    SENS->>FCC: Frame k+1 Sensor Bundle
    FCA->>ACT: Cmd_A(k+1)
    FCB->>FCB: Lane0 != Lane1 -> SELF-FENCE (No Output) & Restart
    FCC->>ACT: Cmd_C(k+1)
    ACT->>ACT: 2-String Valid (|A-C| < tol) -> Actuate with 0 Frame Loss

    Note over FCA,FCC: ~200 ms Later — FC-B Warm Reboot Complete
    FCB->>FCA: Request Checkpoint Snapshot (Frame k+42)
    FCB->>FCC: Request Checkpoint Snapshot (Frame k+42)
    FCA->>FCB: State Snapshot + CRC (ESKF, FSM, Integrators)
    FCC->>FCB: State Snapshot + CRC (Verified Identical)
    FCB->>FCB: Hydrate State -> Shadow Verify for 3 Frames
    FCB->>ACT: Resume Active Voting at Frame k+46
```

---

## 3. Real-Time Operating System & Cyclic Executive

### 3.1 Hardened `PREEMPT_RT` Linux Configuration

To achieve deterministic sub-50 µs scheduling jitter on x86-64 Linux:
- **Kernel Patchset**: LTS Linux kernel with full `CONFIG_PREEMPT_RT`, tickless isolated CPUs (`isolcpus=managed_irq,domain,0,1 nohz_full=0,1 rcu_nocbs=0,1`), disabled power states (`intel_idle.max_cstate=0 processor.max_cstate=1`), locked CPU frequency governor (`performance`), and disabled SMI-inducing BIOS features.
- **Memory Determinism**:
  - `mlockall(MCL_CURRENT | MCL_FUTURE)` executed during pre-flight init; swap permanently disabled.
  - All flight buffers, Kalman matrices, convex optimization workspaces, and ring buffers allocated once at startup from statically sized contiguous memory pools.
  - Global `operator new` / `malloc` overridden to trigger a fatal CI/HITL assertion if called after transitioning into `RT_OPERATIONAL` mode.
- **Watchdog Hierarchy**:
  - Hardware Watchdog Timer (HW-WDT) on each FC motherboard fed strictly at the end of a verified 5 ms major/minor cycle (`timeout = 25 ms`). If Lane 0/1 deadlocks or exceeds WCET, HW-WDT resets the string cleanly and enforces fail-silent disconnect on Ethernet transceivers.

### 3.2 Multi-Rate Cyclic Executive Schedule

All flight-critical work is driven by a **PTPv2 hardware-synchronized 200 Hz (5.0 ms) minor frame clock**, organized into a **100 ms (10 Hz) major cycle** containing 20 minor frames. (Full timing budgets are codified in [timing-budgets.yaml](../specs/timing-budgets.yaml).)

| Rate | Period | Core / Domain | Assigned Flight Functions | WCET Budget |
| :--- | :--- | :--- | :--- | :--- |
| **1000–2000 Hz** | 0.5–1.0 ms | Distributed ECUs & Actuator Drives | Raptor turbopump/valve closed loops, redline cutoffs, TVC/flap FOC motor servo loops | `< 0.35 ms` |
| **200 Hz** | 5.0 ms | FC Lane 0 & 1 (`SCHED_FIFO` prio 99) | Sensor packet ingest & validation, IMU strapdown propagation, high-rate attitude/body-rate stabilization, TVC/flap inner-loop command generation, dual-core CRC cross-check, actuator command dispatch | `2.35 ms` (47% CPU) |
| **50 Hz** | 20.0 ms | FC Lane 0 & 1 (spread across 4 minor frames) | Mod 0: ESKF update (`0.90 ms`); Mod 1: Guidance solver step A (`1.00 ms`); Mod 2: Guidance step B + QP allocator (`1.00 ms`); Mod 3: Propulsion & cryo manager (`0.75 ms`) | `0.75 – 1.00 ms` per minor slice |
| **10 Hz** | 100.0 ms | FC Lane 0 & 1 (scheduled strictly on Mod 3 frames: 3, 7, 11, 15) | Mission State Machine evaluation, FDIR reconfiguration, thermal/HV power & AFSS tap, Catch Go/No-Go quorum & command auth | `<= 0.35 ms` per minor slice |
| **1–5 Hz** | 200–1000 ms | FC Lane 3 (isolated non-critical core) | Telemetry serialization, Starlink UDP packet pacing, compressed onboard black-box NVMe/FRAM writes | Asynchronous (zero interference with Lanes 0–1) |

Worst-case utilization across all 20 minor frames peaks at **`3.45 ms` (`69%` CPU)** on Mod 3 frames (`2.35 + 0.75 + 0.35 ms`), staying strictly below the **`3.75 ms` (`75%`) cap** and preserving at least **`1.55 ms` (`31%`) slack** in every `5.0 ms` tick.

---

## 4. Precision Time Synchronization

Accurate multi-string voting and coherent sensor fusion (especially during hypersonic flight and millisecond-accurate Mechazilla catches) require a unified vehicle-wide clock:

- **Primary Discipline**: Redundant GNSS receivers output **1PPS + Time-of-Day** to the Flight Computers acting as Best Master Clock (BMC) Grandmasters over **IEEE 1588 PTPv2** with hardware MAC timestamping.
- **Holdover Resilience**: During atmospheric plasma blackout (Ship reentry) or GNSS interference, each FC relies on an onboard **Oven-Controlled Crystal Oscillator (OCXO)** (`< 10 ppb` short-term drift, `< 15 µs` absolute drift over a 15-minute blackout) synchronized across the 3 strings using fault-tolerant interactive convergence averaging (`< 5 µs` inter-string skew).
- **Stage 0 Synchronization**: Prior to liftoff (via umbilical) and during terminal catch (via dedicated low-latency RF/optical link), Booster/Ship and the Mechazilla Tower align timestamps to GPS/TAI epoch so position and velocity estimates can be propagated forward deterministically to compensate for RF transit latency (`~3–8 ms`).

---

## 5. Safety-Critical C++20 Coding & Verification Standard

Core flight modules are written in a strictly constrained subset of **C++20** combining MISRA C++:2023 and NASA/JPL "Power of 10" discipline:

- **Banned Language Features**: C++ exceptions (`-fno-exceptions`), RTTI (`-fno-rtti`), dynamic allocation post-init, unbounded recursion, implicit narrowing conversions, raw pointer arithmetic outside audited `std::span` / ring-buffer primitives, and `std::thread` creation at runtime.
- **Compile-Time Dimensional Safety**: All physical quantities use zero-overhead strong unit types (`Meters`, `MetersPerSecond`, `Radians`, `Newtons`, `Pascals`, `Kelvin`, `Seconds`) — preventing unit-mismatch defects at compile time with identical assembly to raw `double`/`float`.
- **Explicit Error Handling**: All fallible APIs return `StatusOr<T>` / `Expected<T, FaultCode>` marked `[[nodiscard]]`.
- **Deterministic Numerics**: IEEE-754 strict floating-point flags (`-fno-fast-math`, fixed FMA behavior, deterministic SIMD instruction set across x86 dev workstations and x86 flight hardware) ensure bit-identical simulation and flight results between Lane 0 and Lane 1.

---

## 6. Autonomous Flight Safety System (AFSS) Air-Gap Architecture

Per FAA/Range Safety requirements (RCC 319 / Space Force Space Launch Delta 45/30), the **AFSS** must have **zero common-cause software or hardware failure modes** with the primary Starship flight computers:

1. **Physical & Electrical Isolation**: Dual independent AFSS boxes (`AFSS-A`, `AFSS-B`) on both Booster and Ship with dedicated primary batteries, dedicated GPS antennas, dedicated tactical IMUs, and independent ordnance firing circuits connected to the Flight Termination System (FTS) linear shaped charges.
2. **Independent Software Stack**: Developed, verified, and formally qualified under an isolated safety team using NASA/SpaceX certified AFSS rule-engine software (distinct codebase, distinct compiler toolchain, distinct MCU hardware).
3. **Autonomous Termination Rules**:
   - **Instantaneous Impact Point (IIP)** crosses pre-loaded Range Safety destruct corridor lines.
   - **Green-Time / Data-Loss Timeout**: Loss of valid navigation solution beyond safety threshold while inside powered flight near populated zones.
   - **Kinematic Tumble / Structural Breakup**: Excessive angular rates or off-trajectory divergence coupled with loss of attitude control.
   - **Coupled vs. Separated Rules**: During coupled ascent, Ship AFSS and Booster AFSS coordinate safe-breakup sequencing (preventing an intact fueled upper stage from continuing uncontrolled if Booster terminates); after hot-staging separation, each stage evaluates its own independent corridor.
4. **One-Way Telemetry Tap Only**: Primary FSW receives a galvanically isolated, read-only health heartbeat from AFSS (for pre-launch Go/No-Go and telemetry downlink), and can **never** command, inhibit, reset, or alter AFSS state.
