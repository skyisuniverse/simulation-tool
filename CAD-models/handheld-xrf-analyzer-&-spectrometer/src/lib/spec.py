"""Master parametric specification and datum math for the Handheld ED-XRF Analyzer.

Inspired by the SPECTRO xSORT (XHH04) handheld energy-dispersive X-ray fluorescence
spectrometer:
  - Target envelope: 230 mm (L, X) x 93 mm (W, Y) x 270 mm (H, Z)
  - Target mass: ~1.64 kg including quick-change 14.4 V Li-ion battery pack
  - Optical core: 50 kV / 2.5 W Rh-anode miniature X-ray tube + 6-position filter wheel
    + tungsten collimator + Peltier-cooled Silicon Drift Detector (SDD) + automated
    iCAL calibration/safety shutter inside a compact tapered nose cone.

Coordinate system (mm, +Z up):
  - Z = 0: flat workbench plane supporting the battery foot rubber pads
  - +X: forward toward the sample measurement nose
  - -X: rearward toward the operator and angled 5-inch HD touchscreen
  - Y = 0: left/right symmetry plane
"""

import math

# ---------------------------------------------------------------------------
# Overall Envelope Targets (mm)
# ---------------------------------------------------------------------------
TARGET_LENGTH_X = 230.0
TARGET_WIDTH_Y = 93.0
TARGET_HEIGHT_Z = 270.0

# ---------------------------------------------------------------------------
# Grip & Battery Pack Frame (pistol grip rakes backward from vertical)
# ---------------------------------------------------------------------------
GRIP_RAKE_DEG = 14.0
GRIP_RAKE_RAD = math.radians(GRIP_RAKE_DEG)

# Unit vector pointing UP along grip centerline (from battery foot into barrel)
GRIP_UP = (math.sin(GRIP_RAKE_RAD), 0.0, math.cos(GRIP_RAKE_RAD))
# Unit vector pointing FORWARD normal to grip axis
GRIP_FWD = (math.cos(GRIP_RAKE_RAD), 0.0, -math.sin(GRIP_RAKE_RAD))
# Unit vector pointing DOWN along battery removal slide
BATTERY_SLIDE_DIR = (-GRIP_UP[0], 0.0, -GRIP_UP[2])

# Grip centerline anchor at the battery-to-grip mating plane (Z = 34 mm)
BATTERY_FOOT_HEIGHT = 34.0
BATTERY_PAD_THICKNESS = 2.0
GRIP_BASE_ORIGIN = (-34.0, 0.0, BATTERY_FOOT_HEIGHT)
GRIP_LENGTH = 124.0  # Distance along GRIP_UP from Z=34 to underside of barrel
GRIP_WIDTH_Y = 44.0
GRIP_DEPTH_X = 52.0

# Battery foot footprint on Z = 0 (generous forward/aft base for stable upright standing)
BATTERY_FOOT_X_MIN = -68.0
BATTERY_FOOT_X_MAX = 22.0
BATTERY_FOOT_WIDTH_Y = 66.0

# Battery internal stem (slides inside hollow grip cavity)
BATTERY_STEM_LENGTH = 68.0
BATTERY_STEM_DEPTH = 30.0   # along GRIP_FWD
BATTERY_STEM_WIDTH = 26.0   # along Y
BATTERY_CLEARANCE = 1.2     # radial clearance inside grip cavity
BATTERY_SEAM_GAP = 0.4      # clean reveal gap at Z = 34 mm mating interface
BATTERY_SLIDE_TRAVEL = 72.0

# ---------------------------------------------------------------------------
# Measurement Nose Frame (forward snout tilted downward for ergonomic aim)
# ---------------------------------------------------------------------------
NOSE_TILT_DEG = 12.0
NOSE_TILT_RAD = math.radians(NOSE_TILT_DEG)

# Outward normal of the front measurement wear plate (+X, slightly -Z)
NOSE_OUT = (math.cos(NOSE_TILT_RAD), 0.0, -math.sin(NOSE_TILT_RAD))
# Inward depth vector into the nose/optical chamber (-NOSE_OUT)
NOSE_IN = (-NOSE_OUT[0], 0.0, -NOSE_OUT[2])
# Upward tangent along the front wear plate
NOSE_UP = (math.sin(NOSE_TILT_RAD), 0.0, math.cos(NOSE_TILT_RAD))

# Center of the sample measurement spot on the outer wear-plate plane
SAMPLE_SPOT = (146.0, 0.0, 200.0)

# Nose faceplate dimensions (on the NOSE_OUT plane)
NOSE_FACE_WIDTH_Y = 44.0
NOSE_FACE_HEIGHT_W = 42.0
NOSE_PLATE_THICKNESS = 3.0
WINDOW_APERTURE_W = 14.0
WINDOW_APERTURE_Y = 16.0

# ---------------------------------------------------------------------------
# Internal ED-XRF Optical Geometry (in nose-local (u, v, w) coordinates)
#   u: inward distance along NOSE_IN from SAMPLE_SPOT
#   v: lateral distance along +Y
#   w: upward distance along NOSE_UP
# ---------------------------------------------------------------------------
# X-ray excitation ray (lower leg, angled downward from NOSE_IN)
TUBE_ANGLE_DEG = -24.0
TUBE_ANGLE_RAD = math.radians(TUBE_ANGLE_DEG)

# SDD fluorescence collection ray (upper leg, angled upward from NOSE_IN)
SDD_ANGLE_DEG = 21.0
SDD_ANGLE_RAD = math.radians(SDD_ANGLE_DEG)

# iCAL calibration/safety shutter mechanism (sits in bay u = 5.0..7.6 mm)
SHUTTER_PLANE_U = 6.3
SHUTTER_PIVOT_V = 0.0
SHUTTER_PIVOT_W = -12.5
SHUTTER_DISK_RADIUS = 5.2
SHUTTER_OPEN_ANGLE_DEG = 58.0  # clockwise swing clears beam cleanly inside 34x34 nose aperture

# 6-position primary beam filter wheel (intersects X-ray tube ray at d = 23.1 mm)
FILTER_WHEEL_D = 23.1
FILTER_WHEEL_RADIUS = 9.5
FILTER_WHEEL_OFFSET_V = -7.5
FILTER_WHEEL_PCD = 7.5
FILTER_WHEEL_THICKNESS = 2.2

# ---------------------------------------------------------------------------
# Display & Operator Interface Frame (angled rear-upward 5-inch HD screen)
# ---------------------------------------------------------------------------
DISPLAY_SLOPE_DEG = 46.0  # angle of display plane above horizontal
DISPLAY_SLOPE_RAD = math.radians(DISPLAY_SLOPE_DEG)

# Anchor at bottom-center of display bezel face (chin)
DISPLAY_CHIN = (-74.0, 0.0, 174.0)
# Unit vector going UP along the display face (+X, +Z)
DISPLAY_UP = (math.cos(DISPLAY_SLOPE_RAD), 0.0, math.sin(DISPLAY_SLOPE_RAD))
# Outward normal facing the operator (-X, +Z)
DISPLAY_NORMAL = (-math.sin(DISPLAY_SLOPE_RAD), 0.0, math.cos(DISPLAY_SLOPE_RAD))

DISPLAY_BEZEL_LENGTH = 128.0  # along DISPLAY_UP -> top at X=+14.9, Z=266.1
DISPLAY_BEZEL_WIDTH = 86.0    # core housing width; yellow side bumpers reach 93.0 mm
SCREEN_WIDTH = 62.0           # 5.0-inch portrait-ish 16:10 active area
SCREEN_HEIGHT = 86.0          # active viewing glass height (leaves keypad room below)
SCREEN_CENTER_S = 78.0        # distance along DISPLAY_UP from DISPLAY_CHIN
KEYPAD_CENTER_S = 19.0        # tactile glove-friendly buttons below display

# ---------------------------------------------------------------------------
# Trigger Mechanism Frame
# ---------------------------------------------------------------------------
TRIGGER_PIVOT = (12.0, 0.0, 148.0)  # pivot pin axis along +Y inside upper handle
TRIGGER_MAX_PULL_DEG = 15.0

# ---------------------------------------------------------------------------
# Palette & Industrial Finish Constants (SPECTRO xSORT-inspired high-vis scheme)
# ---------------------------------------------------------------------------
COLOR_HOUSING_DARK = "#262A30"      # Matte charcoal-black rugged PC/ABS housing
COLOR_HOUSING_MID = "#343A42"       # Gunmetal grey structural bezel/accents
COLOR_RUBBER_GRIP = "#1B1E22"       # Textured matte-black TPE elastomer grip & foot pads
COLOR_SPECTRO_YELLOW = "#F2B705"    # High-visibility industrial safety yellow bumpers & trigger
COLOR_BATTERY_BODY = "#22262C"      # Rugged dark battery housing
COLOR_HEATSINK_ALU = "#464C54"      # Dark hard-anodized cast/CNC aluminum radiator
COLOR_STAINLESS = "#C9CFD6"         # Brushed 316L stainless steel front wear plate
COLOR_OPTICAL_BENCH = "#B8C0C8"     # Bead-blasted machined 6061-T6 aluminum optical bench
COLOR_TUNGSTEN = "#5A5F66"          # Dense machined tungsten collimator & shield
COLOR_COPPER = "#C87544"            # Copper thermal strap & X-ray tube anode block
COLOR_CERAMIC = "#EAE6DC"           # Alumina ceramic X-ray tube insulator
COLOR_HV_EPOXY = "#2E3338"          # Potted high-voltage multiplier block
COLOR_KAPTON = "#C67D24"            # Amber translucent Kapton/Prolene protective window film
COLOR_DISPLAY_GLASS = "#14181F"     # Dark anti-glare display panel
COLOR_LED_AMBER = "#FF6A00"         # High-visibility X-ray active amber/orange LED beacon
COLOR_KEYPAD_BASE = "#2A2E35"       # Silicone rubber keypad bezel
COLOR_KEYPAD_BTN = "#404650"        # Tactile raised glove button
COLOR_KEYPAD_PWR = "#D93829"        # Red power key accent
COLOR_GOLD_PIN = "#D4AF37"          # Gold-plated battery/SDD contacts


# ---------------------------------------------------------------------------
# Coordinate Frame Conversion Helpers (pure math; no build123d import at module load)
# ---------------------------------------------------------------------------
def grip_point(s: float, fwd: float = 0.0, y: float = 0.0) -> tuple[float, float, float]:
    """World (x, y, z) point from grip coordinates (s along GRIP_UP, fwd along GRIP_FWD)."""
    return (
        GRIP_BASE_ORIGIN[0] + s * GRIP_UP[0] + fwd * GRIP_FWD[0],
        y,
        GRIP_BASE_ORIGIN[2] + s * GRIP_UP[2] + fwd * GRIP_FWD[2],
    )


def nose_point(u: float, v: float = 0.0, w: float = 0.0) -> tuple[float, float, float]:
    """World (x, y, z) point from nose-local (u inward, v lateral +Y, w up)."""
    return (
        SAMPLE_SPOT[0] + u * NOSE_IN[0] + w * NOSE_UP[0],
        v,
        SAMPLE_SPOT[2] + u * NOSE_IN[2] + w * NOSE_UP[2],
    )


def nose_ray_dir(angle_deg: float) -> tuple[float, float, float]:
    """World unit vector inside nose starting along NOSE_IN rotated by angle_deg toward NOSE_UP."""
    rad = math.radians(angle_deg)
    cu, cw = math.cos(rad), math.sin(rad)
    return (
        cu * NOSE_IN[0] + cw * NOSE_UP[0],
        0.0,
        cu * NOSE_IN[2] + cw * NOSE_UP[2],
    )


def nose_ray_point(angle_deg: float, dist: float, v: float = 0.0) -> tuple[float, float, float]:
    """World point at distance `dist` from SAMPLE_SPOT along optical ray `angle_deg`."""
    dx, _, dz = nose_ray_dir(angle_deg)
    return (
        SAMPLE_SPOT[0] + dist * dx,
        v,
        SAMPLE_SPOT[2] + dist * dz,
    )


def display_point(s: float, y: float = 0.0, n: float = 0.0) -> tuple[float, float, float]:
    """World (x, y, z) point from display coordinates (s along DISPLAY_UP, y, n along DISPLAY_NORMAL)."""
    return (
        DISPLAY_CHIN[0] + s * DISPLAY_UP[0] + n * DISPLAY_NORMAL[0],
        y,
        DISPLAY_CHIN[2] + s * DISPLAY_UP[2] + n * DISPLAY_NORMAL[2],
    )
