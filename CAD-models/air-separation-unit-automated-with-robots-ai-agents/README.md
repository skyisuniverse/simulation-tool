# StarASU-1200 — Autonomous Starship Air Separation Unit (Humanoid Robots & AI Agents)

A complete, end-to-end systems engineering, cryogenic process, humanoid robotics, multi-agent AI, and 1:1 parametric 3D CAD design for a **100% lights-out Air Separation Unit (ASU)** generating rocket-grade **densified Liquid Oxygen (LOX)** and **Liquid Nitrogen (LN₂)** for **SpaceX Starship + Super Heavy** launches.

---

## Executive Specification Summary (Verified via `sim/asu_process_model.py`)

| Metric | Single Modular Train (`StarASU-1200`) | 3-Train Launch Farm (`StarASU-3600`) |
| --- | --- | --- |
| **Rocket-Grade LOX Production** | `1,200.0 TPD` (`13.889 kg/s`, `≥99.7% O₂`) | `3,600.0 TPD` (`41.67 kg/s`) |
| **LN₂ Co-Production (Subcool + Purge)** | `280.0 TPD` (`3.240 kg/s`, `≥99.995% N₂`) | `840.0 TPD` (`9.72 kg/s`) |
| **Starship Launch Cadence** (`4,000 t LOX/launch`) | `3.33 days / launch` (`105 launches / yr`) | **`1.11 days / launch` (daily cadence)** |
| **LOX Densification (Subcooler)** | `91 K → 67 K` (`1,245 kg/m³`, `178.46 GJ/launch`) | `0.22 bar / 65.5 K` vacuum LN₂ bath |
| **PPU CO₂ Slip-Stream (to Sabatier)** | `3.35 TPD` concentrated dry CO₂ | `10.05 TPD` (seed feed to companion LCH₄ unit) |
| **Net Electrical Demand (Dry-Cooled)** | `39.58 MW` (`641.8 kWh / t` total liquid) | `118.74 MW` (zero evaporative water makeup) |
| **Electricity Cost / Launch** (`\$48/MWh`) | `\$151,968` (`\$37.99 / t LOX`) | `\$151,968` |
| **Grid-Forming BESS Ride-Through** | `19.8 MWh` (30-min seamless cryo ride-through) | `59.4 MWh` |
| **Cryo-Hardened Humanoid Fleet** | `10 units` (`8 active @ 47.7% util + 2 reserve`) | Shared patrol scaling (`~24 units`) |
| **Plant Pad Footprint (1:1 CAD)** | `96.0 m × 64.0 m × 42.6 m` (`6,144 m²`) | `~2.0 hectares` |

---

## Repository Structure & Deliverables

### 1. Engineering Design Dossier (`docs/`)
- [01_process_and_cryo_design.md](file:///Users/cybyrynth/MyDocuments/apps/test/air-separation-unit-automated-with-robots-ai-agents/docs/01_process_and_cryo_design.md) — Pumped-LOX Linde double-column cycle, closed-loop N₂ Claude liquefier, coastal mass/energy balance, Starship 67 K subcooling, CO₂ Sabatier integration, and 7-zone plant layout.
- [02_humanoid_robotics_dfh.md](file:///Users/cybyrynth/MyDocuments/apps/test/air-separation-unit-automated-with-robots-ai-agents/docs/02_humanoid_robotics_dfh.md) — Plant-wide Design-for-Humanoids (DfH) rules (`≤8°` ramps, `Z = 1,150 mm` standardized HSIs, `≤18 kg` cassettes, `≤25 N·m` extended-stem D-ring cryo valves), `OPT-CRYO` hardware hardening (ASTM G93 PFPE lube, heated gaiters, sealed N₂ micro-purge), and quantitative fleet sizing (`74.0 robot-hr/day`).
- [03_ai_agents_and_safety.md](file:///Users/cybyrynth/MyDocuments/apps/test/air-separation-unit-automated-with-robots-ai-agents/docs/03_ai_agents_and_safety.md) — Zero-trust 5-tier control hierarchy, physically air-gapped IEC 61511 SIL-3 TMR Safety PLC with unidirectional optical data diode, Formal Safety Verifier Shield, 6 specialized AI agents, and 5 verified fault-recovery playbooks.

### 2. Executable Physics & Multi-Agent Simulators (`sim/`)
- [asu_process_model.py](file:///Users/cybyrynth/MyDocuments/apps/test/air-separation-unit-automated-with-robots-ai-agents/sim/asu_process_model.py) — Self-validating thermodynamic mass/energy balance, subcooler heat balance, vessel sizing, and humanoid fleet queuing solver → writes [asu_design_summary.json](file:///Users/cybyrynth/MyDocuments/apps/test/air-separation-unit-automated-with-robots-ai-agents/sim/asu_design_summary.json).
- [multi_agent_sim.py](file:///Users/cybyrynth/MyDocuments/apps/test/air-separation-unit-automated-with-robots-ai-agents/sim/multi_agent_sim.py) — Multi-agent AI + SIL-3 hardware interlock + Safety Shield verifier across 5 HAZOP/adversarial scenarios → writes [agent_sim_results.json](file:///Users/cybyrynth/MyDocuments/apps/test/air-separation-unit-automated-with-robots-ai-agents/sim/agent_sim_results.json).

### 3. Parametric 1:1 3D CAD Facility (`src/`, `build123d` + `text-to-cad`)
Run `cad run src/asu_plant_assembly.py` to build and inspect the full 7-zone facility live, or `cad run src/detail_scenes.py` for the close-up robotics service scenes:

- [asu_plant_assembly.py](file:///Users/cybyrynth/MyDocuments/apps/test/air-separation-unit-automated-with-robots-ai-agents/src/asu_plant_assembly.py) — **Root Assembly (`starship_autonomous_asu`)**: all 7 zones + 8 active humanoid robots performing live operations (`96,000 × 64,000 × 42,620 mm`).
- [detail_scenes.py](file:///Users/cybyrynth/MyDocuments/apps/test/air-separation-unit-automated-with-robots-ai-agents/src/detail_scenes.py) — **Close-Up Hero Scenes**: `humanoid_filter_swap_scene` (Zone 1 8°-ramped cassette swap) & `humanoid_cryo_valve_scene` (Zone 4 67 K LOX subcooler extended-stem valve actuation + FLIR scan).
- [site_foundation.py](file:///Users/cybyrynth/MyDocuments/apps/test/air-separation-unit-automated-with-robots-ai-agents/src/site_foundation.py) — Zone 0 concrete slab, LOX containment bund with twin 7.79° crossover ramps, robot transit highway, and 8 UWB/AprilTag localization pylons.
- [air_compression_skid.py](file:///Users/cybyrynth/MyDocuments/apps/test/air-separation-unit-automated-with-robots-ai-agents/src/air_compression_skid.py) — Zone 1 Air Intake Filter House (12 quick-latch cassettes), MAC, BAC/N₂ Liquefier, DCAC, and mechanical chiller.
- [ppu_adsorbers.py](file:///Users/cybyrynth/MyDocuments/apps/test/air-separation-unit-automated-with-robots-ai-agents/src/ppu_adsorbers.py) — Zone 2 twin molecular sieve beds, humanoid switching valve manifold (`Z = 1,150 mm`), TSA electric regen heater, and CO₂ Sabatier export skid.
- [cryo_cold_box.py](file:///Users/cybyrynth/MyDocuments/apps/test/air-separation-unit-automated-with-robots-ai-agents/src/cryo_cold_box.py) — Zone 3 `38 m` Cryogenic Cold Box with cutaway glazing exposing BAHX, HPC, Condenser-Reboiler, LPC, and C₂H₂ guard, plus magnetic-bearing turboexpanders and sealless LOX/LN₂ pump skid.
- [storage_and_subcooling.py](file:///Users/cybyrynth/MyDocuments/apps/test/air-separation-unit-automated-with-robots-ai-agents/src/storage_and_subcooling.py) — Zone 4 twin `2,000 t` LOX spheres, `500 t` LN₂ sphere, `67 K` LN₂-bath subcooler, star-fin vaporizer bank, and elevated cryogenic pipe rack to Starbase.
- [utilities_and_power.py](file:///Users/cybyrynth/MyDocuments/apps/test/air-separation-unit-automated-with-robots-ai-agents/src/utilities_and_power.py) — Zone 5 zero-water 10-bay air-fin dry coolers, `2 × 50 MVA` 138/13.8 kV substation, and `19.8 MWh` grid-forming BESS array.
- [robotics_and_ai_hub.py](file:///Users/cybyrynth/MyDocuments/apps/test/air-separation-unit-automated-with-robots-ai-agents/src/robotics_and_ai_hub.py) — Zone 6 climate-controlled Humanoid Bot-Bay + Zone 7 blast-rated AI Cortex & physically air-gapped SIL-3 safety vault.
- [cryo_humanoid.py](file:///Users/cybyrynth/MyDocuments/apps/test/air-separation-unit-automated-with-robots-ai-agents/src/cryo_humanoid.py) — `1,750 mm` cryo-hardened industrial humanoid robot in 5 operational poses (`patrol`, `filter_swap`, `valve_turn`, `thermal_scan`, `charging`).
