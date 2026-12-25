# 02 — Design-for-Humanoids (DfH) & Autonomous Robotics Operations

**Fleet Designation:** `OPT-CRYO` Industrial Humanoid Fleet (10 Units per 1,200 TPD Train)  
**CAD Reference Models:** [cryo_humanoid.py](../src/cryo_humanoid.py) · [detail_scenes.py](../src/detail_scenes.py)  
**Workload Verification:** [asu_process_model.py](../sim/asu_process_model.py)

---

## 1. Why Humanoid Robots Instead of Fixed Automation Alone?

In a modern cryogenic ASU, **~99% of steady-state control** is handled natively by DCS/PLC regulatory loops, VFDs, automated switching valves, and online gas chromatographs. However, industrial gas plants still require **15–25 human operators and maintenance technicians on-site 24/7** to close the **"last 1% lights-out gap"**:

- Unstructured sensory inspection (spotting frost/sweating cold spots on vacuum insulation, listening for ultrasonic micro-leaks or bearing whine, reading local Bourdon backup gauges).
- High-frequency consumables & coastal upkeep (swapping salt-loaded MAC HEPA/coalescer air filters, de-icing ambient vaporizer star-fins, drawing GC grab samples to verify trace acetylene).
- Modular Line-Replaceable Unit (LRU) corrective maintenance (replacing stiction-prone PPU valve actuators, pressure transmitters, solenoid pilot blocks, and fan drive belts).
- Abnormal & emergency physical intervention (turning manual extended-stem cryogenic isolation valves during O₂-enrichment events where human entry is prohibited or lethal).

Building bespoke fixed robotics at every one of 200+ valves, filters, and instruments would cost more than the ASU itself. Deploying a standardized **general-purpose bipedal humanoid fleet** paired with **Design-for-Humanoids (DfH)** plant engineering collapses all physical maintenance onto a single universal embodied platform.

---

## 2. Plant-Wide Design-for-Humanoids (DfH) Standards

Every piece of process equipment in `StarASU-1200` is engineered from day one around humanoid kinematics (`1,750 mm` stature, `22 kg` two-hand payload ceiling, `25 N·m` continuous wrist torque):

| DfH Engineering Rule | Quantitative Spec | Where Applied in CAD |
| --- | --- | --- |
| **Zero Vertical Ladders / Stairs** | Max `8.0°` non-slip ramps (`≤1:7.1` slope) with `950 mm` side curbs | Zone 0 containment bund crossover (`7.79°`), Zone 1 Filter House deck (`7.88°`) |
| **Standardized HSI Height** | All manual valves, gauges, grab-sample ports & latches at **`Z = 1,150 ± 150 mm`** | Zone 2 PPU manifold, Zone 3 LOX pump GC panel, Zone 4 Subcooler manifold |
| **Extended-Stem Cryo Valves** | `360 mm` frost-free thermal bonnet + geared **`≤25 N·m`** HSI-orange D-ring handwheel | `cryo_valve_unit` across Zones 2, 3, and 4 |
| **Humanoid-Weighted Consumables** | Every field-swappable module **`≤18 kg`** with quarter-turn captive latches & dual grab bars | Zone 1 Air Intake Filter House (`12 × 16 kg` cassettes), Zone 2 `18 kg` actuator LRUs |
| **Clear Bipedal Corridors** | `4.0 m` central E–W transit spine + `≥2.4 m` equipment service aisles | Site-wide yellow lane markings; overhead pipe racks raised to `Z = 5,400 mm` |
| **Multimodal Navigation Infrastructure** | `8` UWB + AprilTag visual-inertial pylons at corridor intersections (`±15 mm` localization) | Works seamlessly in dense coastal fog, steam/LN₂ boil-off plumes, and night ops |
| **Color-Coded Affordances** | High-contrast **HSI Orange (`#F26419`)** exclusively marks robot-graspable handles, latches, and valves | Accelerates onboard Vision-Language-Action (VLA) affordance detection |

---

## 3. Cryo-Hardened Humanoid Adaptation Specification (`OPT-CRYO`)

Standard factory humanoids cannot survive `-196 °C` cryogenic plumes or **oxygen-enriched (`>23.5% O₂`) atmospheres**, where ordinary hydrocarbon greases, lithium-ion vent sparks, or polymer dust ignite explosively. Every `OPT-CRYO` unit integrates a mandatory cryogenic & oxygen-service hardening kit:

1. **Zero Hydrocarbon Lubricants (O₂-Service Cleanliness):** All exterior wrist, hand, elbow, knee, and ankle bearings and gearboxes are factory-cleaned to **ASTM G93 Level A** and lubricated exclusively with **perfluoropolyether (PFPE / Krytox)** grease — chemically inert even in 100% liquid oxygen.
2. **Heated Fluorosilicone Joint Gaiters:** Gold-jacketed flexible thermal bellows over knees, hips, shoulders, elbows, and wrists maintain actuator internal temperatures `> +5 °C` during `-60 °C` cold-plume exposure for up to 45 minutes per sortie.
3. **Non-Sparking PTFE-Padded Dexterous Hands:** Copper-beryllium (`CuBe`) structural palm inserts with Virgin PTFE high-friction cryo-grip pads prevent frictional sparking on carbon-steel valve handwheels and piping.
4. **Positive-Pressure Sealed N₂ Micro-Purge Enclosure (Emergency Mode):** Internal battery, motor-inverter, and compute bays are hermetically sealed (`IP67`) and maintain `+50 Pa` dry nitrogen overpressure (recharged at the Bot-Bay dock) so oxygen-enriched plumes cannot contact electronics.
5. **Chest Safety & Metrology Sensor Pod:** Real-time electrochemical `O₂%` (`0–30%`) and catalytic/IR `CH₄` ambient detectors, dual-band `FLIR` radiometric thermal camera (`-40 °C` to `+300 °C`), 3D solid-state LiDAR, and stereo RGB head optics.
6. **Hot-Swap Dorsal Battery Pack (`3.5 hr` Cryo Duty):** `3.2 kWh` LFP (lithium iron phosphate — thermally stable, non-propagating chemistry) pack swapped robotically in `< 90 seconds` at the Bot-Bay stalls.

---

## 4. Quantitative Fleet Sizing & Daily Mission Profile

From [asu_process_model.py](../sim/asu_process_model.py), total physical workload for a 1,200 TPD coastal train is **`74.0 robot-hours / day`**:

| Mission Category | Daily Workload (`hr/day`) | Cadence / Trigger | Primary Tool Loadout |
| --- | ---: | --- | --- |
| Continuous Cryo & Thermal Patrols | `24.0` | 1 full 7-zone loop / hour (`24/7`) | Head FLIR + chest O₂/CH₄ sensor pod |
| Rotating Machinery Acoustic & Vib Rounds | `16.0` | Every 3 hr on MAC, BAC, expanders, pumps, fans | Ultrasonic leak wand + triaxial piezo probe |
| Coastal Salt-Air Filter Cassette PM | `6.5` | ΔP > 12 mbar (~12 cassettes/day peak salt mist) | Dual PTFE cassette gripper |
| PPU Valve, Transmitter & GC Grab-Sample PM | `8.0` | Scheduled calibration & C₂H₂ verification | CuBe torque wrench + sealed GC sample bomb |
| Ambient Vaporizer De-Icing & Manual Valve Exercise | `7.5` | Frost-thickness vision trigger / weekly stem exercise | Pneumatic dry-N₂ de-icing lance |
| Unscheduled Corrective Maintenance (MTBF Buffer) | `12.0` | Actuator LRU swaps, leak isolation, abnormal recovery | VLM spares cart + full tool crib |
| **Total Daily Mission Load** | **`74.0 hr/day`** | — | — |

- **Effective Shift Availability per Active Humanoid:** `24 hr × 0.85` (3.5 hr sortie / 0.5 hr hot-swap & warm frost-soak cycle) `× 0.95` mechanical reliability = **`19.38 hr / day`**.
- **Fleet Architecture (10 Total Units):**
  - **8 Operational Units** (`47.7%` steady-state utilization → **always ≥3–4 idle/charged surge units** ready for simultaneous multi-zone emergencies!):
    - `3×` **Cryo-Inspection & Metrology** (`OPT-01, 03, 05`)
    - `3×` **Mechanical, Valve & Filter Maintenance** (`OPT-02, 04, 06`)
    - `2×` **Electrical, Instrumentation & Sealed Emergency Response** (`OPT-07, 08`)
  - **2 Depot Reserve / Overhaul Units** (`OPT-09, 10`) rotating through automated diagnostic calibration and PFPE gaiter inspection inside **Zone 6 Bot-Bay**.

---

## 5. Zone 6 Bot-Bay Support Cycle

Every humanoid returning from cryogenic Zones 3 or 4 passes through the **Thermal-Soak & Frost Decontamination Airlock** (dry warm `N₂` blow-off at `45 °C` for 8 minutes) to sublimate condensed ice before entering the climate-controlled Bot-Bay. Inside the Bot-Bay, an **Automated Vertical Lift Module (VLM)** dispenses pre-kitted filter cassettes, actuator LRUs, pressure transmitters, and O₂-cleaned gaskets directly at `Z = 1,150 mm` for autonomous pickup.
