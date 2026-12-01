"""Master anthropometric dimensions, joint coordinates, ranges, and material specs
for a next-generation humanoid robot (Optimus Gen 2/3 & Figure 02/03 class).

Coordinate convention:
- Units: millimetres (mm)
- +Z: Up (foot soles at Z = 0.0, crown of head at Z = 1730.0)
- -Y: Forward (robot faces --camera front)
- +X: Robot's LEFT side (side = +1)
- -X: Robot's RIGHT side (side = -1)

Module-level data is pure Python (numbers, tuples, strings) so build123d stays lazy.
"""

# ---------------------------------------------------------------------------
# Overall Envelope
# ---------------------------------------------------------------------------
TOTAL_HEIGHT = 1730.0
FOOT_SOLE_Z = 0.0

# ---------------------------------------------------------------------------
# Lateral Offsets (symmetric: multiply X by side = +1 left, -1 right)
# ---------------------------------------------------------------------------
HIP_X = 102.0          # Hip / Knee / Ankle / Foot centerline X
SHOULDER_PITCH_X = 194.0
SHOULDER_ROLL_X = 230.0  # Upper arm / Elbow / Forearm / Hand centerline X
ARM_Y = 5.0            # Slight ergonomic rear offset of arm centerline

# ---------------------------------------------------------------------------
# Vertical Joint Centers (Z, mm)
# ---------------------------------------------------------------------------
TOE_Z = 13.0
TOE_Y = -126.0         # Forefoot hinge line (-Y is forward)
ANKLE_Z = 78.0
KNEE_Z = 488.0         # Shin length = 410 mm
HIP_PITCH_Z = 915.0    # Thigh length = 427 mm
HIP_YAW_Z = 964.0
WAIST_YAW_Z = 1005.0
WAIST_PITCH_Z = 1040.0
SHOULDER_Z = 1395.0    # Upper torso span = 355 mm above waist pitch
ELBOW_Z = 1105.0       # Upper arm length = 290 mm
FOREARM_ROLL_Z = 915.0
WRIST_Z = 845.0        # Forearm length = 260 mm
KNUCKLE_Z = 754.0      # Palm span = 91 mm
NECK_YAW_Z = 1456.0
NECK_PITCH_Z = 1508.0
NECK_Y = 6.0
HEAD_TOP_Z = TOTAL_HEIGHT  # 1730.0 mm

# ---------------------------------------------------------------------------
# Foot & Leg Key Dimensions
# ---------------------------------------------------------------------------
FOOT_HEEL_Y = 66.0
FOOT_TOE_TIP_Y = -182.0
FOOT_FORE_BREAK_Y = -123.5
FOOT_TOE_START_Y = -128.5
FOOT_WIDTH_FORE = 92.0
FOOT_WIDTH_HEEL = 66.0

# ---------------------------------------------------------------------------
# Joint Angular Ranges (degrees)
# ---------------------------------------------------------------------------
RANGES = {
    # Head / Neck
    "neck_yaw": (-65.0, 65.0),
    "neck_pitch": (-25.0, 28.0),
    # Waist
    "waist_yaw": (-40.0, 40.0),
    "waist_pitch": (-12.0, 32.0),
    # Arms
    "shoulder_pitch": (-45.0, 165.0),
    "shoulder_roll": (-6.0, 105.0),
    "shoulder_yaw": (-75.0, 75.0),
    "elbow_pitch": (0.0, 128.0),
    "forearm_roll": (-90.0, 90.0),
    "wrist_pitch": (-48.0, 48.0),
    # Legs
    "hip_yaw": (-32.0, 32.0),
    "hip_roll": (-10.0, 36.0),
    "hip_pitch": (-28.0, 105.0),
    "knee_pitch": (0.0, 122.0),
    "ankle_pitch": (-32.0, 36.0),
    "ankle_roll": (-18.0, 18.0),
    "toe_pitch": (0.0, 35.0),
}

# Hand Finger Specs: (name, y_offset_from_arm_y, (l_prox, l_mid, l_dist), width, depth)
FINGER_SPECS = [
    ("index",  -24.0, (35.0, 22.0, 17.0), 14.0, 13.0),
    ("middle",  -5.0, (39.0, 25.0, 18.0), 14.5, 13.5),
    ("ring",    14.0, (36.0, 23.0, 17.0), 14.0, 13.0),
    ("pinky",   32.0, (28.0, 18.0, 15.0), 12.5, 11.5),
]

# Coupled grip angles at grip = 1.0 (degrees)
FINGER_GRIP_ANGLES = {
    "mcp": 66.0,
    "pip": 74.0,
    "dip": 46.0,
    "thumb_mcp": 36.0,
    "thumb_ip": 40.0,
}

# ---------------------------------------------------------------------------
# Color Palette (sRGB hex) — Optimus Gen 2/3 & Figure 02/03 Industrial Design
# ---------------------------------------------------------------------------
PALETTE = {
    "shell_pearl": "#ECEAE4",       # Warm satin ceramic pearl outer armor
    "shell_silver": "#D6D8DC",      # Subtle cool light-metallic secondary panel
    "frame_graphite": "#22262D",    # Matte dark anodized structural frame & core
    "actuator_dark": "#1A1D22",     # Deep anodized joint housing / bellows
    "titanium_accent": "#A7ACB4",   # Brushed titanium actuator rings & hardware
    "chrome_rod": "#D4D8DF",        # Hard chrome linear actuator piston rods
    "elastomer": "#15171A",         # Soft-touch dark rubber / TPU pads & soles
    "visor_tint": "#262C36",        # Deep glossy smoked obsidian visor glass tint
    "optics_lens": "#0D1A2B",       # Deep coated sapphire camera optics
    "led_cyan": "#56E3EE",          # Minimalist ice-cyan status indicator
    "battery_cell": "#24384E",      # Internal 2.3 kWh lithium module casing
    "copper_coil": "#B87333",       # Wireless inductive charging & busbar accent
}


def side_prefix(side: int) -> str:
    """Return 'l_' for left (+1) and 'r_' for right (-1)."""
    return "l_" if side > 0 else "r_"


def side_name(side: int) -> str:
    """Return 'left' for +1 and 'right' for -1."""
    return "left" if side > 0 else "right"
