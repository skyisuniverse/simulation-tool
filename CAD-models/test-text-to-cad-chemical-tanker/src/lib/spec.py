"""Master naval architecture dimensions, station math, and finishes for the EV chemical tanker.

Vessel concept: "e-Chem 5000" — All-Electric IMO Type II Coastal Chemical Tanker
Scale: 1:100 (1 mm in CAD = 0.1 m full-scale; 10 mm = 1.0 m).
  - Full-scale equivalent: 96.0 m LOA x 16.0 m Beam x 8.6 m Depth (5.2 m Design Draft)
  - Cargo capacity: 12 segregated duplex stainless-steel tanks (~5,400 m^3 full-scale)
  - Propulsion: Zero-emission battery-electric (~14 MWh LFP) driving twin 360-deg electric
    azimuth thrusters (Azipods) + electric bow tunnel thruster + MCS shore charging + solar roof.

Coordinate system (SNAME / ISO naval convention, right-handed, +Z up):
  - X: Longitudinal, +X = Forward (Bow), -X = Aft (Stern), X = 0 at midships
  - Y: Transverse, +Y = Port, -Y = Starboard, Y = 0 on centerline
  - Z: Vertical, Z = 0 at keel baseline, +Z = Up
"""

import math

# ---------------------------------------------------------------------------
# Principal Dimensions (mm, 1:100 scale)
# ---------------------------------------------------------------------------
SCALE = 100.0
LOA = 960.0                   # X from -480 (stern transom) to +480 (bow stem)
X_STERN = -480.0
X_BOW = 480.0
BEAM = 160.0                  # Moulded breadth B (Y from -80 to +80)
HALF_BEAM = BEAM / 2.0        # 80.0 mm

DEPTH = 86.0                  # Main cargo deck top at Z = 86.0
DRAFT = 52.0                  # Design waterline at Z = 52.0
Z_ANTIFOUL_TOP = 50.0         # Antifouling red top
Z_BOOTTOP_TOP = 55.0          # EV teal waterline boot-top stripe top
Z_DECK_BOTTOM = 84.0          # Main deck plate underside (hull topsides meet deck here)
Z_MAIN_DECK = 86.0            # Main cargo deck top surface

# Forecastle (raised forward deck)
X_FCASTLE_START = 352.0       # Forward break of forecastle
Z_FCASTLE_DECK = 104.0        # Forecastle deck top surface
Z_FCASTLE_BULWARK_TOP = 115.0 # Flared bow bulwark rim

# Hull parallel midbody and double-hull envelope
X_MID_AFT = -270.0            # Aft end of parallel midbody
X_MID_FWD = 250.0             # Forward end of parallel midbody
BILGE_RADIUS = 18.0           # Midbody bilge turn radius
DOUBLE_BOTTOM_H = 12.0        # Double bottom tank-top height (cargo zone floor)
DOUBLE_SIDE_W = 11.0          # Double hull wing tank thickness

# Stern thruster flat (under aft skeg for twin Azipods)
X_STERN_FLAT_FWD = -395.0
Z_STERN_FLAT = 34.0           # Underside of aft stern overhang at Azipod mounts

# ---------------------------------------------------------------------------
# Cargo Zone Layout (6 pairs = 12 Segregated Duplex Stainless Tanks)
# ---------------------------------------------------------------------------
N_TANK_PAIRS = 6
X_CARGO_AFT = -266.0          # Aft cargo bulkhead (forward face of cofferdam)
X_CARGO_FWD = 244.0           # Forward cargo bulkhead (aft face of forward peak)
CARGO_ZONE_LEN = X_CARGO_FWD - X_CARGO_AFT  # 510.0 mm
TANK_BAY_LEN = CARGO_ZONE_LEN / N_TANK_PAIRS  # 85.0 mm per tank pair

# Transverse web girder / bulkhead X stations (7 stations enclosing 6 tank bays)
TANK_BULKHEAD_XS = tuple(
    X_CARGO_AFT + i * TANK_BAY_LEN for i in range(N_TANK_PAIRS + 1)
)
# Tank center X coordinates (6 bays: -223.5, -138.5, -53.5, +31.5, +116.5, +201.5)
TANK_CENTER_XS = tuple(
    X_CARGO_AFT + (i + 0.5) * TANK_BAY_LEN for i in range(N_TANK_PAIRS)
)

# Individual internal tank dimensions (strictly clear inside double hull cavity)
TANK_LEN = 79.0               # 6 mm bulkhead space between adjacent tanks
TANK_HALF_GAP_CL = 3.0        # Centerline longitudinal bulkhead half-thickness (6 mm total)
TANK_OUTER_Y = 64.0           # Leaves 5 mm clear inside 69 mm inner double-side wall
TANK_WIDTH = TANK_OUTER_Y - TANK_HALF_GAP_CL  # 61.0 mm each tank
TANK_Z_MIN = 14.0             # 2 mm above Z=12 inner double-bottom
TANK_Z_MAX = 82.0             # 2 mm below Z=84 deck underside

# External transverse deck girders (signature stainless chemical tanker feature)
GIRDER_Z_MIN = Z_MAIN_DECK    # 86.0
GIRDER_HEIGHT = 4.0           # Top at Z = 90.0
GIRDER_Z_MAX = GIRDER_Z_MIN + GIRDER_HEIGHT  # 90.0
GIRDER_THICK = 3.6
GIRDER_HALF_SPAN = 74.0       # Spans Y = -74 to +74 (clear of perimeter bulwark/rail)

# Central longitudinal pipe rack & elevated crew catwalk
PIPE_RACK_HALF_W = 15.0       # Pipes occupy Y = -13.5 to +13.5
PIPE_Z_CENTER = 94.5          # Longitudinal chemical pipes run above girders (Z=90)
CATWALK_Z_BOTTOM = 100.0
CATWALK_Z_TOP = 101.6
CATWALK_HALF_W = 6.5

# Midships Cargo Manifold & Straddling Hose-Handling Crane Portal
X_MANIFOLD = -11.0            # Aligned cleanly with midships bulkhead girder #3
MANIFOLD_X_MIN = -26.0
MANIFOLD_X_MAX = 4.0
X_CRANE = 31.5                # Centered over Tank Bay 4? Wait: put crane portal at X = -11 or X = +22?
# Put crane portal straddling the pipe rack cleanly just forward of the manifold, centered at X = +18.0
X_CRANE_PORTAL = 18.0
CRANE_PORTAL_LEG_Y = 17.5     # Legs outside the pipe rack (Y = +/-17.5) and inside tank domes (Y >= 25)
CRANE_PORTAL_Z_TOP = 106.0    # Clears catwalk (Z=101.6) + handrail clearance? Put portal deck at Z=108.0
CRANE_BASE_Z = 108.0          # Top of portal bridge deck where crane pedestal mounts
CRANE_PEDESTAL_H = 14.0       # Slewing ring at Z = 122.0
CRANE_SLEW_Z = CRANE_BASE_Z + CRANE_PEDESTAL_H  # 122.0
CRANE_BOOM_PIVOT_Z = CRANE_SLEW_Z + 11.0        # 133.0
CRANE_BOOM_LEN = 88.0         # Reaches cleanly past Y = +/-80 ship side for hose handling

# ---------------------------------------------------------------------------
# EV Powertrain & Battery Room Layout
# ---------------------------------------------------------------------------
# IMO safety cofferdam between cargo zone (X=-266) and EV technical/battery zone (X=-278)
X_COFFERDAM_AFT = -278.0      # 12 mm cofferdam separation from hazardous cargo zone

# Internal Aft Battery & Power Electronics Room (inside double hull, strictly above rising stern)
X_BATT_ROOM_AFT = -362.0
X_BATT_ROOM_FWD = -282.0
Z_BATT_FLOOR = 35.0           # Strictly above aft hull keel_z (-362 -> 27.2 mm), leaving >= 7.8 mm bottom plating
Z_BATT_CEILING = 82.0         # Below Z=84 main deck underside

# Deck-level EV Thermal Management & Megawatt Charging Station (MCS) Module
X_MCS_FWD = -282.0            # Aft of cofferdam, forward of superstructure
X_MCS_AFT = -324.0
MCS_HALF_W = 54.0
MCS_Z_TOP = 110.0             # Flush with Tier 1 accommodation height

# Twin 360-deg Electric Azimuth Thrusters (Azipods)
X_AZIPOD = -428.0
Y_AZIPOD = 36.0               # Port at +36, Starboard at -36
Z_AZIPOD_MOUNT = Z_STERN_FLAT # 34.0 (flush with stern underside flat)
Z_AZIPOD_AXIS = 13.0          # Propeller centerline Z (nozzle outer R=11.5 -> Z=1.5..24.5, safe above keel Z=0)
AZIPOD_NOZZLE_R_OUT = 11.5
AZIPOD_NOZZLE_R_IN = 9.8
AZIPOD_PROP_R = 9.3

# Electric Bow Tunnel Thruster
X_BOW_THRUSTER = 370.0
Z_BOW_THRUSTER = 22.0
R_BOW_TUNNEL = 9.0

# ---------------------------------------------------------------------------
# Aft Accommodation Superstructure, Panoramic Bridge & Free-Fall Lifeboat
# ---------------------------------------------------------------------------
X_SUPER_FWD = -326.0          # 2 mm expansion/walkway gap aft of MCS house (or seamlessly integrated)
X_SUPER_AFT = -436.0          # Leaves stern mooring & free-fall lifeboat launch deck (-480..-436)
Z_TIER1_TOP = 110.0           # Main poop / accommodation deck (H = 24 mm -> 2.4 m)
Z_TIER2_TOP = 134.0           # Officer deck (H = 24 mm)
Z_TIER3_TOP = 158.0           # Captain & Cargo Control Room deck (H = 24 mm)
Z_BRIDGE_TOP = 184.0          # Navigation bridge roof (H = 26 mm)
Z_MAST_BASE = Z_BRIDGE_TOP
Z_RADAR_SCANNER = 244.0       # Articulated X-band radar scanner height

# Free-fall chemical-tanker lifeboat at stern centerline
X_LIFEBOAT_AFT = -476.0
X_LIFEBOAT_FWD = -438.0

# ---------------------------------------------------------------------------
# Analytical Hull Envelope Functions
# Used by hull.py AND verified by internal subsystems so internal geometry
# never pierces the hull shell.
# ---------------------------------------------------------------------------
def _smoothstep(t: float) -> float:
    t = max(0.0, min(1.0, t))
    return t * t * (3.0 - 2.0 * t)


def hull_half_beam_at_deck(x: float) -> float:
    """Half-beam of the hull at the main deck sheer line (Z = 86)."""
    if x >= X_MID_AFT and x <= X_MID_FWD:
        return HALF_BEAM
    if x > X_MID_FWD:
        # Forward bow taper: smooth fuller chemical-tanker bow converging to rounded stem
        u = (x - X_MID_FWD) / (X_BOW - X_MID_FWD)  # 0 -> 1
        u = max(0.0, min(1.0, u))
        # Cosine-like convex waterline fullness, ending at 2.2 mm rounded stem half-width
        return 2.2 + (HALF_BEAM - 2.2) * math.pow(1.0 - math.pow(u, 1.85), 0.72)
    else:
        # Aft stern taper: broad transom stern (~54 mm half-beam) typical of modern twin-azipod ships
        u = (X_MID_AFT - x) / (X_MID_AFT - X_STERN)  # 0 -> 1
        u = max(0.0, min(1.0, u))
        return HALF_BEAM - (HALF_BEAM - 54.0) * math.pow(u, 1.9)


def hull_keel_z(x: float) -> float:
    """Bottom keel Z elevation along the ship length."""
    if x >= X_MID_AFT and x <= 395.0:
        return 0.0
    if x > 395.0:
        # Forward forefoot curves smoothly up toward bulbous bow / stem
        u = (x - 395.0) / (X_BOW - 395.0)
        u = max(0.0, min(1.0, u))
        return 36.0 * math.pow(u, 2.2)
    else:
        # Aft pram stern rises smoothly from Z=0 at X=-270 to Z_STERN_FLAT=34 at X=-395,
        # then flat/slight rise from -395 to -480 for clean Azipod clearance
        if x >= X_STERN_FLAT_FWD:
            u = (X_MID_AFT - x) / (X_MID_AFT - X_STERN_FLAT_FWD)
            return Z_STERN_FLAT * _smoothstep(u)
        else:
            u = (X_STERN_FLAT_FWD - x) / (X_STERN_FLAT_FWD - X_STERN)
            # Keep completely flat at Z_STERN_FLAT around X_AZIPOD (-428) then lift gently at transom
            if x >= -448.0:
                return Z_STERN_FLAT
            v = (-448.0 - x) / (-448.0 - X_STERN)
            return Z_STERN_FLAT + 18.0 * _smoothstep(v)


def hull_section_width_factor(x: float, frac_z: float) -> float:
    """Normalized half-beam factor (0..1 of deck half-beam) at vertical fraction frac_z in [0, 1].

    frac_z = 0 at local keel_z(x), frac_z = 1 at local deck_z(x).
    """
    if x >= X_MID_AFT and x <= X_MID_FWD:
        # Parallel midbody: flat bottom, circular bilge turn, vertical sides
        if frac_z >= 0.22:
            return 1.0
        # Smooth bilge curve from flat bottom half-width 0.78 to 1.0
        t = frac_z / 0.22
        return 0.78 + 0.22 * math.sin(t * math.pi * 0.5)
    elif x > X_MID_FWD:
        # Forward bow: transitions from full midbody to sleek V-flared bow
        u = max(0.0, min(1.0, (x - X_MID_FWD) / (X_BOW - X_MID_FWD)))
        # Bottom narrows more strongly toward bow, creating classic wave-piercing bow flare
        flare_power = 0.22 + 0.58 * _smoothstep(u)
        bottom_frac = 0.78 * (1.0 - _smoothstep(u)) + 0.10 * _smoothstep(u)
        if frac_z <= 0.0:
            return bottom_frac
        # Smooth transition from narrow lower hull to flared upper sheer
        midbody_w = 1.0 if frac_z >= 0.22 else (0.78 + 0.22 * math.sin((frac_z / 0.22) * math.pi * 0.5))
        bow_w = bottom_frac + (1.0 - bottom_frac) * math.pow(frac_z, flare_power)
        blend = _smoothstep(u)
        return (1.0 - blend) * midbody_w + blend * bow_w
    else:
        # Aft stern: broad flat pram underside for twin Azipods, curving cleanly into sides
        u = max(0.0, min(1.0, (X_MID_AFT - x) / (X_MID_AFT - X_STERN)))
        blend = _smoothstep(u)
        # Keep broad flat bottom (~0.76 of local beam) for twin Azipods at Y=+/-36
        if frac_z >= 0.25:
            return 1.0 - 0.04 * blend * (1.0 - frac_z)
        t = frac_z / 0.25
        bot = 0.78 * (1.0 - 0.10 * blend)
        return bot + (1.0 - 0.04 * blend * 0.75 - bot) * math.sin(t * math.pi * 0.5)


def hull_deck_z(x: float) -> float:
    """Top sheer height of the main hull body (Z=86 across midbody/aft, slight sheer lift at bow)."""
    if x <= X_MID_FWD:
        return Z_MAIN_DECK
    # Gentle sheer rise forward from 86 to 90 before forecastle steps up to 104
    u = max(0.0, min(1.0, (x - X_MID_FWD) / (X_BOW - X_MID_FWD)))
    return Z_MAIN_DECK + 4.0 * _smoothstep(u)


# ---------------------------------------------------------------------------
# Color Palette (sRGB hex) — Clean Modern Scandinavian EV Chemical Tanker
# ---------------------------------------------------------------------------
COLOR_ANTIFOUL = "#8C2D25"       # Marine antifouling oxide red (below waterline)
COLOR_EV_TEAL = "#00B4A2"        # Electric vessel cyan-teal accent (boot-top, EV stripes, MCS accents)
COLOR_HULL_NAVY = "#1B365D"      # Deep maritime navy blue topsides
COLOR_DECK_GREEN = "#3F6B59"     # Classic chemical-resistant epoxy green cargo deck
COLOR_DECK_GREY = "#6B747C"      # Non-skid grey walkways, forecastle & poop decks
COLOR_SUPER_WHITE = "#F1F4F7"    # Crisp marine white accommodation & bridge
COLOR_BRIDGE_GLASS = "#6E8B9E"   # Mid blue-grey tint for smoked transmissive glazing
COLOR_BRIDGE_DARK = "#242B33"    # Interior bridge console & window recess liner
COLOR_STAINLESS = "#CFD6DC"      # Duplex 2205 stainless steel (tanks, domes, chemical pipes)
COLOR_STEEL_DARK = "#3A424A"     # Heavy marine steel (winches, anchors, bollards, crane base)
COLOR_CRANE_YELLOW = "#E6A817"   # High-visibility marine crane yellow-gold
COLOR_LIFEBOAT_ORANGE = "#E85D04"# SOLAS international safety orange
COLOR_FIRE_RED = "#C92A2A"       # Fire-fighting foam monitors & port navigation light
COLOR_STBD_GREEN = "#1E9E52"     # Starboard navigation light
COLOR_BRONZE = "#B88B4A"         # Nickel-aluminum-bronze marine propellers
COLOR_BATTERY_WHITE = "#E5ECEF"  # Marine LFP battery rack cabinets
COLOR_HV_ORANGE = "#F26419"      # High-voltage EV DC busbars & shore-charging cable accents
COLOR_SOLAR_CELL = "#182848"     # Deep monocrystalline marine photovoltaic panels
COLOR_CATWALK_YELLOW = "#D4A017" # Safety walkway edge / handrail highlight
