# SYNAPSE-M1: Edge Digital Event-Driven Neuromorphic Computer

**Document ID:** `SYN-ARCH-001`  
**Revision:** `1.0`  
**Target Class:** Compact Edge & Robotics Neuromorphic Module (`~1M neurons`, `< 5 W`)  
**ASIC:** `NC-1000` (12 nm FinFET GALS Digital Many-Core Neuromorphic Processor)  
**Form Factor:** `96 × 72 × 26 mm` Rugged Finned Aluminum Enclosure (`86 × 62 mm` 4-Layer PCB)

---

## 1. Executive Summary

**SYNAPSE-M1** is a standalone, low-power, event-driven neuromorphic computer designed for real-time closed-loop robotics, neuromorphic vision (Dynamic Vision Sensor / DVS), tactile/auditory edge processing, and continual on-device learning under a strict **5 W power ceiling**.

Built around the **NC-1000** digital many-core neuromorphic ASIC, SYNAPSE-M1 eliminates the von Neumann memory bottleneck by co-locating **64 MB of distributed synaptic SRAM** and **1,048,576 spiking neuron compartments** across **128 locally synchronous, globally asynchronous (GALS) neurosynaptic cores** interconnected by a packet-switched **2D Address-Event Representation (AER) Network-on-Chip (NoC)**. Each core embeds a microcoded **3-factor local plasticity engine** (STDP / R-STDP / e-prop) capable of updating synaptic weights online without stalling inference or streaming gradients off-chip.

### Key System Specifications

| Parameter | Specification | Notes |
| --- | --- | --- |
| **Neuromorphic ASIC** | `NC-1000` (12 nm FinFET, ~45.0 mm² die) | QFN-64-1EP (10 × 10 mm, 0.5 mm pitch) |
| **Neurosynaptic Cores** | 128 cores (16 × 8 2D mesh, 8 tiles of 4×4) | GALS clock-gated at 400 MHz nominal (100–500 MHz DVFS) |
| **Total Neurons** | **1,048,576 (1.05M)** programmable compartments | 8,192 CUBA-LIF / adaptive compartments per core |
| **Total Synapses** | **64M (8-bit)** up to **128M (4-bit compressed)** | 512 KB synaptic SRAM per core (64 MB total) |
| **Management Processors** | 2 × RISC-V `RV32IMC` @ 200 MHz | Host bridge, barrier control, neuromodulator dispatch |
| **Spike Encoding** | Binary & **Graded Spikes** (8-bit/16-bit payload) | Configurable axonal delays (0–63 timesteps) |
| **On-Chip Learning** | Microcoded **3-Factor Local Plasticity** | STDP, R-STDP, eligibility traces, stochastic rounding |
| **Energy Efficiency** | **~12 pJ / SynOp** (at 0.80 V nominal) | Event-driven zero-skipping; idle core clock-gating |
| **Peak / Typical Power** | **4.2 W peak** / **1.25 W typical** / **45 mW sleep** | Typical at 5% mean firing rate across active network |
| **Host & Sensor I/O** | USB-C (5V PD + High-Speed Bridge), DVS Event SPI/AER, 2× Expansion AER Mesh Ports, 4× Robotics PWM, I²C Telemetry, JTAG/SWD | 86 × 62 mm 4-layer FR-4 carrier PCB |
| **Mechanical / Thermal** | 96 × 72 × 26 mm CNC 6061-T6 aluminum finned chassis | Passive conduction cooling via Cu spreader + TIM (≤ 5 W) |

---

## 2. System-Level Architecture

SYNAPSE-M1 is partitioned into four tightly coupled hardware subsystems:

1. **NC-1000 Neuromorphic Core Array & Management Complex** — 128 spiking cores, 2D AER mesh, 2× RV32IMC supervisors, QSPI configuration flash (`W25Q128JV`, 16 MB).
2. **Power Delivery & Telemetry Subsystem** — Dual-source 5 V input (USB-C + 5 V robotics header with reverse-current protection), generating three low-noise regulated rails (`+3V3`, `+1V8`, and I²C-adjustable `+0V85` `VDD_CORE`) plus INA219-class current/power telemetry.
3. **Host & Real-Time Sensor Interfaces** — USB-to-UART/SPI host bridge, dedicated DVS event-camera header (SPI/AER), two bidirectional chip-to-chip AER expansion headers (East/West chaining for multi-module swarms), and 4-channel robotics PWM/GPIO header.
4. **Passive Thermal & Mechanical Enclosure** — CNC-machined 6061-T6 anodized aluminum unibody heatsink + copper spreader plate + silicone TIM pads maintaining junction temperature $T_j < 75\,^\circ\text{C}$ at $40\,^\circ\text{C}$ ambient under worst-case 5 W load.

```mermaid
flowchart LR
    subgraph Power["Power Delivery (5V In -> <5W)"]
        USBC["USB-C 5V / 3A"] --> OR["Input Protection & Filter"]
        AUX["5V Robotics Aux"] --> OR
        OR --> B33["Buck +3V3 (2A)"]
        OR --> B085["I2C Buck +0V85 VDD_CORE (3A)"]
        B33 --> L18["LDO +1V8 VDD_IO (1A)"]
        B085 --> PMON["I2C Power Monitor"]
    end

    subgraph ASIC["NC-1000 Neuromorphic ASIC (12nm FinFET, 45 mm²)"]
        RV["2x RV32IMC Supervisors"] <--> MESH["16x8 2D AER Mesh NoC"]
        MESH <--> CORES["128 Neurosynaptic Cores\n(1.05M Neurons, 64MB Synaptic SRAM,\n3-Factor STDP Engines)"]
        PMU["DVFS & Clock Gating PMU"] --> CORES
        RV --> PMU
    end

    subgraph IO["External Interfaces"]
        FLASH["16MB QSPI Flash\n(Weights & Topology)"] <--> RV
        CLK["50 MHz MEMS Osc"] --> PMU
        HOST["USB-C Bridge\n(UART/SPI)"] <--> RV
        DVS["DVS Event Camera\n(AER/SPI)"] --> MESH
        EXP["East/West AER\nExpansion Headers"] <--> MESH
        PWM["4x Robotics PWM\n& Spike GPIO"] <--> RV
        SWD["JTAG / SWD Debug"] <--> RV
    end

    B085 --> ASIC
    L18 --> ASIC
    B33 --> IO
```

---

## 3. NC-1000 Microarchitecture

### 3.1 Die Floorplan & Silicon Area Budget (12 nm FinFET)

Using conservative 12 nm FinFET macro densities (high-density 6T SRAM $\approx 0.40\,\text{mm}^2/\text{MB}$ including periphery, ECC, and wordline drivers):

| Block | Configuration | Memory / Logic | Est. Area (mm²) | Share |
| --- | --- | --- | --- | --- |
| **Synaptic Weight SRAM** | 128 × 512 KB | 64.0 MB | 25.60 | 56.9% |
| **Compartment State SRAM** | 128 × 64 KB | 8.0 MB | 3.20 | 7.1% |
| **Axon / Routing Table SRAM** | 128 × 32 KB | 4.0 MB | 1.60 | 3.6% |
| **NeuroCore Event Pipelines & STDP ALUs** | 128 × (LIF + STDP + FIFO) | ~18M gates equiv. | 6.40 | 14.2% |
| **2D AER Mesh Routers & Links** | 128 × 5-port routers | 4 VCs, credit flow | 2.60 | 5.8% |
| **2× RV32IMC + Peripherals + 512 KB TCM** | Dual-core host/sync | 0.5 MB SRAM + logic | 1.80 | 4.0% |
| **I/O Pad Ring, ESD, PLLs & Power Grid** | 64 pins + power bumps | Ring + decap cells | 3.80 | 8.4% |
| **Total NC-1000 Die** | **6.71 × 6.71 mm** | **76.5 MB SRAM** | **45.00 mm²** | **100%** |

---

### 3.2 Neurosynaptic Core Architecture

Each of the 128 cores is an independent event-driven processing tile operating in its own locally gated clock domain (`clk_core`, 400 MHz nominal). When no spikes are pending in its ingress queue and the current barrier epoch is complete, the core's clock root gates off within 1 cycle (`< 2 ns` wake latency on incoming AER packet).

```mermaid
flowchart TB
    IN["AER Ingress FIFO\n(64 entries x 32b)"] --> DEC["Axon & Fan-Out Decoder\n(32 KB Axon Table SRAM)"]
    DEC --> SYN["Synaptic Weight & Trace Fetch\n(512 KB Synaptic SRAM)"]
    SYN --> ACC["Dendritic Current Accumulator\n(Delay Ring Buffer: 0..63 ticks)"]
    ACC --> LIF["CUBA-LIF / Adaptive State Update\n(64 KB Compartment SRAM)"]
    LIF -->|"Spike Event\n(Binary or Graded)"| OUT["AER Egress Packetizer\n(Multicast Tagging)"]
    LIF -->|"Post-Spike\n& Trace y_j"| STDP["3-Factor Local Plasticity Engine\n(Microcoded STDP / R-STDP / e-prop)"]
    SYN <-->|"Weight Read / Write\n& Eligibility e_ij"| STDP
    MOD["Neuromodulator Broadcast\n(Reward M[t] from NoC VC1)"] --> STDP
    OUT --> ROUTER["Local 5-Port AER Mesh Router"]
    ROUTER --> IN
```

#### Core Sub-Blocks
1. **AER Ingress FIFO (64 × 32-bit)** — Buffers incoming spike packets (`src_axon_id`, `payload[7:0]`, `flags`) from the local NoC router, decoupling asynchronous mesh arrival bursts from the synchronous core pipeline.
2. **Axon & Fan-Out Decoder (32 KB SRAM)** — Maps incoming global/local axon indices to compressed synaptic lists (`base_ptr`, `fanout_len`, `weight_format ∈ {4b, 8b, 16b}`, `delay_mode`). Supports both sparse CSR connectivity and dense shared-weight convolutional kernels (weight sharing reduces SRAM footprint by up to 16× for vision/DVS front-ends).
3. **Synaptic SRAM (512 KB, 64-bit wide, 2-bank interleaved)** — Stores per-synapse descriptors:
   - **8-bit Plastic Mode (default):** 24 bits/synapse = `dst_neuron[12:0]` (13b) + `weight[7:0]` (8b signed) + `delay[2:0]` (3b) + sideband 8b eligibility trace in bank B (or 32b/synapse = 131K plastic synapses/core).
   - **8-bit Static Inference Mode:** 24 bits/synapse = ~174K synapses/core (22.3M static 8b synapses/chip; with shared-axon pop-encoding = **64M synapses**).
   - **4-bit Compressed Mode:** 12 bits/synapse (delta-encoded target index + 4-bit signed weight) = **~349K synapses/core** (~44.7M–128M effective synapses with shared kernels).
4. **Circular Dendritic Delay Ring (64 slots)** — Accumulates weighted synaptic impulses $w_{ij} \cdot g_i$ into the target compartment's future arrival slot $(t + d_{ij}) \bmod 64$, implementing biological axonal/synaptic conduction delays directly in hardware.
5. **Compartment Update Pipeline (64 KB SRAM, 8,192 compartments × 64-bit)** — Fixed-point 4-stage pipeline executing the discrete CUBA-LIF / adaptive-threshold dynamics during the compartment-sweep phase of each timestep.
6. **3-Factor Local Plasticity Engine** — Microcoded 4-instruction ALU executing trace decay, pre-triggered LTD, post-triggered LTP, eligibility accumulation, and third-factor reward-modulated weight updates with LFSR stochastic rounding.

---

### 3.3 Neuron Dynamics Specification (Fixed-Point Hardware Equations)

All state variables use signed fixed-point arithmetic (`Q8.8` / 16-bit signed saturating integers, where `256 = 1.0`) so multipliers reduce to bit-shifts or compact 16×8 MACs:

1. **Synaptic Input Current Update (Decay + Weighted Event Injection + Bias):**
   $$I_j[t] = \left\lfloor \frac{\alpha_I \cdot I_j[t-1]}{256} \right\rfloor + \sum_{i \in \text{Pre}(j)} w_{ij} \cdot g_i[t - d_{ij}] + I_{\text{bias}, j}$$
   where $\alpha_I \in [0, 256]$ encodes $\exp(-\Delta t / \tau_s)$, $w_{ij} \in [-128, 127]$ is the signed synaptic weight, and $g_i \in [0, 255]$ is the spike payload (`g_i = 1` for binary spikes, or graded amplitude for rate/event coding).

2. **Membrane Potential Update & Refractory Gating:**
   - If refractory counter $r_j[t-1] > 0$:
     $$V_j[t] = V_{\text{reset}}, \quad r_j[t] = r_j[t-1] - 1, \quad z_j[t] = 0$$
   - Else:
     $$V_j^*[t] = \left\lfloor \frac{\alpha_V \cdot V_j[t-1]}{256} \right\rfloor + I_j[t] + \eta_{\text{noise}}[t]$$
     $$z_j[t] = \begin{cases} 1 & \text{if } V_j^*[t] \ge \theta_j[t] \\ 0 & \text{otherwise} \end{cases}$$
     - **Reset Mode** (configurable per core):
       - *Hard reset:* $V_j[t] = V_{\text{reset}}$ if $z_j[t] = 1$
       - *Reset-by-subtraction (preferred for ANN-to-SNN fidelity):* $V_j[t] = V_j^*[t] - \theta_j[t]$ if $z_j[t] = 1$
     - If $z_j[t] = 1$: set $r_j[t] = \tau_{\text{ref}}$ and emit an AER spike packet with payload $g_j = 1$ (binary) or $g_j = \text{clip}(V_j^*[t] - \theta_j[t] + 1, 1, 255)$ (graded).

3. **Adaptive Threshold (Spike-Frequency Adaptation, Optional):**
   $$\theta_j[t] = \theta_{\text{base}} + a_j[t], \qquad a_j[t] = \left\lfloor \frac{\alpha_a \cdot a_j[t-1]}{256} \right\rfloor + \Delta_a \cdot z_j[t-1]$$

---

### 3.4 On-Chip 3-Factor Learning Engine (STDP / R-STDP / e-prop)

Each core implements event-driven local trace updates to avoid scanning untouched synapses:

- **Pre-synaptic Trace** (updated per active axon):
  $$x_i[t] = \lambda_x x_i[t-1] + A_+ \cdot z_i[t]$$
- **Post-synaptic Trace** (updated per compartment):
  $$y_j[t] = \lambda_y y_j[t-1] + A_- \cdot z_j[t]$$
- **Synaptic Eligibility Trace** (updated on pre- or post-spike events):
  $$e_{ij}[t] = \lambda_e e_{ij}[t-1] + \alpha_{\text{LTP}} x_i[t] z_j[t] - \alpha_{\text{LTD}} y_j[t] z_i[t]$$
- **Weight Update Rule** (2-factor STDP when $M \equiv 1$, 3-factor R-STDP / e-prop when modulated by broadcast scalar $M[t] \in [-128, 127]$):
  $$\Delta w_{ij} = \text{StochRound}\left(\eta \cdot \left[ c_{\text{pre}} x_i z_j + c_{\text{post}} y_j z_i + c_{\text{mod}} M[t] e_{ij}[t] \right]\right)$$
  $$w_{ij} \leftarrow \text{clip}(w_{ij} + \Delta w_{ij},\; w_{\min},\; w_{\max})$$

Stochastic rounding adds a 12-bit LFSR uniform dither before truncating fractional weight updates, preserving learning accuracy on 8-bit integer synapses without requiring floating-point SRAM.

---

### 3.5 2D AER Network-on-Chip (NoC) & Synchronization

- **Topology:** 16 × 8 2D Mesh (128 core routers + 4 boundary edge routers for East/West chip-to-chip AER expansion, DVS sensor ingress, and RV32IMC host bridges).
- **Routing:** Deterministic **XY Dimension-Order Routing (DOR)** — packets traverse X first until $\Delta x = 0$, then Y until $\Delta y = 0$. Mathematically guaranteed deadlock-free without complex escape virtual channels.
- **Packet Format (32-bit flit):**

| Bits | Field | Description |
| --- | --- | --- |
| `[31:30]` | `vc_type` | `00` = Spike, `01` = Neuromodulator/Reward, `10` = Barrier Sync, `11` = Config/DMA |
| `[29]` | `mcast` | `0` = Unicast (`dst_x, dst_y`), `1` = Multicast Tree Tag |
| `[28:25]` | `dst_x` | Destination column `0..15` (or multicast mask) |
| `[24:22]` | `dst_y` | Destination row `0..7` |
| `[21:9]` | `axon_id` | Target local axon index (`0..8191`) |
| `[8:1]` | `payload` | Graded spike value (`0x01` for binary spike, `1..255` graded) or reward scalar |
| `[0]` | `epoch_bit` | Alternating parity bit distinguishing current vs. next barrier timestep |

- **Virtual Channels (4 VCs):** Separates high-volume spike traffic (VC0) from low-latency reward broadcast (VC1), barrier synchronization pulses (VC2), and RV32IMC register configuration (VC3), eliminating protocol-level deadlock.
- **Barrier Synchronization Protocol:**
  - In **Barrier-Sync Mode** (bit-exact deterministic execution, identical to simulator): each core drains its spike queue for `epoch_bit = p`, advances neuron dynamics, emits spikes tagged with `epoch_bit = 1 - p`, and signals `CORE_DONE` up a hardware reduction tree. Once all active cores assert `CORE_DONE`, the global `TICK_ADVANCE` pulse flips the epoch parity in `< 20 ns`.
  - In **Pure Asynchronous Mode** (ultra-low latency robotics reflex loops): spikes trigger immediate leaky decay based on local timestamp delta $\Delta t = t_{\text{now}} - t_{\text{last}}$, achieving `< 15 µs` sensor-to-actuator reflex latency.

---

## 4. Power, Thermal & Energy Budget

### 4.1 Power Rail Architecture

| Rail | Voltage | Max Current | Regulator Topology | Loads Served |
| --- | --- | --- | --- | --- |
| `VBUS_5V` | 5.0 V ± 5% | 3.0 A | USB-C (5.1 kΩ CC) + Aux 5V Schottky OR-ing | Input bus, Buck inputs, DVS 5V rail |
| `+0V85` (`VDD_CORE`) | 0.70–0.90 V (0.85 V nom) | 3.0 A | Sync Buck (`TPS62827`-class, 2.2 MHz, I²C VID) | NC-1000 digital core array & SRAM banks |
| `+1V8` (`VDD_IO`) | 1.80 V ± 2% | 1.0 A | Low-noise LDO (`TLV75718P`-class) | NC-1000 I/O ring, AER expansion links, PLL |
| `+3V3` | 3.30 V ± 2% | 2.0 A | Sync Buck (`TPS62827`-class, 2.2 MHz) | QSPI Flash, 50 MHz Osc, USB Bridge, Telemetry, LEDs, PWM buffers |

### 4.2 Operating Power Budget (Target: < 5.0 W Peak)

| Subsystem / Mode | Sleep (mW) | Typical Edge (5% Activity) | Peak Burst (Learning + DVS + I/O) |
| --- | --- | --- | --- |
| NC-1000 Core & Synaptic SRAM Dynamic | 0 | 600 mW | 2,150 mW |
| NC-1000 Static Leakage (12 nm, 60 °C) | 18 | 180 mW | 320 mW |
| 2× RV32IMC + NoC + PLL + QSPI Flash | 5 | 140 mW | 310 mW |
| AER Expansion & DVS Sensor Interface | 0 | 90 mW | 420 mW |
| Host USB Bridge + Telemetry + Status LEDs | 12 | 90 mW | 260 mW |
| Power Conversion Losses (~88% avg eff.) | 10 | 150 mW | 540 mW |
| **External DVS Camera Aux Budget** | 0 | (unattached) | 200 mW |
| **Total System Power** | **45 mW** | **1,250 mW (1.25 W)** | **4,200 mW (4.20 W)** |

**Design Margin:** **0.80 W (16%)** headroom below the 5.0 W edge envelope.

### 4.3 Passive Thermal Analysis

- **Heat Path:** `NC-1000 QFN-64 Exposed Pad & Top Mold` → `1.0 mm Silicone TIM (k = 6 W/m·K)` → `2.5 mm C110 Copper Thermal Spreader` → `0.5 mm TIM` → `6061-T6 Anodized Aluminum Finned Top Lid` (15 longitudinal fins, convective surface area $\approx 265\,\text{cm}^2$).
- **Thermal Resistance Chain:**
  - $R_{\theta JC} \approx 2.2\,^\circ\text{C/W}$
  - $R_{\theta \text{TIM+Cu}} \approx 1.4\,^\circ\text{C/W}$
  - $R_{\theta \text{SA}}$ (natural convection, still air) $\approx 4.2\,^\circ\text{C/W}$
  - Total $R_{\theta JA} \approx 7.8\,^\circ\text{C/W}$
- **Steady-State Junction Temperature at Peak 4.2 W (`T_amb = 40 °C`):**
  $$T_j = 40\,^\circ\text{C} + 4.2\,\text{W} \times 7.8\,^\circ\text{C/W} = 72.8\,^\circ\text{C} < 85\,^\circ\text{C} \text{ max spec}$$
- Fully **fanless / zero-moving-parts** operation for dusty, vibration-heavy robotics platforms.

---

## 5. Hardware & Carrier Board Architecture (PCB Specification)

The **SYNAPSE-M1 Carrier PCB** (`pcb/synapse_m1.kicad_pcb`) is a **4-layer, 86 × 62 mm, 1.6 mm FR-4** board designed to JLCPCB standard 4-layer fabrication capabilities (0.127 mm min trace/space, 0.3 mm min drill, 0.45 mm via pad, ENIG finish, matte black soldermask).

### 5.1 4-Layer Stackup (JLC04161H-7628)

| Layer | Function | Copper Weight | Purpose |
| --- | --- | --- | --- |
| `F.Cu` (L1) | Top Signal & Components | 1 oz (35 µm) | NC-1000, Power regulators, Connectors, High-speed signals |
| `In1.Cu` (L2) | Solid Ground Reference Plane | 0.5 oz (17.5 µm) | Unbroken low-inductance return path + thermal spreading under NC-1000 |
| `In2.Cu` (L3) | Split Power Plane | 0.5 oz (17.5 µm) | `+0V85` core island, `+3V3` island, `+1V8` island, localized routing |
| `B.Cu` (L4) | Bottom Signal & GND Pour | 1 oz (35 µm) | Escape routing, via stitching, thermal dissipation vias under U1 |

### 5.2 Board Mechanical Coordinate System & I/O Placement

- **Board Origin:** Top-left corner `(0, 0)` mm; extent `(86, 62)` mm; 3.0 mm corner radii.
- **Mounting Holes (4× M3 NPTH/PTH GND):** `(4.5, 4.5)`, `(81.5, 4.5)`, `(4.5, 57.5)`, `(81.5, 57.5)` mm.
- **Connector Layout (Synchronized with 3D CAD Enclosure Bezels):**
  - **West Edge (`x = 0`):**
    - `J1` — USB-C Power & Host Data Receptacle (`y = 22 mm`)
    - `J2` — 2-Pin 5V Robotics Aux Power Header (`y = 44 mm`)
  - **East Edge (`x = 86`):**
    - `J3` — DVS Event Camera 8-pin Header (`y = 18 mm`)
    - `J4` — 8-pin Robotics PWM & Spike GPIO Header (`y = 44 mm`)
  - **North Edge (`y = 0`):**
    - `J5` — AER Expansion Mesh Port A (6-pin Header, `x = 30 mm`)
    - `J6` — AER Expansion Mesh Port B (6-pin Header, `x = 56 mm`)
  - **South Edge (`y = 62`):**
    - `J7` — 6-pin JTAG/SWD Debug Header (`x = 26 mm`)
    - `D1, D2, D3` — Status LEDs (`PWR` green, `SPK` cyan, `LRN` amber) aligned under the enclosure's front polycarbonate lightpipe bar (`x = 46, 52, 58 mm`, `y = 57 mm`).

---

## 6. Software & Compiler Stack (`SynapseSDK`)

SYNAPSE-M1 exposes a clean 4-layer software stack enabling PyTorch/NIR/Lava-style spiking neural networks to compile cleanly onto the 128-core mesh:

```mermaid
flowchart TB
    L4["Application & Model Layer\n(PyTorch/snnTorch, NIR Import, Robotics ROS 2 Nodes)"] --> L3
    L3["SynapseCompiler (Graph Partitioner & Placer)\n• Weight Quantization (4b/8b + Stochastic Scaling)\n• Min-Cut METIS Core Partitioning (<=8192 neurons, <=512KB/core)\n• Multicast Tree & XY Hop Minimization"] --> L2
    L2["SynapseRuntime & HAL\n• Binary Mesh Bitstream Generator (.synbin)\n• USB-C / SPI Packet Framer & Spike Monitor\n• Online Reward / Neuromodulator Injector"] --> L1
    L1["NC-1000 Hardware / Cycle-Accurate Simulator\n• RV32IMC Supervisor Firmware (Boot, QSPI Load, Barrier Control)\n• 128-Core Hardware Execution OR Python/RTL Verification"]
```

### Key Compilation Pipeline Stages
1. **Model Ingestion & Normalization:** Imports SNN graphs (CUBA-LIF, AdEx, Conv-SNN, Recurrent SNN) and normalizes time constants ($\tau_m, \tau_s$) into 8-bit fixed-point decay factors $\alpha_V, \alpha_I \in [0, 256]$.
2. **Core Partitioning & Mapping:** Partitions populations into clusters respecting per-core constraints ($\le 8,192$ compartments, $\le 512\,\text{KB}$ synaptic SRAM) while minimizing cross-core Manhattan hop distance on the 16×8 mesh using simulated annealing / min-cut placement.
3. **Axon Table & Delay Packing:** Generates CSR synaptic tables and circular delay offsets for each core, verifies fan-out budget, and outputs a loadable `.synbin` image stored in the on-board 16 MB QSPI Flash for autonomous headless boot.
4. **Live Robotics Telemetry & Continual Learning:** Host or onboard RV32IMC firmware streams real-time event counts, power telemetry (`I2C`), and scalar reward signals (`VC1` broadcast packets) to drive on-chip R-STDP adaptation during deployment.

---

## 7. Verification & Companion Artifacts

Every layer of this specification is implemented and verified in the accompanying project artifacts:

| Subsystem | Artifact Path | Verification Method |
| --- | --- | --- |
| **Cycle-Accurate Functional Simulator** | `simulator/core.py`, `simulator/noc.py`, `simulator/chip.py` | Unit & integration suite (`simulator/tests/test_synapse_m1.py`) + STDP/R-STDP benchmarks |
| **Synthesizable Core RTL** | `simulator/rtl/neuro_core_lif.sv` | Bit-accurate fixed-point CUBA-LIF + STDP + AER interface RTL |
| **KiCad Schematic & 4-Layer PCB** | `pcb/synapse_m1.kicad_sch`, `pcb/synapse_m1.kicad_pcb` | KiCad ERC, KiCad DRC, pin-by-pin schematic parity, IPC-2221 & octolinear checks |
| **Parametric 3D CAD Assembly** | `cad/synapse_m1_assembly.py` (and sub-parts) | Exact B-rep interference check, seating/clearance checks, studio snapshots, exploded GLB |
| **Interactive Architecture Explorer** | `synapse_m1_explorer.html` (Standalone Artifact) | Live 16×8 AER mesh simulator, CUBA-LIF/STDP lab, power & stackup explorer |
