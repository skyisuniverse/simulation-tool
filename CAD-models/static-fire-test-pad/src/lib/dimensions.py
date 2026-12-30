"""Shared dimensional datum and coordinate layout for the Starship Universal Static Fire Test Pad.

All dimensions are in millimetres (1:1 scale), +Z up, +Y primary exhaust direction.
Ground pad deck surface is Z = 0.0.
"""

import math

# =============================================================================
# 1. OVERALL SITE & FOUNDATION DATUMS
# =============================================================================
PAD_X_MIN = -34000.0
PAD_X_MAX = 32000.0
PAD_Y_MIN = -28000.0
PAD_Y_MAX = 30000.0

PAD_DECK_Z = 0.0
PAD_SLAB_THICKNESS = 2000.0
PAD_FOUNDATION_Z = -8500.0

# Main Vehicle Flame Trench (centered at X = 0, exhaust toward +Y)
MAIN_TRENCH_HALF_W = 6000.0          # 12.0 m clear channel under stand
MAIN_TRENCH_FLARE_HALF_W = 8000.0    # 16.0 m flared exit at Y = +30 m
MAIN_TRENCH_Y_BACK = -7500.0
MAIN_TRENCH_Y_FLARE_START = 14000.0
MAIN_TRENCH_Y_EXIT = PAD_Y_MAX
MAIN_TRENCH_FLOOR_Z = -6500.0        # 6.5 m deep below pad deck
MAIN_PIER_OUTER_X = 9600.0           # 3.6 m thick concrete side piers
MAIN_TRENCH_WALL_H = 2500.0          # Flared wing wall height above deck
MAIN_LEG_PLINTH_H = 400.0            # Raised concrete anchor plinths at Z=0..400

# Secondary Vertical Raptor Bay Flame Trench (centered at X = -21,000)
RAPTOR_BAY_X = -21000.0
RAPTOR_BAY_Y = 0.0
RAPTOR_TRENCH_HALF_W = 2500.0        # 5.0 m clear channel
RAPTOR_TRENCH_FLARE_HALF_W = 3200.0  # 6.4 m flared exit
RAPTOR_TRENCH_Y_BACK = -4200.0
RAPTOR_TRENCH_Y_FLARE_START = 16000.0
RAPTOR_TRENCH_FLOOR_Z = -4000.0      # 4.0 m deep below pad deck
RAPTOR_PIER_WIDTH = 2000.0           # Side piers from ±2500 to ±4500 local X

# Acoustic Isolation Wall between Raptor Bay and Main Stand
ISO_WALL_X_CENTER = -15200.0
ISO_WALL_THICKNESS = 1400.0
ISO_WALL_Y_START = -11500.0
ISO_WALL_Y_END = 22000.0
ISO_WALL_HEIGHT = 5500.0

# Main South Cryogenic Blast Wall (protects South tank farms)
BLAST_WALL_Y_FRONT = -11500.0
BLAST_WALL_THICKNESS = 1500.0        # Spans Y = -13,000 to -11,500
BLAST_WALL_Y_BACK = BLAST_WALL_Y_FRONT - BLAST_WALL_THICKNESS
BLAST_WALL_HEIGHT = 6500.0
BLAST_WALL_X_MIN = -32000.0
BLAST_WALL_X_MAX = 30000.0

# Pipe pass-through portals in South Blast Wall (center X, width, height)
BLAST_PORTAL_CRYO_MAIN = (12200.0, 2600.0, 3200.0)
BLAST_PORTAL_CRYO_RAPTOR = (-21000.0, 2200.0, 2800.0)
BLAST_PORTAL_DELUGE_EAST = (17500.0, 3600.0, 3200.0)

# =============================================================================
# 2. MAIN FLAME DEFLECTOR (WATER-COOLED STEEL J-BUCKET & SHOWERHEAD)
# =============================================================================
DEFLECTOR_WIDTH = 11500.0            # 250 mm clearance each side inside 12 m trench
DEFLECTOR_ARC_Y_CENTER = 2200.0      # Center of cylindrical deflection arc
DEFLECTOR_ARC_Z_CENTER = 1500.0
DEFLECTOR_ARC_RADIUS = 8000.0        # Bottom tangent: Y=+2200, Z=-6500
DEFLECTOR_THICKNESS = 360.0          # Twin-plate water-cooled steel sandwich
DEFLECTOR_Y_BACK = -5600.0           # Top rear lip at Z = -278 mm
DEFLECTOR_RUNOUT_Y_END = 16500.0     # Flat showerhead blast deck runout

# Secondary Raptor Bay Flame Deflector
RAPTOR_DEFLECTOR_WIDTH = 4600.0      # 200 mm clearance each side inside 5 m trench
RAPTOR_DEFLECTOR_ARC_Y_CENTER = 1600.0
RAPTOR_DEFLECTOR_ARC_Z_CENTER = 200.0
RAPTOR_DEFLECTOR_ARC_RADIUS = 4200.0  # Bottom tangent: Y=+1600, Z=-4000
RAPTOR_DEFLECTOR_THICKNESS = 240.0
RAPTOR_DEFLECTOR_Y_BACK = -2500.0
RAPTOR_DEFLECTOR_RUNOUT_Y_END = 10500.0

# =============================================================================
# 3. MAIN UNIVERSAL TEST MOUNT & ARTICULATED HOLD-DOWN CLAMPS
# =============================================================================
MOUNT_RING_Z_BOT = 9500.0            # Underside of main structural box-ring
MOUNT_RING_HEIGHT = 3000.0           # 3.0 m deep octagonal/12-sided steel ring
MOUNT_RING_Z_TOP = MOUNT_RING_Z_BOT + MOUNT_RING_HEIGHT  # 12,500 mm
MOUNT_BORE_RADIUS = 4600.0           # 9.2 m clear bore for 33 Raptor plumes
MOUNT_OUTER_RADIUS = 7600.0          # 15.2 m outer deck diameter
MOUNT_CATWALK_RADIUS = 8400.0        # Perimeter walkway outer radius

# 6 Battered Heavy Steel Support Legs (3 West on X=-7800, 3 East on X=+7800)
# Each tuple: (foot_x, foot_y, top_x, top_y)
MOUNT_LEG_COORDS = [
    (-7800.0, -5200.0, -4500.0, -4800.0),
    (-7800.0,     0.0, -6400.0,     0.0),
    (-7800.0,  5200.0, -4500.0,  4800.0),
    ( 7800.0, -5200.0,  4500.0, -4800.0),
    ( 7800.0,     0.0,  6400.0,     0.0),
    ( 7800.0,  5200.0,  4500.0,  4800.0),
]
MOUNT_LEG_RADIUS = 760.0             # 1.52 m OD heavy concrete-filled steel columns

# 20 Hold-Down Clamp Assemblies around Main Test Ring
CLAMP_COUNT = 20
CLAMP_HINGE_RADIUS = 5100.0
CLAMP_HINGE_Z = MOUNT_RING_Z_TOP + 620.0   # 13,120 mm
CLAMP_TIP_CLAMPED_R = 4450.0               # Reaches inside R=4500 skirt lug ring
CLAMP_RETRACT_ANGLE = 42.0                 # Degrees rotated outward when open

# Modular Ship / Multi-Raptor Universal Adapter Ring (mounts on top of Main Ring)
SHIP_ADAPTER_Z_BOT = MOUNT_RING_Z_TOP      # 12,500 mm
SHIP_ADAPTER_HEIGHT = 2700.0
SHIP_ADAPTER_Z_TOP = SHIP_ADAPTER_Z_BOT + SHIP_ADAPTER_HEIGHT  # 15,200 mm
SHIP_ADAPTER_CLAMP_COUNT = 6

# =============================================================================
# 4. UMBILICAL & SERVICE TOWER + ARTICULATED QD SWING ARMS
# =============================================================================
TOWER_X = 13200.0                    # Center X (footprint X=10,200..16,200)
TOWER_Y = 0.0                        # Center Y (footprint Y=-3,000..+3,000)
TOWER_WIDTH_X = 6000.0
TOWER_WIDTH_Y = 6000.0
TOWER_HEIGHT = 36000.0               # 36 m steel lattice tower
TOWER_LEVELS = 6                     # 6 m per level
TOWER_COL_SIZE = 650.0               # Heavy square welded corner columns

# Booster Quick Disconnect (BQD) Swing Arm
BQD_HINGE_X = TOWER_X - TOWER_WIDTH_X / 2.0  # 10,200 mm (West face of tower)
BQD_HINGE_Y = -1400.0
BQD_HINGE_Z = 15800.0                # Mates at Z=15.8 m on Booster aft skirt
BQD_ARM_LENGTH = 5200.0              # Reaches from X=10,200 to X=5,000 (coupler at 4,550)
BQD_RETRACT_ANGLE = 72.0             # Swings cleanly toward -Y (protected side)

# Upper Ship Quick Disconnect (SQD) Swing Arm
SQD_HINGE_X = BQD_HINGE_X
SQD_HINGE_Y = -1400.0
SQD_HINGE_Z = 21800.0                # Mates at Z=21.8 m on Ship aft section
SQD_ARM_LENGTH = 5200.0
SQD_RETRACT_ANGLE = 72.0

# =============================================================================
# 5. DEDICATED VERTICAL SINGLE/MULTI-RAPTOR TEST BAY (WEST SIDE)
# =============================================================================
RAPTOR_STAND_DECK_Z = 11000.0        # Engine thrust deck height
RAPTOR_STAND_TOP_Z = 26000.0         # Run-tank gantry top height
RAPTOR_STAND_BORE_R = 1650.0         # 3.3 m clear bore for single or 3-Raptor cluster
RAPTOR_STAND_LEG_DX = 3500.0         # Feet at X = -21000 ± 3500 (-24,500 & -17,500)
RAPTOR_STAND_LEG_DY = 3200.0         # Feet at Y = ±3200
RAPTOR_HOIST_Z = 25200.0             # Overhead gantry monorail elevation
RAPTOR_HOIST_TRAVEL = (-4800.0, 2200.0)  # Local Y travel from loading zone into bay

# =============================================================================
# 6. CRYOGENIC TANK FARM (SOUTH PROTECTED ZONE, Y < -13,000)
# =============================================================================
# Vertical LOX Silo Tanks (West-South)
LOX_TANK_RADIUS = 1850.0             # 3.7 m OD
LOX_TANK_HEIGHT = 15500.0
LOX_TANK_POSITIONS = [
    (-26500.0, -21500.0),
    (-21500.0, -21500.0),
    (-16500.0, -21500.0),
    (-11500.0, -21500.0),
]

# Horizontal LCH4 Bullet Tanks (Center-South)
LCH4_TANK_RADIUS = 1550.0            # 3.1 m OD
LCH4_TANK_CYL_LEN = 11000.0          # Total ~14.1 m with hemispherical domes
LCH4_TANK_POSITIONS = [
    (-2500.0, -17200.0),
    (-2500.0, -22200.0),
    ( 7500.0, -17200.0),
    ( 7500.0, -22200.0),
]

# =============================================================================
# 7. WATER DELUGE TANK FARM (EAST-SOUTH PROTECTED ZONE)
# =============================================================================
DELUGE_TANK_RADIUS = 1400.0          # 2.8 m OD pressurized water bullets
DELUGE_TANK_CYL_LEN = 10000.0        # Total ~12.8 m
DELUGE_TANK_Y = -20500.0
DELUGE_TANK_XS = [16500.0, 20000.0, 23500.0, 27000.0]  # 4 parallel lower + 2 upper = 6 tanks
GN2_SPHERE_RADIUS = 1450.0           # 2.9 m OD high-pressure GN2 spheres
GN2_SPHERE_POSITIONS = [
    (16500.0, -25800.0),
    (20500.0, -25800.0),
    (24500.0, -25800.0),
    (28500.0, -25800.0),
]

# =============================================================================
# 8. SITE STRUCTURES (DAQ BUNKER, LIGHTNING TOWERS, FLARE STACK)
# =============================================================================
BUNKER_X = 23500.0
BUNKER_Y = -4200.0
BUNKER_SIZE_X = 8500.0
BUNKER_SIZE_Y = 7000.0
BUNKER_HEIGHT = 4000.0

FLARE_X = -31000.0
FLARE_Y = -24500.0
FLARE_HEIGHT = 18000.0

LIGHTNING_TOWER_POSITIONS = [
    (-31000.0,  22000.0),
    ( 29000.0,  22000.0),
    (-31000.0, -10000.0),
    ( 29000.0, -10000.0),
]
LIGHTNING_TOWER_HEIGHT = 38000.0

# =============================================================================
# 9. VEHICLE & ENGINE REFERENCE DIMENSIONS
# =============================================================================
VEHICLE_RADIUS = 4500.0              # 9.0 m Starship / Super Heavy OD
BOOSTER_SEAT_Z = MOUNT_RING_Z_TOP + 350.0     # Base skirt sits at Z = 12,850 mm
SHIP_SEAT_Z = SHIP_ADAPTER_Z_TOP + 200.0      # Ship skirt sits at Z = 15,400 mm

RAPTOR_SL_EXIT_R = 650.0             # 1.3 m exit diameter
RAPTOR_SL_HEIGHT = 3100.0
RAPTOR_VAC_EXIT_R = 1150.0           # 2.3 m exit diameter
RAPTOR_VAC_HEIGHT = 4600.0
