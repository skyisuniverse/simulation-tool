# LUMA-8P Desktop Photonic AI Workstation — System Architecture & Engineering Specification

**Document ID:** `LUMA8P-ARCH-001`  
**Revision:** `1.0`  
**Target Platform:** Hybrid Silicon Photonics AI Accelerator (Coherent $8 \times 8$ Clements MZI Mesh + 8-Channel C-Band DWDM Tensor Core + CMOS Electro-Optic Control)  
**Form Factor:** Compact Desktop Photonic Workstation & Developer Kit (`240 × 200 × 84 mm` chassis; `3.10 kg`)

---

## 1. Executive Summary

The **LUMA-8P** is a desktop hybrid electronic-photonic computer engineered to execute dense linear algebra and deep neural network matrix-vector multiplications ($y = W x$) directly in coherent light at 1550 nm C-band wavelengths. By combining **spatial parallelism** (an $8 \times 8$ universal Mach-Zehnder Interferometer mesh implementing exact Singular Value Decomposition $W = U \Sigma V^\dagger$) with **wavelength-division multiplexing** (8 ITU-T 200 GHz C-band optical carriers operating concurrently through the same silicon photonic waveguide fabric), LUMA-8P achieves picosecond optical compute latency alongside deterministic electronic configurability and laboratory observability.

| Parameter | Specification | Notes / Basis |
|---|---|---|
| **Photonic Core Architecture** | $8 \times 8$ Coherent SVD MZI Mesh ($U \Sigma V^\dagger$) + $8\lambda$ WDM | 64 MZI cells (28 $V^\dagger$, 8 $\Sigma$, 28 $U$), 128 TiN heaters |
| **Foundry Process** | 220 nm SOI Silicon Photonics (C-band, 1550 nm) | $450 \times 220\text{ nm}$ Si strip waveguides, $2\ \mu\text{m}$ BOX, Ge-on-Si PDs |
| **WDM Wavelength Grid** | 8 channels, $1544.53\text{ nm}$ to $1555.75\text{ nm}$ ($\Delta f = 200\text{ GHz}$) | $\Delta\lambda \approx 1.60\text{ nm}$, ITU-T C-band comb source |
| **Peak Compute (Burst Mode)** | **4.096 TOPS** (INT8-equiv optical MACs) @ $4.0\text{ GHz}$ symbol rate | $8\lambda \times (2 \times 8 \times 8\text{ OPS}) \times 4.0\text{ GHz}$; 6.34-bit ENOB (42.9 dB SNR) |
| **High-Precision Lab Mode** | **512 GOPS** @ $500\text{ MHz}$ symbol rate | 7.84-bit ENOB (52.0 dB SNR; scientific linear algebra & unitary calibration) |
| **Optical Propagation Latency** | **~224 ps** (die input coupler to Ge-PD output) | ~16 mm total optical path, group index $n_g \approx 4.2$ |
| **PIC Die & Package** | `16.0 × 16.0 mm` SOI Die on `36.0 × 36.0 mm` 2.5D Interposer | 16-ch quartz V-groove FAU edge-coupled on West die edge |
| **Thermal Stabilization** | $25.00 \pm 0.01\ ^\circ\text{C}$ closed-loop PID Peltier TEC | Compensates Si thermo-optic drift ($dn/dT = 1.86 \times 10^{-4}\text{ K}^{-1}$) |
| **Control Electronics** | `160.0 × 110.0 mm` Mixed-Signal Control PCB (`luma8p_ctrl`) | STM32G474 MCU, 16-bit DAC, Quad TIA + SPI ADC, TEC H-Bridge, USB-C |
| **Power Consumption** | **~48 W typical** / **~72 W peak** (24 V DC / 150 W external PSU) | Includes 8-λ laser module, TEC, drivers, MCU, and dual 60 mm fans |
| **Enclosure Dimensions** | **240.0 × 200.0 × 84.0 mm** chassis (`240.0 × 217.6 × 84.5 mm` over I/O), **3.10 kg** | CNC 6061-T6 Al tub (`68 mm`) + hinged AR glass lid (`10 mm`) + isolation feet (`6 mm`) |

---

## 2. System-Level Architecture

The workstation cleanly separates **optical signal processing**, **precision mixed-signal control**, and **active thermal stabilization** into three tightly coupled domains:

```mermaid
flowchart LR
    subgraph OPT ["Optical Domain (1550 nm C-Band)"]
        LASER["8-λ CW Comb Laser\n+18 dBm/ch, PM-1550"]
        FAU["16-ch Quartz FAU\nEdge Coupler"]
        SPLIT["1×8 MMI Tree +\n8×8 MRM Input Bank"]
        MESH["Clements MZI Core\nV† (28) → Σ (8) → U (28)"]
        AWG["Output 1×8 AWG\nWDM Demux"]
        PD["Balanced Ge-on-Si\nPhotodiode Array"]
        PATCH["Front Optical Patch\n8× FC/APC + MPO-16"]

        LASER -->|"PM-1550 Fiber"| FAU
        PATCH <-->|"External / Loopback"| FAU
        FAU --> SPLIT
        SPLIT --> MESH
        MESH --> AWG
        AWG --> PD
    end

    subgraph ELEC ["Electronic Control Domain (luma8p_ctrl PCB)"]
        HOST["Host Workstation\nUSB-C (12 Mbps)"]
        MCU["U5: STM32G474\n170 MHz Cortex-M4F"]
        DAC["U6: 8-ch 16-bit DAC\n+ U7 2.5V Ref + SPI Exp"]
        TIA["U8: Quad Low-Noise TIA\n+ U9: SPI ADC"]
        LDRV["Laser Interlock &\nCurrent Enable (J8/J9)"]
        OLED["Front 2.4 in OLED\nTelemetry (I2C, J4)"]

        HOST <-->|"USB-C (J2)"| MCU
        MCU -->|"SPI1"| DAC
        DAC -->|"MZI_CH0..7 + SPI_EXP (J5)"| MESH
        PD -->|"PD_IN0..3 (J5)"| TIA
        TIA -->|"SPI2"| MCU
        MCU -->|"I2C1"| OLED
        MCU -->|"Interlock Gate"| LDRV
        LDRV -->|"Enable + 12V"| LASER
    end

    subgraph THERM ["Active Thermal Loop (25.00 ± 0.01 °C)"]
        PED["OFHC Copper Pedestal\n+ 10k NTC (J7)"]
        TEC["40×40 mm Peltier TEC\n(J6)"]
        HBRIDGE["U10: H-Bridge TEC\nPID Driver (20 kHz PWM)"]
        HS["Heatpipe Finned Heatsink\n+ Dual 60 mm Exhaust Fans"]

        MESH -.->|"Heat Load (~14 W)"| PED
        PED -->|"NTC_ADC"| MCU
        MCU -->|"TEC_PWM_A/B"| HBRIDGE
        HBRIDGE -->|"±12V Bi-Dir"| TEC
        PED --- TEC
        TEC --- HS
    end
```

### 2.1 Operating Principles: Coherent SVD Matrix-Vector Multiplication

Any real or complex $N \times N$ weight matrix $W \in \mathbb{C}^{8 \times 8}$ is factored offline on the host via Singular Value Decomposition:

$$W = U \Sigma V^\dagger$$

where $U, V^\dagger \in U(8)$ are $8 \times 8$ unitary matrices and $\Sigma = \text{diag}(\sigma_1, \dots, \sigma_8)$ contains non-negative singular values scaled by the hardware normalization factor $\sigma_{\max}$ so that $0 \le \tilde{\sigma}_i = \sigma_i / \sigma_{\max} \le 1$.

1. **Unitary Realization (Clements Mesh)**: By Clements et al. (*Optica* 2016), any $N \times N$ unitary matrix decomposes into $N(N-1)/2 = 28$ cascaded $2 \times 2$ Mach-Zehnder Interferometers arranged in a rectangular mesh of optical depth $N = 8$, plus a single output column of $N = 8$ phase trimmers. Compared to the triangular Reck mesh (depth $2N-3 = 13$), the rectangular Clements topology reduces maximum optical depth by 38% and ensures **balanced path loss** across every input-to-output optical path, drastically suppressing path-dependent insertion-loss distortion.
2. **MZI Transfer Matrix**: Each programmable $2 \times 2$ MZI consists of two 50:50 directional couplers (or $2 \times 2$ MMI splitters), an internal thermo-optic phase shifter $\theta \in [0, \pi]$, and an external phase shifter $\phi \in [0, 2\pi)$:
   $$T_{\text{MZI}}(\theta, \phi) = e^{i\theta/2} \begin{pmatrix} e^{i\phi}\sin(\theta/2) & \cos(\theta/2) \\ e^{i\phi}\cos(\theta/2) & -\sin(\theta/2) \end{pmatrix}$$
   *(Equivalently, using standard $T(\theta, \phi) = \begin{pmatrix} e^{i\phi}\cos\theta & -\sin\theta \\ e^{i\phi}\sin\theta & \cos\theta \end{pmatrix}$ in the Clements Givens-rotation convention used in `sim/luma8p/mzi.py`.)*
3. **Diagonal Singular Value Layer ($\Sigma$)**: Each spatial lane passes through a single MZI acting as a programmable Variable Optical Attenuator (VOA) implementing amplitude transmission $\tilde{\sigma}_i = \cos(\theta_{\Sigma, i}/2)$ with zero added phase error.
4. **WDM Parallel Batching**: Because broadband 50:50 MMIs and thermally tuned Si waveguides maintain stable splitting across the 11.2 nm C-band span ($\lambda_0 \dots \lambda_7$, after chromatic dispersion calibration), **8 independent input vectors** $x^{(0)}, \dots, x^{(7)} \in \mathbb{R}^8$ encoded onto wavelengths $\lambda_0, \dots, \lambda_7$ propagate simultaneously through the same programmed matrix $W$ without inter-channel interference, multiplying throughput by $8\times$.

---

## 3. Silicon Photonics PIC Die & 2.5D Package

### 3.1 SOI Wafer Stack-Up (220 nm Foundry Process)

| Layer | Material | Thickness | Optical / Electrical Role |
|---|---|---|---|
| **Passivation / Top Cladding** | $\text{SiO}_2$ (PECVD) | $2.2\ \mu\text{m}$ | Upper optical cladding & environmental seal |
| **Metal 2 (Routing & Bond Pads)** | AlCu / ENIG Pad Finish | $2.0\ \mu\text{m}$ | Low-resistance ground return & flip-chip C4 bumps |
| **Metal 1 (Heater Bus)** | AlCu | $0.7\ \mu\text{m}$ | Heater feed distribution to MZI array |
| **Thermo-Optic Heater Layer** | TiN (Titanium Nitride) | $120\text{ nm}$ | $R_h \approx 270\ \Omega$, $P_\pi \approx 18\text{ mW}$ (with undercut trenches) |
| **Photodetector Epitaxy** | Ge-on-Si PIN | $500\text{ nm}$ | High-speed C-band waveguide PD ($R = 0.85\text{ A/W}$, $I_d < 50\text{ nA}$) |
| **Active Silicon Device Layer** | Single-crystal Si ($n = 3.476$ @ 1550 nm) | $220\text{ nm}$ | $450\text{ nm}$ strip waveguides ($n_{\text{eff}} = 2.38$, $n_g = 4.20$), MRM PN junctions |
| **Buried Oxide (BOX)** | Thermal $\text{SiO}_2$ ($n = 1.444$) | $2.0\ \mu\text{m}$ | Optical substrate isolation & thermal barrier |
| **Handle Wafer** | High-resistivity Si | $725\ \mu\text{m}$ | Mechanical carrier & heat conduction to copper pedestal |

### 3.2 PIC Floorplan (`16.0 mm × 16.0 mm`)

```
     ◄──────────────────────── 16.0 mm (X) ────────────────────────►
   ▲ ┌─────────────────────────────────────────────────────────────┐
   │ │ [Perimeter Wirebond / C4 Bump Pad Ring — 160 I/O + GND]     │
   │ │  ┌────────┐   ┌──────────┐  ┌─────────┐  ┌──────────┐  ┌──┐ │
   │ │  │16-ch   │   │ 1×8 MMI  │  │ V† Mesh │  │ Σ VOA    │  │  │ │
16 │ │══│Quartz  │══►│ Tree +   │═►│ 28 MZIs │═►│ 8 MZIs   │═►│  │ │
mm │ │  │FAU Edge│   │ 8×8 MRM  │  │(8 deep) │  │+ Tap PDs │  │U │ │
(Y)│ │══│Couplers│   │ Input    │  └─────────┘  └──────────┘  │  │ │
   │ │  │(West)  │   │ Mod Bank │                             │  │ │
   │ │  └────────┘   └──────────┘   ┌──────────┐  ┌────────┐  │  │ │
   │ │                              │ 8× 1×8   │◄═│ U Mesh │◄─┘  │ │
   │ │ [On-Interposer 128-ch DAC    │ AWG WDM  │  │28 MZIs │     │ │
   │ │  Shift-Mux & TIA Chiplets]   │ Demux +  │  │(8 deep)│     │ │
   │ │                              │ 64 Ge-PD │  └────────┘     │ │
   ▼ └──────────────────────────────┴──────────┴─────────────────┴─┘
```

- **Optical I/O (West Edge)**: 16-channel polarization-maintaining (PM-1550) quartz V-groove Fiber Array Unit (`127 µm` fiber pitch) epoxy-bonded to inverted-taper spot-size converters:
  - Channels `0–7`: 8-wavelength CW comb laser feeds (or external optical vector injection from front FC/APC panel).
  - Channels `8–11`: Alignment loopback waveguides (2 U-turn calibration loops for active FAU alignment and coupling-loss telemetry).
  - Channels `12–15`: Direct optical monitor tap outputs routed to the front MPO-16 diagnostic port.
- **2.5D Interposer (`36.0 mm × 36.0 mm × 1.2 mm`)**: Matte-black organic/glass-core high-density substrate carrying the PIC die, perimeter ceramic bypass capacitors, and local 128-channel DAC driver/TIA interface routing down to the 20-pin precision mezzanine (`J5`) on the main control PCB.

---

## 4. Optical Link Budget & Noise Analysis (1550 nm C-Band)

All values below are verified numerically in `sim/luma8p/physics.py` and `sim/run_sim.py`.

### 4.1 Per-Wavelength Optical Loss Waterfall

| Stage | Physical Mechanism / Spec | Insertion Loss (dB) | Cumulative Power (dBm) |
|---|---|---:|---:|
| **CW Comb Laser Launch** | 8-λ DFB + SOA-boosted PM-1550 output ($63.1\text{ mW}$/ch) | — | **+18.00 dBm** |
| **External Patch & FAU Connector** | PM-1550 FC/APC + splice + FAU fiber loss | 1.00 dB | +17.00 dBm |
| **Spot-Size Edge Coupler** | SiN/Si inverted taper, index-matched epoxy | 1.80 dB | +15.20 dBm |
| **1×8 MMI Optical Distribution** | Ideal $10\log_{10}(8) = 9.03\text{ dB}$ + $0.57\text{ dB}$ excess | 9.60 dB | +5.60 dBm |
| **Input MRM Modulator Bank** | Insertion loss (1.2 dB) + quadrature modulation bias (3.0 dB) | 4.20 dB | +1.40 dBm |
| **On-Chip Strip Waveguides** | $2.5\text{ cm}$ total routing @ $1.2\text{ dB/cm}$ | 3.00 dB | -1.60 dBm |
| **$V^\dagger$ Clements Mesh** | 8 MZI stages @ $0.25\text{ dB/MZI}$ | 2.00 dB | -3.60 dBm |
| **$\Sigma$ Diagonal VOA Stage** | 1 MZI stage ($0.25\text{ dB}$) + dynamic scaling margin ($1.00\text{ dB}$) | 1.25 dB | -4.85 dBm |
| **$U$ Clements Mesh** | 8 MZI stages @ $0.25\text{ dB/MZI}$ | 2.00 dB | -6.85 dBm |
| **Output AWG WDM Demux** | 1×8 C-band Arrayed Waveguide Grating | 2.50 dB | **-9.35 dBm** |
| **Total Path Loss** | **End-to-end laser to Ge-PD** | **27.35 dB** | **$116.1\ \mu\text{W}$ avg/PD** |

### 4.2 Photodetection Noise, SNR, and Effective Precision (ENOB)

At the balanced Ge-on-Si photodiode ($R = 0.85\text{ A/W}$, dark current $I_d = 50\text{ nA}$), the nominal full-scale single-channel photocurrent is $I_{\text{sig}} = R \cdot P_{\text{rx}} = 98.7\ \mu\text{A}$ (with balanced coherent detection providing differential swing $\pm I_{\text{sig}}$ and common-mode RIN rejection of ~20 dB):

$$\sigma_{\text{total}}^2 = \underbrace{2 q (I_{\text{sig}} + I_d) B}_{\text{Shot noise}} + \underbrace{i_{\text{TIA}}^2 B}_{\text{TIA thermal noise}} + \underbrace{\text{RIN}_{\text{eff}} \cdot I_{\text{sig}}^2 B}_{\text{Residual laser RIN}} + \sigma_{\text{ADC}}^2$$

where $i_{\text{TIA}} = 12\text{ pA}/\sqrt{\text{Hz}}$, $\text{RIN}_{\text{raw}} = -145\text{ dBc/Hz}$ (effectively $-165\text{ dBc/Hz}$ after balanced common-mode rejection), and $B = 0.7 \cdot f_{\text{clk}}$ is the receiver noise bandwidth:

| Operating Mode | Symbol Rate $f_{\text{clk}}$ | Noise BW $B$ | RMS Noise $\sigma_{\text{total}}$ | Peak SNR | Effective Bits (ENOB) | Peak Throughput |
|---|---:|---:|---:|---:|---:|---:|
| **High-Throughput Burst** | $4.0\text{ GHz}$ | $2.80\text{ GHz}$ | $0.70\ \mu\text{A}$ | **42.9 dB** | **6.34 bits** | **4.096 TOPS** |
| **Balanced Standard** | $2.0\text{ GHz}$ | $1.40\text{ GHz}$ | $0.50\ \mu\text{A}$ | **45.9 dB** | **6.84 bits** | **2.048 TOPS** |
| **High-Precision Lab** | $500\text{ MHz}$ | $350\text{ MHz}$ | $0.25\ \mu\text{A}$ | **52.0 dB** | **7.84 bits** | **512 GOPS** |

---

## 5. Electronic Control & Mixed-Signal PCB Architecture (`pcb/luma8p_ctrl`)

The main electro-optic control board (`160.0 × 110.0 mm`, 2-layer 1.6 mm FR-4, 1 oz Cu, ENIG finish, matte-black soldermask) mounts cleanly on 4× M3 CNC chassis standoffs (`H1`–`H4` at `(8, 8)`, `(152, 8)`, `(8, 102)`, `(152, 102)` mm in PCB coordinates).

### 5.1 Functional Subsystems & Reference Designators

| Block | Primary ICs & Connectors | Technical Function |
|---|---|---|
| **Power Input & Protection** | `J1` (24V DC In), `F1` (5A fuse), `D1` (SMBJ28A TVS) | Reverse/surge-protected 24 V DC entry (rear panel aligned) |
| **Power Distribution Tree** | `U1` (TPS54560B 24V→12V), `U2` (TPS563201 12V→5V), `U3` (LD1117/ADM7150 5V→3.3V_DIG), `U4` (ADM7150 5V→3.3V_ANA) | Clean separation between noisy switching power (`+12V_SYS`, `+5V_ANA`), digital logic (`+3V3_DIG`), and ultra-low-noise analog (`+3V3_ANA`) |
| **Supervisory MCU & Host I/O** | `U5` (STM32G474CBT6 LQFP-48), `Y1` (16 MHz XTAL), `J2` (USB-C), `J3` (SWD/UART), `J4` (I2C OLED) | 170 MHz Cortex-M4F running real-time TEC PID (1 kHz), DAC calibration matrix updates, ADC telemetry, USB-C command protocol, and front OLED display |
| **MZI Phase-Shifter DAC Stage** | `U6` (DAC80508 8-ch 16-bit SPI DAC), `U7` (REF5025 2.500 V Reference) | Drives 8 direct precision phase-shifter channels (`MZI_CH0`–`MZI_CH7`) with $< 40\ \mu\text{V}$ LSB resolution + `SPI_EXP` bus to on-interposer 128-ch DAC mux |
| **Photodiode TIA & ADC Readout** | `U8` (OPA4380 Quad Low-Noise TIA), `U9` (MCP3204 / ADS8684 4-ch SPI ADC), `R11`–`R14` (10 kΩ), `C17`–`C20` (1 pF C0G) | Converts 4 PIC monitor/readout photocurrent channels (`PD_IN0`–`PD_IN3`) at $10\text{ kV/A}$ transimpedance gain and digitizes to `U5` via `SPI2` |
| **Active TEC Thermal Control** | `U10` (DRV8871 H-Bridge TEC Driver), `J6` (TEC 40×40 Out), `J7` (10k NTC In), `R15` (10 kΩ 0.1%) | Bi-directional 20 kHz PWM heating/cooling of the copper optical pedestal locked to $25.00 \pm 0.01\ ^\circ\text{C}$ |
| **Laser Safety & Interlock** | `Q1` (Laser Enable MOSFET), `J8` (Optical Lid Reed Interlock), `J9` (CW Laser Module Ctrl/Pwr), `J10` (Dual 60 mm PWM Fans) | Hardware-gated laser shutdown whenever the top viewing lid opens (`INTERLOCK_N` pulled low cuts laser gate independently of firmware) |
| **PIC Mezzanine Interface** | `J5` (2×10 20-pin Precision Mezzanine Header) | Bridges analog phase channels (`MZI_CH0..7`), photodiode inputs (`PD_IN0..3`), `SPI_EXP`, and low-noise power rails to the 2.5D PIC interposer |

### 5.2 Grounding & PCB Signal Integrity Rules

- **Solid Reference Plane**: Unbroken bottom copper `GND` pour (`B.Cu`) beneath all analog, SPI, and USB traces; ground stitching vias placed adjacent to every decoupling capacitor ground pad.
- **IPC-2221 Track Sizing** (1 oz / 35 µm Cu, $\Delta T \le 10^\circ\text{C}$):
  - `Power` netclass (`+24V_IN`, `+12V_SYS`, `TEC_OUT_A/B`): `1.20 mm` trace width (rated > 3.2 A outer layer).
  - `Power_Mid` (`+5V_ANA`, `+3V3_DIG`, `+3V3_ANA`): `0.60 mm` trace width (rated > 1.8 A).
  - `Analog` (`MZI_CH0..7`, `PD_IN0..3`, `TIA_OUT0..3`, `VREF_2V5`): `0.25 mm` trace width, `0.25 mm` clearance, physically isolated from `U1`/`U2` switching nodes.
  - `Default` / Digital SPI/I2C/Control: `0.25 mm` width, `0.20 mm` clearance, strictly octolinear ($0^\circ / 45^\circ / 90^\circ$) routing.

---

## 6. Thermal & Power Budget

### 6.1 Power Distribution Summary

| Subsystem | Supply Rail | Typical Power (W) | Peak Power (W) | Thermal Path |
|---|---|---:|---:|---|
| **8-λ CW Comb Laser Module** (320 mW opt @ 12% WPE + internal TEC) | `+12V_SYS` | 14.0 W | 22.0 W | Direct base conduction to CNC chassis floor + fin air sweep |
| **PIC Thermo-Optic Phase Shifters** (64 MZI + 64 MRM avg duty) | `+5V_ANA` | 2.5 W | 5.0 W | Si substrate → TIM → OFHC copper pedestal → 40×40 TEC |
| **PIC Modulator Drivers & Balanced TIA/ADC** | `+3V3_ANA` / `+5V_ANA` | 8.5 W | 12.0 W | Interposer thermal vias → copper pedestal → TEC |
| **40×40 mm Peltier TEC Power** ($\text{COP} \approx 1.2$ @ $\Delta T = 15^\circ\text{C}$) | `+12V_SYS` | 9.0 W | 18.0 W | Hot side → 3× Ø6 mm copper heatpipes → rear aluminum fin stack |
| **Control PCB (STM32, DAC/ADC, OLED) & DC-DC Losses** (~88% eff) | `+24V_IN` | 11.0 W | 15.0 W | Convection sweep across PCB into dual rear 60 mm exhaust fans |
| **Dual 60×60×15 mm Axial Exhaust Fans** | `+12V_SYS` | 3.0 W | 3.0 W | Rear panel exhaust (~28 CFM combined @ < 26 dBA) |
| **Total System Power** | **24 V DC Input** | **48.0 W** | **75.0 W** | **2.0× PSU headroom (150 W external brick)** |

### 6.2 Thermal Resistance Chain (PIC Core to Ambient)

- Target PIC die junction temperature: $T_{\text{PIC}} = 25.00\ ^\circ\text{C}$ (ambient lab air $T_{\text{amb}} = 23\ ^\circ\text{C}$, max ambient $35\ ^\circ\text{C}$).
- Total heat rejected at the TEC hot side under peak PIC load ($Q_c = 17.0\text{ W}$ + $P_{\text{TEC}} = 18.0\text{ W}$): $Q_h = 35.0\text{ W}$.
- Rear finned aluminum heatsink + 3× copper heatpipes + dual 60 mm fans thermal resistance: $R_{\theta,\text{hs-amb}} \approx 0.42\ ^\circ\text{C/W}$.
- Hot-side heatsink temperature at $25\ ^\circ\text{C}$ ambient: $T_{\text{hot}} = 25 + 35.0 \times 0.42 = 39.7\ ^\circ\text{C}$, giving a comfortable $\Delta T_{\text{TEC}} = 14.7\ ^\circ\text{C}$ well within the high-efficiency regime of a 40×40 mm $\text{Bi}_2\text{Te}_3$ TEC1-12706/CP60440 Peltier stage ($\Delta T_{\max} \approx 68\ ^\circ\text{C}$).

---

## 7. Mechanical & Optical Packaging Architecture (`cad/`)

The desktop workstation is modeled parametrically in `cad/` with a single shared dimension source (`cad/params.py`) aligned directly to `pcb/luma8p_ctrl.kicad_pcb`:

- **Outer Envelope**: `240.0 mm (W) × 200.0 mm (D) × 84.0 mm (H)` chassis (`240.0 × 217.6 × 84.5 mm` overall including front FC/APC optical barrels, rear SMA projections, and `6 mm` vibration-damping optical isolation feet); computed material mass **3.10 kg**.
- **Chassis Construction**: Bead-blasted dark-anodized 6061-T6 CNC aluminum unibody tub (`#232830`) with chamfered exterior edges, side air-intake louver slots, and precision M3 internal standoffs.
- **Internal Zoning**:
  - **Center Optical Hero Stage**: Elevated OFHC copper thermal pedestal + 40×40 mm ceramic Peltier TEC + `36 × 36 mm` 2.5D matte-black interposer + `16 × 16 mm` silicon mirror PIC die with gold-plated MZI waveguide mesh & 16-channel quartz FAU.
  - **Left Bay (`X = -78 mm`)**: Hermetically sealed `60 × 45 × 24 mm` gold/titanium-anodized 8-λ CW Comb Laser Module with SMA monitor port and PM-1550 fiber exit boot.
  - **Main / Rear-Right Bay**: `160.0 × 110.0 mm` Electro-Optic Control PCB (`luma8p_ctrl`) aligned with rear I/O cutouts (24V DC power, USB-C, 10 MHz SMA, Trigger SMA, Safety Key Switch).
  - **Rear Exhaust Bay (`Y = +82 mm`)**: Copper heatpipe-coupled finned aluminum heatsink (`150 × 28 × 46 mm`) exhausted by dual `60 × 60 × 15 mm` axial fans.
  - **Front Instrument Bezel (`Y = -100 mm`)**: 8× green FC/APC angled-physical-contact optical patch bulkheads + 1× MPO-16 high-density optical trunk port + 2.4" recessed OLED telemetry screen + illuminated laser-enable pushbutton and 4 status LEDs.
  - **Hinged Service Top Lid & Optical Viewing Window**: Rear-hinged CNC aluminum top bezel (`RevoluteJoint`, $0^\circ$ closed to $85^\circ$ service-open) carrying a recessed anti-reflective borosilicate glass window directly above the PIC die, fiber harness, and laser bank, with a `1.0 mm` optical bezel clearance gap and magnetic reed interlock sensor.
  - **Fiber Routing Compliance**: All PM-1550 optical fibers maintain a minimum bend radius $R_{\min} \ge 25.0\text{ mm}$ (exceeding Corning PM-1550's $16\text{ mm}$ long-term static reliability limit) across an integrated anodized fiber management spool.

---

## 8. Software & Compilation Stack (`sim/`)

Matrix deployment on LUMA-8P follows a deterministic 4-stage photonic compiler flow implemented in `sim/luma8p/`:

1. **SVD Decomposition**: Compute $W = U \Sigma V^\dagger$ on the host (`numpy.linalg.svd`) and normalize singular values by $\sigma_{\max}$.
2. **Clements Phase Synthesis**: Factor $U$ and $V^\dagger$ into exact MZI phase angles $\{(\theta_k, \phi_k)\}_{k=1}^{28}$ and output phase screens via iterative Givens nulling (`clements_decompose`).
3. **Thermal Crosstalk & Loss Pre-Compensation**: Apply the calibrated $128 \times 128$ thermal coupling matrix $K_{\text{th}}^{-1}$ to invert nearest-neighbor heater crosstalk ($\alpha_{\text{xtalk}} \approx 1.5\%$–$3\%$) and convert target phases $\Delta\phi$ to heater voltages $V_k = \sqrt{\frac{\Delta\phi_k}{\pi} P_\pi R_h}$, quantized to the 16-bit DAC (`DAC80508`).
4. **WDM Optical Inference**: Stream 8 parallel input vectors across $\lambda_0 \dots \lambda_7$ through the MRM banks, integrate balanced Ge-PD photocurrents, apply post-ADC scalar rescaling by $\sigma_{\max}$, and execute electronic nonlinear activations (ReLU/GELU) on the host/MCU.
