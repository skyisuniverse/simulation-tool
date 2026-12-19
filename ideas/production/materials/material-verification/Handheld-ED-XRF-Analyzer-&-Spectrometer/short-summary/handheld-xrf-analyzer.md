# Handheld ED-XRF Analyzer & Spectrometer — CAD Design Overview

A complete 95-part, zero-interference parametric 3D CAD assembly of a ruggedized **Handheld ED-XRF Spectrometer** inspired by the **SPECTRO xSORT (XHH04)** platform.

## Visual Showcase

Front Three-Quarter Studio Render
![](./xrf_hero_front.png)

Rear Operator Interface & 5-Inch HD Touchscreen
![](./xrf_hero_rear.png)

Open-Shell Internal Spectrometer Core
![](./xrf_open_internals.png)

Battery Swap State (65 mm Slide Travel)
![](./xrf_battery_swap.png)

## Standby vs. Active Measurement Cutaway (`Y = 0`)

Standby Pose: Trigger at Rest, iCAL Shutter Closed
![](./xrf_cutaway_standby.png)

Measuring Alloy Pose: Trigger Pulled 14°, iCAL Shutter Open 58°, Filter Wheel Indexed 60°
![](./xrf_cutaway_measuring.png)

## Key Engineering Metrics

| Specification | Target (SPECTRO xSORT XHH04) | Modeled CAD Assembly |
| --- | --- | --- |
| **Envelope (L × W × H)** | 230 × 93 × 270 mm | **226.2 × 93.4 × 270.0 mm** |
| **Total Mass** | ~1.64 kg (with battery) | **1.511 kg** (all 95 parts weighed; battery pack 0.322 kg) |
| **Optical Geometry** | Close-coupled ED-XRF nose | **45.00°** tube-to-SDD angle, `0.0000 mm` aim error to `SAMPLE_SPOT` |
| **Excitation Chain** | 50 kV / 2.5 W Rh-anode tube | Ceramic HV body, Cu anode, W radiation shield, Be window, 6-position filter wheel (Ti, Al, Cu, Open, Zr, Mo), Ø3 mm tungsten collimator |
| **Detection Chain** | Peltier-cooled SDD | Graphene entrance window, gold hermetic snout, TO-8 TEC canister, shielded preamp, Cu thermal bridge |
| **Safety & Calibration** | iCAL shutter + proximity interlock | Pivoting 316L stainless shutter with inlaid iCAL calibration target, dual IR proximity sensors, quick-change Kapton window, twin amber X-ray emission LED beacons |
| **Ergonomics & Interface** | 5" HD touchscreen + glove controls | 46° inclined Gorilla Glass display (`1.2 mm` air gap), raised tactile D-pad & 4 hard keys, 14° ribbed TPE pistol grip, light-squeeze yellow trigger |
| **Thermal Management** | Fanless sealed IP52 passive cooling | Dual conformally tapered 9-fin anodized 6061-T6 aluminum side radiators coupled to CNC optical bench (`0.2 mm` thermal pad gap) |
| **Multi-Pose Interference** | 0 clashes | **PASS** — 0 overlapping pairs across 95 parts and 8 poses |
