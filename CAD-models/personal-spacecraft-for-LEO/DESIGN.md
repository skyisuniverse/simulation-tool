# Vesper-1 — Personal Low Earth Orbit (LEO) Spacecraft Design

## 1. Mission Overview & Design Philosophy

**Vesper-1** is a single-occupant personal orbital spacecraft engineered to transport one pilot/passenger to **400 km circular Low Earth Orbit (LEO)**, sustain autonomous orbital operations for **5 days nominal (7 days maximum with 48-hour contingency)**, and return safely to Earth via guided lifting atmospheric reentry, parachute descent, and four-leg touchdown.

### Key Architectural Decisions

| Design Choice | Selection | Engineering Rationale |
| --- | --- | --- |
| **Access to LEO** | **Dedicated / Rideshare Medium-Lift Launch Vehicle** (1,920 mm / 1,666 mm payload adapter) + Integrated Launch Escape System | Single-Stage-To-Orbit (SSTO) is physically infeasible at personal scale due to the rocket equation (~9.4 km/s to LEO) and fixed human/TPS mass overhead. Vesper-1 rides any commercial medium launcher (Falcon 9, Neutron, Vega-C, Terran R, or dedicated 3 m booster) with full pad-to-orbit abort protection. |
| **Configuration** | **Reusable Blunt-Body Lifting Capsule (CM)** + **Separable Orbital Service Module (SM)** | Blunt-body reentry (ballistic coefficient $\beta \approx 264\text{ kg/m}^2$, $L/D \approx 0.28$ via offset CG) caps peak reentry load at $\le 3.8\text{ g}$ and keeps peak heat flux moderate. Jettisoning the SM before reentry keeps reentry mass low while giving generous orbital propulsion, solar power, and radiator area. |
| **Propulsion** | **Non-Toxic "Green" Storable Bipropellant: 92% High-Test Peroxide (HTP) + RP-1** ($I_{\text{sp}} \approx 325\text{ s}$ vac) | Eliminates hypergolic hydrazine/NTO toxicity for safe personal-scale ground turnaround and immediate post-landing hatch access without SCAPE suits, while retaining hypergolic catalyst-bed auto-ignition, unlimited restarts, zero cryogenic boil-off over 7 days, and high bulk density ($1.28\text{ g/cm}^3$). |
| **Habitability** | **2.30 m Base Diameter, $4.2\text{ m}^3$ Internal Pressurized Volume** + **890 mm Panoramic Nose Cupola** | Over $2.4\times$ the internal volume of Mercury ($1.7\text{ m}^3$) and more total volume for one occupant than Soyuz provides for three ($4.0\text{ m}^3$). Allows unstrapping, full-body stretching, and unobstructed Earth observation through the hinged nose-cone cupola. |
| **Recovery / Landing** | **2× Drogue + 3× Main Ringsail Parachutes + 4× Deployable Crush-Core Legs + Retro-Assist Capability** | Triple-main redundancy ensures safe landing even with one main chute out; 4 deployable shock-absorbing legs provide a 3.0 m landing stance with 195 mm ground clearance below the heat shield for land or recovery-barge touchdown (with water-landing buoyancy fallback). |

---

## 2. Principal Dimensions & Coordinate Map

All CAD models use millimetres with **+Z nose-forward** and **$Z = 0$ at the heat shield stagnation apex**:

- **Total Stacked Height**: **5,070 mm** ($Z = -2{,}220\text{ mm}$ OMS nozzle exit to $Z = +2{,}850\text{ mm}$ nose cone tip)
- **Crew Module Height**: **2,850 mm** ($Z = 0$ to $+2{,}850\text{ mm}$)
- **Maximum Capsule Hull Diameter**: **2,300 mm** ($R = 1{,}150\text{ mm}$ at heat shield chine, $14^\circ$ conical backshell)
- **Service Module Length**: **2,026 mm** structural envelope ($Z = -1{,}850$ to $+176\text{ mm}$), plus 370 mm OMS vacuum bell protrusion
- **Stowed Fairing Envelope**: **2,640 mm** diameter (cleanly fits inside 3.0 m+ fairings or fairing-less atop a 2.3 m interstage)
- **Deployed Solar Array Wingspan**: **7,556 mm** tip-to-tip (two 2-panel accordion wings, $4.76\text{ m}^2$ active GaAs area)
- **Deployed Landing Stance**: **3,297 mm** footpad-to-footpad diameter, **159 mm** heat shield ground clearance

---

## 3. Mass Budget & Orbital $\Delta v$ Performance

### 3.1 Mass Breakdown

| Subsystem | Mass (kg) | Notes |
| --- | ---: | --- |
| **Crew Module (CM)** | | |
| Al-Li 2195 Pressure Vessel, Bulkheads & Sub-Floor Deck | 280 | Machined waffle-grid dome/cone, $101.3\text{ kPa}$ cabin ($S_F \ge 2.0$ burst) |
| Composite Backshell Aeroshell & Ceramic/SPAM TPS | 135 | Reusable white silica/SPAM tiles on leeward/side shell |
| PICA-3 Blunt Heat Shield & Ti-6Al-4V Honeycomb Carrier | 185 | $R_{\text{curve}} = 3{,}200\text{ mm}$, $68\text{ mm}$ apex thickness |
| Panoramic Borosilicate Cupola, Side Viewports & Hinged Nose Cone | 85 | Triple-pane fused silica / borosilicate, $110^\circ$ articulated nose cap |
| Starboard Crew Entry Hatch & Latch/Hinge Mechanisms | 55 | Outward-swinging $95^\circ$ pressure hatch with integral viewport |
| Crew Couch, Glass Cockpit Console, Avionics, GNC & Comms | 145 | Dual-redundant flight computers, IMU/star trackers, S/Ka/optical comms |
| ECLSS Hardware & 7-Day Consumables ($\text{O}_2$, $\text{N}_2$, $\text{H}_2\text{O}$, Scrubbers) | 110 | Dual-bed amine swing-bed + backup LiOH, 24 L potable water, 300-bar COPVs |
| Parachute System (2× Drogue, 3× Main Ringsail) & Mortars | 80 | Annular unpressurized recovery bay surrounding cupola tunnel |
| 4× Deployable Landing Legs & Crush-Core Footpads | 75 | $142^\circ$ articulated carbon/Ti struts, stowed cleanly below hatch sill |
| 4× Integrated Abort / Retro-Assist Thruster Pods (dry) | 95 | 8× 25 kN HTP/RP-1 engines canted $18^\circ$ outward ($190\text{ kN}$ axial abort) |
| CM Propellant (Abort / Retro-Assist & Reentry RCS) | 260 | Storable HTP/RP-1; provides pad-to-orbit abort or backup deorbit |
| CM Internal Li-Ion Battery Pack (12 kWh) | 75 | Powers reentry, parachute/leg deployment, and 12 hr post-landing beacon |
| Pilot (Suited) + Personal / Science Payload | 150 | 100 kg suited crew (5th–95th percentile) + 50 kg stowed cargo |
| **CM Wet Mass (Launch)** | **1,730** | **CM Entry Mass (after abort-prop dump / consumables): ~1,480 kg** |
| **Service Module (SM)** | | |
| Composite Structure, Central Thrust Tube & Adapter Ring | 165 | 1,920 mm launch interface, 4× separation clamp latches |
| Thermal Control System (Body Radiators, Cold Plates, Loops) | 65 | $5.5\text{ m}^2$ AZ-93 white curved radiators ($>1{,}400\text{ W}$ rejection) |
| Deployable Solar Array Wings (2×2 Panels, $4.76\text{ m}^2$ GaAs) | 45 | $1{,}650\text{ W}$ BOL peak, $1{,}350\text{ W}$ EOL |
| SM Li-Ion Eclipse Battery Bank (18 kWh) & PCDU | 105 | $<2\%$ depth of discharge per 36-min LEO eclipse |
| Main OMS Vacuum Engine (12 kN HTP/RP-1) & Gimbal | 60 | C-103 niobium 80:1 bell, $I_{\text{sp}} = 325\text{ s}$ |
| 4× Propellant COPV/Ti Tanks, He Pressurant & 4× SM RCS Quads | 85 | 2× 215 L HTP tanks, 2× RP-1/He tanks, 16× HTP catalytic RCS thrusters |
| Deployable Ka-Band High-Gain Dish (530 mm) & Laser Terminal | 25 | High-bandwidth Earth/relay telemetry & video link |
| SM Propellant (407 kg 92% HTP + 63 kg RP-1, O/F 6.5:1) | 470 | Usable orbital maneuvering & deorbit propellant |
| **SM Wet Mass (Launch)** | **1,020** | **SM Dry Mass: 550 kg** |
| **Total Spacecraft Wet Mass** | **2,750** | **Fits comfortably on any medium-lift launcher** |

### 3.2 Orbital $\Delta v$ Budget

With $m_0 = 2{,}750\text{ kg}$, $m_f = 2{,}280\text{ kg}$, and $v_e = g_0 I_{\text{sp}} = 3{,}188\text{ m/s}$:

$$\Delta v_{\text{SM}} = 3{,}188 \ln\!\left(\frac{2{,}750}{2{,}280}\right) = 597\text{ m/s}$$

| Mission Phase | Allocated $\Delta v$ (m/s) | Purpose |
| --- | ---: | --- |
| Orbit Circularization & Injection Trim | 65 | Raise perigee from $200\times 400\text{ km}$ insertion to $400\text{ km}$ circular |
| Orbital Maneuvering / Altitude Excursions / Phasing | 200 | Orbit raising (up to ~550 km), inclination trim, or station rendezvous |
| Attitude Control & Atmospheric Drag Makeup (7 days) | 30 | Sun/nadir pointing and altitude maintenance |
| Nominal Deorbit Burn ($400\text{ km} \to 45\text{ km}$ perigee) | 105 | Controlled atmospheric entry targeting primary landing zone |
| Reserve & Contingency Margin | 197 | Nearly $2\times$ full deorbit reserve (plus ~420 m/s CM emergency backup!) |
| **Total SM $\Delta v$** | **597** | |

---

## 4. Subsystems Summary

### 4.1 Power & Thermal Control
- **Generation**: Dual 2-panel deployable wings ($4.76\text{ m}^2$ triple-junction GaAs @ 30% efficiency) delivering **1,350 W EOL** in sunlight and **~730 W orbit-average** at 400 km (57 min sunlit / 35.6 min eclipse), providing **+52% margin** over the **480 W nominal continuous load**.
- **Storage**: 30 kWh total Li-ion capacity (18 kWh in SM for orbital cycling + 12 kWh in CM for autonomous reentry and 12-hour post-landing recovery).
- **Thermal Rejection**: Active pumped single-phase fluid loop rejecting cabin avionics and metabolic heat to $5.5\text{ m}^2$ of body-mounted AZ-93 optical solar reflector radiators on the SM $+Y/-Y$ flanks (capacity $>1{,}400\text{ W}$ at 290 K), transitioning to an internal flash evaporator / thermal-mass cold sink after SM separation.

### 4.2 Environmental Control & Life Support (ECLSS)
- **Cabin Atmosphere**: $101.3\text{ kPa}$ (14.7 psi) Earth-normal 21% $\text{O}_2$ / 79% $\text{N}_2$ (capable of $70\text{ kPa}$ / 30% $\text{O}_2$ contingency mode), temperature regulated to $18\text{–}24\,^\circ\text{C}$.
- **$\text{CO}_2$ Scrubbing**: Compact dual-bed regenerable amine swing-bed (venting $\text{CO}_2$ to space vacuum) backed by 3× replaceable LiOH cartridges (48-hour zero-power emergency life support).
- **Consumables (7-day sizing)**: 10 kg $\text{O}_2$ (2× 300-bar COPV tanks, includes full cabin repressurization), 8 kg $\text{N}_2$ (1× 300-bar COPV tank), 24 L potable water bladder, compact solid/liquid waste collection locker, and food-warmer galley in the port ($-X$) console.

### 4.3 Entry, Descent, and Landing (EDL) Profile
1. **Deorbit Burn ($T - 45\text{ min}$)**: SM 12 kN OMS engine fires retrograde ($\Delta v \approx 105\text{ m/s}$), targeting $45\text{ km}$ vacuum perigee.
2. **Service Module Separation ($T - 25\text{ min}$)**: Umbilical guillotine/quick-disconnect retracts, 4× perimeter clamp bands release, and pneumatic push-off rods separate the SM cleanly along $-Z$ (SM burns up destructively over the ocean corridor).
3. **Nose Cone Closure & Entry Attitude ($T - 20\text{ min}$)**: Hinged nose cone closes and latches over the cupola; CM cold-gas/HTP RCS orients heat shield forward ($-Z$ along velocity vector).
4. **Atmospheric Entry Interface ($120\text{ km}$, Mach 25)**: Guided bank-angle lifting trajectory ($L/D \approx 0.28$) maintains peak deceleration $\le 3.8\text{ g}$ and peak stagnation heat flux $\le 160\text{ W/cm}^2$ on the PICA-3 ablative shield.
5. **Drogue & Main Parachute Deployment**: At $6\text{ km}$ altitude (Mach 0.5), parachute bay cover jettisons and 2× drogue chutes stabilize the capsule; at $2.5\text{ km}$, 3× main ringsail chutes inflate, reducing descent rate to $6.5\text{ m/s}$.
6. **Landing Leg Deployment & Touchdown**: At $500\text{ m}$, all 4× landing legs swing $142^\circ$ outward and lock (3.0 m stance). Optional 0.8 s terminal pulse from the 4× retro-assist thruster pods trims vertical velocity to $<2.5\text{ m/s}$ just before crush-core footpad contact.

---

## 5. Parametric 3D CAD Architecture

The CAD project under `src/` is structured as modular build123d models composed into the full articulated spacecraft and an interior cutaway inspection model:

| Module | File | Description |
| --- | --- | --- |
| Shared Spec | `src/lib/spec.py` | Single source of truth for all Z-stations, OML equations, clearance budgets, and colors |
| Heat Shield | `src/heat_shield.py` | Blunt spherical PICA-3 tiled ablative shield, Ti-6Al-4V honeycomb carrier & separation flange |
| Pressure Hull & Aeroshell | `src/pressure_hull.py` | Conical TPS backshell, Al-Li 2195 inner pressure vessel, viewports, 4× twin-nozzle abort pods & RCS ports |
| Nose Cupola & Cone | `src/nose_assembly.py` | Panoramic borosilicate glass dome, titanium docking/sensor ring & hinged aerodynamic nose cone |
| Crew Hatch | `src/crew_hatch.py` | Curved starboard pressure hatch, integral viewport, latch handle & slant-axis hinges |
| Cabin Interior | `src/cabin_interior.py` | Sub-floor battery/ECLSS/COPV bay, reclined crew couch, glass cockpit, galley/ECLSS wall & parachute bay |
| Landing Legs | `src/landing_legs.py` | Articulated shock-absorbing landing strut, hydraulic damper & crush-core footpad (instanced 4×) |
| Service Module | `src/service_module.py` | Composite trunk, curved radiators, central thrust tube, 4× propellant tanks, 12 kN OMS engine, RCS & HGA |
| Solar Arrays | `src/solar_arrays.py` | Accordion-folding 2-panel GaAs solar wing (yoke + inner & outer panels, instanced port/starboard) |
| Root Assembly & Cutaway | `src/assembly.py` | `vesper1_spacecraft` (10 moving joints, 5 mission states, `mission_profile` sequence) + `vesper1_cutaway` |

### Articulated Mission States (Interactive in CAD Viewer)
- **`launch_pad`**: All deployables stowed, nose cone & crew hatch closed, SM mated.
- **`boarding`**: Starboard crew hatch swung open $95^\circ$ for cabin ingress/inspection.
- **`orbit_cruise`**: Nose cone open $110^\circ$ (cupola exposed), both 2-panel solar wings deployed ($90^\circ$ root + $180^\circ$ fold, 7.56 m span), Ka-band high-gain dish deployed $75^\circ$.
- **`reentry`**: Service module separated $1{,}400\text{ mm}$ aft, nose cone & hatch sealed, heat shield exposed.
- **`touchdown`**: Service module separated, all 4 landing legs deployed $142^\circ$ below heat shield.
