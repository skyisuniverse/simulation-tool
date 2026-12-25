"""Vesper-1 Personal LEO Spacecraft — single source of truth for dimensions & coordinates.

Coordinate system (all lengths in mm, angles in deg):
  +Z : Nose / forward flight axis (zenith on launch pad)
  Z=0: Heat shield lowest stagnation apex
  +X : Starboard (crew entry hatch side, starboard solar wing)
  -X : Port (side viewport, ECLSS rack, port solar wing)
  +Y : Dorsal (pilot head end, nose cone hinge, Ka-band HGA)
  -Y : Ventral (pilot feet/knees, instrument console, forward cockpit window)

No build123d kernel objects are instantiated at module level (keeps cad run lazy).
"""

import math

# ---------------------------------------------------------------------------
# Crew Module (Capsule) Outer Mold Line (OML)
# ---------------------------------------------------------------------------
CAPSULE_MAX_R = 1150.0          # 2,300 mm max outer diameter at chine
CONE_HALF_ANGLE_DEG = 14.0      # Conical backshell half-angle
CONE_TAN = math.tan(math.radians(CONE_HALF_ANGLE_DEG))
CONE_SIN = math.sin(math.radians(CONE_HALF_ANGLE_DEG))
CONE_COS = math.cos(math.radians(CONE_HALF_ANGLE_DEG))

# Heat shield spherical cap & chine transition
HS_SPHERE_R = 3200.0            # Blunt spherical cap radius of curvature
HS_CAP_RIM_R = 1010.0           # Radial extent of spherical segment before chine
HS_CAP_RIM_Z = HS_SPHERE_R - math.sqrt(HS_SPHERE_R**2 - HS_CAP_RIM_R**2)  # ~163.57 mm
CHINE_Z = 290.0                 # Z where cone starts at R = CAPSULE_MAX_R
HS_THICKNESS = 68.0             # PICA-3 ablative layer thickness at apex
HS_CARRIER_TOP_Z = 260.0        # Top structural deck of Ti honeycomb carrier

# Conical backshell span
SHOULDER_Z = 2250.0             # Nose cone separation plane
SHOULDER_R = CAPSULE_MAX_R - (SHOULDER_Z - CHINE_Z) * CONE_TAN  # ~661.32 mm

# Nose cone (hinged aerodynamic cap)
NOSE_SPLIT_Z = 2254.0           # 4 mm separation seam above shoulder
NOSE_TIP_Z = 2850.0             # Blunt ogive apex (+2.85 m)
NOSE_TIP_R = 250.0              # Nose cap spherical tip radius

# ---------------------------------------------------------------------------
# Inner Pressure Vessel & Habitable Cabin
# ---------------------------------------------------------------------------
TPS_STANDOFF = 70.0             # Aeroshell + TPS + thermal blanket thickness
PV_WALL = 18.0                  # Al-Li 2195 pressure hull effective wall
PV_FLOOR_Z = 285.0              # Lower pressure bulkhead (25 mm above HS carrier)
CABIN_FLOOR_Z = 560.0           # Main cabin floor deck (sub-floor bay below)
PV_UPPER_DOME_Z = 1940.0        # Start of upper dome transition
CUPOLA_RING_Z = 2248.0          # Top of panoramic cupola titanium frame
CUPOLA_CLEAR_R = 445.0          # 890 mm clear panoramic viewing dome diameter
CUPOLA_APEX_Z = 2515.0          # Borosilicate dome peak (300+ mm clear inside nose cone)
CHINE_RING_BOT_Z = 206.0        # Bottom face of Ti separation ring (6 mm seam above SM)

# ---------------------------------------------------------------------------
# Side Crew Hatch (+X, 0 deg) & Viewports
# ---------------------------------------------------------------------------
HATCH_Z_BOT = 890.0             # Clear above stowed landing leg top (~820 mm)
HATCH_Z_TOP = 1660.0            # 770 mm Z span (~794 mm slant height)
HATCH_WIDTH_Y = 660.0           # Y width (-330 to +330 mm)
HATCH_HINGE_Y = 348.0           # +Y edge hinge axis offset
HATCH_HINGE_R_OFFSET = 16.0     # Slight radial offset outside OML for clean swing

WINDOW_Z = 1320.0               # Side (-X) and cockpit (-Y) viewport centers
WINDOW_R = 175.0                # 350 mm window frame outer radius

# ---------------------------------------------------------------------------
# 4x Integrated Launch Abort / Retro-Assist Thruster Pods (45, 135, 225, 315 deg)
# ---------------------------------------------------------------------------
POD_ANGLES_DEG = (45.0, 135.0, 225.0, 315.0)
POD_Z_BOT = 680.0
POD_Z_TOP = 1520.0
POD_CANT_DEG = 18.0             # Outward cant of twin abort nozzles

# ---------------------------------------------------------------------------
# 4x Deployable Landing Legs (0, 90, 180, 270 deg)
# ---------------------------------------------------------------------------
LEG_ANGLES_DEG = (0.0, 90.0, 180.0, 270.0)
LEG_HINGE_Z = 272.0
LEG_HINGE_R = CAPSULE_MAX_R + 30.0   # 1180 mm, cleanly outside OML & chine clevis base
LEG_LENGTH = 535.0                   # Stowed top ~814 mm (< HATCH_Z_BOT 890 mm!)
LEG_DEPLOY_DEG = 142.0               # Swings outward & down -> footpad Z ~ -210 mm

# ---------------------------------------------------------------------------
# Service Module (SM / Orbital Trunk)
# ---------------------------------------------------------------------------
SM_TOP_SKIRT_Z = 200.0          # Mates cleanly below capsule Ti chine ring (6 mm seam)
SM_CYL_TOP_Z = 80.0             # Top of main cylindrical outer skin
SM_CYL_BOT_Z = -1650.0          # Bottom of main cylindrical body
SM_ADAPTER_BOT_Z = -1850.0      # Launch vehicle payload adapter plane
SM_OUTER_R = 1148.0             # Flush with 1150 mm capsule OML
SM_SKIN_THICK = 22.0
SM_ADAPTER_R = 960.0            # 1,920 mm launch vehicle interface ring
SM_TOP_BULKHEAD_Z = -65.0       # 65 mm clear below Z=0 heat shield apex
SM_AFT_BULKHEAD_Z = -1560.0
SM_SEP_TRAVEL = 1400.0          # Linear separation stroke for reentry/touchdown states

# Main OMS Engine (12 kN HTP/RP-1 vacuum engine)
OMS_THROAT_Z = -1610.0
OMS_EXIT_Z = -2220.0            # Total spacecraft stack Z: -2220 to +2850 = 5,070 mm
OMS_EXIT_R = 335.0              # 670 mm vacuum bell exit diameter

# Deployable Solar Array Wings (+X and -X flanks of SM)
SOLAR_ROOT_Z = -220.0
SOLAR_ROOT_X = SM_OUTER_R + 54.0     # 1202 mm (clear of SM skin & SADA housing)
SOLAR_PANEL_LEN = 1240.0             # Each panel 1.24 m long (Z = -284 to -1524 stowed)
SOLAR_PANEL_WID = 960.0              # 0.96 m wide -> 4 panels = 4.76 m^2 total
SOLAR_PANEL_THK = 18.0
SOLAR_FOLD_GAP = 16.0                # Clearance between inner & outer folded panels
SOLAR_FOLD_Z_OFFSET = 16.0           # Hinge pin 16 mm below panel bottom edge for 180 deg clearance

# High-Gain Ka-Band Dish (+Y side of SM)
HGA_HINGE_Z = -310.0
HGA_HINGE_Y = SM_OUTER_R + 46.0      # 1194 mm (clear of SM HGA boss)
HGA_DISH_R = 265.0                   # 530 mm diameter parabolic dish

# ---------------------------------------------------------------------------
# Color Palette (sRGB hex, realistic aerospace finishes)
# ---------------------------------------------------------------------------
COL_WHITE_TPS = "#eceee9"       # White ceramic/SPAM thermal coating
COL_DARK_TPS = "#25282e"        # PICA-3 / RCC char-black ablative heat shield & nose tip
COL_CARBON = "#1d2026"          # Matte carbon-epoxy composite
COL_TITANIUM = "#8b9098"        # Ti-6Al-4V machined hardware
COL_ALUMINUM = "#c4cad2"        # Al-Li 2195 pressure hull / machined ribs
COL_GOLD_MLI = "#d4a437"        # Kapton multi-layer insulation foil
COL_SOLAR_CELL = "#14294a"      # Deep sapphire triple-junction GaAs solar cells
COL_SOLAR_GRID = "#b8c4d4"      # Silver cell interconnect buses
COL_RADIATOR = "#f4f6f8"        # Optical solar reflector / AZ-93 radiator white
COL_GLASS = "#6c8ea4"           # Borosilicate viewport glass (transmissive tint)
COL_CABIN_LINER = "#d8dce0"     # Light warm-grey quilted interior liner
COL_SEAT_SHELL = "#262b33"      # Carbon-composite crew couch shell
COL_SEAT_PAD = "#3b4758"        # Nomex/memory-foam slate cushions
COL_HANDRAIL = "#2e74c0"        # Anodized cobalt-blue IVA mobility handrails
COL_ACCENT_ORANGE = "#d95b26"   # Aerospace safety / abort / recovery markings
COL_NOZZLE = "#454a54"          # C-103 niobium high-temp engine nozzle
COL_OX_TANK = "#d8dce2"         # White/silver HTP COPV tanks
COL_FUEL_TANK = "#c99a3a"       # Amber/gold-wrapped RP-1 tanks
COL_BATTERY = "#2f3c4c"         # Anodized dark slate battery enclosures
COL_DISPLAY_BG = "#0e1724"      # Glass cockpit OLED display screen
COL_DISPLAY_UI = "#38c6f4"      # Telemetry bezel highlight


# ---------------------------------------------------------------------------
# Pure Math Geometry Helpers (no kernel imports!)
# ---------------------------------------------------------------------------
def oml_radius(z: float) -> float:
    """Outer mold line radius of the conical capsule hull for CHINE_Z <= z <= SHOULDER_Z."""
    return CAPSULE_MAX_R - (z - CHINE_Z) * CONE_TAN


def pv_outer_radius(z: float) -> float:
    """Outer radius of the Al-Li 2195 conical pressure vessel."""
    return oml_radius(z) - TPS_STANDOFF


def pv_inner_radius(z: float) -> float:
    """Inner habitable cabin radius at height z."""
    return oml_radius(z) - TPS_STANDOFF - PV_WALL


def hs_surface_z(r: float) -> float:
    """Z coordinate of the blunt spherical heat shield front surface at radius r."""
    return HS_SPHERE_R - math.sqrt(max(0.0, HS_SPHERE_R**2 - r**2))
