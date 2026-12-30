# Self-Propelled Modular Transporter

[Self-Propelled Modular Transporter - CAD Model](../../../../../../CAD-models/self-propelled-modular-transporter) (generated with [text-to-cad](ideas/techstack/text-to-cad/text-to-cad.md))

[Self-Propelled Modular Transporter - CAD Model - Screenshots](../../../../../../CAD-models/self-propelled-modular-transporter/tmp)

A parametric, articulated 3D CAD system for a Starbase Starship Self-Propelled Modular Transporter (SPMT) supporting Super Heavy Boosters, fully stacked vehicles, and upper-stage Starship vertical rollouts.

## CAD Viewer Links

Open any of the three master configurations in the CAD Viewer to inspect geometry, trigger named mechanism poses, drag live sliders (`hydraulic_lift`, `parking_legs`, `hold_down_clamps`, and all 48 steering bogies), or play the rollout motion sequences:

- **Super Heavy Booster & Full-Stack Configuration** (`starship_spmt_booster`, 1,820 parts · 20,968 × 13,640 × 7,152 mm · 74 joints · 1 rollout sequence): [...]()
- **Upper-Stage Starship Configuration** (`starship_spmt_ship`, 1,837 parts · 20,968 × 13,640 × 8,220 mm · 74 joints · 1 rollout sequence, fitted with the removable 6-point Ship Aft-Skirt Adapter Ring): [...]()
- **Bare 96-Wheel Scheuerle SPMT Open-Compound** (`spmt_open_compound`, 1,712 parts · 20,968 × 12,030 × 3,120 mm · 49 joints · 1 maneuver sequence): [...]()

## Architecture & Key Design Features

- **Twin-Train Open-Compound Scheuerle SPMT Chassis**: Four 6-axle Scheuerle-class modules (`8,400 × 2,430 mm` each, `1,400 mm` axle pitch, 1,450 mm track width) arranged as two parallel 12-axle trains at `Y = ±4,800 mm` (`12,030 mm` outer track width, `7,170 mm` open central Raptor engine pit). That provides **24 axle lines / 48 dual-wheel pendulum bogies / 96 `355/65-15` tires** (rated `1,152–1,440 t` gross capacity for Super Heavy Boosters and dry Full Stacks).
- **Twin Scheuerle Z390 Power Pack Units (PPUs)**: Two forward-mounted (`+X`) diesel-hydraulic PPUs with hollow acoustic canopies, metallic radiator cores behind front/side cooling louvers, operator control cabinets with E-stops, bent stainless exhaust stacks, roof hydraulic expansion tanks, amber strobe beacons, and yellow safety bumpers.
- **Open-Compound Tie-Beams & Ballast**: Front and rear welded spacer cross-beams with hydraulic/CAN synchronization trays, hardwood load-spreading bolster mats, and four 3-slab cast-steel counterweight ballast stacks (`~120` t total low-CG wind stabilization ballast).
- **SpaceX OLM-Replica Booster / Full-Stack Transport Stand**: Hollow welded box-girder skids, eight hollow primary columns with diagonal truss bracing, an `11,000 mm OD × 8,800 mm ID` hollow annular ring (`Z = 6,360 mm`) with 20 articulated OLM-style hold-down clamps (engaging at `R = 4,409 mm` and retracting `50°` to `R = 4,584 mm`, >80 mm outside the `9,000 mm` vehicle skin), 4 corner telescoping hydraulic outrigger parking legs mounted outboard of the SPMT tracks (`Y = ±6,450 mm`) so the SPMTs can drive underneath, a 360° perimeter catwalk with safety-yellow handrails and rear caged access ladder, and twin 6-bottle brushed-stainless GN2 ullage pressurization racks.
- **Removable Upper-Stage Starship Adapter**: Elevated hollow box ring sitting on 10 spacer legs positioned cleanly in the gaps between the 20 booster hold-down clamps (`42.9 mm` clearance even with booster clamps fully open at `50°`), carrying 6 TPS-safe neoprene-padded aft-skirt clamp pedestals with wide `±42°` clear bays at `±90°` for the Ship's aft flaps.
- **Articulated Kinematics**: All 96 tires remain planted at `Z = 0.0 mm` across all hydraulic suspension heights (`-300` to `+300 mm`, deck `1,200–1,800 mm`) and all 4 steering modes (`highway_rollout`, `crab_diagonal_45`, `transverse_bay_entry_90`, `carousel_spin`), plus coupled `parking_legs` (`-900` to `0 mm`) and `hold_down_clamps` (`0` to `50°`) controls and `starbase_rollout_cycle` / `ship_rollout_cycle` sequences.

## Files Created

- [specs.py](../../../../../../CAD-models/self-propelled-modular-transporter/src/lib/specs.py) — Master dimensions, axle/bogie coordinates, and carousel steering geometry
- [materials.py](../../../../../../CAD-models/self-propelled-modular-transporter/src/lib/materials.py) — Physical steel, rubber, hardwood, stainless, neoprene, and coated PBR finishes
- [bogie.py](../../../../../../CAD-models/self-propelled-modular-transporter/src/bogie.py) — `bogie_axle_assembly`, `suspension_piston_rod`, and standalone `wheel_bogie`
- [spmt_module.py](../../../../../../CAD-models/self-propelled-modular-transporter/src/spmt_module.py) — `spmt_6axle_module chassis`, spine keel, hollow suspension barrels, and recessed markers
- [ppu.py](../../../../../../CAD-models/self-propelled-modular-transporter/src/ppu.py) — ppu_z390 diesel-hydraulic power pack unit
- [compound_hardware.py](../../../../../../CAD-models/self-propelled-modular-transporter/src/compound_hardware.py) — `open_compound_crossbeam`, `counterweight_ballast_stack`, `bolster_mat_beam`
- [transport_stand.py](../../../../../../CAD-models/self-propelled-modular-transporter/src/transport_stand.py) — `booster_transport_stand`, `hold_down_clamp_arm`, `outrigger_leg_ram`
- [ship_adapter.py](../../../../../../CAD-models/self-propelled-modular-transporter/src/ship_adapter.py) — `ship_transport_adapter` removable upper-stage Starship adapter ring
- [starship_spmt.py](../../../../../../CAD-models/self-propelled-modular-transporter/src/starship_spmt.py) — Master articulated configurations (`starship_spmt_booster`, `starship_spmt_ship`, `spmt_open_compound`)
- [.gitignore](../../../../../../CAD-models/self-propelled-modular-transporter/.gitignore) — Standard CAD export/scratch exclusions

## Verification & Checks

- Exact Multi-Pose Interference (`cad model interference`):
  - `starship_spmt_booster`: **OK** (0 overlaps across 13 poses — as-built, all 8 mechanism states, and 4 mid-motion sequence samples of starbase_rollout_cycle; 46,197 box pairs evaluated).
  - `starship_spmt_ship`: **OK** (0 overlaps across 8 poses; 29,392 box pairs evaluated).
  - `spmt_open_compound`: **OK** (0 overlaps across 7 poses; 22,506 box pairs evaluated).
- **Geometric & Kinematic Check Script** ([verify_spmt.py](../../../../../../CAD-models/self-propelled-modular-transporter/tmp/verify_spmt.py)): Passed all assertions — 96 tires planted at `Z = 0.000 mm`, bare outer track width `12,030.0 mm`, deck lift `1,200 / 1,500 / 1,800 mm`, all 4 outrigger footpads flush at `Z = 0.0 mm` in both `parked_on_outriggers` and `lowered_deck_disengage`, clamp inner radius `4,409.0 mm` (clamped) vs `4,584.4 mm` (open), `111.02 mm` tire-to-spine clearance in 45° crab steer, and `42.92 mm` clearance between the Ship Adapter and open booster clamps.
- **Mass & Solid Validity** (`cad model inspect`): Zero inverted solids across all assemblies. Computed material masses: `spmt_open_compound` ≈ `313.7 t` (including `~120 t` ballast and twin PPUs), `starship_spmt_booster` ≈ `524.2 t`, `ship_transport_adapter` ≈ `40.2 t`, `starship_spmt_ship` ≈ `564.4 t`.
- **Visual Snapshot Review**: Reviewed front/rear/underside views, studio previews, and posed states (`clamps_open_loading`, `carousel_spin`, `high_lift_clearance`, `lowered_deck_disengage`, `crab_diagonal_45`), confirming geometry, alignment, and finishes.

## Assumptions & Scope Not Checked

- **Assumptions**: Modeled around standard TII Scheuerle Gen 4 6-axle SPMT datasheet geometry (`2,430 mm` width, `1,400 mm` axle pitch, `1,450 mm` track, `1,500 ± 300 mm` deck height, `±130°` steer) in a twin-train 24-axle open-compound layout matching SpaceX Starbase Highway 4 vertical rollouts. Structural box-section wall thicknesses (`36–58 mm` steel plates) and `28 mm` PPU shell thicknesses are nominal engineering estimates.
- **Not checked**: Continuous motion paths between the sampled sequence timestamps (`@1.0`, `@5.0`, `@9.0`, `@11.0`), structural stress/deflection under wind and full-stack payload loads (available via the FEA workflow if you'd like to run a static stress study), flexible hydraulic hose routing, and manufacturing DFM checks (no fabrication process was specified).

Let me know if you'd like to export STEP/GLB/STL deliverables, run an FEA stress check on the transport stand under a full-stack load, or add a Starship/Super Heavy reference vehicle mounted on the stand.

booster_hero_final
![](../../../../../../CAD-models/self-propelled-modular-transporter/tmp/booster_hero_final.png)

booster_hero_front
![](../../../../../../CAD-models/self-propelled-modular-transporter/tmp/booster_hero_front.png)

ship_hero_front
![](../../../../../../CAD-models/self-propelled-modular-transporter/tmp/ship_hero_front.png)

ship_hero_v2
![](../../../../../../CAD-models/self-propelled-modular-transporter/tmp/ship_hero_v2.png)

bare_spmt_crab45
![](../../../../../../CAD-models/self-propelled-modular-transporter/tmp/bare_spmt_crab45.png)

booster_carousel
![](../../../../../../CAD-models/self-propelled-modular-transporter/tmp/booster_carousel.png)

booster_clamps_open
![](../../../../../../CAD-models/self-propelled-modular-transporter/tmp/booster_clamps_open.png)

booster_clamps_open_v2
![](../../../../../../CAD-models/self-propelled-modular-transporter/tmp/booster_clamps_open_v2.png)

booster_high_lift
![](../../../../../../CAD-models/self-propelled-modular-transporter/tmp/booster_high_lift.png)

booster_lowered
![](../../../../../../CAD-models/self-propelled-modular-transporter/tmp/booster_lowered.png)

booster_rear_iso
![](../../../../../../CAD-models/self-propelled-modular-transporter/tmp/booster_rear_iso.png)

booster_underside
![](../../../../../../CAD-models/self-propelled-modular-transporter/tmp/booster_underside.png)

stand_back
![](../../../../../../CAD-models/self-propelled-modular-transporter/tmp/stand_back.png)

stand_front
![](../../../../../../CAD-models/self-propelled-modular-transporter/tmp/stand_front.png)

ppu
![](../../../../../../CAD-models/self-propelled-modular-transporter/tmp/ppu.png)

ppu_v2
![](../../../../../../CAD-models/self-propelled-modular-transporter/tmp/ppu_v2.png)

ship_adapter
![](../../../../../../CAD-models/self-propelled-modular-transporter/tmp/ship_adapter.png)

spmt_mod
![](../../../../../../CAD-models/self-propelled-modular-transporter/tmp/spmt_mod.png)

spmt_mod_v2
![](../../../../../../CAD-models/self-propelled-modular-transporter/tmp/spmt_mod_v2.png)

bogie
![](../../../../../../CAD-models/self-propelled-modular-transporter/tmp/bogie.png)

bogie_v2
![](../../../../../../CAD-models/self-propelled-modular-transporter/tmp/bogie_v2.png)
