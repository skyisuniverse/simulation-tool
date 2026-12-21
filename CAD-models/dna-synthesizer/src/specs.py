"""Shared dimensional specifications and layout datums for the Benchtop DNA Synthesizer.

All dimensions are in millimetres, +Z up, world origin (0, 0, 0) at center of bench footprint.
Plain numeric constants and tuples only (no build123d kernel objects at module import time).
"""

# ---------------------------------------------------------------------------
# 1. Global Benchtop Envelope
# ---------------------------------------------------------------------------
ENVELOPE_W = 580.0   # X: -290 .. +290 mm
ENVELOPE_D = 420.0   # Y: -210 .. +210 mm
ENVELOPE_H = 274.0   # Z: 0 .. 274 mm (closed canopy crown)

FOOT_H = 12.0
FOOT_DIA = 32.0
FOOT_POSITIONS = [
    (-248.0, -168.0),
    (248.0, -168.0),
    (-248.0, 168.0),
    (248.0, 168.0),
]

# Lower power/electronics sub-chassis
SUBCHASSIS_W = 568.0
SUBCHASSIS_Y_MIN = -154.0
SUBCHASSIS_Y_MAX = 198.0
SUBCHASSIS_Z0 = FOOT_H           # 12.0
SUBCHASSIS_Z1 = 56.0             # 44.0 mm tall

# Main optical-grade anodized aluminum deck plate
DECK_W = 556.0                   # X: -278 .. +278
DECK_Y_MIN = -154.0
DECK_Y_MAX = 194.0
DECK_Z0 = SUBCHASSIS_Z1          # 56.0
DECK_Z1 = 64.0                   # 8.0 mm thick; all modules mount at Z = 64.0

# Side panels & rear spine
SIDE_WALL_T = 12.0
SIDE_X_OUTER = ENVELOPE_W / 2.0  # 290.0
SIDE_X_INNER = SIDE_X_OUTER - SIDE_WALL_T  # 278.0
SIDE_Y_MIN = -154.0
SIDE_Y_MAX = 198.0
SIDE_Z0 = DECK_Z0                # 56.0
SIDE_SKIRT_Z1 = 110.0            # Low side apron for 3-sided panoramic glass hood
SIDE_Z1 = 262.0

REAR_SPINE_Y0 = 138.0
REAR_SPINE_Y1 = 198.0
REAR_SPINE_Z0 = DECK_Z1          # 64.0
REAR_SPINE_Z1 = 262.0

# Front sloped HMI console apron
FRONT_APRON_Y_FRONT = -216.0
FRONT_APRON_Y_BACK = -154.0
FRONT_APRON_Z0 = FOOT_H          # 12.0
FRONT_APRON_Z_FRONT = 40.0       # Lower vertical nose height
FRONT_APRON_Z_TOP = 108.0        # Top lip meeting canopy front

# Articulated Panoramic Canopy
CANOPY_HINGE_Y = 186.0
CANOPY_HINGE_Z = 268.0
CANOPY_HINGE_AXIS = ((0.0, CANOPY_HINGE_Y, CANOPY_HINGE_Z), (-1.0, 0.0, 0.0))
CANOPY_OPEN_MAX_DEG = 68.0
CANOPY_W_OUTER = 576.0           # Wraps cleanly over lower side skirts (X: -288 .. +288)
CANOPY_FRAME_T = 10.0            # Anodized arch frame width -> inner clearance X: -278 .. +278
CANOPY_ROOF_Z = 266.0            # Crown roof height (interior underside ~254 mm)
CANOPY_BEND_Y = -136.0           # Crisp steep front window bevel giving full furnace headroom
CANOPY_FRONT_Y = -158.0
CANOPY_FRONT_Z = 111.5           # 1.5 mm clearance above side skirts (110) & front apron (108)

# ---------------------------------------------------------------------------
# 2. Station 1 (Left Bay): Reagent Vials, Pumps, Waste & Enzymatic DNA Synth
# ---------------------------------------------------------------------------
REAGENT_BLOCK_X0 = -256.0
REAGENT_BLOCK_X1 = -134.0
REAGENT_BLOCK_Y0 = -126.0
REAGENT_BLOCK_Y1 = -26.0
REAGENT_BLOCK_H = 38.0           # Z: 64 .. 102

VIAL_XS = (-240.0, -210.0, -180.0, -150.0)
VIAL_YS = (-101.0, -51.0)        # Front row = A,T,C,G; Rear row = Scaffold,CNT,Metal,Reducer
VIAL_DIA = 25.0
VIAL_H = 74.0
VIAL_SEAT_Z = DECK_Z1 + 5.0      # Pocket floor Z = 69.0 -> vial shoulder at 143, cap top 164

# (label, x, y, hex_color, fill_fraction)
REAGENT_VIALS = (
    ("vial_A_adenine",    VIAL_XS[0], VIAL_YS[0], "#D9383A", 0.78),
    ("vial_T_thymine",    VIAL_XS[1], VIAL_YS[0], "#2673C9", 0.74),
    ("vial_C_cytosine",   VIAL_XS[2], VIAL_YS[0], "#2B9E55", 0.80),
    ("vial_G_guanine",    VIAL_XS[3], VIAL_YS[0], "#E5821A", 0.72),
    ("vial_scaffold_m13", VIAL_XS[0], VIAL_YS[1], "#7E42B8", 0.68),
    ("vial_cnt_ink",      VIAL_XS[1], VIAL_YS[1], "#22262C", 0.62),
    ("vial_metal_salt",   VIAL_XS[2], VIAL_YS[1], "#CFA028", 0.70),
    ("vial_reducer_buf",  VIAL_XS[3], VIAL_YS[1], "#1DA6B8", 0.82),
)

PUMP_BANK_X0 = -254.0
PUMP_BANK_X1 = -134.0
PUMP_BANK_Y0 = -12.0
PUMP_BANK_Y1 = 44.0

WASTE_BOTTLE_X = -232.0
WASTE_BOTTLE_Y = 88.0

ENZYMATIC_SYNTH_X0 = -200.0
ENZYMATIC_SYNTH_X1 = -132.0
ENZYMATIC_SYNTH_Y0 = 58.0
ENZYMATIC_SYNTH_Y1 = 122.0

# ---------------------------------------------------------------------------
# 3. Station 2 (Center-Rear): Microfluidic Logic Chip, Valves & Thermal Cycler
# ---------------------------------------------------------------------------
MICROFLUIDIC_X0 = -114.0
MICROFLUIDIC_X1 = -4.0
MICROFLUIDIC_Y0 = 16.0
MICROFLUIDIC_Y1 = 72.0
MICROFLUIDIC_CX = (MICROFLUIDIC_X0 + MICROFLUIDIC_X1) / 2.0  # -59.0
MICROFLUIDIC_CY = (MICROFLUIDIC_Y0 + MICROFLUIDIC_Y1) / 2.0  # +44.0

VALVE_BANK_X0 = -114.0
VALVE_BANK_X1 = -4.0
VALVE_BANK_Y0 = 82.0
VALVE_BANK_Y1 = 126.0

THERMAL_CYCLER_X0 = 10.0
THERMAL_CYCLER_X1 = 94.0
THERMAL_CYCLER_Y0 = 18.0
THERMAL_CYCLER_Y1 = 120.0
THERMAL_CYCLER_CX = (THERMAL_CYCLER_X0 + THERMAL_CYCLER_X1) / 2.0  # +52.0
THERMAL_CYCLER_CY = (THERMAL_CYCLER_Y0 + THERMAL_CYCLER_Y1) / 2.0  # +69.0

# ---------------------------------------------------------------------------
# 4. Station 3 (Front-Center): Wet Deposition Flow Cell, QC Scope & Wafer Loader
# ---------------------------------------------------------------------------
TRANSFER_AXIS_Y = -68.0
WAFER_DIA = 50.0                 # 2-inch (50 mm) silicon wafer substrate
WAFER_THICK = 1.6
WAFER_Z0 = 116.0                 # Wafer bottom surface Z
FORK_Z0 = 113.0                  # Titanium transfer blade Z: 113.0 .. 115.8 (0.2 mm cradle gap)
FORK_THICK = 2.8

DEPOSITION_CX = 22.0
DEPOSITION_CY = TRANSFER_AXIS_Y  # -68.0
DEPOSITION_OUTER_DIA = 78.0      # X: -17 .. +61, Y: -107 .. -29
DEPOSITION_RIM_Z = 108.0         # 5.0 mm vertical clearance beneath wafer fork (113.0)

FLOWCELL_HINGE_Y = -24.0
FLOWCELL_HINGE_Z = 109.5
FLOWCELL_HINGE_AXIS = ((DEPOSITION_CX, FLOWCELL_HINGE_Y, FLOWCELL_HINGE_Z), (-1.0, 0.0, 0.0))
FLOWCELL_OPEN_DEG = 75.0         # Verified clear of rear modules (Y_max = -2.8 < 16.0)

# Robotic Wafer Shuttle Linear Rail & Carriage
LOADER_RAIL_Y = -128.0           # Rail center Y (Y: -140 .. -116, clear of deposition at -107)
LOADER_STROKE = 160.0            # Travel from Deposition (X=22) to Furnace (X=182)
LOADER_CARRIAGE_X0 = -82.0       # Carriage X when wafer is at Deposition (X=22); arm reach = 104 mm
LOADER_ARM_REACH_X = DEPOSITION_CX - LOADER_CARRIAGE_X0  # 104.0 mm
LOADER_RAIL_X_MIN = -102.0
LOADER_RAIL_X_MAX = 104.0
LOADER_MOTOR_X_MIN = -126.5      # NEMA stepper motor at -X end (clear of reagent bay at -128)
LOADER_JOINT_AXIS = ((LOADER_CARRIAGE_X0, LOADER_RAIL_Y, 84.0), (1.0, 0.0, 0.0))

# Inline Optical QC Microscope (positioned along transfer corridor)
QC_SCOPE_X = 88.0                # Wafer pauses at loader_x = 66 mm for optical QC check
QC_SCOPE_Y = TRANSFER_AXIS_Y     # -68.0
QC_SCOPE_COL_Y = -12.0           # Support column behind transfer path (Y: -20 .. -4)
QC_SCOPE_LENS_Z = 136.0          # 18 mm clear above wafer top (118.2 mm)

# ---------------------------------------------------------------------------
# 5. Station 4 (Right Bay): Vacuum Furnace, O2 Plasma Chamber & Gas/Vacuum Plant
# ---------------------------------------------------------------------------
FURNACE_CX = DEPOSITION_CX + LOADER_STROKE  # 182.0 mm
FURNACE_CY = TRANSFER_AXIS_Y                # -68.0 mm
FURNACE_OD = 118.0                          # Vessel body OD (fins OD 124 mm -> X: 120 .. 244)
FURNACE_FIN_OD = 124.0
FURNACE_ID = 84.0                           # Inner vacuum bore (wafer 50 mm + fork 56 mm)
FURNACE_LINER_ID = 76.0                     # Alumina ceramic thermal liner bore
FURNACE_VESSEL_Z0 = 82.0
FURNACE_VESSEL_Z1 = 196.0
FURNACE_HEARTH_Z = 110.0                    # 3.0 mm clear below wafer fork (113.0)

# Load-Lock Slot & Vertical Motorized Vacuum Gate Valve
GATE_X_CENTER = 112.0                       # Valve plane between rail end (104) and furnace (120)
GATE_SLOT_W_Y = 64.0                        # Y: -100 .. -36 (clears 56 mm fork with 4 mm/side)
GATE_SLOT_Z0 = 109.0
GATE_SLOT_Z1 = 129.0                        # 20 mm tall slot (clears fork 113 .. wafer top 118.2)
GATE_STROKE_Z = 32.0                        # Blade lifts 32 mm so bottom clears Z=135 mm
GATE_JOINT_AXIS = ((GATE_X_CENTER, FURNACE_CY, 120.0), (0.0, 0.0, 1.0))

# Gas Mass Flow Controllers & Benchtop Vacuum Pump (Rear-Right Bay)
MFC_O2_X = 128.0
MFC_N2_X = 156.0
MFC_Y0 = 26.0
MFC_Y1 = 114.0

VAC_PUMP_CX = 216.0
VAC_PUMP_CY = 68.0
