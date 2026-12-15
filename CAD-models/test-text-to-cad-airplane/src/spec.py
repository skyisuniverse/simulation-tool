"""Master parametric specification, airfoil math, and material palette for the Aether EV-4 electric airplane.

Coordinate convention (mm, right-handed, +Z up):
  +X : Forward (nose tip at +3600 mm, tailcone tip at -4800 mm)
  +Y : Port / Left wing (wingspan 11,700 mm: Y = -5850 to +5850 mm)
  +Z : Up (ground plane at Z = 0; tires rest on Z = 0 when gear is deployed)
"""

import math

# ---------------------------------------------------------------------------
# Master aircraft dimensions (mm)
# ---------------------------------------------------------------------------
FUSELAGE_NOSE_X = 3600.0
FUSELAGE_TAIL_X = -4800.0
FUSELAGE_LENGTH = FUSELAGE_NOSE_X - FUSELAGE_TAIL_X  # 8400 mm

# Wing parameters
WING_HALF_SPAN = 5350.0        # Main wing span to winglet root
WINGLET_SPAN_ADD = 500.0       # Extra span from canted winglet -> 11,700 mm total span
WINGLET_HEIGHT = 680.0
WING_DIHEDRAL_DEG = 4.6

# Main wing stations: (y, x_le, chord, z_center, twist_deg, thickness_ratio, camber)
WING_STATIONS = (
    (0.0,    620.0, 1440.0,  860.0,  1.0, 0.150, 0.020),
    (660.0,  580.0, 1380.0,  912.0,  0.9, 0.145, 0.020),
    (2150.0, 380.0, 1140.0, 1032.0,  0.2, 0.135, 0.018),
    (3850.0, 120.0,  880.0, 1170.0, -0.7, 0.125, 0.016),
    (5350.0,-140.0,  600.0, 1290.0, -1.5, 0.115, 0.014),
)

# Control surface span ranges (positive Y; mirrored for starboard)
FLAP_Y_IN = 820.0
FLAP_Y_OUT = 1820.0
FLAP_CHORD_FRAC = 0.25

AILERON_Y_IN = 3350.0
AILERON_Y_OUT = 5150.0
AILERON_CHORD_FRAC = 0.24

# Electric propulsion nacelles & 5-blade scimitar propellers
NACELLE_Y = 2150.0
NACELLE_Z = 1055.0
NACELLE_FRONT_X = 1070.0       # Nacelle nose ring / spinner base plane
NACELLE_AFT_X = -680.0         # Tapered teardrop tail behind wing
NACELLE_MAX_R = 168.0
SPINNER_LEN = 330.0            # Spinner tip at X = 1400 mm
SPINNER_BASE_R = 122.0
PROP_HUB_X = 1185.0
PROP_RADIUS = 780.0            # 1560 mm diameter, 275 mm ground clearance
PROP_BLADE_COUNT = 5

# Swept High T-Tail Empennage
VTAIL_ROOT_X_LE = -3180.0
VTAIL_ROOT_CHORD = 1580.0
VTAIL_ROOT_Z = 1380.0
VTAIL_TIP_X_LE = -4620.0
VTAIL_TIP_CHORD = 860.0
VTAIL_TIP_Z = 2960.0

HTAIL_Z = 2955.0
HTAIL_HALF_SPAN = 1720.0
HTAIL_ROOT_X_LE = -4540.0
HTAIL_ROOT_CHORD = 780.0
HTAIL_TIP_X_LE = -4960.0
HTAIL_TIP_CHORD = 410.0
HTAIL_ANHEDRAL_DEG = -2.0

# Retractable Tricycle Landing Gear (tires rest on Z = 0 when deployed)
NOSE_GEAR_X = 2480.0
NOSE_GEAR_PIVOT_X = 2520.0
NOSE_GEAR_PIVOT_Z = 910.0
NOSE_TIRE_R = 185.0
NOSE_TIRE_W = 118.0

MAIN_GEAR_X = -220.0
MAIN_GEAR_Y = 1380.0
MAIN_GEAR_PIVOT_Z = 910.0
MAIN_TIRE_R = 220.0
MAIN_TIRE_W = 136.0

# Structural underfloor EV Battery Pack
BATTERY_X_FRONT = 1150.0
BATTERY_X_AFT = -820.0
BATTERY_HALF_W = 410.0
BATTERY_Z_BOT = 695.0
BATTERY_Z_TOP = 845.0

# Cabin & Canopy
CANOPY_X_FRONT = 1760.0
CANOPY_X_AFT = -1020.0
CABIN_FLOOR_Z = 875.0

# ---------------------------------------------------------------------------
# Fuselage parametric control stations (smoothly interpolated via monotone cubic
# Hermite so evenly spaced loft stations have zero spline overshoot/ringing).
# Each tuple: (x, half_w, z_top, z_bot, z_mid_bias, n_top, n_bot)
# ---------------------------------------------------------------------------
FUSELAGE_STATIONS = (
    # Nose tip cap transition (revolved dome extends from 3520 to 3600)
    (3520.0,  118.0, 1135.0,  945.0,   0.0, 2.00, 2.00),
    (3300.0,  265.0, 1235.0,  855.0,  -6.0, 2.08, 2.08),
    (2920.0,  430.0, 1365.0,  765.0, -12.0, 2.18, 2.20),
    (2420.0,  565.0, 1475.0,  695.0, -18.0, 2.26, 2.32),
    (1860.0,  655.0, 1580.0,  660.0, -24.0, 2.24, 2.44),
    # Raked panoramic windshield rise into cabin crown
    (1380.0,  695.0, 1795.0,  650.0, -30.0, 2.14, 2.55),
    ( 820.0,  710.0, 1945.0,  648.0, -35.0, 2.08, 2.60),
    ( 180.0,  700.0, 1945.0,  654.0, -35.0, 2.08, 2.60),
    (-480.0,  655.0, 1880.0,  676.0, -28.0, 2.14, 2.50),
    (-1150.0, 565.0, 1775.0,  730.0, -18.0, 2.18, 2.34),
    # Sculpted laminar tailcone tapering cleanly into vertical fin
    (-1950.0, 425.0, 1660.0,  835.0,  -8.0, 2.18, 2.20),
    (-2850.0, 275.0, 1560.0,  980.0,   0.0, 2.12, 2.14),
    (-3780.0, 155.0, 1485.0, 1135.0,   0.0, 2.06, 2.08),
    (-4500.0,  82.0, 1435.0, 1255.0,   0.0, 2.00, 2.00),
    (-4760.0,  46.0, 1408.0, 1316.0,   0.0, 2.00, 2.00),
)

# Two-tone athletic chine line (z height vs x) separating Pearl White upper
# composite skin from Stealth Carbon belly & tailcone accent stripe
CHINE_CONTROL_PTS = (
    ( 3600.0, 1020.0),
    ( 2800.0,  980.0),
    ( 1800.0,  965.0),
    (  800.0,  995.0),
    ( -400.0, 1055.0),
    (-1800.0, 1165.0),
    (-3300.0, 1275.0),
    (-4800.0, 1365.0),
)


def lerp(a: float, b: float, t: float) -> float:
    return a + (b - a) * t


def _monotone_cubic_eval(xs: list[float], ys: list[float], x: float) -> float:
    """Fritsch-Carlson monotone piecewise cubic Hermite interpolation (expects xs increasing)."""
    n = len(xs)
    if x <= xs[0]:
        return ys[0]
    if x >= xs[-1]:
        return ys[-1]

    # Slopes of secants
    h = [xs[i + 1] - xs[i] for i in range(n - 1)]
    d = [(ys[i + 1] - ys[i]) / h[i] for i in range(n - 1)]

    # Tangents
    m = [0.0] * n
    m[0] = d[0]
    m[-1] = d[-1]
    for i in range(1, n - 1):
        if d[i - 1] * d[i] <= 0.0:
            m[i] = 0.0
        else:
            w1 = 2.0 * h[i] + h[i - 1]
            w2 = h[i] + 2.0 * h[i - 1]
            m[i] = (w1 + w2) / (w1 / d[i - 1] + w2 / d[i])

    # Find interval
    idx = 0
    for i in range(n - 1):
        if xs[i] <= x <= xs[i + 1]:
            idx = i
            break

    hi = h[idx]
    t = (x - xs[idx]) / hi
    t2 = t * t
    t3 = t2 * t
    h00 = 2.0 * t3 - 3.0 * t2 + 1.0
    h10 = t3 - 2.0 * t2 + t
    h01 = -2.0 * t3 + 3.0 * t2
    h11 = t3 - t2
    return h00 * ys[idx] + h10 * hi * m[idx] + h01 * ys[idx + 1] + h11 * hi * m[idx + 1]


def interp_fuselage(x: float) -> tuple[float, float, float, float, float, float]:
    """Smooth monotone-cubic evaluation of (half_w, z_top, z_bot, z_mid_bias, n_top, n_bot) at x."""
    # Reverse stations so x is strictly increasing
    rev = list(reversed(FUSELAGE_STATIONS))
    xs = [row[0] for row in rev]
    return tuple(_monotone_cubic_eval(xs, [row[k] for row in rev], x) for k in range(1, 7))


def chine_z_at(x: float) -> float:
    """Smooth athletic two-tone chine split elevation Z at longitudinal position x."""
    rev = list(reversed(CHINE_CONTROL_PTS))
    xs = [row[0] for row in rev]
    zs = [row[1] for row in rev]
    return _monotone_cubic_eval(xs, zs, x)


def superellipse_points_yz(
    half_w: float,
    z_top: float,
    z_bot: float,
    z_mid_bias: float = 0.0,
    n_top: float = 2.15,
    n_bot: float = 2.35,
    num_pts: int = 48,
    inset: float = 0.0,
) -> list[tuple[float, float]]:
    """Return closed-loop-ready (y, z) points around a fuselage cross-section (CCW in YZ plane)."""
    hw = max(8.0, half_w - inset)
    zt = z_top - inset
    zb = z_bot + inset
    z_mid = 0.5 * (zt + zb) + z_mid_bias
    h_top = max(8.0, zt - z_mid)
    h_bot = max(8.0, z_mid - zb)

    pts: list[tuple[float, float]] = []
    for i in range(num_pts):
        theta = 2.0 * math.pi * i / num_pts
        c = math.cos(theta)
        s = math.sin(theta)
        n = n_top if s >= 0.0 else n_bot
        h = h_top if s >= 0.0 else h_bot
        exp = 2.0 / n
        y = math.copysign(abs(c) ** exp, c) * hw
        z = z_mid + math.copysign(abs(s) ** exp, s) * h
        pts.append((y, z))
    return pts


def wing_params_at_y(y_abs: float) -> tuple[float, float, float, float, float, float]:
    """Interpolate (x_le, chord, z_center, twist_deg, thickness_ratio, camber) at spanwise |y|."""
    pts = WING_STATIONS
    if y_abs <= pts[0][0]:
        return pts[0][1:]
    if y_abs >= pts[-1][0]:
        return pts[-1][1:]
    for i in range(len(pts) - 1):
        y0 = pts[i][0]
        y1 = pts[i + 1][0]
        if y0 <= y_abs <= y1:
            t = (y_abs - y0) / (y1 - y0)
            return tuple(lerp(pts[i][k], pts[i + 1][k], t) for k in range(1, 7))
    return pts[-1][1:]


def naca_airfoil_xz(
    x_le: float,
    chord: float,
    z_center: float,
    twist_deg: float = 0.0,
    thickness: float = 0.13,
    camber: float = 0.018,
    camber_pos: float = 0.40,
    n_side: int = 24,
    te_thickness_frac: float = 0.004,
) -> list[tuple[float, float]]:
    """Return smooth NACA 4-digit airfoil points in (X, Z) with +X leading edge, -X trailing edge.

    Points run from trailing edge upper -> leading edge -> trailing edge lower, forming a crisp
    slightly blunted trailing edge suitable for clean OCCT B-spline lofting.
    """
    p = camber_pos
    m = camber
    t = thickness
    rad = math.radians(twist_deg)
    cos_a = math.cos(rad)
    sin_a = math.sin(rad)
    # Pivot twist around quarter-chord
    xc_piv = 0.25

    def eval_profile(s: float) -> tuple[float, float, float, float]:
        # s in [0, 1] from LE (0) to TE (1)
        # Modified trailing-edge coefficient for finite non-zero thickness
        yt = 5.0 * t * (
            0.2969 * math.sqrt(max(s, 0.0))
            - 0.1260 * s
            - 0.3516 * s * s
            + 0.2843 * s ** 3
            - (0.1015 - te_thickness_frac / (5.0 * max(t, 0.02))) * s ** 4
        )
        if m == 0.0 or p <= 0.0:
            yc = 0.0
            dyc = 0.0
        elif s < p:
            yc = (m / (p * p)) * (2.0 * p * s - s * s)
            dyc = (2.0 * m / (p * p)) * (p - s)
        else:
            yc = (m / ((1.0 - p) ** 2)) * ((1.0 - 2.0 * p) + 2.0 * p * s - s * s)
            dyc = (2.0 * m / ((1.0 - p) ** 2)) * (p - s)
        ang = math.atan(dyc)
        return yc, yt, math.sin(ang), math.cos(ang)

    upper: list[tuple[float, float]] = []
    lower: list[tuple[float, float]] = []

    for i in range(n_side + 1):
        # Cosine spacing concentrates points near leading and trailing edges
        beta = math.pi * i / n_side
        s = 0.5 * (1.0 - math.cos(beta))
        yc, yt, sa, ca = eval_profile(s)
        xu = s - yt * sa
        zu = yc + yt * ca
        xl = s + yt * sa
        zl = yc - yt * ca
        upper.append((xu, zu))
        lower.append((xl, zl))

    # Order: TE upper -> LE -> TE lower (avoiding duplicate LE point)
    raw = list(reversed(upper)) + lower[1:]

    # Convert from local chord (s=0 at LE, s=1 at TE) into world (X, Z) where +X is forward
    out: list[tuple[float, float]] = []
    for sx, sz in raw:
        # Local vector from quarter chord in world-like orientation (+dx forward, +dz up)
        dx = (xc_piv - sx) * chord
        dz = sz * chord
        # Positive twist_deg pitches nose UP (+dx rotates toward +dz)
        rx = dx * cos_a - dz * sin_a
        rz = dx * sin_a + dz * cos_a
        wx = x_le - xc_piv * chord + rx
        wz = z_center + rz
        out.append((wx, wz))
    return out


# ---------------------------------------------------------------------------
# Color & Material Palette (factories called inside @model bodies so bd_materials
# / kernel loads lazily in the server worker)
# ---------------------------------------------------------------------------
PALETTE = {
    "pearl_white": "#E3E8EE",      # Primary composite airframe (cool metallic pearl)
    "carbon_dark": "#232830",      # Lower belly fairing, propeller blades, window frames
    "carbon_mid":  "#343B46",      # Trim panels, intake grilles, interior dash
    "titanium":    "#AEB6C2",      # Leading-edge strips, struts, wheel rims
    "cyan_accent": "#00B8D9",      # Signature EV trim stripe, charging ring, brake calipers
    "glass_tint":  "#5A7690",      # Smoked aero canopy glass
    "leather_tan": "#D7CEBF",      # Luxury cabin seats
    "seat_slate":  "#3A424E",      # Seat bolsters & cabin carpet
    "battery_alu": "#3E5D7C",      # Anodized structural battery pack casing
    "hv_orange":   "#FF6A00",      # High-voltage EV busbars & conduits
    "tire_rubber": "#1C1F24",      # Matte aircraft tires
    "nav_red":     "#E52020",      # Port navigation LED
    "nav_green":   "#00C853",      # Starboard navigation LED
    "nav_white":   "#F8FAFC",      # Landing light / strobe
    "screen_glow": "#0D3B49",      # Avionics glass cockpit display
}


def mat_airframe_white():
    from bd_materials import plastics
    m = plastics.cfrp()
    m.pbr = m.pbr.override(
        metalness=0.08,
        roughness=0.18,
        clearcoat=0.90,
        clearcoat_roughness=0.06,
    )
    return m, PALETTE["pearl_white"]


def mat_carbon_dark():
    from bd_materials import plastics
    m = plastics.cfrp()
    m.pbr = m.pbr.override(
        metalness=0.12,
        roughness=0.32,
        clearcoat=0.45,
        clearcoat_roughness=0.15,
    )
    return m, PALETTE["carbon_dark"]


def mat_carbon_matte():
    from bd_materials import plastics
    m = plastics.cfrp()
    m.pbr = m.pbr.override(
        metalness=0.08,
        roughness=0.42,
        clearcoat=0.15,
    )
    return m, PALETTE["carbon_mid"]


def mat_titanium():
    from bd_materials import metals
    m = metals.titanium()
    m.pbr = m.pbr.override(metalness=0.92, roughness=0.22)
    return m, PALETTE["titanium"]


def mat_aluminum_machined():
    from bd_materials import metals
    m = metals.aluminum()
    m.pbr = m.pbr.override(metalness=0.94, roughness=0.18)
    return m, "#C5CCD6"


def mat_cyan_accent():
    from bd_materials import metals
    m = metals.aluminum()
    m.pbr = m.pbr.override(
        metalness=0.55,
        roughness=0.16,
        clearcoat=0.95,
        clearcoat_roughness=0.05,
        emissive="#007A96",
        emissive_intensity=0.35,
    )
    return m, PALETTE["cyan_accent"]


def mat_canopy_glass():
    from bd_materials import glass
    m = glass.soda_lime()
    m.pbr = m.pbr.override(
        metalness=0.0,
        roughness=0.05,
        ior=1.52,
        transmission=0.92,
        clearcoat=1.0,
        clearcoat_roughness=0.04,
    )
    return m, PALETTE["glass_tint"]


def mat_leather():
    from bd_materials import textile
    m = textile.leather()
    m.pbr = m.pbr.override(metalness=0.0, roughness=0.68)
    return m, PALETTE["leather_tan"]


def mat_seat_slate():
    from bd_materials import textile
    m = textile.woven()
    m.pbr = m.pbr.override(metalness=0.0, roughness=0.78)
    return m, PALETTE["seat_slate"]


def mat_battery():
    from bd_materials import metals
    m = metals.aluminum()
    m.pbr = m.pbr.override(metalness=0.75, roughness=0.32)
    return m, PALETTE["battery_alu"]


def mat_hv_orange():
    from bd_materials import plastics
    m = plastics.tpu()
    m.pbr = m.pbr.override(metalness=0.0, roughness=0.38)
    return m, PALETTE["hv_orange"]


def mat_tire():
    from bd_materials import plastics
    m = plastics.rubber()
    m.pbr = m.pbr.override(metalness=0.0, roughness=0.82)
    return m, PALETTE["tire_rubber"]


def mat_led(color_key: str):
    from bd_materials import glass
    hex_col = PALETTE[color_key]
    m = glass.borosilicate()
    m.pbr = m.pbr.override(
        metalness=0.0,
        roughness=0.08,
        transmission=0.75,
        emissive=hex_col,
        emissive_intensity=1.2,
    )
    return m, hex_col


def mat_avionics_screen():
    from bd_materials import glass
    m = glass.soda_lime()
    m.pbr = m.pbr.override(
        metalness=0.1,
        roughness=0.08,
        emissive="#0A4E63",
        emissive_intensity=0.8,
    )
    return m, PALETTE["screen_glow"]


def apply_finish(shape, material_factory, label: str | None = None):
    """Assign material, color, and optional label in the right order (material first, then color)."""
    mat, col = material_factory()
    shape.material = mat
    shape.color = col
    if label is not None:
        shape.label = label
    return shape
