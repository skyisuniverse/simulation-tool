# Aurelia-1 Orbital Space Habitat

Parametric 3D CAD design of **Aurelia-1**, a 12-crew rotating artificial-gravity orbital human space habitat engineered in Python (`build123d` + `text-to-cad`).

---

## 1. Mission & Engineering Overview

Aurelia-1 combines a **31.74 m outer-diameter rotating centrifuge habitation ring** with a **non-rotating central zero-G docking, microgravity research, and Earth-observation spine**. Separating the rotating crew quarters from the inertial docking/power/thermal axis allows visiting spacecraft to dock without matching spin while giving long-duration crews continuous partial artificial gravity to mitigate bone demineralization, muscle atrophy, and neuro-ocular syndrome.

### Key Verified Metrics (Measured from B-Rep Geometry)

| Parameter | Specification |
| --- | --- |
| **Crew Capacity** | 12 permanent crew (6 twin-berth private staterooms) |
| **Overall Station Envelope** | `54.40 m` (solar wingspan) × `34.40 m` (radiator span) × `20.04 m` (axial spine height) |
| **Centrifuge Ring Outer Diameter** | `31.74 m` (`31,740 mm`, including Whipple MMOD shields) |
| **Standing Floor Radius ($R_\text{floor}$)** | `15.52 m` (`15,520 mm`) |
| **Artificial Gravity Envelope** | `0.28 g` @ `4.0 RPM` · **`0.39 g` (Mars-equiv.) @ `4.75 RPM`** · `0.52 g` @ `5.5 RPM` |
| **Interior Ring Headroom** | `3.14 m` (`3,140 mm` deck-to-ceiling) |
| **Usable Flat Centrifugal Floor Area** | `276.9 m²` (`97.5 m` circumference × `2.84 m` flat deck width) |
| **Pressurized Volume** | **`1,274.1 m³`** total (`1,012.6 m³` ring + `261.5 m³` spokes & zero-G core; `~106 m³`/crew) |
| **Solar Power Architecture** | `54.4 m` wingspan, 8 triple-junction PV blankets (`~235 m²` active area, `~95–105 kW` BOL) |
| **Thermal Rejection (ATCS)** | `34.4 m` span orthogonal white ammonia radiator wings (`~150 m²` two-sided radiating area) |
| **Docking Interfaces** | 3 IDSS-inspired docking ports (1 Zenith axial + 2 radial along `±Y`) |
| **Observation Cupola** | Earth-facing Nadir 7-window geodesic cupola with 6 deployed MMOD protective shutters |
| **Part Count** | `608` parts (`space_habitat`) · `542` parts (`space_habitat_cutaway`) |

---

## 2. Structural & Subsystem Architecture

All geometry is modularized in `src/` (units in millimetres, `+Z` Zenith / spin axis, `-Z` Nadir / Earth-facing, centrifuge plane at `Z = 0`):

- **[`src/spec.py`](src/spec.py)** — Master dimensions, exact constant-wall octagonal cross-section offsets, curved-floor sagitta clearance solver, and PBR spacecraft material helpers.
- **[`src/central_spine.py`](src/central_spine.py)** (`central_spine`) — Non-rotating zero-G axis:
  - Rotary magnetic bearing & labyrinth pressure-seal stator core (`Z = -2.30 m .. +2.30 m`).
  - Zenith multi-port docking node (`+Z`) with 1 axial and 2 radial IDSS ports (guide petals, recessed viewports) and twin angled CFRP outrigger booms carrying parabolic Ka-band high-gain comms dishes.
  - Counter-rotating **momentum compensation flywheel housing** (`Z = -2.90 m .. -4.10 m`) to cancel centrifuge spin torque.
  - Nadir microgravity science & ECLSS service core (`-Z`) with 8 external spherical COPV cryogenic O₂/N₂/H₂O tanks, 4 orbital reboost & RCS vernier thruster pods, and the 7-window geodesic **Nadir Observation Cupola**.
- **[`src/centrifuge_ring.py`](src/centrifuge_ring.py)** (`centrifuge_ring`, `centrifuge_ring_cutaway`) — 12-bay pressurized chamfered-octagonal Al-Li + water-jacket hull (`180 mm` wall), 12 coaxial external titanium structural rib frames, standoff-mounted ceramic-white Whipple MMOD armor shields (`25 mm` bumper gap), and 48 recessed borosilicate panoramic viewports (`24` zenith + `24` nadir).
- **[`src/spokes_and_hub.py`](src/spokes_and_hub.py)** (`spokes_and_hub`) — Rotating central transfer hub drum (`70 mm` radial & axial bearing clearance to stator), 2 primary crew elevator spokes (`±X`, `D = 2.10 m` with lift guide rails), 2 secondary utility/egress spokes (`±Y`, `D = 1.64 m` with twin copper ECLSS fluid conduits), titanium stiffener collars, and 16 diagonal CFRP tension/compression V-brace struts trimmed to exact saddle curves.
- **[`src/interior.py`](src/interior.py)** (`habitat_interior`) — Complete 4-quadrant human-factors interior built on the radially outward centrifugal floor (`r = 15.52 m`) with a continuous `360°` slate-blue panoramic promenade corridor and 8 radial pressure-isolation bulkheads framing the 4 spoke vestibules:
  - **Quadrant 1 (`11°–79°`) — Crew Habitation Wing**: 6 private twin-berth staterooms with warm-maple biophilic partitions, stacked mattresses & pillows, desks, displays, and wardrobes (12 crew).
  - **Quadrant 2 (`101°–169°`) — Bioregenerative Greenhouse, Galley & Wardroom**: 4 three-tier hydroponic aero-grow racks with crop canopies and LED grow-light bars, 3 promenade herb planters, galley food-prep bay, and a 6-seat communal wardroom dining table.
  - **Quadrant 3 (`191°–259°`) — Countermeasures Gym, Medical Infirmary & Hygiene**: 2 space treadmills, ARED resistive exercise machine with twin pneumatic load cylinders, partitioned medical bay with examination berth, overhead CT/MRI diagnostic scanner arch & vital-signs monitor, and 2 frosted-glass zero-loss hygiene stalls.
  - **Quadrant 4 (`281°–349°`) — Operations Bridge, Science Lab & Workshop**: 3 triple-screen flight operations consoles with operator chairs, promenade tactical orbital display table, 4 ISPR science payload racks, transparent biological research glovebox, additive-manufacturing 3D-printer workbench, and an armored SPE solar-storm radiation shelter alcove.
- **[`src/power_thermal.py`](src/power_thermal.py)** (`solar_truss_core`, `solar_wing_stbd`, `solar_wing_port`, `radiator_assembly`) — Fixed inner aluminum space-frame solar truss stubs at `Z = +5.90 m` with gold-MLI Li-Ion battery IEAs & SARJ rotary stators; articulating port & starboard CFRP-spined triple-junction PV wings (`54.4 m` span, `380 mm` clear of the ring even at vertical `90°` tilt); orthogonal white ribbed ammonia ATCS radiator wings along `±Y` at `Z = -5.60 m` (`2.08 m` clear below the ring).
- **[`src/assembly.py`](src/assembly.py)** (`space_habitat`, `space_habitat_cutaway`) — Full articulated station assembly and architectural cutaway (`330°` open zenith roof with 1 intact `30°` hull cross-section bay).

---

## 3. Kinematics, Parameters & Controls

The root models expose live viewer controls and articulated mechanisms:

- **Tunable Parameters (`src/assembly.py`)**:
  - `solar_tilt_deg`: Solar array alpha-gimbal angle (`-180°` to `+180°`, default `25°`).
  - `ring_phase_deg`: Initial centrifuge ring phase angle (`-180°` to `+180°`, default `0°`).
- **Joints**:
  - `ring_spin` (`RevoluteJoint`, Z axis, `±360°`): Rotates the entire centrifuge hub, spokes, ring, and 4-quadrant interior continuously.
  - `solar_stbd_alpha` / `solar_port_alpha` (`RevoluteJoint`, X axis at `x = ±6.40 m, z = +5.90 m`, `±180°`): Independent sun-tracking alpha gimbals.
- **Named Mechanism States**: `nominal`, `flat_stowed`, `spin_90`, `sun_track_60`, `edge_on_90`.
- **Configuration Sequence**: `orbital_ops` (`12 s` continuous `360°` constant-RPM centrifuge rotation with simultaneous solar tracking).

---

## 4. Verification Summary

- **Multi-Pose Interference Checks (`cad model interference`)**:
  - `space_habitat`: **PASS** — `0` overlapping pairs across all `608` parts at `5` poses (`as built`, `spin_90`, `sun_track_60`, `edge_on_90`, `orbital_ops@6`; `8,118` box-overlapping pairs evaluated, `0` unmeasured).
  - `space_habitat_cutaway`: **PASS** — `0` overlapping pairs across all `542` parts at `3` poses (`as built`, `spin_90`, `sun_track_60`).
- **Exact B-Rep Contact & Clearance Suite (`tmp/verify_habitat.py`)**:
  - Rotary bearing clearance (`rotary_seal_stator <-> rotating_hub_drum`): `70.00 mm`.
  - SARJ rotary joint gap (`stator <-> rotor`): `60.00 mm`.
  - Centrifuge-to-radiator clearance: `2,080.0 mm`.
  - Centrifuge-to-solar-wing clearance at extreme `90°` vertical tilt (`edge_on_90`): `380.0 mm`.
  - All primary structural mating interfaces (`solar_truss_collar`, `radiator_truss_collar`, `zenith_bulkhead_cap/idss_zenith`, `hub/spokes`, `spokes/ring`, `cupola_adapter/cupola`): `0.000 mm` flush contact.
- **Modeling Assumptions & Notes**:
  - Structural mass computed directly from solid CAD volumes (`~1,444 t` via `cad model inspect`) reflects solid conceptual representations of some non-structural sub-components (e.g., solid COPV cryo spheres, solid battery IEA boxes, solid `180 mm` pressure-hull + water-jacket wall modeled as aluminum alloy rather than lightweight honeycomb/water laminate). For launch-mass budgeting, shell/honeycomb wall factoring or explicit `mass()` declarations should be applied.
  - Continuous intermediate frames between sampled poses of `orbital_ops` were not individually checked by `interference`, though analytical radial/axial bounding envelopes guarantee clearance across the full `360°` travel of all three revolute joints.

---

## 5. Usage

```bash
# Build both full habitat and cutaway models in the live CAD Viewer
cad run src/assembly.py

# Inspect exact dimensions, materials, joints, states, and parameters
cad model inspect <MODEL_ID>

# Verify zero solid-to-solid interference across poses
cad model interference <MODEL_ID> --pose spin_90 --pose sun_track_60 --pose edge_on_90

# Render a studio preview or posed snapshot
cad model snapshot <MODEL_ID> tmp/hero.png --preview --camera 36:24 --size-profile presentation
cad model snapshot <MODEL_ID> tmp/tracked.png --pose sun_track_60

# Export CAD / 3D deliverables on demand
cad model export <MODEL_ID> STEP/aurelia_habitat.step GLB/aurelia_habitat.glb
```
