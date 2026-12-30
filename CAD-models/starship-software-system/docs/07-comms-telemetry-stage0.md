# 07 — Communications, Telemetry, Stage 0 & Ground Systems

Starship's rapid reusability treats the ground launch infrastructure (**Stage 0**) not as passive civil concrete, but as an active, real-time software peer tightly coupled to both Super Heavy and Ship during cryogenic loading, liftoff, and mid-air tower catches.

---

## 1. Stage 0 Real-Time Software Architecture

Stage 0 comprises two primary safety-critical software control clusters connected over redundant deterministic fiber rings to Mission Control (MCC):

```mermaid
flowchart LR
    subgraph MCC["Mission Control Center (MCC)"]
        FDO["Flight Director & Discipline Consoles"]
        CMD["TPI Command Signing Gateway (HSM)"]
        TLM_DB["Real-Time Telemetry Broker & Time-Series Store"]
    end

    subgraph Stage0["Stage 0 Real-Time Clusters"]
        OLM_CTRL["OLM & Tank Farm Cluster (Dual-Redundant RT)"]
        TWR_CTRL["Mechazilla Catch Tower Cluster (Dual-Redundant RT)"]
        TRACK["Tower Sensor Array (Optical Cameras + Lidar + Radar + UWB)"]
        SAFE_PLC["Independent Safety PLC (Hardware Interlocks)"]
    end

    subgraph Vehicle["Booster & Ship"]
        VEH_FC["Flight Computers (TMR 3x2)"]
        VEH_COMMS["Comms Processor (Starlink + S-Band + Catch RF)"]
    end

    FDO <--> TLM_DB
    FDO --> CMD
    CMD -->|"Signed AEAD Commands"| OLM_CTRL
    CMD -->|"Signed Catch Arming"| TWR_CTRL
    CMD -->|"Signed S-Band Uplink"| VEH_COMMS

    OLM_CTRL <-->|"Booster & Ship QD Umbilicals"| VEH_FC
    OLM_CTRL --- SAFE_PLC
    TRACK -->|"200 Hz Raw Target Detections"| TWR_CTRL
    TWR_CTRL <-->|"100 Hz Dedicated Catch RF"| VEH_COMMS
    TWR_CTRL --- SAFE_PLC

    VEH_COMMS <-->|"Authenticated Firewall"| VEH_FC
    VEH_COMMS -->|"Starlink + S-Band Downlink"| TLM_DB
```

### 1.1 Orbital Launch Mount (OLM) & Cryogenic Tank Farm Controller
- **High-Rate Subcooled Cryo Loading**: Orchestrates subcooled LOX and LCH4 loading (~4,600+ metric tons total across Booster and Ship) in `< 45 minutes`, dynamically balancing tank ullage vent valves, boil-off recirculation pumps, and Quick-Disconnect (QD) plate thermal seals in closed loop with Booster and Ship Propellant RIO telemetry.
- **Water-Cooled Flame Deflector (Deluge) Synchronization**: At `T-10 s`, Booster FSW commands OLM deluge ramp-up; OLM pressure/flow sensors must report nominal manifold pressure back to Booster FSW before `T-3.2 s` or the ignition sequencer executes an automated pad hold.
- **Hold-Down Clamps & QD Retract**: Hold-down clamps release strictly on a dual-authorized interlock (`Booster 2-of-3 TMR Release Command` AND `OLM Safety PLC Permit`), followed instantaneously by Ship/Booster QD arm retraction verified by hall-effect proximity switches.

### 1.2 Mechazilla Catch Tower Controller
- **Multi-Sensor Target Tracking (`200 Hz`)**: Fuses high-speed infrared/optical cameras tracking Booster/Ship fiducial retroreflectors, millimeter-wave tracking radar, and Ultra-Wideband (UWB) ranging transceivers into an authoritative **Tower-Frame Relative Pose Estimate** (`p_rel`, `v_rel`, `yaw/roll_rel`, covariance).
- **100 Hz Closed-Loop Catch Guidance Link**: Transmits `CatchGuidanceFrame` (defined in [interfaces.proto](../specs/interfaces.proto)) over a dedicated, low-latency dual-frequency licensed RF link (`< 5 ms` one-way transit time, PTPv2/GPS-timestamped) directly to the descending Booster or Ship.
- **Synchronized Chopstick Kinematics**:
  - Pre-positions arms to manifest catch height and wide capture spread prior to `T-60 s`.
  - Runs 500 Hz closed-loop winch/hydraulic servo control to close the catch arms along a velocity-matched profile as the vehicle descends into the vertical capture box (`z_rel < 2.0 m`).
  - Monitors redundant rail **Load Cells** and cushioned pin stops; as soon as vertical load exceeds contact verification threshold (`> 20%` dry vehicle weight across both arms), broadcasts `CONTACT_VERIFIED` at 200 Hz to trigger instantaneous Raptor cutoff.

---

## 2. Multi-Path Telemetry & Communications Stack

### 2.1 Transport Diversity
| Link | Direction | Typical Rate | Latency | Primary Role & Environment Resilience |
| :--- | :--- | :--- | :--- | :--- |
| **Dorsal Starlink Terminals** | Vehicle -> Ground (plus optional cmd relay) | `20 – 150 Mbps` | `30 – 80 ms` | Continuous high-rate engineering telemetry + multi-camera HD video; mounted on Ship's dorsal leeward side to maintain connectivity **through hypersonic reentry plasma** |
| **Direct S-Band Ground RF** | Bidirectional | `1 – 4 Mbps` down / `64 kbps` up | `5 – 20 ms` | Range-safety compliant telemetry backup & authenticated command uplink during ascent, terminal descent, and orbital ground-station passes |
| **Dedicated Catch RF** | Bidirectional (Vehicle <-> Tower) | `2 Mbps` deterministic | `< 5 ms` | Dedicated 100 Hz relative pose, Catch Commit quorum sync, arm-state telemetry, and load-cell contact handshake |
| **Deep-Space X/Ka-Band (Lunar/Mars)** | Bidirectional | `0.1 – 10 Mbps` | Light-time | High-gain phased-array / dish comms for cislunar HLS & Martian transit missions |

### 2.2 Telemetry Prioritization & Black-Box Recording
Telemetry serialization executes exclusively on **Lane 3** and the isolated **Comms Processor**, preventing RF congestion from ever impacting 200 Hz flight control:
- **Priority 0 (Guaranteed Critical — `10 Hz`)**: Vehicle FSM state, 3-string health bitmap, AFSS read-only heartbeat, catch commit status, active engine mask, navigation position/velocity/attitude.
- **Priority 1 (Primary Engineering — `50 Hz`)**: Full 33/6 Raptor ECU pressures/temps/RPMs, TVC & flap/grid-fin angles and currents, tank pressures/levels, ESKF innovations.
- **Priority 2 (High-Rate Diagnostics — `200 Hz` bursted)**: Raw IMU samples, structural bending/slosh accelerometer spectra, ECU valve traces.
- **Priority 3 (Live Engineering Video — Adaptive Bitrate)**: H.265 streams from engine bay, flap hinges, tank interiors, and external horizon cameras; dynamically throttled or shed whenever RF link margin drops below `3 dB`.
- **Onboard Black-Box Storage**: Local crash/fire-hardened NVMe/FRAM writes complete raw P0–P2 telemetry at `~200 MB/s` in a circular buffer for full post-flight physics correlation and anomaly forensics.

---

## 3. Mission Control (MCC) Ground Software

- **High-Throughput Telemetry Broker**: Ingests `> 500,000` telemetry channels per second across Booster, Ship, OLM, and Mechazilla into a low-latency distributed pub-sub bus + time-series database.
- **Real-Time Automated Limit Checker**: Continuously evaluates phase-dependent green/yellow/red bounds (automatically switching bound profiles as vehicle FSM advances from `PROPELLANT_LOAD` -> `ASCENT` -> `REENTRY` -> `CATCH`).
- **Role-Based Console Displays**: Dedicated real-time operators for `FLIGHT` (Flight Director), `GNC`, `PROP` (Raptor & Cryo), `AVIONICS`, `STAGE0` (OLM & Mechazilla), and `SAFETY/RANGE`.

---

## 4. Command Security & Cryptographic Authentication

Because Starship carries enormous kinetic/chemical energy and executes autonomous tower catches over wireless links, command integrity is treated as flight-safety critical:

1. **Authenticated Encryption Everywhere**: Every wireless command frame uses **AES-256-GCM** paired with an **Ed25519 digital signature**, strictly bound to:
   - `vehicle_unique_id` (prevents cross-vehicle replay between Booster and Ship or across test flights),
   - `monotonic_cmd_seq` (stored in non-volatile FRAM across warm reboots; prevents replay attacks),
   - `valid_until_tai_ns` (short-lived expiration window — e.g., `5 s` for `CATCH_ARMED` refresh).
2. **Two-Person Integrity (TPI) for Hazardous Commands**:
   - Commands capable of altering safety boundaries (`CATCH_ARMED`, `DEORBIT_COMMIT`, `ORBITAL_BURN_LOAD`, `TERMINAL_COUNT_START`) require **two distinct HSM-backed operator signatures** (e.g., Flight Director + GNC/Safety Lead) verified independently by all three TMR Flight Computers (`FC-A/B/C`) before a 2-of-3 vote accepts the command.
3. **Comms-to-FSW Hardware/Protocol Firewall**:
   - External RF modems and Starlink terminals terminate strictly inside the **Comms Processor** (isolated sandbox).
   - Communication from Comms Processor to the TSN Flight Network traverses a strict binary schema validator and hardware rate limiter (`<= 20 cmd/s`); raw IP/TCP routing into the flight control network is physically nonexistent.
