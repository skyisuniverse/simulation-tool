"""Shared dimensions, bay coordinates, and material palettes for Tesla Megapack 3 & Megablock.

All dimensions are in millimetres, +Z up, front facade facing -Y, rear facing +Y,
length along X (left = -X, right = +X when facing the front doors).
"""

# ---------------------------------------------------------------------------
# Tesla Megapack 3 overall envelope (latest generation, ~5 MWh LFP)
# ---------------------------------------------------------------------------
LENGTH = 8500.0          # X: -4250 to +4250 (8.50 m, 334.6 in)
DEPTH = 1650.0           # Y: -825 (front) to +825 (rear) (1.65 m, 65.0 in)
HEIGHT = 2800.0          # Z: 0 (ground) to 2800 (flush roof top) (2.80 m, 110.2 in)

HALF_L = LENGTH / 2.0    # 4250.0
HALF_D = DEPTH / 2.0     # 825.0

# ---------------------------------------------------------------------------
# Vertical elevation zones (Z, mm)
# ---------------------------------------------------------------------------
SKID_H = 160.0           # Recessed built-in steel foundation skid: Z in [0, 160]
SILL_H = 100.0           # Lower white perimeter sill / base deck: Z in [160, 260]
BAY_Z_MIN = SKID_H + SILL_H  # 260.0 (interior floor top)
ROOF_Z_MIN = 2660.0      # Interior ceiling / underside of roof structure
ROOF_H = HEIGHT - ROOF_Z_MIN  # 140.0 (roof deck + flush weatherproof cap: Z in [2660, 2800])

DOOR_Z_MIN = 268.0       # 8 mm gasket clearance above sill
DOOR_Z_MAX = 2648.0      # 12 mm clearance below roof header fascia
DOOR_H = DOOR_Z_MAX - DOOR_Z_MIN  # 2380.0

# Center thermal bay upper white fascia (carries the TESLA wordmark)
THERMAL_HEADER_Z_MIN = 2500.0
THERMAL_DOOR_Z_MIN = 268.0
THERMAL_DOOR_Z_MAX = 2488.0  # 12 mm gap below TESLA header
THERMAL_DOOR_H = THERMAL_DOOR_Z_MAX - THERMAL_DOOR_Z_MIN  # 2220.0

# ---------------------------------------------------------------------------
# Depth planes (Y, mm; front = -825, rear = +825)
# ---------------------------------------------------------------------------
FRONT_Y = -HALF_D        # -825.0 (outer door & fascia plane)
REAR_Y = HALF_D          # +825.0 (outer rear wall plane)
DOOR_THICK = 48.0        # Insulated double-skin door thickness: Y in [-825, -777]
DOOR_BACK_Y = FRONT_Y + DOOR_THICK  # -777.0
GASKET_Y = -765.0        # Front face of internal bulkheads & end-wall interior jamb
REAR_WALL_THICK = 60.0   # Insulated rear structural wall: Y in [765, 825]
INTERIOR_Y_MAX = REAR_Y - REAR_WALL_THICK  # +765.0
INTERIOR_Y_MIN = GASKET_Y  # -765.0
INTERIOR_DEPTH = INTERIOR_Y_MAX - INTERIOR_Y_MIN  # 1530.0

# ---------------------------------------------------------------------------
# Horizontal bay partitioning (X, mm)
# ---------------------------------------------------------------------------
END_WALL_THICK = 70.0    # Left: [-4250, -4180], Right: [+4180, +4250]
CORNER_TRIM_W = 50.0     # Outer front corner vertical post width: [-4250, -4200], [4200, 4250]
BULKHEAD_THICK = 30.0    # Internal insulated fire-barrier bulkheads

THERMAL_BAY_HALF_W = 520.0   # Bay 4 clear opening: [-520, +520] (1040 mm)
THERMAL_DOOR_W = 512.0       # Left mesh door: [-518, -6], Right mesh door: [+6, +518]

BAY_CLEAR_W = 1190.0     # Clear internal width of each of the 6 battery/power bays
BAY_PITCH = BAY_CLEAR_W + BULKHEAD_THICK  # 1220.0 mm center-to-center
DOOR_W = 1208.0          # Exterior door width (12 mm vertical seam between doors)

# Exact internal X ranges (x_min, x_max) for all 7 bays
BAYS = {
    "bay1": (-4180.0, -2990.0),
    "bay2": (-2960.0, -1770.0),
    "bay3": (-1740.0, -550.0),
    "bay4_thermal": (-520.0, 520.0),
    "bay5": (550.0, 1740.0),
    "bay6": (1770.0, 2960.0),
    "bay7": (2990.0, 4180.0),
}

# Exact door X ranges (x_left, x_right) for the 6 battery/inverter bay doors
DOOR_X_RANGES = {
    "door1": (-4189.0, -2981.0),
    "door2": (-2969.0, -1761.0),
    "door3": (-1749.0, -541.0),
    "door5": (541.0, 1749.0),
    "door6": (1761.0, 2969.0),
    "door7": (2981.0, 4189.0),
}

# Internal bulkhead X ranges (6 bulkheads separating the 7 bays)
BULKHEAD_X_RANGES = [
    (-2990.0, -2960.0),
    (-1770.0, -1740.0),
    (-550.0, -520.0),
    (520.0, 550.0),
    (1740.0, 1770.0),
    (2960.0, 2990.0),
]

# Door hinge geometry (clear of adjacent doors and cabinet jambs)
HINGE_AXIS_Y = FRONT_Y - 6.0  # -831.0 (6 mm proud of front facade)
HINGE_X_OFFSET = 4.5          # 4.5 mm outside hinge edge of door
HINGE_Z_LEVELS = (520.0, 1458.0, 2396.0)
THERMAL_HINGE_Z_LEVELS = (520.0, 1378.0, 2236.0)

# ---------------------------------------------------------------------------
# Megablock site layout (4 x Megapack 3 + Central MV Transformer/Switchgear)
# ---------------------------------------------------------------------------
BACK_TO_BACK_GAP = 160.0       # Air & busway gap between back-to-back Megapack 3 units
TRANSFORMER_BAY_GAP = 3200.0   # Gap between left pair and right pair for MV transformer/switchgear
PAIR_CENTER_X = HALF_L + TRANSFORMER_BAY_GAP / 2.0  # 5850.0 mm

# ---------------------------------------------------------------------------
# Color palette (sRGB hex, tuned for crisp studio & shaded CAD clarity)
# ---------------------------------------------------------------------------
COLOR_WHITE_BODY = "#ECEFF3"      # Tesla Megapack cool matte-satin off-white
COLOR_WHITE_ROOF = "#E5E9EE"      # Subtle roof cap differentiation
COLOR_CHARCOAL = "#1F242B"        # Built-in steel foundation skid, latches, hinges, frames
COLOR_DARK_TRIM = "#2C323B"       # Gasket trim, recessed pockets, TESLA wordmark
COLOR_MESH = "#4A525D"            # Perforated thermal bay screen mesh
COLOR_ALUMINUM = "#C2C9D1"        # Battery module chassis & radiator fins
COLOR_MODULE_FACE = "#2B313A"     # Battery module dark faceplate
COLOR_INVERTER_FIN = "#1A1E24"    # Anodized black SiC inverter heatsinks
COLOR_HV_ORANGE = "#E85D04"       # High-voltage DC busbars & interlock connectors
COLOR_SAFETY_RED = "#C8232C"      # Fire suppression cylinders & E-Stop actuator
COLOR_COOLANT_BLUE = "#2B6CB0"    # Supply coolant accent collar
COLOR_TRANSFORMER = "#DDE2E8"     # Megablock MV transformer & radiator body
COLOR_BUSHING = "#5E483C"         # Medium-voltage ceramic/polymer insulators
COLOR_CABLE_BLACK = "#1A1D22"     # Insulated flexible bus cables
