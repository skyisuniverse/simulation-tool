# Handheld ED-XRF Analyzer & Spectrometer

Parametric 3D CAD design of a ruggedized **Handheld Energy-Dispersive X-Ray Fluorescence (ED-XRF) Spectrometer** inspired by the **SPECTRO xSORT (XHH04)** platform, modeled in Python (`build123d` / `text-to-cad`).

## Key Specifications

| Parameter | Target (SPECTRO xSORT XHH04) | Modeled Assembly |
| --- | --- | --- |
| Overall Dimensions (L × W × H) | 230 × 93 × 270 mm | **226.2 × 93.4 × 270.0 mm** |
| Total Mass (with Li-ion battery) | ~1.64 kg | **1.51 kg** (all 95 parts weighed) |
| Excitation Source | 50 kV / 2.5 W Rh-anode X-ray tube | Modeled (Be window, W shield, Cu anode, ceramic body + 50 kV HV supply) |
| Detector | Peltier-cooled Silicon Drift Detector (SDD) | Modeled (graphene window, gold snout, TO-8 TEC canister, preamp, Cu thermal strap) |
| Optical Geometry | Close-coupled nose geometry | **45.00°** tube-to-SDD included angle aimed to `SAMPLE_SPOT` (`< 0.001 mm` ray error) |
| Standardization & Safety | Automated iCAL shutter + proximity interlocks + Kapton window | Articulated stainless shutter with inlaid iCAL calibration target, dual IR proximity sensors, quick-change bezel |
| Beam Conditioning | Multi-position primary filter wheel | Articulated 6-position motorized filter wheel (Ti, Al, Cu, Open, Zr, Mo) + 3 mm tungsten collimator |
| Operator Interface | 5-inch HD touchscreen + glove-friendly buttons + warning LEDs | 46° angled recessed Gorilla Glass display, tactile D-pad & 4 hard keys, twin amber X-ray warning beacons |
| Thermal Management | Fanless IP52 passive heat dissipation | Dual conformally tapered 9-fin anodized CNC aluminum side radiators coupled to CNC optical bench |
| Power | Quick-change 14.4 V Li-ion battery pack (~320–380 g) | Slide-in desktop-standing battery pack (**0.32 kg**) with dual yellow release latches & 5-pin gold contacts |

## Project Structure

```text
src/
  lib/
    spec.py          # Master parametric dimensions, datums, coordinate helpers, palette
  housing.py         # Split clamshell PC/ABS shell, SPECTRO yellow shock bumpers, TPE grip, IP52 port cover, lanyard loop
  nose_head.py       # Brushed 316L wear faceplate, quick-change Kapton window, proximity sensors, positioning camera & LEDs
  thermal.py         # Left & right conformally tapered 9-fin anodized CNC aluminum passive heatsinks
  display_ui.py      # 46° inclined 5-inch HD touchscreen, Gorilla Glass, glove-friendly keypad, amber X-ray warning beacons
  internals.py       # 50 kV X-ray tube, HV supply, W collimator, SDD + TEC + preamp, Cu bridge, Al optical bench, DPP/Android PCBs
  mechanisms.py      # Articulated pistol trigger, automated iCAL shutter arm, 6-position primary filter wheel rotor
  battery.py         # Quick-change 14.4 V Li-ion battery pack with flat stand base, TPE foot pads, latches & 5-pin contacts
  xrf_analyzer.py    # Root assembly with 4 moving joints, 4 mechanism states, measurement_cycle sequence & exploded_showcase animation
  checks/
    verify_xrf.py    # Automated geometric, optical alignment, mating, mass, and kinematic check suite
```

## Kinematics & Mechanism States

- **`trigger`** (`RevoluteJoint`, `0°..15°`): Light-squeeze gloved pistol trigger.
- **`ical_shutter`** (`RevoluteJoint`, `0°..58°`): Automated iCAL calibration & radiation-protection shutter blade inside the nose.
- **`filter_wheel`** (`RevoluteJoint`, `0°..300°`): 6-position motorized primary beam conditioning filter wheel (`60°` per filter step).
- **`battery_slide`** (`LinearJoint`, `0..72 mm`): Quick-change Li-ion battery pack sliding cleanly along the 14° pistol grip axis.

Named states: `standby`, `measuring_alloy`, `measuring_light_elements`, `battery_swap`.
Motion sequence: `measurement_cycle` (`5.2 s`).

## Usage

```bash
# Build the full assembly and posed measurement configuration
cad run src/xrf_analyzer.py

# Run geometric, optical, mating, mass, and kinematic verification
PYTHONPATH=src cad run src/checks/verify_xrf.py

# Run exact multi-pose interference checks
cad model interference <MODEL_ID> --pose standby --pose measuring_alloy --pose measuring_light_elements --pose battery_swap
```
