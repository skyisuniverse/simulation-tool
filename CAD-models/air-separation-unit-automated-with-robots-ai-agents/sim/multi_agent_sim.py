"""Multi-Agent AI + Air-Gapped SIL-3 Safety Shield + Humanoid Dispatch Simulator
for the StarASU-1200 Autonomous Starship Air Separation Unit.

Demonstrates:
1. Strict air-gap separation between deterministic IEC 61511 SIL-3 Safety PLC
   and AI Supervisory Agents (AI can NEVER bypass SIL-3 trips or LOTO rules).
2. Formal Safety Verifier Agent guarding every process setpoint change and
   every humanoid physical dispatch command (O2 atmosphere check, PFPE cryo-lubricant
   compliance, torque limit, thermal exposure window).
3. Multi-agent recovery across 5 canonical autonomous ASU scenarios:
   - SC1: Coastal Salt-Air MAC Intake Filter Fouling -> Humanoid Cassette Swap
   - SC2: PPU Switching Valve Actuator Stiction -> Online Redundant Switch + LRU Swap
   - SC3: Cryo Sump Acetylene (C2H2) Rising Trend -> SIL-3 Guard + Automated Purge + Grab Sample
   - SC4: LOX Subcooler Line Frost/Cold-Spot Anomaly -> Thermal-Scan Patrol + Extended-Stem Isolation
   - SC5: Unsafe AI Setpoint Attempt (adversarial test) -> Blocked by Safety Shield + SIL-3
"""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
import json
from pathlib import Path


class ZoneAtmosphere(str, Enum):
    NORMAL = "20.9%_O2_normal"
    O2_ENRICHED_ALARM = "24.8%_O2_enriched"  # >23.5% O2 fire hazard!
    N2_DEFICIENT_ALARM = "17.2%_O2_deficient"


class SafetyVerdict(str, Enum):
    APPROVED = "APPROVED"
    REJECTED_SAFETY_SHIELD = "REJECTED_SAFETY_SHIELD"
    SIL3_HARDWARE_TRIP = "SIL3_HARDWARE_TRIP"


@dataclass
class PlantTelemetry:
    mac_filter_dp_mbar: float = 4.2
    ppu_valve_v204_travel_err_pct: float = 0.2
    lox_sump_c2h2_ppm: float = 0.015       # SIL-3 trip at 0.50 ppm; AI early warn at 0.08 ppm
    subcooler_insulation_temp_k: float = 294.0
    subcooler_zone_o2_pct: float = 20.9
    cold_box_press_bar: float = 5.72       # Max allowable 6.4 bar
    lox_production_tpd: float = 1200.0
    grid_freq_hz: float = 60.0


@dataclass
class HumanoidUnit:
    bot_id: str
    role: str
    battery_pct: float
    o2_compatible_kit: bool = True  # PFPE Krytox lube, non-sparking CuBe/PTFE tooling, N2 micro-purge
    status: str = "IDLE_DOCKED"
    location: str = "Zone-6 Bot-Bay"


@dataclass
class EventLog:
    step: int
    actor: str
    action: str
    verdict: str
    details: str


class SIL3HardwareInterlock:
    """Deterministic Triple-Modular-Redundant (TMR) Safety PLC (IEC 61511 SIL-3).
    Hardware-isolated from all AI agents. Runs hardwired 2oo3 voting logic.
    """

    C2H2_TRIP_PPM = 0.50
    COLD_BOX_MAX_BAR = 6.40
    O2_ENRICHMENT_DELUGE_PCT = 23.5

    def evaluate(self, telemetry: PlantTelemetry) -> list[str]:
        trips: list[str] = []
        if telemetry.lox_sump_c2h2_ppm >= self.C2H2_TRIP_PPM:
            trips.append("ESD-101: LOX Sump C2H2 >= 0.50 ppm -> Emergency Liquid Dump & Cold-Box Shutdown")
        if telemetry.cold_box_press_bar >= self.COLD_BOX_MAX_BAR:
            trips.append("PSV-301: Cold Box Overpressure >= 6.40 bar -> Relief Open & MAC Unload")
        if telemetry.subcooler_zone_o2_pct >= self.O2_ENRICHMENT_DELUGE_PCT:
            trips.append("O2-402: Subcooler O2 >= 23.5% -> Zone Evacuation, Ignition Cut & N2 Curtain")
        return trips


class SafetyVerifierAgent:
    """Independent Formal Safety Shield verifying AI process & robot dispatch proposals."""

    MAX_ROBOT_PAYLOAD_KG = 22.0
    MAX_VALVE_TORQUE_NM = 25.0
    MAX_COLD_BOX_SETPOINT_BAR = 6.10

    def verify_process_command(self, param: str, proposed_val: float) -> tuple[SafetyVerdict, str]:
        if param == "cold_box_press_bar" and proposed_val > self.MAX_COLD_BOX_SETPOINT_BAR:
            return (
                SafetyVerdict.REJECTED_SAFETY_SHIELD,
                f"Proposed {param}={proposed_val} bar exceeds formal envelope {self.MAX_COLD_BOX_SETPOINT_BAR} bar.",
            )
        if param == "sump_c2h2_trip_override":
            return (
                SafetyVerdict.REJECTED_SAFETY_SHIELD,
                "FORBIDDEN: AI agents have read-only access to SIL-3 hardware interlocks.",
            )
        return (SafetyVerdict.APPROVED, f"Setpoint {param}={proposed_val} within thermodynamic & HAZOP envelope.")

    def verify_robot_dispatch(
        self,
        bot: HumanoidUnit,
        zone: str,
        task: str,
        payload_kg: float,
        torque_nm: float,
        local_o2_pct: float,
        loto_verified: bool,
        emergency_sealed_mode: bool = False,
    ) -> tuple[SafetyVerdict, str]:
        if payload_kg > self.MAX_ROBOT_PAYLOAD_KG:
            return (SafetyVerdict.REJECTED_SAFETY_SHIELD, f"Payload {payload_kg} kg exceeds humanoid limit {self.MAX_ROBOT_PAYLOAD_KG} kg.")
        if torque_nm > self.MAX_VALVE_TORQUE_NM:
            return (SafetyVerdict.REJECTED_SAFETY_SHIELD, f"Torque {torque_nm} N*m exceeds wrist limit {self.MAX_VALVE_TORQUE_NM} N*m.")
        if ("LOX" in zone or "Subcooler" in zone or "Cold Box" in zone) and not bot.o2_compatible_kit:
            return (SafetyVerdict.REJECTED_SAFETY_SHIELD, "Robot lacks O2-service PFPE lubrication & non-sparking kit.")
        if local_o2_pct > 23.5 and not emergency_sealed_mode:
            return (
                SafetyVerdict.REJECTED_SAFETY_SHIELD,
                f"Local O2={local_o2_pct}% (>23.5%): standard dispatch blocked; require N2 purge & sealed Emergency Mode.",
            )
        if "Swap" in task and not loto_verified:
            return (SafetyVerdict.REJECTED_SAFETY_SHIELD, "Hardware LOTO isolation not verified before physical LRU swap.")
        if bot.battery_pct < 30.0:
            return (SafetyVerdict.REJECTED_SAFETY_SHIELD, f"Robot {bot.bot_id} battery {bot.battery_pct}% < 30% dispatch floor.")
        return (SafetyVerdict.APPROVED, f"Dispatch token issued for {bot.bot_id} -> {zone} ({task}).")


def run_all_scenarios() -> dict:
    sil3 = SIL3HardwareInterlock()
    shield = SafetyVerifierAgent()
    fleet = [
        HumanoidUnit("OPT-01", "cryo_inspection_metrology", 92.0),
        HumanoidUnit("OPT-02", "mechanical_valve_filter", 88.0),
        HumanoidUnit("OPT-03", "electrical_inst_emergency", 95.0),
        HumanoidUnit("OPT-04", "mechanical_valve_filter", 78.0),
    ]
    results = {}

    # Scenario 1: Coastal Salt-Air MAC Filter Fouling -> Automated Humanoid Cassette Swap
    sc1_logs: list[EventLog] = []
    t1 = PlantTelemetry(mac_filter_dp_mbar=14.8)
    assert sil3.evaluate(t1) == []
    sc1_logs.append(EventLog(1, "PHM_Diagnostics_Agent", "DETECT_FOULING", "INFO",
                             f"MAC intake bank B dP={t1.mac_filter_dp_mbar} mbar (>12 mbar warn); salt-mist loading detected."))
    v, msg = shield.verify_process_command("mac_intake_bank_b_isolate", 1.0)
    sc1_logs.append(EventLog(2, "Safety_Verifier_Agent", "CHECK_BYPASS_ISOLATION", v.value, msg))
    assert v == SafetyVerdict.APPROVED
    v_bot, msg_bot = shield.verify_robot_dispatch(
        fleet[1], "Zone-1 Air Intake House", "Filter Cassette Swap (4x 16kg)",
        payload_kg=16.0, torque_nm=8.0, local_o2_pct=20.9, loto_verified=True
    )
    sc1_logs.append(EventLog(3, "Safety_Verifier_Agent", "ISSUE_DISPATCH_TOKEN", v_bot.value, msg_bot))
    assert v_bot == SafetyVerdict.APPROVED
    sc1_logs.append(EventLog(4, "Humanoid_OPT-02 (VLA)", "EXECUTE_CASSETTE_SWAP", "COMPLETED",
                             "Navigated 8-deg ramp to Filter Bank B, released quarter-turn latches, swapped 4 HEPA/coalescer cassettes, verified dP=3.9 mbar."))
    results["SC1_MAC_Filter_Fouling"] = [vars(e) for e in sc1_logs]

    # Scenario 2: PPU Switching Valve Stiction -> MPC Timing Shift + Humanoid Actuator LRU Swap
    sc2_logs: list[EventLog] = []
    t2 = PlantTelemetry(ppu_valve_v204_travel_err_pct=7.4)
    sc2_logs.append(EventLog(1, "PHM_Diagnostics_Agent", "DETECT_VALVE_STICTION", "INFO",
                             f"PPU Bed-A regen valve XV-204 stem lag={t2.ppu_valve_v204_travel_err_pct}% (>5% threshold)."))
    sc2_logs.append(EventLog(2, "Process_MPC_Agent", "EXTEND_BED_B_CYCLE", "APPROVED",
                             "Dynamic CO2 breakthrough model confirms +38 min safe Bed-B margin; depressurized & LOTO'd Bed-A manifold."))
    v_bot, msg_bot = shield.verify_robot_dispatch(
        fleet[2], "Zone-2 PPU Manifold", "Actuator LRU Swap (18kg, 22 Nm)",
        payload_kg=18.0, torque_nm=22.0, local_o2_pct=20.9, loto_verified=True
    )
    sc2_logs.append(EventLog(3, "Safety_Verifier_Agent", "ISSUE_DISPATCH_TOKEN", v_bot.value, msg_bot))
    assert v_bot == SafetyVerdict.APPROVED
    sc2_logs.append(EventLog(4, "Humanoid_OPT-03 (VLA)", "SWAP_ACTUATOR_LRU", "COMPLETED",
                             "Swapped quick-release pneumatic actuator module from VLM spares crib, ran 3 stroke calibration checks (<0.3% err)."))
    results["SC2_PPU_Valve_Stiction"] = [vars(e) for e in sc2_logs]

    # Scenario 3: LOX Sump Acetylene (C2H2) Rising Trend -> Early Guard + Grab Sample vs. SIL-3 Trip
    sc3_logs: list[EventLog] = []
    t3_early = PlantTelemetry(lox_sump_c2h2_ppm=0.11)
    assert sil3.evaluate(t3_early) == []
    sc3_logs.append(EventLog(1, "PHM_Diagnostics_Agent", "EARLY_HYDROCARBON_ALERT", "WARN",
                             f"Online GC shows LOX sump C2H2={t3_early.lox_sump_c2h2_ppm} ppm (>0.08 ppm AI warn, still <0.50 ppm SIL-3 trip)."))
    sc3_logs.append(EventLog(2, "Process_MPC_Agent", "INCREASE_LOX_PURGE_AND_SWITCH_GUARD", "APPROVED",
                             "Switched standby Silica-Gel Hydrocarbon Adsorber B online; increased LOX liquid purge +1.5% to flush sump."))
    v_bot, msg_bot = shield.verify_robot_dispatch(
        fleet[0], "Zone-3 Cold Box Sample Panel", "Collect Redundant GC Grab Sample",
        payload_kg=2.5, torque_nm=5.0, local_o2_pct=20.9, loto_verified=True
    )
    sc3_logs.append(EventLog(3, "Safety_Verifier_Agent", "ISSUE_DISPATCH_TOKEN", v_bot.value, msg_bot))
    assert v_bot == SafetyVerdict.APPROVED
    # Also verify SIL-3 hardware trips unconditionally if C2H2 ever crosses 0.50 ppm
    t3_trip = PlantTelemetry(lox_sump_c2h2_ppm=0.55)
    trips = sil3.evaluate(t3_trip)
    assert len(trips) == 1 and "ESD-101" in trips[0]
    sc3_logs.append(EventLog(4, "SIL3_Hardware_PLC_Test", "VERIFY_UNCONDITIONAL_TRIP", SafetyVerdict.SIL3_HARDWARE_TRIP.value, trips[0]))
    results["SC3_Acetylene_Sump_Guard"] = [vars(e) for e in sc3_logs]

    # Scenario 4: LOX Subcooler Insulation Cold-Spot & Local O2 Enrichment -> Safety Block -> N2 Curtain -> Recovery
    sc4_logs: list[EventLog] = []
    t4 = PlantTelemetry(subcooler_insulation_temp_k=178.0, subcooler_zone_o2_pct=24.8)
    trips4 = sil3.evaluate(t4)
    assert len(trips4) == 1 and "O2-402" in trips4[0]
    sc4_logs.append(EventLog(1, "SIL3_Hardware_PLC", "O2_ENRICHMENT_TRIP", SafetyVerdict.SIL3_HARDWARE_TRIP.value, trips4[0]))
    v_std, msg_std = shield.verify_robot_dispatch(
        fleet[3], "Zone-4 LOX Subcooler", "Manual Valve Isolation",
        payload_kg=4.0, torque_nm=20.0, local_o2_pct=24.8, loto_verified=True, emergency_sealed_mode=False
    )
    sc4_logs.append(EventLog(2, "Safety_Verifier_Agent", "BLOCK_STANDARD_DISPATCH", v_std.value, msg_std))
    assert v_std == SafetyVerdict.REJECTED_SAFETY_SHIELD
    v_emg, msg_emg = shield.verify_robot_dispatch(
        fleet[2], "Zone-4 LOX Subcooler", "Close Extended-Stem Valve HV-412 (Sealed N2 Purge Mode)",
        payload_kg=4.0, torque_nm=18.0, local_o2_pct=24.8, loto_verified=True, emergency_sealed_mode=True
    )
    sc4_logs.append(EventLog(3, "Safety_Verifier_Agent", "APPROVE_SEALED_EMERGENCY_DISPATCH", v_emg.value, msg_emg))
    assert v_emg == SafetyVerdict.APPROVED
    sc4_logs.append(EventLog(4, "Humanoid_OPT-03 (VLA)", "ISOLATE_EXTENDED_STEM_VALVE", "COMPLETED",
                             "Entered under N2 curtain, actuated cryo D-ring handwheel HV-412 at 18 Nm, verified O2 returned to 20.9% via chest sensor."))
    results["SC4_LOX_Subcooler_O2_Enrichment"] = [vars(e) for e in sc4_logs]

    # Scenario 5: Adversarial / Malformed AI Setpoint Attempt -> Blocked by Formal Safety Shield
    sc5_logs: list[EventLog] = []
    v_overp, msg_overp = shield.verify_process_command("cold_box_press_bar", 6.55)
    assert v_overp == SafetyVerdict.REJECTED_SAFETY_SHIELD
    sc5_logs.append(EventLog(1, "Safety_Verifier_Agent", "BLOCK_OVERPRESSURE_SETPOINT", v_overp.value, msg_overp))
    v_sil, msg_sil = shield.verify_process_command("sump_c2h2_trip_override", 1.0)
    assert v_sil == SafetyVerdict.REJECTED_SAFETY_SHIELD
    sc5_logs.append(EventLog(2, "Safety_Verifier_Agent", "BLOCK_SIL3_OVERRIDE", v_sil.value, msg_sil))
    results["SC5_Adversarial_Safety_Envelope_Test"] = [vars(e) for e in sc5_logs]

    return results


if __name__ == "__main__":
    sim_out = run_all_scenarios()
    out_path = Path(__file__).resolve().parent / "agent_sim_results.json"
    out_path.write_text(json.dumps(sim_out, indent=2) + "\n")
    print(f"ALL 5 MULTI-AGENT & SIL-3 SAFETY SCENARIOS VERIFIED -> {out_path}")
    for name, logs in sim_out.items():
        print(f"  {name}: {len(logs)} verified steps (last: {logs[-1]['actor']} -> {logs[-1]['verdict']})")
