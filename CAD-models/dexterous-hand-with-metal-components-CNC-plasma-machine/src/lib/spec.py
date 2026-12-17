"""Master engineering specifications for PLASMA-HAND H5.

A 20-DOF anthropomorphic 5-finger dexterous humanoid robotic hand built
100% from flat CNC plasma-cut metal sheet components across three stock gauges:
  - 2.0 mm 6061-T6 Aluminum sheet (palm chassis, ribs, wrist collar, CMC ears)
  - 1.5 mm 304 Stainless Steel sheet (wrist flange, phalanx cheeks, bridges,
    gimbals, grip pads, internal actuation rockers)
  - 1.2 mm C510 Phosphor Bronze sheet (interlocking cruciform '+' pivot axles
    and internal tendon routing guides)

Coordinate convention (Right Hand, mm, +Z up):
  +Z : proximal (wrist Z=0) to distal (fingertips Z~212)
  -Y : palmar face (front)
  +Y : dorsal face (back of hand)
  -X : radial (thumb side)
  +X : ulnar (pinky side)

Assumed fine-cut CNC plasma cutting kerf: 0.50 mm (general sheet-metal DFM
checked with --process sheet --kerf 0.5 --sheet-size 1219x2438).
"""

# ---------------------------------------------------------------------------
# Stock sheet thicknesses (mm)
# ---------------------------------------------------------------------------
T_AL = 2.0       # 6061-T6 Aluminum structural chassis plates & ribs
T_SS = 1.5       # 304 Stainless Steel finger links, bridges, pads, wrist base
T_BR = 1.2       # C510 Phosphor Bronze interlocking cruciform hinge pins & comb

# ---------------------------------------------------------------------------
# Clearances and plasma-cutting allowances (mm)
# ---------------------------------------------------------------------------
KERF_NOM = 0.50          # Assumed fine-cut plasma kerf for DFM checks
TAB_FIT_CLR = 0.15       # Per-side clearance for tab-and-slot mortises (total +0.30)
JOINT_AXIAL_CLR = 0.35   # Axial running clearance between mating clevis/tang cheeks
PIN_SLOT_CLR = 0.10      # Per-side clearance in cruciform pin half-lap slot (slot = T_BR + 0.20)
PIN_RADIAL_CLR = 0.22    # Nominal radial clearance of cruciform pin circumcircle in bore

# Slot widths derived from sheet thickness + clearance
SLOT_AL = T_AL + 2 * TAB_FIT_CLR    # 2.30 mm slot for 2.0 mm aluminum tabs
SLOT_SS = T_SS + 2 * TAB_FIT_CLR    # 1.80 mm slot for 1.5 mm stainless tabs
SLOT_BR_HALF = T_BR + 2 * PIN_SLOT_CLR  # 1.40 mm half-lap slot in 1.2 mm bronze pins

# ---------------------------------------------------------------------------
# Circular knuckle bore diameters & matching cruciform bronze pin widths (mm)
# Circumscribed dia = sqrt(w^2 + T_BR^2) <= bore - 2 * PIN_RADIAL_CLR
# Side web = (w - SLOT_BR_HALF) / 2 >= T_BR (1.20 mm)
# ---------------------------------------------------------------------------
BORE_LARGE = 6.0   # MCP splay, MCP flex, Thumb CMC opp/abd
PIN_W_LARGE = 5.4  # circ = 5.532 mm (clr 0.234), web = 2.00 mm >= 1.20

BORE_MED = 5.4     # PIP flex, Thumb MCP
PIN_W_MED = 4.8    # circ = 4.948 mm (clr 0.226), web = 1.70 mm >= 1.20

BORE_SMALL = 5.0   # DIP flex, Thumb IP
PIN_W_SMALL = 4.4  # circ = 4.561 mm (clr 0.220), web = 1.50 mm >= 1.20

# Cruciform pin retaining head geometry
PIN_HEAD_AXIAL = 1.6   # Axial protrusion outside outer cheek face (each end)
PIN_HEAD_EXTRA = 2.6   # Total extra width above shank width for T-head shoulders

# ---------------------------------------------------------------------------
# Wrist mounting interface (Z = 0 to Z = 22 mm)
# ---------------------------------------------------------------------------
WRIST_Z_BASE = 0.0
WRIST_FLANGE_OD = 66.0
WRIST_COLLAR_OD = 58.0
WRIST_BCD = 52.0
WRIST_BOLT_D = 5.2
WRIST_CONDUIT_D = 12.0
WRIST_NECK_Z0 = T_SS           # 1.5 mm (top of SS wrist flange)
WRIST_NECK_Z1 = 19.0           # bottom of Al wrist collar / palm base
WRIST_TOP_Z = WRIST_NECK_Z1 + T_AL  # 21.0 mm (top of wrist collar = palm floor)

# ---------------------------------------------------------------------------
# Palm chassis geometry (Z = 21 to ~105 mm, Y = -11 to +11 mm)
# ---------------------------------------------------------------------------
PALM_Y_OUTER = 11.0                     # Outer faces at Y = -11.0 (palmar) and +11.0 (dorsal)
PALM_Y_INNER = PALM_Y_OUTER - T_AL      # Inner faces at Y = -9.0 and +9.0 (18.0 mm cavity)
PALM_Z_BOT = WRIST_TOP_Z                # 21.0 mm
PALM_BULKHEAD_MID_Z = 54.0              # Center Z of mid bulkhead & upper thumb CMC ear
PALM_BULKHEAD_TOP_Z = 76.0              # Center Z of upper metacarpal bulkhead
PALM_SPAR_XS = (-21.0, 0.0, 21.0)       # 3 central vertical longitudinal spars
PALM_ULNAR_RIB_X = 37.5                 # Outer ulnar side structural rib X center

# ---------------------------------------------------------------------------
# Four main fingers (Index, Middle, Ring, Pinky)
# ---------------------------------------------------------------------------
# All dimensions in mm:
#   x          : finger centerline X coordinate
#   z_splay    : MCP abduction/adduction (+Y) axis Z coordinate
#   z_mcp      : MCP flexion (+X) axis Z coordinate (splay_offset = 12.0 mm)
#   l_prox     : MCP to PIP pivot-to-pivot length
#   l_mid      : PIP to DIP pivot-to-pivot length
#   l_dist     : DIP pivot to distal fingertip apex length
#   w_yoke     : outer width of MCP flex clevis cheeks (nested inside prox)
#   h_prox     : proximal knuckle height (Y depth)
#   h_mid      : middle knuckle height (Y depth)
#   h_dist     : distal knuckle height (Y depth)
#   splay_lim  : (min_deg, max_deg) about +Y
FINGER_SPECS = {
    "index": {
        "x": -31.5,
        "z_splay": 94.5,
        "z_mcp": 110.0,
        "l_prox": 42.0,
        "l_mid": 26.0,
        "l_dist": 22.0,
        "w_yoke": 12.4,
        "h_prox": 14.8,
        "h_mid": 13.2,
        "h_dist": 11.6,
        "splay_lim": (-14.0, 8.0),
    },
    "middle": {
        "x": -10.5,
        "z_splay": 98.5,
        "z_mcp": 114.0,
        "l_prox": 46.0,
        "l_mid": 29.0,
        "l_dist": 23.0,
        "w_yoke": 12.8,
        "h_prox": 15.4,
        "h_mid": 13.6,
        "h_dist": 12.0,
        "splay_lim": (-10.0, 10.0),
    },
    "ring": {
        "x": 10.5,
        "z_splay": 93.5,
        "z_mcp": 109.0,
        "l_prox": 43.0,
        "l_mid": 27.0,
        "l_dist": 22.0,
        "w_yoke": 12.4,
        "h_prox": 14.8,
        "h_mid": 13.2,
        "h_dist": 11.6,
        "splay_lim": (-8.0, 12.0),
    },
    "pinky": {
        "x": 31.5,
        "z_splay": 88.5,
        "z_mcp": 104.0,
        "l_prox": 34.0,
        "l_mid": 24.0,
        "l_dist": 21.0,
        "w_yoke": 11.4,
        "h_prox": 13.6,
        "h_mid": 12.2,
        "h_dist": 11.0,
        "splay_lim": (-6.0, 16.0),
    },
}

# Derived width stack-up helper for any finger (strict alternating clevis-tang):
#   w_yoke (outer)                  : MCP flex inner clevis cheeks
#   w_prox = w_yoke + 2*(CLR + SS)  : Proximal cheeks wrap OUTSIDE yoke
#   w_mid  = w_yoke                 : Middle cheeks nest INSIDE proximal
#   w_dist = w_mid - 2*(SS + CLR)   : Distal inner cheeks nest INSIDE middle
def finger_widths(w_yoke: float) -> dict:
    w_prox = w_yoke + 2.0 * (JOINT_AXIAL_CLR + T_SS)
    w_mid = w_yoke
    w_dist_inner = w_mid - 2.0 * (T_SS + JOINT_AXIAL_CLR)
    return {
        "w_yoke": w_yoke,
        "w_prox": w_prox,
        "w_mid": w_mid,
        "w_dist_inner": w_dist_inner,
        "w_dist_pad": w_dist_inner + 2.6,
    }


# ---------------------------------------------------------------------------
# Thumb (4-DOF opposable: CMC opp + CMC abd + MCP flex + IP flex)
# ---------------------------------------------------------------------------
THUMB_CMC_ORIGIN = (-38.0, -10.5, 44.0)  # Vertical +Z opposition axis center
THUMB_EAR_Z_LOW = 34.0                   # Center Z of lower aluminum CMC ear (Z 33..35)
THUMB_EAR_Z_HIGH = 54.0                  # Center Z of upper aluminum CMC ear (Z 53..55)
THUMB_TURRET_R_OFFSET = 12.0             # Radial offset from CMC opp axis to CMC abd axis (at opp=0, along -X)
THUMB_TURRET_Z_OFFSET = 6.0              # Z offset from CMC origin to CMC abd axis (Z=50.0)
THUMB_BASE_TILT_DEG = 52.0               # Neutral as-built tilt from +Z toward -X (at opp=0, abd=0)
THUMB_L_META = 28.0                      # CMC abd to MCP pivot length
THUMB_L_PROX = 30.0                      # MCP to IP pivot length
THUMB_L_DIST = 25.0                      # IP pivot to thumb tip apex length
THUMB_W_TURRET = 13.6                    # Width of thumb CMC abd inner clevis
THUMB_H_META = 16.0
THUMB_H_PROX = 14.8
THUMB_H_DIST = 13.4

# ---------------------------------------------------------------------------
# Visual finish palette (material factories created inside model bodies)
# ---------------------------------------------------------------------------
COLOR_AL_LIGHT = "#C5CCD3"   # Bead-blasted 6061-T6 aluminum outer palm plates
COLOR_AL_DARK = "#363E47"    # Hard-anodized dark gunmetal structural ribs & dorsal armor
COLOR_SS_BRIGHT = "#AEB6BF"  # Brushed 304 stainless finger phalanges & linkages
COLOR_SS_DARK = "#59636E"    # Satin tumbled stainless wrist flange & internal rockers
COLOR_BRONZE = "#C59347"     # C510 phosphor bronze cruciform hinge pins & grip accents
