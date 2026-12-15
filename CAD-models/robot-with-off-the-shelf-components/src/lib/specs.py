"""Master dimensional specifications, coordinates, and manufacturing constants for Forge-H1.

World frame convention (matches text-to-cad camera presets):
  -Y : Robot Front (chest, face, toes)
  +Y : Robot Back  (battery pack, heels)
  +X : Robot Left  (viewer's right from front view)
  -X : Robot Right (viewer's left from front view)
  +Z : Up, foot rubber tread bottom resting at Z = 0.0 mm
"""

from __future__ import annotations

# ---------------------------------------------------------------------------
# CNC Plasma Cutting Stock & Process Parameters (JD's Garage XL Table class)
# ---------------------------------------------------------------------------
T_STEEL = 3.0       # mm, 11 ga A36 mild steel flat plasma-cut plates
T_ALU = 6.0         # mm, ~1/4" 6061-T6 aluminum flat plasma-cut structural plates
PLASMA_KERF = 1.6   # mm, nominal 55A-65A blowback plasma kerf width
TAB_CLEARANCE = 0.2 # mm per side slip-fit clearance in plasma-cut slots
HOLE_M6 = 6.6       # mm, M6 clearance hole (> 1.0x t for 3 mm & 6 mm stock)
HOLE_M8 = 8.5       # mm, M8 clearance hole
HOLE_M10 = 10.5     # mm, M10 clearance hole
HOLE_M5 = 5.5       # mm, M5 clearance hole (used in 3D-printed & CNC lugs)
TAP_M8 = 6.8        # mm, standard metric tap drill for M8x1.25
TAP_M6 = 5.0        # mm, standard metric tap drill for M6x1.0

# Plasma sheet stock size for nesting (48" x 48" half-sheet fits any XL table config)
SHEET_W = 1219.0
SHEET_H = 1219.0

# ---------------------------------------------------------------------------
# Off-the-Shelf Carbon Fiber Tubes & Bondline
# ---------------------------------------------------------------------------
BOND_GAP = 0.15     # mm radial epoxy bondline clearance (0.30 mm diametral)

# Femur: 40x40 mm square roll-wrapped CFRP tube (3 mm wall)
FEMUR_TUBE_OD = 40.0
FEMUR_TUBE_WALL = 3.0
FEMUR_TUBE_R = 4.0

# Tibia (Shin): Ø36x32 mm round CFRP tube (2 mm wall)
TIBIA_TUBE_OD = 36.0
TIBIA_TUBE_WALL = 2.0

# Humerus (Upper Arm): Ø28x24 mm round CFRP tube (2 mm wall)
HUMERUS_TUBE_OD = 28.0
HUMERUS_TUBE_WALL = 2.0

# Forearm: Twin parallel Ø16x13 mm round CFRP tubes (1.5 mm wall)
FOREARM_TUBE_OD = 16.0
FOREARM_TUBE_WALL = 1.5
FOREARM_TUBE_Y_OFFSET = 20.0  # ±20 mm along Y (40 mm center-to-center truss)

# ---------------------------------------------------------------------------
# Off-the-Shelf T-Slot Aluminum Extrusions (6063-T5)
# ---------------------------------------------------------------------------
EXT_4040 = 40.0
EXT_2040_W = 20.0
EXT_2040_H = 40.0

# ---------------------------------------------------------------------------
# Off-the-Shelf QDD Planetary BLDC Actuator Envelopes
# ---------------------------------------------------------------------------
# Universal Double-Shear QDD layout along joint axis u (centered at u = 0):
#   stator:       u in [-stator_half, +stator_half]
#   parent cheek: u in [±stator_half, ±(stator_half + parent_t)]
#   hubs (child): u in [±(stator_half + 0.5), ±(stator_half + parent_t + 1.0)]
#   child cheek:  u in [±(stator_half + parent_t + 1.0), ±(stator_half + parent_t + 1.0 + child_t)]
QDD_100 = {
    "od": 96.0,
    "stator_len": 36.0,     # ±18.0
    "output_od": 62.0,
    "idler_od": 50.0,
    "bore_od": 66.0,        # clearance bore in parent cheek (2.0 mm radial gap)
    "effort": 120.0,        # N*m
    "velocity": 12.0,       # rad/s
    "mass_g": 820.0,
}

QDD_76 = {
    "od": 76.0,
    "stator_len": 30.0,     # ±15.0
    "output_od": 48.0,
    "idler_od": 40.0,
    "bore_od": 54.0,        # clearance bore in parent cheek (3.0 mm radial gap)
    "effort": 60.0,         # N*m
    "velocity": 16.0,       # rad/s
    "mass_g": 480.0,
}

QDD_56 = {
    "od": 56.0,
    "stator_len": 24.0,     # ±12.0
    "output_od": 34.0,
    "idler_od": 28.0,
    "bore_od": 40.0,        # clearance bore in parent cheek (3.0 mm radial gap)
    "effort": 22.0,         # N*m
    "velocity": 22.0,       # rad/s
    "mass_g": 260.0,
}

# Running clearances
HUB_AXIAL_GAP = 0.5     # mm between stator face and rotating hub face
CHEEK_AXIAL_GAP = 1.0   # mm between parent cheek outer face and child cheek inner face

# ---------------------------------------------------------------------------
# Master Kinematic Landmarks & Link Elevations (mm, standing pose Z=0 ground)
# ---------------------------------------------------------------------------
# Foot & Ankle
FOOT_PAD_T = 6.0                # Z = 0 .. 6 (vulcanized rubber tread)
FOOT_SOLE_Z0 = FOOT_PAD_T       # Z = 6 .. 9 (3 mm steel sole)
FOOT_SOLE_Z1 = FOOT_SOLE_Z0 + T_STEEL  # 9.0
FOOT_LEN_FRONT = 140.0          # toe reaches Y = -140
FOOT_LEN_BACK = 90.0            # heel reaches Y = +90
FOOT_WIDTH = 104.0              # X_local = ±52

X_HIP = 115.0                   # ±115 mm leg centerline (230 mm hip stance)

Z_ANKLE_ROLL = 42.0             # ankle roll axis (Y-axis)
Z_ANKLE_PITCH = 120.0           # ankle pitch axis (X-axis, clears roll QDD_56 Z_max=70 + gimbal deck)

# Leg chain
Z_KNEE = 472.0                  # shin length = 360 mm (112 -> 472)
Z_HIP_PITCH = 855.0             # thigh length = 383 mm (472 -> 855)
Z_HIP_ROLL = 855.0              # coaxial elevation with hip pitch
Y_HIP_ROLL = 76.0               # aft of hip pitch (clears QDD_100 rear edge Y=+48)

# Pelvis box
Z_PELVIS_BOT = 918.0            # bottom plate Z = 918 .. 921 (15 mm above hip pitch QDD_100)
Z_PELVIS_CORE_Z0 = Z_PELVIS_BOT + T_STEEL         # 921.0
Z_PELVIS_CORE_Z1 = Z_PELVIS_CORE_Z0 + EXT_4040    # 961.0
Z_PELVIS_TOP = Z_PELVIS_CORE_Z1 + T_STEEL         # 964.0
PELVIS_HALF_W = 165.0           # X = -165 .. +165
PELVIS_HALF_D = 75.0            # Y = -75 .. +75

# Waist & Torso Spine (Dual 4040 T-Slot Columns)
Z_WAIST_BASE = Z_PELVIS_TOP                       # 964.0 (QDD_76 stator 964..994)
Z_TORSO_Z0 = Z_WAIST_BASE + QDD_76["stator_len"] + 6.0  # 1000.0 (torso lower bulkhead bottom)
Z_SPINE_Z0 = Z_TORSO_Z0 + T_ALU                   # 1006.0 (4040 columns bottom)
SPINE_LEN = 400.0
Z_SPINE_Z1 = Z_SPINE_Z0 + SPINE_LEN               # 1406.0 (4040 columns top)
Z_TORSO_TOP = Z_SPINE_Z1 + T_ALU                  # 1412.0 (upper shoulder bulkhead top)
Z_TORSO_MID = 1200.0                              # mid bulkhead Z = 1200 .. 1206

SPINE_X = 65.0                  # dual 4040 columns at X = ±65
SPINE_Y = 10.0                  # centered slightly aft at Y = +10 (spans Y = -10 .. +30)

# Shoulder & Arm chain
Z_SHOULDER = 1355.0             # shoulder pitch & roll height
X_SHOULDER_INNER = 158.0        # torso inner shoulder cheek X = ±(158..164)
X_SHOULDER_OUTER = 194.0        # torso outer shoulder cheek X = ±(194..200)
X_ARM = 248.0                   # arm centerline (496 mm shoulder-to-shoulder span)
Z_SHOULDER_YAW_TOP = 1295.0     # bottom of yaw mount plate (QDD_56 stator 1271..1295)
Z_SHOULDER_YAW_OUT = 1265.0     # top of humerus upper lug
Z_ELBOW = 1045.0                # upper arm length = 310 mm (1355 -> 1045)
Z_WRIST = 785.0                 # forearm length = 260 mm (1045 -> 785)
Z_HAND_TIP = 672.0              # fingertips at mid-thigh

# Neck & Head
Y_NECK = -5.0
Z_NECK_YAW_Z0 = Z_TORSO_TOP                       # 1412.0 (QDD_56 stator 1412..1436)
Z_NECK_YAW_OUT = Z_NECK_YAW_Z0 + QDD_56["stator_len"] + 6.0  # 1442.0
Z_NECK_PITCH = 1480.0           # neck pitch axis (clears yoke base Z=1445)
Z_HEAD_TOP = 1618.0             # overall humanoid height ~1.62 m

# ---------------------------------------------------------------------------
# Joint Kinematic Limits (degrees around standing zero pose)
# ---------------------------------------------------------------------------
JOINT_LIMITS: dict[str, tuple[float, float]] = {
    "waist_yaw": (-45.0, 45.0),
    "neck_yaw": (-65.0, 65.0),
    "neck_pitch": (-28.0, 32.0),
    # Legs (symmetric conventions verified per side)
    "hip_yaw": (-35.0, 35.0),
    "hip_roll": (-22.0, 26.0),
    "hip_pitch": (-35.0, 100.0),
    "knee_pitch": (-120.0, 5.0),
    "ankle_pitch": (-35.0, 40.0),
    "ankle_roll": (-20.0, 20.0),
    # Arms
    "shoulder_pitch": (-75.0, 155.0),
    "shoulder_roll": (-15.0, 110.0),
    "shoulder_yaw": (-75.0, 75.0),
    "elbow_pitch": (0.0, 125.0),
    "wrist_pitch": (-55.0, 55.0),
}
