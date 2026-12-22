"""Shared parametric mechanical dimensions for SYNAPSE-M1 (mm, +Z up).

All PCB component coordinates are derived directly from pcb/scripts/place_pcb.py
via the exact transform:
    x_cad = kx - 43.0    (West = -X, East = +X)
    y_cad = 31.0 - ky    (North = +Y, South = -Y)
"""

from __future__ import annotations

# Overall Enclosure Envelope (mm)
CASE_W = 96.0
CASE_D = 72.0
CASE_CORNER_R = 5.0
WALL_T = 2.6

# Z Stack-Up (bottom of rubber feet at Z = 0.0, top of heatsink fins at Z = 26.0)
Z_FOOT_BOT = 0.0
Z_FOOT_TOP = 1.5       # Rubber anti-vibration feet height = 1.5 mm
Z_FLOOR_TOP = 4.0      # Bottom tray CNC floor = 2.5 mm thick
Z_STANDOFF_TOP = 7.0   # PCB sits cleanly on 3.0 mm internal standoffs
PCB_T = 1.6
Z_PCB_BOT = Z_STANDOFF_TOP
Z_PCB_TOP = Z_PCB_BOT + PCB_T  # 8.6 mm

# Enclosure Split Seam
Z_TRAY_TOP = 14.6      # Lower tray walls rise to Z = 14.6 mm
Z_LID_BOT = 14.6       # Upper heatsink skirt seats cleanly on lower tray rim
Z_LID_DECK_BOT = 16.0  # Inner thermal contact ceiling of top heatsink
Z_LID_DECK_TOP = 19.0  # 3.0 mm solid conduction deck
Z_FINS_TOP = 26.0      # 7.0 mm tall longitudinal cooling fins (total H = 26.0 mm)

# PCB Dimensions (matching pcb/synapse_m1.kicad_pcb exactly)
PCB_W = 86.0
PCB_D = 62.0
PCB_CORNER_R = 3.0


def kicad_to_cad(kx: float, ky: float) -> tuple[float, float]:
    """Convert KiCad (x, y-down) in mm to centered CAD (x, y-up) in mm."""
    return (round(kx - PCB_W / 2.0, 3), round(PCB_D / 2.0 - ky, 3))


# 4x M3 PCB Mounting Holes (matching H1..H4 exactly)
PCB_MOUNT_HOLES = [
    kicad_to_cad(4.5, 4.5),    # (-38.5, +26.5)
    kicad_to_cad(81.5, 4.5),   # (+38.5, +26.5)
    kicad_to_cad(4.5, 57.5),   # (-38.5, -26.5)
    kicad_to_cad(81.5, 57.5),  # (+38.5, -26.5)
]

# 4x Corner Case Clamping Screw Bosses (M2.5 corner pillars cleanly clear of rounded PCB corners!)
CASE_SCREW_HOLES = [
    (-43.8, 31.8),
    (43.8, 31.8),
    (-43.8, -31.8),
    (43.8, -31.8),
]

# Key IC & Thermal Contact Coordinates
U1_POS = kicad_to_cad(53.0, 31.0)    # (+10.0, 0.0) NC-1000 ASIC (10x10x1.2 mm)
U1_SIZE = (10.0, 10.0, 1.2)
Z_U1_TOP = Z_PCB_TOP + U1_SIZE[2]    # 9.8 mm

U3_POS = kicad_to_cad(31.0, 14.5)    # (-12.0, +16.5) +0V85 Core Buck
U2_POS = kicad_to_cad(19.0, 28.0)    # (-24.0, +3.0)  +3V3 Buck
U4_POS = kicad_to_cad(20.0, 54.0)    # (-23.0, -23.0) +1V8 LDO
U5_POS = kicad_to_cad(23.0, 43.0)    # (-20.0, -12.0) INA226 Telemetry
U6_POS = kicad_to_cad(44.0, 46.5)    # (+1.0, -15.5)  W25Q128JW Flash
U7_POS = kicad_to_cad(18.5, 9.0)     # (-24.5, +22.0) CP2102N USB Bridge
Y1_POS = kicad_to_cad(35.2, 27.5)    # (-7.8, +3.5)   50MHz MEMS Osc

# Thermal Stack Z Levels (exact contact chain: U1 -> TIM1 -> Cu Spreader -> TIM2 -> Lid)
Z_TIM1_BOT = Z_U1_TOP                # 9.8 mm
Z_TIM1_TOP = 10.8                    # 1.0 mm silicone TIM pad over NC-1000
Z_SPREADER_PED_BOT = Z_TIM1_TOP      # 10.8 mm
Z_SPREADER_DECK_BOT = 12.8           # Clears all nearby passives & ICs (<3.2mm tall)
Z_SPREADER_TOP = 15.3                # 2.5 mm thick C110 copper spreader deck
Z_TIM2_BOT = Z_SPREADER_TOP          # 15.3 mm
Z_TIM2_TOP = Z_LID_DECK_BOT          # 16.0 mm (0.7 mm upper TIM pad touching lid ceiling!)

# External Connector Positions (for exact PCB components AND enclosure bezel cutouts!)
J1_USBC_POS = kicad_to_cad(4.8, 22.0)    # West (-X) edge, y = +9.0
J2_AUX5V_POS = kicad_to_cad(5.5, 44.0)   # West (-X) edge, y = -13.0
J3_DVS_POS = kicad_to_cad(80.5, 20.5)    # East (+X) edge, y = +10.5
J4_PWM_POS = kicad_to_cad(80.5, 43.0)    # East (+X) edge, y = -12.0
J5_AERA_POS = kicad_to_cad(42.0, 5.0)    # North (+Y) edge, x = -1.0
J6_AERB_POS = kicad_to_cad(62.0, 5.0)    # North (+Y) edge, x = +19.0
J7_JTAG_POS = kicad_to_cad(36.5, 57.5)   # South (-Y) edge, x = -6.5

# Status LED Positions (aligned behind South lightpipe bar!)
LED_POSITIONS = [
    ("led_pwr", kicad_to_cad(54.0, 57.5), "#22c55e"),  # Emerald Green (+11.0, -26.5)
    ("led_spk", kicad_to_cad(60.0, 57.5), "#06b6d4"),  # Electric Cyan (+17.0, -26.5)
    ("led_lrn", kicad_to_cad(66.0, 57.5), "#f59e0b"),  # Warm Amber    (+23.0, -26.5)
]
