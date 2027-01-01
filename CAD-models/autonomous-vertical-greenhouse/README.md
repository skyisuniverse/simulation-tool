# HELIOS-V600 — Autonomous Vertical Greenhouse Design Suite

**A 600 m² (`30 m × 20 m × 8 m`) Hybrid-Sunlight Autonomous Vertical Greenhouse powered by SpectraSync-AI Dynamic Continuous Lighting, Closed-Loop Multi-Zone Hydroponics/Aeroponics, the 7-Agent `GAIA-OS` Intelligence Core, and an `AGRO-H1` Dexterous Humanoid Robot Fleet.**

---

## Project Structure

- **[docs/01_architecture_and_envelope.md](docs/01_architecture_and_envelope.md)** — `30 × 20 × 8 m` twin-span Venlo-arch frame, pressurized triple-layer ETFE roof cushions, diffused AR glass walls, agrivoltaic PV louvers, 4-zone microclimate partitions, and robotic aisle grid.
- **[docs/02_photobiology_and_growing_systems.md](docs/02_photobiology_and_growing_systems.md)** — `SpectraSync-AI` 8-band liquid-cooled dynamic lighting (`4.0 μmol/J`), PAM chlorophyll fluorescence closed-loop feedback, Zone A HPA vertical aeroponic towers, Zone B 5-tier strawberry NFT racks, Zone C high-wire drip vines, single-ion ISE fertigation, nanobubble oxygenation, and `60.5 t/yr` yield projections.
- **[docs/03_ai_multi_agent_os.md](docs/03_ai_multi_agent_os.md)** — `GAIA-OS` 7-agent architecture, plant-level 3D Spatial Digital Twin, MPC/RL/VLA control loops, local Zone 0 liquid-cooled Edge AI cluster, and SIL-2 deterministic safety PLC interlocks.
- **[docs/04_humanoid_robotics_fleet.md](docs/04_humanoid_robotics_fleet.md)** — `4× AGRO-H1` IP66 agricultural humanoids (`42 DOF`, 16-DOF GelSight tactile hands, `90 s` hot-swap batteries), `4× SkyLift-V5` vertical aisle lifts (`5.7 m` reach), `2× CrateBot-C2` harvest AMRs, self-sterilizing end-effectors, and zero-touch seed-to-pack SOPs.
- **[docs/05_mep_energy_and_economics.md](docs/05_mep_energy_and_economics.md)** — `95.4%` closed-loop water recycling, waste-heat recovery, energy balance (`10.58 kWh/kg` net), turnkey BOM (`$1.92M` CAPEX), `$4.60/kg` OPEX, and `3.88 yr` simple payback.
- **`cad/`** — Parametric `build123d` 3D CAD assemblies (`cad run cad/greenhouse_assembly.py`):
  - `cad/spec.py` — Unified coordinates, dimensions, and material palette
  - `cad/structure.py` — Twin-span structural frame, ETFE roof, glass walls, PV louvers, partitions & HVAC
  - `cad/growing_systems.py` — Zones A, B, C vertical towers, strawberry racks, vine trellises & 8-band LEDs
  - `cad/headhouse_mep.py` — Zone 0 fertigation tanks, UV-C/nanobubble reactors, nursery, optical packer, Edge AI racks & robot docks
  - `cad/robotics.py` — `AGRO-H1` humanoid, `SkyLift-V5` aisle lift, `CrateBot-C2` AMR & deployed fleet
  - `cad/greenhouse_assembly.py` — Master models: `helios_v600_cutaway`, `helios_v600_full`, `growing_bay_closeup`
- **`cad/exports/`** — Exported 3D deliverables (`.glb`, `.step`) and verified multi-angle snapshots (`cad/snapshots/`).
- **`renders/`** — Photorealistic architectural & robotics concept visuals.
- **`dashboard/`** — Interactive HTML Architecture Explorer, 24h SpectraSync Photobiology Simulator, Live Multi-Agent Fleet Visualizer & Unit Economics Calculator.

## Quick Commands (CAD Viewer & Rebuild)

```bash
# Rebuild all 3 master CAD assemblies and print live CAD Viewer URLs
cad run cad/greenhouse_assembly.py

# Verify zero mechanical interferences
cad model interference <model-id>
```
