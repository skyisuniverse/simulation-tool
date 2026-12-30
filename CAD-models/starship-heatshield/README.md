# SpaceX Starship Heatshield (TPS) — Parametric CAD Design

Full-scale (1:1, millimetres, `+Z` up) parametric `build123d` CAD design of the **SpaceX Starship Thermal Protection System (TPS)** across three integrated engineering tiers:

## Models

| Script | Model | Description |
| --- | --- | --- |
| `src/starship_heatshield.py` | `starship_heatshield` | **Flagship curved 9 m barrel section (328 parts, 1.42 m × 1.30 m):** 4 mm 304L stainless steel skin with internal ring frames & stringers, leeward-to-windward edge fairing, Flight 5+ 2 mm secondary silicon ablative layer, 5 mm ceramic fiber blanket, 27 welded stud clusters (76 studs), 23 full/half-hex RCG-coated silica tiles with folded ceramic-felt "crunchwrap" gap seals, a progressive lower-right cutaway revealing all 6 layers, and an articulated hero inspection tile (`hero_tile_pull` `LinearJoint`, `service_check` sequence, `tps_layer_reveal` GLB animation). |
| `src/tile_closeup.py` | `tile_pin_mechanism` | **Single-tile attachment mechanism & 6-layer coupon (19 parts):** Full-scale hexagonal tile mated to a curved `R = 4500 mm` hull coupon with a live `tile_install` `LinearJoint` (`installed`, `engagement`, `service_removed` states and `install_cycle` sequence) showing the 4-finger spring-steel retainer clips locking into the welded stud grooves. |
| `src/starship_tps_overview.py` | `starship_tps_coverage` | **Full-vehicle Starship Block 2 TPS coverage (9.0 m dia × 52.1 m tall):** 304L stainless steel hull + tangent-ogive nosecone, 180° windward black RCG heatshield shell + nose stagnation dome, 180°-opposed aft flaps (17 m tip-to-tip span) with hinge plasma shields, 140° leeward-shifted Block 2 forward flaps, and 4 articulated flap `RevoluteJoint`s (`belly_flop_reentry`, `ascent_stowed`, `landing_flip`, `reentry_to_flip`). |
| `src/tile.py` | `hex_tile`, `half_hex_tile`, `retainer_socket`, `crunchwrap_seal`, `tile_assembly`, `half_tile_assembly` | Individual hexagonal & leeward-boundary half-hex silica-ceramic tiles (240 mm flat-to-flat × 33 mm thick, black RCG windward coating, waffle-pocketed white silica underside), 4-finger Inconel spring-clip retainer sockets with RTV collars, and folded ceramic-felt crunchwrap perimeter seals. Exposes tunable `tile_flat_to_flat`, `tile_thickness`, and `waffle_pocket_depth` parameters. |
| `src/fastener.py` | `mounting_stud`, `thermal_collar`, `stud_cluster`, `half_stud_cluster` | Capacitor-discharge welded dual-groove Inconel/316L mounting studs, sintered alumina thermal isolation collars, and tangentially seated curved-hull pin clusters. |
| `src/hull_panel.py` | `steel_hull_section`, `ablative_layer`, `thermal_blanket` | Curved 9 m barrel structural skin, internal circumferential ring frames (with weight-relief lightening holes and stringer mouseholes), longitudinal T-stringers, leeward edge fairing, and perforated thermal sub-layers. |

## TPS Layer Stackup (`src/spec.py`)

From interior tank wall outward (`R_outer = 4500.0 mm`):

1. **Internal Tank Stiffeners (`R = 4452..4496 mm`):** 304L stainless steel circumferential T-ring frames + longitudinal T-stringers passing through notched mouseholes.
2. **Primary Structural Hull (`R = 4496..4500 mm`):** 4.0 mm cryogenic 304L stainless steel barrel skin.
3. **Secondary Ablative Layer (`R = 4500..4502 mm`):** 2.0 mm silicon-based Flight 5+ backup ablative layer with `Ø17.2 mm` stud clearance holes.
4. **Ceramic Fiber Thermal Blanket (`R = 4502..4507 mm`):** 5.0 mm alumina-silica ceramic batting with `Ø17.2 mm` stud/collar pass-throughs.
5. **Mechanical Pin-and-Clip Hardware:** 3 capacitor-discharge welded locking studs (`Ø6.0 mm` shank, `Ø4.4 mm` locking groove, `Ø14.0 mm` weld flange) + sintered alumina thermal collars (`Ø16.2 mm` lip) per tile, engaging 4-finger spring-steel retainer collets bedded in red-amber RTV silicone.
6. **Hexagonal Silica-Ceramic Tiles & Crunchwrap Seals (`R = 4509..4542 mm`):** Flat-top/flat-bottom hexagonal tiles (`240.0 mm` flat-to-flat, `277.1 mm` point-to-point, `33.0 mm` thick, `3.6 mm` cold-state expansion seam) wrapped in folded ceramic-felt "crunchwrap" perimeter gap seals.

## Running & Checking

```bash
cad run src/starship_heatshield.py
cad run src/tile_closeup.py
cad run src/starship_tps_overview.py
cad run checks/verify_tps.py
```
