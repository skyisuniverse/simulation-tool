# Human Habitat for Mars

[Human Habitat for Mars - CAD Model](../../../../../../CAD-models/mars-human-habitat) (generated with [text-to-cad](ideas/techstack/text-to-cad/text-to-cad.md))

[Human Habitat for Mars - CAD Model - Screenshots](../../../../../../CAD-models/mars-human-habitat/tmp)

## Live CAD Viewer Links

- **Full Articulated Habitat** (`mars_habitat`)
- **Architectural Cutaway** (`mars_habitat_cutaway`)
- **Standalone Two-Level Interior** (`interior_decks`)

## Architecture & Key Engineering Specs

- **Overall Envelope**: `20.54 m (X) × 13.89 m (Y) × 12.05 m (Z)` (`185` parts in `mars_habitat`; `179` parts in `mars_habitat_cutaway`).
- **Pressurized Volume**: `339.4 m³` total (`309.2 m³` main pressure core + `20.3 m³` EVA airlock + `9.9 m³` rover docking tunnel), providing `84.9 m³` **per crew member** (4 crew).
- **Radiation & Thermal Protection**:
  - **Outer Carapace**: `450 mm` thick 3D-printed sintered Martian basalt regolith vault (`630 mm` at its 12 aerodynamic buttress ribs) with horizontal print-strata bands and overhead window radiation brow visors.
  - **Thermal Isolation**: Elevated `1.25 m` above Martian ground on a 6-leg self-leveling hexapod foundation ring, with a `139.7–162.6 mm` standoff airgap and titanium standoff struts between the regolith carapace and the `150 mm` **Al-Li 2195** pressure hull.
  - **SPE Storm Shelter Core**: Central annular `320 mm` translucent water-wall core holding `5.80 m³` (`5,800 L`) of water shielding surrounding a `1.44 m` diameter central refuge trunk.
- **Two-Level Human Interior**:
  - **Level 1** (`Z = 2,100 mm`, `2,600 mm` **clear headroom**): 3 four-tier vertical hydroponic crop bays with overhead grow-LED bars, curved astrobiology/geology science lab with sample containment glovebox & telemetry display, rear ISPR ECLSS racks, under-deck greywater recovery tanks, and airlock/rover transfer corridors.
  - **Level 2** (`Z = 4,850 mm`, **vaulted up to** `10,060 mm` **armored 8-facet Observation Cupola**): 14-tread cantilevered helical staircase with safety balustrade, 3-screen Mission Command & Rover Teleop Bridge, 4-seat Crew Wardroom dining table, compact Mars-G exercise station, and **4 private crew sleep cabins** with warm birch bunks and acoustic privacy partitions.
- **EVA, Rover Docking, Power, Thermal & Comms**:
  - `+X` **Dual-Chamber EVA Airlock & Suitports**: Twin rear-entry Mars suitport bays with docked gold-visored EVA suits standing on cantilevered donning stirrups, articulated outer pressure hatch, grated EVA porch with safety handrails, and deployable cleated boarding ramp.
  - `-X` **Pressurized Rover / Expansion Docking Tunnel**: Gold-MLI wrapped tunnel ending in an androgynous petaled berthing collar and articulated armored dust shutter.
  - `+Y` **ISRU/ECLSS Skid, Thermal Radiators & Solar Wings**: Elevated utility skid with insulated gold-MLI umbilical conduits, LOX/LCH4 cryo spheres, H2O/N2 buffer vessels, Sabatier/MOXIE reactor & CO2 dust-filter intake, central vertical louvered thermal radiators, and twin elevated 2-bay solar wings (`19.27 m²` active PV cell area).
  - **Roof Comms & Meteorology Suite**: 2-axis `2.1 m` parabolic X/Ka-band high-gain dish antenna, UHF helical mast with anemometer boom, and 4 cupola navigation strobes.

## Articulated Mechanisms, Poses & Playable Sequences

Both `mars_habitat` and `mars_habitat_cutaway` include **7 articulated** `RevoluteJoint`s:

- `eva_hatch` (`0°` to `95°`), `eva_ramp` (`0°` deployed to `115°` stowed), `rover_shutter` (`0°` to `95°`)
- `solar_port` & `solar_starboard` (`-85°` to `+85°` sun tracking / vertical dust-storm stow)
- `comms_azimuth` (`-180°` to `+180°`) & `comms_elevation` (`0°` to `82°`)

Named Mission States: `operational`, `eva_egress`, `rover_docking`, `dust_storm_safe`
Playable Sequences (Motions): `eva_sortie` (`6 s`), `dust_storm_safing` (`8.5 s`), `full_mission_cycle` (`11 s`)

## Project Files Created

- [spec.py](../../../../../../CAD-models/mars-human-habitat/src/spec.py) — Shared coordinate datums, clearances, and PBR material/color library
- [foundation.py](../../../../../../CAD-models/mars-human-habitat/src/foundation.py) — Hexapod foundation ring beam, 6 self-leveling landing legs, anchors
- [pressure_hull.py](../../../../../../CAD-models/mars-human-habitat/src/pressure_hull.py) — Al-Li 2195 pressure vessel, external ring frames, viewports, 8-facet cupola (full & cutaway)
- [regolith_shield.py](../../../../../../CAD-models/mars-human-habitat/src/regolith_shield.py) — Sintered Martian basalt carapace, buttress ribs, brow visors, standoff struts (full & cutaway)
- [airlock_module.py](../../../../../../CAD-models/mars-human-habitat/src/airlock_module.py) — `+X` EVA airlock, twin suitports & docked suits, hatch, porch, ramp & `-X` rover docking tunnel
- [interior_decks.py](../../../../../../CAD-models/mars-human-habitat/src/interior_decks.py) — Water-wall storm shelter, Level 1 & 2 decks, helical stairs, hydroponics, lab, bridge, wardroom, gym, 4 crew cabins
- [power_thermal_eclss.py](../../../../../../CAD-models/mars-human-habitat/src/power_thermal_eclss.py) — `+Y` ISRU/ECLSS cryo tank skid, umbilical bridge, thermal radiators, twin solar wings
- [comms_mast.py](../../../../../../CAD-models/mars-human-habitat/src/comms_mast.py) — 2-axis high-gain dish antenna, UHF/weather boom, cupola nav beacons
- [assembly.py](../../../../../../CAD-models/mars-human-habitat/src/assembly.py) — Master `mars_habitat` and `mars_habitat_cutaway` assemblies with mission poses & sequences
- [.gitignore](../../../../../../CAD-models/mars-human-habitat/.gitignore) — Standard CAD export/scratch ignore rules
- [check_habitat.py](../../../../../../CAD-models/mars-human-habitat/tmp/check_habitat.py) — Quantitative geometry and human-factors verification script

## Verification Summary & Assumptions

- **Exact B-rep Interference** (`cad model interference`):
  - `mars_habitat`: **PASS** — `0` overlapping pairs across all `185` parts (`3,037` bounding-box pairs tested) across all 5 poses (`as built`, `operational`, `eva_egress`, `rover_docking`, `dust_storm_safe`).
  - `mars_habitat_cutaway`: **PASS** — 0 overlapping pairs across all `179` parts (`2,787 pairs`) across all 5 poses.
- **Geometry & Dimensional Checks (`check_habitat.py`)**:
  - `0` inverted solids across all `185` leaf parts.
  - All 6 foundation footpads and deployed EVA boarding ramp toe grounded on `Z = 0.00 mm`.
  - Level 1 clear headroom verified at 2,600.0 mm; Level 2 deck verified at `Z = 4,850.0 mm`.
  - Hull-to-regolith airgap verified at `162.6 mm` (`139.7 mm` outside hull frames).
- **Visual Snapshot Review**: Verified exterior front-right, rear utility spine, top plan, cutaway front & iso, standalone interior, `eva_egress`, `rover_docking`, and `dust_storm_safe` renders in `tmp/` with zero mesher warnings.
- **Assumptions & Unchecked Scope**:
  - Interference was verified at the 5 discrete mission poses, not continuously at intermediate timestamps between sequence keyframes.
  - Structural hulls, cryo spheres, and MLI thermal collars are modeled as clean solid-wall CAD volumes for architectural clarity, so raw `cad model inspect` solid mass (`467 t` including `161 t` of in-situ sintered regolith) overstates actual flight dry mass of hollow honeycomb/foil aerospace components.
  - Structural FEA under `70–101 kPa` cabin pressure / Martian wind loads, thermal/radiation transport analysis, and process-specific DFM checks were not run; let me know if you want to run a static stress study, export STEP/GLB/STL deliverables, generate dimensioned engineering drawings, or render photorealistic Blender shots on Martian terrain.

---

![](../../../../../../CAD-models/mars-human-habitat/tmp/1.jpg)

![](../../../../../../CAD-models/mars-human-habitat/tmp/2.jpg)

![](../../../../../../CAD-models/mars-human-habitat/tmp/3.jpg)

![](../../../../../../CAD-models/mars-human-habitat/tmp/4.jpg)

![](../../../../../../CAD-models/mars-human-habitat/tmp/5.jpg)

![](../../../../../../CAD-models/mars-human-habitat/tmp/6.jpg)

![](../../../../../../CAD-models/mars-human-habitat/tmp/7.jpg)

![](../../../../../../CAD-models/mars-human-habitat/tmp/8.jpg)

![](../../../../../../CAD-models/mars-human-habitat/tmp/9.jpg)

![](../../../../../../CAD-models/mars-human-habitat/tmp/10.jpg)

![](../../../../../../CAD-models/mars-human-habitat/tmp/11.jpg)

![](../../../../../../CAD-models/mars-human-habitat/tmp/12.jpg)

![](../../../../../../CAD-models/mars-human-habitat/tmp/13.jpg)

![](../../../../../../CAD-models/mars-human-habitat/tmp/14.jpg)

![](../../../../../../CAD-models/mars-human-habitat/tmp/15.jpg)

![](../../../../../../CAD-models/mars-human-habitat/tmp/16.jpg)

![](../../../../../../CAD-models/mars-human-habitat/tmp/17.jpg)

![](../../../../../../CAD-models/mars-human-habitat/tmp/18.jpg)

final_cutaway_iso
![](../../../../../../CAD-models/mars-human-habitat/tmp/final_cutaway_iso.png)

interior_iso
![](../../../../../../CAD-models/mars-human-habitat/tmp/interior_iso.png)

cutaway_front
![](../../../../../../CAD-models/mars-human-habitat/tmp/cutaway_front.png)

cutaway_hero
![](../../../../../../CAD-models/mars-human-habitat/tmp/cutaway_hero.png)

final_cutaway_front
![](../../../../../../CAD-models/mars-human-habitat/tmp/final_cutaway_front.png)

final_hero_front_right
![](../../../../../../CAD-models/mars-human-habitat/tmp/final_hero_front_right.png)

final_hero_rear
![](../../../../../../CAD-models/mars-human-habitat/tmp/final_hero_rear.png)

final_pose_eva
![](../../../../../../CAD-models/mars-human-habitat/tmp/final_pose_eva.png)

final_pose_storm
![](../../../../../../CAD-models/mars-human-habitat/tmp/final_pose_storm.png)

hab_eva_open
![](../../../../../../CAD-models/mars-human-habitat/tmp/hab_eva_open.png)

hab_iso_front
![](../../../../../../CAD-models/mars-human-habitat/tmp/hab_iso_front.png)

hab_iso_rear
![](../../../../../../CAD-models/mars-human-habitat/tmp/hab_iso_rear.png)

hab_rover_dock
![](../../../../../../CAD-models/mars-human-habitat/tmp/hab_rover_dock.png)

hab_storm_safe
![](../../../../../../CAD-models/mars-human-habitat/tmp/hab_storm_safe.png)

hab_top
![](../../../../../../CAD-models/mars-human-habitat/tmp/hab_top.png)
