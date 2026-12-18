# PLASMA-XL 4×8 — All-Plasma-Cut CNC Plasma Table
## Complete Bill of Materials (BOM) & Fabrication Guide

Every structural metal component of the **PLASMA-XL 4×8** (219 plates total across 58 unique 2D profiles) is cut strictly from flat mild steel plate on a 2D CNC plasma cutting machine using **two standard gauges only** (`5 mm` / 3/16" structural and `3 mm` / 11 ga water table, slats, and trays).

- **Zero structural steel tubing** — replaced by interlocking tab-and-slot closed torsion boxes & finger-joint box-column legs.
- **Zero aluminum extrusions** — zero proprietary linear rails or V-extrusions.
- **Zero press-brake bends** — 100% flat plates (0 bends verified across all 219 parts).
- **Zero 3D-printed structural parts** — all carriages, motor mounts, idler brackets, belt anchors, and floating torch head are 5 mm steel.
- **Rolled-Face Linear Guideways** — every `608-2RS` bearing rolls strictly on factory-rolled flat steel plate faces (never on plasma-cut bevel edges).

---

## 1. Machine Specifications

| Specification | Value |
| --- | --- |
| Effective Cutting Envelope (X × Y × Z) | **1250 × 2440 × 120 mm** (full 4' × 8' sheet capacity, 100% over slats & water pan) |
| Floating Torch Head IHS Touch-Off Travel | **+20 mm** vertical float |
| Overall Machine Footprint (X × Y × Z) | **2094 × 2930 × 1321 mm** (including outboard motors & operator console) |
| Workpiece Bed Elevation (`Z_BED`) | **860.0 mm** above floor (27 replaceable 3 mm slats on 100 mm pitch) |
| Gantry Bridge Clearance Above Bed | **115.0 mm** under X-carriage (`Z = 975 mm`) |
| Total Structural Steel Mass | **537 kg** (219 flat plasma-cut mild steel plates) |
| Total Machine Mass (with COTS hardware) | **543 kg** (dry, empty water pan) |
| Nominal Tab-and-Slot Clearance | **0.2 mm** total (`0.1 mm` per side) for hot-rolled plate tolerance & easy assembly |
| Plasma DFM Qualification | Verified at **1.5 mm kerf**, **0 errors, 0 warnings** across all 219 3D plates & all 6 DXF sheets |

---

## 2. Raw Steel Plate Stock Required

All 219 structural plates nest onto **6 standard 5' × 10' (1524 × 3048 mm) mild steel sheets** (14 mm inter-part web spacing, 15 mm edge margin, 1:1 finished dimensions — apply nozzle kerf compensation in CAM such as SheetCam / Fusion 360 / FireControl):

| Sheet DXF File | Gauge / Grade | Sheet Size | Nested Parts | Closed Contours | Contents Summary |
| --- | --- | --- | ---: | ---: | --- |
| [`DXF/sheet_5mm_01.dxf`](DXF/sheet_5mm_01.dxf) | **5 mm (3/16")** A36 / HRPO Mild Steel | 1524 × 3048 mm | 80 | 462 | Y-rail top/bot/mid/web plates, X-beam plates, Y-carriage cheeks, X-carriage cheeks, Z-spine, feet, gussets, console |
| [`DXF/sheet_5mm_02.dxf`](DXF/sheet_5mm_02.dxf) | **5 mm (3/16")** A36 / HRPO Mild Steel | 1524 × 3048 mm | 68 | 491 | Cross-beams, tie beams, box-column leg plates, leg diaphragms, rail bulkheads, Z-carriage & torch clamps |
| [`DXF/sheet_5mm_03.dxf`](DXF/sheet_5mm_03.dxf) | **5 mm (3/16")** A36 / HRPO Mild Steel | 1524 × 3048 mm | 28 | 154 | Remaining Y-rail neck webs, leg sides, Y-rail bulkheads, knee gussets, riser webs |
| [`DXF/sheet_3mm_01.dxf`](DXF/sheet_3mm_01.dxf) | **3 mm (11 ga)** A36 Mild Steel | 1524 × 3048 mm | 1 | 6 | One-piece seamless watertight water pan floor (`2666 × 1486 mm`) |
| [`DXF/sheet_3mm_02.dxf`](DXF/sheet_3mm_02.dxf) | **3 mm (11 ga)** A36 Mild Steel | 1524 × 3048 mm | 25 | 80 | Water pan walls, splash shields, Y/X cable tray floors & walls, first batch of sacrificial slats |
| [`DXF/sheet_3mm_03.dxf`](DXF/sheet_3mm_03.dxf) | **3 mm (11 ga)** A36 Mild Steel | 1524 × 3048 mm | 17 | 29 | 3 slat comb retainer bars + remaining sacrificial cutting slats |
| **Total** | **2 Standard Gauges** | **6 Sheets** | **219** | **1,222** | **100% of structural metal components** |

---

## 3. Structural Plate Manifest (58 Unique Profiles, 219 Plates)

### 5 mm (3/16") Mild Steel Structural Plates — 48 Unique Profiles, 176 Plates

| Subsystem | Part Model Name | Qty | Nominal Size (mm) | Notes |
| --- | --- | ---: | --- | --- |
| **Base Frame & Legs** | `foot_plate` | 6 | 140 × 140 | 4 × M10 leveling/anchor holes + 4 leg sockets |
| | `leg_side_wide` | 12 | 80 × 755 | Finger-joint interlocking box column (2 per leg) |
| | `leg_side_narrow` | 12 | 80 × 760 | Complementary finger-joint faces (2 per leg) |
| | `leg_diaphragm` | 12 | 80 × 80 | Internal leg stiffeners (2 per leg) |
| | `tie_beam_long_web` | 4 | 1250 × 75 | Lower perimeter longitudinal web |
| | `tie_beam_long_flange` | 4 | 1240 × 60 | Lower perimeter longitudinal top flange |
| | `tie_beam_cross_web` | 3 | 1580 × 75 | Lower transverse shelf beam web |
| | `tie_beam_cross_flange` | 3 | 1570 × 60 | Lower transverse shelf beam flange |
| | `cross_beam_leg` | 3 | 1580 × 80 | Water-pan support beams at leg stations |
| | `cross_beam_mid` | 4 | 1710 × 85 | Intermediate water-pan support beams (tab into Y-rails) |
| | `knee_gusset` | 14 | 145 × 145 | 6 inboard transverse + 8 longitudinal Y-rail gussets |
| | `y_cable_tray_bracket` | 3 | 110 × 90 | Left-side Y drag-chain support brackets |
| | `console_arm_plate` | 2 | 250 × 130 | 45° beveled front-left operator console arms |
| | `console_face_plate` | 1 | 260 × 160 | E-stop, power switch, THC/controller cutout |
| **Twin Y-Rail Boxes** | `y_rail_bot_plate` | 2 | 2920 × 86 | Torsion box bottom deck |
| | `y_rail_box_web` | 4 | 2920 × 95 | Lower torsion box webs with lightening cutouts |
| | `y_rail_box_bulkhead` | 22 | 85 × 70 | Internal closed-cell torsion box diaphragms (11/rail) |
| | `y_rail_mid_plate` | 2 | 2920 × 86 | Mid deck joining lower box to upper roller neck |
| | `y_rail_neck_web` | 4 | 2920 × 50 | Smooth rolled vertical side-guide tracks |
| | `y_rail_top_flange` | 2 | 2920 × 104 | Smooth rolled top & underside guideway flange |
| | `y_rail_end_cap` | 4 | 146 × 120 | T-profile hard stop + outboard belt tensioner ear |
| **Water Table Boss** | `drain_flange_boss` | 1 | 90 × 90 | Front-right drain port reinforcement flange (Ø38 bore) |
| **Gantry & Carriages** | `y_car_outboard_cheek` | 2 | 380 × 340 | Swept-back gantry riser + NEMA 23 Y-motor mount (flip 1 for left) |
| | `y_car_inboard_cheek` | 2 | 340 × 160 | Inboard roller cheek & X-beam support pier (flip 1 for left) |
| | `y_car_side_shelf` | 4 | 200 × 42 | Side lateral-guide roller shelves (2/carriage) |
| | `y_car_top_bridge` | 2 | 320 × 126 | Upper carriage bridge cap |
| | `y_car_riser_web` | 4 | 126 × 98 | Closed-box gantry riser pedestal webs |
| | `x_beam_bot_plate` | 1 | 1776 × 140 | X-gantry rolled underside roller track |
| | `x_beam_top_plate` | 1 | 1776 × 140 | X-gantry rolled top roller track |
| | `x_beam_web` | 2 | 1776 × 120 | X-gantry webs (unbroken lower thrust-roller track) |
| | `x_beam_bulkhead` | 8 | 110 × 80 | Internal X-gantry torsion box diaphragms |
| | `x_belt_anchor_bracket` | 2 | 58 × 30 | Rear X-belt clamp & tensioner ears |
| | `x_cable_tray_bracket` | 2 | 150 × 80 | Rear X drag-chain cantilever brackets |
| | `x_car_front_plate` | 1 | 220 × 200 | X-carriage front plate with 4 Z-spine slots |
| | `x_car_rear_plate` | 1 | 220 × 200 | X-carriage rear plate with NEMA 23 X-motor mount |
| | `x_car_tie_plate` | 2 | 220 × 160 | Top & bottom X-carriage tie plates |
| | `x_car_thrust_shelf` | 2 | 190 × 39 | Front & rear X-thrust roller shelves |
| **Z-Axis & Floating Head** | `z_spine_web` | 2 | 280 × 50 | Z-spine rolled vertical side-guide tracks |
| | `z_spine_rail_plate` | 1 | 280 × 130 | Z-spine rolled front/back track + leadscrew slot |
| | `z_spine_motor_plate` | 1 | 86 × 70 | Top NEMA 23 Z-axis motor mount shelf |
| | `z_spine_bot_plate` | 1 | 86 × 52 | Bottom Z-leadscrew bearing anchor plate |
| | `z_car_side_cheek` | 2 | 140 × 72 | Z-carriage roller side cheeks |
| | `z_car_front_plate` | 1 | 166 × 140 | Z-carriage front plate uniting cheeks & float guides |
| | `z_car_nut_plate` | 1 | 110 × 72 | T-shaped leadscrew nut carrier passing through spine slot |
| | `z_car_side_roller_bracket` | 2 | 56 × 40 | Z lateral-guide roller brackets |
| | `z_float_guide_cheek` | 2 | 120 × 19 | Floating-head stand-off guide cheeks |
| | `float_back_plate` | 1 | 130 × 110 | Slotted IHS floating torch carriage plate (+20 mm travel) |
| | `torch_clamp_plate` | 2 | 80 × 68 | Twin Ø35.2 mm split-ring machine plasma torch clamps |

### 3 mm (11 ga) Mild Steel Water Table, Slats & Trays — 10 Unique Profiles, 43 Plates

| Subsystem | Part Model Name | Qty | Nominal Size (mm) | Notes |
| --- | --- | ---: | --- | --- |
| **Water Table & Slats** | `water_pan_bottom` | 1 | 2666 × 1486 | Seamless floor with perimeter weld tabs & Ø38 drain |
| | `water_pan_wall_lr` | 2 | 2666 × 105 | Left/right perimeter walls (external fillet weld seam) |
| | `water_pan_wall_fb` | 2 | 1486 × 105 | Front/rear perimeter walls (interlocking corners) |
| | `slat_comb_bar` | 3 | 2656 × 59 | Drop-in 27-slot slat retainers (100 mm pitch) |
| | `sacrificial_slat` | 27 | 1410 × 75 | Replaceable consumable support slats (top at Z = 860 mm) |
| | `splash_shield` | 2 | 2660 × 105 | Outboard spark & water shields protecting Y-rails |
| **Cable Drag-Chain Trays** | `y_cable_tray_floor` | 1 | 2640 × 90 | Left Y-axis drag-chain support floor |
| | `y_cable_tray_wall` | 2 | 2640 × 48 | Y-axis tray side lips |
| | `x_cable_tray_floor` | 1 | 1766 × 70 | Rear X-axis drag-chain support floor |
| | `x_cable_tray_wall` | 2 | 1766 × 38 | X-axis tray side lips |

---

## 4. Non-Structural COTS Motion, Drive & Electrical Hardware

| Category | Component | Qty | Specification |
| --- | --- | ---: | --- |
| **Stepper Motors** | NEMA 23 High-Torque Steppers | 4 | 2.8–3.0 Nm (Dual auto-squaring Y, X, Z), 6.35 mm shaft |
| **Linear Rollers & Idlers** | `608-2RS` Sealed Ball Bearings | 52 | 22 mm OD × 8 mm ID × 7 mm W (24 Y-car, 4 Y-idler, 12 X-car, 2 X-idler, 10 Z-car) |
| **Belt Drives (X & Y)** | HTD-5M Steel-Core Timing Belt | ~8 m | 15 mm wide (2× ~3.1 m Y-axis runs + 1× ~1.7 m X-axis run) |
| | 20T HTD-5M Pulleys (6.35 mm bore) | 3 | 15 mm belt width, flanged aluminum (2× Y, 1× X) |
| **Z-Axis Leadscrew** | Tr12×4 (or Tr12×8) Leadscrew + Nut | 1 | 265 mm stainless screw + bronze flange nut + 6.35→12 mm flexible coupler + lower bearing |
| **Plasma Cutter & Torch** | Blowback-Start Plasma Cutter + Machine Torch | 1 | Low-frequency / non-HF start (e.g. Hypertherm Powermax45 XP / 65 w/ Ø35 mm machine torch) |
| **Controls & Sensing** | CNC Motion Controller + Drivers + THC | 1 | FluidNC / LinuxCNC / Mach3/4 + 4× DM556 drivers + Proma/JD's Garage THC + 48V PSU + inductive homing & IHS microswitch |
| **Fasteners** | M8, M10, M5 Grade 8.8 Hardware | Assorted | M8 shoulder/hex axles + shim washers for rollers; M5×20 for NEMA 23; M10 leveling feet; M8 belt clamps |

---

## 5. Fabrication & Assembly Notes

1. **Plasma CAM Setup:** All DXFs are drawn at **1:1 nominal dimensions in millimetres** (`$INSUNITS = 4`). Enable inside/outside kerf compensation in CAM for your specific plasma consumable set (45A fine-cut or standard nozzle, ~1.2–1.5 mm kerf). Do **not** cut the `REFERENCE` layer (stock plate border).
2. **Keep Rolled Rail Faces Clean:** Clean mill scale lightly with a Scotch-Brite pad (do NOT grind flat faces unevenly) on the rolling guide surfaces: `y_rail_top_flange`, `y_rail_neck_web`, `x_beam_top_plate`, `x_beam_bot_plate`, `x_beam_web`, `z_spine_rail_plate`, and `z_spine_web`.
3. **Weld Sequencing (Distortion Control):**
   - Assemble each torsion box (`y_rail_*`, `x_beam_*`, legs) dry using its interlocking tabs, clamp straight on a flat welding table, and **stitch-weld alternating opposite sides** (25 mm welds on 150 mm pitch) to eliminate thermal bowing.
   - Seal-weld the 5-plate `water_pan_*` along the external tab-and-notch corner seams with continuous MIG/TIG passes, then leak-test with water before dropping in the 3 `slat_comb_bar`s and 27 `sacrificial_slat`s.
4. **Preload Adjustment:** Use M8 thin shim washers (`1.5–2.0 mm`) on side-guide rollers and light filing/eccentric bushings on bottom anti-lift rollers so every carriage glides smoothly with zero play across all three orthogonal rolled faces.
