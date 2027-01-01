# Starship welding machine

[Starship welding machine - CAD Model](../../../../../../CAD-models/starship-welding-machine) (generated with [text-to-cad](ideas/techstack/text-to-cad/text-to-cad.md))

[Starship welding machine - CAD Model - Screenshots](../../../../../../CAD-models/starship-welding-machine/tmp)

A true-to-scale, articulated 3D CAD assembly of the SRWM-9000 — SpaceX Starship 9 m Automated Circumferential & Longitudinal Ring Welding Machine, engineered for joining 9,000 mm OD × 1,829 mm tall × 4.0 mm wall 304L stainless-steel Starship barrel rings.

## Interactive 3D CAD Viewer

Open either model in your browser to orbit, inspect parts, click through the 4 mechanism states, and play the 12-second automated circumferential welding cycle:

- **SRWM-9000 with Starship 2-Ring Stack Loaded (`730 parts · 16.56 × 10.71 × 8.10 m`)**
- **SRWM-9000 Open-Tooling View (Empty Machine, `677 parts`)**

## Machine Architecture & Subsystems

| Subsystem | Source File | Key Engineering Details |
| --- | --- | --- |
| **Master Spec & Materials** | [spec.py](CAD-models/starship-welding-machine/src/lib/spec.py) | Shared mm datums (`Z = 0` floor, `Z_SEAM = 2,649 mm`), clearances, and PBR material definitions (`Stainless_G304`, `Copper_C110`, `AlloySteel_G4140`, `ToolSteel_D2`, `Bronze_C51000`, powder-coat & anodized finishes) |
| **Starship 2-Ring Workpiece** | [starship_rings.py](CAD-models/starship-welding-machine/src/starship_rings.py) | Stacked Lower & Upper 9,000 mm OD × 1,829 mm tall × 4.0 mm wall 304L stainless rings (`3,668 kg` combined), 48 internal longitudinal stringers (cleared 260 mm from weld zones), circumferential & staggered longitudinal seam beads |
| **9 m Rotary Turntable** | [turntable.py](CAD-models/starship-welding-machine/src/turntable.py) | Fixed annular bedframe (`R_in = 2,400`, `R_out = 5,000 mm`) with 16 radial ribs & floor anchor pads, crossed-roller slew bearing centered directly under the 4,500 mm ring load path, twin rear planetary servo-pinion drives (`60°` / `120°`), rotating index platen (`R_out = 4,900 mm`), bronze datum rail, and 12 radial base clamping dogs |
| **Internal Copper-Backed Mandrel ("Spider Jig")** | [mandrel.py](CAD-models/starship-welding-machine/src/mandrel.py) | Central 1.36 m tubular floor mast with 4 vertical linear guide rails, top Z-drive & Argon rotary manifold; elevating spider hub with 8 radial box booms, hollow hydraulic barrels, chrome telescoping rods, curved water-cooled copper backing shoes (`38°` sectors with 18 × 6 mm Argon root-purge channel), and upper/lower pneumatic ring-alignment clamp bars |
| **Twin-Column Heavy Gantry** | [gantry.py](CAD-models/starship-welding-machine/src/gantry.py) | Twin bolted steel box towers at `X = ±5,820 mm` with dual vertical linear rails, Z-racks, drag chains, overhead twin box-girder bridge (`1,772 mm` headroom above the 2-ring stack), fume extraction header duct plumbed down into the HEPA unit, OSHA maintenance catwalk with 1,100 mm safety handrails, and caged access ladder |
| **+X Laser-Hybrid Welding Station** | [weld_head.py](CAD-models/starship-welding-machine/src/weld_head.py) | Vertical Z-carriage + radial X-plunge slide carrying a 15 kW fiber-laser optics barrel (QBH receiver, cross-jet air knife, copper focusing nozzle at 18 mm focal standoff), tandem angled hybrid arc torch with dual-roll wire feeder, leading optical laser-line seam tracker, curved copper trailing Argon gas shoe, upper/lower bronze seam-pressure rollers, notched laser-safety shrouds, and local fume hood |
| **−X Planisher & NDT Station** | [planisher.py](CAD-models/starship-welding-machine/src/planisher.py) | Opposing vertical Z-carriage + radial hydraulic press slide carrying twin forging cylinders, forged clevis yoke with hardened tool-steel crown-profiled planishing roller wheel (backing directly against the internal copper mandrel to flatten the weld bead and relieve residual stress), PAUT ultrasonic wheel probe + 3D laser profilometer NDT pod, and IR thermal monitor |
| **Workcell Utilities & HMI** | [utilities.py](CAD-models/starship-welding-machine/src/utilities.py) | 20 kW fiber-laser power cabinet (with 3-tier status stack light & floor cable tray), closed-loop water chiller / HEPA fume collector, 4-cylinder Argon gas rack + 250 kg stainless welding wire payoff drum skid, angled dual-screen operator HMI console with E-stop, and 4 laser-interlock safety bollards framing the 10.63 m front loading corridor |
| **Articulated Root Assembly** | [welding_machine.py](CAD-models/starship-welding-machine/src/welding_machine.py) | Connects all 15 joints, the 8-shoe synchronous radial `mandrel_retract` coupling, 4 named mechanism states, and the 12 s `circumferential_weld_cycle` motion sequence |

## Kinematics & Automated Modes

- **Independent / Coupled Axes (`15 joints`, `1 coupling`)**:
  - `turntable_rot` (revolute, `-180°` to `+180°`): rotates the 9 m platen and clamped Starship ring stack
  - `mandrel_z` (prismatic, `-500` to `+1,500 mm`): positions the internal spider hub vertically along the central mast
  - `mandrel_retract` (`rack_and_pinion_pair` coupling `shoe_0`–`shoe_7`, `0` to `250 mm`): synchronously expands all 8 copper backing shoes against the inner ring wall (`0 mm`) or retracts them inward (`240 mm`) for loading
  - `weld_z` / `planish_z` (prismatic, `-950` to `+1,650 mm`): vertical elevation for circumferential alignment or vertical longitudinal seam sweeps
  - `weld_x` / `planish_x` (prismatic, `0` to `360 mm`): radial plunge/retraction of the weld head and planisher
- **Named Mechanism States**: `welding_circ` (as-built), `welding_mid_pass` (120° pass), `welding_longitudinal` (weld head swept to upper-ring vertical seam, planisher retracted), and `loading_retracted` (all shoes retracted 240 mm & elevated 1,300 mm; both heads retracted 340 mm)
- **Configuration Sequence**: `circumferential_weld_cycle` (`12 s` full engage → 180° simultaneous weld + planish pass → retract cycle)

## Verification Summary

All checks were run against the final rebuilt models:

**1. Exact Multi-Pose Interference (`cad model interference`)**:
  - Passed (0 overlapping pairs) across all 730 parts checked at 6 poses (as built / welding_circ, welding_mid_pass, welding_longitudinal, loading_retracted, circumferential_weld_cycle@2.5, circumferential_weld_cycle@6.0; 6,483 bounding-box pairs checked).

**2. Quantitative Geometric & Kinematic Script ([verify_machine.py](../../../../../../CAD-models/starship-welding-machine/checks/verify_machine.py))**:
  - Starship ring OD: `9,000.00 mm`, 2-ring stack height: `3,658.00 mm`
  - Copper backing shoe radial clearance (engaged): `1.50 mm`; synchronous inward retraction: `240.00 mm` (`227.71 mm` clear of upper ring); lift stroke: `1,300.00 mm`
  - Laser copper focusing nozzle focal standoff: `18.00 mm`; radial retraction: `340.00 mm`; longitudinal head center `Z = 3,849.00 mm`
  - Planishing roller gap to ring outer skin: `2.50 mm` (`1.00 mm` clear of the 1.5 mm raised weld crown); radial retraction: `340.00 mm`
  - Overhead bridge headroom above 2-ring stack: `1,772.00 mm`; front `-Y` loading corridor width: `10,630.00 mm` (`1,630 mm` clearance around 9 m rings); global min `Z = 0.00 mm`

**3. Visual Snapshot Audit (10 views saved in [tmp/](../../../../../../CAD-models/starship-welding-machine/tmp))**:
  - Reviewed studio previews (`01_hero_front_preview.png`, `02_hero_rear_preview.png`, `03_empty_tooling_preview.png`), posed states (`loading_retracted`, `welding_longitudinal`), isolated close-ups of the weld head, planisher, and mandrel, top plan, and full `Y = 0` cross-section cut (`10_section_cut_y.png`).

## Assumptions & Scope Not Checked:

- Starship ring dimensions assume standard 9,000 mm OD × 1,829 mm (72 in) height × 4.0 mm wall 304L stainless steel rings; nominal 1.0–1.5 mm non-overlapping contact clearances are modeled at roller/shoe interfaces so exact B-rep interference checks remain zero-overlap.
- Multi-pose interference checks verified the 6 sampled states/timestamps listed above (not every intermediate time sample along the 12 s cycle or arbitrary un-sampled joint corner combinations).
- Structural FEA (gantry/mandrel stiffness under 120 kN planishing load) and fabrication DFM checks were not run because no manufacturing process or load case was specified.

If you'd like to take this further, I can export **STEP / GLB / STL** deliverables, generate **dimensioned ISO engineering drawings (PDF)**, run **a static FEA stress/deflection study** on the gantry or spider mandrel, or produce photoreal **Blender renders / turntable video**.

01_hero_front_preview
![](../../../../../../CAD-models/starship-welding-machine/tmp/01_hero_front_preview.png)

02_hero_rear_preview
![](../../../../../../CAD-models/starship-welding-machine/tmp/02_hero_rear_preview.png)

03_empty_tooling_preview
![](../../../../../../CAD-models/starship-welding-machine/tmp/03_empty_tooling_preview.png)

04_pose_loading_retracted
![](../../../../../../CAD-models/starship-welding-machine/tmp/04_pose_loading_retracted.png)

05_pose_longitudinal
![](../../../../../../CAD-models/starship-welding-machine/tmp/05_pose_longitudinal.png)

06_closeup_weld_head
![](../../../../../../CAD-models/starship-welding-machine/tmp/06_closeup_weld_head.png)

07_closeup_planisher
![](../../../../../../CAD-models/starship-welding-machine/tmp/07_closeup_planisher.png)

08_closeup_mandrel
![](../../../../../../CAD-models/starship-welding-machine/tmp/08_closeup_mandrel.png)

09_top_plan
![](../../../../../../CAD-models/starship-welding-machine/tmp/09_top_plan.png)

10_section_cut_y
![](../../../../../../CAD-models/starship-welding-machine/tmp/10_section_cut_y.png)
