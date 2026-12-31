# Starlink PEZ-dispenser (Payload Deployment System)

[Starlink PEZ-dispenser - CAD Model](../../../../../../../../CAD-models/starlink-pez-dispenser) (generated with [text-to-cad](ideas/techstack/text-to-cad/text-to-cad.md))

[Starlink PEZ-dispenser - CAD Model - Screenshots](../../../../../../../../CAD-models/starlink-pez-dispenser/tmp)

A full-scale, articulated 3D CAD design of the SpaceX Starship Starlink "Pez Dispenser" Payload Deployment System in build123d.

## CAD Viewer Links

Open any configuration in the CAD Viewer to inspect the geometry, switch between named poses (`stowed`, `door_retracted`, `door_open`, `deploying`, `deployed`, `pusher_retracted`, `reindexed`), or play the `deploy_cycle` motion sequence:

- **Primary Cutaway Assembly (`starlink_pez_dispenser`)** — 9 m Starship payload bay with a 124° port-windward architectural cutaway, inward-retracting Pez door, and 12 Starlink V3 satellites (128 parts, 9 joints, 1 sequence): [...]()
- **Full 360° Enclosed Payload Bay (`starlink_pez_dispenser_enclosed`)** — Complete 9 m barrel with windward TPS ceramic heatshield and working leeward Pez slot door (128 parts, 9 joints, 1 sequence): [...]()
- **Standalone Internal Dispenser Mechanism (`pez_dispenser_mechanism`)** — Dispenser base deck, X-braced tower, twin vertical ball-screw elevator, 12-satellite stack, deployment chute, pusher carriage, and hold-down latches without the outer hull (113 parts, 7 joints, 1 sequence): [...]()

## Design & Project Layout

- [spec.py](../../../../../../../../CAD-models/starlink-pez-dispenser/src/lib/spec.py) — Master 1:1 dimensional datum (`+Z` forward, `+Y` leeward deployment, `-Y` windward TPS) and material palette.
- [payload_hull.py](../../../../../../../../CAD-models/starlink-pez-dispenser/src/payload_hull.py) — 9,000 mm OD 304L stainless steel payload bay (`Z = 0..7,400 mm`), revolved elliptical forward propellant tank dome (`Z = -620..-40 mm`), internal ring frames and 24 longitudinal stringers, windward matte ceramic TPS heatshield bands, and a machined titanium 4,200 × 1,000 mm leeward Pez slot surround with elastomeric thermal seal.
- [pez_door.py](../../../../../../../../CAD-models/starlink-pez-dispenser/src/pez_door.py) — Flush-sealing curved stainless Pez door (`4,184 × 984 mm`, 8 mm perimeter seal gap) with internal machined waffle stiffening ribs and 8 shear-latch dogs, mounted on a 2-stage pocket mechanism: inward retraction (`door_retract`, 260 mm along `-Y` via telescoping shafts) followed by vertical stowing (`door_lift`, 1,150 mm along `+Z` into the upper leeward pocket on twin ball-screw tracks).
- [starlink_sat.py](../../../../../../../../CAD-models/starlink-pez-dispenser/src/starlink_sat.py) — Flat-packed Starship-class Starlink V3 satellite (`3,600 × 5,200 × 256 mm` with corner shear-cone nesting posts on a 260 mm stack pitch), featuring underside 2×2 phased-array radome tiles, topside folded dual-wing solar arrays with hinge spine, gold-MLI aft avionics bay, twin Hall-effect ion thrusters, optical inter-satellite laser link turrets, and pusher strike bumpers.
- [elevator_rack.py](../../../../../../../../CAD-models/starlink-pez-dispenser/src/elevator_rack.py) — Forward-dome circular/box-beam base adapter deck, 4-column X-braced dispenser tower, twin synchronized vertical ball screws with lower planetary drive gearboxes, lightened lifting platen with orange nesting cradle pads, and 11 queued satellites (`elevator`, 0–1,560 mm stroke).
- [pusher_chute.py](../../../../../../../../CAD-models/starlink-pez-dispenser/src/pusher_chute.py) — Upper horizontal deployment chute side beams with recessed inner ball screws and aft servo drives, cantilevered 12-roller exit bridge + raised anti-tip guide arms, transverse pusher truss carriage with orange contact pads (`pusher`, 0–4,800 mm stroke), and 4 clevis-hinged hold-down retention latches coupled symmetrically via `latch_clamp` (`0.0` open at 105°, `1.0` clamped at 0°).
- [assembly.py](../../../../../../../../CAD-models/starlink-pez-dispenser/src/assembly.py) — Root assemblies (`starlink_pez_dispenser`, `starlink_pez_dispenser_enclosed`, `pez_dispenser_mechanism`), joints, `latch_clamp` coupling, 7 named mechanism states, and the 14 s `deploy_cycle` sequence (as-built pose is `deploying` so the active satellite is shown mid-ejection through the open slot).
- [verify_design.py](../../../../../../../../CAD-models/starlink-pez-dispenser/checks/verify_design.py) — Automated geometry, pose-travel, clearance, and material check script.

## Verification & Checks

- **Geometry & kinematics check ([verify_design.py](CAD-models/starlink-pez-dispenser/checks/verify_design.py))**: Passed across all three assemblies — 0 inverted solids, 0 unweighed parts, exact 9,000 mm hull OD, stowed door flush at `Y = 4,500 mm`, stowed pusher-to-satellite gap `5.0 mm`, door retract travel `260.0 mm`, door lift `1,150.0 mm` (`158.0 mm` clearance above slot top), deployed satellite `200.0 mm` clear past the 9 m hull OML, and reindexed Satellite #11 aligned at `Z = 4,778 mm` (chute datum `4,780 mm`).
- **Exact solid interference (`cad model interference`)**:
  - `starlink_pez_dispenser`: **OK — 0 overlapping pairs** across 128 parts and 13 poses (as-built, all 7 named states, and 5 mid-motion `deploy_cycle` timestamps: `0.75 s`, `2.5 s`, `5.0 s`, `9.5 s`, `11.5 s`; 10,321 bounding-box pairs evaluated).
  - `starlink_pez_dispenser_enclosed`: **OK — 0 overlapping pairs** across 128 parts and 4 poses (`as built`, `stowed`, `deploying`, `reindexed`).
  - `pez_dispenser_mechanism`: **OK — 0 overlapping pairs** across 113 parts and 4 poses.
- **Visual review**: Inspected solid and studio `--preview` snapshots of the standalone satellite, cutaway hull, interior cutaway, exterior deploying/stowed views, reindexed state, and standalone mechanism.

## Assumptions & Unchecked Scope

- **Concept interpretation & scale**: Modeled as the 1:1 full-scale SpaceX Starship Starlink payload bay "Pez Dispenser" (rather than a novelty handheld candy dispenser) with a 12-satellite stack (11 queued + 1 active) sized to a 3.6 × 5.2 m Starship-class Starlink V3 envelope and a 4.2 × 1.0 m leeward slot.
- **Structural simplifications**: Hull skin is modeled at 24 mm thickness (thicker than flight 4 mm stainless steel) for clean large-scale viewport rendering without depth-buffer bleed; solid-body part volumes represent bulk structural envelopes rather than hollow honeycomb/thin-wall flight dry masses.
- **Not checked**: Continuous motion between the 5 sampled intermediate `deploy_cycle` timestamps, structural FEA loads, and manufacturing DFM checks (no fabrication process was specified). Let me know if you want STEP/STL/GLB exports, a scaled 3D-printable desktop version, FEA stress analysis, or design changes.

asm_cutaway_deploying
![](../../../../../../../../CAD-models/starlink-pez-dispenser/tmp/asm_cutaway_deploying.png)

asm_cutaway_interior
![](../../../../../../../../CAD-models/starlink-pez-dispenser/tmp/asm_cutaway_interior.png)

asm_enclosed
![](../../../../../../../../CAD-models/starlink-pez-dispenser/tmp/asm_enclosed.png)

asm_reindexed
![](../../../../../../../../CAD-models/starlink-pez-dispenser/tmp/asm_reindexed.png)

asm_stowed
![](../../../../../../../../CAD-models/starlink-pez-dispenser/tmp/asm_stowed.png)

final_cutaway_preview
![](../../../../../../../../CAD-models/starlink-pez-dispenser/tmp/final_cutaway_preview.png)

final_exterior_preview
![](../../../../../../../../CAD-models/starlink-pez-dispenser/tmp/final_exterior_preview.png)

final_mech_preview
![](../../../../../../../../CAD-models/starlink-pez-dispenser/tmp/final_mech_preview.png)

final_reindexed
![](../../../../../../../../CAD-models/starlink-pez-dispenser/tmp/final_reindexed.png)

final_stowed
![](../../../../../../../../CAD-models/starlink-pez-dispenser/tmp/final_stowed.png)

hull_cutaway_back
![](../../../../../../../../CAD-models/starlink-pez-dispenser/tmp/hull_cutaway_back.png)

hull_cutaway_front
![](../../../../../../../../CAD-models/starlink-pez-dispenser/tmp/hull_cutaway_front.png)

mech_standalone
![](../../../../../../../../CAD-models/starlink-pez-dispenser/tmp/mech_standalone.png)

starlink_sat
![](../../../../../../../../CAD-models/starlink-pez-dispenser/tmp/starlink_sat.png)
