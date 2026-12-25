"""Master dimensional constants and spatial layout for StarASU-1200 (1:1 mm, +Z up).

All process vessel dimensions match sim/asu_process_model.py (1,200 TPD LOX + 280 TPD LN2).
Top of the concrete plant foundation slab is Z = 0.0 mm.
"""

# Site foundation slab (96 m x 64 m)
SITE_LENGTH_X = 96000.0
SITE_WIDTH_Y = 64000.0
SLAB_THICKNESS_Z = 800.0

# Containment curb around Zone 4 Cryogenic Storage Farm
CURB_X_MIN = 11500.0
CURB_X_MAX = 46500.0
CURB_Y_MIN = -30000.0
CURB_Y_MAX = 30000.0
CURB_WALL_W = 450.0
CURB_WALL_H = 600.0

# Robot-friendly transit lanes & ergonomics (Design-for-Humanoids)
HUMANOID_HEIGHT = 1750.0
HUMANOID_VALVE_Z = 1150.0        # Standardized ergonomic manual valve & HSI height
HUMANOID_AISLE_W = 2400.0        # Minimum clear bipedal corridor
MAIN_SPINE_Y = 0.0               # Central East-West robot highway centerline
MAIN_SPINE_W = 4000.0
RAMP_MAX_DEG = 8.0               # Maximum ramp slope (no ladders anywhere!)

# Zone 1: Air Intake & Compression Bay (NW quadrant)
Z1_FILTER_X = -40500.0
Z1_FILTER_Y = 21500.0
Z1_FILTER_DECK_Z = 900.0         # Raised service platform reached by 8-deg ramp

Z1_MAC_X = -32500.0
Z1_MAC_Y = 11500.0
Z1_BAC_X = -25800.0
Z1_BAC_Y = 11500.0
Z1_DCAC_X = -29000.0
Z1_DCAC_Y = 23500.0

# Zone 2: Front-End Purification (PPU) & CO2 Capture (North-Center-West)
Z2_PPU_X = -13500.0
Z2_PPU_BED_A_Y = 11200.0
Z2_PPU_BED_B_Y = 18200.0
Z2_PPU_VESSEL_DIA = 3800.0
Z2_PPU_VESSEL_LEN = 13500.0
Z2_PPU_VESSEL_Z = 3100.0         # Centerline elevation on steel saddles
Z2_MANIFOLD_Y = 6400.0           # Humanoid-accessible switching valve manifold
Z2_REGEN_X = -15500.0
Z2_REGEN_Y = 24800.0
Z2_CO2_SKID_X = -7800.0
Z2_CO2_SKID_Y = 24800.0

# Zone 3: Cryogenic Cold Box, Turboexpander & LOX Pump Skid (North-Center)
Z3_COLDBOX_X = 1500.0
Z3_COLDBOX_Y = 16500.0
Z3_COLDBOX_W = 5850.0
Z3_COLDBOX_D = 5850.0
Z3_COLDBOX_H = 38000.0
Z3_COLDBOX_PLINTH_H = 1000.0
Z3_HPC_DIA = 2650.0
Z3_LPC_DIA = 3450.0

Z3_EXPANDER_X = -2600.0
Z3_EXPANDER_Y = 8200.0
Z3_PUMP_SKID_X = 6200.0
Z3_PUMP_SKID_Y = 8200.0

# Zone 4: Cryogenic Storage Spheres, Subcooler & Transfer Rack (East half)
Z4_LOX_SPHERE_DIA = 17540.0      # Outer vacuum-perlite jacket (2,000 t LOX each)
Z4_LOX_SPHERE_Z = 12200.0        # Sphere center elevation
Z4_LOX_SPHERE_1_X = 23000.0
Z4_LOX_SPHERE_1_Y = 14800.0
Z4_LOX_SPHERE_2_X = 23000.0
Z4_LOX_SPHERE_2_Y = -14800.0

Z4_LN2_SPHERE_DIA = 12620.0      # Outer jacket (500 t LN2)
Z4_LN2_SPHERE_Z = 9600.0
Z4_LN2_SPHERE_X = 39500.0
Z4_LN2_SPHERE_Y = 14800.0

Z4_SUBCOOLER_X = 39200.0
Z4_SUBCOOLER_Y = -8800.0
Z4_VAPORIZER_X = 39200.0
Z4_VAPORIZER_Y = -22500.0

# Zone 5: Dry-Cooler Bank, 138/13.8 kV Substation & Grid-Forming BESS (SW quadrant)
Z5_DRYCOOLER_X = -33500.0
Z5_DRYCOOLER_Y = -22500.0
Z5_SUBSTATION_X = -38500.0
Z5_SUBSTATION_Y = -10500.0
Z5_BESS_X = -24500.0
Z5_BESS_Y = -10500.0

# Zone 6 & 7: Humanoid Bot-Bay & Air-Gapped AI Cortex / SIL-3 Bunker (South-Center)
Z6_BOTBAY_X = -6500.0
Z6_BOTBAY_Y = -17500.0
Z7_CORTEX_X = 5200.0
Z7_CORTEX_Y = -17500.0

# Overhead Cryo & Process Pipe Rack elevation (clear above humanoids & mobile carts)
PIPE_RACK_Z = 5400.0

# Consistent industrial color palette (sRGB hex)
COL_CONCRETE = "#8E9399"
COL_CONCRETE_DARK = "#5E636A"
COL_SAFETY_LANE = "#E0A82E"
COL_SPACEX_WHITE = "#EDF0F4"
COL_CRYO_SILVER = "#CBD2DA"
COL_STEEL_DARK = "#363E47"
COL_STEEL_MID = "#5A6572"
COL_COMPRESSOR_BLUE = "#2B5B84"
COL_LOX_BLUE = "#1E88E5"
COL_LN2_TEAL = "#00897B"
COL_CO2_PURPLE = "#6A4C93"
COL_HSI_ORANGE = "#F26419"       # Standardized Humanoid Service Interface highlight!
COL_SIL3_RED = "#C62828"         # Air-gapped SIL-3 safety hardware highlight
COL_AI_CYAN = "#00ACC1"          # AI compute & localization beacon highlight
COL_BOT_WHITE = "#E6EAF0"
COL_BOT_GRAPHITE = "#252A30"
COL_BOT_GOLD = "#D49B2A"
