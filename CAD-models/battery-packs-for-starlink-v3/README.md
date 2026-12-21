# Starlink V3 Orbital Satellite EPS Battery Pack (`SLV3-BAT-100V-3K6`)

Complete electromechanical, PCB, structural FEA, manufacturing drawing, and photoreal render engineering package for a **100.8 V nominal / 3.63 kWh (BOL)** modular lithium-ion battery pack designed for the **SpaceX Starlink V3** Starship-launched VLEO spacecraft (4× modules in parallel = **14.52 kWh BOL** with N-1 single-module fault tolerance).

## Key Specifications

- **Topology:** 28S8P (224 × Molicel INR21700-P45B cells in dual 14S8P U-turn bays for magnetic dipole cancellation)
- **Bus Voltage:** 100.8 V nominal (92.4–114.8 V 5-year VLEO cycle-life operating window; 84.0–117.6 V hard safety limits)
- **Energy & Cycle Life:** 3,629 Wh BOL per module; 28.4% EOL DoD across ~28,725 VLEO orbits (350 km altitude, 36.3 min worst-case eclipse)
- **Envelope & Mass:** 480 × 416 × 95 mm chassis (523 × 460 × 95 mm over lugs/connectors); **29.47 kg** verified CAD B-rep mass
- **Safety (NASA JSC 20793):** 24.0 mm PPR cell pitch in two-plane Al 6061-T6 carriers, top-side wire-bond fusing, 6.2 mm vent plenum + calibrated stainless rupture-disc flame-arrestor vent valve, 100 A main fuse, Kilovac HV latching contactor, red Safe-and-Arm MSD interlock plug

## Deliverables

| Deliverable | Location | Verification |
| :--- | :--- | :--- |
| **Engineering Design Spec** | `docs/design_specification.md` | Full orbital, electrical, thermal, PPR, structural & BOM budgets |
| **Parametric 3D CAD (375 parts)** | `src/battery_pack_assembly.py` (`STEP/`, `GLB/`) | **0 interferences**; exact `0.0000 mm` mating contacts & `0.2000 mm` cell clearance |
| **KiCad BMS Schematic & PCB** | `pcb/slv3_bms.kicad_sch`, `pcb/slv3_bms.kicad_pcb`, `pcb/fab/` | **0 ERC / 0 DRC errors & warnings**; 100% routed (133/133); 206/206 pin match; 10 mm HV/LV isolation moat |
| **Starship Launch FEA** | `fea/launch_loads_study.json`, `fea/results/` | CalculiX C3D10 (106k tets): **42.95 MPa peak** (`SF = 11.71` vs Al 7075-T651), **0.132 mm max deflection** at 16.4 g triaxial load |
| **ISO A2 Engineering Drawing** | `drawings/slv3_chassis_drawing.pdf` | 3rd-angle orthographic + ISO, **0 annotation overlaps**, tolerances & hole callouts |
| **Photoreal Studio Renders** | `renders/hero_cycles.png`, `renders/exploded_cycles.png` | Blender 5.2 Cycles studio hero & exploded internal showcase |

## Reproducing Checks

```bash
cad run src/battery_pack_assembly.py       # Build 3D CAD assembly + open-lid view
cad run src/checks/verify_pack.py          # Verify zero interference, clearances & mass
cad kicad_sch erc pcb/slv3_bms.kicad_sch   # Verify KiCad schematic ERC
cad kicad_pcb drc pcb/slv3_bms.kicad_pcb   # Verify KiCad PCB DRC
cad run pcb/scripts/verify_pcb.py          # Verify pin match, 45° routing, HV barrier & CAD sync
cad step solve STEP/slv3_chassis_housing.step --study fea/launch_loads_study.json --out fea/results --json
cad run src/drawings/chassis_drawing.py    # Rebuild ISO A2 engineering drawing PDF
```
