"""Shared engineering dimensions, station coordinates, and visual/material palette
for the SpaceX Starship Power Management System (Super Heavy Booster + Upper Stage Ship).

Coordinate system:
- Units: millimetres (mm), +Z up, 1:1 full vehicle scale.
- Vehicle centerline along X=0, Y=0.
- Angle convention (standard polar in XY plane):
    0 deg   = +X (Starboard)
    90 deg  = +Y (Leeward / Dorsal intact hull & primary cable raceways)
    180 deg = -X (Port)
    270 deg = -Y (Windward / Front 150-deg cutaway viewing window)
"""

import math

# ---------------------------------------------------------------------------
# Vehicle Envelope Dimensions (Block 2 / Block 3 Starship, 1:1 scale in mm)
# ---------------------------------------------------------------------------
VEHICLE_DIAMETER = 9000.0
R_OUTER = VEHICLE_DIAMETER / 2.0  # 4500.0 mm
HULL_THICKNESS = 45.0             # Solid cutaway wall thickness for crisp B-rep & visibility
R_HULL_IN = R_OUTER - HULL_THICKNESS  # 4455.0 mm

# Circumferential structural ring frames
RING_DEPTH = 115.0
RING_HEIGHT = 110.0
R_RING_IN = R_HULL_IN - RING_DEPTH    # 4340.0 mm

# Propellant tank shell envelope (leaves 290 mm radial utility chase for vertical raceways)
R_TANK_OUT = 4050.0
TANK_THICKNESS = 45.0
R_TANK_IN = R_TANK_OUT - TANK_THICKNESS  # 4005.0 mm

# Vertical Armored Power & Data Raceways radial band: R = 4110..4310 (60 mm clear of tank, 30 mm clear of rings)
R_RACEWAY_CENTER = 4210.0
RACEWAY_ANGLES_DEG = (70.0, 110.0)  # Starboard-Leeward & Port-Leeward

# Cutaway arc: 210 deg intact hull centered on +Y (90 deg), leaving 150 deg open window facing -Y / iso
CUTAWAY_START_DEG = -15.0
CUTAWAY_SPAN_DEG = 210.0  # spans -15 deg to +195 deg

# ---------------------------------------------------------------------------
# Stage 1: Super Heavy Booster Stations (Z = 0 .. 71,000 mm)
# ---------------------------------------------------------------------------
BOOSTER_HEIGHT = 71000.0
BOOSTER_SKIRT_TOP_Z = 6500.0
BOOSTER_THRUST_PUCK_Z = 2200.0
BOOSTER_THRUST_PUCK_T = 260.0
BOOSTER_AFT_DECK_Z = 3600.0
BOOSTER_AFT_DECK_T = 160.0
BOOSTER_AFT_UPPER_SHELF_Z = 5150.0

BOOSTER_LOX_BOT_Z = 6800.0
BOOSTER_LOX_TOP_Z = 35200.0
BOOSTER_CH4_BOT_Z = 35800.0
BOOSTER_CH4_TOP_Z = 61200.0
BOOSTER_DOWNCOMER_R = 480.0

BOOSTER_FWD_DECK_Z = 62000.0
BOOSTER_FWD_DECK_T = 180.0
BOOSTER_FWD_UPPER_SHELF_Z = 63900.0
BOOSTER_GRIDFIN_DECK_Z = 65500.0
BOOSTER_GRIDFIN_DECK_T = 180.0
BOOSTER_GRIDFIN_AXIS_Z = 66850.0
BOOSTER_HOTSTAGE_BOT_Z = 69000.0
BOOSTER_HOTSTAGE_TOP_Z = 71000.0

# 4 grid fins angled clear of the central -Y cutaway aperture
GRIDFIN_ANGLES_DEG = (35.0, 145.0, 215.0, 325.0)

# ---------------------------------------------------------------------------
# Stage 2: Starship Upper Stage (Ship) Local Stations (Z_ship = 0 .. 52,000 mm)
# ---------------------------------------------------------------------------
SHIP_HEIGHT = 52000.0
SHIP_SKIRT_TOP_Z = 6800.0
SHIP_THRUST_PUCK_Z = 2600.0
SHIP_THRUST_PUCK_T = 240.0
SHIP_AFT_DECK_Z = 3200.0
SHIP_AFT_DECK_T = 160.0

SHIP_LOX_BOT_Z = 7100.0
SHIP_LOX_TOP_Z = 19600.0
SHIP_CH4_BOT_Z = 20200.0
SHIP_CH4_TOP_Z = 31600.0

SHIP_PAYLOAD_DECK_Z = 32400.0
SHIP_PAYLOAD_DECK_T = 180.0
SHIP_MEZZANINE_DECK_Z = 34900.0
SHIP_MEZZANINE_DECK_T = 140.0

# Tangent ogive nosecone starts at Z_ship = 35,000 and ends with a spherical cap at Z_ship = 52,000
SHIP_OGIVE_START_Z = 35000.0
SHIP_OGIVE_LENGTH = SHIP_HEIGHT - SHIP_OGIVE_START_Z  # 17,000 mm
SHIP_NOSE_CAP_R = 450.0
# Tangent ogive circle radius: rho = (R^2 + L^2) / (2*R)
SHIP_OGIVE_RHO = (R_OUTER**2 + SHIP_OGIVE_LENGTH**2) / (2.0 * R_OUTER)

SHIP_FWD_FLAP_DECK_Z = 42200.0
SHIP_FWD_FLAP_DECK_T = 160.0
SHIP_FWD_FLAP_AXIS_Z = 43300.0
SHIP_HEADER_TANK_CENTER_Z = 47800.0
SHIP_HEADER_TANK_R = 1220.0

# ---------------------------------------------------------------------------
# Color Palette (sRGB hex, coded by Voltage Domain & Aerospace Subsystem)
# ---------------------------------------------------------------------------
# 800V High-Voltage DC Domain
COLOR_HV_ORANGE = "#E85D04"       # 800V DC busbars, HV armored conduits, HV port bezels
COLOR_HV_HOUSING = "#2B3038"      # HV battery / contactor anodized charcoal-titanium housing
COLOR_HV_LID = "#3D4652"          # BMS top inspection cover & stiffener ribs

# 48V Low-Voltage Avionics Domain
COLOR_LV_BLUE = "#1E88E5"         # 48V DC busbars, LV conduits, DC-DC output headers
COLOR_LV_HOUSING = "#36454F"      # PDU / DC-DC dark slate machined chassis

# Data, Telemetry & Flight Computers
COLOR_DATA_YELLOW = "#F4B400"     # Triple-redundant Ethernet/data harness & telemetry trunks
COLOR_AVIONICS_BODY = "#455A64"   # TMR Flight computer rack & Starlink chassis
COLOR_AVIONICS_FACE = "#607D8B"   # Front bezel / connector faceplates

# Electromechanical Actuators (Grid Fins, Aero Flaps, ETVC)
COLOR_ACTUATOR_BODY = "#4A5568"   # Gearbox / structural actuator housing
COLOR_MOTOR_STATOR = "#2D3748"    # 800V PM traction motor ribbed stator barrel
COLOR_MOTOR_COPPER = "#C87533"    # Copper stator endbell / high-current bus lug accents
COLOR_TITANIUM = "#8E9AAF"        # Grid fins, torsion shafts, titanium hot-stage blast shield

# Thermal Management (Cold Plates & Coolant Manifolds)
COLOR_THERMAL_TEAL = "#0097A7"    # Liquid cooling manifold & cold-plate accents
COLOR_HEATSINK_ALU = "#BCC6D0"    # Machined 6061-T6 aluminum cooling fins & mounting brackets

# Vehicle Structural Context
COLOR_HULL_STEEL = "#C7CFD6"      # 304L stainless steel outer skin
COLOR_RING_FRAME = "#9AA5B1"      # Internal circumferential structural ring frames & decks
COLOR_TPS_TILE = "#1E2228"        # Black hexagonal ceramic thermal protection tiles
COLOR_LOX_TANK = "#7BAFD4"        # Cryogenic LOX tank shell context
COLOR_CH4_TANK = "#C89F7B"        # Cryogenic CH4 tank shell context
COLOR_ENGINE_BELL = "#525B66"     # Raptor 3 engine nozzle & powerhead
COLOR_SOLAR_CELL = "#1A2E5A"      # Deep photovoltaic blue for orbital solar array wings
COLOR_STATUS_GREEN = "#2ECC71"    # Solid-state contactor healthy / telemetry LED accents


def ogive_radius(z_ship: float, offset: float = 0.0) -> float:
    """Return outer (or offset-inward) radius of the Ship tangent ogive at local Z_ship."""
    if z_ship <= SHIP_OGIVE_START_Z:
        return R_OUTER - offset
    h = z_ship - SHIP_OGIVE_START_Z
    if h >= SHIP_OGIVE_LENGTH:
        return 0.0
    rho = SHIP_OGIVE_RHO
    val = rho * rho - h * h
    r = math.sqrt(max(val, 0.0)) - (rho - R_OUTER)
    return max(r - offset, 0.0)


def polar_xy(radius: float, angle_deg: float) -> tuple[float, float]:
    """Convert polar (radius, angle_deg) to Cartesian (x, y)."""
    rad = math.radians(angle_deg)
    return (radius * math.cos(rad), radius * math.sin(rad))
