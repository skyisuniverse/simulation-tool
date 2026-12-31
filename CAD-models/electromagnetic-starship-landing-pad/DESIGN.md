# SpaceX Starship Block 3 (V3) Electromagnetic Levitation Landing Pad

**100% Off-Grid Solar PV + Tesla Megablock Powered Hybrid Superconducting & Linear Induction Arrestor Complex**

![Full Integrated Site Studio Preview](docs/images/site_hero_preview.png)

---

## 1. Executive Architecture & Design Envelope

This engineering design defines a zero-contact **Electromagnetic Levitation & Arrestor Landing Pad (Maglev)** engineered for the latest-generation **SpaceX Starship Block 3 (V3)** architecture ($9.0\text{ m}$ common diameter, Raptor 3 propulsion), powered entirely off-grid by a **$10\text{ MW}_{\text{DC}}$ single-axis tracking bifacial solar PV farm** and **four 20 MWh Tesla Megablocks** ($80\text{ MWh}$ AC / $16 \times$ Megapack 3 units).

Rather than relying on a single flat magnetic plate (which would be destroyed by $3,500\text{ K}$ supersonic methalox exhaust and lacks pitch/roll righting leverage over a $52\text{–}72\text{ m}$ tall vehicle), the pad uses a **Dual-Zone Annular Hybrid Maglev Architecture** wrapped around an open **$7.4\text{ m}$ central refractory flame bore**:

| Subsystem | Design Specification | Engineering Function |
| :--- | :--- | :--- |
| **Target Vehicle Envelope** | Starship Block 3 Ship V3 ($52\text{ m} \times 9\text{ m}$) & Super Heavy V3 ($72.3\text{ m} \times 9\text{ m}$), **$m_{\max} = 225\text{ t}$** | Covers Booster V3 landing mass ($\sim 200\text{–}215\text{ t}$) and Ship V3 with up to $50\text{ t}$ return downmass |
| **Zone 1: Vertical LIM/LSM Array** | **8 twin-arc vertical stator pylons** ($12.5\text{ m}$ active height, $1.85\text{ m}$ width, $1.8\text{ m}$ radial retract stroke) | Cushions final $10\text{ m}$ descent ($3.3\text{–}4.5\text{ MN}$ regenerative braking) + active 5-DOF upright stabilization |
| **Zone 2: Annular HTS Bed** | **16 modular $25\text{ K}$ REBCO 2G HTS cryostat cassettes** ($R = 4.15\text{–}7.15\text{ m}$, $B_{\text{gap}} = 1.65\text{ T}$) | High-pressure magnetic hover cushion ($P_B = 1.08\text{ MPa}$, up to $10.7\text{ MN}$ coupled ceiling) beneath RF-transparent SiC deck |
| **Plume & Thermal Isolation** | **$7.4\text{ m}$ clear central flame bore** + double-curved refractory twin deflector venting $\pm Y$ below grade | Diverts $3,500\text{ K}$ Raptor 3 exhaust cleanly away from all superconducting cryostats and stator windings |
| **Zero-Shock Static Transfer** | **4 retractable Ti-6Al-4V hold-down support cradles** at $32.5^\circ, 147.5^\circ, 212.5^\circ, 327.5^\circ$ | Engages vehicle load pads while hovering magnetically at $z = 0.6\text{ m}$, ramping field down with zero contact impact |
| **Tier 3: Pulsed Power Ring** | **8 radial vaults** ($25\text{ MW} / 200\text{ MJ}$ each = **$200\text{ MW}$ peak / $1,600\text{ MJ}$ usable**) | SiC 3-level NPC VFD inverters + carbon-fiber flywheel/ultracapacitor pulse modules; absorbs regenerative braking |
| **Tier 2: Tesla Megablock BESS** | **4 $\times$ Tesla Megablocks** ($16 \times$ Megapack 3, **$80\text{ MWh}$ AC / $38.4\text{ MW}$ continuous**) | $3.2\text{ days}$ zero-sun storm autonomy + recharges full $1,600\text{ MJ}$ pulse bank from 0–100% in **$41.7\text{ s}$** |
| **Tier 1: Off-Grid Solar PV** | **$10\text{ MW}_{\text{DC}}$** bifacial single-axis tracking array ($23.5\text{ acres}$ full field; 24-table front sector modeled) | Generates $30.4\text{ MWh/day}$ net even in winter design month ($3.8\text{ PSH/day}$) vs $20.0\text{ MWh/day}$ site demand |
| **Flight-Side Mass Penalty** | **$+11.2\text{ t}$** (cryo-chilled 32-slat Al-Cu reaction band + base HTS/eddy-current collar + cryo loop) | Explicit trade-off quantified below; exploits Starship's existing $66\text{ K}$ subcooled LOX sump for $8\times$ conductivity boost |

---

## 2. Dual-Zone Electromagnetic Arrestor Core

![Electromagnetic Arrestor Core 90-Degree Cutaway](docs/images/arrestor_cutaway_exposed.png)

### 2.1 Plume Survival First: Central Flame Duct & RF-Transparent Deck

A monolithic flat magnetic bed beneath a landing rocket fails catastrophically during retropropulsive tail-off: Raptor 3 exhaust exits at $\sim 3,500\text{ K}$ and supersonic dynamic pressure, destroying conventional insulation and inducing quench in cryogenic superconductors. Furthermore, placing a thick steel blast plate over the magnets creates massive eddy-current shielding that attenuates the modulated magnetic field and melts the deck.

This design solves both problems simultaneously:
1. **Elevated Reinforced Concrete Octagonal Plinth ($42\text{ m}$ across flats, deck at $Z = +8.0\text{ m}$):** Incorporates a **$7.4\text{ m}$ open central water-cooled refractory flame bore** dropping directly onto a **double-curved steel-refractory twin flame deflector wedge** inside a $9.6\text{ m} \times 5.2\text{ m}$ subterranean tunnel venting symmetrically along $+Y$ and $-Y$.
2. **Segmented RF-Transparent SiC/$\text{Al}_2\text{O}_3$ Ceramic Deck Cap ($450\text{ mm}$ thick):** Sixteen expansion-jointed ceramic-matrix composite tiles span the annular HTS cryostat trench ($R = 4.05\text{–}7.45\text{ m}$). Because SiC/$\text{Al}_2\text{O}_3$ is electrically non-conductive, magnetic flux passes through with zero eddy-current attenuation while resisting radiant and convective back-splash heat.

### 2.2 Zone 1 — Twin-Arc Vertical LIM/LSM Stator Pylons & 58° Flap Corridors

Eight **$13.8\text{ m}$-tall** structural A-frame gantry pylons (`lim_stator_pylon`) surround the arrestor well on linear deck retraction rails ($1.8\text{ m}$ radial stroke: stowed at $R = 6.65\text{ m}$ during high-thrust descent to stay clear of plume expansion, then translating inward to **$R = 4.85\text{ m}$** for a **$230\text{ mm}$ centerline / $219\text{ mm}$ slat-corner air gap** during capture).

* **Aft Flap Corridor Geometry:** Starship Block 3's twin aft aerodynamic flaps extend $4.3\text{ m}$ radially outward from the barrel starting at $Z_{\text{veh}} = 6.8\text{ m}$. A naive regular octagon of tall pylons at $45^\circ$ increments collides with Starship's aft flaps during descent. Instead, the 8 pylons are arranged in a **double-symmetric twin-arc pattern** at:
  $$\theta_{\text{pylons}} = \left\{15^\circ,\; 50^\circ,\; 130^\circ,\; 165^\circ,\; 195^\circ,\; 230^\circ,\; 310^\circ,\; 345^\circ\right\}$$
  This opens two unobstructed **$58^\circ$ aerodynamic flap corridors** centered on $+Y$ ($90^\circ$) and $-Y$ ($270^\circ$) — verified at **$1,369\text{ mm}$ minimum 3D clearance** even in the lowest `cradled_landed` pose — while also placing all 8 heavy pylon foundations onto solid reinforced concrete flank piers rather than over the hollow $\pm Y$ flame-trench ceilings.
* **Vertical Braking & Shear Stress Closure:** Each pylon houses 5 vertically stacked 3-phase liquid-cooled copper Linear Induction / Synchronous Motor (LIM/LSM) cassettes behind ceramic blast tiles ($12.5\text{ m}$ active stroke height). Engaging the vehicle's $5.4\text{ m}$-tall Aft Reaction Band gives an active electromagnetic interaction area of:
  $$A_{\text{LIM}} = 8 \times 1.85\text{ m} \times 5.4\text{ m} = 79.9\text{ m}^2$$
  - **Nominal Capture ($v_0 = 10\text{ m/s}$ over $\Delta z = 10\text{ m}$):** Average deceleration $a = 0.51\text{ g}$, total average vertical force $F = m(g + a) = 3.33\text{ MN}$, requiring just **$41.7\text{ kPa}$ electromagnetic shear stress**.
  - **Emergency Engine-Out Margin ($v_0 = 12\text{ m/s}$ over $\Delta z = 10\text{ m}$):** Average deceleration $a = 0.73\text{ g}$, total average force $F = 3.83\text{ MN}$, requiring **$47.9\text{ kPa}$ shear stress** — comfortably below proven naval EMALS linear-motor shear ratings ($100\text{–}150\text{ kPa}$).
* **Active 5-DOF Upright Stabilization:** Each pylon carries a top-mounted phased-array mmWave radar & solid-state LiDAR sensor pod sampling vehicle pose at $1\text{ kHz}$. By commanding independent 3-phase slip and normal reluctance currents across opposite twin-arc pylons (and differentially between upper and lower stator cassettes over a $5.4\text{ m}$ vertical lever arm), the array generates **$>5.1\text{ MN}\cdot\text{m}$ active pitch/roll righting authority** — over $2.2\times$ the gravitational overturning torque ($2.31\text{ MN}\cdot\text{m}$) of a $225\text{ t}$ Starship tilted $3^\circ$ in a $15\text{ m/s}$ coastal crosswind.

### 2.3 Zone 2 — 16-Cassette 25 K REBCO 2G HTS Superconducting Levitation Ring

![Modular 25 K REBCO HTS Cryostat Cassette](docs/images/hts_cassette.png)

Tucked inside the annular foundation pocket beneath the ceramic deck cap sit **16 modular vacuum-insulated cryostat wedge cassettes** (`hts_cryostat_cassette`, $R = 4.15\text{–}7.15\text{ m}$), each containing:
* An outer 304L stainless vacuum vessel resting on low-conductivity G10/FR4 thermal support pads;
* A $77\text{ K}$ aluminum thermal radiation shield liner;
* Twin stacked **copper-stabilized REBCO 2G High-Temperature Superconducting (HTS) double-pancake racetrack coils** cooled to **$25\text{ K}$** by closed-loop helium gas from the adjacent western cryoplant;
* A radial coaxial cryo-feed & binary HTS current-lead port linking to the ring bus.

At an operational air-gap magnetic flux density of **$B_{\text{gap}} = 1.65\text{ T}$** (well within REBCO's $4\text{–}6\text{ T}$ winding capability at $25\text{ K}$):
$$P_B = \frac{B_{\text{gap}}^2}{2\mu_0} = \frac{1.65^2}{2 \times 4\pi \times 10^{-7}} = 1.083\text{ MPa}$$
Acting over Starship's $28.1\text{ m}^2$ annular base collar ($R = 3.65\text{–}4.72\text{ m}$), even at a conservative $35\%$ air-gap flux-coupling factor, the superconducting bed delivers up to **$10.67\text{ MN}$ repulsive ceiling ($4.83\times$ vehicle weight)** — allowing low-current, high-margin levitation hover at $z = 2.2\text{ m}$ with zero mechanical contact shock.

---

## 3. Vehicle-Side Electromagnetic Interface & Mass Trade-Off

![Starship V3 Base Maglev Interface & Raptor 3 Cluster](docs/images/starship_base.png)

Every rocket-side maglev system faces an unavoidable payload mass trade-off: conductive/magnetic hardware must fly to orbit and survive reentry. This design minimizes flight mass by **eliminating heavy permanent magnets or active cryocoolers from the rocket**, exploiting instead a synergy unique to Starship:

1. **Cryo-Chilled 32-Slat Laminated Al-Cu Aft Reaction Band ($Z_{\text{veh}} = 0.75\text{–}6.15\text{ m}$, $R = 4.62\text{ m}$):**
   * Thirty-two circumferential laminated $\text{Al-6101}/\text{Cu-Cr-Zr}$ reaction bars separated by ceramic thermal-expansion spacer ribs wrap the lower aft skirt (leeward of reentry stagnation, sheltered by the outer ceramic fairing ribs).
   * **Cryogenic Conductivity Synergy:** Starship already carries **subcooled LOX at $\sim 66\text{–}77\text{ K}$**. Ten minutes prior to atmospheric entry/landing, an isolated closed-loop $\text{N}_2/\text{He}$ secondary thermosiphon loop heat-exchanged to the LOX header sump pre-chills the Al-Cu reaction band to $\sim 80\text{ K}$, increasing electrical conductivity by **$\sim 8\times$** over room temperature. That slashes induced $I^2 R$ Joule heating by nearly an order of magnitude and boosts vertical LIM braking efficiency across the $230\text{ mm}$ air gap without flying dedicated cryocoolers.
2. **Base Annular HTS/Eddy-Current Levitation Collar ($Z_{\text{veh}} = 0\text{–}0.75\text{ m}$, $R = 3.65\text{–}4.72\text{ m}$):**
   * Houses a cryo-chilled short-circuited copper/REBCO persistent reaction ring inside a Ti-6Al-4V thermal shroud, leaving a **$7.3\text{ m}$ clear central bore** for all 3 Sea-Level + 3 Vacuum Raptor 3 bell nozzles (or all 33 Booster V3 Raptor 3 nozzles).
   * Incorporates **4 aerospace-orange Ti-6Al-4V cradle load-bearing pads** aligned at $32.5^\circ, 147.5^\circ, 212.5^\circ, 327.5^\circ$ to mate flush onto the pad's retractable support cradles once hover velocity is zeroed.

### Flight Hardware Mass Penalty Breakdown (Starship V3 Upper Stage)

| Component | Mass Budget | Notes |
| :--- | :---: | :--- |
| 32-Slat Cryo-Chilled Al-Cu Aft Reaction Band + Ceramic Spacers | $5.4\text{ t}$ | Laminated to suppress undesired cross-axis eddy drag |
| Base Annular HTS/Copper Reaction Collar & Ti-6Al-4V Shroud | $4.1\text{ t}$ | Replaces landing legs & heavy shock-absorbing crush cores |
| Secondary $\text{N}_2/\text{He}$ Cryo-Chiller Manifolds & LOX Heat Exchanger | $0.9\text{ t}$ | Passive thermosiphon/low-head pump linked to LOX sump |
| 4 $\times$ Hardened Cradle Load Pads & Structural Thrust-Ring Stiffeners | $0.8\text{ t}$ | Transfers $225\text{ t}$ static load cleanly without point shock |
| **Gross Vehicle Maglev Hardware Mass** | **$11.2\text{ t}$** | — |
| *Credit: Deleted Heavy Landing Legs + Hydraulic Deployment Actuators* | *$-3.2\text{ t}$* | *Zero mechanical landing gear required on Ship V3* |
| **Net Orbital Payload Penalty (Ship V3 vs. Legged Starship)** | **$+8.0\text{ t}$** | $\sim 8\%$ of Block 3's $100\text{ t}$ reusable LEO payload |

*(For a **Super Heavy Booster**, which already flies legless for Mechazilla tower catch, the full $+11.2\text{ t}$ penalty reduces LEO payload by only $\sim 1.5\text{–}2.0\text{ t}$ due to the booster's $\sim 6:1$ staging mass-ratio sensitivity — making a booster maglev pad surprisingly mass-competitive!)*

---

## 4. 100% Off-Grid Solar PV, Tesla Megablock, & Pulsed-Power Architecture

![Site Master Plan Top View](docs/images/site_top.png)

A $225\text{ t}$ vehicle arresting from $10\text{–}12\text{ m/s}$ requires **$45\text{–}50\text{ MW}$ mechanical power** ($\sim 100\text{–}180\text{ MW}$ peak electrical power accounting for air-gap LIM efficiency, reactive power, and 5-DOF stabilization) for $2\text{–}4\text{ seconds}$, yet consumes only **$\sim 0.35\text{ MWh}$ ($1,200\text{ MJ}$) total electrical energy per landing**. Utility LFP batteries cannot discharge at $20\text{ C}$ directly without extreme oversizing. Therefore, the site uses a **3-Tier Energy Hierarchy** linking solar collection cleanly to multi-hundred-megawatt magnetic pulses:

```
[Tier 1: 10 MW_DC Bifacial Tracking Solar PV Field (23.5 acres)]
        │  DC -> 34.5 kV AC via Central Solar Inverter Skids
        ▼
[Tier 2: 4x Tesla Megablocks = 80 MWh AC / 38.4 MW Continuous (16x Megapack 3)]
        │  34.5 kV Armored Feeder Busway through Concrete Blast Berm Culvert
        ├─────────────────────────────────────────────┐
        ▼                                             ▼
[25 K Closed-Loop Cryoplant & Site Baseload]   [Tier 3: 8x Radial Pulsed-Power Vaults]
  (~0.75 MW continuous = 18 MWh/day)             (25 MW / 200 MJ each = 200 MW / 1,600 MJ)
                                                 SiC 3-Level NPC VFDs + Flywheel/Ultracap
                                                      │  High-Current Deck Busways
                                                      ▼
                                               [8x LIM Pylons + 16x REBCO HTS Coils]
```

### 4.1 Tier 2 — Tesla Megablock Utility Yard (4 Blocks = 80 MWh AC)

![Tesla Megablock 20 MWh Unit Studio Render](docs/images/tesla_megablock_preview.png)

Each **Tesla Megablock** integrates **4 $\times$ Megapack 3** units ($8.1\text{ m} \times 1.65\text{ m} \times 2.8\text{ m}$, $5\text{ MWh}$ LFP each, simplified heat-pump thermal bay) with a factory-assembled central **$10\text{ MVA}$ medium-voltage transformer, vacuum switchgear, and overhead busbar canopy** ($20\text{ MWh}$ AC / $9.6\text{ MW}$ continuous per block, $91\%$ MV round-trip efficiency).

* **Daily Energy Budget:**
  - Continuous $25\text{ K}$ Cryoplant ($16$ MLI vacuum cryostats + binary HTS current leads) + Site Controls/Cooling/Tracking: **$0.75\text{ MW}$ continuous = $18.0\text{ MWh/day}$**.
  - High-Cadence Operations (up to **4 Starship landings/day** $\times 0.40\text{ MWh}$ incl. HTS pre-charge & post-landing recool): **$1.6\text{–}2.0\text{ MWh/day}$**.
  - **Total Site Demand:** **$20.0\text{ MWh/day}$**.
* **Multi-Day Autonomy & Rapid Recharge:** Four Tesla Megablocks provide **$80\text{ MWh}$ AC** ($64\text{ MWh}$ usable at $80\%$ DoD $\rightarrow$ **$3.2\text{ full days}$ of zero-sun coastal storm autonomy**). At **$38.4\text{ MW}$ continuous discharge**, the 4-Megablock yard recharges the entire $1,600\text{ MJ}$ ($0.44\text{ MWh}$) pulsed-power ring from $0\text{ to }100\%$ in just **$41.7\text{ seconds}$**, supporting back-to-back booster + ship landings with zero grid connection.

### 4.2 Tier 1 — 100% Off-Grid Solar PV Array ($10\text{ MW}_{\text{DC}}$)

* Sized for worst-case winter insolation at a Starbase/Boca Chica latitude ($26^\circ\text{N}$, $3.8\text{ peak sun hours/day}$ winter minimum) and $80\%$ combined PV-to-BESS-to-load efficiency:
  $$E_{\text{net,winter}} = 10\text{ MW}_{\text{DC}} \times 3.8\text{ h/day} \times 0.80 = \mathbf{30.4\text{ MWh/day}} \quad (1.52\times \text{ margin over } 20.0\text{ MWh/day demand})$$
* The full $10\text{ MW}_{\text{DC}}$ field spans **$23.5\text{ acres}$** ($45\%$ ground coverage ratio, $22^\circ$ single-axis E-W tracking bifacial panels). The 3D CAD site assembly models the complete 4-Megablock yard, $34.5\text{ kV}$ collector substation, protective $6.5\text{ m}$ trapezoidal concrete blast berm, and the **24-table ($48\text{ m} \times 64\text{ m}$) front collector sector** of the solar array feeding directly into two MV inverter skids.

### 4.3 Tier 3 — 8 Radial 25 MW / 200 MJ Pulsed-Power Conditioning Vaults

Placed immediately outside the octagonal plinth behind each of the 8 LIM pylons (minimizing cable inductance and $I^2 R$ losses), each blast-hardened vault delivers **$25\text{ MW}$ real / $31.25\text{ MVA}$ apparent** and stores **$200\text{ MJ}$ usable energy** across four vertical high-speed carbon-fiber flywheel / ultracapacitor pulse cylinders paired with 3-level SiC NPC variable-frequency drives ($0\text{–}400\text{ Hz}$). During descent, regenerative braking energy from the LIM stators feeds directly back into the flywheel/ultracapacitor DC bus, and $>70\%$ of the $242\text{ MJ}$ stored in the HTS coils is recovered back into the banks after static cradle lock-in.

---

## 5. Operational Landing Sequence & Fail-Safe Architecture

![Cutaway Hero View — Starship V3 Hovering on Superconducting Cushion](docs/images/cutaway_hero_preview.png)

| Phase | Vehicle Elevation ($Z$ above Deck) | System Action |
| :--- | :---: | :--- |
| **1. Pre-Charge ($T - 180\text{ s}$)** | In flight | Megablocks charge 8 pulsed vaults to $1,600\text{ MJ}$ ($42\text{ s}$) and ramp 16 REBCO HTS coils to $1.65\text{ T}$ standby ($1.5\text{ MW}$). Vehicle chills Al-Cu reaction band to $80\text{ K}$ via LOX sump loop. Pylons stowed at $R = 6.65\text{ m}$. |
| **2. Approach (`approach`)** | $Z = +12.5\text{ m}$ | Starship completes retropropulsive flip/burn over central $7.4\text{ m}$ flame duct; plumes vent cleanly through subterranean twin deflector. Raptor engines throttle to cutoff as vehicle enters top capture gate at $v_0 \le 10\text{ m/s}$ with aft flaps aligned to $\pm Y$ $58^\circ$ corridors. |
| **3. Active Arrest (`arrest_capture`)** | $Z = +12.5 \to +2.2\text{ m}$ | 8 LIM pylons engage inward ($R = 4.85\text{ m}$); 3-phase SiC VFDs apply $3.3\text{–}4.5\text{ MN}$ smooth $0.5\text{–}0.73\text{ g}$ regenerative braking while $1\text{ kHz}$ LiDAR/mmWave feedback nulls tilt ($<0.1^\circ$) and lateral drift ($<50\text{ mm}$). |
| **4. Magnetic Hover (`levitating_hover`)** | $Z = +2.2\text{ m}$ | Annular $25\text{ K}$ REBCO HTS bed provides $1\text{ g}$ zero-contact magnetic cushion. Four Ti-6Al-4V hold-down support cradles extend smoothly beneath vehicle base collar load pads. |
| **5. Zero-Shock Lock-In (`cradled_landed`)** | $Z = +0.6\text{ m}$ | Vehicle settles at $<0.02\text{ m/s}$ onto the 4 cradle load seats; HTS & LIM currents ramp smoothly to zero over $3\text{ s}$, recovering $>70\%$ stored field energy back into the pulse vaults. |

* **Quench & Fault Fail-Soft Protocols:**
  - *Single-Vault or Single-Pylon Loss:* Remaining 7 vaults ($175\text{ MW} / 1,400\text{ MJ}$) and opposite-pair symmetric derating retain full $1.4\times$ arrest margin; emergency dump resistors safely absorb HTS coil energy within $1.2\text{ s}$ if any cryostat detects a superconducting quench.
  - *Power Loss during Arrest:* Because the $1,600\text{ MJ}$ flywheel/ultracapacitor vaults are physically co-located at the pad and pre-charged before landing clearance is granted, a Megablock yard fault mid-landing cannot interrupt an active capture.
  - *Passive Eddy-Current Backup:* Even under complete inverter trip, passive conductive repulsion in the cryo-chilled Al-Cu band against the persistent-mode HTS coils provides intrinsic passive magnetic damping.

---

## 6. Architectural Trade-Off Matrix

| Metric | **Maglev Arrestor Pad (This Design)** | **Mechazilla Tower Catch (Chopsticks)** | **Deployable Mechanical Legs** |
| :--- | :--- | :--- | :--- |
| **Touchdown Mechanical Shock** | **Zero** ($0.5\text{ g}$ magnetic cushion) | Low–Moderate (hydraulic carriage damping) | High (structural impact & rebound) |
| **Vehicle Dry-Mass Penalty** | **High** ($+8.0\text{ t}$ net Ship / $+11.2\text{ t}$ gross) | **Lowest** ($\sim 1\text{–}2\text{ t}$ catch pins) | Moderate ($3\text{–}5\text{ t}$ legs + crush cores) |
| **Guidance & Positioning Tolerance** | **High** ($\pm 0.8\text{ m}$ lateral capture + active 5-DOF righting) | Tight ($\pm 0.3\text{ m}$ tower-arm window) | Very High (wide flat concrete pad) |
| **Ground Infrastructure CAPEX** | **Very High** (HTS cryoplant, $200\text{ MW}$ pulse vaults, $80\text{ MWh}$ Megablocks, $10\text{ MW}$ solar) | High ($146\text{ m}$ launch/catch tower) | Low (flat reinforced concrete pad) |
| **Turnaround & Reflight Wear** | **Ultra-Low** (zero mechanical contact wear) | Low (arm/pad inspections) | Moderate (crush core / leg actuator swap) |
| **Optimal Mission Niche** | Ultra-high-cadence Earth-to-Earth point-to-point passenger Starports & zero-shock fragile cargo return | Orbital launch/catch reuse at Starbase & KSC | Unprepared planetary surfaces (Moon / Mars) |

---

## 7. Parametric CAD Models & Verification Record

All CAD models are authored in parametric `build123d` Python (`src/`) with centralized constants in `src/lib/specs.py` (units: millimetres, `+Z` up):

| Model Script & Function | Parts | Envelope ($X \times Y \times Z$) | Mechanism & Verification |
| :--- | :---: | :---: | :--- |
| `src/landing_pad_site.py::electromagnetic_starship_landing_pad` | 840 | $164.0 \times 122.0 \times 62.65\text{ m}$ | `LinearJoint("starship_altitude")`, 4 states, `landing_arrest` (9 s); **0 overlaps across all 4 poses** |
| `src/landing_pad_site.py::landing_pad_cutaway_hero` | 407 | $68.0 \times 62.0 \times 62.55\text{ m}$ | $90^\circ$ cutaway exposing HTS coils & flame deflector + articulated Starship V3 |
| `src/arrestor_core.py::arrestor_core` | 403 | $80.3 \times 51.5 \times 21.1\text{ m}$ | Full arrestor plinth, 16 HTS cassettes, 8 LIM pylons, 8 pulse vaults, 25 K cryoplant (**0 overlaps**) |
| `src/arrestor_core.py::arrestor_core_cutaway` | 322 | $61.7 \times 51.5 \times 21.1\text{ m}$ | Open-quadrant cutaway exposing REBCO coils and twin flame deflector |
| `src/energy_microgrid.py::energy_microgrid` | 346 | $59.0 \times 102.0 \times 5.0\text{ m}$ | 4 $\times$ Tesla Megablocks ($80\text{ MWh}$), MV substation, 24-table solar tracker sector (**0 overlaps**) |
| `src/energy_microgrid.py::tesla_megablock` | 31 | $21.2 \times 7.8 \times 3.8\text{ m}$ | Standalone 20 MWh Megablock (4 $\times$ Megapack 3 + MV transformer + busbar canopy; **0 overlaps**) |
| `src/starship_v3_maglev.py::starship_v3_maglev` | 84 | $9.6 \times 17.6 \times 52.0\text{ m}$ | Starship Block 3 + 6 Raptor 3 + 32-slat Al-Cu reaction band + base HTS collar (**0 overlaps**) |
| `src/arrestor_core.py::hts_cryostat_cassette` | 7 | $3.32 \times 2.53 \times 1.64\text{ m}$ | Open-lid $25\text{ K}$ REBCO double-pancake superconducting cryostat inspection unit (**0 overlaps**) |

Automated clearance and physics verification is executable at any time via `cad run checks/verify_design.py`.
