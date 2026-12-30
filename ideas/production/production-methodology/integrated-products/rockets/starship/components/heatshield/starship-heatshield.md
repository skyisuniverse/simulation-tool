# Starship Heatshield

[Starship Heatshield - CAD Model](../../../../../../../../CAD-models/starship-heatshield) (generated with [text-to-cad](ideas/techstack/text-to-cad/text-to-cad.md))

[Starship Heatshield - CAD Model - Screenshots](../../../../../../../../CAD-models/starship-heatshield/tmp)

A full-scale (1:1, millimetres, +Z up) parametric build123d CAD design of the **Starship Heatshield (Thermal Protection System)** organized across three integrated tiers — from individual snap-fit ceramic tile hardware up to a 328-part curved 9 m barrel section and the full Starship Block 2 TPS coverage envelope.

## CAD Viewer Pages

Open these in your browser to orbit, slice with clip planes, drag mechanism poses, and play motion sequences:

- **Flagship Curved Heatshield Panel (`starship_heatshield`, 328 parts, 1.42 m × 1.30 m)**: [...]()
- **Single-Tile Pin Attachment & Cross-Section Coupon (`tile_pin_mechanism`, 19 parts)**: [...]()
- **Full-Vehicle Starship Block 2 TPS Coverage (`starship_tps_coverage`, 9 m × 52.1 m)**: [...]()
- **Individual Tile Assembly (`tile_assembly`, editable tile parameters)**: [...]()

## Design Architecture & Files Created

- [spec.py](../../../../../../../../CAD-models/starship-heatshield/src/spec.py) — Shared full-scale Starship 9 m barrel geometry (`R = 4500 mm`), 6-layer radial TPS stackup, flat-top hexagonal tiling pitch with convex barrel curvature allowance, analytic cylinder sector builder, and material definitions.
- [tile.py](../../../../../../../../CAD-models/starship-heatshield/src/tile.py) — Full-scale hexagonal (`hex_tile`) and leeward-boundary half-hex (`half_hex_tile`) silica-ceramic tiles (`240.0 mm` flat-to-flat × `277.1 mm` point-to-point × `33.0 mm` thick, `2.5 mm` beveled windward face painted matte black RCG glaze, raw off-white porous silica backside hollowed into 9 waffle pockets + equilateral rib truss + central tooling dimple + molded part-ID recess); 4-finger spring-steel `retainer_socket` inserts with red-amber RTV silicone bedding collars; folded ceramic-fiber felt `crunchwrap_seal` perimeter gap wraps with underside lip and mid-height labyrinth plasma-choke rib. Exposes live tunable viewer parameters (`tile_flat_to_flat`, `tile_thickness`, `waffle_pocket_depth`).
- [fastener.py](../../../../../../../../CAD-models/starship-heatshield/src/fastener.py) — Capacitor-discharge welded Inconel/316L `mounting_stud` (`Ø14 mm` weld flange, `Ø6 mm` shank, thermal-break relief neck, `Ø4.4 mm` primary snap-lock groove, conical bullet lead-in tip), sintered alumina `thermal_collar`, and tangentially seated 3-pin (`stud_cluster`) and 2-pin (`half_stud_cluster`) curved-hull arrays.
- [hull_panel.py](../../../../../../../../CAD-models/starship-heatshield/src/hull_panel.py) — Curved 4 mm 304L stainless steel barrel hull (`steel_hull_section`) with 3 internal circumferential T-ring frames (with circular weight-relief lightening holes and stringer pass-through mouseholes), 6 longitudinal T-stringers, and a beveled windward-to-leeward stainless steel edge closeout fairing; Flight 5+ 2 mm secondary silicon `ablative_layer` and 5 mm alumina-silica `thermal_blanket` with coaxial `Ø17.2 mm` stud clearance holes and stepped lower-right cutaway.
- [starship_heatshield.py](../../../../../../../../CAD-models/starship-heatshield/src/starship_heatshield.py) — Flagship 328-part curved barrel section combining the bare leeward 304L steel strip, edge fairing, 5 straight-border leeward half-hex tiles, 18 full hexagonal tiles, 27 stud clusters (76 studs), progressive lower-right cutaway cleanly exposing ceramic blanket → terracotta ablative → bare 304L steel by station, an articulated hero inspection tile (`hero_tile_pull` `LinearJoint`, `flight_ready` / `tile_inspection` states, `service_check` motion), and a `tps_layer_reveal` GLB animation.
- [tile_closeup.py](../../../../../../../../CAD-models/starship-heatshield/src/tile_closeup.py) — Single-tile curved hull coupon with live `tile_install` `LinearJoint` (`installed`, `engagement`, `service_removed` states and `install_cycle` motion) for close-up inspection and cross-sectioning of the pin-and-clip snap engagement.
- [starship_tps_overview.py](../../../../../../../../CAD-models/starship-heatshield/src/starship_tps_overview.py) — Full-scale Starship Block 2 upper stage (`9.0 m` diameter × `52.1 m` tall) showing the 180° windward black RCG shell + blunt nose stagnation dome, 180°-opposed aft flaps (`17.0 m` tip-to-tip span) with hinge plasma shields, 140° leeward-shifted swept Block 2 forward flaps, a terracotta callout frame marking the 1:1 barrel panel location, and 4 articulated flap `RevoluteJoint` s (`belly_flop_reentry`, `ascent_stowed`, `landing_flip`, `reentry_to_flip`).
- [verify_tps.py](../../../../../../../../CAD-models/starship-heatshield/checks/verify_tps.py), [README.md](../../../../../../../../CAD-models/starship-heatshield/README.md), [.gitignore](../../../../../../../../CAD-models/starship-heatshield/.gitignore) — Automated quantitative geometry/clearance verification suite and project documentation.

## Verification & Checks

- Exact B-rep Interference (`cad model interference`):
  - `tile_assembly`, `half_tile_assembly`, `stud_cluster`, `half_stud_cluster`, `steel_hull_section`: **PASS** (0 overlaps).
  - `tile_pin_mechanism`: **PASS** across all 4 poses (`as built`, `installed`, `engagement`, `service_removed`; 19 parts, 0 overlaps).
  - `starship_heatshield`: **PASS** across all 3 poses (`as built`, `flight_ready`, `tile_inspection`; 328 parts, 4,710 box pairs checked, 0 overlaps; total panel mass `90.17 kg`).
  - `starship_tps_coverage`: **PASS** across all 4 poses (`as built`, `belly_flop_reentry`, `ascent_stowed`, `landing_flip`; 13 parts, 0 overlaps).

- **Quantitative Geometry & Clearances ([verify_tps.py](../../../../../../../../CAD-models/starship-heatshield/checks/verify_tps.py))**:
  - `hex_tile`: `240.00 mm` flat-to-flat × `33.00 mm` thick, `1,098.9 cm³` (`33.2%` volume reduction from backside waffle & pockets; assembled tile mass `0.508 kg`).
  - `tile_pin_mechanism`: stud-to-hull tangent contact `0.00 mm` (`0.00 mm³` overlap), collar-to-blanket radial clearance `0.50 mm`, crunchwrap-to-blanket standoff `0.45 mm`, spring-clip radial float `0.20 mm`, `service_removed` travel `110.0 mm`.
  - `starship_heatshield`: vertical inter-tile gap `3.60 mm` (crunchwrap clearance `0.54 mm`), diagonal curved inter-tile gap `4.15 mm` (crunchwrap clearance `1.39 mm`), `hero_tile_pull` travel `125.0 mm`.
  - `starship_tps_coverage`: hull `9.00 m` dia × `52.10 m` tall, aft span `17.00 m`, overview TPS shell standoff `15.0 mm`.

- **Visual Snapshot Review**: Verified rendered views of the tile front/waffle underside, clipped pin-to-4-finger-clip cross-section, curved hull rear internal frames/mouseholes, flagship heatshield (`flight_ready`, `tile_inspection`, stepped cutaway), and full-vehicle Starship Block 2 windward/leeward/stowed/flip poses.

## Assumptions & Scope Limits

- **Proprietary internal dimensions**: SpaceX does not publish exact sub-millimetre tolerances for the tile socket inserts, spring retainer clips, stud locking grooves, or Flight 5+ ablative layer thickness; these are modeled to physically consistent engineering clearances (`240 mm` flat-to-flat × `33 mm` tile, `3.6 mm` cold expansion gap, `2 mm` ablative, `5 mm` ceramic blanket, `4 mm` 304L steel skin, `Ø6 mm` studs on a `64 mm` bolt circle, `400 kg/m³` silica core density).
- **Not checked**: Interference was verified at discrete named mechanism poses rather than continuously along swept paths (note that during snap-on insertion, the 4 spring-steel retainer fingers intentionally flex elastically over the `Ø6 mm` stud head before snapping into the `Ø4.4 mm` groove). No thermal, acoustic, or structural FEA or process-specific DFM check was run (no fabrication process was requested).

Let me know if you want to export STEP/STL/GLB deliverables, run a structural FEA check on the mounting stud/hull or tile rib structure, add a nosecone double-curvature tile transition patch, or refine any dimensions!

blanket
![](../../../../../../../../CAD-models/starship-heatshield/tmp/blanket.png)

closeup_back
![](../../../../../../../../CAD-models/starship-heatshield/tmp/closeup_back.png)

closeup_cut_true
![](../../../../../../../../CAD-models/starship-heatshield/tmp/closeup_cut_true.png)

closeup_installed
![](../../../../../../../../CAD-models/starship-heatshield/tmp/closeup_installed.png)

closeup_rear_true
![](../../../../../../../../CAD-models/starship-heatshield/tmp/closeup_rear_true.png)

closeup_removed
![](../../../../../../../../CAD-models/starship-heatshield/tmp/closeup_removed.png)

closeup_section
![](../../../../../../../../CAD-models/starship-heatshield/tmp/closeup_section.png)

half_tile_back
![](../../../../../../../../CAD-models/starship-heatshield/tmp/half_tile_back.png)

heatshield_cutaway
![](../../../../../../../../CAD-models/starship-heatshield/tmp/heatshield_cutaway.png)

heatshield_hero
![](../../../../../../../../CAD-models/starship-heatshield/tmp/heatshield_hero.png)

heatshield_inspect
![](../../../../../../../../CAD-models/starship-heatshield/tmp/heatshield_inspect.png)

heatshield_rear
![](../../../../../../../../CAD-models/starship-heatshield/tmp/heatshield_rear.png)

hull_rear
![](../../../../../../../../CAD-models/starship-heatshield/tmp/hull_rear.png)

retainer_cut
![](../../../../../../../../CAD-models/starship-heatshield/tmp/retainer_cut.png)

ship_flip
![](../../../../../../../../CAD-models/starship-heatshield/tmp/ship_flip.png)

ship_flip_v2
![](../../../../../../../../CAD-models/starship-heatshield/tmp/ship_flip_v2.png)

ship_leeward
![](../../../../../../../../CAD-models/starship-heatshield/tmp/ship_leeward.png)

ship_leeward_v2
![](../../../../../../../../CAD-models/starship-heatshield/tmp/ship_leeward_v2.png)

ship_stowed
![](../../../../../../../../CAD-models/starship-heatshield/tmp/ship_stowed.png)

ship_stowed_v2
![](../../../../../../../../CAD-models/starship-heatshield/tmp/ship_stowed_v2.png)

ship_windward
![](../../../../../../../../CAD-models/starship-heatshield/tmp/ship_windward.png)

ship_windward_v2
![](../../../../../../../../CAD-models/starship-heatshield/tmp/ship_windward_v2.png)

stud_cluster
![](../../../../../../../../CAD-models/starship-heatshield/tmp/stud_cluster.png)

tile_back
![](../../../../../../../../CAD-models/starship-heatshield/tmp/tile_back.png)

tile_top
![](../../../../../../../../CAD-models/starship-heatshield/tmp/tile_top.png)
