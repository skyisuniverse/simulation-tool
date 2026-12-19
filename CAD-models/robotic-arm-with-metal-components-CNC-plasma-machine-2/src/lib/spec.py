"""Single source of truth for the PLASMA-6R-1350 CNC-plasma-cut 6-DOF robotic arm.

All dimensions are in millimetres (+Z up, +X forward at as-built zero pose).
Every structural metal component is a flat CNC-plasma-cut mild steel plate in one
of two standard thicknesses:
  - T_HEAVY = 8.0 mm (base, turret, primary cheeks, structural bulkheads)
  - T_STD   = 5.0 mm (box skins, internal ribs, gussets, motor mounts, wrist, clamp)

Keep this module free of build123d imports so model scripts stay lazy.
"""

# ==============================================================================
# Stock mild steel plate thicknesses & CNC plasma cutting clearances
# ==============================================================================
T_HEAVY = 8.0          # Primary structural plates (5/16" equiv.)
T_STD = 5.0            # Secondary box skins, ribs, wrist, brackets (3/16" equiv.)
PLASMA_KERF = 1.5      # Typical 60A-65A CNC plasma kerf on 5-8 mm mild steel
SLOT_CLR = 0.35        # Per-side tab-in-slot assembly clearance (0.7 mm total)
TAB_UNDERCUT = 0.5     # Tab stops 0.5 mm short of far face to leave a weld pocket

# Derived slot widths (strictly >= mating plate thickness)
SLOT_W_HEAVY = T_HEAVY + 2.0 * SLOT_CLR   # 8.7 mm (for 8 mm tab in 8 or 5 mm plate)
SLOT_W_STD = T_STD + 2.0 * SLOT_CLR       # 5.7 mm (for 5 mm tab in 5 mm plate ONLY)

# ==============================================================================
# Bolt clearance hole diameters (all >= plate thickness & plasma-friendly)
# ==============================================================================
HOLE_M5 = 5.5          # 5 mm plate only (NEMA 23)
HOLE_M6 = 6.6          # 5 mm plate (PLF060 / PLF090 / NEMA 34)
HOLE_M8 = 9.0          # 5 or 8 mm plate (ISO-80 flange, J4 slew, torch clamp)
HOLE_M10 = 11.0        # 5 or 8 mm plate (J1 slew, UCF206, UCFL204)
HOLE_M12 = 13.0        # 8 mm plate (UCF208)
HOLE_M14 = 15.0        # 8 mm plate (base floor/table anchors)

# ==============================================================================
# Link 0: Stationary Base Pedestal (Z = 0 to Z_BASE_TOP)
# ==============================================================================
BASE_FOOT_W = 460.0        # Base anchor plate overall width/depth (chamfered square)
BASE_FOOT_CHAMFER = 75.0   # Corner chamfer creating an octagonal base footprint
BASE_ANCHOR_PITCH = 380.0  # 8 anchor holes on perimeter (4 corners + 4 mid-sides)
BASE_COL_W = 224.0         # Inner square pedestal box width (walls at +-116, outer 240 mm)
Z_BASE_TOP = 220.0         # Top surface of Base Top Mounting Ring (8 mm plate)
BASE_TOP_RING_OD = 320.0   # Base top ring outer diameter (supports J1 slew + tabs)
BASE_CABLE_BORE = 136.0    # Central cable pass-through bore

# ==============================================================================
# J1: Waist Slewing Ring & External Gear Pinion Drive
# ==============================================================================
J1_SLEW_H = 44.0           # Slewing ring total height (Z = 220 .. 264)
J1_SLEW_GEAR_OD = 300.0    # External gear pitch/tip OD on outer rotating ring
J1_SLEW_BODY_OD = 276.0    # Outer ring body OD
J1_SLEW_ID = 160.0         # Inner ring bore ID
J1_SLEW_IN_BCD = 196.0     # 12x M10 bolts into Base Top Ring
J1_SLEW_OUT_BCD = 248.0    # 12x M10 bolts into Turret Floor Plate
J1_PINION_PD = 52.0        # Spur pinion pitch diameter (module 4, 13T -> 52 mm; gear 75T -> 300 mm)
J1_PINION_X = -(J1_SLEW_GEAR_OD + J1_PINION_PD) / 2.0  # -176.0 mm (mounted on rear of Base!)
Z_TURRET_BOT = Z_BASE_TOP + J1_SLEW_H                  # 264.0 mm
J1_RANGE = (-170.0, 170.0)

# ==============================================================================
# Link 1: Rotating Turret & J2 Shoulder Station
# ==============================================================================
X_J2 = 110.0               # Forward shoulder offset (+X)
Z_J2 = 460.0               # Shoulder axis height (+Z)
TURRET_IN_W = 180.0        # Clear inner spacing between 8 mm Turret Cheeks (Y = +-90)
TURRET_OUT_W = TURRET_IN_W + 2.0 * T_HEAVY             # 196.0 mm (Y = +-98)
TURRET_REAR_X = -232.0     # Rear extent of turret tail / J2 motor bay
TURRET_FLOOR_Z = Z_TURRET_BOT                          # Bottom of 8 mm turret floor plate
J2_SHAFT_D = 40.0          # Hardened steel shoulder shaft diameter
J2_UCF_BOLT_SQ = 102.0     # UCF208 4-bolt square pitch (M12 = 13 mm holes)
J2_UCF_HOUSING_SQ = 130.0  # UCF208 outer housing size
J2_UCF_H = 40.0            # UCF208 flange+bearing standoff from cheek face (Y = +-98 -> +-138)
J2_PULLEY_BIG_D = 152.0    # 60T HTD 8M driven pulley OD on +Y shaft end
J2_PULLEY_SM_D = 51.0      # 20T HTD 8M driver pulley OD (3:1 belt reduction)
J2_BELT_W = 30.0           # HTD 8M belt width
J2_BELT_Y = TURRET_OUT_W / 2.0 + J2_UCF_H + 4.0 + J2_BELT_W / 2.0  # +157.0 mm
J2_MOTOR_X = -140.0        # J2 gearbox axis X on +Y side of turret rear
J2_MOTOR_Z = 355.0         # J2 gearbox axis Z (center dist ~271.2 mm to J2)
J2_RANGE = (-45.0, 95.0)

# ==============================================================================
# Link 2: Lower Arm Box-Section Weldment & J3 Elbow Station
# ==============================================================================
L2 = 560.0                 # Center-to-center length J2 -> J3
X_J3 = X_J2                # 110.0 mm
Z_J3 = Z_J2 + L2           # 1020.0 mm
L2_CHEEK_CLEAR = 8.0       # Side clearance inside Turret cheeks (each side)
L2_OUT_W = TURRET_IN_W - 2.0 * L2_CHEEK_CLEAR          # 164.0 mm (Y = +-82)
L2_IN_W = L2_OUT_W - 2.0 * T_HEAVY                     # 148.0 mm (Y = +-74)
L2_DEPTH_BOT = 170.0       # X depth near shoulder (tapers toward elbow)
L2_DEPTH_TOP = 136.0       # X depth near elbow
J3_SHAFT_D = 30.0          # Hardened steel elbow shaft diameter
J3_UCF_BOLT_SQ = 83.0      # UCF206 4-bolt square pitch (M10 = 11 mm holes)
J3_UCF_HOUSING_SQ = 108.0  # UCF206 outer housing size
J3_UCF_H = 34.0            # UCF206 standoff from L2 cheek face (Y = +-82 -> +-116)
J3_PULLEY_BIG_D = 114.0    # 72T HTD 5M driven pulley OD on -Y shaft end
J3_PULLEY_SM_D = 38.0      # 24T HTD 5M driver pulley OD (3:1 belt reduction)
J3_BELT_W = 24.0           # HTD 5M belt width
J3_BELT_Y = -(L2_OUT_W / 2.0 + J3_UCF_H + 4.0 + J3_BELT_W / 2.0)   # -132.0 mm
J3_MOTOR_X = X_J3          # 110.0 mm (centered along Lower Arm spine!)
J3_MOTOR_Z = Z_J2 + 210.0  # 670.0 mm (210 mm above J2, clears turret; CD = 350 mm to J3!)
J3_RANGE = (-100.0, 48.0)

# ==============================================================================
# Link 3: Forearm Box-Section Weldment & J4 Forearm Roll Station
# ==============================================================================
Z_J4 = Z_J3 + 70.0         # 1090.0 mm (+70 mm industrial elbow step-up!)
L3_CHEEK_CLEAR = 8.0       # Side clearance inside Lower Arm cheeks (each side)
L3_OUT_W = L2_IN_W - 2.0 * L3_CHEEK_CLEAR              # 132.0 mm (Y = +-66)
L3_IN_W = L3_OUT_W - 2.0 * T_HEAVY                     # 116.0 mm (Y = +-58)
L3_REAR_X = X_J3 - 85.0    # +25.0 mm (rear cap behind J3)
L3_FRONT_X = 430.0         # Front face of Forearm J4 mounting bulkhead
L3_BOX_H = 148.0           # Forearm box height centered on Z_J4 (Z = 1016 .. 1164)
# J4 Slewing / Turntable Bearing bolted to Forearm front face (X = 430 .. 454)
J4_SLEW_H = 24.0
J4_SLEW_OD = 160.0         # Outer rotating flange diameter
J4_SLEW_ID = 60.0          # Central hollow bore diameter
J4_SLEW_IN_BCD = 92.0      # 8x M6 bolts into Forearm front bulkhead (>=11.8 mm web to cheek slots)
J4_SLEW_OUT_BCD = 136.0    # 8x M8 bolts into Wrist Yoke rear flange
X_J4_FACE = L3_FRONT_X + J4_SLEW_H                     # 454.0 mm
J4_RANGE = (-180.0, 180.0)

# ==============================================================================
# Link 4: Wrist Roll Yoke & J5 Wrist Pitch Station
# ==============================================================================
X_J5 = 630.0               # Wrist pitch axis X (L3 horiz = 520 mm from J3!)
Z_J5 = Z_J4                # 1090.0 mm
YOKE_IN_W = 96.0           # Clear inner width between 5 mm Yoke cheeks (Y = +-48)
YOKE_OUT_W = YOKE_IN_W + 2.0 * T_STD                   # 106.0 mm (Y = +-53)
J5_SHAFT_D = 20.0          # Wrist pitch steel shaft diameter
J5_UCFL_PITCH = 90.0       # UCFL204 2-bolt oval bearing hole spacing (M10 = 11 mm)
J5_UCFL_H = 26.0           # UCFL204 standoff from Yoke cheek face (Y = +-53 -> +-79)
J5_PULLEY_BIG_D = 64.0     # 40T HTD 5M driven pulley OD on +Y shaft end
J5_PULLEY_SM_D = 32.0      # 20T HTD 5M driver pulley OD (2:1 belt reduction)
J5_BELT_W = 16.0           # HTD 5M belt width
J5_BELT_Y = YOKE_OUT_W / 2.0 + J5_UCFL_H + 4.0 + J5_BELT_W / 2.0   # +91.0 mm
J5_MOTOR_X = 520.0         # J5 gearbox mounted on +Y side of Wrist Yoke (CD = 110 mm to J5)
J5_MOTOR_Z = Z_J5          # 1090.0 mm
J5_RANGE = (-105.0, 105.0)

# ==============================================================================
# Link 5: Wrist Pitch Housing & J6 Tool Flange Station
# ==============================================================================
L5_CHEEK_CLEAR = 6.0       # Side clearance inside Wrist Yoke (each side)
L5_OUT_W = YOKE_IN_W - 2.0 * L5_CHEEK_CLEAR            # 84.0 mm (Y = +-42)
L5_IN_W = L5_OUT_W - 2.0 * T_STD                       # 74.0 mm (Y = +-37)
L5_REAR_X = X_J5 - 28.0    # 602.0 mm (clears Wrist Yoke rear plate at X = 462 mm!)
L5_FRONT_X = 770.0         # Front face of Link 5 J6 motor bulkhead (length = 168 mm)
L5_H = 84.0                # Square 84x84 mm welded 5 mm box around Z_J5
X_J6_FLANGE = 796.0        # Back face of Tool Flange (24 mm clamped hub clears J6 shaft tip at 795.5!)
J6_RANGE = (-180.0, 180.0)

# ==============================================================================
# Link 6: ISO 9409-1-80-6-M8 Tool Flange & Plasma-Cut CNC Torch Mount
# ==============================================================================
FLANGE_OD = 116.0          # ISO-80 flange outer diameter (5 mm double-plate or 5 mm plate)
FLANGE_ISO_BCD = 80.0      # 6x M8 (9.0 mm) holes on 80 mm bolt circle
FLANGE_HUB_BCD = 40.0      # 4x M6 (6.6 mm) holes on 40 mm bolt circle (clocked 45 deg)
FLANGE_T = T_STD           # 5.0 mm mild steel
TORCH_MOUNT_LEN = 120.0    # Plasma-cut split-clamp weldment length forward of flange
TORCH_BARREL_D = 35.0      # Standard machine plasma torch barrel OD (PrimeWeld/Hypertherm)
TORCH_LEN = 215.0          # Total machine plasma torch length from rear cable nut to tip
TOOL_TIP_X = X_J6_FLANGE + FLANGE_T + 185.0            # ~962 mm at zero pose -> ~1,400+ mm reach!

# ==============================================================================
# COTS Planetary Gearbox & Stepper Envelope Dimensions
# ==============================================================================
# PLF090 + NEMA 34 (for J1, J2, J3)
PLF090_FLANGE = 90.0       # 90x90 mm square gearbox flange
PLF090_BOLT_SQ = 70.0      # 4x M6 (6.6 mm) on 70x70 mm square
PLF090_PILOT_D = 60.0      # 60 mm output pilot diameter (web = 16.2 mm!)
PLF090_BOX_LEN = 72.0      # Gearbox body length
NEMA34_FLANGE = 86.0       # 86x86 mm NEMA 34 stepper body
NEMA34_LEN = 86.0          # Compact 6.0 Nm NEMA 34 length (fits cleanly inside L2 & turret)
PLF090_SHAFT_D = 20.0      # Output shaft diameter
PLF090_SHAFT_L = 36.0      # Output shaft protrusion

# PLF060 + NEMA 23 (for J4, J5, J6)
PLF060_FLANGE = 60.0       # 60x60 mm square gearbox flange
PLF060_BOLT_SQ = 52.0      # 4x M5/M6 (6.0 mm) on 52x52 mm square (r=36.77, pilot r=20 -> web 13.77!)
PLF060_PILOT_D = 40.0      # 40 mm output pilot diameter
PLF060_BOX_LEN = 48.0      # Compact single-stage planetary gearbox length
NEMA23_FLANGE = 56.4       # 56.4x56.4 mm NEMA 23 stepper body
NEMA23_LEN = 56.0          # Compact 2.0 Nm NEMA 23 length (total 104 mm -> fits inside L5!)
PLF060_SHAFT_D = 14.0      # Output shaft diameter
PLF060_SHAFT_L = 26.0      # Output shaft protrusion

# ==============================================================================
# Visual Appearance Palette (Industrial Plasma-Cut Steel + JD's Garage Accents)
# ==============================================================================
COLOR_STEEL_HEAVY = "#7c8896"     # Shot-blasted 8 mm structural mild steel plate
COLOR_STEEL_STD = "#abb6c2"       # Bright plasma-cut 5 mm mild steel plate
COLOR_STEEL_ACCENT = "#e85d1a"    # Safety-orange JD's-Garage powder-coated accent plates
COLOR_CAST_IRON = "#3e4650"       # Bearing housings / slewing rings
COLOR_MOTOR_BLK = "#252930"       # Stepper motor bodies
COLOR_GEARBOX_SLV = "#a8b2bc"     # Anodized/machined planetary gearbox housings
COLOR_SHAFT_CHROME = "#d4dce4"    # Hardened ground steel shafts
COLOR_BELT_RUBBER = "#262a30"     # Neoprene HTD timing belts
COLOR_PULLEY_ALU = "#bcc6d0"      # Machined aluminum HTD pulleys
COLOR_TORCH_BODY = "#2f343c"      # Machine plasma torch body
COLOR_COPPER = "#d47c38"          # Plasma torch copper nozzle / consumables
