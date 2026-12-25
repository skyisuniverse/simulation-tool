# Project CRYO-AUTON: Autonomous Starbase Starship Propellant Tank Farm
**Integrated Mechanical/Cryogenic, Humanoid Robotics & Multi-Agent AI Engineering Design Specification**

> **Site Envelope:** 104 m × 72 m × 33.2 m (1:1 parametric 3D CAD in `src/tank_farm_assembly.py`, 501 parts, 32 articulated joints, 0 interferences)
> **Design Basis Vehicle:** Starship V3 + Super Heavy Booster (~5,000 metric tons combined subcooled LOX/LCH4 propellant load, < 55 min orbital tanking window, multi-launch daily cadence)
> **Operational Paradigm:** Lights-out autonomous tank farm with **zero routine human presence** inside hazardous cryogenic/ATEX zones — operated by a 6-unit **CRYO-BOT Gen-3** cryo-hardened humanoid fleet, collaborative overhead gantry automation, and a hierarchical **6-Agent AI Swarm** strictly bounded by a hard-wired **IEC 61511 SIL-3 Safety Instrumented System (SIS)**.

---

## 1. Mission Requirements & Cryogenic Sizing Budget

Starship V3 + Super Heavy requires rapid loading of densified (subcooled) liquid oxygen ($\text{LOX}$ at $\approx 70\text{ K}$, density $\rho \approx 1{,}240\text{ kg/m}^3$) and subcooled liquid methane ($\text{LCH}_4$ at $\approx 95\text{ K}$, density $\rho \approx 445\text{ kg/m}^3$) at a nominal mixture ratio of $\text{O/F} \approx 3.6:1$ by mass.

| Parameter | LOX Sector (West) | LCH4 Sector (East) | LN2 / GN2 Utility | Design Margin / Notes |
| --- | --- | --- | --- | --- |
| **Vehicle Propellant Load** | ~3,900 t (~3,145 m³) | ~1,100 t (~2,470 m³) | Subcooling sink + purge | Covers Super Heavy (~3,650 t) + Ship (~1,350 t) |
| **Primary Vertical Storage** | 4 × 9.0 m × 25 m GSE Cryo-Shells | 4 × 9.0 m × 25 m GSE Cryo-Shells | 2 × 19 m Horizontal LN2 Bullets | ~4,600 m³ gross per propellant (~1.45–1.85× single-launch reserve + boil-off buffer) |
| **Horizontal Auxiliary Vessels** | 2 × 19 m LN2 Subcooler Bullets (3.8 m OD) | 2 × 19 m LCH4 Boil-Off Recondensers (3.8 m OD) | Closed-loop BOG recovery | Zero-loss standby boil-off reliquefaction & subcooler bath feed |
| **Target Subcooled Temp** | 69.5 – 71.0 K | 94.0 – 96.5 K | 77.4 K boiling bath (vacuum-pumped to 65 K for LOX) | Prevents cavitation, maximizes propellant density (+8–10%) |
| **Peak Transfer Flow Rate** | ~1,450 kg/s (~1.17 m³/s) | ~420 kg/s (~0.94 m³/s) | Continuous subcooling duty (~45 MW peak thermal) | Achieves full wet-dress / flight load in 45–50 minutes |
| **Cryogenic Pump Banks** | 2 Skids × 3 VFD Centrifugal Pumps (6 total, N+1) | 2 Skids × 3 VFD Centrifugal Pumps (6 total, N+1) | Redundant subcooler heat-exchanger vessels | Automated cavitation suppression via AI MPC + VFD torque loop |
| **Vaporization & Flare** | 2 × 6.4 m Finned Ambient Vaporizers | 1 × 6.4 m GCH4 Vaporizer + 32 m Derrick Flare | Autogenous tank pressurization & emergency detank | Knock-out drum prevents liquid methane carryover to flare tip |

---

## 2. Physical Site Architecture & Hazardous-Area Zoning

Designed in alignment with **NFPA 59A** (LNG/LCH4 facilities), **NFPA 55** (cryogenic fluids), and **NASA-STD-8719.16** (propellant safety):

```mermaid
flowchart TB
  subgraph NORTH["NORTH: OLM QUICK-DISCONNECT INTERFACE (+Y = +23m..+36m)"]
    OLM_LOX["LOX 600mm VJ Trunk (-6.5m)"]
    CAT["Elevated Humanoid Inspection Catwalk (Z = 4.32m)\n[CRYO-BOT-05 Patrol]"]
    OLM_LCH4["LCH4 600mm VJ Trunk (+6.5m)"]
  end

  subgraph WEST["WEST ZONE: OXIDIZER & SUBCOOLING (X < -2m)"]
    VAP_W["2x LOX/LN2 Ambient Vaporizers"]
    LOX_T["4x 9m Vertical LOX Cryo-Shells\n(Inside 1.4m Concrete Spill Dike)"]
    LN2_B["2x 19m Horizontal LN2 Bullets"]
    LOX_P["2x LOX Pump/Subcooler Skids\n+ Overhead Robotic Maintenance Gantry\n[CRYO-BOT-03 Thermal Scan]"]
    LOX_M["LOX Humanoid Valve Manifold\n[CRYO-BOT-01 Valve Override]"]
  end

  WALL["CENTRAL 9m REINFORCED CONCRETE\nBLAST-SEPARATION WALL (X = 0, L = 44m)"]

  subgraph EAST["EAST ZONE: LCH4 FUEL / ATEX CLASS I DIV 1 (X > +2m)"]
    LCH4_P["2x LCH4 Pump/Subcooler Skids"]
    LCH4_M["LCH4 Humanoid Valve Manifold\n[CRYO-BOT-02 Valve Override]"]
    LCH4_T["4x 9m Vertical LCH4 Cryo-Shells\n(Inside 1.4m Concrete Spill Dike)\n[CRYO-BOT-04 Tank Scan]"]
    LCH4_B["2x 19m LCH4 Recondenser Bullets"]
    VAP_E["GCH4 Vaporizer"]
    FLARE["32m Methane Derrick Flare Stack\n+ Knock-Out Drum (+46m, -26.5m)"]
  end

  subgraph SOUTH["SOUTH AUTOMATION & COMMAND SECTOR (Y = -24m..-33m)"]
    CORTEX["AI Cortex Bunker\n(GPU Agent Cluster + SIL-3 PLC Wall\n+ Starlink/Mesh Radome)"]
    DELUGE["Water Deluge & Cryo\nFire-Suppression Pump House"]
    BOTBAY["4-Stall Humanoid Bot-Bay\n(Inductive Charging + Warm-N2 Defrost\n+ Battery/Tool Swap) [CRYO-BOT-06]"]
  end

  LOX_T --> LOX_P --> OLM_LOX
  LN2_B --> LOX_P
  LOX_M --> LOX_P
  LCH4_T --> LCH4_P --> OLM_LCH4
  LCH4_B --> LCH4_P
  LCH4_M --> LCH4_P
  LCH4_B --> FLARE
  WEST -.-> WALL -.-> EAST
  CORTEX -.->|"Deterministic Fiber / SIL-3"| DELUGE
  CORTEX -.->|"5G/UWB Fleet Mesh"| BOTBAY
```

### Key Civil & Structural Separation Principles
1. **Oxidizer/Fuel Blast Isolation:** A 44 m long, 9.0 m tall buttressed reinforced-concrete blast wall (`central_blast_wall`) physically separates West LOX/LN2 from East LCH4. Vapor clouds, thermal radiation, and overpressure from an anomaly on one side are deflected away from the opposite propellant bank.
2. **Spill Containment Berms:** Both 4-tank vertical clusters sit inside dedicated 1.4 m high concrete catch basins (`lox_containment_berm`, `lch4_containment_berm`) sloped toward insulated cryogenic sumps with redundant float/RTD spill sensors.
3. **Human-Free Zone Discipline:** The entire pad north of `Y = -22 m` is a **Class I Div 1 (East)** / **Oxygen-Enriched Cryo Hazard (West)** lights-out zone. The South sector (`Y = -24 m .. -33 m`) places the blast-hardened AI Cortex Bunker, Deluge Pump House, and Humanoid Bot-Bay outside the primary containment dikes.
4. **4-Corner Multi-Spectral Perimeter Sensing:** Four 16 m corner sensor masts (`sensor_mast_1..4`) create overlapping 360° optical + LWIR thermal cryo-plume imaging, ultrasonic leak triangulation (40 kHz phased array), open-path Tunable Diode Laser Absorption Spectroscopy (TDLAS) methane curtains across every fence line, and sub-centimeter UWB + RTK-GNSS localization beacons for the humanoid fleet.

---

## 3. Cryo-Hardened Humanoid Fleet Architecture ("CRYO-BOT Gen-3")

Why humanoids instead of pure fixed automation? Fixed PLC valves and sensors handle 98% of nominal tanking, **but real cryogenic tank farms suffer frost-seized actuators, icing on flange bolts, loose sensor harnesses, sticky manual isolation handwheels, micro-leaks requiring targeted sniffer localization, and quick-disconnect seal swaps**. Humanoid robots reuse standard industrial valves, catwalks, stairs, and manual overrides without requiring bespoke robotics at every single fitting.

### 3.1 Hardware & Cryogenic / ATEX Hardening (`src/cryo_humanoid.py`)
| Subsystem | Engineering Specification |
| --- | --- |
| **Form Factor & Mass** | 1.85 m tall, 668 mm shoulder span, ~88 kg operational mass (solid CAD envelope: 668 × 564 × 1,850 mm, 21 parts, 5 articulated primary joints modeled in CAD) |
| **Hazardous Area Certification (ATEX / NEC)** | **Ex-p (Pressurized Enclosure)** for torso/head electronics + **Ex-d (Flameproof)** sealed brushless rotary actuators. Two dorsal teal high-pressure $\text{GN}_2$ purge bottles maintain +3.5 kPa positive nitrogen overpressure inside the chassis so flammable $\text{CH}_4$ vapor can **never** contact electronics or sparks. Automatic fault-safe power cutoff if internal $\Delta P < 1.0\text{ kPa}$. |
| **Thermal Protection** | Multi-layer Cryo-Kevlar & PTFE outer shell (`bot_armor`), gold Kapton/MLI thermal collar & joint bellows rated for direct $\text{LN}_2$/$\text{LOX}$ splash ($-196\,^\circ\text{C}$ / 77 K for 120 s) and sustained $-40\,^\circ\text{C}$ frost fog. Active resistive heating loops inside joints and battery pack maintain internal LiFePO4/solid-state cells at $+15\,^\circ\text{C}$. |
| **Power & Duty Cycle** | Hot-swappable 3.2 kWh heated dorsal battery pack (~3.5 hrs active patrol / 1.8 hrs heavy torque ops). Inductive charging pads + automated battery swap rail in the 4-stall **Bot-Bay** restore full charge in < 4 min (swap) or 25 min (inductive). |
| **Manipulation & Ergonomics** | Dual 7-DOF arms with harmonic-drive actuators, 6-axis wrist F/T sensors, peak 90 N·m continuous wrist torque (sufficient to break frost-locked 400 mm cryogenic valve handwheels seated at ergonomic `Z = 1,150 mm`), and interchangeable cryo-rated 3-finger dexterous hands / pneumatic torque-wrench end-effectors. |
| **Collaborative Heavy Lifting** | Payload limit per humanoid is 25 kg single-arm / 45 kg dual-arm. For cryo-pump or heavy valve body swaps (> 50 kg), the Fleet Planner pairs a humanoid with the **Articulated Overhead Maintenance Gantry** (`maintenance_gantry`, 15-ton capacity, `bridge_y` & `trolley_x` LinearJoints): the gantry holds mass while humanoids unbolt flanges and align gaskets. |
| **Onboard Perception** | Panoramic stereo RGB + LWIR FLIR cryo-thermal visor, chest solid-state 3D LiDAR + depth camera, dual side-mounted 40 kHz ultrasonic acoustic leak-sniffer pods, and handheld/wrist tunable methane micro-sniffer. |
| **Warm-N2 Defrost Airlock** | Stall 1 of `robot_bot_bay` includes a **Warm-$\text{GN}_2$ Defrost & Inerting Hood** that strips cryogenic frost/ice and flushes residual $\text{O}_2$ or $\text{CH}_4$ before the robot enters dry charging or tool-swap stalls. |

### 3.2 Deployed Fleet Roles (6 Active Units)
- **`CRYO-BOT-01` (LOX Valve Station):** Stationed on `lox_valve_manifold` deck (`Z = 220 mm`), performing torque-verified manual override / frost-break exercises on Valve #2 handwheel (`valve_operate` pose).
- **`CRYO-BOT-02` (LCH4 Valve Station):** Stationed on `lch4_valve_manifold` deck (ATEX Ex-p active purge mode), executing manual isolation verification on Valve #3 (`valve_operate` pose).
- **`CRYO-BOT-03` (LOX Pump & Gantry Collaborator):** Performing LWIR thermal & ultrasonic cavitation scan on `lox_pump_skid_1` suction manifold (`thermal_scan` pose), ready to rig `lox_maintenance_gantry`.
- **`CRYO-BOT-04` (LCH4 Tank Corridor Inspector):** Scanning vertical LCH4 tank lower instrumentation trees, relief piping, and spill-basin sumps (`thermal_scan` pose).
- **`CRYO-BOT-05` (OLM QD Bridge Patrol):** Patrolling the elevated `Z = 4.32 m` central inspection catwalk (`patrol` pose), verifying OLM Quick-Disconnect flanges, expansion joints, and purge couplings prior to T-0 tanking.
- **`CRYO-BOT-06` (Bot-Bay Standby / Charging):** Docked on Stall 2 inductive pad (`Z = 360 mm`, `charging` pose), topping up battery & dorsal $\text{GN}_2$ purge bottles as hot-standby reserve.

---

## 4. Hierarchical AI & Multi-Agent Control Architecture

**Core Engineering Rule:** *Never let an LLM or probabilistic AI agent directly bypass hard-wired cryogenic safety interlocks.*
Project CRYO-AUTON uses a **4-Tier Safety-Bounded Cyber-Physical Architecture** where probabilistic AI agents reason, optimize, predict, and choreograph — while deterministic formal verifiers and hard-wired IEC 61511 SIL-3 PLCs retain absolute physical veto authority.

```mermaid
flowchart TB
  subgraph L4["TIER 4: STRATEGIC ORCHESTRATION & LAUNCH CHOREOGRAPHY (1–10 s cadence)"]
    ORCH["Launch & Farm Orchestrator Agent\n(Countdown Timeline, Propellant Mass Allocation,\nTurnaround Planning, Human-on-the-Loop Escalation)"]
  end

  subgraph L3["TIER 3: SPECIALIZED DOMAIN AI AGENTS (100 ms – 1 s cadence, Cortex GPU Cluster)"]
    MPC["Cryo-Process MPC Agent\n(Physics-Informed Subcooling,\nBoil-Off Minimization, Pump VFD Curves)"]
    DIAG["Predictive Diagnostics Agent\n(Acoustic/Vibration Cavitation,\nFLIR Plume & TDLAS Micro-Leak Fusion)"]
    FLEET["Fleet Task-Allocation Agent\n(Multi-Robot Routing, ATEX Zone Gating,\nGantry-Humanoid Co-Scheduling)"]
    GUARD["Safety & Formal Verification Guardian\n(Digital Twin Pre-Execution Sim,\nNFPA/HAZOP Policy & Invariant Checker)"]
  end

  subgraph L2["TIER 2: EMBODIED ROBOTIC EXECUTION (10–50 ms onboard Jetson/Edge-AI)"]
    VLA["VLA Humanoid Skill Agents\n(Whole-Body Loco-Manipulation, Force-Guided\nValve Turning, Flange Inspection, Slip Recovery)"]
    GANTRY_CTL["Overhead Gantry Motion Controller\n(Collision-Free Trajectory & Anti-Sway)"]
  end

  subgraph L1["TIER 1: DETERMINISTIC SAFETY & REAL-TIME CONTROL (< 5 ms, Hardwired)"]
    PLC["Deterministic SCADA / Process PLC\n(PID Flow/Pressure Loops, Watchdogs)"]
    SIS["HARD-WIRED IEC 61511 SIL-3 SIS\n(Hardware Overpressure Trip, >20% LEL CH4 ESD,\nDeluge Activation, Ex-p Loss Cutoff)\nABSOLUTE PHYSICAL VETO"]
  end

  ORCH <--> MPC & DIAG & FLEET
  MPC & FLEET -->|"Proposed Action Plan"| GUARD
  DIAG -->|"Anomaly & Fault Graph"| ORCH & FLEET
  GUARD -->|"Verified Safe Commands"| PLC & VLA & GANTRY_CTL
  PLC --> SIS
  SIS -.->|"Hardware Trip / Safe State"| VLA & GANTRY_CTL & PLC
```

### 4.1 The 6 Specialized AI Agents (Running on Dual-Redundant Cortex Bunker GPU Nodes)

| Agent | Model / Paradigm | Inputs | Actions / Outputs | Hard Guardrails |
| --- | --- | --- | --- | --- |
| **1. Farm Orchestrator Agent** | Reasoning LLM + Hierarchical State Machine | Launch T-0 schedule, weather/wind vector, vehicle tanking telemetry, agent alerts | Sets farm mode (`STANDBY`, `CHILLDOWN`, `FAST_FILL`, `SUBCOOL_TRIM`, `DETANK`, `POST_LAUNCH_TURNAROUND`), resolves multi-agent conflicts | Cannot enter `FAST_FILL` without signed readiness tokens from Safety Guardian + SIL-3 PLC |
| **2. Cryo-Process MPC Agent** | Physics-Informed Neural Surrogate + Nonlinear Model Predictive Control (NMPC) | 1,200+ RTD/PT/flow/level sensors, LN2 bath vacuum pressure, pump VFD current | Continuous valve Cv setpoints, pump RPM ramps, LN2 subcooler bypass trims, zero-boil-off recondenser load balancing | Setpoints clamped within deterministic envelope; rate-of-change limited to prevent water-hammer / thermal shock |
| **3. Predictive Diagnostics Agent** | Multi-Modal Vision/Audio Transformer (FLIR + 40 kHz Acoustic + Vibration FFT + TDLAS) | 4 sensor masts, pump accelerometers, robot thermal/sniffer feeds | Classifies micro-leaks (ppm/s), frost-locked valve stems, bearing wear, pump cavitation onset; generates geolocalized fault tickets | High-confidence CH4 leak (>10% LEL) bypasses Orchestrator and alerts Fleet + SIL-3 directly |
| **4. Fleet Task-Allocation Agent** | Mixed-Integer Linear Program (MILP) + Multi-Agent RL Dispatcher | Fault tickets, robot SoC & $\text{GN}_2$ purge reserve, wind-drift exclusion polygons, gantry pose | Assigns optimal `CRYO-BOT` unit + tool attachment + collision-free path + Bot-Bay recharge/defrost rotation | Enforces minimum 15% $\text{GN}_2$ purge & 20% battery reserve to guarantee safe return to Bot-Bay |
| **5. Embodied VLA Humanoid Skill Agent** | Onboard Vision-Language-Action (VLA) + Whole-Body Impedance Control (200 Hz) | Stereo visor, chest LiDAR, wrist 6-axis F/T, joint encoders, AR fiducial markers on manifolds | Executes closed-loop physical skills: `approach_manifold`, `break_frost_handwheel`, `flange_sniffer_sweep`, `rig_gantry_hoist`, `dock_inductive_pad` | Local torque/force ceilings prevent shearing frozen valve stems; instant compliant freeze on comms loss or slip |
| **6. Safety & Formal Verification Guardian** | Formal Temporal Logic (STL) Checker + Fast Cryogenic Digital Twin | Every proposed process setpoint & robot trajectory before actuation | Simulates 60 s forward physics rollout (pressure spikes, vapor plume overlap, robot-equipment clearance); issues cryptographically signed execution token | **Zero-hallucination deterministic rule engine** blocks unsafe plans; never overrides Tier-1 SIL-3 hardware trips |

---

## 5. End-to-End Autonomous Concept of Operations (ConOps)

### 5.1 Nominal Cryogenic Tanking Sequence (T-02:00:00 → T-00:00:00)
1. **Pre-Chill Verification (T-02:00 → T-01:30):** `CRYO-BOT-05` walks the OLM catwalk verifying QD seals via FLIR/ultrasonic sweep; `CRYO-BOT-01/02` verify manual isolation valves are indexed to full-open/auto-ready using fiducial panels; Diagnostics Agent clears all 4 TDLAS perimeter beams.
2. **Line Chilldown & Subcooler Priming (T-01:30 → T-00:55):** Cryo-Process MPC Agent opens controlled bleed valves to chill the 600 mm vacuum-jacketed OLM trunks gently (limiting $\Delta T/\Delta t$ to prevent geysering and pipe-bowing) while vacuum-pumping the LN2 subcooler bath to 65 K.
3. **High-Flow Orbital Fast-Fill (T-00:55 → T-00:10):** All 4 pump skids ramp sequentially (up to 1,450 kg/s LOX, 420 kg/s LCH4). All humanoids withdraw to safe standoff perimeter or Bot-Bay during peak high-pressure flow unless dispatched for an anomaly.
4. **Subcooled Top-Off & Boil-Off Replenish (T-00:10 → T-00:00:40):** MPC Agent trims VFD speeds to hold Ship/Booster tanks at 100% subcooled density right up to OLM QD retract.
5. **Liftoff & Post-Launch Autonomous Turnaround (T+00:00 → T+00:45):** SIL-3 triggers blast-curtain & deluge readiness; after acoustic clear, 4 corner sensor masts + all 6 humanoids deploy on an automated post-launch structural, flange-leak, and debris inspection sweep while recondensers recover residual boil-off.

### 5.2 Autonomous Anomaly Remediation Drill (Example: LCH4 Valve #3 Micro-Leak + Frost-Locked Actuator)
1. **Detection (< 2 s):** SE Sensor Mast TDLAS laser detects +38 ppm·m methane plume drift; Diagnostics Agent cross-correlates 40 kHz ultrasonic bearing and LWIR cold-spot at `lch4_valve_manifold` Valve #3.
2. **Containment & Verification (< 5 s):** Safety Guardian validates rerouting flow through Pump Skid #1 bypass header via Cryo-Process MPC while isolating Valve #3 pneumatic line. Pneumatic actuator reports stem stall (ice lock).
3. **Humanoid Dispatch (< 15 s):** Fleet Planner checks wind vector (clear upwind approach from South), confirms `CRYO-BOT-02` Ex-p $\text{GN}_2$ positive pressure at +3.6 kPa and battery 84%, and dispatches it onto the LCH4 manifold deck.
4. **Physical Intervention (< 90 s):** `CRYO-BOT-02` locks onto the manifold cyan fiducial display, grips the orange 400 mm Valve #3 handwheel (`valve_operate` pose), applies pulsed impedance micro-torque (45 → 75 N·m) to fracture external stem ice without exceeding stem shear limit, seats the manual isolation valve, and performs a 15-second close-range sniffer verification confirming leak drop to < 2 ppm.
5. **Decontamination & Logging:** `CRYO-BOT-02` returns to Bot-Bay Stall 1 for a 3-minute Warm-$\text{GN}_2$ defrost purge, logs the event to the digital twin, and schedules a post-launch seal cartridge swap.

---

## 6. Failure Modes, Effects & Safety Mitigations (FMEA Summary)

| Failure Mode | Potential Consequence | Automated Detection | Hardware / Multi-Agent Mitigation |
| --- | --- | --- | --- |
| **AI Cortex Bunker GPU / Agent Crash** | Loss of AI optimization & fleet planning | PLC hardware heartbeat watchdog (500 ms) | Tier-1 PLC seamlessly holds safe-state PID pressure control; robots freeze compliant & return to Bot-Bay on local onboard autonomy |
| **Methane Vapor Cloud > 20% LEL** | Explosion hazard in East Zone | Hard-wired catalytic/IR point detectors + TDLAS masts | **SIL-3 Hardwired Trip:** Instant ESD valve closure, flare stack emergency blowdown, water deluge curtain activation, automatic Ex-p robot egress |
| **Humanoid Ex-p $\text{GN}_2$ Pressure Drop in LCH4 Zone** | Loss of ignition protection inside robot chassis | Dual onboard differential pressure switches (< 1.5 kPa) | Hardware relay instantly cuts non-essential high-voltage loads, switches to sealed Ex-i limp-home drive, routes straight out of Class I Div 1 boundary |
| **Cryo-Pump Cavitation / Bearing Failure** | Impeller seizure or seal rupture | 10 kHz piezo accelerometer + acoustic Diagnostics Agent | MPC Agent ramps down affected pump VFD and shifts load to N+1 standby pump in < 1 s; Fleet Planner schedules gantry + humanoid swap post-launch |
| **Cyber Intrusion / Malicious Agent Prompt** | Unauthorized valve sequencing | Air-gapped OT network + cryptographic token signing | Tier-1 SIL-3 interlocks are physically non-routable (hard-wired relays/safety PLC); Safety Guardian rejects any action violating physical conservation laws |

---

## 7. Parametric 3D CAD Deliverables & Verification Summary

All 3D models live in [`src/`](src/) at **1:1 real-world engineering scale (mm, +Z up)** and were verified with `cad model interference` (zero overlapping solids across all 501 parts and articulated poses) and multi-angle studio snapshots:

| Script | Model Function | Parts / Joints | Envelope (mm) | Verification |
| --- | --- | --- | --- | --- |
| `src/tank_farm_assembly.py` | `starbase_tank_farm` | 501 parts · 32 joints · 2 sequences | 104,000 × 72,000 × 33,200 | `OK` zero interference (as-built + gantry pose) |
| `src/tank_farm_assembly.py` | `humanoid_valve_station_scene` | 45 parts · 5 joints | 5,600 × 2,860 × 3,000 | `OK` zero interference; visual grip check passed |
| `src/tank_farm_assembly.py` | `bot_bay_and_cortex_scene` | 69 parts · 10 joints | 50,200 × 9,700 × 7,502 | `OK` zero interference; 2 bots inside Bot-Bay |
| `src/cryo_humanoid.py` | `cryo_humanoid` (+ 3 posed models) | 21 parts · 5 revolute joints · 4 states | 668 × 564 × 1,850 | `OK` zero interference across all 5 poses |
| `src/cryo_tanks.py` | `vertical_lox_tank`, `vertical_lch4_tank`, `horizontal_ln2_bullet`, `horizontal_lch4_bullet`, `ambient_vaporizer_bank` | 7–24 parts each | Up to 10,600 × 10,600 × 27,930 | `OK` zero interference |
| `src/process_skids.py` | `lox_pump_skid`, `lch4_pump_skid`, `lox_valve_manifold`, `lch4_valve_manifold`, `flare_stack` | 5–24 parts each | Flare up to 32,000 H | `OK` zero interference |
| `src/automation_hub.py` | `ai_cortex_bunker`, `robot_bot_bay`, `deluge_pump_house`, `sensor_mast`, `maintenance_gantry` | 3–13 parts; gantry 2 LinearJoints | Gantry 10.4 × 26.0 × 10.8 m | `OK` zero interference across 4 gantry poses |
| `src/site_infrastructure.py` | `site_pad_and_berms`, `cryo_pipe_rack_and_olm_bridge` | 8 parts each | 104,000 × 72,000 pad | `OK` zero interference |
