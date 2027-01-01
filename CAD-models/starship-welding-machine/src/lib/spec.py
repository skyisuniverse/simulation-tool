"""Master dimensions, coordinate datums, and material looks for the SRWM-9000
SpaceX Starship 9m Circumferential & Longitudinal Ring Welding Machine.

Coordinate system: millimetres, +Z up, Z = 0 at Starfactory concrete floor,
X = 0, Y = 0 at the Starship ring center axis.
- +X side: Primary Laser-Hybrid / GTAW Welding Tower & Head
- -X side: Secondary Weld Planishing Roller & NDT Inspection Tower
- -Y side: Open Ring Loading / Unloading Bay (overhead crane / SPMT entry)
- +Y side: Rear utility routing, fume collector trunk, and access side
"""

import math

# =============================================================================
# 1. SpaceX Starship 304L Stainless Steel Ring Stack (Workpiece)
# =============================================================================
RING_OD = 9000.0                      # Nominal Starship hull OD (9.0 m)
RING_R_OUT = RING_OD / 2.0            # 4500.0 mm
RING_WALL = 4.0                       # 304L/30X full-hard stainless steel wall thickness
RING_R_IN = RING_R_OUT - RING_WALL    # 4496.0 mm
RING_HEIGHT = 1829.0                  # Standard 72-inch (6 ft) steel coil ring height

# =============================================================================
# 2. Vertical Z-Stack Datums (mm from floor Z = 0)
# =============================================================================
BED_Z_BOT = 0.0
BED_Z_TOP = 420.0                     # Fixed heavy welded steel bedframe top

SLEW_Z_BOT = BED_Z_TOP                # 420.0
SLEW_Z_TOP = 560.0                    # Crossed-roller slew bearing (140 mm tall)

PLATEN_Z_BOT = SLEW_Z_TOP             # 560.0
PLATEN_Z_TOP = 780.0                  # Rotating 9m index turntable platen (220 mm tall)

DATUM_PAD_H = 40.0                    # Precision bronze/copper ring seating pads
Z_RING_BOT = PLATEN_Z_TOP + DATUM_PAD_H   # 820.0 mm: bottom edge of Lower Starship Ring
Z_SEAM = Z_RING_BOT + RING_HEIGHT         # 2649.0 mm: circumferential weld seam centerline
Z_RING_TOP = Z_SEAM + RING_HEIGHT         # 4478.0 mm: top edge of Upper Starship Ring

# =============================================================================
# 3. Turntable & Bedframe Radial Geometry
# =============================================================================
BED_R_IN = 2400.0                     # Open center pit for internal mandrel mast + utility access
BED_R_OUT = 5000.0                    # Outer radius of fixed bedframe

SLEW_R_MID = 4450.0                   # Slew bearing race directly beneath 4500 mm ring load path
SLEW_R_IN = 4250.0
SLEW_R_OUT = 4650.0

PLATEN_R_IN = 3200.0                  # Clear inner bore of rotating platen
PLATEN_R_OUT = 4900.0                 # Outer radius of rotating platen (400 mm clamping shelf)
CLAMP_COUNT = 12                      # Radial base clamping dogs around Starship lower edge

# =============================================================================
# 4. Internal Expanding Copper-Backed Mandrel ("Starship Spider Jig")
# =============================================================================
MAST_BASE_R = 1150.0                  # Bolted floor baseplate radius (clears BED_R_IN=2400)
MAST_BASE_H = 80.0
MAST_R = 680.0                        # Central heavy steel mast radius (OD 1360 mm)
MAST_Z_TOP = 5100.0                   # Top of central mast (clear below bridge for crane loading)

SPIDER_HUB_R_IN = 740.0               # Clears mast + linear guide rails
SPIDER_HUB_R_OUT = 1180.0
SPIDER_HUB_H = 860.0                  # Centered at Z_SEAM when mandrel_z = 0

MANDREL_ARMS = 8                      # 8 radial arms at 45 deg spacing
MANDREL_Z_RANGE = (-500.0, 1500.0)    # Vertical stroke along central mast
MANDREL_RETRACT_MAX = 250.0           # Inward radial shoe retraction for loading/unloading

SHOE_R_OUT = RING_R_IN - 1.5          # 4494.5 mm (1.5 mm radial clearance -> 0 overlap & crisp mesh)
SHOE_THK = 60.0                       # Radial thickness of copper backing shoe + steel bolster
SHOE_ARC_DEG = 38.0                   # 38 deg per shoe (clears neighbors even at 250 mm retraction)
SHOE_HEIGHT = 340.0                   # Straddles 170 mm above and below Z_SEAM

# =============================================================================
# 5. Twin-Column Heavy Gantry & Overhead Bridge
# =============================================================================
COL_X_CENTER = 5820.0                 # Column centerline X = +/- 5820 mm
COL_X_INNER = 5400.0                  # Inner structural face (clears BED_R_OUT=5000 by 400 mm)
COL_X_OUTER = 6240.0                  # 840 mm column width in X
COL_Y_DEPTH = 1100.0                  # 1100 mm column depth in Y (-550 to +550)
COL_BASE_H = 60.0
COL_Z_TOP = 6950.0                    # Top of gantry columns

RAIL_X_FACE = COL_X_INNER - 60.0      # 5340.0 mm: inner face of vertical linear rails
RAIL_Z_BOT = 950.0
RAIL_Z_TOP = 5950.0

BRIDGE_Z_BOT = 6250.0                 # 1772 mm headroom above 2-ring Starship stack (4478 mm)
BRIDGE_Z_TOP = 6950.0                 # 700 mm deep twin box girders
BRIDGE_SPAN_HALF = 6350.0             # Overhangs columns slightly for lifting lugs & end caps
CATWALK_Z = BRIDGE_Z_TOP + 25.0       # 6975.0 mm top walkway deck
HANDRAIL_H = 1100.0                   # Standard OSHA 1.1 m handrail height -> scale anchor!

# =============================================================================
# 6. Welding Head (+X) & Planisher/NDT (-X) Motion Envelopes
# =============================================================================
CARRIAGE_Z_RANGE = (-950.0, 1650.0)   # Z travel relative to Z_SEAM (1699 to 4299 mm)
RADIAL_RETRACT_MAX = 360.0            # Radial retraction away from R=4500 mm ring skin
HEAD_ENGAGE_CLEARANCE = 1.0           # 1.0 mm nominal contact-roller clearance at engaged pose

# =============================================================================
# 7. Utilities & Workcell Perimeter Layout (outside gantry/turntable envelope)
# =============================================================================
LASER_RACK_POS = (7650.0, 2400.0, 0.0)
GAS_SKID_POS = (7650.0, -2300.0, 0.0)
HMI_CONSOLE_POS = (6650.0, -4750.0, 0.0)
CHILLER_POS = (-7550.0, 820.0, 0.0)


def deg_rad(deg: float) -> float:
    return math.radians(deg)


# =============================================================================
# 8. Material & Visual Finish Factories (called inside model bodies)
# =============================================================================
def mat_starship_stainless():
    """304L cold-rolled aerospace stainless steel for Starship hull rings."""
    from bd_materials import metals

    m = metals.stainless()
    m.pbr = m.pbr.override(roughness=0.22, metalness=0.92)
    return m


def mat_weld_bead():
    """Fresh laser-hybrid stainless weld seam with subtle straw heat tint."""
    from bd_materials import metals

    m = metals.stainless()
    m.pbr = m.pbr.override(roughness=0.28, metalness=0.88)
    return m


def mat_frame_dark():
    """Heavy welded structural steel in Starfactory dark slate gunmetal."""
    from cad.build123d import materials

    return materials.powder_coat("#2B323A", finish="satin")


def mat_frame_mid():
    """Secondary structural steel / ribs in charcoal industrial grey."""
    from cad.build123d import materials

    return materials.powder_coat("#3F4852", finish="satin")


def mat_carriage_light():
    """Precision moving carriages & housings in aerospace light grey-white."""
    from cad.build123d import materials

    return materials.powder_coat("#D5DCE3", finish="satin")


def mat_safety_yellow():
    """OSHA safety yellow for handrails, ladder cage, clamping dogs, bollards."""
    from cad.build123d import materials

    return materials.powder_coat("#E8A715", finish="satin")


def mat_laser_orange():
    """High-visibility warning orange-red for laser shroud / E-stop / accents."""
    from cad.build123d import materials

    return materials.powder_coat("#D94224", finish="satin")


def mat_machined_steel():
    """Precision ground / machined alloy steel (turntable deck, gear rings, rails)."""
    from bd_materials import metals

    m = metals.alloy_steel()
    m.pbr = m.pbr.override(roughness=0.26, metalness=0.88)
    return m


def mat_chrome_rod():
    """Hard-chrome linear rails, hydraulic rods, hardened planishing roller."""
    from bd_materials import metals

    m = metals.tool_steel()
    m.pbr = m.pbr.override(roughness=0.14, metalness=0.95)
    return m


def mat_copper():
    """Water-cooled copper backing shoes & weld gas nozzles."""
    from bd_materials import metals

    m = metals.copper()
    m.pbr = m.pbr.override(roughness=0.26, metalness=0.92)
    return m


def mat_bronze():
    """Wear-resistant aluminum-bronze datum pads & pressure guide wheels."""
    from bd_materials import metals

    m = metals.bronze()
    m.pbr = m.pbr.override(roughness=0.30, metalness=0.88)
    return m


def mat_servo_teal():
    """Anodized industrial aerospace teal-blue for servo drives & laser optics."""
    from cad.build123d import materials

    return materials.anodized("#1C526E")


def mat_anodized_black():
    """Anodized matte black for optics barrels, drag chains, sensors."""
    from cad.build123d import materials

    return materials.anodized_black()


def mat_argon_green():
    """Industrial gloss green for high-pressure Argon shielding gas cylinders."""
    from cad.build123d import materials

    return materials.powder_coat("#256B55", finish="gloss")


def mat_brass():
    """Brass gas regulators and fittings."""
    from bd_materials import metals

    m = metals.brass()
    m.pbr = m.pbr.override(roughness=0.25, metalness=0.90)
    return m


def mat_screen_glass():
    """Dark anti-glare HMI display panel."""
    from cad.build123d import materials

    return materials.powder_coat("#141E28", finish="gloss")


def mat_polymer_dark():
    """Cable carrier / rubber bumpers / protective bellows."""
    from bd_materials import plastics

    m = plastics.abs_()
    m.pbr = m.pbr.override(roughness=0.65)
    return m


def apply_look(shape, mat, color=None, label=None):
    """Assign material, optional explicit color override, and label."""
    shape.material = mat
    if color is not None:
        shape.color = color
    if label is not None:
        shape.label = label
    return shape
