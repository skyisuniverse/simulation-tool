"""Shared ergonomic, optical, and mechanical dimensions for the Nova XR VR headset.

Coordinate system (all dimensions in mm, +Z up):
  - X: lateral (+X = wearer's left / viewer's right, -X = wearer's right / viewer's left)
  - Y: fore-aft (-Y = forward toward visor front, +Y = rearward toward face & occiput)
  - Z: vertical (+Z = up, Z = 0 = optical axis height)
"""

import math

# ---------------------------------------------------------------------------
# Visor toroidal wrap geometry (double-curved front silhouette)
# ---------------------------------------------------------------------------
# Horizontal wrap cylinder axis at (0, Y_WRAP_CENTER, 0)
Y_WRAP_CENTER = 100.0
R_GLASS_OUTER = 148.0          # Front glass apex at Y = 100 - 148 = -48.0 mm
GLASS_THICKNESS = 2.4          # Laminated curved visor glass thickness
R_GLASS_INNER = R_GLASS_OUTER - GLASS_THICKNESS  # 145.6 mm

GLASS_BEZEL_GAP = 0.8          # Air gap behind front glass to avoid mesh mottling
R_BEZEL_OUTER = R_GLASS_INNER - GLASS_BEZEL_GAP  # 144.8 mm
BEZEL_THICKNESS = 2.2
R_BEZEL_INNER = R_BEZEL_OUTER - BEZEL_THICKNESS  # 142.6 mm

# Vertical dome curvature radius (center along +Y from glass apex)
R_VERT_DOME = 175.0

# Visor front silhouette bounds (projected onto XZ plane)
VISOR_HALF_W = 82.0            # 164 mm overall visor width
VISOR_TOP_Z = 40.5             # Brow crest height at center
VISOR_BOT_Z = -39.5            # Cheek lowest extent (around X = ±40)
NOSE_ARCH_Z = -17.5            # Nose bridge arch apex at X = 0
NOSE_ARCH_HALF_W = 19.5        # Half-width of nose relief at bottom

# Aluminum unibody chassis radial/Y envelope
CHASSIS_WALL = 3.2             # Outer metallic bezel wall around glass perimeter
CHASSIS_FRONT_OFFSET = 0.4     # Glass sits 0.4 mm proud/flush with soft chamfer
CHASSIS_REAR_Y_CENTER = -9.0   # Rear rim of aluminum frame at X = 0
CHASSIS_REAR_WRAP_R = 134.0    # Rear rim horizontal wrap radius
CHASSIS_REAR_WRAP_CY = CHASSIS_REAR_Y_CENTER + CHASSIS_REAR_WRAP_R  # +125.0 mm

# Internal optical bulkhead & cavity
BULKHEAD_Y_CENTER = -8.0       # Optical bulkhead datum at X = 0

# ---------------------------------------------------------------------------
# Pancake optics & IPD mechanism
# ---------------------------------------------------------------------------
IPD_NOMINAL = 64.0             # Nominal interpupillary distance (mm)
IPD_MIN = 58.0
IPD_MAX = 72.0
IPD_SLIDE_MIN = (IPD_MIN - IPD_NOMINAL) / 2.0  # -3.0 mm per eye
IPD_SLIDE_MAX = (IPD_MAX - IPD_NOMINAL) / 2.0  # +4.0 mm per eye
IPD_DIAL_MM_PER_DEG = 0.05     # 0.05 mm half-IPD per degree of IPD dial
IPD_DIAL_MIN_DEG = IPD_SLIDE_MIN / IPD_DIAL_MM_PER_DEG  # -60 deg
IPD_DIAL_MAX_DEG = IPD_SLIDE_MAX / IPD_DIAL_MM_PER_DEG  # +80 deg

LENS_BARREL_OR = 23.0          # Outer radius of pancake lens barrel
LENS_BARREL_IR = 19.5          # Clear optical aperture radius (39 mm diameter)
LENS_EYEPIECE_Y = 4.0          # Rear face of eyepiece lens (facing user's eye)
LENS_DISPLAY_Y = -17.0         # Micro-OLED display plane
IPD_RAIL_Y = -12.0             # Horizontal IPD guide rail Y position
IPD_RAIL_Z_TOP = 24.5          # Upper steel guide rail Z
IPD_RAIL_Z_BOT = -24.5         # Lower steel guide rail Z
IPD_RAIL_R = 1.6               # 3.2 mm hardened steel guide rod
IPD_RAIL_HALF_LEN = 58.0       # Spans X = -58 to +58 mm

# ---------------------------------------------------------------------------
# Controls & external hardware positions on chassis
# ---------------------------------------------------------------------------
# Top-right (wearer's right = -X) Digital Crown / immersion dial
CROWN_POS = (-46.0, -21.0, 38.6)
CROWN_R = 6.2
CROWN_H = 4.2

# Top-left (wearer's left = +X) tactile capture/action button
ACTION_BTN_POS = (46.0, -21.0, 38.2)

# Bottom-right (wearer's right = -X) knurled IPD wheel
IPD_WHEEL_POS = (-38.0, -20.5, -38.6)
IPD_WHEEL_R = 5.5
IPD_WHEEL_H = 3.0

# Temple hinge axis (coaxial across both sides of the visor chassis)
TEMPLE_HINGE_X = 83.5          # Outer hinge yoke plane
TEMPLE_HINGE_Y = 17.0          # Fore-aft pivot location (rear flank of visor)
TEMPLE_HINGE_Z = 2.0           # Slightly above optical midline for ergonomic balance
TEMPLE_TILT_MIN_DEG = -10.0
TEMPLE_TILT_MAX_DEG = 22.0

# ---------------------------------------------------------------------------
# Facial interface (light seal + memory-foam cushion)
# ---------------------------------------------------------------------------
LIGHT_SEAL_DEPTH = 21.0        # Rigid woven light-seal depth at brow center
CUSHION_DEPTH = 13.0           # Plush foam cushion depth
CUSHION_WIDTH = 12.5           # Cushion contact width against face

# ---------------------------------------------------------------------------
# Head strap, spatial audio pods, telescoping rear cradle & counterweight
# ---------------------------------------------------------------------------
STRAP_ARM_INNER_X = 83.5       # Inner edge near temple hinge
STRAP_ARM_MAX_X = 88.0         # Slight bow outward around temples/ears
STRAP_ARM_REAR_X = 72.0        # Curves smoothly behind parietal region
STRAP_ARM_REAR_Y = 166.0       # End of rigid side arm sleeve
STRAP_ARM_H = 22.0             # Vertical height of side arm near temple
STRAP_ARM_THICK = 7.5          # Structural thickness of side arm

# Spatial audio speaker pods (aligned with adult ear canal)
SPEAKER_Y = 104.0
SPEAKER_Z = -1.0
SPEAKER_PIVOT_MIN_DEG = -18.0
SPEAKER_PIVOT_MAX_DEG = 18.0

# Telescoping rear occipital cradle & battery pack
STRAP_EXT_NOMINAL = 15.0       # As-built nominal extension (mm)
STRAP_EXT_MIN = 0.0
STRAP_EXT_MAX = 35.0
# LinearJoint position is relative to nominal as-built (0..35 -> -15..+20 around nominal)
STRAP_SLIDE_MIN = STRAP_EXT_MIN - STRAP_EXT_NOMINAL   # -15.0 mm
STRAP_SLIDE_MAX = STRAP_EXT_MAX - STRAP_EXT_NOMINAL   # +20.0 mm
FIT_DIAL_MM_PER_DEG = 0.1      # 35 mm total travel over 350 degrees
FIT_DIAL_MIN_DEG = STRAP_SLIDE_MIN / FIT_DIAL_MM_PER_DEG  # -150 deg
FIT_DIAL_MAX_DEG = STRAP_SLIDE_MAX / FIT_DIAL_MM_PER_DEG  # +200 deg

# Occipital cradle geometry (at nominal extension = 15 mm)
CRADLE_INNER_Y = 208.0         # Back of head cushion contact at nominal
CRADLE_Z_CENTER = 8.0          # Gently cradles occipital prominence
CRADLE_HALF_W = 68.0
FIT_DIAL_R = 13.5              # Precision knurled rear aluminum fit dial
FIT_DIAL_H = 9.0

# Overhead halo comfort arch (connects left & right side arms over crown)
CROWN_ARCH_Y = 92.0
CROWN_ARCH_TOP_Z = 118.0       # Inner clearance ~114 mm above eyes
CROWN_ARCH_WIDTH = 28.0        # Fore-aft width of padded crown arch

# ---------------------------------------------------------------------------
# Color palette (sRGB hex, cohesive titanium + smoked glass + charcoal knit)
# ---------------------------------------------------------------------------
COL_TITANIUM = "#c4c9d0"       # Bead-blasted natural titanium unibody & hardware
COL_TITANIUM_DARK = "#8e959f"  # Accent rings, hinge collars, chamfers
COL_GLASS_TINT = "#646f7e"     # Smoked borosilicate visor glass (with transmission=1)
COL_OPTICAL_GLASS = "#dceef8"  # Anti-reflective pancake & camera lenses
COL_BEZEL_BLACK = "#1f2228"    # Matte black inner optical mask & camera barrels
COL_VENT_DARK = "#17191e"      # Recessed thermal grille & port interiors
COL_LIGHT_SEAL = "#444a54"     # Woven slate-charcoal light seal shell
COL_CUSHION = "#2d3139"        # Plush dark-graphite memory-foam knit cushion
COL_NOSE_FLAP = "#202329"      # Soft matte silicone nose light-blocker
COL_STRAP_OUTER = "#cfd4db"    # Satin pearl-titanium side arm outer shell
COL_STRAP_PAD = "#353a43"      # Soft inner head-strap padding
COL_BATTERY_SHELL = "#383e48"  # Satin charcoal rear counterweight housing
COL_LED_ACCENT = "#4fd1ff"     # Subtle cool-cyan status & battery LEDs
COL_OLED_ACTIVE = "#1b2848"    # Deep indigo micro-OLED emissive surface
COL_IR_LED = "#5c1a38"         # Deep ruby-IR eye-tracking micro-LEDs


def visor_front_y(x: float, z: float = 0.0, radius: float = R_GLASS_OUTER) -> float:
    """Return Y coordinate on the double-curved toroidal visor surface at (x, z)."""
    # Horizontal wrap + vertical dome curvature
    rz = radius - (R_VERT_DOME - math.sqrt(max(1.0, R_VERT_DOME**2 - z**2)))
    dx = min(abs(x), rz - 1.0)
    return Y_WRAP_CENTER - math.sqrt(max(1.0, rz**2 - dx**2))


def chassis_rear_y(x: float) -> float:
    """Return Y coordinate on the curved rear mounting rim of the aluminum chassis."""
    dx = min(abs(x), CHASSIS_REAR_WRAP_R - 1.0)
    return CHASSIS_REAR_WRAP_CY - math.sqrt(max(1.0, CHASSIS_REAR_WRAP_R**2 - dx**2))


def visor_half_silhouette_points(inset: float = 0.0) -> list[tuple[float, float]]:
    """Return half-profile 2D (x, z) points (x >= 0) from top center to nose bridge apex.

    Mirrored across X=0 with horizontal end tangents for mathematically exact symmetry.
    """
    hw = VISOR_HALF_W - inset
    top = VISOR_TOP_Z - inset
    bot = VISOR_BOT_Z + inset
    nose_z = NOSE_ARCH_Z + inset * 0.7
    nose_w = max(8.0, NOSE_ARCH_HALF_W + inset * 0.3)

    return [
        (0.0, top),
        (hw * 0.36, top - 0.6),
        (hw * 0.68, top - 3.6),
        (hw * 0.92, top - 13.0),
        (hw, 2.0),
        (hw * 0.94, bot + 15.5),
        (hw * 0.73, bot + 3.0),
        (hw * 0.45, bot),
        (nose_w * 1.15, bot + 4.5),
        (nose_w * 0.60, nose_z - 5.2),
        (0.0, nose_z),
    ]
