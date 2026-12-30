#!/usr/bin/env python3
"""
Starship Avionics System Engineering Budgets (Mass, Power, Energy, Data Buses).

Baseline: Reusable Cargo / Tanker Starship
- Super Heavy Booster (B-Stage): 33 Raptor engines (13 gimbaled e-TVC, 20 fixed), 4 electric grid fins
- Upper Stage Ship (S-Stage): 6 Raptor engines (3 SL gimbaled e-TVC, 3 RVac fixed), 4 electric aero flaps
- Hot-staging interface, Mechazilla tower catch, leeward Starlink telemetry, dual-independent AFTS.
"""

from __future__ import annotations

import json
import math
from dataclasses import dataclass, asdict
from pathlib import Path
from typing import Dict, List


@dataclass
class LRU:
    code: str
    name: str
    stage: str              # "Booster" or "Ship"
    subsystem: str          # Compute, Power, Actuation, GNC, Propulsion, RF, AFTS, Harness
    qty: int
    unit_mass_kg: float
    bus_voltage_v: float    # 48.0, 400.0, or 28.0 (AFTS isolated)
    power_standby_w: float  # Per unit
    power_nominal_w: float  # Per unit
    power_peak_w: float     # Per unit
    location: str
    redundancy: str

    @property
    def total_mass_kg(self) -> float:
        return self.qty * self.unit_mass_kg


# Complete LRU Master Equipment List (MEL)
MEL: List[LRU] = [
    # ==================== SUPER HEAVY BOOSTER (B-STAGE) ====================
    # Compute & Networking
    LRU("B-FCU", "TMR Flight Computer Chassis (Lockstep + PolarFire Voter)", "Booster", "Compute", 3, 6.8, 48.0, 45.0, 85.0, 115.0, "Fwd Avionics Bay", "TMR (3-of-3 / 2-of-3)"),
    LRU("B-SW", "Deterministic TTEthernet 1000BASE-T1 Core Switch", "Booster", "Compute", 2, 3.2, 48.0, 22.0, 38.0, 48.0, "Fwd Avionics Bay", "Dual A/B"),
    LRU("B-RIO-FWD", "Forward Interstage & Grid-Fin Remote I/O Concentrator", "Booster", "Compute", 2, 2.6, 48.0, 15.0, 32.0, 45.0, "Interstage Ring", "Dual A/B"),
    LRU("B-RIO-MID", "Mid-Tank Pressurization & Cryo Sensor RIO", "Booster", "Compute", 2, 2.4, 48.0, 12.0, 26.0, 38.0, "Raceway Mid-Tank", "Dual A/B"),
    LRU("B-RIO-AFT", "Aft Thrust Dome & TVC Remote I/O Concentrator", "Booster", "Compute", 2, 3.1, 48.0, 18.0, 42.0, 60.0, "Aft Engine Bay", "Dual A/B"),

    # Power Distribution & Storage
    LRU("B-PDU-LV", "48V Smart Power Distribution Unit (eFuse + OR-ing)", "Booster", "Power", 2, 5.4, 48.0, 18.0, 42.0, 75.0, "Fwd Avionics Bay", "Dual A/B"),
    LRU("B-PDU-HV", "400V HV Contactor & Precharge Junction Box", "Booster", "Power", 2, 11.5, 48.0, 20.0, 55.0, 110.0, "Fwd + Aft HV Bays", "Dual Segregated"),
    LRU("B-BAT-LV", "48V 6.0 kWh Li-Ion Avionics Battery Pack (BMS incl.)", "Booster", "Power", 2, 34.0, 48.0, 8.0, 15.0, 25.0, "Fwd Avionics Bay", "Dual A/B"),
    LRU("B-BAT-HV-FWD", "400V 20 kWh High-Discharge Grid-Fin Battery Pack", "Booster", "Power", 2, 108.0, 400.0, 15.0, 30.0, 50.0, "Interstage HV Bay", "Dual Redundant"),
    LRU("B-BAT-HV-AFT", "400V 24 kWh High-Discharge e-TVC Battery Pack", "Booster", "Power", 2, 128.0, 400.0, 15.0, 35.0, 60.0, "Aft Skirt HV Bay", "Dual Redundant"),

    # High-Power Actuation Electronics (Inverters / Drives - excludes mechanical gearboxes)
    LRU("B-INV-GF", "Grid-Fin 75 kW SiC Motor Inverter & Servo Controller", "Booster", "Actuation", 4, 9.5, 400.0, 25.0, 12000.0, 75000.0, "Grid-Fin Roots", "4 Independent"),
    LRU("B-INV-TVC", "Raptor Dual-Axis e-TVC SiC Drive Controller (13 Gimbaled)", "Booster", "Actuation", 13, 4.8, 400.0, 18.0, 6500.0, 28000.0, "Aft Thrust Dome", "N-2 Tolerant"),

    # Propulsion Electronics
    LRU("B-RECU", "Raptor Engine Control Unit (Dual-Channel ECU)", "Booster", "Propulsion", 33, 2.2, 48.0, 14.0, 48.0, 95.0, "Engine Powerheads", "Dual-Ch / 6 Bus Zones"),
    LRU("B-VALVE-DRV", "Autogenous Pressurization & Vent Valve Driver Module", "Booster", "Propulsion", 4, 2.1, 48.0, 10.0, 55.0, 180.0, "Tank Domes / Aft", "Dual Redundant"),

    # GNC & Sensors
    LRU("B-IMU-FOG", "Tactical Fiber-Optic Gyro Inertial Measurement Unit", "Booster", "GNC", 3, 2.8, 48.0, 16.0, 20.0, 24.0, "Fwd Optical Bench", "TMR FOG"),
    LRU("B-IMU-MEMS", "Dissimilar High-G MEMS IMU + Aft Structural Rate Gyros", "Booster", "GNC", 3, 0.9, 48.0, 5.0, 8.0, 10.0, "Fwd Bench + Aft", "Dissimilar Backup"),
    LRU("B-GNSS", "Dual-Freq RTK Multi-Constellation GNSS Receiver + Antenna", "Booster", "GNC", 2, 1.4, 48.0, 10.0, 14.0, 18.0, "Interstage Skin", "Dual A/B"),
    LRU("B-RADAR", "77 GHz W-Band FMCW Landing & Catch Doppler Radar", "Booster", "GNC", 2, 3.4, 48.0, 15.0, 45.0, 65.0, "Aft Chines", "Dual Redundant"),
    LRU("B-LIDAR", "1550 nm Solid-State Tower Catch Alignment LiDAR", "Booster", "GNC", 2, 2.1, 48.0, 10.0, 35.0, 50.0, "Catch Pin Frames", "Dual Redundant"),
    LRU("B-SENS-KIT", "Cryo PT/RTD, Capacitive Level, Strain & Vib Sensors (Suite)", "Booster", "GNC", 1, 28.0, 48.0, 40.0, 95.0, 130.0, "Distributed Tanks", "Dual-Channel Critical"),

    # RF / Telemetry / Video
    LRU("B-STARLINK", "Conformal Flat High-Performance Starlink Terminal", "Booster", "RF", 2, 5.8, 48.0, 40.0, 110.0, 185.0, "Interstage Fairing", "Dual A/B"),
    LRU("B-SBAND", "S-Band Transceiver + Wrap-Around Patch Array", "Booster", "RF", 2, 2.9, 48.0, 18.0, 52.0, 85.0, "Upper Barrel", "Dual A/B"),
    LRU("B-CAM", "Radiation/Vib-Hardened 4K Telemetry Camera Suite (8x)", "Booster", "RF", 8, 0.45, 48.0, 4.0, 9.0, 12.0, "External / Engine Bay", "Best-Effort"),

    # Autonomous Flight Termination System (Completely Independent)
    LRU("B-AFTS", "Autonomous Flight Termination Vault (IMU+GNSS+Bat+EBW)", "Booster", "AFTS", 2, 9.6, 28.0, 12.0, 22.0, 45.0, "Segregated Vaults A/B", "Dual Independent"),

    # Structure, Thermal, Harnessing
    LRU("B-RACK-TH", "Avionics Bay Vibration-Isolated Rack & Cold Plate", "Booster", "Harness", 1, 48.0, 48.0, 25.0, 85.0, 160.0, "Fwd Avionics Bay", "Dual Pump Loop"),
    LRU("B-HARN", "Shielded Power (400V/48V) & Data Harnessing + HSR Umbilical", "Booster", "Harness", 1, 215.0, 48.0, 0.0, 0.0, 0.0, "Full-Length Raceways", "Dual Physically Split"),

    # ==================== UPPER STAGE SHIP (S-STAGE) ====================
    # Compute & Networking
    LRU("S-FCU", "TMR Flight Computer Chassis (Lockstep + PolarFire Voter)", "Ship", "Compute", 3, 6.8, 48.0, 45.0, 88.0, 120.0, "Nosecone Avionics Bay", "TMR (3-of-3 / 2-of-3)"),
    LRU("S-SW", "Deterministic TTEthernet 1000BASE-T1 Core Switch", "Ship", "Compute", 2, 3.2, 48.0, 22.0, 38.0, 48.0, "Nosecone Avionics Bay", "Dual A/B"),
    LRU("S-RIO-NOSE", "Nosecone Header Tank & Fwd Flap RIO Concentrator", "Ship", "Compute", 2, 2.5, 48.0, 15.0, 30.0, 44.0, "Fwd Bay / Nose", "Dual A/B"),
    LRU("S-RIO-MID", "Payload Bay / Orbital Refueling Interface RIO", "Ship", "Compute", 1, 2.4, 48.0, 12.0, 24.0, 36.0, "Payload Bay Spine", "Dual-Internal"),
    LRU("S-RIO-AFT", "Aft Skirt, Raptor & Aft Flap RIO Concentrator", "Ship", "Compute", 2, 3.0, 48.0, 18.0, 40.0, 58.0, "Aft Skirt Bay", "Dual A/B"),

    # Power Distribution & Storage
    LRU("S-PDU-LV", "48V Smart Power Distribution Unit (eFuse + OR-ing)", "Ship", "Power", 2, 5.4, 48.0, 18.0, 45.0, 80.0, "Nosecone Avionics Bay", "Dual A/B"),
    LRU("S-PDU-HV", "400V HV Contactor & Precharge Junction Box", "Ship", "Power", 2, 10.5, 48.0, 20.0, 50.0, 100.0, "Fwd + Aft HV Bays", "Dual Segregated"),
    LRU("S-BAT-LV", "48V 12.0 kWh Li-Ion Avionics Battery Pack (Orbital)", "Ship", "Power", 3, 64.0, 48.0, 10.0, 18.0, 30.0, "Nosecone Avionics Bay", "3-Pack N-1 Redundant"),
    LRU("S-BAT-HV-FWD", "400V 18 kWh High-Discharge Fwd Flap Battery Pack", "Ship", "Power", 2, 98.0, 400.0, 15.0, 28.0, 45.0, "Fwd Flap Bay", "Dual Redundant"),
    LRU("S-BAT-HV-AFT", "400V 28 kWh High-Discharge Aft Flap + e-TVC Pack", "Ship", "Power", 2, 146.0, 400.0, 15.0, 35.0, 55.0, "Aft Skirt HV Bay", "Dual Redundant"),

    # High-Power Actuation Electronics
    LRU("S-INV-FFLAP", "Forward Aero Flap 65 kW Dual-Motor SiC Inverter", "Ship", "Actuation", 2, 11.2, 400.0, 25.0, 16000.0, 65000.0, "Fwd Flap Roots", "Dual-Stator / Dual-Inv"),
    LRU("S-INV-AFLAP", "Aft Aero Flap 110 kW Dual-Motor SiC Inverter", "Ship", "Actuation", 2, 15.4, 400.0, 30.0, 28000.0, 110000.0, "Aft Flap Roots", "Dual-Stator / Dual-Inv"),
    LRU("S-INV-TVC", "Raptor SL Dual-Axis e-TVC SiC Drive Controller (3 Gimbaled)", "Ship", "Actuation", 3, 4.8, 400.0, 18.0, 7000.0, 28000.0, "Aft Engine Bay", "Dual-Channel"),

    # Propulsion Electronics
    LRU("S-RECU", "Raptor Engine Control Unit (3 SL + 3 RVac)", "Ship", "Propulsion", 6, 2.2, 48.0, 14.0, 48.0, 95.0, "Engine Powerheads", "Dual-Ch / 3 Bus Zones"),
    LRU("S-RCS-DRV", "Hot-Gas / Ullage Thruster & Header Valve Driver", "Ship", "Propulsion", 2, 2.3, 48.0, 10.0, 42.0, 140.0, "Nose + Aft Skirt", "Dual Redundant"),

    # GNC & Sensors
    LRU("S-IMU-FOG", "Tactical Fiber-Optic Gyro IMU (Orbital + Reentry)", "Ship", "GNC", 3, 2.8, 48.0, 16.0, 20.0, 24.0, "Nose Optical Bench", "TMR FOG"),
    LRU("S-IMU-MEMS", "Dissimilar High-G MEMS IMU + Star Tracker Suite", "Ship", "GNC", 2, 1.9, 48.0, 8.0, 16.0, 22.0, "Leeward Optical Bay", "Dissimilar + Attitude"),
    LRU("S-GNSS", "Dual-Freq RTK Multi-Constellation GNSS Receiver", "Ship", "GNC", 2, 1.4, 48.0, 10.0, 14.0, 18.0, "Leeward Skin", "Dual A/B"),
    LRU("S-RADAR", "77 GHz W-Band FMCW Landing Radar (Plume-Penetrating)", "Ship", "GNC", 2, 3.4, 48.0, 15.0, 45.0, 65.0, "Aft Leeward Skirt", "Dual Redundant"),
    LRU("S-LIDAR", "1550 nm Solid-State Tower Catch & Rendezvous LiDAR", "Ship", "GNC", 2, 2.2, 48.0, 10.0, 38.0, 55.0, "Fwd Leeward / Catch Pins", "Dual Redundant"),
    LRU("S-SENS-KIT", "Cryo PT/RTD, TPS Thermocouple Array (120x), Level Sensors", "Ship", "GNC", 1, 32.0, 48.0, 45.0, 110.0, 150.0, "Distributed Tanks & TPS", "Dual-Channel Critical"),

    # RF / Telemetry / Video
    LRU("S-STARLINK", "Leeward Conformal Starlink Phased-Array (Plasma-Wake)", "Ship", "RF", 2, 6.2, 48.0, 45.0, 135.0, 210.0, "Upper Leeward Skin", "Dual A/B Spatial Div."),
    LRU("S-SBAND", "S-Band Transceiver + Leeward/Radial Patch Array", "Ship", "RF", 2, 2.9, 48.0, 18.0, 55.0, 90.0, "Leeward Mid-Skin", "Dual A/B"),
    LRU("S-CAM", "High-Temp / Plasma-Shielded 4K Telemetry Cameras (10x)", "Ship", "RF", 10, 0.55, 48.0, 4.0, 10.0, 14.0, "Flaps / Engine / Payload", "Best-Effort"),

    # Autonomous Flight Termination System
    LRU("S-AFTS", "Autonomous Flight Termination Vault (IMU+GNSS+Bat+EBW)", "Ship", "AFTS", 2, 9.6, 28.0, 12.0, 22.0, 45.0, "Segregated Vaults A/B", "Dual Independent"),

    # Structure, Thermal, Harnessing
    LRU("S-RACK-TH", "Nosecone Avionics Rack, Cold Plate & Reentry PCM Sink", "Ship", "Harness", 1, 56.0, 48.0, 30.0, 110.0, 195.0, "Nosecone Avionics Bay", "Dual Pump + PCM"),
    LRU("S-HARN", "Shielded 400V/48V Power & Data Harnesses (Cryo-Rated)", "Ship", "Harness", 1, 165.0, 48.0, 0.0, 0.0, 0.0, "Leeward Raceways", "Dual Physically Split"),
]


@dataclass
class MissionPhase:
    name: str
    stage: str
    duration_s: float
    lv_factor: float          # Multiplier on nominal LV load (0.4=standby, 1.0=nom, 1.25=peak)
    tvc_duty: float           # Fraction of TVC peak power
    aero_duty: float          # Fraction of Grid-Fin / Flap peak power
    description: str


BOOSTER_PHASES: List[MissionPhase] = [
    MissionPhase("Pre-Launch Hold (Internal Power)", "Booster", 1800.0, 0.55, 0.02, 0.01, "T-30 min internal power transfer & propellant load finalization"),
    MissionPhase("Liftoff & Max-Q Ascent", "Booster", 160.0, 1.05, 0.45, 0.02, "33-Raptor burn, 13-engine e-TVC gimbal control through Max-Q"),
    MissionPhase("MECO & Hot-Stage Separation", "Booster", 12.0, 1.15, 0.55, 0.05, "Outer 30 MECO, center 3 sustain, Ship ignition & BSI umbilical disconnect"),
    MissionPhase("Flip & Boostback Burn", "Booster", 62.0, 1.10, 0.65, 0.15, "13-engine boostback burn, high-authority e-TVC flip maneuver"),
    MissionPhase("Ballistic Coast & Grid-Fin Entry", "Booster", 140.0, 0.95, 0.02, 0.45, "Hypersonic/supersonic aerodynamic guidance via 4 electric grid fins"),
    MissionPhase("Landing Burn & Mechazilla Catch", "Booster", 45.0, 1.20, 0.72, 0.30, "13->3 Raptor landing burn, W-band radar & LiDAR chopstick pin capture"),
    MissionPhase("Post-Catch Safeing & Detank", "Booster", 1800.0, 0.50, 0.00, 0.00, "Tower umbilical re-mate & cryogenic safeing reserve"),
]

SHIP_PHASES: List[MissionPhase] = [
    MissionPhase("Pre-Launch & Booster Ascent (Slave)", "Ship", 1965.0, 0.50, 0.01, 0.01, "Monitored hot-standby via Booster-Ship Interface umbilical"),
    MissionPhase("Hot-Staging & Orbital Insertion Burn", "Ship", 365.0, 1.10, 0.35, 0.02, "6-Raptor ignition, authority handover, 3-SL e-TVC guidance to LEO"),
    MissionPhase("On-Orbit Cargo / Tanker Ops (4 Orbits)", "Ship", 21600.0, 0.68, 0.00, 0.00, "6-hour nominal orbital coast, attitude control, Starlink ops & payload deploy"),
    MissionPhase("Deorbit Burn & Entry Interface Prep", "Ship", 900.0, 0.95, 0.25, 0.08, "Raptor deorbit burn, flap pre-positioning, cold-plate chilldown"),
    MissionPhase("Hypersonic Reentry (Plasma Regime)", "Ship", 720.0, 1.15, 0.00, 0.14, "Mach 25->Mach 2 belly-flop attitude trim & damping via 4 flaps, leeward Starlink"),
    MissionPhase("Subsonic Belly-Flop, Flip & Tower Catch", "Ship", 160.0, 1.25, 0.72, 0.42, "Peak flap torque through transonic/flip, 3-SL Raptor landing burn & catch"),
    MissionPhase("Post-Catch Safeing Reserve", "Ship", 1800.0, 0.45, 0.00, 0.00, "Post-landing safeing & diagnostics"),
]


@dataclass
class BusTrafficFlow:
    bus: str
    flow_name: str
    rate_hz: float
    payload_bytes: int
    overhead_bytes: int
    instances: int
    traffic_class: str  # TT (Time-Triggered), RC (Rate-Constrained), BE (Best-Effort)

    @property
    def bandwidth_mbps(self) -> float:
        bits_per_frame = (self.payload_bytes + self.overhead_bytes) * 8
        return (bits_per_frame * self.rate_hz * self.instances) / 1e6


BUS_FLOWS: List[BusTrafficFlow] = [
    # 1000BASE-T1 TTEthernet Backbone (Booster worst-case active)
    BusTrafficFlow("TTEthernet-1000BASE-T1", "GNC State Vector & Navigation Solution", 200.0, 256, 46, 3, "TT"),
    BusTrafficFlow("TTEthernet-1000BASE-T1", "IMU Raw Delta-V / Delta-Theta Packets (4x IMU)", 1000.0, 96, 46, 4, "TT"),
    BusTrafficFlow("TTEthernet-1000BASE-T1", "TVC & Aero Actuator Closed-Loop Commands", 500.0, 128, 46, 17, "TT"),
    BusTrafficFlow("TTEthernet-1000BASE-T1", "RIO Cryo/Propellant/Valve Aggregation", 200.0, 512, 46, 6, "TT"),
    BusTrafficFlow("TTEthernet-1000BASE-T1", "Landing Radar & Catch LiDAR Point/Track Stream", 50.0, 1400, 46, 4, "RC"),
    BusTrafficFlow("TTEthernet-1000BASE-T1", "PDU Health, Current Telemetry & FDIR Logs", 50.0, 512, 46, 4, "RC"),
    BusTrafficFlow("TTEthernet-1000BASE-T1", "Raptor ECU High-Rate Vibration/Health Aggregated", 200.0, 256, 46, 33, "RC"),
    BusTrafficFlow("TTEthernet-1000BASE-T1", "4K H.265 Telemetry Camera Streams (8x @ 12 Mbps)", 60.0, 25000, 500, 8, "BE"),
    BusTrafficFlow("TTEthernet-1000BASE-T1", "Black-Box Flight Recorder Mirroring", 100.0, 1400, 46, 2, "BE"),

    # CAN-FD 5 Mbps Raptor Engine Bus (Worst-case single zone: 6 engines on 1 dual CAN-FD zone)
    BusTrafficFlow("CAN-FD-5Mbps-Zone", "FCU -> Raptor ECU Throttle/Valve Command", 200.0, 32, 12, 6, "TT"),
    BusTrafficFlow("CAN-FD-5Mbps-Zone", "Raptor ECU -> FCU Fast Chamber/Turbopump State", 200.0, 64, 12, 6, "TT"),
    BusTrafficFlow("CAN-FD-5Mbps-Zone", "Raptor ECU -> FCU Health/Temp/Diagnostics", 50.0, 64, 12, 6, "RC"),

    # Inter-FCU LVDS CCDL Voter Bus (1000 Mbps full duplex per link)
    BusTrafficFlow("LVDS-CCDL-1Gbps", "TMR Output Command Voting Frame", 1000.0, 512, 16, 1, "TT"),
    BusTrafficFlow("LVDS-CCDL-1Gbps", "Deterministic State Checkpoint & Health", 200.0, 4096, 32, 1, "TT"),
]


def compute_budgets() -> Dict:
    result: Dict = {"stages": {}, "buses": {}, "combined": {}}

    for stage, phases in (("Booster", BOOSTER_PHASES), ("Ship", SHIP_PHASES)):
        stage_lrus = [u for u in MEL if u.stage == stage]
        mass_by_sub: Dict[str, float] = {}
        total_mass = 0.0
        for u in stage_lrus:
            m = u.total_mass_kg
            mass_by_sub[u.subsystem] = round(mass_by_sub.get(u.subsystem, 0.0) + m, 2)
            total_mass += m

        # Installed battery capacities
        lv_cap_kwh = 12.0 if stage == "Booster" else 36.0
        hv_cap_kwh = 88.0 if stage == "Booster" else 92.0
        usable_dod = 0.85  # 85% usable DoD for aerospace Li-Ion safety margin

        # Base nominal LV power (48V bus items, excluding HV actuation inverters and AFTS)
        lv_nom_w = sum(u.qty * u.power_nominal_w for u in stage_lrus if u.bus_voltage_v == 48.0)
        lv_peak_w = sum(u.qty * u.power_peak_w for u in stage_lrus if u.bus_voltage_v == 48.0)
        tvc_peak_w = sum(u.qty * u.power_peak_w for u in stage_lrus if "TVC" in u.code)
        aero_peak_w = sum(u.qty * u.power_peak_w for u in stage_lrus if ("GF" in u.code or "FLAP" in u.code))
        hv_idle_w = sum(u.qty * u.power_standby_w for u in stage_lrus if u.bus_voltage_v == 400.0)

        phase_rows = []
        total_lv_kwh = 0.0
        total_hv_kwh = 0.0
        max_lv_kw = 0.0
        max_hv_kw = 0.0
        for p in phases:
            lv_w = lv_nom_w * p.lv_factor
            hv_w = hv_idle_w + tvc_peak_w * p.tvc_duty + aero_peak_w * p.aero_duty
            lv_e = (lv_w * p.duration_s) / 3.6e6
            hv_e = (hv_w * p.duration_s) / 3.6e6
            total_lv_kwh += lv_e
            total_hv_kwh += hv_e
            max_lv_kw = max(max_lv_kw, lv_w / 1000.0)
            max_hv_kw = max(max_hv_kw, hv_w / 1000.0)
            phase_rows.append({
                "phase": p.name,
                "duration_s": p.duration_s,
                "lv_power_kw": round(lv_w / 1000.0, 2),
                "hv_power_kw": round(hv_w / 1000.0, 2),
                "lv_energy_kwh": round(lv_e, 3),
                "hv_energy_kwh": round(hv_e, 3),
                "description": p.description,
            })

        lv_usable_kwh = lv_cap_kwh * usable_dod
        hv_usable_kwh = hv_cap_kwh * usable_dod
        # N-1 single battery pack failure usable capacity
        lv_n1_kwh = (lv_cap_kwh - (6.0 if stage == "Booster" else 12.0)) * usable_dod
        hv_n1_kwh = (hv_cap_kwh - (24.0 if stage == "Booster" else 28.0)) * usable_dod
        lv_margin_pct = ((lv_usable_kwh - total_lv_kwh) / lv_usable_kwh) * 100.0
        hv_margin_pct = ((hv_usable_kwh - total_hv_kwh) / hv_usable_kwh) * 100.0
        lv_n1_margin_pct = ((lv_n1_kwh - total_lv_kwh) / lv_n1_kwh) * 100.0
        hv_n1_margin_pct = ((hv_n1_kwh - total_hv_kwh) / hv_n1_kwh) * 100.0

        result["stages"][stage] = {
            "total_mass_kg": round(total_mass, 2),
            "mass_with_15pct_cbe_margin_kg": round(total_mass * 1.15, 2),
            "mass_by_subsystem_kg": mass_by_sub,
            "lru_count_total_units": sum(u.qty for u in stage_lrus),
            "lv_48v_nominal_kw": round(lv_nom_w / 1000.0, 2),
            "lv_48v_peak_kw": round(lv_peak_w / 1000.0, 2),
            "lv_48v_max_phase_kw": round(max_lv_kw, 2),
            "hv_400v_installed_peak_kw": round((tvc_peak_w + aero_peak_w) / 1000.0, 1),
            "hv_400v_max_phase_kw": round(max_hv_kw, 1),
            "lv_battery_installed_kwh": lv_cap_kwh,
            "lv_battery_usable_kwh": round(lv_usable_kwh, 2),
            "lv_mission_energy_kwh": round(total_lv_kwh, 2),
            "lv_energy_margin_pct": round(lv_margin_pct, 1),
            "lv_n1_failure_margin_pct": round(lv_n1_margin_pct, 1),
            "hv_battery_installed_kwh": hv_cap_kwh,
            "hv_battery_usable_kwh": round(hv_usable_kwh, 2),
            "hv_mission_energy_kwh": round(total_hv_kwh, 2),
            "hv_energy_margin_pct": round(hv_margin_pct, 1),
            "hv_n1_failure_margin_pct": round(hv_n1_margin_pct, 1),
            "phases": phase_rows,
            "lrus": [asdict(u) | {"total_mass_kg": round(u.total_mass_kg, 2)} for u in stage_lrus],
        }

    # Bus bandwidth & deterministic utilization analysis
    capacities_mbps = {
        "TTEthernet-1000BASE-T1": 1000.0,
        "CAN-FD-5Mbps-Zone": 5.0,
        "LVDS-CCDL-1Gbps": 1000.0,
    }
    for bus_name, cap in capacities_mbps.items():
        flows = [f for f in BUS_FLOWS if f.bus == bus_name]
        by_class: Dict[str, float] = {"TT": 0.0, "RC": 0.0, "BE": 0.0}
        for f in flows:
            by_class[f.traffic_class] += f.bandwidth_mbps
        total_bw = sum(by_class.values())
        crit_bw = by_class["TT"] + by_class["RC"]
        result["buses"][bus_name] = {
            "capacity_mbps": cap,
            "tt_mbps": round(by_class["TT"], 3),
            "rc_mbps": round(by_class["RC"], 3),
            "be_mbps": round(by_class["BE"], 3),
            "critical_utilization_pct": round((crit_bw / cap) * 100.0, 2),
            "total_utilization_pct": round((total_bw / cap) * 100.0, 2),
            "flows": [
                {
                    "name": f.flow_name,
                    "rate_hz": f.rate_hz,
                    "instances": f.instances,
                    "class": f.traffic_class,
                    "bandwidth_mbps": round(f.bandwidth_mbps, 3),
                }
                for f in flows
            ],
        }

    b_mass = result["stages"]["Booster"]["total_mass_kg"]
    s_mass = result["stages"]["Ship"]["total_mass_kg"]
    result["combined"] = {
        "stack_avionics_mass_kg": round(b_mass + s_mass, 2),
        "stack_avionics_mass_with_margin_kg": round((b_mass + s_mass) * 1.15, 2),
        "stack_total_battery_kwh": round(12.0 + 88.0 + 36.0 + 92.0, 1),
        "stack_total_lru_units": result["stages"]["Booster"]["lru_count_total_units"] + result["stages"]["Ship"]["lru_count_total_units"],
    }
    return result


def main() -> None:
    out_dir = Path(__file__).resolve().parent / "reports"
    out_dir.mkdir(parents=True, exist_ok=True)
    data = compute_budgets()
    out_file = out_dir / "budgets.json"
    out_file.write_text(json.dumps(data, indent=2))

    # Engineering sanity assertions
    for st in ("Booster", "Ship"):
        s = data["stages"][st]
        assert s["lv_energy_margin_pct"] >= 35.0, f"{st} LV battery margin too low: {s['lv_energy_margin_pct']}%"
        assert s["hv_energy_margin_pct"] >= 35.0, f"{st} HV battery margin too low: {s['hv_energy_margin_pct']}%"
        assert s["lv_n1_failure_margin_pct"] >= 20.0, f"{st} LV N-1 failure margin too low!"
        assert s["hv_n1_failure_margin_pct"] >= 20.0, f"{st} HV N-1 failure margin too low!"
    assert data["buses"]["TTEthernet-1000BASE-T1"]["critical_utilization_pct"] < 15.0, "TTEthernet critical BW exceeds 15% cap"
    assert data["buses"]["CAN-FD-5Mbps-Zone"]["critical_utilization_pct"] < 50.0, "CAN-FD zone exceeds 50% deterministic cap"

    print(f"Budgets verified and written to {out_file}")
    for st in ("Booster", "Ship"):
        s = data["stages"][st]
        print(
            f"  {st:7s}: Mass={s['total_mass_kg']:6.1f} kg (w/15% margin {s['mass_with_15pct_cbe_margin_kg']:.1f} kg) | "
            f"48V={s['lv_48v_nominal_kw']:.2f} kW nom, E={s['lv_mission_energy_kwh']:.2f}/{s['lv_battery_usable_kwh']:.1f} kWh ({s['lv_energy_margin_pct']}% margin) | "
            f"400V peak={s['hv_400v_max_phase_kw']:.1f} kW, E={s['hv_mission_energy_kwh']:.2f}/{s['hv_battery_usable_kwh']:.1f} kWh ({s['hv_energy_margin_pct']}% margin)"
        )
    for bname, b in data["buses"].items():
        print(f"  Bus {bname:24s}: Crit={b['critical_utilization_pct']:5.2f}%, Total={b['total_utilization_pct']:5.2f}% of {b['capacity_mbps']} Mbps")


if __name__ == "__main__":
    main()
