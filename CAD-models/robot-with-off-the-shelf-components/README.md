# Forge-H1 — Hybrid CNC Plasma, Carbon Fiber Tube & T-Slot Humanoid Robot

**Forge-H1** is a full-scale (**1,615 mm tall, 25-DOF, 44.05 kg**) open-shop bipedal humanoid robot engineered specifically for garage and makerspace fabrication using:

1. **Flat CNC Plasma-Cut Structural Metal Plates** (100% flat 2D profiles — **zero press brake required** — nested to cut directly on a **JD's Garage XL CNC Plasma Table** with a 55A–65A blowback plasma cutter such as a Lotos LTP5500D or PrimeWeld Cut 60).
2. **Off-the-Shelf Carbon Fiber Structural Tubes Bonded into CNC-Machined & 3D-Printed Lugs** (square & round roll-wrapped CFRP tubes forming ultra-stiff, lightweight limb bones — all 10 limb tubes weigh just **566 g** combined).
3. **Off-the-Shelf 4040 & 2040 T-Slot Aluminum Extrusions** (modular internal torso spine, pelvis structural core, electronics/battery mounting tracks, and a companion rolling 4040 gantry assembly/calibration test stand).
4. **Off-the-Shelf Quasi-Direct-Drive (QDD) Planetary BLDC Actuators** (3 standard pancake sizes across all 25 revolute joints, with symmetric double-shear plasma clevises on every high-load pitch/roll joint).

---

## Key Specifications

| Specification | Value |
| --- | --- |
| Standing Height | `1,615 mm` (5'3.5", sole resting at `Z = 0.0 mm`) |
| Overall Envelope (Standing) | `580 mm (W) × 261 mm (D) × 1,615 mm (H)` |
| Total Computed Mass (from CAD solids & densities) | **`44.05 kg`** (259 parts across 26 rigid links) |
| Actuated Degrees of Freedom | **25 DOF** (2×6 leg, 1 waist, 2×5 arm, 2 neck) |
| Hip Stance / Shoulder Span | `230 mm` (`±115 mm`) / `496 mm` (`±248 mm`) |
| Leg Segment Lengths | Thigh `383 mm` (hip `855` → knee `472`), Shin `352 mm` (knee `472` → ankle pitch `120`), Foot `120 mm` |
| Arm Segment Lengths | Upper arm `310 mm`, Forearm `260 mm`, Utility hand `113 mm` |
| Plasma Cut Stock Sheets (Robot) | 1× `48" × 48"` **3.0 mm (11 ga) A36 Mild Steel** (89 plates) + 1× `24" × 48"` **6.0 mm (1/4") 6061-T6 Aluminum** (27 plates) |
| Plasma Cut Stock Sheet (Test Stand) | 1× `700 × 420 mm` **6.0 mm A36 Mild Steel** (5 gussets & hoist tab) |

---

## Hybrid Fabrication Architecture & Material Color Key

Every fabrication process is color-coded consistently in the 3D CAD viewer:

| Process / Subsystem | Material & Finish | Parts | Mass | Role in Forge-H1 |
| --- | --- | ---: | ---: | --- |
| **CNC Plasma Sheet** | 3.0 mm (11 ga) A36 Mild Steel (gunmetal powder coat `#343A42`) | 89 | 13.41 kg | Pelvis box, chest exo-ribs, sternum louver guard, battery cradle, hip yaw/roll clevises, ankle gimbal, foot soles/arch ribs, shoulder/elbow/wrist clevises, hands, faceted head exo-frame |
| **CNC Plasma Plate** | 6.0 mm 6061-T6 Aluminum (satin bead-blasted `#BFC7CE`) | 27 | 4.00 kg | Lower/mid/upper torso bulkheads, shoulder cantilever gantries & V-braces, double-shear hip & knee cheek plates |
| **T-Slot Extrusions** | 4040 & 2040 6063-T5 Aluminum (clear anodized `#D8DFE6`) | 9 | 3.87 kg | Dual 400 mm vertical 4040 torso spine columns, 4× horizontal 2040 electronics/battery rails, pelvis 4040 core + front/rear 2040 rails |
| **Carbon Fiber Tubes** | 3K Roll-Wrapped CFRP (`#1C1F24`) | 10 | 0.57 kg | 2× `40×40×3 mm` square femurs (`214 mm`), 2× `Ø36×2 mm` round tibias (`199 mm`), 2× `Ø28×2 mm` round humerus (`144 mm`), 4× `Ø16×1.5 mm` twin parallel forearms (`134 mm`) |
| **CNC-Machined Lugs** | 6061-T6 Aluminum (cobalt anodized `#3B6B9B`) | 8 | 1.60 kg | High-load femur square-socket & tibia round-socket bonded lugs (`0.15 mm` radial epoxy bondline, cross-port adhesive windows, stepped cheek-mating tangs) |
| **3D-Printed Lugs** | FDM PETG-CF / PA-CF (signal copper-orange `#C85E28`) | 9 | 0.68 kg | Support-free (`0 mm²` overhangs < 45°) humerus & dual-bore forearm tube lugs + head sensor visor bezel |
| **QDD Actuators** | 25× Planetary BLDC (`QDD-100`, `QDD-76`, `QDD-56`) | 92 | 10.47 kg | 4× 120 Nm leg pitch, 11× 60 Nm hip/waist/shoulder/ankle, 10× 22 Nm arm/wrist/ankle-roll/neck |
| **Power & Avionics** | 48V Li-Ion pack, Compute (Orin class), PDB, Stereo Camera | 15 | 9.45 kg | Quick-swap rear battery, front dual-deck PDB + compute, stereo depth camera + cyan LED bar, rubber sole/grip pads |

---

## Off-the-Shelf Cut Lists (T-Slot Extrusions & Carbon Fiber Tubes)

### T-Slot Aluminum Extrusions (6063-T5)

| Location | Profile | Length (mm) | Qty |
| --- | --- | ---: | ---: |
| Torso vertical spine columns | 4040 (8-series) | 400.0 | 2 |
| Pelvis central core beam | 4040 (8-series) | 140.0 | 1 |
| Pelvis front & rear rails | 2040 (6-series) | 310.0 | 2 |
| Torso front & rear electronics/battery rails | 2040 (6-series) | 170.0 | 4 |
| *Test stand base runners* | *4040 (8-series)* | *770.0* | *2* |
| *Test stand main gantry columns* | *4040 (8-series)* | *1,750.0* | *2* |
| *Test stand overhead beam & rear PSU rail* | *4040 (8-series)* | *900.0* | *2* |
| *Test stand rear base crossbar* | *4040 (8-series)* | *820.0* | *1* |
| *Test stand rear PSU posts* | *4040 (8-series)* | *810.0* | *2* |
| *Test stand side tie-bars* | *4040 (8-series)* | *210.0* | *2* |

### Carbon Fiber Tubes (3K Roll-Wrapped CFRP)

| Limb Segment | Cross-Section | Cut Length (mm) | Qty | Bonded Lug Process |
| --- | --- | ---: | ---: | --- |
| Femurs (Thighs) | `40 × 40 mm` square, `3.0 mm` wall, `R4` corners | 214.0 | 2 | CNC-machined 6061-T6 aluminum (`40.3 mm` socket, `0.15 mm` radial epoxy gap) |
| Tibias (Shins) | `Ø36 mm` OD × `Ø32 mm` ID (`2.0 mm` wall) | 199.0 | 2 | CNC-machined 6061-T6 aluminum (`Ø36.3 mm` bore) |
| Humerus (Upper Arms) | `Ø28 mm` OD × `Ø24 mm` ID (`2.0 mm` wall) | 144.0 | 2 | FDM 3D-printed PETG-CF / PA-CF (`Ø28.3 mm` bore) |
| Forearms (Twin Truss) | `Ø16 mm` OD × `Ø13 mm` ID (`1.5 mm` wall) | 134.0 | 4 | FDM 3D-printed PETG-CF / PA-CF dual-bore (`Ø16.3 mm` bores, `40 mm` pitch) |

> **Bonding Practice:** Scuff tube bonding zones with 180–220 grit abrasive, degrease with acetone/IPA, bond with toughened 2-part structural epoxy (e.g., 3M DP420 / DP460 or Loctite EA 9460), and verify full adhesive squeeze-out through each lug's side inspection ports.

---

## CNC Plasma Cutting Guide (JD's Garage XL Table)

All nested DXF cut sheets are generated directly from the 3D B-rep faces at **1:1 nominal dimensions in millimetres** (`$INSUNITS = 4`, **no pre-applied kerf offset** — enable standard inside/outside kerf compensation in SheetCAM, Fusion CAM, or FireControl):

- [`DXF/forge_h1_plasma_3mm_a36_steel.dxf`](DXF/forge_h1_plasma_3mm_a36_steel.dxf) — **89 plates**, `1219 × 1219 mm` (`48" × 48"`) 3.0 mm (11 ga) A36 mild steel
- [`DXF/forge_h1_plasma_6mm_6061_alu.dxf`](DXF/forge_h1_plasma_6mm_6061_alu.dxf) — **27 plates**, `1219 × 610 mm` (`48" × 24"`) 6.0 mm (1/4") 6061-T6 aluminum
- [`DXF/forge_h1_test_stand_6mm_steel.dxf`](DXF/forge_h1_test_stand_6mm_steel.dxf) — **5 plates**, `700 × 420 mm` 6.0 mm A36 mild steel (test stand gussets & hoist tab)

**Layers:**
- `CUT`: All closed outside perimeters, lightening cutouts, and mounting bores (`14 mm` part-to-part nesting gap).
- `REF`: Stock sheet boundary outline (non-cut reference rectangle).

**Shop Fabrication Tips:**
- Design kerf budget: **`1.6 mm`** (typical 55A–65A fine/standard plasma consumables).
- For precision actuator M6 bolt circles (`Ø6.6 mm` holes near large stator clearance bores), either cut with fine-cut consumables at reduced hole feedrate (~60% rule) or switch those small circles to plasma center-mark/pierce dimples and drill cleanly to `6.6 mm` on a drill press.

---

## Project Layout & Rebuilding

```text
├── src/
│   ├── lib/
│   │   ├── specs.py          # Master coordinates, stock thicknesses, tube & actuator specs
│   │   ├── materials.py      # Consistent bd_materials & PBR looks per fabrication process
│   │   ├── extrusions.py     # True-profile 4040 & 2040 T-slot extrusions
│   │   ├── tubes.py          # Square/round CF tubes + CNC-machined & 3D-printed lugs
│   │   ├── actuators.py      # QDD-100 / QDD-76 / QDD-56 stators & double-shear output hubs
│   │   └── plasma_plate.py   # Flat plasma-cut cheek plates & XY topology extractor
│   ├── parts_dfm.py          # Standalone per-process DFM verification parts
│   ├── pelvis.py             # Pelvis T-slot + 3 mm steel box assembly
│   ├── leg.py                # 6-DOF leg links (hip yaw/roll/pitch, knee, ankle gimbal, foot)
│   ├── torso.py              # Dual 4040 spine, bulkheads, chest ribs, battery & compute
│   ├── arm.py                # 5-DOF arm links (shoulder yoke, humerus, twin forearm, hand)
│   ├── head.py               # 2-DOF neck + faceted plasma skull + stereo camera visor
│   ├── test_stand.py         # Modular 4040 T-slot rolling gantry test stand
│   ├── humanoid.py           # Master articulated 25-DOF `forge_h1` & `forge_h1_on_stand`
│   ├── cut_sheets.py         # Nested 2D CNC plasma cut sheet models
│   └── exports.py            # Regenerates all DXF cut sheets into `DXF/`
└── DXF/                      # Verified CNC plasma cut files
```

### Commands

```bash
# Build & open full articulated humanoid + test stand in the CAD Viewer
cad run src/humanoid.py

# Build standalone DFM archetype parts
cad run src/parts_dfm.py

# Regenerate all nested CNC plasma DXF cut sheets
cad run src/exports.py
```
