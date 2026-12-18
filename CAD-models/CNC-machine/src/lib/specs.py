"""Master parametric specification for the PLASMA-XL 4x8 CNC Plasma Table.

100% of structural metal components are flat mild steel plates cuttable on a
2D CNC plasma cutting machine (no structural tubing, no aluminum extrusions,
no press-brake bends, no 3D-printed structural parts, no milled blocks).

Coordinate convention (mm, +Z up):
  X = 0: machine centerline (left rail at -Y_RAIL_X, right rail at +Y_RAIL_X)
  Y = 0: machine midpoint (front at -Y, rear at +Y)
  Z = 0: workshop floor plane (foot baseplates rest on Z = 0)
"""

# ---------------------------------------------------------------------------
# Sheet steel stock gauges (only TWO gauges across the entire machine!)
# ---------------------------------------------------------------------------
T_STRUCT = 5.0          # 5 mm (3/16" nominal) A36 / HRPO mild steel structural plate
T_SHEET = 3.0           # 3 mm (11 ga nominal) A36 mild steel water pan, slats, trays
SLOT_CLR = 0.2          # 0.1 mm per side plasma-cut tab-and-slot assembly clearance
KERF_NOM = 1.5          # Nominal 45A-65A air plasma kerf width (for DFM checks)

# Standard fastener clearance holes (all >= T_STRUCT = 5.0 mm for clean plasma cuts)
HOLE_M5 = 5.5           # NEMA 23 motor mount clearance (1.1 * T_STRUCT)
HOLE_M6 = 6.6           # Secondary / tray / limit switch bracket bolts
HOLE_M8 = 8.5           # 608-2RS bearing axles, carriage bolts, belt clamps
HOLE_M10 = 10.5         # Frame, leg, foot anchor & cross-beam bolts

# 608-2RS roller bearing dimensions (standard COTS skate/idler bearings)
BRG_OD = 22.0
BRG_R = BRG_OD / 2.0    # 11.0 mm
BRG_ID = 8.0
BRG_W = 7.0

# HTD-5M 15 mm belt & 20T drive pulley dimensions (COTS)
BELT_W = 15.0
BELT_THK = 3.8
PULLEY_OD = 31.8        # 20T HTD-5M pitch dia ~31.83 mm
PULLEY_FLANGE_OD = 36.0
PULLEY_W = 20.0

# NEMA 23 stepper motor envelope (COTS)
NEMA23_SQ = 57.0
NEMA23_LEN = 76.0
NEMA23_BOLT_PITCH = 47.14
NEMA23_PILOT_D = 38.5   # 38.1 mm motor boss + 0.4 mm clearance
NEMA23_SHAFT_D = 6.35
NEMA23_SHAFT_LEN = 24.0

# ---------------------------------------------------------------------------
# Machine cutting envelope & primary layout
# ---------------------------------------------------------------------------
CUT_X = 1250.0          # Effective X cutting travel (fits full 4 ft / 1220 mm sheet)
CUT_Y = 2450.0          # Effective Y cutting travel (fits full 8 ft / 2440 mm sheet)
Z_TRAVEL = 120.0        # Powered Z-axis travel
Z_FLOAT_TRAVEL = 20.0   # Floating torch head vertical touch-off travel (IHS)

# ---------------------------------------------------------------------------
# Y-Rail T-topped torsion box beam geometry (Left & Right)
# ---------------------------------------------------------------------------
Y_RAIL_X = 825.0        # Rail centerlines at X = +/- 825 mm
Y_RAIL_LEN = 2920.0     # Fits on a single 5x10 ft (1524 x 3048 mm) plate
Y_RAIL_HALF_LEN = Y_RAIL_LEN / 2.0  # 1460.0 mm

# Lower box section of Y-rail: Z = 755 .. 850 (95 mm tall including top/bottom plates)
Z_LEG_TOP = 755.0
Y_BOX_BOT_Z = Z_LEG_TOP               # 755.0
Y_BOX_WEB_Z0 = Y_BOX_BOT_Z + T_STRUCT # 760.0
Y_BOX_WEB_H = 85.0
Y_BOX_MID_Z0 = Y_BOX_WEB_Z0 + Y_BOX_WEB_H  # 845.0
Y_BOX_MID_Z1 = Y_BOX_MID_Z0 + T_STRUCT     # 850.0
Y_BOX_PLATE_W = 86.0                  # Bottom & mid-deck plate width (+/- 43 mm, >=7.9 mm web margin)
Y_BOX_WEB_OUTER_HALF = 35.0           # Outer faces of lower box webs (+/- 35 mm)
Y_BOX_WEB_INNER_HALF = Y_BOX_WEB_OUTER_HALF - T_STRUCT  # 30.0 mm (60 mm inner cavity)

# Upper guide neck & top rail flange of Y-rail: Z = 850 .. 895
Y_NECK_H = 40.0
Y_NECK_Z0 = Y_BOX_MID_Z1              # 850.0
Y_NECK_Z1 = Y_NECK_Z0 + Y_NECK_H      # 890.0
Y_NECK_OUTER_HALF = 20.0              # Rolled vertical side-guide faces at +/- 20 mm
Y_NECK_INNER_HALF = Y_NECK_OUTER_HALF - T_STRUCT  # 15.0 mm (30 mm inner cavity)
Y_TOP_FLANGE_Z0 = Y_NECK_Z1           # 890.0
Y_TOP_FLANGE_Z1 = Y_TOP_FLANGE_Z0 + T_STRUCT  # 895.0 (rolled top roller track!)
Y_TOP_FLANGE_W = 104.0                # +/- 52 mm (32 mm clear overhang each side of neck)
Y_TOP_FLANGE_HALF = Y_TOP_FLANGE_W / 2.0  # 52.0 mm

# Y-rail internal bulkhead spacing along Y (11 bulkheads spanning -1400 .. +1400)
Y_RAIL_BULKHEAD_YS = tuple(-1400.0 + i * 280.0 for i in range(11))

# ---------------------------------------------------------------------------
# Base frame & 6 interlocking box-column legs
# ---------------------------------------------------------------------------
LEG_YS = (-1320.0, 0.0, 1320.0)       # 3 legs per side (6 total)
FOOT_W = 140.0                        # 140 x 140 mm foot baseplates on Z = 0..5
LEG_Z0 = T_STRUCT                     # 5.0 mm (sits flush on foot plate top)
LEG_Z1 = Z_LEG_TOP                    # 755.0 mm (sits flush under Y-rail bottom plate)
LEG_H = LEG_Z1 - LEG_Z0               # 750.0 mm
LEG_OUTER_W = 80.0                    # 80 x 80 mm interlocking 4-plate box column
LEG_INNER_W = LEG_OUTER_W - 2.0 * T_STRUCT  # 70.0 mm

# Lower perimeter tie rails (box/flanged web beams at Z = 180 .. 250)
TIE_Z0 = 180.0
TIE_H = 70.0
TIE_Z1 = TIE_Z0 + TIE_H               # 250.0

# Transverse water-table support cross-beams (7 beams under water pan, Z = 675..755)
CROSS_YS = (-1320.0, -880.0, -440.0, 0.0, 440.0, 880.0, 1320.0)
CROSS_Z0 = 675.0
CROSS_Z1 = Z_LEG_TOP                  # 755.0
CROSS_H = CROSS_Z1 - CROSS_Z0         # 80.0 mm
CROSS_HALF_SPAN = Y_RAIL_X - Y_BOX_WEB_OUTER_HALF  # 790.0 mm (meets Y-rail inner web)

# ---------------------------------------------------------------------------
# Water table pan, comb bars & sacrificial slats
# ---------------------------------------------------------------------------
PAN_W = 1480.0                        # X = -740 .. +740 mm
PAN_HALF_W = PAN_W / 2.0              # 740.0 mm
PAN_L = 2660.0                        # Y = -1330 .. +1330 mm
PAN_HALF_L = PAN_L / 2.0              # 1330.0 mm
PAN_BOT_Z0 = Z_LEG_TOP                # 755.0 mm (rests directly on cross-beams!)
PAN_BOT_Z1 = PAN_BOT_Z0 + T_SHEET     # 758.0 mm
PAN_WALL_H = 102.0                    # Top rim at Z = 860.0 mm
PAN_TOP_Z = PAN_BOT_Z1 + PAN_WALL_H   # 860.0 mm

# Sacrificial slats (27 slats spaced 100 mm along Y from -1300 to +1300)
SLAT_YS = tuple(-1300.0 + i * 100.0 for i in range(27))
SLAT_L = 1410.0                       # X = -705 .. +705 mm (supports 1220 mm sheet easily)
SLAT_H = 75.0                         # Top cutting edge sits at Z_BED = 860.0 mm
Z_BED = 860.0                         # Workpiece bottom surface datum
SLAT_Z0 = Z_BED - SLAT_H              # 785.0 mm (27 mm above water pan bottom)
SLAT_COMB_XS = (-660.0, 0.0, 660.0)   # 3 longitudinal comb bars support all 27 slats

# Splash / spark shields along inboard edges of water pan (protect Y-rails)
SHIELD_X = PAN_HALF_W + T_SHEET       # 743.0 mm (bolted to pan outer wall, clear of carriages)
SHIELD_Z0 = 810.0
SHIELD_Z1 = 915.0

# ---------------------------------------------------------------------------
# Y-Axis Carriages & Gantry Risers (Left & Right, swept-back balanced geometry!)
# Lower roller base centered at Y = Y_CAR_Y_OFFSET (-80 mm) so the front-mounted
# plasma torch (Y = -205 mm) sits INSIDE the roller wheelbase (-210..+50 mm) and
# achieves a full 2440 mm (8 ft) cut stroke 100% inside the 2600 mm slat bed!
# ---------------------------------------------------------------------------
Y_CAR_Y_OFFSET = -80.0                # Lower carriage center relative to X-beam Y=0
Y_CAR_LEN = 340.0                     # Total carriage length along Y (-250..+90 mm)
Y_CAR_HALF_LEN = Y_CAR_LEN / 2.0      # 170.0 mm
Y_CAR_CHEEK_GAP = 58.0                # Inner face of cheek plates from Y_RAIL_X (+/- 58 mm)
# Outboard cheek: |X| = 825 + 58 .. 825 + 63 = 883 .. 888 mm
# Inboard cheek:  |X| = 825 - 63 .. 825 - 58 = 762 .. 767 mm
Y_CAR_OUT_INNER = Y_RAIL_X + Y_CAR_CHEEK_GAP               # 883.0 mm
Y_CAR_OUT_OUTER = Y_CAR_OUT_INNER + T_STRUCT               # 888.0 mm
Y_CAR_IN_OUTER = Y_RAIL_X - Y_CAR_CHEEK_GAP                # 767.0 mm
Y_CAR_IN_INNER = Y_CAR_IN_OUTER - T_STRUCT                 # 762.0 mm

# Y-carriage roller coordinates (relative to Y_RAIL_X and carriage Y_c)
Y_TOP_BRG_Z = Y_TOP_FLANGE_Z1 + BRG_R                      # 906.0 mm (rides on Z=895)
Y_BOT_BRG_Z = Y_TOP_FLANGE_Z0 - BRG_R                      # 879.0 mm (rides on Z=890)
Y_TB_BRG_DY = 130.0                                        # 260 mm roller wheelbase
Y_TB_BRG_DX = 36.0                                         # Centered on 32 mm rail overhang
Y_SIDE_BRG_Z = 870.0                                       # Mid-height of 850..890 neck
Y_SIDE_BRG_DY = 80.0                                       # 160 mm wheelbase, clears TB rollers
Y_SIDE_BRG_DX = Y_NECK_OUTER_HALF + BRG_R                  # 31.0 mm (touches neck at +/- 20)
Y_SIDE_SHELF_Z0 = 875.5                                    # 2.0 mm washer above side roller top (873.5)
Y_SIDE_SHELF_Z1 = Y_SIDE_SHELF_Z0 + T_STRUCT               # 880.5 mm (9.5 mm below Z=890 flange)

# Y-carriage vertical extent & Y-axis belt drive geometry
Y_CAR_OUT_Z0 = 765.0                  # Extends down outboard to hold NEMA 23 & belt idlers
Y_CAR_IN_Z0 = 860.0                   # Stays above water table & cross-beams inboard!
Y_CAR_TOP_BRIDGE_Z0 = 922.0           # 5 mm above top roller crown (917.0)
Y_CAR_TOP_BRIDGE_Z1 = Y_CAR_TOP_BRIDGE_Z0 + T_STRUCT       # 927.0 mm
Y_RISER_TOP_Z = 1145.0                # Top of gantry riser tower (>= 9.9 mm margin above top slot)

# Y-axis omega belt drive (outboard side of Y-rail lower box)
Y_BELT_PULLEY_Z = 820.0               # Pulley crown at 835.9 (9.1 mm below Z=845 deck)
Y_BELT_IDLER_Z = 788.0                # Idlers at Y_c +/- 34 mm
Y_BELT_IDLER_DY = 44.0
Y_BELT_RUN_Z = Y_BELT_IDLER_Z - BRG_R - BELT_THK / 2.0     # ~775.1 mm straight run
Y_BELT_X_CENTER = Y_RAIL_X + 49.0     # Centered between web (+35) and cheek (+58)

# ---------------------------------------------------------------------------
# X-Axis Gantry Torsion-Box Beam (spans between Left & Right Y-carriages)
# ---------------------------------------------------------------------------
X_BEAM_HALF_LEN = Y_CAR_OUT_INNER     # 883.0 mm (total 1766 mm, butts inside outboard cheeks!)
X_BEAM_LEN = 2.0 * X_BEAM_HALF_LEN    # 1766.0 mm
X_BEAM_Z0 = 1015.0                    # Bottom guide flange underside (rolled roller track!)
X_BEAM_BOT_Z1 = X_BEAM_Z0 + T_STRUCT  # 1020.0 mm
X_BEAM_TOP_Z0 = 1130.0
X_BEAM_Z1 = X_BEAM_TOP_Z0 + T_STRUCT  # 1135.0 mm (top guide flange top face!)
X_BEAM_WEB_H = X_BEAM_TOP_Z0 - X_BEAM_BOT_Z1               # 110.0 mm
X_BEAM_FLANGE_D = 140.0               # Y = -70 .. +70 mm
X_BEAM_FLANGE_HALF = X_BEAM_FLANGE_D / 2.0                 # 70.0 mm
X_BEAM_WEB_OUTER_HALF = 40.0          # Rolled front/rear web faces at Y = +/- 40 mm
X_BEAM_WEB_INNER_HALF = X_BEAM_WEB_OUTER_HALF - T_STRUCT   # 35.0 mm (70 mm box cavity)
X_BEAM_BULKHEAD_XS = (-700.0, -500.0, -300.0, -100.0, 100.0, 300.0, 500.0, 700.0)

# ---------------------------------------------------------------------------
# X-Axis Carriage (wraps X-gantry beam, carries Z-axis on front face)
# ---------------------------------------------------------------------------
X_CAR_W = 220.0                       # Width along X (+/- 110 mm)
X_CAR_HALF_W = X_CAR_W / 2.0          # 110.0 mm
X_CAR_CHEEK_GAP = 75.0                # Inner face of front/rear plates at Y = +/- 75 mm
X_CAR_FRONT_Y1 = -X_CAR_CHEEK_GAP                          # -75.0 mm
X_CAR_FRONT_Y0 = X_CAR_FRONT_Y1 - T_STRUCT                 # -80.0 mm
X_CAR_REAR_Y0 = X_CAR_CHEEK_GAP                            # +75.0 mm
X_CAR_REAR_Y1 = X_CAR_REAR_Y0 + T_STRUCT                   # +80.0 mm

X_TOP_BRG_Z = X_BEAM_Z1 + BRG_R                            # 1146.0 mm (top at 1157)
X_BOT_BRG_Z = X_BEAM_Z0 - BRG_R                            # 1004.0 mm (bottom at 993)
X_TB_BRG_DX = 85.0                                         # 170 mm wheelbase along X
X_TB_BRG_DY = 55.0                                         # Centered on 30 mm flange overhang
X_CAR_TOP_TIE_Z0 = 1162.0                                  # 5 mm above top roller crown
X_CAR_TOP_TIE_Z1 = X_CAR_TOP_TIE_Z0 + T_STRUCT             # 1167.0 mm
X_CAR_BOT_TIE_Z1 = 988.0                                   # 5 mm below bottom roller
X_CAR_BOT_TIE_Z0 = X_CAR_BOT_TIE_Z1 - T_STRUCT             # 983.0 mm (123 mm above Z_BED!)

# X-carriage lateral thrust rollers (ride on front/rear gantry webs Y = +/- 40)
X_THRUST_BRG_Z = 1048.0               # Lower half of web, clear of rear belt drive
X_THRUST_BRG_DX = 75.0
X_THRUST_BRG_DY = X_BEAM_WEB_OUTER_HALF + BRG_R            # 51.0 mm
X_THRUST_SHELF_Z1 = 1042.5            # 2.0 mm below thrust roller bottom (1044.5)
X_THRUST_SHELF_Z0 = X_THRUST_SHELF_Z1 - T_STRUCT           # 1037.5 mm

# X-axis omega belt drive (sheltered on rear web face of X-gantry, upper half)
X_BELT_PULLEY_Z = 1106.0              # Crown at 1121.9 (8.1 mm below Z=1130 top flange)
X_BELT_IDLER_Z = 1084.0               # Idlers at X_c +/- 34 mm
X_BELT_IDLER_DX = 44.0
X_BELT_Y_CENTER = 58.0                # Centered between rear web (+40) and rear cheek (+75)

# ---------------------------------------------------------------------------
# Z-Axis Powered Slide & Floating Plasma Torch Head (front of X-carriage)
# ---------------------------------------------------------------------------
# Z-spine fixed to X-carriage front plate (Y = -80 mm)
Z_SPINE_Z0 = 960.0
Z_SPINE_Z1 = 1240.0                   # 280 mm tall Z-axis spine
Z_SPINE_H = Z_SPINE_Z1 - Z_SPINE_Z0   # 280.0 mm
Z_SPINE_RAIL_W = 130.0                # Front guide plate width (X = +/- 65 mm)
Z_SPINE_WEB_OUTER_HALF = 35.0         # Twin vertical webs (outer rolled faces at X = +/- 35)
Z_SPINE_Y_BACK = X_CAR_FRONT_Y0       # -80.0 mm (mates flush to X-carriage front)
Z_SPINE_WEB_D = 40.0                  # Webs run Y = -120 .. -80 mm
Z_SPINE_RAIL_Y1 = Z_SPINE_Y_BACK - Z_SPINE_WEB_D           # -120.0 mm
Z_SPINE_RAIL_Y0 = Z_SPINE_RAIL_Y1 - T_STRUCT               # -125.0 mm (front rolled face!)
Z_SCREW_Y = -100.0                    # Tr12 leadscrew centerline inside Z-spine cavity
Z_SCREW_D = 12.0

# Z-carriage (moves Z_TRAVEL = 120 mm vertically; as-built at z_axis = 0 = top retracted!)
# Carriage spans 140 mm vertically; at z_axis = 0 (top), Z_car_mid = 1150 -> Z = 1080 .. 1220
# At z_axis = 120 (bottom), Z_car_mid = 1030 -> Z = 960 .. 1100 (stays on 960..1240 spine!)
Z_CAR_H = 140.0
Z_CAR_HALF_H = Z_CAR_H / 2.0          # 70.0 mm
Z_CAR_TOP_MID_Z = 1150.0              # Carriage center at z_axis = 0 (retracted top)
Z_CAR_FRONT_Y1 = Z_SPINE_RAIL_Y0 - 26.0                    # -151.0 mm (clears front rollers at -136)
Z_CAR_FRONT_Y0 = Z_CAR_FRONT_Y1 - T_STRUCT                 # -156.0 mm
Z_CAR_SIDE_INNER_X = Z_SPINE_RAIL_W / 2.0 + 6.0            # 71.0 mm (6 mm clear of spine rail)
Z_CAR_SIDE_OUTER_X = Z_CAR_SIDE_INNER_X + T_STRUCT         # 76.0 mm
Z_FB_BRG_DZ = 50.0                    # 100 mm vertical roller wheelbase
Z_FB_BRG_X = 50.0                     # Centered on 30 mm spine overhang (35..65)
Z_FRONT_BRG_Y = Z_SPINE_RAIL_Y0 - BRG_R                    # -136.0 mm (rides on Y=-125)
Z_BACK_BRG_Y = Z_SPINE_RAIL_Y1 + BRG_R                     # -109.0 mm (rides on Y=-120)
Z_SIDE_BRG_X = Z_SPINE_WEB_OUTER_HALF + BRG_R              # 46.0 mm (rides on X=+/-35 web!)
Z_SIDE_BRG_Y = -100.0                 # Mid-depth of spine web (-120..-80)
Z_SIDE_BRG_DZ = 0.0                   # Centered vertically between top/bottom FB rollers

# Floating Head & Machine Plasma Torch (front of Z-carriage, Y < -156 mm)
# Slides +20 mm upward on touch-off (z_float = 0..20 mm)
FLOAT_PLATE_Y1 = Z_CAR_FRONT_Y0 - 14.0                     # -170.0 mm (14 mm slider gap)
FLOAT_PLATE_Y0 = FLOAT_PLATE_Y1 - T_STRUCT                 # -175.0 mm
FLOAT_H = 130.0
FLOAT_W = 110.0
TORCH_Y = -205.0                      # Plasma torch centerline in front of floating head
TORCH_BODY_D = 35.0                   # Standard machine plasma torch barrel (Duramax style)
TORCH_BODY_L = 180.0
TORCH_NOZZLE_L = 55.0
# At z_axis = 0 (retracted top) and z_float = 0:
# Torch tip sits at Z = 980.0 mm (120.0 mm above Z_BED = 860.0 mm!)
# At z_axis = 120.0 (full plunge): torch tip touches Z = 860.0 mm (slats)!
TORCH_TIP_Z_AT_HOME = Z_BED + Z_TRAVEL                     # 980.0 mm

# ---------------------------------------------------------------------------
# Kinematic joint ranges (world-consistent signs)
# Torch Y = y_gantry + TORCH_Y (-205 mm):
#   At Y_JOINT_MIN = -1085 -> torch at Y = -1290 (10 mm inside front slat -1300!)
#   At Y_JOINT_MAX = +1355 -> torch at Y = +1150 (150 mm inside rear slat +1300!)
#   Total Y cutting travel = 2440.0 mm (full 8 ft sheet) 100% over water table!
# ---------------------------------------------------------------------------
Y_JOINT_MIN = -1085.0
Y_JOINT_MAX = 1355.0
X_JOINT_MIN = -CUT_X / 2.0            # -625.0 mm
X_JOINT_MAX = CUT_X / 2.0             # +625.0 mm
Z_JOINT_MIN = 0.0                     # 0.0 mm = fully retracted up (torch tip Z=980)
Z_JOINT_MAX = Z_TRAVEL                # 120.0 mm = plunged down to bed (torch tip Z=860)
Z_FLOAT_MIN = 0.0                     # 0.0 mm = normal resting down
Z_FLOAT_MAX = Z_FLOAT_TRAVEL          # 20.0 mm = pushed upward on touch-off

# ---------------------------------------------------------------------------
# Color / finish palette (distinct, authentic shop aesthetic)
# ---------------------------------------------------------------------------
COL_FRAME = "#2D343B"          # Charcoal powder-coated 5 mm structural frame & legs
COL_RAIL_GUIDE = "#A4AEB8"     # Bare rolled HRPO steel guide tracks & flanges
COL_GANTRY = "#D95D1E"         # Signature industrial plasma-orange gantry & carriages
COL_Z_HEAD = "#E07A2F"         # Lighter safety amber-orange Z-carriage & floating head
COL_PAN = "#3A424A"            # Dark slate 3 mm water table pan & shields
COL_SLATS = "#858F99"          # Raw mild steel sacrificial cutting slats
COL_TRAY = "#49535E"           # Cable drag-chain trays & control console bracket
COL_COTS_MOTOR = "#1F2328"     # Matte black NEMA 23 stepper body
COL_COTS_BEARING = "#C9D1D9"   # Chrome steel 608-2RS bearings & shafts
COL_COTS_BELT = "#1B1E22"      # Reinforced black HTD-5M belt
COL_COTS_PULLEY = "#B8C2CC"    # Aluminum HTD-5M pulleys
COL_COTS_TORCH = "#252B33"     # Machine torch body
COL_COTS_COPPER = "#C87D4B"    # Copper plasma torch nozzle / retaining cap
