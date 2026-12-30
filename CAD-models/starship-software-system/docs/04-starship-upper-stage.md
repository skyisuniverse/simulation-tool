# 04 — Starship Upper Stage (Ship / Stage 2) Software Architecture

The **Starship Upper Stage (Ship)** must function simultaneously as a high-energy orbital upper stage, a long-duration autonomous spacecraft capable of orbital rendezvous and cryogenic propellant transfer, a hypersonic lifting-body reentry glider flying through an ionized plasma sheath, and a vertical-landing/tower-caught rocket performing a dramatic terminal flip-and-burn maneuver.

---

## 1. Ship Hardware Abstraction & Multi-Regime Control Suite

Unlike Super Heavy (which operates exclusively within a ~7-minute suborbital boost-and-return envelope), Ship traverses **five drastically different physical control regimes**: (1) Coupled Ascent & Hot-Staging, (2) Vacuum Powered Ascent, (3) Orbital Microgravity & Docking, (4) Hypersonic/Subsonic Belly-Flop Aerodynamic Flight, and (5) Terminal Powered Flip & Precision Catch/Landing.

| Subsystem | Configuration | Software Interface | Control Loop Rate |
| :--- | :--- | :--- | :--- |
| **Sea-Level Raptors (`SL1–SL3`)** | 3× high-authority 2-axis TVC gimbal | 3 Raptor 3 ECUs + 3 dual-axis TVC drives | 200 Hz cmd / 1000–2000 Hz ECU |
| **Vacuum Raptors (`RVac1–RVac3`)** | 3× large-nozzle vacuum-optimized engines (fixed or limited gimbal) | 3 Raptor 3 ECUs | 200 Hz cmd / 1000–2000 Hz ECU |
| **Aerodynamic Flaps (`FL_FWD_L/R`, `FL_AFT_L/R`)** | 4× electric-actuated flaps (2 forward canards, 2 aft flaps) powered by HV battery packs | 4× Dual-redundant SiC motor controllers (MVS voted) | 200 Hz angle cmd / 1000 Hz FOC servo |
| **Orbital / Reentry RCS** | Distributed hot-gas (methalox ullage) / cold-gas thruster pods | Redundant solenoid RIOs + PWM pulse modulator | 50–100 Hz minimum-impulse-bit |
| **Main & Header Tank System** | Main LOX/LCH4 tanks + insulated Nose LOX Header + Mid LCH4 Header | 8× Propellant & Cryo RIOs + tank-isolation valves | 50 Hz pressure, boil-off & feed control |
| **Thermal Protection Instrumentation** | Windward TPS surface & flap-hinge thermocouple arrays + hinge torque sensors | Thermal RIOs | 10–20 Hz health monitoring |
| **Orbital Rendezvous & Cryo Transfer** | Star trackers, optical docking cameras, scanning Lidar, QD cryo transfer ports | Mission Payload / Rendezvous Domain | 10–20 Hz relative nav & docking |
| **Comms Suite** | Dorsal Starlink phased-array terminals (plasma-wake positioned) + S-band + Catch RF | Isolated Comms Processor + FSW Crypto Gate | Continuous telemetry / 100 Hz catch sync |

---

## 2. Hot-Staging Ignition & Orbital Ascent (SECO)

1. **Pre-Ignition Chill & Spin-Up**: Beginning ~15 seconds before staging, Ship chills all 6 Raptors via main tank bleed circuits while passively riding Booster ascent (Ship FCs verify inertial attitude agreement against Booster FCs across the umbilical bridge).
2. **Staged Hot-Ignition Sequence**:
   - Upon receiving Booster's dual-confirmed `BOOSTER_HOTSTAGE_READY` (digital + hardwired discrete), Ship TMR computers vote `HOT_STAGE_IGNITE`.
   - **Stage A (`T_sep - 0.8 s`)**: Ignite 3 Sea-Level Raptors (`SL1–SL3`) first to establish stable core plume flow through the vented hot-staging ring.
   - **Stage B (`T_sep - 0.4 s`)**: Ignite 3 Vacuum Raptors (`RVac1–RVac3`) once `SL1–SL3` chamber pressures cross ignition threshold.
   - **Separation Commit (`T_sep`)**: Once `>= 5/6` Ship engines report nominal main-stage thrust, Ship asserts `SHIP_IGNITION_COMMIT` -> separation clamps release -> Ship pulls cleanly away from Booster.
3. **Closed-Loop Ascent Guidance (PEG)**:
   - Runs **Powered Explicit Guidance (PEG)** at 10–20 Hz to steer to the exact target orbital insertion vector `(r_target, v_target, h_target)`.
   - **Engine-Out Resilience**: If one RVac or one SL Raptor shuts down mid-ascent, the 3 gimbaled SL Raptors (or remaining 2 SL Raptors) trim the asymmetric thrust offset while PEG dynamically extends burn duration. If multiple engines fail early, the Mission Executive selects either an **Abort-to-Orbit (ATO)** (lower safe parking orbit) or **Controlled Ocean Splashdown Abort** well clear of populated landmasses.
   - **SECO Sequence**: Shuts down RVac engines first near target velocity, then uses throttled SL Raptors for precision vernier cutoff (`< 0.2 m/s` insertion velocity error).

---

## 3. Main vs. Header Tank Propellant Management & Orbital Ops

Managing cryogenic liquid oxygen (LOX) and liquid methane (LCH4) across zero-g coast, atmospheric reentry, and a 90° terminal flip is one of Starship's hardest software challenges.

### 3.1 Main & Header Tank Architecture
- **Isolation Invariant**: During ascent, the **LOX Header Tank** (located in the nose cone for hypersonic center-of-mass trim) and **LCH4 Header Tank** remain strictly isolated and 100% full/subcooled. Main tanks feed ascent and orbital maneuvering burns.
- **Zero-G Ullage Settling (`SETTLE_PROPELLANT`)**: Before any in-space Raptor ignition (deorbit burn, orbital plane change, or depot transfer):
  1. Ship fires axial ullage thrusters to impart a sustained `0.005–0.015 g` axial acceleration for 10–25 seconds.
  2. Propellant liquid-vapor interface sensors (capacitance / optical point sensors at the sump inlet) must confirm **100% liquid immersion** (no gas bubbles/cavitation risk) before ECU pre-valves open.
  3. Autogenous pressurization valves regulate tank ullage pressure to guarantee Net Positive Suction Head (NPSH) for the Raptor turbopumps.
- **Orbital Ship-to-Ship Propellant Transfer (Tanker <-> Depot/Mission Ship)**:
  - **Rendezvous & Proximity Operations (RPO)**: Star trackers + optical cameras + scanning Lidar feed a Relative ESKF (`< 2 cm` range accuracy, `< 0.2°` attitude alignment) driving 6-DoF cold/hot-gas RCS approach to dorsal/side docking ports.
  - **Coupled Cryo Transfer Controller**: Once mechanically latched and leak-checked (pressure-decay test), the coupled pair fires continuous micro-acceleration settling thrusters (`~10^-3 g`), establishes a slight positive pressure differential from Tanker to Receiver (`ΔP ≈ 0.5–1.5 bar`), monitors mass-flow meters & boil-off vent valves, and executes an automated emergency quick-disconnect undock if pressure spikes or structural loads exceed bounds.

---

## 4. Hypersonic Reentry & Plasma-Tolerant Control

After executing its deorbit burn (via 1–3 SL Raptors), Ship pitches to a **`~60°–70°` angle of attack** presenting its ceramic heat-shielded windward belly to the Mach 25+ hypersonic flow.

### 4.1 Thermal Corridor & Bank-Angle Guidance
- **Entry Interface (`120 km` altitude)**: Attitude transitions smoothly from pure RCS control to **blended RCS + 4-Flap aerodynamic trim** as dynamic pressure (`Q`) rises past `50 Pa`.
- **Entry Guidance Algorithm**: Uses a **Numerical Predictor-Corrector Entry Guidance (NPC-EG)** loop running at 1–5 Hz (propagating a fast 3-DoF aerodynamic trajectory forward to the Terminal Area Energy Management [TAEM] interface) to command **bank angle magnitude `|σ|` and bank reversals**:
  - Increasing bank angle reduces vertical lift, dropping Ship deeper into denser air to burn off excess range (bounded by **peak heat-flux limit `q_dot_max`** and **peak g-load limit `n_max`**).
  - Decreasing bank angle lofts Ship higher to extend range (bounded by **equilibrium glide / skip-out limit**).
  - Bank reversals (rolling left <-> right while preserving high angle of attack) keep crossrange error centered on the landing site.

### 4.2 Plasma Blackout & Sensor Fusion Resilience
- Between ~85 km and ~45 km altitude, ionized shock-layer plasma blocks GNSS RF reception.
- **Navigation Continuity**: Triple-redundant tactical/nav-grade IMUs propagate state at 200 Hz, bounded by **aerodynamic drag-derived altitude/density pseudo-measurements** (comparing measured deceleration `|a_aero|` against the onboard atmospheric density model `ρ(h)`) and dorsal Starlink Doppler/timing measurements when available through the leeward plasma wake.
- Upon plasma exit (`~Mach 5–6`), GNSS solutions pass strict **Mahalanobis innovation gating** before smoothly fusing back into the ESKF without step-jumps in guidance commands.

### 4.3 Flap Thermal & Hinge-Protection FDIR
- Forward and aft flap hinges endure intense local plasma heating. Flight software continuously monitors **hinge thermocouple rates (`dT/dt`)**, **motor inverter temperatures**, and **deflection tracking lag / motor current spikes**.
- If any flap exhibits partial thermal degradation or reduced torque headroom:
  - The control allocator dynamically **re-weights** that flap's penalty cost in the real-time quadratic program (QP), reducing its movement amplitude and transferring pitch/roll/yaw authority to the remaining three healthy flaps + hot-gas RCS.

---

## 5. Subsonic Belly-Flop & 4-Flap Control Allocation

Once subsonic (`< Mach 0.8`, ~15–20 km altitude), Ship settles into its signature stable horizontal **belly-flop** glide (`v_vertical ≈ 65–80 m/s`), using all 4 flaps like a skydiver's limbs:

| Desired Moment | Forward Left (`FL`) | Forward Right (`FR`) | Aft Left (`AL`) | Aft Right (`AR`) | Physical Mechanism |
| :--- | :---: | :---: | :---: | :---: | :--- |
| **Pitch Nose-Up (`+M_y`)** | Extend (`+δ`) | Extend (`+δ`) | Fold (`-δ`) | Fold (`-δ`) | Increases drag forward of CG, reduces drag aft |
| **Pitch Nose-Down (`-M_y`)** | Fold (`-δ`) | Fold (`-δ`) | Extend (`+δ`) | Extend (`+δ`) | Increases drag aft of CG, reduces drag forward |
| **Roll Right (`+M_x`)** | Fold (`-δ`) | Extend (`+δ`) | Fold (`-δ`) | Extend (`+δ`) | Asymmetric lift/drag across port vs. starboard |
| **Yaw Right (`+M_z`)** | Extend (`+δ`) | Fold (`-δ`) | Fold (`-δ`) | Extend (`+δ`) | Differential dihedral/drag torque coupling |

All 4 flaps operate around a **nominal ~45°–55° mid-travel bias** so every surface can both increase and decrease drag smoothly without hitting mechanical end-stops (`0°` flush to `90°` full-out).

---

## 6. Terminal Flip-and-Burn & Catch / Planetary Landing

The final 20 seconds of Ship flight execute one of the highest-authority transient maneuvers in aerospace engineering: transitioning from horizontal skydiving flight to vertical pinpoint hovering/catching.

```mermaid
sequenceDiagram
    participant EXEC as Ship Mission Executive
    participant PROP as Main/Header Prop Mgr
    participant AERO as 4-Flap Allocator
    participant GNC as SCP Landing Guidance & TVC
    participant TWR as Mechazilla Tower (If Catch)

    Note over EXEC,TWR: Altitude ~2.5 km (Subsonic Belly-Flop)
    EXEC->>PROP: Switch Isolation Valves (Main -> Header Tanks) + Pre-Pressurize
    PROP-->>EXEC: Header Tanks Pressurized & SL1-3 Chilled OK
    EXEC->>TWR: Evaluate Ship Catch Commit Gate (Quorum Check)
    TWR-->>EXEC: COMMIT_CATCH (or DIVERT -> Offshore Water Landing)

    Note over EXEC,TWR: Altitude ~1.0 - 1.5 km — Initiate Flip Maneuver
    EXEC->>GNC: Trigger FLIP_IGNITION (Ignite SL1, SL2, SL3)
    EXEC->>AERO: Command Max Nose-Up Assist (Fwd Flaps Out 85 deg, Aft Flaps In 5 deg)
    GNC->>GNC: Full-Authority TVC Pitch-Up Torque (~25-35 deg/s flip rate)

    Note over EXEC,TWR: Pitch passes 15 deg from Vertical (~3.5 s into flip)
    GNC->>GNC: Active TVC Rate Damping (Zero Overshoot) + Throttle Down 3 -> 2 -> 1 SL
    EXEC->>AERO: Stow All 4 Flaps Flush (Minimize Wind Gust Coupling)

    Note over EXEC,TWR: Altitude < 200 m — Precision Vertical Descent & Catch
    GNC->>TWR: 100 Hz Closed-Loop Relative Pose Sync (Roll +/- 0.5 deg, Lat < 0.15 m)
    TWR-->>EXEC: Chopsticks Closing & Load-Cell Contact Verified
    EXEC->>GNC: Instant SL Cutoff + Post-Landing Tank Safing
```

### 6.1 Critical Flip-and-Burn Software Safeguards
1. **Header-Tank Bubble Prevention**: During the high-g lateral-to-axial flip transition, slosh forces rotate `90°` inside the header tanks. Header tanks are kept completely full (`> 98%` liquid fill fraction) and pressurized by autogenous/high-pressure gas buffers to prevent ullage ingestion into Raptor turbopump inlets.
2. **Engine Redundancy During Flip**: Ship lights **all 3 Sea-Level Raptors** at flip initiation even though only 1–2 are needed for hover/touchdown. If one engine fails to ignite during flip startup, the remaining two healthy SL Raptors have ample thrust and gimbal authority to complete the flip and landing without loss of vehicle.
3. **Flap-to-TVC Smooth Handover**: While angular pitch exceeds `25°` from vertical, flaps provide massive free aerodynamic pitch-up torque; as Ship approaches vertical (`< 15°`), flaps smoothly stow flush against the fuselage so crosswind gusts near the Mechazilla tower cannot induce sudden aerodynamic disturbances.
4. **Dual Landing Mode Support**:
   - **Earth Recovery (Mechazilla Catch)**: Uses the exact same fail-safe **Offshore Divert -> Catch Commit Quorum -> 100 Hz Tower Sync** architecture as Super Heavy ([03-super-heavy-booster.md](03-super-heavy-booster.md)).
   - **Lunar / Martian Planetary Landing (Future Variant)**: Replaces Tower Catch Sync with onboard **Hazard Detection & Avoidance (HDA)** (scanning Lidar + terrain-relative optical navigation) selecting a rock-free, low-slope touchdown point and firing high-mounted landing thrusters (HLS variant) or main SL Raptors with deployable self-leveling landing legs.
