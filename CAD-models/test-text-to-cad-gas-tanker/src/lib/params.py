"""Principal particulars, datums, hull-form equations, and finish palette.

Vessel: E-Cryo 120 — 12,000 m^3 Battery-Electric Moss-Type Liquefied Gas Carrier.
Scale: 1:1 engineering scale in millimetres (mm), +Z up.
Coordinate frame:
  +X : Forward (bow)   | -X : Aft (stern)     | X = 0 : Midships
  +Y : Port            | -Y : Starboard       | Y = 0 : Centerline plane
  +Z : Up              | Z = 0 : Keel baseline
"""

from __future__ import annotations

import math

# ---------------------------------------------------------------------------
# Principal vessel dimensions (mm)
# ---------------------------------------------------------------------------
X_STERN = -58_000.0            # Aft transom baseline X
X_BOW_DECK = 58_000.0          # Forward forecastle deck stem tip X
X_BULB_TIP = 62_000.0          # Forwardmost bulbous bow tip X (LOA = 120.0 m)
LOA = X_BULB_TIP - X_STERN     # 120,000 mm (120.0 m)

BEAM = 22_000.0                # 22.0 m molded beam
HALF_BEAM = BEAM / 2.0         # 11,000 mm

Z_KEEL = 0.0                   # Flat-of-bottom keel baseline
Z_DRAFT = 6_200.0              # Design load waterline (6.2 m)
Z_BOOTTOP_TOP = 6_850.0        # Top of white boot-top band
Z_EV_STRIPE_BOT = 10_650.0     # Bottom of electric-cyan EV accent stripe
Z_EV_STRIPE_TOP = 11_100.0     # Top of electric-cyan EV accent stripe
Z_MAIN_DECK = 11_500.0         # Main weather deck (11.5 m molded depth)

# Forecastle deck forward
X_FORECASTLE_AFT = 37_500.0    # Start of raised forecastle deck
Z_FORECASTLE_DECK = 14_200.0   # Forecastle deck level (2.7 m above main deck)
BULWARK_H = 1_150.0            # Perimeter deck bulwark height
BULWARK_T = 320.0              # Bulwark wall thickness

# Double hull / internal cavity datums
DOUBLE_BOTTOM_H = 2_400.0      # Tank top Z inside cargo holds
HOLD_SIDE_WALL_Y = 8_600.0     # Inner wing-ballast longitudinal bulkhead Y
HOLD_X_AFT = -20_500.0         # Aft bulkhead of cargo tank bay
HOLD_X_FWD = 34_500.0          # Forward bulkhead of cargo tank bay

# Aft propulsion & battery vault cavity (below main deck)
ENG_ROOM_X_AFT = -48_500.0
ENG_ROOM_X_FWD = -33_500.0
ENG_ROOM_Y = 7_400.0
ENG_ROOM_Z_FLOOR = 2_600.0

# ---------------------------------------------------------------------------
# Hull-form analytical functions (shared by hull, deck fittings, powertrain)
# ---------------------------------------------------------------------------
def _smoothstep(edge0: float, edge1: float, x: float) -> float:
    if x <= edge0:
        return 0.0
    if x >= edge1:
        return 1.0
    t = (x - edge0) / (edge1 - edge0)
    return t * t * (3.0 - 2.0 * t)


def stern_keel_z(x: float) -> float:
    """Keel / stern counter bottom Z elevation at station x.

    Flat keel Z=0 from X=-28,000 forward to X=+47,500.
    Aft of X=-28,000 rises smoothly to Z=5,550 under the stern counter
    to give generous clearance above twin 360-deg electric Azipod thrusters.
    Forward of X=+47,500 rises smoothly into the bow stem forefoot.
    """
    if x < -28_000.0:
        # Smooth upward run: reaches Z=5,350 at X=-51,000 and Z=5,650 at transom
        return (
            5_300.0 * _smoothstep(28_000.0, 52_000.0, -x)
            + 350.0 * _smoothstep(52_000.0, -X_STERN, -x)
        )
    if x > 47_500.0:
        t = _smoothstep(47_500.0, X_BOW_DECK, x)
        return 4_600.0 * (t ** 1.4)
    return 0.0


def hull_half_beam_at(x: float, z: float) -> float:
    """Smooth C1-continuous parametric hull half-beam y(x, z) in mm.

    Parallel midbody spans X in [-24,000, +24,000] at full HALF_BEAM = 11,000 mm.
    Aft tapers smoothly to a crisp wide transom (half-beam ~7,800 mm at deck).
    Forward tapers to a sleek flared raked bow.
    """
    # Longitudinal deck half-beam envelope (C1 smooth at X = +-24,000)
    if x >= 24_000.0:
        u = min(max((x - 24_000.0) / (X_BOW_DECK + 2_500.0 - 24_000.0), 0.0), 1.0)
        s = _smoothstep(0.0, 1.0, u)
        # Smooth naval entrance tapering down toward bow stem
        deck_y = HALF_BEAM * (1.0 - 0.96 * (u ** 2.05))
        # Graceful bow flare: narrower below waterline than at deck/forecastle
        z_norm = min(max(z / Z_MAIN_DECK, 0.0), 1.4)
        flare_factor = 0.68 + 0.32 * _smoothstep(0.12, 1.0, z_norm)
        base_y = max(deck_y * (1.0 - (1.0 - flare_factor) * s), 220.0)
    elif x <= -24_000.0:
        u = min(max((-24_000.0 - x) / (-24_000.0 - X_STERN), 0.0), 1.0)
        # Transom half-beam tapers smoothly from 11,000 mm to 7,800 mm at deck
        deck_y = HALF_BEAM * (1.0 - 0.29 * (u ** 2.0))
        base_y = deck_y
    else:
        base_y = HALF_BEAM

    # Compute C1-smooth bottom flat half-width ratio first so z == z_bot is continuous
    if x > 24_000.0:
        s = _smoothstep(24_000.0, X_BOW_DECK, x)
        flat_ratio = 0.72 * (1.0 - 0.65 * s)
    elif x < -24_000.0:
        s = _smoothstep(24_000.0, -X_STERN, -x)
        flat_ratio = 0.72 * (1.0 - 0.25 * s)
    else:
        flat_ratio = 0.72

    # Vertical bilge turn from stern_keel_z(x) up to bilge_top
    z_bot = stern_keel_z(x)
    flat_y = base_y * flat_ratio
    if z <= z_bot:
        return max(flat_y, 120.0)

    # Bilge radius height: 2,500 mm in midbody, tighter toward stern counter
    bilge_h = 2_500.0 * (1.0 - 0.45 * _smoothstep(30_000.0, -X_STERN, -x))
    dz = z - z_bot
    if dz >= bilge_h:
        # Above bilge turn, add graceful outward forecastle flare forward
        if x > 32_000.0 and z > Z_MAIN_DECK:
            u_fwd = _smoothstep(32_000.0, X_BOW_DECK, x)
            extra = 550.0 * u_fwd * ((z - Z_MAIN_DECK) / (Z_FORECASTLE_DECK - Z_MAIN_DECK))
            return base_y + extra
        return base_y

    # Quarter-ellipse bilge transition
    frac = dz / max(bilge_h, 1.0)
    bulge = math.sqrt(max(0.0, 1.0 - (1.0 - frac) ** 2))
    return max(flat_y + (base_y - flat_y) * bulge, 120.0)


# ---------------------------------------------------------------------------
# Cargo system (Moss spherical cryogenic tanks & midships manifold)
# ---------------------------------------------------------------------------
# 3 Moss-Rosenberg spherical cryogenic cargo tanks along centerline Y=0
TANKS = (
    # (name, x_center, radius, z_center)
    ("tank_1_fwd",  25_200.0, 6_500.0, 12_200.0),   # 13.0 m diameter forward sphere
    ("tank_2_mid",   7_400.0, 7_200.0, 12_200.0),   # 14.4 m diameter midships sphere
    ("tank_3_aft", -11_200.0, 7_200.0, 12_200.0),   # 14.4 m diameter aft sphere
)

# Centerline elevated cryogenic pipe rack & walkway height (above tank crowns)
PIPE_BRIDGE_Z = 20_500.0
PIPE_BRIDGE_W = 2_400.0

# Midships shore manifold & hose-handling crane (between Tank 2 and Tank 3)
MANIFOLD_X = -1_900.0
CRANE_X = -1_900.0
CRANE_Y = -7_900.0            # Starboard midships pedestal
CRANE_PEDESTAL_H = 4_200.0    # Above main deck (top at Z=15,700)

# Cargo compressor / reliquefaction deckhouse (port midships between Tank 2 & 3)
COMPRESSOR_X = -1_900.0
COMPRESSOR_Y = 7_900.0

# ---------------------------------------------------------------------------
# EV Propulsion & Megawatt Battery System (BESS)
# ---------------------------------------------------------------------------
AZIPOD_X = -51_000.0
AZIPOD_Y = 4_800.0             # Twin pods at Y = +4,800 (port) and Y = -4,800 (stbd)
AZIPOD_MOUNT_Z = 4_850.0       # Hull thruster boss underside Z (clears stern counter)
AZIPOD_SHAFT_Z = 2_350.0       # Propeller shaft axis Z
AZIPOD_PROP_R = 1_750.0        # 3.5 m diameter 5-blade bronze propeller (tip Z=600 > 0)
AZIPOD_CLEARANCE = 40.0        # Axial/radial running clearance for rotating parts

# Twin transverse bow thruster tunnels
BOW_THRUSTER_XS = (43_500.0, 46_500.0)
BOW_THRUSTER_Z = 2_600.0
BOW_THRUSTER_R = 850.0         # 1.7 m bore diameter

# Deck-mounted Modular Megawatt BESS Battery Bay (aft of Tank 3 fire bulkhead)
BESS_BAY_X_MIN = -31_600.0
BESS_BAY_X_MAX = -22_400.0
BESS_BAY_Y_MAX = 8_400.0
BESS_PLATFORM_Z = Z_MAIN_DECK + 350.0   # Raised ventilated steel battery plinth

# Megawatt Charging System (MCS) Shore-Power Boom Station (starboard aft BESS bay)
MCS_X = -27_000.0
MCS_Y = -9_400.0
MCS_PEDESTAL_H = 3_100.0

# ---------------------------------------------------------------------------
# Aft Zero-Emission Superstructure (Bridge & Accommodation Block)
# ---------------------------------------------------------------------------
SUPER_X_AFT = -49_200.0
SUPER_X_FWD = -33_800.0
SUPER_BASE_W = 17_600.0        # 17.6 m wide base tier (fits inside 22 m hull beam)
TIER_H = 2_900.0               # 2.9 m per deck tier
N_TIERS = 5                    # 5 tiers -> bridge floor at Z = 11,500 + 4*2,900 = 23,100
BRIDGE_FLOOR_Z = Z_MAIN_DECK + 4 * TIER_H   # 23,100 mm
BRIDGE_ROOF_Z = Z_MAIN_DECK + 5 * TIER_H    # 26,000 mm
BRIDGE_WING_SPAN = 23_600.0    # Bridge wings project slightly beyond 22 m beam for berthing view

# ---------------------------------------------------------------------------
# Marine Finish & Color Palette (sRGB hex)
# ---------------------------------------------------------------------------
COL_ANTIFOULING = "#962B22"    # Classic maritime red oxide underwater hull
COL_BOOTTOP = "#EDF2F7"        # Crisp off-white waterline stripe
COL_HULL_NAVY = "#1A324B"      # Deep maritime navy-slate topsides
COL_EV_CYAN = "#00B8D9"        # Zero-emission EV electric cyan accent
COL_EV_GLOW = "#00E5FF"        # Bright EV status indicator cyan
COL_DECK_SLATE = "#455563"     # Anti-skid weather deck slate
COL_WALKWAY = "#2C6658"        # High-grip maritime teal-green walkway
COL_WHITE = "#F3F6FA"          # Marine white (superstructure, Moss domes, BESS)
COL_LIGHT_GREY = "#CFD8E3"     # Galvanized / structural light steel
COL_DARK_STEEL = "#2B3540"     # Dark gunmetal / skirt / machinery steel
COL_STAINLESS = "#D4DCE4"      # Cryogenic stainless steel piping
COL_BRONZE = "#C59A42"         # Marine manganese-bronze propellers
COL_SAFETY_YELLOW = "#E5A91A"  # Hose crane, handrails, safety frames
COL_SAFETY_ORANGE = "#E85D04"  # Enclosed lifeboats, HV cable conduits
COL_VALVE_RED = "#D63031"      # Emergency shutoff / fire main
COL_VALVE_BLUE = "#1E78D8"     # Cryogenic liquid header accent
COL_SOLAR_PV = "#142642"       # Monocrystalline marine solar PV array
COL_GLASS_TINT = "#4B6478"     # Smoked bridge glazing tint (transmission=1)
COL_RUBBER = "#1E2226"         # Fenders / elastomeric seals


def marine_steel(color: str, roughness: float = 0.42, metalness: float = 0.15):
    """Painted marine structural steel material (lazy import of bd_materials)."""
    from bd_materials import metals

    mat = metals.mild_steel()
    mat.pbr = mat.pbr.override(roughness=roughness, metalness=metalness)
    return mat, color


def marine_aluminum(color: str, roughness: float = 0.34, metalness: float = 0.35):
    """Marine-grade aluminum cladding / cryogenic dome skin."""
    from bd_materials import metals

    mat = metals.aluminum()
    mat.pbr = mat.pbr.override(roughness=roughness, metalness=metalness)
    return mat, color


def marine_stainless(roughness: float = 0.24):
    """Brushed 316L marine cryogenic stainless steel."""
    from bd_materials import metals

    mat = metals.stainless()
    mat.pbr = mat.pbr.override(roughness=roughness, metalness=0.88)
    return mat, COL_STAINLESS


def marine_bronze():
    """Polished Ni-Al marine propeller bronze."""
    from bd_materials import metals

    mat = metals.bronze()
    mat.pbr = mat.pbr.override(roughness=0.20, metalness=0.92)
    return mat, COL_BRONZE


def smoked_bridge_glass():
    """Tinted marine bridge glass (clear transmissive with mid-slate tint)."""
    from bd_materials import glass

    mat = glass.soda_lime()
    mat.pbr = mat.pbr.override(transmission=1.0, roughness=0.05, ior=1.52)
    return mat, COL_GLASS_TINT


def apply_finish(part, finish_tuple, label: str | None = None):
    """Assign material, explicit color, and optional label to a shape."""
    mat, color = finish_tuple
    if label is not None:
        part.label = label
    part.material = mat
    part.color = color
    return part
