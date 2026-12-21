# Starlink V3 Orbital Satellite EPS Battery Pack — Engineering Design Specification

**Document ID:** `SLV3-EPS-SPEC-001`  
**Revision:** `A`  
**Assembly Part Number:** `SLV3-BAT-100V-3K6`  
**Target Platform:** SpaceX Starlink V3 Orbital Spacecraft (~2,000 kg Starship-launched VLEO broadband satellite)  
**Design Priority:** Balanced flight baseline (proven 21700 COTS aerospace chemistry, 5-year VLEO cycle life, NASA JSC 20793 propagation-resistant thermal/structural packaging, N-1 modular fault tolerance)

---

## 1. Executive Summary

This document defines the complete electromechanical, thermal, structural, and Battery Management System (BMS) design for the **SLV3-BAT-100V-3K6**, a modular **100.8 V nominal / 3.63 kWh (BOL)** lithium-ion battery pack Orbital Replacement Unit (ORU) engineered for the **Starlink V3** spacecraft Electrical Power Subsystem (EPS).

Four identical, fault-isolated `SLV3-BAT-100V-3K6` modules operate in parallel on the Starlink V3 primary high-voltage bus (**14.52 kWh BOL total spacecraft storage**), delivering **N-1 single-module fault tolerance** across a **5-year, ~28,700-cycle VLEO mission** at 350 km altitude.

| Parameter | Single Module (`SLV3-BAT-100V-3K6`) | Spacecraft EPS (4× Modules) | Notes / Basis |
| :--- | :---: | :---: | :--- |
| **Cell Chemistry & Format** | Molicel INR21700-P45B (NMC/NCA) | Same | Proven low-DCIR ($13\text{ m}\Omega$), $-40^\circ\text{C}$ capable, aerospace COTS |
| **Electrical Topology** | **28S8P** (224 cells) | 4× parallel 28S8P (896 cells) | Dual-bay 14S+14S U-turn (cancels magnetic dipole) |
| **Nominal Voltage** | **100.8 V** | 100.8 V bus | $28 \times 3.60\text{ V}$; high-voltage minimizes harness $I^2R$ loss |
| **Operational Voltage Window** | **92.4 V – 114.8 V** | 92.4 V – 114.8 V | 3.30 V – 4.10 V/cell derated EOC for 29,000-cycle life |
| **Hard Safety Limits (UVP / OVP)** | **84.0 V / 117.6 V** | 84.0 V / 117.6 V | 3.00 V – 4.20 V/cell hard hardware disconnect |
| **Nameplate Capacity / Energy (BOL)** | **36.0 Ah / 3,629 Wh** | 144.0 Ah / 14.52 kWh | Rated at 4.20 V; operational derated window ~3.20 kWh |
| **Continuous / Peak Discharge** | **14 A nom / 40 A cont / 60 A (30 s)** | 55 A nom / 160 A cont / 240 A peak | Nominal eclipse load 5.5 kW (0.38 C); N-1 load 0.53 C |
| **Outer Mechanical Envelope** | **480 × 416 × 95 mm** (523 × 460 × 95 mm w/ lugs & connectors) | 4× flat-pack deck bays | Low-profile flat-pack geometry for Starship stacking |
| **Verified Mass (B-Rep CAD)** | **29.47 kg CAD** (30.54 kg w/ 70 g cells + potting) | ~122 kg (~6.1% of 2,000 kg bus) | Includes Al 7075-T6 chassis, two-plane Al 6061 carriers, Cu busbars, HV stage, BMS |
| **Specific Energy** | **231 Wh/kg (cell) / 119 Wh/kg (full shielded ORU)** | — | Includes 7075-T6 structural housing (SF 11.7 at 16.4 g), PPR carriers & HV contactor |
| **Design Lifetime** | **5 years (~28,725 LEO cycles)** | >80% EOL capacity retention | ~25–30% nominal DoD, $15^\circ\text{C} - 25^\circ\text{C}$ operating band |

> **Engineering Transparency & Assumptions:** Because SpaceX does not publicly disclose Starlink V3 internal bus voltage, exact cell model, or solar/eclipse power split, the following baseline assumptions are adopted from public SpaceX V3 filings (~2,000 kg mass, ~350 km VLEO orbit, ~2× V2 solar array power, 1 Tbps phased array + 6×400G laser ISLs) and standard multi-kilowatt LEO spacecraft EPS practice:
> 1. **100 V class primary power bus (28S)** (industry standard for 5–15 kW spacecraft buses).
> 2. **5.5 kW average eclipse bus load** (phased array, beamformer ASICs, 6× optical ISLs, avionics, thermal survival; Argon Hall thruster operation primarily sunlit or throttled in eclipse).
> 3. **Starship qualification quasi-static launch design envelope:** 15 g simultaneous axial + lateral combined load (factor of safety $\ge 1.25$ yield / $\ge 1.40$ ultimate per NASA-STD-5001B / GEVS).

---

## 2. Mission & Orbital Power Sizing

### 2.1 VLEO Orbital Mechanics ($h = 350\text{ km}$)
Using Earth equatorial radius $R_E = 6378.137\text{ km}$ and gravitational parameter $\mu = 398600.4418\text{ km}^3/\text{s}^2$:

- **Semi-major axis:** $a = R_E + h = 6728.137\text{ km}$
- **Orbital period:**
  $$T = 2\pi \sqrt{\frac{a^3}{\mu}} = 5492.4\text{ s} \approx 91.54\text{ min}$$
- **Worst-case ($\beta = 0^\circ$) cylindrical shadow half-angle:**
  $$\alpha = \arcsin\left(\frac{R_E}{a}\right) = \arcsin(0.94798) = 71.44^\circ$$
- **Worst-case eclipse duration:**
  $$t_e = \frac{2\alpha}{360^\circ} \cdot T = 0.3969 \times 91.54\text{ min} = \mathbf{36.33\text{ min}} \text{ (}0.6055\text{ hr)}$$
- **Minimum sunlit recharge duration:**
  $$t_s = T - t_e = \mathbf{55.21\text{ min}} \text{ (}0.9202\text{ hr)}$$
- **Total cycles over 5-year design life:**
  $$N_{\text{cycles}} = 5 \times 365.25 \times \frac{1440}{91.54} \approx \mathbf{28,725\text{ cycles}}$$

### 2.2 Energy & Depth-of-Discharge (DoD) Budget
For an average eclipse load $P_e = 5.5\text{ kW}$ and discharge path efficiency $\eta_d = 0.95$ (cabling + bus regulation):

$$E_{\text{req}} = \frac{P_e \cdot t_e}{\eta_d} = \frac{5500\text{ W} \times 0.6055\text{ hr}}{0.95} = \mathbf{3,506\text{ Wh per eclipse}}$$

With 4 modules online (**14,515 Wh BOL** nameplate; **12,338 Wh EOL** assuming 15% capacity fade at Year 5):
- **Nominal BOL DoD:** $3506 / 14515 = \mathbf{24.2\%}$
- **Nominal EOL DoD (4 modules):** $3506 / 12338 = \mathbf{28.4\%}$ (comfortably below the 30% LEO cycle-life ceiling)
- **N-1 Contingency EOL DoD (3 modules online, 9,253 Wh EOL):** $3506 / 9253 = \mathbf{37.9\%}$ (full unthrottled payload operation preserved even after losing a full module at End of Life!)
- **Sunlit recharge power required (including 96% round-trip cell efficiency):**
  $$P_{\text{chg,total}} = \frac{3506\text{ Wh}}{0.96 \times 0.9202\text{ hr}} \approx \mathbf{3,969\text{ W}} \quad (\approx 992\text{ W / 9.8 A per module, } 0.27\text{ C})$$

---

## 3. Cell Selection & Trade Study

| Metric | Molicel INR21700-P45B (Selected) | LG INR21700-M50LT | Saft VES180 (Space Prismatic/Cyl) |
| :--- | :---: | :---: | :---: |
| Nominal Capacity / Voltage | 4.5 Ah / 3.60 V (16.2 Wh) | 4.9 Ah / 3.63 V (17.8 Wh) | 50 Ah / 3.60 V (180 Wh) |
| DC Internal Resistance (BOL) | **13 mΩ** | 32 mΩ | 2.5 mΩ |
| Low-Temp Discharge Limit | **$-40^\circ\text{C}$** | $-20^\circ\text{C}$ | $-20^\circ\text{C}$ |
| Cell Mass / Specific Energy | 70 g / 231 Wh/kg | 70 g / 254 Wh/kg | 1,110 g / 162 Wh/kg |
| High-Rate Surge Capability | 45 A/cell (10 C) | 14.4 A/cell (3 C) | 100 A (2 C) |
| Constellation Unit Cost & Supply | **Very High volume / Low cost** | High volume / Low cost | Heritage bespoke / 100× cost |

**Rationale:** Starlink V3 is a mass-produced megaconstellation spacecraft. **Molicel INR21700-P45B** cells offer less than half the internal resistance of high-energy 5.0 Ah cells (cutting orbital Joule heating by >55%), retain strong cycle stability when derated to 4.10 V EOC / 28% EOL DoD, operate reliably in cold-soak survival excursions, and support massive constellation production rates with lot-level screening (OCV, ACIR, capacity binning, and X-ray tab inspection).

---

## 4. Electrical Architecture & Protection

### 4.1 28S8P Dual-Bay U-Turn Interconnect Topology
- **Bay A (`-Y` side):** 14 series groups (`S1`–`S14`), 8 parallel cells per row along Y. Current flows from `+X` (`S1`, Pack `B-`) toward `-X` (`S14`).
- **Midpoint Inter-Bay Busbar (`-X` end):** Insulated copper bridge crossing the central structural spine through a PEEK saddle from `S14+` to `S15-`.
- **Bay B (`+Y` side):** 14 series groups (`S15`–`S28`), returning from `-X` (`S15`) to `+X` (`S28`, Pack `B+`).
- **Magnetic Dipole Cancellation:** Opposite current flow vectors in adjacent parallel bays cancel the net current loop area, reducing residual stray magnetic moment during 40 A transients (protecting spacecraft attitude control / magnetorquer budgets).
- **Top-Side Ultrasonic Wire-Bonding (SpaceX/Tesla Aerospace Practice):**
  - All 224 cells are oriented **positive-up** so every cell's top burst-vent opens into the dedicated 6.2 mm vent headspace while every flat negative cell bottom couples thermally to the base cold-plate.
  - Dual **250 µm Al-Si ultrasonic wire bonds** connect each cell's positive cap and negative upper shoulder rim to nickel-plated C11000 copper collector busbars (`5.0 × 2.0 mm`) mounted on a 1.8 mm G10/FR4 insulating carrier frame.
  - Each bond wire acts as a calibrated **~25 A cell-level fuse** per **NASA JSC 20793**, automatically isolating an internally shorted cell from its 7 parallel neighbors before cascading heating occurs.

### 4.2 High-Voltage Switching, Fusing & Isolation Stage
Located in the segregated `-Y` Electronics Bay (`X = +116..+232 mm`, `Y = -192..-12 mm`):
1. **Main Cartridge / Pyro-Capable Fuse (`F_MAIN`):** 100 A, 150 V DC high-interrupting-capacity ceramic fuse (`>20 kA` interrupting rating).
2. **Main High-Voltage Contactor (`K_MAIN`):** Hermetically sealed aerospace latching contactor (Gigavac/TE Kilovac LEV100/EV200 class, 150 V DC / 100 A continuous, low-power coil / pulse-latched to eliminate holding power in orbit).
3. **Precharge Circuit (`R_PRE` + `K_PRE`):** 20 Ω / 50 W chassis-mounted wirewound precharge resistor bolted directly to the cold-plate floor + solid-state high-voltage precharge MOSFET switch (limits bus capacitance inrush current to $\le 5.7\text{ A}$).
4. **Precision Current Shunt (`R_SHUNT`):** $1.0\text{ m}\Omega \pm 0.5\%$, 100 A Manganin Kelvin-sense shunt (100 mV at 100 A) routed via twisted shielded pair to the isolated shunt amplifier (`U4`) on the BMS PCB.
5. **Safe-and-Arm / Manual Service Disconnect (`J_ARM`):** Front-panel red-anodized aerospace interlock plug breaking the contactor coil/arming loop during ground handling and Starship integration.

### 4.3 Resistance & Power Loss Budget (Per Module)
| Contributor | Resistance ($m\Omega$) | Loss at 13.6 A Nom (W) | Loss at 40 A Peak (W) |
| :--- | :---: | :---: | :---: |
| 28S8P Cell Stack ($28/8 \times 13\text{ m}\Omega$) | 45.5 | 8.4 | 72.8 |
| Collector Busbars & Wire-Bonds (28 joints) | 6.5 | 1.2 | 10.4 |
| Main HV Busbars, Fuse & Connector | 4.5 | 0.8 | 7.2 |
| Main Contactor Contacts (`K_MAIN`) | 1.5 | 0.3 | 2.4 |
| Current Shunt (`R_SHUNT`) | 1.0 | 0.2 | 1.6 |
| **Total Series Impedance / Joule Loss** | **59.0 mΩ** | **10.9 W** | **94.4 W** |
| BMS Quiescent + Telemetry Overhead | — | 3.5 W | 4.5 W |
| **Total Module Heat Dissipation** | — | **14.4 W** | **98.9 W** |

---

## 5. Thermal Management & NASA JSC 20793 Safety (PPR)

### 5.1 Orbital Thermal Architecture
- **Conduction Path (Vacuum-Only, Zero Convection):**
  1. Cell heat conducts radially through `0.2 mm` low-outgassing thermally conductive dielectric potting ($k \approx 1.8\text{ W/m}\cdot\text{K}$, ASTM E595 $<1.0\%$ TML / $<0.1\%$ CVCM) into the **Al 6061-T6 interstitial cell carrier** ($k = 167\text{ W/m}\cdot\text{K}$).
  2. Heat conducts axially down the cell bottom and aluminum carrier webs through a **1.5 mm Bergquist Sil-Pad K10 / Chomerics THERM-A-GAP** dielectric elastomer ($k = 3.0\text{ W/m}\cdot\text{K}$, breakdown $> 6\text{ kV}$) into the **6.0 mm precision-lapped Al 7075-T6 base cold-plate**.
  3. Base cold-plate bolts directly to the Starlink V3 spacecraft thermal deck / heat-pipe radiator via 8× M6 titanium bolts with Grafoil/Cho-Therm interface pad ($h_c \ge 1500\text{ W/m}^2\cdot\text{K}$).
- **Steady-State Temperature Gradient Estimate (Nominal 14.4 W eclipse / 11 W charge):**
  - Footprint area of dual cell carriers: $2 \times 0.336\text{ m} \times 0.192\text{ m} = 0.129\text{ m}^2$.
  - Heat flux across Sil-Pad: $q'' = 14.4 / 0.129 = 111.6\text{ W/m}^2$.
  - $\Delta T_{\text{Sil-Pad}} = q'' \cdot t / k = 111.6 \times 0.0015 / 3.0 = \mathbf{0.06^\circ\text{C}}$!
  - $\Delta T_{\text{cell-to-baseplate}}$ (including cell core radial gradient + carrier conduction): **$< 2.2^\circ\text{C}$ nominal**, **$< 9.5^\circ\text{C}$ at 40 A peak**!
- **Cold-Soak Survival & Operational Heaters:** Dual-redundant Kapton/Polyimide thin-film patch heaters (2 × 25 W, controlled by BMS `U10` low-side switch + mechanical bimetal thermostat backup at $+5^\circ\text{C}$ / $+12^\circ\text{C}$) bonded to the cell carrier sidewalls keep cells strictly within $+10^\circ\text{C}$ to $+30^\circ\text{C}$ during safe-mode cold excursions.

### 5.2 Thermal Runaway Propagation Resistance (PPR)
- **2.9 mm Interstitial Al 6061-T6 Web (`24.0 mm` pitch for `21.1 mm` cell):** High thermal capacitance aluminum walls absorb and spread side-wall breach energy rapidly toward the baseplate, preventing neighboring cells from reaching separator shutdown ($\sim 130^\circ\text{C}$).
- **Cell-Level Wire-Bond Fusing:** Isolates internal short faults within milliseconds without draining the remaining 7 parallel cells.
- **Dedicated Top Vent Plenum (`6.2 mm` height) + Calibrated Rupture-Disc Flame Arrestor (`V_VENT`):** Located on the `-X` end wall away from the `+X` electronics/harness bulkhead; opens at $35 \pm 5\text{ kPa}$ differential with stainless-steel sintered mesh arrestor to prevent incandescent particulate ejection into the spacecraft bay.

---

## 6. Mechanical & Structural Architecture

- **Primary Chassis (`chassis_housing`):** Monolithic 5-axis CNC-machined **Al 7075-T6** (`E = 71.7 GPa`, `yield = 503 MPa`, `density = 2.81 g/cm³`) flat-pack bath-tub enclosure (`480 × 416 × 88 mm`), featuring:
  - 6.0 mm precision-lapped thermal baseplate (`Z = 0..6 mm`)
  - 8.0 mm perimeter walls with integrated external mounting gussets
  - 12.0 mm full-height central shear spine (`Y = -6..+6 mm`) tying the baseplate to the top lid
  - 8.0 mm internal EMI/thermal bulkhead (`X = +108..+116 mm`) isolating the cell bays from the BMS & HV switching bay
  - 8 × external M6 mounting lugs (`±219 mm` in Y, `±70 / ±205 mm` in X, `10 mm` thick, `Ø6.6 mm` clearance bores with `Ø14 mm` spotfaces)
  - 6 × integral machined M3 BMS PCB standoffs (`Z = 6..24 mm`) + EMI divider rib between HV switching and BMS controller
- **Cell Carriers (`cell_carrier`):** Two CNC-machined **Al 6061-T6** blocks (`336 × 192 × 66 mm` each), each holding 112 × `Ø21.5 mm` cell bores plus interstitial weight-relief pockets, bolted to the chassis floor.
- **Top Structural Lid (`top_lid`):** CNC-machined **Al 6061-T6** orthogrid/ribbed cover (`480 × 416 × 7 mm`, 2.5 mm skin + 4.5 mm internal stiffening ribs) compressed over a conductive EMI/Viton perimeter gasket via 24 × M4 titanium socket-head cap screws (including center spine and bulkhead tie-down screws to keep fundamental panel mode $> 250\text{ Hz}$).
- **Surface Finish:** Chem-film / Alodine Type II Class 3 (electrically conductive chromate conversion coating) on all mating EMI/grounding faces; clear/black space-qualified thermal anodize on exterior non-contact surfaces (low outgassing).

---

## 7. BMS & Telemetry Electronics (`SLV3-BMS-100V`)

Implemented natively in KiCad (`pcb/slv3_bms.kicad_sch` and `pcb/slv3_bms.kicad_pcb`, `96.0 × 160.0 mm`, 1.6 mm FR4 Tg170, 2 oz copper, 6 × M3 mounting holes matching CAD standoffs):

| Functional Block | Key Components | Engineering Function |
| :--- | :--- | :--- |
| **Lower 14S AFE** | `U1` (`ADBMS1818-14S` / `BQ76952` class) + `J1` (15-pin sense) + `R1`–`R4` / `C1`–`C4` RC filters | Measures cells `S1`–`S14` ($\pm 1.5\text{ mV}$ accuracy), passive cell balancing, `NTC1`/`NTC2` Bay A temperature |
| **Upper 14S AFE** | `U2` (`ADBMS1818-14S` / `BQ76952` class) + `J2` (15-pin sense) + `T1` isoSPI isolation | Measures cells `S15`–`S28` floating at +50.4 V to +117.6 V, daisy-chained via galvanic isoSPI |
| **Isolated Current Sense** | `U4` (`AMC1301` reinforced isolated amplifier) + `J3` Kelvin Shunt header | Galvanically isolated ($\ge 5\text{ kV}_{\text{rms}}$) measurement of 1 mΩ main shunt across HV/LV barrier |
| **Isolated Aux Power** | `U5` (Isolated 28V→5V DC-DC `TMV2805S` class) + `U6` (3.3V LDO `TPS7A47` / `LM1117`) | Powers LV logic/MCU domain from spacecraft 28V keep-alive rail with full primary-secondary isolation |
| **Supervisor MCU** | `U3` (Aerospace/Automotive Cortex-M4F `STM32G474` / `TMS570` class) + `Y1` 16 MHz crystal + `U7` isoSPI transceiver | Runs SoC/SoH EKF estimation, autonomous UVP/OVP/OCP/OTP trip logic, balancing scheduler, watchdog |
| **Dual-Redundant CAN-FD** | `U11` (Primary CAN-FD `ISO1042`) + `U12` (Redundant CAN-FD `ISO1042`) → `J6` Telemetry Header | Fault-tolerant spacecraft avionics telemetry & command bus with TVS ESD/surge protection |
| **HV Switch & Heater Drivers** | `U8` (Main Contactor Driver), `U9` (Precharge Driver), `U10` (Heater Switch) → `J5` HV Control Header | Drives latching contactor coil, precharge FET, and survival heaters with hardware fault interlock (`ARM_OK`) |

**HV-to-LV Galvanic Isolation Barrier:** A strict `>= 3.0 mm` copper-free keep-out corridor runs horizontally across the BMS PCB between the High-Voltage AFE/Shunt domain (top half, `Y < 75 mm` in PCB coords) and the Low-Voltage Spacecraft Telemetry/MCU domain (bottom half, `Y > 78 mm`), bridged exclusively by reinforced isolation components (`T1`, `U4`, `U5`, `U8`–`U10`).

---

## 8. Verified CAD Mass Budget & Bill of Materials (BOM)

Exact solid B-rep masses measured directly from the 375-part parametric CAD assembly (`src/checks/verify_pack.py`):

| Item | Part / Subsystem | Material / MPN | Qty | CAD Mass (kg) | Flight Est. (kg) | Share |
| :---: | :--- | :--- | :---: | :---: | :---: | :---: |
| 1 | 21700 Li-Ion Cells | Molicel INR21700-P45B (70 g nom.) | 224 | 14.607 | 15.680 | 51.3% |
| 2 | Primary Chassis Housing | CNC Al 7075-T651 (`SLV3-CHS-001`) | 1 | 7.137 | 7.137 | 23.4% |
| 3 | Two-Plane Cell Carriers | CNC Al 6061-T6 (`SLV3-CAR-001`) | 2 | 3.601 | 3.601 | 11.8% |
| 4 | Orthogrid Top Structural Lid | CNC Al 6061-T6 (`SLV3-LID-001`) | 1 | 2.096 | 2.096 | 6.9% |
| 5 | HV Switching, Connectors & Vent | Kilovac LEV100 / 100A Fuse / 1mΩ / 38999 | 39 | 0.875 | 0.875 | 2.9% |
| 6 | Copper Busbars, G10 & PEEK | C11000 Cu + FR4/G10 + PEEK + Kapton | 50 | 0.838 | 0.838 | 2.7% |
| 7 | Thermal Sil-Pads (Bay A/B) | Chomerics / Bergquist Sil-Pad K10 | 2 | 0.232 | 0.232 | 0.8% |
| 8 | BMS Controller PCB Assembly | `SLV3-BMS-100V` (96×160 mm, 2 oz Cu) | 32 | 0.069 | 0.069 | 0.2% |
| 9 | Lid Fasteners | M4 Titanium Gr. 5 SHCS | 24 | 0.010 | 0.010 | <0.1% |
| **Total** | **SLV3-BAT-100V-3K6 Flight Module** | **375 CAD parts** | — | **29.466 kg** | **30.538 kg** | **100.0%** |

> **Mass Growth & Optimization Path:** At `SF = 11.71` against Al 7075-T6 yield under 16.4 g Starship qualification loads (Section 9), the structural enclosure (`7.14 kg` chassis + `2.10 kg` lid) has substantial margin for further thin-wall pocket optimization (2.0 mm floor pockets, 2.5 mm side webs, CFRP/Al-honeycomb lid), which can reduce structural mass by ~3.5–4.5 kg if needed for a mass-optimized variant.

---

## 9. Verification Results Summary

| Verification Discipline | Tool / Script | Measured Result | Status |
| :--- | :--- | :--- | :---: |
| **3D Geometry & Interference** | `cad model interference` + `src/checks/verify_pack.py` | **0 overlapping pairs** across 375 parts; `0.0000 mm` mating contacts; `0.2000 mm` radial cell potting clearance | **PASS** |
| **Schematic Electrical Rules (ERC)** | `cad kicad_sch erc pcb/slv3_bms.kicad_sch` | **0 errors, 0 warnings** (51 symbols, 65 nets, 206 pins) | **PASS** |
| **PCB Design Rules (DRC) & Sync** | `cad kicad_pcb drc` + `pcb/scripts/verify_pcb.py` | **0 errors, 0 warnings**; 133/133 connections routed; 206/206 pin match; 0/639 off-45° segments; 0 HV tracks south of Y=73 mm; 6/6 M3 holes synced to 0.00 mm | **PASS** |
| **Starship Launch Structural FEA** | CalculiX 2.23 (`fea/launch_loads_study.json`) | 106,111 C3D10 tets (559k DOFs); 16.4 g triaxial load (`4,974 N`, exact 0.00 N reaction balance); **Peak von Mises = 42.95 MPa** (Gauss 38.23 MPa), **SF = 11.71** vs 503 MPa yield; **Max deflection = 0.132 mm** ($\le 0.50\text{ mm}$) | **PASS** |
| **Manufacturing Drawing (ISO A2)** | `src/drawings/chassis_drawing.py` | `drawings/slv3_chassis_drawing.pdf` — 3rd-angle Top/Front/Right/ISO, **0 annotation overlaps**, full hole & tolerance callouts | **PASS** |
| **Photoreal Studio Renders** | `renders/render_pack.py` (Blender 5.2 Cycles) | Assembled hero view + exploded architecture showcase (`renders/`) | **PASS** |
