"""Master naval architecture specification for the E-RoRo 140 All-Electric Ro-Ro Vessel.

Coordinate convention (right-handed, mm, +Z up):
  +X : Forward (Bow)     X = 0 is midship; stern transom at -68 m, bow stem ~+70 m, bulb tip +72 m
  +Y : Port (Left)       Y = 0 is centerline; hull half-beam = 12 m (24 m molded breadth)
  -Y : Starboard (Right)
  +Z : Up                Z = 0 is keel baseline

All dimensions are 1:1 full scale in millimetres (1 m = 1000.0 mm).
No build123d kernel objects are created at import time so scripts stay lazy.
"""

M = 1000.0  # 1 metre in mm

# ---------------------------------------------------------------------------
# Principal Particulars
# ---------------------------------------------------------------------------
LOA = 138.0 * M             # Length overall (transom -68 m to bow stem/bulb +70 m)
X_STERN = -68.0 * M         # Aft transom plane
X_BOW_DECK = 69.5 * M       # Stem tip at weather deck
X_BULB_TIP = 69.5 * M       # Forwardmost point of integrated bulbous bow
BEAM = 24.0 * M             # Molded breadth
HALF_BEAM = BEAM / 2.0      # 12.0 m
DRAFT = 5.8 * M             # Design waterline (Z = 5.8 m)
BOOT_TOP_Z = 6.5 * M        # Top of waterline boot-topping band
LOWER_HULL_TOP_Z = 11.4 * M # Top of dark marine-navy hull topside
WEATHER_DECK_Z = 22.8 * M   # Top surface of enclosed garage weather deck

# ---------------------------------------------------------------------------
# Internal Structural Decks (Top surface Z and slab thickness)
# ---------------------------------------------------------------------------
# Tank top / Deck 1 (Lower Hold + Twin EV Battery Vaults)
DECK1_Z = 2.8 * M           # Tank top floor surface
DECK1_SLAB = 0.6 * M        # Structural tank top thickness (2.2 -> 2.8 m)

# Deck 2 (Main Ro-Ro Vehicle Deck — Heavy EV Trucks & Trailers, 5.2 m clear)
DECK2_Z = 8.8 * M           # Main vehicle deck driving surface
DECK2_SLAB = 0.6 * M        # Structural deck slab (8.2 -> 8.8 m)

# Deck 3 (Upper Vehicle Deck — Vans & Cars, 4.1 m clear)
DECK3_Z = 14.5 * M          # Upper vehicle deck surface (8.8 + 5.2 clear + 0.5 slab)
DECK3_SLAB = 0.5 * M        # Structural deck slab (14.0 -> 14.5 m)

# Deck 4 (Top Enclosed Car Deck — EV Passenger Cars, 3.6 m clear)
DECK4_Z = 19.0 * M          # Top car deck surface (14.5 + 4.1 clear + 0.4 slab)
DECK4_SLAB = 0.4 * M        # Structural deck slab (18.6 -> 19.0 m)

# Weather Deck Roof Slab
WEATHER_DECK_SLAB = 0.6 * M # 22.2 -> 22.8 m (gives 3.2 m clear on Deck 4)

# Garage enclosure wall thickness
WALL_THICK = 0.70 * M       # Outer side wall thickness
INNER_HALF_BEAM = HALF_BEAM - WALL_THICK  # 11.30 m internal clear half-width

# ---------------------------------------------------------------------------
# Hull Loft Stations (X in metres, half-beam at keel/chine/wl/deck, keel Z)
# Used consistently by hull, decks, powertrain, and superstructure.
# ---------------------------------------------------------------------------
# Longitudinal span of the parallel midbody and enclosed garage box:
X_GARAGE_AFT = X_STERN      # -68.0 m
X_GARAGE_FWD = 52.0 * M     # Forward bulkhead of main parallel garage
X_BOW_TRANSITION = 66.0 * M # Tapered streamlined bow garage nose

# ---------------------------------------------------------------------------
# Stern & Side Ro-Ro Ramp Portals and Hinge Datums
# ---------------------------------------------------------------------------
# Stern axial vehicle ramp (centered on Y = 0 at aft transom)
STERN_PORTAL_W = 12.6 * M       # Clear portal opening width (Y = -6.3 to +6.3 m)
STERN_PORTAL_H = 5.1 * M        # Clear portal opening height (Z = 8.8 to 13.9 m)

STERN_RAMP_W = 11.8 * M         # Main ramp leaf width (0.4 m clearance per side)
STERN_RAMP_LEN = 9.8 * M        # Main leaf length
STERN_RAMP_THICK = 0.46 * M     # Box-girder ramp thickness
STERN_RAMP_TIP_LEN = 3.6 * M    # Articulated tapered finger-flap length
STERN_RAMP_HINGE_X = X_STERN - 0.50 * M  # -68.50 m (clears transom & lintel cleanly during swing)
STERN_RAMP_HINGE_Z = DECK2_Z             # 8.80 m (driving surface flush with Deck 2 when horizontal)
STERN_KINGPOST_Y = 7.35 * M     # Port & Stbd A-frame kingpost centerline Y

# Starboard midship side ramp (Y = -12.0 m, serving Deck 2)
SIDE_RAMP_X = 12.0 * M          # Center X of side ramp
SIDE_PORTAL_W = 6.8 * M         # Portal opening length along X
SIDE_PORTAL_H = 4.9 * M         # Portal opening height (Z = 8.8 to 13.7 m)
SIDE_RAMP_W = 6.0 * M           # Side ramp leaf width along X
SIDE_RAMP_LEN = 8.0 * M         # Side ramp leaf length
SIDE_RAMP_THICK = 0.38 * M
SIDE_RAMP_HINGE_Y = -HALF_BEAM - 0.38 * M  # -12.38 m (clears starboard hull & lintel cleanly)
SIDE_RAMP_HINGE_Z = DECK2_Z                # 8.80 m (driving surface flush with Deck 2 when open)

# ---------------------------------------------------------------------------
# EV Propulsion & Battery Parameters
# ---------------------------------------------------------------------------
AZIPOD_X = -59.5 * M            # Twin steerable electric pod thrusters longitudinal X
AZIPOD_Y = 5.4 * M              # Port (+5.4 m) and Starboard (-5.4 m)
AZIPOD_Z = 2.6 * M              # Propeller shaft centerline Z (bottom clearance above keel)
AZIPOD_PROP_D = 3.8 * M         # 3.8 m skewed 5-blade bronze propeller diameter

BOW_THRUSTER_X1 = 54.0 * M      # Forward tunnel bow thruster #1
BOW_THRUSTER_X2 = 49.0 * M      # Forward tunnel bow thruster #2
BOW_THRUSTER_Z = 2.6 * M        # Tunnel centerline Z
BOW_THRUSTER_D = 2.0 * M        # Tunnel diameter

# Battery vault compartment on Deck 1 (Twin 24 MWh banks = 48 MWh total)
BATT_X_START = -38.0 * M
BATT_X_END = 24.0 * M
BATT_Y_OFFSET = 5.2 * M         # Port & Stbd longitudinal vaults (leaves 6 m center vehicle aisle!)

# ---------------------------------------------------------------------------
# Forward Navigation Bridge & Superstructure
# ---------------------------------------------------------------------------
BRIDGE_X_AFT = 34.0 * M         # Aft wall of accommodation block on weather deck
BRIDGE_X_FWD = 57.0 * M         # Forward streamlined bridge front
BRIDGE_Z_BASE = WEATHER_DECK_Z  # 22.8 m
BRIDGE_DECK_Z = 29.2 * M        # Navigation bridge floor
BRIDGE_ROOF_Z = 32.6 * M        # Compass deck / bridge roof
BRIDGE_WING_HALF_SPAN = 15.2 * M  # 30.4 m total bridge wing span (3.2 m overhang/side)
MAST_TOP_Z = 41.0 * M           # Top of radar/navigation mast

# ---------------------------------------------------------------------------
# Color Palette (Modern Scandinavian All-Electric Marine Livery)
# ---------------------------------------------------------------------------
COLOR_ANTIFOUL = "#8C2D28"      # Oxide red anti-fouling lower hull
COLOR_BOOT_TOP = "#F4F7FA"      # Crisp white waterline stripe
COLOR_HULL_NAVY = "#183254"     # Deep marine navy lower hull & sheer
COLOR_GARAGE_WHITE = "#E9EEF3"  # Modern glacier white enclosed vehicle superstructure
COLOR_EV_CYAN = "#00A9B8"       # Signature EV zero-emission cyan accent livery
COLOR_EV_GLOW = "#29E3F0"       # Bright cyan LED / indicator strips
COLOR_DECK_GREY = "#4C5661"     # Non-slip marine grey vehicle deck steel
COLOR_WEATHER_DECK = "#3B4550"  # Dark slate weather deck walkways
COLOR_RAMP_STEEL = "#353E47"    # Heavy-duty dark grey ramp steel
COLOR_SAFETY_YELLOW = "#E6B422" # Marine hazard / ramp curb / wheel-stop yellow
COLOR_HV_ORANGE = "#F26419"     # High-voltage EV DC busbar & shore-charging orange
COLOR_SOLAR_CELL = "#142238"    # Deep monocrystalline solar PV blue-black
COLOR_SOLAR_FRAME = "#B8C4D0"   # Anodized aluminum PV rack frames
COLOR_GLASS_TINT = "#5A7D95"    # Clear-tinted marine bridge glazing (with transmission)
COLOR_LIFEBOAT = "#E8531E"      # SOLAS international safety orange
COLOR_BRONZE = "#B88A44"        # Nickel-aluminum bronze propellers
COLOR_BATT_RACK = "#26323F"     # Dark industrial marine battery enclosures
COLOR_WHITE_TRIM = "#F7F9FB"    # Superstructure & mast white


def half_beam_at_x(x: float, z: float) -> float:
    """Analytic molded hull half-beam (mm) at longitudinal station x and elevation z.

    Provides consistent parametric cross-sections across hull, internal decks,
    and external fittings so every component aligns tightly with the hull form.
    """
    xm = x / M
    zm = z / M

    # Longitudinal envelope factor along X (0..1)
    if xm <= -68.0:
        fx = 0.0
    elif xm < -46.0:
        # Gently tapered stern run (wide RoRo transom for full stern ramp!)
        t = (xm + 68.0) / 22.0  # 0 at transom (-68), 1 at -46
        # Transom is wider high up (0.88 at deck) and narrows low down near keel
        t_smooth = 3 * t * t - 2 * t * t * t
        fx_low = 0.30 + 0.70 * t_smooth
        fx_high = 0.90 + 0.10 * t_smooth
        fz = max(0.0, min(1.0, (zm - 1.0) / 7.5))
        fx = fx_low + (fx_high - fx_low) * fz
    elif xm <= 36.0:
        # Full parallel midbody for maximum RoRo lane-meter efficiency
        fx = 1.0
    elif xm < 69.5:
        # Smooth raked bow entrance (fuller high up with bow flare, finer at waterline)
        # Forwardmost tip shifts aft as Z drops (raked stem)
        x_stem = 62.0 + 7.5 * max(0.0, min(1.0, zm / 22.0))
        if xm >= x_stem:
            return 0.0
        u = (x_stem - xm) / (x_stem - 36.0)  # 0 at stem, 1 at X=36
        # Fine entry at waterline, fuller flared bow at upper decks
        p = 0.58 - 0.14 * max(0.0, min(1.0, (zm - 5.0) / 14.0))
        fx = u ** p
    else:
        return 0.0

    # Vertical cross-section factor (flat bottom with generous bilge radius -> vertical sides)
    if zm <= 0.0:
        return 0.0
    elif zm < 2.2:
        # Bilge turn from flat keel (0.72 * half_beam) up to full beam at Z = 2.2 m
        v = zm / 2.2
        # Elliptical bilge arc
        vy = 0.70 + 0.30 * (1.0 - (1.0 - v) ** 2) ** 0.5
    elif zm <= 19.5:
        vy = 1.0
    else:
        # Subtle aerodynamic tumblehome bevel at top shoulder (19.5 m -> 22.8 m)
        v = min(1.0, (zm - 19.5) / 3.3)
        vy = 1.0 - 0.035 * v

    return HALF_BEAM * fx * vy
