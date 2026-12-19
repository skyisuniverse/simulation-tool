"""Bead-blasted silver-grey upper aluminum shell, slatted top grille, bulkhead, and removable debug cap."""

import build123d as bd
from bd_materials import metals
from cad import model
from cad.build123d import materials

import specs as S


def _box_bounds(x0, x1, y0, y1, z0, z1):
    return bd.Pos((x0 + x1) / 2.0, (y0 + y1) / 2.0, (z0 + z1) / 2.0) * bd.Box(
        x1 - x0, y1 - y0, z1 - z0
    )


def _rounded_rect_prism(cx, cy, lx, ly, z0, z1, r):
    with bd.BuildSketch(bd.Plane.XY.offset(z0)) as sk:
        with bd.Locations((cx, cy)):
            bd.RectangleRounded(lx, ly, r)
    return bd.extrude(sk.sketch.face(), z1 - z0)


def _half_rounded_prism(x0, x1, y0, y1, z0, z1, r, round_min_x=True):
    """Box with vertical fillet radius r only on one X end (keeping the transverse seam razor-square)."""
    body = _box_bounds(x0, x1, y0, y1, z0, z1)
    target_x = x0 if round_min_x else x1
    v_edges = [
        e for e in body.edges()
        if abs(e.bounding_box().center().X - target_x) < 0.05
        and abs(e.bounding_box().size.Z - (z1 - z0)) < 0.05
    ]
    if v_edges:
        body = body.fillet(r, v_edges)
    return body


def _build_silver_upper_shroud():
    """Main bead-blasted silver aluminum upper shroud covering thermal and compute zones."""
    z0 = S.Z_LOWER_SPLIT + 0.4  # 29.4 mm (crisp 0.4 mm horizontal reveal seam)
    z1 = S.Z_UPPER_TOP          # 56.9 mm

    outer = _half_rounded_prism(S.X_MIN, S.X_SHELL_END, S.Y_MIN, S.Y_MAX, z0, z1, S.CORNER_R, round_min_x=True)

    # Hollow interior leaving 3.0 mm front wall, 3.0 mm +/-Y side walls, 3.0 mm roof (open at +X seam)
    cavity = _box_bounds(
        S.X_MIN + S.WALL,
        S.X_SHELL_END + 2.0,
        S.Y_MIN + S.WALL,
        S.Y_MAX - S.WALL,
        z0 - 1.0,
        S.Z_UPPER_ROOF_BOT,
    )

    # Top recessed fan intake grille cutout (92 x 88 mm rounded rectangle)
    g_cx = (S.GRILLE_X_MIN + S.GRILLE_X_MAX) / 2.0
    g_lx = S.GRILLE_X_MAX - S.GRILLE_X_MIN
    g_ly = S.GRILLE_Y_MAX - S.GRILLE_Y_MIN
    grille_cut = _rounded_rect_prism(g_cx, 0.0, g_lx, g_ly, S.Z_UPPER_ROOF_BOT - 1.0, z1 + 1.0, S.GRILLE_CORNER_R)

    shroud = outer - [cavity, grille_cut]

    # Subtle top outer perimeter chamfer (excluding the transverse seam edge at X_SHELL_END)
    top_outer = [
        e for e in shroud.edges()
        if abs(e.bounding_box().min.Z - z1) < 0.05
        and abs(e.bounding_box().max.Z - z1) < 0.05
        and not (
            abs(e.bounding_box().center().X - S.X_SHELL_END) < 0.1
            and e.bounding_box().size.X < 0.1
        )
        and (
            abs(e.bounding_box().center().X - S.X_MIN) < 3.0
            or abs(abs(e.bounding_box().center().Y) - S.Y_MAX) < 3.0
        )
    ]
    if top_outer:
        try:
            shroud = shroud.chamfer(S.EDGE_CHAMFER, None, top_outer)
        except Exception:
            pass

    shroud.label = "silver_upper_shroud"
    shroud.material = materials.bead_blasted()
    shroud.color = "#C4C9D0"
    return shroud


def _build_top_fan_grille():
    """Flush matte-black anodized aluminum slatted aerodynamic fan intake grille."""
    g_cx = (S.GRILLE_X_MIN + S.GRILLE_X_MAX) / 2.0
    g_lx = (S.GRILLE_X_MAX - S.GRILLE_X_MIN) - 0.6  # 91.4 mm (0.3 mm fit gap per side)
    g_ly = (S.GRILLE_Y_MAX - S.GRILLE_Y_MIN) - 0.6  # 87.4 mm
    z0 = S.Z_GRILLE_BOT   # 52.6 mm
    z1 = S.Z_UPPER_TOP - 0.15  # 56.75 mm (recessed 0.15 mm flush into top shell)

    frame_outer = _rounded_rect_prism(g_cx, 0.0, g_lx, g_ly, z0, z1, S.GRILLE_CORNER_R - 0.3)
    frame_inner = _rounded_rect_prism(g_cx, 0.0, g_lx - 5.6, g_ly - 5.6, z0 - 1.0, z1 + 1.0, 4.2)
    grille = frame_outer - frame_inner

    # 17 longitudinal parallel aerodynamic louver slats along X
    slats = []
    num_slats = 17
    y_span = g_ly - 10.0  # 77.4 mm
    y_start = -y_span / 2.0
    pitch = y_span / (num_slats - 1)
    slat_x0 = g_cx - (g_lx - 4.0) / 2.0
    slat_x1 = g_cx + (g_lx - 4.0) / 2.0
    for i in range(num_slats):
        sy = y_start + i * pitch
        slats.append(_box_bounds(slat_x0, slat_x1, sy - 0.75, sy + 0.75, z0 + 0.4, z1))

    # Two recessed transverse cross-ties underneath slats for rigidity
    for rx in (g_cx - 22.0, g_cx + 22.0):
        slats.append(_box_bounds(rx - 1.0, rx + 1.0, -(g_ly - 4.0) / 2.0, (g_ly - 4.0) / 2.0, z0, z0 + 1.4))

    grille = grille + slats
    grille.label = "top_fan_grille"
    grille.material = materials.anodized_black()
    grille.color = "#1B1E23"
    return grille


def _build_divider_bulkhead():
    """Internal bulkhead separating thermal zone and debug bay, with threaded fastener shelf and spec plate."""
    # Main vertical wall at X = 63.8..65.8 (inside X_SHELL_END), Z = 29.4..53.7
    wall = _box_bounds(63.8, S.X_SHELL_END, -52.8, 52.8, S.Z_LOWER_SPLIT + 0.4, S.Z_UPPER_ROOF_BOT - 0.1)
    # Top captive-fastener receiver shelf projecting slightly into the debug bay (X = 65.8..73.0, Z = 47.0..49.8)
    shelf = _box_bounds(S.X_SHELL_END, 73.0, -44.0, 44.0, 47.0, 49.8)
    bulkhead = wall + shelf
    # Three M3 bore cutouts for the brass threaded inserts
    bores = [
        bd.Pos(69.5, sy, 46.5) * bd.Cylinder(2.6, 4.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
        for sy in S.CAP_SCREW_Y
    ]
    bulkhead = bulkhead - bores
    bulkhead.label = "internal_divider_bulkhead"
    bulkhead.material = materials.anodized("#282C32")

    # Brass threaded insert rings seated in the shelf bores
    inserts = []
    for idx, sy in enumerate(S.CAP_SCREW_Y, 1):
        ins = bd.Pos(69.5, sy, 47.0) * (
            bd.Cylinder(2.5, 2.8, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
            - bd.Cylinder(1.5, 3.2, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
        )
        ins.label = f"cap_insert_{idx}"
        ins.material = metals.brass()
        inserts.append(ins)

    # White laser-printed regulatory/serial spec plate facing +X inside the debug bay
    spec_plate = _box_bounds(S.X_SHELL_END, S.X_SHELL_END + 0.4, -22.0, 22.0, 33.5, 44.5)
    spec_plate.label = "regulatory_spec_plate"
    spec_plate.material = materials.silkscreen("white")

    return bd.Compound(children=[bulkhead, *inserts, spec_plate], label="divider_bulkhead_group")


@model
def upper_shell():
    """Stationary bead-blasted silver upper shell, slatted top grille, and divider bulkhead."""
    return bd.Compound(
        children=[
            _build_silver_upper_shroud(),
            _build_top_fan_grille(),
            _build_divider_bulkhead(),
        ],
        label="upper_shell",
    )


@model
def debug_cap():
    """Removable bead-blasted silver debug end cap with 3x captive knurled stainless thumbscrews."""
    z0 = S.Z_LOWER_SPLIT + 0.4  # 29.4 mm
    z1 = S.Z_UPPER_TOP          # 56.9 mm
    z_io_skirt = S.Z_IO_BEZEL_TOP + 0.4  # 36.6 mm (0.4 mm crisp seam above dark I/O bezel)

    # Outer volume of cap: X = 66.2..121.6, rounded vertical corners at +X end only
    outer = _half_rounded_prism(S.X_CAP_START, S.X_MAX, S.Y_MIN, S.Y_MAX, z0, z1, S.CORNER_R, round_min_x=False)

    # Hollow interior cavity (open at -X seam and bottom, leaving 3.0 mm side walls, rear wall, and roof)
    cav_main = _box_bounds(
        S.X_CAP_START - 2.0,
        S.X_MAX - S.WALL,
        S.Y_MIN + S.WALL,
        S.Y_MAX - S.WALL,
        z0 - 1.0,
        S.Z_UPPER_ROOF_BOT,
    )
    # Cut away the +X rear end wall below z_io_skirt (36.6 mm) between +/-53.2 so it drops cleanly over the I/O bezel
    cav_io = _box_bounds(
        S.X_MAX - S.WALL - 1.0,
        S.X_MAX + 1.0,
        S.Y_MIN + S.WALL,
        S.Y_MAX - S.WALL,
        z0 - 1.0,
        z_io_skirt,
    )

    # Minimalist recessed machined identity accent grooves on top right near the seam
    accent_cuts = []
    for i in range(3):
        gx = S.X_CAP_START + 8.0 + i * 3.8
        accent_cuts.append(_box_bounds(gx - 0.7, gx + 0.7, 20.0, 44.0, z1 - 0.5, z1 + 0.5))

    cap_shell = outer - [cav_main, cav_io, *accent_cuts]

    # Subtle top outer perimeter chamfer (excluding the transverse seam at X_CAP_START)
    top_outer = [
        e for e in cap_shell.edges()
        if abs(e.bounding_box().min.Z - z1) < 0.05
        and abs(e.bounding_box().max.Z - z1) < 0.05
        and not (
            abs(e.bounding_box().center().X - S.X_CAP_START) < 0.1
            and e.bounding_box().size.X < 0.1
        )
        and (
            abs(e.bounding_box().center().X - S.X_MAX) < 3.0
            or abs(abs(e.bounding_box().center().Y) - S.Y_MAX) < 3.0
        )
    ]
    if top_outer:
        try:
            cap_shell = cap_shell.chamfer(S.EDGE_CHAMFER, None, top_outer)
        except Exception:
            pass

    cap_shell.label = "debug_cap_shell"
    cap_shell.material = materials.bead_blasted()
    cap_shell.color = "#C4C9D0"

    # Dark anodized accent inlays inside the 3 precision top grooves
    inlays = []
    for i in range(3):
        gx = S.X_CAP_START + 8.0 + i * 3.8
        inlay = _box_bounds(gx - 0.55, gx + 0.55, 20.2, 43.8, z1 - 0.45, z1 - 0.05)
        inlay.label = f"cap_accent_inlay_{i + 1}"
        inlay.material = materials.anodized("#24282E")
        inlays.append(inlay)

    # Three captive knurled stainless thumbscrews mounted underneath the cap front flange (Z = 50.0..53.9)
    screws = []
    for idx, sy in enumerate(S.CAP_SCREW_Y, 1):
        knurl_head = bd.Pos(69.5, sy, 50.1) * bd.Cylinder(
            3.4, 3.8, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
        )
        # Fine vertical knurl flutes around the thumbscrew head
        flutes = [
            bd.Pos(69.5, sy, 50.0)
            * bd.Rot(0, 0, k * 30.0)
            * bd.Pos(3.4, 0, 0)
            * bd.Cylinder(0.35, 3.6, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
            for k in range(12)
        ]
        # M3 threaded stud extending neatly into the brass insert bore (R = 1.35 < insert ID 1.5!)
        stud = bd.Pos(69.5, sy, 47.4) * bd.Cylinder(
            1.35, 2.7, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
        )
        thumb = (knurl_head - flutes) + stud
        thumb.label = f"captive_thumbscrew_{idx}"
        thumb.material = metals.stainless()
        thumb.color = "#BFC5CD"
        screws.append(thumb)

    return bd.Compound(children=[cap_shell, *inlays, *screws], label="debug_cap")


if __name__ == "__main__":
    upper_shell()
    debug_cap()
