"""SpaceX Starship Hexagonal Silica-Ceramic Heatshield Tile and Integrated Sub-Components.

Models:
- hex_tile: Standard 240 mm flat-to-flat x 33 mm thick silica-ceramic tile with black RCG
  high-emissivity windward/perimeter coating, raw white waffle-pocketed backside, 3 pin socket
  pockets, and central alignment dimple.
- half_hex_tile: Leeward-boundary half-hex edge tile creating the straight vertical transition
  seam between the 180-deg windward heatshield and bare 304L stainless steel leeward hull.
- retainer_socket: Inconel / 301 spring-steel 4-finger retention collet socket with high-temp
  red-amber RTV silicone potting collar.
- crunchwrap_seal / half_crunchwrap_seal: Folded alumina-silica ceramic fiber felt perimeter
  edge wrap ("crunchwrap") with underside lip and mid-height labyrinth plasma choke rib.
- tile_assembly / half_tile_assembly: Complete ready-to-install tile sub-assemblies.
"""

import math

import build123d as bd
from cad import model
from cad.build123d import paint

import spec

# Tunable top-level parameters for live exploration in the CAD viewer
TILE_FLAT_TO_FLAT = model.param("tile_flat_to_flat", 240.0, min=180.0, max=300.0, unit="mm")
TILE_THICKNESS = model.param("tile_thickness", 33.0, min=24.0, max=48.0, unit="mm")
POCKET_DEPTH = model.param("waffle_pocket_depth", 17.0, min=8.0, max=22.0, unit="mm")


def _hex_points(flat_to_flat: float) -> list[tuple[float, float]]:
    """CCW vertices of a flat-top/flat-bottom regular hexagon centered at (0, 0)."""
    r_circ = flat_to_flat / math.sqrt(3.0)
    return [
        (r_circ * math.cos(math.radians(60.0 * k)), r_circ * math.sin(math.radians(60.0 * k)))
        for k in range(6)
    ]


def _make_hex_face(flat_to_flat: float, corner_fillet: float = 0.0, half_x_positive: bool = False):
    """Create a 2D flat-top hex (or x >= 0 half-hex) face on XY with optional vertex fillets."""
    if not half_x_positive:
        pts = _hex_points(flat_to_flat)
    else:
        r_circ = flat_to_flat / math.sqrt(3.0)
        h_flat = flat_to_flat / 2.0
        pts = [
            (0.0, -h_flat),
            (r_circ / 2.0, -h_flat),
            (r_circ, 0.0),
            (r_circ / 2.0, h_flat),
            (0.0, h_flat),
        ]
    face = bd.Face(bd.Wire.make_polygon([bd.Vector(x, y, 0.0) for x, y in pts], close=True))
    if corner_fillet > 0.0:
        face = bd.fillet(face.vertices(), corner_fillet)
    return face


def _make_rounded_square_face(width: float, corner_r: float):
    """Centered 2D rounded square face on XY."""
    f = bd.Rectangle(width, width).face()
    if corner_r > 0.0:
        f = bd.fillet(f.vertices(), corner_r)
    return f


def _make_chamfered_tile_blank(flat_to_flat: float, thickness: float, half_x_positive: bool = False):
    """Solid hex (or half-hex) tile body from Z=0 to Z=thickness with a clean windward top bevel."""
    chamf = spec.TILE_OUTER_CHAMFER
    r_fillet = spec.TILE_CORNER_FILLET
    z_split = thickness - chamf

    base_face = _make_hex_face(flat_to_flat, corner_fillet=r_fillet, half_x_positive=half_x_positive)
    main_body = bd.extrude(base_face, amount=z_split, dir=(0, 0, 1))

    # Top bevel frustum: inset by chamf on every outer edge (including x=0 on half-hex)
    if not half_x_positive:
        top_face = _make_hex_face(
            flat_to_flat - 2.0 * chamf,
            corner_fillet=max(1.0, r_fillet - chamf * 0.6),
            half_x_positive=False,
        )
    else:
        # Shrink flat_to_flat by 2*chamf and shift left edge inward by +chamf
        top_ftf = flat_to_flat - 2.0 * chamf
        r_circ = top_ftf / math.sqrt(3.0)
        h_flat = top_ftf / 2.0
        pts = [
            (chamf, -h_flat),
            (r_circ / 2.0, -h_flat),
            (r_circ, 0.0),
            (r_circ / 2.0, h_flat),
            (chamf, h_flat),
        ]
        top_face = bd.Face(bd.Wire.make_polygon([bd.Vector(x, y, 0.0) for x, y in pts], close=True))
        top_face = bd.fillet(top_face.vertices(), max(1.0, r_fillet - chamf * 0.6))

    cap_bottom = bd.Pos(0, 0, z_split) * base_face
    cap_top = bd.Pos(0, 0, thickness) * top_face
    bevel_cap = bd.loft([cap_bottom, cap_top], ruled=True)

    return (main_body + bevel_cap).solid()


def _make_full_waffle_cutout(flat_to_flat: float, pocket_depth: float):
    """Build the 2D-filleted multi-pocket waffle lightweighting solid to cut from the tile backside."""
    inner_ftf = flat_to_flat - 2.0 * spec.TILE_RIM_WALL
    inner_hex = _make_hex_face(inner_ftf, corner_fillet=3.0, half_x_positive=False)

    # Structural ribs & bosses that STAY solid (subtracted from the pocket cut region)
    keep_shapes = [bd.Circle(spec.TILE_HUB_DIA / 2.0).face()]

    # 3 mounting pin bosses
    for px, py in spec.FULL_TILE_PINS:
        keep_shapes.append(bd.Pos(px, py) * bd.Circle(spec.BOSS_DIA / 2.0).face())

    # 6 radial spokes from center out to the perimeter walls (aligned at 30, 90, 150, 210, 270, 330 deg)
    spoke_len = inner_ftf * 0.60
    for deg in (30.0, 90.0, 150.0, 210.0, 270.0, 330.0):
        spoke = bd.Rot(0, 0, deg) * bd.Pos(spoke_len / 2.0, 0) * bd.Rectangle(spoke_len, spec.TILE_RIB_WIDTH).face()
        keep_shapes.append(spoke)

    # Equilateral triangle truss connecting the 3 pin bosses
    p = spec.FULL_TILE_PINS
    for i in range(3):
        x1, y1 = p[i]
        x2, y2 = p[(i + 1) % 3]
        mx, my = (x1 + x2) / 2.0, (y1 + y2) / 2.0
        length = math.hypot(x2 - x1, y2 - y1)
        ang = math.degrees(math.atan2(y2 - y1, x2 - x1))
        bar = bd.Pos(mx, my) * bd.Rot(0, 0, ang) * bd.Rectangle(length, spec.TILE_RIB_WIDTH).face()
        keep_shapes.append(bar)

    pocket_region = inner_hex - keep_shapes
    pocket_faces = []
    for f in pocket_region.faces():
        if f.area < 40.0:
            continue
        try:
            f = bd.fillet(f.vertices(), 3.0)
        except Exception:
            pass
        pocket_faces.append(f)

    # Extrude slightly below Z=0 (-0.2) for clean boolean cut without coplanar slivers
    cutters = [
        bd.extrude(bd.Pos(0, 0, -0.2) * f, amount=pocket_depth + 0.2, dir=(0, 0, 1))
        for f in pocket_faces
    ]
    return cutters


def _make_half_waffle_cutout(flat_to_flat: float, pocket_depth: float):
    """Build lightweighting waffle pockets for the leeward half-hex edge tile."""
    inner_ftf = flat_to_flat - 2.0 * spec.TILE_RIM_WALL
    r_circ = inner_ftf / math.sqrt(3.0)
    h_flat = inner_ftf / 2.0
    x_min = spec.TILE_RIM_WALL
    pts = [
        (x_min, -h_flat),
        (r_circ / 2.0, -h_flat),
        (r_circ, 0.0),
        (r_circ / 2.0, h_flat),
        (x_min, h_flat),
    ]
    inner_face = bd.Face(bd.Wire.make_polygon([bd.Vector(x, y, 0.0) for x, y in pts], close=True))
    inner_face = bd.fillet(inner_face.vertices(), 3.0)

    keep_shapes = []
    for px, py in spec.HALF_TILE_PINS:
        keep_shapes.append(bd.Pos(px, py) * bd.Circle(spec.BOSS_DIA / 2.0).face())

    # Horizontal center rib + vertical rib connecting the 2 pin bosses + 2 diagonal ribs to right apex
    keep_shapes.append(bd.Pos(70.0, 0.0) * bd.Rectangle(140.0, spec.TILE_RIB_WIDTH).face())
    keep_shapes.append(bd.Pos(48.0, 0.0) * bd.Rectangle(spec.TILE_RIB_WIDTH, 130.0).face())
    for py in (54.0, -54.0):
        dx, dy = r_circ - 48.0, -py
        length = math.hypot(dx, dy)
        ang = math.degrees(math.atan2(dy, dx))
        rib = bd.Pos(48.0 + dx / 2.0, py / 2.0) * bd.Rot(0, 0, ang) * bd.Rectangle(length, spec.TILE_RIB_WIDTH).face()
        keep_shapes.append(rib)

    pocket_region = inner_face - keep_shapes
    cutters = []
    for f in pocket_region.faces():
        if f.area < 40.0:
            continue
        try:
            f = bd.fillet(f.vertices(), 2.5)
        except Exception:
            pass
        cutters.append(bd.extrude(bd.Pos(0, 0, -0.2) * f, amount=pocket_depth + 0.2, dir=(0, 0, 1)))
    return cutters


def _cut_pin_sockets(body, pins):
    """Cut the square RTV/flange counterbores and deep cylindrical pin socket bores from Z=0."""
    sq_face = _make_rounded_square_face(spec.SOCKET_SQ_WIDTH, spec.SOCKET_SQ_RADIUS)
    sq_cut = bd.extrude(bd.Pos(0, 0, -0.2) * sq_face, amount=spec.SOCKET_SQ_DEPTH + 0.2, dir=(0, 0, 1))
    bore_cut = bd.Pos(0, 0, -0.2) * bd.Cylinder(
        spec.SOCKET_BORE_DIA / 2.0,
        spec.SOCKET_BORE_DEPTH + 0.2,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )

    tools = []
    for px, py in pins:
        tools.append(bd.Pos(px, py, 0.0) * sq_cut)
        tools.append(bd.Pos(px, py, 0.0) * bore_cut)
    return (body - tools).solid()


def _paint_rcg_coating(tile_solid, flat_to_flat: float, thickness: float, half_x_positive: bool = False):
    """Paint black RCG high-emissivity glaze on windward face, top bevels, and outer perimeter walls."""
    r_in = flat_to_flat / 2.0 - 2.0
    z_bevel_min = thickness - spec.TILE_OUTER_CHAMFER - 0.5

    rcg_faces = []
    for f in tile_solid.faces():
        c = f.center()
        n = f.normal_at()
        # Top windward face and top chamfer bevel faces
        if c.Z > z_bevel_min and n.Z > 0.05:
            rcg_faces.append(f)
            continue
        # Outer perimeter hex vertical walls (and corner fillets)
        if abs(n.Z) < 0.05 and c.Z > 1.0:
            if half_x_positive and c.X < 1.0 and n.X < -0.5:
                rcg_faces.append(f)
                continue
            # Check outward-facing distance from center along normal
            radial_dot = c.X * n.X + c.Y * n.Y
            if radial_dot > r_in - 3.0:
                rcg_faces.append(f)
    if rcg_faces:
        paint(tile_solid, rcg_faces, spec.mat_rcg_black())
    return tile_solid


@model
def hex_tile():
    """Full-scale SpaceX Starship hexagonal silica-ceramic TPS tile (240 mm flat-to-flat x 33 mm)."""
    ftf = float(TILE_FLAT_TO_FLAT)
    thick = float(TILE_THICKNESS)
    p_depth = min(float(POCKET_DEPTH), thick - 10.0)

    body = _make_chamfered_tile_blank(ftf, thick, half_x_positive=False)

    # Cut backside lightweighting waffle pockets + central tooling alignment dimple
    waffle_cuts = _make_full_waffle_cutout(ftf, p_depth)
    dimple_cut = bd.Pos(0, 0, -0.2) * bd.Cylinder(
        spec.TILE_HUB_DIMPLE_DIA / 2.0,
        spec.TILE_HUB_DIMPLE_DEPTH + 0.2,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    body = (body - (waffle_cuts + [dimple_cut])).solid()

    # Cut 3 mounting socket pockets
    body = _cut_pin_sockets(body, spec.FULL_TILE_PINS)

    # Molded part-ID boss pad on central lower rib (authentic SpaceX molded ceramic tag)
    id_pad = (
        bd.Pos(0.0, -32.0, 0.0)
        * bd.Box(24.0, 6.0, 1.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    )
    body = (body - id_pad).solid()

    bb = body.bounding_box()
    assert abs(bb.size.Y - ftf) < 1e-3, bb.size
    assert abs(bb.size.Z - thick) < 1e-3, bb.size

    body.label = "hex_tile"
    body.material = spec.mat_silica_ceramic()
    _paint_rcg_coating(body, ftf, thick, half_x_positive=False)
    return body


@model
def half_hex_tile():
    """Leeward-boundary half-hex Starship TPS tile forming a straight vertical border seam."""
    ftf = spec.TILE_FLAT_TO_FLAT
    thick = spec.TILE_THICKNESS
    p_depth = spec.TILE_POCKET_DEPTH

    body = _make_chamfered_tile_blank(ftf, thick, half_x_positive=True)
    waffle_cuts = _make_half_waffle_cutout(ftf, p_depth)
    body = (body - waffle_cuts).solid()
    body = _cut_pin_sockets(body, spec.HALF_TILE_PINS)

    bb = body.bounding_box()
    assert abs(bb.size.Y - ftf) < 1e-3, bb.size
    assert abs(bb.min.X) < 1e-3, bb.min

    body.label = "half_hex_tile"
    body.material = spec.mat_silica_ceramic()
    _paint_rcg_coating(body, ftf, thick, half_x_positive=True)
    return body


def _make_retainer_clip_solid():
    """Inconel/spring-steel square-flanged socket housing with 4 cantilevered locking fingers."""
    # Square mounting flange (Z = 0.35 .. 1.85 mm) with 4 corner RTV bleed holes
    flange_face = _make_rounded_square_face(24.6, 3.0)
    flange = bd.extrude(bd.Pos(0, 0, 0.35) * flange_face, amount=1.50, dir=(0, 0, 1))

    # Cylindrical housing cup (OD 17.4, ID 14.4, Z = 1.85 .. 20.6, closed cap 19.4..20.6)
    cup_outer = bd.Pos(0, 0, 0.35) * bd.Cylinder(
        8.7, 20.25, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    housing = (flange + cup_outer).solid()

    # Hollow inner cavity with flared pin entry mouth at Z = 0.35..3.0
    cavity_pts = [
        (0.0, 0.1),
        (6.4, 0.1),  # Wide flared entry cone
        (5.6, 1.85),
        (7.2, 2.8),  # Internal chamber wall (ID 14.4 mm)
        (7.2, 19.4),  # Ceiling leaves 1.2 mm top cap thickness
        (0.0, 19.4),
    ]
    with bd.BuildPart() as cav:
        with bd.BuildSketch(bd.Plane.XZ):
            with bd.BuildLine():
                bd.Polyline(*cavity_pts, close=True)
            bd.make_face()
        bd.revolve(axis=bd.Axis.Z)

    bleed_holes = [
        bd.Pos(sx * 9.2, sy * 9.2, 0.1)
        * bd.Cylinder(1.3, 2.2, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
        for sx in (-1.0, 1.0)
        for sy in (-1.0, 1.0)
    ]
    housing = (housing - ([cav.part.solid()] + bleed_holes)).solid()

    # 4 cantilevered spring retention fingers sweeping inward from Z=3.0 to locking detent at Z=10.3..11.6
    # Detent inner radius = 2.45 mm (ID 4.90 mm -> 0.25 mm radial float clearance around 4.4 mm stud groove)
    finger_pts = [
        (7.35, 2.8),
        (7.35, 4.4),
        (3.55, 10.1),
        (3.55, 11.8),
        (4.85, 13.6),
        (3.95, 13.9),
        (2.45, 11.6),  # Upper detent nose (clears stud shoulder at Z >= 12.25)
        (2.45, 10.3),  # Lower detent nose (clears lower groove wall at Z <= 9.50)
        (6.15, 4.2),
        (6.15, 2.8),
    ]
    with bd.BuildPart() as finger_proto:
        with bd.BuildSketch(bd.Plane.XZ):
            with bd.BuildLine():
                bd.Polyline(*finger_pts, close=True)
            bd.make_face()
        bd.revolve(axis=bd.Axis.Z, revolution_arc=44.0)

    finger_solid = bd.Rot(0, 0, -22.0) * finger_proto.part.solid()
    fingers = [bd.Rot(0, 0, 90.0 * k) * finger_solid for k in range(4)]

    clip = housing
    for f in fingers:
        clip = clip + f
    clip = clip.solid()
    clip.label = "retainer_clip"
    clip.material = spec.mat_spring_clip()
    return clip


def _make_rtv_collar_solid():
    """High-temperature red-amber RTV silicone bedding collar seated behind the clip flange."""
    outer = _make_rounded_square_face(25.4, 3.2)
    inner = bd.Circle(9.0).face()  # ID 18.0 mm clears 17.4 mm OD clip barrel by 0.3 mm
    ring_face = outer - inner
    rtv = bd.extrude(bd.Pos(0, 0, 1.95) * ring_face, amount=1.40, dir=(0, 0, 1)).solid()
    rtv.label = "rtv_potting_collar"
    rtv.material = spec.mat_rtv_silicone()
    return rtv


@model
def retainer_socket():
    """Complete metallic spring-clip retainer socket + high-temp RTV silicone bedding collar."""
    clip = _make_retainer_clip_solid()
    rtv = _make_rtv_collar_solid()
    return bd.Compound(children=[clip, rtv], label="retainer_socket")


def _make_crunchwrap_solid(flat_to_flat: float, half_x_positive: bool = False):
    """Folded ceramic-fiber felt perimeter edge seal ("crunchwrap") with underside lip & labyrinth rib."""
    clr = spec.CRUNCHWRAP_INNER_CLEARANCE  # 0.20
    wall = spec.CRUNCHWRAP_WALL  # 1.15
    bead = spec.CRUNCHWRAP_BEAD_EXTRA  # 0.18
    z_bot = spec.CRUNCHWRAP_UNDER_Z0  # -1.55
    z_under_top = spec.CRUNCHWRAP_UNDER_Z1  # -0.20
    z_top = spec.CRUNCHWRAP_TOP_Z  # 29.6
    r_f = spec.TILE_CORNER_FILLET

    if not half_x_positive:
        f_inner_wall = _make_hex_face(flat_to_flat + 2.0 * clr, corner_fillet=r_f + clr)
        f_outer_wall = _make_hex_face(flat_to_flat + 2.0 * (clr + wall), corner_fillet=r_f + clr + wall)
        f_outer_bead = _make_hex_face(
            flat_to_flat + 2.0 * (clr + wall + bead), corner_fillet=r_f + clr + wall + bead
        )
        f_under_inner = _make_hex_face(
            flat_to_flat - 2.0 * spec.CRUNCHWRAP_UNDER_LAP, corner_fillet=max(1.5, r_f)
        )
    else:
        def _half_offset_face(ftf_val: float, x_left: float, cr: float):
            rc = ftf_val / math.sqrt(3.0)
            hf = ftf_val / 2.0
            pts = [
                (x_left, -hf),
                (rc / 2.0, -hf),
                (rc, 0.0),
                (rc / 2.0, hf),
                (x_left, hf),
            ]
            fc = bd.Face(bd.Wire.make_polygon([bd.Vector(x, y, 0.0) for x, y in pts], close=True))
            return bd.fillet(fc.vertices(), cr)

        f_inner_wall = _half_offset_face(flat_to_flat + 2.0 * clr, -clr, r_f + clr)
        f_outer_wall = _half_offset_face(
            flat_to_flat + 2.0 * (clr + wall), -(clr + wall), r_f + clr + wall
        )
        f_outer_bead = _half_offset_face(
            flat_to_flat + 2.0 * (clr + wall + bead),
            -(clr + wall + bead),
            r_f + clr + wall + bead,
        )
        f_under_inner = _half_offset_face(
            flat_to_flat - 2.0 * spec.CRUNCHWRAP_UNDER_LAP,
            spec.CRUNCHWRAP_UNDER_LAP,
            max(1.5, r_f),
        )

    # Vertical side skirt
    skirt_ring = f_outer_wall - f_inner_wall
    skirt = bd.extrude(bd.Pos(0, 0, z_bot) * skirt_ring, amount=z_top - z_bot, dir=(0, 0, 1))

    # Folded underside lip (tucks beneath tile rim with 0.20 mm clearance)
    under_ring = f_outer_wall - f_under_inner
    under_lip = bd.extrude(bd.Pos(0, 0, z_bot) * under_ring, amount=z_under_top - z_bot, dir=(0, 0, 1))

    # Mid-height folded labyrinth compression rib (plasma ingress choke)
    bead_ring = f_outer_bead - f_inner_wall
    bead_band = bd.extrude(bd.Pos(0, 0, 10.0) * bead_ring, amount=5.5, dir=(0, 0, 1))

    seal = (skirt + under_lip + bead_band).solid()
    seal.label = "half_crunchwrap_seal" if half_x_positive else "crunchwrap_seal"
    seal.material = spec.mat_ceramic_felt()
    return seal


@model
def crunchwrap_seal():
    """Folded ceramic-fiber felt perimeter edge wrap ("crunchwrap") for a full hex tile."""
    return _make_crunchwrap_solid(float(TILE_FLAT_TO_FLAT), half_x_positive=False)


@model
def half_crunchwrap_seal():
    """Folded ceramic-fiber felt edge wrap for a leeward-boundary half-hex tile."""
    return _make_crunchwrap_solid(spec.TILE_FLAT_TO_FLAT, half_x_positive=True)


@model
def tile_assembly():
    """Complete full-scale hexagonal Starship TPS tile assembly (tile + 3 retainer sockets + crunchwrap)."""
    tile = hex_tile().shape
    socket_proto = retainer_socket().shape
    seal = crunchwrap_seal().shape

    children = [tile, seal]
    for idx, (px, py) in enumerate(spec.FULL_TILE_PINS, start=1):
        s = bd.Pos(px, py, 0.0) * socket_proto
        s.label = f"retainer_socket_{idx}"
        children.append(s)

    return bd.Compound(children=children, label="tile_assembly")


@model
def half_tile_assembly():
    """Complete leeward-boundary half-hex Starship TPS tile assembly (tile + 2 sockets + crunchwrap)."""
    tile = half_hex_tile().shape
    socket_proto = retainer_socket().shape
    seal = half_crunchwrap_seal().shape

    children = [tile, seal]
    for idx, (px, py) in enumerate(spec.HALF_TILE_PINS, start=1):
        s = bd.Pos(px, py, 0.0) * socket_proto
        s.label = f"retainer_socket_{idx}"
        children.append(s)

    return bd.Compound(children=children, label="half_tile_assembly")


if __name__ == "__main__":
    hex_tile()
    half_hex_tile()
    retainer_socket()
    crunchwrap_seal()
    half_crunchwrap_seal()
    tile_assembly()
    half_tile_assembly()
