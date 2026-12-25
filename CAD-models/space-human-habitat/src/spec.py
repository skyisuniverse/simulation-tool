"""Aurelia-1 Orbital Space Habitat — Master Engineering Specification.

All linear dimensions are in millimetres (mm), coordinate frame is +Z up (Zenith / spin axis),
-Z down (Nadir / Earth-facing), with the rotating artificial-gravity centrifuge plane at Z = 0.

Design Baseline:
- Crew Capacity: 12 permanent crew (6 twin-berth private staterooms + 3 living/ops quadrants)
- Artificial Gravity: Floor radius 15.52 m -> 0.39 g (Mars-equivalent) at 4.75 RPM; 0.28 g at 4.0 RPM
- Total Pressurized Volume: ~1,230 m^3 (~102 m^3/crew, exceeding NASA HIDH long-duration optimum)
- Solar Power: 54.4 m wingspan, 4 dual-blanket triple-junction PV wings (~105 kW peak)
- Thermal Rejection: 34.4 m span orthogonal ammonia ATCS radiators (~154 m^2 two-sided area)
"""

import math

# ---------------------------------------------------------------------------
# Centrifuge Ring Geometry (XY plane, centered at Z = 0)
# ---------------------------------------------------------------------------
RING_R_CENTER = 14000.0        # Ring centerline radius (28.0 m center diameter)
RING_R_OUTER = 15800.0         # Outer pressure hull radius (31.6 m hull diameter)
RING_R_INNER = 12200.0         # Inner pressure hull radius
RING_HALF_Z = 2000.0           # Half axial width of pressure hull (4.0 m total height)
RING_WALL_T = 180.0            # Pressure hull + water-jacket radiation wall thickness
RING_CHAMFER = 450.0           # 45-deg corner bevel on outer hull cross-section

RING_R_FLOOR = RING_R_OUTER - RING_WALL_T   # 15,620 mm (inner floor shell surface)
RING_R_CEIL = RING_R_INNER + RING_WALL_T    # 12,380 mm (inner ceiling shell surface)
RING_INNER_HALF_Z = RING_HALF_Z - RING_WALL_T  # 1,820 mm

# Exact inner chamfer offset so bevel wall thickness is uniformly RING_WALL_T
RING_INNER_CHAMFER = RING_CHAMFER - RING_WALL_T * (math.sqrt(2.0) - 1.0)  # ~375.4 mm

# Interior deck level (100 mm structural floor deck sitting on RING_R_FLOOR)
DECK_THICKNESS = 100.0
DECK_R_SURFACE = RING_R_FLOOR - DECK_THICKNESS  # 15,520 mm (standing floor radius)
DECK_HALF_Z = 1420.0                            # Flat floor width = 2,840 mm (inside ±1,445 mm)

# External structural ribs & Whipple MMOD shields
RING_BAY_COUNT = 12
RING_RIB_ANGLE_OFFSET = 15.0   # Ribs at 15, 45, 75, ... deg (clear of 0, 90, 180, 270 spokes)
RING_RIB_WIDTH = 220.0         # Circumferential width of external forged Al-Li ribs
RING_RIB_DEPTH = 130.0         # Radial/axial protrusion outside hull (max Z = 2,130 mm)

WHIPPLE_GAP = 25.0             # Standoff gap between pressure hull and Whipple MMOD shield
WHIPPLE_THICKNESS = 45.0       # Whipple bumper plate thickness (max R = 15,870 mm)

# Panoramic viewports (2 per bay on +Z and -Z walls)
WINDOW_WIDTH_ARC_DEG = 7.5     # Angular width of each panoramic viewport (~1.8 m long)
WINDOW_RADIAL_W = 1150.0       # Radial height of viewport opening on ±Z hull face
WINDOW_GLASS_T = 40.0          # Multi-pane fused-silica / borosilicate glazing thickness
WINDOW_GLASS_GAP = 25.0        # Air gap to prevent translucent mesh mottling

# ---------------------------------------------------------------------------
# Rotating Central Hub Drum & 4 Pressurized Radial Spokes
# ---------------------------------------------------------------------------
HUB_R_INNER = 2420.0           # 70 mm radial clearance to stationary stator core (2,350 mm)
HUB_R_OUTER = 3600.0           # Rotating transfer drum outer radius
HUB_HALF_Z = 1880.0            # 70 mm axial clearance to stator seal collars (±1,950 mm)

CREW_SPOKE_R_OUT = 1050.0      # Primary crew transfer spokes at 0° & 180° (±X)
CREW_SPOKE_R_IN = 920.0
UTIL_SPOKE_R_OUT = 820.0       # Secondary utility/egress spokes at 90° & 270° (±Y)
UTIL_SPOKE_R_IN = 710.0

SPOKE_RING_RADII = (5200.0, 7000.0, 8800.0, 10600.0)
SPOKE_COLLAR_W = 240.0
SPOKE_COLLAR_PROTRUSION = 100.0

# ---------------------------------------------------------------------------
# Non-Rotating Central Zero-G Spine (along Z axis)
# ---------------------------------------------------------------------------
STATOR_R_OUTER = 2350.0        # Stationary core inside rotating hub drum
STATOR_R_INNER = 2050.0
STATOR_HALF_Z = 2300.0
STATOR_SEAL_Z_MIN = 1950.0     # Upper/lower bearing & seal collar starts at ±1,950 mm
STATOR_SEAL_R = 2850.0

# Zenith (+Z) Docking Node & Airlock
ZENITH_ADAPTER_Z0 = 2300.0
ZENITH_ADAPTER_Z1 = 2900.0
ZENITH_NODE_Z0 = 2900.0
ZENITH_NODE_Z1 = 7100.0
ZENITH_NODE_R = 2400.0
ZENITH_CAP_Z1 = 7800.0
ZENITH_CAP_TOP_R = 1050.0

# Docking ports (IDSS-inspired)
RADIAL_DOCK_Z = 4000.0         # Mounted along ±Y (clear of ±X solar truss at Z = 5,900)
RADIAL_DOCK_PAD_Y = 2550.0     # Flat mounting pad face on Zenith Node
IDSS_LENGTH = 950.0
IDSS_OUTER_R = 900.0
IDSS_INNER_R = 640.0

# Nadir (-Z) Counter-Rotating Momentum Flywheel, Microgravity Lab & Cupola
NADIR_ADAPTER_Z0 = -2300.0
NADIR_ADAPTER_Z1 = -2900.0
FLYWHEEL_Z0 = -2900.0
FLYWHEEL_Z1 = -4100.0
FLYWHEEL_R_OUT = 3200.0

NADIR_CORE_Z0 = -4100.0
NADIR_CORE_Z1 = -8300.0
NADIR_CORE_R = 2400.0

CUPOLA_ADAPTER_Z1 = -8800.0
CUPOLA_BASE_R = 1850.0
CUPOLA_TOP_R = 1050.0
CUPOLA_TIP_Z = -10050.0

# ---------------------------------------------------------------------------
# Solar Power Array Truss (+Z = +5,900 mm along ±X) — Full 360° Gimbal Clearance
# ---------------------------------------------------------------------------
SOLAR_TRUSS_Z = 5900.0         # Center Z of solar backbone (clears ring even at 90° tilt!)
SOLAR_COLLAR_R = 2600.0        # Mounting collar on Zenith Node (Z = 5,300 to 6,500)
SOLAR_COLLAR_HALF_Z = 600.0
SOLAR_STUB_END_X = 6400.0      # Outer face of fixed truss / SARJ Alpha Rotary Joint center
SOLAR_TRUSS_HALF = 460.0       # Truss cross-section 920 × 920 mm

SOLAR_WING_START_X = 6460.0    # 60 mm clean rotary joint clearance gap
SOLAR_WING_END_X = 27200.0     # Total station wingspan = 54.4 m
SOLAR_PANEL_HALF_W = 3450.0    # Max Y half-span: 5,900 - 3,450 = 2,450 > 2,130 mm ring max Z!

# ---------------------------------------------------------------------------
# Active Thermal Control System Radiators (-Z = -5,600 mm along ±Y)
# ---------------------------------------------------------------------------
RAD_TRUSS_Z = -5600.0          # Center Z of radiator backbone (clears ring by > 1,900 mm)
RAD_COLLAR_R = 2600.0          # Mounting collar on Nadir Core (Z = -6,200 to -5,000)
RAD_COLLAR_HALF_Z = 600.0
RAD_START_Y = 2600.0
RAD_END_Y = 17200.0            # Total radiator span = 34.4 m
RAD_PANEL_HALF_Z = 1450.0      # Vertical panel span: Z = -7,050 to -4,150 mm

# ---------------------------------------------------------------------------
# Geometry Helpers (pure math — no build123d import at module level)
# ---------------------------------------------------------------------------
def ring_outer_profile_pts(radial_offset: float = 0.0, axial_offset: float = 0.0):
    """Return anticlockwise (r, z) points for the chamfered-octagonal hull cross-section."""
    r_out = RING_R_OUTER + radial_offset
    r_in = RING_R_INNER - radial_offset
    hz = RING_HALF_Z + axial_offset
    c = RING_CHAMFER
    return [
        (r_out, -hz + c),
        (r_out, hz - c),
        (r_out - c, hz),
        (r_in + c, hz),
        (r_in, hz - c),
        (r_in, -hz + c),
        (r_in + c, -hz),
        (r_out - c, -hz),
    ]


def ring_inner_profile_pts():
    """Return anticlockwise (r, z) points for the interior pressurized cavity."""
    r_out = RING_R_FLOOR
    r_in = RING_R_CEIL
    hz = RING_INNER_HALF_Z
    c = RING_INNER_CHAMFER
    return [
        (r_out, -hz + c),
        (r_out, hz - c),
        (r_out - c, hz),
        (r_in + c, hz),
        (r_in, hz - c),
        (r_in, -hz + c),
        (r_in + c, -hz),
        (r_out - c, -hz),
    ]


def furniture_base_radius(tangential_width: float, clearance: float = 12.0) -> float:
    """Compute safe outer radius so a flat box of given tangential width stays inside DECK_R_SURFACE."""
    r_safe = DECK_R_SURFACE - clearance
    half_w = tangential_width / 2.0
    return math.sqrt(r_safe * r_safe - half_w * half_w)


# ---------------------------------------------------------------------------
# Material Palette Helpers (imported lazily inside model bodies only)
# ---------------------------------------------------------------------------
def apply_hull_white(part):
    """Spacecraft ceramic-white thermal/Whipple exterior finish."""
    from bd_materials import metals
    from cad.build123d import materials

    part.material = materials.powder_coat("#E6E9EE", finish="matte", substrate=metals.aluminum())
    part.color = "#E6E9EE"
    return part


def apply_hull_shell(part):
    """Aerospace aluminum-lithium pressure hull alloy."""
    from bd_materials import metals

    part.material = metals.aluminum()
    part.material.pbr = part.material.pbr.override(roughness=0.38, metalness=0.78)
    part.color = "#C4CBD4"
    return part


def apply_titanium_dark(part):
    """Dark structural titanium alloy for ribs, docking rings, mullions and joints."""
    from bd_materials import metals

    part.material = metals.titanium()
    part.material.pbr = part.material.pbr.override(roughness=0.35, metalness=0.85)
    part.color = "#4A525E"
    return part


def apply_titanium_light(part):
    """Machined satin titanium for collars, struts, and mechanical drums."""
    from bd_materials import metals

    part.material = metals.titanium()
    part.material.pbr = part.material.pbr.override(roughness=0.28, metalness=0.82)
    part.color = "#8A94A3"
    return part


def apply_gold_mli(part):
    """Gold Kapton multi-layer insulation thermal foil over aerospace aluminum substrate."""
    from bd_materials import metals

    part.material = metals.aluminum()
    part.material.pbr = part.material.pbr.override(roughness=0.26, metalness=0.92)
    part.color = "#D4A438"
    return part


def apply_cfrp(part):
    """Aerospace carbon-fiber composite for booms, trusses, and mast tubes."""
    from bd_materials import plastics

    part.material = plastics.cfrp()
    part.material.pbr = part.material.pbr.override(roughness=0.42, metalness=0.15)
    part.color = "#2C313A"
    return part


def apply_solar_cell(part):
    """Deep-indigo triple-junction photovoltaic silicon array surface."""
    from bd_materials import glass

    part.material = glass.borosilicate()
    part.material.pbr = part.material.pbr.override(
        roughness=0.14, metalness=0.35, transmission=0.0, clearcoat=0.8, clearcoat_roughness=0.1
    )
    part.color = "#162B5C"
    return part


def apply_radiator_white(part):
    """High-emissivity silver-teflon / white thermal radiator coating."""
    from bd_materials import metals
    from cad.build123d import materials

    part.material = materials.powder_coat("#F4F6FA", finish="satin", substrate=metals.aluminum())
    part.color = "#F4F6FA"
    return part


def apply_viewport_glass(part):
    """Tinted borosilicate spacecraft viewport glazing (clear look with sky-blue tint)."""
    from bd_materials import glass

    part.material = glass.borosilicate()
    part.material.pbr = part.material.pbr.override(
        transmission=0.92, roughness=0.06, ior=1.47, opacity=1.0
    )
    part.color = "#89BFE8"
    return part


def apply_interior_deck(part):
    """Warm architectural composite floor decking."""
    from bd_materials import plastics

    part.material = plastics.abs_()
    part.material.pbr = part.material.pbr.override(roughness=0.65, metalness=0.0)
    part.color = "#B8BDC4"
    return part


def apply_interior_walkway(part):
    """Slate-blue central corridor walkway inlay."""
    from bd_materials import plastics

    part.material = plastics.tpu()
    part.material.pbr = part.material.pbr.override(roughness=0.72, metalness=0.0)
    part.color = "#4B647D"
    return part


def apply_warm_wood(part):
    """Biophilic warm birch/maple composite interior paneling & dining surfaces."""
    from bd_materials import wood

    part.material = wood.maple()
    part.material.pbr = part.material.pbr.override(roughness=0.55, metalness=0.0)
    part.color = "#C9A172"
    return part


def apply_fabric(part, hex_color="#3B5B82"):
    """Crew berth bedding, seating upholstery, and acoustic liners."""
    from bd_materials import textile

    part.material = textile.woven()
    part.material.pbr = part.material.pbr.override(roughness=0.88, metalness=0.0)
    part.color = hex_color
    return part


def apply_foliage(part, hex_color="#3A8F4E"):
    """Hydroponic greenhouse crop canopy."""
    from bd_materials import plastics

    part.material = plastics.pe()
    part.material.pbr = part.material.pbr.override(roughness=0.75, metalness=0.0)
    part.color = hex_color
    return part


def apply_console_screen(part, hex_color="#2396D8"):
    """Illuminated flight-deck / telemetry display panel."""
    from bd_materials import glass

    part.material = glass.soda_lime()
    part.material.pbr = part.material.pbr.override(
        roughness=0.12, metalness=0.1, transmission=0.0, emissive_intensity=0.6
    )
    part.color = hex_color
    return part


def apply_copper_accent(part):
    """Copper / bronze thermal manifold & busbar fittings."""
    from bd_materials import metals

    part.material = metals.copper()
    part.material.pbr = part.material.pbr.override(roughness=0.28, metalness=0.90)
    part.color = "#B86E3E"
    return part
