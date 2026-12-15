"""Master engineering dimensions and datums for Mechazilla Gen-2 (Pad B / Tower 2 & OLM-B).

All lengths are in millimetres (1:1 full scale), +Z up, +X from Tower 2 toward OLM-B,
+Y Port, -Y Starboard. Keep only plain Python numbers/tuples here so importing this
module never triggers an eager OCCT kernel load.
"""

# ---------------------------------------------------------------------------
# Global Pad & Datum Elevations (mm)
# ---------------------------------------------------------------------------
GRADE_Z = 0.0                    # Concrete pad deck elevation
TRENCH_FLOOR_Z = -5500.0         # Excavated bidirectional flame trench floor
PAD_SLAB_BOTTOM_Z = -6500.0      # Bottom of concrete foundation mat

OLM_CENTER_X = 21500.0           # Launch mount & Starship V3 centerline X
OLM_CENTER_Y = 0.0
STARSHIP_DIAMETER = 9000.0       # 9.0 m Starship / Super Heavy reference diameter
STARSHIP_RADIUS = STARSHIP_DIAMETER / 2.0

# Pad apron extents
PAD_X_MIN = -16500.0
PAD_X_MAX = 41500.0
PAD_Y_HALF = 28000.0             # 56 m wide concrete apron & trench run

# Flame trench (runs along +/-Y perpendicular to Tower-OLM axis)
TRENCH_X_MIN = 14000.0           # Inner clear trench throat X min
TRENCH_X_MAX = 29000.0           # Inner clear trench throat X max (15.0 m wide throat)
TRENCH_WALL_T = 1200.0           # Reinforced concrete / sheet-piled retaining wall thickness
TRENCH_RAMP_START_Y = 14500.0    # Where trench floor begins sloping upward to exit
TRENCH_EXIT_Z = -1600.0          # Trench exit lip elevation at |Y| = PAD_Y_HALF

# ---------------------------------------------------------------------------
# Orbital Launch Mount B (OLM-B — Latest-Gen Square Launch Mount)
# ---------------------------------------------------------------------------
OLM_TABLE_X_SIZE = 18000.0       # 18.0 m square outer launch table
OLM_TABLE_Y_SIZE = 18000.0
OLM_PIER_TOP_Z = 10000.0         # Top of side abutment piers
OLM_DECK_TOP_Z = 12400.0         # Booster seat / top deck elevation
OLM_DECK_THICKNESS = OLM_DECK_TOP_Z - OLM_PIER_TOP_Z  # 2400 mm heavy box-girder deck
OLM_BORE_DIAMETER = 9400.0       # Central Raptor exhaust bore
OLM_CLAMP_COUNT = 20             # 20 Super Heavy hold-down & release clamps
OLM_CLAMP_PITCH_R = 4900.0       # Clamp circle radius

# ---------------------------------------------------------------------------
# Tower 2 (OLIT-B — 146.0 m Structural Steel Lattice Tower)
# ---------------------------------------------------------------------------
TOWER_COL_OFFSET = 5450.0        # Column centers at (+/-5450, +/-5450)
TOWER_COL_DIAMETER = 1100.0      # Heavy concrete-filled corner columns (outer at +/-6000)
TOWER_COL_RADIUS = TOWER_COL_DIAMETER / 2.0
TOWER_OUTER_HALF = TOWER_COL_OFFSET + TOWER_COL_RADIUS  # 6000.0 mm (12.0 m square footprint)

TOWER_PLINTH_MAT_Z = 1200.0      # Raised concrete foundation mat under tower
TOWER_PLINTH_TOP_Z = 4000.0      # Top of 4 tapered concrete plinth piers
TOWER_BASEPLATE_TOP_Z = 4300.0   # Top of steel anchor baseplates / start of steel columns

TOWER_NUM_SEGMENTS = 9           # 9 prefabricated modular truss segments
TOWER_SEG_HEIGHT = 14000.0       # 14.0 m per segment (two 7.0 m bays each)
TOWER_TRUSS_TOP_Z = TOWER_BASEPLATE_TOP_Z + TOWER_NUM_SEGMENTS * TOWER_SEG_HEIGHT  # 130300 mm
TOWER_CROWN_TOP_Z = 136500.0     # Top of pulley crown frame
TOWER_TOTAL_HEIGHT = 146000.0    # 146.0 m tip of lightning arrestor mast

# Vertical Carriage Guide Rails (on front +X face of front columns)
RAIL_STANDOFF_X0 = TOWER_OUTER_HALF  # 6000.0 mm
RAIL_HEAD_X0 = 6200.0
RAIL_HEAD_X1 = 6550.0            # 350 mm deep rail head
RAIL_HEAD_Y_WIDTH = 520.0
RAIL_Z_MIN = 14500.0
RAIL_Z_MAX = 129500.0

# Drawworks / Electric Winch House (behind Tower 2, -X side)
DRAWWORKS_PAD_Z = 800.0
DRAWWORKS_X_MIN = -14200.0
DRAWWORKS_X_MAX = -7800.0
DRAWWORKS_Y_HALF = 4800.0
DRAWWORKS_HEIGHT = 7600.0

# ---------------------------------------------------------------------------
# Carriage & Gen-2 Shorter Chopsticks (Catch & Stack Arms)
# ---------------------------------------------------------------------------
CARRIAGE_AS_BUILT_Z = 78000.0    # Booster catch elevation (78.0 m)
CARRIAGE_Z_MIN = 24000.0         # Low pad-service elevation (24.0 m)
CARRIAGE_Z_MAX = 112000.0        # Starship V3 upper-stage stacking elevation (112.0 m)
CARRIAGE_LIFT_RANGE = (
    CARRIAGE_Z_MIN - CARRIAGE_AS_BUILT_Z,  # -54000.0 mm
    CARRIAGE_Z_MAX - CARRIAGE_AS_BUILT_Z,  # +34000.0 mm
)

CARRIAGE_HALF_H = 4800.0         # 9.6 m tall heavy steel carriage
CARRIAGE_SPINE_X0 = 6630.0       # 80 mm clear of guide rail front (6550)
CARRIAGE_SPINE_X1 = 7900.0
CARRIAGE_CORNER_STEP_X = 6900.0  # Stepped back at outer hinge zones for arm swing clearance

# Chopstick Hinge Pivot Axes (Port = +Y, Starboard = -Y)
ARM_PIVOT_X = 7600.0
ARM_PIVOT_Y = 6050.0             # Port at +6050, Starboard at -6050
ARM_PIVOT_Z = CARRIAGE_AS_BUILT_Z
ARM_CLEVIS_Z_GAP = 3500.0        # Clear vertical gap between upper & lower carriage clevis plates
ARM_CLEVIS_THICK = 450.0
ARM_PIN_DIAMETER = 600.0
ARM_KNUCKLE_OD = 1260.0          # Radius 630 mm -> rear edge X=6970 > CARRIAGE_CORNER_STEP_X=6900
ARM_KNUCKLE_BORE = 650.0         # 25 mm radial clearance to pin
ARM_KNUCKLE_H = 3400.0           # 50 mm axial clearance top & bottom to clevis plates

# Gen-2 Shorter Chopstick Geometry (at angle=0 parallel catch-lock)
ARM_TIP_X = 30200.0              # 22.6 m pivot-to-tip (reaches 4.2 m past Starship far edge 26000)
ARM_RAIL_Y = 5100.0              # Catch rail centerline Y (+/-5100 mm; inner face at +/-4850 clears 9m hull by 350 mm)
ARM_RAIL_WIDTH = 500.0
ARM_RAIL_X0 = 13200.0
ARM_RAIL_X1 = 28600.0            # 15.4 m shock-absorbing catch rail length
ARM_RAIL_TOP_Z = ARM_PIVOT_Z + 1750.0   # 79750 mm
ARM_OPEN_RANGE = (0.0, 48.0)     # Degrees outward per arm (0 = parallel catch, 48 = wide launch clearance)

# Translating Catch Trolleys (on top of each chopstick rail)
TROLLEY_CENTER_X = OLM_CENTER_X  # Centered right over rocket centerline X = 21500 mm
TROLLEY_LENGTH = 4200.0
TROLLEY_TRAVEL = (-2400.0, 2400.0)  # +/-2.4 m horizontal fine alignment travel
TROLLEY_BASE_Z = ARM_RAIL_TOP_Z + 25.0  # 25 mm clean rail-gap clearance

# ---------------------------------------------------------------------------
# Ship Quick Disconnect (SQD) Arm (Starboard -Y side at Z = 86.5 m)
# ---------------------------------------------------------------------------
SQD_PIVOT_X = 4800.0             # Strictly behind carriage rail corridor (X >= 6050)
SQD_PIVOT_Y = -7100.0            # 1100 mm outside tower starboard face (Y = -6000)
SQD_PIVOT_Z = 86500.0            # Mates to Starship V3 aft QD port (~86.5 m elevation)
SQD_BRACKET_Z_GAP = 3500.0
SQD_BRACKET_THICK = 400.0
SQD_PIN_DIAMETER = 520.0
SQD_KNUCKLE_OD = 1040.0
SQD_KNUCKLE_BORE = 560.0         # 20 mm radial clearance to pin
SQD_KNUCKLE_H = 3400.0           # 50 mm axial clearance top & bottom to bracket lugs
SQD_ELBOW_X = 9400.0             # Dogleg elbow X clearing front-starboard tower column
SQD_HEAD_X = 16500.0             # Faces Starship V3 near skin (X = 17000)
SQD_SWING_RANGE = (-115.0, 0.0)  # 0 = Mated, -80 = Launch Retracted, -115 = Stowed for Carriage Pass
