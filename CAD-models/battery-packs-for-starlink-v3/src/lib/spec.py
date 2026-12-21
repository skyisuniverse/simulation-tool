"""Single source of truth for the Starlink V3 EPS Battery Pack (SLV3-BAT-100V).

All dimensions are in millimetres (mm), coordinate frame centered in XY at the
main enclosure footprint, +Z up from the spacecraft radiator mounting plane (Z=0).
"""

# ---------------------------------------------------------------------------
# Electrical & Pack Topology (28S8P, 100.8 V nominal, 3.63 kWh BOL per module)
# ---------------------------------------------------------------------------
SERIES_COUNT = 28          # 28S (14S in Bay A + 14S in Bay B)
PARALLEL_COUNT = 8         # 8P per series group
BAYS = 2                   # Bay A (-Y, S1..S14) and Bay B (+Y, S15..S28)
ROWS_PER_BAY = 14          # Series groups along X per bay
COLS_PER_BAY = 8           # Parallel cells along Y per bay
TOTAL_CELLS = SERIES_COUNT * PARALLEL_COUNT  # 224 cells

CELL_NOM_V = 3.60          # Molicel INR21700-P45B
CELL_CAP_AH = 4.50
CELL_MASS_G = 70.0
PACK_NOM_V = SERIES_COUNT * CELL_NOM_V        # 100.8 V
PACK_EOC_OP_V = SERIES_COUNT * 4.10           # 114.8 V (5-yr VLEO cycle life)
PACK_MAX_V = SERIES_COUNT * 4.20              # 117.6 V absolute max
PACK_MIN_OP_V = SERIES_COUNT * 3.30           # 92.4 V nominal EOD
PACK_UVP_V = SERIES_COUNT * 3.00              # 84.0 V hard UVP
PACK_CAP_AH = PARALLEL_COUNT * CELL_CAP_AH    # 36.0 Ah
PACK_ENERGY_WH = PACK_NOM_V * PACK_CAP_AH     # 3628.8 Wh

# ---------------------------------------------------------------------------
# 21700 Cell Geometry & PPR Pitch
# ---------------------------------------------------------------------------
CELL_DIA = 21.1            # Molicel INR21700-P45B nominal OD
CELL_RAD = CELL_DIA / 2.0
CELL_H = 70.2              # Nominal height
CELL_PITCH = 24.0          # Center-to-center pitch (2.9 mm interstitial web for PPR)
POCKET_DIA = 21.5          # Carrier bore (0.2 mm radial potting clearance)
POCKET_RAD = POCKET_DIA / 2.0

# ---------------------------------------------------------------------------
# Outer Enclosure Envelope (Flat-Pack Spacecraft ORU)
# ---------------------------------------------------------------------------
PACK_L = 480.0             # X: -240.0 to +240.0
PACK_W = 416.0             # Y: -208.0 to +208.0 (main chassis body)
FLANGE_OUT = 22.0          # External mounting lug protrusion per Y side
TOTAL_W = PACK_W + 2 * FLANGE_OUT  # 460.0 mm across mounting lugs
WALL_T = 8.0               # Perimeter structural wall thickness
BASE_T = 6.0               # Precision-lapped cold-plate floor thickness
CHASSIS_H = 88.0           # Main chassis wall height (Z = 0 to 88.0)
LID_H = 7.0                # Ribbed top structural cover (Z = 88.0 to 95.0)
PACK_H = CHASSIS_H + LID_H # 95.0 mm overall assembled height

INNER_X_MIN = -PACK_L / 2.0 + WALL_T   # -232.0
INNER_X_MAX = PACK_L / 2.0 - WALL_T    # +232.0
INNER_Y_MIN = -PACK_W / 2.0 + WALL_T   # -200.0
INNER_Y_MAX = PACK_W / 2.0 - WALL_T    # +200.0

# ---------------------------------------------------------------------------
# Internal Structural Partitioning
# ---------------------------------------------------------------------------
CELL_ZONE_X_MIN = INNER_X_MIN          # -232.0
CELL_ZONE_X_MAX = 108.0                # 340.0 mm length for 14 rows (336 mm carrier)
BULKHEAD_T = 8.0                       # Internal bulkhead separating cells & electronics
BULKHEAD_X_MIN = CELL_ZONE_X_MAX       # +108.0
BULKHEAD_X_MAX = CELL_ZONE_X_MAX + BULKHEAD_T  # +116.0
ELEC_ZONE_X_MIN = BULKHEAD_X_MAX       # +116.0
ELEC_ZONE_X_MAX = INNER_X_MAX          # +232.0 (116.0 mm clear X)

SPINE_W = 12.0                         # Central structural shear spine (Y = -6 to +6)
SPINE_Y_MIN = -SPINE_W / 2.0           # -6.0
SPINE_Y_MAX = SPINE_W / 2.0            # +6.0

# Cell carrier blocks (two identical 14x8 Al 6061-T6 honeycomb blocks)
CARRIER_L = ROWS_PER_BAY * CELL_PITCH  # 336.0 mm
CARRIER_W = COLS_PER_BAY * CELL_PITCH  # 192.0 mm
CARRIER_X_MIN = -230.0                 # 2.0 mm gap to -X wall
CARRIER_X_MAX = CARRIER_X_MIN + CARRIER_L  # +106.0 (2.0 mm gap to bulkhead)
CARRIER_X_MID = (CARRIER_X_MIN + CARRIER_X_MAX) / 2.0  # -62.0

BAY_A_Y_MIN = -199.0                   # 1.0 mm gap to -Y wall
BAY_A_Y_MAX = BAY_A_Y_MIN + CARRIER_W  # -7.0 (1.0 mm gap to center spine)
BAY_A_Y_MID = (BAY_A_Y_MIN + BAY_A_Y_MAX) / 2.0  # -103.0

BAY_B_Y_MIN = 7.0                      # 1.0 mm gap to center spine
BAY_B_Y_MAX = BAY_B_Y_MIN + CARRIER_W  # +199.0 (1.0 mm gap to +Y wall)
BAY_B_Y_MID = (BAY_B_Y_MIN + BAY_B_Y_MAX) / 2.0  # +103.0

# ---------------------------------------------------------------------------
# Vertical Z-Stack (exact, zero-overlap)
# ---------------------------------------------------------------------------
Z_FLOOR_TOP = BASE_T                   # 6.0
SILPAD_T = 1.5
Z_CELL_BOT = Z_FLOOR_TOP + SILPAD_T    # 7.5
Z_CELL_TOP = Z_CELL_BOT + CELL_H       # 77.7

CARRIER_H = 66.0                       # Al carrier spans Z = 7.5 to 73.5
Z_CARRIER_TOP = Z_CELL_BOT + CARRIER_H # 73.5

G10_Z_BOT = 78.0                       # 0.3 mm clearance above cell tops
G10_T = 1.8
G10_Z_TOP = G10_Z_BOT + G10_T          # 79.8

BUSBAR_T = 2.0
BUSBAR_W = 5.0
Z_BUSBAR_TOP = G10_Z_TOP + BUSBAR_T    # 81.8 (6.2 mm vent headspace below lid at Z=88.0)

# ---------------------------------------------------------------------------
# Spacecraft Structural Mounting Lugs (8 x M6 Titanium bolts)
# ---------------------------------------------------------------------------
MOUNT_X = (-205.0, -70.0, 70.0, 205.0)
MOUNT_Y = (-(PACK_W / 2.0 + FLANGE_OUT / 2.0), (PACK_W / 2.0 + FLANGE_OUT / 2.0))  # ±219.0
MOUNT_HOLE_DIA = 6.6                   # M6 clearance (ISO 273 medium)
MOUNT_LUG_L = 32.0                     # Along X
MOUNT_LUG_H = 10.0                     # Z = 0 to 10.0 mm
MOUNT_SPOTFACE_DIA = 14.0

# Lid Fastener Pattern (M4 perimeter + center spine + bulkhead)
LID_BOLT_DIA = 4.5                     # M4 clearance in lid
LID_TAP_DIA = 3.3                      # M4 tap drill in chassis rim
LID_SCREW_X_PERIM = (-236.0, -160.0, -80.0, 0.0, 80.0, 160.0, 236.0)
LID_SCREW_Y_PERIM = (-204.0, -100.0, 0.0, 100.0, 204.0)

# ---------------------------------------------------------------------------
# BMS Controller PCB Interface (1:1 synchronized with pcb/slv3_bms.kicad_pcb)
# ---------------------------------------------------------------------------
PCB_L = 96.0                           # X dimension in CAD (X = +126.0 to +222.0)
PCB_W = 160.0                          # Y dimension in CAD (Y = +20.0 to +180.0)
PCB_T = 1.6                            # FR4 / Tg170 2 oz copper
PCB_X_MIN = 126.0
PCB_Y_MIN = 20.0
PCB_X_MID = PCB_X_MIN + PCB_L / 2.0    # 174.0
PCB_Y_MID = PCB_Y_MIN + PCB_W / 2.0    # 100.0
PCB_STANDOFF_H = 18.0                  # Z = 6.0 to 24.0
PCB_Z_BOT = Z_FLOOR_TOP + PCB_STANDOFF_H  # 24.0
PCB_Z_TOP = PCB_Z_BOT + PCB_T          # 25.6

# PCB local mounting hole coordinates (mm from PCB bottom-left / top-left symmetric)
PCB_MOUNT_LOCAL = (
    (6.0, 6.0),
    (90.0, 6.0),
    (6.0, 80.0),
    (90.0, 80.0),
    (6.0, 154.0),
    (90.0, 154.0),
)
PCB_MOUNT_WORLD = tuple((PCB_X_MIN + x, PCB_Y_MIN + y) for x, y in PCB_MOUNT_LOCAL)
PCB_MOUNT_HOLE_DIA = 3.2               # M3 clearance
PCB_STANDOFF_OD = 8.0

# ---------------------------------------------------------------------------
# External Bulkhead Interface Connectors (+X face at X = +240.0, -X vent at -240.0)
# ---------------------------------------------------------------------------
CONN_Z = 48.0
HV_CONN_Y = -115.0                     # MIL-DTL-38999 Size 21 (100A HV Power)
HV_CONN_BORE = 35.0
ARM_PLUG_Y = -20.0                     # Safe-and-Arm / MSD Interlock Plug
ARM_PLUG_BORE = 24.0
TLM_CONN_Y = 95.0                      # MIL-DTL-38999 Size 13 (Dual CAN-FD + 28V Aux)
TLM_CONN_BORE = 22.0
GND_STUD_Y = 168.0
GND_STUD_Z = 28.0

VENT_VALVE_Y = 0.0                     # -X wall at X = -240.0
VENT_VALVE_Z = 72.0
VENT_VALVE_BORE = 18.0


def cell_centers():
    """Return list of (bay_idx, row_idx, col_idx, series_num, x, y) for all 224 cells.

    Electrical U-turn path:
      Bay A (-Y): series 1..14 runs from +X (row 13) -> -X (row 0)
      Bay B (+Y): series 15..28 runs from -X (row 0) -> +X (row 13)
    This places both Pack B- (S1) and Pack B+ (S28) immediately adjacent to the
    +X bulkhead & Electronics Bay while cancelling net magnetic dipole moment.
    """
    pts = []
    for row in range(ROWS_PER_BAY):
        x = CARRIER_X_MIN + CELL_PITCH / 2.0 + row * CELL_PITCH
        # Bay A (-Y): S1 at row 13 (+X), S14 at row 0 (-X)
        s_a = ROWS_PER_BAY - row
        for col in range(COLS_PER_BAY):
            y = BAY_A_Y_MIN + CELL_PITCH / 2.0 + col * CELL_PITCH
            pts.append((0, row, col, s_a, x, y))
        # Bay B (+Y): S15 at row 0 (-X), S28 at row 13 (+X)
        s_b = ROWS_PER_BAY + 1 + row
        for col in range(COLS_PER_BAY):
            y = BAY_B_Y_MIN + CELL_PITCH / 2.0 + col * CELL_PITCH
            pts.append((1, row, col, s_b, x, y))
    return pts
