# Megapack

[Megapack - CAD Model](../../../../../../CAD-models/megapack) (generated with [text-to-cad](ideas/techstack/text-to-cad/text-to-cad.md))

[Megapack - CAD Model - Screenshots](../../../../../../CAD-models/megapack/tmp)

A parametric 3D CAD design of the latest-generation Megapack 3 (~5 MWh) and the companion 20 MWh Megablock site assembly.

## CAD Viewer Links

- **Standalone Megapack 3 (articulated doors + full internals, 466 parts, 8 joints, 1 sequence)** (Named poses in the viewer: *`closed`*, *`thermal_service`*, *`service_open`*, *`all_open`*; *motion sequence*: *`inspection_cycle`*.)

- **Megablock 20 MWh Assembly (4 × Megapack 3 + MV Transformer/Switchgear/Field Communicator, 1,889 parts)**

- **MV Transformer & Switchgear Skid alone**

## What Was Built

**1. Enclosure & Built-in Foundation — [foundation_chassis.py](../../../../../../CAD-models/megapack/src/foundation_chassis.py), [spec.py](../../../../../../CAD-models/megapack/src/spec.py)**

  - Nominal cabinet envelope: **8,500 × 1,650 × 2,800 mm** (8,651 × 1,744 × 2,845 mm over exterior grab rail, cable gland, rear busbar junction, and rear lifting ears).
  - Recessed dark charcoal **built-in steel foundation skid** (wide-flange longitudinal I-beams, cross-members, forklift/rigging slots, and integrated under-floor wireway).
  - **Penetration-free flush roof cap**, 7-bay insulated structural cabinet with fire-rated internal bulkheads and EPDM door-jamb gaskets, right-end stainless grab rail and recessed E-Stop disconnect pocket, left-end MV cable terminal box, and rear-right bolted busbar junction housing & wireway shroud.

**2. 7-Bay Front Facade & Articulated Doors — [doors.py](../../../../../../CAD-models/megapack/src/doors.py)**

  - **6 hinged bay doors** (3 left, 3 right), each with a recessed upper rectangular storm louver pocket, 5 angled rain-shedding louver blades, 3 left-edge barrel hinges interlocking with fixed jamb knuckles, and a right-edge recessed swing-latch with hanging padlock.

  - **Center double-leaf perforated mesh thermal doors** (French-door outward swing).

**3. Center Heat-Pump Thermal Bay (Bay 4) — [thermal_bay.py](../../../../../../CAD-models/megapack/src/thermal_bay.py)**

  - Dual stacked 620 mm 7-blade axial condenser fans in circular venturi shrouds visible through the center mesh doors, angled V-bank aluminum micro-channel radiator with copper risers, dual hermetic scroll compressors, cast-aluminum Octovalve-style supermanifold with rotary actuators and brazed-plate chiller, twin coolant pumps, glycol expansion tank, and main supply/return headers.

**4. LFP Battery Racks, SiC Inverters & AC Switchgear (Bays 1–3, 5–7) — [battery_power.py](../../../../../../CAD-models/megapack/src/battery_power.py)**

  - **Bays 1, 2, 3, 5, 6**: 4 stacked slide-in LFP battery modules per bay (aluminum chassis, pull handles, HV safety-orange quick-disconnects, green status LEDs, blue/stainless coolant quick-couplers), left HV DC busbar trunk, right coolant risers, top-mounted finned-heatsink SiC bidirectional inverter aligned behind each door's upper louver pocket, and saddle-mounted overhead fire-suppression canister.
  - **Bay 7**: 2 lower LFP battery modules, mid-bay 480V AC main circuit breaker with red operating handle, 3-phase bare-copper collector busbars on orange insulators, Tesla Site Controller / diagnostic interface, and top SiC inverter.

**5. Flagship Assemblies & Megablock Site Layout — [megapack3.py](../../../../../../CAD-models/megapack/src/megapack3.py), [transformer_skid.py](../../../../../../CAD-models/megapack/src/transformer_skid.py), [megablock.py](../../../../../../CAD-models/megapack/src/megablock.py)**

  - `megapack3` integrates all 8 `RevoluteJoint` doors with named poses and an `inspection_cycle` sequence.
  - `megablock` pairs 4 closed Megapack 3 units (two back-to-back pairs with a 160 mm rear corridor) around the factory-integrated MV step-up transformer (18-fin corrugated cooling radiators front and rear, oil conservator drum, 3 ribbed HV bushings), NEMA 3R MV switchgear cabinet, roof-mounted Field Communicator, horizontal-exit curved black MV bus cables, and inter-unit collector busways (`20,370 × 3,500 × 2,845 mm`).

## Verification & Previews

- **Exact solid interference checks (`cad model interference`):**
  - `megapack3`: **OK — 0 overlapping pairs** across all 466 parts at all 4 poses (`closed`, `thermal_service`, `service_open`, `all_open`; 3,506 box pairs checked).
  - `mv_transformer_skid`: **OK — 0 overlapping pairs** across all 21 parts.
  - `megablock`: **OK — 0 overlapping pairs** across all 1,889 parts (3,676 box pairs checked).
- **Geometric contact & dimension check ([verify_megapack.py](../../../../../../CAD-models/megapack/tmp/verify_megapack.py))**:
  - Confirmed Megapack 3 body envelope `8500.0 × 1650.0 × 2800.0 mm`, `0.0000 mm` ground/structural contact (skid-to-shell, shell-to-roof, LFP module-to-rail, thermal frame-to-floor), `160.00 mm` back-to-back Megablock gap, and `3200.00 mm` central transformer bay span.
- **Studio & diagnostic snapshots reviewed**:
  - [preview_mp3_closed.png](../../../../../../CAD-models/megapack/tmp/preview_mp3_closed.png) 
  - [preview_mp3_open.png](../../../../../../CAD-models/megapack/tmp/preview_mp3_open.png)
  - [mp3_all_open.png](../../../../../../CAD-models/megapack/tmp/mp3_all_open.png)
  - [mp3_iso_rear.png](../../../../../../CAD-models/megapack/tmp/mp3_iso_rear.png)
  - [preview_megablock.png](CAD-models/megapack/tmp/preview_megablock.png)

## Assumptions & Unchecked Scope

- **Dimensions & internals**: the nominal 8,500 × 1,650 × 2,800 mm envelope is derived from published Megapack 3 / Megapack 2 XL specs (~8.1–8.8 m × 1.6–1.65 m × 2.8 m), and the internal rack, inverter, and heat-pump layouts are representative engineering interpretations aligned with the 7-bay exterior and published ~5 MWh LFP / SiC inverter / simplified heat-pump architecture.
- **Mass note**: `cad model inspect` reports bulk solid volumes multiplied by nominal metal densities (higher than the real ~38–39 tonne unit mass because battery modules and sheet-metal walls are modeled as solid blocks rather than thin-walled hollow assemblies).
- **Not checked**: Intermediate timestamps along `inspection_cycle` between the four verified poses, door combinations where adjacent `thermal_mesh_right` and `door5` both exceed ~88° simultaneously (they clear at ≤ 84° as configured in `all_open`), structural/thermal FEA, and process-specific DFM (no fabrication process was specified).

Let me know if you'd like to export STEP/STL/GLB files, add a cutaway view, refine any subsystem, or produce dimensioned engineering drawings.
  
preview_megablock
![](../../../../../../CAD-models/megapack/tmp/preview_megablock.png)

preview_mp3_closed
![](../../../../../../CAD-models/megapack/tmp/preview_mp3_closed.png)

preview_mp3_open
![](../../../../../../CAD-models/megapack/tmp/preview_mp3_open.png)

megablock_high
![](../../../../../../CAD-models/megapack/tmp/megablock_high.png)

mp3_all_open
![](../../../../../../CAD-models/megapack/tmp/mp3_all_open.png)

mp3_front
![](../../../../../../CAD-models/megapack/tmp/mp3_front.png)

mp3_iso_front
![](../../../../../../CAD-models/megapack/tmp/mp3_iso_front.png)

mp3_iso_rear
![](../../../../../../CAD-models/megapack/tmp/mp3_iso_rear.png)

mp3_service_open
![](../../../../../../CAD-models/megapack/tmp/mp3_service_open.png)

sub_transformer
![](../../../../../../CAD-models/megapack/tmp/sub_transformer.png)

sub_battery
![](../../../../../../CAD-models/megapack/tmp/sub_battery.png)

sub_switchgear
![](../../../../../../CAD-models/megapack/tmp/sub_switchgear.png)

sub_thermal
![](../../../../../../CAD-models/megapack/tmp/sub_thermal.png)

sub_door
![](../../../../../../CAD-models/megapack/tmp/sub_door.png)
