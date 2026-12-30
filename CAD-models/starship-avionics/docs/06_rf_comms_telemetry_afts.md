# 06 — RF Communications, Starlink Plasma-Wake Telemetry & AFTS

## 1. Communications Architecture & Plasma-Blackout Solution

Conventional reentry spacecraft (Apollo, Shuttle, Dragon) suffer a **4 to 8 minute RF communications blackout** during Mach 25 -> Mach 8 hypersonic reentry because shock-heated air dissociates and ionizes into a dense plasma sheath ($n_e \sim 10^{12}\text{–}10^{14}\text{ cm}^{-3}$, plasma cutoff frequency $f_p = 9000\sqrt{n_e}\text{ Hz} > 10\text{–}30\text{ GHz}$) that reflects S-band and C-band signals.

Starship eliminates reentry blackout by combining **two architectural breakthroughs**:
1. **Conformal Leeward Starlink Phased Arrays (`S-STARLINK-A/B`)**: Mounted flush under high-temperature silicon-nitride / quartz-ceramic radomes on the **upper leeward side** of the Ship nosecone/payload bay. During the ~40°–65° angle-of-attack belly-flop reentry, the windward heatshield casts a **low-density rarefied plasma wake shadow** directly upward toward the **550 km LEO Starlink satellite constellation**! Looking *up* through the leeward wake at **Ku-band (14.0–14.5 GHz uplink / 10.7–12.7 GHz downlink)** avoids the dense windward bow shock entirely, suffering only **~11.5 dB** residual wake diffraction + heated radome loss instead of > 60 dB blackout.
2. **Adaptive Coding & Modulation (ACM) Telemetry Engine**:
   - **Nominal Orbital / Ascent Mode**: Up to **150 Mbps** continuous bidirectional link (full 200 Hz raw flight telemetry + up to 8 concurrent 4K H.265 live video feeds + real-time software/RTK uplinks).
   - **Peak Plasma Reentry ACM Mode**: Automatically steps down modulation to robust DVB-S2X QPSK/LDPC at **20 Mbps** (4 Mbps priority flight/TPS telemetry + 16 Mbps dual external flap/plasma cameras), closing the link with **+7.99 dB margin** even at 950 km worst-case slant range!
3. **Dual-Redundant S-Band Direct-to-Ground Backup (`B-SBAND` / `S-SBAND`)**:
   - Operates at **2,250 MHz** (15 W SSPA into wrap-around conformal patch arrays) to Starbase, Cape Canaveral, and downrange 3.7 m tracking stations. Carries **4 Mbps** CCSDS LDPC-coded mission-critical telemetry + encrypted command uplink with **+9.53 dB margin** even at 1,500 km horizon slant range in a worst-case -3 dBi pattern null.

---

## 2. Verified RF Link Budgets

All link budgets below are computed and verified in [`models/link_budget.py`](../models/link_budget.py) (see [`models/reports/link_budgets.json`](../models/reports/link_budgets.json)):

| Parameter | Ship Starlink Ku-Band (Peak-Plasma ACM) | S-Band Ground Backup (Horizon Worst-Case) | 77 GHz W-Band Landing Radar (Plume Lock) |
| :--- | :---: | :---: | :---: |
| **Frequency** | 14.25 GHz | 2.25 GHz | 77.0 GHz ($\lambda = 3.9\text{ mm}$) |
| **Slant Range / Altitude** | 950 km (35° elev. to LEO) | 1,500 km (5° horizon) | 1,500 m (initial lock alt.) |
| **TX Power / Antenna Gain** | 25 W (14.0 dBW) / 27.5 dBi | 15 W (11.8 dBW) / -3.0 dBi (null) | 2.0 W (33 dBm) / 28.0 dBi |
| **TX EIRP / Line Loss** | **39.98 dBW** (1.5 dB loss) | **6.26 dBW** (2.5 dB loss) | 31.0 dBW (monostatic) |
| **Free-Space Path Loss (FSPL)** | 175.08 dB | 163.01 dB | Two-way Radar Eq. ($R^4$, RCS = 25 m²) |
| **Environment / Plasma / Plume Loss** | **11.5 dB plasma wake** + 2.4 dB atm/ptg | 6.5 dB atm/pol/plume | **8.0 dB two-way CH4/LOX plume** |
| **Receiver G/T or Noise Figure** | +5.6 dB/K (Starlink v2 sat) | +13.7 dB/K (3.7 m ground dish) | 7.0 dB NF, 10 ms coherent chirp (100 Hz) |
| **Data Rate / Effective BW** | **20.0 Mbps** (150 Mbps orbital) | **4.0 Mbps** | 100 Hz effective Doppler BW |
| **Achieved $E_b/N_0$ or SNR** | **12.19 dB** | **13.03 dB** | **33.75 dB SNR** |
| **Required Threshold** | 4.20 dB (DVB-S2X LDPC) | 3.50 dB (CCSDS QPSK LDPC) | 13.50 dB ($P_d > 0.99, P_{fa} < 10^{-6}$) |
| **Verified Link Margin** | **+7.99 dB (PASS)** | **+9.53 dB (PASS)** | **+20.25 dB (PASS)** |

---

## 3. Telemetry Framing, Recording & Cyber Security

- **CCSDS + Authenticated Encryption**: All uplink commands (RTK corrections, abort/safeing, orbital burn updates) are authenticated with **AES-256-GCM + Ed25519 hardware-rooted keys** stored inside Tamper-Resistant Hardware Security Modules (HSMs) in each FCU; replay protection rejects out-of-window timestamps.
- **Store-and-Forward Black-Box Recorder**: Each FCU logs 100% of TT/RC traffic (~42 Mbps) locally to a 128 GB crash-hardened, thermally insulated pSLC NVMe module (> 6 hours continuous raw flight data) so zero engineering data is ever lost even if an antenna is damaged.

---

## 4. Autonomous Flight Termination System (AFTS)

Range Safety (FAA / USSF Eastern & Western Range RCC-319 compliance) mandates that a launch vehicle failing off-corridor be terminated autonomously without relying on ground-commanded RF destruct receivers (which suffer line-of-sight and human-in-the-loop delays).

```mermaid
flowchart TB
    subgraph AFTS_A["SEGREGATED AFTS VAULT A (Zero Shared Flight Power/Bus)"]
        BAT_A["Dedicated 28V Li-Ion / Thermal Battery A"]
        NAV_A["Dedicated Dual-Freq GNSS-A + MEMS IMU-A"]
        MCU_A["Dual-Lockstep AFTS Rule Engine A<br/>(Mission Corridor + Attitude + Time-to-Impact Gates)"]
        CDU_A["HV Capacitive Discharge Unit (CDU-A)<br/>Safe/Arm Electronic Interlock"]
        EBW_A["Exploding Bridgewire (EBW) / LVD Detonators<br/>LOX & CH4 Linear Shaped Charges (LSC-A)"]
        BAT_A --> MCU_A
        BAT_A --> CDU_A
        NAV_A --> MCU_A
        MCU_A -->|"Arm + Fire"| CDU_A --> EBW_A
    end

    subgraph AFTS_B["SEGREGATED AFTS VAULT B (Physically Opposite Hull Quadrant)"]
        BAT_B["Dedicated 28V Li-Ion / Thermal Battery B"]
        NAV_B["Dedicated Dual-Freq GNSS-B + MEMS IMU-B"]
        MCU_B["Dual-Lockstep AFTS Rule Engine B"]
        CDU_B["HV Capacitive Discharge Unit (CDU-B)"]
        EBW_B["EBW / LVD Detonators -> LSC-B"]
        BAT_B --> MCU_B
        BAT_B --> CDU_B
        NAV_B --> MCU_B
        MCU_B -->|"Arm + Fire"| CDU_B --> EBW_B
    end

    TLM["Primary Avionics Telemetry Bus"]
    MCU_A -.->|"1-Way Opto-Isolated Read-Only Health Tap"| TLM
    MCU_B -.->|"1-Way Opto-Isolated Read-Only Health Tap"| TLM
```

### 4.1 Strict AFTS Design Invariants
1. **Zero Electrical Coupling to Primary Avionics**: Each AFTS vault (`B-AFTS-A/B`, `S-AFTS-A/B`, 9.6 kg each) has its own hermetically sealed steel/titanium blast enclosure, independent 28 Vdc battery, independent GPS + MEMS IMU, independent RF antennas, and dedicated EBW firing lines. Only a **unidirectional opto-isolated telemetry tap** reports AFTS health/arm status to the primary FCU—no primary avionics short, software bug, or power outage can ever disable or falsely trigger AFTS.
2. **1-of-2 Termination Reliability**: Either Vault A *or* Vault B independently initiates full tank unzipping via dual redundant Linear Shaped Charges (LSC) along the LOX and CH4 domes plus engine cutoff relays, achieving $> 0.999$ termination reliability at 95% confidence (RCC-319-19).
3. **Rule Engine Gates**: Continuously evaluates Instantaneous Impact Point (IIP) against pre-loaded FAA flight corridor polygons, green-time validity, pitch/yaw tumble rate exceedance, and premature stage-separation / debris boundary limits. Automatically safes itself upon verified orbital insertion (`S-AFTS`) or confirmed Mechazilla tower catch (`B-AFTS` / `S-AFTS`).
4. **Insensitive High-Voltage Initiators**: EBW / LVD detonators require a calibrated **> 1,500 V / > 500 A sub-microsecond pulse** from the CDU, providing complete immunity to static discharge (ESD), stray 48 V/400 V wiring shorts, lightning, and high-intensity RF fields (HERO safe).
