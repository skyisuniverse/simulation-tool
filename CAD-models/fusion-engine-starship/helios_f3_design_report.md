# HELIOS-F3: Direct Fusion Drive for SpaceX Starship Block 3 (V3)

> [!NOTE]
> Complete 1:1 scale parametric 3D CAD design (`173` parts for the standalone engine, `183` parts integrated inside the Starship Block 3 9.0 m aft bay) built in `build123d` / `text-to-cad` with coupled deployable radiator kinematics and verified `0.0 mm³` interference across all poses.

---

## Visual Overview

HELIOS-F3 Fusion Engine — Stowed Reentry Configuration (4.49 m × 4.39 m × 5.40 m)
![HELIOS-F3 Fusion Engine — Stowed Reentry Configuration (4.49 m × 4.39 m × 5.40 m)](../../CAD-models/fusion-engine-starship/tmp/engine_hero_preview.png)

HELIOS-F3 Fusion Engine — Deep-Space Cruise Configuration (Radiator Wings Deployed 88°, 8.83 m Span)
![HELIOS-F3 Fusion Engine — Deep-Space Cruise Configuration (Radiator Wings Deployed 88°, 8.83 m Span)](../../CAD-models/fusion-engine-starship/tmp/engine_deployed_preview.png)

Starship Block 3 (9.0 m) Aft Bay Integration — Stowed Launch & Reentry Moldline with 3× Perimeter Raptor 3 Landing Engines
![Starship Block 3 (9.0 m) Aft Bay Integration — Stowed Launch & Reentry Moldline with 3× Perimeter Raptor 3 Landing Engines](../../CAD-models/fusion-engine-starship/tmp/starship_bay_preview.png)

Starship Block 3 (9.0 m) Aft Bay Integration — Deep-Space Cruise Configuration with Radiator Wings Deployed Through Bay Apertures
![Starship Block 3 (9.0 m) Aft Bay Integration — Deep-Space Cruise Configuration with Radiator Wings Deployed Through Bay Apertures](../../CAD-models/fusion-engine-starship/tmp/starship_bay_deployed_preview.png)

HELIOS-F3 Axial Cross-Section — Multi-Layer Shadow Shield, Brayton/PPU Deck, Dielectric RF Window, RMF Antennas, Hollow HTS Cryostats & C-C Radiation Bell
![HELIOS-F3 Axial Cross-Section — Multi-Layer Shadow Shield, Brayton/PPU Deck, Dielectric RF Window, RMF Antennas, Hollow HTS Cryostats & C-C Radiation Bell](../../CAD-models/fusion-engine-starship/tmp/engine_cutaway_v2.png)


---

## 1. Mission & Propulsion Architecture

SpaceX's **Starship Block 3 (V3)** upper stage (`9.0 m` outer diameter, `52.1 m` height, `100+ t` reusable LEO payload) introduces a streamlined, shroud-free aft bay built around monolithic **Raptor 3** engines. **HELIOS-F3** adapts that exact aft structural architecture for rapid crewed interplanetary transport by replacing the three perimeter Raptor Vacuum (RVac) engines with a **centerline 100 MWth D-³He Field-Reversed Configuration Direct Fusion Drive (FRC-DFD)** while relocating **3× Sea-Level Raptor 3 landing engines** to the outer perimeter (`R = 3,420 mm`, `60° / 180° / 300°`) for atmospheric flip-and-burn landing.

```mermaid
flowchart TD
    D3He["Cryogenic D2 / He-3 / H2 Feed\n(Starship V3 Bulkhead QDs)"] --> GasBox["Station 4: Inconel-718\nGas-Box Swirl Plenum"]
    GasBox --> FRC["Station 3: 100 MWth D-He3\nFRC Fusion Core (14 T / 7 T / 12 T)"]
    RMF["Station 5: 3x GaN/SiC\nRF PPUs"] -->|"Quad-Phase RMF\nSaddle Antennas"| FRC
    FRC -->|"Bremsstrahlung &\nFirst-Wall Heat (~38 MWth)"| Blanket["He-Cooled Energy-Harvesting\nFirst-Wall Blanket"]
    Blanket --> Brayton["Station 5: 3x Closed-Cycle\nHe-Xe Brayton Turbines (12 MWe)"]
    Brayton -->|"Electrical Bus"| RMF
    Brayton -->|"Cryo Power"| Cryo["Station 5: 3x 20 K\nReverse-Brayton Cryocoolers"]
    Cryo -->|"20 K Supercritical He"| Coils["9x Hollow-Cryostat\nREBCO HTS Magnets"]
    Brayton -->|"Low-Grade Waste Heat (~25 MWth)"| Rad["Station 8: 3x Articulated\nC-C Heat-Pipe Radiator Wings"]
    FRC -->|"62 MW Charged Plasma +\nAugmented H2/D2 Flow"| Nozzle["Station 1: Expanding Magnetic\nNozzle (N1-N3) & 6x M-TVC Pods"]
    Nozzle -->|"Direct Lorentz Thrust\n(Isp 6,000-14,000 s)"| Exhaust["Collimated Plasma Plume\n(±8 deg Magnetic TVC)"]
```

### Target Propulsion & Interplanetary Performance (Design Point)

| Parameter | Cruise Mode (High-$I_{sp}$) | Augmentation Mode (Departure / Capture) |
| :--- | :--- | :--- |
| **Fusion Reaction** | $\text{D} + {}^3\text{He} \to {}^4\text{He}\,(3.6\text{ MeV}) + p\,(14.7\text{ MeV})$ | Same (< 3% neutron energy fraction) |
| **Fusion Thermal Power ($P_{\text{fus}}$)** | 100 MWth | 100 MWth |
| **Direct Jet Power ($P_{\text{jet}}$)** | 62 MW | 62 MW |
| **Specific Impulse ($I_{sp}$)** | 12,000 – 14,000 s | 6,000 – 8,500 s |
| **Continuous Vacuum Thrust** | 900 – 1,050 N | 1,500 – 4,500 N |
| **Onboard Electrical Generation** | 12 MWe (3× closed-cycle He-Xe Brayton) | 12 MWe |
| **Thrust Vector Control** | ±8° Magnetic TVC (6× hex-phase N3 exit trim pods) | ±8° Magnetic TVC |
| **Earth–Mars One-Way Transit (100 t Payload)** | ~40–48 days (continuous brachistochrone burn) | — |

---

## 2. Mechanical Station Architecture (`Z = 0` to `5,400 mm`)

Units are millimetres, `+Z` forward toward Starship's nose, `Z = 0` flush with the Starship Block 3 aft skirt rim.

| Station | Axial Range (`Z`, mm) | Primary Subsystems | Source File |
| :--- | :---: | :--- | :--- |
| **7 — Starship Thrust Interface** | `4,700 – 5,400` | `Ø 3,700 mm` 36-bolt Ti-6Al-4V Starship thrust-puck adapter flange, 12-gusset conical load skirt, 6-column transition ring, 3× dual-line cryogenic D₂/H₂ & ³He Quick-Disconnect risers | [thrust_interface.py](../../CAD-models/fusion-engine-starship/src/thrust_interface.py) |
| **6 — Radiation Shadow Shield** | `4,340 – 4,700` | 3-layer conical-rim shadow shield (`80 mm` Ti backing + `180 mm` B₄C/LiH neutron moderator + `100 mm` Tungsten-alloy Bremsstrahlung attenuator) + stepped labyrinth conduit core | [thrust_interface.py](../../CAD-models/fusion-engine-starship/src/thrust_interface.py) |
| **5 — Power & Cryo Deck** | `3,340 – 4,340` | 3× hollow-cased He-Xe Brayton turbo-alternators + plate-fin recuperators, 3× finned GaN/SiC RF Power Processing Units, 3× 20 K Reverse-Brayton cryocoolers, central Inconel conditioning spine | [power_core.py](../../CAD-models/fusion-engine-starship/src/power_core.py) |
| **4 — Gas-Box & Forward Mirror** | `2,980 – 3,340` | Hollow-walled Inconel-718 annular propellant swirl plenum (12 injector bosses) + 14 T Forward Magnetic Mirror Plug Coil (`M0`) reflecting plasma aft | [fusion_chamber.py](../../CAD-models/fusion-engine-starship/src/fusion_chamber.py), [magnet_cage.py](../../CAD-models/fusion-engine-starship/src/magnet_cage.py) |
| **3 — FRC Core & Confinement Stack** | `1,660 – 3,020` | Segmented tungsten/SiC first wall, 24-rib hollow helium thermal blankets, dielectric quartz/SiC RF window (`Z = 2,060..2,580`), 4× quadrature copper RMF saddle antennas on contoured Al₂O₃ HV standoffs, 4× hollow-cryostat REBCO solenoids (`C1–C4`) with internal windings | [fusion_chamber.py](../../CAD-models/fusion-engine-starship/src/fusion_chamber.py), [magnet_cage.py](../../CAD-models/fusion-engine-starship/src/magnet_cage.py) |
| **2 — Aft Mirror & Load Spine** | `1,260 – 1,660` | 12 T Aft Mirror Throat Pinch Coil (`M1`), heavy Ti-6Al-4V Aft Nozzle Structural Ring with 3× rounded twin-ear radiator clevises, 6× continuous hollow Ti-6Al-4V axial load columns (`Z = 1,360..4,700`), 3× 20 K supercritical-He cryo bus lines | [magnet_cage.py](../../CAD-models/fusion-engine-starship/src/magnet_cage.py), [magnetic_nozzle.py](../../CAD-models/fusion-engine-starship/src/magnetic_nozzle.py) |
| **1 — Expanding Magnetic Nozzle** | `0 – 1,260` | 3× hollow-cryostat expanding REBCO nozzle coils (`N1: Ø 2.68 m`, `N2: Ø 3.28 m`, `N3: Ø 3.92 m`), 6× swept Ti aero-truss legs + triangulated V-bracing seated on N2 & M-TVC nodes, converging-diverging Carbon-Carbon radiative bell liner (`Z = 560..1,660`), 6× hex-phase M-TVC trim pods | [magnetic_nozzle.py](../../CAD-models/fusion-engine-starship/src/magnetic_nozzle.py) |
| **8 — Articulated Radiator Wings** | `1,310 – 4,410` (stowed) | 3× Carbon-Carbon NaK heat-pipe radiator panels (`3,100 × 860 × 46 mm`) coupled via `gear_pair` (`radiator_deploy`: `0°` stowed inside 9 m skirt → `88°` deployed horizontal to `8.83 m` span) | [thermal_radiators.py](../../CAD-models/fusion-engine-starship/src/thermal_radiators.py) |

---

## 3. CAD Mass & Material Breakdown (`helios_f3_engine`)

Measured directly from B-rep solid volumes × native material densities via `cad model inspect` (zero unweighed parts, zero inverted solids):

| Material / Subsystem Role | Parts | Mass (kg) | Share |
| :--- | :---: | :---: | :---: |
| **Titanium Ti-6Al-4V** (thrust flange, conical skirt, bulkheads, load columns, hollow HTS cryostats, aero-truss, radiator frames) | 49 | 21,227 | 48.1% |
| **Copper / REBCO HTS Conductor** (9× internal superconducting pancake coil packs, quench bus bands, 4× RMF antennas, 6× M-TVC windings) | 73 | 10,521 | 23.9% |
| **Inconel 718 / 304L Stainless** (Brayton turbo-alternators, recuperators, Gas-Box plenum, thermal blankets, central spine, cryo buses & QD risers) | 14 | 4,927 | 11.2% |
| **Tungsten-Alloy / High-Z Armor** (shadow shield Bremsstrahlung attenuator, upper/lower plasma-facing first wall) | 3 | 4,812 | 10.9% |
| **Carbon-Carbon / B₄C-LiH Composite** (neutron moderator disc, radiative expansion bell liner, 3× heat-pipe radiator panels) | 5 | 2,001 | 4.5% |
| **Dielectric Quartz / SiC RF Window** (RF-transparent waist permitting RMF field penetration) | 1 | 292 | 0.7% |
| **Anodized Aluminum & 6061-T6** (3× RF PPU chassis, 3× 20 K cryocooler housings) | 6 | 305 | 0.7% |
| **Al₂O₃ Technical Ceramic** (16× RMF HV standoffs, 6× bell thermal isolators) | 22 | 23 | 0.1% |
| **Total Verified CAD Dry Mass** | **173** | **44,108 kg** | **100%** |

> [!TIP]
> At `44.1 t` total dry mass (including `~5 t` of crew-rated shadow shielding and `10.5 t` of full-scale REBCO magnet conductor), the engine achieves `~2.27 kWth/kg` specific power and fits cleanly within Starship Block 3's orbital mass budget (`100+ t` payload / `~1,400–1,600 t` fully refueled wet mass).

---

## 4. Verification Summary

All geometric, kinematic, and interference checks were run on the final revision:

- **Exact 3D Interference Audit (`cad model interference`):**
  - `helios_f3_engine`: **`OK` — 0 overlapping pairs** across `173` parts and `4` poses (`as built`, `stowed`, `half_deployed`, `deployed`; `211` box-meeting pairs measured, `0` unmeasured).
  - `starship_v3_fusion_bay`: **`OK` — 0 overlapping pairs** across `183` parts and `4` poses (`as built`, `stowed`, `half_deployed`, `deployed`; `66` newly measured + `689` cached pairs, `0` unmeasured).
- **Automated Geometry & Clearance Audit ([verify_design.py](../../CAD-models/fusion-engine-starship/checks/verify_design.py)):**
  - All `173` engine parts and `183` integration parts passed `BRepCheck` validity with strictly positive solid volume.
  - All `12` primary structural load-path & deck mounting interfaces measured **exact `0.0000 mm` contact** (`Starship Thrust Dome ↔ Helios Mount Flange`, `Transition Ring ↔ Shield ↔ Columns ↔ Aft Nozzle Ring ↔ Nozzle Legs`, `Power Deck ↔ Brayton / PPU / Cryocoolers`, `Raptor 3 ↔ Thrust Dome`).
  - Verified key clearances:
    - RMF Saddle Antenna ↔ Confinement Coil Cryostat: **`85.0 mm`**
    - C-C Radiation Bell ↔ Magnetic Nozzle Coils `N1` / `N2`: **`232.1 mm`** / **`359.0 mm`**
    - Perimeter Raptor 3 Bell ↔ Helios-F3 Load Column: **`1,534.7 mm`**
    - Perimeter Raptor 3 Bell ↔ Starship 9 m Aft Skirt: **`382.0 mm`** (ample room for ±15° landing TVC gimbal)
    - Deployed Radiator Wing ↔ Raptor 3 Bell: **`1,984.8 mm`**

---

## 5. Assumptions & Scope Boundaries

1. **Starship Block 3 (V3) Baseline:** Modeled on the 2026 Block 3 `9.0 m` outer-diameter stainless hull with Raptor 3's shroudless aft bay architecture and twin opposing aft flap hinge fairings (`90° / 270°`). Internal tank plumbing above the aft dome (`Z > 6,400 mm`) and forward Starship payload sections are outside this engine assembly's scope.
2. **Material Proxies for Density & Mass:** Standard `bd_materials` proxies were used where exotic aerospace alloys are not in the built-in catalog: `ToolSteel_D2` (`~7,700 kg/m³`) represents the sintered tungsten-carbide composite armor (pure tungsten at `19,250 kg/m³` would increase the 100 mm shield mass unless reduced to ~40 mm thickness), `Stainless_G304` represents Inconel 718, and `CFRP_PLATE` represents Carbon-Carbon and B₄C/LiH composite structures.
3. **Unchecked Domains:** No FEA structural/Lorentz-stress study, plasma MHD simulation, neutronics transport, or DFM manufacturing check was run (no fabrication process was specified). Continuous sweeps between `0°`, `44°`, and `88°` radiator angles were verified at those discrete poses rather than every single degree; `radiator_wing_1` (`0°`) deploys into the open cutaway viewing sector while `radiator_wing_2` (`120°`) and `radiator_wing_3` (`240°`) pass cleanly through the machined aft-skirt bay apertures.
