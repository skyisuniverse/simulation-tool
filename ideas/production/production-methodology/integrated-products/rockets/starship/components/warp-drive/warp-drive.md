# Warp Drive

[Warp Drive - CAD Model](../../../../../../../../CAD-models/warp-drive-for-starships) (generated with [text-to-cad](ideas/techstack/text-to-cad/text-to-cad.md))

[Warp Drive - CAD Model - Screenshots](../../../../../../../../CAD-models/warp-drive-for-starships/tmp)

<!--[Design report](../../../../../../../../)-->

## Architecture Highlights

- **Physics & Metric Architecture ([DESIGN.md](../../../../../../../../CAD-models/warp-drive-for-starships/DESIGN.md))**: Combines a White-optimized Ø12.96 m equatorial superconducting toroidal metric ring (40 copper/YBCO saddles + recessed Cherenkov-cyan positive-energy plasma channels) with 4 Fuchs–Helmerich–Bobrick–Martire (2024) discretized axial metric-shaping nacelles to maintain a flat Minkowski interior across Starship's nosecone crew decks and propellant tanks without exotic negative-energy matter.
- **Reusable SpaceX Starship Block 3 Integration ([starship_v3_hull.py](../../../../../../../../CAD-models/warp-drive-for-starships/src/starship_v3_hull.py))**:
  - True 52,100 mm tall, 9,000 mm diameter hollow 304L stainless hull with 6× Raptor 3 (3 sea-level + 3 RVac), hollow LOX & CH4 tanks with spherical-cap bulkheads, windward charcoal-ceramic TPS heat shield (+Y), aft flaps, redesigned smaller leeward-canted V3 forward flaps, relocated V3 nosecone catch pins (Z = 37.6 m), 2 pressurized crew habitat decks behind 3 flush sapphire windows, and spherical nosecone landing header tanks.
  - Zero Dead-Weight Bay Doors: The outer aerodynamic skins of the 4 deployable nacelles are Starship's flush 9.0 m hull mold line when stowed (2 windward TPS-clad, 2 leeward stainless), shear-latched between 4 continuous full-height load-transfer longerons (0°/90°/180°/270°).

- **Two-Stage Orbital Deployment Kinematics ([starship_warp_assembly.py](../../../../../../../../CAD-models/warp-drive-for-starships/src/starship_warp_assembly.py))**:
  - Stage 1 (pylon_deploy): 4 synchronized radial LinearJoints slide the conformal nacelles 2,600 mm outward along twin-rail Ti-6Al-4V tracks (R_hub: 3,700 → 6,300 mm), revealing the central D-³He FRC aneutronic fusion core, 4 gold-MLI GJ soliton capacitor banks, dual cryo helium/methane risers, and upper White–Juday laser interferometer deck (fusion_warp_core.py).
  - Stage 2 (ring_fold): 8 synchronized radial-axis RevoluteJoints unfold 8 curved 37.25° superconducting ring arcs 90° from vertical stowage inside the nacelles into a phase-locked 360° equatorial toroidal ring (warp_nacelle.py, toroidal_ring_arc.py).

...


---


preview_windward
![](../../../../../../../../CAD-models/warp-drive-for-starships/tmp/preview_windward.png)

preview_windward_v2
![](../../../../../../../../CAD-models/warp-drive-for-starships/tmp/preview_windward_v2.png)

preview_deployed
![](../../../../../../../../CAD-models/warp-drive-for-starships/tmp/preview_deployed.png)

preview_deployed_v2
![](../../../../../../../../CAD-models/warp-drive-for-starships/tmp/preview_deployed_v2.png)

preview_stowed
![](../../../../../../../../CAD-models/warp-drive-for-starships/tmp/preview_stowed.png)

preview_cutaway
![](../../../../../../../../CAD-models/warp-drive-for-starships/tmp/preview_cutaway.png)

core_preview
![](../../../../../../../../CAD-models/warp-drive-for-starships/tmp/core_preview.png)

nacelle_inboard_preview
![](../../../../../../../../CAD-models/warp-drive-for-starships/tmp/nacelle_inboard_preview.png)

raptors_bottom
![](../../../../../../../../CAD-models/warp-drive-for-starships/tmp/raptors_bottom.png)

cutaway_iso
![](../../../../../../../../CAD-models/warp-drive-for-starships/tmp/cutaway_iso.png)

core_iso
![](../../../../../../../../CAD-models/warp-drive-for-starships/tmp/core_iso.png)

cutaway_top
![](../../../../../../../../CAD-models/warp-drive-for-starships/tmp/cutaway_top.png)

cutaway_stowed_top
![](../../../../../../../../CAD-models/warp-drive-for-starships/tmp/cutaway_stowed_top.png)

arc_iso
![](../../../../../../../../CAD-models/warp-drive-for-starships/tmp/arc_iso.png)

hull_iso
![](../../../../../../../../CAD-models/warp-drive-for-starships/tmp/hull_iso.png)

warp_deployed_iso
![](../../../../../../../../CAD-models/warp-drive-for-starships/tmp/warp_deployed_iso.png)

warp_half_iso
![](../../../../../../../../CAD-models/warp-drive-for-starships/tmp/warp_half_iso.png)

warp_stowed_iso
![](../../../../../../../../CAD-models/warp-drive-for-starships/tmp/warp_stowed_iso.png)

section_cut_stowed
![](../../../../../../../../CAD-models/warp-drive-for-starships/tmp/section_cut_stowed.png)

section_cut_x
![](../../../../../../../../CAD-models/warp-drive-for-starships/tmp/section_cut_x.png)
