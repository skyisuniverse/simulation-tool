# Humanoid Robot Quick-Swap Torso Battery Pack (50.4 V / 2.02 kWh)

A modular, production-style parametric 3D CAD assembly of a rear-insertion **14S8P (50.4 V nominal, 40 Ah, 2.016 kWh)** quick-swap torso battery pack engineered for full-size humanoid robots.

## Design Gallery

Rear armor heatsink face — locked state with flush carry handle, extended locking pawls, SoC light-pipe, wake halo button, and sealed service port

![Rear armor heatsink face — locked state with flush carry handle, extended locking pawls, SoC light-pipe, wake halo button, and sealed service port](../../CAD-models/battery-pack-for-a-humanoid-robot/tmp/final_rear_locked.png)

Front torso-mating face — recessed aerospace truss plate and EPDM-sealed 160 A blind-mate power/signal/HVIL dock with twin stainless guide pins

![Front torso-mating face — recessed aerospace truss plate and EPDM-sealed 160 A blind-mate power/signal/HVIL dock with twin stainless guide pins](../../CAD-models/battery-pack-for-a-humanoid-robot/tmp/final_front_dock.png)

Unlocked / hot-swap carry pose — bail handle pivoted 90 deg upward with dual stainless locking pawls fully retracted flush inside chassis

![Unlocked / hot-swap carry pose — bail handle pivoted 90 deg upward with dual stainless locking pawls fully retracted flush inside chassis](../../CAD-models/battery-pack-for-a-humanoid-robot/tmp/final_rear_unlocked.png)

Internal cutaway (front cover and front TIM hidden) — 14S8P 21700 matrix, serpentine nickel-clad copper busbars, orange HV PEEK risers, BMS PCB, and PDU bridges

![Internal cutaway (front cover and front TIM hidden) — 14S8P 21700 matrix, serpentine nickel-clad copper busbars, orange HV PEEK risers, BMS PCB, and PDU bridges](../../CAD-models/battery-pack-for-a-humanoid-robot/tmp/final_internals.png)

Mid-plane X=0 cross-section — 14 staggered cell rows, dual honeycomb trays, busbar-TIM-armor thermal path, BMS bay isolation bulkhead, and recessed handle

![Mid-plane X=0 cross-section — 14 staggered cell rows, dual honeycomb trays, busbar-TIM-armor thermal path, BMS bay isolation bulkhead, and recessed handle](../../CAD-models/battery-pack-for-a-humanoid-robot/tmp/final_section.png)


---

## System Specifications

| Category | Parameter | Value / Architecture |
| --- | --- | --- |
| **Cell Architecture** | Topology & Format | **14S8P** — 112 × 21700 cylindrical Li-ion cells (`21.2 × 70.2 mm`, 5.0 Ah / 3.6 V nominal) |
| **Electrical** | Voltage Range | **50.4 V** nominal (`42.0 V` cutoff – `58.8 V` full charge) |
| **Energy & Power** | Capacity & Output | **40 Ah / 2.016 kWh**; **160 A** continuous (~8.0 kW) / **300 A** peak (~15 kW) |
| **Envelope (Locked)** | Body / Overall | Body `236 × 95.8 × 376 mm` (`8.5 L`); `252 × 104.8 × 376 mm` over extended pawls & guide pins |
| **Envelope (Unlocked)** | Carry Pose | `236 × 104.8 × 415 mm` (pawls retracted `1.0 mm` inside walls; `33+ mm` gloved handle clearance) |
| **Mass & Dynamics** | Total CAD Mass | **15.39 kg** (584 parts, 66 distinct geometries, 0 unweighed parts) |
| **Center of Mass** | `(X, Y, Z)` | **`(-0.86, +1.62, 175.75) mm`** (within `0.36%` of sagittal centerline `X = 0`) |
| **Inertia Tensor** | `(Ixx, Iyy, Izz)` | **`(0.1773, 0.2320, 0.0788) kg·m²`** about CoM |
| **Insertion & Locking** | Mechanism | `-Y` rear slide-in on dual side guide tracks + bottom shear key; coupled `0–90°` bail handle retracts dual `9.0 mm` stroke stainless pawls |
| **Thermal Management** | Heat Rejection | Axial cell-end conduction through busbars & 2.0 mm dielectric silicone TIM pads into front mating plate & rear 13-fin CNC heatsink; dedicated BMS MOSFET aluminum thermal pedestal |
| **Safety & Protection** | Protections | 6 mm bulkhead isolating cells from BMS/PDU; IP2X finger-safe power shrouds; shorter last-mate/first-break HVIL pins; 200 A bolt-down HV fuse; flush ePTFE IP67 breather/burst vent |

---

## Subsystem Architecture & Source Map

```mermaid
flowchart TD
    PACK["battery_pack.py<br/>Root Assembly + Latch Kinematics"]
    SPEC["lib/spec.py<br/>Shared Dimensions & Electrical Stack-Up"]
    CHASSIS["chassis.py<br/>6061-T6 Exoskeleton + IP67 Vent"]
    CELLS["cell_module.py<br/>112x 21700 + Holders + Serpentine Busbars + Risers + TIM"]
    BMS["bms_assembly.py<br/>BMS PCB + 12x MOSFETs + Shunt + 200A Fuse + PDU Bridges"]
    DOCK["connector_dock.py<br/>160A Blind-Mate Blades + 8 Signal/HVIL Pins + Guide Pins"]
    COVERS["covers.py<br/>Front Truss Cover + Rear Heatsink Armor + UI + 36x M4"]
    LATCH["latch_mechanism.py<br/>Articulated Bail Handle + Axle + Dual Locking Pawls"]

    PACK --> CHASSIS & CELLS & BMS & DOCK & COVERS & LATCH
    CHASSIS & CELLS & BMS & DOCK & COVERS & LATCH -.-> SPEC
```

1. **Structural Exoskeleton ([chassis.py](file:///Users/cybyrynth/MyDocuments/apps/test/battery-pack-for-a-humanoid-robot/src/chassis.py))**
   - Unibody CNC 6061-T6 anodized aluminum frame (`2.45 kg`) dividing the pack into an isolated lower **Cell Bay** (`Z = 8..296 mm`) and upper **BMS/PDU Bay** (`Z = 302..350 mm`) via a 6 mm structural bulkhead.
   - Integrates horizontal slide-in torso guide tracks on `±X`, CNC truss weight-relief side pockets, bottom lateral shear key slot, integral BMS PCB standoffs, coaxial handle pivot journals, dual locking-pawl bores, 36 × M4 cover threaded holes, and a flush-recessed stainless ePTFE breather/burst vent.
2. **14S8P Cell Module ([cell_module.py](file:///Users/cybyrynth/MyDocuments/apps/test/battery-pack-for-a-humanoid-robot/src/cell_module.py))**
   - 112 × 21700 cells (`7.67 kg`) in a staggered hexagonal 14-row × 8-column array oriented front-to-back along `Y` to minimize torso thickness and expose both terminal planes for direct thermal extraction.
   - Alternating row polarity enables a clean serpentine interconnect: 7 rear and 6 front nickel-clad copper bridge busbars (`9.4 mm` creepage clearance) plus front `B-` and `B+` collectors feeding 48 mm² HV PEEK-insulated copper risers up the left/right chases into the BMS bay alongside a vertical FR4 balance-sense/NTC strip.
3. **Smart BMS & Solid-State PDU ([bms_assembly.py](file:///Users/cybyrynth/MyDocuments/apps/test/battery-pack-for-a-humanoid-robot/src/bms_assembly.py))**
   - 4-layer FR4 BMS PCB (`194 × 40 × 2 mm`) carrying 12 back-to-back power MOSFETs, a 0.25 mΩ manganin current shunt, a 200 A ceramic bolt-down HV fuse, 3 DC-link capacitors, twin precharge resistors, AFE/MCU/isolated CAN-FD silicon, balance sense header, and heavy solid copper PDU bridges straight to the blind-mate dock blades.
   - Rear PCB face integrates the 5-LED SoC fuel gauge, tactile wake switch, diagnostic USB-C/charge port, and a CNC aluminum thermal pedestal + dual TIM pads conducting MOSFET switching heat directly to the rear heatsink armor.
4. **Blind-Mate Docking Connector ([connector_dock.py](file:///Users/cybyrynth/MyDocuments/apps/test/battery-pack-for-a-humanoid-robot/src/connector_dock.py))**
   - PBT-GF30 shrouded housing sealed with an HV-orange EPDM bezel on the front (`-Y`) mating face.
   - Twin chamfered stainless alignment guide pins engage `5.0 mm` ahead of the shroud (`9.0 mm` ahead of the recessed silver-plated 42 mm² power blades); 8 gold-plated signal pins include 2 shorter (`2.0 mm` recessed) last-mate/first-break HVIL pins.
5. **Thermal Covers & Rear Armor UI ([covers.py](file:///Users/cybyrynth/MyDocuments/apps/test/battery-pack-for-a-humanoid-robot/src/covers.py))**
   - Front (`-Y`) CNC aluminum cover (`1.03 kg`) with external truss pockets and 18 flush-recessed M4 fasteners.
   - Rear (`+Y`) sculpted anodized heatsink armor (`1.69 kg`) with 13 main vertical convection fins, 5 upper-left MOSFET fins, diffused emerald SoC light-pipe bar, recessed wake button with cyan halo ring, and HV-orange tethered waterproof service port plug.
6. **Coupled Quick-Release Latch ([latch_mechanism.py](file:///Users/cybyrynth/MyDocuments/apps/test/battery-pack-for-a-humanoid-robot/src/latch_mechanism.py) & [battery_pack.py](file:///Users/cybyrynth/MyDocuments/apps/test/battery-pack-for-a-humanoid-robot/src/battery_pack.py))**
   - `RevoluteJoint` (`handle`, `0–90°`) coupled via `rack_and_pinion_pair` (`latch`, `0.1 mm/deg`) to twin `LinearJoint` stainless locking pawls (`left_pawl_slide`, `right_pawl_slide`, `9.0 mm` stroke) with 45° slam-latch noses. Includes named states `locked`, `unlocked`, and motion sequence `unlock_cycle`.

---

## Verification Summary

| Check | Scope | Result |
| --- | --- | --- |
| **Exact B-Rep Interference** | All 584 parts at 4 poses (`as built`, `locked`, `{"latch": 45}`, `unlocked`; 10,266 candidate box pairs) | **PASS (`OK`)** — 0 overlapping pairs |
| **Mating Contact Verification** | 22 structural, thermal, electrical & UI mating pairs via `closest_points` | **PASS** — all 22 pairs measure `0.0000 mm` gap |
| **Kinematic Envelope Check** | `locked` vs `unlocked` poses | **PASS** — pawls `±126.0 mm` (locked) → `±117.0 mm` (1.0 mm recessed unlocked); handle `Z_max` `373.5 mm` → `415.0 mm` |
| **Solid & Material Integrity** | Server inspection across all 584 leaf parts | **PASS** — 0 inverted solids, 0 unweighed parts |

### Assumptions & Unchecked Scope
- **Manufacturing process not specified**: No DFM check (`cad model dfm`) was run, and no draft angles, casting fillets, or shop-specific tool radii were forced onto the billet-style geometry. The structural housing suits 3-axis CNC machining (for prototypes/low volume) or high-pressure die-casting with post-machining (for mass production, which could also cut ~1.5–2.5 kg of enclosure mass to raise pack specific energy from `131 Wh/kg` toward `160+ Wh/kg`).
- **Continuous path between tested poses**: Interference was checked at `0°`, `45°`, and `90°` along `unlock_cycle`; intermediate angles between those samples were not swept individually (though the pawl slides are strictly linear inside constant-section guide bores and the handle sweep clears the open top pocket).
- **No structural FEA, thermal CFD, or PCB ERC/DRC yet**: Mechanical drop/shock loads, thermal rise at 160 A continuous discharge, and KiCad schematic/PCB layout remain available next steps.
