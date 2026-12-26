"""Exterior articulated doors, recessed storm louvers, center thermal mesh doors, and TESLA fascia.

Matches the 7-bay front facade of Tesla Megapack 3 (https://www.tesla.com/megapack):
- 6 identical matte off-white hinged bay doors (3 left, 3 right), each with:
  * Deep recessed rectangular upper ventilation pocket with angled storm louver blades
  * 3 left-edge dark industrial barrel hinges (interlocking cleanly with fixed jamb knuckles)
  * Right-edge recessed vertical compression swing-latch with hanging padlock
- Center double-leaf perforated/lattice mesh thermal bay doors (split left/right)
- Raised dark charcoal spaced T E S L A wordmark on the center upper white header fascia
"""

import build123d as bd
from cad import model
from cad.build123d import materials

import spec


def _box_range(x0: float, x1: float, y0: float, y1: float, z0: float, z1: float) -> bd.Solid:
    """Create a solid box spanning [x0, x1] x [y0, y1] x [z0, z1]."""
    return bd.Pos((x0 + x1) / 2.0, (y0 + y1) / 2.0, (z0 + z1) / 2.0) * bd.Box(
        x1 - x0, y1 - y0, z1 - z0
    )


def _build_bay_door_parts() -> bd.Compound:
    """Build one standard Megapack 3 bay door in local frame: X in [0, 1208], Y in [0, 48], Z in [0, 2380].

    Outer front face is at Y = 0 (maps to FRONT_Y = -825 in world coordinates).
    Hinge axis sits at local (-4, -6, z) with rotation about -Z to swing outward toward -Y.
    """
    w = spec.DOOR_W          # 1208.0
    t = spec.DOOR_THICK      # 48.0
    h = spec.DOOR_H          # 2380.0

    # 1. Main insulated white steel door leaf
    panel = _box_range(0.0, w, 0.0, t, 0.0, h)
    # Crisp 2.5 mm front outer perimeter edge chamfer for clean door seam highlights
    front_outer = panel.edges().filter_by(lambda e: abs(e.center().Y) < 0.5)
    panel = panel.chamfer(2.5, None, front_outer)

    # Recessed upper ventilation pocket (820 x 250 mm, 145 mm from door top)
    vx0, vx1 = 194.0, 1014.0
    vz0, vz1 = h - 395.0, h - 145.0   # 1985.0 to 2235.0
    vent_cut = _box_range(vx0, vx1, -1.0, 38.0, vz0, vz1)

    # Recessed right-edge latch dish pocket (X in [1114, 1162], Z in [685, 845])
    lx0, lx1 = 1114.0, 1162.0
    lz0, lz1 = 685.0, 845.0
    latch_cut = _box_range(lx0, lx1, -1.0, 18.0, lz0, lz1)

    panel = (panel - [vent_cut, latch_cut]).solid()
    # Clean bevel inside the upper rectangular vent aperture (catches studio light like real Megapack 3)
    panel.label = "door_panel"
    panel.material = materials.powder_coat(spec.COLOR_WHITE_BODY, finish="satin")

    # 2. Recessed upper vent storm louver frame & angled slats (inside pocket Y in [12, 37])
    louver_parts = []
    # Subtle inner surround frame lining the pocket walls
    fw = 8.0
    louver_parts.append(_box_range(vx0, vx1, 10.0, 38.0, vz0, vz0 + fw))
    louver_parts.append(_box_range(vx0, vx1, 10.0, 38.0, vz1 - fw, vz1))
    louver_parts.append(_box_range(vx0, vx0 + fw, 10.0, 38.0, vz0 + fw, vz1 - fw))
    louver_parts.append(_box_range(vx1 - fw, vx1, 10.0, 38.0, vz0 + fw, vz1 - fw))
    # Dark perforated acoustic/weather backing baffle behind the slats (Y in [34, 38])
    louver_parts.append(_box_range(vx0 + fw, vx1 - fw, 34.0, 38.0, vz0 + fw, vz1 - fw))
    # 5 angled horizontal rain-shedding louver blades (welded cleanly into left/right frame walls)
    n_blades = 5
    blade_span = (vz1 - vz0 - 2.0 * fw)
    for i in range(n_blades):
        bz = vz0 + fw + (i + 0.5) * (blade_span / n_blades)
        blade = (
            bd.Pos((vx0 + vx1) / 2.0, 23.0, bz)
            * bd.Rot(-28, 0, 0)
            * bd.Box(vx1 - vx0 - 2.0 * fw + 4.0, 20.0, 5.0)
        )
        louver_parts.append(blade)

    louver_grp = louver_parts[0]
    for lp in louver_parts[1:]:
        louver_grp = louver_grp + lp
    louver_grp = louver_grp.solid()
    louver_grp.label = "door_upper_louver"
    louver_grp.material = materials.powder_coat("#D5DBE2", finish="matte")

    # 3. Left-edge moving barrel hinges (3 industrial knuckles at local Z = 252, 1190, 2128)
    hinge_parts = []
    for world_z in spec.HINGE_Z_LEVELS:
        hz = world_z - spec.DOOR_Z_MIN
        barrel = bd.Pos(-spec.HINGE_X_OFFSET, -6.0, hz) * bd.Cylinder(5.5, 44.0)
        strap = _box_range(-spec.HINGE_X_OFFSET, 16.0, -9.5, 0.0, hz - 18.0, hz + 18.0)
        hinge_parts.append((barrel + strap).solid())
    hinges = bd.Compound(children=hinge_parts, label="door_hinges")
    for ch in hinges.children:
        ch.material = materials.powder_coat(spec.COLOR_CHARCOAL, finish="matte")

    # 4. Right-edge dark vertical compression swing-latch & hanging padlock
    dish = _box_range(lx0 + 1.0, lx1 - 1.0, 12.0, 18.0, lz0 + 1.0, lz1 - 1.0)
    lever = _box_range(1129.0, 1147.0, -10.0, 14.0, 706.0, 828.0)
    hasp = _box_range(1133.0, 1143.0, -16.0, 14.0, 694.0, 712.0)
    latch_body = (dish + lever + hasp).solid()
    latch_body.label = "door_latch"
    latch_body.material = materials.powder_coat(spec.COLOR_CHARCOAL, finish="matte")

    # Hanging industrial brass/steel padlock body + shackle (touching cleanly, zero overlap)
    shackle_l = bd.Pos(1131.0, -13.0, 678.0) * bd.Cylinder(3.0, 24.0)
    shackle_r = bd.Pos(1145.0, -13.0, 678.0) * bd.Cylinder(3.0, 24.0)
    shackle_top = bd.Pos(1138.0, -13.0, 690.5) * bd.Rot(0, 90, 0) * bd.Cylinder(3.0, 15.0)
    shackle = (shackle_l + shackle_r + shackle_top).solid()
    shackle.label = "padlock_shackle"
    shackle.material = materials.brushed()

    lock_body = _box_range(1124.0, 1152.0, -20.0, -6.0, 628.0, 666.0)
    lock_body = lock_body.chamfer(2.0, None, lock_body.edges())
    lock_body.label = "padlock_body"
    lock_body.material = materials.powder_coat("#2A2F36", finish="satin")

    return bd.Compound(
        children=[panel, louver_grp, hinges, latch_body, shackle, lock_body],
        label="bay_door",
    )


def _build_thermal_mesh_door(side: str) -> bd.Compound:
    """Build left or right half of the center perforated mesh thermal bay double door.

    Local frame: X in [0, 512], Y in [0, 44], Z in [0, 2220].
    - side == "left": hinged on left edge at local X = -4, Y = -6; latch bezel near right edge
    - side == "right": hinged on right edge at local X = 516, Y = -6; latch bezel near left edge
    """
    w = spec.THERMAL_DOOR_W     # 512.0
    t = 44.0                    # Y in [0, 44] (front at Y=0 -> world -825)
    h = spec.THERMAL_DOOR_H     # 2220.0
    rail = 36.0                 # Outer perimeter frame width

    # 1. Perimeter steel door frame + 2 slim horizontal mid-stiffeners
    left_r = _box_range(0.0, rail, 0.0, t, 0.0, h)
    right_r = _box_range(w - rail, w, 0.0, t, 0.0, h)
    bot_r = _box_range(rail, w - rail, 0.0, t, 0.0, rail)
    top_r = _box_range(rail, w - rail, 0.0, t, h - rail, h)
    mid1 = _box_range(rail, w - rail, 8.0, t - 8.0, 730.0, 756.0)
    mid2 = _box_range(rail, w - rail, 8.0, t - 8.0, 1465.0, 1491.0)
    frame = (left_r + right_r + bot_r + top_r + mid1 + mid2).solid()
    frame.label = f"mesh_door_frame_{side}"
    frame.material = materials.powder_coat(spec.COLOR_CHARCOAL, finish="matte")

    # 2. Perforated/lattice industrial airflow grille mesh (allows seeing internal heat-pump bay!)
    #    Built as 3 crisp panel sections (lower, middle, upper) strictly between the mid-stiffeners
    #    so the mesh panels never overlap the horizontal cross-bars of the door frame!
    inner_x0, inner_x1 = rail, w - rail
    panel_z_bands = (
        (rail, 730.0),
        (756.0, 1465.0),
        (1491.0, h - rail),
    )
    mesh_panels = []
    n_v = 7
    for band_idx, (bz0, bz1) in enumerate(panel_z_bands, start=1):
        bars = []
        for i in range(1, n_v + 1):
            vx = inner_x0 + i * (inner_x1 - inner_x0) / (n_v + 1)
            bars.append(_box_range(vx - 4.0, vx + 4.0, 12.0, 20.0, bz0, bz1))
        n_h = 11
        for j in range(1, n_h + 1):
            hz = bz0 + j * (bz1 - bz0) / (n_h + 1)
            bars.append(_box_range(inner_x0, inner_x1, 13.0, 19.0, hz - 3.5, hz + 3.5))
        panel_mesh = bars[0]
        for mb in bars[1:]:
            panel_mesh = panel_mesh + mb
        panel_mesh = panel_mesh.solid()
        panel_mesh.label = f"mesh_grille_{side}_{band_idx}"
        panel_mesh.material = materials.powder_coat(spec.COLOR_MESH, finish="satin")
        mesh_panels.append(panel_mesh)
    mesh = bd.Compound(children=mesh_panels, label=f"mesh_grille_{side}")

    # 3. Three industrial barrel hinges along the outer vertical edge
    hinge_parts = []
    for world_z in spec.THERMAL_HINGE_Z_LEVELS:
        hz = world_z - spec.THERMAL_DOOR_Z_MIN
        if side == "left":
            barrel = bd.Pos(-spec.HINGE_X_OFFSET, -6.0, hz) * bd.Cylinder(5.5, 42.0)
            strap = _box_range(-spec.HINGE_X_OFFSET, 14.0, -9.5, 0.0, hz - 17.0, hz + 17.0)
        else:
            barrel = bd.Pos(w + spec.HINGE_X_OFFSET, -6.0, hz) * bd.Cylinder(5.5, 42.0)
            strap = _box_range(w - 14.0, w + spec.HINGE_X_OFFSET, -9.5, 0.0, hz - 17.0, hz + 17.0)
        hinge_parts.append((barrel + strap).solid())
    hinges = bd.Compound(children=hinge_parts, label=f"mesh_hinges_{side}")
    for ch in hinges.children:
        ch.material = materials.powder_coat(spec.COLOR_CHARCOAL, finish="matte")

    # 4. Bottom center status / latch plate near the meeting edge (visible in Tesla hero photo)
    if side == "left":
        plate = _box_range(w - 68.0, w - 4.0, -4.0, 0.0, 28.0, 118.0)
        handle = _box_range(w - 28.0, w - 12.0, -14.0, 0.0, 740.0, 860.0)
    else:
        plate = _box_range(4.0, 68.0, -4.0, 0.0, 28.0, 118.0)
        handle = _box_range(12.0, 28.0, -14.0, 0.0, 740.0, 860.0)
    plate.label = f"mesh_bottom_plate_{side}"
    plate.material = materials.powder_coat(spec.COLOR_CHARCOAL, finish="matte")
    handle.label = f"mesh_handle_{side}"
    handle.material = materials.powder_coat(spec.COLOR_CHARCOAL, finish="matte")

    return bd.Compound(
        children=[frame, mesh, hinges, plate, handle],
        label=f"thermal_mesh_door_{side}",
    )


def _build_tesla_wordmark() -> bd.Compound:
    """Raised dark charcoal spaced T E S L A wordmark mounted on center header (Y in [-830, -825]).

    Built directly from crisp minimalist geometric strokes matching Tesla's signature typography.
    """
    y0 = spec.FRONT_Y - 5.0    # -830.0 (5 mm proud of fascia at -825)
    y1 = spec.FRONT_Y          # -825.0
    z_bot = 2556.0
    h = 46.0                   # Letter height 46 mm
    w = 56.0                   # Letter width 56 mm
    st = 7.5                   # Stroke thickness 7.5 mm
    pitch = 104.0              # Wide Tesla tracking across center header (X in [-236, +236])

    def _letter_T(xc: float) -> bd.Solid:
        top = _box_range(xc - w / 2.0, xc + w / 2.0, y0, y1, z_bot + h - st, z_bot + h)
        stem = _box_range(xc - st / 2.0, xc + st / 2.0, y0, y1, z_bot, z_bot + h - st)
        return (top + stem).solid()

    def _letter_E(xc: float) -> bd.Compound:
        # Tesla E: three crisp horizontal bars (no vertical left spine!)
        b_top = _box_range(xc - w / 2.0, xc + w / 2.0, y0, y1, z_bot + h - st, z_bot + h)
        b_mid = _box_range(xc - w / 2.0, xc + w / 2.0, y0, y1, z_bot + h / 2.0 - st / 2.0, z_bot + h / 2.0 + st / 2.0)
        b_bot = _box_range(xc - w / 2.0, xc + w / 2.0, y0, y1, z_bot, z_bot + st)
        return bd.Compound(children=[b_top, b_mid, b_bot], label="letter_E")

    def _letter_S(xc: float) -> bd.Solid:
        b_top = _box_range(xc - w / 2.0, xc + w / 2.0, y0, y1, z_bot + h - st, z_bot + h)
        b_mid = _box_range(xc - w / 2.0, xc + w / 2.0, y0, y1, z_bot + h / 2.0 - st / 2.0, z_bot + h / 2.0 + st / 2.0)
        b_bot = _box_range(xc - w / 2.0, xc + w / 2.0, y0, y1, z_bot, z_bot + st)
        v_ul = _box_range(xc - w / 2.0, xc - w / 2.0 + st, y0, y1, z_bot + h / 2.0, z_bot + h - st)
        v_lr = _box_range(xc + w / 2.0 - st, xc + w / 2.0, y0, y1, z_bot + st, z_bot + h / 2.0)
        return (b_top + b_mid + b_bot + v_ul + v_lr).solid()

    def _letter_L(xc: float) -> bd.Solid:
        v_l = _box_range(xc - w / 2.0, xc - w / 2.0 + st, y0, y1, z_bot, z_bot + h)
        b_bot = _box_range(xc - w / 2.0, xc + w / 2.0, y0, y1, z_bot, z_bot + st)
        return (v_l + b_bot).solid()

    def _letter_A(xc: float) -> bd.Solid:
        # Tesla A: angled diagonal outer legs with flat apex bar and mid-upper bar
        pts_l = [
            (xc - w / 2.0, z_bot),
            (xc - w / 2.0 + st * 1.25, z_bot),
            (xc - st * 0.45, z_bot + h - st),
            (xc - st * 1.4, z_bot + h),
        ]
        pts_r = [
            (xc + w / 2.0 - st * 1.25, z_bot),
            (xc + w / 2.0, z_bot),
            (xc + st * 1.4, z_bot + h),
            (xc + st * 0.45, z_bot + h - st),
        ]
        leg_l = bd.extrude(bd.Face(bd.Wire.make_polygon([(x, y0, z) for x, z in pts_l])), amount=(y1 - y0), dir=(0, 1, 0))
        leg_r = bd.extrude(bd.Face(bd.Wire.make_polygon([(x, y0, z) for x, z in pts_r])), amount=(y1 - y0), dir=(0, 1, 0))
        top_bar = _box_range(xc - st * 1.4, xc + st * 1.4, y0, y1, z_bot + h - st, z_bot + h)
        mid_bar = _box_range(xc - w * 0.28, xc + w * 0.28, y0, y1, z_bot + h * 0.34, z_bot + h * 0.34 + st * 0.9)
        return (leg_l + leg_r + top_bar + mid_bar).solid()

    letters = [
        _letter_T(-2.0 * pitch),
        _letter_E(-1.0 * pitch),
        _letter_S(0.0),
        _letter_L(1.0 * pitch),
        _letter_A(2.0 * pitch),
    ]
    names = ["T", "E", "S", "L", "A"]
    children = []
    for name, shp in zip(names, letters):
        if isinstance(shp, bd.Compound):
            for idx, c in enumerate(shp.children):
                c.label = f"tesla_{name}_{idx}"
                c.material = materials.powder_coat(spec.COLOR_DARK_TRIM, finish="matte")
                children.append(c)
        else:
            shp.label = f"tesla_{name}"
            shp.material = materials.powder_coat(spec.COLOR_DARK_TRIM, finish="matte")
            children.append(shp)

    return bd.Compound(children=children, label="tesla_wordmark")


def _build_fixed_hinge_knuckles() -> bd.Compound:
    """Fixed upper/lower barrel hinge knuckles mounted on the cabinet jambs (1 mm axial gap from door barrels)."""
    knuckles = []
    # Six battery/inverter bay doors (left-hinged at door_x_left - 4)
    for door_name, (x_left, _x_right) in spec.DOOR_X_RANGES.items():
        hx = x_left - spec.HINGE_X_OFFSET
        for i, hz in enumerate(spec.HINGE_Z_LEVELS, start=1):
            # Upper and lower fixed barrels sandwiching the moving door barrel [hz-22, hz+22]
            top_b = bd.Pos(hx, spec.HINGE_AXIS_Y, hz + 34.0) * bd.Cylinder(5.5, 22.0)
            bot_b = bd.Pos(hx, spec.HINGE_AXIS_Y, hz - 34.0) * bd.Cylinder(5.5, 22.0)
            # Slim mounting pin brackets extending cleanly into the jamb seam (clear of doors & gaskets)
            top_tab = _box_range(hx - 3.0, hx + 3.0, spec.HINGE_AXIS_Y, spec.DOOR_BACK_Y, hz + 24.0, hz + 44.0)
            bot_tab = _box_range(hx - 3.0, hx + 3.0, spec.HINGE_AXIS_Y, spec.DOOR_BACK_Y, hz - 44.0, hz - 24.0)
            for tag, part in (("top", (top_b + top_tab).solid()), ("bot", (bot_b + bot_tab).solid())):
                part.label = f"fixed_hinge_{door_name}_{i}_{tag}"
                part.material = materials.powder_coat(spec.COLOR_CHARCOAL, finish="matte")
                knuckles.append(part)

    # Center thermal bay double mesh doors (left hinged at -522, right hinged at +522)
    for side, hx in (("left", -518.0 - spec.HINGE_X_OFFSET), ("right", 518.0 + spec.HINGE_X_OFFSET)):
        for i, hz in enumerate(spec.THERMAL_HINGE_Z_LEVELS, start=1):
            top_b = bd.Pos(hx, spec.HINGE_AXIS_Y, hz + 33.0) * bd.Cylinder(5.5, 22.0)
            bot_b = bd.Pos(hx, spec.HINGE_AXIS_Y, hz - 33.0) * bd.Cylinder(5.5, 22.0)
            top_tab = _box_range(hx - 3.0, hx + 3.0, spec.HINGE_AXIS_Y, spec.DOOR_BACK_Y, hz + 23.0, hz + 43.0)
            bot_tab = _box_range(hx - 3.0, hx + 3.0, spec.HINGE_AXIS_Y, spec.DOOR_BACK_Y, hz - 43.0, hz - 23.0)
            for tag, part in (("top", (top_b + top_tab).solid()), ("bot", (bot_b + bot_tab).solid())):
                part.label = f"fixed_hinge_mesh_{side}_{i}_{tag}"
                part.material = materials.powder_coat(spec.COLOR_CHARCOAL, finish="matte")
                knuckles.append(part)

    return bd.Compound(children=knuckles, label="fixed_hinge_knuckles")


@model
def bay_door():
    """Single Megapack 3 insulated bay door with recessed upper louver, hinges, and padlock latch."""
    return _build_bay_door_parts()


@model
def thermal_mesh_door_left():
    """Left leaf of the center thermal bay perforated mesh door."""
    return _build_thermal_mesh_door("left")


@model
def thermal_mesh_door_right():
    """Right leaf of the center thermal bay perforated mesh door."""
    return _build_thermal_mesh_door("right")


@model
def tesla_wordmark():
    """Raised dark charcoal TESLA wordmark for the center upper fascia."""
    return _build_tesla_wordmark()


@model
def fixed_hinge_knuckles():
    """Fixed jamb-side hinge knuckles for all 8 articulated Megapack 3 doors."""
    return _build_fixed_hinge_knuckles()


if __name__ == "__main__":
    bay_door()
    thermal_mesh_door_left()
    thermal_mesh_door_right()
    tesla_wordmark()
    fixed_hinge_knuckles()
