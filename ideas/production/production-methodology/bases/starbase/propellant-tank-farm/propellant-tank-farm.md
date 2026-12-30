# Propellant Tank Farm

[Propellant Tank Farm - CAD Model](../../../../../../CAD-models/starship-propellant-tank-farm-with-ai-&-robots) (generated with [text-to-cad](ideas/techstack/text-to-cad/text-to-cad.md))

[Propellant Tank Farm - CAD Model - Screenshots](../../../../../../CAD-models/starship-propellant-tank-farm-with-ai-&-robots/tmp)

Project CRYO-AUTON, a complete Autonomous Starbase Starship Propellant Tank Farm operated end-to-end by cryo-hardened humanoid robots, collaborative overhead gantry automation, and a hierarchical 6-Agent AI swarm bounded by a hard-wired IEC 61511 SIL-3 safety barrier.

The design is delivered in three integrated parts: a 1:1 scale parametric 3D CAD assembly (501 parts, 32 live articulated joints), a full engineering & AI/robotics specification, and an interactive operations & sizing blueprint dashboard.

## 1. 3D CAD Models (1:1 Scale, mm, +Z Up)

### Parametric CAD Source Files:

- [constants.py](../../../../../../CAD-models/starship-propellant-tank-farm-with-ai-&-robots/src/constants.py) — Shared site coordinates, clearances, and ASME A13.1 / Starbase fluid color palette
- [cryo_tanks.py](../../../../../../CAD-models/starship-propellant-tank-farm-with-ai-&-robots/src/cryo_tanks.py) — 9 m Starship-derived vertical LOX/LCH4 cryo-shell tanks, 19 m horizontal LN2 subcooler & LCH4 BOG recondenser bullets, and 6.4 m finned aluminum ambient vaporizer banks
- [process_skids.py](../../../../../../CAD-models/starship-propellant-tank-farm-with-ai-&-robots/src/process_skids.py) — Subcooler + 3-pump VFD cryogenic transfer skids, humanoid-ergonomic valve manifolds (400 mm handwheels at Z = 1,150 mm + cyan AR fiducial displays), and 32 m derrick methane flare stack with knock-out drum
- [cryo_humanoid.py](../../../../../../CAD-models/starship-propellant-tank-farm-with-ai-&-robots/src/cryo_humanoid.py) — Articulated CRYO-BOT Gen-3 humanoid with sculpted cryo-kevlar armor, gold MLI thermal collar, dorsal Ex-p GN2GN2​ positive-pressure purge bottles, chest LiDAR/FLIR pod, and named operational poses (patrol, valve_operate, thermal_scan, charging)
- [automation_hub.py](../../../../../../CAD-models/starship-propellant-tank-farm-with-ai-&-robots/src/automation_hub.py) — Blast-hardened AI Cortex Bunker (GPU chillers + Starlink/mesh radome + ESD spire), open-bay 4-stall Bot-Bay (inductive charging, Warm-GN2GN2​ defrost hood, battery/tool-swap rack), Water Deluge Pump House, 4 corner 16 m FLIR/LiDAR/TDLAS sensor masts, and articulated overhead robotic Maintenance Gantry (bridge_y, trolley_x LinearJoints)
- [site_infrastructure.py](../../../../../../CAD-models/starship-propellant-tank-farm-with-ai-&-robots/src/site_infrastructure.py) — 104 m × 72 m reinforced concrete pad, central 9 m buttressed blast-separation wall, LOX & LCH4 containment dikes, North cryogenic pipe rack, 600 mm OLM Quick-Disconnect trunks, and elevated Z = 4.32 m humanoid inspection catwalk
- [tank_farm_assembly.py](../../../../../../CAD-models/starship-propellant-tank-farm-with-ai-&-robots/src/tank_farm_assembly.py) — Root facility assembly, close-up scenes, and autonomous_ops_showcase GLB animation

## 2. Engineering Specification & Interactive Blueprint Dashboard

- **Full Engineering & Multi-Agent AI Specification**: [DESIGN_SPEC.md](../../../../../../CAD-models/starship-propellant-tank-farm-with-ai-&-robots/DESIGN_SPEC.md)

  - Covers the ~5,000 t subcooled LOX (70 K) / LCH4 (95 K) mass & thermal sizing budget, NFPA 59A / ATEX Class I Div 1 physical zoning, CRYO-BOT Gen-3 Ex-p/Ex-d hardware & VLA manipulation stack, the 4-tier 6-Agent AI Architecture (Farm Orchestrator, Cryo-Process MPC, Predictive Diagnostics, Fleet Task-Allocation, Embodied VLA Skills, Safety & Formal Verification Guardian) strictly bounded above a non-AI IEC 61511 SIL-3 hard-wired safety PLC, nominal T-120m to T+30m ConOps, and FMEA.

- **Interactive System Blueprint & Simulator**: [starbase_tank_farm_dashboard.html](../../../../../../CAD-models/starship-propellant-tank-farm-with-ai-&-robots/starbase_tank_farm_dashboard.html)
  - Includes a live cryogenic tanking countdown simulator (with animated pipe flows and live robot tracking on the 104 m × 72 m layout), an interactive 4-tier Multi-Agent & SIL-3 inspector, one-click autonomous anomaly response drills (LCH4 Valve #3 Leak + Ice Lock, LOX Pump Cavitation + Gantry Swap, Robot Ex-p N2 Pressure Drop), and a live cryogenic/fleet sizing calculator.

## 3. Verification, Checks & Assumptions

- **Exact Geometric Interference** (`cad model interference`): Verified zero shared volume (`OK`) across every child model, all 5 poses of `cryo_humanoid`, all 4 poses of `maintenance_gantry`, both close-up scenes, and the complete 501-part `starbase_tank_farm` both as-built and with the overhead gantry repositioned (`bridge_y = -6,500`, `trolley_x = -1,350`).

- **Visual Snapshot Review**: Inspected rendered studio previews and plan views in [farm_iso_south.png](../../../../../../CAD-models/starship-propellant-tank-farm-with-ai-&-robots/tmp/farm_iso_south.png), [farm_iso_north.png](../../../../../../CAD-models/starship-propellant-tank-farm-with-ai-&-robots/tmp/farm_iso_north.png), [farm_top.png](../../../../../../CAD-models/starship-propellant-tank-farm-with-ai-&-robots/tmp/farm_top.png), [scene_valve_bot.png](../../../../../../CAD-models/starship-propellant-tank-farm-with-ai-&-robots/tmp/scene_valve_bot.png), [scene_cortex_botbay.png](../../../../../../CAD-models/starship-propellant-tank-farm-with-ai-&-robots/tmp/scene_cortex_botbay.png), and [humanoid_v2_front.png](../../../../../../CAD-models/starship-propellant-tank-farm-with-ai-&-robots/tmp/humanoid_v2_front.png), fixing elbow kinematic alignment, panel support posts, and pipe-rack girder clearances along the way.

- **Not Checked / Design Assumptions**: No structural FEA, cryogenic thermal/CFD simulation, ASME Section VIII pressure-vessel wall sizing, or DFM checks were run. Vessel shells and robot armor in the CAD geometry are represented as solid outer envelopes rather than thin-walled internal cavities, so true dry masses are documented in [DESIGN_SPEC.md](../../../../../../CAD-models/starship-propellant-tank-farm-with-ai-&-robots/DESIGN_SPEC.md).

Let me know if you'd like to export STEP/GLB deliverables (including the animated showcase GLB), add Blender photoreal renders, run structural FEA on the gantry or blast wall, or iterate on any specific subsystem!

#### [Starbase Tank Farm Dashboard](../../../../../../CAD-models/starship-propellant-tank-farm-with-ai-&-robots/starbase_tank_farm_dashboard.html)

Interactive Starbase Autonomous Propellant Tank Farm (Project CRYO-AUTON) Blueprint & Operations Simulator. Features a live 104 m x 72 m cryogenic site & tanking simulator (T-120 min to T+30 min), interactive 4-tier Multi-Agent AI & SIL-3 safety boundary explorer, CRYO-BOT Gen-3 humanoid fleet & autonomous anomaly response drills, ...

farm_iso_south
![](../../../../../../CAD-models/starship-propellant-tank-farm-with-ai-&-robots/tmp/farm_iso_south.png)

farm_iso_north
![](../../../../../../CAD-models/starship-propellant-tank-farm-with-ai-&-robots/tmp/farm_iso_north.png)

farm_top
![](../../../../../../CAD-models/starship-propellant-tank-farm-with-ai-&-robots/tmp/farm_top.png)

valve_manifold
![](../../../../../../CAD-models/starship-propellant-tank-farm-with-ai-&-robots/tmp/valve_manifold.png)

scene_valve_bot
![](../../../../../../CAD-models/starship-propellant-tank-farm-with-ai-&-robots/tmp/scene_valve_bot.png)

scene_cortex_botbay
![](../../../../../../CAD-models/starship-propellant-tank-farm-with-ai-&-robots/tmp/scene_cortex_botbay.png)

humanoid_back
![](../../../../../../CAD-models/starship-propellant-tank-farm-with-ai-&-robots/tmp/humanoid_back.png)

humanoid_v2
![](../../../../../../CAD-models/starship-propellant-tank-farm-with-ai-&-robots/tmp/humanoid_v2.png)

humanoid_valve
![](../../../../../../CAD-models/starship-propellant-tank-farm-with-ai-&-robots/tmp/humanoid_valve.png)
