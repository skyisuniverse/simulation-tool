"""Master parametric dimensions (1:1 real-world scale in millimetres, +Z up).

Coordinate convention:
- Ground concrete apron surface is at Z = 0.0 mm (pad extends down to Z = -600 mm).
- +X = East (material flow from West coil receiving -> Starfactory -> Mega Bays).
- +Y = North (North half = industrial production & vertical integration;
              Central strip = 25 m SPMT heavy logistics spine;
              South half = Cryo Proof Pad, AI Cortex & Humanoid Hub, Megablock Yard & Solar Farm).
"""

M = 1000.0  # 1 metre = 1000 mm

# --- Site Master Footprint ---
SITE_LENGTH_X = 380.0 * M  # X in [-190 m, +190 m]
SITE_WIDTH_Y = 260.0 * M   # Y in [-130 m, +130 m]
SITE_SLAB_THICKNESS = 0.6 * M

# --- Starship & Super Heavy Vehicle Dimensions (Block 3 / V3 nominal) ---
STARSHIP_OD = 9.0 * M               # 9.0 m outer diameter
STARSHIP_WALL = 0.14 * M            # 140 mm CAD visual shell wall (real: 3.6-4.0 mm 304L steel)
RING_HEIGHT = 1.83 * M              # 72 inch standard stainless steel coil width
BARREL_4RING_HEIGHT = 4 * RING_HEIGHT  # 7.32 m standard 4-ring barrel section
SHIP_TOTAL_HEIGHT = 52.0 * M        # 52 m Ship upper stage
SHIP_TANK_HEIGHT = 31.0 * M         # Cylindrical tank + skirt section
SHIP_NOSE_HEIGHT = 21.0 * M         # Ogive fairing nosecone
BOOSTER_TOTAL_HEIGHT = 71.0 * M     # 71 m Super Heavy Booster
HOT_STAGE_HEIGHT = 2.4 * M          # Vented hot-staging interstage ring
RAPTOR3_HEIGHT = 3.1 * M            # Raptor 3 engine overall height
RAPTOR3_NOZZLE_OD = 1.3 * M         # Raptor 3 sea-level bell exit OD

# --- Humanoid & Industrial Robotics ---
HUMANOID_HEIGHT = 1.75 * M          # Optimus-class autonomous humanoid height
WELD_ROBOT_REACH = 3.2 * M          # Heavy 6-axis industrial welding robot reach
WELD_ROBOT_BASE_H = 0.9 * M

# --- Starfactory Hall (North-West / Center) ---
STARFACTORY_X_MIN = -130.0 * M
STARFACTORY_X_MAX = 20.0 * M        # 150 m long
STARFACTORY_Y_MIN = 14.0 * M
STARFACTORY_Y_MAX = 104.0 * M       # 90 m wide
STARFACTORY_LENGTH_X = STARFACTORY_X_MAX - STARFACTORY_X_MIN  # 150 m
STARFACTORY_WIDTH_Y = STARFACTORY_Y_MAX - STARFACTORY_Y_MIN   # 90 m
STARFACTORY_HEIGHT_Z = 24.0 * M     # 24 m clear roof height (for 4-ring stacking + cranes)
STARFACTORY_CX = 0.5 * (STARFACTORY_X_MIN + STARFACTORY_X_MAX)  # -55 m
STARFACTORY_CY = 0.5 * (STARFACTORY_Y_MIN + STARFACTORY_Y_MAX)  # +59 m

# --- Twin Mega Bays (North-East) ---
# Mega Bay 1: Ship Vertical Integration Tower (82 m tall)
MEGABAY1_X_MIN = 38.0 * M
MEGABAY1_X_MAX = 96.0 * M           # 58 m wide
MEGABAY1_Y_MIN = 16.0 * M
MEGABAY1_Y_MAX = 104.0 * M          # 88 m deep
MEGABAY1_HEIGHT_Z = 82.0 * M
MEGABAY1_CX = 0.5 * (MEGABAY1_X_MIN + MEGABAY1_X_MAX)  # +67 m
MEGABAY1_CY = 0.5 * (MEGABAY1_Y_MIN + MEGABAY1_Y_MAX)  # +60 m

# Mega Bay 2: Super Heavy Booster Integration Tower (98 m tall)
MEGABAY2_X_MIN = 106.0 * M
MEGABAY2_X_MAX = 168.0 * M          # 62 m wide
MEGABAY2_Y_MIN = 16.0 * M
MEGABAY2_Y_MAX = 104.0 * M          # 88 m deep
MEGABAY2_HEIGHT_Z = 98.0 * M
MEGABAY2_CX = 0.5 * (MEGABAY2_X_MIN + MEGABAY2_X_MAX)  # +137 m
MEGABAY2_CY = 0.5 * (MEGABAY2_Y_MIN + MEGABAY2_Y_MAX)  # +60 m

# --- Central Autonomous SPMT Spine ---
SPINE_Y_MIN = -14.0 * M
SPINE_Y_MAX = 14.0 * M              # 28 m wide reinforced heavy-haul boulevard

# --- South-West: Cryo Proof Pad & AI Cortex / Humanoid Hub ---
CRYO_PAD_CX = -152.0 * M
CRYO_PAD_CY = -68.0 * M

CORTEX_CX = -82.0 * M
CORTEX_CY = -66.0 * M

# --- South-East: Tesla Megablock Energy Yard & Solar Farm ---
# Single Tesla Megablock = 4x Megapack 3 (~5 MWh each) + central MV transformer/switchgear = 20 MWh / 5 MW
MEGAPACK_L = 7.2 * M                # Length of one Megapack 3 enclosure
MEGAPACK_W = 1.65 * M               # Width of one Megapack 3 enclosure
MEGAPACK_H = 2.80 * M               # Height including top thermal unit
MEGABLOCK_GAP_X = 3.2 * M           # Central MV transformer & switchgear bay width
MEGABLOCK_GAP_Y = 2.2 * M           # Service aisle between front/back pairs
MEGABLOCK_PAD_L = 18.6 * M          # Concrete skid footprint X
MEGABLOCK_PAD_W = 6.8 * M           # Concrete skid footprint Y

MEGABLOCK_YARD_X0 = -24.0 * M
MEGABLOCK_YARD_Y0 = -114.0 * M
MEGABLOCK_COLS = 3                  # 3 columns x 6 rows = 18 Megablocks = 360 MWh / 90 MW!
MEGABLOCK_ROWS = 6
MEGABLOCK_PITCH_X = 22.0 * M
MEGABLOCK_PITCH_Y = 14.5 * M

# Main Microgrid Substation (between Megablock Yard and Solar Farm)
SUBSTATION_CX = 58.0 * M
SUBSTATION_CY = -42.0 * M

# Ground-Mounted Single-Axis Tracker Solar PV Farm (South-East Quadrant)
SOLAR_FARM_X_MIN = 72.0 * M
SOLAR_FARM_X_MAX = 180.0 * M        # 108 m E-W
SOLAR_FARM_Y_MIN = -118.0 * M
SOLAR_FARM_Y_MAX = -20.0 * M        # 98 m N-S
SOLAR_TABLE_L = 14.0 * M            # Along N-S tracker torque tube
SOLAR_TABLE_W = 4.4 * M             # 2-in-portrait bifacial module width
SOLAR_TILT_DEG = 24.0               # Tracker midday/optimal tilt angle

# --- Coil Receiving Yard (Far West) ---
COIL_YARD_CX = -158.0 * M
COIL_YARD_CY = 60.0 * M
COIL_OD = 2.1 * M
COIL_ID = 0.75 * M
COIL_W = RING_HEIGHT
