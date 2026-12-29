# SpaceX Starship V3 (Block 3) Propellant Tank Design & Multiphysics Simulation Suite

Parametric 3D CAD models (`build123d` / `text-to-cad`) and full multiphysics engineering simulations (**Structural FEA via CalculiX 2.23**, **CFD**, and **Cryogenic/Reentry Thermal**) for all **8 propellant tanks** of the latest-generation SpaceX **Starship Version 3 (Block 3)** launch system:

- **Super Heavy Booster V3** (72.3 m tall, 9.0 m OD, ~3,650 t propellant, 33 Raptor 3 engines):
  1. `booster_main_lox` — 9.0 m OD Main LOX Tank (annular around the Block 3 3.7 m central CH4 transfer tube)
  2. `booster_main_ch4` — 9.0 m OD Main CH4 Tank (above the shared 2:1 elliptical common dome)
  3. `booster_ch4_transfer_tube` — 3.7 m OD Coaxial CH4 Transfer Tube / Integrated CH4 Landing Tank (with twin thermal expansion bellows & ring stiffeners)
  4. `booster_lox_header` — 2.0 m OD Offset Side-Mounted LOX Landing / Header Tank (mounted cleanly inside the annular LOX gap)
- **Starship Upper Stage Ship V3** (52.0 m tall, 9.0 m OD, ~1,600 t propellant, 3 SL + 3 RVac Raptor 3 engines):
  5. `ship_main_lox` — 9.0 m OD Main LOX Tank (with V3 conical sump & central CH4 downcomer pass-through)
  6. `ship_main_ch4` — 9.0 m OD Main CH4 Tank (above shared common dome)
  7. `ship_lox_header` — 3.3 m OD Nosecone Apex Conformal LOX Header Tank (with V3 conical bottom sump)
  8. `ship_ch4_header` — 3.0 m OD Upper Nosecone CH4 Header Tank (below the LOX header inside the tangent-ogive nosecone)

## Modular Architecture

```text
src/starship_tanks/
├── domain/          # Pure, zero-dependency engineering specs, 30X cryo steel, NIST propellants & validation
├── cad/             # Parametric build123d primitives & @model scripts (all 8 tanks + stage & full-stack cutaways)
├── simulations/
│   ├── contracts.py # Solver Protocols & standardized SafetyAssessment contracts
│   ├── fea/         # Analytical Roark/NASA SP-8007 + CalculiX 2.23 (CAX8R/CAX8/S8R) Static, Buckling & Modal FEA
│   ├── cfd/         # Bessel + TVD-MUSCL SSPRK2 FVM Slosh, 2D Sump CFD + 1D MOC Water-Hammer, 2D Ullage CFD
│   ├── thermal/     # Pad/LEO Boil-Off, 1D Multi-Layer Reentry TPS FVM, CalculiX CAX8 Cryo Chilldown
│   └── multiphysics.py # Dependency-injected system orchestrator & Design Margin Matrix
├── reporting/       # Decoupled Matplotlib dashboards + JSON & Markdown report writers
└── cli.py           # End-to-end simulation & reporting CLI
tests/               # Unit & live solver-verification tests across every layer
```

## Quick Start

```bash
# 1. Build all 14 CAD models (8 individual tanks + stage stacks + cutaways + 124.3 m full stack)
cd src
cad run -m starship_tanks.cad.booster_tanks
cad run -m starship_tanks.cad.ship_tanks
cad run -m starship_tanks.cad.full_stack
cd ..

# 2. Run the complete FEA (CalculiX 2.23) + CFD + Thermal simulation & reporting pipeline
cad run -m starship_tanks.cli --out outputs

# 3. Run all unit, solver-verification, and CAD B-rep geometry/interference tests
cad run -m unittest discover -s tests -v

# 4. Export standing STEP and GLB deliverables (optional)
cad run -m starship_tanks.cad.exports
```
