"""Ergonomic clamshell enclosure, rugged yellow bumpers, and TPE grip overmold.

Sculpted two-piece injection-molded PC/ABS clamshell housing (housing_left,
housing_right) with hollow analytical barrel, nose optical aperture, rounded
side heatsink recess pockets, 46-deg inclined display bay, hollow pistol grip
battery well, recessed trigger pocket, conformal high-visibility SPECTRO yellow
impact bumpers, anti-slip TPE elastomer grip panels, sealed IP52 I/O port flap,
and rounded stainless wrist lanyard loop.
"""

import build123d as bd
from bd_materials import metals, plastics
from cad import model

from lib.spec import (
    BATTERY_FOOT_HEIGHT,
    BATTERY_STEM_DEPTH,
    BATTERY_STEM_LENGTH,
    BATTERY_STEM_WIDTH,
    COLOR_HOUSING_DARK,
    COLOR_HOUSING_MID,
    COLOR_RUBBER_GRIP,
    COLOR_SPECTRO_YELLOW,
    COLOR_STAINLESS,
    DISPLAY_BEZEL_LENGTH,
    DISPLAY_NORMAL,
    DISPLAY_UP,
    GRIP_FWD,
    GRIP_UP,
    NOSE_IN,
    NOSE_PLATE_THICKNESS,
    display_point,
    grip_point,
    nose_point,
)


def _grip_plane(s: float) -> bd.Plane:
    """Plane perpendicular to GRIP_UP at distance s from GRIP_BASE_ORIGIN."""
    return bd.Plane(origin=grip_point(s), x_dir=GRIP_FWD, z_dir=GRIP_UP)


def _nose_plane(u: float) -> bd.Plane:
    """Plane normal to NOSE_IN at depth u behind SAMPLE_SPOT."""
    return bd.Plane(origin=nose_point(u), x_dir=(0.0, 1.0, 0.0), z_dir=NOSE_IN)


def _display_plane(n: float, s: float = 0.0) -> bd.Plane:
    """Plane parallel to the 46-deg display face.

    Local +X = DISPLAY_UP (up the screen), local +Y = +Y (left), local +Z = DISPLAY_NORMAL.
    """
    return bd.Plane(origin=display_point(s, 0.0, n), x_dir=DISPLAY_UP, z_dir=DISPLAY_NORMAL)


def _barrel_loft(wall_inset: float = 0.0) -> bd.Solid:
    """Smooth 6-station loft for the main analytical barrel and rear display head."""
    stations = [
        (-82.0, 84.0, 166.0, 240.0, 10.0),
        (-32.0, 86.0, 158.0, 269.0, 11.0),
        (16.0, 84.0, 158.0, 270.0, 11.0),
        (64.0, 72.0, 163.0, 259.0, 10.0),
        (108.0, 56.0, 171.0, 241.0, 8.0),
        (154.0, 44.0, 178.0, 223.0, 6.0),
    ]
    sections = []
    for x, wy, zb, zt, r in stations:
        w_adj = max(wy - 2.0 * wall_inset, 12.0)
        h_adj = max((zt - zb) - 2.0 * wall_inset, 12.0)
        r_adj = max(min(r - 0.5 * wall_inset, 0.45 * min(w_adj, h_adj)), 2.0)
        zc = 0.5 * (zb + zt)
        pl = bd.Plane(origin=(x, 0.0, zc), x_dir=(0.0, 1.0, 0.0), z_dir=(1.0, 0.0, 0.0))
        sections.append(pl * bd.RectangleRounded(w_adj, h_adj, r_adj))
    return bd.loft(sections, ruled=False)


def _grip_loft(wall_inset: float = 0.0) -> bd.Solid:
    """Ergonomic pistol grip loft along GRIP_UP with palm swell and barrel flare."""
    stations = [
        (-10.0, 52.0, 44.0, 0.0, 12.0),
        (28.0, 47.0, 41.0, -1.5, 12.0),
        (72.0, 52.0, 43.0, -2.5, 13.0),
        (112.0, 58.0, 48.0, 2.0, 14.0),
        (138.0, 68.0, 56.0, 4.0, 14.0),
    ]
    sections = []
    for s, df, wy, foff, r in stations:
        d_adj = max(df - 2.0 * wall_inset, 10.0)
        w_adj = max(wy - 2.0 * wall_inset, 10.0)
        r_adj = max(min(r - 0.5 * wall_inset, 0.45 * min(d_adj, w_adj)), 2.0)
        pl = _grip_plane(s)
        sections.append(pl * bd.Pos(foff, 0.0) * bd.RectangleRounded(d_adj, w_adj, r_adj))
    return bd.loft(sections, ruled=False)


def _build_outer_envelope() -> bd.Solid:
    """Construct the trimmed outer skin solid before hollowing and clamshell split."""
    barrel = _barrel_loft(wall_inset=0.0)

    # Trim front flush with rear face of stainless wear plate (u = NOSE_PLATE_THICKNESS)
    front_trim = bd.extrude(
        _nose_plane(NOSE_PLATE_THICKNESS) * bd.Rectangle(140.0, 140.0),
        -40.0,
    )
    # Trim entire rear-top face cleanly at n = -2.0 along DISPLAY_NORMAL
    display_trim = bd.extrude(
        _display_plane(-2.0, s=0.5 * DISPLAY_BEZEL_LENGTH) * bd.Rectangle(320.0, 180.0),
        80.0,
    )
    # Trim chin underside cleanly so there is no sharp lower spike behind X = -74
    chin_trim = bd.Pos(-104.0, 0.0, 174.0) * bd.Box(60.0, 140.0, 120.0)
    # Keep top crown strictly <= 270.0 mm
    top_trim = bd.Pos(0.0, 0.0, 285.0) * bd.Box(300.0, 140.0, 30.0)
    # Smooth ergonomic rear thumb-web undercut between grip backstrap and display chin
    thumb_cut = (
        bd.Pos(-58.0, 0.0, 145.0)
        * bd.Rot(90.0, 0.0, 0.0)
        * bd.Cylinder(19.0, 130.0)
    )
    barrel = barrel - [front_trim, display_trim, chin_trim, top_trim, thumb_cut]

    # Pistol grip trimmed flat on Z = BATTERY_FOOT_HEIGHT (34.0 mm)
    grip = _grip_loft(wall_inset=0.0)
    bot_trim = bd.Pos(-30.0, 0.0, BATTERY_FOOT_HEIGHT - 25.0) * bd.Box(160.0, 100.0, 50.0)
    grip = grip - bot_trim

    # Forward trigger guard brow / finger shelf under the barrel
    brow_pts = [
        (6.0, 149.0),
        (52.0, 154.0),
        (62.0, 162.0),
        (62.0, 174.0),
        (6.0, 174.0),
    ]
    brow_face = bd.Plane.XZ * bd.Polygon(*brow_pts)
    brow = bd.extrude(brow_face, 23.0, both=True)
    brow = brow.fillet(4.0, brow.edges().filter_by(bd.Axis.Y))

    return barrel + grip + brow


def _heatsink_pocket_cut(side_sign: float) -> bd.Solid:
    """Rounded recess pocket on left (+1) or right (-1) barrel flank for passive radiator."""
    pl = bd.Plane(
        origin=(54.0, side_sign * 27.5, 208.0),
        x_dir=(1.0, 0.0, 0.0),
        z_dir=(0.0, side_sign, 0.0),
    )
    return bd.extrude(pl * bd.RectangleRounded(56.0, 40.0, 6.0), 30.0)


def build_housing_assembly() -> bd.Compound:
    """Build the split clamshell housing, yellow shock bumpers, TPE grips, and accessories."""
    outer = _build_outer_envelope()

    # ------------------------------------------------------------------
    # 1. Hollow interior cavities & functional external pockets
    # ------------------------------------------------------------------
    barrel_cav = _barrel_loft(wall_inset=4.5)
    cav_front_trim = bd.extrude(
        _nose_plane(4.0) * bd.Rectangle(140.0, 140.0),
        -40.0,
    )
    cav_disp_trim = bd.extrude(
        _display_plane(-6.0, s=0.5 * DISPLAY_BEZEL_LENGTH) * bd.Rectangle(320.0, 180.0),
        80.0,
    )
    barrel_cav = barrel_cav - [cav_front_trim, cav_disp_trim]

    # Front nose opening through the front wall into the optical chamber
    nose_aperture = bd.extrude(
        _nose_plane(2.0) * bd.RectangleRounded(34.0, 34.0, 4.0),
        22.0,
    )

    # Rear display & keypad seating bay cut into the 46-deg display plane
    disp_bay = bd.extrude(
        _display_plane(-14.0, s=66.0) * bd.RectangleRounded(112.0, 64.0, 5.5),
        22.0,
    )

    # Rounded left & right passive aluminum heatsink recess pockets on mid-barrel flanks
    hs_pocket_l = _heatsink_pocket_cut(1.0)
    hs_pocket_r = _heatsink_pocket_cut(-1.0)

    # Hollow pistol grip battery stem well (1.2 mm radial clearance all around)
    bat_cav_bot = _grip_plane(-6.0) * bd.RectangleRounded(
        BATTERY_STEM_DEPTH + 2.4, BATTERY_STEM_WIDTH + 2.4, 6.0
    )
    bat_cav_top = _grip_plane(BATTERY_STEM_LENGTH + 8.0) * bd.RectangleRounded(
        BATTERY_STEM_DEPTH + 1.6, BATTERY_STEM_WIDTH + 1.6, 5.5
    )
    battery_well = bd.loft([bat_cav_bot, bat_cav_top], ruled=True)

    # Upper grip wiring conduit from top of battery well into main barrel electronics bay
    wire_bot = _grip_plane(BATTERY_STEM_LENGTH + 4.0) * bd.RectangleRounded(22.0, 18.0, 4.0)
    wire_top = _grip_plane(136.0) * bd.RectangleRounded(28.0, 26.0, 5.0)
    wire_channel = bd.loft([wire_bot, wire_top], ruled=True)

    # Recessed trigger slot pocket on upper frontstrap (clears 14 mm trigger blade + pivot)
    trigger_slot = bd.Pos(20.0, 0.0, 130.0) * bd.Box(38.0, 17.5, 44.0)

    hollow_shell = outer - [
        barrel_cav,
        nose_aperture,
        disp_bay,
        hs_pocket_l,
        hs_pocket_r,
        battery_well,
        wire_channel,
        trigger_slot,
    ]

    # Split into left (+Y) and right (-Y) clamshell halves with crisp 0.16 mm parting seam
    half_pos = bd.Pos(35.0, 60.08, 150.0) * bd.Box(320.0, 120.0, 320.0)
    half_neg = bd.Pos(35.0, -60.08, 150.0) * bd.Box(320.0, 120.0, 320.0)

    housing_left = hollow_shell & half_pos
    housing_right = hollow_shell & half_neg
    assert housing_left.solids() and housing_right.solids(), "Clamshell split failed"

    housing_left.label = "housing_left"
    housing_left.material = plastics.abs_()
    housing_left.material.pbr = housing_left.material.pbr.override(roughness=0.48)
    housing_left.color = COLOR_HOUSING_DARK

    housing_right.label = "housing_right"
    housing_right.material = plastics.abs_()
    housing_right.material.pbr = housing_right.material.pbr.override(roughness=0.48)
    housing_right.color = COLOR_HOUSING_DARK

    # ------------------------------------------------------------------
    # 2. High-Visibility SPECTRO Yellow Protective Side Shrouds / Bumpers
    #    Sculpted rounded armor framing the display head (93.0 mm total width)
    #    and sweeping smoothly along the upper barrel shoulders!
    # ------------------------------------------------------------------
    bumper_outer = _barrel_loft(wall_inset=-3.5)
    bumper_disp_trim = bd.extrude(
        _display_plane(2.5, s=0.5 * DISPLAY_BEZEL_LENGTH) * bd.Rectangle(320.0, 180.0),
        80.0,
    )
    bumper_chin_trim = bd.Pos(-106.0, 0.0, 174.0) * bd.Box(60.0, 140.0, 120.0)
    bumper_top_trim = bd.Pos(0.0, 0.0, 285.0) * bd.Box(300.0, 140.0, 30.0)
    thumb_cut = (
        bd.Pos(-58.0, 0.0, 145.0)
        * bd.Rot(90.0, 0.0, 0.0)
        * bd.Cylinder(19.0, 140.0)
    )

    armor_pts = [
        (-77.0, 174.0),
        (-54.0, 165.0),
        (-28.0, 172.0),
        (16.0, 232.0),
        (92.0, 232.0),
        (114.0, 224.0),
        (114.0, 252.0),
        (28.0, 272.0),
        (10.0, 272.0),
        (-77.0, 186.0),
    ]
    armor_face = bd.Plane.XZ * bd.Polygon(*armor_pts)
    armor_face = bd.fillet(armor_face.vertices(), 5.0)
    armor_mask = bd.extrude(armor_face, 56.0, both=True)

    # Keep bumpers on the outer flanks (|Y| >= 32.5 mm) so the 64 mm display bezel frames cleanly
    center_keepout = bd.Pos(10.0, 0.0, 220.0) * bd.Box(260.0, 65.0, 140.0)
    bumper_both = (bumper_outer & armor_mask) - [
        outer,
        bumper_disp_trim,
        bumper_chin_trim,
        bumper_top_trim,
        thumb_cut,
        center_keepout,
        hs_pocket_l,
        hs_pocket_r,
    ]
    bumper_left = bumper_both & half_pos
    bumper_right = bumper_both & half_neg

    bumper_left.label = "bumper_yellow_left"
    bumper_left.material = plastics.tpu()
    bumper_left.material.pbr = bumper_left.material.pbr.override(roughness=0.42)
    bumper_left.color = COLOR_SPECTRO_YELLOW

    bumper_right.label = "bumper_yellow_right"
    bumper_right.material = plastics.tpu()
    bumper_right.material.pbr = bumper_right.material.pbr.override(roughness=0.42)
    bumper_right.color = COLOR_SPECTRO_YELLOW

    # High-vis yellow protective nose shroud collar behind the stainless wear plate
    nose_collar_outer = _barrel_loft(wall_inset=-2.0)
    nose_collar_slice = bd.extrude(
        _nose_plane(4.5) * bd.Rectangle(120.0, 120.0),
        12.0,
    )
    nose_collar = (nose_collar_outer & nose_collar_slice) - outer
    nose_collar.label = "nose_bumper_yellow"
    nose_collar.material = plastics.tpu()
    nose_collar.material.pbr = nose_collar.material.pbr.override(roughness=0.42)
    nose_collar.color = COLOR_SPECTRO_YELLOW

    # ------------------------------------------------------------------
    # 3. Overmolded Matte-Black TPE Ergonomic Grip Panels
    # ------------------------------------------------------------------
    grip_thick = _grip_loft(wall_inset=-1.5)
    rear_mask = bd.extrude(
        _grip_plane(18.0) * bd.Pos(-22.0, 0.0) * bd.Rectangle(32.0, 52.0),
        86.0,
    )
    grip_overmold_rear = (grip_thick & rear_mask) - outer
    grooves = []
    for gs in range(26, 98, 9):
        gp = grip_point(gs, fwd=-28.5)
        grooves.append(
            bd.Pos(gp) * bd.Rot(0.0, 14.0, 0.0) * bd.Box(4.0, 34.0, 2.2)
        )
    grip_overmold_rear = grip_overmold_rear - grooves
    grip_overmold_rear.label = "grip_overmold_rear"
    grip_overmold_rear.material = plastics.tpu()
    grip_overmold_rear.material.pbr = grip_overmold_rear.material.pbr.override(roughness=0.78)
    grip_overmold_rear.color = COLOR_RUBBER_GRIP

    front_mask = bd.extrude(
        _grip_plane(12.0) * bd.Pos(22.0, 0.0) * bd.Rectangle(28.0, 46.0),
        54.0,
    )
    grip_overmold_front = (grip_thick & front_mask) - outer
    grip_overmold_front.label = "grip_overmold_front"
    grip_overmold_front.material = plastics.tpu()
    grip_overmold_front.material.pbr = grip_overmold_front.material.pbr.override(roughness=0.78)
    grip_overmold_front.color = COLOR_RUBBER_GRIP

    # ------------------------------------------------------------------
    # 4. Left-Side Sealed IP52 I/O Port Cover (USB-C / DC Power / microSD)
    #    Positioned cleanly on the dark lower-left chassis belly below bumper
    # ------------------------------------------------------------------
    port_flap_raw = _barrel_loft(wall_inset=-2.0)
    port_pl = bd.Plane(origin=(-4.0, 32.0, 178.0), x_dir=(1.0, 0.0, 0.0), z_dir=(0.0, 1.0, 0.0))
    port_flap_mask = bd.extrude(port_pl * bd.RectangleRounded(28.0, 16.0, 4.0), 22.0)
    io_port_cover = (port_flap_raw & port_flap_mask) - [outer, bumper_left, hs_pocket_l]
    assert io_port_cover.solids(), "I/O port cover became empty"
    io_port_cover.label = "io_port_cover_ip52"
    io_port_cover.material = plastics.tpu()
    io_port_cover.material.pbr = io_port_cover.material.pbr.override(roughness=0.70)
    io_port_cover.color = COLOR_HOUSING_MID

    # ------------------------------------------------------------------
    # 5. Rounded Stainless Wrist-Lanyard Anchor Loop at Lower Rear Heel
    # ------------------------------------------------------------------
    lp = grip_point(8.5, fwd=-25.5)
    lan_pl = bd.Plane(origin=lp, x_dir=(0.0, 1.0, 0.0), z_dir=GRIP_UP)
    lanyard_outer = bd.extrude(lan_pl * bd.RectangleRounded(18.0, 12.0, 4.0), 6.5, both=True)
    lanyard_hole = bd.extrude(
        lan_pl * bd.Pos(0.0, -2.5) * bd.RectangleRounded(11.0, 5.5, 2.0), 8.0, both=True
    )
    lanyard_ring = (lanyard_outer - lanyard_hole) - [outer, grip_overmold_rear]
    lanyard_ring.label = "lanyard_loop"
    lanyard_ring.material = metals.stainless()
    lanyard_ring.color = COLOR_STAINLESS

    return bd.Compound(
        children=[
            housing_left,
            housing_right,
            bumper_left,
            bumper_right,
            nose_collar,
            grip_overmold_rear,
            grip_overmold_front,
            io_port_cover,
            lanyard_ring,
        ],
        label="housing_assembly",
    )


@model
def housing():
    """Main sculpted clamshell housing, bumpers, and ergonomic grip subassembly."""
    asm = build_housing_assembly()
    bb = asm.bounding_box()
    assert bb.max.Z <= 270.5, f"Housing Z exceeded 270 mm: {bb.max.Z}"
    assert abs(bb.size.Y - 93.0) < 2.0, f"Housing width should be ~93 mm, got {bb.size.Y}"
    return asm


if __name__ == "__main__":
    housing()
