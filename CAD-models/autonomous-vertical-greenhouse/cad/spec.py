"""Shared architectural dimensions, coordinates, and material helpers for HELIOS-V600.

All units are in millimetres (mm), +Z up, Z=0 at top of cleanroom concrete floor slab.
Coordinate system:
  X in [-15000, +15000]  -> 30.0 m facility length (West to East: Zone 0 -> A -> B -> C)
  Y in [-10000, +10000]  -> 20.0 m facility width  (South to North: 5 rows, 4 aisles)
  Z in [0, 8000]         -> 8.0 m ridge height (6.2 m eave height)
"""

# Facility overall dimensions (mm)
FACILITY_LENGTH_X = 30000.0
FACILITY_WIDTH_Y = 20000.0
HALF_X = FACILITY_LENGTH_X / 2.0  # 15000
HALF_Y = FACILITY_WIDTH_Y / 2.0   # 10000

EAVE_HEIGHT_Z = 6200.0
RIDGE_HEIGHT_Z = 8000.0
SLAB_THICKNESS = 300.0
SLAB_OVERHANG = 400.0

# Zone X boundaries (mm) -> total 30,000 mm (600 m^2)
# Zone 0: Headhouse, Fertigation, AI Compute & Robot Dock  (5.5 m = 110 m^2)
# Zone A: Leafy Greens & Herbs — Aeroponic Vertical Towers (8.0 m = 160 m^2)
# Zone B: Everbearing Strawberries — 5-Tier NFT Racks      (8.0 m = 160 m^2)
# Zone C: Dwarf Fruiting Vine Crops — High-Wire Drip       (8.5 m = 170 m^2)
X_Z0_START = -15000.0
X_Z0_END = -9500.0
X_ZA_START = -9500.0
X_ZA_END = -1500.0
X_ZB_START = -1500.0
X_ZB_END = 6500.0
X_ZC_START = 6500.0
X_ZC_END = 15000.0

PARTITION_XS = (X_Z0_END, X_ZA_END, X_ZB_END)
COLUMN_XS = (-15000.0, -9500.0, -5500.0, -1500.0, 2500.0, 6500.0, 10750.0, 15000.0)

# Row & aisle Y coordinates (mm)
# 5 rows x 1,500 mm wide + 4 interior aisles x 2,300 mm clear + 2 perimeter corridors x 1,650 mm
Y_ROWS = (-7600.0, -3800.0, 0.0, 3800.0, 7600.0)
Y_AISLES = (-5700.0, -1900.0, 1900.0, 5700.0)
RACK_WIDTH_Y = 1500.0
AISLE_CLEAR_Y = 2300.0

# Lift track & overhead stabilizer rail coordinates
LIFT_TRACK_HALF_GAUGE = 420.0
LIFT_TRACK_HEIGHT = 25.0
OVERHEAD_RAIL_Z = 5880.0
PORTAL_OPENING_WIDTH = 1900.0
PORTAL_OPENING_HEIGHT = 4800.0

# Structural member sizes
PERIM_COL_SIZE = 200.0
VALLEY_COL_SIZE = 180.0
RAFTER_W = 140.0
RAFTER_H = 180.0
TIE_BEAM_H = 150.0

# Consistent visual color palette (sRGB hex)
COL_CONCRETE = "#D5D9DE"
COL_EPOXY_FLOOR = "#E4E8EC"
COL_STEEL_DARK = "#2B3440"
COL_ALUM_FRAME = "#B8C2CC"
COL_ALUM_LIGHT = "#D8DFE6"
COL_GLASS = "#C8E4F0"
COL_ETFE = "#DDF0FA"
COL_PV_SOLAR = "#1B2A4A"
COL_PARTITION = "#B8DCE8"
COL_WHITE_FOOD = "#F3F6F8"
COL_STAINLESS = "#C5CCD4"
COL_TANK_BLUE = "#3B7A9E"
COL_TANK_TEAL = "#2A8F85"
COL_AI_RACK = "#1D242E"
COL_CYAN_ACCENT = "#00D4C8"
COL_LED_SPECTRUM = "#F2A8D8"
COL_LED_WARM = "#FFE5C2"
COL_LED_CYAN = "#88E8FF"
COL_LEAF_FRESH = "#4CAF50"
COL_LEAF_DEEP = "#2E7D32"
COL_LEAF_LIME = "#7CB342"
COL_STRAWBERRY = "#E53935"
COL_TOMATO = "#D32F2F"
COL_PEPPER = "#FBC02D"
COL_COCO_SLAB = "#795548"
COL_ROBOT_WHITE = "#F5F7FA"
COL_ROBOT_TEAL = "#1F9D8B"
COL_ROBOT_VISOR = "#111822"
COL_ROBOT_JOINT = "#394656"
COL_LIFT_YELLOW = "#E6A817"
COL_LIFT_SLATE = "#364152"
COL_TOTE_GREEN = "#2E8B57"


def apply_look(shape, label, color, material=None):
    """Assign label, optional material, and explicit hex color cleanly."""
    shape.label = label
    if material is not None:
        shape.material = material
    shape.color = color
    return shape
