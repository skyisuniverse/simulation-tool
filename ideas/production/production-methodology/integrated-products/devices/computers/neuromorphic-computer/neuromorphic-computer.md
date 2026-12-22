# Neuromorphic Computer

[Neuromorphic Computer - CAD Model](../../../../../../../CAD-models/neuromorphic-computer) (generated with [text-to-cad](ideas/techstack/text-to-cad/text-to-cad.md))

[README.md: SYNAPSE-M1 — Edge Digital Event-Driven Neuromorphic Computer](../../../../../../../CAD-models/neuromorphic-computer/README.md)

## 1. System & Microarchitecture Specification

- [SYNAPSE-M1-Architecture-Spec.md](../../../../../../../CAD-models/neuromorphic-computer/docs/SYNAPSE-M1-Architecture-Spec.md) & [README.md](../../../../../../../CAD-models/neuromorphic-computer/README.md)
- **NC-1000 ASIC (12 nm FinFET, ~45.0 mm² die, QFN-64-1EP)**: 128 GALS neurosynaptic cores in a `16 × 8` 2D mesh (`8,192` Q8.8 CUBA-LIF/adaptive compartments & `512 KB` synaptic SRAM per core = `1,048,576` neurons, `76.5 MB` total on-chip SRAM), `2× RV32IMC` management cores, 32-bit XY Dimension-Order Routing AER NoC with 4 virtual channels, microcoded 3-factor local STDP/R-STDP/e-prop plasticity with 12-bit LFSR stochastic rounding, ~`12 pJ/SynOp`.
- Power & Thermal: `1.25 W` typical (`5%` mean firing rate), `4.20 W` peak burst (`< 5.0 W` ceiling), `45 mW` sleep; passive conduction cooling (𝑅𝜃𝐽𝐴≈7.8∘C/WRθJA​≈7.8∘C/W, 𝑇𝑗≈72.8∘CTj​≈72.8∘Cat 40∘C40∘C ambient).

## 2. KiCad Schematic & 4-Layer Carrier PCB (`86 × 62 mm`)

- **Native KiCad Files**: 
  - [synapse_m1.kicad_sch](../../../../../../../CAD-models/neuromorphic-computer/pcb/synapse_m1.kicad_sch), 
  - [synapse_m1.kicad_pcb](../../../../../../../CAD-models/neuromorphic-computer/pcb/synapse_m1.kicad_pcb), 
  - [synapse_m1.kicad_pro](../../../../../../../CAD-models/neuromorphic-computer/pcb/synapse_m1.kicad_pro), 
  - self-contained project libraries 
    - ([synapse_m1.kicad_sym](../../../../../../../CAD-models/neuromorphic-computer/pcb/synapse_m1.kicad_sym) & [pcb/synapse_m1.pretty/](../../../../../../../CAD-models/neuromorphic-computer/pcb/synapse_m1.pretty)), 
    - and reproducible build/verification scripts in [pcb/scripts](../../../../../../../CAD-models/neuromorphic-computer/pcb/scripts).
- **CAD Viewer**
  - Schematic:
    ![](../../../../../../../CAD-models/neuromorphic-computer/pcb/synapse_m1.svg)
  
  - 4-Layer PCB:
    ![](../../../../../../../CAD-models/neuromorphic-computer/pcb/synapse_m1.kicad_pcb.png)

- **Circuit & Stackup**: USB-C 5V/3A + 5V robotics auxiliary Schottky OR-ing, INA226 I²C power telemetry, dual TPS62827 synchronous bucks (`+3V3`, `+0V85 VDD_CORE`), TLV75718P `+1V8` LDO, 50 MHz 1.8 V MEMS oscillator, 16 MB 1.8 V QSPI Flash (`W25Q128JW`), CP2102N USB-UART bridge, dual AER mesh expansion ports (`J5/J6`), DVS event camera header (`J3`), robotics PWM/GPIO header (`J4`), JTAG (`J7`), and MOSFET-buffered PWR/SPK/LRN status LEDs. 4-layer stackup: `F.Cu` (signals/components), `In1.Cu` (unbroken solid `GND` reference plane), `In2.Cu` (`+0V85` core power island + power routing), `B.Cu` (secondary signals + solid `GND` pour).

- **Hand-Routed vs. Directed Routing**: USB 2.0 differential pair (`/USB_D+`/`/USB_D-`), 50 MHz clock (`/CLK_50M_RAW`, `/CLK_IN`), buck switching loops (`/SW_3V3`, `/SW_0V85`), `U1` 3×3 EPAD thermal via array + inward GND ties, and `U1 +0V85`/`+1V8` radial escapes were placed by hand; remaining power trunks and digital buses (`AER`, `DVS`, `PWM`, `QSPI`, `JTAG`, `I2C`, `UART`, `LED`s) were placed via `cad.kicad.route`.

- **Verification & Exports**:
  - **KiCad ERC**: `0 errors, 0 warnings` across 371 placed pins.
  - **KiCad DRC**: `0 errors, 0 warnings` (100% routed: 53/53 power + 58/58 signal connections, 0 `net_changes`).
  - **Property Audit** ([verify_board.py](../../../../../../../CAD-models/neuromorphic-computer/pcb/scripts/verify_board.py)): `257/257` schematic-to-board pin parity, 0 off-45° track segments, `0` foreign tracks on `In1.Cu`, USB 2.0 differential skew `0.17 mm` (limit `1.27 mm`), all power rail widths pass IPC-2221 (`10 °C` rise).
  - **Fabrication Deliverables**: Gerbers, Excellon drill, BOM CSV, pick-and-place CSV, netlist, and bare-board STEP exported in [pcb/exports](../../../../../../../CAD-models/neuromorphic-computer/pcb/exports).

## 3. Parametric 3D CAD Enclosure & Assembly

- **Model Scripts**: [synapse_m1_assembly.py](../../../../../../../CAD-models/neuromorphic-computer/cad/synapse_m1_assembly.py) composing [bottom_shell.py](../../../../../../../CAD-models/neuromorphic-computer/cad/bottom_shell.py), [pcb_assembly.py](../../../../../../../CAD-models/neuromorphic-computer/cad/pcb_assembly.py), [thermal_stack.py](../../../../../../../CAD-models/neuromorphic-computer/cad/thermal_stack.py), [io_bezels.py](../../../../../../../CAD-models/neuromorphic-computer/cad/io_bezels.py), and [top_heatsink.py](../../../../../../../CAD-models/neuromorphic-computer/cad/top_heatsink.py) from shared coordinates in [spec.py](../../../../../../../CAD-models/neuromorphic-computer/cad/spec.py).
- **CAD Viewer**:
  - **Full 3D Assembly** (`synapse_m1`):
    - ![](../../../../../../../CAD-models/neuromorphic-computer/img/synapse_m1.png)
    - ![](../../../../../../../CAD-models/neuromorphic-computer/img/synapse_m1-2.png)
  - **Exploded Showcase Animation** (`.glb`, 6 s cycle):
    - ![](../../../../../../../CAD-models/neuromorphic-computer/img/synapse_m1-exploded.png)
    - ![](../../../../../../../CAD-models/neuromorphic-computer/img/synapse_m1-exploded-iso.png)
- **Exported CAD Files**: [synapse_m1.step](../../../../../../../CAD-models/neuromorphic-computer/pcb/exports/step/synapse_m1.step) (`1.5 MB`) and [synapse_m1_showcase.glb](../../../../../../../CAD-models/neuromorphic-computer/cad/exports/synapse_m1_showcase.glb) (`238.1 KB`).
- **Verification** ([verify_cad.py](../../../../../../../CAD-models/neuromorphic-computer/cad/verify_cad.py) & Exact Interference):
  - **Exact B-rep Interference**: `0` overlapping pairs across all `66` parts (`118` bounding-box pairs tested).
  - **Dimensions & Mass**: `96.00 × 72.50 × 26.00 mm` (includes `0.5 mm` proud front copper trim), estimated total mass `226.9 g` (`0.227 kg`).
  - **Seating & Thermal Conduction Chain**: All 7 vertical interfaces (`rubber feet → bottom tray → PCB → NC-1000 IHS → TIM1 → C110 copper spreader → TIM2 → 15-fin aluminum heatsink lid` and `tray ↔ lid`) verified at `0.0000 mm` contact distance.

## 4. Bit-Accurate Functional Simulator, SystemVerilog RTL & Tests

- **Files**: [core.py](../../../../../../../CAD-models/neuromorphic-computer/simulator/core.py), [noc.py](../../../../../../../CAD-models/neuromorphic-computer/simulator/noc.py), [chip.py](../../../../../../../CAD-models/neuromorphic-computer/simulator/chip.py), [benchmark.py](../../../../../../../CAD-models/neuromorphic-computer/simulator/benchmark.py), [test_synapse_m1.py](../../../../../../../CAD-models/neuromorphic-computer/simulator/tests/test_synapse_m1.py), and synthesizable SystemVerilog core RTL [neuro_core_lif.sv](../../../../../../../CAD-models/neuromorphic-computer/simulator/rtl/neuro_core_lif.sv).
- **Verified Test & Benchmark Results**:
  - **Unit & Integration Suite**: `8/8` tests passing (`0.289 s`).
  - **Unsupervised STDP Pattern Selectivity**: Pattern weights converged to `117.38` vs. noise `67.12` (`+50.25` separation, `23.985 nJ`).
  - **3-Factor R-STDP Closed-Loop Robotics Reflex**: Correct reflex synapses converged to `127` vs. wrong `55`, reaching `100.0%` final-20-trial accuracy (`13.136 nJ`).
  - **16-Core 2D AER Mesh DVS Pipeline** (`1,024` neurons, `200 ms`): `277,170` SynOps, `46,195` 32-bit AER packets, `1.17` avg XY hops, `17.02 pJ/SynOp` total system dynamic energy.

## 5. Interactive Architecture Explorer

- Open the standalone interactive explorer artifact: [synapse_m1_explorer.html](../../../../../../../CAD-models/neuromorphic-computer/synapse_m1_explorer.html)
- Includes a clickable live `16 × 8` AER mesh packet simulator with a 32-bit flit decoder, an interactive Q8.8 CUBA-LIF & 3-factor R-STDP oscilloscope lab, a live DVFS/activity/ambient thermal operating-point modeler, and a Z-stack hardware inspector.

## Assumptions & Unchecked Scope

- **KiCad Format & 3D Models**: [synapse_m1.kicad_pcb](../../../../../../../CAD-models/neuromorphic-computer/pcb/synapse_m1.kicad_pcb) is saved in KiCad nightly format (`20261031`, compatible with the CAD Viewer and KiCad 10.99; not older stable KiCad apps), and its custom footprints do not link external STEP part bodies ([pcb/exports/step/synapse_m1.step](../../../../../../../CAD-models/neuromorphic-computer/pcb/exports/step/synapse_m1.step) holds the bare board, while [synapse_m1.step](../../../../../../../CAD-models/neuromorphic-computer/synapse_m1.step) holds the full 66-part mechanical/PCBA assembly). Rules target JLCPCB standard 4-layer 1.6 mm capabilities (`0.15 mm` min trace/clearance).
- **RTL Synthesis / Simulation**: [neuro_core_lif.sv](../../../../../../../CAD-models/neuromorphic-computer/simulator/rtl/neuro_core_lif.sv) was verified by manual alignment against the tested Python bit-accurate model; neither `iverilog` nor `verilator` is installed in this environment, so RTL lint/simulation was not executed.
- **Mechanical DFM / FEA**: CNC machining DFM (`cad model dfm`) and structural/thermal FEA were not run since no specific shop or structural load case was requested.
