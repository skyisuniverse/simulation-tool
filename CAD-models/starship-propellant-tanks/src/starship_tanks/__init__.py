"""SpaceX Starship V3 (Block 3) Propellant Tank Design & Multiphysics Simulation Suite.

Clean, decoupled architecture:
- domain: Immutable engineering specifications, temperature-dependent materials, propellants, and validation.
- cad: Parametric build123d models for all 8 Booster V3 and Ship V3 propellant tanks and assemblies.
- simulations: Decoupled FEA (CalculiX 2.23 + analytical), CFD (slosh, outflow, ullage), and Thermal solvers.
- reporting: Publication-quality visualizations and Markdown/JSON engineering reports.
"""

__version__ = "1.0.0"
