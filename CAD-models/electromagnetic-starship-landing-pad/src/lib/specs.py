"""Central engineering specifications for the Starship V3 Electromagnetic Landing Pad.

All geometric dimensions are in millimetres (mm), +Z up, matching build123d / text-to-cad
conventions. Electrical, mass, and magnetic design budgets are co-located here so every
CAD model and verification script shares a single source of truth.
"""

import math

# =============================================================================
# 1. VEHICLE ENVELOPE — SPACEX STARSHIP BLOCK 3 (V3)
# =============================================================================
STARSHIP_DIAMETER = 9_000.0               # 9.0 m common hull diameter
STARSHIP_RADIUS = STARSHIP_DIAMETER / 2.0 # 4,500 mm
SHIP_TOTAL_HEIGHT = 52_000.0              # 52.0 m Ship V3 height
SHIP_BARREL_HEIGHT = 36_000.0             # Cylindrical section (skirt + tanks + payload barrel)
SHIP_NOSE_HEIGHT = 16_000.0               # Tangent ogive nosecone height
SHIP_SKIRT_HEIGHT = 6_500.0               # Aft engine skirt height

# Raptor 3 propulsion layout (Ship V3: 3 Sea-Level + 3 Vacuum)
RAPTOR_SL_EXIT_DIA = 1_300.0
RAPTOR_SL_LENGTH = 3_100.0
RAPTOR_SL_RING_RADIUS = 1_050.0           # 3 center SL engines on 1.05 m bolt circle
RAPTOR_VAC_EXIT_DIA = 2_400.0
RAPTOR_VAC_LENGTH = 3_800.0
RAPTOR_VAC_RING_RADIUS = 2_750.0          # 3 outer RVac engines on 2.75 m bolt circle

# Vehicle-side Electromagnetic Interface Hardware (Flight-side trade-off hardware)
# 1) Cryo-chilled Laminated Al-Cu Aft Reaction Band (engages vertical LIM/LSM stators)
REACTION_BAND_Z_BOTTOM = 750.0            # Starts above base collar
REACTION_BAND_HEIGHT = 5_400.0            # 5.4 m vertical reaction stator band
REACTION_BAND_OUTER_R = 4_620.0           # Slight 120 mm aerodynamic shroud proud of 4.5 m hull
REACTION_BAND_SLATS = 32                  # Circumferential copper/Al laminated reaction segments

# 2) Base Annular HTS/Eddy-Current Levitation Collar (engages pad REBCO HTS ring)
BASE_COLLAR_INNER_R = 3_650.0             # Leaves 7.3 m clear central bore for Raptor 3 plumes
BASE_COLLAR_OUTER_R = 4_720.0             # 1.07 m radial collar width around aft skirt rim
BASE_COLLAR_HEIGHT = 750.0                # Z = 0 to 750 mm (bottom plane of vehicle is Z = 0)
BASE_COLLAR_AREA_M2 = math.pi * ((BASE_COLLAR_OUTER_R / 1000.0) ** 2 - (BASE_COLLAR_INNER_R / 1000.0) ** 2)

# Vehicle Mass & Landing Envelope (sized for both Ship V3 and Booster V3)
DESIGN_LANDING_MASS_KG = 225_000.0        # 225 t worst-case (Booster V3 or loaded Ship V3)
SHIP_DRY_MASS_KG = 140_000.0              # ~140 t baseline Ship V3 dry mass
VEHICLE_MAGLEV_HW_MASS_KG = 11_200.0      # +11.2 t flight penalty (reaction band + collar + cryo loop)
NOMINAL_CAPTURE_VEL_MS = 10.0             # 10 m/s nominal entry into electromagnetic cushion
EMERGENCY_CAPTURE_VEL_MS = 12.0           # 12 m/s single-engine-out abort margin
ARREST_STROKE_MM = 10_000.0               # 10.0 m electromagnetic braking stroke

# =============================================================================
# 2. ELECTROMAGNETIC ARRESTOR PAD & CORE (Z = 0 IS GROUND GRADE)
# =============================================================================
PAD_DECK_ELEVATION = 8_000.0              # 8.0 m elevated arrestor deck above grade (for flame trench)
PAD_OCTAGON_FLAT_DIA = 42_000.0           # 42 m across flats main reinforced concrete octagonal plinth
PAD_APRON_RADIUS = 32_000.0               # 64 m diameter circular perimeter concrete apron at Z = 0

# Central Raptor 3 Exhaust Flame Duct & Sub-Deck Twin Deflector
FLAME_DUCT_RADIUS = 3_700.0               # 7.4 m clear inner diameter flame bore
FLAME_DUCT_LINER_THICK = 350.0            # Water-cooled steel + refractory concrete liner
FLAME_TRENCH_WIDTH = 9_600.0              # 9.6 m wide exhaust exit tunnels (+Y and -Y)
FLAME_TRENCH_HEIGHT = 5_800.0             # 5.8 m clear exhaust tunnel height under deck

# Annular REBCO 2G HTS Superconducting Levitation Bed (16 segmented cryostat cassettes)
HTS_CASSETTE_COUNT = 16
HTS_INNER_R = 4_150.0                     # Clears flame duct + thermal barrier wall
HTS_OUTER_R = 7_150.0                     # 3.0 m radial cryostat width
HTS_DECK_CAVITY_Z_TOP = PAD_DECK_ELEVATION - 450.0  # Sits under 450 mm RF-transparent SiC deck cap
HTS_CASSETTE_HEIGHT = 1_650.0             # Cryostat height (vacuum vessel + 77K shield + 25K coils)
HTS_CASSETTE_Z_BOT = HTS_DECK_CAVITY_Z_TOP - HTS_CASSETTE_HEIGHT
HTS_COIL_FIELD_GAP_T = 1.65               # 1.65 T air-gap flux density at hover
HTS_OPERATING_TEMP_K = 25.0               # 25 K closed-loop GHe/GM cryocooler operating temp

# RF-Transparent Ceramic-Composite (SiC/Al2O3) Thermal Deck Cap
CERAMIC_DECK_INNER_R = FLAME_DUCT_RADIUS + FLAME_DUCT_LINER_THICK
CERAMIC_DECK_OUTER_R = 7_450.0
CERAMIC_DECK_THICK = 450.0                # Non-conductive, zero eddy-current shielding loss

# 8 Perimeter Vertical LIM/LSM Arrestor & 5-DOF Magnetic Stabilizer Pylons
# Twin-arc double-symmetric layout opens two 58-deg clear corridors along +/-Y for
# Starship Block 3's aft aerodynamic flaps AND keeps pylon loads on solid flank piers
# outside the +/-Y subterranean flame-trench tunnels.
PYLON_COUNT = 8
PYLON_ANGLES_DEG = (15.0, 50.0, 130.0, 165.0, 195.0, 230.0, 310.0, 345.0)
PYLON_BASE_Z = PAD_DECK_ELEVATION
PYLON_ACTIVE_HEIGHT = 12_500.0            # 12.5 m tall active vertical stator column (Z=8.0m to 20.5m)
PYLON_TOTAL_HEIGHT = 13_800.0             # Including top LiDAR/mmWave tracker & service cap
PYLON_STATOR_FACE_R_ENGAGED = 4_850.0     # 230 mm air gap to 4,620 mm vehicle reaction band
PYLON_STATOR_FACE_R_STOWED = 6_650.0      # 1,800 mm radial retraction away from Raptor blast plume
PYLON_RETRACT_STROKE = PYLON_STATOR_FACE_R_STOWED - PYLON_STATOR_FACE_R_ENGAGED  # 1,800 mm
PYLON_STATOR_WIDTH = 1_850.0              # 1.85 m wide stator face per pylon (10.8 deg half-angle)
PYLON_STATOR_DEPTH = 1_200.0              # Stator iron yoke + liquid-cooled windings depth

# 4 Retractable Zero-Shock Hold-Down Support Cradles
# Positioned at 0, 180 (pure X) and 110, 290? Better: 32.5, 147.5, 212.5, 327.5 deg — right
# centered in the 35-deg bays between pylon pairs (15..50, 130..165, 195..230, 310..345)!
CRADLE_COUNT = 4
CRADLE_ANGLES_DEG = (32.5, 147.5, 212.5, 327.5)
CRADLE_PEDESTAL_R = 8_900.0
CRADLE_ENGAGE_R = 4_400.0                 # Reaches under the base collar load pads at R=4.4..4.9 m

# 8 Radial Pulsed-Power Conditioning Vaults (25 MW / 200 MJ each = 200 MW / 1,600 MJ total)
VAULT_COUNT = 8
VAULT_CENTER_R = 16_000.0                 # Mounted on outer concrete octagonal apron (Z=0 to 5.2 m)
VAULT_WIDTH = 6_800.0                     # Tangential width
VAULT_DEPTH = 5_200.0                     # Radial depth
VAULT_HEIGHT = 4_400.0                    # Vault enclosure height
VAULT_POWER_MW_EACH = 25.0                # 8 x 25 MW = 200 MW peak real power
VAULT_ENERGY_MJ_EACH = 200.0              # 8 x 200 MJ = 1,600 MJ usable pulse bank

# Cryoplant & LN2/GHe Buffer Yard (adjacent to pad plinth on -X side, clear of R=31.2m pulse ring)
CRYOPLANT_POS = (-38_500.0, 0.0, 0.0)

# =============================================================================
# 3. 100% OFF-GRID ENERGY CAMPUS — TESLA MEGABLOCKS + SOLAR PV ARRAY
# =============================================================================
# Tesla Megapack 3 unit dimensions (real-world 2025/2026 spec: ~8.1m x 1.6m x 2.8m, 5 MWh each)
MEGAPACK3_LENGTH = 8_100.0
MEGAPACK3_WIDTH = 1_650.0
MEGAPACK3_HEIGHT = 2_800.0
MEGAPACK3_ENERGY_MWH = 5.0
MEGAPACK3_POWER_MW = 2.5

# Tesla Megablock (4 x Megapack 3 + integrated MV transformer & switchgear skid = 20 MWh / 10 MW)
MEGABLOCK_PACKS = 4
MEGABLOCK_ENERGY_MWH = 20.0
MEGABLOCK_POWER_MW = 9.6                  # ~9.6 MW 2-hr AC block rating
MEGABLOCK_COUNT = 4                       # 4 x 20 MWh = 80 MWh AC / 38.4 MW continuous (3-day autonomy)
MEGABLOCK_PAD_LENGTH = 18_800.0           # Two pairs back-to-back with central MV transformer skid
MEGABLOCK_PAD_WIDTH = 7_600.0
MEGABLOCK_PAD_THICK = 400.0

# Megablock Yard Center Position (East / +X side of landing pad, cleanly separated by blast berm)
MEGABLOCK_YARD_ORIGIN = (68_000.0, -14_000.0, 0.0)

# Single-Axis Tracking Bifacial Solar PV Array (Full field: 10 MW_DC / 23.5 acres; modeled sector: 24 tables)
SOLAR_FULL_FIELD_MW_DC = 10.0
SOLAR_FULL_FIELD_ACRES = 23.5
SOLAR_TABLE_LENGTH = 14_000.0             # 14 m N-S tracker row segment
SOLAR_TABLE_CHORD = 4_400.0               # 2-in-portrait bifacial module chord (2 x 2.15 m)
SOLAR_TABLE_HEIGHT = 2_200.0              # Pivot axis height above grade
SOLAR_TILT_DEG = 22.0                     # Mid-morning tracking angle
SOLAR_ROW_PITCH_X = 7_800.0               # E-W row pitch (45-55% GCR, no inter-row shading)
SOLAR_COL_PITCH_Y = 16_000.0              # N-S table pitch with access aisle
SOLAR_ARRAY_ORIGIN = (68_000.0, 42_000.0, 0.0)

# =============================================================================
# 4. KINEMATIC POSES FOR ELECTROMAGNETIC LANDING SEQUENCE
# =============================================================================
# Vehicle Z offset above PAD_DECK_ELEVATION (8,000 mm):
# At z_clearance = 600 mm, the vehicle's Base Collar (Z=0..750) rests cleanly on the
# 4 extended Hold-Down Support Cradles (whose top seat plane is at PAD_DECK_ELEVATION + 600 mm).
Z_CLEARANCE_CRADLED = 600.0               # Seated on zero-shock cradles (0.6 m above ceramic deck)
Z_CLEARANCE_HOVER = 2_200.0               # Steady electromagnetic levitation hover (2.2 m above deck)
Z_CLEARANCE_CAPTURE = 6_500.0             # Mid-stroke peak electromagnetic braking (6.5 m above deck)
Z_CLEARANCE_APPROACH = 12_500.0           # Top of active LIM arrestor capture gate (12.5 m above deck)
