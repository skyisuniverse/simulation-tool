"""Shared dimensional, electrical, and thermal specifications for the 50.4V 2.02kWh humanoid battery pack.

Architecture:
- Configuration: 14S8P (112 x 21700 cylindrical Li-ion cells, 5.0 Ah / 3.6 V nominal)
- Electrical: 50.4 V nominal (42.0-58.8 V), 40 Ah, 2.016 kWh, 160 A cont. (8 kW) / 300 A peak (15 kW)
- Packaging: Rear-insertion torso-bay quick-swap pack with front (-Y) blind-mate dock,
  rear (+Y) sculpted CNC heatsink armor + SoC fuel gauge, and top quick-release bail handle
  coupled to dual retractable stainless steel side locking pawls.

Coordinate system (mm, +Z up):
- X: Width (-X left to +X right), symmetric about X = 0
- Y: Depth (-Y front torso-mating face to +Y rear exposed heatsink armor), centered on cell midplane
- Z: Height (Z = 0 at bottom outer skid face, +Z upward to top latch crown)
"""

# ---------------------------------------------------------------------------
# 21700 Cell Array (14S8P = 112 cells, axes along Y)
# ---------------------------------------------------------------------------
CELL_SERIES = 14
CELL_PARALLEL = 8
CELL_COUNT = CELL_SERIES * CELL_PARALLEL

CELL_DIAM = 21.2
CELL_RADIUS = CELL_DIAM / 2.0
CELL_LEN = 70.2
CELL_HALF_LEN = CELL_LEN / 2.0          # 35.1 mm -> terminals at Y = -35.1 and +35.1
CELL_CAP_DIAM = 10.4
CELL_CAP_HEIGHT = 1.2                   # positive button protrudes +33.9 .. +35.1
CELL_WRAP_LEN = 69.0                    # wrap spans -35.1 .. +33.9 in cell local frame
CELL_MASS_G = 69.0                      # typical 21700 5.0 Ah cell mass

# Hexagonal staggered packing in X-Z plane
CELL_PITCH_X = 22.8                     # 1.6 mm minimum web between adjacent cells in a row
CELL_PITCH_Z = 19.8                     # diagonal c-to-c = sqrt(11.4^2 + 19.8^2) = 22.85 mm
CELL_STAGGER_X = CELL_PITCH_X / 4.0     # +/- 5.7 mm alternating row shift

# ---------------------------------------------------------------------------
# Vertical (Z) Stack-Up (Z = 0 at bottom outer surface)
# ---------------------------------------------------------------------------
FRAME_BOTTOM_WALL = 8.0                 # Z = 0.0 .. 8.0 (bottom structural skid + shear key)

CELL_BAY_Z_MIN = FRAME_BOTTOM_WALL      # 8.0
CELL_BAY_HEIGHT = 288.0                 # 13*19.8 + 21.2 = 278.6 mm cells -> 4.7 mm holder margin each end
CELL_BAY_Z_MAX = CELL_BAY_Z_MIN + CELL_BAY_HEIGHT  # 296.0
CELL_BAY_Z_MID = (CELL_BAY_Z_MIN + CELL_BAY_Z_MAX) / 2.0  # 152.0

BULKHEAD_THICKNESS = 6.0                # Z = 296.0 .. 302.0 (isolates cell bay from BMS bay)
BMS_BAY_Z_MIN = CELL_BAY_Z_MAX + BULKHEAD_THICKNESS  # 302.0
BMS_BAY_HEIGHT = 48.0                   # Z = 302.0 .. 350.0
BMS_BAY_Z_MAX = BMS_BAY_Z_MIN + BMS_BAY_HEIGHT  # 350.0
BMS_BAY_Z_MID = (BMS_BAY_Z_MIN + BMS_BAY_Z_MAX) / 2.0  # 326.0

FRAME_TOP_WALL = 8.0                    # Z = 350.0 .. 358.0 (closes BMS bay roof)
LATCH_CROWN_Z_MIN = BMS_BAY_Z_MAX + FRAME_TOP_WALL  # 358.0
LATCH_CROWN_HEIGHT = 18.0               # Z = 358.0 .. 376.0 (top latch bridge & recessed handle pocket)
PACK_HEIGHT = LATCH_CROWN_Z_MIN + LATCH_CROWN_HEIGHT  # 376.0

# ---------------------------------------------------------------------------
# Width (X) Stack-Up (symmetric about X = 0)
# ---------------------------------------------------------------------------
HOLDER_WIDTH = 200.0                    # X = -100.0 .. +100.0 (cells span +/-96.1 -> 3.9 mm rim)
HOLDER_HALF_W = HOLDER_WIDTH / 2.0      # 100.0

CHASE_WIDTH = 10.0                      # Left (-X): B- insulated copper riser; Right (+X): BMS sense bus
CAVITY_WIDTH = HOLDER_WIDTH + 2.0 * CHASE_WIDTH  # 220.0 (X = -110.0 .. +110.0)
CAVITY_HALF_W = CAVITY_WIDTH / 2.0      # 110.0

FRAME_SIDE_WALL = 8.0                   # X = +/-110.0 .. +/-118.0 (houses guide rails + bolt bosses)
PACK_WIDTH = CAVITY_WIDTH + 2.0 * FRAME_SIDE_WALL  # 236.0
PACK_HALF_W = PACK_WIDTH / 2.0          # 118.0

# ---------------------------------------------------------------------------
# Depth (Y) Stack-Up (centered on cell midplane Y = 0)
# ---------------------------------------------------------------------------
HOLDER_INNER_Y = 16.0                   # Holders grip cell sleeves from +/-16.0 to +/-35.1
HOLDER_WEB_THICK = 1.0                  # Outer retention web +/-35.1 to +/-36.1
HOLDER_OUTER_Y = CELL_HALF_LEN + HOLDER_WEB_THICK  # 36.1
HOLDER_BORE_DIAM = 21.4                 # 0.1 mm radial clearance around 21.2 mm cell
HOLDER_WIN_DIAM = 15.6                  # Terminal window (clears 10.4 mm button & 9.0 mm weld boss)

BUSBAR_THICK = 1.2                      # Nickel-clad copper busbars (+/-36.1 .. +/-37.3)
BUSBAR_OUTER_Y = HOLDER_OUTER_Y + BUSBAR_THICK  # 37.3
BUSBAR_DIMPLE_DIAM = 9.0                # Weld boss reaching +/-36.1 -> +/-35.1 to touch cell terminal

TIM_THICK = 2.0                         # Silicone dielectric thermal pad (+/-37.3 .. +/-39.3)
FRAME_HALF_Y = BUSBAR_OUTER_Y + TIM_THICK  # 39.3 -> Frame core Y in [-39.3, +39.3] (78.6 mm)
FRAME_DEPTH = 2.0 * FRAME_HALF_Y        # 78.6 mm

FRONT_COVER_THICK = 5.5                 # Front (-Y) mating thermal plate: Y in [-44.8, -39.3]
FRONT_OUTER_Y = -(FRAME_HALF_Y + FRONT_COVER_THICK)  # -44.8

REAR_BASE_THICK = 4.5                   # Rear (+Y) armor cover base: Y in [+39.3, +43.8]
REAR_FIN_HEIGHT = 7.2                   # Cooling fins & armor bevel: Y in [+43.8, +51.0]
REAR_OUTER_Y = FRAME_HALF_Y + REAR_BASE_THICK + REAR_FIN_HEIGHT  # +51.0

PACK_BODY_DEPTH = REAR_OUTER_Y - FRONT_OUTER_Y  # 95.8 mm

# ---------------------------------------------------------------------------
# Fasteners & Perimeter Flange
# ---------------------------------------------------------------------------
COVER_BOLT_DIAM = 4.0                   # M4 socket head cap screws
COVER_BOLT_CLEARANCE = 4.4
COVER_BOLT_HEAD_DIAM = 7.2
COVER_BOLT_HEAD_H = 3.2
# Perimeter bolt X/Z coordinates (placed squarely in the 8 mm side walls / 8 mm bottom / 8 mm top)
BOLT_X_SIDE = 114.0                     # Center of 8 mm side wall (110..118)
BOLT_Z_SIDES = (24.0, 96.0, 168.0, 240.0, 299.0, 340.0)
BOLT_X_TOP_BOT = (-64.0, 0.0, 64.0)
BOLT_Z_BOT = 4.0                        # Center of 8 mm bottom wall (0..8)
BOLT_Z_TOP = 354.0                      # Center of 8 mm BMS roof wall (350..358)

# ---------------------------------------------------------------------------
# Blind-Mate Docking Connector (Front -Y face, centered in BMS bay)
# ---------------------------------------------------------------------------
DOCK_CENTER_Z = BMS_BAY_Z_MID           # 326.0
DOCK_WIDTH = 76.0                       # X in [-38.0, +38.0]
DOCK_HEIGHT = 32.0                      # Z in [310.0, 342.0]
DOCK_HOUSING_Y_BACK = -18.0             # Rear inside BMS bay
DOCK_HOUSING_Y_FRONT = -48.5            # Protruding mating shroud beyond front cover (-44.8)
DOCK_PIN_X = 31.0                       # Stainless guide pin center X (+/-31.0)
DOCK_PIN_DIAM = 6.0
DOCK_PIN_TIP_Y = -53.5                  # Engages 5 mm before shroud / 9 mm before power blades
DOCK_BLADE_X = 15.0                     # Power blade centers (+/-15.0 mm: -X = B-, +X = B+)

# ---------------------------------------------------------------------------
# BMS PCB & Power Components (inside BMS Bay, Z = 302..350)
# ---------------------------------------------------------------------------
BMS_PCB_WIDTH = 194.0                   # X in [-97.0, +97.0]
BMS_PCB_HEIGHT = 40.0                   # Z in [306.0, 346.0]
BMS_PCB_THICK = 2.0
BMS_PCB_Y_FRONT = 10.0                  # Y in [+10.0, +12.0]
BMS_PCB_Y_BACK = BMS_PCB_Y_FRONT + BMS_PCB_THICK  # +12.0

# ---------------------------------------------------------------------------
# Quick-Release Latch Mechanism & Carry Handle (Top Crown, Z = 358..376)
# ---------------------------------------------------------------------------
HANDLE_POCKET_HALF_W = 68.0             # Recessed pocket X in [-68.0, +68.0]
HANDLE_PIVOT_Y = 20.0                   # Pivot axle axis: parallel to X at (Y=20, Z=367)
HANDLE_PIVOT_Z = 367.0
HANDLE_ARM_LEN = 42.0                   # Grip center at Y = 20 - 42 = -22 when locked (0 deg)
HANDLE_ARM_X = 59.0                     # Arm centerlines at X = +/-59.0 (inside +/-68 pocket)
HANDLE_ANGLE_LOCKED = 0.0
HANDLE_ANGLE_UNLOCKED = 90.0            # Pivots straight up (+Z) to Z = 367 + 42 = 409 mm

PAWL_Y = 0.0                            # Pawl guide bores centered at Y = 0, Z = 367
PAWL_Z = 367.0
PAWL_SLOT_Y = 13.0                      # Machined slot width in Y (-6.5 .. +6.5)
PAWL_SLOT_Z = 11.0                      # Machined slot height in Z (361.5 .. 372.5)
PAWL_W_Y = 12.2                         # 0.4 mm clearance per side in Y
PAWL_H_Z = 10.2                         # 0.4 mm clearance per side in Z
PAWL_LEN = 44.0                         # Locked: X from +/-82.0 to +/-126.0 (8.0 mm protrusion past 118)
PAWL_LOCKED_OUTER_X = PACK_HALF_W + 8.0 # 126.0 mm
PAWL_STROKE = 9.0                       # Retracts 9.0 mm inward -> tip at 117.0 (1 mm recessed)
PAWL_RATIO = PAWL_STROKE / HANDLE_ANGLE_UNLOCKED  # 0.1 mm per degree of handle rotation

# Side slide-in guide rail stations along Z (parallel to Y insertion axis)
GUIDE_RAIL_Z = (62.0, 272.0)
GUIDE_RAIL_H = 14.0
GUIDE_RAIL_DEPTH = 3.0                  # Recessed into +/-118 side wall (from 115 to 118)

# ---------------------------------------------------------------------------
# Helper functions for cell array coordinates
# ---------------------------------------------------------------------------
def cell_center_xz(row: int, col: int) -> tuple[float, float]:
    """Return (x, z) center of cell at (row 0..13, col 0..7) in mm."""
    stagger = -CELL_STAGGER_X if (row % 2 == 0) else CELL_STAGGER_X
    x = (col - (CELL_PARALLEL - 1) / 2.0) * CELL_PITCH_X + stagger
    z = CELL_BAY_Z_MID + (row - (CELL_SERIES - 1) / 2.0) * CELL_PITCH_Z
    return (x, z)


def row_z(row: int) -> float:
    """Return Z center of series row (0..13)."""
    return CELL_BAY_Z_MID + (row - (CELL_SERIES - 1) / 2.0) * CELL_PITCH_Z
