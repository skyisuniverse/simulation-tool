# 05 — GNC Sensors, Propulsion Control & Cryogenic Instrumentation

## 1. Guidance, Navigation & Control (GNC) Sensor Suite

Precision return-to-launch-site (RTLS) and **Mechazilla tower chopstick catch** require seamless sensor handoff across 8 orders of magnitude in dynamic environment—from 3.5 g Max-Q structural bending and Mach 25 hypersonic plasma blackout down to **< 10 cm lateral / < 5 cm vertical / < 0.3 m/s** terminal capture accuracy next to a 146 m steel tower.

### 1.1 Quad-Redundant Inertial Measurement Bench (Both Stages)
Mounted on a single CNC-machined, thermally stabilized **Invar/Al-6061 optical bench** bolted to the rigid forward ring frame inside the Avionics Bay to guarantee < 0.05 mrad inter-IMU alignment stability:

| Sensor | Qty / Stage | Performance Spec | Redundancy & Role |
| :--- | :---: | :--- | :--- |
| **Tactical Fiber-Optic Gyro (FOG) IMU** | 3 (`IMU-1/2/3`) | Bias stability: **0.05 °/hr**, ARW: **0.008 °/√hr**, Accel bias: **50 µg**, 1000 Hz output | Primary TMR inertial reference; skew-oriented tetrahedral/orthogonal mounting allows full 3-axis voting + single-axis failure isolation |
| **Dissimilar High-G MEMS IMU** | 1 (Fwd Bench) | Range: ±40 g / ±2000 °/s, Bias: 1 °/hr, 1000 Hz | Eliminates common-mode optical/fiber failure; survives extreme acoustic/pyro shock (> 1000 g SRS) |
| **Aft Structural Rate Gyros** | 2 (Booster Aft) | Range: ±500 °/s, 1000 Hz bandwidth | Measures first and second fuselage structural bending modes (~1.8 Hz, ~4.9 Hz) for active **flex-filter stabilization** |
| **Dual Star Trackers** *(Ship Only)* | 2 (Leeward Optical Bay) | Attitude accuracy: **5 arcsec (3σ)**, 10 Hz | Corrects orbital gyro drift during multi-orbit coast before deorbit burn & precision entry interface |

### 1.2 Navigation Fusion & Terminal Catch Sensors
- **Dual Multi-Constellation RTK GNSS (`B-GNSS` / `S-GNSS`)**:
  - Tracks GPS L1/L2/L5 + Galileo E1/E5a at 20 Hz with high-dynamics carrier tracking loops (up to 15 g / 25 g/s jerk).
  - Receives ground-based **Real-Time Kinematic (RTK) base-station corrections** uplinked from Starbase launch tower over Starlink/S-band during final approach, tightening absolute position accuracy to **2 cm RMS**.
  - On Ship, flush high-temperature ceramic patch antennas mount strictly on the **upper leeward skin** to survive Mach 25 reentry and re-acquire GPS satellites above 45 km altitude (Mach 6) as soon as leeward ionization subsides.
- **Dual 77 GHz W-Band FMCW Landing & Catch Doppler Radar**:
  - Mounted in recessed aft chine / leeward skirt radomes with 4-beam monopulse / MIMO phased aperture.
  - **Why 77 GHz W-Band?** Shorter wavelength ($\lambda = 3.9\text{ mm}$) penetrates clean methalox (CH4/LOX) exhaust plumes far better than optical wavelengths (zero soot opacity vs RP-1 kerosene!), provides direct unambiguous 3D velocity via Doppler shift ($\pm 0.02\text{ m/s}$), and achieves **+20.25 dB SNR margin at 1.5 km altitude** (verified in [`models/link_budget.py`](../models/link_budget.py)).
- **Dual 1550 nm Solid-State Catch Alignment LiDAR**:
  - Mounted adjacent to the forward catch-pin load frames; activates below 250 m altitude.
  - Tracks optical retro-reflector fiducials mounted along the Mechazilla chopstick arms and tower face at 50 Hz, directly closing the **relative vehicle-to-arm 6-DOF pose loop** to **< 1.5 cm** independent of GPS multipath near the steel tower!

---

## 2. GNC Control Loop & Navigation Architecture

```mermaid
flowchart LR
    subgraph SENS["MULTI-RATE SENSOR SUITE"]
        IMU["4× IMU (1000 Hz)"]
        GNSS["2× RTK GNSS (20 Hz)"]
        STAR["Star Trackers (10 Hz, Ship)"]
        RAD["2× 77 GHz Radar (100 Hz)"]
        LID["2× 1550 nm LiDAR (50 Hz)"]
    end

    EKF["Error-State EKF (200 Hz)<br/>Mahalanobis Chi-Square Outlier Rejection<br/>Zero-Latency IMU Strapdown Propagation"]
    GUID["Convex Powered-Descent Guidance (20 Hz)<br/>3-DOF/6-DOF Fuel-Optimal Catch Trajectory<br/>Real-Time Wind & Engine-Out Re-Planning"]
    CTRL["Attitude & Aero Control (200 Hz)<br/>Structural Bending Notch Filters<br/>Control Allocation: e-TVC + Grid Fins / Flaps"]
    INNER["Inner Actuator & Engine Loops (1000 Hz)<br/>13/3 e-TVC FOC · 4 Grid Fin / Flap Inverters<br/>33/6 Raptor ECU Closed-Loop Thrust"]

    IMU --> EKF
    GNSS --> EKF
    STAR --> EKF
    RAD --> EKF
    LID --> EKF
    EKF --> GUID --> CTRL --> INNER
    EKF --> CTRL
```

### 2.1 Control Allocation Across Flight Regimes
- **Booster Ascent (33 Raptors)**: 13 inner gimbaled engines provide pitch/yaw/roll authority via dual-axis e-TVC ($\pm 15^\circ$ gimbal, $60^\circ/\text{s}$ slew). If any outer boost engine shuts down early, the control allocator automatically trims opposite-quadrant thrust and biases inner gimbal trim within 15 ms.
- **Booster Reentry & Catch**: 4 electric grid fins command hypersonic/supersonic aerodynamic glide ($\pm 20^\circ$ deflection, up to 75 kW peak/fin), blending smoothly into 13-engine -> 3-engine e-TVC propulsive hover-translation directly onto the Mechazilla chopsticks.
- **Ship Belly-Flop & Flip**: From Entry Interface (120 km) to 1 km altitude, 4 electric flaps (2×65 kW forward, 2×110 kW aft) hold ~60°–70° angle-of-attack, modulating differential left/right and fore/aft deflection for roll/pitch/yaw trim. At ~600 m altitude, Ship executes the **flip maneuver**: forward flaps fold flush, aft flaps flare full-drag while 3 Sea-Level Raptors ignite at max gimbal deflection to swing the 52 m hull vertical in < 4 seconds, followed by 1–2 engine precision catch.

---

## 3. Distributed Raptor Engine Control Units (33 Booster + 6 Ship)

Each Raptor engine carries a dedicated, engine-mounted **Raptor Engine Control Unit (`RECU`)** bolted via tuned elastomer shock mounts to the cryogenic pump housing. Running closed-loop combustion control locally at **1,000 Hz** prevents main bus latency from destabilizing high-pressure (350+ bar) full-flow staged combustion (FFSC) turbomachinery.

### 3.1 Raptor ECU Functional Architecture
- **Compute Core**: Dual-core lockstep MCU (TI TMS570 / ARM Cortex-R52 class) + small flash FPGA for deterministic microsecond valve PWM and turbopump overspeed hardware trips.
- **Local Control Loops (1 kHz)**:
  - **Main Chamber Pressure ($P_c$) & Thrust Loop**: Modulates Oxygen-Rich Preburner (ORP) and Fuel-Rich Preburner (FRP) propellant control valves (PCVs) to track FCU throttle commands (20%–100% rated thrust).
  - **Mixture Ratio (O/F) & Shaft Speed Balancing**: Synchronizes LOX and CH4 turbopump RPMs to prevent preburner temperature spikes (> 900 K turbine inlet limit) and oxygen-rich burn-through.
  - **Autogenous Pressurization Tap Control**: Regulates hot gas bleed back to main LOX/CH4 tanks based on RIO tank-pressure feedback.
  - **Electric Spark/Torch Igniter Control**: Drives integrated dual-redundant spark igniters on the main chamber and both preburners (zero TEA-TEB pyrophoric fluid required!).
- **Autonomous Engine Redline Protection (Hardware-Assisted, < 2 ms Trip)**:
  - Overspeed (LOX/CH4 shaft RPM > redline), preburner over-temperature, combustion instability (high-frequency piezoelectric accelerometer RMS bandpass > limit), or chamber under-pressure after ignition triggers an immediate autonomous safe shutdown sequence and flags `ENGINE_OUT` to the TMR FCUs so thrust re-allocation occurs seamlessly.

---

## 4. Cryogenic Propellant, Structural & TPS Instrumentation

Distributed across **6 Booster RIOs** and **5 Ship RIOs** (using 24-bit Sigma-Delta ADCs with cold-junction compensation and intrinsic-safety current limiting for hazardous CH4/LOX atmospheres):

| Measurement Domain | Sensor Type & Count | Sampling Rate | Purpose |
| :--- | :--- | :---: | :--- |
| **Cryo Tank Ullage & Sump Pressure** | Dual-redundant cryogenic piezo-resistive PTs (4–6 per tank, 4–20 mA / ratiometric) | 200 Hz | Autogenous pressurization feedback, structural load relief, cavitation NPSH protection |
| **Propellant Level & Mass Gauging** | Differential pressure (dP) + coaxial capacitive cryo level probes + RF mass gauging (Ship headers) | 20 Hz | Real-time LOX/CH4 propellant remaining, zero-g settling verification, MECO cutoff |
| **Cryogenic Temperature** | 4-wire Platinum RTDs (PT1000) & Silicon Diodes (70–350 K) | 20 Hz | Raptor chill-down readiness, boil-off monitoring, subcooled propellant density calc |
| **TPS Heatshield Monitoring (Ship)** | 120× Type-K / Type-R shielded thermocouples behind stainless hull & flap hinge seals | 10 Hz | Reentry aerothermal soak-back monitoring, flap seal health, rapid reuse inspection |
| **Cryo Intrinsically Safe Barriers** | Galvanically isolated Zener/current-limited excitation (< 25 mW/channel inside CH4 zones) | Continuous | Prevents any sensor wiring fault from creating an ignition spark inside methane-rich spaces |
