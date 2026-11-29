# EV-140 "VoltCarrier" — Battery-Electric Geared Bulk Carrier (CAD)

Parametric 1:1 scale (mm, `+Z` up) `build123d` CAD design of a **140 m zero-emission battery-electric geared dry-bulk carrier** (`~16,500 DWT` class, `~13,100 m³` 4-hold capacity) built for [text-to-cad](https://github.com/earthtojake/text-to-cad).

## Principal Particulars

| Parameter | Value |
| --- | --- |
| Length Overall (LOA) | `140.00 m` (`X = -70,000 .. +70,000 mm`) |
| Moulded Beam | `24.00 m` (`24.048 m` over welded shell strakes; `24.96 m` bridge wings) |
| Moulded Depth | `13.50 m` (main weather deck) / `15.70 m` (forecastle deck) |
| Design Draft (DWL) | `8.50 m` (white boot-topping band `8.20–8.75 m`) |
| Air Draft (Keel to Mast Tip) | `40.27 m` |
| Dry-Bulk Cargo Holds | `4` octagonal hopper holds (`~13,101 m³` total) with corrugated transverse bulkheads |
| Cargo Handling | `3 × 35 t` all-electric pedestal cranes (`16.2 m` jib, plumb-level clamshell grabs) |
| Swappable Battery Storage | `24 × 20-ft ISO` Megawatt LFP battery containers (`2 tiers × 2 rows × 6 abreast`, `~38 MWh`) |
| Propulsion & Thrusters | Twin `360°` pulling-type electric Azipods (`Ø3.8 m` bronze props) + twin `Ø1.8 m` electric bow thrusters |
| Shore Charging & Auxiliary | Port & starboard MCS shore-charging cabinets + bridge/wing monocrystalline Solar PV arrays |

## Project Layout

- `src/spec.py` — Shared principal particulars, convex naval hull lines math, and material color palette.
- `src/hull.py` — Monolithic welded steel hull (`1` solid) with bulbous bow, bilge keels, stern skeg, Azipod bossings, 4 octagonal hopper holds, corrugated transverse bulkheads, recessed battery bay well, and twin bow thruster tunnels.
- `src/cargo_system.py` — 4 stiffened hatch coamings and 8 articulated end-folding hatch cover leaves (`4` coupled `gear_pair` controls).
- `src/cranes.py` — 3 all-electric pedestal bulk cranes with slewing turrets, luffing jibs, and counter-balanced plumb-vertical clamshell grabs.
- `src/ev_powertrain.py` — 24-unit swappable 20-ft MW battery bay with cell-guide gantry, safety-orange HV DC busbar bridge, port/stbd MCS shore-power stations, twin steerable Azipods, and twin bow thruster impellers.
- `src/superstructure.py` — 5-tier stepped accommodation block, forward-raked full-beam bridge, zero-funnel EV thermal management cooling tower, rooftop Solar PV arrays, radar/comms mast, and stern SOLAS free-fall lifeboat.
- `src/deck_fittings.py` — Forecastle wave breakwater, twin electric anchor windlasses, stockless Hall anchors, foremast, longitudinal HV deck cable trays, aft mooring winches, bollards, and perimeter guardrails.
- `src/ev_bulker.py` — Root assembly composing all 6 subsystems with 19 kinematic joints, 7 gear couplings, 4 named poses (`sea_transit`, `port_berthing`, `cargo_loading`, `holds_open_inspection`), a `port_operations` viewer motion sequence, and a `battery_swap_showcase` GLB animation.

## Build & Inspect

```bash
cad run src/ev_bulker.py
```

Export deliverables on demand (replace `$ID` with the model id printed by `cad run`):

```bash
cad model export "$ID" STEP/ev_bulker.step GLB/ev_bulker.glb
```
