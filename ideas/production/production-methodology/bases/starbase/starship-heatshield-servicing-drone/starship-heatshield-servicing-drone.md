# Starship heatshield servicing drone

[Starship heatshield servicing drone - CAD Model](../../../../../../CAD-models/starship-heatshield-servicing-drone) (generated with [text-to-cad](ideas/techstack/text-to-cad/text-to-cad.md))

[Starship heatshield servicing drone - CAD Model - Screenshots](../../../../../../CAD-models/starship-heatshield-servicing-drone/tmp)

The **SHSD-01 "TileHawk"** — a heavy-lift autonomous VTOL drone engineered specifically to inspect, extract, and install hexagonal ceramic Thermal Protection System (TPS) tiles on SpaceX Starship's vertical 9 m hull.

## Interactive 3D CAD Models

Open these links in your browser to orbit, inspect parts, toggle poses (`flight_cruise`, `wall_perch`, `tile_pick`, `tile_extract`, `wall_retract`, `wall_install`), and play the 12-second `service_cycle` motion:

- **Standalone Articulated Drone (`starship_tps_drone` — 216 parts, 19 joints, 3 couplings, 1 sequence)**: [...]()
- **Operational Servicing Scene (`drone_on_starship_hull` — 259 parts, perched on curved 9 m Starship barrel installing a replacement tile)**: [...]()

## Engineering Architecture

**1. Coaxial Tilting Shrouded Ducted-Fan Propulsion (`thrust_tilt` coupling, −25° to +15°)**

  - Four outboard carbon-fiber bellmouth shrouds (Ø430 mm bore / Ø484 mm OD), each housing dual counter-rotating 3-blade swept carbon propellers and brushless outrunner motors (8 rotors total for motor-out redundancy).
  - Shrouds prevent blade-to-tile contact and maintain 242.15 mm clearance to Starship's tile surface while perched.
  - Synchronous harmonic tilt drives vector exhaust aft (−18° nominal) to generate continuous aerodynamic wall-pressing preload without pitching the airframe, countering tile snap-on forces and pad wind gusts while directing downwash away from the exposed pin zone.

**2. Compliant Vacuum-Anchor Perching System (`perch_deploy` coupling, 175 mm retract stroke)**

  - Because cold-worked 304L stainless steel is weakly ferromagnetic and covered by brittle silica ceramic tiles, pure magnetic climbing is unreliable.
  - Four telescoping carbon/titanium outriggers extend forward around an open central work bay, ending in gimballed Ø144 mm dual-lip silicone vacuum suction cups powered by an aft brushless scroll vacuum pump, twin carbon accumulator tanks, and a 5-port anodized solenoid manifold.
  - The 4 pads are angled to Starship's 𝑅=4500 mmR=4500 mm curvature and spaced to land dead-center on four intact neighboring hex tiles (column ±2, 48 mm inside each 240 mm tile flat) for an airtight seal with zero leak across the 4 mm inter-tile expansion gaps.

**3. 5-DOF Precision Servicing Manipulator & Multi-Mode Hex End-Effector (`gripper_claws` coupling)**

  - Waist yaw (±45∘), shoulder pitch, open-underside twin-spar elbow (allowing −131∘ fold to pick from below), wrist pitch, and ±180∘ wrist roll (for 60° hex-grid indexing), topped with a 6-axis force/torque load-cell ring to control pin snap-on force.
  - Dual-mode gripping handles both intact and damaged tiles:
    - **3 independent silicone vacuum cups** (120° triad) seat intact/replacement tiles squarely onto Starship's 3 welded steel mounting pins.
    - **3 synchronously coupled beveled titanium edge-pry claws** slide into the 4 mm thermal expansion gaps on three alternating hex flats to mechanically extract cracked or shattered tiles that cannot hold vacuum.

**4. Underslung 4-Tile Hex Cassette & Handover Shuttle (tile_shuttle LinearJoint, 0–375 mm)**

  - Centered near the drone's CG between the carbon landing skids (53.0 mm ground clearance), holding 3 reserve hex tiles in an open 6-post quick-swap cassette plus 1 active fresh tile on a slotted shuttle cradle.
  - Extending the shuttle +375 mm presents the fresh tile face-up at (0, +390, −155) mm with three 120° perimeter cutouts clearing the end-effector's extraction claws.

**5. Avionics, Localization & Power**

  - Central carbon/CNC 7075 aluminum monocoque spine with SpaceX-white composite canopy, forward stereo optical + thermal IR TPS-inspection vision bar with high-CRI worklights, top 360° solid-state LiDAR dome, twin RTK-GNSS/UWB tower-localization antennas, and twin side-mounted hot-swap finned battery packs (12.4 kg pair).

## Files Created

- [specs.py](../../../../../../CAD-models/starship-heatshield-servicing-drone/src/lib/specs.py) — Shared parameters, coordinate datums, planar 3-link arm IK solver, and aerospace material helpers
- [tile.py](../../../../../../CAD-models/starship-heatshield-servicing-drone/src/tile.py) — SpaceX Starship hexagonal ceramic TPS tile (starship_hex_tile) with underside relief and 3 stainless spring-clip pin sockets
- [propulsion.py](../../../../../../CAD-models/starship-heatshield-servicing-drone/src/propulsion.py) — Coaxial shrouded ducted-fan propulsion pod (thruster_nacelle)
- [chassis.py](../../../../../../CAD-models/starship-heatshield-servicing-drone/src/chassis.py) — Airframe spine, canopy, sensors, batteries, vacuum core, thruster booms, and landing skids (drone_chassis)
- [perch_legs.py](../../../../../../CAD-models/starship-heatshield-servicing-drone/src/perch_legs.py) — Compliant telescoping vacuum-anchor perching outrigger (perch_leg_unit)
- [tile_magazine.py](../../../../../../CAD-models/starship-heatshield-servicing-drone/src/tile_magazine.py) — 4-tile hex cassette and motorized handover shuttle (tile_magazine)
- [end_effector.py](../../../../../../CAD-models/starship-heatshield-servicing-drone/src/end_effector.py) — Multi-mode vacuum + 3-claw edge-pry hex toolhead (tile_end_effector)
- [manipulator.py](../../../../../../CAD-models/starship-heatshield-servicing-drone/src/manipulator.py) — 5-DOF servicing robotic arm (servicing_manipulator)
- [drone_assembly.py](../../../../../../CAD-models/starship-heatshield-servicing-drone/src/drone_assembly.py) — Complete integrated drone assembly (starship_tps_drone) with 6 operational states and 12 s service_cycle sequence
- [starship_hull_section.py](../../../../../../CAD-models/starship-heatshield-servicing-drone/src/starship_hull_section.py) — Curved 9 m 304L Starship barrel section with thermal blanket, 3 welded pins, and hex tile array (starship_hull_section)
- [servicing_scene.py](../../../../../../CAD-models/starship-heatshield-servicing-drone/src/servicing_scene.py) — Contextual perched servicing scene (drone_on_starship_hull)
- [verify_drone.py](../../../../../../CAD-models/starship-heatshield-servicing-drone/checks/verify_drone.py) — Quantitative geometry, reach, alignment, mass, and B-Rep interference test suite

## Verification Summary & Assumptions

All automated checks in [verify_drone.py](../../../../../../CAD-models/starship-heatshield-servicing-drone/checks/verify_drone.py) passed:

- **Envelope & Mass: `1788.4 × 1347.8 × 726.0 mm`, 80.39 kg** loaded (0 unweighed parts, 0 inverted solids).
- **Exact B-Rep Interference**:
  - `starship_tps_drone`: **0 overlapping pairs** across all 216 parts at 12 poses (as-built, `wall_install`, `tile_extract`, `wall_retract`, `wall_perch`, `tile_pick`, `flight_cruise`, and 5 mid-motion timestamps of `service_cycle` at `1.0 s`, `3.1 s`, `5.3 s`, `7.3 s`, `11.0 s`).
  - `drone_on_starship_hull`: **0 overlapping pairs** across all 259 parts.
- **Measured Clearances & Alignment**:
  - All 4 vacuum suction cups seat at `0.300 mm` gap (0.000 mm³ overlap) against their 4 target curved hex tiles.
  - `wall_install` suction platen reaches `Y = 739.70 mm` (vs. Starship outer tile surface `740.00 mm`).
  - `tile_pick` suction platen clears the extended shuttle tile at `0.398 mm` (`0.000 mm³` overlap) with shuttle centered at `(0, 390.00, −155.00) mm`.
  - Held replacement tile in the servicing scene sits centered at `(0, 662.50, 50.00) mm`, **74.85 mm** in front of the 3 exposed stainless pins.
- **Visual Review**: Verified via studio `--preview` and orthographic snapshots in `tmp/` (`drone_hero_front.png`, `drone_hero_rear.png`, `drone_pose_flight.png`, `drone_pose_pick.png`, `drone_side.png`, `scene_hero_iso_v2.png`, `scene_hero_side_v2.png`, `scene_top.png`).

## Key assumptions & scope not covered by checks:

- Standard Starship hex tile assumed as 240 mm flat-to-flat × 24 mm thick with 4 mm inter-tile gaps and 3 retention pins on a Ø120 mm PCD on a 9.0 m diameter (R=4500 mm) cylindrical barrel.
- Hollow/enclosed modules (canopy, avionics box, batteries, vacuum tanks/pump, carbon booms, harmonic tilt actuators, duct shrouds, and low-density silica tiles) use declared aerospace mass budgets (`mass(...)`) rather than solid-block metal/resin densities.
- Interference was verified at all 6 named poses plus 5 sampled timestamps of `service_cycle`, not continuously across every millisecond of the path. Aerodynamic rotor-wall downwash (CFD), structural stress/deflection under wind or pry loads (FEA), wiring/pneumatic tubing harnesses, and manufacturing DFM checks (no specific process was requested) were not run.

If you'd like to take this further, I can export **STEP/STL/GLB** deliverables, run **FEA** on the manipulator arm or thruster booms under tile-extraction loads, generate engineering drawings, or render photoreal **Blender hero shots / turntables**.

scene_hero_side
![](../../../../../../CAD-models/starship-heatshield-servicing-drone/tmp/scene_hero_side.png)

scene_hero_side_v2
![](../../../../../../CAD-models/starship-heatshield-servicing-drone/tmp/scene_hero_side_v2.png)

scene_hero_iso
![](../../../../../../CAD-models/starship-heatshield-servicing-drone/tmp/scene_hero_iso.png)

scene_hero_iso_v2
![](../../../../../../CAD-models/starship-heatshield-servicing-drone/tmp/scene_hero_iso_v2.png)

scene_closeup_bay
![](../../../../../../CAD-models/starship-heatshield-servicing-drone/tmp/scene_closeup_bay.png)

scene_top
![](../../../../../../CAD-models/starship-heatshield-servicing-drone/tmp/scene_top.png)

drone_hero_front
![](../../../../../../CAD-models/starship-heatshield-servicing-drone/tmp/drone_hero_front.png)

drone_hero_rear
![](../../../../../../CAD-models/starship-heatshield-servicing-drone/tmp/drone_hero_rear.png)

drone_pose_flight
![](../../../../../../CAD-models/starship-heatshield-servicing-drone/tmp/drone_pose_flight.png)

drone_pose_pick
![](../../../../../../CAD-models/starship-heatshield-servicing-drone/tmp/drone_pose_pick.png)

drone_side
![](../../../../../../CAD-models/starship-heatshield-servicing-drone/tmp/drone_side.png)

chassis_front_iso
![](../../../../../../CAD-models/starship-heatshield-servicing-drone/tmp/chassis_front_iso.png)

chassis_rear_iso
![](../../../../../../CAD-models/starship-heatshield-servicing-drone/tmp/chassis_rear_iso.png)

end_effector_iso
![](../../../../../../CAD-models/starship-heatshield-servicing-drone/tmp/end_effector_iso.png)

magazine_ext
![](../../../../../../CAD-models/starship-heatshield-servicing-drone/tmp/magazine_ext.png)

manipulator_install
![](../../../../../../CAD-models/starship-heatshield-servicing-drone/tmp/manipulator_install.png)

manipulator_pick
![](../../../../../../CAD-models/starship-heatshield-servicing-drone/tmp/manipulator_pick.png)

nacelle_iso
![](../../../../../../CAD-models/starship-heatshield-servicing-drone/tmp/nacelle_iso.png)

perch_leg_iso
![](../../../../../../CAD-models/starship-heatshield-servicing-drone/tmp/perch_leg_iso.png)

tile_bottom
![](../../../../../../CAD-models/starship-heatshield-servicing-drone/tmp/tile_bottom.png)
