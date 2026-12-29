# Starship Propellant Tanks

[Starship Propellant Tanks - CAD Model](../../../../../../../../CAD-models/starship-propellant-tanks) (generated with [text-to-cad](ideas/techstack/text-to-cad/text-to-cad.md))

[Starship Propellant Tanks - CAD Model - Screenshots](../../../../../../../../CAD-models/starship-propellant-tanks/outputs/snapshots)

[SpaceX Starship V3 (Block 3) Propellant Tank Design & Multiphysics Simulation Suite](../../../../../../../../CAD-models/starship-propellant-tanks/README.md) (Readme)

[SpaceX Starship V3 (Block 3) — Propellant Tank CAD & Multiphysics Engineering Report](../../../../../../../../CAD-models/starship-propellant-tanks/outputs/summary/engineering_report.md)

3D CAD designs and a decoupled multiphysics simulation suite (**Structural FEA via CalculiX 2.23**, **CFD**, and **Cryogenic/Reentry Thermal**) for all **8 propellant tanks** of the latest-generation **SpaceX Starship Version 3 (Block 3)** launch system (**Super Heavy Booster V3**, 72.3 m, 3,640 t propellant; **Starship Upper Stage Ship V3**, 52.0 m, 1,598 t propellant; 124.3 m full stack).

## 1. Interactive CAD Models (All 8 Tanks + Stage & Full-Stack Cutaways)

14 `build123d` `@model` documents (built and available for the local `cad` viewer):

| Model | Scope | Bounds [mm] | CAD Viewer |
| --- | --- | :---: | --- |
| Full Stack Cutaway (`starship_v3_propellant_system_cutaway`) | 124.3 m Full Stack (15 parts) | 9,060 × 9,060 × 124,305 | ... |
| Full Stack Solid (`starship_v3_propellant_system`) | 124.3 m Full Stack (15 parts) | 9,060 × 9,060 × 124,305 | ... |
| Booster V3 Cutaway (`booster_tank_stack_cutaway`) | 72.3 m Booster Stack (4 tanks + skirt + hot-stage) | 9,060 × 9,060 × 72,300 | ... |
| Ship V3 Cutaway (`ship_tank_stack_cutaway`) | 52.0 m Ship Stack (4 tanks + feedlines + nosecone) | 9,040 × 9,040 × 52,000 | ... |
| `booster_main_lox` | Booster Main LOX (annular around 3.7 m core) | 9,052 × 9,052 × 47,471 | ... |
| `booster_main_ch4` | Booster Main CH4 (above common dome) | 9,028 × 9,028 × 23,950 | ... |
| `booster_ch4_transfer_tube` | Block 3 3.7 m CH4 Transfer Tube / Landing Tank | 3,784 × 3,784 × 47,464 | ... |
| `booster_lox_header` | Block 3 Offset LOX Landing / Header Tank | 2,030 × 2,030 × 14,140 | ... |
| `ship_main_lox` | Ship Main LOX (central CH4 downcomer bore) | 9,031 × 9,031 × 18,108 | ... |
| `ship_main_ch4` | Ship Main CH4 (above common dome) | 9,028 × 9,028 × 14,850 | ... |
| `ship_lox_header` | Nosecone Apex Conformal LOX Header (V3 conical sump) | 3,328 × 3,328 × 5,580 | ... |
| `ship_ch4_header` | Upper Nosecone CH4 Header Tank | 3,028 × 3,028 × 3,947 | ... |

Rendered preview snapshots are saved in [outputs/snapshots/](../../../../../../../../CAD-models/starship-propellant-tanks/outputs/snapshots), including [booster_v3_cutaway.png](../../../../../../../../CAD-models/starship-propellant-tanks/outputs/snapshots/booster_v3_cutaway.png), [ship_v3_cutaway.png](../../../../../../../../CAD-models/starship-propellant-tanks/outputs/snapshots/ship_v3_cutaway.png), and [starship_v3_full_stack_cutaway.png](../../../../../../../../CAD-models/starship-propellant-tanks/outputs/snapshots/starship_v3_full_stack_cutaway.png). Standing STEP/GLB export support is in exports.py.

## 2. Modular & Decoupled Code Architecture

The project is organized under [src/starship_tanks/](../../../../../../../../CAD-models/starship-propellant-tanks/src/starship_tanks) with strict separation of concerns and dependency inversion:

- **Pure Domain Layer** (zero external CAD/plotting/subprocess dependencies):

  - [materials.py](../../../../../../../../CAD-models/starship-propellant-tanks/src/starship_tanks/domain/materials.py): Temperature-dependent SpaceX 30X/304L-301 stainless steel (65–1,250 K), TUFROC ceramic TPS tiles, Block 3 secondary ceramic fiber blanket, and 20-layer MLI.
  - [propellants.py](../../../../../../../../CAD-models/starship-propellant-tanks/src/starship_tanks/domain/propellants.py): Subcooled LOX (72 K) & LCH4 (95 K) thermophysical properties and NIST Antoine saturation curves.
  - [specs.py](../../../../../../../../CAD-models/starship-propellant-tanks/src/starship_tanks/domain/specs.py) & [validation.py](../../../../../../../../CAD-models/starship-propellant-tanks/src/starship_tanks/domain/validation.py): Immutable TankGeometrySpec / FlightLoadCase dataclasses, exact tangent-ogive nosecone clearance checks, and volume/mass/O-F ratio validators.

- **Parametric CAD Layer**:
  - [primitives.py](../../../../../../../../CAD-models/starship-propellant-tanks/src/starship_tanks/cad/primitives.py), [materials_bridge.py](../../../../../../../../CAD-models/starship-propellant-tanks/src/starship_tanks/cad/materials_bridge.py), [booster_tanks.py](../../../../../../../../CAD-models/starship-propellant-tanks/src/starship_tanks/cad/booster_tanks.py), [ship_tanks.py](../../../../../../../../CAD-models/starship-propellant-tanks/src/starship_tanks/cad/ship_tanks.py), [full_stack.py](../../../../../../../../CAD-models/starship-propellant-tanks/src/starship_tanks/cad/full_stack.py).

- **Decoupled Simulation Engine** ([contracts.py](../../../../../../../../CAD-models/starship-propellant-tanks/src/starship_tanks/simulations/contracts.py), [multiphysics.py](../../../../../../../../CAD-models/starship-propellant-tanks/src/starship_tanks/simulations/multiphysics.py)):

  - **FEA ([analytical.py](../../../../../../../../CAD-models/starship-propellant-tanks/src/starship_tanks/simulations/fea/analytical.py), [mesh_generator.py](../../../../../../../../CAD-models/starship-propellant-tanks/src/starship_tanks/simulations/fea/mesh_generator.py), [ccx_deck.py](../../../../../../../../CAD-models/starship-propellant-tanks/src/starship_tanks/simulations/fea/ccx_deck.py), [ccx_runner.py](../../../../../../../../CAD-models/starship-propellant-tanks/src/starship_tanks/simulations/fea/ccx_runner.py), [solver.py](../../../../../../../../CAD-models/starship-propellant-tanks/src/starship_tanks/simulations/fea/solver.py))**: Live CalculiX 2.23 axisymmetric CAX8R/CAX8 static & coupled thermal-structural solves, 3D S8R linear eigenvalue buckling (*BUCKLE) for axial compression and external collapse, and 3D S8R propellant-coupled modal frequencies (*FREQUENCY), cross-checked against Roark/Timoshenko, NASA SP-8007 pressure-stabilized buckling, and Windenburg-Trilling collapse formulas.
  - **CFD ([slosh.py](../../../../../../../../CAD-models/starship-propellant-tanks/src/starship_tanks/simulations/cfd/slosh.py), [outflow.py](../../../../../../../../CAD-models/starship-propellant-tanks/src/starship_tanks/simulations/cfd/outflow.py), [ullage.py](../../../../../../../../CAD-models/starship-propellant-tanks/src/starship_tanks/simulations/cfd/ullage.py), [solver.py](../../../../../../../../CAD-models/starship-propellant-tanks/src/starship_tanks/simulations/cfd/solver.py))**: Exact cylindrical/annular Bessel slosh eigenmodes + 2nd-order TVD-MUSCL SSPRK2 FVM free-surface slosh & Miles baffle damping; 2D axisymmetric sparse FVM sump outflow + 1D Korteweg-elastic Method-of-Characteristics (MOC) water-hammer & Raptor 3 NPSH cavitation margin; 2D axisymmetric autogenous ullage thermal stratification FVM.
  - **Thermal ([boiloff.py](../../../../../../../../CAD-models/starship-propellant-tanks/src/starship_tanks/simulations/thermal/boiloff.py), [reentry.py](../../../../../../../../CAD-models/starship-propellant-tanks/src/starship_tanks/simulations/thermal/reentry.py), [chilldown.py](../../../../../../../../CAD-models/starship-propellant-tanks/src/starship_tanks/simulations/thermal/chilldown.py), [solver.py](../../../../../../../../CAD-models/starship-propellant-tanks/src/starship_tanks/simulations/thermal/solver.py))**: Launch-pad & LEO orbital boil-off (bare/TPS vs 20-layer MLI), 1D implicit Backward-Euler multi-layer reentry aero-heating FVM (55 mm TPS tile + 12 mm ceramic fiber blanket + 30X steel), and live CalculiX 2.23 *COUPLED TEMPERATURE-DISPLACEMENT cryogenic chilldown contraction & cross-cryo LCH4 freeze-out verification.

- **Reporting & CLI**: [plots.py](../../../../../../../../CAD-models/starship-propellant-tanks/src/starship_tanks/reporting/plots.py), [report_writer.py](../../../../../../../../CAD-models/starship-propellant-tanks/src/starship_tanks/reporting/report_writer.py), [cli.py](../../../../../../../../CAD-models/starship-propellant-tanks/src/starship_tanks/cli.py), [README.md](../../../../../../../../CAD-models/starship-propellant-tanks/README.md).

## 3. Key Multiphysics Results & Generated Dashboards

Full numerical outputs are written to [engineering_report.md](../../../../../../../../CAD-models/starship-propellant-tanks/outputs/summary/engineering_report.md) and [starship_v3_multiphysics_results.json](../../../../../../../../CAD-models/starship-propellant-tanks/outputs/summary/starship_v3_multiphysics_results.json), with 4 engineering dashboards:

- [fea_structural_dashboard.png](../../../../../../../../CAD-models/starship-propellant-tanks/outputs/plots/fea_structural_dashboard.png) — Static CalculiX `CAX8R` stresses, NASA SP-8007 pressure-stabilized buckling (showing 6 bar ullage raising Booster Main CH4 axial buckling SF from `0.20` unpressurized to `2.77` pressurized, and ring-stiffened `booster_ch4_transfer_tube` achieving external collapse SF `1.64`), and `S8R` modal frequencies (`0.30–15.95 Hz`).

- [cfd_fluid_dynamics_dashboard.png](../../../../../../../../CAD-models/starship-propellant-tanks/outputs/plots/cfd_fluid_dynamics_dashboard.png) — TVD-MUSCL FVM slosh force suppression (`9.2%–18.5%` peak cut), 1D MOC water-hammer under 1.10 s Raptor 3 thrust tail-off (`0.044–0.837 MPa` surge), 2D ullage stratification (`311–378 K` mean), and Raptor 3 end-of-burn NPSH cavitation margins (`4.01×–5.09×`).

- [thermal_cryogenic_dashboard.png](../../../../../../../../CAD-models/starship-propellant-tanks/outputs/plots/thermal_cryogenic_dashboard.png) — Orbital reentry multi-layer TPS FVM (outer ceramic tile peaks at `1,736–1,916 K` while underlying 30X steel stays `≤ 146 K`; bare Booster Mach 5.5 entry stays `≤ 455 K`), LEO MLI depot boil-off (`0.039–0.128%/day`), and CalculiX `CAX8` cryo radial shrinkage (`13.6–15.1 mm` on 9 m tanks).

- [multiphysics_margin_matrix.png](../../../../../../../../CAD-models/starship-propellant-tanks/outputs/plots/multiphysics_margin_matrix.png) — **0 FAIL across all 66 criteria** (`64 PASS`, `2 MARGINAL` with positive yield margin `SF = 1.22` on `booster_main_lox` and `SF = 1.25` on `ship_main_lox` at Max-Q peak hydrostatic + dome knuckle stress).

## 4. Verification & Test Results

- **42 / 42 automated unit & verification tests passed** across all 7 test modules in [tests/](../../../../../../../../CAD-models/starship-propellant-tanks/tests):
  - `cad run -m unittest tests/test_domain.py tests/test_fea_analytical.py tests/test_fea_calculix.py tests/test_cfd_solvers.py tests/test_thermal_solvers.py tests/test_multiphysics.py -v` → **38 / 38 OK** (28.6 s, including live CalculiX 2.23 static, buckling, modal, and coupled thermal-structural solves).
  - `cad run tests/test_cad_geometry.py -v` → **4 / 4 OK** (6.8 s, validating positive manifold B-rep volumes on all 8 tanks and exact pairwise `overlap_volume <= 1.0 mm³` across all 6 Booster parts and all 9 Ship parts).
  - `cad model interference` passed with **0 overlaps** on `booster_tank_stack` (48.45 s); on `ship_tank_stack`, the server's `cad model interference` hit its default 4,096 MB memory cap on the B-spline nosecone fairing, so exact pairwise OCCT `overlap_volume` verification was run directly via `tests/test_cad_geometry.py` and passed with 0 overlap on all 9 parts.

## 5. Key Engineering Assumptions & Limitations

- Structural FEA is a first-pass linear-elastic engineering verification (`CAX8R`/`CAX8` axisymmetric continuum & `S8R` cylindrical shells in CalculiX 2.23 with NASA SP-8007 knockdown factors), not flight certification; nonlinear elasto-plastic post-buckling, weld-seam fatigue/fracture mechanics, and local 3D catch-pin / engine-gimbal point loads are outside this linear-elastic scope.
- Tank dimensions and 30X cryo-hardened 304L-301 stainless steel curves are synthesized from public Starship V3 (Block 3) engineering figures (72.3 m / 3,650 t Booster with 3.7 m coaxial CH4 transfer tube + offset LOX header; 52.0 m / 1,600 t Ship with nosecone apex LOX & CH4 header tanks).
- CFD solvers use 2D/axisymmetric and 1D transient FVM/MOC formulations rather than 3D turbulent VOF/RANS; thermal reentry models 1D multi-layer conduction with Sutton-Graves aero-heating pulses rather than coupled hypersonic reacting-gas CFD.

starship_v3_full_stack_cutaway
![](../../../../../../../../CAD-models/starship-propellant-tanks/outputs/snapshots/starship_v3_full_stack_cutaway.png)

ship_v3_cutaway
![](../../../../../../../../CAD-models/starship-propellant-tanks/outputs/snapshots/ship_v3_cutaway.png)

booster_v3_cutaway
![](../../../../../../../../CAD-models/starship-propellant-tanks/outputs/snapshots/booster_v3_cutaway.png)

ship_lox_header
![](../../../../../../../../CAD-models/starship-propellant-tanks/outputs/snapshots/ship_lox_header.png)

ship_ch4_header
![](../../../../../../../../CAD-models/starship-propellant-tanks/outputs/snapshots/ship_ch4_header.png)

ship_main_ch4
![](../../../../../../../../CAD-models/starship-propellant-tanks/outputs/snapshots/ship_main_ch4.png)

ship_main_lox
![](../../../../../../../../CAD-models/starship-propellant-tanks/outputs/snapshots/ship_main_lox.png)

booster_ch4_transfer_tube
![](../../../../../../../../CAD-models/starship-propellant-tanks/outputs/snapshots/booster_ch4_transfer_tube.png)

booster_lox_header
![](../../../../../../../../CAD-models/starship-propellant-tanks/outputs/snapshots/booster_lox_header.png)

booster_main_ch4
![](../../../../../../../../CAD-models/starship-propellant-tanks/outputs/snapshots/booster_main_ch4.png)

booster_main_lox
![](../../../../../../../../CAD-models/starship-propellant-tanks/outputs/snapshots/booster_main_lox.png)
