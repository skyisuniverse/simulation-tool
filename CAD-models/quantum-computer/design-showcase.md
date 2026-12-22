# Design Showcase (Reasoning)

Q-Core One, a parametric desktop Personal Quantum Computer 3D CAD assembly (`184` parts, `23.61 kg`, `240 × 244 × 414 mm` closed operating footprint).

## Architecture & Project Files

| Subsystem | Script | Highlights |
| --- | --- | --- |
| **Shared Specs** | [spec.py](./src/spec.py) | Master coordinate datums (`mm`, `+Z` up, `-Y` front), thermal stage heights, hinge kinematics, and material palette |
| **Lower Plinth & Cryocooler Base** | [base_plinth.py](./src/base_plinth.py) | 4 elastomer/titanium/brass anti-vibration feet, machined slate-anodized squircle chassis with gold deck inlay ring, side cooling louvers with internal twin copper fin radiators & pulse-tube compressor drum, recessed rear I/O (IEC C14 power, rocker switch, dual LC optical Q-Link, dual USB4, 10GbE, brass helium charging port, KF16 vacuum blank flange) |
| **RFSoC Control Drawer** | [control_drawer.py](./src/control_drawer.py) | Slide-out classical microwave pulse-synthesizer blade (`0–95 mm` travel): machined faceplate with titanium pull bar & brass thumbscrews, stainless slide rails, matte-black RF PCB with gold ENIG waveguides, copper micro-fin RFSoC heatsink, 4 EMI mixer cans, clock reference, and 8 blind-mate SMA bulkheads |
| **OLED Telemetry Display** | [telemetry_display.py](./src/telemetry_display.py) | Top-hinged brushed titanium bezel (`0–28°` upward ergonomic tilt) with borosilicate cover glass over cyan Bloch-ring, 8-bar qubit coherence readout, and gold cryo-temperature display |
| **Cryostat Frame & Vacuum Bell** | [cryo_frame.py](./src/cryo_frame.py) | Brushed titanium bottom & 300 K top vacuum flanges with Viton seals and M4 socket bolts, golden floor reflector dish, 5 mm optical borosilicate vacuum bell cylinder, sculpted rear monolith spine with twin stainless helium transfer lines, pulse-tube rotary valve turret, 8 hermetic SMA cryo-feedthroughs, and CNC hinge yokes |
| **Magnetic Shield Clamshells** | [magnetic_shields.py](./src/magnetic_shields.py) | Symmetric left/right fluted anodized-aluminum outer doors with satin nickel-iron mu-metal inner liners, PTFE thermal spacers, and gold leading-edge trim |
| **5-Stage Quantum Chandelier & QPU** | [cryo_chandelier.py](./src/cryo_chandelier.py) | Gold-plated OFHC copper thermal cascade (`50 K → 4 K → 800 mK → 100 mK → Mixing Chamber`) on staggered suspension struts, central pulse-tube/regenerator/He-3 still/exchanger/mixing-chamber column, 4 K HEMT amplifiers & circulators, 8 inline 800 mK cryo-attenuators, 100 mK IR filters, 8 swept semi-rigid copper-gold coaxial looms with inter-stage thermal S-bends, and an open-windowed split-pair copper Helmholtz magnet framing the vertical QPU cold-finger & Silicon-28 128-qubit processor die |
| **Root Assembly & Kinematics** | [quantum_computer.py](./src/quantum_computer.py) | Composes all 7 child models with coupled `shields` clamshell hinge (`0–105°`), sliding `control_drawer` (`0–95 mm`), and tilting `display_tilt` (`0–28°`); defines states `operating`, `showcase` (as built), `inspection`, and `service`, playable motion `reveal_cycle` (`8.2 s`), and GLB animation `showcase_reveal` |
| **Verification Script** | [verify_assembly.py](./checks/verify_assembly.py) | Automated exact-geometry checks on envelopes, 11 vertical load-path contacts, 5 clearances, and solid volume orientation |

## Verification Summary

- **Multi-pose interference (`cad model interference`): PASS** — 0 overlapping pairs across all `184` parts across `7` poses (`showcase`, `operating`, `inspection`, `service`, `reveal_cycle@1.1`, `reveal_cycle@3.5`).
- **Geometry & mass inspection (`cad model inspect`): PASS** — `184` parts (`157` distinct), `23.61 kg` total mass with realistic material assignments (anodized aluminum, gold-plated OFHC copper, brushed titanium, stainless steel, brass, borosilicate glass, elastomer, FR4/matte soldermask), 0 unweighed parts, 0 inverted solids.
- **Exact contact & clearance checks ([verify_assembly.py](./checks/verify_assembly.py)): PASS**
  - **Envelopes**: `240.0 × 244.0 × 414.0 mm` (`operating`), `376.8 × 248.3 × 414.0 mm` (`showcase`), `502.0 × 332.0 × 414.0 mm` (`service`).
  - All 11 load-path mating pairs measure `0.0000 mm` contact distance.
  - **Critical clearances**: borosilicate bell to 50 K stage `11.000 mm`; borosilicate bell to closed mu-metal shield `6.500 mm`; coax loom to 50 K bore `0.700 mm`; closed drawer faceplate to plinth bay `1.000 mm`; QPU magnet to chamber floor `11.300 mm`.
- **Visual review**: Inspected individual sub-assemblies plus full-system studio (`--preview`), solid, rear, `operating`, `service`, and `X = 0` section-cutaway snapshots in [tmp/](tmp/).

## Assumptions & Unchecked Scope

- **Design assumptions**: Modeled as a compact desktop closed-cycle hybrid cryogenic quantum workstation (`240 mm` squircle footprint, Silicon-28 spin/superconducting cold-finger QPU architecture, gold-plated OFHC copper thermal plates modeled with copper bulk density).
- **Not checked**: Continuous sweep interference at times between the 7 checked poses; cryogenic thermal load, vacuum pressure shell stress, or structural FEA; manufacturing DFM rules (no specific fabrication process was requested).

If you'd like, I can next export STEP/STL/GLB files, render a photorealistic Cycles studio hero shot or turntable video in Blender, generate a dimensioned PDF engineering drawing, or run a structural FEA study on the chassis or vacuum flanges.
