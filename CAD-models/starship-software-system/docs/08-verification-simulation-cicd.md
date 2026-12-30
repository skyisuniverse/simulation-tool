# 08 — Verification, 6-DoF Simulation, HITL & Configuration Management

SpaceX achieves rapid hardware-software iteration cadence without compromising flight safety by leveraging **x86-64 Linux parity**: the exact same flight binary runs in cloud Monte Carlo simulations, Hardware-in-the-Loop (HITL) Iron Bird racks, static fires, and orbital flight.

---

## 1. Build-Once-Run-Everywhere Verification Pipeline

```mermaid
flowchart LR
    PR["C++20 / DSL Commit"] --> LINT["Static Analysis (MISRA, clang-tidy, Unit/Dimension Checks, Heap-Ban Link Audit)"]
    LINT --> UNIT["Unit Tests + Bitwise Determinism Check (Lane 0 == Lane 1) + WCET Profiler"]
    UNIT --> SIL_FAST["CI Fast SIL (250 Dispersed 6-DoF Cases: Ascent, Hot-Stage, Reentry, Catch)"]
    SIL_FAST --> SIL_MC["Release Monte Carlo SIL (10,000+ Coupled 6-DoF Trajectories + Fault Injections)"]
    SIL_MC --> HITL["Full-Stack Iron Bird HITL (Real Booster + Ship TMR Racks + ECUs + Stage 0)"]
    HITL --> PAD_TEST["Vehicle Integrated Tests (Cryo Proof -> WDR -> Static Fire)"]
    PAD_TEST --> SIGN["Offline HSM Ed25519 Flight Image Sign + Day-of-Launch Wind I-Load"]
```

---

## 2. Software-in-the-Loop (SIL) & 6-DoF Monte Carlo Engine (`StarSim`)

### 2.1 High-Fidelity Multi-Physics Plant Models
`StarSim` wraps the unmodified `StarFSW` flight binaries (running 3 simulated Booster strings + 3 simulated Ship strings + Stage 0 Tower controller in deterministic virtual lockstep time) against coupled multi-physics models:
- **Coupled Multi-Body Dynamics**: Models stacked ascent structural flexibility, separation clamp release impulses, and supersonic hot-staging exhaust plume impingement forces on Booster's vented interstage ring.
- **Propulsion Transients**: 33 Booster + 6 Ship Raptor 3 lumped-parameter FFSC engine models capturing chill-in, staggered start-up acoustics/manifold hammer, throttling lag, O/F shifts, and random sudden turbopump flameouts.
- **Cryogenic Slosh & Mass Properties**: Multi-pendulum propellant slosh dynamics across Main LOX, Main LCH4, and Ship Header Tanks coupled directly into structural bending modes (`1.8 – 5.5 Hz`).
- **Full-Mach Aerodynamics**: CFD-calibrated + flight-correlated aerodynamic databases spanning Mach 0 -> Mach 26, explicitly modeling transonic grid-fin reversal (`Mach 0.85–1.2`), hypersonic plasma heating flux on Ship's windward TPS & flap hinges, and subsonic belly-flop stall regimes.
- **Mechazilla Contact Mechanics**: Rigid/flexible multi-body contact model of Booster/Ship catch pins impacting cushioned chopstick rails under residual lateral/vertical velocity and roll misalignment.

### 2.2 Automated Monte Carlo Fault-Injection Matrix
Every flight release candidate must pass **10,000+ randomized 6-DoF Monte Carlo flights** covering both nominal dispersions (atmosphere, winds, thrust tolerances, sensor noise, aero uncertainty) and severe fault injections:

| Injected Fault Scenario | Verification Pass Criterion |
| :--- | :--- |
| **Single FC String SEU / Crash during Flip or Catch** | 0 dropped actuator frames; 2 healthy strings maintain `< 0.15 m` catch precision; crashed string rehydrates cleanly within `< 350 ms` |
| **Booster Engine-Out (1–3 engines at Liftoff / Max-Q / Landing)** | Safe orbital delivery of Ship (up to 2 outer out); automatic divert to offshore water landing if landing reserve or TVC margin falls below Catch Commit floor |
| **Ship Engine-Out during Hot-Staging or Terminal Flip** | `5/6` engines reach nominal orbit; `2/3` SL engines complete terminal flip-and-burn with zero ground/tower collision |
| **Ship Flap Hinge Thermal Degradation during Reentry** | Allocator re-weights degraded flap cleanly; vehicle stays inside thermal/g-load envelope and auto-disarms Tower Catch to safe offshore landing |
| **Extended Plasma Blackout (+50% duration) & Multipath GNSS Glitch** | Innovation gating rejects GNSS outlier; drag-aided inertial nav bounds error until clean reacquisition |
| **Stage 0 RF Dropout before vs. after Commit Deadline** | Dropout before `T-18 s` forces 100% deterministic offshore divert; dropout after `T-10 s` executes smooth inertial/onboard completion or safe pad-clear escape |
| **Deterministic Replay Regression** | Replaying real flight telemetry logs from previous IFT flights through the new binary must reproduce expected GNC outputs within strict tolerance bounds |

---

## 3. Hardware-in-the-Loop (HITL) — Full-Stack "Iron Bird"

Simulation alone cannot catch NIC DMA driver race conditions, PTP clock-sync drift, wire-harness impedance glitches, or power-bus brownouts. Starship therefore maintains a full-scale **Dual-Stage + Stage 0 Iron Bird** rig:

- **Real Flight Hardware Under Test**:
  - 3× Booster Flight Computers + 3× Ship Flight Computers (identical x86-64 flight boards, BIOS, `PREEMPT_RT` Linux image).
  - Dual-Plane TSN Ethernet switches + actual breakaway interstage umbilical harness & discrete interlocks.
  - Real Raptor 3 ECU electronics boards (stimulated by high-speed FPGA combustion/turbopump emulators running at `100 kHz`).
  - Real electric TVC gimbal actuators and grid-fin / flap SiC motor drives attached to hydraulic dynamic load-emulators (simulating real aerodynamic hinge moments up to tens of kN·m).
  - Real Stage 0 OLM & Mechazilla Tower Control Racks + real Catch RF modems over calibrated RF attenuators.
- **Automated Hardware Fault-Injection Harness**:
  - Programmatically cuts Ethernet Plane 1 mid-hot-staging, drops 28V Power Bus B during Booster landing burn, injects CRC corruption on ECU feedback, and verifies real-time WCET compliance (`< 3.75 ms` per `5.0 ms` minor frame across every single tick).

---

## 4. Integrated Pad Testing (Cryo Proof, WDR & Static Fire)

Before orbital launch, the actual stacked flight hardware exercises `StarFSW` through progressive ground gates using cryptographically segregated **`TEST_MODE`** Mission Data Loads:

1. **Cryogenic Proof & Valve Cycling**: Verifies all RIO sensor calibrations, autogenous pressurization loops, and OLM tank-farm handshakes with live subcooled LN2/LOX/LCH4.
2. **Wet Dress Rehearsal (WDR)**: Runs the real launch terminal countdown down to `T-3.5 s` (auto-aborting cleanly immediately prior to Wave 1 ignition), exercising the full MCC <-> OLM <-> Booster <-> Ship real-time loop.
3. **Static Fire (`STATIC_FIRE_MODE`)**:
   - Executes real staggered multi-engine Raptor ignition (up to full 33-engine Booster or 6-engine Ship firing) on the OLM or test stand.
   - **Hard Safety Interlocks**: Independent hardware-inhibited Hold-Down Clamps prevent physical liftoff; `STATIC_FIRE_MODE` MDL explicitly strips pitch-over guidance and enforces tight pad acoustic/vibration/thrust-asymmetry abort thresholds.

---

## 5. Parameter DSLs, Day-of-Launch I-Load & Flight Qualification

### 5.1 Strongly Typed Mission DSL (Compiled, Never Interpreted)
Propulsion, aerodynamics, and GNC engineers configure mission timelines, redline limits, and gain schedules using an internal **declarative Mission DSL**:
- The DSL compiler validates physical units, monotonic state-transition graphs (no unreachable states or infinite loops), and hard safety envelope invariants at build time.
- Output is compiled into immutable, checksummed **C++ POD binary structs (`mission_data_load.bin`)** mapped directly into read-only static memory — achieving non-software-engineer agility with **zero runtime parsing overhead**.

### 5.2 Day-of-Launch I-Load Update (DOLILU)
Upper-altitude jet-stream wind shear changes significantly in the hours before liftoff and drives peak structural bending loads (`Q·α`) on the 120 m stacked vehicle:
1. At `T-4 hrs` and `T-60 min`, weather balloons and Doppler wind profilers feed real-time wind altitude profiles (`0 – 30 km`) into an automated trajectory optimizer.
2. The pipeline generates an updated ascent pitch/yaw wind-biased steering table + updated Booster descent wind prior.
3. An automated **500-case targeted 6-DoF SIL verification** runs in `< 6 minutes` confirming structural load margins (`Q·α`), Max-Q clearance, and Booster RTLS propellant margins.
4. Once approved by GNC Lead & Flight Director (Two-Person Integrity), the signed `mission_data_load.bin` is uploaded over the OLM umbilical and independently verified by all 3 Booster and 3 Ship flight computers prior to `T-30 min`.
