# 05 — Guidance, Navigation, Control (GNC) & Raptor 3 Propulsion Control

This document specifies the mathematical and software architecture of Starship's **Guidance, Navigation, and Control (GNC)** pipeline and the embedded **Raptor 3 Engine Control Unit (ECU)** architecture across both Super Heavy Booster and Upper Stage Ship.

---

## 1. End-to-End GNC & Propulsion Signal Flow

```mermaid
flowchart LR
    subgraph Sensors["Redundant Sensor Layer (200-400 Hz)"]
        IMU["3x IMUs"]
        GNSS["3x RTK-GNSS"]
        AIR["Baro / Radar / Drag Est"]
        TWR["100 Hz Tower Optical/RF"]
        RPO["Star Trackers / Docking Lidar"]
    end

    subgraph Nav["Navigation (200 Hz Prop / 50 Hz Update)"]
        VOTE["Sensor Parity Check & Lever-Arm Comp"]
        ESKF["21-State Multiplicative ESKF + Chi2 Gating"]
    end

    subgraph Guid["Guidance (1-20 Hz)"]
        ASC["Ascent: Q-Alpha Gravity Turn -> PEG"]
        ENT["Reentry: Predictor-Corrector NPC-EG"]
        LND["Landing/Catch: Real-Time SCP (GFOLD) + ZEM/ZEV Backup"]
    end

    subgraph Ctrl["Attitude, Flex & Control Allocation (50-200 Hz)"]
        ATT["Gain-Scheduled Attitude/Rate Controller"]
        FLEX["Propellant-Scheduled Bending Notch & Slosh Filters"]
        ALLOC["Constrained QP Control Allocator"]
    end

    subgraph Smart["Distributed Smart Controllers (1000-2000 Hz)"]
        ECU["Raptor 3 ECUs (FFSC P_c & O/F MIMO Loops + EHM)"]
        TVC["TVC Gimbal FOC Drives"]
        AERO["Grid Fin / 4-Flap FOC Drives"]
        RCS["Ullage / Hot-Gas RCS PWM"]
    end

    Sensors --> VOTE --> ESKF
    ESKF --> Guid
    ESKF --> ATT
    Guid --> ATT --> FLEX --> ALLOC
    ALLOC --> ECU
    ALLOC --> TVC
    ALLOC --> AERO
    ALLOC --> RCS
    ECU -.->|"Active Capability Matrix B_thrust"| ALLOC
    AERO -.->|"Hinge Thermal/Torque Limits"| ALLOC
```

---

## 2. Navigation: 21-State Multiplicative Error-State Kalman Filter (ESKF)

Starship runs a **Multiplicative Error-State Kalman Filter (MEKF/ESKF)** separating high-rate nonlinear strapdown kinematics (**200 Hz**) from covariance propagation and measurement updates (**50 Hz**).

### 2.1 State Vector Definition
The nominal state maintains position $p \in \mathbb{R}^3$ (ECEF), velocity $v \in \mathbb{R}^3$, attitude quaternion $q \in \mathbb{H}$, accelerometer bias $b_a \in \mathbb{R}^3$, gyro bias $b_g \in \mathbb{R}^3$, local horizontal wind vector $w = [w_N, w_E]^T$, altimeter bias $b_h$, and aerodynamic drag scale factor $c_D$:

$$\delta x = \begin{bmatrix} \delta p & \delta v & \delta \theta & \delta b_a & \delta b_g & \delta w & \delta b_h & \delta c_D \end{bmatrix}^T \in \mathbb{R}^{21}$$

### 2.2 Sensor Fusion & Outlier Rejection
1. **Triple-IMU Parity Space (200 Hz)**: Before strapdown integration, the three IMUs are transformed from their mounting frames to the vehicle Center of Gravity (compensating for lever-arm $\omega \times (\omega \times r) + \dot{\omega} \times r$ accelerations). A parity-vector residual test isolates any single drifting or vibrating IMU within 1 frame (5 ms).
2. **Mahalanobis Innovation Gating (50 Hz)**: Every external measurement $z_k$ is validated via its normalized innovation squared:
   $$d^2 = (z_k - h(\hat{x}))^T S_k^{-1} (z_k - h(\hat{x})) \le \chi^2_{m, 0.999}$$
   Measurements exceeding the threshold (e.g., multipath GNSS bounce near the launch tower or post-blackout RF glitches) are rejected cleanly without corrupting the state estimate.
3. **Regime-Specific Aiding Sensors**:
   - **Ascent & Boostback**: Triple multi-band GNSS (L1/L2/L5) + barometric altitude during lower atmosphere.
   - **Hypersonic Reentry Plasma Blackout (Ship)**: IMU-only propagation aided by **aerodynamic drag-density pseudo-measurements** (`|a_measured| -> atmospheric density -> altitude bound`) plus dorsal Starlink Doppler/timing fixes when available.
   - **Orbital Rendezvous (Ship)**: Star trackers (arcsecond inertial attitude) + scanning Lidar & optical fiducial cameras feeding a dedicated 12-state Relative Pose ESKF.
   - **Terminal Tower Catch (Booster & Ship)**: Dual-frequency RTK-GNSS fused with **100 Hz Stage 0 Tower Optical/Radar Relative Pose** frames (timestamp-compensated via PTPv2 epoch for RF flight time), achieving `< 5 cm` 3σ relative accuracy in the catch box.

---

## 3. Multi-Regime Guidance Algorithms

### 3.1 Powered Ascent: Load-Relief Gravity Turn -> Powered Explicit Guidance (PEG)
- **Atmospheric Phase (`0 km` to `~35 km`)**: Follows an open-loop wind-biased pitch/yaw profile uploaded in the final `T-30 min` wind I-Load, augmented by closed-loop **Q-alpha load relief** steering directly into unexpected wind gusts to maintain $|Q \cdot \alpha| < (Q\alpha)_{\text{struct\_max}}$ around Max-Q.
- **Exo-Atmospheric Phase (Booster late ascent & Ship orbital insertion)**: Switches to closed-loop **Powered Explicit Guidance (PEG)** executing at 10 Hz. PEG analytically computes the fuel-optimal linear-tangent thrust steering law $\hat{u}(t) = \hat{\lambda} + \dot{\hat{\lambda}}(t - t_0)$ and exact time-to-go $T_{\text{go}}$ to hit target orbital radius, radial velocity, angular momentum, and inclination — automatically adapting to engine-out thrust reductions or atmospheric dispersion.

### 3.2 Ship Hypersonic Reentry: Numerical Predictor-Corrector (NPC-EG)
- Propagates a fast 3-DoF aerodynamic trajectory from current ESKF state to the Terminal Area Energy Management (TAEM) entry point (`Mach 1.5, 25 km`) at 2 Hz.
- Iteratively solves (via bounded secant/Newton root finding, max 6 iterations) for the bank angle magnitude $|\sigma|$ that zeroes downrange error while strictly clamping $|\sigma|$ inside the **thermal heat-rate ceiling** ($\dot{q} \le \dot{q}_{\max}$), **structural load limit** ($n \le n_{\max}$), and **skip-out floor**.
- Triggers crisp **bank reversals** (`+σ <-> -σ`) when crossrange heading error exceeds an energy-dependent deadband corridor.

### 3.3 Terminal Pinpoint Landing & Catch: Real-Time Sequential Convex Programming (SCP / GFOLD)
Both Super Heavy and Ship require fuel-optimal, obstacle-avoiding pinpoint guidance with hard thrust and tilt limits. StarFSW runs an embedded, statically allocated **Lossless Convexification / Sequential Convex Programming (SCP)** solver (evolved from JPL/SpaceX GFOLD heritage):

- **Optimization Formulation (Solved over $N = 30$ discretized nodes)**:
  $$\min_{u_k, \Gamma_k, t_f} \sum_{k=0}^{N-1} \Gamma_k \Delta t + w_{\text{smooth}} \sum \|u_{k+1} - u_k\|^2$$
  subject to:
  - 3-DoF mass-depleting translational dynamics (linearized around previous SCP iterate with trust-region radius $\Delta_{\text{tr}}$),
  - **Lossless Thrust Bounds**: $\|u_k\|_2 \le \Gamma_k$ and $T_{\min}/m_k \le \Gamma_k \le T_{\max}/m_k$,
  - **Pointing / Tilt Limit**: $\hat{e}_z^T u_k \ge \Gamma_k \cos(\theta_{\max})$ (e.g., $\theta_{\max} = 18^\circ$ during approach, tightening to $2^\circ$ inside catch box),
  - **Tower Collision-Avoidance Glideslope Cone**: Keeps vehicle clear of Mechazilla tower truss structure until aligned at the horizontal catch-arm capture slot,
  - **Terminal State Constraints**: $p(t_f) = p_{\text{catch}}$, $v(t_f) = [0, 0, -0.3]^T \text{ m/s}$.
- **Deterministic Real-Time Execution**:
  - Custom zero-heap C++20 Second-Order Cone Program (SOCP) solver warm-started from the previous 20 Hz solution.
  - Strictly capped at **12 iterations / 6.0 ms WCET** (runs asynchronously split across 2 minor frames or dedicated 50 Hz guidance slot; optimal trajectory interpolated smoothly at 200 Hz).
- **Zero-Failure Analytical Fallback (`ZEM/ZEV`)**:
  - If the SCP solver ever reports `INFEASIBLE` or fails to converge within WCET, Guidance seamlessly switches within 1 frame to an analytical **Zero-Effort-Miss / Zero-Effort-Velocity (ZEM/ZEV)** closed-form guidance law targeting the safest feasible touchdown/divert point.

---

## 4. Attitude Control, Structural Flex & Constrained Allocation

### 4.1 Propellant-Scheduled Bending & Slosh Stabilization
Because Starship and Super Heavy are massive thin-walled stainless-steel cylinders where > 90% of liftoff mass is liquid propellant:
- First and second structural bending modes shift from `~1.8 Hz` (full stack) to `~5.5 Hz` (nearly empty).
- Main tank liquid slosh modes sit around `0.35–0.85 Hz` and can couple destructively with TVC loops if unattenuated.
- The 200 Hz attitude controller applies **cascaded biquad notch and phase-stabilization filters** whose center frequencies and damping ratios are continuously interpolated from real-time propellant mass estimates (derived from integrated flow rate + tank level sensors).

### 4.2 Constrained Control Allocator
At 50–200 Hz, the control allocator maps the desired body-frame force and moment vector $\tau_{\text{cmd}} = [F_z, M_x, M_y, M_z]^T$ into physical actuator commands $u_{\text{act}}$ (up to 33 engine throttles + 26 TVC gimbal axes + 3–4 grid fins on Booster; 6 throttles + 6 TVC axes + 4 flaps + RCS on Ship) by solving a small, bounded **Weighted Quadratic Program**:

$$\min_{u_{\text{act}}} \left\| W_\tau (B(t) u_{\text{act}} - \tau_{\text{cmd}}) \right\|_2^2 + \left\| W_u (u_{\text{act}} - u_{\text{pref}}) \right\|_2^2$$
$$\text{s.t.} \quad u_{\min}(t) \le u_{\text{act}} \le u_{\max}(t), \quad |u_{\text{act}} - u_{\text{prev}}| \le \dot{u}_{\max} \Delta t$$

- **Instantaneous Reconfiguration**: If an engine fails, a TVC actuator jams, or a Ship flap hinge overheats, FDIR simply tightens that channel's dynamic bounds $[u_{\min}(t), u_{\max}(t)]$ and raises its cost weight in $W_u$. The allocator automatically redistributes authority across every remaining healthy effector on the very next frame — with zero special-case branching logic!

---

## 5. Raptor 3 Engine Control Unit (ECU) & Health Management

Each **Raptor 3** engine integrates its hardened dual-lockstep ECU, harnesses, and high-pressure sensors directly onto the engine body, turning each engine into an autonomous smart subsystem.

### 5.1 Full-Flow Staged Combustion (FFSC) Inner Control Loops (1–2 kHz)
Raptor 3 burns fuel-rich methane/LOX in the **Fuel Preburner** (driving the LCH4 turbopump) and oxygen-rich LOX/methane in the **Oxygen Preburner** (driving the LOX turbopump), feeding hot gasified propellants into a `~300–350 bar` main combustion chamber.
- **Tightly Coupled MIMO Control**: Changing either preburner valve changes chamber backpressure, which alters the pressure drop across the *other* turbopump. Each ECU runs a **1000–2000 Hz gain-scheduled MIMO linear-quadratic / feedforward-feedback controller** manipulating 4 main electromechanical propellant valves (`FPV`, `OPV`, `MFV`, `MOV`) to independently track:
  1. Commanded thrust / chamber pressure $P_c$ (throttling smoothly from `~20%` deep throttle to `100%+`),
  2. Target main-chamber oxidizer-to-fuel mixture ratio `O/F ≈ 3.6` (keeping turbine inlet temperatures strictly below alloy melt limits).
- **Local Sequence Autonomy**: FSW issues high-level commands (`CHILL`, `SPIN_START`, `MAIN_STAGE(throttle_pct)`, `SAFE_SHUTDOWN`, `FAST_SHUTDOWN`). The ECU executes microsecond-precise valve timing ramps, torch/spark igniter firing, startup surge avoidance, and post-shutdown inert purge locally — eliminating bus latency risk during ignition transients.

### 5.2 Engine Health Management (EHM) & Phase-Aware Redlines
Each ECU continuously evaluates high-rate health redlines (`2000 Hz` ADC + `10 kHz` turbopump accelerometer FFT):

| Redline Category | Threshold Basis | Pre-Liftoff / Early Ascent Action | Terminal Landing / Flip Action |
| :--- | :--- | :--- | :--- |
| **Catastrophic Hardware** (Turbopump overspeed, severe casing vibration, preburner runaway temp) | Hard physical survival limit | Immediate ECU autonomous `FAST_SHUTDOWN` (`< 15 ms`) | Immediate `FAST_SHUTDOWN` (prevent uncontained explosion destroying adjacent engines) |
| **Performance / Thermal Margin** (Chamber pressure low, elevated bearing temp, mild O/F drift) | Soft margin limit | ECU requests derate or controlled `SAFE_SHUTDOWN` | **Redline Inhibited / Run-to-Completion** during final 10 s of landing if engine is required for survival (reusability sacrificed to save vehicle & tower) |
| **Sensor Fault** (Single open/shorted thermocouple or pressure transducer) | Dual-sensor disagreement / analytical redundancy model | Switch to analytic observer estimate; hold liftoff if on pad | Switch seamlessly to model-based virtual sensor; continue burn |
