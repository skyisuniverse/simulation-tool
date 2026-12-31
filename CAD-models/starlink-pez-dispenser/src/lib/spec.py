"""Master dimensional specification and material helpers for the Starship Starlink Pez Dispenser.

Coordinate system (all units mm, +Z up):
    +Z : Forward (toward Starship nosecone)
    +Y : Leeward (Pez slot & Starlink deployment direction)
    -Y : Windward (TPS ceramic heatshield side)
    +X : Starboard
    -X : Port
    Z=0: Forward propellant dome payload adapter ring datum plane
"""

import math

# ---------------------------------------------------------------------------
# Starship 9m Payload Bay Hull
# ---------------------------------------------------------------------------
HULL_OD = 9000.0
HULL_R_OUT = HULL_OD / 2.0          # 4500.0
HULL_SKIN_T = 24.0                  # Thickened shell avoids OpenGL depth bleed on 9m barrel
HULL_R_IN = HULL_R_OUT - HULL_SKIN_T  # 4476.0
RING_R_IN = 4360.0                  # Inner edge of structural ring frames
HULL_CLEAR_R = 4350.0               # Guaranteed internal mechanical envelope

BAY_Z_BOT = 0.0
BAY_Z_TOP = 7400.0
DOME_Z_BOT = -620.0                 # Forward LOX tank dome crown below Z=0

RING_Z_LEVELS = (0.0, 1100.0, 2200.0, 3300.0, 4280.0, 5520.0, 6400.0, 7340.0)
RING_HEIGHT = 64.0
STRINGER_COUNT = 24
STRINGER_R_IN = 4416.0
STRINGER_W = 42.0

TPS_THICKNESS = 36.0                # Ceramic heatshield tile blanket depth on windward side
TPS_R_OUT = HULL_R_OUT + TPS_THICKNESS

# Cutaway azimuth window (atan2(y, x), +X=0, +Y=90, -X=180, -Y=270)
# Keeps full leeward slot wall + starboard-windward TPS strip; opens port-windward 125 deg window.
CUTAWAY_START_DEG = 158.0
CUTAWAY_END_DEG = 282.0
CUTAWAY_Z_BOT = 420.0
CUTAWAY_Z_TOP = 7080.0

# ---------------------------------------------------------------------------
# Pez Slot & Inward-Retracting / Upward-Stowing Door
# ---------------------------------------------------------------------------
SLOT_Z_CENTER = 4900.0
SLOT_W = 4200.0                     # X in [-2100, +2100]
SLOT_H = 1000.0                     # Z in [4400, 5400]
SLOT_Z_BOT = SLOT_Z_CENTER - SLOT_H / 2.0   # 4400.0
SLOT_Z_TOP = SLOT_Z_CENTER + SLOT_H / 2.0   # 5400.0
SLOT_CORNER_R = 200.0

DOOR_GAP = 8.0                      # Perimeter thermal seal clearance
DOOR_W = SLOT_W - 2 * DOOR_GAP      # 4184.0
DOOR_H = SLOT_H - 2 * DOOR_GAP      # 984.0
DOOR_CORNER_R = SLOT_CORNER_R - DOOR_GAP  # 192.0
DOOR_RIB_R_IN = 4412.0              # Inner face of curved door stiffening waffle ribs

# Two-stage door travel (zero collision with R=4360 ring frames)
DOOR_RETRACT_MAX = 260.0            # Along -Y: at x=2092, r moves to 4271 < 4360
DOOR_LIFT_MAX = 1150.0              # Along +Z: door rises to Z in [5558, 6542]

# Door vertical pocket tracks (outside +/-2100 slot width)
DOOR_TRACK_X = 2320.0
DOOR_TRACK_Y = 3560.0               # r = sqrt(2320^2 + 3560^2) = 4249 < 4350
DOOR_TRACK_Z_BOT = 4220.0
DOOR_TRACK_Z_TOP = 6840.0
DOOR_BRIDGE_Z = 5520.0              # Upper carriage tie-beam stays above Z=5400 slot & below top caps

# ---------------------------------------------------------------------------
# Starlink V3 Flat-Packed Satellite
# ---------------------------------------------------------------------------
SAT_W = 3600.0                      # Along X (300 mm clearance each side inside 4200 slot)
SAT_L = 5200.0                      # Along Y (deployment direction)
SAT_Y_CENTER = -100.0               # Y in [-2700, +2500]
SAT_Y_AFT = SAT_Y_CENTER - SAT_L / 2.0    # -2700.0
SAT_Y_FORE = SAT_Y_CENTER + SAT_L / 2.0   # +2500.0

SAT_BODY_H = 220.0                  # Main satellite height (chassis + folded solar array)
SAT_FOOT_H = 38.0                   # Corner stacking cup height below chassis datum
SAT_PITCH_Z = 260.0                 # Center-to-center vertical stack pitch (2mm clearance gap)

# Active satellite sits in upper deployment chute centered inside the Pez slot
ACTIVE_SAT_Z_BOT = 4780.0           # Active sat body Z in [4780, 5000]
STACK_COUNT = 11                    # 11 queued satellites on elevator + 1 active = 12 total
STACK_TOP_GAP = 2.0                 # Clearance between top queued sat & active sat for frictionless slide
STACK_Z_TOP = ACTIVE_SAT_Z_BOT - STACK_TOP_GAP     # 4778.0
# Each queued sat occupies [z_bot, z_bot + SAT_BODY_H] with stacking spacers bridging up to z_bot + SAT_PITCH_Z - 2
STACK_Z_BOT = STACK_Z_TOP - STACK_COUNT * SAT_PITCH_Z  # 1918.0

# ---------------------------------------------------------------------------
# Vertical Dispenser Rack & Ball-Screw Elevator
# ---------------------------------------------------------------------------
BASE_DECK_Z_BOT = 0.0
BASE_DECK_Z_TOP = 220.0

PLATEN_H = 216.0
PLATEN_Z_TOP = STACK_Z_BOT - 2.0    # 1916.0 (2mm seating clearance below Sat #1 pads)
PLATEN_Z_BOT = PLATEN_Z_TOP - PLATEN_H  # 1700.0

COL_X = 1960.0                      # Outside SAT_W/2 (1800)
COL_Y_FORE = 2590.0                 # Outside SAT_Y_FORE (+2500)
COL_Y_AFT = -2790.0                 # Outside SAT_Y_AFT (-2700)
COL_SIZE = 150.0
COL_Z_BOT = BASE_DECK_Z_TOP         # 220.0
COL_Z_TOP = 4740.0                  # Meets underside of horizontal deployment beams

ELEV_SCREW_X = 1960.0               # Twin synchronized vertical ball screws between fore/aft columns
ELEV_SCREW_Y = SAT_Y_CENTER         # -100.0
ELEV_SCREW_R = 48.0
ELEV_STROKE_MAX = 1560.0            # 6 full satellite pitches upward

# ---------------------------------------------------------------------------
# Horizontal Deployment Chute, Exit Roller Bridge & Pusher Carriage
# ---------------------------------------------------------------------------
CHUTE_BEAM_X = 1980.0               # Side beams centered at +/-1980 (inner face 1900, outer 2060)
CHUTE_BEAM_W = 160.0
CHUTE_BEAM_Z_BOT = 4740.0
CHUTE_BEAM_Z_TOP = 5060.0
CHUTE_Y_AFT = -3620.0               # r = sqrt(2060^2 + 3620^2) = 4165 < 4350
CHUTE_Y_FORE = 3200.0               # Stops 120 mm aft of retracted door arms (Y >= 3320)

# Horizontal pusher ball screws tucked inside inner channel between satellites (1800) & beams (1900)
PUSHER_SCREW_X = 1855.0
PUSHER_SCREW_Z = 4900.0
PUSHER_SCREW_R = 22.0

# Cantilevered exit roller fingers strictly inboard of door arms (X=+/-1940) & forward of stack (Y=+2500)
ROLLER_ARM_X = 1540.0
ROLLER_ARM_Y_START = 2540.0
ROLLER_ARM_Y_END = 3660.0           # 170 mm aft of retracted door inner ribs at X=1650 (Y=3830)
ROLLER_TOP_Z = ACTIVE_SAT_Z_BOT - 2.0  # 4778.0

# Pusher carriage riding on twin side beams
PUSHER_FACE_Y0 = SAT_Y_AFT - 4.0    # -2704.0 (4 mm clearance behind active sat aft bumper)
PUSHER_DEPTH = 320.0                # Carriage spans Y in [-3024, -2704] at pusher=0
PUSHER_STROKE_MAX = 4800.0          # Front face reaches Y = +2096 (clear of CHUTE_Y_FORE=3200)
SAT_DEPLOY_MAX = 7500.0             # Active sat aft edge reaches Y = +4800 (300 mm outside 9m hull)

# Hold-down retention latches (4 pivoted clamp fingers on top of chute side beams)
LATCH_PIVOT_X = 1940.0
LATCH_PIVOT_Z = 5106.0
LATCH_Y_POSITIONS = (-1400.0, 1200.0)
LATCH_OPEN_DEG = 105.0              # 0 deg = clamped over satellite edge, 105 deg = open/clear

# ---------------------------------------------------------------------------
# Kinematics As-Built Showcase State & Named Poses
# ---------------------------------------------------------------------------
AS_BUILT = {
    "door_retract": DOOR_RETRACT_MAX,
    "door_lift": DOOR_LIFT_MAX,
    "latch_open": LATCH_OPEN_DEG,
    "pusher": 3400.0,
    "sat_deploy": 3400.0,
    "elevator": 0.0,
}

# ---------------------------------------------------------------------------
# Shared Material Factories (called inside model bodies so kernel loads lazily)
# ---------------------------------------------------------------------------
def mat_stainless_hull():
    from bd_materials import metals
    m = metals.stainless()
    m.pbr = m.pbr.override(roughness=0.26, metalness=0.92)
    return m, "#CFD6DD"


def mat_tps_ceramic():
    from cad.build123d import materials
    return materials.powder_coat("#22252B", finish="matte"), "#22252B"


def mat_titanium_frame():
    from bd_materials import metals
    m = metals.titanium()
    m.pbr = m.pbr.override(roughness=0.35, metalness=0.88)
    return m, "#8B939C"


def mat_aluminum_struct():
    from bd_materials import metals
    m = metals.aluminum()
    m.pbr = m.pbr.override(roughness=0.34, metalness=0.86)
    return m, "#B3BCC6"


def mat_dark_anodized():
    from cad.build123d import materials
    return materials.anodized("#2E3743"), "#2E3743"


def mat_steel_rail():
    from bd_materials import metals
    m = metals.alloy_steel()
    m.pbr = m.pbr.override(roughness=0.18, metalness=0.95)
    return m, "#DCE3EA"


def mat_accent_orange():
    from cad.build123d import materials
    return materials.anodized("#D95B26"), "#D95B26"


def mat_rubber_seal():
    from bd_materials import plastics
    return plastics.rubber(), "#1A1C20"


def mat_solar_panel():
    from cad.build123d import materials
    return materials.soldermask("#14284B", finish="glossy"), "#14284B"


def mat_sat_chassis():
    from bd_materials import metals
    m = metals.aluminum()
    m.pbr = m.pbr.override(roughness=0.28, metalness=0.85)
    return m, "#DCE1E7"


def mat_phased_array():
    from bd_materials import plastics
    m = plastics.peek()
    m.pbr = m.pbr.override(roughness=0.55, metalness=0.15)
    return m, "#48515D"


def mat_gold_mli():
    from bd_materials import metals
    m = metals.gold()
    m.pbr = m.pbr.override(roughness=0.24, metalness=0.94)
    return m, "#CFA33E"


def apply_material(shape, factory):
    """Apply (FinishedMaterial, hex_color) returned by a material factory."""
    mat, color = factory()
    shape.material = mat
    shape.color = color
    return shape


def hull_y_at_x(x, radius=HULL_R_OUT):
    """Return +Y coordinate on cylinder of given radius at X."""
    return math.sqrt(max(0.0, radius * radius - x * x))
