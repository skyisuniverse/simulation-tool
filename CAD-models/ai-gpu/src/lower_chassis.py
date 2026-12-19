"""Lower structural chassis, elastomer feet, standoffs, control buttons, and I/O bezel."""

import build123d as bd
from bd_materials import metals, plastics
from cad import model
from cad.build123d import materials

import specs as S


def _rounded_rect_prism(cx, cy, lx, ly, z0, z1, r):
    """Extrude a rounded rectangle centered at (cx, cy) from z0 to z1."""
    h = z1 - z0
    with bd.BuildSketch(bd.Plane.XY.offset(z0)) as sk:
        with bd.Locations((cx, cy)):
            bd.RectangleRounded(lx, ly, r)
    return bd.extrude(sk.sketch.face(), h)


def _build_lower_frame():
    """Machined dark-charcoal lower chassis with open thermal bays, stepped arch, and I/O bezel."""
    # 1. Outer main shell envelope up to Z_LOWER_SPLIT (29.0 mm)
    outer = _rounded_rect_prism(0.0, 0.0, S.LENGTH, S.WIDTH, S.Z_LOWER_BOT, S.Z_LOWER_SPLIT, S.CORNER_R)

    # Raised upper tab on the +X I/O bezel (Z = 29.0..36.2, inset 0.4 mm from debug cap side walls)
    io_tab_w = S.WIDTH - 2 * (S.WALL + 0.4)  # 105.6 mm (Y in [-52.8, +52.8])
    io_tab_x0 = S.X_MAX - S.WALL
    io_tab_cx = (io_tab_x0 + S.X_MAX) / 2.0
    io_tab = bd.Pos(io_tab_cx, 0.0, (S.Z_LOWER_SPLIT + S.Z_IO_BEZEL_TOP) / 2.0) * bd.Box(
        S.WALL, io_tab_w, S.Z_IO_BEZEL_TOP - S.Z_LOWER_SPLIT
    )
    frame = outer + io_tab

    # 2. Hollow out the main interior cavity above the bottom plate (Z = 5.4..37.0)
    inner_l = S.LENGTH - 2 * S.WALL
    inner_w = S.WIDTH - 2 * S.WALL
    cavity = _rounded_rect_prism(
        0.0, 0.0, inner_l, inner_w, S.Z_LOWER_PLATE_TOP, S.Z_IO_BEZEL_TOP + 2.0, 1.5
    )
    frame = frame - cavity

    # 3. Cut the open thermal side bays (both +/-Y sides, X = -111.0 to -20.0, Z = 6.2 to 29.0+)
    bay_len = S.X_THERMAL_BAY_END - S.X_FRONT_PILLAR_END
    bay_cx = (S.X_FRONT_PILLAR_END + S.X_THERMAL_BAY_END) / 2.0
    side_cuts = []
    for sy in (-1.0, 1.0):
        # Main open thermal bay exposing vertical black radiator fins
        side_cuts.append(
            bd.Pos(bay_cx, sy * (S.Y_MAX - S.WALL / 2.0), (S.Z_LOWER_SILL_TOP + S.Z_LOWER_SPLIT + 2.0) / 2.0)
            * bd.Box(bay_len, S.WALL + 4.0, (S.Z_LOWER_SPLIT + 2.0) - S.Z_LOWER_SILL_TOP)
        )
        # Stepped mid-chassis arch/notch (X = -20.0 to +14.0, Z = 21.5 to 29.0+)
        arch_len = S.X_ARCH_STEP_END - S.X_THERMAL_BAY_END
        arch_cx = (S.X_THERMAL_BAY_END + S.X_ARCH_STEP_END) / 2.0
        arch_z0 = 21.5
        side_cuts.append(
            bd.Pos(arch_cx, sy * (S.Y_MAX - S.WALL / 2.0), (arch_z0 + S.Z_LOWER_SPLIT + 2.0) / 2.0)
            * bd.Box(arch_len, S.WALL + 4.0, (S.Z_LOWER_SPLIT + 2.0) - arch_z0)
        )

    # 4. Cut the underside exposed carrier board service bay (X = +18.0..+111.0, Y = -44..+44)
    us_cx = (S.BAY_X_MIN + S.BAY_X_MAX) / 2.0
    us_lx = S.BAY_X_MAX - S.BAY_X_MIN
    us_ly = S.BAY_Y_MAX - S.BAY_Y_MIN
    underside_bay = _rounded_rect_prism(
        us_cx, 0.0, us_lx, us_ly, S.Z_LOWER_BOT - 1.0, S.Z_LOWER_PLATE_TOP + 1.0, 4.0
    )
    side_cuts.append(underside_bay)

    # 5. Subtle underside intake louvers under thermal radiator (X = -96..-32, Y = -34..+34)
    for i in range(9):
        sx = -96.0 + i * 8.0
        side_cuts.append(
            _rounded_rect_prism(sx, 0.0, 3.2, 64.0, S.Z_LOWER_BOT - 1.0, S.Z_LOWER_PLATE_TOP + 1.0, 1.4)
        )

    # 6. Front (-X) control bezel recessed pocket, button bores, LED pinhole, and trim strip grooves
    # Recessed pill pocket on -X outer face (1.0 mm deep)
    pocket_y0, pocket_y1 = -23.5, 22.0
    pocket_cy = (pocket_y0 + pocket_y1) / 2.0
    pocket_ly = pocket_y1 - pocket_y0
    pocket_lz = 7.4
    with bd.BuildSketch(bd.Plane.YZ.offset(S.X_MIN - 0.5)) as sk_p:
        with bd.Locations((pocket_cy, S.CTRL_Z)):
            bd.RectangleRounded(pocket_ly, pocket_lz, 2.5)
    side_cuts.append(bd.extrude(sk_p.sketch.face(), 1.5))

    # Through-bores for 3 circular tactile buttons (dia 6.4 mm) and LED pinhole (dia 2.6 mm)
    for by in S.CTRL_BUTTON_Y.values():
        side_cuts.append(
            bd.Pos(S.X_MIN - 1.0, by, S.CTRL_Z)
            * bd.Rot(0, 90, 0)
            * bd.Cylinder(3.2, S.WALL + 3.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
        )
    side_cuts.append(
        bd.Pos(S.X_MIN - 1.0, S.CTRL_LED_Y, S.CTRL_Z)
        * bd.Rot(0, 90, 0)
        * bd.Cylinder(1.3, S.WALL + 3.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    )

    # Two horizontal inlay grooves for silver front trim strips (Z = 10.2 and Z = 13.4)
    for tz in (10.2, 13.4):
        side_cuts.append(
            bd.Pos(S.X_MIN + 0.35, 0.0, tz) * bd.Box(1.1, 96.0, 1.3)
        )

    # 7. +X I/O bezel port cutouts (clean 0.3 mm margin around every port shield)
    io_cut_x = S.X_MAX - S.WALL / 2.0
    io_cut_depth = S.WALL + 3.0
    for name, (py, pw, pz0, pz1) in S.IO_PORTS.items():
        if name == "display":
            # Separate crisp apertures for bottom DisplayPort and top HDMI
            for (dz0, dz1, dw) in ((16.8, 22.8, 16.6), (26.6, 32.2, 15.6)):
                with bd.BuildSketch(bd.Plane.YZ.offset(S.X_MAX - S.WALL - 1.0)) as sk_d:
                    with bd.Locations((py, (dz0 + dz1) / 2.0)):
                        bd.RectangleRounded(dw, dz1 - dz0, 0.7)
                side_cuts.append(bd.extrude(sk_d.sketch.face(), io_cut_depth))
        else:
            r_cut = 1.6 if "usbc" in name else 0.7
            with bd.BuildSketch(bd.Plane.YZ.offset(S.X_MAX - S.WALL - 1.0)) as sk_io:
                with bd.Locations((py, (pz0 + pz1) / 2.0)):
                    bd.RectangleRounded(pw, pz1 - pz0, r_cut)
            side_cuts.append(bd.extrude(sk_io.sketch.face(), io_cut_depth))

    frame = frame - side_cuts

    # Subtle bottom outer edge chamfer on Z_LOWER_BOT perimeter
    bot_edges = [
        e for e in frame.edges()
        if abs(e.bounding_box().min.Z - S.Z_LOWER_BOT) < 0.05
        and abs(e.bounding_box().max.Z - S.Z_LOWER_BOT) < 0.05
        and (
            abs(abs(e.bounding_box().center().X) - S.X_MAX) < 3.0
            or abs(abs(e.bounding_box().center().Y) - S.Y_MAX) < 3.0
        )
    ]
    if bot_edges:
        try:
            frame = frame.chamfer(S.EDGE_CHAMFER, None, bot_edges)
        except Exception:
            pass

    frame.label = "lower_frame"
    frame.material = materials.anodized("#24282E")
    return frame


def _build_feet():
    """Four chamfered elastomer rubber pad feet sitting on Z = 0..2.4 mm along outer frame rails."""
    feet = []
    positions = [
        ("foot_front_left",  -101.0,  49.2),
        ("foot_front_right", -101.0, -49.2),
        ("foot_rear_left",    101.0,  49.2),
        ("foot_rear_right",   101.0, -49.2),
    ]
    for label, fx, fy in positions:
        foot = _rounded_rect_prism(fx, fy, 26.0, 9.6, S.Z_FOOT_BOT, S.Z_FOOT_TOP, 2.2)
        bot_e = foot.edges().filter_by_position(bd.Axis.Z, S.Z_FOOT_BOT - 0.1, S.Z_FOOT_BOT + 0.1)
        foot = foot.chamfer(0.5, None, bot_e)
        foot.label = label
        foot.material = plastics.rubber()
        foot.color = "#1A1C20"
        feet.append(foot)
    return bd.Compound(children=feet, label="rubber_feet")


def _build_standoffs():
    """Eight machined brass hex PCB standoffs rising from lower floor (Z=5.4) to PCB bottom (Z=14.0)."""
    posts = []
    h = S.Z_PCB_BOT - S.Z_LOWER_PLATE_TOP  # 8.6 mm
    for idx, (sx, sy) in enumerate(S.PCB_STANDOFFS, 1):
        with bd.BuildSketch(bd.Plane.XY.offset(S.Z_LOWER_PLATE_TOP)) as sk:
            with bd.Locations((sx, sy)):
                bd.RegularPolygon(radius=2.8, side_count=6)
                bd.Circle(1.1, mode=bd.Mode.SUBTRACT)
        post = bd.extrude(sk.sketch.face(), h)
        post.label = f"pcb_standoff_{idx}"
        post.material = metals.brass()
        posts.append(post)
    return bd.Compound(children=posts, label="pcb_standoffs")


def _build_front_controls():
    """Three machined aluminum tactile buttons, white LED lightpipe, and dual silver trim strips."""
    parts = []
    # Button plungers: sit inside the 6.4 mm bore (dia 5.8 mm), recessed cleanly behind X_MIN (-121.6)
    for name, by in S.CTRL_BUTTON_Y.items():
        # Main shaft from switch body (X=-116.5) to cap face (X=-121.3)
        shaft = (
            bd.Pos(S.X_MIN + 0.3, by, S.CTRL_Z)
            * bd.Rot(0, 90, 0)
            * bd.Cylinder(2.85, 4.8, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
        )
        # Bevel front rim
        front_edge = shaft.edges().sort_by(bd.Axis.X)[0]
        shaft = shaft.chamfer(0.4, None, [front_edge])
        shaft.label = f"btn_{name}"
        shaft.material = materials.anodized("#C2C7CE")
        parts.append(shaft)

    # White LED lightpipe
    led = (
        bd.Pos(S.X_MIN + 0.8, S.CTRL_LED_Y, S.CTRL_Z)
        * bd.Rot(0, 90, 0)
        * bd.Cylinder(1.05, 4.2, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    )
    led.label = "power_led_lightpipe"
    led.material = materials.led_lens("white", diffused=True)
    parts.append(led)

    # Dual parallel silver trim strips inlaid into the -X bezel grooves
    for idx, tz in enumerate((10.2, 13.4), 1):
        strip = bd.Pos(S.X_MIN + 0.4, 0.0, tz) * bd.Box(0.8, 95.4, 1.0)
        strip.label = f"front_trim_strip_{idx}"
        strip.material = materials.anodized("#C5CAD1")
        parts.append(strip)

    return bd.Compound(children=parts, label="front_controls")


@model
def lower_chassis():
    """Complete lower chassis subassembly."""
    return bd.Compound(
        children=[
            _build_lower_frame(),
            _build_feet(),
            _build_standoffs(),
            _build_front_controls(),
        ],
        label="lower_chassis",
    )


if __name__ == "__main__":
    lower_chassis()
