"""ARES-IV Martian Surface Habitat — Master engineering datums, clearances, and materials.

All linear dimensions are in millimetres (mm), +Z up.
Coordinate frame:
  Origin (0, 0, 0) : Center of habitat footprint on Martian ground datum (Z = 0)
  +X               : EVA Airlock, Twin Suitports & Deployable Boarding Ramp
  -X               : Pressurized Rover / Expansion Docking Tunnel
  -Y               : Front Architectural Facade (Panoramic Viewports & Cutaway Window)
  +Y               : Rear Utility Spine (ISRU/ECLSS Cryo Skid, Radiators, Twin Solar Wings)
  +Z               : Vertical Up (Level 1 -> Level 2 -> Cupola -> High-Gain Comms Dish)

Note: Keep module top-level free of build123d kernel objects so worker startup stays lazy.
"""

from __future__ import annotations

import math

# ---------------------------------------------------------------------------
# Vertical Datums (mm above Martian ground plane Z = 0)
# ---------------------------------------------------------------------------
Z_GROUND = 0.0

# Foundation ring beam & landing gear interface
Z_RING_BOT = 1250.0
Z_RING_TOP = 1550.0
RING_HEIGHT = Z_RING_TOP - Z_RING_BOT  # 300 mm

# Pressure vessel (Al-Li 2195 core)
Z_HULL_BOT = 1350.0          # Apex of lower dished bulkhead (clears ground by 1.35 m)
Z_HULL_CYL_BOT = 2000.0      # Lower dish-to-cylinder tangent line
Z_HULL_CYL_TOP = 7200.0      # Upper cylinder-to-dome tangent line
Z_HULL_DOME_TOP = 9000.0     # Apex of upper ellipsoidal pressure dome

# Interior decks
Z_DECK1_BOT = 2000.0
Z_DECK1_FLOOR = 2100.0       # Level 1 finished floor (100 mm structural deck)
Z_DECK2_BOT = 4700.0
Z_DECK2_FLOOR = 4850.0       # Level 2 finished floor (150 mm structural deck)
DECK1_HEADROOM = Z_DECK2_BOT - Z_DECK1_FLOOR  # 2600 mm clear
DECK2_WALL_HEIGHT = Z_HULL_CYL_TOP - Z_DECK2_FLOOR  # 2350 mm vertical wall + 1800 mm dome

# Upper observation cupola (raised cleanly above elevated regolith dome vault)
Z_CUPOLA_BASE = 8800.0       # Collar interface into upper pressure dome
Z_CUPOLA_RING_TOP = 9360.0   # Top of titanium base collar (clears regolith crown!)
Z_CUPOLA_TOP = 10060.0       # Top crown cap of armored cupola skylight

# Sintered Martian regolith radiation carapace
Z_SHIELD_BOT = Z_RING_TOP    # 1550 mm: seated flush on foundation ring outer ledge
Z_SHIELD_CYL_TOP = 7200.0    # Vertical-to-vault transition
Z_SHIELD_TOP = 9420.0        # Crown collar opening around cupola (preserves >=140 mm dome airgap)

# ---------------------------------------------------------------------------
# Radial Datums (mm from central Z-axis)
# ---------------------------------------------------------------------------
R_CORE_IN = 720.0            # Inner diameter 1.44 m emergency SPE storm-shelter chamber
R_CORE_OUT = 1040.0          # 320 mm thick annular water-wall radiation jacket

R_STAIR_IN = 1070.0          # 30 mm clearance outside water-wall core
R_STAIR_OUT = 1850.0         # 780 mm wide helical inter-deck staircase

R_HULL_IN = 3850.0           # 7.70 m internal habitable diameter (~300 m^3 pressurized volume)
R_HULL_OUT = 4000.0          # 150 mm composite isogrid + MLI pressure hull wall
R_HULL_RIB_OUT = 4110.0      # External structural ring frames & vertical stringers

R_SHIELD_IN = 4250.0         # 140 mm thermal/acoustic standoff airgap outside hull ribs
R_SHIELD_OUT = 4700.0        # 450 mm sintered basaltic Martian regolith wall
R_SHIELD_RIB_OUT = 4880.0    # 12 external aerodynamic carapace ribs

R_RING_IN = 3550.0           # Inner flange of heavy foundation ring beam
R_RING_OUT = 4960.0          # Outer platform carrying regolith carapace & ribs
R_FOOTPAD_RING = 5850.0      # Radial center of the 6 self-leveling landing footpads

# Cupola radial dimensions
R_CUPOLA_IN = 1120.0
R_CUPOLA_OUT = 1420.0
R_CUPOLA_TOP_OUT = 1080.0

# ---------------------------------------------------------------------------
# Foundation Hexapod Leg Angles (degrees from +X, CCW)
# Regular 60-deg hexagon aligned so 0/180 tuck cleanly under airlock & dock tunnels
# (with >380 mm vertical clearance), 60/120 clear the +Y utility skid, and 240/300
# symmetrically frame the -Y front facade and cutaway opening!
# ---------------------------------------------------------------------------
LEG_ANGLES_DEG = (0.0, 60.0, 120.0, 180.0, 240.0, 300.0)

# ---------------------------------------------------------------------------
# +X EVA Airlock & Twin Suitport Module Datums
# ---------------------------------------------------------------------------
Z_AIRLOCK_AXIS = 3100.0      # Axis height (aligned cleanly inside Level 1: top = 4570 < 4700)
R_AIRLOCK_IN = 1350.0        # 2.70 m internal diameter
R_AIRLOCK_OUT = 1470.0       # 120 mm pressure cylinder wall
X_AIRLOCK_START = 3850.0     # Joins pressure hull inner/outer wall
X_AIRLOCK_END = 7400.0       # Outer EVA bulkhead face
X_PORCH_END = 8750.0         # External EVA grating platform end
Z_PORCH_TOP = 2060.0         # Porch walking surface (40 mm below interior floor sill)
RAMP_LENGTH = 3450.0         # Deployable Martian boarding ramp length
RAMP_WIDTH = 1360.0          # Ramp deck width inside side rails
# Hinge at (X_PORCH_END + 40, 0, Z_PORCH_TOP - 30) -> deployed angle ~36 deg reaches Z = 0
RAMP_DEPLOY_ANGLE_DEG = math.degrees(math.asin((Z_PORCH_TOP - 80.0) / RAMP_LENGTH))

# EVA outer hatch opening (centered at Y=0, X=X_AIRLOCK_END)
HATCH_WIDTH = 1060.0
HATCH_HEIGHT = 1860.0
Z_HATCH_CENTER = 3080.0      # Sill at Z=2150, head at Z=4010

# ---------------------------------------------------------------------------
# -X Pressurized Rover / Expansion Docking Tunnel Datums
# ---------------------------------------------------------------------------
Z_DOCK_AXIS = 3100.0
R_DOCK_IN = 1080.0
R_DOCK_OUT = 1200.0
X_DOCK_START = -3850.0
X_DOCK_END = -6550.0         # Petaled berthing collar interface plane

# ---------------------------------------------------------------------------
# +Y External ISRU / ECLSS Utility Skid, Radiators & Solar Wings Datums
# ---------------------------------------------------------------------------
Y_SKID_FRONT = 5700.0        # Clears 60/120-deg footpads (Y_max = 5586) by 114 mm!
Y_SKID_BACK = 8300.0
X_SKID_HALF = 3350.0         # Skid spans X = -3350 .. +3350
Z_SKID_DECK = 520.0          # Elevated utility deck on leveling footpads

# Twin Solar Wing Masts (flanking the rear utility skid)
X_SOLAR_MAST = 3050.0        # Mast centerlines at X = +/-3050
Y_SOLAR_MAST = 6900.0        # Centered in skid depth
Z_SOLAR_HUB = 6250.0         # Rotation hub axis height (1.68 m above airlock top!)
SOLAR_WING_SPAN = 5400.0     # Each wing extends 5.4 m outward from hub
SOLAR_WING_CHORD = 2300.0    # 2.3 m chord (Y = 5750..8050 at 0 deg -> 870 mm clear of dome!)

# Vertical Thermal Radiators (centered between solar masts)
X_RAD_SPAN = 2050.0          # Radiators live strictly within X = -2050 .. +2050 (>1 m clear of wings)
Y_RAD_PLANE = 8100.0
Z_RAD_BOT = 1400.0
Z_RAD_TOP = 5550.0

# ---------------------------------------------------------------------------
# Roof Communications & Meteorology Suite Datums
# ---------------------------------------------------------------------------
X_COMMS_BASE = 0.0
Y_COMMS_BASE = 2150.0        # Mounted on +Y dome shoulder (clears cupola R=1420 by 730 mm)
Z_COMMS_MOUNT = 8450.0       # Base collar seated into upper dome/shield
Z_COMMS_AZ_TOP = 10520.0     # Azimuth turntable height (clears cupola crown 10060 cleanly)
Z_COMMS_EL_AXIS = 10850.0    # Dish elevation pivot axis
R_HGA_DISH = 1050.0          # 2.1 m diameter X/Ka-band parabolic dish

# ---------------------------------------------------------------------------
# Cutaway Sector Definition (for mars_habitat_cutaway)
# Opens the front (-Y) quadrant facing the viewer so both interior decks,
# hydroponic bay, science lab, crew quarters, command console, stairs, and
# water-wall core are dramatically exposed.
# Angles in degrees around +Z (0 = +X, -90 = -Y, 180 = -X, +90 = +Y)
# ---------------------------------------------------------------------------
CUTAWAY_START_DEG = -132.0
CUTAWAY_END_DEG = -38.0
CUTAWAY_Z_BOT = Z_SHIELD_BOT
CUTAWAY_Z_TOP = Z_CUPOLA_BASE

# ---------------------------------------------------------------------------
# Unified Aerospace & Martian Material / Color Palette (sRGB hex)
# ---------------------------------------------------------------------------
COLORS = {
    # Sintered Martian Regolith Carapace
    "regolith_shell": "#A65E46",       # Sintered basaltic terracotta
    "regolith_rib": "#8B4A35",         # Darker structural strata ribs
    "regolith_trim": "#6E3A2A",        # Recessed collar / shadow reveal
    # Aerospace Metallic Structure
    "hull_white": "#E6E9EC",           # Al-Li thermal white ceramic coating
    "hull_frame": "#87909A",           # Machined titanium-grey external ring frames
    "titanium_dark": "#4A525C",        # Foundation ring, leg struts, docking collars
    "steel_bright": "#D0D7DE",         # Hydraulic actuators, fasteners, rails
    "mli_gold": "#C8982A",             # Multi-layer insulation gold Kapton blankets
    "safety_orange": "#E56717",        # EVA handles, warning bands, anchor collars
    # Glazing & Optics
    "glass_silica": "#A8CBE0",         # Armored multi-pane fused silica
    "beacon_red": "#E03828",           # Navigation strobe
    "beacon_cyan": "#32C5E8",          # Status indicator
    # Power & Thermal
    "solar_cell": "#152B56",           # Monocrystalline deep-blue PV cells
    "solar_frame": "#B4BDC6",          # Anodized aluminum solar wing frame
    "radiator_white": "#F2F4F6",       # High-emissivity thermal radiator panels
    "tank_lox": "#3282B8",             # LOX identification stripe
    "tank_ch4": "#D96B27",             # LCH4 identification stripe
    "tank_h2o": "#2E9A72",             # Water/ECLSS identification stripe
    # Interior Human-Factors Palette
    "deck_slate": "#5A626B",           # Slip-resistant composite floor panels
    "wood_warm": "#C69A6B",            # Warm birch acoustic floor & cabin trim
    "wall_cream": "#E7E1D5",           # Acoustic cabin liner & partitions
    "water_core": "#368DB8",           # Translucent water-wall radiation bladders
    "hydro_frame": "#EBF0F2",          # Hydroponic bay structure
    "plant_green": "#3E9146",          # Living hydroponic crop canopy
    "plant_leaf": "#52AD56",           # Secondary foliage highlights
    "grow_led": "#DFC2F5",             # Full-spectrum grow light bars
    "console_dark": "#2B313A",         # Lab & command bridge enclosures
    "screen_cyan": "#25B4DF",          # Mission telemetry displays
    "screen_amber": "#E89A2E",         # Caution / bio-monitor displays
    "fabric_blue": "#36567A",          # Crew bunks & ergonomic chairs
    "suit_white": "#EFF2F5",           # EVA space suits docked at suitports
}


def apply_material(part, kind: str, color_key: str | None = None, label: str | None = None):
    """Apply a consistent bd_materials / cad.build123d.materials look inside a model body.

    Imported lazily inside the function so importing spec.py never loads OCCT.
    """
    from bd_materials import glass, metals, plastics, resins, wood
    from cad.build123d import materials

    if kind == "regolith":
        mat = resins.ceramic()
        mat.pbr = mat.pbr.override(roughness=0.88, metalness=0.02)
    elif kind == "hull_white":
        mat = materials.powder_coat(COLORS["hull_white"], finish="satin", substrate=metals.aluminum())
    elif kind == "aluminum":
        mat = metals.aluminum()
        mat.pbr = mat.pbr.override(roughness=0.34)
    elif kind == "titanium":
        mat = metals.titanium()
        mat.pbr = mat.pbr.override(roughness=0.42)
    elif kind == "steel_polished":
        mat = metals.stainless()
        mat.pbr = mat.pbr.override(roughness=0.14)
    elif kind == "gold_mli":
        mat = metals.gold()
        mat.pbr = mat.pbr.override(roughness=0.32)
    elif kind == "orange_coat":
        mat = materials.powder_coat(COLORS["safety_orange"], finish="satin", substrate=metals.aluminum())
    elif kind == "radiator_white":
        mat = materials.powder_coat(COLORS["radiator_white"], finish="matte", substrate=metals.aluminum())
    elif kind == "glass":
        mat = glass.borosilicate()
        mat.pbr = mat.pbr.override(transmission=0.90, roughness=0.06)
    elif kind == "water":
        mat = plastics.pc()
        mat.pbr = mat.pbr.override(transmission=0.72, roughness=0.10)
    elif kind == "solar":
        mat = plastics.pc()
        mat.pbr = mat.pbr.override(roughness=0.16, metalness=0.25, clearcoat=0.85, clearcoat_roughness=0.1)
    elif kind == "composite_matte":
        mat = plastics.abs_()
        mat.pbr = mat.pbr.override(roughness=0.62)
    elif kind == "wood":
        mat = wood.birch()
        mat.pbr = mat.pbr.override(roughness=0.55)
    elif kind == "foliage":
        mat = plastics.pp()
        mat.pbr = mat.pbr.override(roughness=0.72)
    elif kind == "screen":
        mat = plastics.pc()
        mat.pbr = mat.pbr.override(roughness=0.12, emissive_intensity=0.8)
    else:
        mat = metals.aluminum()

    part.material = mat
    if color_key is not None:
        part.color = COLORS[color_key]
    if label is not None:
        part.label = label
    return part
