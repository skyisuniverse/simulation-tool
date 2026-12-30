# Starship Power Management System

[Starship Power Management System - CAD Model](../../../../../../../../../CAD-models/starship-power-management-system) (generated with [text-to-cad](ideas/techstack/text-to-cad/text-to-cad.md))

[Starship Power Management System - CAD Model - Screenshots](../../../../../../../../../CAD-models/starship-power-management-system/tmp)

A full-scale (1:1, 9 m diameter × 123 m tall) modular 3D CAD assembly of the **Starship Power Management System** covering both the **Super Heavy Booster (Stage 1)** and **Starship Upper Stage (Stage 2)** in an open 150° windward cutaway so every internal power bay, armored bus raceway, and electromechanical actuation cluster is directly visible and inspectable.

## Interactive 3D Models (CAD Viewer)

Open any link below in your browser to orbit, inspect parts, isolate/hide the cutaway shells, pose the articulated joints, or play the `mission_profile` sequence:

- **Full Stacked Starship Power Management System (123 m, 705 parts, 9 joints, 1 sequence)**: [...]()
- **Stage 1 — Super Heavy Booster Power System (71 m, 4 grid-fin joints)**: [...]()
- **Stage 2 — Starship Upper Stage Power System (52 m, 4 aero-flap joints)**: [...]()

Individual hardware modules (each has its own standalone live CAD document):

- **800V Smart HV Battery Pack**: [...]()
- **Smart Solid-State PDU (SSPDU)**: [...]()
- **800V → 48V Isolated DC-DC Converter**: [...]()
- **TMR Flight Computer, Starlink & FTS Rack**: [...]()
- **Payload Power Interface & Solar MPPT Unit**: [...]()
- **BQD / SQD Ground Power Quick Disconnect Panel**: [...]()
- **Hot-Stage Interstage Breakaway Umbilical**: [...]()
- **Grid Fin 800V Actuator Drive**: [...]()
- **Aft & Forward Flap 800V Drives (Stbd)**: [...]() · [...]()
- **Raptor 3 ETVC Gimbal Pod**: [...]()

## Architecture & Source Files

All models are written in modular parametric `build123d` Python with voltage-domain color coding (**HV Safety Orange**: 800 V DC primary bus & actuators; **Electric Blue**: 48 V avionics bus; **Signal Yellow**: triple-redundant data/telemetry trunks; **Cryo Teal**: liquid cold plates & coolant manifolds):

- [spec.py](../../../../../../../../../CAD-models/starship-power-management-system/src/spec.py) — Vehicle station map (Block 2/3 9 m diameter, 71 m Booster + 52 m Ship), tangent-ogive math, radial utility chase clearance bands, and voltage-domain color palette.
- [structure_helpers.py](../../../../../../../../../CAD-models/starship-power-management-system/src/structure_helpers.py) — Analytical cutaway cylinders, smooth revolved ellipsoidal tank domes, rectangular ring busbars with insulated standoffs, and dual armored vertical power/data raceways with mid-body tank sensor junction boxes.
- [hv_battery_module.py](../../../../../../../../../CAD-models/starship-power-management-system/src/hv_battery_module.py) — Modular 800 V smart Li-Ion battery pack (`1,340 × 880 × 459 mm`) with machined aluminum liquid cold plate, coolant quick-connects, side cooling ribs, BMS controller lid, twin HV orange turrets with copper studs, and 48 V BMS header.
- [power_units.py](../../../../../../../../../CAD-models/starship-power-management-system/src/power_units.py) — `smart_pdu` (800 V contactor manifold + 6-channel 48 V SSPC solid-state switch bank), `dcdc_converter` (isolated 800 V → 48 V finned converter with galvanic barrier), `tmr_avionics_rack` (3× flight computer blades, Starlink router, independent crimson FTS battery unit, 48 V bus spine), and `payload_mppt_unit` (orbital solar MPPT + regulated payload utility taps).
- [umbilical_qd.py](../../../../../../../../../CAD-models/starship-power-management-system/src/umbilical_qd.py) — `quick_disconnect_panel` (BQD/SQD ground shore-power & telemetry blind-mate panel with twin alignment guide pins and blast hood) and `interstage_umbilical` (hot-stage breakaway electrical coupler).
- [actuator_drives.py](../../../../../../../../../CAD-models/starship-power-management-system/src/actuator_drives.py) — Articulated `grid_fin_drive` (dual 800 V PM traction motors, planetary gearbox, SiC inverter/brake chopper, titanium waffle lattice fin, ±20° `RevoluteJoint`), mirrored Port/Starboard `aft_flap_drive` & `fwd_flap_drive` (-10° to +65° `RevoluteJoint` with windward black TPS facing), and `etvc_raptor_pod` (Raptor 3 engine with twin orthogonal 800 V linear gimbal EMAs and local SiC controller).
- [booster_pms.py](../../../../../../../../../CAD-models/starship-power-management-system/src/booster_pms.py) — Super Heavy Booster (Z = 0..71,000 mm): 33 Raptor 3 engines (13 ETVC gimbaled + 20 outer boost), Aft ETVC 800 V ring & 4-pack HV battery/PDU/DC-DC bay, Port BQD panel, frosted-translucent cutaway LOX & CH4 tanks with central downcomer, twin leeward armored raceways with 3 sensor junction stations, Forward 4-pack battery/PMDC/TMR avionics bay, 4 articulated grid fin drives on an 800 V power ring, and 360° vented titanium Hot-Staging Ring with 2 interstage breakaway umbilicals.
- [ship_pms.py](../../../../../../../../../CAD-models/starship-power-management-system/src/ship_pms.py) — **Starship Upper Stage** (`Z_ship = 0..52,000 mm`): 3 Sea-Level Raptor 3 ETVC pods + 3 Raptor Vacuum engines, Port/Starboard Aft Flap drives, 2 Aft HV buffer packs + SSPDU + DC-DC + SQD umbilical + interstage mating receptacles, cutaway LOX & CH4 tanks with twin leeward raceways and windward TPS edge strips, Primary Payload Power Deck (6-pack HV battery horseshoe, dual SSPDUs, TMR rack, 4-column mezzanine with 2× DC-DCs & Solar MPPT controller, 2 stowed orbital solar array wing cassettes), and tangent-ogive Nosecone housing Port/Starboard Forward Flap drives, 2 Forward buffer packs, Nosecone PDU, and the spherical LOX Header Tank supported on a titanium structural yoke with its cryo-valve power node.
- [starship_pms_assembly.py](../../../../../../../../../CAD-models/starship-power-management-system/src/starship_pms_assembly.py) — Full 123 m stacked assembly with `stage_separation` (`LinearJoint`, 0–12,000 mm), 3 operational poses (`stacked`, `hot_staging`, `reentry_glide`), and the `mission_profile` motion sequence.
- [verify_pms.py](../../../../../../../../../CAD-models/starship-power-management-system/checks/verify_pms.py) — Automated dimensional, contact, clearance, and kinematic verification script.

## Verification Results & Snapshots

- **Exact Solid Interference** (`cad model interference`):
  - Full 123 m stack (`705` **parts across 3 poses** — `stacked`, `hot_staging`, `reentry_glide`): **PASS — 0 overlapping pairs** (`5,778` bounding-box pairs evaluated).
  - All 11 standalone component and actuator models also passed individually (including deflected grid-fin and 55° glide flap poses).

- **Geometry, Seating & Kinematics ([verify_pms.py](../../../../../../../../../CAD-models/starship-power-management-system/checks/verify_pms.py))**:
  - Envelope: `16,500 × 10,240 × 122,994 mm` stacked (`134,994 mm` at `reentry_glide`).
  - Deck seating contact (`closest_points`): `0.0000 mm` for Booster Aft Battery, Booster TMR Avionics Rack, and Ship Primary Battery.
  - Interstage Umbilical & Hot-Stage Ring mating (`stacked`): `0.0000 mm` contact, `0.0000 mm³` overlap; `8,000.0 mm` separation at `hot_staging`.
  - Ship RVac #1 to Booster Hot-Stage Blast Dome clearance: `830.6 mm`.

- **Visual Review Renders (saved in `tmp/`)**:
  - Studio preview & posed stack: [starship_preview_stacked.png](../../../../../../../../../CAD-models/starship-power-management-system/tmp/starship_preview_stacked.png), [starship_full_glide.png](../../../../../../../../../CAD-models/starship-power-management-system/tmp/starship_full_glide.png)
  - Bay close-ups: [closeup_booster_aft.png](../../../../../../../../../CAD-models/starship-power-management-system/tmp/closeup_booster_aft.png), [closeup_booster_fwd_hotstage.png](../../../../../../../../../CAD-models/starship-power-management-system/tmp/closeup_booster_fwd_hotstage.png), [closeup_ship_aft.png](../../../../../../../../../CAD-models/starship-power-management-system/tmp/closeup_ship_aft.png), [closeup_ship_payload_deck.png](../../../../../../../../../CAD-models/starship-power-management-system/tmp/closeup_ship_payload_deck.png), [closeup_ship_nosecone.png](../../../../../../../../../CAD-models/starship-power-management-system/tmp/closeup_ship_nosecone.png), [closeup_hot_staging_sep.png](../../../../../../../../../CAD-models/starship-power-management-system/tmp/closeup_hot_staging_sep.png)

## Engineering Assumptions & Notes

- **Architectural representation**: SpaceX does not publish exact internal Starship PMS mechanical blueprints; module envelopes, bay layouts, 800 V/48 V distributed bus topology, and orbital solar MPPT provisions are engineered as a physically grounded Block 2/3 aerospace representation.

- **Cutaway skin thickness & mass**: Outer stainless steel hull and propellant tank cutaway shells use a `45 mm` nominal wall thickness (rather than flight ~4 mm sheet) so cutaway cross-sections read crisply at 123 m scale and avoid thin-shell meshing artifacts; consequently, the computed solid mass (`~2,136 t` across the 705 solid parts) reflects this thicker structural shell rather than flight dry mass.

- **Scope not checked**: No manufacturing DFM (`cad model dfm`) or structural FEA check was run because no fabrication process or load case was specified, and multi-pose interference checked the three named poses (`stacked`, `hot_staging`, `reentry_glide`) rather than intermediate continuous frames.

Let me know if you'd like to export STEP/GLB/STL files, drill deeper into a specific bay (such as internal battery cell packs, busbar harnesses, or PCB layouts), or add an exploded showcase animation!

---

starship_preview_stacked
![](../../../../../../../../../CAD-models/starship-power-management-system/tmp/starship_preview_stacked.png)

starship_full_glide
![](../../../../../../../../../CAD-models/starship-power-management-system/tmp/starship_full_glide.png)

starship_full_stacked
![](../../../../../../../../../CAD-models/starship-power-management-system/tmp/starship_full_stacked.png)

ship_nose_bay
![](../../../../../../../../../CAD-models/starship-power-management-system/tmp/ship_nose_bay.png)

ship_payload_bay
![](../../../../../../../../../CAD-models/starship-power-management-system/tmp/ship_payload_bay.png)

ship_aft_bay
![](../../../../../../../../../CAD-models/starship-power-management-system/tmp/ship_aft_bay.png)

ship_iso
![](../../../../../../../../../CAD-models/starship-power-management-system/tmp/ship_iso.png)

closeup_ship_nosecone
![](../../../../../../../../../CAD-models/starship-power-management-system/tmp/closeup_ship_nosecone.png)

closeup_ship_payload_deck
![](../../../../../../../../../CAD-models/starship-power-management-system/tmp/closeup_ship_payload_deck.png)

closeup_ship_aft
![](../../../../../../../../../CAD-models/starship-power-management-system/tmp/closeup_ship_aft.png)

closeup_booster_fwd_hotstage
![](../../../../../../../../../CAD-models/starship-power-management-system/tmp/closeup_booster_fwd_hotstage.png)

closeup_hot_staging_sep
![](../../../../../../../../../CAD-models/starship-power-management-system/tmp/closeup_hot_staging_sep.png)

aft_flap_drive
![](../../../../../../../../../CAD-models/starship-power-management-system/tmp/aft_flap_drive.png)

aft_flap_glide
![](../../../../../../../../../CAD-models/starship-power-management-system/tmp/aft_flap_glide.png)

booster_aft_bay
![](../../../../../../../../../CAD-models/starship-power-management-system/tmp/booster_aft_bay.png)

booster_back
![](../../../../../../../../../CAD-models/starship-power-management-system/tmp/booster_back.png)

booster_fwd_bay
![](../../../../../../../../../CAD-models/starship-power-management-system/tmp/booster_fwd_bay.png)

booster_iso
![](../../../../../../../../../CAD-models/starship-power-management-system/tmp/booster_iso.png)

closeup_booster_aft
![](../../../../../../../../../CAD-models/starship-power-management-system/tmp/closeup_booster_aft.png)

dcdc_converter
![](../../../../../../../../../CAD-models/starship-power-management-system/tmp/dcdc_converter.png)

etvc_raptor_pod
![](../../../../../../../../../CAD-models/starship-power-management-system/tmp/etvc_raptor_pod.png)

grid_fin_drive
![](../../../../../../../../../CAD-models/starship-power-management-system/tmp/grid_fin_drive.png)

hv_battery_pack
![](../../../../../../../../../CAD-models/starship-power-management-system/tmp/hv_battery_pack.png)

qd_panel
![](../../../../../../../../../CAD-models/starship-power-management-system/tmp/qd_panel.png)

qd_panel_front
![](../../../../../../../../../CAD-models/starship-power-management-system/tmp/qd_panel_front.png)

smart_pdu
![](../../../../../../../../../CAD-models/starship-power-management-system/tmp/smart_pdu.png)

tmr_avionics_rack
![](../../../../../../../../../CAD-models/starship-power-management-system/tmp/tmr_avionics_rack.png)
