"""Unibody chassis, removable bottom cover with sapphire Unchip window, feet, and hinge lugs.

All parts share the exact datum coordinates from spec.py so every cavity, rabbet,
port cutout, hinge cove, and sapphire inspection window mates with zero interference.
"""

from __future__ import annotations

import math
import build123d as bd
from cad import model

import spec


def _rounded_rect_prism(width: float, depth: float, radius: float, z0: float, z1: float) -> bd.Solid:
    """Create a vertical rounded-rectangle prism spanning Z in [z0, z1]."""
    face = bd.RectangleRounded(width, depth, radius)
    solid = bd.extrude(face, amount=z1 - z0)
    return bd.Pos(0, 0, z0) * solid


def _rounded_rect_at(cx: float, cy: float, width: float, depth: float, radius: float, z0: float, z1: float) -> bd.Solid:
    return bd.Pos(cx, cy, 0) * _rounded_rect_prism(width, depth, radius, z0, z1)


@model
def lower_unibody():
    """CNC-sculpted Aluminum-Graphene composite lower unibody chassis (zero fan vents)."""
    # 1. Outer envelope prism Z = 1.0 .. 12.0
    body = _rounded_rect_prism(
        spec.LAPTOP_W, spec.LAPTOP_D, spec.CORNER_R, spec.BASE_Z0, spec.BASE_Z1
    )

    # Subtle sculpted lower perimeter bevel/fillet for sleek floating MacBook Pro silhouette
    bottom_edges = body.edges().filter_by(lambda e: abs(e.center().Z - spec.BASE_Z0) < 0.05)
    body = body.fillet(2.4, bottom_edges)

    # Crisp micro-chamfer along top palm-rest perimeter
    top_edges = body.edges().filter_by(lambda e: abs(e.center().Z - spec.BASE_Z1) < 0.05)
    body = body.chamfer(0.35, None, top_edges)

    # 2. Underside rabbet for removable bottom cover plate (Z = 1.0 .. 2.2)
    bot_rabbet = _rounded_rect_prism(
        spec.BOT_OPEN_W, spec.BOT_OPEN_D, spec.BOT_OPEN_R, spec.BASE_Z0 - 0.5, spec.BOT_COVER_Z1
    )

    # 3. Main interior cavity (X: -170..+170, Y: -116..+112, Z: 2.2 .. 10.6)
    cav_w = 2 * spec.CAVITY_X_HALF
    cav_d = spec.CAVITY_Y_REAR - spec.CAVITY_Y_FRONT
    cav_cy = (spec.CAVITY_Y_FRONT + spec.CAVITY_Y_REAR) / 2.0
    cavity = _rounded_rect_at(0.0, cav_cy, cav_w, cav_d, 8.0, spec.BOT_COVER_Z1 - 0.1, spec.CAVITY_Z_TOP)

    # 4. Top-deck cutouts (Keyboard through-well, Trackpad through-well, Speaker grille pockets)
    kb_cut = _rounded_rect_at(
        0.0, spec.KB_Y, spec.KB_W + 0.4, spec.KB_D + 0.4, spec.KB_R + 0.2,
        spec.CAVITY_Z_TOP - 0.2, spec.BASE_Z1 + 0.5,
    )
    tp_cut = _rounded_rect_at(
        0.0, spec.TRACKPAD_Y, spec.TRACKPAD_W + 0.4, spec.TRACKPAD_D + 0.4, 3.2,
        spec.CAVITY_Z_TOP - 0.2, spec.BASE_Z1 + 0.5,
    )
    spk_l_cut = _rounded_rect_at(
        -spec.SPK_GRILLE_X, spec.SPK_GRILLE_Y, spec.SPK_GRILLE_W + 0.4, spec.SPK_GRILLE_D + 0.4, 2.2,
        spec.BASE_Z1 - 0.60, spec.BASE_Z1 + 0.5,
    )
    spk_r_cut = _rounded_rect_at(
        spec.SPK_GRILLE_X, spec.SPK_GRILLE_Y, spec.SPK_GRILLE_W + 0.4, spec.SPK_GRILLE_D + 0.4, 2.2,
        spec.BASE_Z1 - 0.60, spec.BASE_Z1 + 0.5,
    )

    # 5. Front thumb-scoop notch at Y = -124.0 (smooth ergonomic recess for opening lid)
    scoop_w = 84.0
    scoop_d = 12.0
    scoop_cut = _rounded_rect_at(
        0.0, -spec.LAPTOP_D / 2.0 - 2.0, scoop_w, scoop_d, 5.5,
        spec.BASE_Z1 - 3.2, spec.BASE_Z1 + 0.5,
    )

    # 6. Rear cylindrical clutch cove centered on (HINGE_Y, HINGE_Z), R = REAR_COVE_R (5.8 mm)
    #    Plus clearance above HINGE_Z and behind HINGE_Y so the lid sweeps cleanly from 0..135 deg.
    cove_cyl = (
        bd.Pos(0.0, spec.HINGE_Y, spec.HINGE_Z)
        * bd.Rot(0, 90, 0)
        * bd.Cylinder(spec.REAR_COVE_R, spec.LAPTOP_W + 10.0)
    )
    cove_rear_top = bd.Pos(
        0.0, spec.HINGE_Y + 6.0, spec.HINGE_Z + 4.0
    ) * bd.Box(spec.LAPTOP_W + 10.0, 12.0, 14.0)
    cove_rear_back = bd.Pos(
        0.0, spec.HINGE_Y + spec.REAR_COVE_R / 2.0 + 3.0, spec.HINGE_Z - spec.REAR_COVE_R / 2.0
    ) * bd.Box(spec.LAPTOP_W + 10.0, spec.REAR_COVE_R + 6.0, spec.REAR_COVE_R + 0.1)

    # 7. Passive rear micro-radiator thermal channels along rear spine (Z = 3.2 .. 5.8, Y = +123.0 .. +124.5)
    #    Subtle passive dissipation grooves for the <15W graphene conduction bus (no fan vents!)
    rear_fin_cuts = []
    for k in range(3):
        zf = 3.6 + k * 0.9
        rear_fin_cuts.append(
            bd.Pos(0.0, spec.LAPTOP_D / 2.0, zf) * bd.Box(240.0, 1.8, 0.35)
        )

    # 8. Sidewall I/O port cutouts (Left X = -178, Right X = +178)
    #    Use explicit Plane(x_dir=(0,1,0), z_dir=(1,0,0)) so width maps to +Y, height to +Z, extrusion to +X!
    port_cuts = []
    # Left sidewall ports (extrude from X = -180.0 inward to X = -166.0)
    for name, (py, pw, ph) in spec.LEFT_PORTS.items():
        if name == "audio_35":
            c = (
                bd.Pos(-spec.LAPTOP_W / 2.0 + 4.0, py, spec.PORT_Z)
                * bd.Rot(0, 90, 0)
                * bd.Cylinder(ph / 2.0, 14.0)
            )
            port_cuts.append(c)
        else:
            r_port = min(ph / 2.0 - 0.15, 1.4)
            prof = bd.RectangleRounded(pw, ph, r_port)
            extr = bd.extrude(prof, amount=14.0)
            pl = bd.Plane(origin=(-spec.LAPTOP_W / 2.0 - 2.0, py, spec.PORT_Z), x_dir=(0, 1, 0), z_dir=(1, 0, 0))
            port_cuts.append(bd.Location(pl) * extr)

    # Right sidewall ports (extrude from X = +166.0 outward to X = +180.0)
    for name, (py, pw, ph) in spec.RIGHT_PORTS.items():
        r_port = min(ph / 2.0 - 0.15, 1.1)
        prof = bd.RectangleRounded(pw, ph, r_port)
        extr = bd.extrude(prof, amount=14.0)
        pl = bd.Plane(origin=(spec.LAPTOP_W / 2.0 - 12.0, py, spec.PORT_Z), x_dir=(0, 1, 0), z_dir=(1, 0, 0))
        port_cuts.append(bd.Location(pl) * extr)

    # Batch cut all internal cavities, cove, and ports cleanly
    all_cuts = [
        bot_rabbet, cavity, kb_cut, tp_cut, spk_l_cut, spk_r_cut,
        scoop_cut, cove_cyl, cove_rear_top, cove_rear_back,
        *rear_fin_cuts, *port_cuts,
    ]
    body = body - all_cuts

    # Extract largest solid in case any sliver formed
    solids = body.solids()
    assert len(solids) == 1, f"Expected 1 solid for lower_unibody, got {len(solids)}"
    body = solids[0]

    body.label = "lower_unibody"
    body.material = spec.mat_al_graphene_chassis()
    return body


@model
def bottom_cover():
    """Removable Aluminum-Graphene bottom cover plate with feet pockets & sapphire window opening."""
    plate = _rounded_rect_prism(
        spec.BOT_COVER_W, spec.BOT_COVER_D, spec.BOT_COVER_R,
        spec.BOT_COVER_Z0, spec.BOT_COVER_Z1,
    )

    # Chamfer outer bottom rim for flush aesthetic seam
    bot_edges = plate.edges().filter_by(lambda e: abs(e.center().Z - spec.BOT_COVER_Z0) < 0.05)
    plate = plate.chamfer(0.25, None, bot_edges)

    cuts = []
    # 4 recessed foot pockets (Z = 1.0 .. 1.5)
    for sx in (-1.0, 1.0):
        for fy in (spec.FEET_Y_FRONT, spec.FEET_Y_REAR):
            pocket = bd.Pos(sx * spec.FEET_X, fy, spec.BOT_COVER_Z0 + spec.FEET_POCKET_DEPTH / 2.0 - 0.1) * bd.Cylinder(
                spec.FEET_POCKET_R, spec.FEET_POCKET_DEPTH + 0.2
            )
            cuts.append(pocket)

    # Central opening for the gold-bezel Sapphire Inspection Window directly under the Unchip
    win_opening = _rounded_rect_at(
        spec.CORE_X, spec.CORE_Y, spec.WIN_BEZEL_W + 0.3, spec.WIN_BEZEL_D + 0.3, spec.WIN_BEZEL_R + 0.15,
        spec.BOT_COVER_Z0 - 0.2, spec.BOT_COVER_Z1 + 0.2,
    )
    cuts.append(win_opening)

    # Subtle micro-recessed perimeter fastener dimples (8 minimalist flush screws)
    for sx, sy in (
        (-130, -110), (-45, -110), (45, -110), (130, -110),
        (-130, 108), (-45, 108), (45, 108), (130, 108),
    ):
        dimple = bd.Pos(sx, sy, spec.BOT_COVER_Z0 + 0.15) * bd.Cylinder(1.2, 0.4)
        cuts.append(dimple)

    plate = plate - cuts
    solids = plate.solids()
    assert len(solids) == 1
    plate = solids[0]
    plate.label = "bottom_cover"
    plate.material = spec.mat_al_graphene_chassis()
    return plate


@model
def sapphire_window_assembly():
    """Gold-anodized retention bezel and flush optical Sapphire Inspection Window over the Unchip."""
    # Gold retention bezel fitting inside bottom_cover opening (Z = 1.02 .. 2.18)
    bezel_outer = _rounded_rect_at(
        spec.CORE_X, spec.CORE_Y, spec.WIN_BEZEL_W, spec.WIN_BEZEL_D, spec.WIN_BEZEL_R,
        spec.BOT_COVER_Z0 + 0.02, spec.BOT_COVER_Z1 - 0.02,
    )
    # Inner optical aperture through-hole
    bezel_inner = _rounded_rect_at(
        spec.CORE_X, spec.CORE_Y, spec.WIN_W - 2.0, spec.WIN_D - 2.0, spec.WIN_R - 1.0,
        spec.BOT_COVER_Z0 - 0.2, spec.BOT_COVER_Z1 + 0.2,
    )
    # Recessed shelf for sapphire glass pane (Z = 1.12 .. 2.25)
    glass_seat = _rounded_rect_at(
        spec.CORE_X, spec.CORE_Y, spec.WIN_W + 0.3, spec.WIN_D + 0.3, spec.WIN_R + 0.15,
        1.12, spec.BOT_COVER_Z1 + 0.2,
    )
    bezel = (bezel_outer - [bezel_inner, glass_seat]).solids()[0]
    bezel.label = "sapphire_window_bezel"
    bezel.material = spec.mat_gold_metallized()

    # Optical sapphire crystal pane (Z = 1.15 .. 1.95 -> 0.80 mm thick, 1.45 mm air gap to Unchip!)
    glass_pane = _rounded_rect_at(
        spec.CORE_X, spec.CORE_Y, spec.WIN_W, spec.WIN_D, spec.WIN_R,
        1.15, 1.95,
    )
    glass_pane.label = "sapphire_window_glass"
    glass_pane.material = spec.mat_sapphire_window()

    return bd.Compound(children=[bezel, glass_pane], label="sapphire_window_assembly")


@model
def rubber_feet():
    """Four recessed elastomer feet with machined anodized perimeter rings (Z = 0.0 .. 1.45)."""
    children = []
    idx = 1
    for sx in (-1.0, 1.0):
        for fy in (spec.FEET_Y_FRONT, spec.FEET_Y_REAR):
            cx = sx * spec.FEET_X
            # Elastomer pad seated at Z = 0.0 .. 1.45 (0.05 mm clear of pocket floor at 1.50)
            pad = bd.Pos(cx, fy, 0.725) * bd.Cylinder(spec.FEET_R - 1.2, 1.45)
            pad_bot = pad.edges().filter_by(lambda e: abs(e.center().Z) < 0.05)
            pad = pad.chamfer(0.35, None, pad_bot)
            pad.label = f"foot_pad_{idx}"
            pad.material = spec.mat_elastomer()

            # Machined outer metallic collar ring (Z = 0.25 .. 1.45)
            ring_out = bd.Pos(cx, fy, 0.85) * bd.Cylinder(spec.FEET_R, 1.20)
            ring_in = bd.Pos(cx, fy, 0.85) * bd.Cylinder(spec.FEET_R - 1.0, 1.50)
            ring = (ring_out - ring_in).solids()[0]
            ring.label = f"foot_ring_{idx}"
            ring.material = spec.mat_al_graphene_dark()

            children.extend([pad, ring])
            idx += 1

    return bd.Compound(children=children, label="rubber_feet")


@model
def base_hinge_lugs():
    """Twin Grade-5 Titanium stationary clutch hinge lugs extending forward-downward into the base spine.

    Positioned strictly in the mathematically unvisited sector phi in [-174 deg, -150 deg]
    relative to (HINGE_Y, HINGE_Z), guaranteeing zero interference across 0..135 deg lid travel.
    """
    children = []
    lug_w = spec.HINGE_LUG_X_OUT - spec.HINGE_LUG_X_IN  # 14.0 mm

    # Construct 2D YZ cross-section of lug (pin boss + angled forward-down arm anchored to spine wall)
    # Local 2D plane: X2 = dY (along +Y), Y2 = dZ (along +Z), origin at (HINGE_Y, HINGE_Z)
    phi_rad = math.radians(-162.0)  # Points forward (-Y) and slightly down (-Z)
    arm_len = 5.9                   # Reaches into base rear cove wall cleanly without crossing Y=114.5
    arm_half_t = 1.05               # Half-thickness perpendicular to arm (stays inside [-173, -151] deg!)
    dx = math.cos(phi_rad)
    dy = math.sin(phi_rad)
    nx = -dy
    ny = dx

    p0 = (0.0 + nx * arm_half_t, 0.0 + ny * arm_half_t)
    p1 = (arm_len * dx + nx * arm_half_t, arm_len * dy + ny * arm_half_t)
    p2 = (arm_len * dx - nx * arm_half_t, arm_len * dy - ny * arm_half_t)
    p3 = (0.0 - nx * arm_half_t, 0.0 - ny * arm_half_t)

    for side, sx in (("left", -1.0), ("right", 1.0)):
        cx = sx * (spec.HINGE_LUG_X_IN + lug_w / 2.0)

        # Cylindrical hinge collar around (HINGE_Y, HINGE_Z)
        collar = (
            bd.Pos(cx, spec.HINGE_Y, spec.HINGE_Z)
            * bd.Rot(0, 90, 0)
            * bd.Cylinder(spec.HINGE_LUG_R, lug_w)
        )

        # Forward-downward mounting arm in YZ plane, extruded along X
        arm_poly = bd.Polygon([p0, p1, p2, p3])
        arm_face = bd.make_face(arm_poly)
        arm_extr = bd.extrude(arm_face, amount=lug_w)
        # Map local (X2->+Y, Y2->+Z, Z2->+X): Plane.YZ has Xdir=+Y, Ydir=+Z, normal=+X
        arm_solid = (
            bd.Location(bd.Plane(origin=(cx - lug_w / 2.0, spec.HINGE_Y, spec.HINGE_Z), x_dir=(0, 1, 0), z_dir=(1, 0, 0)))
            * arm_extr
        )

        # Trim arm cleanly so it meets the cove cylinder (R = REAR_COVE_R) flush without penetrating lower_unibody!
        cove_limit = (
            bd.Pos(cx, spec.HINGE_Y, spec.HINGE_Z)
            * bd.Rot(0, 90, 0)
            * bd.Cylinder(spec.REAR_COVE_R - 0.05, lug_w + 1.0)
        )
        lug = ((collar + arm_solid) & cove_limit).solids()[0]
        lug.label = f"base_hinge_lug_{side}"
        lug.material = spec.mat_titanium_hinge()
        children.append(lug)

    return bd.Compound(children=children, label="base_hinge_lugs")


@model
def chassis_assembly():
    """Complete lower chassis sub-assembly (unibody, bottom cover, sapphire window, feet, hinge lugs)."""
    parts = [
        lower_unibody().shape,
        bottom_cover().shape,
        sapphire_window_assembly().shape,
        rubber_feet().shape,
        base_hinge_lugs().shape,
    ]
    return bd.Compound(children=parts, label="chassis_assembly")


if __name__ == "__main__":
    chassis_assembly()
