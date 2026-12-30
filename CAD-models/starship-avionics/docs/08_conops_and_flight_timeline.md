# 08 — Concept of Operations (ConOps) & Avionics Flight Timeline

## 1. End-to-End Reusable Mission ConOps

This ConOps traces exact avionics state transitions, power modes, bus activity, GNC sensor handoffs, and FDIR authority from final pad countdown through **Booster Mechazilla Catch** and **Ship 4-Orbit Cargo Mission -> Reentry -> Tower Catch**.

```mermaid
sequenceDiagram
    participant PAD as Launch Tower / GSE
    participant B_FCU as Booster TMR FCUs
    participant S_FCU as Ship TMR FCUs
    participant AFTS as Dual AFTS (B & S)
    participant SAT as Starlink LEO + Radar/LiDAR

    Note over PAD,SAT: T-30:00 — Internal Power Transfer & Precharge
    PAD->>B_FCU: Disconnect Ground 48V, Verify 100% SoC (LV+HV)
    B_FCU->>S_FCU: Trickle 48V + Sync Time via BSI 1000BASE-T1
    B_FCU->>AFTS: Poll Opto-Isolated Health (ARMED_READY)

    Note over PAD,SAT: T-00:03 to T+00:00 — 33-Raptor Staggered Ignition & Liftoff
    B_FCU->>B_FCU: 6-Zone CAN-FD Staggered Spin-Start & Health Commit
    B_FCU->>PAD: 3-of-3 Voted Hold-Down Clamp Release

    Note over PAD,SAT: T+02:45 (T+165s) — Hot-Staging & Authority Handover
    B_FCU->>B_FCU: Outer 30 MECO, Retain Center 3 Ullage
    B_FCU->>S_FCU: 3-of-3 Voted HOT_STAGE_ENABLE (TTEth + Discrete)
    S_FCU->>S_FCU: Ignite 6 Raptors, Assert AUTONOMOUS_MASTER (3.2 ms)
    B_FCU--xS_FCU: Solid-State 48V Open -> Blind-Mate BSI Unmate

    par Booster RTLS & Tower Catch (T+166s to T+415s)
        B_FCU->>B_FCU: Flip + 13-Engine Boostback -> Grid-Fin Entry (352 kW peak)
        SAT->>B_FCU: RTK GNSS + 77 GHz Radar (1.5 km) + 1550 nm LiDAR (250 m)
        B_FCU->>PAD: 3-Engine Hover-Translate -> Chopstick Catch & AFTS Safe
    and Ship Orbital Ops, Reentry & Catch (T+165s to T+6.8 hr)
        S_FCU->>SAT: 150 Mbps Nominal Starlink Orbital Telemetry & Star Tracker Align
        S_FCU->>S_FCU: Deorbit Burn -> Cold Plate Chilldown (22 C)
        S_FCU->>SAT: Mach 25 Reentry: 20 Mbps ACM Leeward Starlink (+7.99 dB margin)
        S_FCU->>S_FCU: 4-Flap Belly-Flop -> Flip (208 kW peak) -> 3-SL Catch & Safe
    end
```

---

## 2. Detailed Avionics State Machine & Timeline

### Phase 1: Terminal Countdown & Liftoff (`T-30:00` to `T+00:10`)
- **`T-30:00` (`INTERNAL_POWER`)**: Both stages disconnect external GSE 48 V umbilical and transfer seamlessly onto internal LV packs; Ship stays topped off at 100% SoC via Booster BSI 48 V trickle bus.
- **`T-10:00` (`HV_PRECHARGE`)**: Booster and Ship HV junction boxes execute 1.2 s precharge across all 8 HV packs (180 kWh total); IMDs verify > 2 MΩ chassis isolation; grid fins, flaps, and 16 e-TVC actuators execute automated wiggle-test BIT (Built-In Test).
- **`T-00:40` (`AUTO_SEQ_START`)**: Ground Launch Sequencer hands master authority to `B-FCU` TMR pool. AFTS Vaults A/B on both stages arm autonomously via encrypted range command and verify GPS lock.
- **`T-00:03` (`IGNITION_SEQ`)**: Booster FCUs command staggered ignition across the 6 CAN-FD Raptor zones to limit acoustic overpressure and electrical surge; `B-FCU` verifies all 33 ECUs achieve nominal chamber pressure ($P_c > 95\%$) within 1.8 s before voting 3-of-3 to release tower hold-down clamps at `T+00:00`.

### Phase 2: First-Stage Ascent & Hot-Staging (`T+00:00` to `T+02:47`)
- **`T+00:00`–`T+02:42` (`ASCENT_GUIDANCE`)**: Booster FCUs run 200 Hz ES-EKF + 1000 Hz inner e-TVC control across 13 gimbaled Raptors, actively damping 1.8 Hz / 4.9 Hz bending modes via aft structural rate gyros. Ship FCUs run full parallel shadow-navigation synchronized via BSI TTEthernet.
- **`T+02:43.5` (`OUTER_MECO`)**: Booster shuts down 30 engines, holding 3 center Raptors at 50% thrust.
- **`T+02:45.0` (`HOT_STAGE_HANDOVER`)**: 3-of-3 voted `HOT_STAGE_IGNITE_ENABLE` fires Ship's 6 Raptors; Ship FCUs assume independent vehicle master authority in **3.2 ms**; BSI 48 V solid-state trickle switches open 50 ms before blind-mate separation.

### Phase 3A: Super Heavy Booster Return & Mechazilla Catch (`T+02:46` to `T+06:55`)
- **`T+02:46`–`T+03:48` (`BOOSTBACK`)**: Booster flips 180° using residual thrust + 13-engine e-TVC boostback burn (282 kW HV load) targeting Starbase catch corridor.
- **`T+03:48`–`T+06:08` (`GRID_FIN_ENTRY`)**: 4 electric grid fins execute hypersonic/supersonic aerodynamic steering (143 kW avg, 300 kW burst) using FOG IMU + RTK GNSS.
- **`T+06:08`–`T+06:53` (`TERMINAL_CATCH`)**: At 1,500 m altitude, dual 77 GHz W-band radars lock onto the pad/tower through the 13->3 Raptor landing plume (+20.25 dB SNR margin). Below 250 m, dual 1550 nm LiDARs lock onto chopstick optical fiducials, guiding catch pins directly onto the closing arms (< 10 cm error). Peak HV power reaches **352.5 kW**; Booster FCUs command instant MECO on pin-load contact and safe AFTS.

### Phase 3B: Upper Stage Ship Orbital Ops, Reentry & Catch (`T+02:45` to `T+06:50:00`)
- **`T+02:45`–`T+08:50` (`ORBITAL_INSERTION`)**: 6-Raptor ascent burn to 200 km LEO; S-AFTS automatically transitions to `ORBIT_SAFE` upon confirmed SECO and positive perigee.
- **`T+08:50`–`T+06:08:50` (`ORBITAL_OPS`)**: Ship shifts to low-power orbital cruise (1.43 kW 48 V load; HV contactors open to eliminate quiescent inverter loss). Star Trackers refine attitude to 5 arcsec; Starlink streams up to 150 Mbps; cargo deploy or orbital propellant-transfer valves operate via `S-RIO-MID`.
- **`T+06:08:50`–`T+06:23:50` (`DEORBIT_AND_CHILLDOWN`)**: HV packs re-precharge, 3-SL Raptors perform deorbit burn, glycol loop chills Forward Avionics Cold Plate to **22 °C**, and all 4 flaps pre-position to 60° entry trim.
- **`T+06:23:50`–`T+06:35:50` (`HYPERSONIC_REENTRY`)**: Mach 25 -> Mach 2 belly-flop. Windward TPS hits 1,450 °C; exterior cooling radiator isolates and the **5.5 kg paraffin PCM** clamps the cold plate at **44.01 °C** (35.6% melted). Leeward Starlink automatically shifts to **20 Mbps ACM**, maintaining live telemetry & external plasma video with **+7.99 dB margin** through peak ionization.
- **`T+06:35:50`–`T+06:38:30` (`FLIP_AND_CATCH`)**: Subsonic belly-flop transitions at 600 m into peak **207.7 kW** flap flare + 3-SL Raptor flip maneuver; 77 GHz radar + 1550 nm LiDAR guide Ship directly into the Mechazilla chopsticks, followed by instant MECO, AFTS safeing, and post-catch safeing.

---

## 3. Anomaly & Abort Matrix (FDIR Summary)

| Off-Nominal Condition | Detection Method & Latency | Autonomous Avionics Response |
| :--- | :--- | :--- |
| **Single FCU SEU / Lockup / Byzantine Drift** | PolarFire MVS Voter + Strike Counter (**15 ms**) | Isolate faulted lane, hold Duplex-2 control, auto-reboot & re-sync lane in 4 s |
| **Single Raptor Engine-Out (Ascent)** | ECU Redline (< 2 ms) + FCU thrust monitor | Shut off faulted engine valves, re-allocate gimbal/throttle across remaining 32 (or 5) engines |
| **Entire CAN-FD Engine Zone Lost (Booster)** | Dual CAN-FD timeout (> 50 ms) | Interleaved outer-engine layout preserves zero net roll/pitch moment; ascent continues nominally |
| **Single 48 V or 400 V Battery Pack Fault** | BMS / PDU eFuse / HV Pyro-Fuse (< 2 ms) | Isolate faulted pack; mission completes on N-1 packs (> 28%–56% remaining energy margin) |
| **Single Flap Motor / Inverter Failure (Ship)** | Inverter FOC fault / encoder lag (< 10 ms) | Dual-stator flap continues full aerodynamic trim on healthy redundant motor/inverter channel |
| **Loss of Tower Catch Readiness / Wind Gust** | Tower GSE abort discrete / LiDAR divert | Booster/Ship dynamically re-solves convex guidance to offshore splashdown safe zone |
| **Unrecoverable Attitude Loss / Corridor Breach** | Independent Dual AFTS Vaults A/B | 1-of-2 autonomous EBW initiation zips LOX/CH4 tanks cleanly inside safe range corridor |
