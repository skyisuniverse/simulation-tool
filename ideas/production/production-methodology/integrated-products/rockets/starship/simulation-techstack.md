# Simulation TechStack

From conversation with Gemini on [sims with antigravity & text-to-cad?](https://share.google/aimode/UMsSqqXssZQn72Owd)

> Can any of the listed simulations https://github.com/skyisuniverse/simulation-tool/blob/main/ideas/production/production-methodology/integrated-products/rockets/starship/simulation-considerations.md be run with antigravity & text-to-cad? (or some other open-source tools?)

**Yes, several of these simulations can be run using Google Antigravity paired with the open-source `text-to-cad` plugin, though full-stack rocket multiphysics requires dedicated open-source solvers.**

While Google Antigravity acts as an AI agent orchestration platform that writes and executes code locally, the open-source text-to-cad plugin generates parametric 3D geometry (via Python build123d and OpenCASCADE) and includes built-in structural stress analysis powered by CalculiX.


## 1. What Antigravity + text-to-cad Can Run Directly

  By installing the text-to-cad plugin into Antigravity, you can prompt the agent to generate rocket components (like tanks, bulkheads, grid fins, or heat shield tiles) and immediately run basic structural checks:

  - [Static & Quasi-Static Structural Loads](./simulations/FEA-&-Structural-Dynamics/Static-&-Quasi-Static-Structural-Loads.md): `text-to-cad` uses **CalculiX** (an open-source FEA solver) to check whether single parts or bonded assemblies hold under mechanical loads, calculating peak stress, safety factors, and deflection.
  - **CAD Geometry & Mechanism Prototyping**: It can model complex assemblies with joints and animations—such as grid fin actuators, flap hinges, or tower catch arms ("chopsticks")—and export them as STEP or STL files for heavier external solvers.

## 2. What Requires External Open-Source Solvers

`text-to-cad` is designed for mechanical part design and basic stress checks rather than extreme aerospace multiphysics. However, because Antigravity can write scripts, manage terminal commands, and organize project files on your machine, you can use Antigravity as an AI copilot to set up and run specialized open-source physics engines on the STEP files you generate:


| Starship Simulation Domain | Recommended Open-Source Tools | Capabilities & Fit |
| :--- | :--- | :--- |
| **CFD & Aerodynamics** | [OpenFOAM](https://www.openfoam.com/) / [SU2](https://su2code.github.io/) ([github](https://github.com/su2code/SU2)) | Handles subsonic through hypersonic compressible flows, shockwaves, control surface aerodynamics, and exhaust plume interactions. |
| **Advanced FEA & Dynamics** | CalculiX / Code_Aster / [Project Chrono](https://projectchrono.org/) ([github](https://github.com/projectchrono/chrono)) | Evaluates nonlinear buckling on thin pressurized tanks, modal/vibro-acoustic frequencies, and multibody dynamics (stage separation, tower catch). |
| **Thermal & CHT Analysis** | OpenFOAM / [Elmer FEM](https://www.elmerfem.org/blog/) ([github](https://github.com/elmercsc/elmerfem)) | Models conjugate heat transfer (CHT), radiative base heating from engine bells, and cryogenic thermal gradients. |
| **Propellant Sloshing (VOF)** | OpenFOAM (interFoam) / [SPHinXsys](https://www.sphinxsys.org/) ([github](https://github.com/Xiangyu-Hu/SPHinXsys)) | Simulates free-surface liquid fuel sloshing during flip maneuvers using Volume of Fluid (VOF) or meshless Smoothed Particle Hydrodynamics (SPH). |
| **Multiphysics Coupling (FSI)** | preCICE / [openCFS](https://www.opencfs.org/) ([gitlab](https://gitlab.com/openCFS/cfs)) / [M2C](https://arxiv.org/html/2508.16387v1) ([github](https://github.com/kevinwgy/m2c)) | Couples separate open-source CFD and FEA solvers together to simulate aeroelastic flutter and thermo-mechanical tile warping. |

## Practical Workflow Recommendation

1. **Generate Geometry in Antigravity**: Use text-to-cad to script a simplified section (e.g., a single grid fin or an interstage ring) and run an initial CalculiX stress check.
2. **Export to STEP/STL**: Have the agent export clean CAD surfaces.
3. **Orchestrate Solvers via Antigravity CLI**: Prompt Antigravity to write the mesh configuration files (e.g., using **Gmsh** or `snappyHexMesh`) and solver dictionaries to run a targeted **OpenFOAM** or **SU2** case locally or on a cloud HPC instance.

Would you like to narrow down a specific workflow by sharing:

- Which **simulation domain** you want to prototype first (e.g., structural tank buckling, grid fin aerodynamics, or propellant sloshing)
- Your **local hardware setup** (CPU cores, RAM, and GPU)

I can outline the exact Antigravity prompt and open-source solver setup for that specific test case.
