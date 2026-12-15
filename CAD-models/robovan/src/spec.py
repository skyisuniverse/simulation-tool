"""Aura-20 Futuristic Autonomous Robovan — Master Specifications & Surface Helpers.

Coordinate system (standard SAE/ISO automotive):
    +X : Forward (vehicle symmetric fore/aft around X = 0)
    +Y : Left / Port (curbside boarding door on -Y / Starboard)
    +Z : Up (road plane at Z = 0)
    Units: millimetres
"""

# ---------------------------------------------------------------------------
# Overall Vehicle Dimensions (mm)
# ---------------------------------------------------------------------------
LENGTH = 7400.0
HALF_LEN = LENGTH / 2.0  # 3700.0
WIDTH = 2380.0
HALF_WID = WIDTH / 2.0  # 1190.0
ROOF_Z = 2520.0
GROUND_Z = 210.0  # Underbody skateboard bottom clearance
FLOOR_Z = 360.0  # Flat low-floor passenger cabin deck

# Parallel mid-section for seamless linear pocket-door sliding
MID_FLAT_X = 1850.0

# ---------------------------------------------------------------------------
# Running Gear & Wheel Packaging (mm)
# ---------------------------------------------------------------------------
WHEELBASE = 4500.0
AXLE_X = WHEELBASE / 2.0  # +/- 2250.0
TIRE_RADIUS = 360.0  # 720 mm OD low-profile EV transit tire
TIRE_WIDTH = 260.0
RIM_RADIUS = 255.0  # 20" directional aero-turbine wheel
WHEEL_CENTER_Y = 965.0  # Tire spans |Y| = 835 .. 1095 mm
WHEELHOUSE_R = 408.0  # Clean 48 mm radial arch clearance around tire
WHEELHOUSE_INNER_Y = 795.0  # Clean 40 mm inboard clearance from tire

# ---------------------------------------------------------------------------
# Boarding Doorway & Ramp (Curbside -Y)
# ---------------------------------------------------------------------------
DOOR_OPENING_HALF_X = 860.0  # 1720 mm wide clear grand portal
DOOR_LEAF_WIDTH = 852.0  # 4 mm center seal gap each side of X=0 (8 mm total)
DOOR_TRAVEL = 820.0  # Linear slide distance into side pockets
DOOR_Z_MIN = 372.0  # 12 mm above cabin floor threshold
DOOR_Z_MAX = 2210.0  # Under roof cant-rail
DOOR_INSET_OUTER = 22.0  # Pocket door outer surface inset from master body skin
DOOR_THICKNESS = 18.0  # Pocket door thickness (occupies inset 22..40 mm)

RAMP_WIDTH = 1260.0  # Wide ADA-accessible boarding ramp
RAMP_LENGTH = 740.0
RAMP_TRAVEL = 660.0  # Retracted cleanly beneath threshold, extends -Y

# ---------------------------------------------------------------------------
# Interior 20-Passenger Lounge Layout (mm)
# ---------------------------------------------------------------------------
# Symmetric dual salons: 10 forward + 10 aft = 20 individual sculpted seats
# Side benches: 4 seats per side x 2 sides x 2 salons = 16 seats
SIDE_SEAT_X_CENTERS = (1095.0, 1525.0, 1955.0, 2385.0)
SIDE_SEAT_WIDTH = 412.0
SIDE_SEAT_DEPTH = 440.0
SIDE_SEAT_INNER_Y = 540.0  # Leaves 1080 mm wide clear ADA central aisle!
SEAT_CUSHION_Z = 805.0  # 445 mm ergonomic seating height above FLOOR_Z=360

# Panoramic end observation seats: 2 forward + 2 aft = 4 seats
END_SEAT_Y_CENTERS = (-240.0, 240.0)
END_SEAT_X_FRONT = 2765.0  # Clear of frontmost side seat (ends at 2720)
END_SEAT_WIDTH = 440.0
END_SEAT_DEPTH = 445.0

# ---------------------------------------------------------------------------
# Master Body Loft Stations: (z, half_length, half_width)
# Evenly spaced smooth stations defining shark-nose prow, muscular beltline,
# aerodynamic tumblehome greenhouse, and gently crowned roof.
# ---------------------------------------------------------------------------
BODY_STATIONS = (
    (210.0, 3420.0, 1040.0),  # Underbody tucked rocker & diffuser sweep
    (380.0, 3600.0, 1135.0),  # Lower sill flare
    (660.0, 3700.0, 1185.0),  # Shark-nose aerodynamic prow apex
    (980.0, 3650.0, 1190.0),  # Muscular beltline shoulder apex
    (1380.0, 3510.0, 1155.0),  # Lower panoramic greenhouse
    (1820.0, 3290.0, 1085.0),  # Mid panoramic greenhouse
    (2220.0, 2980.0, 975.0),  # Upper cant-rail / roof header
    (2440.0, 2680.0, 830.0),  # Crowned roof shoulder
    (2520.0, 2360.0, 640.0),  # Smooth crown plateau
)

# Bezier shaping factors for the yacht-bow aero nose & tail
NOSE_KX = 0.58
NOSE_KY = 0.62

# ---------------------------------------------------------------------------
# Material & Color Palette (Aura-20 Concept Livery)
# ---------------------------------------------------------------------------
COL_PEARL_WHITE = "#ECEFF4"  # Sculpted aero hull & floating roof wing
COL_CHAMPAGNE_TI = "#C8B392"  # Signature titanium exoskeleton arch ribs & trim
COL_OBSIDIAN = "#1C2028"  # Lower carbon aero skirt, visors, wheel liners
COL_CARBON_DARK = "#252A34"  # Structural chassis & suspension components
COL_GLASS_TINT = "#7692AA"  # Smoked sapphire panoramic glazing (with transmission=1)
COL_LED_FRONT = "#C4F4FF"  # Ice-cyan / crisp white front light blade
COL_LED_REAR = "#FF2842"  # Crimson ruby rear light blade
COL_LED_AMBER = "#FFB84D"  # Subtle side marker / V2X accent
COL_LED_WARM = "#FFE5B4"  # Warm champagne interior ambient cove lighting
COL_TIRE_RUBBER = "#1A1D22"  # Matte EV tire compound
COL_RIM_SILVER = "#B8C2CC"  # Machined directional turbine rim
COL_CALIPER = "#D98A32"  # Anodized gold-bronze ceramic brake caliper
COL_OAK_FLOOR = "#B58D63"  # Warm Nordic acoustic slatted oak deck
COL_SEAT_SHELL = "#D8DCE3"  # Sculpted pearl-composite seat shell
COL_SEAT_LEATHER = "#E8E2D6"  # Warm ivory-sand breathable lounge upholstery
COL_SEAT_BOLSTER = "#3A4454"  # Deep slate-navy sculpted bolster contrast


def make_body_materials():
    """Construct native bd_materials objects lazily inside model bodies."""
    from bd_materials import glass, metals, plastics
    from cad.build123d import materials as cm

    pearl = plastics.abs_()
    pearl.pbr = pearl.pbr.override(
        metalness=0.12, roughness=0.16, clearcoat=1.0, clearcoat_roughness=0.05
    )

    champagne = metals.titanium()
    champagne.pbr = champagne.pbr.override(
        metalness=0.88, roughness=0.24, clearcoat=0.25, clearcoat_roughness=0.14
    )

    obsidian = plastics.abs_()
    obsidian.pbr = obsidian.pbr.override(
        metalness=0.14, roughness=0.34, clearcoat=0.35, clearcoat_roughness=0.18
    )

    chassis_metal = cm.powder_coat("#252A34", finish="matte")

    sapphire_glass = glass.soda_lime()
    sapphire_glass.pbr = sapphire_glass.pbr.override(
        metalness=0.0,
        roughness=0.04,
        ior=1.52,
        transmission=1.0,
        clearcoat=1.0,
        clearcoat_roughness=0.02,
    )

    led_front = plastics.pmma()
    led_front.pbr = led_front.pbr.override(
        roughness=0.10, emissive="#9BEBFF", emissive_intensity=3.2
    )

    led_rear = plastics.pmma()
    led_rear.pbr = led_rear.pbr.override(
        roughness=0.10, emissive="#FF1E38", emissive_intensity=3.5
    )

    led_warm = plastics.pmma()
    led_warm.pbr = led_warm.pbr.override(
        roughness=0.18, emissive="#FFD898", emissive_intensity=2.4
    )

    tire = plastics.rubber()
    tire.pbr = tire.pbr.override(roughness=0.82, metalness=0.0)

    rim = metals.aluminum()
    rim.pbr = rim.pbr.override(metalness=0.92, roughness=0.18)

    caliper = cm.anodized("#D98A32")

    oak = plastics.abs_()
    oak.pbr = oak.pbr.override(roughness=0.58, metalness=0.0)

    upholstery = plastics.tpu()
    upholstery.pbr = upholstery.pbr.override(roughness=0.64, metalness=0.0)

    bolster = plastics.tpu()
    bolster.pbr = bolster.pbr.override(roughness=0.72, metalness=0.0)

    return {
        "pearl": (pearl, COL_PEARL_WHITE),
        "champagne": (champagne, COL_CHAMPAGNE_TI),
        "obsidian": (obsidian, COL_OBSIDIAN),
        "chassis": (chassis_metal, COL_CARBON_DARK),
        "glass": (sapphire_glass, COL_GLASS_TINT),
        "led_front": (led_front, COL_LED_FRONT),
        "led_rear": (led_rear, COL_LED_REAR),
        "led_warm": (led_warm, COL_LED_WARM),
        "tire": (tire, COL_TIRE_RUBBER),
        "rim": (rim, COL_RIM_SILVER),
        "caliper": (caliper, COL_CALIPER),
        "oak": (oak, COL_OAK_FLOOR),
        "seat_shell": (pearl, COL_SEAT_SHELL),
        "upholstery": (upholstery, COL_SEAT_LEATHER),
        "bolster": (bolster, COL_SEAT_BOLSTER),
    }


def apply_look(shape, mats, key, label=None):
    """Apply material, explicit sRGB color, and optional label to a shape."""
    mat, col = mats[key]
    shape.material = mat
    shape.color = col
    if label is not None:
        shape.label = label
    return shape


# ---------------------------------------------------------------------------
# Master Surface Construction Helpers (called inside @model / @memo bodies)
# ---------------------------------------------------------------------------
def section_wire(z, half_len, half_wid, flat_x=MID_FLAT_X, inset=0.0):
    """Build a G1-continuous 6-edge closed anticlockwise horizontal wire at height Z (+Z normal).

    Edge topology is strictly invariant across all Z stations and inset offsets:
      0: -Y straight flank  (-fx, -w) -> (+fx, -w)
      1: +X/-Y nose Bezier  (+fx, -w) -> (+L, 0)
      2: +X/+Y nose Bezier  (+L, 0)   -> (+fx, +w)
      3: +Y straight flank  (+fx, +w) -> (-fx, +w)
      4: -X/+Y tail Bezier  (-fx, +w) -> (-L, 0)
      5: -X/-Y tail Bezier  (-L, 0)   -> (-fx, -w)
    """
    import build123d as bd

    L = half_len - inset
    w = half_wid - inset
    fx = min(flat_x, L - 180.0)
    dx = L - fx

    e0 = bd.Line((-fx, -w, z), (fx, -w, z))
    e1 = bd.Bezier(
        (fx, -w, z),
        (fx + NOSE_KX * dx, -w, z),
        (L, -NOSE_KY * w, z),
        (L, 0.0, z),
    )
    e2 = bd.Bezier(
        (L, 0.0, z),
        (L, NOSE_KY * w, z),
        (fx + NOSE_KX * dx, w, z),
        (fx, w, z),
    )
    e3 = bd.Line((fx, w, z), (-fx, w, z))
    e4 = bd.Bezier(
        (-fx, w, z),
        (-fx - NOSE_KX * dx, w, z),
        (-L, NOSE_KY * w, z),
        (-L, 0.0, z),
    )
    e5 = bd.Bezier(
        (-L, 0.0, z),
        (-L, -NOSE_KY * w, z),
        (-fx - NOSE_KX * dx, -w, z),
        (-fx, -w, z),
    )
    return bd.Wire([e0, e1, e2, e3, e4, e5])


def master_body_solid(inset=0.0, z_top_offset=0.0, z_bot_offset=0.0):
    """Build the smooth lofted aerodynamic master solid of the Aura-20.

    `inset > 0` shrinks the profile inward; `inset < 0` expands outward.
    """
    import build123d as bd

    faces = []
    n = len(BODY_STATIONS)
    for i, (z, hl, hw) in enumerate(BODY_STATIONS):
        zz = z
        if i == 0:
            zz = z + z_bot_offset
        elif i == n - 1:
            zz = z + z_top_offset
        w = section_wire(zz, hl, hw, inset=inset)
        faces.append(bd.Face(w))
    solid = bd.loft(faces)
    return solid


def interpolate_width(z):
    """Linearly interpolate the master body half-width at height Z (in mid-section)."""
    if z <= BODY_STATIONS[0][0]:
        return BODY_STATIONS[0][2]
    if z >= BODY_STATIONS[-1][0]:
        return BODY_STATIONS[-1][2]
    for (z0, _, w0), (z1, _, w1) in zip(BODY_STATIONS[:-1], BODY_STATIONS[1:]):
        if z0 <= z <= z1:
            t = (z - z0) / (z1 - z0)
            return w0 + t * (w1 - w0)
    return BODY_STATIONS[-1][2]
