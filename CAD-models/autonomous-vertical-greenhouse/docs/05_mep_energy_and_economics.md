# 05 — Closed-Loop MEP, Water/Energy/CO₂ Circularity, BOM & Unit Economics

## 1. Closed-Loop Resource Circularity

HELIOS-V600 operates as a nearly hermetically closed bio-regenerative loop:

```mermaid
flowchart LR
    subgraph WATER["Closed-Loop Water Cycle (95.4% Recycled)"]
        RO["Municipal / Rainwater Makeup (~4.6%)"] --> MIX["Zone 0 Nutrient Mix Tanks (A/B + Single-Ion ISE)"]
        MIX -->|"UV-C + Ozone + Nanobubble O₂ (24 ppm)"| CROPS["Zones A, B, C Root Zones"]
        CROPS -->|"Drain Return (22% Leachate)"| FILT["Ultrafiltration + UV-C/Ozone Sterilizer"]
        FILT --> MIX
        CROPS -->|"Transpiration Vapor (~95% of uptake)"| DEHUM["Chilled-Water + Desiccant Dehumidifiers"]
        DEHUM -->|"Recovered Distilled Condensate"| COND["Condensate Recovery Cistern (4,000 L)"]
        COND -->|"Remineralization"| MIX
    end

    subgraph ENERGY["Thermal & Electrical Circularity"]
        PV["28 kWp Agrivoltaic Roof PV (~41 MWh/yr)"] --> BUS["400V DC Microgrid + 120 kWh LFP BESS"]
        GRID["Grid Off-Peak Tariff Arbitrage"] --> BUS
        BUS --> LED["Liquid-Cooled LEDs + Edge AI Racks"]
        LED -->|"55% Waste Heat (30–38 °C Glycol)"| HP["Water-to-Water Heat Pump + 6,000 L Thermal Buffer"]
        HP -->|"Winter Night Heating & Desiccant Regen"| CROPS
    end
```

### Water & CO₂ Performance Metrics
- **Water Consumption:** **`~11.8 L / kg` of fresh produce** (vs. `240–320 L / kg` open-field lettuce/tomatoes/strawberries -> **`95.4%` net water savings**). Over 92% of plant transpiration is recaptured by Zone A/B/C latent dehumidifiers as ultra-pure distilled condensate, sterilized, and blended straight back into the fertigation tanks!
- **CO₂ Enrichment:** Maintained at `950–1,150 ppm` during active light windows (`~38 kg CO₂/day` net plant carbon fixation). Supplied via food-grade liquid CO₂ tanks supplemented by an optional `20 kg/day` modular Direct Air Capture (DAC) / biogas CHP exhaust scrubber so zero fossil CO₂ is vented.

---

## 2. Electrical Load & Energy Balance

| Subsystem | Installed Peak Power | Avg Daily Energy | Annual Energy (MWh/yr) | Efficiency Notes |
| :--- | :---: | :---: | :---: | :--- |
| **SpectraSync-AI LED Array (Zones A/B/C + Nursery)** | `118 kW` | `1,040 kWh/d` | `379.6 MWh` | Hybrid ETFE sunlight supplies ~42% of total annual DLI free! |
| **HVAC, Heat Pumps & Desiccant Dehumidification** | `58 kW` | `395 kWh/d` | `144.2 MWh` | LED/AI liquid waste-heat recovery cuts heating energy by 62% |
| **Fertigation Pumps, HPA 8-Bar Mist, UV-C & Nanobubbles** | `14 kW` | `142 kWh/d` | `51.8 MWh` | VFD pressure-matched dosing + pulsed mist |
| **Zone 0 GAIA-OS Edge AI Cluster & Controls** | `12 kW` | `215 kWh/d` | `78.5 MWh` | Liquid-cooled AI waste heat reclaimed into thermal buffer |
| **Humanoid Fleet (4× AGRO-H1 + 4× SkyLift + 2× AMR)** | `16 kW` | `74 kWh/d` | `27.0 MWh` | `~0.45 kWh/kg` produce for 100% autonomous farm labor! |
| **Gross Facility Demand** | **`218 kW`** | **`1,866 kWh/d`** | **`681.1 MWh/yr`** | `11.26 kWh / kg` blended produce (45% lower than pure indoor farms!) |
| **Less: On-Site 28 kWp Agrivoltaic Roof PV** | `-28 kW` | `-112 kWh/d` | `-41.0 MWh/yr` | Direct DC-coupled peak shaving |
| **Net Grid Energy Purchased** | **`190 kW`** | **`1,754 kWh/d`** | **`640.1 MWh/yr`** | `10.58 kWh / kg` net grid intensity |

---

## 3. Preliminary Bill of Materials (BOM) & CAPEX Breakdown

*Estimates reflect 2026–2027 commercial pricing for a turnkey 600 m² flagship autonomous facility (excluding raw land purchase).*

| Category | Major Components Included | Est. CAPEX (USD) | Share |
| :--- | :--- | :---: | :---: |
| **1. Structure & Hybrid Envelope** | 30×20×8 m steel/Al Venlo-arch frame, triple-layer pneumatic ETFE roof, diffused AR glass walls, 28 kWp PV louvers, thermal/blackout screens, epoxy slab, zone partitions & air curtains | `$445,000` | `23.2%` |
| **2. Growing & Fertigation Systems** | 70 HPA aeroponic towers, 5×5-tier strawberry NFT racks, high-wire drip troughs, RO/condensate tanks, ISE ion dosing skid, UV-C/ozone, nanobubble reactors | `$255,000` | `13.3%` |
| **3. SpectraSync-AI Dynamic Lighting** | Liquid-cooled 8-band 4.0 μmol/J vertical & overhead LED bars, PWM spectral drivers, glycol cooling loop, PAM chlorophyll fluorescence & quantum sensor network | `$230,000` | `12.0%` |
| **4. HVAC, Dehumidification & Energy** | 3× heat-pump/desiccant AHUs, 6,000 L thermal buffer, CO₂ enrichment, 120 kWh LFP BESS, 100 kW backup CHP generator, switchgear | `$240,000` | `12.5%` |
| **5. Humanoid Fleet & Vertical Mobility** | **4× `AGRO-H1` humanoids** (`$85k` ea. commercial scale), 8× hot-swap battery packs, 4-bay dock & tool carousel, **4× `SkyLift-V5`** aisle lifts, **2× `CrateBot-C2`** AMRs | `$495,000` | `25.8%` |
| **6. GAIA-OS Compute, Vision & Safety** | Twin liquid-cooled Edge AI cabinets, gantry hyperspectral/thermal scanners, SIL-2 safety PLC, Private 5G/Wi-Fi 7, Zone 0 optical grader & packing line | `$165,000` | `8.6%` |
| **7. Commissioning & Contingency (5%)** | Integration, Digital Twin calibration, safety certification, spare parts kit | `$90,000` | `4.7%` |
| **Total Turnkey CAPEX** | **Complete Autonomous `HELIOS-V600` Facility** | **`$1,920,000`** | **`100.0%`** |

---

## 4. Annual Revenue, OPEX & 5-Year Unit Economics

*Pricing reflects premium local hyper-fresh pesticide-free wholesale/direct-to-grocer realization (picked <6 hours from delivery, 12–13.5 °Bx berries, zero transport spoilage).*

### Annual Revenue Projection (`60,500 kg/yr`)
- **Zone A (Leafy Greens & Culinary Herbs):** `31,500 kg` @ `$11.50/kg` blended (artisan lettuce + high-margin basil/herbs) = **`$362,250`**
- **Zone B (Premium Year-Round Everbearing Strawberries):** `10,200 kg` @ `$21.00/kg` = **`$214,200`**
- **Zone C (Vine-Ripened Cherry Tomatoes, Mini-Peppers & Mini-Cucumbers):** `18,800 kg` @ `$10.50/kg` = **`$197,400`**
- **Total Gross Annual Revenue:** **`$773,850 / year`** (`$1,290 / m² / yr`)

### Annual Operating Expenses (OPEX)
| Line Item | Annual Cost (USD) | Notes |
| :--- | :---: | :--- |
| **Net Electricity (`640.1 MWh` @ `$0.11/kWh` off-peak optimized)** | `$70,410` | `LightingAgent` tariff arbitrage + 120 kWh BESS peak shaving |
| **Seeds, Rockwool/Coco Substrates, Nutrients & CO₂** | `$46,500` | Single-ion zero-discharge cuts fertilizer spend by 35% |
| **Packaging (Compostable Clamshells/Labels) & Local Cold Delivery** | `$52,000` | Automated Zone 0 packing line |
| **Robotics & MEP Maintenance / Parts Reserve (4% hardware)** | `$48,000` | Tactile silicone finger skins, seals, filters, LED/pump spares |
| **Remote Supervisory Agronomist + On-Call Tech (0.5 FTE eq.)** | `$45,000` | 90% labor cost reduction vs. conventional greenhouse (`~6–8 FTE`!) |
| **Water, Insurance & Connectivity** | `$16,500` | 95.4% water reuse minimizes municipal water fees |
| **Total Annual OPEX** | **`$278,410 / yr`** | **`$4.60 / kg`** fully loaded production cost! |

### Financial Performance Summary
- **Annual EBITDA:** **`$495,440 / yr`** (**`64.0%`** operating margin!)
- **Simple Payback Period:** **`3.88 years`** (`$1.92M / $495.4k`)
- **5-Year Cumulative EBITDA:** **`$2.48M`** | **10-Year IRR:** **`~22.8%`**
- **Scale Multiplier:** Because Zone 0 (Edge AI cluster, fertigation skid, optical packer) easily supports up to `3×` growing area with minimal incremental cost, scaling from `600 m²` to a `1,800 m²` 3-module campus compresses CAPEX/m² by `~28%` and lowers payback to **`2.7 years`**!
