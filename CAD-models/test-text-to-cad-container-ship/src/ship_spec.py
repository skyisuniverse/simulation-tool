"""Shared naval architecture specifications and hull line math for the
VOLTA FEEDER 700 — Zero-Emission All-Electric Intermodal Container Ship.

Model Scale: 1:100 engineering scale (10.0 mm CAD = 1.0 m full-scale prototype).
Full-scale prototype: 122.6 m LOA x 21.6 m Beam x 10.0 m Depth (~650 TEU + 48 MWh swappable LFP).
CAD model envelope: 1,226 mm LOA x 216 mm Beam x ~345 mm Mast Height.

Coordinate convention (+Z up, mm in CAD):
  +X : Forward (Bow)   | -X : Aft (Stern)   | X = 0 at Midships
  +Y : Port            | -Y : Starboard     | Y = 0 at Vessel Centerline
  +Z : Upward          | Z = 0 at Keel Baseline
"""

import math

# Scale factor: 1:100 naval architectural model scale (1 metre full-scale -> 10.0 mm CAD)
SCALE = 0.01


def m(metres: float) -> float:
    """Convert full-scale prototype metres to CAD millimetres at 1:100 scale."""
    return metres * 1000.0 * SCALE


# ---------------------------------------------------------------------------
# Principal Vessel Dimensions (CAD mm at 1:100; comments show full-scale metres)
# ---------------------------------------------------------------------------
X_STERN = m(-60.0)         # -600.0 mm (Transom stern at main deck)
X_MID_AFT = m(-24.0)       # -240.0 mm (Aft end of parallel midbody)
X_MID_FWD = m(24.0)        # +240.0 mm (Forward end of parallel midbody)
X_FP = m(57.2)             # +572.0 mm (Forward perpendicular at waterline)
X_BOW_LOFT = m(61.0)       # +610.0 mm (Loft closure before raked stem trim)
X_BOW_DECK = m(60.6)       # +606.0 mm (Forecastle stem tip at sheer)
X_BULB_TIP = m(62.6)       # +626.0 mm (Bulbous bow nose tip)

LOA = X_BULB_TIP - X_STERN # 1,226.0 mm (122.6 m full-scale)
BEAM = m(21.6)             # 216.0 mm (21.6 m full-scale moulded breadth)
HALF_BEAM = BEAM / 2.0     # 108.0 mm
BILGE_RADIUS = m(2.2)      # 22.0 mm

# Vertical datums (mm above keel baseline Z = 0)
Z_KEEL = 0.0
Z_TANK_TOP = m(1.8)        # 18.0 mm (1.8 m double-bottom cargo hold tank top)
Z_BOOT_LOW = m(5.5)        # 55.0 mm (Antifouling oxide red upper limit)
Z_WATERLINE = m(5.8)       # 58.0 mm (5.8 m Design Load Waterline)
Z_BOOT_HIGH = m(6.2)       # 62.0 mm (Electric cyan boot-top stripe upper limit)
Z_MAIN_DECK = m(10.0)      # 100.0 mm (10.0 m main weather deck; freeboard = 4.2 m)
Z_FORECASTLE = m(12.2)     # 122.0 mm (12.2 m raised forecastle deck)
Z_BULWARK_TOP = m(11.2)    # 112.0 mm (1.2 m high side bulwarks along main deck)
Z_COAMING_TOP = m(11.4)    # 114.0 mm (1.4 m high cargo hatch coamings)
HATCH_COVER_THK = m(0.45)  # 4.5 mm (0.45 m pontoon hatch cover thickness)
Z_HATCH_TOP = Z_COAMING_TOP + HATCH_COVER_THK  # 118.5 mm container seat datum

COAMING_WALL_THK = m(0.35) # 3.5 mm

# ---------------------------------------------------------------------------
# Standardized ISO Intermodal Container Dimensions (1:100 CAD mm)
# ---------------------------------------------------------------------------
ISO_40_LEN = m(12.192)     # 121.92 mm (40 ft FEU)
ISO_20_LEN = m(6.058)      # 60.58 mm (20 ft TEU)
ISO_20_GAP = m(0.076)      # 0.76 mm (exact gap between paired 20-ft in 40-ft bay)
ISO_WIDTH = m(2.438)       # 24.38 mm (8 ft width)
ISO_HEIGHT = m(2.591)      # 25.91 mm (8 ft 6 in height)
ISO_CORNER_LEN = m(0.18)   # 1.8 mm
ISO_CORNER_WID = m(0.16)   # 1.6 mm
ISO_CORNER_HGT = m(0.12)   # 1.2 mm
CONTAINER_TRANS_GAP = m(0.20)  # 2.0 mm (200 mm full-scale twistlock & lashing lane)
CONTAINER_PITCH_Y = ISO_WIDTH + CONTAINER_TRANS_GAP  # 26.38 mm

# ---------------------------------------------------------------------------
# Longitudinal Deck & Cargo Bay Stations (1:100 CAD mm)
# ---------------------------------------------------------------------------
X_AFT_DECK_START = m(-60.0)
X_SUPER_AFT = m(-54.0)     # Aft wall of deckhouse
X_SUPER_FWD = m(-40.2)     # Forward wall of deckhouse (13.8 m long)

# Dedicated Swappable EV Battery Bay (forward of deckhouse):
# 20-ft containerized LFP battery packs (60.58 mm long), 6 abreast x 2 deck tiers (+ 2 hold tiers)
X_BATT_BAY_AFT = m(-39.4)
X_BATT_BAY_FWD = m(-31.4)
X_BATT_CENTER = m(-35.1)   # Battery containers span -381.39 to -320.81; HV manifold aft at -391..-383
BATT_ROWS_Y = 6            # 6 swappable battery containers abreast
BATT_DECK_TIERS = 2        # 2 upper tiers on deck (12 upper + 12 recessed = 24 modules ~48 MWh)

# 5 Intermodal 40-ft Cargo Bays (from aft Bay 4 to forward Bay 0)
BAY_GAP_X = m(2.008)       # 20.08 mm lashing bridge zone between bays
BAY_PITCH_X = ISO_40_LEN + BAY_GAP_X  # 142.0 mm

CARGO_BAYS = [
    # (bay_id, x_aft, x_fwd, deck_rows_y, max_tiers)
    ("bay_4", m(-29.8), m(-29.8) + ISO_40_LEN, 7, 4),  # -298.0 to -176.08
    ("bay_3", m(-15.6), m(-15.6) + ISO_40_LEN, 7, 4),  # -156.0 to  -34.08
    ("bay_2", m(-1.4),  m(-1.4)  + ISO_40_LEN, 7, 4),  #  -14.0 to +107.92
    ("bay_1", m(12.8),  m(12.8)  + ISO_40_LEN, 7, 3),  # +128.0 to +249.92
    ("bay_0", m(27.0),  m(27.0)  + ISO_40_LEN, 5, 2),  # +270.0 to +391.92
]

# Forecastle Break Station
X_FORECASTLE_START = m(40.4)

# ---------------------------------------------------------------------------
# Propulsion & Thruster Datums (1:100 CAD mm)
# ---------------------------------------------------------------------------
# Twin 360-degree Electric Azimuthing Podded Thrusters (Azipods)
AZIPOD_X = m(-52.4)           # -524.0 mm (under high-rise aft stern run for generous tip clearance)
AZIPOD_Y = m(4.4)             # +-44.0 mm
AZIPOD_HULL_MOUNT_Z = m(3.40) # 34.0 mm (proud circular mounting pad ~4 mm below curved aft hull)
AZIPOD_POD_Z = m(1.85)        # 18.5 mm (pod & propeller shaft centerline)
AZIPOD_PROP_DIAM = m(2.60)    # 26.0 mm (sweeps Z=5.5..31.5 mm: generous keel & hull tip clearance)

# Twin Transverse Electric Bow Tunnel Thrusters (well aft of bulbous bow!)
BOW_THRUSTER_XS = (m(43.2), m(46.8))
BOW_THRUSTER_Z = m(2.4)
BOW_THRUSTER_DIAM = m(1.8)

# ---------------------------------------------------------------------------
# Superstructure Datums (1:100 CAD mm)
# ---------------------------------------------------------------------------
DECK_HEIGHT = m(2.8)          # 28.0 mm per deck tier (2.8 m full-scale)
Z_BRIDGE_FLOOR = m(24.0)      # 240.0 mm (5 accommodation tiers above main deck Z=100)
Z_BRIDGE_ROOF = m(27.0)       # 270.0 mm (Navigation bridge roof; eye height ~256 mm -> IMO V/22)

# ---------------------------------------------------------------------------
# Maritime & EV Colour Palette (sRGB Hex)
# ---------------------------------------------------------------------------
COL_HULL_LOWER = "#9E3128"     # Antifouling marine oxide red
COL_HULL_BOOT = "#00B8D9"      # Signature EV electric cyan boot-top waterline band
COL_HULL_UPPER = "#18304F"     # Deep maritime slate navy
COL_DECK = "#3B4750"           # Anti-slip dark steel grey weather deck
COL_COAMING = "#DCE3EA"        # Crisp light marine grey hatch coamings
COL_HATCH_COVER = "#5A6B78"    # Weathered steel-blue pontoon hatch covers
COL_SUPER_WHITE = "#F3F6FA"    # Clean gloss marine white deckhouse
COL_EV_CYAN = "#00B8D9"        # EV electric cyan accent
COL_EV_GREEN = "#1FD17A"       # EV eco/charge status green
COL_HV_ORANGE = "#F26419"      # High-voltage orange conduits & shore cable
COL_SAFETY_YELLOW = "#F2B705"  # Safety yellow bollards, rails, twistlocks
COL_LIFEBOAT = "#E84A1A"       # SOLAS international rescue orange
COL_DARK_STEEL = "#2B323B"     # Machinery, winches, dark trim
COL_BRONZE = "#C29B59"         # Marine manganese-bronze propellers
COL_SOLAR_CELL = "#13294B"     # Deep photovoltaic solar panel blue
COL_BRIDGE_GLASS = "#4E667A"   # Smoked architectural marine bridge glazing tint

# Realistic global shipping carrier container colours
CARRIER_COLORS = [
    "#1C77B8",  # Ocean blue
    "#1D7A46",  # Emerald green
    "#E36B1A",  # Vibrant orange
    "#B83030",  # Classic oxide red
    "#D99B1E",  # Maritime gold/ochre
    "#26436E",  # Deep navy
    "#C83276",  # Magenta
    "#4B5D6B",  # Charcoal-slate
    "#E9EEF2",  # Refrigerated (Reefer) white
]


# ---------------------------------------------------------------------------
# Analytical Naval Hull Lines Functions (CAD mm at 1:100)
# ---------------------------------------------------------------------------
def _smoothstep(t: float) -> float:
    t = max(0.0, min(1.0, t))
    return t * t * (3.0 - 2.0 * t)


def _smootherstep(t: float) -> float:
    t = max(0.0, min(1.0, t))
    return t * t * t * (t * (t * 6.0 - 15.0) + 10.0)


def hull_deck_z(x: float) -> float:
    """Main hull weather deck height (flat 100.0 mm; forecastle sits above forward of 404 mm)."""
    return Z_MAIN_DECK


def forecastle_deck_z(x: float) -> float:
    """Raised forecastle weather deck height Z(x) rising gently forward toward stem tip."""
    if x <= X_FORECASTLE_START:
        return Z_FORECASTLE
    t = max(0.0, min(1.0, (x - X_FORECASTLE_START) / (X_BOW_LOFT - X_FORECASTLE_START)))
    return Z_FORECASTLE + m(0.45) * (t ** 1.4)


def hull_keel_z(x: float) -> float:
    """Keel / centerline bottom profile Z(x) along the vessel.

    Flat Z = 0.0 forward of X_MID_AFT for a single ripple-free forebody loft;
    aft run rises smoothly to Z = 54.0 mm at the transom for twin azipod clearance.
    """
    if x < X_MID_AFT:
        t = (X_MID_AFT - x) / (X_MID_AFT - X_STERN)
        return m(5.4) * (t ** 1.65)
    return 0.0


def hull_station_params(x: float) -> tuple[float, float, float, float, float, float]:
    """Return (z_keel, z_wl_knuckle, z_deck, half_beam_wl, half_beam_deck, bilge_exp) at station x."""
    z_keel = hull_keel_z(x)
    z_deck = hull_deck_z(x)

    if X_MID_AFT <= x <= X_MID_FWD:
        return (0.0, m(3.2), Z_MAIN_DECK, HALF_BEAM, HALF_BEAM, 6.5)

    if x < X_MID_AFT:
        t = max(0.0, min(1.0, (X_MID_AFT - x) / (X_MID_AFT - X_STERN)))
        st = _smootherstep(t)
        hb_deck = HALF_BEAM - m(1.8) * st
        hb_wl = HALF_BEAM - m(3.4) * (t ** 1.35)
        z_knuckle = max(z_keel + m(1.6), m(3.2) + m(3.6) * st)
        z_knuckle = min(z_knuckle, z_deck - m(1.2))
        bilge_exp = 6.5 - 3.7 * st
        return (z_keel, z_knuckle, z_deck, hb_wl, hb_deck, bilge_exp)

    # Forebody (+240 mm to +610 mm): fine waterline entry + smooth container-ship bow flare
    t = max(0.0, min(1.0, (x - X_MID_FWD) / (X_BOW_LOFT - X_MID_FWD)))
    st = _smootherstep(t)
    hb_deck = m(0.24) + (HALF_BEAM - m(0.24)) * (1.0 - (t ** 1.85))
    hb_wl = m(0.18) + (HALF_BEAM - m(0.18)) * ((1.0 - _smoothstep(t)) ** 1.55)
    hb_wl = min(hb_wl, hb_deck)
    z_knuckle = max(z_keel + m(1.8), m(3.2) + m(3.4) * st)
    z_knuckle = min(z_knuckle, z_deck - m(1.8))
    bilge_exp = 6.5 - 4.7 * _smoothstep(t)
    return (z_keel, z_knuckle, z_deck, hb_wl, hb_deck, bilge_exp)


def forecastle_half_beam(x: float) -> float:
    """Flared upper forecastle half-beam matching the main hull seamlessly at X_FORECASTLE_START."""
    hb_main = hull_half_beam_at(x, Z_MAIN_DECK)
    t = max(0.0, min(1.0, (x - X_FORECASTLE_START) / (X_BOW_LOFT - X_FORECASTLE_START)))
    # Smooth flare starting at 0 at X_FORECASTLE_START so there is zero overhang step!
    flare = m(0.42) * math.sin(math.pi * t) * (1.0 - 0.25 * t)
    return min(HALF_BEAM, hb_main + flare)


def hull_half_beam_at(x: float, z: float) -> float:
    """Analytical half-beam Y >= 0 of the faired outer hull at station x and height z."""
    z_k, z_kn, z_d, hb_wl, hb_deck, n = hull_station_params(x)
    if z <= z_k:
        return 0.0
    if z >= z_d:
        return hb_deck
    if z <= z_kn:
        u = max(0.0, min(1.0, (z - z_k) / max(0.01, z_kn - z_k)))
        cos_t = max(0.0, min(1.0, (1.0 - u) ** (n / 2.0)))
        sin_t = math.sqrt(max(0.0, 1.0 - cos_t * cos_t))
        return hb_wl * (sin_t ** (2.0 / n))
    u = (z - z_kn) / max(0.01, z_d - z_kn)
    return hb_wl + (hb_deck - hb_wl) * _smoothstep(u)


def stem_x_at_z(z: float) -> float:
    """Raked bow stem longitudinal coordinate X(z) sweeping cleanly from Z = 32 mm to 140 mm.

    Sweeps forward from X = 548 mm at Z = 32 mm to X = 604 mm at Z = 126.5 mm.
    """
    z0, z1 = m(3.2), m(12.65)
    t = max(0.0, min(1.2, (z - z0) / (z1 - z0)))
    return m(54.8) + (m(60.4) - m(54.8)) * (0.72 * t + 0.28 * t * t)
