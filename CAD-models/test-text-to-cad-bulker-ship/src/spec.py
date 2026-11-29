"""Shared principal particulars, station geometry, and visual palette for the EV-140 Bulker Ship.

Coordinate system (all units in mm, 1:1 full scale, +Z up):
  X: Longitudinal (+X forward toward bow, -X aft toward stern, midships X = 0)
  Y: Transverse   (+Y port, -Y starboard, centerline Y = 0)
  Z: Vertical     (Z = 0 keel baseline, Z = 8,500 design waterline, Z = 13,500 main deck)

Plain numbers and pure Python math only — no build123d kernel import at module level.
"""

from __future__ import annotations

import math

# ---------------------------------------------------------------------------
# Principal Particulars (140 m ~16,500 DWT Battery-Electric Geared Bulk Carrier)
# ---------------------------------------------------------------------------
LOA = 140_000.0            # Length overall (X = -70,000 to +70,000)
X_STERN = -70_000.0        # Transom stern X
X_BOW_STEM = 67_500.0      # Upper stem nose X (bulbous bow projects to +70,000)
X_BOW_TIP = 70_000.0       # Forwardmost tip of bulbous bow

BEAM = 24_000.0            # Moulded beam (Y = -12,000 to +12,000)
HALF_BEAM = BEAM / 2.0     # 12,000 mm
DEPTH = 13_500.0           # Moulded depth (keel Z = 0 to main weather deck Z = 13,500)
DRAFT = 8_500.0            # Design load waterline (DWL)
BOOTTOP_Z0 = 8_200.0       # Bottom of white boot-topping stripe
BOOTTOP_Z1 = 8_750.0       # Top of white boot-topping stripe
EV_STRIPE_Z0 = 12_250.0    # EV cyan accent hull stripe bottom
EV_STRIPE_Z1 = 12_700.0    # EV cyan accent hull stripe top

DECK_Z = DEPTH             # Main weather deck top surface (13,500 mm)
INNER_BOTTOM_Z = 1_800.0   # Double-bottom tank top height inside holds
BILGE_RADIUS = 2_500.0     # Midship bilge turn radius

# Parallel midbody longitudinal extents (full bulk carrier block coefficient)
X_MID_AFT = -32_000.0
X_MID_FWD = 38_000.0

# Forecastle step (forward bow raised deck, flat platform at Z = 15,700)
X_SHEER_START = 48_500.0   # Hull side sheer begins sweeping upward here
X_FCASTLE_AFT = 52_500.0   # Raised forecastle deck aft bulkhead
FCASTLE_DECK_Z = 15_700.0  # +2.2 m above main deck
FCASTLE_SHEER_Z = 17_050.0 # Flared bow bulwark top at stem (+1.35 m above forecastle deck)

# ---------------------------------------------------------------------------
# Cargo Hold Zone (4 Dry-Bulk Holds + 3 Electric Pedestal Deck Cranes)
# ---------------------------------------------------------------------------
COAMING_H = 1_650.0        # Coaming height above main deck (top at Z = 15,150)
COAMING_WALL = 380.0       # Coaming wall thickness
COAMING_TOP_Z = DECK_Z + COAMING_H  # 15,150 mm
HATCH_COVER_T = 460.0      # Folding hatch cover panel thickness
HATCH_OVERHANG = 140.0     # Hatch cover lip overhang past coaming outer face
HATCH_GAP = 80.0           # Center gap between aft and fwd folding leaves

# (hold_number, x_center, coaming_outer_length, coaming_outer_width, inner_wall_half_w, inner_bot_half_w, inner_bot_z)
HOLDS = (
    (1,  39_800.0, 13_800.0, 13_200.0,  7_100.0, 4_700.0, 2_200.0),  # Forward hold
    (2,  20_500.0, 15_200.0, 16_800.0, 10_200.0, 7_200.0, 1_800.0),
    (3,     500.0, 15_200.0, 16_800.0, 10_200.0, 7_200.0, 1_800.0),
    (4, -19_500.0, 15_200.0, 16_800.0, 10_200.0, 7_200.0, 1_800.0),  # Aft-most hold
)

# 3 All-Electric Pedestal Bulk Cargo Cranes between holds
CRANE_XS = (
    (1,  30_500.0),  # Between Hold 1 and Hold 2
    (2,  10_500.0),  # Between Hold 2 and Hold 3
    (3,  -9_500.0),  # Between Hold 3 and Hold 4
)
CRANE_PEDESTAL_R = 1_350.0      # 2.7 m diameter cylindrical pedestal
CRANE_PEDESTAL_H = 9_700.0      # Main deck Z=13,500 -> Slewing ring Z=23,200
CRANE_SLEW_Z = DECK_Z + CRANE_PEDESTAL_H  # 23,200 mm
CRANE_JIB_LEN = 21_500.0        # 21.5 m outreach jib boom

# ---------------------------------------------------------------------------
# Dedicated Swappable Megawatt Battery Container Bay (Aft of Hold 4)
# ---------------------------------------------------------------------------
# Standard 20-ft ISO Megawatt LFP Battery Containers: 6,058 x 2,438 x 2,591 mm
ISO20_L = 6_058.0
ISO20_W = 2_438.0
ISO20_H = 2_591.0

BATT_BAY_X0 = -43_100.0    # Aft coaming edge (clear of superstructure at -44,800)
BATT_BAY_X1 = -29_500.0    # Fwd coaming edge (clear of Hold 4 at -27,100)
BATT_BAY_HALF_W = 9_500.0  # Total width 19,000 mm
BATT_BAY_FLOOR_Z = 10_600.0  # Recessed lower bay deck for 2-tier stack

BATT_ROW_XS = (-39_450.0, -33_150.0)   # 2 longitudinal rows (6,300 mm pitch)
BATT_COL_YS = (-7_250.0, -4_350.0, -1_450.0, 1_450.0, 4_350.0, 7_250.0)  # 6 abreast
BATT_TIER_ZS = (
    BATT_BAY_FLOOR_Z + 120.0,
    BATT_BAY_FLOOR_Z + 120.0 + ISO20_H + 180.0,
)

# ---------------------------------------------------------------------------
# Aft Superstructure & Electric Power-Control House
# ---------------------------------------------------------------------------
SUPER_X_AFT = -62_200.0
SUPER_X_FWD = -44_800.0
BRIDGE_DECK_Z = 24_900.0
COMPASS_DECK_Z = 28_000.0

# ---------------------------------------------------------------------------
# Twin Azimuthing Electric Propulsion Pods (Azipods) & Bow Thrusters
# ---------------------------------------------------------------------------
AZIPOD_X = -61_500.0
AZIPOD_Y = 4_900.0          # Port +4,900, Starboard -4,900
AZIPOD_MOUNT_Z = 5_100.0    # Flat underside of hull Azipod bossing pad
AZIPOD_AXIS_Z = 2_450.0     # Propeller shaft centerline Z
AZIPOD_PROP_D = 3_800.0     # 3.8 m skewed 4-blade electric propeller

BOW_THRUSTER_XS = (54_800.0, 58_600.0)
BOW_THRUSTER_Z = 2_600.0
BOW_THRUSTER_R = 900.0      # 1.8 m tunnel diameter

# ---------------------------------------------------------------------------
# Color Palette (sRGB hex, crisp marine industrial + EV visual identity)
# ---------------------------------------------------------------------------
COLOR_ANTIFOUL = "#9B2C2C"       # Matte red-oxide anti-fouling lower hull
COLOR_BOOTTOP = "#F2F5F8"        # Crisp white waterline boot-top stripe
COLOR_HULL_NAVY = "#1B344E"      # Deep marine slate-navy topsides
COLOR_EV_CYAN = "#00C2A8"        # Signature zero-emission EV teal/cyan accent
COLOR_DECK = "#3C575B"           # Non-slip maritime dark teal-slate weather deck
COLOR_HOLD_INTERIOR = "#8D99A6"  # Industrial epoxy light steel-grey cargo hold lining
COLOR_COAMING = "#27415A"        # Dark marine blue-grey hatch coamings
COLOR_HATCH = "#546A7B"          # Weather-steel blue-grey hatch covers
COLOR_SUPERSTRUCTURE = "#F4F6F9" # Crisp marine white accommodation
COLOR_BRIDGE_TRIM = "#2B3A4A"    # Dark slate window frames & brow trim
COLOR_GLASS = "#3A5A6E"          # Smoked blue-grey marine bridge glazing
COLOR_CRANE = "#E8A317"          # High-visibility marine amber-gold electric cranes
COLOR_CRANE_DARK = "#2F3A45"     # Crane pedestals, winches, grab & structural steel
COLOR_BATTERY_BODY = "#EBF0F5"   # Crisp matte off-white MW battery containers
COLOR_BATTERY_FRAME = "#26323D"  # Charcoal ISO corner frames & cell guides
COLOR_HV_ORANGE = "#F26419"      # High-voltage EV orange DC busbars & MCS shore ports
COLOR_SOLAR = "#162A4A"          # Deep monocrystalline solar PV cell blue
COLOR_LIFEBOAT = "#E64A19"       # SOLAS international rescue orange
COLOR_BRONZE = "#C89D54"         # Nickel-aluminum bronze propellers
COLOR_DARK_STEEL = "#2C353D"     # Anchors, bollards, windlasses, stanchions


# ---------------------------------------------------------------------------
# Parametric Hull Lines Mathematics (Convex Naval Planform, C1 Fair Entry)
# ---------------------------------------------------------------------------
def smoothstep(t: float) -> float:
    """Quintic smootherstep (zero 1st & 2nd derivatives at 0 and 1)."""
    t = max(0.0, min(1.0, t))
    return t * t * t * (t * (t * 6.0 - 15.0) + 10.0)


def hull_section_params(x: float) -> dict[str, float]:
    """Return naval-architectural section parameters at longitudinal coordinate x (mm)."""
    if X_MID_AFT <= x <= X_MID_FWD:
        return {
            "half_beam_deck": HALF_BEAM,
            "half_beam_wl": HALF_BEAM,
            "half_flat_bot": HALF_BEAM - BILGE_RADIUS,
            "z_keel": 0.0,
            "z_deck": DECK_Z,
            "bilge_r": BILGE_RADIUS,
        }

    if x < X_MID_AFT:
        # Aft run: X_MID_AFT (-32,000) -> X_STERN (-70,000)
        u = (X_MID_AFT - x) / (X_MID_AFT - X_STERN)  # 0 at midbody, 1 at transom
        s = smoothstep(u)
        s_keel = smoothstep(min(1.0, u / 0.88))
        z_keel = 5_750.0 * (s_keel ** 1.15)
        hb_deck = HALF_BEAM - 2_600.0 * s            # 12,000 -> 9,400 at transom
        hb_wl = HALF_BEAM - 4_200.0 * (s ** 1.05)    # 12,000 -> 7,800 at transom
        hb_bot = max(1_800.0, (HALF_BEAM - BILGE_RADIUS) * (1.0 - 0.65 * s))
        bilge_r = max(1_050.0, BILGE_RADIUS * (1.0 - 0.45 * s))
        return {
            "half_beam_deck": hb_deck,
            "half_beam_wl": min(hb_deck, hb_wl),
            "half_flat_bot": min(hb_wl - 350.0, hb_bot),
            "z_keel": z_keel,
            "z_deck": DECK_Z,
            "bilge_r": bilge_r,
        }

    # Fore body: X_MID_FWD (+38,000) -> X_BOW_STEM (+67,500)
    # Strictly convex quarter-cosine planform -> stately flared bulk carrier bow, zero concave pinch!
    u = max(0.0, min(1.0, (x - X_MID_FWD) / (X_BOW_STEM - X_MID_FWD)))
    # Cosine power entry: zero slope at u=0 (C1 tangent with midbody), convex throughout
    f_deck = math.cos(0.5 * math.pi * (u ** 1.32))
    f_wl = math.cos(0.5 * math.pi * (u ** 1.08))
    f_bot = math.cos(0.5 * math.pi * (u ** 0.85))

    hb_deck = 380.0 + (HALF_BEAM - 380.0) * max(0.0, f_deck)
    hb_wl = 280.0 + (HALF_BEAM - 280.0) * max(0.0, f_wl)
    hb_bot = 140.0 + (HALF_BEAM - BILGE_RADIUS - 140.0) * max(0.0, f_bot)

    # Keel remains flat at baseline until forefoot, then rises smoothly to stem
    u_forefoot = max(0.0, (u - 0.80) / 0.20)
    z_keel = 1_250.0 * (u_forefoot ** 1.8)

    # Classic bulk-carrier raised forecastle break:
    # Flat at DECK_Z until X_SHEER_START (48,500), rises over 4 m to forecastle sheer (~16,750),
    # then sweeps gently upward to 17,050 at the bow stem!
    if x <= X_SHEER_START:
        z_deck = DECK_Z
    elif x <= X_FCASTLE_AFT:
        u_break = (x - X_SHEER_START) / (X_FCASTLE_AFT - X_SHEER_START)
        z_deck = DECK_Z + (FCASTLE_DECK_Z + 1_050.0 - DECK_Z) * smoothstep(u_break)
    else:
        u_fc = (x - X_FCASTLE_AFT) / (X_BOW_STEM - X_FCASTLE_AFT)
        z_deck = (FCASTLE_DECK_Z + 1_050.0) + (FCASTLE_SHEER_Z - (FCASTLE_DECK_Z + 1_050.0)) * (u_fc ** 1.2)

    bilge_r = max(240.0, BILGE_RADIUS * (0.12 + 0.88 * max(0.0, f_wl)))
    return {
        "half_beam_deck": hb_deck,
        "half_beam_wl": min(hb_deck, hb_wl),
        "half_flat_bot": min(hb_wl - 100.0, hb_bot),
        "z_keel": z_keel,
        "z_deck": z_deck,
        "bilge_r": bilge_r,
    }


def hull_half_beam_at(x: float, z: float) -> float:
    """Interpolated hull half-beam (mm) on the topsides/side shell between bilge top and sheer."""
    p = hull_section_params(x)
    hbd = p["half_beam_deck"]
    hbw = p["half_beam_wl"]
    zk = p["z_keel"]
    zd = p["z_deck"]
    br = min(p["bilge_r"], (zd - zk) * 0.35)
    z_bilge_top = zk + br
    if z <= z_bilge_top:
        return hbw
    if z >= zd:
        return hbd
    t = (z - z_bilge_top) / max(1.0, zd - z_bilge_top)
    # Smooth quadratic outward flare above waterline
    return hbw + (hbd - hbw) * (t ** 1.35)
