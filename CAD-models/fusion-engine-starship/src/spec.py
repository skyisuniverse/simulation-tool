"""Master parametric specification and datum table for the HELIOS-F3 Fusion Engine.

Target Vehicle:
    SpaceX Starship Block 3 (V3) Upper Stage (9,000 mm OD stainless hull,
    Raptor 3 clean-bay thrust architecture).

Architecture:
    Aneutronic D-He3 Field-Reversed Configuration Direct Fusion Drive (FRC-DFD)
    mounted coaxially on the Starship V3 central thrust puck, leaving perimeter
    clearance for 3x Sea-Level Raptor 3 landing engines (hybrid deep-space
    Starship variant) and 3x articulated waste-heat rejection radiator wings.

Coordinate Convention:
    - Units: millimetres (mm)
    - +Z: Forward (toward Starship propellant tanks and nose)
    - Z = 0: Aft magnetic nozzle exit plane
    - +X / +Y: Radial horizontal plane
"""

import math

# =============================================================================
# 1. VEHICLE ENVELOPE (STARSHIP BLOCK 3 / V3)
# =============================================================================
STARSHIP_OD = 9000.0
STARSHIP_WALL = 8.0              # 304L skin + local aft reinforcement thickness
STARSHIP_INNER_R = STARSHIP_OD / 2.0 - 45.0   # Clear inside ring frames (4,455 mm)
STARSHIP_SKIRT_Z_BOT = 0.0       # Flush with Helios-F3 magnetic nozzle exit plane
STARSHIP_SKIRT_Z_TOP = 6400.0    # Above aft dome tangent weld
STARSHIP_THRUST_BULKHEAD_Z = 5400.0  # Forward mounting plane of Helios-F3

# Perimeter Sea-Level Raptor 3 landing engines (3x at 60, 180, 300 deg)
RAPTOR3_ANGLES_DEG = (60.0, 180.0, 300.0)
RAPTOR3_PITCH_R = 3420.0
RAPTOR3_NOZZLE_OD = 1300.0
RAPTOR3_HEIGHT = 3100.0
RAPTOR3_Z_TOP = 5050.0           # Mounted to outer conical thrust structure
RAPTOR3_Z_BOT = RAPTOR3_Z_TOP - RAPTOR3_HEIGHT

# =============================================================================
# 2. AXIAL STATIONS (HELIOS-F3 ENGINE, Z = 0 TO 5,400 mm)
# =============================================================================
ENGINE_TOTAL_HEIGHT = 5400.0

# Station 7: Starship Block 3 Thrust-Puck Adapter & Forward Interface
Z_MOUNT_TOP = 5400.0
Z_MOUNT_FLANGE_BOT = 5320.0      # 80 mm thick titanium mounting ring
Z_TRANSITION_TOP = 4760.0        # Bottom of conical load skirt
Z_TRANSITION_BOT = 4700.0        # 60 mm thick main transition ring

MOUNT_FLANGE_R_IN = 1440.0
MOUNT_FLANGE_R_OUT = 1850.0      # 3,700 mm OD Starship thrust-puck bolt flange
MOUNT_BOLT_CIRCLE_R = 1755.0
MOUNT_BOLT_COUNT = 36
MOUNT_BOLT_HOLE_D = 38.0         # M36 clearance holes

TRANSITION_RING_R_IN = 1180.0
TRANSITION_RING_R_OUT = 1620.0   # Carries 6 primary axial load columns at R=1,520

# Station 6: Multi-Layer Neutron & Bremsstrahlung Shadow Shield
Z_SHIELD_TOP = 4700.0            # Direct contact with Z_TRANSITION_BOT
Z_SHIELD_TI_BOT = 4620.0         # 80 mm Titanium backing & structural plate
Z_SHIELD_MOD_BOT = 4440.0        # 180 mm B4C / LiH neutron moderator disc
Z_SHIELD_W_BOT = 4340.0          # 100 mm Tungsten-alloy gamma/X-ray attenuator

SHIELD_TI_R = 1420.0
SHIELD_MOD_R = 1380.0
SHIELD_W_R = 1340.0
SHIELD_CORE_BORE_R = 230.0       # Stepped central feedthrough core

# Station 5: Power Conversion, RF PPU & Cryocooler Deck
Z_POWER_TOP_RING_TOP = 4340.0    # Direct contact with Z_SHIELD_W_BOT
Z_POWER_TOP_RING_BOT = 4280.0    # 60 mm upper equipment bulkhead ring
Z_POWER_BOT_RING_TOP = 3400.0    # 60 mm lower equipment bulkhead ring
Z_POWER_BOT_RING_BOT = 3340.0

POWER_RING_R_IN = 980.0
POWER_RING_R_OUT = 1620.0

SPINE_R_IN = 360.0
SPINE_R_OUT = 500.0
SPINE_Z_BOT = 3340.0
SPINE_Z_TOP = 4340.0

BRAYTON_ANGLES_DEG = (0.0, 120.0, 240.0)
PPU_ANGLES_DEG = (60.0, 180.0, 300.0)
EQUIPMENT_RING_R = 950.0

# Station 4: Gas-Box Propellant Plenum & Forward Magnetic Mirror Plug
Z_GASBOX_TOP = 3340.0            # Direct contact with lower equipment bulkhead
Z_GASBOX_BOT = 3020.0
GASBOX_R_IN = 520.0
GASBOX_R_OUT = 890.0

Z_MIRROR_FWD_TOP = 3280.0
Z_MIRROR_FWD_BOT = 2980.0        # 300 mm heavy 14 T mirror plug coil
MIRROR_FWD_R_IN = 940.0
MIRROR_FWD_R_OUT = 1360.0

# Station 3: FRC Fusion Core, First-Wall Blanket, RMF Antennas & Solenoids
Z_CORE_TOP = 3020.0              # Direct contact with Gas-Box underside
Z_CORE_BOT = 1660.0

FIRST_WALL_R_IN = 520.0
FIRST_WALL_R_OUT = 580.0
BLANKET_R_IN = 580.0
BLANKET_R_OUT = 695.0
BLANKET_RIB_R_OUT = 725.0

Z_RF_WINDOW_BOT = 2060.0
Z_RF_WINDOW_TOP = 2580.0
RF_WINDOW_R_IN = 520.0
RF_WINDOW_R_OUT = 675.0

Z_RMF_BOT = 1990.0
Z_RMF_TOP = 2650.0
RMF_R_IN = 735.0
RMF_R_OUT = 795.0
RMF_ANGLES_DEG = (0.0, 90.0, 180.0, 270.0)

# 4x Central Confinement Solenoids (REBCO HTS in titanium cryostats)
CONFINEMENT_COIL_H = 180.0
CONFINEMENT_COIL_R_IN = 880.0
CONFINEMENT_COIL_R_OUT = 1280.0
CONFINEMENT_COIL_Z_CENTERS = (2770.0, 2470.0, 2170.0, 1870.0)

# Station 2: Aft Magnetic Mirror Throat Coil & Nozzle Structural Ring
Z_MIRROR_AFT_TOP = 1640.0
Z_MIRROR_AFT_BOT = 1360.0        # 280 mm heavy 12 T throat pinch coil
MIRROR_AFT_R_IN = 760.0
MIRROR_AFT_R_OUT = 1360.0

Z_NOZZLE_RING_TOP = 1360.0       # Direct contact with Mirror Aft underside & load columns
Z_NOZZLE_RING_BOT = 1260.0       # 100 mm heavy titanium structural ring
NOZZLE_RING_R_IN = 1220.0
NOZZLE_RING_R_OUT = 1640.0

# Primary Axial Load Columns (6x continuous titanium load-bearing spines)
COLUMN_ANGLES_DEG = (30.0, 90.0, 150.0, 210.0, 270.0, 330.0)
COLUMN_PITCH_R = 1520.0
COLUMN_OD = 108.0
COLUMN_WALL = 18.0
COLUMN_Z_BOT = Z_NOZZLE_RING_TOP   # 1,360 mm
COLUMN_Z_TOP = Z_TRANSITION_BOT    # 4,700 mm

# Vertical Cryogenic Helium Bus Lines (3x between columns at 0, 120, 240 deg)
CRYO_BUS_ANGLES_DEG = (0.0, 120.0, 240.0)
CRYO_BUS_R = 1425.0
CRYO_BUS_OD = 54.0

# Station 1: Expanding Magnetic Nozzle, C-C Radiation Baffle & M-TVC Coils
# 3x expanding HTS nozzle ring coils: (z_bot, z_top, r_in, r_out)
NOZZLE_COILS = (
    ("nozzle_coil_n1", 880.0, 1040.0, 1080.0, 1340.0),
    ("nozzle_coil_n2", 440.0,  600.0, 1380.0, 1640.0),
    ("nozzle_coil_n3",   0.0,  180.0, 1680.0, 1960.0),
)

# Swept Magnetic Nozzle Aero-Truss Legs (6x at COLUMN_ANGLES_DEG)
NOZZLE_STRUT_TOP_R = COLUMN_PITCH_R   # 1,520 mm at Z = 1,260 mm
NOZZLE_STRUT_TOP_Z = Z_NOZZLE_RING_BOT
NOZZLE_STRUT_BOT_R = 2045.0           # Just outside N3 (R_out = 1,960)
NOZZLE_STRUT_BOT_Z = 90.0             # Mid-height of N3
NOZZLE_STRUT_OD = 92.0

# Inner Carbon-Carbon Radiative Throat & Bell Liner
Z_LINER_TOP = 1660.0             # Mates cleanly to core underside
Z_LINER_THROAT = 1500.0
Z_LINER_BOT = 560.0
LINER_R_TOP = 520.0
LINER_R_THROAT = 430.0
LINER_R_BOT = 980.0
LINER_WALL = 24.0

# 6x Hex-Phase Magnetic Thrust Vector Control (M-TVC) Trim Coils on N3 OD
MTVC_ANGLES_DEG = (0.0, 60.0, 120.0, 180.0, 240.0, 300.0)
MTVC_Z_CENTER = 90.0
MTVC_R_CENTER = 2015.0           # Mounted outside N3 R_out = 1,960

# Station 8: 3x Articulated Carbon-Carbon Heat-Pipe Radiator Wings
RADIATOR_ANGLES_DEG = (0.0, 120.0, 240.0)
RADIATOR_HINGE_R = 1750.0        # Outside nozzle ring R_out = 1,640
RADIATOR_HINGE_Z = 1310.0        # Centered on Aft Nozzle Structural Ring
RADIATOR_LENGTH = 3100.0         # Z = 1,310 -> 4,410 stowed; R = 1,750 -> 4,850 deployed
RADIATOR_WIDTH = 860.0           # Tangential width (subtends +/-14.1 deg at R=1,750)
RADIATOR_THICKNESS = 46.0
RADIATOR_DEPLOY_MAX_DEG = 88.0   # Sweeps outward horizontally into deep space


# =============================================================================
# 3. HELPER GEOMETRY MATH (PLAIN PYTHON, NO KERNEL IMPORT)
# =============================================================================
def polar_xy(radius: float, angle_deg: float) -> tuple[float, float]:
    """Return (x, y) in mm for given polar radius and angle in degrees."""
    rad = math.radians(angle_deg)
    return (radius * math.cos(rad), radius * math.sin(rad))


def nozzle_strut_r_at_z(z: float) -> float:
    """Linear radial centerline of the swept magnetic nozzle truss strut at height z."""
    t = (NOZZLE_STRUT_TOP_Z - z) / (NOZZLE_STRUT_TOP_Z - NOZZLE_STRUT_BOT_Z)
    return NOZZLE_STRUT_TOP_R + t * (NOZZLE_STRUT_BOT_R - NOZZLE_STRUT_TOP_R)


# =============================================================================
# 4. MATERIAL PALETTE (HEX COLOUR OVERRIDES FOR AEROSPACE VISUAL CLARITY)
# =============================================================================
COLOR_TITANIUM = "#8A929A"         # Satin machined Ti-6Al-4V structure
COLOR_TITANIUM_DARK = "#5C646C"    # Heat-treated Ti structural rings & brackets
COLOR_STAINLESS = "#B8C0C8"        # 304L Starship hull & cryogenic plumbing
COLOR_INCONEL = "#756D65"          # High-temp Inconel 718 plenums & turbine housings
COLOR_TUNGSTEN = "#3B3E44"         # Dense tungsten-alloy radiation shield
COLOR_NEUTRON_MOD = "#424D45"      # Boron-carbide / LiH moderator composite
COLOR_COPPER_HTS = "#C87533"       # REBCO HTS winding bands & RMF copper antennas
COLOR_GOLD_FOIL = "#D4AF37"        # MLI cryo thermal accents & RF connectors
COLOR_CERAMIC = "#EAE6DC"          # Al2O3 high-voltage RF insulators & window trim
COLOR_RF_QUARTZ = "#D99B52"        # Translucent RF window sleeve
COLOR_CARBON_CARBON = "#23252A"    # Carbon-carbon radiative bell & radiator panels
COLOR_PPU_SLATE = "#2F3A47"        # Anodized aerospace avionics / PPU housings
COLOR_CRYO_BLUE = "#3D7EA6"        # 20 K supercritical He cryocooler accents
