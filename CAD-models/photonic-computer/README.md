# LUMA-8P Desktop Photonic AI Workstation

Complete multi-disciplinary hardware, electronics, optical physics, and 3D mechanical design for the **LUMA-8P** — a compact desktop hybrid silicon-photonics AI accelerator combining an **$8 \times 8$ coherent Clements Mach-Zehnder Interferometer (MZI) SVD tensor core** with **8-channel ITU-T 200 GHz C-band DWDM parallelism** and active **$25.00 \pm 0.01\ ^\circ\text{C}$ Peltier thermal stabilization**.

---

## Key Specifications

| Parameter | Value |
|---|---|
| **Photonic Core** | 220 nm SOI Silicon Photonics PIC (`16 × 16 mm`), 64 MZIs ($V^\dagger$ 28 + $\Sigma$ 8 + $U$ 28), 128 TiN heaters |
| **WDM Grid** | 8 ITU-T 200 GHz C-band channels (`1544.53 nm` – `1555.75 nm`), `+18.0 dBm`/ch CW comb laser |
| **Peak Compute** | **4.096 TOPS** @ `4.0 GHz` (Burst, 6.34-bit ENOB) / **512 GOPS** @ `500 MHz` (Lab Precision, 7.84-bit ENOB) |
| **Optical Latency** | **224.2 ps** across `16 mm` SOI optical path ($n_g = 4.20$) |
| **Optical Link Budget** | `27.35 dB` end-to-end loss (`+18.0 dBm` → `-9.35 dBm`, `98.7 µA` Ge-PD photocurrent) |
| **Control Electronics** | `160 × 110 mm` 2-layer mixed-signal KiCad PCB (`STM32G474`, `DAC80508`, `REF5025`, `OPA4380`, `MCP3204`, `DRV8871`, USB-C, Lid Interlock) |
| **Thermal Control** | `40 × 40 mm` Peltier TEC + OFHC copper pedestal + twin copper heatpipes + 25-fin aluminum heatsink + dual `60 mm` PWM exhaust fans (`48 W` typ / `75 W` peak) |
| **Desktop Chassis** | `240 × 200 × 84 mm` CNC 6061-T6 dark-anodized aluminum (`3.10 kg`) with hinged AR borosilicate glass viewing window, 8× FC/APC + MPO-16 front patch panel, and 2.4" OLED telemetry display |

---

## Repository Structure

```text
photonic-computer/
├── docs/
│   ├── architecture.md          # Complete system architecture, SOI stack-up, link/thermal budgets, Mermaid diagrams
│   └── bom.md                   # Multi-discipline BOM (Photonic, PCBA, Thermal, Mechanical) — Qty 1 & Qty 100
├── sim/
│   ├── pyproject.toml           # Python project metadata (numpy)
│   ├── luma8p/
│   │   ├── physics.py           # 220 nm SOI dispersion, 8-ch WDM grid, optical link budget & noise/ENOB model
│   │   ├── mzi.py               # Physical 2x2 MZI, exact Clements unitary synthesis, 16-bit DAC & thermal crosstalk
│   │   ├── core.py              # Full LUMA-8P 8x8 SVD + 8-lambda WDM photonic tensor core simulator
│   │   ├── benchmarks.py        # Haar unitary, 8-pt Optical DFT, thermal sweep, and 2-layer Optical Neural Network
│   │   └── plots.py             # Publication-grade SVG engineering chart generator
│   ├── run_sim.py               # Main CLI benchmark & chart runner
│   ├── tests/test_photonic_core.py
│   └── output/                  # Generated sim_report.json + 4 SVG engineering plots
├── pcb/
│   ├── luma8p_ctrl.kicad_pro    # KiCad project rules & netclasses (Power_High, Power_Mid, Analog, Default)
│   ├── luma8p_ctrl.kicad_sch    # Complete A3 schematic (0 ERC errors, 0 ERC warnings)
│   ├── luma8p_ctrl.kicad_pcb    # Routed 160x110 mm PCB (0 DRC errors, 78/78 nets, 340/340 pins matched)
│   ├── sym-lib-table / fp-lib-table
│   ├── libs/                    # Self-contained KLC/IPC-7351B symbol (.kicad_sym) & footprint (.pretty) libraries
│   ├── scripts/                 # Reproducible build_libs.py, build_schematic.py, build_board.py, layout_checks.py
│   └── exports/                 # Fabrication outputs: schematic PDF, BOM CSV, Gerbers, Drill, Pos, Outline DXF
└── cad/
    ├── params.py                # Single source of truth for mechanical, optical, thermal & PCB datum dimensions
    ├── chassis.py               # CNC 6061-T6 unibody tub, isolation feet, front FC/APC + OLED & rear I/O hardware
    ├── photonic_core.py         # Coldplate, 40x40 TEC, OFHC copper pedestal, 2.5D interposer, 16x16 PIC + gold MZI mesh, FAU & PM-1550 fibers
    ├── laser_and_thermal.py     # 8-lambda CW Comb Laser module, twin copper heatpipes, finned heatsink, dual 60 mm fans
    ├── control_board.py         # 3D mechanical PCB matched 1:1 to pcb/luma8p_ctrl.kicad_pcb coordinates
    ├── top_lid.py               # Hinged CNC aluminum top bezel + recessed AR borosilicate glass window (1.0 mm air gap)
    ├── workstation.py           # Top-level assembly with RevoluteJoint lid (`closed`/`service_open`) + GLB explode animation
    ├── check_workstation.py     # Automated contact, clearance & datum dimension check script
    └── exports/                 # Exported luma8p_workstation.step & animated luma8p_workstation.glb
```

---

## Quickstart & Verification Commands

### 1. Python Optical Physics & Photonic Core Simulator
```bash
cad run python3 sim/tests/test_photonic_core.py
cad run python3 sim/run_sim.py
```

### 2. KiCad Control Electronics Verification
```bash
cad kicad_sch erc pcb/luma8p_ctrl.kicad_sch
cad kicad_pcb drc pcb/luma8p_ctrl.kicad_pcb
cad run pcb/scripts/layout_checks.py
```

### 3. Parametric 3D CAD Workstation Build & Checks
```bash
cad run cad/workstation.py
cad run cad/check_workstation.py
cad model interference <MODEL_ID> --pose closed --pose service_open
```
