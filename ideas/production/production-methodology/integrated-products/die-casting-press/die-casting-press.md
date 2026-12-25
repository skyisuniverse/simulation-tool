# Die Casting Press

[Die Casting Press - CAD Model](../../../../../CAD-models/die-casting-press) (generated with [text-to-cad](ideas/techstack/text-to-cad/text-to-cad.md))

[Die Casting Press - CAD Model - Screenshots](../../../../../CAD-models/die-casting-press/tmp)

A 1:1 parametric 3D CAD assembly of a **9,000-ton class Ultra-Large High-Pressure Die-Casting (HPDC) Giga Press** (aligned with IDRA OL 9000 CS-class 3-platen horizontal toggle architecture) with full mechanism kinematics, named operating poses, and a playable 16-second casting cycle.

## Machine Architecture & Written Files

All geometry is modeled in millimetres (+Z up, `Z = 0` factory floor, `X = 0` die parting plane when clamped, `Y = 0` machine centerline):

- [spec.py](../../../../../CAD-models/die-casting-press/src/spec.py) — Shared engineering datums, material/finish palette, and exact analytical 5-point double-toggle kinematic solver (`solve_toggle`, `toggle_joint_deltas`).
- [bed_frame.py](../../../../../CAD-models/die-casting-press/src/bed_frame.py) — Welded clamping & injection box-girder bed frames, 34 floor leveling sole plates, oil/flash catch basin, fixed-platen pedestal, and hardened outer/inner linear guide rails.
- [platens_and_tiebars.py](../../../../../CAD-models/die-casting-press/src/platens_and_tiebars.py) — Three ribbed 4,100 × 4,100 mm cast-steel platens (Fixed, Moving, Tail) with machined T-slot die faces and bronze guide shoes, four Ø550 mm × 12.52 m hard-chrome tie bars (`2,600 × 2,600 mm` clear spacing), front hydraulic lock nuts, and rear motorized die-height sun gear ring + geared tie-bar nuts.
- [toggle_clamping.py](../../../../../CAD-models/die-casting-press/src/toggle_clamping.py) — Twin-deck horizontal 5-point double-toggle linkage (4 rear bellcrank arms, 4 front main arms, 4 crosshead drive links, Ø240 mm / Ø190 mm chrome vertical pins), rail-guided crosshead with Ø340 mm piston rod, rear Ø860 mm hydraulic clamping cylinder with valve manifold & pedestal stand, and moving-platen hydraulic ejector box + knockout plate/pins (`340 mm` stroke).
- [mega_die_set.py](../../../../../CAD-models/die-casting-press/src/mega_die_set.py) — 2,100 mm shut-height H13 tool-steel EV rear-underbody mega-casting die set (Cover & Ejector halves) with 5 hydraulic core-pullers, corner leader pins/bushings, top vacuum chill-vent manifold, thermal manifolds, and a sculpted cast-aluminum EV Rear Underbody Megacasting (crash rails, shock towers, waffle-ribbed floor pan, biscuit & fan runner gate) mounted to the ejector assembly.
- [injection_unit.py](../../../../../CAD-models/die-casting-press/src/injection_unit.py) — Cold-chamber 5S injection unit (`800 mm` lower shot offset): Ø300 mm bore H13 shot sleeve with molten-aluminum pouring funnel and cooling jacket, articulated beryllium-copper plunger tip & chrome rod (1,800 mm stroke), twin injection reaction tie bars, 3-stage injection + rear intensifier cylinders, close-coupled 6-valve servo manifold, and an 8-vessel vertical high-pressure hydraulic accumulator (4× crimson) + nitrogen backup bottle (4× teal) bank with overhead header piping.
- [peripherals_and_safety.py](../../../../../CAD-models/die-casting-press/src/peripherals_and_safety.py) — Perimeter safety portal gantry (open overhead crane hatch above die bay), dual articulated armored-glass sliding safety doors (`4,400 mm` travel, synchronized via `rack_and_pinion_pair`), elevated accumulator service catwalk with double safety-yellow handrails & floor stairs, 4,500 L HPU skid (4× 110 kW servo motor-pumps, twin oil coolers, duplex filters), vacuum surge tank with overhead extraction header into the fixed platen, PLC drive cabinet, and dual-screen operator HMI desk with 3-tier Andon light tower.
- [giga_press.py](../../../../../CAD-models/die-casting-press/src/giga_press.py) — Root articulated `@model` assembly (`256` parts, `13` joints, `1` coupling, `5` named states: `as_built_showcase`, `clamped`, `injection`, `open`, `ejection`, a 16-second `casting_cycle` configuration sequence, and a `giga_press_showcase` GLB animation).
- [.gitignore](../../../../../CAD-models/die-casting-press/.gitignore) — Standard CAD export & scratch ignores.

## Verification Results

All checks ran against the final built document:

- **Overall Envelope & Geometry** (`cad model inspect` + [verify_giga_press.py](../../../../../CAD-models/die-casting-press/tmp/verify_giga_press.py)):
  - Machine bounds: **25,110 × 8,410 × 6,160 mm** (`25.1 m × 8.4 m × 6.2 m`), resting on `Z = 0.0 mm`.
  - Platen width: **4,100.0 mm**; Tie-bar diameter: **550.0 mm**; Tie-bar clear spacing: **2,600.0 × 2,600.0 mm**.
  - Closed die shut height: **2,100.0 mm** (`1.00 mm` nominal parting gap); Moving-platen linear guideway contact gap: 0.0000 mm.
  - Verified strokes: Clamping opening **2,200.0 mm**, Hydraulic ejection **340.0 mm**, Cold-chamber plunger **1,800.0 mm**.
  - Sculpted EV megacasting bounds: **189 × 1,720 × 1,809 mm** (~473 kg solid-equivalent B-rep).
  - No inverted solids reported.

- **Exact Solid-Solid Interference** (`cad model interference`):
  - **PASSED (`OK`) across all 256 parts at 6 poses** (`as_built_showcase`, `clamped`, `injection`, `open`, `ejection`, and mid-closing `casting_cycle@3.0`) — 0 overlapping pairs.
- **Visual Inspection**:
  - Reviewed multi-angle studio previews and orthographic/posed snapshots covering as-built showcase, rear/operator views, top-down toggle articulation (`open` vs `clamped`), closed-door `injection` state, and close-up `ejection` of the EV megacasting on its 8 ejector pins.

## Assumptions & Unchecked Scope

- **Reference Class**: Because no specific OEM tonnage or footprint was specified, dimensions were targeted to a 9,000-tonne class 3-platen horizontal toggle Giga Press (IDRA OL 9000 CS class); internal structural cavities of welded beds and platens are modeled as thick-walled/solid equivalents rather than thin-walled foundry cores (so computed solid mass overstates true ~590 t machine mass).
- **Kinematic Representation**: To keep the 5-point double-toggle linkage interactive and playable in the CAD viewer without a closed-loop constraint solver, the toggle is modeled as an open kinematic tree whose joint angles are solved analytically in `spec.py` for every named state and dense linear waypoint of `casting_cycle`; dragging a single toggle joint slider independently in the viewer will disconnect it from its mating pin until a named state or `casting_cycle` is selected.
- **What Was Not Checked**: Interference was verified at the 6 poses above rather than continuously at every intermediate millisecond of `casting_cycle`; no structural FEA (stress/deflection under 90,500 kN clamping load) or manufacturing DFM check was run because no fabrication process was requested.

If you would like any adjustments (e.g., switching to a 2-platen hydraulic-lock architecture, adding a ladling furnace & extraction robot cell, exporting STEP/GLB deliverables, or running an FEA stress study on the platens/tie bars), let me know!

01_hero_iso_preview
![](../../../../../CAD-models/die-casting-press/tmp/01_hero_iso_preview.png)

02_back_iso_preview
![](../../../../../CAD-models/die-casting-press/tmp/02_back_iso_preview.png)

03_top_toggle_asbuilt
![](../../../../../CAD-models/die-casting-press/tmp/03_top_toggle_asbuilt.png)

04_side_elevation
![](../../../../../CAD-models/die-casting-press/tmp/04_side_elevation.png)

05_top_clamped
![](../../../../../CAD-models/die-casting-press/tmp/05_top_clamped.png)

06_ejection_pose
![](../../../../../CAD-models/die-casting-press/tmp/06_ejection_pose.png)

07_die_and_toggle_closeup
![](../../../../../CAD-models/die-casting-press/tmp/07_die_and_toggle_closeup.png)

08_clamped_injection_preview
![](../../../../../CAD-models/die-casting-press/tmp/08_clamped_injection_preview.png)

09_ev_megacasting_ejection_closeup
![](../../../../../CAD-models/die-casting-press/tmp/09_ev_megacasting_ejection_closeup.png)
