"""Shared mechanical dimensions and layout coordinates for the Thor-class AI GPU.

Coordinate frame (mm, +Z up):
- X: Longitudinal axis [-121.6, +121.6] (243.2 mm total length)
    -X face (-121.6): Control / button panel and active radiator end
    +X face (+121.6): Main I/O connector panel and removable debug cap end
- Y: Transverse axis [-56.2, +56.2] (112.4 mm total width)
    Facing the +X I/O panel: -Y is left, +Y is right.
    Facing the -X Control panel: +Y is left, -Y is right.
- Z: Vertical axis [0.0, 56.9] (56.9 mm total height, rubber feet resting at Z=0)
"""

# Overall envelope (matching NVIDIA Jetson AGX Thor Developer Kit class)
LENGTH = 243.2
WIDTH = 112.4
HEIGHT = 56.9

X_MIN = -LENGTH / 2.0   # -121.6 (Control / thermal end)
X_MAX = LENGTH / 2.0    # +121.6 (Main I/O end)
Y_MIN = -WIDTH / 2.0    # -56.2
Y_MAX = WIDTH / 2.0     # +56.2

WALL = 3.0              # Structural shell wall thickness
CORNER_R = 2.5          # Exterior vertical corner radius
EDGE_CHAMFER = 0.7      # Crisp exterior bevel

# Vertical stack (Z coordinates in mm)
Z_FOOT_BOT = 0.0
Z_FOOT_TOP = 2.4

Z_LOWER_BOT = 2.4
Z_LOWER_PLATE_TOP = 5.4
Z_LOWER_SILL_TOP = 16.0         # Open thermal side bay sill (covers carrier PCB edge & standoffs)
Z_LOWER_SPLIT = 29.0            # Horizontal split between dark lower frame and silver upper shell
Z_IO_BEZEL_TOP = 36.2           # Dark I/O end faceplate height (houses stacked HDMI/DP & USB-A)

Z_PCB_BOT = 14.0
Z_PCB_THICK = 2.0
Z_PCB_TOP = Z_PCB_BOT + Z_PCB_THICK  # 16.0

Z_B2B_TOP = 19.5                # 699-pin high-density mezzanine connector top
Z_SOM_BOT = 19.5
Z_SOM_THICK = 2.0
Z_SOM_TOP = Z_SOM_BOT + Z_SOM_THICK  # 21.5

Z_GPU_TOP = 24.5                # Blackwell-class AI GPU IHS top
Z_DRAM_TOP = 23.5               # 8x LPDDR5X package top

Z_TTP_BOT = 24.5                # Thermal Transfer Plate rests directly on GPU IHS
Z_TTP_TOP = 29.0                # Top of vapor chamber / TTP base

Z_FIN_DEEP_BOT = 17.0           # Deep radiator fins on -X thermal half (above carrier PCB)
Z_FIN_SOM_BOT = 29.0            # Heatsink fins over TTP / SoM zone
Z_FIN_TOP = 53.0                # Top of heatsink fin array

Z_FAN_POCKET_BOT = 37.0         # Floor of circular pocket milled in fins for axial fan
Z_FAN_BOT = 37.6                # Fan stator housing bottom (0.6 mm clearance)
Z_FAN_TOP = 51.8                # Fan stator housing top (0.7 mm below grille)
Z_GRILLE_BOT = 53.3             # Top slatted fan grille underside (0.3 mm above Z_FIN_TOP)
Z_UPPER_ROOF_BOT = 53.9         # Silver upper shell inner ceiling (3.0 mm roof)
Z_UPPER_TOP = HEIGHT            # 56.9

# Longitudinal zoning (X coordinates in mm)
X_FRONT_PILLAR_END = -111.0     # End of front dark corner pillars (-121.6 to -111.0)
X_THERMAL_BAY_END = -20.0       # End of open thermal side bay (-111.0 to -20.0)
X_ARCH_STEP_END = 14.0          # End of stepped side arch transition (-20.0 to +14.0)

X_CAP_SEAM = 66.0               # Transverse seam between main silver shell and removable debug cap
CAP_GAP = 0.4                   # Visual panel seam gap
X_SHELL_END = X_CAP_SEAM - CAP_GAP / 2.0   # +65.8
X_CAP_START = X_CAP_SEAM + CAP_GAP / 2.0   # +66.2

# Carrier board PCB bounds
PCB_X_MIN = -114.0
PCB_X_MAX = 115.6
PCB_Y_MIN = -50.5
PCB_Y_MAX = 50.5

# Underside open service bay cutout (in bottom plate)
BAY_X_MIN = 18.0
BAY_X_MAX = 111.0
BAY_Y_MIN = -44.0
BAY_Y_MAX = 44.0

# Compute module (SoM) 100 x 87 mm (Jetson T5000 class)
SOM_LENGTH = 100.0
SOM_WIDTH = 87.0
SOM_X_MIN = -36.5
SOM_X_MAX = SOM_X_MIN + SOM_LENGTH  # +63.5
SOM_X_CENTER = (SOM_X_MIN + SOM_X_MAX) / 2.0  # +13.5

# Active radiator & axial fan center
FAN_X_CENTER = -64.0
FAN_Y_CENTER = 0.0
FAN_OUTER_R = 41.5              # 83 mm OD fan shroud
FAN_ROTOR_R = 38.0              # 76 mm rotor diameter
FAN_HUB_R = 13.5

# Top slatted grille opening
GRILLE_X_MIN = -110.0
GRILLE_X_MAX = -18.0
GRILLE_Y_MIN = -44.0
GRILLE_Y_MAX = 44.0
GRILLE_CORNER_R = 7.0

# Main I/O Port layout on +X face (X = +121.6)
# Facing +X from outside: -Y is Left, +Y is Right.
# (center_y, cutout_w, z_bot, z_top)
IO_PORTS = {
    "dc_power":   (-45.7, 9.8,  15.8, 25.8),
    "qsfp28":     (-28.3, 19.2, 15.8, 28.0),
    "usbc_pwr":   (-13.5, 4.4,  16.8, 26.6),
    "usbc_flash": (-6.3,  4.4,  16.8, 26.6),
    "display":    (7.1,   16.8, 16.2, 34.2),   # Stacked DP (bottom) + HDMI (top)
    "rj45":       (26.1,  15.8, 15.8, 30.2),
    "usba_dual":  (43.8,  14.8, 15.8, 32.4),
}

# Control Panel (-X face, X = -121.6)
# Facing -X from outside: +Y is Left, -Y is Right.
CTRL_Z = 20.5
CTRL_BUTTON_Y = {
    "power":    16.0,
    "recovery": 4.0,
    "reset":    -8.0,
}
CTRL_LED_Y = -18.5

# PCB standoff coordinates (X, Y) — all on solid lower frame rails (clear of underside bay!)
PCB_STANDOFFS = [
    (-108.0, -45.5),
    (-108.0,  45.5),
    (-22.0,  -45.5),
    (-22.0,   45.5),
    (12.0,   -47.5),
    (12.0,    47.5),
    (96.0,   -47.5),
    (96.0,    47.5),
]

# Captive thumbscrew Y positions on internal bulkhead (X = +66.5) for removable debug cap
CAP_SCREW_Y = (-30.0, 0.0, 30.0)
