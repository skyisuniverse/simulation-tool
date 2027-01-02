# VR-headset

[VR-headset - CAD Model](../../../../../../../CAD-models/vr-headset) (generated with [text-to-cad](ideas/techstack/text-to-cad/text-to-cad.md))

[VR-headset - CAD Model - Screenshots](../../../../../../../CAD-models/vr-headset/tmp)

A parametric 3D CAD assembly of the **Nova XR** standalone pancake-optics VR/MR headset, including full internal optics, electronics/thermal architecture, ergonomic head-strap kinematics, and an engineering cutaway model.

## 3D Viewer

- Full VR Headset (interactive poses, motions & parameters): [...]()
- Engineering Cutaway View (left visor & glass sectioned): [...]()

## Architecture & Files Created

- [dims.py](../../../../../../CAD-models/vr-headset/src/dims.py) & [lib_shapes.py](../../../../../../CAD-models/vr-headset/src/lib_shapes.py): Shared anthropometric coordinates (+Z up, -Y forward), double-curved toroidal dome builders, and visor silhouette profiles.
- [visor_chassis.py](../../../../../../CAD-models/vr-headset/src/visor_chassis.py): Sculpted bead-blasted aluminum/titanium unibody frame (165 × 74.2 × 81.5 mm), 9 top exhaust vents, bottom cheek intake slots, recessed rear optical bulkhead with IPD stadium cutouts, knurled top-right Digital Crown, top-left Action Button, bottom-right IPD thumbwheel, left-flank USB-C port, coaxial temple hinge bosses, and 5 flush rear magnetic docking pads.
- [front_glass.py](../../../../../../CAD-models/vr-headset/src/front_glass.py): Double-curved laminated smoked borosilicate front visor glass with perimeter TPU seal gasket, matte-black inner optical mask (0.8 mm air gap behind glass), cyan brow status light bar, dual RGB passthrough cameras, quad wide-FOV angled SLAM/hand-tracking cameras, and a central ToF depth/IR module.
- [optics_module.py](../../../../../../CAD-models/vr-headset/src/optics_module.py): Left & right pancake optical stacks (curved meniscus eyepiece lenses, internal folded polarizing optics, 1.3" Micro-OLED displays with copper thermal spreaders, 8-diode ruby IR eye-tracking rings + IR eye cameras) riding on twin hardened stainless IPD guide rails with phosphor-bronze linear bushings and a central brass lead-screw.
- [internal_core.py](../../../../../../CAD-models/vr-headset/src/internal_core.py): T-shaped matte-black XR logic PCB, dual EMI-shielded SoCs (compute + R1 co-processor), LPDDR5X RAM, gold ENIG FPC connectors, copper vapor-chamber cold plate with dual swept copper heatpipes feeding finned aluminum exhaust heatsinks beneath the top vents, and twin 14-blade centrifugal cooling blowers.
- [facial_interface.py](../../../../../../CAD-models/vr-headset/src/facial_interface.py): Anatomically contoured woven light-seal frame magnetically docked to the rear chassis rim, 4-section pillowed memory-foam facial cushion, and twin soft TPU nose light-blocker flaps.
- [head_strap.py](../../../../../../CAD-models/vr-headset/src/head_strap.py): Coaxial hinged satin-titanium side arms with soft inner temple pads, padded overhead crown comfort arch with anodized clasps, pivoting off-ear spatial audio speaker pods, straight rear telescoping stainless rails, butterfly-contoured occipital halo cradle & rear memory-foam pad, integrated charcoal counterweight battery pack (with 4 cyan charge LEDs and underside USB-C port), and a 32-flute knurled rear fit-adjustment dial.
- [vr_headset.py](../../../../../../CAD-models/vr-headset/src/vr_headset.py): Root assembly (vr_headset) and cutaway (vr_headset_cutaway) with 3 viewer-tunable model.param controls (ipd, strap_extension, strap_tilt), 9 kinematic joints, 2 rack-and-pinion couplings (ipd_adjust for 58–72 mm symmetric IPD, strap_fit for 0–35 mm rear telescoping travel), 7 named mechanism states (nominal, narrow_ipd_58mm, wide_ipd_72mm, compact_fit, large_fit, donning_open, comfort_immersion), 2 playable configuration sequences (fit_and_ipd_demo, donning_cycle), and a 7-second exploded_showcase GLB animation.
- [.gitignore](../../../../../../CAD-models/vr-headset/.gitignore) and verification script [check_vr_headset.py](../../../../../../CAD-models/vr-headset/tmp/check_vr_headset.py).

## Verification Summary

- **Inspection (`cad model inspect`)**: 133 parts (83 distinct), overall nominal envelope `195.0 × 289.6 × 160.7 mm`, total volume `515,171 mm³`, estimated solid-body mass `0.861 kg`, 0 unweighed parts, 0 inverted solids, 9 joints, 2 sequences.
- **Exact Multi-Pose Interference (`cad model interference`)**: PASSED (0 overlapping pairs) across all 133 parts at 7 poses (`as built`, `narrow_ipd_58mm`, `wide_ipd_72mm`, `compact_fit`, `large_fit`, `donning_open`, `comfort_immersion`; 3,038 bounding-box pairs evaluated).
- Quantitative Kinematic Check ([check_vr_headset.py](../../../../../../CAD-models/vr-headset/tmp/check_vr_headset.py)):
  - Measured IPD center-to-center: `64.00 mm` nominal, `58.00 mm` narrow, `72.00 mm` wide.
  - Measured rear strap telescoping travel (`compact_fit` → `large_fit`): exact `35.00 mm`.
  - Measured `donning_open` upward lift (`+18°` coaxial temple tilt): `+64.87 mm` vertical lift on the occipital pad.
- **Visual Snapshot Review**: Verified front/rear hero previews, side & top views, cutaway view, `donning_open` & `compact_fit` poses, and rear eyepiece views at 58 mm vs 72 mm IPD.

## Assumptions & Unchecked Scope

- **Anthropometry & ergonomics**: Dimensions assume a 50th-percentile adult head envelope (`58–72 mm` IPD, `~16 mm` eye relief, `~177–212 mm` adjustable head length, `~110 mm` crown clearance).
- **Mass estimate**: The `0.861 kg` material mass treats the rear counterweight battery pack and cushions as uniform solid volumes rather than hollowed shells/lithium cells.
- **Not checked**: Continuous collision sweeps at intermediate timestamps between the 7 tested poses, structural FEA, and process-specific DFM checks (since no fabrication method was requested).

Let me know if you'd like to adjust the styling or dimensions, export STEP/STL/3MF/GLB files (including the baked `exploded_showcase` animation), render photoreal studio shots in Blender, or run a DFM check for injection molding, CNC machining, or 3D printing.

headset_hero_front
![](../../../../../../../CAD-models/vr-headset/tmp/headset_hero_front.png)

headset_hero_rear
![](../../../../../../../CAD-models/vr-headset/tmp/headset_hero_rear.png)

core_iso
![](../../../../../../../CAD-models/vr-headset/tmp/core_iso.png)

core_iso_v2
![](../../../../../../../CAD-models/vr-headset/tmp/core_iso_v2.png)

facial_iso
![](../../../../../../../CAD-models/vr-headset/tmp/facial_iso.png)

headset_compact_fit
![](../../../../../../../CAD-models/vr-headset/tmp/headset_compact_fit.png)

headset_cutaway_hero
![](../../../../../../../CAD-models/vr-headset/tmp/headset_cutaway_hero.png)

headset_donning_open
![](../../../../../../../CAD-models/vr-headset/tmp/headset_donning_open.png)

headset_donning_open_v2
![](../../../../../../../CAD-models/vr-headset/tmp/headset_donning_open_v2.png)

headset_narrow_ipd
![](../../../../../../../CAD-models/vr-headset/tmp/headset_narrow_ipd.png)

headset_side
![](../../../../../../../CAD-models/vr-headset/tmp/headset_side.png)

headset_top
![](../../../../../../../CAD-models/vr-headset/tmp/headset_top.png)

headset_wide_ipd
![](../../../../../../../CAD-models/vr-headset/tmp/headset_wide_ipd.png)

optics_back_58mm
![](../../../../../../../CAD-models/vr-headset/tmp/optics_back_58mm.png)

optics_back_72mm
![](../../../../../../../CAD-models/vr-headset/tmp/optics_back_72mm.png)

optics_iso
![](../../../../../../../CAD-models/vr-headset/tmp/optics_iso.png)

strap_iso
![](../../../../../../../CAD-models/vr-headset/tmp/strap_iso.png)

visor_back
![](../../../../../../../CAD-models/vr-headset/tmp/visor_back.png)

visor_front
![](../../../../../../../CAD-models/vr-headset/tmp/visor_front.png)

visor_front_v2
![](../../../../../../../CAD-models/vr-headset/tmp/visor_front_v2.png)

visor_iso_preview
![](../../../../../../../CAD-models/vr-headset/tmp/visor_iso_preview.png)

visor_iso_v2
![](../../../../../../../CAD-models/vr-headset/tmp/visor_iso_v2.png)

visor_iso_v3
![](../../../../../../../CAD-models/vr-headset/tmp/visor_iso_v3.png)

visor_top
![](../../../../../../../CAD-models/vr-headset/tmp/visor_top.png)
