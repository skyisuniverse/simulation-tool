# SYNAPSE-M1 — Edge Digital Event-Driven Neuromorphic Computer

A complete, verified full-stack hardware design of **SYNAPSE-M1**, a compact (`96 × 72 × 26 mm`, `226.9 g`, `< 5 W` passive fanless) edge and robotics neuromorphic computer built around the **NC-1000** 12 nm FinFET many-core spiking ASIC (**128 GALS neurosynaptic cores**, **1.05M CUBA-LIF neurons**, **64–128M synapses**, **3-factor local STDP/R-STDP learning**, **~12 pJ/SynOp**).

## Project Deliverables & Directory Map

| Deliverable | Location | Highlights & Verification |
| --- | --- | --- |
| **1. System & Microarchitecture Spec** | [`docs/SYNAPSE-M1-Architecture-Spec.md`](docs/SYNAPSE-M1-Architecture-Spec.md) | 128-core `NC-1000` die floorplan (45.0 mm²), fixed-point CUBA-LIF & 3-factor STDP equations, 32-bit AER NoC spec, power/thermal budgets, carrier PCB & `SynapseSDK` stack |
| **2. KiCad Schematic & 4-Layer PCB** | [`pcb/synapse_m1.kicad_sch`](pcb/synapse_m1.kicad_sch), [`pcb/synapse_m1.kicad_pcb`](pcb/synapse_m1.kicad_pcb) | Self-contained libraries, 86×62 mm 4-layer FR-4 (`In1.Cu` unbroken GND plane, `In2.Cu` `+0V85` core island), **KiCad ERC: 0 err / 0 warn**, **KiCad DRC: 0 err / 0 warn**, **257/257 pin parity**, USB 2.0 skew **0.17 mm**, full Gerbers/Drill/BOM/Pos/STEP in `pcb/exports/` |
| **3. Parametric 3D CAD Assembly** | [`cad/synapse_m1_assembly.py`](cad/synapse_m1_assembly.py) | 5 modular `build123d` sub-assemblies (`bottom_shell`, `pcb_assembly`, `thermal_stack`, `io_bezels`, `top_heatsink`), **0 overlapping pairs** across 66 parts, **0.0000 mm** seating across all 7 mechanical/thermal interfaces, exported STEP & 6s exploded GLB in `cad/exports/` |
| **4. Cycle-Accurate Simulator & RTL** | [`simulator/`](simulator/), [`simulator/rtl/neuro_core_lif.sv`](simulator/rtl/neuro_core_lif.sv) | Bit-accurate Q8.8 CUBA-LIF core, 32-bit XY DOR AER NoC, 3-factor STDP/R-STDP with 12-bit LFSR stochastic rounding, synthesizable SystemVerilog core RTL, **8/8 tests passing** |
| **5. Interactive Explorer** | `synapse_m1_explorer.html` (Standalone Artifact) | Live 16×8 AER mesh simulator + flit decoder, interactive CUBA-LIF/STDP oscilloscope lab, live DVFS/thermal operating-point modeler, and Z-stack inspector |

## Quick Verification Commands

```bash
# 1. Run simulator unit & integration tests + neuromorphic benchmarks
python3 -m unittest discover -s simulator/tests -v
python3 -m simulator.benchmark

# 2. Verify KiCad schematic ERC, 4-layer PCB DRC, and electrical property parity
cad kicad_sch erc pcb/synapse_m1.kicad_sch
cad kicad_pcb drc pcb/synapse_m1.kicad_pcb
cad run pcb/scripts/verify_board.py

# 3. Rebuild 3D CAD assembly, run exact B-rep interference & thermal seating checks
cad run cad/synapse_m1_assembly.py
cad run cad/verify_cad.py
```
