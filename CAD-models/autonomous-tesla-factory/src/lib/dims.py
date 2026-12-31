"""Single source of truth for dimensions, datums, and coordinates (all in mm, +Z up).

Campus coordinate system:
- Origin (0, 0, 0) is the SW corner of the Main Giga-Hall finished floor slab (Z = 0).
- +X runs West -> East along production flow:
    West Receiving Apron:       X = -32,000 .. 0
    Main Giga-Hall (240 m):     X = 0 .. 240,000
      Zone 1 Inbound Receiving: X = 0 .. 28,000
      Zone 2 Primary Forming & 4680 Dry-Cathode: X = 28,000 .. 92,000
      Zone 3 Paint/PVD Bypass, AS/RS & Cortex:   X = 92,000 .. 140,000
      Zone 4 Unboxed 4-Lane Assembly Matrix:     X = 140,000 .. 208,000
      Zone 5 QA Metrology & FSD Drive-Off Exit:  X = 208,000 .. 240,000
    East Outbound FSD Lot:      X = 240,000 .. 340,000
- +Y runs South -> North across parallel production bays:
    South Energy Campus:        Y = -80,000 .. -8,000
      Megablock BESS Yard:      X = 0 .. 148,000,   Y = -74,000 .. -12,000
      HV Substation & Chillers: X = 154,000 .. 240,000, Y = -74,000 .. -12,000
    Main Giga-Hall (150 m):     Y = 0 .. 150,000
    North Ground Solar Strip:   Y = 158,000 .. 204,000
- +Z runs upward from finished factory floor Z = 0.
"""

# ---------------------------------------------------------------------------
# Campus Site Envelope
# ---------------------------------------------------------------------------
SITE_X_MIN = -34_000.0
SITE_X_MAX = 344_000.0
SITE_Y_MIN = -82_000.0
SITE_Y_MAX = 208_000.0
SITE_SLAB_THICK = 600.0       # Base site ground slab Z = -800 .. -200
FLOOR_SLAB_THICK = 200.0      # Finished industrial slab Z = -200 .. 0

# ---------------------------------------------------------------------------
# Main Giga-Hall ("Giga-Cube Gen-5")
# ---------------------------------------------------------------------------
HALL_LEN_X = 240_000.0        # 240 m
HALL_WID_Y = 150_000.0        # 150 m
HALL_CLEAR_Z = 16_000.0       # 16 m clear interior height below roof trusses
TRUSS_DEPTH = 1_800.0         # Roof steel truss depth (Z = 16,000 .. 17,800)
ROOF_DECK_THICK = 300.0       # Insulated composite roof deck (Z = 17,800 .. 18,100)
ROOF_TOP_Z = HALL_CLEAR_Z + TRUSS_DEPTH + ROOF_DECK_THICK  # 18,100 mm
PARAPET_HEIGHT = 1_100.0      # Architectural parapet above roof deck
WALL_THICK = 350.0
COL_SIZE = 700.0              # Structural steel H/box columns (700 x 700 mm)
COL_BAY_X = 24_000.0          # 10 structural bays along X (0..240m)
COL_BAY_Y = 25_000.0          # 6 structural bays along Y (0..150m)

# Production Zone X-boundaries inside Main Hall
ZONE_INBOUND_X = (0.0, 28_000.0)
ZONE_PRIMARY_X = (28_000.0, 92_000.0)
ZONE_BUFFER_X = (92_000.0, 140_000.0)
ZONE_UNBOXED_X = (140_000.0, 208_000.0)
ZONE_QA_EXIT_X = (208_000.0, 240_000.0)

# Unboxed 4-lane centerlines (Y coordinates)
# Spaced cleanly inside Y = 0..150 m avoiding column lines (0, 25, 50, 75, 100, 125, 150 m)
LANE_Y_CYBERCAB = 12_500.0
LANE_Y_MODEL_Y = 37_500.0
LANE_Y_MODEL_S = 87_500.0
LANE_Y_CYBERTRUCK = 137_500.0
# Central AMR Spine Highway runs along Y = 62,500 and Y = 112,500
AMR_HIGHWAY_Y = (62_500.0, 112_500.0)

# ---------------------------------------------------------------------------
# True 1:1 Tesla Vehicle Dimensions (mm)
# ---------------------------------------------------------------------------
CYBERCAB = {
    "length": 4_475.0,
    "width": 1_754.0,
    "height": 1_408.0,
    "wheelbase": 2_720.0,
    "wheel_d": 660.0,
    "wheel_w": 225.0,
    "clearance": 145.0,
}

MODEL_Y = {
    "length": 4_790.0,
    "width": 1_920.0,
    "height": 1_624.0,
    "wheelbase": 2_890.0,
    "wheel_d": 710.0,
    "wheel_w": 255.0,
    "clearance": 167.0,
}

MODEL_S = {
    "length": 5_021.0,
    "width": 1_987.0,
    "height": 1_430.0,
    "wheelbase": 2_960.0,
    "wheel_d": 700.0,
    "wheel_w": 265.0,
    "clearance": 140.0,
}

CYBERTRUCK = {
    "length": 5_683.0,
    "width": 2_032.0,
    "height": 1_794.0,
    "wheelbase": 3_635.0,
    "wheel_d": 885.0,
    "wheel_w": 285.0,
    "clearance": 280.0,
}

# ---------------------------------------------------------------------------
# Robotics Dimensions (mm)
# ---------------------------------------------------------------------------
OPTIMUS_HEIGHT = 1_730.0
OPTIMUS_SHOULDER_W = 460.0

AMR_LEN = 5_800.0             # Universal Unboxed Carrier (fits Cybercab up to Cybertruck)
AMR_WID = 2_400.0
AMR_HEIGHT = 420.0            # Low-profile heavy swerve-drive platform

ROBOT_ARM_BASE_D = 1_100.0
ROBOT_ARM_PEDESTAL_H = 850.0
ROBOT_ARM_REACH = 3_400.0

# ---------------------------------------------------------------------------
# Tesla Megapack 3 & Megablock Dimensions (mm)
# ---------------------------------------------------------------------------
MEGAPACK3_LEN = 8_100.0       # 8.1 m (5 MWh LFP, 2.5 MW)
MEGAPACK3_WID = 1_600.0       # 1.6 m
MEGAPACK3_HGT = 2_800.0       # 2.8 m
MEGAPACK3_GAP_Y = 900.0       # Service/airflow spacing between paired units
MEGAPACK3_GAP_X = 3_200.0     # Central spine gap for MV transformer + switchgear

MEGABLOCK_PAD_LEN = 20_600.0  # 2 x 8.1m + 3.2m center + margins
MEGABLOCK_PAD_WID = 5_600.0   # 2 x 1.6m + 0.9m gap + margins
MEGABLOCK_PAD_HGT = 350.0     # Reinforced concrete skid plinth

# ---------------------------------------------------------------------------
# Energy Yard & Solar Geometry (mm)
# ---------------------------------------------------------------------------
SOLAR_PANEL_LEN = 2_280.0     # Commercial 650W N-type bifacial module
SOLAR_PANEL_WID = 1_134.0
SOLAR_PANEL_THK = 45.0

CARPORT_CLEAR_Z = 4_200.0     # Clearance for Cybertruck & automated delivery carriers
CARPORT_CANOPY_Z = 4_800.0
