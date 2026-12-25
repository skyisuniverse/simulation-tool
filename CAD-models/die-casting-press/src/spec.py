"""Engineering specifications, shared datums, materials, and exact 5-point double-toggle
kinematics for a 9,000-ton class Ultra-Large High-Pressure Die-Casting (HPDC) Giga Press.

Modeled 1:1 in millimetres (+Z up, Y=0 symmetry plane, X=0 die parting plane when clamped).
Specifications aligned with 9,000-tonne class 3-platen horizontal toggle machines
(IDRA OL 9000 CS class):
  - Clamping force: 90,500 kN (~9,225 metric tons)
  - Platen envelope: 4,100 x 4,100 mm
  - Tie bar diameter: 550 mm, clear spacing 2,600 x 2,600 mm (3,150 mm C-C)
  - Die shut height: 2,100 mm (within 1,700 - 2,600 mm range)
  - Moving platen opening stroke: 2,200 mm
  - Ejector stroke: 380 mm
  - Cold-chamber shot sleeve: 300 mm bore, 1,800 mm plunger stroke, 450 mm below platen CL
"""

import math

# =============================================================================
# GLOBAL DATUMS & CORE MACHINE ENVELOPE (all values in mm)
# =============================================================================
FLOOR_Z = 0.0
PAD_H = 150.0                  # Floor leveling pads & sole plates
RAIL_BASE_Z = 1150.0           # Top of main bed frame / bottom of linear ways
PLATEN_BOTTOM_Z = 1300.0       # Bottom face of platens (top of linear guide shoes)

PLATEN_W = 4100.0              # Y width of all three platens
PLATEN_H = 4100.0              # Z height of all three platens
Z_CENTER = PLATEN_BOTTOM_Z + PLATEN_H / 2.0   # 3,350.0 mm platen & clamp centerline
PLATEN_TOP_Z = PLATEN_BOTTOM_Z + PLATEN_H     # 5,400.0 mm

# Tie Bars (4x forged chrome alloy steel)
TIE_BAR_DIA = 550.0
TIE_BAR_R = TIE_BAR_DIA / 2.0                 # 275.0 mm
TIE_BAR_BORE_DIA = 556.0                      # 3 mm radial clearance in platen bushings
TIE_BAR_CLEAR = 2600.0                        # Clear space between tie bars (H & V)
TIE_BAR_PITCH = TIE_BAR_CLEAR + TIE_BAR_DIA   # 3,150.0 mm center-to-center
TIE_BAR_HALF_PITCH = TIE_BAR_PITCH / 2.0      # 1,575.0 mm
TIE_BAR_CENTERS_YZ = (
    (-TIE_BAR_HALF_PITCH, Z_CENTER - TIE_BAR_HALF_PITCH),  # (-1575, 1775)
    (TIE_BAR_HALF_PITCH, Z_CENTER - TIE_BAR_HALF_PITCH),   # (+1575, 1775)
    (-TIE_BAR_HALF_PITCH, Z_CENTER + TIE_BAR_HALF_PITCH),  # (-1575, 4925)
    (TIE_BAR_HALF_PITCH, Z_CENTER + TIE_BAR_HALF_PITCH),   # (+1575, 4925)
)

# =============================================================================
# LONGITUDINAL (X-AXIS) STATIONS AT CLAMPED (STROKE = 0) DATUM
# =============================================================================
# Die Set (X = 0 is the closed parting plane)
DIE_SHUT_HEIGHT = 2100.0
COVER_DIE_T = 1050.0           # X = -1,050 to 0
EJECTOR_DIE_T = 1050.0         # X = 0 to +1,050
DIE_W = 2460.0                 # Fits inside 2,600 mm clear tie-bar spacing (70 mm/side)
DIE_H = 2380.0                 # Fits inside 2,600 mm clear tie-bar spacing (110 mm/side)
DIE_PARTING_GAP = 1.0          # 1.0 mm nominal closed parting gap to keep die solids distinct

# Fixed Platen (Stationary, bolted to main bed)
FIXED_PLATEN_T = 1350.0
FIXED_PLATEN_X1 = -COVER_DIE_T                # -1,050.0 mm (die mounting face)
FIXED_PLATEN_X0 = FIXED_PLATEN_X1 - FIXED_PLATEN_T  # -2,400.0 mm (injection side face)

# Front Tie-Bar Lock Nuts & Tie Bar Nose
FRONT_NUT_T = 420.0
FRONT_NUT_X0 = FIXED_PLATEN_X0 - FRONT_NUT_T  # -2,820.0 mm
TIE_BAR_X0 = FRONT_NUT_X0 - 200.0             # -3,020.0 mm

# Moving Platen (at Clamped, stroke = 0)
MOVING_PLATEN_T = 1250.0
MOVING_PLATEN_X0_CLAMPED = EJECTOR_DIE_T      # +1,050.0 mm (die mounting face)
MOVING_PLATEN_X1_CLAMPED = MOVING_PLATEN_X0_CLAMPED + MOVING_PLATEN_T  # +2,300.0 mm

# Clamping Opening Stroke
MAX_CLAMP_STROKE = 2200.0
AS_BUILT_CLAMP_STROKE = 1400.0  # Partially open as-built to display tie bars, toggle & die cavity

# =============================================================================
# 5-POINT HORIZONTAL DOUBLE-TOGGLE LINKAGE GEOMETRY (X-Y PLANE, SYMMETRIC +/-Y)
# =============================================================================
# Toggle arms sit between lower (Z<=2050) and upper (Z>=4650) tie bars.
# Twin horizontal cast decks: lower deck Z in [2420, 2780], upper deck Z in [3920, 4280].
TOGGLE_LOWER_Z = Z_CENTER - 750.0             # 2,600.0 mm
TOGGLE_UPPER_Z = Z_CENTER + 750.0             # 4,100.0 mm
TOGGLE_DECK_THICK = 320.0                     # Thickness of each horizontal toggle deck
TOGGLE_PIN_DIA = 240.0
TOGGLE_PIN_R = TOGGLE_PIN_DIA / 2.0

TOGGLE_HINGE_Y = 1050.0                       # Lateral Y offset of moving & tail platen pins
TOGGLE_XM0 = MOVING_PLATEN_X1_CLAMPED + 350.0 # +2,650.0 mm (Moving Platen toggle pin at clamped)
TOGGLE_L1 = 2100.0                            # Front link length (M -> K)
TOGGLE_L2 = 2100.0                            # Rear link length (T -> K)
TOGGLE_XT = 6840.0                            # Tail Platen toggle pin X (+6,840 mm => lock angle 3.95 deg)

# Bellcrank Drive Lug P on Rear Link (offset from T by R_P, rotated INWARD by BETA_DEG from T->K)
TOGGLE_RP = 800.0
TOGGLE_BETA_DEG = 20.0
# Crosshead Connecting Link (Crosshead pin C -> Bellcrank pin P)
TOGGLE_L3 = 1350.0
CROSSHEAD_PIN_Y = 380.0

# Tail Platen (Rear Reaction Platen)
TAIL_PLATEN_T = 1250.0
TAIL_PLATEN_X0 = TOGGLE_XT + 350.0            # +7,190.0 mm (front face)
TAIL_PLATEN_X1 = TAIL_PLATEN_X0 + TAIL_PLATEN_T  # +8,440.0 mm (rear face)
DIE_HEIGHT_GEAR_X1 = TAIL_PLATEN_X1 + 420.0   # +8,860.0 mm
TIE_BAR_X1 = TAIL_PLATEN_X1 + 1060.0          # +9,500.0 mm (rear threaded ends of tie bars)

# Central Hydraulic Clamping Cylinder (mounted on rear face of Tail Platen)
CLAMP_CYL_X0 = TAIL_PLATEN_X1                 # +8,440.0 mm
CLAMP_CYL_LEN = 3100.0
CLAMP_CYL_X1 = CLAMP_CYL_X0 + CLAMP_CYL_LEN   # +11,540.0 mm
CLAMP_CYL_OD = 860.0
CLAMP_ROD_DIA = 340.0

# Hydraulic Ejector Box (mounted on rear face of Moving Platen, centered at Y=0, Z=Z_CENTER)
EJECTOR_STROKE_MAX = 340.0
EJECTOR_BOX_DEPTH = 520.0                     # Extends to Moving Platen X1 + 520 = +2,820 (clamped)

# =============================================================================
# COLD-CHAMBER 5S INJECTION UNIT & ACCUMULATOR BANK (-X SIDE)
# =============================================================================
SHOT_Z = Z_CENTER - 800.0                     # 2,550.0 mm (800 mm below platen CL for bottom-up fill)
SHOT_SLEEVE_ID = 300.0
SHOT_SLEEVE_OD = 460.0
SHOT_SLEEVE_X1 = FIXED_PLATEN_X1              # -1,050.0 mm (meets cover die sprue bushing)
SHOT_SLEEVE_X0 = -4350.0                      # Pouring end behind fixed platen
POUR_HOLE_X = -3750.0                         # Molten Al ladle pouring spout X

PLUNGER_STROKE_MAX = 1800.0
PLUNGER_TIP_DIA = 294.0                       # 3 mm radial clearance inside 300 mm sleeve
PLUNGER_ROD_DIA = 170.0

# Injection Sled & Hydraulic Cylinder Assembly
INJ_FRONT_BLOCK_X1 = -4350.0
INJ_FRONT_BLOCK_X0 = -4850.0
INJ_TIE_SPAN_X0 = -7200.0                     # Open coupling bay between front block & cylinder
INJ_CYL_X1 = -7200.0                          # Front of main 3-stage injection cylinder
INJ_CYL_X0 = -10300.0                         # Rear of main injection cylinder
INTENSIFIER_X1 = -10300.0                     # Front of rear intensifier cylinder
INTENSIFIER_X0 = -11700.0                     # Rear cap of intensifier cylinder

# Accumulator Rack & Rear Manifold
ACCUM_RACK_X1 = -10400.0
ACCUM_RACK_X0 = -13400.0

# Bed Frame X Extents
CLAMP_BED_X0 = -2800.0                        # Supports fixed platen front & lock nut bay
CLAMP_BED_X1 = 9200.0                         # Supports tail platen & die-height drive
INJ_BED_X0 = -13500.0                         # Supports accumulator rack & injection unit
INJ_BED_X1 = -2800.0                          # Bolts directly to clamp bed flange (split at -2800)

# Safety Doors (Retractable dual sliding doors on left -Y and right +Y sides of die zone)
DOOR_STROKE_MAX = 4400.0                      # Slides along +X beside toggle bay when open
AS_BUILT_DOOR_OPEN = 4400.0                   # Doors open as built so die & tie bars are visible


# =============================================================================
# EXACT ANALYTICAL 5-POINT DOUBLE-TOGGLE KINEMATICS SOLVER
# =============================================================================
def solve_toggle(platen_open_mm: float) -> dict:
    """Solve exact 2D (X-Y) positions and joint angles for the 5-point double toggle
    for a given moving-platen opening stroke `platen_open_mm` in [0, MAX_CLAMP_STROKE].

    Conventions (for the +Y RIGHT side; -Y LEFT side is exact mirror):
      - `alpha_deg`: angle of Front Link (M -> K) and Rear Link (T -> K) outward from X axis.
        - Moving Platen front-link RevoluteJoint at M has +angle rotating from +X toward +Y
          (CCW viewed from +Z): `front_angle_right = +alpha_deg`, `front_angle_left = -alpha_deg`.
        - Tail Platen rear-link RevoluteJoint at T has +angle rotating from -X toward +Y
          (CW viewed from +Z, i.e., negative about +Z):
          `rear_angle_right = -alpha_deg`, `rear_angle_left = +alpha_deg` (about +Z).
      - `crosshead_x`: world X of the crosshead pin C (at Y = +/- CROSSHEAD_PIN_Y).
      - `cross_angle_right`: angle (deg, CCW about +Z) of Cross-Link (C -> P) relative to +X.
      - All returned deltas `*_delta` are relative to the clamped (`platen_open_mm = 0`) pose,
        which is the canonical build pose of every toggle part before `connect_to`.
    """
    xm = TOGGLE_XM0 + platen_open_mm
    span = TOGGLE_XT - xm
    cos_a = span / (TOGGLE_L1 + TOGGLE_L2)
    if not (-1.0 < cos_a < 1.0):
        raise ValueError(f"Toggle span {span:.2f} mm out of reachable range for L1+L2={TOGGLE_L1+TOGGLE_L2}")
    alpha = math.acos(cos_a)
    alpha_deg = math.degrees(alpha)

    # Knee pin K (+Y right side)
    xk = TOGGLE_XT - TOGGLE_L2 * math.cos(alpha)
    yk = TOGGLE_HINGE_Y + TOGGLE_L2 * math.sin(alpha)

    # Bellcrank pin P on rear link (+Y right side), rotated INWARD by TOGGLE_BETA_DEG
    gamma = alpha - math.radians(TOGGLE_BETA_DEG)
    xp = TOGGLE_XT - TOGGLE_RP * math.cos(gamma)
    yp = TOGGLE_HINGE_Y + TOGGLE_RP * math.sin(gamma)

    # Crosshead pin C (+Y right side, X_C < X_P)
    dy = yp - CROSSHEAD_PIN_Y
    if abs(dy) >= TOGGLE_L3 - 10.0:
        raise ValueError(f"Crosshead link cannot bridge dy={dy:.2f} with L3={TOGGLE_L3}")
    dx = math.sqrt(TOGGLE_L3 * TOGGLE_L3 - dy * dy)
    xc = xp - dx
    psi_deg = math.degrees(math.atan2(dy, dx))

    return {
        "platen_open": platen_open_mm,
        "alpha_deg": alpha_deg,
        "xm": xm,
        "xk": xk,
        "yk": yk,
        "xp": xp,
        "yp": yp,
        "xc": xc,
        "psi_deg": psi_deg,
    }


CLAMPED_KIN = solve_toggle(0.0)
OPEN_KIN = solve_toggle(MAX_CLAMP_STROKE)
AS_BUILT_KIN = solve_toggle(AS_BUILT_CLAMP_STROKE)


def toggle_joint_deltas(platen_open_mm: float) -> dict:
    """Return joint values relative to the clamped (stroke=0) geometry build pose.

    Every RevoluteJoint uses +Z axis `(0, 0, 1)`.
    """
    k = solve_toggle(platen_open_mm)
    k0 = CLAMPED_KIN
    d_alpha = k["alpha_deg"] - k0["alpha_deg"]
    d_psi = k["psi_deg"] - k0["psi_deg"]
    d_xc = k["xc"] - k0["xc"]

    return {
        "platen_open": platen_open_mm,
        "crosshead_slide": d_xc,
        # Right (+Y): front link M->K swings from +X toward +Y => +d_alpha about +Z
        "front_link_right": d_alpha,
        # Left (-Y): front link M->K swings from +X toward -Y => -d_alpha about +Z
        "front_link_left": -d_alpha,
        # Right (+Y): rear link T->K swings from -X toward +Y => CW => -d_alpha about +Z
        "rear_link_right": -d_alpha,
        # Left (-Y): rear link T->K swings from -X toward -Y => CCW => +d_alpha about +Z
        "rear_link_left": d_alpha,
        # Right (+Y): cross link C->P swings from +X toward +Y => +d_psi about +Z
        "cross_link_right": d_psi,
        # Left (-Y): cross link C->P swings from +X toward -Y => -d_psi about +Z
        "cross_link_left": -d_psi,
    }


# =============================================================================
# UNIFIED INDUSTRIAL MATERIAL & COLOR PALETTE (created lazily inside model bodies)
# =============================================================================
def mat_platen_light():
    """IDRA-style industrial satin light silver-grey painted cast steel."""
    from bd_materials import metals
    from cad.build123d import materials
    return materials.powder_coat("#D4D9DF", finish="satin", substrate=metals.mild_steel())


def mat_bed_anthracite():
    """Heavy industrial graphite-anthracite painted welded steel base frame."""
    from bd_materials import metals
    from cad.build123d import materials
    return materials.powder_coat("#2C333B", finish="satin", substrate=metals.mild_steel())


def mat_toggle_gunmetal():
    """Forged & cast alloy steel painted industrial gunmetal slate."""
    from bd_materials import metals
    from cad.build123d import materials
    return materials.powder_coat("#3D4752", finish="satin", substrate=metals.alloy_steel())


def mat_idra_blue():
    """Signature industrial cobalt-teal blue for cylinders, manifolds & accents."""
    from bd_materials import metals
    from cad.build123d import materials
    return materials.powder_coat("#165B8C", finish="satin", substrate=metals.mild_steel())


def mat_accum_red():
    """High-pressure hydraulic piston accumulator vessel crimson red."""
    from bd_materials import metals
    from cad.build123d import materials
    return materials.powder_coat("#B83227", finish="gloss", substrate=metals.alloy_steel())


def mat_n2_teal():
    """High-pressure nitrogen backup vessel deep industrial teal-blue."""
    from bd_materials import metals
    from cad.build123d import materials
    return materials.powder_coat("#1A6B62", finish="satin", substrate=metals.alloy_steel())


def mat_safety_white():
    """Clean white-grey sheet-metal safety enclosures & sliding doors."""
    from bd_materials import metals
    from cad.build123d import materials
    return materials.powder_coat("#E4E8EC", finish="satin", substrate=metals.mild_steel())


def mat_safety_yellow():
    """Safety yellow handrails, crane lifting lugs, warning strips & trim."""
    from bd_materials import metals
    from cad.build123d import materials
    return materials.powder_coat("#E5A910", finish="satin", substrate=metals.mild_steel())


def mat_chrome_rod():
    """Hard chrome-plated precision ground tie bars, pins & hydraulic rods."""
    from bd_materials import metals
    m = metals.stainless()
    m.pbr = m.pbr.override(roughness=0.10, metalness=0.98)
    return m


def mat_machined_steel():
    """Precision-milled steel platen faces, linear ways, and manifold blocks."""
    from bd_materials import metals
    m = metals.alloy_steel()
    m.pbr = m.pbr.override(roughness=0.22, metalness=0.92)
    return m


def mat_tool_steel():
    """H13 hot-work tool steel for mega-casting dies & shot sleeve."""
    from bd_materials import metals
    m = metals.tool_steel()
    m.pbr = m.pbr.override(roughness=0.28, metalness=0.88)
    return m


def mat_tool_cavity():
    """Brightly polished H13 die steel cavity/core working faces."""
    from bd_materials import metals
    m = metals.tool_steel()
    m.pbr = m.pbr.override(roughness=0.16, metalness=0.94)
    return m


def mat_cast_aluminum():
    """Freshly die-cast structural AlSi10MnMg EV megacasting."""
    from bd_materials import metals
    m = metals.aluminum()
    m.pbr = m.pbr.override(roughness=0.26, metalness=0.90)
    return m


def mat_copper_tip():
    """Beryllium-copper high-thermal-conductivity injection plunger tip."""
    from bd_materials import metals
    m = metals.copper()
    m.pbr = m.pbr.override(roughness=0.22, metalness=0.94)
    return m


def mat_brass_fitting():
    """Brass hydraulic/thermal couplings, valves, and charging heads."""
    from bd_materials import metals
    m = metals.brass()
    m.pbr = m.pbr.override(roughness=0.22, metalness=0.92)
    return m


def mat_dark_pipe():
    """High-pressure black-oxide hydraulic piping & dark cast housings."""
    from bd_materials import metals
    from cad.build123d import materials
    return materials.black_oxide(oiled=True, substrate=metals.alloy_steel())


def mat_safety_glass():
    """Armored lightly tinted polycarbonate viewing pane for safety doors."""
    from bd_materials import glass
    m = glass.soda_lime()
    m.pbr = m.pbr.override(transmission=1.0, roughness=0.06, ior=1.52)
    return m


def mat_hmi_screen():
    """Dark glossy industrial HMI touch display panel."""
    from bd_materials import plastics
    m = plastics.pc()
    m.pbr = m.pbr.override(roughness=0.08, metalness=0.1, emissive="#12385B", emissive_intensity=0.35)
    return m
