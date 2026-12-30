# 04 — Data Buses, Networking & Interface Control Documents (ICDs)

## 1. Multi-Tier Deterministic Network Architecture

Starship replaces legacy low-rate MIL-STD-1553B (1 Mbps) and bulky point-to-point analog harnesses with a **three-tier deterministic digital bus architecture** tailored to bandwidth, latency, and fault-containment requirements:

| Bus Tier | Physical Standard | Topology & Redundancy | Nominal Rate | Verified Utilization | Primary Function |
| :--- | :--- | :--- | :---: | :---: | :--- |
| **Tier 1: Backbone** | **TTEthernet / 1000BASE-T1** (Single-Pair Automotive/Aero Ethernet) | Dual Active-Active Star/Ring (Switch A Port / Switch B Starboard) | **1,000 Mbps** | **4.23% Critical** (14.26% w/ 8× 4K video) | FCUs, IMUs, RIOs, PDUs, Radars, LiDARs, Starlink, Video, BSI Hot-Stage Umbilical |
| **Tier 2: Propulsion & Drives** | **Isolated Dual CAN-FD** (ISO 11898-2 + Galvanic Isolation) | **6 Segregated Zones** on Booster (5–6 engines/zone), **3 Zones** on Ship | **5 Mbps** (1 Mbps arb) | **26.69%** (worst 6-engine zone) | 33+6 Raptor ECUs, e-TVC & Flap/Grid-Fin SiC Inverters, Cryo Valve Drivers |
| **Tier 3: Inter-Voter Mesh** | **Point-to-Point LVDS CCDL** (Capacitive/Magnetic Isolated) | Full 3-Node Triangle (`A<->B`, `B<->C`, `C<->A`) | **1,000 Mbps** | **1.08%** | Sub-8 µs TMR command voting, clock sync, and lockstep checkpointing |

---

## 2. Deterministic Traffic Scheduling (TTEthernet SAE AS6802)

To guarantee zero jitter for 1 kHz / 200 Hz closed-loop GNC even while streaming eight 4K telemetry cameras (~96 Mbps), both Core Switches enforce **three hardware-isolated traffic classes** synchronized via IEEE 1588v2 PTP / AS6802 grandmaster timing to **< 1 µs** across the entire 123 m stack:

1. **Time-Triggered (TT) — Hard Real-Time (Pre-Reserved TDMA Slots)**:
   - IMU raw packets (1000 Hz), GNC state vectors (200 Hz), e-TVC/flap commands (500 Hz), RIO cryo/valve states (200 Hz).
   - **Verified Load**: **24.67 Mbps** (2.47% of 1 Gbps). Guaranteed end-to-end bounded latency **< 120 µs**, jitter **< 5 µs**.
2. **Rate-Constrained (RC) — Bounded Telemetry & Sensor Streams**:
   - Landing Radar & LiDAR tracks (50 Hz), PDU/BMS health (50 Hz), Raptor ECU high-rate turbopump vibration (200 Hz × 33 engines).
   - **Verified Load**: **17.64 Mbps** (1.76% of 1 Gbps). Combined Critical Traffic (TT + RC) = **42.31 Mbps (4.23%)**—leaving > 95% headroom!
3. **Best-Effort (BE) — High-Volume Non-Critical**:
   - 8× 4K H.265 telemetry cameras (~96 Mbps) + redundant black-box mirror (~4.3 Mbps).
   - **Verified Load**: **100.3 Mbps** (10.03% of 1 Gbps). Hardware traffic shapers strictly preempt BE frames ahead of every TT slot so a runaway camera can never delay a TVC command.

---

## 3. Raptor 33-Engine Fault-Zone Bus Partitioning

Putting all 33 Booster Raptors on one shared bus would violate single-fault tolerance. Instead, Booster splits engine communications into **6 physically and electrically segregated dual-redundant CAN-FD zones** driven through the two Aft RIOs (`B-RIO-AFT-A/B`):

```mermaid
flowchart LR
    FCU["Voted Booster TMR FCUs<br/>(TTEthernet A/B)"]
    RIO_A["B-RIO-AFT-A"]
    RIO_B["B-RIO-AFT-B"]
    FCU <--> RIO_A
    FCU <--> RIO_B

    subgraph ZONES["6 Isolated Dual CAN-FD 5 Mbps Engine Zones"]
        Z1["Zone 1 (Center 3 Gimbaled)<br/>R1, R2, R3 — Cross-Fed by Both RIOs"]
        Z2["Zone 2 (Inner Ring A — 5 Gimbaled)<br/>R4–R8 (120° Symmetric Subset)"]
        Z3["Zone 3 (Inner Ring B — 5 Gimbaled)<br/>R9–R13 (120° Symmetric Subset)"]
        Z4["Zone 4 (Outer Boost A — 7 Fixed)<br/>R14, R17, R20, R23, R26, R29, R32"]
        Z5["Zone 5 (Outer Boost B — 7 Fixed)<br/>R15, R18, R21, R24, R27, R30, R33"]
        Z6["Zone 6 (Outer Boost C — 6 Fixed)<br/>R16, R19, R22, R25, R28, R31"]
    end

    RIO_A <--> Z1
    RIO_B <--> Z1
    RIO_A <--> Z2
    RIO_B <--> Z3
    RIO_A <--> Z4
    RIO_B <--> Z5
    RIO_A <--> Z6
```

- **Symmetric Interleaving**: Outer engines are interleaved modulo-3 around the 9 m skirt (`R14, R17, R20...`) so even a catastrophic double-bus failure of an entire zone produces **zero net thrust asymmetry moment**, easily trimmed by the remaining 13 gimbaled engines!
- **Center-3 Cross-Strapping**: The 3 landing-critical center engines (`R1–R3`) receive dual cross-strapped CAN-FD feeds from both Aft RIOs and independent eFuse power feeds from both PDUs.

---

## 4. Hot-Staging Booster-Ship Interface (BSI) Umbilical ICD

Mounted at 4 circumferential quadrants (45°, 135°, 225°, 315°) inside the Hot-Stage Ring, using spring-retracted blind-mate aerospace umbilical connectors (Glenair Series 80 / MIL-DTL-38999 lanyard-release equivalent) protected behind stainless thermal blast shields:

| Pin Group | Signals | Direction | Electrical Spec | Function |
| :--- | :--- | :---: | :--- | :--- |
| **Q1 & Q3 (Net A/B)** | `BSI_ETH_A_P/N`, `BSI_ETH_B_P/N` + Drain | Bidirectional | 1000BASE-T1, 100 Ω diff, transformer isolated | Booster-Ship telemetry sync, pre-sep GNC alignment transfer, health monitoring |
| **Q1–Q4 (Discretes)** | `HS_ARM_A/B/C`, `HS_SEP_EN_A/B/C` | Booster -> Ship | 28 V opto-isolated current-loop (20 mA) | 3-of-3 hardware-voted Hot-Stage Ignition & Separation Interlock |
| **Q2 & Q4 (Status)** | `SHIP_RDY_A/B/C`, `UMB_MATED_LOOP` | Ship -> Booster | Dry-contact continuity loop + 28 V status | Confirms Ship TMR readiness and instantaneous mechanical separation detection |
| **Q2 & Q4 (Power)** | `TRICKLE_48V_A/B`, `TRICKLE_RTN_A/B` | Booster -> Ship | 48 Vdc, 40 A max (solid-state pre-open) | Maintains Ship LV batteries at 100% SoC during pad hold & ascent; opens 50 ms before unmate |

---

## 5. Binary Packet Schemas (ICD Summary)

All critical TT packets use fixed-size, packed little-endian C structs protected by **IEEE CRC-32C (Castagnoli)** + monotonic 32-bit sequence counter + 64-bit PTP nanosecond timestamp to detect stale, replayed, or bit-flipped frames.

### 5.1 Standard Starship Deterministic Packet Header (24 Bytes)
```c
typedef struct __attribute__((packed)) {
    uint16_t sync_word;       // 0x5A3C (Starship TT Magic)
    uint16_t msg_id;          // 0x0100=IMU, 0x0200=GNC_CMD, 0x0300=RECU_CMD, 0x0400=PDU_STAT
    uint16_t payload_len;     // Bytes following header (excluding CRC)
    uint8_t  src_node_id;     // Unique LRU ID (0x01=B-FCU-A ... 0x81=S-FCU-A)
    uint8_t  voter_mask;      // Bitmask of agreeing TMR lanes (0b111 = 3-of-3 valid)
    uint32_t seq_num;         // Strictly monotonic counter
    uint64_t ptp_time_ns;     // IEEE 1588v2 synchronized mission epoch nanoseconds
    uint32_t header_crc32;    // Hardware-accelerated CRC-32C over bytes 0..19
} ss_pkt_hdr_t;
```

### 5.2 Raptor Engine Command Frame (`MSG_ID = 0x0300`, CAN-FD 32-Byte Payload, 200 Hz)
```c
typedef struct __attribute__((packed)) {
    uint8_t  engine_id;          // 1..33 (Booster), 101..106 (Ship)
    uint8_t  mode_cmd;           // 0=SAFE, 1=CHILL, 2=SPIN_START, 3=IGNITE, 4=THROTTLE, 5=SHUTDOWN
    uint16_t throttle_pct_x100;  // 0..10000 (0.00% to 100.00% rated thrust)
    int16_t  mr_trim_x1000;      // Mixture ratio trim offset (-0.500 to +0.500 around O/F 3.6)
    int16_t  tvc_pitch_mdeg;     // Gimbal pitch target in millidegrees (+/- 15,000 mdeg)
    int16_t  tvc_yaw_mdeg;       // Gimbal yaw target in millidegrees (+/- 15,000 mdeg)
    uint16_t valve_override_bmp; // Bitmask for manual test/chill valve overrides (0 in flight)
    uint32_t seq_num;            // Monotonic command counter (ECU trips safe if stale > 50 ms)
    uint8_t  voter_lane_mask;    // 0b111 = confirmed by all 3 TMR lanes
    uint8_t  reserved[11];
    uint32_t crc32c;             // Payload + ID CRC-32C
} raptor_cmd_frame_t;
```

### 5.3 Raptor Engine Fast Telemetry Frame (`MSG_ID = 0x0301`, CAN-FD 64-Byte Payload, 200 Hz)
Carries chamber pressure (`P_c`, bar × 10), LOX & CH4 turbopump shaft RPM, preburner temperatures (K), LOX/CH4 main valve positions (%), gimbal actuator feedback (mdeg), accelerometer RMS vibration (g), and 32-bit ECU health fault word.
