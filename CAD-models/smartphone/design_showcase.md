# Latest-Generation Flagship Smartphone — 3D CAD Design Showcase

A parametric 60-part 3D CAD assembly modeled in `build123d` for a **6.3-inch latest-generation flagship smartphone** (inspired by the iPhone 17 Pro / 18 Pro unibody camera-plateau architecture).

## Visual Showcase

Front 3/4 Studio Preview — Super Retina XDR OLED, compact Dynamic Island, Action & Volume buttons
![Front 3/4 Studio Preview — Super Retina XDR OLED, compact Dynamic Island, Action & Volume buttons](../../CAD-models/smartphone/tmp/preview_front_iso.png)

Rear 3/4 Studio Preview — Sculpted aluminum unibody, full-width camera plateau, frosted Ceramic Shield back glass inset, Power & Camera Control buttons
![Rear 3/4 Studio Preview — Sculpted aluminum unibody, full-width camera plateau, frosted Ceramic Shield back glass inset, Power & Camera Control buttons](../../CAD-models/smartphone/tmp/preview_back_iso.png)

Camera Plateau Close-Up — Triple Pro Fusion 48MP optics (Ultra-Wide, Main with variable-aperture iris, Tetraprism Telephoto), True Tone Flash, Rear Mic, and LiDAR
![Camera Plateau Close-Up — Triple Pro Fusion 48MP optics (Ultra-Wide, Main with variable-aperture iris, Tetraprism Telephoto), True Tone Flash, Rear Mic, and LiDAR](../../CAD-models/smartphone/tmp/preview_camera_closeup.png)

Internal Engineering Stack (Rear Glass Hidden) — Segmented MagSafe ring, Qi2 copper charging coil, stacked logic board EMI shields, steel-cased L-shaped battery, Taptic Engine, and bottom speaker
![Internal Engineering Stack (Rear Glass Hidden) — Segmented MagSafe ring, Qi2 copper charging coil, stacked logic board EMI shields, steel-cased L-shaped battery, Taptic Engine, and bottom speaker](../../CAD-models/smartphone/tmp/internals_back.png)

Exploded Assembly View — All 60 discrete exterior and internal solid parts
![Exploded Assembly View — All 60 discrete exterior and internal solid parts](../../CAD-models/smartphone/tmp/exploded_back.png)


## Key Specifications

| Parameter | Value | Notes |
| --- | --- | --- |
| **Body Envelope** | 150.0 × 71.9 × 8.75 mm | 73.2 mm width incl. buttons; 13.64 mm max depth incl. camera rings |
| **Outer Corner Radius** | 11.50 mm | Concentric across front glass, OLED bezel, plateau, and rear inset |
| **Enclosure Architecture** | Anodized aluminum unibody | Asymmetric edge fillets (0.85 mm front, 1.45 mm rear), 6 contour-matched flush RF antenna bands |
| **Rear Camera Plateau** | 64.7 × 36.0 mm, +2.78 mm rise | Integrated base cove transition; 3 lenses (+2.11 mm titanium rings), Flash, Rear Mic, LiDAR |
| **Rear Glass Inset** | 64.3 × 102.6 × 0.66 mm | Flush frosted Ceramic Shield window for RF-transparent MagSafe & Qi2 charging |
| **Front Display Stack** | 69.5 × 147.6 mm cover glass | 0.36 mm optical air gap to 6.3" OLED panel, compact Dynamic Island (18.6 × 4.8 mm) with 18MP selfie & Face ID IR optics |
| **Controls & I/O** | 5 side controls + USB-C | Action, Vol Up/Down (left); Side/Power, flush sapphire Camera Control slider (right); USB-C w/ gold contacts, 2 pentalobe screws, 5+5 acoustic grilles (bottom) |
| **Internal Architecture** | Full non-overlapping layout | Copper vapor chamber, matte-black stacked logic board + EMI shields, steel-cased L-shaped battery, 18-segment MagSafe ring + alignment bar + copper Qi2 coil, Taptic Engine, bottom speaker |
| **Computed Assembly Mass** | 194.5 g (0.1945 kg) | Calculated from assigned physical materials across all 60 parts |

## Project Files

- [spec.py](../../CAD-models/smartphone/src/spec.py) — Shared parametric dimensions, clearances, and finish palette
- [geom.py](../../CAD-models/smartphone/src/geom.py) — Reusable right-handed `build123d` primitives
- [chassis.py](../../CAD-models/smartphone/src/chassis.py) — `unibody_chassis` and `antenna_bands`
- [display.py](../../CAD-models/smartphone/src/display.py) — `front_display` (Ceramic Shield 2 glass, OLED bezel/panel, Dynamic Island TrueDepth optics, earpiece mesh)
- [back_glass.py](../../CAD-models/smartphone/src/back_glass.py) — `rear_glass_inset`
- [cameras.py](../../CAD-models/smartphone/src/cameras.py) — `camera_system` (triple lenses, flash, LiDAR, rear mic, internal sensor housing)
- [controls.py](../../CAD-models/smartphone/src/controls.py) — `controls_and_io` (side buttons, Camera Control slider, USB-C, security screws, acoustic meshes)
- [internals.py](../../CAD-models/smartphone/src/internals.py) — `internal_stack` (vapor chamber, logic board, L-shaped battery, MagSafe/Qi2, Taptic Engine, speaker)
- [smartphone.py](../../CAD-models/smartphone/src/smartphone.py) — Root `smartphone` assembly with built-in `explode_reveal` GLB animation

## Verification Summary

- **Exact Solid Interference (`cad model interference`)**: `OK` — 0 overlapping pairs across all 60 parts (93 bounding-box pairs evaluated, 52 measured directly by OCCT).
- **Geometry & Mass Inspection (`cad model inspect`)**: All 60 solids positively oriented (0 inverted solids), exact envelope `73.2 × 13.64 × 150.0 mm`, volume `68,382 mm³`, mass `0.1945 kg`.
- **Numeric Clearance Audit**: Verified exact clearances across optical air gaps (`0.36 mm` front glass-to-OLED, `0.48 mm` camera sapphire-to-barrel), MagSafe clearance behind rear glass (`0.565 mm`), button pockets (`0.12 mm`), and chassis seating (`0.04–0.08 mm`).
