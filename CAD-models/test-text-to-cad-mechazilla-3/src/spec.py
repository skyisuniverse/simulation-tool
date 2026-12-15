"""Shared engineering specifications, datums, and material helpers for Mechazilla (Latest Gen / Pad B).

Coordinate system (all dimensions in mm, 1:1 full engineering scale):
  - Origin (0, 0, 0): Centerline of the 146 m Orbital Launch & Catch Tower at concrete apron base (Z = 0).
  - +X: Toward the Pad B Orbital Launch Mount (OLM-B) and catch zone.
  - +Y: Port (left when looking from tower toward OLM).
  - -Y: Starboard (right when looking from tower toward OLM; SQD arm side).
  - +Z: Vertically upward.
"""

import math

# ---------------------------------------------------------------------------
# Pad B Foundation & Flame Trench
# ---------------------------------------------------------------------------
PAD_X_MIN = -22000.0
PAD_X_MAX = 46000.0
PAD_Y_HALF = 25000.0
PAD_SLAB_H = 2000.0

TOWER_PEDESTAL_HALF = 8400.0
TOWER_PEDESTAL_Z_TOP = 5500.0  # Base of tower columns

# Pad B Orbital Launch Mount (OLM-B) center & flame trench (vents along +/-Y)
OLM_X = 23000.0
OLM_Y = 0.0
TRENCH_HALF_W_X = 7200.0        # 14.4 m clear flame trench width along X
TRENCH_WALL_THK_X = 4200.0      # Heavy concrete retaining piers on -X and +X sides of trench
TRENCH_WALL_Y_HALF = 16000.0    # Piers span Y = [-16000, +16000]
TRENCH_PIER_Z_TOP = 12000.0     # Concrete pier top supporting OLM-B steel legs
DIVERTER_RIDGE_Z = 8200.0       # Peak of water-cooled wedge flame diverter

# Drawworks / Hoist Winch Bunker (behind tower at -X)
DRAWWORKS_X_MIN = -19500.0
DRAWWORKS_X_MAX = -11000.0
DRAWWORKS_Y_HALF = 6500.0
DRAWWORKS_Z_TOP = 8500.0

# ---------------------------------------------------------------------------
# Orbital Launch Mount B (OLM-B — Latest Gen Square Water-Cooled Table)
# ---------------------------------------------------------------------------
OLM_TABLE_Z_BOT = 17500.0
OLM_TABLE_Z_TOP = 21500.0       # Launch deck surface (~21.5 m above base)
OLM_TABLE_HALF = 9600.0         # 19.2 m x 19.2 m square armored deck
OLM_TABLE_CHAMFER = 2400.0      # Octagonal corner chamfers
BOOSTER_OD = 9000.0             # 9.0 m Super Heavy / Starship diameter
OLM_BORE_R = 4600.0             # 9.2 m exhaust bore diameter
OLM_CLAMP_COUNT = 20            # 20 Super Heavy hold-down & spin-start clamps

# ---------------------------------------------------------------------------
# 146 m Modular Steel Lattice Tower (Tower 2 / Latest Gen)
# ---------------------------------------------------------------------------
TOWER_HALF = 6000.0             # 12.0 m x 12.0 m column centerline footprint
TOWER_COL_R = 900.0             # 1.8 m OD tubular steel corner columns
TOWER_COL_OUTER = TOWER_HALF + TOWER_COL_R  # 6900 mm outer column surface
TOWER_Z_BASE = TOWER_PEDESTAL_Z_TOP         # 5500 mm
TOWER_SEG_COUNT = 8             # 8 open lattice segments below top house
TOWER_SEG_H = 15500.0           # 15.5 m per lattice segment -> 124.0 m
TOWER_LATTICE_Z_TOP = TOWER_Z_BASE + TOWER_SEG_COUNT * TOWER_SEG_H  # 129500 mm
TOWER_TOP_HOUSE_H = 16500.0     # Segment 9 enclosed machinery/sheave house
TOWER_ROOF_Z = TOWER_LATTICE_Z_TOP + TOWER_TOP_HOUSE_H              # 146000 mm (146.0 m)
TOWER_MAST_Z_TOP = 152500.0     # Lightning arrestor spires

# Node collars around columns at each horizontal level (flat faces for clean beam mating)
NODE_COLLAR_HALF = 1050.0       # 2100 mm x 2100 mm square collar around 1800 mm OD column
NODE_COLLAR_H = 1100.0          # Vertical height of each column node collar

# Vertical Carriage Guide Rails mounted on +X and -X outer faces of all 4 columns
RAIL_Z_BOT = 22000.0            # Above lower blast shield skirt
RAIL_Z_TOP = 129000.0           # Just below Segment 9 machinery house
RAIL_BASE_X = TOWER_COL_OUTER   # 6900 mm (flush with column tangent)
RAIL_DEPTH_X = 650.0            # Rail protrudes from 6900 to 7550 mm
RAIL_HEAD_W_Y = 540.0           # Machined guide head width along Y
RAIL_WEB_W_Y = 260.0            # Web width along Y

# Lower Blast Armor Cladding
BLAST_ARMOR_Z_BOT = TOWER_Z_BASE
BLAST_ARMOR_Z_TOP = 21800.0     # Stops cleanly below carriage rails

# ---------------------------------------------------------------------------
# Mechazilla Carriage (Open -Y C-Frame to clear fixed SQD mount bracket)
# ---------------------------------------------------------------------------
CARRIAGE_COLLAR_SPAN_Z = 12000.0    # Vertical distance between upper & lower collar centers
CARRIAGE_UPPER_Z0 = 112000.0        # As-built upper collar centerline Z (Ship Stacking / High)
CARRIAGE_LOWER_Z0 = CARRIAGE_UPPER_Z0 - CARRIAGE_COLLAR_SPAN_Z  # 100000 mm
CARRIAGE_LIFT_MIN = -68000.0        # Upper collar at 44000 mm, lower at 32000 mm (above 22m rail bot)
CARRIAGE_LIFT_MAX = 15500.0         # Upper collar at 127500 mm (below 129.5m penthouse)

# Chopstick Hinge Pivot Axes (world coordinates when carriage_lift = 0)
ARM_PIVOT_X = 9100.0                # 2.2 m proud of tower column outer face (clears carriage bridge cleanly)
ARM_PIVOT_Y = 6200.0                # Port = +6200, Starboard = -6200
ARM_PIVOT_UPPER_Z0 = CARRIAGE_UPPER_Z0  # 112000 mm
ARM_PIVOT_LOWER_Z0 = CARRIAGE_LOWER_Z0  # 100000 mm

# ---------------------------------------------------------------------------
# Latest-Gen V2 Chopstick Catch & Lift Arms
# ---------------------------------------------------------------------------
ARM_LENGTH = 24200.0                # 24.2 m from pivot (X=9100 to X=33300, 5.8 m past far rocket skin)
ARM_INBOARD_SPAN_Y = 1120.0         # Inboard chord at Y=±5080 mm -> inner cushion at ±4675 mm (9.35 m gap for 9 m Starship!)
ARM_TRUSS_W_Y = 1700.0              # Overall arm width including rail & bumper
ARM_TOP_CHORD_Z = 800.0             # Top of main arm upper box chord above upper pivot Z
ARM_OUTER_DEPTH_Z = 3600.0          # Outer cantilevered truss depth below upper pivot Z
ARM_KNEE_X = 10800.0                # X distance from pivot where diagonal knee brace meets lower chord
ARM_SWING_MIN_DEG = -2.0            # Tight clamp inward
ARM_SWING_MAX_DEG = 36.0            # Wide open for catch / launch clearance

# ---------------------------------------------------------------------------
# Translating Catch & Lift Trolleys (on top of each chopstick arm)
# ---------------------------------------------------------------------------
TROLLEY_X0_LOCAL = OLM_X - ARM_PIVOT_X   # 13900 mm along arm -> aligns dead-center with OLM_X=23000!
TROLLEY_SLIDE_MIN = -4200.0              # Toward tower (X_local = 9700)
TROLLEY_SLIDE_MAX = 5400.0               # Toward arm tip (X_local = 19300)
TROLLEY_LENGTH = 4400.0
TROLLEY_WIDTH = 1750.0
TROLLEY_RAIL_Z_LOCAL = ARM_TOP_CHORD_Z + 550.0  # 1350 mm top of catch rail track above upper pivot Z

# ---------------------------------------------------------------------------
# Ship Quick Disconnect (SQD) Swing Arm (mounted on -Y Starboard face)
# ---------------------------------------------------------------------------
SQD_MOUNT_Z = 86800.0               # Mid-way between tower girders at 83.0 m & 90.75 m (Starship aft skirt)
SQD_PIVOT_X = 4500.0                # Cleanly inside carriage open -Y window (|X| < 7120 mm -> >2.3 m clear!)
SQD_PIVOT_Y = -10200.0              # 3.9 m outboard of tower -Y face (clears front-stbd column & rail when mated!)
SQD_TARGET_X = OLM_X - BOOSTER_OD / 2.0  # 18500 mm (tower-facing skin of Starship)
SQD_TARGET_Y = 0.0
SQD_DX = SQD_TARGET_X - SQD_PIVOT_X      # 14000 mm
SQD_DY = SQD_TARGET_Y - SQD_PIVOT_Y      # +10200 mm
SQD_REACH = math.hypot(SQD_DX, SQD_DY)   # ~17321.7 mm (~17.3 m real-world SQD arm reach!)
SQD_CONNECTED_AZ_DEG = math.degrees(math.atan2(SQD_DY, SQD_DX))  # ~+36.08 deg from +X
SQD_SWING_MIN_DEG = -135.0          # Fully retracted (-98.9 deg world azimuth, clear of OLM, tower & carriage!)
SQD_SWING_MAX_DEG = 5.0             # Slight overtravel allowance


# ---------------------------------------------------------------------------
# Material & Finish Factory Helpers (call inside @model bodies only!)
# ---------------------------------------------------------------------------
def mat_concrete(color="#8f9397"):
    from bd_materials import resins
    m = resins.ceramic()
    m.pbr = m.pbr.override(roughness=0.92, metalness=0.0)
    return m, color


def mat_concrete_dark(color="#686d72"):
    from bd_materials import resins
    m = resins.ceramic()
    m.pbr = m.pbr.override(roughness=0.95, metalness=0.0)
    return m, color


def mat_tower_steel(color="#a9b0b8"):
    from bd_materials import metals
    m = metals.mild_steel()
    m.pbr = m.pbr.override(roughness=0.45, metalness=0.72)
    return m, color


def mat_cladding_steel(color="#c2c8ce"):
    from bd_materials import metals
    m = metals.stainless()
    m.pbr = m.pbr.override(roughness=0.38, metalness=0.80)
    return m, color


def mat_dark_steel(color="#252a30"):
    from bd_materials import metals
    from cad.build123d import materials
    m = materials.powder_coat(color, finish="satin", substrate=metals.alloy_steel())
    return m, color


def mat_gunmetal_steel(color="#3d444c"):
    from bd_materials import metals
    m = metals.alloy_steel()
    m.pbr = m.pbr.override(roughness=0.42, metalness=0.82)
    return m, color


def mat_charred_steel(color="#292d32"):
    from bd_materials import metals
    m = metals.alloy_steel()
    m.pbr = m.pbr.override(roughness=0.68, metalness=0.65)
    return m, color


def mat_machined_steel(color="#ced5dc"):
    from bd_materials import metals
    from cad.build123d import materials
    m = materials.brushed(substrate=metals.stainless())
    return m, color


def mat_cryo_white(color="#e5e9ed"):
    from bd_materials import metals
    from cad.build123d import materials
    m = materials.powder_coat(color, finish="matte", substrate=metals.stainless())
    return m, color


def mat_bronze(color="#b58342"):
    from bd_materials import metals
    m = metals.bronze()
    m.pbr = m.pbr.override(roughness=0.32, metalness=0.88)
    return m, color


def mat_rubber(color="#1f2226"):
    from bd_materials import plastics
    m = plastics.rubber()
    m.pbr = m.pbr.override(roughness=0.85, metalness=0.0)
    return m, color


def mat_safety_accent(color="#d98a1c"):
    from bd_materials import metals
    from cad.build123d import materials
    m = materials.powder_coat(color, finish="satin", substrate=metals.mild_steel())
    return m, color


def apply_look(shape, label, look_fn, color=None):
    """Assign label, material, and sRGB color cleanly after a part's final operation."""
    mat, default_color = look_fn() if color is None else look_fn(color)
    shape.label = label
    shape.material = mat
    shape.color = default_color
    return shape
