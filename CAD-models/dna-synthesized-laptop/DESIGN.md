# 16-Inch DNA-Synthesized Carbon-Nanotube Laptop — Engineering Design Specification

Grounded in [`hardware-production-with-dna-(dna-assembled-computer).md`](https://github.com/skyisuniverse/simulation-tool/blob/main/ideas/nanotechnology/hardware-production/dna/hardware-production-with-dna-(dna-assembled-computer).md), this parametric CAD project models a complete 16-inch flagship laptop built around a bottom-up, lithography-free **DNA-origami-guided CNTFET / NRAM computing core**.

---

## 1. Core Architectural Thesis ("The Production Irony")

In traditional silicon laptops, a sprawling motherboard, dual high-RPM blowers, copper heatpipes, discrete DRAM, and M.2 SSDs consume most of the internal volume. When hardware is synthesized bottom-up via **sacrificial DNA origami templates + metal-ion reduction + oxygen-plasma sacrificial baking**:

- **No DNA remains in the finished laptop** — the 2.0 g synthetic DNA scaffold is purely a molecular construction jig burned away in the vacuum furnace.
- **Postage-Stamp Monolithic Core ("Unchip")**: All **50 trillion sub-2 nm Carbon Nanotube Field-Effect Transistors (CNTFETs)** (clocked up to 15–20 GHz) and **64 TB of unified in-memory Nanotube RAM (NRAM)** collapse into a single vertically stacked 3D monolithic block measuring **`24.0 × 20.0 × 2.8 mm`**.
- **85%-Volume Solid-Energy Battery Pool**: Because the processor + memory + storage occupies < 2% of the base footprint, the remaining interior is devoted to **6 sculpted high-density Nano-Silicon Anode / LiCoO₂ solid-energy battery bays** (`~551 g` total) nestled inside a **carbon-black Graphene-Weave structural rib frame**, enabling up to **1-month continuous heavy runtime** under the core's `< 15 W` power ceiling.
- **Zero Fans, Zero Vents (Silent Passive Diamond-Like Thermal Bus)**: A diamond-like graphene thermal collector couples the Unchip's `< 15 W` thermal load directly through radial graphene arteries into a **280 mm rear passive thermal radiator spine** and the **Recycled Aluminum-Graphene Composite unibody shell**.

---

## 2. Envelope, Mechanical Stackup & Kinematics

| Parameter | Designed Value | Notes |
| :--- | :--- | :--- |
| **Closed Envelope (W × D × H)** | `356.0 × 248.0 × 16.82 mm` | 16-inch MacBook Pro class footprint, `R = 14 mm` corners |
| **Display Panel** | `16.00 in` (16:10), `344.7 × 215.4 mm` | Molecular-Layer-Deposited (MLD) IGZO OLED behind sapphire-silica glass |
| **Computing Core ("Unchip")** | `24.0 × 20.0 × 2.8 mm` (4-tier 3D stack) | Centered at `(0, +67 mm)` on a `38 × 30 mm` AlN-graphene + 24K gold macro-interposer |
| **Underside Inspection Window** | `44 × 36 mm` optical sapphire (`1.45 mm` air gap) | Flush gold-anodized bezel centered directly beneath the 3D CNT Unchip |
| **Hinge Mechanism (`lid_hinge`)** | Native `RevoluteJoint`, `0°` to `135°` | As-built `105°` (`open_angle` param); physical clearance verified to `184°` |
| **Named Poses** | `closed (0°)`, `working (105°)`, `presentation (125°)`, `open_max (135°)` | Plus `open_close` (5 s) motion sequence & `exploded_reveal` (7 s) GLB animation |
| **Active Cooling** | None (0 fans, 0 intake/exhaust vents) | Passive diamond-like graphene thermal bus + 3 subtle rear micro-radiator channels |
| **External Macro I/O** | Left: Mag-Power (5-pin gold), 2× USB4, 3.5 mm Audio<br>Right: HDMI 2.1, USB4, SDXC, Optical DNA-Bus | Bridged to the Unchip interposer over a dedicated `Z = 8.85..9.15 mm` copper-gold flex plane |

### Z-Layer Clearance Stackup (Closed Pose, Desk = `0.00 mm`)

| Layer | Z Range (mm) | Mating / Clearance Notes |
| :--- | :--- | :--- |
| 4× Elastomer-Ring Feet | `0.00 – 1.45` | Seated in `Z = 1.00..1.50` bottom cover pockets (`0.25 mm` radial gap) |
| Removable Bottom Cover + Sapphire Window | `1.00 – 2.20` | `0.30 mm` perimeter rabbet gap; sapphire crystal `Z = 1.15..1.95` |
| 3D CNT/NRAM Unchip Core Die | `3.40 – 6.20` | **`1.45 mm` optical air gap** above sapphire crystal (zero mottling) |
| AlN-Graphene Interposer + 24K Gold Pads | `6.20 – 7.36` | Bridges 1-nm molecular circuits to macro pads & thermal collector |
| Structural Graphene-Weave Rib Skeleton | `2.40 – 8.70` | Partitions 6 battery bays, Unchip bay, speakers, I/O & rear thermal spine |
| 6× Nano-Silicon / LiCoO₂ Battery Bays | `2.60 – 8.50` | `>= 1.0 mm` lateral gap to ribs; `0.35 mm` below flex routing plane |
| Diamond-Like Graphene Passive Thermal Bus | `7.20 – 8.65` | Collector cap + radial wings + `280 mm` rear passive spine (`Z = 2.80..8.65`) |
| Copper-Gold Micro-Flex Interconnect Plane | `8.85 – 9.15` | Clean planar routing above ribs (`8.70`) & below keyboard/trackpad (`9.60`) |
| 78-Key ANSI Scissor Keyboard & Haptic Trackpad | `9.60 – 11.92` | Flush top deck (`12.00`); gold-ringed sapphire biometric power key |
| Closed Lid Gasket & Display Cover Glass | `12.35 – 13.50` | **`0.35 mm` gasket clearance** above palm rest; **`0.78 mm` glass gap** above keycaps |
| 16.0" MLD-OLED Stack + Lid Shell + DNA Emblem | `14.05 – 16.82` | Flush 24K-gold DNA double-helix inside obsidian graphene hexagon on lid back |

---

## 3. Mass Budget & Reference Commodity Breakdown

| Subsystem | CAD Material(s) | Computed CAD Mass | Reference BOM Target | Commodity Raw Cost (Ref. Part 14) |
| :--- | :--- | :--- | :--- | :--- |
| **Active Computing Core** | `CNT_NRAM_3D_Monolith`, `Gold_PURE`, `AlN_Ceramic_Interposer`, `copper_bare` | `~36 g` (`1.8 g` CNT monolith + gold/copper macro-bridge & interposer) | `~0.5 g` active + macro-pins (`2.0 g` DNA burned away) | `\$21 – \$40` |
| **Energy Pool (6 Bays)** | `NanoSi_LiCoO2_Cell` (`1710 kg/m³`) | **`550.9 g`** | **`~550 g`** | `\$12 – \$20` |
| **Chassis & Passive Thermal Structure** | `Al_Graphene_Composite`, `Al_Graphene_Anodized_Dark`, `Graphene_Weave_Ribs`, `Graphene_Thermal_Bus` | **`850.0 g`** | **`~850 g`** | `\$8 – \$15` (with display) |
| **Display & Human Interface** | `MLD_IGZO_OLED_Stack`, `Sapphire_Silica_Display_Glass`, `PBT_Obsidian_Keycap`, `SodaLime_GENERIC`, `Shielded_IO_Module`, `Acoustic_Polymer_Chamber` | **`416.8 g`** (`304.3 g` OLED + glass; `112.5 g` keyboard/trackpad/speakers/I/O) | **`~300 g`** (display/glass) | included above |
| **Total Assembled Mass** | All 183 parts (`0` unweighed, `0` inverted) | **`1.861 kg`** | **`~1.6 – 1.7 kg`** | **`~\$41 – \$75`** |

---

## 4. CAD Project Structure & Usage

```text
dna-synthesized-laptop/
  DESIGN.md                     # This engineering specification
  src/
    spec.py                     # Single source of truth: dimensions, datums & custom PBR materials
    chassis.py                  # Lower unibody, removable bottom cover, sapphire window, feet & titanium hinge lugs
    unchip_core.py              # Standalone hero model of 24x20 mm 3D CNT Unchip, interposer, thermal bus & flex harness
    battery_and_ribs.py         # Structural graphene rib skeleton & 6 Nano-Silicon battery bays
    human_interface.py          # 78-key ANSI keyboard, biometric key, Force-Touch trackpad, speakers & I/O modules
    display_lid.py              # 16" MLD-OLED lid, flush 24K-gold DNA-helix emblem, glass, gasket & clutch barrel
    laptop_assembly.py          # Root articulated assembly (RevoluteJoint, states, open_close, exploded_reveal)
  checks/
    verify_laptop.py            # Automated geometry, clearance, mass & multi-pose interference check suite
```

### Rebuild & Verify Commands

```bash
# Build root articulated laptop (updates live CAD Viewer)
cad run src/laptop_assembly.py

# Build standalone close-up of the postage-stamp 3D CNT/NRAM Unchip core
cad run src/unchip_core.py

# Run full automated verification (envelope, clearances, mass, zero interference across all poses)
cad run checks/verify_laptop.py

# Export deliverables on demand (STEP for CAD exchange, GLB with open_close + exploded_reveal animations)
cad model export 725e036a-6c35-5504-b7fa-57c349564f15 STEP/dna_laptop.step GLB/dna_laptop.glb
```
