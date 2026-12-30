# 06 — Mission Phase State Machines, Hot-Staging & Abort Logic

Mission execution across a fully reusable two-stage vehicle requires deterministic coordination while stacked and clean autonomous separation afterward. Every state transition is executed synchronously across all three TMR strings (`FC-A/B/C`) and driven by formal, auditable guard predicates (codified in [mission-states.yaml](../specs/mission-states.yaml)).

---

## 1. Coupled Stack & Super Heavy Booster State Machine

Prior to separation, **Booster FSW acts as Stack Master** for launch sequencing, ascent propulsion, and OLM umbilical interaction, while **Ship FSW acts as Stack Passenger / Hot-Stage Partner**, continuously verifying shared inertial navigation and preparing its 6 Raptors for hot-staging.

```mermaid
stateDiagram-v2
    [*] --> PAD_IDLE
    PAD_IDLE --> PROPELLANT_LOAD : MCC_Load_Cmd & Stage0_Ready
    PROPELLANT_LOAD --> TERMINAL_COUNT : Tanks_100pct & Wind_ILoad_Verified
    TERMINAL_COUNT --> IGNITION_SEQUENCE : T_minus_3s & All_Auto_Checks_Pass
    TERMINAL_COUNT --> PAD_ABORT_SAFING : Any_Redline_Or_Hold

    IGNITION_SEQUENCE --> LIFTOFF_ASCENT : Engines_Healthy_GTE_31 & HDC_Released
    IGNITION_SEQUENCE --> PAD_ABORT_SAFING : Engine_Health_Fail_Before_Release

    LIFTOFF_ASCENT --> HOT_STAGE_PREP : Propellant_RTLS_Floor_Reached
    HOT_STAGE_PREP --> HOT_STAGE_SEP : Outer30_Off & Ship_Ignition_Commit
    HOT_STAGE_PREP --> COUPLED_ABORT : Ship_No_Ignite_Timeout

    HOT_STAGE_SEP --> BOOSTBACK_FLIP : Umbilical_Breakaway_Confirmed
    BOOSTBACK_FLIP --> BOOSTBACK_BURN : Attitude_Aligned_Retrograde
    BOOSTBACK_BURN --> EXO_COAST : Target_Divert_Energy_Met
    EXO_COAST --> AERO_DESCENT : DynPress_GT_50Pa

    AERO_DESCENT --> CATCH_COMMIT_EVAL : Altitude_LT_18km
    CATCH_COMMIT_EVAL --> LANDING_BURN_CATCH : All_4_Catch_Gates_GO
    CATCH_COMMIT_EVAL --> LANDING_BURN_DIVERT : Any_Gate_NOGO_Or_Timeout

    LANDING_BURN_CATCH --> TOWER_CAPTURE : Inside_Catch_Box & Arms_Closing
    TOWER_CAPTURE --> POST_CATCH_SAFING : LoadCell_Contact & Engines_Off

    LANDING_BURN_DIVERT --> WATER_SPLASHDOWN : Alt_Zero_Hover_Cutoff
    WATER_SPLASHDOWN --> POST_FLIGHT_SAFE : Tank_Vent_Complete
    POST_CATCH_SAFING --> [*]
    PAD_ABORT_SAFING --> [*]
```

---

## 2. Starship Upper Stage (Ship) State Machine

```mermaid
stateDiagram-v2
    [*] --> STACK_PASSENGER
    STACK_PASSENGER --> SHIP_HOT_STAGE_IGNITE : Booster_Ready_Discrete_And_TSN
    SHIP_HOT_STAGE_IGNITE --> ORBITAL_ASCENT : Clamp_Release & Breakaway_Confirmed
    SHIP_HOT_STAGE_IGNITE --> COUPLED_ABORT : Less_Than_5_Raptors_Healthy

    ORBITAL_ASCENT --> ORBITAL_COAST : SECO_Target_Orbit_Achieved
    ORBITAL_ASCENT --> ABORT_TO_ORBIT : Engine_Out_Degraded_Orbit
    ORBITAL_ASCENT --> CONTROLLED_OCEAN_ABORT : Multi_Engine_Loss_Suborbital

    ORBITAL_COAST --> PAYLOAD_OR_CRYO_OPS : Mission_Timeline_Trigger
    PAYLOAD_OR_CRYO_OPS --> ORBITAL_COAST : Ops_Complete_And_Undocked
    ORBITAL_COAST --> DEORBIT_BURN : Ullage_Settled & Deorbit_Commit

    DEORBIT_BURN --> ENTRY_PREP : Deorbit_Cutoff & Header_Verified
    ENTRY_PREP --> HYPERSONIC_REENTRY : Alt_120km_Entry_Interface
    HYPERSONIC_REENTRY --> SUBSONIC_BELLY_FLOP : Mach_LT_0_8
    SUBSONIC_BELLY_FLOP --> HEADER_SWITCH_AND_GATE : Alt_LT_3km

    HEADER_SWITCH_AND_GATE --> FLIP_AND_BURN_CATCH : Catch_Quorum_GO
    HEADER_SWITCH_AND_GATE --> FLIP_AND_BURN_DIVERT : Catch_NOGO_Or_Ocean_Mission

    FLIP_AND_BURN_CATCH --> SHIP_TOWER_CAPTURE : Vertical_Aligned & Arms_Closing
    SHIP_TOWER_CAPTURE --> SHIP_SAFING : Contact_Verified & SL_Cutoff

    FLIP_AND_BURN_DIVERT --> SOFT_TOUCHDOWN_OR_WATER : Vertical_Touchdown_Cutoff
    SOFT_TOUCHDOWN_OR_WATER --> SHIP_SAFING : Tank_Vent_And_HV_Isolate
    SHIP_SAFING --> [*]
```

---

## 3. Deterministic Hot-Staging Handshake Protocol

Hot-staging is the single highest-coupling event in Starship flight: Ship ignites six 250-tonne-class engines directly on top of a flying, thrusting Booster. Any race condition (e.g., releasing clamps before Ship builds thrust, or holding clamps too long while Ship rams the interstage) is mission-ending. The protocol therefore enforces **dual-channel (TSN Ethernet + Triple-Redundant Hardwired Discrete) handshaking** with strict bounded timeouts:

```mermaid
sequenceDiagram
    participant BST as Booster FSW (TMR)
    participant UMB as Interstage Bridge & Clamps
    participant SHP as Ship FSW (TMR)

    Note over BST,SHP: T_sep - 15.0 s: Pre-Staging Preparation
    BST->>SHP: TSN: HOTSTAGE_COUNTDOWN(T_go = 15.0 s)
    SHP->>SHP: Chill SL1-3 & RVac1-3, Verify Main Tank Press

    Note over BST,SHP: T_sep - 2.5 s: Booster MECO-Outer
    BST->>BST: Shutdown Outer 20 + Mid 10 (Hold 3 Center @ 50% -> ~0.3g)
    BST->>UMB: Assert Discrete BOOSTER_HOTSTAGE_READY (2-of-3)
    BST->>SHP: TSN: HOTSTAGE_READY(frame_seq, accel_z, body_rates)

    Note over BST,SHP: T_sep - 1.0 s: Ship Staged Hot Ignition
    SHP->>SHP: Verify Discrete AND TSN Ready -> Vote HOT_STAGE_IGNITE
    SHP->>SHP: Ignite SL1-3 (-0.8 s), then RVac1-3 (-0.4 s)

    Note over BST,SHP: T_sep - 0.1 s: Ignition Commit & Clamp Release
    SHP->>UMB: Assert Discrete SHIP_IGNITION_COMMIT (P_c >= 80% on >= 5 engines)
    SHP->>BST: TSN: SHIP_IGNITION_COMMIT(engines_healthy_mask)
    BST->>UMB: Dual-Authorized CLAMP_RELEASE_CMD (Booster + Ship Interlock)
    UMB-->>BST: CLAMP_RELEASED + Umbilical Breakaway Sense
    UMB-->>SHP: CLAMP_RELEASED + Umbilical Breakaway Sense

    Note over BST,SHP: T_sep + 0.0 s: Autonomous Stage Divergence
    SHP->>SHP: Transition -> ORBITAL_ASCENT (PEG Active)
    BST->>BST: Transition -> BOOSTBACK_FLIP (Pitch Away from Plume)
```

### Hot-Stage Failure & Timeout Handling
- **Case 1 — Ship Fails to Reach `>= 5` Healthy Engines within `1.5 s` of `HOTSTAGE_READY`**:
  - Ship commands immediate `SAFE_SHUTDOWN` of all 6 engines and asserts `SHIP_HOTSTAGE_ABORT`.
  - Booster maintains 3-engine thrust momentarily to clear dynamic transient, then transitions to `COUPLED_ABORT` (evaluates remaining propellant & range corridor: either delayed secondary retry if 1-engine sensor glitch, or unpowered separation / safe ocean disposal well outside AFSS destruct lines).
- **Case 2 — TSN Bridge Glitch During Handshake**:
  - Because `BOOSTER_HOTSTAGE_READY` and `SHIP_IGNITION_COMMIT` are duplicated across **triple-redundant hardwired discrete electrical lines**, staging executes deterministically even if Ethernet packets drop under severe acoustic vibration.
- **Case 3 — Single Separation Clamp Hang-Up**:
  - Each mechanical latch includes dual-redundant pyro/pneumatic backup release actuators triggered automatically if `CLAMP_RELEASED_SENSE` fails to clear within `150 ms` of `CLAMP_RELEASE_CMD`.

---

## 4. Catch Commit & Off-Nominal Divert Decision Tree

For both Booster and Ship tower catches, safety relies on **progressive commitment** — moving energy toward the tower only after verifiable evidence proves the vehicle and tower are nominal:

1. **Gate 1 — Post-Separation / Deorbit Trajectory Design**:
   - Booster's boostback targets `OFFSHORE_SPLASHDOWN_A` (~3–5 km offshore).
   - Ship's deorbit entry corridor targets an offshore TAEM aimpoint before subsonic transition.
2. **Gate 2 — Dynamic Catch Commit Window (`T-60 s` to `T-18 s` before capture)**:
   - Continuous 10 Hz quorum evaluation across **4 domains**: Vehicle Compute/Nav, Vehicle Propulsion/Propellant, Stage 0 Tower Health/Lock, and Signed MCC Flight Director `CATCH_ARMED` authorization.
   - All 4 domains must hold `GO` for `>= 2.0 s` continuously to latch `COMMIT_CATCH`.
   - Before `T-18 s` (landing ignition), **any single `NO_GO` immediately revokes `COMMIT_CATCH`**, snapping guidance permanently back to `OFFSHORE_SPLASHDOWN_A` (hysteresis prevents oscillation: once revoked after `T-25 s`, catch cannot be re-armed).
3. **Gate 3 — Terminal Commit Invariant (`< 18 s` / Powered Final Approach)**:
   - Once the Booster or Ship has laterally crossed the shoreline into the tower approach cone (`< 400 m` altitude), an uncommanded hard divert away from the tower could risk impacting nearby tank-farm infrastructure.
   - Therefore, once committed past the physical **No-Return Gate (`T-10 s`)**, minor non-fatal telemetry warnings (e.g., single sensor dropout, minor telemetry downlink fade) are ignored while critical propulsion/compute failures trigger a pre-computed **Safe Pad-Clear Escape Vector** (a predefined unobstructed azimuth away from the OLM and tank farm).

---

## 5. Off-Nominal Abort & Post-Flight Safing Matrix

| Scenario | Trigger Condition | Autonomous Software Response |
| :--- | :--- | :--- |
| **Pre-Liftoff Pad Abort** | `< 31/33` healthy Raptors, tank pressure out of band, OLM deluge low pressure, or MCC Hold prior to HDC release | Sequenced outer-to-center Raptor shutdown (`800 ms` anti-water-hammer ramp), inhibit HDC release, continuous deluge, vent tanks to safe pressure |
| **Booster Early Ascent Engine-Out** | 1–3 engines lost during ascent | Reallocate inner-13 TVC; derate opposite outer engine only if TVC > 70%; dynamically recalculate RTLS reserve (if reserve drops below catch floor, lock Booster to offshore splashdown while still delivering Ship to orbit!) |
| **Ship Ascent Engine-Out** | 1 Raptor lost (`5/6` remaining) | Continue nominal orbital insertion via PEG; if 2 Raptors lost late -> **Abort-to-Orbit (ATO)** safe lower parking orbit; if 2+ lost early -> **Controlled Ocean Splashdown** in safe disposal corridor |
| **Reentry Flap Hinge Overheat** | Flap motor overcurrent or thermocouple rate exceeding limit | Shift QP control allocation weight away from degraded flap to remaining 3 flaps + hot-gas RCS; auto-disarm Tower Catch (`DIVERT` to ocean) |
| **Post-Catch / Post-Landing Safing** | Verified tower load-cell contact + zero engine chamber pressure (`P_c < 2 bar`) | Open LOX/LCH4 autogenous & main vent valves on safe schedule (preventing vacuum tank collapse), purge engine manifolds with inert gas, disarm HV flap/TVC inverters, confirm AFSS safe/inhibits via telemetry, hand over thermal/power control to Stage 0 umbilical / ground ops |
