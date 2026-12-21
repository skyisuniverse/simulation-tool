# Benchtop Automated DNA Synthesizer & DNA-Guided Hardware Fabricator (DNA-FAB X1)

A parametric 3D CAD and electromechanical system design implementing the **Benchtop DNA Synthesizer** architecture described in [hardware-production-with-dna-(dna-assembled-computer).md](https://github.com/skyisuniverse/simulation-tool/blob/main/ideas/nanotechnology/hardware-production/dna/hardware-production-with-dna-(dna-assembled-computer).md) (Parts 8–10: Benchtop Form-Factor, Closed-Loop Automation, and 2.5–4 Hour Production Pipeline).

---

## 1. System Overview & Form-Factor (Part 8)

Instead of a multi-billion-dollar optical EUV lithography fab, the **DNA-FAB X1** consolidates wet enzymatic DNA synthesis, programmable microfluidic routing, thermal DNA origami folding, wet metallization/CNT alignment, automated optical inspection, and RF oxygen-plasma sacrificial baking into a single closed-loop benchtop instrument.

| Parameter | Specification |
| :--- | :--- |
| **Overall Envelope (Closed)** | **580 mm (W) × 430 mm (D) × 274 mm (H)** |
| **Total Calculated Mass** | **~40.1 kg** (hollow powder-coated Al chassis, anodized optical deck, stainless vacuum furnace) |
| **Part Count** | **306 parts** (197 distinct geometries across 9 parametric sub-assemblies) |
| **Optical Deck Datum** | `Z = 64.0 mm` (8 mm machined anodized aluminum optical-breadboard deck) |
| **Target Substrate** | **50 mm (2-inch) monocrystalline silicon wafer** hosting a postage-stamp-scale 3D carbon-nanotube / metallized nanocircuit die array |
| **User Interface** | Sloped ergonomic front HMI console (7" capacitive touchscreen, Run/Pause halo ring, E-Stop, 4-Phase status LEDs, front USB-C/MicroSD blueprint input) |
| **Safety & Access** | 3-sided smoked borosilicate/polycarbonate panoramic canopy (`0°–68°` rear-hinged `RevoluteJoint`), rear dual cooling exhaust fans, IEC/Ethernet/O2/N2/Vacuum rear utility bulkhead |

---

## 2. Four-Station Closed-Loop Architecture (Parts 9 & 10)

The process deck (`Z = 64.0 mm`) organizes all four automated fabrication phases into a continuous, collision-free fluidic and robotic loop:

```text
[ Station 1: Left Bay ]        [ Station 2: Center-Rear ]       [ Station 3: Front-Center ]      [ Station 4: Right Bay ]
8 Chilled Reagent Vials   ──>  Microfluidic Logic Chip     ──>  Wet Deposition Flow Cell   ──>  Robotic Vacuum Furnace
(A,T,C,G + Scaffold,           (Borosilicate/PDMS chip,         (50 mm wafer, Viton seal,       (Double-wall SS vessel,
 CNT, Metal Salt, Reducer)      8-Ch Pneumatic Valves)           N2 dry-blow air knife)          RF O2 plasma ring, CF window)
  └─> 8-Ch Micro-Pumps           └─> Micro-Thermal Cycler         └─> Inline Optical QC Scope     └─> Dual MFCs (O2 / N2)
  └─> Enzymatic TdT Synth            (Heatsink + Peltier TEC          & Titanium Wafer Shuttle        & Dual-Stage Vac Pump
  └─> Buffer Waste Bottle             + Copper Ramp Block)
```

### Station 1 — Reagent Storage & Enzymatic DNA Synthesizer (`src/reagent_bay.py`)
*Maps to Phase 1: Enzymatic DNA Synthesis (30–60 min).*
- **Chilled 8-Vial Reagent Thermal Block**: Anodized aluminum cradle holding 8 borosilicate vials (`Ø25 mm`) with color-coded septum caps, PEEK capillary ferrules, and swept PTFE feed lines:
  - **Front Row (Nucleotide Precursors)**: Adenine (`A`, red), Thymine (`T`, blue), Cytosine (`C`, green), Guanine (`G`, orange).
  - **Rear Row (Nanofab Precursors)**: M13 Viral DNA Scaffold (violet), Dispersed CNT Ink (carbon black), Metal Ion Salt $HAuCl_4 / CuSO_4$ (gold), Chemical Reducing Agent & Rinse Buffer (cyan).
- **8-Channel Precision Micro-Pump Bank**: Compact peristaltic/diaphragm pump heads metering reagents down to microliter/nanoliter volumes, with waste flush lines routed to the frosted **Recyclable Saltwater Buffer Recovery Bottle**.
- **Enzymatic TdT Oligo Synthesis Reactor**: Thermally stabilized 37 °C cradle holding a removable PEEK 4-column solid-phase CPG enzymatic synthesis cartridge (room-temperature, non-toxic enzymatic oligo printing) feeding four PTFE capillaries straight into Station 2.

### Station 2 — Programmable Microfluidic Logic Chip & Micro-Thermal Cycler (`src/microfluidics.py`)
*Maps to Phase 2: Fluidic Mixing & DNA Origami Folding (15–30 min).*
- **Programmable Microfluidic Logic Chip Stage**: Dark-field cyan-backlit stage clamping a borosilicate/PDMS router chip with etched serpentine mixers, 4×4 microfluidic logic channels, overhead **Optical Bubble & Pressure Sensor Arch**, and brass capillary manifolds.
- **8-Channel Pneumatic Microvalve Manifold**: High-speed miniature solenoid valves with status LEDs and a front-facing pressure regulator dial gauge, driving cyan pneumatic control lines to actuate on-chip PDMS microvalves.
- **Micro-Thermal Cycler**: Extruded finned aluminum heatsink base + white-alumina/bismuth-telluride **Peltier TEC sandwich** + gleaming bare-copper rapid-ramp reaction block (embedded RTD probe, `95 °C` denaturation to controlled slow ramp cooling) + ribbed heated clamping lid with cam-lock bar.

### Station 3 — Wet Deposition Chamber, Optical QC Scope & Robotic Wafer Shuttle (`src/deposition_loader.py`)
*Maps to Phase 3: Deposition, CNT Alignment, Wire Metallization & Nitrogen Drying (30–45 min).*
- **Wet Deposition & Wire Metallization Flow Cell**: Chemical-resistant PEEK/anodized basin centered at `(22.0, -68.0)` with white ceramic wafer chuck, Viton perimeter O-ring, folded-DNA inlet from the Thermal Cycler, and dedicated **Nitrogen ($N_2$) Dry-Blow Purge Port**.
- **Articulated Flow Cell Seal Hood (`flowcell_lid`)**: Hinged bell housing (`0°–75°`) with top borosilicate observation viewport, overhead $N_2$ air-knife bar, and low-clearance pass-through seal notch for the titanium wafer blade.
- **Robotic Wafer Transfer Shuttle (`wafer_shuttle` / `loader_x`)**: Dual-rod hardened stainless linear guide rail with brass trapezoidal leadscrew and NEMA-14 stepper motor (`160.0 mm` stroke), carrying a cantilevered **Titanium C-Fork End-Effector Blade** and the **50 mm Silicon Wafer** (with SEMI flat and 5 gold-metallized postage-stamp CNT nanocircuit dies).
- **Inline Optical QC Inspection Microscope**: Overhanging C-arm CMOS vision microscope centered at `(88.0, -68.0)` with stepped metallurgical objective lens (`18.4 mm` working distance) and coaxial LED ring light for pre- and post-bake defect screening.

### Station 4 — Benchtop Vacuum Furnace, RF $O_2$ Plasma Chamber & Gas/Vacuum Plant (`src/vacuum_furnace.py`)
*Maps to Phase 4: Sacrificial Baking & Oxygen Plasma Etching (45–60 min).*
- **Double-Wall Stainless Vacuum Furnace**: Mounted on 4 alumina ceramic thermal-break standoffs centered at `(182.0, -68.0)`, featuring 7 radial cooling fins, white alumina thermal liner, tan ceramic wafer hearth (`3.0 mm` below fork datum), bare-copper radiant heater ring, violet-magenta **RF Inductively-Coupled $O_2$ Plasma Electrode Ring**, and a bolted ConFlat-style top flange with quartz viewport.
- **Motorized Vertical Load-Lock Vacuum Gate Valve (`furnace_gate`)**: Stainless gate blade with Viton face seal sliding `0–32 mm` vertically inside a hollow-bonnet guide frame to seal or open the `64 × 20 mm` horizontal wafer transfer portal.
- **Dual Digital Mass Flow Controllers & Benchtop Vacuum Pump**: Red ($O_2$ plasma gas) and blue ($N_2$ dry-blow gas) MFCs with OLED readouts + stainless/PTFE delivery lines, paired with an isolated finned dual-stage vacuum pump connected via a bent stainless KF-25 manifold pipe.

---

## 3. Articulated Kinematics & Motion Sequences (`src/dna_synthesizer.py`)

| Joint Name | Type | Range | Role |
| :--- | :--- | :--- | :--- |
| `canopy_lid` | `RevoluteJoint` | `0° .. 68°` | Lifts 3-sided panoramic glass hood for cartridge/vial servicing |
| `flowcell_lid` | `RevoluteJoint` | `0° .. 75°` | Flips wet deposition & $N_2$ dry-blow hood open inside closed canopy |
| `furnace_gate` | `LinearJoint` | `0 .. 32 mm` | Raises vacuum load-lock gate blade clear of the `64 × 20 mm` slot |
| `loader_x` | `LinearJoint` | `0 .. 160 mm` | Glides 50 mm silicon wafer from Deposition (`X=22`) → QC (`X=88`) → Furnace (`X=182`) |

### Named Mechanism States
- `closed`: All hoods and vacuum gate sealed; wafer at Deposition Stage (Phases 1–3).
- `service`: Panoramic canopy raised `64°` for reagent bottle and TdT cartridge swaps.
- `transfer_ready`: Flow cell lid open `75°`, vacuum gate lifted `32 mm` (canopy remains shut).
- `qc_inspect`: Wafer positioned cleanly under the inline optical QC microscope (`loader_x = 66 mm`).
- `furnace_load`: Robotic shuttle extended `160 mm` centering the wafer on the vacuum furnace hearth.
- `showcase_open`: Canopy open `62°`, internal stages open, wafer mid-transfer at QC inspection.

### Motion Sequences
- `automated_fab_cycle` (`11.5 s`): Closed-hood automated transfer from wet deposition → optical QC scan → vacuum furnace loading → post-bake QC scan → unload.
- `open_canopy_showcase` (`11.5 s`): Full demonstration opening the canopy and cycling all internal actuators.

---

## 4. CAD Project Layout & Verification

```text
dna-synthesizer/
├── DESIGN.md                  # This engineering specification
├── src/
│   ├── specs.py               # Single-source parametric layout & datum constants
│   ├── chassis.py             # Benchtop chassis, optical deck, HMI console, canopy_lid
│   ├── reagent_bay.py         # Station 1: vials, pumps, waste bottle, enzymatic DNA synth
│   ├── microfluidics.py       # Station 2: logic chip stage, pneumatic valves, thermal cycler
│   ├── deposition_loader.py   # Station 3: deposition flow cell, QC scope, wafer shuttle
│   ├── vacuum_furnace.py      # Station 4: vacuum furnace, plasma chamber, gate valve, MFCs, pump
│   └── dna_synthesizer.py     # Root articulated assembly with joints, states, and sequences
└── checks/
    └── verify_synthesizer.py  # Automated envelope, datum contact, alignment & interference checks
```

### Verification Summary (`cad run checks/verify_synthesizer.py`)
- **Envelope**: `580.0 × 430.0 × 274.0 mm` (verified).
- **Deck Contact**: All 13 primary deck modules sit at `0.000 mm` `closest_points` distance to `main_optical_deck`.
- **Concentric Wafer Alignment**:
  - Deposition chuck: wafer `(22.00, -68.00)` vs chuck `(22.00, -68.00)`, fork-to-chuck gap `2.92 mm`.
  - Optical QC lens: wafer `(88.00, -68.00)` vs lens `(88.00, -68.00)`, working distance `18.40 mm`.
  - Vacuum furnace hearth: wafer `(182.00, -68.00)` vs hearth `(182.00, -68.00)`, fork-to-hearth gap `3.00 mm`, portal slot clearance `4.00 mm`, gate blade clearance `45.46 mm`.
- **Exact Solid-Solid Interference**: `0` overlapping pairs across all 306 parts at 9 poses (`as built`, `service`, `transfer_ready`, `qc_inspect`, `furnace_load`, `showcase_open`, and 3 mid-motion waypoints of `automated_fab_cycle`).
