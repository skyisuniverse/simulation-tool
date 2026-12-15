"""Master dimensions, plate gauges, clearances, and joint datums for VULCAN-P1.

All dimensions in millimetres, +Z up, robot facing -Y (so CAD Viewer 'front' shows front).
Left side is +X, right side is -X.

CNC Plasma Fabrication Standard (JD's Garage XL CNC Plasma Table, 55A-75A air plasma):
- Heavy structural plate: T_HEAVY = 6.0 mm (~1/4" A36 hot-rolled mild steel)
- Standard truss & armor plate: T_STRUCT = 3.0 mm (11 ga A36/1018 mild steel)
- Plasma kerf allowance in CAM: 1.5 mm nominal (CAD profiles drawn at nominal finished size)
- Tab-and-slot clearance: SLOT_CLR = 0.30 mm total (+0.15 mm per side)
- Axial joint washer/bearing clearance: JOINT_CLR = 1.0 mm per side
- Minimum hole diameter: >= 6.0 mm in 3 mm plate (2.0x T), >= 9.0 mm in 6 mm plate (1.5x T)
- Minimum internal cutout fillet: R >= 2.0 mm (3 mm plate), R >= 3.0 mm (6 mm plate)
- Slot aspect ratio strictly < 5:1 (width >= T) to pass sheet-metal DFM and avoid plasma heat warp.
"""

# --- Plate Gauges (mm) ---
T_HEAVY = 6.0   # Primary load-bearing clevises, leg spars, pelvis, spine, foot sole
T_STRUCT = 3.0  # Torso ribs, upper/lower arm truss, head, hands, exoskeleton armor

# --- Plasma Cutting & Assembly Clearances (mm) ---
PLASMA_KERF = 1.5     # Nominal air-plasma kerf width (CAM-compensated; checked in DXF DFM)
SLOT_CLR = 0.30       # Total width clearance added to plate thickness for tab-in-slot slip fit
SLOT_6_R = 0.80       # Internal corner radius of 6 mm plate plasma slots
SLOT_3_R = 0.60       # Internal corner radius of 3 mm plate plasma slots
JOINT_CLR = 1.0       # Axial gap between outer clevis inner face and inner tang outer face

# Standard tab & slot dimensions (strictly respecting slot_width >= T, length/width < 5.0,
# and tab_length <= slot_length - 2*slot_r - 0.8 so square tabs never touch slot corner radii):
# 6 mm plate tab in 6 mm (or 3 mm) plate slot:
SLOT_6_W = T_HEAVY + SLOT_CLR        # 6.3 mm
SLOT_6_L = 22.0                      # aspect = 22.0 / 6.3 = 3.49 < 5.0
TAB_6_L = SLOT_6_L - 2 * SLOT_6_R - 0.8   # 19.6 mm

# Short 6 mm tab for tighter ribs:
SLOT_6S_W = T_HEAVY + SLOT_CLR       # 6.3 mm
SLOT_6S_L = 16.0                     # aspect = 16.0 / 6.3 = 2.54 < 5.0
TAB_6S_L = SLOT_6S_L - 2 * SLOT_6_R - 0.8  # 13.6 mm

# 3 mm plate tab in 3 mm plate slot:
SLOT_3_W = T_STRUCT + SLOT_CLR       # 3.3 mm
SLOT_3_L = 14.0                      # aspect = 14.0 / 3.3 = 4.24 < 5.0
TAB_3_L = SLOT_3_L - 2 * SLOT_3_R - 0.8    # 12.0 mm

# Short 3 mm tab for head / hands / compact ribs:
SLOT_3S_W = T_STRUCT + SLOT_CLR      # 3.3 mm
SLOT_3S_L = 10.6                     # aspect = 10.6 / 3.3 = 3.21 < 5.0
TAB_3S_L = SLOT_3S_L - 2 * SLOT_3_R - 0.8  # 8.6 mm

# --- Standard Plasma-Cut Fastener & Bearing Bores (mm) ---
# All hole-to-hole webs kept >= 2*T (>= 12 mm in 6 mm plate, >= 6 mm in 3 mm plate)
HOLE_M6 = 6.5    # M6 clearance (only in 3 mm plate: 2.17x T)
HOLE_M8 = 9.0    # M8 clearance (legal in both 3 mm and 6 mm plate: 1.5x T_HEAVY)
HOLE_M10 = 11.0  # M10 clearance (heavy joints)

# Center bore + BCD chosen so (BCD/2 - BORE/2 - BOLT/2) >= 2*T:
BORE_HIP = 26.0       # Hip/knee/ankle bore (with 6x M8 on BCD=60 -> web = 30-13-4.5 = 12.5 >= 12 mm)
BCD_HIP = 60.0
BORE_WAIST = 34.0     # Waist bore (with 6x M8 on BCD=68 -> web = 34-17-4.5 = 12.5 >= 12 mm)
BCD_WAIST = 68.0
BORE_SHOULDER = 24.0  # Shoulder bore (6 mm plate: 6x M8 on BCD=58 -> web = 29-12-4.5 = 12.5 >= 12 mm)
BCD_SHOULDER = 58.0
BORE_ELBOW = 22.0     # Elbow bore (3 mm plate: 6x M6 on BCD=42 -> web = 21-11-3.25 = 6.75 >= 6 mm)
BCD_ELBOW = 42.0
BORE_WRIST = 18.0     # Wrist / neck bore (3 mm plate: 6x M6 on BCD=38 -> web = 19-9-3.25 = 6.75 >= 6 mm)
BCD_WRIST = 38.0
BORE_FINGER = 8.0     # Finger pivot bore (3 mm plate)

# --- Master Humanoid Kinematic Landmarks (mm, world Z from ground Z=0) ---
LEG_X = 115.0          # Half-stance width (left leg +115, right leg -115)
SHOULDER_X = 238.0     # Arm centerline X (left +238, right -238; shoulder span 476 mm)
TORSO_SHOULDER_MOUNT_X = 186.0  # Outer face of torso shoulder mounting plate

# Vertical Z coordinates (total height ~1724 mm = 5'8" adult humanoid stature)
Z_GROUND = 0.0
Z_SOLE_TOP = T_HEAVY            # 6.0
Z_ANKLE_ROLL = 56.0             # Ankle roll axis (Y)
Z_ANKLE_PITCH = 116.0           # Ankle pitch axis (X) -> full 35 deg crouch clearance above roll plate
Z_KNEE = 490.0                  # Knee pitch axis (X)  -> shin length = 376 mm
Z_HIP_PITCH = 868.0             # Hip pitch axis (X)   -> thigh length = 378 mm
Z_HIP_ROLL = 944.0              # Hip roll axis (Y)
Z_HIP_YAW_FACE = 996.0          # Bottom of pelvis deck (hip yaw rotor top at Z=995)
Z_PELVIS_BOT = 996.0
Z_PELVIS_TOP = 1096.0           # Top of pelvis deck (height 100 mm)
Z_WAIST_YAW = 1097.0            # Waist turntable bottom (1 mm clearance above pelvis)
Z_WAIST_PITCH = 1152.0          # Waist pitch axis (X) -> 3 mm clearance above turntable top Z=1103
Z_TORSO_TOP = 1502.0            # Top of torso collar deck
Z_SHOULDER_PITCH = 1446.0       # Shoulder pitch axis (X)
Z_SHOULDER_ROLL = 1446.0        # Shoulder roll axis (Y)
Z_ELBOW = 1166.0                # Elbow pitch axis (X) -> upper arm = 280 mm
Z_WRIST = 906.0                 # Wrist roll axis (Z)  -> forearm = 260 mm
Z_NECK_YAW = 1503.0             # Neck base turntable bottom (1 mm clearance above torso)
Z_NECK_PITCH = 1552.0           # Neck pitch axis (X)
Z_HEAD_TOP = 1724.0             # Crown of head

# --- Lateral X Stack-Up Within Leg (relative to leg centerline ±LEG_X) ---
# Every adjacent pair has exact 1.0 mm axial clearance:
#   Shin spars:     center ±28.0, thickness 6.0 -> [25.0, 31.0]
#   Ankle gimbal:   center ±35.0, thickness 6.0 -> [32.0, 38.0]  (1.0 mm outside shin)
#   Thigh spars:    center ±35.0, thickness 6.0 -> [32.0, 38.0]  (1.0 mm outside shin)
#   Hip pitch ears: center ±42.0, thickness 6.0 -> [39.0, 45.0]  (1.0 mm outside thigh)
SHIN_SPAR_X = 28.0
ANKLE_PITCH_EAR_X = 35.0
THIGH_SPAR_X = 35.0
HIP_PITCH_EAR_X = 42.0

# Fore-aft Y Stack-Up at Ankle Roll & Hip Roll:
#   Ankle gimbal roll plates: center ±52.0, T=6 -> inner ±49.0 (full 35 deg crouch clearance), outer ±55.0
#   Foot roll riser plates:   center ±59.0, T=6 -> inner ±56.0 (1.0 mm clearance), outer ±62.0
ANKLE_GIMBAL_Y = 52.0
FOOT_ROLL_WALL_Y = 59.0

#   Hip roll carrier plates:  center ±54.0, T=6 -> inner ±51.0 (full 90 deg hip pitch clearance), outer ±57.0
#   Hip yaw clevis plates:    center ±61.0, T=6 -> inner ±58.0 (1.0 mm clearance), outer ±64.0
HIP_ROLL_CARRIER_Y = 54.0
HIP_YAW_CLEVIS_Y = 61.0

# --- Lateral / Fore-Aft Stack-Up Within Waist & Torso ---
SPINE_X = 46.0                  # Twin 6 mm torso spine plates -> outer ±49.0
WAIST_PITCH_EAR_X = 53.0        # Twin 6 mm waist clevis ears -> inner ±50.0 (1.0 mm clearance)

# --- Arm Stack-Up (relative to arm centerline ±SHOULDER_X) ---
#   Shoulder yoke inner hub plate: X_world = ±(TORSO_SHOULDER_MOUNT_X + 2 + 3) = ±191
#   Shoulder yoke roll ears: Y = ±37.0, T=6 -> inner ±34.0
#   Upper arm front/back walls: Y = ±31.5, T=3 -> outer ±33.0 (1.0 mm inside shoulder yoke)
#   Upper arm side spars: local x = ±29.5, T=3 -> inner ±28.0 (elbow outer clevis)
#   Forearm side spars:   local x = ±25.5, T=3 -> outer ±27.0 (1.0 mm inside upper arm)
SHOULDER_YOKE_Y = 46.0
UPPER_ARM_WALL_Y = 40.5
UPPER_ARM_SPAR_X = 29.5
FOREARM_SPAR_X = 25.5

# --- Neck & Head Stack-Up ---
NECK_Y = -8.0                   # Neck centerline slight forward offset
NECK_CLEVIS_X = 30.0            # 3 mm neck pitch ears -> inner ±28.5
HEAD_SPINE_X = 26.0             # 3 mm head twin cranium spines -> outer ±27.5 (1.0 mm clearance)

# --- JD's Garage XL CNC Plasma Table Standard Sheet Sizes (mm) ---
SHEET_2X4 = (1219.2, 609.6)     # 48" x 24" (compact XL build)
SHEET_4X8 = (2438.4, 1219.2)    # 96" x 48" (full sheet XL build)
