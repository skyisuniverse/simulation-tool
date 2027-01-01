# 01 — Facility Architecture, Structural Envelope & Microclimate Zoning

**System Designation:** `HELIOS-V600` (Hybrid-Sunlight Autonomous Vertical Greenhouse, 600 m² Class)  
**Envelope Dimensions:** `30.0 m (L) × 20.0 m (W) × 8.0 m (Ridge H)` | Eave Height: `6.2 m` | Internal Volume: `~4,260 m³`

---

## 1. Architectural Concept & Hybrid Envelope Philosophy

Traditional indoor vertical farms ("plant factories") reject free solar photons and pay severe electricity penalties for 100% LED illumination and cooling; traditional glasshouses waste 70–85% of vertical air volume and lose climate control during seasonal extremes. **HELIOS-V600** solves both limitations through a **high-volume, triple-insulated hybrid solar/CEA architecture**:

1. **Pressurized Triple-Layer ETFE Cushion Roof (F-Clean / Fluoropolymer Class):**
   - **Optical Transmittance:** 94% PAR (400–700 nm) and tunable UV-A/UV-B transmission (vs. ~82–88% for double-glazed low-iron glass), maximizing free solar DLI while resisting dust fouling via self-cleaning low-surface-energy fluoropolymer film.
   - **Thermal Insulation:** `U = 1.9 W/(m²·K)` pressurized air cushions (`250–350 Pa` positive pneumatic inflation) slash winter heating loads by >45% compared to single-pane Venlo glass.
   - **Dynamic Pneumatic Shading:** The middle ETFE foil carries a printed low-emissivity fritted matrix; shifting cushion air pressure between upper and lower chambers modulates solar heat gain coefficient (SHGC) from `0.78` (winter/cloudy) down to `0.32` (midday summer peak) with zero exposed moving external shade hardware.
2. **Low-Iron Diffused Anti-Reflective (AR) Glass Curtain Walls:**
   - Perimeter walls (`Z = 0..6.2 m`) use double-glazed, low-iron diffused glass with a **55% Haze Factor** (`Hemispherical Light Transmittance ≥ 89%`).
   - Optical diffusion scatters direct solar beams isotropically into lower vertical tiers (`Z = 0.5–3.0 m`), preventing upper-canopy leaf scorching while elevating lower-tier photosynthesis by 14–18% over clear float glass.
3. **Integrated Semi-Transparent Bifacial Agrivoltaic PV Louvers:**
   - Mounted cleanly above alternating south-facing roof slopes (`~16%` total roof projection, **~28 kWp** installed capacity).
   - Captures direct midday overhead excess irradiance (when crops already approach light saturation) to supply DC bus power directly to the LED drivers, HVAC inverters, and humanoid battery chargers (~38–44 MWh/yr on-site clean generation).
4. **Dual-Layer Retractable Thermal & Light-Abatement Screens (`Z = 6.0 m` Truss Chord):**
   - Automatically deploy at dusk or during nocturnal 24h LED operation to cut radiative night heat loss by 60% and guarantee **zero upward light pollution** (dark-sky municipal ordinance compliant).

---

## 2. Spatial Coordinate System & 4-Zone Floor Plan (`600 m²`)

All CAD assemblies (`cad/spec.py`), Digital Twin coordinates, and robot SLAM maps share one unified right-handed metric frame (`Z = 0` at cleanroom epoxy floor top; `X ∈ [-15.0 m, +15.0 m]`, `Y ∈ [-10.0 m, +10.0 m]`):

| Zone | X Range (m) | Footprint | Crop / Function | Microclimate Envelope |
| :--- | :---: | :---: | :--- | :--- |
| **Zone 0 — Ops & Bio-Cleanroom** | `-15.0` to `-9.5` | `110 m²` (5.5 × 20 m) | Fertigation & RO/Condensate Skid, Nursery Germination, Optical Grading & Cold-Chain Packing, **GAIA-OS Edge AI Cluster**, 4-Bay Humanoid Charging & Tool-Swap Dock | ISO Class 7 Positive Pressure (`+15 Pa`), `18–20 °C`, `55% RH` (Cold Packing at `4 °C`) |
| **Zone A — Leafy Greens & Herbs** | `-9.5` to `-1.5` | `160 m²` (8.0 × 20 m) | Butterhead/Romaine lettuce, spinach, kale, Genovese basil, cilantro on **70 × 4.6 m High-Pressure Aeroponic Columns** | `20–22 °C` day / `18 °C` night, VPD `0.65–0.85 kPa`, CO₂ `1,000 ppm`, **24/0 Circadian Continuous LED** |
| **Zone B — Everbearing Strawberries** | `-1.5` to `+6.5` | `160 m²` (8.0 × 20 m) | Day-neutral strawberries (*Albion / Murano*) across **5 rows × 5 tiers × 3 cascading NFT gutters** (`~2,560` active crowns) | `21 °C` day / `13–15 °C` night (high Brix sugar accumulation!), VPD `0.80–1.05 kPa`, CO₂ `950 ppm` |
| **Zone C — Dwarf Fruiting Vines** | `+6.5` to `+15.0` | `170 m²` (8.5 × 20 m) | Cherry tomatoes, sweet mini-peppers & mini-cucumbers on **High-Wire Precision Drip Coco-Coir Slabs** (`4.8 m` trellis) | `24–25 °C` day / `18–19 °C` night, VPD `0.90–1.20 kPa`, CO₂ `1,150 ppm`, Solar + Inter-Canopy LED |

---

## 3. Robotic Mobility Grid & Vertical Access Geometry

Conventional greenhouse layouts block humanoid access or force dangerous manual ladders for upper vertical racks. HELIOS-V600 embeds robotic kinematics directly into the structural grid:

- **5 Longitudinal Growing Rows (`Y = -7.6, -3.8, 0.0, +3.8, +7.6 m`):** Each row occupies a strict `1.50 m` structural width envelope (`±0.75 m`), aligned with interior valley columns along `Y = 0` so zero columns ever obstruct aisles.
- **4 Primary Humanoid & Lift Aisles (`Y = -5.7, -1.9, +1.9, +5.7 m`):**
  - Clear unobstructed width: **`2.30 m`** — allows a `SkyLift-V5` carriage (`1.04 m` wide) and a `CrateBot-C2` harvest shuttle (`0.64 m` wide) to pass side-by-side with `>300 mm` ISO/TS 15066 safety margin.
  - **Recessed/Low-Profile Stainless Floor Guide Tracks (`840 mm` gauge)** paired with **Overhead Twin Stabilizer Rails (`Z = 5.88 m`)**: Enables each `SkyLift-V5` vertical servicing lift to glide smoothly down all 3 crop zones without tip hazard, carrying an `AGRO-H1` humanoid safely to **`Z = 4.0 m` deck elevation** (`5.7 m` dexterous fingertip reach!).
- **Perimeter Service Corridors (`1.65 m` clear at `Y = ±9.2 m`):** Houses horizontal HVAC distribution manifolds, automated U-turn transfer tracks, and fire/maintenance egress.
- **Automated Microclimate Partition Walls (`X = -9.5, -1.5, +6.5 m`):** Clear twin-wall polycarbonate walls fitted with **4 high-speed air-curtain robot portals (`1.90 m W × 4.80 m H`)** that automatically open via UWB/V2X handshake as robots approach while maintaining `±3 °C` and `±15% RH` thermal/humidity separation between zones.

---

## 4. Structural Engineering & Bio-Security Specifications

- **Primary Frame:** Hot-dip galvanized & RAL 7016 powder-coated HSS `200 × 200 × 8 mm` perimeter columns, twin-span pitched Venlo-arch trusses (`19.8°` roof slope, `1.8 m` ridge rise), designed for `1.5 kN/m²` snow load, `145 km/h` wind load, and `250 kg/m` suspended crop + LED + gantry dead load.
- **Flooring:** Seamless laser-leveled `300 mm` reinforced concrete slab topped with light-reflective (`LRV > 78%`, bounces stray downward photons back into lower canopies!) antimicrobial food-grade polyurethane/epoxy screed sloped `0.5%` toward stainless trench drains.
- **Bio-Security Airlock:** All human maintenance entries (rare, scheduled quarterly) pass through a positive-pressure HEPA H14 air shower and boot-sanitization vestibule in Zone 0; all supply air intakes pass through MERV-16 + fine insect-exclusion micro-mesh (`0.20 mm` aperture blocking thrips, whiteflies, and aphids).
