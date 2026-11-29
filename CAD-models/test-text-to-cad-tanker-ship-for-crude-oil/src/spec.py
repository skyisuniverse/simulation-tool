"""Shared naval architecture dimensions, hull equations, and materials for the EV Crude Oil Tanker.

Vessel concept: M/T VOLTAIRE — 160 m Battery-Electric Crude Oil Tanker (~28,000 DWT class).
Model scale: 1:100 (1 full-scale metre = 10.0 mm in CAD; +X forward, +Y port, +Z up).
"""

import math

# ---------------------------------------------------------------------------
# Scale & principal dimensions (mm at 1:100 scale)
# ---------------------------------------------------------------------------
M = 10.0  # 1 full-scale metre = 10 mm

LOA = 1600.0            # 160.0 m overall (bulb tip +805 to transom -795)
X_STERN = -795.0        # Transom stern
X_AFT_MID = -440.0      # Aft end of parallel midbody
X_FWD_MID = 440.0       # Forward end of parallel midbody
X_STEM_DECK = 760.0     # Forward stem at forecastle deck
X_BULB_TIP = 805.0      # Forwardmost tip of bulbous bow

BEAM = 280.0            # 28.0 m moulded beam
HALF_BEAM = BEAM / 2.0  # 140.0 mm
DEPTH = 150.0           # 15.0 m moulded depth to main deck underside
DECK_THK = 3.0          # Main deck plate thickness (Z = 150..153)
Z_MAIN_DECK = DEPTH     # 150.0 mm
Z_DECK_TOP = DEPTH + DECK_THK  # 153.0 mm

Z_WL = 95.0             # 9.5 m loaded design waterline
Z_BOOT_LOW = 91.0       # Bottom of EV waterline boot-top stripe
Z_BOOT_HIGH = 98.0      # Top of EV waterline boot-top stripe
R_BILGE = 22.0          # 2.2 m bilge turn radius at midbody

# Forecastle
X_FC_AFT = 575.0        # Aft bulkhead of raised forecastle
Z_FC_TOP = 178.0        # Forecastle deck top (2.5 m above main deck)
Z_FC_BULWARK = 188.0    # Forecastle perimeter bulwark top

# Double-hull internal cavity (IMO MARPOL compliant: >= 2.0 m wing & bottom)
SIDE_TANK_W = 26.0      # 2.6 m double-hull side wing ballast width
DBL_BOT_H = 20.0        # 2.0 m double-bottom height
CAVITY_Y_HALF = HALF_BEAM - SIDE_TANK_W  # 114.0 mm
CAVITY_Z_BOT = DBL_BOT_H                 # 20.0 mm
CAVITY_Z_TOP = Z_MAIN_DECK               # 150.0 mm

# Longitudinal compartment boundaries (mm)
X_CARGO_FWD = 428.0     # Forward end of Tank Bay 1
X_CARGO_AFT = -292.0    # Aft end of Tank Bay 5 (cofferdam starts aft of this)
N_TANK_BAYS = 5
TANK_BAY_LEN = (X_CARGO_FWD - X_CARGO_AFT) / N_TANK_BAYS  # 144.0 mm each
TANK_CENTERS_X = [
    X_CARGO_AFT + (i + 0.5) * TANK_BAY_LEN for i in range(N_TANK_BAYS)
]  # [-220, -76, +68, +212, +356]

X_COFFERDAM_AFT = -310.0   # Cofferdam between cargo tanks and EV battery vault (-310..-292)
X_BATT_VAULT_AFT = -435.0  # Below-deck EV battery vault (-435..-310)
X_EV_ROOM_AFT = -575.0     # Aft HV inverter & propulsion room (-575..-440)
X_EV_ROOM_Z_BOT = 65.0     # Floor of aft HV room above rising pram stern

# Superstructure zone
X_SUPER_AFT = -720.0
X_SUPER_FWD = -495.0

# Propulsion: Twin Electric Azipods
X_AZIPOD = -705.0
Y_AZIPOD = 56.0         # Port +56, Starboard -56
Z_AZIPOD_FLANGE_BOT = 71.0   # Flat hull mounting boss bottom
AZIPOD_GAP = 0.6             # Axial clearance between hull flange and rotating strut
Z_AZIPOD_POD_CTR = 35.0      # Torpedo electric motor centerline
AZIPOD_POD_R = 9.0           # Torpedo radius (1.8 m dia)
AZIPOD_POD_LEN = 56.0        # Torpedo housing length
AZIPOD_PROP_X_OFF = 30.0     # Pulling propeller forward of steering axis (X = -675)
AZIPOD_PROP_R = 22.5         # Propeller radius (4.5 m dia; tips Z = 12.5..57.5)

# Bow tunnel thrusters
BOW_THRUSTER_XS = (580.0, 622.0)
BOW_THRUSTER_Z = 40.0
BOW_THRUSTER_R = 9.0

# Midships Cargo Manifold & Hose-Handling Cranes
X_MANIFOLD_CTR = 68.0        # Centered over Tank Bay 3
X_CRANE_PED = 10.0           # Just aft of midships manifold
Y_CRANE_PED = 94.0           # Port +94, Starboard -94
Z_CRANE_SLEW = Z_DECK_TOP + 38.0   # Slew bearing plane (Z = 191.0)
Z_CRANE_BOOM_PIVOT = Z_CRANE_SLEW + 14.0  # Boom heel pin (Z = 205.0)
CRANE_BOOM_LEN = 86.0

# ---------------------------------------------------------------------------
# Color palette (sRGB hex) — Modern Maritime EV Crude Tanker livery
# ---------------------------------------------------------------------------
COL_ANTIFOUL = "#9B2B25"     # Deep marine antifouling oxide red
COL_EV_CYAN = "#00C2DB"      # Signature EV electric cyan-teal accent
COL_EV_CYAN_GLOW = "#28E7FF" # Bright SOC / telemetry indicator bars
COL_HULL_NAVY = "#1C2C3C"    # Deep slate maritime navy topsides
COL_DECK_SLATE = "#36464F"   # Non-skid industrial marine deck grey-slate
COL_DECK_GREEN = "#2C5249"   # Tanker cargo deck coating green-slate
COL_SUPER_WHITE = "#EDF1F5"  # Clean crisp white superstructure
COL_TRIM_DARK = "#232B33"    # Dark anthracite window mullions / mechanical housings
COL_GLASS_TINT = "#768A9A"   # Mid-grey-blue tint for transmissive smoked bridge glass
COL_PIPE_CRUDE = "#D8DFE6"   # Coated light steel crude pipelines
COL_PIPE_VAPOR = "#E6B422"   # Safety yellow vapor recovery / hazard lines
COL_PIPE_FOAM = "#C9332B"    # Fire-fighting red pipelines & foam monitors
COL_VALVE_RED = "#D93829"    # Valve handwheels & emergency gear
COL_SAFETY_YEL = "#F2B705"   # Safety walkways, crane booms, hazard striping
COL_LIFEBOAT_ORG = "#F05A1A" # SOLAS international orange free-fall lifeboat
COL_BRONZE_PROP = "#C49A45"  # Nickel-aluminum-bronze propeller blades
COL_SOLAR_BLUE = "#162A4A"   # Monocrystalline photovoltaic cells
COL_BATT_WHITE = "#E3E9EE"   # Swappable marine battery container shell
COL_BATT_DARK = "#2B3642"    # Battery louver grilles & rack frames
COL_TANK_EPOXY = "#B89B72"   # Phenolic epoxy internal crude tank lining


# ---------------------------------------------------------------------------
# Smooth hull surface equations (shared by all modules)
# ---------------------------------------------------------------------------
def _smoothstep(t: float) -> float:
    t = max(0.0, min(1.0, t))
    return t * t * (3.0 - 2.0 * t)


def hull_bottom_z(x: float) -> float:
    """Keel / underbody baseline height Z(x) in mm."""
    if x >= X_AFT_MID and x <= X_FWD_MID:
        return 0.0
    if x < X_AFT_MID:
        # Pram-stern rise from Z=0 at X=-440 to Z=92 at transom X=-795
        t = (X_AFT_MID - x) / (X_AFT_MID - X_STERN)
        return 92.0 * _smoothstep(t)
    # Forward rise near stem forefoot
    t = (x - X_FWD_MID) / (X_STEM_DECK - X_FWD_MID)
    if t <= 0.72:
        return 0.0
    u = (t - 0.72) / 0.28
    return 18.0 * (u ** 2.2)


def hull_deck_half_beam(x: float) -> float:
    """Half-beam at the main deck (Z = 150 mm) along X."""
    if X_AFT_MID <= x <= X_FWD_MID:
        return HALF_BEAM
    if x < X_AFT_MID:
        # Smooth modern tanker transom taper: 140 mm -> 96 mm at transom
        t = (X_AFT_MID - x) / (X_AFT_MID - X_STERN)
        return HALF_BEAM - 44.0 * _smoothstep(t)
    # Sleek full-form tanker bow entrance: tangent at midbody, crisp curved stem
    t = max(0.0, min(1.0, (x - X_FWD_MID) / (X_STEM_DECK - X_FWD_MID)))
    w = HALF_BEAM * ((1.0 - (t ** 1.9)) ** 0.64)
    return max(3.0, w)


def hull_wl_half_beam(x: float) -> float:
    """Half-beam near lower hull / waterline before upper bow flare."""
    deck_w = hull_deck_half_beam(x)
    if X_AFT_MID <= x <= X_FWD_MID:
        return HALF_BEAM
    if x < X_AFT_MID:
        t = (X_AFT_MID - x) / (X_AFT_MID - X_STERN)
        return max(12.0, deck_w - 14.0 * _smoothstep(t))
    # Modern bow flare: sharper entrance below the waterline
    t = max(0.0, min(1.0, (x - X_FWD_MID) / (X_STEM_DECK - X_FWD_MID)))
    flare = 24.0 * math.sin(math.pi * t * 0.85) * (1.0 - 0.35 * t)
    return max(2.2, deck_w - flare)


def hull_bilge_radius(x: float) -> float:
    """Bilge turn radius at station x."""
    z_bot = hull_bottom_z(x)
    avail_h = max(4.0, (Z_MAIN_DECK - z_bot) * 0.42)
    avail_w = max(2.0, hull_wl_half_beam(x) * 0.65)
    if x < X_AFT_MID:
        t = (X_AFT_MID - x) / (X_AFT_MID - X_STERN)
        base_r = R_BILGE * (1.0 - 0.35 * t)
    elif x > X_FWD_MID:
        t = (x - X_FWD_MID) / (X_STEM_DECK - X_FWD_MID)
        base_r = R_BILGE * (1.0 - 0.65 * t)
    else:
        base_r = R_BILGE
    return max(1.8, min(base_r, avail_h, avail_w))


def hull_section_points(x: float, n_bilge: int = 8) -> list[tuple[float, float]]:
    """Return closed, counter-clockwise (Y, Z) cross-section points in YZ plane at station x.

    Consistent vertex count & order across all stations for clean, twist-free OCCT lofting.
    Points run from bottom-center -> starboard bilge -> starboard sheer -> port sheer -> port bilge.
    """
    z_bot = hull_bottom_z(x)
    w_top = hull_deck_half_beam(x)
    w_low = hull_wl_half_beam(x)
    r = hull_bilge_radius(x)

    # Flat bottom half-width before bilge turn
    w_flat = max(0.8, w_low - r)
    # Bilge center
    y_bc = w_flat
    z_bc = z_bot + r

    # Right (starboard, -Y) side from bottom-center to deck
    stbd_pts: list[tuple[float, float]] = []
    # Bottom flat quarter point (keeps vertex correspondence consistent)
    stbd_pts.append((-w_flat * 0.5, z_bot))
    # Bilge arc: angle from -90 deg (bottom) to 0 deg (side)
    for i in range(n_bilge + 1):
        ang = -math.pi / 2.0 + (math.pi / 2.0) * (i / n_bilge)
        y = -(y_bc + r * math.cos(ang))
        z = z_bc + r * math.sin(ang)
        stbd_pts.append((y, z))

    # Mid-side point between bilge top and deck edge (captures flare smoothly)
    z_mid_side = z_bc + 0.55 * (Z_MAIN_DECK - z_bc)
    w_mid = w_low + 0.35 * (w_top - w_low)
    stbd_pts.append((-w_mid, z_mid_side))
    stbd_pts.append((-w_top, Z_MAIN_DECK))

    # Mirror to port (+Y) side in reverse order so contour runs CCW in (Y, Z):
    # Start at bottom-center (0, z_bot) -> port (+Y) -> deck -> stbd (-Y) -> back to bottom-center
    port_pts = [(-y, z) for (y, z) in stbd_pts]

    pts: list[tuple[float, float]] = [(0.0, z_bot)]
    pts.extend(port_pts)
    pts.append((0.0, Z_MAIN_DECK))
    pts.extend(reversed(stbd_pts))
    return pts


def forecastle_half_beam(x: float) -> float:
    """Half-beam of the raised forecastle deck at Z = Z_FC_TOP (slight bow flare)."""
    base = hull_deck_half_beam(x)
    if x <= X_FC_AFT:
        return base
    t = max(0.0, min(1.0, (x - X_FC_AFT) / (X_STEM_DECK - X_FC_AFT)))
    flare_extra = 4.5 * math.sin(math.pi * t * 0.85)
    return base + flare_extra


# ---------------------------------------------------------------------------
# Material helpers (called inside @model bodies so bd_materials loads lazily)
# ---------------------------------------------------------------------------
def apply_marine_paint(part, hex_color: str, roughness: float = 0.42, metalness: float = 0.08):
    """Assign mild marine steel substrate with painted scalar PBR finish."""
    from bd_materials import metals

    mat = metals.mild_steel()
    mat.pbr = mat.pbr.override(roughness=roughness, metalness=metalness)
    part.material = mat
    part.color = hex_color
    return part


def apply_metal(part, kind: str = "steel", hex_color: str | None = None, roughness: float = 0.3):
    """Assign metallic material (steel, stainless, aluminum, bronze, copper)."""
    from bd_materials import metals

    factories = {
        "steel": metals.mild_steel,
        "stainless": metals.stainless,
        "aluminum": metals.aluminum,
        "bronze": metals.bronze,
        "copper": metals.copper,
    }
    mat = factories[kind]()
    mat.pbr = mat.pbr.override(roughness=roughness)
    part.material = mat
    if hex_color is not None:
        part.color = hex_color
    return part


def apply_smoked_glass(part, tint: str = COL_GLASS_TINT):
    """Assign transmissive smoked marine glass (transmission=1 with mid tint per CAD guide)."""
    from bd_materials import glass

    mat = glass.soda_lime()
    mat.pbr = mat.pbr.override(roughness=0.06, transmission=1.0, ior=1.52)
    part.material = mat
    part.color = tint
    return part


def apply_emissive(part, hex_color: str = COL_EV_CYAN_GLOW, intensity: float = 1.2):
    """Assign opaque emissive EV accent / status light material."""
    from bd_materials import plastics

    mat = plastics.abs_()
    mat.pbr = mat.pbr.override(
        roughness=0.18,
        emissive=hex_color,
        emissive_intensity=intensity,
    )
    part.material = mat
    part.color = hex_color
    return part
