"""Shared engineering parameters, coordinate datums, and kinematics for the
Starship Heatshield Servicing Drone (SHSD-01 "TileHawk").

Coordinate convention (mm, right-handed):
    +X : Starboard (right when facing Starship)
    +Y : Forward (toward the Starship heatshield surface)
    +Z : Up (hover lift direction)
    Origin (0, 0, 0) : Center of the main structural chassis datum.
"""

from __future__ import annotations

import math

# ---------------------------------------------------------------------------
# SpaceX Starship Hull & Hexagonal TPS Tile Standard
# ---------------------------------------------------------------------------
STARSHIP_RADIUS = 4500.0          # 9.0 m outer stainless-steel barrel diameter
HULL_WALL_Y = 740.0               # Outer ceramic tile face at X=0 in drone frame

TILE_FLAT = 240.0                 # Hex tile flat-to-flat width (mm)
TILE_RADIUS = TILE_FLAT / math.sqrt(3.0)  # Circumradius ~138.564 mm
TILE_THICK = 24.0                 # Silica ceramic tile thickness (mm)
TILE_GAP = 4.0                    # Inter-tile thermal expansion gap (mm)
TILE_PITCH = TILE_FLAT + TILE_GAP # 244.0 mm flat-to-flat pitch
TILE_CHAMFER = 2.5                # Exposed outer perimeter chamfer (mm)
TILE_PIN_PCD = 120.0              # 3 welded stainless mounting pins on Ø120 mm PCD
TILE_SOCKET_DIA = 22.0            # Rear spring-clip socket bore diameter (mm)
TILE_SOCKET_DEPTH = 10.5          # Rear socket depth (mm)
TILE_BLANKET_THICK = 14.0         # White fibrous thermal blanket under tiles (mm)

# ---------------------------------------------------------------------------
# Central Airframe & Structural Spine
# ---------------------------------------------------------------------------
CHASSIS_W = 460.0                 # X in [-230, +230]
CHASSIS_Y_MIN = -360.0
CHASSIS_Y_MAX = 210.0
CHASSIS_Z_MIN = -80.0
CHASSIS_Z_MAX = 120.0

SKID_X = 365.0                    # Landing skid lateral centerline (±365 mm)
SKID_Z_BOTTOM = -355.0            # Ground contact plane
SKID_TUBE_R = 14.0                # Ø28 mm carbon skid rail
SKID_Y_MIN = -410.0
SKID_Y_MAX = 310.0

# ---------------------------------------------------------------------------
# Coaxial Tilting Ducted-Fan Propulsion Pods (4 pods = 8 counter-rotating rotors)
# ---------------------------------------------------------------------------
DUCT_INNER_R = 215.0              # Ø430 mm inner shroud bore (16.5" props)
DUCT_OUTER_R = 242.0              # Ø484 mm outer shroud diameter
DUCT_HEIGHT = 136.0               # Shroud height along thrust axis
POD_X = 650.0                     # Lateral distance to duct centerline (±650 mm)
POD_Y_FORE = 250.0                # Fore pods Y (front lip at +492, 248 mm clear of hull)
POD_Y_AFT = -330.0                # Aft pods Y (580 mm center spacing -> 96 mm gap)
POD_Z = 55.0                      # Tilt-shaft pivot Z height

# Positive tilt about +X pitches exhaust toward +Y; negative tilt directs exhaust
# aft (-Y) so thrust pushes the drone forward (+Y) into the Starship wall.
POD_TILT_RANGE = (-25.0, 15.0)    # deg

# ---------------------------------------------------------------------------
# Four Articulated Vacuum-Anchor Perching Outriggers
# ---------------------------------------------------------------------------
# Mount pivots on chassis front bulkhead (Y = +210 mm), splaying outward around
# the central work window so the 4 suction feet land on intact adjacent tiles.
PERCH_MOUNT_X = 212.0
PERCH_MOUNT_Y = 206.0
PERCH_MOUNT_Z_TOP = 105.0
PERCH_MOUNT_Z_BOT = -58.0

# Landing points aligned dead-center onto 4 intact Starship hex tiles (col = ±2,
# arc s = ±422.6 mm -> X = ±422.0 mm, Z = +294.0 / -194.0 mm) for airtight vacuum seal!
PERCH_PAD_X = 422.0               # Foot pad center X on intact col ±2 tiles
PERCH_PAD_Z_TOP = 294.0           # Upper foot pads Z (+50 + 244 = +294 mm)
PERCH_PAD_Z_BOT = -194.0          # Lower foot pads Z (+50 - 244 = -194 mm)
PERCH_PAD_R = 72.0                # Ø144 mm soft silicone vacuum cup (48 mm inside 240 mm hex flat)
PERCH_STROKE = 175.0              # Telescoping retract travel for flight (mm)

# Curved hull Y coordinate at X = PERCH_PAD_X (R = 4500 mm)
PERCH_HULL_Y_AT_PAD = HULL_WALL_Y + (
    STARSHIP_RADIUS - math.sqrt(STARSHIP_RADIUS**2 - PERCH_PAD_X**2)
)  # ~759.83 mm

# ---------------------------------------------------------------------------
# Underslung 4-Tile Hex Magazine & Handover Shuttle
# ---------------------------------------------------------------------------
MAG_Y_HOME = 15.0                 # Stacked cassette centerline Y (near drone CG)
MAG_SHUTTLE_STROKE = 375.0        # Forward slide to handover point at Y = +390 mm
MAG_Y_PICK = MAG_Y_HOME + MAG_SHUTTLE_STROKE  # +390.0 mm
MAG_TILE_TOP_Z = -155.0           # Top surface of fresh tile on shuttle cradle
MAG_STACK_COUNT = 4               # 4 spare ceramic tiles in cassette

# ---------------------------------------------------------------------------
# 5-DOF Tile-Servicing Manipulator Arm
# ---------------------------------------------------------------------------
ARM_BASE_Y = 205.0                # Waist turret mounting plane on front bulkhead
ARM_BASE_Z = 50.0                 # Waist yaw & shoulder height Z
ARM_SHOULDER_Y = 238.0            # Shoulder pitch axis Y (clears front bulkhead cleanly)
ARM_SHOULDER_Z = 50.0             # Shoulder pitch axis Z
ARM_L1 = 230.0                    # Upper arm center-to-center length
ARM_L2 = 225.0                    # Forearm center-to-center length
ARM_L3 = 95.0                     # Wrist pitch pivot to vacuum platen contact face

# End-effector 3-jaw extraction claw slide parameters
CLAW_RADIAL_HOME = 134.0          # Claws open outside hex flat (120 mm) & vertex (138.6)
CLAW_STROKE = 22.0                # Radial inward stroke to clamp onto hex flats (112..134)


def solve_arm_ik(target_y: float, target_z: float, tool_pitch_deg: float = 0.0) -> tuple[float, float, float]:
    """Solve planar 3-link (shoulder, elbow, wrist_pitch) inverse kinematics
    in the YZ plane (elbow-up configuration).

    tool_pitch_deg = 0.0  -> tool normal points straight +Y (into Starship hull).
    tool_pitch_deg = -90.0 -> tool normal points straight -Z (down onto shuttle tile).

    Returns (shoulder_deg, elbow_deg, wrist_pitch_deg) about +X axis.
    """
    rad = math.radians(tool_pitch_deg)
    wy = target_y - ARM_L3 * math.cos(rad)
    wz = target_z - ARM_L3 * math.sin(rad)

    dy = wy - ARM_SHOULDER_Y
    dz = wz - ARM_SHOULDER_Z
    dist = math.hypot(dy, dz)
    if dist > (ARM_L1 + ARM_L2 - 1e-3) or dist < abs(ARM_L1 - ARM_L2) + 1e-3:
        raise ValueError(
            f"Target ({target_y:.1f}, {target_z:.1f}) unreachable (dist={dist:.1f} mm)"
        )

    phi = math.atan2(dz, dy)
    cos_alpha = (ARM_L1**2 + dist**2 - ARM_L2**2) / (2.0 * ARM_L1 * dist)
    cos_beta = (ARM_L1**2 + ARM_L2**2 - dist**2) / (2.0 * ARM_L1 * ARM_L2)
    alpha = math.acos(max(-1.0, min(1.0, cos_alpha)))
    beta = math.acos(max(-1.0, min(1.0, cos_beta)))

    theta1 = math.degrees(phi + alpha)
    theta2 = -(180.0 - math.degrees(beta))
    theta3 = tool_pitch_deg - (theta1 + theta2)
    return round(theta1, 3), round(theta2, 3), round(theta3, 3)


def perch_leg_endpoints() -> list[tuple[str, tuple[float, float, float], tuple[float, float, float]]]:
    """Return (name, mount_pt, pad_wall_pt) for all 4 perching legs.

    mount_pt is the pivot anchor on the front chassis bulkhead.
    pad_wall_pt is where the suction cup face touches Starship's curved hull.
    """
    return [
        (
            "perch_top_port",
            (-PERCH_MOUNT_X, PERCH_MOUNT_Y, PERCH_MOUNT_Z_TOP),
            (-PERCH_PAD_X, PERCH_HULL_Y_AT_PAD, PERCH_PAD_Z_TOP),
        ),
        (
            "perch_top_stbd",
            (PERCH_MOUNT_X, PERCH_MOUNT_Y, PERCH_MOUNT_Z_TOP),
            (PERCH_PAD_X, PERCH_HULL_Y_AT_PAD, PERCH_PAD_Z_TOP),
        ),
        (
            "perch_bot_port",
            (-PERCH_MOUNT_X, PERCH_MOUNT_Y, PERCH_MOUNT_Z_BOT),
            (-PERCH_PAD_X, PERCH_HULL_Y_AT_PAD, PERCH_PAD_Z_BOT),
        ),
        (
            "perch_bot_stbd",
            (PERCH_MOUNT_X, PERCH_MOUNT_Y, PERCH_MOUNT_Z_BOT),
            (PERCH_PAD_X, PERCH_HULL_Y_AT_PAD, PERCH_PAD_Z_BOT),
        ),
    ]


# ---------------------------------------------------------------------------
# Consistent Aerospace Material Palette Helpers (called inside @model bodies)
# ---------------------------------------------------------------------------
def mat_carbon():
    from bd_materials import plastics

    m = plastics.cfrp()
    m.pbr = m.pbr.override(roughness=0.38, metalness=0.12)
    return m


def mat_alu_machined():
    from bd_materials import metals

    m = metals.aluminum()
    m.pbr = m.pbr.override(roughness=0.28, metalness=0.88)
    return m


def mat_alu_dark():
    from cad.build123d import materials

    return materials.anodized("black")


def mat_titanium():
    from bd_materials import metals

    m = metals.titanium()
    m.pbr = m.pbr.override(roughness=0.32, metalness=0.82)
    return m


def mat_stainless():
    from bd_materials import metals

    m = metals.stainless()
    m.pbr = m.pbr.override(roughness=0.22, metalness=0.92)
    return m


def mat_ceramic_tile():
    from bd_materials import resins

    m = resins.ceramic()
    m.pbr = m.pbr.override(roughness=0.72, metalness=0.05)
    return m


def mat_white_shell():
    from bd_materials import plastics

    m = plastics.abs_()
    m.pbr = m.pbr.override(roughness=0.32, metalness=0.04)
    return m


def mat_safety_orange():
    from cad.build123d import materials

    return materials.anodized("#e05a1e")


def mat_pneumatic_blue():
    from cad.build123d import materials

    return materials.anodized("#1e6bb8")


def mat_silicone_pad():
    from bd_materials import plastics

    m = plastics.rubber()
    m.pbr = m.pbr.override(roughness=0.65, metalness=0.0)
    return m


def mat_copper_winding():
    from bd_materials import metals

    m = metals.copper()
    m.pbr = m.pbr.override(roughness=0.28, metalness=0.92)
    return m


def mat_optic_lens():
    from bd_materials import glass

    m = glass.borosilicate()
    m.pbr = m.pbr.override(roughness=0.06, transmission=0.85)
    return m
