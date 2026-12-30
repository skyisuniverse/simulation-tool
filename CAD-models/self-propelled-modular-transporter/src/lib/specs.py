"""Master engineering dimensions (mm, +Z up, Z=0 road plane) for the SpaceX Starship SPMT.

Architecture:
- Twin-track Open-Compound Scheuerle SPMT (4 x 6-axle modules = 24 axle lines, 48 bogies, 96 tires)
- 2 x Scheuerle Z390 Diesel-Hydraulic Power Pack Units (PPUs) mounted at the front (+X) ends
- 2 x Heavy Open-Compound Transverse Spacer Cross-Beams tying port and starboard trains
- 4 x Modular Steel Counterweight Ballast Stacks (120 t low-CG stabilization ballast)
- SpaceX Booster / Full-Stack Vertical Transport Stand with 9 m OLM-replica ring,
  20 articulated hold-down clamps, 4 corner telescoping parking legs, perimeter catwalk,
  rear access stairs, and GN2 ullage purge rack
- Removable Upper-Stage Starship Aft-Skirt Adapter Ring (6-point padded clamps + flap bays)

Coordinate convention:
- +X : Forward travel direction (down Highway 4 toward Orbital Launch Pad)
- +Y : Port (left) side; -Y : Starboard (right) side
- +Z : Upward from concrete/asphalt road surface (Z = 0)
"""

import math

# ---------------------------------------------------------------------------
# 1. Scheuerle SPMT 6-Axle Module (Gen 4 / PEKZ class)
# ---------------------------------------------------------------------------
AXLE_PITCH = 1400.0            # Longitudinal spacing between axle lines
AXLES_PER_MODULE = 6           # 6-axle standard Scheuerle module
MODULE_LENGTH = AXLES_PER_MODULE * AXLE_PITCH  # 8,400 mm coupling length
MODULE_WIDTH = 2430.0          # ISO container-compatible width
TRACK_WIDTH = 1450.0           # Lateral spacing between left & right bogies in a module
BOGIE_Y_OFFSET = TRACK_WIDTH / 2.0  # ±725 mm from module centerline

# Hydraulic suspension heights (road plane Z = 0)
DECK_HEIGHT_NOMINAL = 1500.0   # Normal driving ride height
SUSPENSION_STROKE_HALF = 300.0 # ±300 mm hydraulic travel (600 mm total: 1,200 to 1,800 mm)
DECK_HEIGHT_MIN = DECK_HEIGHT_NOMINAL - SUSPENSION_STROKE_HALF  # 1,200 mm
DECK_HEIGHT_MAX = DECK_HEIGHT_NOMINAL + SUSPENSION_STROKE_HALF  # 1,800 mm

# Deck & central spine cross-section (nominal ride height Z = 1,500 mm)
DECK_DEPTH = 230.0             # Upper torsion deck & side rail depth (Z = 1,270 to 1,500 mm)
DECK_UNDERSIDE_Z = DECK_HEIGHT_NOMINAL - DECK_DEPTH  # 1,270 mm (970 mm when lowered -> 150 mm over 820 mm tires)
SPINE_LOWER_WIDTH = 240.0      # Narrow lower keel between rotating wheel bogies (clears swept circle by 28+ mm)
SPINE_LOWER_BOTTOM_Z = 700.0   # Bottom of lower keel at nominal height (400 mm ground clearance when lowered)
SPINE_UPPER_WIDTH = 640.0      # Wider upper structural spine inside deck depth

# ---------------------------------------------------------------------------
# 2. Pendulum-Axle Wheel Bogie (Dual 355/65-15 Polyfill Tires)
# ---------------------------------------------------------------------------
TIRE_OD = 820.0                # Outer diameter (mm)
TIRE_RADIUS = TIRE_OD / 2.0    # 410 mm -> axle center at Z = 410 mm
RIM_OD = 381.0                 # 15-inch heavy-duty steel rim
TIRE_WIDTH = 310.0             # Single tire section width
INTER_TIRE_GAP = 190.0         # Clear gap between dual tires for axle cradle & telescoping column
WHEEL_CENTER_Y = (INTER_TIRE_GAP + TIRE_WIDTH) / 2.0  # ±250 mm from bogie center
BOGIE_DUAL_WIDTH = INTER_TIRE_GAP + 2.0 * TIRE_WIDTH  # 810 mm total outer width

# Check swept circle clearance against lower spine:
# sqrt(410^2 + 405^2) = 576.3 mm; 725 - 576.3 = 148.7 mm > 120 mm (SPINE_LOWER_WIDTH/2) -> 28.7 mm clear!
STEER_LIMIT_DEG = 130.0        # ±130° electronic multi-mode steering

# Telescoping hydraulic suspension column (concentric with bogie steering axis)
AXLE_SHAFT_Z = TIRE_RADIUS     # 410 mm
AXLE_TUBE_OD = 90.0            # Top of axle tube at Z = 455 mm
ROD_BASE_Z = 465.0             # Piston rod base seated on axle yoke saddle
ROD_TOP_Z = 1140.0             # Piston rod top (stays 25 mm below cap even at -300 mm lowered!)
ROD_OD = 104.0                 # Chrome hydraulic piston rod OD
CYL_BORE_ID = 112.0            # 4 mm radial clearance around piston rod
CYL_OUTER_OD = 152.0           # Fits cleanly inside 190 mm inter-tire gap (19 mm radial clearance!)
CYL_BOTTOM_Z_NOMINAL = 780.0   # At -300 mm: 480 mm (15 mm over saddle); at +300 mm: 1,080 mm (60 mm overlap!)
CYL_TOP_Z_NOMINAL = 1465.0     # Inside deck (cap 1,465 to 1,485 mm -> at -300 mm cap inner face at 1,165 mm)

# ---------------------------------------------------------------------------
# 3. Twin-Track Open-Compound Array (2 Trains x 12 Axles = 24 Axles / 96 Tires)
# ---------------------------------------------------------------------------
MODULES_PER_TRAIN = 2          # Two 6-axle modules coupled end-to-end per train
TRAIN_LENGTH = MODULES_PER_TRAIN * MODULE_LENGTH  # 16,800 mm (X = -8,400 to +8,400 mm)
TRAIN_Y_OFFSET = 4800.0        # Centerline of port (+Y) and starboard (-Y) trains
TRAIN_INNER_Y = TRAIN_Y_OFFSET - MODULE_WIDTH / 2.0   # ±3,585 mm (7,170 mm open central span)
TRAIN_OUTER_Y = TRAIN_Y_OFFSET + MODULE_WIDTH / 2.0   # ±6,015 mm (12,030 mm overall track width)

# All 12 axle line X-positions along each train (uniform 1,400 mm pitch across coupling joint!)
AXLE_X_POSITIONS = tuple(
    -TRAIN_LENGTH / 2.0 + AXLE_PITCH / 2.0 + i * AXLE_PITCH
    for i in range(MODULES_PER_TRAIN * AXLES_PER_MODULE)
)

# Open-compound transverse spacer cross-beams (bolt to inner deck walls at front & rear)
CROSSBEAM_X_POSITIONS = (-7000.0, 7000.0)
CROSSBEAM_SPAN_Y = 2.0 * TRAIN_INNER_Y  # 7,170 mm exact span between inner deck faces
CROSSBEAM_WIDTH_X = 680.0
CROSSBEAM_TOP_Z = DECK_HEIGHT_NOMINAL   # Flush with deck at Z = 1,500 mm
CROSSBEAM_DEPTH = 480.0                 # Z = 1,020 to 1,500 mm (720 mm ground clearance when lowered)

# ---------------------------------------------------------------------------
# 4. Scheuerle Z390 Power Pack Unit (PPU) - 2 units mounted at +X front ends
# ---------------------------------------------------------------------------
PPU_LENGTH = 4150.0            # Coupled forward length from X = +8,400 to +12,550 mm
PPU_WIDTH = 2320.0             # Slightly narrower than 2,430 mm module width
PPU_BOTTOM_Z = 950.0           # Bottom of cantilevered PPU chassis at nominal height (650 mm lowered)
PPU_BODY_HEIGHT = 1280.0       # Main engine cowling top at Z = 2,230 mm
PPU_MOUNT_X = TRAIN_LENGTH / 2.0  # X = +8,400 mm (front coupling bulkhead)

# ---------------------------------------------------------------------------
# 5. Counterweight Ballast & Deck Bolster Mats
# ---------------------------------------------------------------------------
BOLSTER_THICKNESS = 60.0       # Hardwood/elastomer load-distribution bolster mats (Z = 1,500 to 1,560 mm)
BOLSTER_TOP_Z = DECK_HEIGHT_NOMINAL + BOLSTER_THICKNESS  # 1,560 mm
BALLAST_X_OFFSET = 7050.0      # Centered on front/rear outer deck zones (clear of stand X = ±5,600)
BALLAST_LEN_X = 2100.0
BALLAST_WIDTH_Y = 2100.0
BALLAST_SLAB_H = 300.0
BALLAST_SLAB_COUNT = 3         # 3 interlocking steel slabs = 900 mm tall (~30 t per stack, ~120 t total)

# ---------------------------------------------------------------------------
# 6. SpaceX Booster / Full-Stack Vertical Transport Stand (BTS)
# ---------------------------------------------------------------------------
VEHICLE_OD = 9000.0            # Starship / Super Heavy exact 9.0 m outer diameter
VEHICLE_RADIUS = VEHICLE_OD / 2.0  # 4,500 mm

STAND_BASE_Z = BOLSTER_TOP_Z   # 1,560 mm (seated flush on bolster mats)
STAND_BASE_LEN_X = 11200.0     # X = -5,600 to +5,600 mm (leaves 400 mm to ballast stack at X = 6,000!)
STAND_BASE_SKID_WIDTH = 1400.0 # Heavy longitudinal skid box girders centered at Y = ±4,800 mm
STAND_BASE_BEAM_H = 740.0      # Z = 1,560 to 2,300 mm
STAND_BASE_TOP_Z = STAND_BASE_Z + STAND_BASE_BEAM_H  # 2,300 mm

# Support Ring (OLM-replica annular welded box deck)
RING_INNER_RADIUS = 4400.0     # 8,800 mm ID (clears 33-Raptor cluster; clamps reach inward to R = 4,500)
RING_OUTER_RADIUS = 5500.0     # 11,000 mm OD
RING_BOTTOM_Z = 5460.0         # 3,900 mm above stand base -> massive Raptor engine service clearance!
RING_DEPTH = 900.0             # Heavy structural box ring depth
RING_TOP_Z = RING_BOTTOM_Z + RING_DEPTH  # 6,360 mm (vehicle aft-skirt seating elevation)

# 20 OLM-style Hold-Down Clamps (every 18° around the 9 m ring)
CLAMP_COUNT = 20
CLAMP_OPEN_ANGLE_DEG = 50.0    # Pivots outward 50° (>80 mm clear outside 9.0 m Super Heavy Booster!)

# 4 Corner Telescoping Hydraulic Parking / Jacking Outrigger Legs
# Positioned OUTSIDE the SPMT track width (Y = ±6,450 mm vs SPMT outer edge ±6,015 mm -> 135+ mm clear!)
OUTRIGGER_X = 5000.0           # ±5,000 mm
OUTRIGGER_Y = 6450.0           # ±6,450 mm
LEG_HOUSING_W = 540.0          # Square outer jack sleeve (inner face at 6,450 - 270 = 6,180 mm > 6,015 mm!)
LEG_INNER_W = 420.0            # Telescoping square jack ram
FOOTPAD_SIZE = 740.0           # Heavy steel elephant footpad (inner edge at 6,080 mm > 6,015 mm!)
FOOTPAD_THICKNESS = 100.0
LEG_RETRACTED_Z = 900.0        # Road clearance during Highway 4 rollout (900 mm above road)
LEG_STROKE = 900.0             # Full extension brings footpad bottom cleanly to Z = 0.0 mm!

# Perimeter Maintenance Catwalk & Handrails
CATWALK_INNER_R = RING_OUTER_RADIUS         # 5,500 mm
CATWALK_OUTER_R = RING_OUTER_RADIUS + 950.0 # 6,450 mm (950 mm wide safety walkway)
CATWALK_DECK_Z = RING_TOP_Z - 350.0         # 6,010 mm (ergonomic working height beside ring & clamps)
HANDRAIL_HEIGHT = 1100.0                    # OSHA-compliant 1.1 m safety railing

# ---------------------------------------------------------------------------
# 7. Removable Starship Upper-Stage Aft-Skirt Adapter Ring
# ---------------------------------------------------------------------------
SHIP_ADAPTER_BASE_Z = RING_TOP_Z            # 6,360 mm (seats flush on BTS top ring)
SHIP_ADAPTER_RING_H = 520.0                 # Adapter ring height
SHIP_ADAPTER_TOP_Z = SHIP_ADAPTER_BASE_Z + SHIP_ADAPTER_RING_H  # 6,880 mm
SHIP_CLAMP_COUNT = 6                        # 6 aft-skirt clamp pedestals (avoiding the two aft flap zones!)
# Flap clearance azimuths at 90° (+Y) and 270° (-Y), so 6 clamps sit at ±25°, ±55°, 180±25°, 180±55°?
# Even better: 6 clamps at 0°, 48°, 132°, 180°, 228°, 312° -> wide ±42° clear bays at 90° & 270° for aft flaps!
SHIP_CLAMP_ANGLES_DEG = (0.0, 48.0, 132.0, 180.0, 228.0, 312.0)


def bogie_world_positions():
    """Return list of (name, train_side, mod_idx, axle_idx, side_in_mod, x, y) for all 48 bogies."""
    result = []
    for train_label, train_sign in (("port", 1.0), ("stbd", -1.0)):
        train_y = train_sign * TRAIN_Y_OFFSET
        for axle_global_idx, x_pos in enumerate(AXLE_X_POSITIONS):
            mod_idx = axle_global_idx // AXLES_PER_MODULE  # 0 = rear, 1 = front
            axle_local_idx = axle_global_idx % AXLES_PER_MODULE
            for bogie_label, bogie_sign in (("L", 1.0), ("R", -1.0)):
                y_pos = train_y + bogie_sign * BOGIE_Y_OFFSET
                name = f"steer_{train_label}_a{axle_global_idx + 1:02d}_{bogie_label}"
                result.append((name, train_label, mod_idx, axle_local_idx, bogie_label, x_pos, y_pos))
    return result


def carousel_angle_deg(x: float, y: float) -> float:
    """Compute wheel bogie steering angle (deg) for pure carousel spin around (0, 0).

    Bogie wheel travel direction at angle=0 is +X. For pure counter-clockwise rotation about (0, 0),
    the velocity vector at (x, y) points along (-y, x), so tangent angle = atan2(x, -y).
    Since wheels can roll both forward and backward, fold into [-90, +90] deg (well inside ±130°!).
    """
    ang = math.degrees(math.atan2(x, -y))
    while ang > 90.0:
        ang -= 180.0
    while ang < -90.0:
        ang += 180.0
    return round(ang, 2)
