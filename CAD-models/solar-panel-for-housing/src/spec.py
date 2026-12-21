"""Engineering specifications for a 440 W residential rooftop solar panel.

Format: 108 half-cut N-type monocrystalline silicon cells (6 x 18 matrix,
twin 54-cell shade-tolerant sub-arrays), IEC 61215 / IEC 61730 residential
standard footprint (1722 x 1134 x 30 mm).

Coordinate convention:
- Units: millimetres, +Z up (sun-facing front glass points toward +Z).
- X: module length (-861 to +861 mm).
- Y: module width  (-567 to +567 mm).
- Z: module depth  (0 = bottom of frame mounting flange, 30 = top of frame).
"""

# ---------------------------------------------------------------------------
# Module outer envelope (standard residential 108 half-cut M10 format)
# ---------------------------------------------------------------------------
MODULE_LENGTH = 1722.0   # X (mm)
MODULE_WIDTH = 1134.0    # Y (mm)
FRAME_HEIGHT = 30.0      # Z (mm)

# ---------------------------------------------------------------------------
# Extruded 6005-T6 anodized aluminum frame cross-section
# ---------------------------------------------------------------------------
FRAME_OUTER_WALL = 1.8           # Vertical outer wall thickness (mm)
FRAME_TOP_FLANGE_W = 11.0        # Top lip inward reach from outer edge (mm)
FRAME_TOP_FLANGE_T = 2.0         # Top lip thickness (Z = 28.0 .. 30.0 mm)
FRAME_CHANNEL_H = 9.6            # Internal C-channel height (Z = 18.4 .. 28.0 mm)
FRAME_SHELF_T = 1.8              # C-channel floor / upper chamber ceiling (Z = 18.2 .. 20.0 mm)
FRAME_INNER_WALL_X = 11.0        # Vertical inner wall outer face distance from edge (mm)
FRAME_INNER_WALL_T = 1.6         # Inner vertical wall thickness (mm)
FRAME_BOT_FLANGE_W = 28.0        # Bottom mounting flange inward reach from outer edge (mm)
FRAME_BOT_FLANGE_T = 2.0         # Bottom mounting flange thickness (Z = 0.0 .. 2.0 mm)
FRAME_BOT_LIP_H = 4.0            # Small stiffening up-turn at inner edge of bottom flange (mm)
FRAME_BOT_LIP_T = 1.6            # Bottom stiffening lip thickness (mm)

# Key Z datums derived from the frame profile
Z_FRAME_BOT = 0.0
Z_FRAME_TOP = FRAME_HEIGHT
Z_CHANNEL_TOP = FRAME_HEIGHT - FRAME_TOP_FLANGE_T          # 28.0 mm
Z_CHANNEL_BOT = Z_CHANNEL_TOP - FRAME_CHANNEL_H            # 20.0 mm
Z_SHELF_BOT = Z_CHANNEL_BOT - FRAME_SHELF_T                # 18.2 mm

# Daylight opening (visible glass aperture inside top frame lip)
DAYLIGHT_LENGTH = MODULE_LENGTH - 2.0 * FRAME_TOP_FLANGE_W  # 1700.0 mm
DAYLIGHT_WIDTH = MODULE_WIDTH - 2.0 * FRAME_TOP_FLANGE_W    # 1112.0 mm

# Internal aluminum L-corner key (press-crimped inside hollow frame chamber)
CORNER_KEY_ARM = 46.0
CORNER_KEY_W = FRAME_INNER_WALL_X - FRAME_INNER_WALL_T - FRAME_OUTER_WALL - 0.6  # 7.0 mm
CORNER_KEY_H = Z_SHELF_BOT - FRAME_BOT_FLANGE_T - 0.6                            # 15.6 mm
CORNER_KEY_T = 2.2

# Mounting slots, grounding holes, and drainage slots on the frame
MOUNT_SLOT_L = 14.0              # Oblong slot length along rail (mm)
MOUNT_SLOT_W = 9.0               # Oblong slot width across flange (mm)
MOUNT_SLOT_X_SPANS = (1100.0, 1400.0)  # Standard residential & tracker spans (mm)
MOUNT_SLOT_Y_OFFSET = 18.7       # Center distance inward from outer edge (mm)

GROUND_HOLE_D = 4.2              # IEC/UL M4 grounding hole diameter (mm)
GROUND_HOLE_X = 790.0            # +/- X position (mm)
GROUND_HOLE_Y_OFFSET = 18.7      # Distance inward from outer edge (mm)

DRAIN_SLOT_L = 8.0               # Drainage weep slot length (mm)
DRAIN_SLOT_W = 3.0               # Drainage weep slot width (mm)
DRAIN_CORNER_OFFSET = 55.0       # Distance from corner along rail (past corner key)

# ---------------------------------------------------------------------------
# Laminate stackup (seated inside the Z = 20.0 .. 28.0 mm C-channel)
# ---------------------------------------------------------------------------
PERIMETER_SEAL_W = 1.7           # Silicone / EPDM thermal expansion edge gap (mm)
LAMINATE_LENGTH = MODULE_LENGTH - 2.0 * (FRAME_OUTER_WALL + PERIMETER_SEAL_W)  # 1715.0 mm
LAMINATE_WIDTH = MODULE_WIDTH - 2.0 * (FRAME_OUTER_WALL + PERIMETER_SEAL_W)    # 1127.0 mm

# Z layers inside channel (total 9.6 mm: Z = 18.4 .. 28.0 mm)
GASKET_BOT_T = 0.6               # Bottom silicone seal bed:      18.40 .. 19.00 mm
BACKSHEET_T = 1.6                # Composite PVF backsheet:       19.00 .. 20.60 mm
REAR_EVA_GAP = 1.4               # Rear EVA encapsulant standoff: 20.60 .. 22.00 mm
CELL_T = 1.0                     # Monocrystalline silicon wafer: 22.00 .. 23.00 mm
RIBBON_T = 0.35                  # Silver-tinned busbar ribbons:  23.00 .. 23.35 mm
OPTICAL_EVA_GAP = 0.85           # Clear front EVA optical gap:   23.35 .. 24.20 mm
GLASS_T = 3.2                    # Low-iron AR tempered glass:    24.20 .. 27.40 mm
GASKET_TOP_T = 0.6               # Top silicone weather seal:     27.40 .. 28.00 mm

Z_BACKSHEET_BOT = Z_CHANNEL_BOT + GASKET_BOT_T             # 19.00 mm
Z_BACKSHEET_TOP = Z_BACKSHEET_BOT + BACKSHEET_T            # 20.60 mm
Z_CELL_BOT = Z_BACKSHEET_TOP + REAR_EVA_GAP                # 22.00 mm
Z_CELL_TOP = Z_CELL_BOT + CELL_T                           # 23.00 mm
Z_RIBBON_BOT = Z_CELL_TOP                                  # 23.00 mm
Z_RIBBON_TOP = Z_RIBBON_BOT + RIBBON_T                     # 23.35 mm
Z_GLASS_BOT = Z_RIBBON_TOP + OPTICAL_EVA_GAP               # 24.20 mm
Z_GLASS_TOP = Z_GLASS_BOT + GLASS_T                        # 27.40 mm

assert abs((Z_GLASS_TOP + GASKET_TOP_T) - Z_CHANNEL_TOP) < 1e-6

# ---------------------------------------------------------------------------
# 108 Half-Cut M10 Monocrystalline Cell Matrix (6 cols x 18 rows = 2 x 54)
# ---------------------------------------------------------------------------
CELL_COLS = 6                    # Across Y (width)
CELL_HALF_ROWS = 9               # Along X in each sub-array (18 rows total)
CELL_W = 182.0                   # Along Y (mm)
CELL_L = 91.0                    # Along X (mm, half of 182 mm M10 wafer)
CELL_CHAMFER = 7.5               # Pseudo-square Czochralski wafer corner bevel (mm)
CELL_GAP_Y = 2.0                 # Gap between columns (mm)
CELL_GAP_X = 2.0                 # Gap between adjacent rows (mm)
CENTER_SPLIT_GAP = 12.0          # Center transverse busbar gap between sub-arrays (mm)

HALF_ARRAY_L = CELL_HALF_ROWS * CELL_L + (CELL_HALF_ROWS - 1) * CELL_GAP_X  # 835.0 mm
TOTAL_ARRAY_L = 2.0 * HALF_ARRAY_L + CENTER_SPLIT_GAP                        # 1682.0 mm
TOTAL_ARRAY_W = CELL_COLS * CELL_W + (CELL_COLS - 1) * CELL_GAP_Y            # 1102.0 mm

# Multi-busbar (MBB) longitudinal ribbons & transverse collector busbars
BUSBARS_PER_COL = 5              # Crisp representative MBB ribbons per cell column
MBB_RIBBON_W = 1.1               # Ribbon width (mm)
COLLECTOR_BAR_W = 4.0            # End & center collector busbar width (mm)
COLLECTOR_END_X = TOTAL_ARRAY_L / 2.0 + 4.5  # Center X of end collector bars (845.5 mm)

# Rear nameplate label
NAMEPLATE_L = 135.0
NAMEPLATE_W = 85.0
NAMEPLATE_T = 0.5
NAMEPLATE_POS = (520.0, 320.0)   # Rear quadrant position (X, Y)

# ---------------------------------------------------------------------------
# Split IP68 3-Box Junction System & MC4 Solar Cable Harness (Rear, Z < 20.8)
# ---------------------------------------------------------------------------
JBOX_L = 62.0                    # Along X (mm)
JBOX_W = 46.0                    # Along Y (mm)
JBOX_H = 14.5                    # Depth below backsheet (Z = 4.5 .. 19.0 mm)
JBOX_Y_OFFSETS = (-368.0, 0.0, 368.0)  # Aligned with 3x 2-column electrical substrings
CABLE_Z = 10.2                   # Constant centerline Z for glands, cables & MC4s (mm)

CABLE_OD = 6.0                   # 4 mm^2 double-insulated PV cable OD (mm)
MC4_BODY_L = 56.0
MC4_BODY_D = 18.8

# ---------------------------------------------------------------------------
# Residential Pitched-Roof Mounting System (Rails, End Clamps, L-Feet, MLPE)
# ---------------------------------------------------------------------------
RAIL_X_POS = 420.0               # +/- X clamping zone (~24.4% from module ends)
RAIL_LENGTH = 1320.0             # Runs along Y, overhanging module slightly for end clamps
RAIL_W = 40.0                    # Rail profile width along X (mm)
RAIL_H = 44.0                    # Rail profile height along Z (mm)
RAIL_GAP_TO_ROOF = 62.0          # L-foot standoff clearance for cooling airflow (mm)

CLAMP_L = 50.0                   # End-clamp length along rail (mm)
CLAMP_W = 40.0                   # End-clamp width along X (mm)
CLAMP_OVERLAP = 9.0              # Clamp finger engagement over frame top lip (mm)
CLAMP_TOP_T = 5.0                # Top clamping bar thickness (mm)

LFOOT_Y_POS = 440.0              # +/- Y rafter attachment spacing (880 mm / ~35" span)
FLASHING_L = 220.0               # Waterproof aluminum roof flashing along X (mm)
FLASHING_W = 180.0               # Flashing width along Y (mm)
FLASHING_T = 1.2                 # Flashing sheet thickness (mm)

# Microinverter (MLPE) mounted under upper rail
MI_L = 212.0                     # Along Y (mm)
MI_W = 175.0                     # Along X (mm)
MI_H = 30.0                      # Thickness along Z (mm)

# ---------------------------------------------------------------------------
# Visual palette (sleek All-Black residential aesthetic + crisp contrast)
# ---------------------------------------------------------------------------
COLOR_FRAME_BLACK = "#1A1C20"         # Matte black anodized aluminum
COLOR_CORNER_KEY = "#B8BEC6"          # Mill-finish 6063 aluminum corner key
COLOR_GASKET = "#25272B"              # Matte black EPDM/silicone weather seal
COLOR_GLASS = "#9CC4DA"               # Low-iron AR-coated solar glass optical tint
COLOR_CELL_SILICON = "#0B2149"        # Deep N-type monocrystalline photovoltaic midnight blue
COLOR_BUSBAR_SILVER = "#DCE3EC"       # Tinned-copper silver busbar ribbons
COLOR_BACKSHEET = "#E4E8EE"           # Crisp pearl-white weatherproof Tedlar/PVF backsheet
COLOR_NAMEPLATE = "#C6CDD6"           # Brushed silver polyester spec label
COLOR_JBOX = "#1D2025"                # Matte black PPO/PC IP68 housing
COLOR_CABLE_NEG = "#18191C"           # Black XLPE PV cable
COLOR_CABLE_POS = "#9B2226"           # Subtle dark crimson polarity collar/jacket accent
COLOR_RAIL_SILVER = "#B9C0C8"         # Clear anodized structural mounting rail
COLOR_CLAMP_BLACK = "#1C1F24"         # Black anodized roof end clamp
COLOR_FLASHING = "#2E333A"            # Dark charcoal painted aluminum shingle flashing
COLOR_ROOF_DECK = "#3B3E44"           # Architectural dark slate composite shingle roof base
COLOR_MI_BODY = "#2A2F36"             # Die-cast anodized microinverter body
