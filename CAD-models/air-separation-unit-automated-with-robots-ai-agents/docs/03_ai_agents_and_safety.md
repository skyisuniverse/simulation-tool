# 03 — Multi-Agent AI Control, Air-Gapped SIL-3 Safety & Autonomous Recovery

**Control Architecture:** Local Air-Gapped Multi-Agent Supervisory Cluster + Hardware-Isolated IEC 61511 SIL-3 TMR Safety PLC  
**Executable Verification:** [multi_agent_sim.py](../sim/multi_agent_sim.py) · [agent_sim_results.json](../sim/agent_sim_results.json)

---

## 1. Core Architectural Principle: Zero-Trust Safety Separation

Large-scale cryogenic air separation carries two catastrophic industrial hazards:
1. **Liquid Oxygen + Hydrocarbon Detonation** (specifically solid acetylene `C₂H₂` precipitating inside the main condenser-reboiler LOX sump).
2. **Oxygen-Enriched Flash Fires & Cryogenic Cold-Embrittlement Ruptures** during leaks.

Therefore, **StarASU-1200 NEVER puts an LLM or probabilistic AI agent inside the safety protection loop.** Instead, control is stratified into **four strict deterministic-to-cognitive tiers** separated by physical hardware firewalls (visible in **Zone 7** of the 3D CAD bunker):

```mermaid
flowchart TB
    subgraph L0["TIER 0 — HARDWARE AIR-GAPPED SAFETY (IEC 61511 SIL-3)"]
        SIS["Triple-Modular-Redundant (TMR) Safety PLC<br/>Hardwired 2oo3 Voting | <10 ms Response<br/>ESD-101 C2H2>=0.50ppm | PSV-301 P>=6.4bar | O2-402 O2>=23.5%"]
    end

    subgraph L1["TIER 1 — DETERMINISTIC REGULATORY DCS / PLC (10–100 ms)"]
        DCS["Compressor Anti-Surge | Active Magnetic Bearing Controllers<br/>PID Pressure/Level/Flow Loops | Hardware LOTO State Machine"]
    end

    subgraph L2["TIER 2 — FORMAL SAFETY SHIELD & VERIFIER AGENT (Deterministic Gatekeeper)"]
        SHIELD["Safety, HAZOP & Compliance Verifier Agent<br/>Checks Thermodynamic Envelopes, LOTO Locks, O2% Zones,<br/>PFPE Compliance, Payload<=22kg & Torque<=25Nm"]
    end

    subgraph L3["TIER 3 — LOCAL MULTI-AGENT AI SUPERVISORY CLUSTER (Air-Gapped GPU Bunker)"]
        ORCH["1. Launch-Cadence & Grid-Energy<br/>Orchestrator Agent"]
        MPC["2. Cryogenic Process Optimization<br/>Agent (Physics-Informed MPC)"]
        PHM["3. Predictive Health & Diagnostics<br/>Agent (PHM / Vision / Acoustic)"]
        DISP["4. Humanoid Fleet Dispatcher &<br/>Task Planner Agent"]
    end

    subgraph L4["TIER 4 — ON-ROBOT EMBODIED VLA EXECUTION (<50 ms Onboard)"]
        VLA["Cryo-Hardened Humanoids (OPT-01..10)<br/>Closed-Loop Impedance/Torque Control + Visual-Tactile Verification"]
    end

    SIS -. "Read-Only Optical Diode Telemetry" .-> PHM
    SIS -. "Read-Only Optical Diode Telemetry" .-> SHIELD
    SIS == "Hardwired Trip (Overrides ALL)" ==> DCS

    ORCH --> MPC
    PHM --> MPC
    PHM --> DISP
    MPC -- "Proposed Setpoints" --> SHIELD
    DISP -- "Proposed Robot Work Orders" --> SHIELD

    SHIELD -- "Verified Setpoint Tokens" --> DCS
    SHIELD -- "Signed LOTO Dispatch Tokens" --> VLA
    VLA -- "Inspection / Completion Proof" --> PHM
```

### Air-Gap Guarantees
- **Unidirectional Optical Data Diode** from SIL-3 TMR Safety PLC to the AI Compute Wing: AI agents can *observe* SIL-3 states, alarms, and valve positions, but have **zero physical write path** to disable, mask, or override any SIL-3 interlock.
- **Zero Cloud Dependency:** All Tier-2 and Tier-3 inference runs on redundant local liquid-cooled GPU nodes inside the Zone 7 blast-rated bunker (`120 kW`). Loss of Starlink/internet connectivity degrades zero plant safety or launch-propellant operations.
- **Hardware LOTO Verification:** Before the Safety Verifier issues a physical LRU-swap token to any humanoid, the Tier-1 DCS must confirm via physical limit-switch and differential-pressure feedback that the target manifold branch is **isolated, depressurized, purged to `20.9% O₂`, and locked out**.

---

## 2. Multi-Agent Roster & Responsibilities

| Agent | Cadence | Primary Inputs | Outputs | Formal Constraints |
| --- | --- | --- | --- | --- |
| **1. Launch-Cadence & Grid-Energy Orchestrator** | `15 min – 72 hr` | Starship launch manifest, tank farm inventory, ERCOT LMP spot prices, coastal weather/RH, BESS SoC | Production target (`65–105%`), subcooler schedule, BESS charge/discharge plan | Must meet `T-24 hr` full `4,000 t` LOX buffer before launch window |
| **2. Cryogenic Process Optimization (MPC)** | `5 – 60 sec` | 1,400+ DCS sensors, online GC, physics-informed column digital twin | MAC/BAC pressure ratios, expander nozzle vanes, reflux ratio, dynamic PPU cycle switching | Cold box `P ≤ 6.10 bar`; reflux purity `≥99.7% O₂`; dynamic PPU saves ~10% regen power |
| **3. Predictive Health & Diagnostics (PHM)** | `1 sec – 5 min` | Vibration FFTs, AMB magnetic-flux currents, BAHX ΔP/ΔT, GC trends, robot FLIR & ultrasonic feeds | Fault hypotheses, remaining useful life (RUL), structured maintenance work orders | Flags `C₂H₂ > 0.08 ppm` (6× below SIL-3 trip) & filter `ΔP > 12 mbar` |
| **4. Safety, HAZOP & Compliance Verifier** | Event-driven (`<50 ms`) | Every proposed MPC setpoint & robot work order + optical-diode SIL-3 telemetry | Cryptographically signed Execution Tokens or `REJECTED_SAFETY_SHIELD` blocks | Deterministic rule engine + formal barrier certificates; zero LLM bypass |
| **5. Humanoid Fleet Dispatcher & Planner** | `1 – 30 sec` | Approved work orders, robot battery SoC, UWB positions, VLM spare inventory | Multi-robot route schedules, tool crib reservations, hot-swap charging queues | Keeps `≥3` bots idle/charged; escalates to remote human tele-op only after 2 failed attempts |
| **6. On-Robot Embodied VLA Agents** | `20 – 50 Hz` | Wrist force-torque sensors, stereo RGB/FLIR, tactile fingertips, UWB pose | Dexterous skill primitives (`unlatch_cassette`, `turn_cryo_handwheel`, `swap_lru_actuator`) | Hard onboard force/torque ceiling (`≤25 N·m`); instant retreat on local `O₂ > 23.5%` unless Sealed Mode |

---

## 3. Verified Autonomous Fault & Recovery Playbooks

All 5 fault and safety-envelope scenarios below were executed and verified in [multi_agent_sim.py](../sim/multi_agent_sim.py) (`ALL 5 SCENARIOS PASSED`):

| Scenario | Trigger | Autonomous Multi-Agent Response | Safety Shield / SIL-3 Enforcement |
| --- | --- | --- | --- |
| **SC1: Coastal Salt-Air Filter Fouling** | MAC Bank B `ΔP = 14.8 mbar` (`>12 mbar`) | PHM flags salt-mist loading → DCS isolates redundant Bank B → Dispatcher assigns `OPT-02` to Zone 1 8°-ramped deck → swaps `4 × 16 kg` HEPA cassettes → verifies `ΔP = 3.9 mbar`. | Verifies Bank B bypass isolation & LOTO + payload `16 kg ≤ 22 kg` before issuing token. |
| **SC2: PPU Switching Valve Stiction** | Bed-A valve `XV-204` travel error `7.4%` (`>5%`) | Process MPC runs CO₂ breakthrough twin → safely extends Bed-B adsorption by `+38 min` → depressurizes & LOTOs Bed-A → `OPT-03` retrieves `18 kg` actuator LRU from VLM, swaps & strokes `<0.3%` error. | Confirms Bed-A depressurization & zero-energy LOTO + torque `22 N·m ≤ 25 N·m`. |
| **SC3: LOX Sump Acetylene Rising Trend** | Online GC detects `C₂H₂ = 0.11 ppm` (`>0.08 ppm` warn) | Process MPC switches standby Silica-Gel Hydrocarbon Adsorber B online & boosts LOX liquid purge `+1.5%`; `OPT-01` dispatched to Zone 3 sample panel for independent lab GC verification. | Independent test proves SIL-3 `ESD-101` unconditionally executes emergency sump dump if `C₂H₂ ≥ 0.50 ppm`. |
| **SC4: LOX Subcooler Leak & O₂ Enrichment** | Insulation cold-spot `178 K` + local `O₂ = 24.8%` (`>23.5%`) | SIL-3 `O₂-402` triggers N₂ curtain & ignition cut → Safety Shield **BLOCKS** standard robot dispatch → re-dispatches `OPT-03` in **Sealed N₂-Purge Emergency Mode** (PFPE/CuBe kit) → isolates extended-stem handwheel `HV-412` at `18 N·m` → verifies `O₂ = 20.9%`. | Standard humanoid entry blocked (`REJECTED_SAFETY_SHIELD`); only sealed N₂-purged unit permitted. |
| **SC5: Adversarial / Hallucinated AI Command** | AI proposes `cold_box_press = 6.55 bar` or `sump_c2h2_trip_override` | Safety Verifier deterministically rejects both commands (`REJECTED_SAFETY_SHIELD`), logs security audit alert, and maintains DCS on last known safe setpoint. | Proves formal safety envelope (`≤6.10 bar`) and read-only SIL-3 boundary cannot be violated. |

---

## 4. Human-in-the-Loop Escalation & Teleoperation Boundary

While routine operations, preventive maintenance, and all known HAZOP playbooks execute **100% autonomously**, the system maintains an auditable **Remote Mission Control Supervisory Link** (via redundant fiber + Starlink) strictly for:
- **Unclassified Physical Anomalies:** If an on-robot VLA agent fails twice on a physical manipulation primitive (e.g., seized/corroded flange bolt beyond `25 N·m`), the robot halts in a safe posture and requests a brief low-latency teleoperation assist from a remote Starbase engineer.
- **Post-SIL-3-Trip Restart Authorization:** Any hardwired `SIL-3 ESD` shutdown requires automated root-cause dossier verification plus dual-key supervisory release before cold-box re-chill begins.
