# Starship Universal Static Fire Test Pad (`USF-1`)

A 1:1 scale (millimetres, `+Z` up, `+Y` exhaust) parametric **build123d** CAD design of a SpaceX Starship multi-article static fire test complex combining:

- **Starbase Pad 2 / OLM architecture**: Deep reinforced-concrete flame trench (`12.0 m` wide × `6.5 m` deep), curved twin-plate water-cooled steel J-deflector with perforated showerhead blast apron, elevated 6-leg box-girder test mount ring (`9.2 m` clear bore), and **20 synchronized articulated hydraulic hold-down clamps**.
- **Massey's Ship Static Fire Adapter**: Lock-in **Modular Ship & Multi-Raptor Adapter Ring** that clamps directly into the same 20 base lugs as Super Heavy, providing **6 load-cell instrumented Ship hold-down towers** and **3 curved steel RVac exhaust/acoustic blast shrouds**.
- **McGregor Vertical Raptor Test Bay**: Dedicated adjacent 4-column A-frame vertical single/multi-Raptor engine test stand over an acoustically isolated secondary flame trench (`5.0 m` wide × `4.0 m` deep), complete with a 4-column thrust measurement load frame, close-coupled vertical LOX & LCH4 high-pressure run tanks, and an **articulated cantilevered overhead engine hoist**.
- **Shielded Cryogenic & Rapid-Discharge Water Deluge Farms**: Protected behind a `6.5 m`-tall buttressed reinforced-concrete South blast wall with dedicated pipe-chase portals:
  - 4 vertical vacuum-jacketed LOX silos (`3.7 m` OD × `17.6 m` tall) + LN2 subcooler pump skid
  - 4 horizontal pressurized LCH4 bullet tanks + `18 m` methane flare stack
  - 6 horizontal pressurized water deluge tanks (4 lower + 2 elevated stacked) + 4 high-pressure GN2 pressurization spheres feeding twin `DN1000` main trench headers, a `DN350` upper ring spray header, and a `DN500` Raptor bay branch
- **36 m Lattice Umbilical Tower & Dual Articulated QD Swing Arms**: Independent Booster Quick Disconnect (`Z = 15.8 m`) and Ship Quick Disconnect (`Z = 21.8 m`) articulated cryogenic swing arms, plus a hardened concrete DAQ telemetry bunker, 2 armored high-speed optical camera pods, and 4 corner `38 m` lightning protection masts.

## Project Structure

```text
src/
  static_fire_pad.py     # Root assemblies & test configurations (start here)
  foundation_trench.py   # Reinforced concrete pad slab, dual trenches, plinths & blast walls
  flame_deflector.py     # Main (11.5 m) & Raptor (4.6 m) water-cooled J-deflectors & spray headers
  test_mount.py          # Main Universal Test Stand (20 coupled clamps) & Modular Ship Adapter Ring
  umbilical_tower.py     # 36 m steel lattice tower + articulated BQD & SQD swing arms
  raptor_test_stand.py   # Dedicated Vertical Raptor Engine Test Bay + articulated overhead crane
  cryo_tank_farm.py      # LOX silos, LCH4 bullets, subcooler skid, flare stack & cryo piping
  deluge_system.py       # 6 water deluge bullets, 4 GN2 spheres & twin DN1000 deluge headers
  site_structures.py     # Hardened DAQ bunker, 4 lightning towers & 2 armored camera pods
  test_articles.py       # Reference Raptor SL, Raptor Vac, 33-engine Super Heavy & 6-engine Ship
  lib/
    dimensions.py        # Shared master coordinate layout & interface datums (mm)
    materials.py         # Aerospace PBR materials & color palette
    geo.py               # Structural beams, smooth revolved vessels & swept 3D pipe helpers
```

## Building & Viewing

```bash
cad run src/static_fire_pad.py
```

Key `@model` configurations built by `src/static_fire_pad.py`:

| Model | Description |
| --- | --- |
| `static_fire_pad` | Full Universal Static Fire Test Complex with all 23 articulated joints & test sequences |
| `pad_super_heavy_test` | Full pad configured with a 33-engine Super Heavy Booster locked on the 20 hold-down clamps & BQD mated |
| `pad_starship_ship_test` | Full pad fitted with the Modular Ship Adapter Ring & 6-engine Starship Upper Stage (3 SL + 3 RVac) & SQD mated |
| `main_stand_closeup` | Focused engineering assembly of the Main Test Stand, Water-Cooled J-Deflector, and Ship Adapter Ring |

## Key Dimensional Datums (`mm`)

| Parameter | Value |
| --- | --- |
| Overall Pad Footprint | `66,000 × 58,000 mm` (`66 m × 58 m`) |
| Main Flame Trench | `12,000 mm` wide (`16,000 mm` flared exit) × `6,500 mm` deep |
| Raptor Bay Flame Trench | `5,000 mm` wide (`6,400 mm` flared exit) × `4,000 mm` deep |
| Main Test Mount Ring | `15,200 mm` OD, `9,200 mm` clear bore, deck at `Z = +12,500 mm` |
| Hold-Down Interface | 20 coupled hydraulic clamps (`0°` locked / `42°` retracted) at `Z = +12,850 mm` |
| Ship Adapter Deck | `Z = +12,500 .. +15,200 mm`, 6 load cells at `Z = +15,400 mm`, 3 RVac blast shrouds |
| Umbilical Tower | `6,000 × 6,000 × 36,000 mm` (`44,000 mm` with lightning mast) |
| QD Swing Arms | BQD at `Z = +15,800 mm`, SQD at `Z = +21,800 mm` (`0°` mated / `72°` stowed) |
| Raptor Vertical Stand | Thrust deck at `Z = +11,000 mm`, `3,300 mm` bore, gantry top at `Z = +26,000 mm` |
