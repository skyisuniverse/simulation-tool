# SpaceX Starship V3 (Block 3) — Propellant Tank CAD & Multiphysics Engineering Report

## 1. Vehicle Propellant & Structural Mass Budget

| Stage | LOX Mass [t] | LCH4 Mass [t] | Total Propellant [t] | O/F Ratio | Dry Tank Shells [t] |
| --- | ---: | ---: | ---: | ---: | ---: |
| Super Heavy Booster V3 (72.3 m) | 2838.1 | 801.8 | 3639.9 | 3.540 | 205.67 |
| Starship Upper Stage Ship V3 (52.0 m) | 1246.5 | 351.3 | 1597.9 | 3.548 | 48.82 |
| **Full Stack V3 (124.3 m)** | **4084.6** | **1153.1** | **5237.7** | — | **254.49** |

## 2. All 8 Propellant Tank Geometric Specifications

| Tank ID | Propellant | OD [m] | Total H [m] | Wall [mm] | Internal Vol [m³] | Prop Mass [t] | Dry Mass [t] |
| --- | :---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `booster_main_lox` | LOX | 9.00 | 47.65 | 10.5 | 2411.3 | 2838.1 | 122.78 |
| `booster_main_ch4` | LCH4 | 9.00 | 23.95 | 4.5 | 1377.7 | 589.9 | 27.76 |
| `booster_ch4_transfer_tube` | LCH4 | 3.70 | 47.10 | 10.5 | 494.9 | 211.9 | 50.47 |
| `booster_lox_header` | LOX | 2.00 | 14.00 | 6.0 | 41.7 | 49.1 | 4.66 |
| `ship_main_lox` | LOX | 9.00 | 17.90 | 6.2 | 1034.5 | 1217.6 | 29.70 |
| `ship_main_ch4` | LCH4 | 9.00 | 14.85 | 4.2 | 800.1 | 342.6 | 16.13 |
| `ship_lox_header` | LOX | 3.30 | 5.40 | 3.8 | 24.6 | 29.0 | 1.51 |
| `ship_ch4_header` | LCH4 | 3.00 | 3.80 | 4.4 | 20.4 | 8.7 | 1.47 |

## 3. Structural FEA Summary (CalculiX 2.23 CAX8R/S8R + NASA SP-8007)

| Tank ID | CCX Proof vM [MPa] | CCX Max-Q vM [MPa] | Yield SF | Buckling SF (Unpress -> 6 bar) | CCX S8R Mode 1 [Hz] | Ext Collapse SF |
| --- | ---: | ---: | ---: | :---: | ---: | ---: |
| `booster_main_lox` | 624.7 | 932.5 | 1.22 | 0.96 -> 3.07 | 0.30 | N/A |
| `booster_main_ch4` | 1169.7 | 826.4 | 1.37 | 0.20 -> 2.77 | 0.44 | N/A |
| `booster_ch4_transfer_tube` | 434.2 | 436.7 | 2.60 | 9.73 -> 13.48 | 0.90 | 1.64 |
| `booster_lox_header` | 219.5 | 209.6 | 5.42 | 12.01 -> 16.24 | 2.02 | 2.21 |
| `ship_main_lox` | 885.4 | 911.3 | 1.25 | 0.57 -> 4.25 | 0.63 | N/A |
| `ship_main_ch4` | 1269.9 | 896.3 | 1.27 | 0.36 -> 5.82 | 0.75 | N/A |
| `ship_lox_header` | 1266.7 | 883.8 | 1.28 | 8.63 -> 28.64 | 15.95 | N/A |
| `ship_ch4_header` | 922.5 | 672.2 | 1.69 | 16.57 -> 40.32 | 14.57 | N/A |

## 4. CFD Summary (Slosh FVM, Sump Outflow / 1D MOC Water-Hammer, Ullage Stratification)

| Tank ID | Slosh f1 [Hz] | Baffle Force Drop [%] | Outlet v [m/s] | NPSHa / NPSHr | MOC Surge [MPa] | Ullage Mean T [K] | Pressurant Mass [kg] |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `booster_main_lox` | 0.400 | 9.2% | 5.46 | 5.09 | 0.055 | 355.8 | 15650 |
| `booster_main_ch4` | 0.451 | 10.0% | 1.17 | 4.98 | 0.044 | 370.3 | 4307 |
| `booster_ch4_transfer_tube` | 0.705 | 9.9% | 8.19 | 5.04 | 0.308 | 375.6 | 1525 |
| `booster_lox_header` | 0.959 | 18.5% | 7.41 | 4.51 | 0.100 | 377.9 | 276 |
| `ship_main_lox` | 0.448 | 10.1% | 5.16 | 4.39 | 0.044 | 310.7 | 7689 |
| `ship_main_ch4` | 0.451 | 9.2% | 6.83 | 4.77 | 0.104 | 313.1 | 2959 |
| `ship_lox_header` | 0.635 | 11.1% | 8.18 | 4.01 | 0.837 | 372.7 | 165 |
| `ship_ch4_header` | 0.751 | 10.7% | 8.27 | 4.93 | 0.281 | 373.6 | 69 |

## 5. Thermal & Cryogenic Summary (Boil-Off, Multi-Layer Reentry FVM, CalculiX CAX8 Chilldown)

| Tank ID | Pad Boil-Off [%/hr] | LEO MLI [%/day] | Peak Outer T [K] | Peak 30X Steel T [K] | CCX Cryo Shrink [mm] | CCX Thermal Stress [MPa] |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| `booster_main_lox` | 1.80 | 0.042 | 276 | 276 | 15.03 | 7.3 |
| `booster_main_ch4` | 1.65 | 0.039 | 455 | 455 | 13.62 | 2.8 |
| `booster_ch4_transfer_tube` | 10.51 | 0.066 | 128 | 129 | 5.62 | 16.5 |
| `booster_lox_header` | 0.00 | 0.109 | 122 | 122 | 3.16 | 0.0 |
| `ship_main_lox` | 0.94 | 0.039 | 1736 | 120 | 15.08 | 4.3 |
| `ship_main_ch4` | 1.01 | 0.042 | 1736 | 146 | 13.62 | 2.5 |
| `ship_lox_header` | 0.59 | 0.118 | 1916 | 116 | 5.65 | 0.2 |
| `ship_ch4_header` | 0.63 | 0.128 | 238 | 238 | 4.63 | 0.2 |

## 6. Engineering Scope & Modeling Assumptions

- Structural FEA uses linear-elastic CalculiX 2.23 (`CAX8R`/`CAX8` axisymmetric continuum & `S8R` 3D shells) combined with NASA SP-8007 imperfection knockdown factors; first-pass engineering sizing, not flight certification.
- Material model represents SpaceX cold-rolled 3/4-hard 30X/304L-301 stainless steel across 65 K to 1,250 K.
- CFD combines exact annular/cylindrical Bessel slosh eigenmodes, 2nd-order TVD-MUSCL SSPRK2 FVM free-surface slosh, 2D axisymmetric sparse FVM sump outflow, 1D elastic-pipe MOC water-hammer, and 2D axisymmetric autogenous ullage thermal stratification.
- Thermal analysis couples nonlinear Stefan-Boltzmann pad/LEO boil-off, implicit Backward-Euler multi-layer reentry TPS conduction, and CalculiX 2.23 `*COUPLED TEMPERATURE-DISPLACEMENT` cryogenic chilldown.
