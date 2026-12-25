# Air Separation Unit

[Air Separation Unit (entirely automated with humanoid robots and AI agents) - CAD Model](../../../../../) (generated with [text-to-cad](ideas/techstack/text-to-cad/text-to-cad.md))

[Air Separation Unit (entirely automated with humanoid robots and AI agents) - CAD Model - Screenshots](../../../../../)

asu-preview-front
![](../../../../../../CAD-models/air-separation-unit-automated-with-robots-ai-agents/tmp/asu-preview-front.jpg)

asu-preview-back
![](../../../../../../CAD-models/air-separation-unit-automated-with-robots-ai-agents/tmp/asu-preview-back.jpg)

asu-preview-top
![](../../../../../../CAD-models/air-separation-unit-automated-with-robots-ai-agents/tmp/asu-preview-top.jpg)

End-to-end engineering, robotics, multi-agent AI, simulation, and 1:1 parametric 3D CAD design for StarASU-1200 — a modular, 100% lights-out Air Separation Unit (ASU) engineered to produce rocket-grade densified LOX and LN₂ for SpaceX Starship + Super Heavy launches.

## 1. Live 3D CAD Models & Interactive Digital-Twin Dashboard

- **Full 7-Zone Autonomous ASU Facility (`96 m × 64 m × 42.6 m`, 234 parts, 8 active humanoids)** — built from [asu_plant_assembly.py](../../../../../../CAD-models/air-separation-unit-automated-with-robots-ai-agents/src/asu_plant_assembly.py)
- **Hero Close-Up 1 — Zone 1 Air Intake Filter Cassette Swap (8° robot ramp + quick-latch cassettes)** — built from [detail_scenes.py](../../../../../../CAD-models/air-separation-unit-automated-with-robots-ai-agents/src/detail_scenes.py)
- **Hero Close-Up 2 — Zone 4 67 K LOX Subcooler Valve Manifold (extended-stem D-ring actuation + FLIR scan)** — built from [detail_scenes.py](../../../../../../CAD-models/air-separation-unit-automated-with-robots-ai-agents/src/detail_scenes.py)
- **Interactive Engineering & Multi-Agent Control Dashboard (Standalone HTML Artifact)**: Open [asu_control_dashboard.html](../../../../../../CAD-models/air-separation-unit-automated-with-robots-ai-agents/asu_control_dashboard.html) to tune train count/ambient conditions/tariffs live, inspect every unit on the interactive 7-zone PFD, explore the 5-tier AI + SIL-3 stack, and replay all 5 autonomous fault-recovery scenarios.

## 2. Core Engineering Highlights (Verified by Executable Models)

| Subsystem | Design Selection & Verified Performance | Source |
| --- | --- | --- |
| **Cryogenic Process** | Pumped-LOX (Internal Compression) Linde Double-Column + closed-loop N₂ Claude liquefier (eliminates hot high-pressure GOX compressors & lube-oil fire hazards). Produces 1,200 TPD LOX (`≥99.7 wt% O₂`, `97.5%` recovery) + 280 TPD LN₂ per train (`3.33 days/launch` per train; 3 trains = daily Starship launch cadence). | [01_process_and_cryo_design.md](../../../../../../CAD-models/air-separation-unit-automated-with-robots-ai-agents/docs/01_process_and_cryo_design.md), [asu_process_model.py](../../../../../../CAD-models/air-separation-unit-automated-with-robots-ai-agents/sim/asu_process_model.py) |
| **Starship 67 K Subcooling & Storage** | Twin `2,000 t` vacuum-perlite LOX spheres (`17.54 m` OD, `4,000 t` full-stack buffer) + `500 t` LN₂ sphere (`12.62 m` OD) + `0.22 bar` (`65.5 K`) subatmospheric LN₂-bath subcooler removing `178.46 GJ/launch` (`789.7 t LN₂`) to densify LOX from `91 K → 67 K` (`1,245 kg/m³`). | [storage_and_subcooling.py](../../../../../../CAD-models/air-separation-unit-automated-with-robots-ai-agents/src/storage_and_subcooling.py) |
| **Energy, Dry Cooling & Sabatier CO₂** | `39.58 MW` net electrical load (`641.8 kWh/t` total liquid; $37.99/t LOX or $151,968/launch at $48/MWh), zero-water 10-bay dry coolers, `19.8 MWh` grid-forming BESS for 30-min cryo ride-through, and a `3.35 TPD` dry CO₂ slip-stream from PPU regeneration to seed a companion Sabatier LCH₄ plant. | [asu_design_summary.json](../../../../../../CAD-models/air-separation-unit-automated-with-robots-ai-agents/sim/asu_design_summary.json), [utilities_and_power.py](../../../../../../CAD-models/air-separation-unit-automated-with-robots-ai-agents/src/utilities_and_power.py) |
| **Design-for-Humanoids (DfH) & Fleet** | 10 `OPT-CRYO` humanoids (`8 active` at `47.7%` steady utilization across `74.0 robot-hr/day` + `2 reserve`, keeping `≥3` surge bots immediately dispatchable). Zero ladders/stairs (`≤8°` ramps), all valves/latches at `Z = 1,150 mm`, `≤18 kg` cassettes/LRUs, `≤25 N·m` orange extended-stem D-ring cryo handwheels, ASTM G93 PFPE (Krytox) lubrication, heated gaiters, sealed `+50 Pa` N₂ emergency purge, and 8 UWB/AprilTag localization pylons. | [02_humanoid_robotics_dfh.md](../../../../../../CAD-models/air-separation-unit-automated-with-robots-ai-agents/docs/02_humanoid_robotics_dfh.md), [cryo_humanoid.py](../../../../../../CAD-models/air-separation-unit-automated-with-robots-ai-agents/src/cryo_humanoid.py) |
| **Multi-Agent AI & Air-Gapped SIL-3** | 5-tier zero-trust architecture: Tier 0 IEC 61511 SIL-3 TMR Safety PLC physically isolated behind a concrete firewall + unidirectional optical data diode (AI has read-only access), Tier 1 DCS/LOTO, Tier 2 deterministic Formal Safety Verifier Shield, Tier 3 local air-gapped GPU cluster (Launch/Grid Orchestrator, Physics-Informed Cryo MPC, PHM Diagnostics, Fleet Dispatcher), and Tier 4 onboard VLA controllers. | [03_ai_agents_and_safety.md](../../../../../../CAD-models/air-separation-unit-automated-with-robots-ai-agents/docs/03_ai_agents_and_safety.md), [multi_agent_sim.py](../../../../../../CAD-models/air-separation-unit-automated-with-robots-ai-agents/sim/multi_agent_sim.py) |

## 3. Project Files Written

- **Overview & Engineering Dossier**: 
  - [README.md](../../../../../../CAD-models/air-separation-unit-automated-with-robots-ai-agents/README.md), 
  - [01_process_and_cryo_design.md](../../../../../../CAD-models/air-separation-unit-automated-with-robots-ai-agents/docs/01_process_and_cryo_design.md), 
  - [02_humanoid_robotics_dfh.md](../../../../../../CAD-models/air-separation-unit-automated-with-robots-ai-agents/docs/02_humanoid_robotics_dfh.md), 
  - [03_ai_agents_and_safety.md](../../../../../../CAD-models/air-separation-unit-automated-with-robots-ai-agents/docs/03_ai_agents_and_safety.md)

- **Executable Simulators & Outputs**: 
  - [asu_process_model.py](../../../../../../CAD-models/air-separation-unit-automated-with-robots-ai-agents/sim/asu_process_model.py), 
  - [asu_design_summary.json](../../../../../../CAD-models/air-separation-unit-automated-with-robots-ai-agents/sim/asu_design_summary.json), 
  - [multi_agent_sim.py](../../../../../../CAD-models/air-separation-unit-automated-with-robots-ai-agents/sim/multi_agent_sim.py), 
  - [agent_sim_results.json](../../../../../../CAD-models/air-separation-unit-automated-with-robots-ai-agents/sim/agent_sim_results.json)

- Parametric 3D CAD Modules (src/): 
  - [asu_plant_assembly.py](../../../../../../CAD-models/air-separation-unit-automated-with-robots-ai-agents/src/asu_plant_assembly.py), 
  - [detail_scenes.py](../../../../../../CAD-models/air-separation-unit-automated-with-robots-ai-agents/src/detail_scenes.py), 
  - [site_foundation.py](../../../../../../CAD-models/air-separation-unit-automated-with-robots-ai-agents/src/site_foundation.py), 
  - [air_compression_skid.py](../../../../../../CAD-models/air-separation-unit-automated-with-robots-ai-agents/src/air_compression_skid.py), 
  - [ppu_adsorbers.py](../../../../../../CAD-models/air-separation-unit-automated-with-robots-ai-agents/src/ppu_adsorbers.py), 
  - [cryo_cold_box.py](../../../../../../CAD-models/air-separation-unit-automated-with-robots-ai-agents/src/cryo_cold_box.py), 
  - [storage_and_subcooling.py](../../../../../../CAD-models/air-separation-unit-automated-with-robots-ai-agents/src/storage_and_subcooling.py), 
  - [utilities_and_power.py](../../../../../../CAD-models/air-separation-unit-automated-with-robots-ai-agents/src/utilities_and_power.py), 
  - [robotics_and_ai_hub.py](../../../../../../CAD-models/air-separation-unit-automated-with-robots-ai-agents/src/robotics_and_ai_hub.py), 
  - [cryo_humanoid.py](../../../../../../CAD-models/air-separation-unit-automated-with-robots-ai-agents/src/cryo_humanoid.py), 
  - [constants.py](../../../../../../CAD-models/air-separation-unit-automated-with-robots-ai-agents/src/lib/constants.py), 
  - [primitives.py](../../../../../../CAD-models/air-separation-unit-automated-with-robots-ai-agents/src/lib/primitives.py)

## 4. Verification Results & Design Assumptions

- **Thermodynamic & Multi-Agent Simulations**: `python3 sim/asu_process_model.py` passed all mass conservation, liquefaction specific-energy, subcooler heat-balance, and fleet utilization assertions. `python3 sim/multi_agent_sim.py` passed all 5 HAZOP & adversarial safety scenarios (`SC1` MAC salt-air filter swap, `SC2` PPU valve LRU swap, `SC3` C₂H₂ early guard + unconditional SIL-3 `ESD-101` trip verification, `SC4` O₂ enrichment block & sealed N₂-purge valve isolation, `SC5` adversarial setpoint & SIL-3 override rejection).
- **3D CAD Geometry & Interference Checks**:
  - `cad model interference` passed with 0 overlapping pairs on 
    - `zone1_air_compression` (44 parts), 
    - `zone2_ppu_adsorbers` (40 parts), 
    - `zone3_cryo_cold_box` (19 parts), 
    - `zone5_utilities_and_power` (18 parts), 
    - `zones6_7_robotics_and_ai_hub` (15 parts), 
    - `humanoid_filter_swap_scene` (33 parts), 
    - `humanoid_cryo_valve_scene` (35 parts, including the subcooler manifold), 
    - `cryo_humanoid_patrol`, 
    - and `cryo_humanoid_charging`.
  - `cad model inspect` on the 234-part root assembly (`starship_autonomous_asu`) verified exact `96,000 × 64,000 × 42,620 mm` bounds, valid materials, and zero inverted solids; `iso`, `top`, and `back` snapshots confirmed all placements, cutaway internals, pipe routing, and robot stances.
  - **Scope Not Checked**: Exact full-scene interference on `storage_and_subcooling` returned `NOT CHECKED (over_memory > 4096 MB)` due to fine-tolerance meshing of the 17.54 m Horton spheres at 1:1 mm scale (its subcooler/robot manifold passed inside `humanoid_cryo_valve_scene`). No manufacturing DFM check was run because no single part fabrication process was requested.
- **Key Assumptions**: Sized for an Earth coastal launch site (`32 °C, 80% RH`, Starbase profile) at `4,000 t` gross LOX and `930 t` LN₂ per Starship Block 2/3 stack, and assumes humanoid units meet industrial 22 kg payload / 25 N·m torque / ASTM G93 PFPE cleanliness specs. Because atmospheric CO₂ is only 420 ppmv, bulk LCH₄ production for Starship would still require dedicated Direct Air Capture or methane supply alongside the ASU's `3.35 TPD` CO₂ slip-stream.

If you would like to iterate on this design — for example exporting STEP/GLB/engineering drawings, adding articulated kinematics to the humanoid/filter-swap mechanisms, scaling to a 3-train daily-launch farm, or adding a companion Direct Air Capture + Sabatier LCH₄ module — let me know where you want to zoom in next!

### [ASU Control Dashboard](../../../../../../CAD-models/air-separation-unit-automated-with-robots-ai-agents/asu_control_dashboard.html)

Interactive StarASU-1200 Autonomous Starship Air Separation Unit Engineering & Multi-Agent Control Dashboard. Features a live parametric thermodynamic / cadence calculator with clickable 7-zone PFD, interactive 5-tier Multi-Agent AI + air-grapped SIL-3 safety architecture explorer, animated 5-scenario autonomous fault & humanod recovery...

asu_back
![](../../../../../../CAD-models/air-separation-unit-automated-with-robots-ai-agents/tmp/asu_back.png)

asu_iso
![](../../../../../../CAD-models/air-separation-unit-automated-with-robots-ai-agents/tmp/asu_iso.png)

asu_iso_final
![](../../../../../../CAD-models/air-separation-unit-automated-with-robots-ai-agents/tmp/asu_iso_final.png)

asu_iso_verified
![](../../../../../../CAD-models/air-separation-unit-automated-with-robots-ai-agents/tmp/asu_iso_verified.png)

asu_top
![](../../../../../../CAD-models/air-separation-unit-automated-with-robots-ai-agents/tmp/asu_top.png)

detail_cryo_valve
![](../../../../../../CAD-models/air-separation-unit-automated-with-robots-ai-agents/tmp/detail_cryo_valve.png)

detail_cryo_valve_final
![](../../../../../../CAD-models/air-separation-unit-automated-with-robots-ai-agents/tmp/detail_cryo_valve_final.png)

detail_filter_swap
![](../../../../../../CAD-models/air-separation-unit-automated-with-robots-ai-agents/tmp/detail_filter_swap.png)

detail_filter_swap_final
![](../../../../../../CAD-models/air-separation-unit-automated-with-robots-ai-agents/tmp/detail_filter_swap_final.png)
