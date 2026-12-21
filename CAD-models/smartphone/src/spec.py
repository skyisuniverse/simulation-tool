"""Shared parametric dimensions, stack-up coordinates, and materials palette
for a latest-generation flagship 6.3-inch smartphone (iPhone 17/18 Pro class).

Coordinate convention (mm, +Z up):
- X: Width (-WIDTH/2 to +WIDTH/2); looking at the front screen, -X is left, +X is right.
- Y: Depth (-THICKNESS/2 front glass face to +THICKNESS/2 rear unibody face).
- Z: Height (0.0 bottom edge resting on floor to HEIGHT top edge).

All concentric corner radii derive directly from CORNER_RADIUS - inset so perimeter
margins remain visually uniform around every corner.
"""

# ---------------------------------------------------------------------------
# Overall body envelope (6.3-inch Pro flagship: 150.0 x 71.9 x 8.75 mm)
# ---------------------------------------------------------------------------
WIDTH = 71.90
HEIGHT = 150.00
THICKNESS = 8.75
CORNER_RADIUS = 11.50

HALF_W = WIDTH / 2.0        # 35.95
HALF_T = THICKNESS / 2.0    # 4.375
Z_MID = HEIGHT / 2.0        # 75.00

# Contoured unibody edge radii (asymmetric: crisp front, ergonomic soft rear)
FRONT_EDGE_FILLET = 0.85
REAR_EDGE_FILLET = 1.45

# ---------------------------------------------------------------------------
# Clearances (strict non-overlapping mechanical gaps)
# ---------------------------------------------------------------------------
PART_GAP = 0.08             # nominal radial/axial clearance between mating parts
GLASS_AIR_GAP = 0.36        # air gap behind transmissive glass to avoid mottling
BUTTON_GAP = 0.12           # radial gap between side buttons and frame pockets

# ---------------------------------------------------------------------------
# Front display stack (-Y side, Y = -4.375 inward)
# ---------------------------------------------------------------------------
FRONT_BEZEL_LIP = 1.20      # aluminum frame border surrounding front cover glass
FRONT_GLASS_W = WIDTH - 2.0 * FRONT_BEZEL_LIP          # 69.50
FRONT_GLASS_H = HEIGHT - 2.0 * FRONT_BEZEL_LIP         # 147.60
FRONT_GLASS_R = CORNER_RADIUS - FRONT_BEZEL_LIP        # 10.30
FRONT_GLASS_THK = 0.55
FRONT_GLASS_Y0 = -HALF_T                               # -4.375 (outer face)
FRONT_GLASS_Y1 = FRONT_GLASS_Y0 + FRONT_GLASS_THK      # -3.825 (inner face)

# Display bezel + OLED active area behind cover glass (separated by GLASS_AIR_GAP)
OLED_Y0 = FRONT_GLASS_Y1 + GLASS_AIR_GAP               # -3.465
OLED_THK = 0.68
OLED_Y1 = OLED_Y0 + OLED_THK                           # -2.785

OLED_FRAME_INSET = 1.65
OLED_FRAME_W = WIDTH - 2.0 * OLED_FRAME_INSET          # 68.60
OLED_FRAME_H = HEIGHT - 2.0 * OLED_FRAME_INSET         # 146.70
OLED_FRAME_R = CORNER_RADIUS - OLED_FRAME_INSET        # 9.85

OLED_ACTIVE_BORDER = 0.90   # ultra-thin black border around active display
OLED_ACTIVE_W = OLED_FRAME_W - 2.0 * OLED_ACTIVE_BORDER  # 66.80
OLED_ACTIVE_H = OLED_FRAME_H - 2.0 * OLED_ACTIVE_BORDER  # 144.90
OLED_ACTIVE_R = OLED_FRAME_R - OLED_ACTIVE_BORDER        # 8.95

# Dynamic Island (refined compact 2026-gen pill)
ISLAND_W = 18.60
ISLAND_H = 4.80
ISLAND_Z = HEIGHT - 7.80                               # 142.20
ISLAND_SELFIE_X = 5.10                                 # +X (right side of pill on front)
ISLAND_FACEID_X = -4.20                                # -X (left side of pill on front)

# Top earpiece speaker slot along upper glass/frame seam
EARPIECE_W = 12.40
EARPIECE_H = 0.65
EARPIECE_Z = HEIGHT - FRONT_BEZEL_LIP                  # 148.80

# ---------------------------------------------------------------------------
# Internal unibody cavity
# ---------------------------------------------------------------------------
WALL_SIDE = 2.65
WALL_END = 3.10
CAVITY_W = WIDTH - 2.0 * WALL_SIDE                     # 66.60
CAVITY_H = HEIGHT - 2.0 * WALL_END                     # 143.80
CAVITY_R = CORNER_RADIUS - WALL_SIDE                   # 8.85
CAVITY_Y0 = -2.70                                      # meets front display shelf
CAVITY_Y1 = 3.35                                       # leaves 1.025 mm rear deck

# ---------------------------------------------------------------------------
# Rear Ceramic Shield glass inset (+Y side, below camera plateau)
# ---------------------------------------------------------------------------
REAR_INSET_MARGIN = 3.80
REAR_GLASS_W = WIDTH - 2.0 * REAR_INSET_MARGIN         # 64.30
REAR_GLASS_R = CORNER_RADIUS - REAR_INSET_MARGIN       # 7.70
REAR_GLASS_Z0 = REAR_INSET_MARGIN                      # 3.80
REAR_GLASS_Z1 = 106.40                                 # 4.00 mm aluminum bridge below plateau
REAR_GLASS_H = REAR_GLASS_Z1 - REAR_GLASS_Z0           # 102.60
REAR_GLASS_Z_MID = (REAR_GLASS_Z0 + REAR_GLASS_Z1) / 2.0

REAR_GLASS_THK = 0.66
REAR_GLASS_Y1 = HALF_T                                 # +4.375 (flush with back aluminum)
REAR_GLASS_Y0 = REAR_GLASS_Y1 - REAR_GLASS_THK         # +3.715
REAR_SHELF_WIDTH = 1.60                                # structural lip supporting inset

# ---------------------------------------------------------------------------
# Full-width sculpted rear camera plateau (+Y side, upper unibody)
# ---------------------------------------------------------------------------
PLAT_MARGIN = 3.60
PLAT_W = WIDTH - 2.0 * PLAT_MARGIN                     # 64.70
PLAT_Z1 = HEIGHT - PLAT_MARGIN                         # 146.40
PLAT_Z0 = 110.40
PLAT_H = PLAT_Z1 - PLAT_Z0                             # 36.00
PLAT_Z_MID = (PLAT_Z0 + PLAT_Z1) / 2.0                 # 128.40
PLAT_R = CORNER_RADIUS - PLAT_MARGIN                   # 7.90

PLAT_RISE = 2.78                                       # plateau height above back face
PLAT_Y_TOP = HALF_T + PLAT_RISE                        # +7.155
PLAT_BASE_FILLET = 1.10                                # smooth unibody cove transition
PLAT_TOP_FILLET = 0.85                                 # crisp upper rim radius

# Pro Fusion triple camera layout (+X is left side when viewing back)
LENS_RING_OD = 13.50
LENS_RING_R = LENS_RING_OD / 2.0                       # 6.75
LENS_RING_ID = 11.40
LENS_RING_PROTRUSION = 2.11                            # above plateau deck
LENS_RING_Y_TOP = PLAT_Y_TOP + LENS_RING_PROTRUSION    # +9.265 -> total 13.64 mm
LENS_SEAT_DEPTH = 0.60                                 # counterbore depth into plateau

# Equilateral staggered triad (center-to-center = 16.50 mm, gap between rings = 3.00 mm)
LENS_OUTER_X = 22.60
LENS_Z_OFFSET = 8.25
LENS_INNER_X = 8.30

LENS_ULTRAWIDE = (LENS_OUTER_X, PLAT_Z_MID + LENS_Z_OFFSET)   # (+22.60, 136.65)
LENS_MAIN = (LENS_OUTER_X, PLAT_Z_MID - LENS_Z_OFFSET)        # (+22.60, 120.15)
LENS_TELEPHOTO = (LENS_INNER_X, PLAT_Z_MID)                   # (+8.30,  128.40)

# Right-side plateau sensors (-X side when viewing back; mirrored X = -22.60)
SENSOR_X = -LENS_OUTER_X                               # -22.60
FLASH_POS = (SENSOR_X, PLAT_Z_MID + LENS_Z_OFFSET)     # (-22.60, 136.65)
FLASH_OD = 5.40
REAR_MIC_POS = (SENSOR_X, PLAT_Z_MID)                  # (-22.60, 128.40)
REAR_MIC_OD = 1.65
LIDAR_POS = (SENSOR_X, PLAT_Z_MID - LENS_Z_OFFSET)     # (-22.60, 120.15)
LIDAR_OD = 5.40

# ---------------------------------------------------------------------------
# Side buttons & controls
# ---------------------------------------------------------------------------
BTN_THK_Y = 2.40
BTN_PROTRUSION = 0.65
BTN_DEPTH_IN = 1.65                                    # travel/embed depth inside sidewall

# Left side (-X)
ACTION_BTN_Z = 118.00
ACTION_BTN_H = 7.40

VOL_UP_Z = 104.00
VOL_DOWN_Z = 89.40
VOL_BTN_H = 11.60

# Right side (+X)
POWER_BTN_Z = 99.50
POWER_BTN_H = 18.20

# Camera Control capacitive sapphire slider (lower right, +X)
CAM_CTRL_Z = 44.50
CAM_CTRL_H = 13.80
CAM_CTRL_THK_Y = 2.60
CAM_CTRL_BEZEL_W = 0.42                                # slim stainless surround ring
CAM_CTRL_RECESS = 0.08                                 # subtly recessed below frame surface

# ---------------------------------------------------------------------------
# Antenna dielectric bands (flush RF isolation breaks)
# ---------------------------------------------------------------------------
ANTENNA_W = 1.50
ANTENNA_DEPTH = 0.90
ANTENNA_GAP = 0.025                                    # slot slightly wider than insert
ANTENNA_SIDE_Z_TOP = 136.50
ANTENNA_SIDE_Z_BOT = 13.50
ANTENNA_TOP_X = -19.50
ANTENNA_BOT_X = -22.50

# ---------------------------------------------------------------------------
# Bottom edge I/O (Z = 0.0)
# ---------------------------------------------------------------------------
USBC_W = 9.00
USBC_H_Y = 3.20
USBC_DEPTH = 7.10

SCREW_X = 7.20
SCREW_HEAD_D = 1.34
SCREW_BORE_D = 1.46
SCREW_DEPTH = 0.55

SPEAKER_HOLE_D = 0.96
SPEAKER_HOLE_XS_LEFT = (-11.50, -13.20, -14.90, -16.60, -18.30)
SPEAKER_HOLE_XS_RIGHT = (11.50, 13.20, 14.90, 16.60, 18.30)

# ---------------------------------------------------------------------------
# MagSafe & internal layout
# ---------------------------------------------------------------------------
MAGSAFE_Z = 60.00
MAGSAFE_RING_OD = 54.00
MAGSAFE_RING_ID = 46.20
MAGSAFE_COIL_OD = 43.20
MAGSAFE_COIL_ID = 23.00
MAGSAFE_ALIGN_Z = 25.00
MAGSAFE_ALIGN_W = 3.60
MAGSAFE_ALIGN_H = 10.60

# ---------------------------------------------------------------------------
# Signature Industrial Color Palette ("Natural Titanium / Glacier Silver Pro")
# ---------------------------------------------------------------------------
COL_ALUMINUM_BODY = "#C8CFD8"       # bead-blasted anodized natural aluminum unibody
COL_ALUMINUM_CHAMFER = "#DCE2EA"    # bright machined edge/ring highlight
COL_ANTENNA_BAND = "#959CA6"        # color-matched matte RF polymer band
COL_REAR_GLASS = "#D8DDE4"          # frosted Ceramic Shield matte back inset
COL_FRONT_GLASS = "#DDE7F2"         # crystal-clear Ceramic Shield 2 cover glass
COL_OLED_BEZEL = "#040507"          # deep matte black display bezel mask
COL_OLED_ACTIVE = "#131924"         # powered-off anti-reflective OLED panel
COL_ISLAND_MASK = "#020304"         # Dynamic Island optical mask
COL_LENS_RING = "#BFC6D0"           # machined satin-polished titanium-tone lens bezel
COL_LENS_BARREL = "#171A20"         # black anodized internal optical baffle
COL_LENS_OPTIC = "#17326B"          # sapphire multi-coated AR optical glass
COL_LENS_IRIS = "#4A5260"           # variable-aperture metallic iris blades
COL_SAPPHIRE_CTRL = "#242830"       # dark sapphire Camera Control touch bar
COL_FLASH_DIFFUSER = "#F6F1E1"      # Adaptive True Tone warm LED diffuser
COL_LIDAR_WINDOW = "#14161D"        # infrared-dark LiDAR glass window
COL_MESH_DARK = "#1C1F24"           # acoustic speaker/mic mesh
COL_BATTERY_STEEL = "#3D434D"       # laser-welded stainless-steel battery shell
COL_VAPOR_CHAMBER = "#B8734B"       # copper vapor chamber heat spreader
COL_MAGSAFE_MAGNET = "#474E59"      # coated neodymium MagSafe ring segments
COL_TAPTIC = "#7D848F"              # brushed metallic Taptic Engine housing
COL_SPEAKER_BOX = "#262A30"         # molded bottom acoustic enclosure
