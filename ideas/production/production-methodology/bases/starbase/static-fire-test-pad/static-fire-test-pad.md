# Static Fire Test Pad

[Static Fire Test Pad - CAD Model](../../../../../../CAD-models/static-fire-test-pad) (generated with [text-to-cad](ideas/techstack/text-to-cad/text-to-cad.md))

[Static Fire Test Pad - CAD Model - Screenshots](../../../../../../CAD-models/static-fire-test-pad/tmp)

A 1:1 scale (millimetres, +Z up, +Y exhaust) **Starship Universal Static Fire Test Pad** (`USF-1`) in build123d Python, built to support static fire testing of **Super Heavy Boosters (33 Raptors)**, **Starship Upper Stages (3 SL + 3 RVac)**, and **single/multi-cluster Raptor engines** in one integrated test complex.

## CAD Viewer

- **Full Universal Static Fire Test Pad (23 articulated joints & test sequences)**: [...]()

- **Super Heavy Booster 33-Engine Static Fire Configuration (`pad_super_heavy_test`)**: [...]()

- **Starship Upper Stage 6-Engine Static Fire Configuration (`pad_starship_ship_test`)**: [...]()

- **Main Universal Test Stand, Water-Cooled J-Deflector & Ship Adapter Close-Up (`main_stand_closeup`)**: [...]()

- **Dedicated Vertical Raptor Engine Test Bay (`raptor_test_stand`)**: [...]()

## Design Architecture & Subsystems

The layout (`66.0 m × 58.0 m` reinforced concrete pad) combines **Starbase Pad 2**'s deep water-cooled flame trench and showerhead deluge system, **Massey's** modular Ship static fire adapter, and **McGregor**'s dedicated vertical Raptor test stand behind a `6.5 m` South cryogenic blast wall:

| Subsystem | Source File | Key Engineering Features |
| --- | --- | --- |
| **Root Pad Configurations** | [static_fire_pad.py](../../../../../../CAD-models/static-fire-test-pad/src/static_fire_pad.py) | Integrates all subsystems into ready-pad, Super Heavy (33-engine), Ship (6-engine + adapter), and close-up assemblies with unified pad poses and `pad_test_cycle`. |
| **Foundation & Dual Flame Trenches** | [foundation_trench.py](../../../../../../CAD-models/static-fire-test-pad/src/foundation_trench.py) | Monolithic concrete pad slab (`66 m × 58 m`), main flame trench (`12.0 m` wide flaring to `16.0 m`, `6.5 m` deep) + flared wing walls, secondary Raptor trench (`5.0 m × 4.0 m` deep), `5.5 m` acoustic isolation wall, `6.5 m` buttressed South blast wall with pipe portals, leg plinths, steel trench coping rails, and runoff retention weirs. |
| **Water-Cooled Steel Flame Deflectors** | [flame_deflector.py](../../../../../../CAD-models/static-fire-test-pad/src/flame_deflector.py) | Smooth circular-arc twin-plate water-cooled steel J-deflectors (`11.5 m` main, `4.6 m` Raptor bay) with heavy structural backing rib cradles, stainless showerhead deluge nozzle manifolds on both curved and flat runout decks, twin `DN1000` rear plenum headers, and inward-angled trench-wall spray headers. |
| **Main Test Stand & Ship Adapter** | [test_mount.py](../../../../../../CAD-models/static-fire-test-pad/src/test_mount.py) | 6 battered concrete-filled steel columns (`1.52 m` OD) with East/West X-bracing supporting a 12-sided `15.2 m` OD × `3.0 m` deep box-girder ring (`9.2 m` clear exhaust bore at `Z = +9.5..+12.5 m`), stainless thermal bore liner, `DN350` upper ring spray manifold, catwalk/railings, 20 synchronized articulated hydraulic hold-down clamps (`0°` locked / `42°` retracted), and the lock-in Modular Ship Adapter Ring (uses the same 20 base clamp lugs, adds 6 thrust load-cell Ship hold-down towers and 3 curved refractory RVac blast shrouds). |
| **Umbilical Tower & Dual QD Arms** | [umbilical_tower.py](../../../../../../CAD-models/static-fire-test-pad/src/umbilical_tower.py) | `36 m` steel space-frame lattice tower (`44 m` to lightning finial) with internal elevator core, access bridge to the main mount catwalk, vertical LOX/LCH4 risers, and two independently articulated QD swing arms (`bqd_swing` at `Z = 15.8 m`, `sqd_swing` at `Z = 21.8 m`; `0°` mated / `72°` stowed toward `-Y`). |
| **Dedicated Vertical Raptor Bay** | [raptor_test_stand.py](../../../../../../CAD-models/static-fire-test-pad/src/raptor_test_stand.py) | 4-column battered A-frame straddling the West flame trench, thrust deck at `Z = 11.0 m` (`3.3 m` bore), 4-column stainless thrust load-cell frame with an active Raptor SL test article, twin elevated high-pressure vertical LOX & LCH4 run tanks (`Z = 15.8..23.7 m`), and a cantilevered overhead bridge crane with an articulated sliding hoist trolley (`raptor_hoist`, `-1.2 m` to `+3.6 m` travel). |
| **Cryogenic Tank Farm** | [cryo_tank_farm.py](../../../../../../CAD-models/static-fire-test-pad/src/cryo_tank_farm.py) | Protected South-zone methalox farm: 4 vertical vacuum-jacketed LOX silos (`3.7 m` OD × `17.6 m`), LN2 subcooler pump skid, 4 horizontal pressurized LCH4 bullets, `18 m` methane flare stack, and elevated LOX/LCH4 pipe racks routing through blast-wall portals to both test stands. |
| **Water Deluge System** | [deluge_system.py](../../../../../../CAD-models/static-fire-test-pad/src/deluge_system.py) | 6 horizontal pressurized water deluge tanks (4 lower + 2 elevated stacked on structural T-racks), 4 high-pressure GN2 pressurization spheres, valve skid, twin `DN1000` main trench supply headers, `DN350` upper mount ring riser, and `DN500` Raptor bay branch. |
| **Site & Safety Structures** | [site_structures.py](../../../../../../CAD-models/static-fire-test-pad/src/site_structures.py) | Hardened concrete DAQ telemetry bunker with armored door, microwave dish & optical dome, 4 perimeter `38 m` lightning arrestor masts with aviation beacons, and 2 armored high-speed optical camera pods flanking the main trench exit. |
| **Reference Test Articles** | [test_articles.py](../../../../../../CAD-models/static-fire-test-pad/src/test_articles.py) | Detailed `raptor_engine_sl`, `raptor_engine_vac`, `super_heavy_booster_aft` (33 Raptors in 3+10+20 packing, 20 hold-down lugs, chines, BQD port), and `starship_ship_aft` (3 SL + 3 RVac, black TPS belly shell, twin aft flaps, SQD port). |
| **Shared Modules & Docs** | [dimensions.py](../../../../../../CAD-models/static-fire-test-pad/src/lib/dimensions.py), [materials.py](../../../../../../CAD-models/static-fire-test-pad/src/lib/materials.py), [geo.py](../../../../../../CAD-models/static-fire-test-pad/src/lib/geo.py), [README.md](../../../../../../CAD-models/static-fire-test-pad/README.md) | Master coordinate datums, PBR materials, geometric helpers, and project reference. |

## Interactive Kinematics (Viewer Controls)

In the CAD Viewer, `static_fire_pad` exposes **23 joints** across **4 controls**, named operational poses (`standby_open`, `booster_fire_ready`, `ship_fire_ready`), and `pad_test_cycle`:

- `hold_down_clamps` (`gear_pair` coupling `clamp_01`..`clamp_20`): `0°` locked to `42°` retracted outward/upward.
- `bqd_swing` / `sqd_swing`: `0°` mated to vehicle QD port, `72°` stowed toward `-Y` behind the tower.
- `raptor_hoist`: slides `-1,200 mm` to `+3,600 mm` along the cantilevered Raptor bay monorail.

## Verification Summary

- **Subsystem Interference (`cad model interference`)**: Verified **0 overlapping pairs** across `foundation_trench`, `flame_deflectors`, `ship_adapter_ring`, `umbilical_tower` (all 4 poses), `raptor_test_stand` (all 3 poses), `cryo_tank_farm`, `deluge_system`, `site_structures`, `super_heavy_booster_aft` (all 33 Raptors), and `starship_ship_aft`.

- **Clamp Travel & Cross-Subsystem Checks ([verify_clamps.py](../../../../../../CAD-models/static-fire-test-pad/tmp/verify_clamps.py), [verify_pad.py](../../../../../../CAD-models/static-fire-test-pad/tmp/verify_pad.py))**:
  - `0.0 mm³` overlap on representative clamps (`01, 05, 10, 15, 20`) vs. pedestals and mount ring in `clamped` (`0°`), mid-stroke (`21°`), and `retracted` (`42°`) poses.
  - `0.0000 mm` flush seating on mount legs-to-plinths, Booster lugs-to-clamps, Ship Adapter-to-clamps, Ship skirt-to-load cells, and tower bridge-to-catwalk.
  - Verified positive clearances: Booster outer Raptors to bore liner (`189.0 mm`), Ship RVac bells to RVac blast shrouds (`108.0 mm`), BQD & SQD swing arms to vehicle QD ports (`33.3 mm`, `0.0 mm³` overlap), DAQ bunker to Lightning Tower 4 (`1,000.0 mm`), deluge headers to legs/foundation (`0.0 mm³`), cryo risers to Raptor gantry (`0.0 mm³`), and `0` negative-volume solids across all 132 base parts.

- **Visual Snapshot Review**: Inspected 13 rendered snapshots covering front/rear studio previews, top plan, standby-open posed view, Super Heavy & Ship configs, isolated Raptor bay, 33-engine cluster bottom view, and clipped center-plane sections.

**What was not checked & key assumptions:**

- Exact interference was verified per subsystem and across targeted cross-subsystem interfaces rather than an exhaustive all-pairs sweep of all 167 parts simultaneously or at continuous intermediate steps between sampled poses.
- Because SpaceX's exact civil/structural blueprints are proprietary, pad dimensions (`66 × 58 m`, `12 m × 6.5 m` main trench, `15.2 m` OD mount ring, tank capacities) are realistic engineering estimates based on Starship's `9.0 m` vehicle diameter and published Starbase/Massey's/McGregor architecture.
- Reference Booster and Ship test articles model the lower ~16 m propulsion/hold-down sections (rather than full 71 m / 52 m vehicle height) to keep the pad infrastructure well-framed in the viewer.
- No structural FEA, acoustic/CFD plume simulation, or fabrication DFM checks were run (no fabrication process was requested).

Let me know if you want to refine any subsystem, add a roll-on transport ramp / SPMT rail deck, run structural FEA on the test mount ring or flame deflector, generate engineering drawings, or export STEP / GLB / STL files.

pad_starship_ship
![](../../../../../../CAD-models/static-fire-test-pad/tmp/snaps/pad_starship_ship.png)

pad_super_heavy
![](../../../../../../CAD-models/static-fire-test-pad/tmp/snaps/pad_super_heavy.png)

pad_front_iso
![](../../../../../../CAD-models/static-fire-test-pad/tmp/snaps/pad_front_iso.png)

pad_rear_iso
![](../../../../../../CAD-models/static-fire-test-pad/tmp/snaps/pad_rear_iso.png)

pad_standby_open
![](../../../../../../CAD-models/static-fire-test-pad/tmp/snaps/pad_standby_open.png)

pad_top
![](../../../../../../CAD-models/static-fire-test-pad/tmp/snaps/pad_top.png)

ship_cutaway
![](../../../../../../CAD-models/static-fire-test-pad/tmp/snaps/ship_cutaway.png)

ship_section
![](../../../../../../CAD-models/static-fire-test-pad/tmp/snaps/ship_section.png)

booster_cutaway
![](../../../../../../CAD-models/static-fire-test-pad/tmp/snaps/booster_cutaway.png)

main_stand_iso
![](../../../../../../CAD-models/static-fire-test-pad/tmp/snaps/main_stand_iso.png)

main_stand_section
![](../../../../../../CAD-models/static-fire-test-pad/tmp/snaps/main_stand_section.png)

booster_33_engines
![](../../../../../../CAD-models/static-fire-test-pad/tmp/snaps/booster_33_engines.png)

raptor_bay_iso
![](../../../../../../CAD-models/static-fire-test-pad/tmp/snaps/raptor_bay_iso.png)
