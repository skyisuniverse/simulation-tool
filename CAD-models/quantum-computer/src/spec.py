"""Shared dimensional specification and layout datums for Q-Core One (Personal Quantum Computer).

Coordinate convention:
- Units: millimetres (mm)
- +Z: up (Z = 0 at desk surface beneath anti-vibration feet)
- -Y: front (facing user)
- +Y: rear (I/O bay and monolith cryo-spine)
- +X: right, -X: left (when looking from front along +Y)

All constants are plain Python scalars/tuples so importing spec.py never loads the CAD kernel.
"""

import math

# ---------------------------------------------------------------------------
# 1. Anti-vibration isolation feet (Z = 0 .. 14 mm)
# ---------------------------------------------------------------------------
FOOT_Z0 = 0.0
FOOT_H = 14.0
FOOT_R = 20.0
FOOT_XY = 80.0  # placed at (+/-80, +/-80)
FOOT_POSITIONS = (
    (-FOOT_XY, -FOOT_XY),
    (FOOT_XY, -FOOT_XY),
    (FOOT_XY, FOOT_XY),
    (-FOOT_XY, FOOT_XY),
)

# ---------------------------------------------------------------------------
# 2. Lower plinth: classical control, power, pulse-tube compressor (Z = 14 .. 124 mm)
# ---------------------------------------------------------------------------
PLINTH_Z0 = FOOT_H  # 14.0
PLINTH_SKIRT_H = 8.0  # 14 .. 22 mm recessed intake base
PLINTH_MAIN_Z0 = PLINTH_Z0 + PLINTH_SKIRT_H  # 22.0
PLINTH_TOP_Z = 124.0
PLINTH_H = PLINTH_TOP_Z - PLINTH_Z0  # 110.0
PLINTH_W = 240.0
PLINTH_D = 240.0
PLINTH_CORNER_R = 36.0
PLINTH_WALL = 10.0

# Front RFSoC Control Drawer bay (-Y face)
DRAWER_CAV_W = 148.0
DRAWER_CAV_Z0 = 28.0
DRAWER_CAV_Z1 = 74.0
DRAWER_CAV_H = DRAWER_CAV_Z1 - DRAWER_CAV_Z0  # 46.0
DRAWER_CAV_Y_BACK = 2.0  # extends from Y = -120 to Y = +2

DRAWER_CLEARANCE = 1.0
DRAWER_FACE_W = DRAWER_CAV_W - 2 * DRAWER_CLEARANCE  # 146.0
DRAWER_FACE_H = DRAWER_CAV_H - 2 * DRAWER_CLEARANCE  # 44.0
DRAWER_FACE_T = 8.0
DRAWER_FACE_Y0 = -PLINTH_D / 2.0  # -120.0 (flush with front)
DRAWER_Z_CENTER = (DRAWER_CAV_Z0 + DRAWER_CAV_Z1) / 2.0  # 51.0
DRAWER_SLIDE_ORIGIN = (0.0, DRAWER_FACE_Y0, DRAWER_Z_CENTER)
DRAWER_TRAVEL_MAX = 95.0

# Front Tilting OLED Telemetry Display bay (-Y face)
DISP_CAV_W = 132.0
DISP_CAV_Z0 = 82.0
DISP_CAV_Z1 = 114.0
DISP_CAV_H = DISP_CAV_Z1 - DISP_CAV_Z0  # 32.0
DISP_CAV_DEPTH = 12.0  # Y = -120 to -108

DISP_W = 128.0
DISP_H = 28.5
DISP_T = 6.5
DISP_Y_FRONT = -PLINTH_D / 2.0 + 0.5  # -119.5 (0.5 mm proud recess)
DISP_Z0 = 83.5
DISP_Z1 = DISP_Z0 + DISP_H  # 112.0
DISP_HINGE_POS = (0.0, -118.0, 111.5)
DISP_TILT_MAX = 28.0  # degrees (tilts bottom outward so face looks upward)

# ---------------------------------------------------------------------------
# 3. Cryostat vacuum enclosure, rear spine, and crown (Z = 124 .. 414 mm)
# ---------------------------------------------------------------------------
FLANGE_BOT_Z0 = PLINTH_TOP_Z  # 124.0
FLANGE_BOT_Z1 = 136.0
FLANGE_R_OUTER = 92.0
FLANGE_BOLT_R = 86.5
FLANGE_BOLT_COUNT = 12

GLASS_Z0 = 136.5
GLASS_Z1 = 373.5
GLASS_H = GLASS_Z1 - GLASS_Z0  # 237.0
GLASS_R_OUTER = 82.0
GLASS_R_INNER = 77.0

FLANGE_TOP_Z0 = 374.0
FLANGE_TOP_Z1 = 388.0
CROWN_TOP_Z = 414.0

# Rear monolith cryo-spine (X in [-36, +36], Y in [+92, +118])
SPINE_W = 72.0
SPINE_Y0 = 92.0
SPINE_Y1 = 118.0
SPINE_Z0 = PLINTH_TOP_Z  # 124.0
SPINE_Z1 = 402.0

# ---------------------------------------------------------------------------
# 4. Retractable Mu-Metal Magnetic Shield Clamshell Doors (Z = 142 .. 368 mm)
# ---------------------------------------------------------------------------
SHIELD_Z0 = 142.0
SHIELD_Z1 = 368.0
SHIELD_H = SHIELD_Z1 - SHIELD_Z0  # 226.0
SHIELD_OUTER_R1 = 96.0
SHIELD_OUTER_R0 = 91.8
SHIELD_LINER_R1 = 91.2
SHIELD_LINER_R0 = 88.5  # 6.5 mm air gap outside GLASS_R_OUTER = 82.0

# Polar angles (deg, 0 = +X, 90 = +Y, -90 = -Y)
SHIELD_RIGHT_PHI0 = -86.0
SHIELD_RIGHT_PHI1 = 30.0
SHIELD_HINGE_R = 100.5
SHIELD_HINGE_PHI_DEG = 42.0
SHIELD_HINGE_X = SHIELD_HINGE_R * math.cos(math.radians(SHIELD_HINGE_PHI_DEG))
SHIELD_HINGE_Y = SHIELD_HINGE_R * math.sin(math.radians(SHIELD_HINGE_PHI_DEG))

SHIELD_PIN_R = 3.4
SHIELD_BORE_R = 3.65
SHIELD_KNUCKLE_R = 7.5
SHIELD_YOKE_BOT_Z0 = 126.0
SHIELD_YOKE_BOT_Z1 = 138.0
SHIELD_YOKE_TOP_Z0 = 372.0
SHIELD_YOKE_TOP_Z1 = 384.0

SHIELD_OPEN_AS_BUILT = 58.0  # showcase opening angle (deg)
SHIELD_OPEN_MAX = 105.0  # full service opening angle (deg)

# ---------------------------------------------------------------------------
# 5. Five-Stage Gold-Plated Cryogenic Quantum Chandelier (Z = 146 .. 374 mm)
# ---------------------------------------------------------------------------
# Each stage: (name, z_bottom, thickness, outer_radius, strut_bc_r, strut_r, strut_angles_deg)
# Struts above each stage connect its top face to the underside of the stage above.
STAGE_300K_Z_BOT = FLANGE_TOP_Z0  # 374.0

STAGES = (
    ("stage_50k", 336.0, 6.0, 66.0, 55.0, 3.4, (90.0, 210.0, 330.0)),
    ("stage_4k", 286.0, 6.0, 61.0, 50.0, 3.0, (30.0, 150.0, 270.0)),
    ("stage_800mk", 240.0, 5.0, 54.0, 44.0, 2.6, (90.0, 210.0, 330.0)),
    ("stage_100mk", 200.0, 4.5, 46.0, 37.0, 2.3, (30.0, 150.0, 270.0)),
    ("stage_mxc", 172.0, 5.0, 38.0, 30.0, 2.0, (90.0, 210.0, 330.0)),
)

# 8 semi-rigid microwave coax looms (each >= 20 deg clear of every strut angle!)
COAX_ANGLES_DEG = (-130.0, -110.0, -70.0, -50.0, -10.0, 10.0, 170.0, 190.0)
COAX_RADIUS = 0.85
COAX_HOLE_RADIUS = 1.55
# Coax radial coordinate at each level: (300K, 50K, 4K, 800mK, 100mK, MXC)
COAX_STAGE_RADII = (60.0, 56.0, 51.0, 44.0, 36.5, 29.0)

# QPU cold-finger & Silicon-28 quantum processor die (below MXC plate Z = 172.0)
QPU_CENTER_Z = 159.5
QPU_FINGER_W = 26.0
QPU_FINGER_Z0 = 147.0
QPU_FINGER_Z1 = 172.0

# ---------------------------------------------------------------------------
# 6. Palette & surface hex codes (sRGB)
# ---------------------------------------------------------------------------
COL_CHASSIS_DARK = "#262B34"      # Space-slate anodized aluminum
COL_CHASSIS_MID = "#3A414E"       # Recessed structural anodized aluminum
COL_TITANIUM = "#8B93A0"          # Machined titanium / brushed accents
COL_MU_METAL = "#6B727E"          # Satin nickel-iron magnetic shield liner
COL_GOLD_PLATE = "#DCAC4B"        # Gold-plated OFHC copper stages
COL_COPPER = "#C87243"            # Bare OFHC copper heat exchangers / coils
COL_BRASS = "#C5A052"             # Brass standoffs / helium service cap
COL_RUBBER = "#1A1C21"            # Anti-vibration sorbothane / Viton seals
COL_GLASS_TINT = "#D6EAF2"        # Optical borosilicate vacuum bell
COL_OLED_GLASS = "#0F1520"        # Smoked obsidian telemetry display glass
COL_CYAN_GLOW = "#22D3EE"         # Quantum telemetry accent indicator
COL_QPU_SILICON = "#162642"       # Deep iridescent Silicon-28 qubit die
COL_QPU_GOLD = "#F0C35B"          # Superconducting resonator / bond pads


def polar_xy(radius: float, angle_deg: float) -> tuple[float, float]:
    rad = math.radians(angle_deg)
    return (radius * math.cos(rad), radius * math.sin(rad))
