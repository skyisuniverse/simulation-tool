# 01 — Cryogenic Air Separation Unit (ASU) Process & Mechanical Design

**System Designation:** StarASU-1200 (Modular Pumped-LOX Cryogenic Propellant Train)  
**Target Vehicle:** SpaceX Starship + Super Heavy (Block 2 / Block 3 Methalox Stack)  
**Operating Concept:** 100% Lights-Out Unmanned Operation (AI Agents + Cryo-Hardened Humanoid Fleet)  
**Verified Engineering Model:** [asu_process_model.py](../sim/asu_process_model.py) · [asu_design_summary.json](../sim/asu_design_summary.json)

---

## 1. Design Basis & Starship Propellant Requirements

Starship + Super Heavy operates on **subcooled liquid oxygen (LOX)** and **subcooled liquid methane (LCH₄)** at an oxidizer-to-fuel mass ratio near `3.6:1`. A full Block 2/3 stack consumes approximately `3,757 t` of onboard LOX plus ~6.5% launch-pad chilldown and boil-off losses, establishing a **4,000 metric tons gross LOX** budget per orbital launch alongside **930 metric tons of LN₂** for cryogenic subcooling (`91 K → 67 K`) and pad inerting/spin-start purge.

To balance modular capital scaling, hurricane/coastal resilience, and high-cadence operations at a Starbase-class coastal facility (`32 °C`, `80% RH`, `1.013 bar` summer design case), the plant is standardized around a **1,200 TPD LOX / 280 TPD LN₂ modular train**:

| Parameter | Single Train (`StarASU-1200`) | 3-Train Farm (`StarASU-3600`) | Notes |
| --- | --- | --- | --- |
| **LOX Output (Rocket Grade)** | `1,200.0 TPD` (`13.889 kg/s`) | `3,600.0 TPD` (`41.67 kg/s`) | `≥99.7 wt% O₂`, `C₂H₂ < 0.05 ppm`, `≤10 µm` |
| **LN₂ Co-Production** | `280.0 TPD` (`3.240 kg/s`) | `840.0 TPD` (`9.72 kg/s`) | `≥99.995% N₂` for subcooling & purge |
| **Total Liquid Cryogen Make** | `1,480.0 TPD` | `4,440.0 TPD` | 100% liquid product architecture |
| **Starship Launch Cadence** | `3.33 days / launch` (`105/yr`) | `1.11 days / launch` (`315/yr`) | At 96% plant availability |
| **PPU Captured CO₂ Slip-Stream** | `3.35 TPD` | `10.05 TPD` | Seed stream to companion Sabatier LCH₄ unit |
| **Net Electrical Demand** | `39.58 MW` | `118.74 MW` | Dry-cooled; zero fresh water consumption |
| **Specific Power (Total Liquid)** | `641.8 kWh / t` | `641.8 kWh / t` | `791.5 kWh / t LOX` incl. co-produced LN₂ |
| **Electricity Cost / Launch** | `\$151,968` (`\$37.99 / t LOX`) | `\$151,968` | At `\$48/MWh` ERCOT + solar/BESS blend |
| **Pad Footprint** | `96 m × 64 m` (`6,144 m²`) | `~2.0 hectares` | Includes 4 m humanoid transit spine & BESS |

---

## 2. Process Cycle Selection: Why Pumped-LOX + Closed-Loop N₂ Liquefier?

An unmanned lights-out plant eliminates on-site human intervention for routine equipment monitoring and high-energy rotating machinery fire watches. Accordingly, **StarASU-1200 rejects gaseous O₂ compression** in favor of a **Pumped-LOX (Internal Compression) Linde Double-Column** coupled with a **Closed-Loop Nitrogen Claude/Brayton Liquefaction Cycle**:

1. **Zero Gaseous Oxygen (GOX) Compressors**: Compressing warm high-pressure O₂ gas carries severe metal-ignition risk if rotor rubs or hydrocarbon traces occur. Pumping liquid LOX via **submerged, sealless, canned-motor cryogenic pumps** (100% + 100% redundancy) eliminates shaft seals, lube-oil migration paths, and dry-friction fire hazards.
2. **Active Magnetic-Bearing Turboexpanders**: Both warm and cold cryogenic turboexpanders ride on oil-free Active Magnetic Bearings (AMBs), removing mechanical bearing wear and completely eliminating the #1 source of hydrocarbon contamination into the cold box.
3. **Structured Aluminum Column Packing**: Low-ΔP structured packing in both the High-Pressure Column (HPC) and Low-Pressure Column (LPC) achieves **97.5% O₂ recovery** while supporting fast **65%–105% load ramping** dictated by the Grid-Energy AI Orchestrator Agent during ERCOT electricity price swings.
4. **Closed-Loop Dry Cooling**: Coastal launch sites face strict fresh-water scarcity and corrosive salt drift. Forced-draft air-fin dry coolers (Zone 5) reject MAC/BAC/N₂ interstage heat with zero evaporative water makeup.

---

## 3. Process Flow & Mass/Energy Balance

```mermaid
flowchart LR
    AIR["Ambient Coastal Air<br/>62.86 kg/s (32°C, 80% RH)"] --> Z1A["Zone 1: Quick-Latch<br/>HEPA/Coalescer Filter House"]
    Z1A --> MAC["MAC (4-Stage Centrifugal)<br/>1.0 -> 6.0 bar | 13.54 MW"]
    MAC --> DCAC["DCAC + Mech Chiller<br/>1.489 kg/s H2O Knockout"]
    DCAC --> PPU["Zone 2: Twin Mol-Sieve PPU<br/>Alumina + 13X Zeolite<br/>(4h Ads / 4h TSA Regen)"]
    PPU -- "3.35 TPD CO2 Slip-Stream" --> SAB["Companion Sabatier LCH4<br/>Interface Skid"]
    PPU -- "Dry Clean Air<br/>52% Direct / 48% BAC" --> BAC["BAC (5.75 -> 42 bar)<br/>6.81 MW"]
    PPU --> BAHX["Zone 3: Cold Box (38 m)<br/>BAHX + Dual Magnetic<br/>Turboexpanders (-3.58 MW)"]
    BAC --> BAHX
    N2L["N2 Recycle Liquefier<br/>5.5 -> 36 bar | 18.76 MW"] <--> BAHX
    BAHX --> COL["Double Column<br/>HPC (5.7 bar) + Reboiler +<br/>LPC (1.35 bar) + C2H2 Guard"]
    COL -- "Waste N2 (44.21 kg/s)" --> PPU
    COL -- "LOX 13.89 kg/s" --> PUMPS["Sealless Submerged<br/>Cryo Pump Skid + Online GC"]
    COL -- "LN2 3.24 kg/s" --> PUMPS
    PUMPS --> LOXS["Zone 4: Twin LOX Spheres<br/>2 x 2,000 t (17.54 m OD)"]
    PUMPS --> LN2S["LN2 Sphere<br/>500 t (12.62 m OD)"]
    LOXS -- "91 K LOX" --> SUB["Vacuum-Bath Subcooler<br/>(0.22 bar / 65.5 K LN2 Bath)<br/>178.46 GJ / launch"]
    LN2S -- "789.7 t/launch" --> SUB
    SUB -- "67 K Densified LOX<br/>(1,245 kg/m3)" --> PAD["Starbase Orbital Tank Farm<br/>& Launch Pad Pipe Rack"]
```

### 3.1 Steady-State Mass Balance (Single Train)

| Stream | Mass Flow (`kg/s`) | Daily Flow (`TPD`) | Pressure (`bar abs`) | Temp (`K`) | Composition / Spec |
| --- | ---: | ---: | ---: | ---: | --- |
| Wet Coastal Air Intake | `62.86` | `5,431` | `1.01` | `305.2` | 32 °C, 80% RH (`170,980 Nm³/hr` dry) |
| DCAC + Chiller Water Knockout | `1.489` | `128.6` | `5.85` | `281.0` | Condensed H₂O drained to neutralizer |
| Dry Purified Air to Cold Box | `61.34` | `5,300` | `5.75` | `283.0` | `<0.5 ppm H₂O`, `<0.5 ppm CO₂`, `<0.01 ppm C₂H₂` |
| PPU Concentrated CO₂ Export | `0.039` | `3.35` | `1.80` | `310.0` | Enriched CO₂ regen slip-stream to Sabatier |
| Waste N₂/Ar Exhaust (to PPU Regen) | `44.21` | `3,820` | `1.22` | `298.0` | `~97.9% N₂`, `~1.3% Ar`, `0.80 wt% O₂` |
| **Product LOX (to Storage)** | **`13.889`** | **`1,200.0`** | **`2.20`** | **`91.0`** | **`≥99.7 wt% O₂`, `C₂H₂ < 0.05 ppm`** |
| **Product LN₂ (to Storage)** | **`3.240`** | **`280.0`** | **`2.50`** | **`78.5`** | **`≥99.995% N₂`** |

> **Honest Carbon-Capture Engineering Note:** Atmospheric air contains only `420 ppmv` (`638 ppmw`) CO₂. While capturing the PPU regeneration stream yields `3.35 TPD` of free concentrated CO₂ per train, a full Starship launch consumes `~1,040 t LCH₄`, requiring `~2,860 t CO₂` via Sabatier (`CO₂ + 4H₂ → CH₄ + 2H₂O`). Thus the ASU PPU slip-stream serves as a clean zero-extra-energy seed feed to a companion Sabatier plant, whereas full atmospheric methalox synthesis requires dedicated high-air-volume Direct Air Capture (DAC) modules or pipeline biomethane/RNG.

### 3.2 Electrical Power Balance & Grid Ride-Through

| Subsystem | Steady Power (`MW`) | Share (`%`) | Automation & Efficiency Feature |
| --- | ---: | ---: | --- |
| Main Air Compressor (MAC, 4-stage) | `13.54` | `34.2%` | VFD + IGV anti-surge; humanoid-swapped intake filters |
| Booster Air Compressor (BAC, 3-stage) | `6.81` | `17.2%` | 48% split flow to 42 bar internal compression |
| N₂ Recycle Liquefier Compressor | `18.76` | `47.4%` | Closed-loop Claude/Brayton 5.5 → 36 bar |
| Dual Magnetic Turboexpander Recovery | `−3.58` | `−9.0%` | Direct booster coupling + active magnetic bearings |
| Mechanical Chiller | `1.15` | `2.9%` | Pre-chills DCAC air to 8 °C to minimize PPU bed mass |
| Air-Fin Dry-Cooler Bank (10 bays) | `1.35` | `3.4%` | Variable-pitch EC fans controlled by MPC ambient model |
| PPU Electric TSA Regen Heater | `0.85` | `2.1%` | Dynamic AI breakthrough scheduling saves ~10% regen energy |
| Cryo Transfer & Subcooler Vac Pumps | `0.42` | `1.1%` | Sealless canned-motor LOX/LN₂ + dry-screw vacuum pumps |
| Local GPU AI Cluster + Bot-Bay | `0.28` | `0.7%` | `120 kW` redundant AI compute + `160 kW` HVAC/robot chargers |
| **Net Plant Total** | **`39.58 MW`** | **`100.0%`** | **`641.8 kWh/t` liquid (`19.8 MWh` BESS 30-min ride-through)** |

---

## 4. Starship 67 K Subcooling & Cryogenic Storage Architecture

- **Twin Vacuum-Perlite LOX Spheres (`2 × 2,000 t`):** `15.44 m` ID `304L / 9% Ni` inner pressure sphere inside a `17.54 m` OD carbon-steel outer jacket with `1.05 m` evacuated perlite annulus (`< 0.04%/day` boil-off). Total `4,000 t` on-site inventory holds **one full Starship + Super Heavy launch load** buffered behind concrete spill containment bunds (`Zone 4`).
- **LN₂ Storage Sphere (`500 t`):** `10.92 m` ID / `12.62 m` OD vacuum-perlite sphere supplying subcooling bath makeup and continuous cold-box / Bot-Bay nitrogen blanketing.
- **Vacuum-Bath LOX Subcooler (`91 K → 67 K`):** Brazed aluminum plate-fin heat exchanger submerged in subatmospheric boiling LN₂ pulled to `0.22 bar abs` (`65.5 K`) by twin dry-screw vacuum pumps. Removes `178.46 GJ` per 4,000 t Starship load (`789.7 t LN₂` evaporated), increasing LOX density from `1,141 kg/m³` to **`1,245 kg/m³`** (`+9.1%` densification) before dispatch across the elevated vacuum-jacketed pipe rack to the Starbase Orbital Tank Farm.

---

## 5. Plant Spatial Master Plan (7-Zone Layout, 96 m × 64 m)

The physical plant layout in [asu_plant_assembly.py](../src/asu_plant_assembly.py) separates **high-energy ignition sources** (Zone 5 substation/BESS, Zone 1 motors) from **oxygen-enrichment zones** (Zone 3 cold box, Zone 4 LOX spheres/subcooler) across a central **4.0 m wide unobstructed Robot Transit Spine (`Y = 0`)**:

| Zone | Coordinates (`X, Y` center) | Primary Equipment | Key Safety / Robotics Feature |
| --- | --- | --- | --- |
| **Zone 0** | `96 m × 64 m` Pad | Concrete slab, LOX bund, robot spine, 8 UWB pylons | Twin 8° crossover ramps over containment bund (zero stairs/ladders) |
| **Zone 1** | `(-33 m, +16 m)` | Air Intake Filter House, MAC, BAC/N₂, DCAC, Chiller | 12 quick-latch 16 kg filter cassettes on 8°-ramped deck |
| **Zone 2** | `(-13.5 m, +15 m)` | Twin `Ø 3.8 m × 13.5 m` PPU beds, TSA heater, CO₂ skid | 6 ergonomic `Z = 1,150 mm` quick-swap LRU switching valves |
| **Zone 3** | `(+1.5 m, +16.5 m)` | `38 m` Cold Box (`HPC 2.65 m`, `LPC 3.45 m`, BAHX), Expanders, LOX Pumps | Active magnetic bearings, sealless pumps, humanoid GC grab-sample panel |
| **Zone 4** | `(+31 m, 0 m)` | `2 × 2,000 t` LOX spheres, `500 t` LN₂ sphere, `67 K` Subcooler, Vaporizers | Curbed containment bund; orange extended-stem D-ring manual valves |
| **Zone 5** | `(-33 m, -17 m)` | 10-bay Dry Coolers, `2 × 50 MVA` Substation, `19.8 MWh` BESS | Upwind/separated from LOX hazards; 30-min grid-forming ride-through |
| **Zone 6** | `(-7.5 m, -17.5 m)` | Climate-Controlled Humanoid Bot-Bay | 4 charging/hot-swap stalls, VLM spares tower, PFPE crib, frost decon airlock |
| **Zone 7** | `(+4.8 m, -17.5 m)` | Blast-Rated AI Cortex & SIL-3 Safety Vault | Physical concrete air-gap firewall between GPU cluster and SIL-3 TMR PLCs |
