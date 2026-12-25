# Human habitat for Space

[Human habitat for Space - CAD Model](../../../../../../CAD-models/space-human-habitat) (generated with [text-to-cad](ideas/techstack/text-to-cad/text-to-cad.md))

[Human habitat for Space - CAD Model - Screenshots](../../../../../../CAD-models/space-human-habitat/tmp)

**Aurelia-1**, a full-scale parametric 3D CAD model of a 12-crew rotating artificial-gravity orbital human space habitat, complete with an interactive exterior assembly, an architectural interior cutaway, live kinematics, and engineering verification.

## Live CAD Viewer Links

- **Complete Articulated Space Habitat (`space_habitat`, 608 parts)**

- **Architectural Interior Cutaway (`space_habitat_cutaway`, 542 parts)**


## Design Highlights & Measured Specifications

- **Overall Envelope**: `54.40 m` solar wingspan × `34.40 m` radiator span × `20.04 m` axial height (`54,400 × 34,400 × 20,042 mm`).
- **Rotating Artificial-Gravity Centrifuge Ring (`31.74 m` outer diameter, `15.52 m` floor radius)**:
  - **Generates 0.39 g (Mars-equivalent)** at `4.75 RPM` (`0.28 g` at `4.0 RPM`, `0.52 g` at `5.5 RPM`).
  - **Pressurized Volume**: `1,274.1 m³` total (`1,012.6 m³` in the ring + `261.5 m³` in the spokes & zero-G core; `~106 m³`/crew across 12 crew), `276.9 m²` usable flat deck area, `3.14 m` floor-to-ceiling headroom.
  - 12-bay chamfered-octagonal pressure hull (`180 mm` wall), 12 external titanium structural ribs, standoff ceramic-white Whipple MMOD shields (`25 mm` gap), and 48 recessed panoramic borosilicate viewports (`24` zenith, `24` nadir).
- **Four-Quadrant Human-Factors Interior** (seated on the radially outward centrifugal floor with a continuous `360°` zenith-side promenade and 8 radial pressure-isolation bulkheads):
  - **Q1** (`11°–79°`): 6 twin-berth private crew staterooms (biophilic maple partitions, stacked berths, personal desks, displays, wardrobes).
  - **Q2** (`101°–169°`): 4 three-tier bioregenerative hydroponic aero-grow racks with LED grow lights, 3 promenade herb planters, crew galley, and a 6-seat panoramic wardroom dining lounge.
  - **Q3** (`191°–259°`): Countermeasures gym (2 space treadmills + ARED resistive exercise machine), partitioned medical infirmary (examination berth, CT/MRI diagnostic arch, vital-signs monitor, supply cabinets), and 2 frosted-glass zero-loss hygiene stalls.
  - **Q4** (`281°–349°`): 3-station mission operations flight bridge, tactical orbital display table, 4 ISPR science payload racks, biological containment glovebox, 3D-printer workshop, and an armored SPE solar-storm radiation shelter alcove.
- **Non-Rotating Zero-G Central Spine, Power & Thermal**:
  - **Zenith (`+Z`)**: Rotary magnetic bearing/seal stator core, multi-port docking node with 3 IDSS-style ports (1 axial + 2 radial along ±Y), and twin angled CFRP booms with Ka-band parabolic comms dishes.
  - **Nadir (`-Z`)**: Counter-rotating momentum compensation flywheel housing, microgravity/ECLSS service core with 8 external spherical COPV cryogenic O₂/N₂ tanks, 4 orbital reboost & RCS thruster pods, and an Earth-facing 7-window geodesic **Nadir Observation Cupola** with 6 deployed MMOD shutters.
  - **Power & Thermal**: Fixed aluminum space-frame truss stubs with Li-Ion battery IEAs & SARJ drives (`Z = +5.90 m`) supporting `54.4 m` span triple-junction solar wings (`~95–105 kW` BOL), plus orthogonal white ribbed ammonia ATCS radiator wings (`34.4 m` span at `Z = -5.60 m`).
- **Articulation & Live Viewer Controls**:
  - **Joints**: `ring_spin` **(`±360°` about Z)**, `solar_stbd_alpha` & `solar_port_alpha` **(`±180°` about X)**.
  - **Named States**: `nominal`, `flat_stowed`, `spin_90`, `sun_track_60`, `edge_on_90`.
  - **Motion Sequence**: `orbital_ops` **(`12 s` constant-RPM full `360°` centrifuge spin + solar tracking)**.
  - **Editable Parameters**: `solar_tilt_deg` and `ring_phase_deg` in [assembly.py](../../../../../../CAD-models/space-human-habitat/src/assembly.py).


## Files Created

- [README.md](../../../../../../CAD-models/space-human-habitat/README.md) — Engineering specifications, subsystem breakdown, verification report, and CLI usage.
- [spec.py](../../../../../../CAD-models/space-human-habitat/src/spec.py) — Master dimensions, profile offsets, curved-floor clearance math, and PBR spacecraft materials.
- [central_spine.py](../../../../../../CAD-models/space-human-habitat/src/central_spine.py) — Non-rotating zero-G spine, IDSS docking ports, comms dishes, flywheel, cryo tanks, RCS pods, and Nadir Cupola.
- [centrifuge_ring.py](../../../../../../CAD-models/space-human-habitat/src/centrifuge_ring.py) — Full & cutaway 12-bay pressurized centrifuge ring, ribs, Whipple shields, and 48 viewports.
- [spokes_and_hub.py](../../../../../../CAD-models/space-human-habitat/src/spokes_and_hub.py) — Rotating transfer hub drum, 4 pressurized spokes, conduits, lift rails, and 16 diagonal CFRP V-brace struts.
- [interior.py](../../../../../../CAD-models/space-human-habitat/src/interior.py) — Complete 4-quadrant human-scale interior layout.
- [power_thermal.py](../../../../../../CAD-models/space-human-habitat/src/power_thermal.py) — Solar truss core, port/starboard articulating PV wings, and orthogonal ammonia radiators.
- [assembly.py](../../../../../../CAD-models/space-human-habitat/src/assembly.py) — Root articulated space_habitat and space_habitat_cutaway assemblies.
- [.gitignore](../../../../../../CAD-models/space-human-habitat/.gitignore) — Standard CAD export & scratch exclusions.

## Verification Performed & Assumptions

- **Interference Checks (`cad model interference`)**:
  - `space_habitat`: **PASS** (`0` overlapping pairs across `608` parts at 5 poses: as-built, `spin_90`, `sun_track_60`, `edge_on_90`, and `orbital_ops@6`; `8,118` bounding-box pairs evaluated, `0` unmeasured).
  - `space_habitat_cutaway`: **PASS** (`0` overlapping pairs across `542` parts at 3 poses: as-built, `spin_90`, and `sun_track_60`).

- **Exact B-Rep Contact & Clearance Suite ([verify_habitat.py](../../../../../../CAD-models/space-human-habitat/tmp/verify_habitat.py))**:
  - Rotary seal bearing clearance (`rotary_seal_stator <-> rotating_hub_drum`): `70.00 mm`.
  - SARJ alpha rotary gap (`stator <-> rotor`): `60.00 mm`.
  - Centrifuge-to-radiator clearance: `2,080.0 mm`.
  - Centrifuge-to-solar-wing clearance at extreme `90°` edge-on tilt (`edge_on_90`): `380.0 mm` (unobstructed full-`360°` sun tracking).
  - All primary structural mating interfaces (truss collars, zenith IDSS adapter, hub-to-spoke and spoke-to-ring saddle joints, cupola base): `0.000 mm` flush contact.
- **Visual Review**: Verified multi-angle CAD snapshots and studio previews 
  - ([habitat_preview.png](CAD-models/space-human-habitat/tmp/habitat_preview.png), 
  - [cutaway_preview.png](CAD-models/space-human-habitat/tmp/cutaway_preview.png), 
  - [cutaway_top.png](CAD-models/space-human-habitat/tmp/cutaway_top.png), 
  - [habitat_nadir.png](CAD-models/space-human-habitat/tmp/habitat_nadir.png), 
  - [habitat_posed_track60.png](CAD-models/space-human-habitat/tmp/habitat_posed_track60.png)).
- **Assumptions / Scope Not Checked**:
  - No specific fabrication process was requested, so no DFM check was run and no process draft/reliefs were added.
  - Some conceptual sub-volumes (cryo COPV spheres, battery IEA boxes, and the `180 mm` composite pressure/water-shield hull wall) are modeled as solid aluminum/titanium for CAD clarity, so raw volume-integrated mass (`~1,444 t` via `cad model inspect`) overstates true flight dry mass.
  - Interference was verified at discrete poses rather than every continuous intermediate timestamp of `orbital_ops`, though the verified radial/axial clearances guarantee collision-free `360°` travel.

Let me know if you'd like to export STEP/GLB/STL files, run a Blender photoreal render or turntable, adjust the habitat scale or crew layout, or run a structural FEA study on any component!



---

![](../../../../../../CAD-models/space-human-habitat/tmp/1.jpg)

![](../../../../../../CAD-models/space-human-habitat/tmp/2.jpg)

![](../../../../../../CAD-models/space-human-habitat/tmp/3.jpg)

![](../../../../../../CAD-models/space-human-habitat/tmp/4.jpg)

![](../../../../../../CAD-models/space-human-habitat/tmp/5.jpg)

![](../../../../../../CAD-models/space-human-habitat/tmp/6.jpg)

![](../../../../../../CAD-models/space-human-habitat/tmp/7.jpg)

![](../../../../../../CAD-models/space-human-habitat/tmp/8.jpg)

![](../../../../../../CAD-models/space-human-habitat/tmp/9.jpg)

![](../../../../../../CAD-models/space-human-habitat/tmp/10.jpg)

![](../../../../../../CAD-models/space-human-habitat/tmp/11.jpg)

![](../../../../../../CAD-models/space-human-habitat/tmp/12.jpg)

![](../../../../../../CAD-models/space-human-habitat/tmp/13.jpg)

![](../../../../../../CAD-models/space-human-habitat/tmp/14.jpg)

![](../../../../../../CAD-models/space-human-habitat/tmp/15.jpg)

![](../../../../../../CAD-models/space-human-habitat/tmp/16.jpg)

![](../../../../../../CAD-models/space-human-habitat/tmp/17.jpg)

![](../../../../../../CAD-models/space-human-habitat/tmp/18.jpg)

![](../../../../../../CAD-models/space-human-habitat/tmp/19.jpg)

![](../../../../../../CAD-models/space-human-habitat/tmp/20.jpg)

![](../../../../../../CAD-models/space-human-habitat/tmp/21.jpg)

habitat_preview
![](../../../../../../CAD-models/space-human-habitat/tmp/habitat_preview.png)

cutaway_preview
![](../../../../../../CAD-models/space-human-habitat/tmp/cutaway_preview.png)

cutaway_top
![](../../../../../../CAD-models/space-human-habitat/tmp/cutaway_top.png)

habitat_front
![](../../../../../../CAD-models/space-human-habitat/tmp/habitat_front.png)

habitat_nadir
![](../../../../../../CAD-models/space-human-habitat/tmp/habitat_nadir.png)

cutaway_iso
![](../../../../../../CAD-models/space-human-habitat/tmp/cutaway_iso.png)

habitat_iso
![](../../../../../../CAD-models/space-human-habitat/tmp/habitat_iso.png)

habitat_posed_track60
![](../../../../../../CAD-models/space-human-habitat/tmp/habitat_posed_track60.png)

interior_iso
![](../../../../../../CAD-models/space-human-habitat/tmp/interior_iso.png)

interior_top
![](../../../../../../CAD-models/space-human-habitat/tmp/interior_top.png)

ring_cut_iso
![](../../../../../../CAD-models/space-human-habitat/tmp/ring_cut_iso.png)

ring_iso
![](../../../../../../CAD-models/space-human-habitat/tmp/ring_iso.png)

spine_iso
![](../../../../../../CAD-models/space-human-habitat/tmp/spine_iso.png)

spine_nadir
![](../../../../../../CAD-models/space-human-habitat/tmp/spine_nadir.png)

spine_nadir_v2
![](../../../../../../CAD-models/space-human-habitat/tmp/spine_nadir_v2.png)

spokes_iso
![](../../../../../../CAD-models/space-human-habitat/tmp/spokes_iso.png)
