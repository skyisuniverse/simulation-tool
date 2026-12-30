# 03 — Super Heavy Booster (Stage 1) Software Architecture

The **Super Heavy Booster** is a 70 m-tall, 33-engine reusable first stage whose flight software must coordinate ~75+ MN of liftoff thrust, execute a live hot-staging separation, survive supersonic/transonic reentry, and guide a 250+ metric-ton dry structure into the Mechazilla catch tower arms with centimeter-level precision.

---

## 1. Booster Hardware Abstraction & Control Surface Layout

Vehicle physical geometry is loaded via the signed **Booster Vehicle Manifest** so the exact same `StarFSW` binary supports Block 2 (4 grid fins, Raptor 2/3) and Block 3 (3 larger structurally integrated grid fins, Raptor 3) airframes without code forks.

| Subsystem | Configuration | Software Interface | Control Loop Rate |
| :--- | :--- | :--- | :--- |
| **Raptor 3 Outer Ring (`E01–E20`)** | 20× fixed-mount engines (no gimbal) | Dual-plane TSN Ethernet to 20 ECUs | 200 Hz cmd / 1000–2000 Hz ECU inner |
| **Raptor 3 Mid Ring (`E21–E30`)** | 10× 2-axis electromechanical TVC gimbal | 10 ECUs + 10 dual-axis TVC motor drives | 200 Hz cmd / 1000 Hz FOC servo |
| **Raptor 3 Center Cluster (`E31–E33`)** | 3× high-authority 2-axis TVC gimbal | 3 ECUs + 3 dual-axis TVC motor drives | 200 Hz cmd / 1000 Hz FOC servo |
| **Grid Fins (`GF1–GF3/4`)** | 3 (Block 3) or 4 (Block 2) electric-drive aero fins | High-voltage SiC motor controllers (MVS voted) | 200 Hz angle cmd / 1000 Hz torque loop |
| **Ullage / Hot-Gas RCS** | Tank ullage gas cold/hot-gas attitude thrusters | Dual-redundant fast solenoid RIOs | 50–100 Hz PWM pulse modulation |
| **Tank & Feed System** | Main LOX, Main LCH4, transfer tube, autogenous press manifolds | 10× Propellant RIOs (400 Hz P/T/level) | 50 Hz pressure/slosh control |
| **Hot-Staging Interstage** | Vented structural ring + pneumatic/electric separation latches | Interstage RIO + 3× hardwired discrete interlocks | 200 Hz handshake during staging |
| **Catch Hardware** | Reinforced lift/catch pins + optical retroreflectors + Catch RF | Catch Guidance Module (100 Hz tower sync) | 100 Hz closed-loop terminal pose |

---

## 2. 33-Raptor Cluster Orchestration & Liftoff Commit

Igniting 33 full-flow staged-combustion methalox engines simultaneously on the Orbital Launch Mount (OLM) creates severe acoustic waves, feed-manifold pressure transients (water hammer), and structural pad loads. The **Booster Propulsion Cluster Manager (`PropClusterMgr`)** manages ignition as a deterministic multi-wave state machine:

### 2.1 Staggered Ignition & Hold-Down Release Gate
1. **Engine Chill & Spin-Up (`T-15 s` to `T-3.2 s`)**: `PropClusterMgr` commands chilled LOX/LCH4 bleed across all 33 ECUs, verifies turbopump inlet temperatures (`< 95 K` LOX / `< 112 K` LCH4) and tank ullage pressures, and primes Stage 0 deluge water flow via the OLM umbilical.
2. **Staggered Wave Ignition (`T-3.0 s` to `T-0.5 s`)**:
   - **Wave 1 (`T-3.0 s`)**: 3 Center engines (`E31–E33`) — establishes core feed flow and checks manifold stability.
   - **Wave 2 (`T-2.2 s`)**: 10 Mid-ring engines (`E21–E30`) in diametrically opposite pairs to zero net side loads.
   - **Wave 3 (`T-1.4 s`)**: 10 Outer-ring alternating engines (`E01, E03, ..., E19`).
   - **Wave 4 (`T-0.7 s`)**: Remaining 10 Outer-ring engines (`E02, E04, ..., E20`).
3. **Hold-Down Clamp (HDC) Commit Gate (`T-0.2 s`)**:
   - Each ECU reports `HEALTHY_MAIN_STAGE` once chamber pressure (`P_c`) reaches nominal band (`±3%`) with nominal turbopump vibration and O/F mixture ratio.
   - **Commit Criterion**: At least `N_min_liftoff` engines healthy (manifest default: `>= 31/33`, with `>= 11/13` gimbaled inner engines healthy AND net uncompensated torque within `< 40%` of remaining TVC authority).
   - If satisfied: TMR 2-of-3 vote commands OLM `RELEASE_HOLD_DOWN_CLAMPS`.
   - If violated: Instantaneous **Pad Abort** — sequenced engine shutdown (outer -> mid -> center over 800 ms to avoid water-hammer backpressure spikes), tank safing, and Stage 0 deluge continuation.

### 2.2 In-Flight Engine-Out Reconfiguration

During ascent, any Raptor 3 ECU can self-shutdown on a local redline (turbopump overspeed, turbine over-temperature, combustion instability, or loss of sensor). Within **1 medium frame (20 ms)**:
- `PropClusterMgr` marks the failed engine `OFFLINE` in the active thrust capability matrix `B_thrust`.
- **Dynamic Torque Balancing**: Because the 13 inner engines provide high TVC authority, a single outer-ring engine loss is typically absorbed purely by TVC trim without shutting down the opposite engine (preserving maximum ascent impulse). If multiple adjacent outer engines fail and trim exceeds `70%` TVC margin, the allocator automatically derates the diametrically opposite outer engine(s) proportionally.
- **Hot-Staging Time Adaptation**: Guidance dynamically recalculates remaining burn duration so Ship separates at the optimal energy state while preserving the Booster's mandatory **Return-to-Launch-Site (RTLS) propellant reserve**.

---

## 3. Hot-Staging Handoff & Boostback Flip

Hot-staging keeps Booster and Ship propellants settled under positive axial acceleration during separation, eliminating ullage slosh and boosting payload to orbit by ~10%.

### 3.1 Booster Hot-Staging Sequence
1. **MECO-Outer (`T_sep - 2.5 s`)**: Booster shuts down all 20 outer-ring engines and 10 mid-ring engines, keeping only the **3 center engines (`E31–E33`)** running at ~50% throttle (`~0.25–0.35 g` axial acceleration).
2. **Interstage Readiness (`T_sep - 1.5 s`)**: Booster verifies 3-engine steady thrust, low body rates (`< 1.0 deg/s`), and asserts both digital (`HOTSTAGE_READY` over TSN) and hardwired discrete `BOOSTER_HOTSTAGE_READY` to Ship.
3. **Ship Ignition & Plume Load Rejection (`T_sep - 0.5 s` to `T_sep`)**: Ship ignites its 6 Raptors while still clamped; the exhaust vents through the Booster's hot-staging ring. Booster's 200 Hz inner loop switches to **high-disturbance rejection gains** on `E31–E33` TVC to counteract asymmetric plume forces.
4. **Clamp Release & Separation (`T_sep`)**: Upon Ship asserting `SHIP_IGNITION_COMMIT` (confirmed chamber pressure on `>= 5` Ship engines), separation latches release. Umbilical breakaway sensors confirm physical separation (`STACK_SEPARATED`).
5. **Deterministic Flip Maneuver**:
   - Booster commands a **single-direction pitch/yaw flip** (pre-selected by I-Load away from Ship's plume vector and aligned with upper-altitude wind shear) using `E31–E33` TVC + ullage RCS vents.
   - As attitude passes `~120°` toward retrograde, `PropClusterMgr` commands chilled relight of the **10 mid-ring engines** (`13 total`) for the **Boostback Burn**.

### 3.2 Boostback Targeting Safety Invariant
> [!IMPORTANT]
> **Pad-Clear Safe Aiming Rule**: During the entire boostback burn and initial atmospheric descent, the Booster's guidance target is strictly set to an **offshore / uninhabited pad-clear splashdown point** (`SAFE_DIVERT_TARGET`, several kilometers offshore from Starbase). The Booster **never** aims its ballistic energy vector at the Mechazilla launch tower until late terminal descent after every Catch Commit gate passes.

---

## 4. Aerodynamic Descent & Grid Fin Control

After Boostback Cutoff (BBCO), the Booster coasts through apogee (`~100–120 km`) and reenters the atmosphere engines-first at Mach 3.5–5.0.

```mermaid
flowchart LR
    A["BBCO & Exoatmospheric Coast (Ullage RCS Attitude Hold)"] --> B["Supersonic Entry Mach 5 -> 1.3 (Grid Fins + Thermal Angle-of-Attack Limiter)"]
    B --> C["Transonic Region Mach 1.3 -> 0.8 (Gain-Scheduled Fin Inversion Blending)"]
    C --> D["Subsonic Glide & Wind Estimation (Online Wind Shear Observer + Energy Mgr)"]
    D --> E{"Catch Commit Gate Evaluation (Vehicle + Tower + FDO)"}
    E -->|"NO-GO / Timeout"| F["Divert Trajectory -> Offshore Soft Water Hover & Splashdown"]
    E -->|"ALL GO (Quorum Verified)"| G["Shift Target -> Tower Catch Corridor (13 -> 3 Engine Landing Burn)"]
    G --> H["Closed-Loop Mechazilla Catch & Instant Cutoff on Load Transfer"]
```

### 4.1 Grid Fin Control Allocator (3-Fin & 4-Fin Agnostic)
- **Generalized Pseudo-Inverse Allocation**: Rather than hard-coding 4-fin X-configuration mixing, the aero allocator computes roll, pitch, and yaw deflection commands dynamically from the Vehicle Manifest's fin Jacobian `J_fin(Mach, alpha, Q)`:
  - Handles 4-fin (Block 2) and 3-fin asymmetric 120°/custom layouts (Block 3) seamlessly.
  - Handles **single grid-fin jam/failure** by clamping the jammed fin's measured angle as a known disturbance torque and reallocating the remaining 2–3 fins + ullage RCS to cancel induced roll/yaw coupling.
- **Transonic Hinge-Moment & Authority Reversal**: Between Mach 1.2 and Mach 0.85, shock attachment across the lattice grid reverses local lift-curve slope and spikes actuator hinge torque. The software blends aero tables smoothly by Mach number and enforces motor-current torque saturation limits (`I_max`) so grid fin motors never trip over-current breakers.
- **Online Wind Profile Estimator**: Compares IMU-measured lateral specific force against the onboard aerodynamic drag/lift model to estimate instantaneous horizontal wind vectors `[w_N, w_E](h)` during descent, feeding live wind-corrected constraints into the terminal landing convex solver.

---

## 5. Terminal Landing Burn & Closed-Loop Mechazilla Catch

Executing a mid-air tower catch requires tight multi-stage propulsion throttling, sub-decimeter navigation, and synchronized vehicle-to-tower control.

### 5.1 Three-Phase Landing Burn Profile
1. **High-Deceleration Phase (13 Engines — ~1.2 km to ~250 m altitude)**:
   - Ignites 3 Center + 10 Mid engines using tank head pressure + autogenous pressurization.
   - Real-time **Sequential Convex Programming (SCP)** guidance solves optimal thrust magnitude and vector profile at 10–20 Hz (interpolated at 200 Hz) to zero downrange/crossrange error while obeying structural tilt (`< 18°`) and glide-slope constraints.
2. **Precision Approach Phase (3 Center Engines — ~250 m to ~40 m)**:
   - Shuts down the 10 mid-ring engines smoothly, transitioning to the **3 Center TVC engines** where total thrust-to-weight approaches `~1.05–1.35`, enabling controlled low-vertical-speed descent (`5 m/s -> 0.5 m/s`) and fine lateral translation into the open Mechazilla chopsticks.
   - Grid fins remain active for roll alignment down to low airspeed (`< 20 m/s`), transitioning smoothly to differential TVC roll control on the 3 center engines.
3. **Final Capture & Cutoff (`< 40 m` to Catch Pin Contact)**:
   - **Roll Synchronization**: Booster holds roll angle within **`±0.5°`** of the tower's catch-arm plane so the reinforced lift pins slide cleanly above the chopstick catch rails.
   - **Relative Navigation Fusion**: Fuses Booster RTK-GNSS/INS with **100 Hz Tower-to-Booster Catch Guidance Frames** (derived from Tower optical/lidar/radar trackers viewing Booster retroreflectors + high-precision UWB/RF ranging), achieving `< 5 cm` relative position accuracy inside the tower envelope.
   - **Arm Closure & Cutoff Handshake**:
     - As Booster enters the vertical capture window (`z_rel < 2.0 m`, `v_z ∈ [-1.0, -0.1] m/s`, lateral error `< 0.15 m`, tilt `< 1.5°`), Tower initiates synchronized chopstick arm closure along the pre-programmed contact trajectory.
     - Booster transitions to **soft-contact vertical velocity damping** (`v_z -> -0.3 m/s`).
     - Upon dual-confirmed contact (`Tower Load-Cell Contact Flag` AND/OR Booster vertical deceleration spike / pin proximity switch), TMR 2-of-3 vote commands **immediate 3-engine cutoff (`Raptor_Cutoff`)** and initiates post-catch safing (tank venting, battery isolation, safing telemetry).

### 5.2 Catch Commit Gate (Automated Go/No-Go Matrix)

Between `T_catch - 60 s` and the final **Commit Deadline (`T_catch - 18 s`, prior to 13-engine landing ignition)**, the Booster executes a strict quorum check across 4 independent domains. Any single `NO_GO` forces an immediate, irreversible lock onto `SAFE_DIVERT_TARGET`:

| Gate Domain | Mandatory Go Conditions | Authority |
| :--- | :--- | :--- |
| **Booster Flight Compute & Nav** | `>= 2` FC strings healthy & synchronized; ESKF position covariance `< 1.5 m (3σ)`; dual GNSS/RTK lock healthy | Autonomous (Booster FSW) |
| **Booster Propulsion & Propellant** | `>= 12/13` inner engines healthy & chill-ready; `3/3` center engines healthy; LOX/LCH4 reserve `>= 115%` of worst-case catch budget | Autonomous (Booster FSW) |
| **Mechazilla Stage 0 Tower** | Chopstick arms positioned at catch height & armed; hydraulic/electric drives nominal; tower optical/radar lock acquired; tower wind `< limit` | Autonomous (Tower Controller) |
| **Flight Director (FDO) Arming** | Explicit cryptographically signed `CATCH_ARMED` enable bit received from MCC (default is `DISARMED` = offshore divert) | Human-in-the-Loop Enable |

> [!TIP]
> **Fail-Safe Default**: If RF communication with Stage 0 or Mission Control drops before the Commit Deadline, the `CATCH_ARMED` latch expires automatically and the Booster executes a safe offshore soft water hover and splashdown — protecting the $100M+ launch tower from a degraded vehicle.
