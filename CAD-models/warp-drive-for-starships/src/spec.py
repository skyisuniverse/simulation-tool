"""Shared specifications, dimensions, and materials for Starship Block 3 (V3) Aether-9 Warp Drive.

All dimensions are in millimetres (mm), +Z up (vehicle nose), +Y windward (heat shield belly),
-Y leeward (stainless dorsal spine), +/-X port/starboard span axes.
"""

import math

# =============================================================================
# SpaceX Starship Block 3 (V3, 2026) Vehicle Dimensions (mm)
# =============================================================================
SHIP_HEIGHT = 52_100.0            # 52.1 m upper stage height
HULL_DIAMETER = 9_000.0           # 9.0 m outer structural diameter
HULL_RADIUS = HULL_DIAMETER / 2.0 # 4,500 mm
HULL_WALL = 120.0                 # Structural skin + stringer envelope thickness
HULL_INNER_RADIUS = HULL_RADIUS - HULL_WALL  # 4,380 mm

# Axial Z stations (Z = 0 at aft skirt lip)
Z_AFT_LIP = 0.0
Z_THRUST_PUCK = 3_600.0
Z_SKIRT_TOP = 4_200.0
Z_LOX_CH4_BULKHEAD = 14_200.0
Z_TANK_TOP = 23_800.0             # Top of main CH4 tank / base of Warp Bay

# Aether-9 Warp-Drive Integration Bay (12.7 m structural module)
Z_BAY_BOTTOM = 23_800.0
Z_BAY_OPEN_MIN = 24_550.0         # Lower edge of conformal nacelle bay cutout
Z_BAY_MID = 30_250.0              # Equatorial plane of the Toroidal Metric Ring
Z_BAY_OPEN_MAX = 35_950.0         # Upper edge of conformal nacelle bay cutout
Z_BAY_TOP = 36_500.0              # Top of cylindrical barrel / nosecone base

# Ogive Nosecone (Z = 36,500 to 52,100 mm, length 15,600 mm)
Z_NOSE_BASE = Z_BAY_TOP
NOSE_LENGTH = SHIP_HEIGHT - Z_NOSE_BASE  # 15,600 mm
NOSE_TIP_RADIUS = 650.0                  # Rounded blunt reentry cap radius
# Tangent ogive arc radius touching R=4500 vertically at Z_NOSE_BASE and sphere R=650 at tip
NOSE_OGIVE_RADIUS = (
    HULL_RADIUS**2 - NOSE_TIP_RADIUS**2 + (NOSE_LENGTH - NOSE_TIP_RADIUS) ** 2
) / (2.0 * (HULL_RADIUS - NOSE_TIP_RADIUS))

# TPS Heat Shield (windward +Y side)
TPS_THICKNESS = 55.0              # Ceramic hex tile + Nomex felt blanket stack
TPS_OUTER_RADIUS = HULL_RADIUS + TPS_THICKNESS

# =============================================================================
# Aether-9 Warp-Drive Bay & Kinematic Parameters (mm, deg)
# =============================================================================
# 4 Structural longerons at 0, 90, 180, 270 deg; 4 Conformal Nacelle Bays at 45, 135, 225, 315 deg
LONGERON_ANGLES_DEG = (0.0, 90.0, 180.0, 270.0)
NACELLE_ANGLES_DEG = (45.0, 135.0, 225.0, 315.0)
LONGERON_HALF_ANGLE_DEG = 10.5    # Each structural longeron spans +/-10.5 deg (21 deg)
NACELLE_SKIN_HALF_ANGLE_DEG = 33.5  # Conformal nacelle outer skin spans +/-33.5 deg (67 deg), 1 deg gap

# Central Aneutronic Fusion & Metric Core envelope
CORE_OUTER_RADIUS = 1_450.0       # 2.90 m OD core (clears stowed ring arc tips by >190 mm)
CAPACITOR_OUTER_RADIUS = 2_850.0  # Lower pulsed-power bank (below Z = 26,050, clears stowed CW arcs)

# Radial Deployment Kinematics (Stage 1: Linear Extension)
NACELLE_HUB_R_STOWED = 3_700.0    # Hub centerline radius when stowed flush in 9 m hull
DEPLOY_STROKE = 2_600.0           # Radial linear extension stroke (mm)
NACELLE_HUB_R_DEPLOYED = NACELLE_HUB_R_STOWED + DEPLOY_STROKE  # 6,300 mm

# Toroidal Metric Ring (Stage 2: 8x Folding Superconducting Arcs)
RING_CENTER_RADIUS = NACELLE_HUB_R_DEPLOYED  # 6,300 mm (12.60 m centerline, 13.04 m OD)
RING_RADIAL_WIDTH = 420.0         # Radial cross-section thickness (+/-210 mm)
RING_AXIAL_HEIGHT = 480.0         # Axial cross-section height (+/-240 mm)
RING_HUB_HALF_ANGLE_DEG = 7.5     # Nacelle hub occupies +/-7.5 deg of the 6,300 mm ring
RING_TIP_GAP_DEG = 0.25           # 0.25 deg each side = 0.50 deg (~55 mm) magnetic phase-lock gap
RING_ARC_SPAN_DEG = 45.0 - RING_HUB_HALF_ANGLE_DEG - RING_TIP_GAP_DEG  # 37.25 deg per wing

# Deployment Pylon Rail Stations (well clear of folded arcs Z=26,350..34,150)
Z_PYLON_LOWER = 25_050.0
Z_PYLON_UPPER = 35_450.0
PYLON_FIXED_R_MIN = 1_100.0
PYLON_FIXED_R_MAX = 4_300.0
PYLON_BOOM_LENGTH = 3_150.0       # Stowed: R=1,160..4,310 -> Deployed: R=3,760..6,910 (540 mm overlap)

# Nacelle axial bounds (fits cleanly inside Z_BAY_OPEN_MIN..Z_BAY_OPEN_MAX)
Z_NACELLE_MIN = 24_620.0
Z_NACELLE_MAX = 35_880.0
NACELLE_HEIGHT = Z_NACELLE_MAX - Z_NACELLE_MIN  # 11,260 mm


def ogive_radius_at_z(z: float) -> float:
    """Return outer hull radius at axial height z (mm) along barrel + tangent ogive nosecone."""
    if z <= Z_NOSE_BASE:
        return HULL_RADIUS
    if z >= SHIP_HEIGHT:
        return 0.0
    z_tip_center = SHIP_HEIGHT - NOSE_TIP_RADIUS
    # Tangency height between ogive arc and spherical nose cap
    dz_tangency = (NOSE_LENGTH - NOSE_TIP_RADIUS) * NOSE_OGIVE_RADIUS / (
        NOSE_OGIVE_RADIUS - NOSE_TIP_RADIUS
    )
    z_tangency = Z_NOSE_BASE + dz_tangency
    if z <= z_tangency:
        dz = z - Z_NOSE_BASE
        return math.sqrt(max(0.0, NOSE_OGIVE_RADIUS**2 - dz**2)) - (
            NOSE_OGIVE_RADIUS - HULL_RADIUS
        )
    dz_cap = z - z_tip_center
    return math.sqrt(max(0.0, NOSE_TIP_RADIUS**2 - dz_cap**2))


# =============================================================================
# Aerospace PBR Materials (called inside model bodies so bd loads lazily)
# =============================================================================
def mat_stainless_hull():
    """Cold-rolled 304L SpaceX Starship stainless steel hull."""
    from bd_materials import metals

    m = metals.stainless()
    m.pbr = m.pbr.override(roughness=0.22, metalness=0.94, anisotropy=0.25)
    return m, "#C9D0D8"


def mat_stainless_dark():
    """Heat-tempered / brushed dark stainless steel structural rings and weld bands."""
    from bd_materials import metals

    m = metals.stainless()
    m.pbr = m.pbr.override(roughness=0.38, metalness=0.88)
    return m, "#6F7883"


def mat_tps_ceramic():
    """Matte charcoal-black hexagonal carbon-ceramic Thermal Protection System (TPS) tiles."""
    from bd_materials import plastics

    m = plastics.cfrp()
    m.pbr = m.pbr.override(roughness=0.72, metalness=0.08)
    return m, "#262B34"


def mat_titanium_aerospace():
    """Machined Ti-6Al-4V aerospace titanium for longerons, pylons, catch pins, and hinges."""
    from bd_materials import metals

    m = metals.titanium()
    m.pbr = m.pbr.override(roughness=0.30, metalness=0.90)
    return m, "#8B939C"


def mat_inconel_raptor():
    """Raptor 3 regen-cooled Inconel/SX500 combustion chamber and nozzle."""
    from bd_materials import metals

    m = metals.alloy_steel()
    m.pbr = m.pbr.override(roughness=0.34, metalness=0.88)
    return m, "#4C535C"


def mat_copper_superconductor():
    """YBCO / Copper cryogenic superconducting field coils and busbars."""
    from bd_materials import metals

    m = metals.copper()
    m.pbr = m.pbr.override(roughness=0.24, metalness=0.95)
    return m, "#C87542"


def mat_gold_mli():
    """Multi-Layer Insulation (MLI) Kapton gold foil for capacitor banks and cryo shrouds."""
    from bd_materials import metals

    m = metals.gold()
    m.pbr = m.pbr.override(roughness=0.28, metalness=0.92)
    return m, "#D4A438"


def mat_carbon_composite():
    """Dark aerospace carbon-composite structural shrouds and sensor benches."""
    from bd_materials import plastics

    m = plastics.cfrp()
    m.pbr = m.pbr.override(roughness=0.45, metalness=0.12)
    return m, "#2B313B"


def mat_cryo_white():
    """Insulated cryogenic liquid-helium / subcooled-CH4 feedline jacketing."""
    from bd_materials import plastics

    m = plastics.ptfe()
    m.pbr = m.pbr.override(roughness=0.42, metalness=0.05)
    return m, "#DCE4EC"


def mat_warp_plasma():
    """Emissive Cherenkov-cyan positive-energy soliton plasma & metric field emitter glow."""
    from bd_materials import glass

    m = glass.borosilicate()
    m.pbr = m.pbr.override(
        roughness=0.10,
        metalness=0.0,
        emissive="#18C8FF",
        emissive_intensity=2.4,
        opacity=0.95,
    )
    return m, "#2BE0FF"


def mat_fusion_core_glow():
    """High-energy D-3He FRC fusion core plasma glow (intense ice-violet/blue)."""
    from bd_materials import glass

    m = glass.borosilicate()
    m.pbr = m.pbr.override(
        roughness=0.08,
        metalness=0.0,
        emissive="#6495FF",
        emissive_intensity=3.0,
        opacity=0.95,
    )
    return m, "#7FB2FF"


def mat_sapphire_glass():
    """Transparent armored sapphire viewport glass."""
    from bd_materials import glass

    m = glass.borosilicate()
    m.pbr = m.pbr.override(
        roughness=0.06,
        metalness=0.0,
        transmission=0.88,
        ior=1.76,
    )
    return m, "#B8D8F0"


def apply_material(shape, mat_factory, label: str):
    """Assign material, sRGB color, and label to a build123d shape."""
    mat, color = mat_factory()
    shape.material = mat
    shape.color = color
    shape.label = label
    return shape
