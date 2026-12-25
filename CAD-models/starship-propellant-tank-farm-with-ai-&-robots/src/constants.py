"""Shared engineering dimensions, site coordinates, and material palettes
for the Autonomous Starbase Starship Propellant Tank Farm (1:1 scale, mm, +Z up).

Keep this module pure Python (numbers, tuples, strings) so importing it does not
eagerly load the OCCT / build123d kernel in the caller process.
"""

# ---------------------------------------------------------------------------
# Master Site Envelope (1:1 scale in mm)
# ---------------------------------------------------------------------------
SITE_LENGTH_X = 104_000.0   # 104 m West-East
SITE_WIDTH_Y = 72_000.0     # 72 m South-North
SLAB_THICKNESS = 1_200.0    # Concrete foundation slab: Z = -1200 .. 0

# Central Blast-Separation Wall (separates West LOX from East LCH4)
BLAST_WALL_LENGTH_Y = 44_000.0   # Y = -22,000 .. +22,000
BLAST_WALL_HEIGHT = 9_000.0
BLAST_WALL_THICK_BASE = 1_400.0
BLAST_WALL_THICK_TOP = 800.0

# ---------------------------------------------------------------------------
# Vertical Starship-Derived GSE Cryo-Shell Tanks (9 m OD class)
# ---------------------------------------------------------------------------
VTANK_OD = 9_000.0
VTANK_CYL_H = 19_000.0
VTANK_DOME_H = 4_000.0
VTANK_SKIRT_H = 2_400.0
VTANK_PEDESTAL_OD = 10_200.0
VTANK_PEDESTAL_H = 1_000.0

LOX_VTANK_POSITIONS = (
    (-38_000.0, 16_000.0),
    (-24_000.0, 16_000.0),
    (-38_000.0, 3_000.0),
    (-24_000.0, 3_000.0),
)

LCH4_VTANK_POSITIONS = (
    (24_000.0, 16_000.0),
    (38_000.0, 16_000.0),
    (24_000.0, 3_000.0),
    (38_000.0, 3_000.0),
)

# Containment Dike Basins around Vertical Tanks
LOX_BERM_BOUNDS = (-44_800.0, -17_200.0, -3_800.0, 22_800.0)   # xmin, xmax, ymin, ymax
LCH4_BERM_BOUNDS = (17_200.0, 44_800.0, -3_800.0, 22_800.0)
BERM_HEIGHT = 1_400.0
BERM_THICK = 600.0

# ---------------------------------------------------------------------------
# Horizontal Cryo Bullets (LN2 Subcoolers on West, LCH4 Recondensers on East)
# ---------------------------------------------------------------------------
HBULLET_OD = 3_800.0
HBULLET_CYL_LEN = 15_200.0   # Total length w/ domes = 15200 + 3800 = 19,000 mm
HBULLET_CENTER_Z = 3_200.0

LN2_BULLET_POSITIONS = (
    (-31_000.0, -10_000.0),
    (-31_000.0, -16_500.0),
)

LCH4_BULLET_POSITIONS = (
    (31_000.0, -10_000.0),
    (31_000.0, -16_500.0),
)

# ---------------------------------------------------------------------------
# Process Skids, Valve Manifolds, Vaporizers & Flare
# ---------------------------------------------------------------------------
PUMP_SKID_SIZE = (6_000.0, 8_000.0, 4_200.0)
LOX_PUMP_POSITIONS = (
    (-10_000.0, 11_000.0),
    (-10_000.0, -2_000.0),
)
LCH4_PUMP_POSITIONS = (
    (10_000.0, 11_000.0),
    (10_000.0, -2_000.0),
)

LOX_MANIFOLD_POS = (-10_000.0, -13_000.0)
LCH4_MANIFOLD_POS = (10_000.0, -13_000.0)

VAPORIZER_POSITIONS = (
    (-47_500.0, 15_000.0, "LOX/LN2"),
    (-47_500.0, 3_000.0, "LOX/LN2"),
    (47_500.0, 9_500.0, "GCH4"),
)

FLARE_POS = (46_000.0, -26_500.0)
FLARE_HEIGHT = 32_000.0

# ---------------------------------------------------------------------------
# Overhead Robotic Maintenance Gantry (straddles West LOX Pump Bay)
# ---------------------------------------------------------------------------
GANTRY_CENTER_X = -10_000.0
GANTRY_SPAN_X = 9_600.0      # Columns at X = -14,800 and -5,200
GANTRY_Y_START = -8_500.0
GANTRY_Y_END = 17_500.0
GANTRY_RAIL_Z = 9_200.0

# ---------------------------------------------------------------------------
# South Automation & AI Command Sector
# ---------------------------------------------------------------------------
CORTEX_POS = (-18_000.0, -28_000.0)
CORTEX_SIZE = (14_000.0, 8_400.0, 5_600.0)

DELUGE_POS = (0.0, -28_500.0)
DELUGE_SIZE = (8_000.0, 6_400.0, 4_400.0)

BOT_BAY_POS = (17_000.0, -28_000.0)
BOT_BAY_SIZE = (16_000.0, 8_400.0, 5_600.0)
BOT_BAY_FLOOR_Z = 300.0

# ---------------------------------------------------------------------------
# North OLM Cryogenic Transfer Bridge & Catwalk
# ---------------------------------------------------------------------------
PIPE_RACK_Y = 25_500.0
PIPE_RACK_Z = 4_800.0
OLM_LOX_TRUNK_X = -6_500.0
OLM_LCH4_TRUNK_X = 6_500.0
OLM_CATWALK_Z = 4_200.0

# 4 Corner Multi-Spectral Sensor & UWB Localization Masts
SENSOR_MAST_POSITIONS = (
    (-49_500.0, 33_000.0),
    (49_500.0, 33_000.0),
    (-49_500.0, -33_000.0),
    (49_500.0, -33_000.0),
)
SENSOR_MAST_HEIGHT = 16_000.0

# ---------------------------------------------------------------------------
# Cryo-Hardened Humanoid Fleet Placement (x, y, z, yaw_deg, pose_name, label)
# ---------------------------------------------------------------------------
HUMANOID_PLACEMENTS = (
    (-10_000.0, -15_150.0, 0.0, 0.0, "valve_operate", "cryo_bot_01_lox_valve"),
    (10_000.0, -15_150.0, 0.0, 0.0, "valve_operate", "cryo_bot_02_lch4_valve"),
    (-6_200.0, 11_000.0, 0.0, 90.0, "thermal_scan", "cryo_bot_03_lox_pump"),
    (15_800.0, 9_500.0, 0.0, -90.0, "thermal_scan", "cryo_bot_04_lch4_tank"),
    (0.0, 29_500.0, OLM_CATWALK_Z + 120.0, 0.0, "patrol", "cryo_bot_05_qd_bridge"),
    (13_500.0, -27_400.0, BOT_BAY_FLOOR_Z, 0.0, "charging", "cryo_bot_06_bot_bay"),
)

# ---------------------------------------------------------------------------
# Color & Fluid Identification Palette (sRGB hex, ASME A13.1 / Starbase)
# ---------------------------------------------------------------------------
COLORS = {
    "concrete_pad": "#6E7379",
    "concrete_dark": "#4B5056",
    "concrete_berm": "#858B92",
    "road_asphalt": "#363A40",
    "safety_yellow": "#E5B324",
    "cryo_white": "#EBEEF2",
    "stainless_bright": "#CFD6DE",
    "stainless_brushed": "#AEB6BF",
    "steel_structural": "#3C4652",
    "steel_dark": "#252B33",
    "lox_blue": "#1B85D6",
    "lox_accent": "#4EB8FF",
    "lch4_orange": "#E85D22",
    "lch4_accent": "#FF8C42",
    "ln2_teal": "#1FA68B",
    "deluge_red": "#CC2936",
    "ai_cyan": "#00D4FF",
    "bot_armor": "#F0F3F7",
    "bot_frame": "#2A3038",
    "bot_visor": "#0B1622",
    "bot_cryo_gold": "#D49B38",
    "flare_tip": "#D94E28",
    "bunker_slate": "#444C56",
}
