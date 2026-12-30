# 07 — Thermal Control, EMI/EMC, Mechanical Packaging & Harnessing

## 1. Extreme Environmental Envelope

Starship avionics operate across one of the widest thermal, acoustic, and electromagnetic environments in aerospace engineering:
- **Acoustic & Random Vibration**: **165+ dB OASPL** at liftoff (33 Raptors = ~74 MN thrust) and hot-staging; random vibration qualification **22.4 $g_{\text{rms}}$** (20–2000 Hz) in aft skirt/engine bay, **14.1 $g_{\text{rms}}$** in forward avionics bays.
- **Thermal Extremes**:
  - Aft Engine Bay & Cryo Tank Bulkheads: **-180 °C** cryogenic chill-down proximity during tanking vs. **+140 °C** ambient radiative soak during engine burn.
  - Ship Nosecone Avionics Bay during Mach 25 Reentry: Exterior windward TPS reaches **+1,450 °C**; interior bulkhead sees up to **+620 W** conductive/radiative aerothermal soak-back while exterior radiators are bypassed to avoid plasma impingement.
- **Vacuum & Rapid Depressurization**: Forward avionics bays are unpressurized (vented to ambient/vacuum during ascent at up to 6 kPa/s) to save pressure-vessel mass—meaning **zero convective air cooling in space or high-altitude reentry**. Every watt of avionics heat must move by **solid conduction** into a liquid-cooled / PCM cold plate!

---

## 2. Conduction-Cooled Packaging & Reentry PCM Thermal Architecture

Parametric 3D mechanical models of the chassis and bay rack are implemented in [`cad/fcu_chassis.py`](../cad/fcu_chassis.py), [`cad/pdu_enclosure.py`](../cad/pdu_enclosure.py), and [`cad/avionics_rack.py`](../cad/avionics_rack.py).

### 2.1 Chassis & Board Thermal Path
- **3U/6U Ruggedized Conduction-Cooled Chassis**: CNC-milled **Al 6061-T6** monolith housing with integrated wedge-lock card guides (`VITA 48.2` style). High-power silicon (SoC, PolarFire FPGA, SiC MOSFETs, POL inductors) transfers heat through 2 oz inner copper planes + thermal via arrays + gap pads (`6 W/m·K`) into chassis ribs -> bolted base flange -> **Bay Cold Plate** (total junction-to-cold-plate $\Delta T \le 16\text{ }^\circ\text{C}$).
- **Wire-Rope Shock & Vibration Isolators**: The entire Forward Avionics Bay Cold Plate & Rack assembly floats on **8 tuned stainless wire-rope isolators** bolted to the 9 m 304L stainless hull ring frames, cutting high-frequency random vibration transmission by > 12 dB and shielding the optical FOG IMU bench from acoustic shock.

### 2.2 Ship Reentry Phase-Change Material (PCM) Thermal Buffer
During the 12-minute Mach 25 hypersonic reentry and 3-minute belly-flop/catch window, Ship cannot expose exterior radiator loops to ionized plasma. Therefore, the Forward Avionics Cold Plate embeds a **5.5 kg sealed aerospace paraffin PCM thermal capacitor** ($T_{\text{melt}} = 44\text{ }^\circ\text{C}$, latent heat $h_f = 210\text{ kJ/kg}$, total latent capacity **1.16 MJ**) augmented by a low-flow cryogenic tank boil-off heat exchanger (350 W).

Verified transient results from [`models/thermal_power_sim.py`](../models/thermal_power_sim.py) over the 1,800 s Deorbit -> Peak Reentry -> Flip & Catch -> Post-Catch window:

| Thermal Node | Initial Temp | Peak Verified Temp | Qualification Limit | Margin / Notes |
| :--- | :---: | :---: | :---: | :--- |
| **Avionics Bay Cold Plate** | 22.0 °C | **44.01 °C** | 65.0 °C | **+21.0 °C margin**; clamped cleanly at PCM melt plateau |
| **FCU Peak Silicon Junction** | 38.0 °C | **60.01 °C** | 85.0 °C (industrial/aero) | **+25.0 °C margin**; zero thermal throttling |
| **Paraffin PCM Melt Fraction** | 0.0% | **35.6%** | 100.0% | **64.4% latent reserve** handles 2× worst-case reentry soak-back |
| **Aft 400 V HV Battery Pack** | 24.0 °C | **37.19 °C** | 60.0 °C | **+22.8 °C margin** even through 345 kW flip & catch surge |

---

## 3. EMI/EMC, Grounding & Lightning Protection

Operating **350 kW of 400 V SiC switching inverters** ($dV/dt > 30\text{ V/ns}$) inside the same stainless-steel cylinder as **microvolt cryogenic sensor bridges, 1 Gbps Ethernet, and 14 GHz Starlink receivers** demands rigorous electromagnetic compatibility (tailored **DO-160G / MIL-STD-461G**):

1. **Single-Point Chassis Grounding & Floating HV Bus**:
   - The 400 V HV bus is strictly **floating (IT isolated)** from the 304L stainless hull; chassis bond resistance is monitored continuously by IMDs.
   - The 48 V LV return is single-point bonded at the primary PDU star ground; all inter-bay data links (1000BASE-T1, CAN-FD, LVDS CCDL) are **transformer- or capacitively-isolated** (≥ 1.5 kVrms) to eliminate ground loops across the 71 m / 52 m conductive hull.
2. **Enclosure Shielding**:
   - Every FCU, Switch, PDU, and AFTS chassis achieves **> 80 dB shielding effectiveness** (10 MHz–18 GHz) via conductive chromate (Alodine) mating flanges, beryllium-copper / silicone-silver EMI gaskets, and **360° backshell braid terminations** on all **MIL-DTL-38999 Series III** circular connectors.
3. **SiC Inverter Filtering**:
   - Common-mode nanocrystalline chokes + X/Y EMI film capacitors on every 400 V inverter DC input and shielded 3-phase motor leads limit radiated emissions below RE102 limits.
4. **Lightning Direct & Indirect Effects (DO-160G Section 22)**:
   - The 4 mm 304L stainless steel hull acts as an extraordinary **Faraday cage**, conducting up to 200 kA direct lightning strikes along the exterior skin.
   - External harnesses inside aerodynamic raceways use **double-layer braided nickel-plated copper over-shields** grounded at both ends, and every external pin on FCU/RIO/PDU connectors integrates **TVS transient suppression diodes + series common-mode chokes** rated for Level 4 induced pin transients.

---

## 4. Harnessing, Raceway Segregation & Cryogenic Wire Spec

| Harness Class | Routing Raceway | Insulation & Jacket | Shielding & Connectors |
| :--- | :--- | :--- | :--- |
| **400 V HV Actuation Feeders** | Dedicated **Aft & Fwd HV Conduits** (orange jacket, ≥ 150 mm separation from data) | Cross-linked ETFE / Kapton-PTFE (200 °C, cryogenic flex-rated) | Heavy braided shield + high-voltage interlock loop (HVIL); Amphenol/TE HV bolted lug or RADSOK connectors |
| **48 V LV & TTEthernet Bus A** | **Port Hull Raceway (270°)** | Fluoropolymer FEP/PTFE (AS22759/87) | 100 Ω shielded twisted single-pair (1000BASE-T1); MIL-DTL-38999 Series III composite/Al shells |
| **48 V LV & TTEthernet Bus B** | **Starboard Hull Raceway (90°)** | Fluoropolymer FEP/PTFE (AS22759/87) | Physically separated 9.0 m across the tank diameter from Bus A (survives localized debris/tile impact) |
| **AFTS A & B Firing Harnesses** | Dedicated **Red-Anodized Steel Conduit** | Twin-axial shielded high-voltage silicone/FEP | Physically segregated from all vehicle wiring; dedicated keyed circular connectors preventing mis-mating |

- **Total Harness Mass (Verified)**: **215.0 kg** on Super Heavy Booster (71 m length + 33 engine drops + HSR umbilical) and **165.0 kg** on Upper Stage Ship (52 m length + 4 flap drops + 120 TPS thermocouples)—representing ~18% of total avionics mass, dramatically lower than point-to-point analog architectures thanks to distributed RIO concentrators and single-pair 1000BASE-T1 Ethernet.
