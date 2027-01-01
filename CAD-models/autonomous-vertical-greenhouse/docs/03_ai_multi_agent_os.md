# 03 — GAIA-OS: Multi-Agent AI Architecture & Spatial Plant Digital Twin

**GAIA-OS** (*Greenhouse Autonomous Intelligence Architecture*) is a local-first, fault-tolerant, **7-agent collaborative AI operating system** running on redundant edge compute in Zone 0. Every environmental setpoint, light spectrum shift, nutrient pulse, and humanoid robotic motion is closed-loop orchestrated around a live **plant-level 3D Digital Twin**.

---

## 1. System Architecture & Multi-Agent Dataflow

```mermaid
flowchart TB
    subgraph SENSORS["Physical Sensing & Telemetry Layer (1 Hz – 30 Hz)"]
        S1["Distributed PAR / Quantum & PAM Chlorophyll Fluorescence Sensors"]
        S2["Zone Climate Matrix: Temp, RH, VPD, CO₂, Air Velocity, Slab Load Cells"]
        S3["Inline Solid-State ISE Ion Sensors (NO₃, K, Ca, Mg, PO₄), pH, EC, DO"]
        S4["Overhead Gantry + Humanoid RGB-D, Thermal IR & Hyperspectral (400–1000nm)"]
    end

    subgraph TWIN["Spatial 3D Plant Digital Twin (Zone 0 Edge Cluster)"]
        DT1["Plant Graph DB (~7,040 Individual Plant IDs: Seed → Harvest Lineage)"]
        DT2["Real-Time 3D Gaussian Splatting / Occupancy Map (5 mm Voxel Resolution)"]
        DT3["Physics-Informed Crop Growth & Evapotranspiration Simulator"]
    end

    subgraph AGENTS["GAIA-OS 7-Agent Autonomous Reasoning Core"]
        A1["1. Master Orchestrator & Agronomic Strategist Agent"]
        A2["2. Photobiology & SpectraSync Lighting Agent (MPC)"]
        A3["3. Climate, VPD & HVAC-CO₂ Agent (Physics-RL + MPC)"]
        A4["4. Precision Fertigation & Root Chemist Agent"]
        A5["5. Hyperspectral Plant Health & Vision Diagnostics Agent"]
        A6["6. Humanoid Fleet Coordinator & Task Planner Agent (MILP)"]
        A7["7. Independent Safety, Biosecurity & Watchdog Agent"]
    end

    subgraph ACTUATION["Actuation, Robotics & Hardware Safety Layer"]
        ACT1["8-Channel Liquid-Cooled LED Drivers + ETFE Shading & Screens"]
        ACT2["HVAC Heat Pumps, Desiccant Dehumidifiers, CO₂ & Air Curtains"]
        ACT3["Single-Ion Dosing Skid, 8-Bar Aeroponic Valves, UV-C/Ozone & Nanobubbles"]
        ACT4["4× AGRO-H1 Humanoids (VLA) + 4× SkyLift-V5 + 2× CrateBot-C2 AMRs"]
        PLC["Hardwired SIL-2 Safety PLC Interlocks (Deterministic Override)"]
    end

    SENSORS --> TWIN
    TWIN <--> AGENTS
    A1 <--> A2 & A3 & A4 & A5 & A6
    A7 -.->|"Audit / Veto / Emergency Halt"| A1 & A2 & A3 & A4 & A6
    A2 --> ACT1
    A3 --> ACT2
    A4 --> ACT3
    A6 --> ACT4
    A7 --> PLC
    PLC -.->|"Hardware E-Stop / Fail-Safe"| ACT1 & ACT2 & ACT3 & ACT4
```

---

## 2. Detailed Specification of the 7 Autonomous Agents

### 1. Master Orchestrator & Agronomic Strategist (`OrchestratorAgent`)
- **Role:** Chief executive & multi-horizon planner (horizon: 1 hour to 90 days).
- **Responsibilities:**
  - Ingests local wholesale/retail demand forecasts, weather/solar irradiance forecasts (72-hour NWP), and dynamic time-of-use electricity tariffs.
  - Plans staggered weekly seeding & transplanting cohorts so daily harvest output stays smooth without glut spikes.
  - Arbitrates multi-objective trade-offs (e.g., instructing `LightingAgent` to shift 15% of Zone A DLI into off-peak midnight hours when daytime spot power spikes, while verifying with `ClimateAgent` that night dehumidification stays inside VPD limits).
  - Exposes a natural-language & telemetry supervisory interface for the remote human operator (human-*on*-the-loop, <2 hours/week supervisory oversight).

### 2. Photobiology & SpectraSync Lighting Agent (`LightingAgent`)
- **Algorithm:** Constrained Model Predictive Control (MPC) updating every **30 seconds** across 120 independently addressable rack zones.
- **Inputs:** Live solar PPFD sensors, cloud-motion sky camera (predicts cloud shadows 2–10 minutes ahead!), electricity price/PV surplus, crop cultivar stage, and **PAM chlorophyll fluorescence ($F_v/F_m$, $\Phi_{PSII}$)**.
- **Outputs:** Exact PWM dimming levels for all 8 spectral bands per meter of rack, plus pneumatic ETFE cushion shade state and thermal curtain positioning.
- **Key Intelligence:** Automatically detects photo-inhibition (drop in $\Phi_{PSII}$) or elevated leaf surface temperature via thermal IR and immediately tapers red/blue intensity or shifts toward penetrating cyan/green before tip-burn occurs.

### 3. Climate, VPD & HVAC-CO₂ Agent (`ClimateAgent`)
- **Algorithm:** Physics-Informed Reinforcement Learning (Soft Actor-Critic warm-started on EnergyPlus/GreenLight thermal models) with strict MPC barrier constraints.
- **Responsibilities:**
  - Controls **Vapor Pressure Deficit (VPD)** independently in Zones A (`0.75 kPa`), B (`0.90 kPa`), and C (`1.05 kPa`) by coordinating chilled-water coils, desiccant dehumidifiers, vertical laminar circulation fans, and roof vents.
  - Executes **Zone B nocturnal temperature drop** (`21 °C → 14 °C`) to lock daytime photosynthates into high-Brix berry sugars instead of wasteful dark respiration.
  - Recovers waste heat from liquid-cooled LEDs (`30 °C` loop) and Edge AI racks (`38 °C` loop) via water-to-water heat pumps into a `6,000 L` insulated thermal buffer tank.

### 4. Precision Fertigation & Root-Zone Chemist Agent (`FertigationAgent`)
- **Algorithm:** Stoichiometric Mass-Balance Controller + Adaptive Mist-Pulse Optimizer.
- **Responsibilities:**
  - Reads inline solid-state ISE ion probes every 60 seconds and computes exact single-ion injection pulses ($\text{Ca(NO}_3)_2$, $\text{KNO}_3$, $\text{KH}_2\text{PO}_4$, $\text{MgSO}_4$, chelated micronutrients, $\text{HNO}_3$/$\text{KOH}$).
  - Shifts K:N ratio upward automatically as Zone B/C plants enter flowering and fruit bulking.
  - Dynamically regulates Zone A aeroponic mist intervals based on root-chamber ultrasonic humidity sensors and real-time transpiration flux.

### 5. Hyperspectral Plant Health & Vision Diagnostics Agent (`PlantHealthAgent`)
- **Algorithm:** Multi-modal Foundation Vision Encoder + Spectral Vegetation Index pipeline (`NDVI`, `PRI`, `ARI`, chlorophyll fluorescence maps) running on Zone 0 GPUs.
- **Capabilities:**
  - **Pre-Symptomatic Disease Detection (3–5 Days Early):** Detects spectral water-stress and fungal spore fluorescence (*Botrytis*, powdery mildew, downy mildew) before visible lesions appear, triggering localized 405 nm/222 nm light sweeps or dispatching a humanoid for sterile leaf excision.
  - **Individual Fruit Ripeness & Brix Estimation:** Maps every strawberry and tomato truss in 3D, predicting exact harvest date (`±6 hours`) and estimating Brix from NIR reflectance (`750–950 nm`)!
  - **Bio-Pest Micro-Inspection:** Flags leaf-underside anomalies during robotic patrols and schedules precision biological predator release if needed.

### 6. Humanoid Fleet Coordinator & Task Planner (`FleetAgent`)
- **Algorithm:** Rolling-Horizon MILP / Auction Task Allocator + Multi-Agent Path Finding (Conflict-Based Search / MAPF) across the 4 aisles and 4 `SkyLift-V5` carriages.
- **Responsibilities:**
  - Translates plant-level tasks from `PlantHealthAgent` and `OrchestratorAgent` (harvest 184 ripe strawberries in Zone B Row 2 Tier 4, prune 12 tomato suckers in Zone C Row 4, transplant 40 lettuce plugs in Zone A Row 1, swap nozzle #A3-14) into optimal collision-free work shifts.
  - Coordinates `AGRO-H1` humanoids, `SkyLift-V5` elevators, and `CrateBot-C2` AMRs just-in-time so an empty chilled tote arrives the exact moment a humanoid finishes filling a basket.
  - Enforces staggered battery hot-swaps (`SOC < 22%`) so at least 3 of 4 humanoids remain continuously productive **24 hours/day**.

### 7. Safety, Biosecurity & Predictive Maintenance Watchdog (`WatchdogAgent`)
- **Architecture:** Independent read-only monitor + deterministic **SIL-2 Safety PLC** hardware interlock layer (cannot be overridden by any LLM or RL agent!).
- **Safeguards:**
  - Hard physical bounds on pH (`4.8–7.2`), EC (`0.4–4.0 mS/cm`), CO₂ (`< 1,800 ppm` when humans enter), water pressure, leak detection, and thermal limits.
  - Predictive maintenance via pump vibration accelerometers, LED driver current ripple, and humanoid actuator torque/temperature drift (schedules proactive bearing or seal replacement before failure!).
  - Graceful cloud-loss independence: 100% of closed-loop controls run **air-gapped on-premises**; internet connectivity is used solely for optional remote telemetry dashboards and market pricing updates.

---

## 3. Zone 0 Local Edge AI Compute Architecture

- **Primary Compute Cluster (2× Liquid-Cooled 42U Cabinets in Zone 0):**
  - Dual-redundant `4× Enterprise AI Accelerator Nodes` (combined **~8,000+ FP8 TOPS**), 2 TB ECC RAM, 64 TB NVMe RAID-10 for Digital Twin & high-res hyperspectral rolling archive.
  - Dedicated deterministic Real-Time Control Server (ROS 2 Jazzy/Kilted RT + EtherCAT/Modbus-TCP bridge to PLC & HVAC/Fertigation skids) with **<2 ms control jitter**.
  - On-robot local inference: Each `AGRO-H1` carries an onboard **200+ TOPS low-latency VLA module** running end-to-end visuomotor manipulation at `50 Hz` and whole-body balance/torque control at `1,000 Hz`, so Wi-Fi 7 / Private 5G drops never interrupt active grasping or balance!
- **Power & Thermal Resilience:** 30 kVA online double-conversion UPS + `120 kWh` LFP Battery Energy Storage System (BESS) + auto-start natural gas/biogas backup CHP generator (`100 kW` electrical + heat + purified CO₂ exhaust recovery!).
