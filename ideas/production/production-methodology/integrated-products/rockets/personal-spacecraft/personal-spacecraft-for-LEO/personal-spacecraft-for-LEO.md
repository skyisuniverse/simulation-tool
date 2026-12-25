# Personal Spacecraft for LEO

[Personal Spacecraft for LEO - CAD Model](../../../../../../../CAD-models/personal-spacecraft-for-LEO) (generated with [text-to-cad](ideas/techstack/text-to-cad/text-to-cad.md))

[Personal Spacecraft for LEO - CAD Model - Screenshots](../../../../../../../CAD-models/personal-spacecraft-for-LEO/tmp)

**Vesper-1**, a single-occupant personal Low Earth Orbit (LEO) spacecraft engineered for a 5-day nominal (7-day maximum) stay at 400 km circular LEO and safe return to Earth, complete with a full aerospace engineering specification and a parametric, articulated 3D CAD assembly.

## Interactive 3D CAD Viewer

Open any of these models directly in your browser (the orbital and full spacecraft models include interactive sliders for all mechanisms, 5 named mission states, and a playable `mission_profile` animation):

- **Vesper-1 Orbital Configuration** (`vesper1_orbit`) — solar wings deployed 7.56 m, hinged nose cone open 110° exposing the panoramic cupola, Ka-band dish deployed
- **Vesper-1 Full Articulated Stack** (`vesper1_spacecraft`) — stowed `launch_pad` default with `boarding`, `orbit_cruise`, `reentry`, `touchdown` states & `mission_profile` sequence
- **Vesper-1 Interior Cutaway** (`vesper1_cutaway`) — 110° cutaway exposing the pressurized cabin, reclined pilot couch, glass cockpit, sub-floor ECLSS/COPV bay, parachute bay, and Service Module propulsion core

## Engineering Architecture Summary

Full calculations, subsystem tables, and EDL sequence are documented in [DESIGN.md](../../../../../../../CAD-models/personal-spacecraft-for-LEO/DESIGN.md).

| Parameter | Specification |
| --- | --- |
| Vehicle Architecture | Reusable blunt-body lifting Crew Module (CM) + separable Orbital Service Module (SM); launched atop a medium-lift commercial booster (1,920 mm payload adapter, 2.64 m stowed envelope) |
| Crew & Habitability | 1 occupant (5th–95th percentile, up to 1.93 m) + 50 kg cargo; 2.30 m base diameter, 4.2 m³ internal pressurized volume, 890 mm panoramic borosilicate nose cupola |
| Stack Dimensions | 5,072 mm stacked height (`Z = -2,220` to `+2,852 mm`), 2,300 mm capsule max diameter, 7,556 mm deployed solar wingspan, 3,288 mm landing stance |
| Mass Budget | 2,750 kg total wet mass (1,730 kg CM wet / ~1,480 kg entry mass + 1,020 kg SM wet with 470 kg propellant) |
| Propulsion & Δv | Non-toxic storable 92% High-Test Peroxide (HTP) + RP-1 (Isp≈325 sI_{\\text{sp}} \\approx 325\\text{ s}Isp​≈325 s vac); 12 kN gimbaled C-103 niobium OMS engine delivers 597 m/s Δv (circularization, orbital excursions, 105 m/s deorbit + 197 m/s reserve). Four flush abort/retro pods (8× 25 kN canted thrusters) provide 190 kN pad-to-orbit launch escape |
| Power & Thermal | Two 2-panel accordion GaAs solar wings (4.76 m², 1,350 W EOL, ~730 W orbit-average vs 480 W load), 30 kWh Li-ion storage (18 kWh SM + 12 kWh CM), 5.5 m² AZ-93 body radiators |
| Reentry & Landing | Guided offset-CG lifting entry (L/D≈0.28L/D \\approx 0.28L/D≈0.28, β≈264 kg/m2\\beta \\approx 264\\text{ kg/m}^2β≈264 kg/m2, peak load ≤3.8 g\\le 3.8\\text{ g}≤3.8 g), PICA-3 ablative heat shield, 2× drogue + 3× main ringsail chutes, 4× deployable crush-core landing legs (158 mm heat shield clearance) + optional terminal retro-assist |

## Project Files Written

- [DESIGN.md](../../../../../../../CAD-models/personal-spacecraft-for-LEO/DESIGN.md) — Complete mission, mass, Δv, ECLSS, power/thermal, propulsion, and EDL design document
- [spec.py](../../../../../../../CAD-models/personal-spacecraft-for-LEO/src/lib/spec.py) — Shared parametric dimensions, OML equations, clearance targets, and color palette
- [heat_shield.py](../../../../../../../CAD-models/personal-spacecraft-for-LEO/src/heat_shield.py) — Spherical PICA-3 ablative heat shield (with tile grooves), Ti-6Al-4V honeycomb carrier, and chine separation ring with landing-leg clevises
- [pressure_hull.py](../../../../../../../CAD-models/personal-spacecraft-for-LEO/src/pressure_hull.py) — Conical ceramic/SPAM TPS aeroshell, Al-Li 2195 stiffened pressure vessel, port/cockpit viewports, dorsal raceway, 4× twin-nozzle abort pods, and upper RCS clusters
- [nose_assembly.py](../../../../../../../CAD-models/personal-spacecraft-for-LEO/src/nose_assembly.py) — Panoramic borosilicate cupola dome, titanium docking/star-tracker/LiDAR ring, and hinged ogive nose cone with dark RCC thermal tip
- [crew_hatch.py](../../../../../../../CAD-models/personal-spacecraft-for-LEO/src/crew_hatch.py) — Conical starboard pressure hatch with integral borosilicate window, latch handle, and slant-axis hinges
- [cabin_interior.py](../../../../../../../CAD-models/personal-spacecraft-for-LEO/src/cabin_interior.py) — Sub-floor battery/O₂/N₂/water/avionics bay, reclined carbon-composite crew couch with cushions and twin 3-DOF controllers, dual-OLED glass cockpit with abort T-handle, port ECLSS/galley rack with CO₂ scrubbers, IVA handrails, and upper annular parachute bay
- [landing_legs.py](../../../../../../../CAD-models/personal-spacecraft-for-LEO/src/landing_legs.py) — Articulated carbon-composite strut, titanium oleo damper, and crush-core footpad (instanced 4×)
- [service_module.py](../../../../../../../CAD-models/personal-spacecraft-for-LEO/src/service_module.py) — Composite trunk, launch adapter ring, curved AZ-93 radiators, gold MLI bulkhead, central thrust tube, shear webs, 4× HTP/RP-1 propellant tanks, He pressurant spheres, SM batteries, 12 kN OMS engine, 4× SM RCS quads, and deployable Ka-band HGA dish
- [solar_arrays.py](../../../../../../../CAD-models/personal-spacecraft-for-LEO/src/solar_arrays.py) — Accordion-folding 2-panel GaAs solar wing with titanium yoke and silver bus grid (instanced port/starboard)
- [assembly.py](../../../../../../../CAD-models/personal-spacecraft-for-LEO/src/assembly.py) — Root vesper1_spacecraft, vesper1_orbit, and vesper1_cutaway assemblies (124 parts, 12 joints, 2 couplings, 5 states, 1 sequence)
- [check_spacecraft.py](../../../../../../../CAD-models/personal-spacecraft-for-LEO/tmp/check_spacecraft.py) — Automated geometric envelope and clearance verification script

## Verification Results

**1. Exact Interference Check** (`cad model interference`):

  - **PASS (`OK`): 0 overlapping pairs across all 124 parts at 6 poses** (`launch_pad` as-built, `boarding`, `orbit_cruise`, `reentry`, `touchdown`, and mid-deployment `mission_profile@5.5`; 1,728 bounding-box-meeting pairs evaluated, 0 unmeasured).

**2. Geometric & Clearance Check** (`cad run tmp/check_spacecraft.py`):

  - **PASS**: Stacked envelope `2,490 × 2,634 × 5,072 mm`; heat shield → SM MLI bulkhead clearance **65.0 mm**; heat shield → SM trunk skirt clearance **17.3 mm**; cupola dome → closed nose cone clearance **175.3 mm**; `orbit_cruise` deployed solar wingspan **7,556 mm (7.56 m)**; `touchdown` heat shield ground clearance **158.3 mm** with all four footpads coplanar `at Z = -158.3 mm` (`R = 1,644 mm` stance radius).

**3. Visual Snapshot Review**:

  - Verified rendered preview and shaded views across `launch_pad`, `boarding`, `orbit_cruise` (front & rear), `touchdown` (side & underside heat shield), and `vesper1_cutaway` ([tmp/01_launch_pad.png](../../../../../../../CAD-models/personal-spacecraft-for-LEO/tmp/01_launch_pad.png) through [tmp/07_touchdown_heatshield.png](../../../../../../../CAD-models/personal-spacecraft-for-LEO/tmp/07_touchdown_heatshield.png)).

## Assumptions & Scope Not Covered by Checks

- **Launch Access**: Assumes launch on a commercial medium-lift vehicle (not SSTO) to keep a 1-person LEO spacecraft physically viable.

- **Mass Estimation**: The analytical mass budget in [DESIGN.md](../../../../../../../CAD-models/personal-spacecraft-for-LEO/DESIGN.md) (**2,750 kg**) accounts for hollow honeycomb panels, thin-walled COPVs, and low-density PICA-3/Kapton MLI; raw CAD volume-times-bulk-density (`cad model inspect` reports **~9,196 kg**) overweights solid-modeled batteries, tanks, MLI disks, and unpocketed skins.

- **Unchecked Regimes**: Interference was verified at the 6 discrete poses above (not continuously across every intermediate timestamp of `mission_profile`). No manufacturing DFM check (no single fab process specified), no structural FEA, no hypersonic CFD/thermal ablation simulation, and no 6-DOF trajectory simulation were run.

## Possible Next Steps

- Run **FEA stress analysis** on the Al-Li 2195 pressure vessel (under 101.3 kPa cabin pressure + 8 g abort load) or the landing leg struts at touchdown.
- Generate **dimensioned engineering drawings (PDF)** or export **STEP / GLB / STL** deliverables.
- Render **photorealistic Blender hero shots or an orbital turntable video** of Vesper-1.
- Tune the architecture (e.g., 2-person cabin, longer 14-day mission, docking adapter focus, or propulsive-only landing).
  
01_launch_pad
![](../../../../../../../CAD-models/personal-spacecraft-for-LEO/tmp/01_launch_pad.png)

02_boarding_hatch
![](../../../../../../../CAD-models/personal-spacecraft-for-LEO/tmp/02_boarding_hatch.png)

03_orbit_cruise_front
![](../../../../../../../CAD-models/personal-spacecraft-for-LEO/tmp/03_orbit_cruise_front.png)

04_orbit_cruise_rear
![](../../../../../../../CAD-models/personal-spacecraft-for-LEO/tmp/04_orbit_cruise_rear.png)

05_touchdown_legs
![](../../../../../../../CAD-models/personal-spacecraft-for-LEO/tmp/05_touchdown_legs.png)

06_cutaway_interior
![](../../../../../../../CAD-models/personal-spacecraft-for-LEO/tmp/06_cutaway_interior.png)

06b_cutaway_open
![](../../../../../../../CAD-models/personal-spacecraft-for-LEO/tmp/06b_cutaway_open.png)

06c_cutaway_cabin
![](../../../../../../../CAD-models/personal-spacecraft-for-LEO/tmp/06c_cutaway_cabin.png)

07_cutaway_solid
![](../../../../../../../CAD-models/personal-spacecraft-for-LEO/tmp/07_cutaway_solid.png)

07_touchdown_heatshield
![](../../../../../../../CAD-models/personal-spacecraft-for-LEO/tmp/07_touchdown_heatshield.png)
