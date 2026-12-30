"""Shared engineering specifications and coordinate helpers for the SpaceX Starship Heatshield (TPS).

All dimensions are in millimetres (mm), +Z up along Starship's longitudinal axis,
and +X radially outward (windward) at barrel azimuth theta = 0.
The 9 m Starship barrel cylinder axis lies at (X = -HULL_OUTER_R, Y = 0).
"""

import math

# ---------------------------------------------------------------------------
# 1. Starship 9-Meter Barrel Hull & TPS Thermal Stackup (mm)
# ---------------------------------------------------------------------------
STARSHIP_DIAMETER = 9000.0
HULL_OUTER_R = STARSHIP_DIAMETER / 2.0  # 4500.0 mm
HULL_THICKNESS = 4.0  # 304L cryogenic stainless steel (~0.156 in)
HULL_INNER_R = HULL_OUTER_R - HULL_THICKNESS  # 4496.0 mm

ABLATIVE_THICKNESS = 2.0  # Flight 5+ secondary silicon-based ablative layer
ABLATIVE_OUTER_R = HULL_OUTER_R + ABLATIVE_THICKNESS  # 4502.0 mm

BLANKET_THICKNESS = 5.0  # Alumina-silica ceramic fiber felt thermal blanket
BLANKET_OUTER_R = ABLATIVE_OUTER_R + BLANKET_THICKNESS  # 4507.0 mm

# Nominal air/crunchwrap standoff gap between blanket top and ceramic tile backside
TILE_STANDOFF_GAP = 2.0
TILE_BACK_R = BLANKET_OUTER_R + TILE_STANDOFF_GAP  # 4509.0 mm

# ---------------------------------------------------------------------------
# 2. Hexagonal Silica-Ceramic TPS Tile ("Bestagon") Geometry (mm)
#    Orientation: flat-top / flat-bottom (horizontal flats along local X,
#    vertical columns along Starship Z axis).
# ---------------------------------------------------------------------------
TILE_FLAT_TO_FLAT = 240.0  # ~9.45 in across flat edges (along Z)
TILE_INRADIUS = TILE_FLAT_TO_FLAT / 2.0  # 120.0 mm
TILE_CIRCUMRADIUS = TILE_FLAT_TO_FLAT / math.sqrt(3.0)  # 138.564 mm (vertex radius)
TILE_POINT_TO_POINT = 2.0 * TILE_CIRCUMRADIUS  # 277.128 mm (~10.91 in)
TILE_THICKNESS = 33.0  # ~1.30 in (~1-5/16 in)
TILE_OUTER_CHAMFER = 2.5  # 45-deg windward perimeter bevel
TILE_CORNER_FILLET = 3.5  # Hex vertex rounding to prevent ceramic chipping

TILE_GAP = 3.6  # Cold-state thermal expansion seam between adjacent tiles
TILE_PITCH_Z = TILE_FLAT_TO_FLAT + TILE_GAP  # 243.6 mm axial column pitch
# Circumferential arc pitch includes +0.60 mm convex barrel chord allowance
TILE_PITCH_ARC = (TILE_PITCH_Z * math.sqrt(3.0) / 2.0) + 0.60  # ~211.564 mm
TILE_COL_DTHETA = TILE_PITCH_ARC / TILE_BACK_R  # ~0.04692 rad (~2.688 deg)

# Backside lightweighting waffle geometry
TILE_RIM_WALL = 12.0
TILE_RIB_WIDTH = 8.0
TILE_POCKET_DEPTH = 17.0  # Leaves 16.0 mm solid silica thermal barrier
TILE_HUB_DIA = 34.0
TILE_HUB_DIMPLE_DIA = 14.0
TILE_HUB_DIMPLE_DEPTH = 4.0

# ---------------------------------------------------------------------------
# 3. 3-Point Mechanical Pin-and-Clip Attachment System (mm)
# ---------------------------------------------------------------------------
PIN_CIRCLE_R = 64.0
# Full hex tile: 3 equilateral pins at 90, 210, 330 deg in tile local XY
FULL_TILE_PINS = (
    (0.0, PIN_CIRCLE_R),
    (-PIN_CIRCLE_R * math.sqrt(3.0) / 2.0, -PIN_CIRCLE_R / 2.0),
    (PIN_CIRCLE_R * math.sqrt(3.0) / 2.0, -PIN_CIRCLE_R / 2.0),
)
# Half-hex leeward boundary tile (x >= 0): 2 symmetric pins
HALF_TILE_PINS = (
    (48.0, 54.0),
    (48.0, -54.0),
)

BOSS_DIA = 40.0
SOCKET_SQ_WIDTH = 26.0
SOCKET_SQ_RADIUS = 3.5
SOCKET_SQ_DEPTH = 3.5
SOCKET_BORE_DIA = 18.0
SOCKET_BORE_DEPTH = 21.0

# Capacitor-discharge welded mounting stud
STUD_FLANGE_DIA = 14.0
STUD_FLANGE_H = 1.6
STUD_SHANK_DIA = 6.0
STUD_GROOVE_DIA = 4.4
STUD_HEIGHT = 26.5  # From weld base to bullet tip
# Primary snap-lock groove axial band (from stud weld base)
STUD_LOCK_Z0 = 18.5
STUD_LOCK_Z1 = 21.8

# Ceramic thermal isolation collar around stud inside blanket cutout
COLLAR_OD = 15.6
COLLAR_LIP_OD = 16.2
COLLAR_ID = 6.4
COLLAR_Z0 = 1.70  # 0.10 mm clearance above 1.6 mm stud flange
COLLAR_Z1 = 7.00  # 2.0 mm below tile backside (at R = 4509)

# Clearance holes in ablative layer & thermal blanket around each stud
LAYER_STUD_HOLE_DIA = 17.2  # 0.5 mm radial clearance to collar lip

# Crunchwrap folded ceramic fiber felt perimeter gap seal
CRUNCHWRAP_INNER_CLEARANCE = 0.20
CRUNCHWRAP_WALL = 1.15
CRUNCHWRAP_BEAD_EXTRA = 0.18
CRUNCHWRAP_UNDER_Z0 = -1.55
CRUNCHWRAP_UNDER_Z1 = -0.20
CRUNCHWRAP_UNDER_LAP = 11.0
CRUNCHWRAP_TOP_Z = 24.5  # Recessed 8.5 mm below windward OML so black RCG edges dominate

# ---------------------------------------------------------------------------
# 4. Pure-Math Cylindrical Coordinate Helpers
# ---------------------------------------------------------------------------
def cyl_point(r: float, theta: float, z: float) -> tuple[float, float, float]:
    """World (X, Y, Z) point on the Starship barrel cylinder centered at (-HULL_OUTER_R, 0)."""
    return (-HULL_OUTER_R + r * math.cos(theta), r * math.sin(theta), z)


def stud_seat_z_offset(px: float, flange_r: float = STUD_FLANGE_DIA / 2.0) -> float:
    """Axial offset (<= 0) so a stud parallel to the tile center normal seats tangentially on HULL_OUTER_R.

    At local circumferential offset `px`, the closest edge of the circular weld flange to the
    tile meridian touches the convex cylinder first; seating the flange base at that height
    guarantees exact tangent contact with zero penetration into the steel skin.
    """
    x_closest = max(0.0, abs(px) - flange_r)
    r_surface = math.sqrt(HULL_OUTER_R * HULL_OUTER_R - x_closest * x_closest)
    return r_surface - HULL_OUTER_R


def tile_frame_plane(bd, r: float, theta: float, z: float):
    """Right-handed build123d Plane on the barrel cylinder at (r, theta, z).

    Local +X: circumferential tangent (+theta)
    Local +Y: axial (+Z along Starship)
    Local +Z: radially outward normal (windward, toward plasma)
    """
    origin = cyl_point(r, theta, z)
    x_dir = (-math.sin(theta), math.cos(theta), 0.0)
    z_dir = (math.cos(theta), math.sin(theta), 0.0)
    return bd.Plane(origin=origin, x_dir=x_dir, z_dir=z_dir)


def tile_frame_location(bd, r: float, theta: float, z: float):
    """build123d Location mapping a tile's local XY frame onto the curved barrel at (r, theta, z)."""
    return bd.Location(tile_frame_plane(bd, r, theta, z))


def make_cyl_sector(bd, r_in: float, r_out: float, theta_min: float, theta_max: float, z_min: float, z_max: float):
    """Analytic cylindrical shell sector centered on Starship's axis (-HULL_OUTER_R, 0).

    Revolves directly around the world barrel axis so the resulting solid carries an
    identity Location and exact analytic Geom_CylindricalSurface faces.
    """
    arc_deg = math.degrees(theta_max - theta_min)
    r_mid = 0.5 * (r_in + r_out)
    radial_t = r_out - r_in
    z_mid = 0.5 * (z_min + z_max)
    height = z_max - z_min

    # Meridional plane at theta_min: local +X radial outward, local +Y world +Z
    plane = bd.Plane(
        origin=cyl_point(r_mid, theta_min, z_mid),
        x_dir=(math.cos(theta_min), math.sin(theta_min), 0.0),
        z_dir=(math.sin(theta_min), -math.cos(theta_min), 0.0),
    )
    rect = plane * bd.Rectangle(radial_t, height).face()
    barrel_axis = bd.Axis((-HULL_OUTER_R, 0.0, 0.0), (0.0, 0.0, 1.0))
    return bd.revolve(rect, axis=barrel_axis, revolution_arc=arc_deg).solid()


# ---------------------------------------------------------------------------
# 5. Material Factories (called inside model bodies so kernel/materials stay lazy)
# ---------------------------------------------------------------------------
def mat_silica_ceramic():
    """Low-density white porous silica-ceramic TPS tile core (~400 kg/m^3)."""
    from bd_materials import FinishedMaterial, metals
    from cad.build123d import materials

    base = materials.ceramic("white")
    return FinishedMaterial(
        metals.with_density(base.material, 400.0),
        pbr=base.pbr.override(color="#ebe5d8", roughness=0.88, metalness=0.0),
    )


def mat_rcg_black():
    """Reaction-Cured Glass (RCG) high-emissivity black ceramic windward coating."""
    from bd_materials import FinishedMaterial, metals
    from cad.build123d import materials

    base = materials.ceramic("white")
    return FinishedMaterial(
        metals.with_density(base.material, 400.0),
        pbr=base.pbr.override(color="#1d2025", roughness=0.60, metalness=0.06),
    )


def mat_stainless_304l():
    """Cryogenic 304L brushed stainless steel Starship hull skin & structure."""
    from bd_materials import metals
    from cad.build123d import materials

    return materials.brushed(metals.stainless())


def mat_inconel_stud():
    """High-temperature Inconel / 316L stainless steel mounting stud."""
    from bd_materials import metals

    m = metals.stainless()
    m.pbr = m.pbr.override(color="#c4c7cc", metalness=0.95, roughness=0.28)
    return m


def mat_spring_clip():
    """Inconel 718 / 301 spring-steel retainer clip socket insert."""
    from bd_materials import metals

    m = metals.spring_steel()
    m.pbr = m.pbr.override(color="#9fa6b0", metalness=0.92, roughness=0.32)
    return m


def mat_rtv_silicone():
    """High-temperature red-amber RTV silicone ceramic-bonding potting compound."""
    from bd_materials import FinishedMaterial, metals, plastics

    base = plastics.rubber()
    return FinishedMaterial(
        metals.with_density(base.material, 1350.0),
        pbr=base.pbr.override(color="#a63d24", roughness=0.58, metalness=0.0),
    )


def mat_ablative_layer():
    """Flight 5+ secondary silicon-based ablative under-layer."""
    from bd_materials import FinishedMaterial, metals, plastics

    base = plastics.rubber()
    return FinishedMaterial(
        metals.with_density(base.material, 1250.0),
        pbr=base.pbr.override(color="#6d352a", roughness=0.84, metalness=0.0),
    )


def mat_ceramic_felt():
    """Alumina-silica ceramic fiber thermal blanket / crunchwrap felt (~160 kg/m^3)."""
    from bd_materials import FinishedMaterial, metals
    from cad.build123d import materials

    base = materials.ceramic("white")
    return FinishedMaterial(
        metals.with_density(base.material, 160.0),
        pbr=base.pbr.override(color="#dfd8c8", roughness=0.94, metalness=0.0),
    )


def mat_alumina_collar():
    """Dense sintered alumina ceramic thermal isolation collar."""
    from bd_materials import FinishedMaterial, metals
    from cad.build123d import materials

    base = materials.ceramic("tan")
    return FinishedMaterial(
        metals.with_density(base.material, 3850.0),
        pbr=base.pbr.override(color="#d6cbb5", roughness=0.48, metalness=0.0),
    )
