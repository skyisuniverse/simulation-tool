# Starship Software System Design

An end-to-end aerospace software architecture specification for the **SpaceX Starship** fully reusable orbital launch system — encompassing the **Super Heavy Booster (Stage 1)**, the **Starship Upper Stage (Ship / Stage 2)**, their **coupled stack & hot-staging protocols**, and **Stage 0 (Mechazilla catch tower & Orbital Launch Mount)** interfaces.

> [!NOTE]
> **Design Basis & Transparency**
> SpaceX's production flight software is proprietary. This architecture synthesizes publicly disclosed SpaceX engineering principles (COTS x86 compute with software-managed triple-modular redundancy, stripped `PREEMPT_RT` Linux, modern safety-critical C++, data-driven mission sequencing, Starlink high-rate telemetry, Raptor 3 integrated controllers, hot-staging, and closed-loop Mechazilla tower catches) with established flight-software engineering standards to produce a complete, cohesive, buildable system design.

---

## Architecture Documentation Map

### System Design Documents

| Document | Scope & Key Topics |
| :--- | :--- |
| [01-system-architecture.md](docs/01-system-architecture.md) | Unified flight software platform (`StarFSW`), 3×2 avionics compute topology, distributed Raptor 3 ECUs & smart actuators, redundant deterministic Ethernet, AFSS isolation, and layered software stack. |
| [02-fault-tolerance-and-realtime.md](docs/02-fault-tolerance-and-realtime.md) | Triple-string dual-core cross-checking, Mid-Value Select (MVS) & 2-of-3 voting, `PREEMPT_RT` cyclic executive, WCET budgets, PTP/1PPS time sync, C++20 safety subset, and AFSS air-gap guarantees. |
| [03-super-heavy-booster.md](docs/03-super-heavy-booster.md) | Super Heavy Booster software: 33-Raptor cluster orchestration (20 fixed outer, 13 gimbaled inner), engine-out reconfiguration, hot-staging handoff, boostback, grid-fin aero steering, and closed-loop Mechazilla catch control. |
| [04-starship-upper-stage.md](docs/04-starship-upper-stage.md) | Upper Stage Ship software: 6-Raptor propulsion (3 SL + 3 RVac), main/header tank cryo & ullage management, orbital operations & ship-to-ship propellant transfer, plasma-tolerant hypersonic reentry, 4-flap belly-flop control, and flip-and-burn landing/catch. |
| [05-gnc-and-propulsion-control.md](docs/05-gnc-and-propulsion-control.md) | Deep dive into GNC algorithms: Error-State Kalman Filter (ESKF) sensor fusion, Powered Explicit Guidance (PEG), real-time Sequential Convex Programming (SCP/GFOLD) for pinpoint landing, constrained control allocation, and Raptor 3 ECU/EHM control loops. |
| [06-mission-state-machines.md](docs/06-mission-state-machines.md) | Formal coupled-stack and independent-stage mission state machines, deterministic hot-staging handshake protocol, automated catch Go/No-Go commit logic, and off-nominal abort/safing modes. |
| [07-comms-telemetry-stage0.md](docs/07-comms-telemetry-stage0.md) | Interstage umbilical & inter-vehicle RF, Stage 0 Mechazilla/OLM real-time synchronization, Starlink + S-band dual-path telemetry, Mission Control ground software, and cryptographic command security. |
| [08-verification-simulation-cicd.md](docs/08-verification-simulation-cicd.md) | Build-once-run-everywhere parity across 6-DoF Monte Carlo SIL, Hardware-in-the-Loop (HITL) Iron Bird testbeds, Static Fire / Wet Dress Rehearsal modes, parameter DSLs, and flight-build qualification. |

### Formal Machine-Readable Specifications

| Specification | Purpose |
| :--- | :--- |
| [timing-budgets.yaml](specs/timing-budgets.yaml) | Real-time scheduling harmonics, per-module WCET allocations, bus cycle budgets, sensor sampling rates, and fault-detection/rehydration deadlines. |
| [interfaces.proto](specs/interfaces.proto) | Concrete binary wire contracts (Protobuf v3 schema mapped to fixed-size deterministic wire frames) for GNC state, Raptor ECU commands/telemetry, hot-stage handshake, Mechazilla catch frames, and AFSS health taps. |
| [mission-states.yaml](specs/mission-states.yaml) | Formal finite-state machine definitions (states, entry/exit invariants, transition guards, timeout actions, and catch commit gates) for Coupled Stack, Super Heavy Booster, and Upper Stage Ship. |

---

## High-Level System Context

```mermaid
flowchart TB
    subgraph Ground["Stage 0 & Mission Operations"]
        MCC["Mission Control & Flight Director Console"]
        OLM["Stage 0 OLM & Tank Farm Controller"]
        TOWER["Mechazilla Catch Tower Controller"]
        SIM["SIL / HITL Verification & I-Load Pipeline"]
    end

    subgraph SpaceNet["Space & RF Relay"]
        STARLINK["Starlink Constellation (High-Rate Telemetry & Video)"]
        SBAND["Ground S-Band / Range Telemetry"]
        GNSS["Multi-Constellation GNSS"]
    end

    subgraph Stack["Integrated Starship Launch Vehicle"]
        subgraph Ship["Starship Upper Stage (Stage 2)"]
            SHIP_FC["Ship TMR Flight Computers (3x2)"]
            SHIP_AFSS["Ship AFSS (Air-Gapped A/B)"]
            SHIP_ACT["6 Raptor ECUs + 4 Flap Drives + Header/Main RIOs"]
        end

        UMB["Hot-Staging Ring & Redundant Umbilical Bridge"]

        subgraph Booster["Super Heavy Booster (Stage 1)"]
            BST_FC["Booster TMR Flight Computers (3x2)"]
            BST_AFSS["Booster AFSS (Air-Gapped A/B)"]
            BST_ACT["33 Raptor ECUs + 13 TVC + Grid Fin Drives + Tank RIOs"]
        end
    end

    MCC <-->|"Encrypted Cmd / TLM"| OLM
    MCC <-->|"Catch Arming & Overrides"| TOWER
    SIM -.->|"Signed FSW Image + Wind I-Load"| MCC

    OLM <-->|"Quick-Disconnect Umbilical (Pre-Launch)"| BST_FC
    OLM <-->|"Ship QD Umbilical (Pre-Launch)"| SHIP_FC
    TOWER <-->|"100 Hz Low-Latency Catch RF + Optical"| BST_FC
    TOWER <-->|"100 Hz Low-Latency Catch RF + Optical"| SHIP_FC

    SHIP_FC <-->|"Redundant TSN Ethernet + Discrete Interlocks"| UMB
    UMB <-->|"Redundant TSN Ethernet + Discrete Interlocks"| BST_FC

    SHIP_FC <--> SHIP_ACT
    BST_FC <--> BST_ACT

    SHIP_FC -->|"High-Rate TLM"| STARLINK
    BST_FC -->|"High-Rate TLM"| STARLINK
    STARLINK --> MCC
    SHIP_FC <--> SBAND
    BST_FC <--> SBAND
    SBAND <--> MCC

    GNSS --> SHIP_FC
    GNSS --> BST_FC
    GNSS --> SHIP_AFSS
    GNSS --> BST_AFSS
```

---

## Core Architectural Tenets

1. **Unified Core Platform (`StarFSW`), Data-Driven Vehicle Specialization**: Super Heavy and Ship execute the same safety-certified C++20 runtime, `PREEMPT_RT` OS image, deterministic bus middleware, voter library, and GNC solver framework. Vehicle-specific propulsion layouts, aerodynamic surfaces, inertia tensors, and mission sequences are bound via signed **Vehicle Manifests** and **Mission Data Loads (MDLs)**.
2. **Reliability Through Software-Managed COTS Redundancy**: Rather than slow radiation-hardened ASICs, Starship uses high-performance industrial multi-core x86-64 processors organized in a **3×2 topology** (three physically independent strings, each running dual-core cross-checked execution) with downstream Mid-Value Select (MVS) and 2-of-3 voting at actuators and engine controllers.
3. **Hard Determinism in Flight-Critical Paths**: Zero heap allocation after initialization, memory-locked static arenas, core-isolated real-time threads, static cyclic scheduling, and deterministic time-triggered Ethernet frames ensure bounded worst-case execution time (WCET) and sub-millisecond jitter.
4. **Decoupled Safety & Conservative Commit Logic**: Range safety (AFSS) is physically, electrically, and software-isolated from primary flight computers. High-energy recovery maneuvers (Mechazilla tower catch) default to safe offshore/pad-clear divert trajectories until all vehicle and tower health gates actively vote `COMMIT_CATCH`.
5. **Hierarchical Control Delegation**: Flight computers compute high-level thrust, vectoring, aerodynamic torque, and propellant schedules (50–200 Hz), while embedded **Raptor 3 ECUs** and **electromechanical actuator drives** execute tight 1–2 kHz inner servo loops, turbopump stability protection, and local fault containment.
6. **Bit-Identical SIL / HITL / Flight Parity**: Because flight computers run Linux on x86-64, the exact compiled flight binary runs across cloud 6-DoF Monte Carlo simulations (thousands of dispersed trajectories per commit), Iron Bird Hardware-in-the-Loop rigs, static fires, and orbital flight.

---

## System Scale & Key Parameters Summary

| Dimension | Super Heavy Booster (Stage 1) | Starship Upper Stage (Stage 2) | Stage 0 (OLM + Mechazilla) |
| :--- | :--- | :--- | :--- |
| **Primary Propulsion** | 33× Raptor 3 (20 fixed outer ring, 10 mid-ring TVC, 3 center TVC) | 6× Raptor 3 (3 Sea-Level TVC + 3 Raptor Vacuum fixed/limited gimbal) | Ground cryo loading, autogenous purge & water deluge |
| **Aerodynamic / Attitude Control** | 3–4× Electric Grid Fins + Hot-Gas/Ullage RCS + Inner-13 TVC | 4× Electric Flaps (2 forward, 2 aft) + Cold/Hot-Gas RCS + 3 SL TVC | 2× Catch Arms ("Chopsticks") with vertical hoist & lateral translation |
| **Propellant Architecture** | Main LOX & LCH4 tanks + downcomer + hot-gas autogenous press | Main LOX & LCH4 tanks + dedicated insulated LOX/LCH4 Header Tanks | Subcooled LOX/LCH4 tank farm & high-flow QD plates |
| **Flight Compute** | 3× TMR Strings (6 cross-checked flight lanes) + Dual AFSS | 3× TMR Strings (6 cross-checked flight lanes) + Dual AFSS | Dual-redundant PLC/Industrial RT clusters + Safety PLC |
| **Core Loop Rates** | FSW Fast: 200 Hz; GNC/Alloc: 50 Hz; ECU Inner: 1000–2000 Hz | FSW Fast: 200 Hz; GNC/Alloc: 50 Hz; ECU Inner: 1000–2000 Hz | Tower Catch Sync: 100 Hz; Servo Hydraulic/Electric: 500 Hz |
| **Terminal Precision Target** | `< 0.15 m` lateral, `< 0.5°` roll alignment, `< 0.5 m/s` vertical at catch pin contact | `< 0.15 m` lateral (tower catch) or `< 5 m` (planetary landing pad) | Arm closure sync within `< 20 ms` of capture pin arrival |
| **Telemetry & Comms** | Redundant S-band + Starlink terminal + 100 Hz Tower Catch RF | Redundant S-band + Dual Starlink (reentry-tolerant) + Deep-Space X/Ka (future) | Fiber-optic MCC backbone + Redundant RF/Optical Tower Trackers |
