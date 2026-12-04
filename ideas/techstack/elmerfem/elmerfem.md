# elmerfem

https://github.com/elmercsc/elmerfem

https://www.elmerfem.org/blog/

[Elmer FEM solver (Wikipedia)](https://en.wikipedia.org/wiki/Elmer_FEM_solver)

![](../../../img/Elmer-pump-heatequation.png)

**Elmer FEM** is **an open-source multiphysics simulation software suite** developed primarily by CSC – IT Center for Science in Finland. It solves partial differential equations using the finite element method (FEM) across coupled physical models, running on everything from local PCs to parallel high-performance computing (HPC) clusters.

https://docs.csc.fi/apps/elmer/

https://shd-sim.com/learn/elmer

## Key Capabilities & Physics Models

Elmer handles single-physics and coupled multiphysics problems natively within one solver rather than passing files between separate programs:

- **Fluid dynamics & heat transfer**: Flows, thermal transport, and glaciology/ice-sheet modeling (via Elmer/Ice).
- **Structural mechanics & acoustics**: Elasticity, vibration/modal analysis, and acoustic wave propagation.
- **Electromagnetics**: Magnetic/electric fields, coils, and electrical machine modeling.
- **Parallel scaling**: Uses MPI (and OpenMP in select solvers) for multi-host and cluster execution.

## Core Components & Workflow

The suite is split into modular tools that can be used together or alongside external pre- and post-processors:

- **ElmerGrid**: Converts external meshes (such as Gmsh, Salome, or commercial formats) into Elmer's mesh format.
- **ElmerGUI**: A Qt-based graphical interface for basic mesh/geometry setup and generating Solver Input Files (.sif), though advanced solver features are often configured directly in .sif files.
- **ElmerSolver**: The core numerical engine (written largely in Fortran 90 with C/C++) that reads the mesh and .sif case file to compute solutions.
- **Visualization**: Results are commonly inspected in ParaView or VisIt (while the legacy ElmerPost tool is discontinued).


## Release & Source Info

- **Recent release**: Version 26.2.1 (released April 29, 2026).
- **License & code**: Solver modules are licensed under GPL (v2 or later) and core libraries under LGPL; source code, binaries, and documentation are hosted on the Elmer FEM GitHub repository.

Walkthroughs covering installation, command-line and GUI workflows, and coupled multiphysics setups connect directly to the core tools outlined above:

[Elmer Training Part 1](https://share.google/B0hZd1CRH7SxuhaKJ)

[Tutorial: Mechanical FEM Simulation Using Elmer 9, FreeCAD ...](https://share.google/gx4SsIZRy7KoK9597)

[ElmerStudio: a GUI workflow for the Elmer FEM solver](https://share.google/T4FW1m2IN7YfstPHr)

If you're working on a specific project, let me know:
- The **physics** you want to model (e.g., thermal-structural, electromagnetics, CFD, or Elmer/Ice)
- Your **operating system** or setup (Windows, Linux, macOS, or HPC)
- Whether you want a **step-by-step** `.sif` **example** or **installation help**
