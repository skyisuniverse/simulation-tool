"""Reusable analytical cutaway structural shells, ring busbars, and vertical armored
power/data raceway builders shared by Super Heavy Booster and Starship Upper Stage.

All builders guarantee clean non-overlapping geometry with exact radial clearance bands.
"""

import math
import build123d as bd
from bd_materials import metals, plastics

import spec


def cutaway_cylinder(
    r_in: float,
    r_out: float,
    z_bot: float,
    z_top: float,
    start_deg: float = spec.CUTAWAY_START_DEG,
    span_deg: float = spec.CUTAWAY_SPAN_DEG,
) -> bd.Solid:
    """Build an exact cylindrical cutaway wall spanning [start_deg, start_deg + span_deg]."""
    if span_deg >= 359.9:
        outer = bd.Pos(0, 0, z_bot) * bd.Cylinder(
            r_out, z_top - z_bot, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
        )
        inner = bd.Pos(0, 0, z_bot - 1.0) * bd.Cylinder(
            r_in, z_top - z_bot + 2.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
        )
        return outer - inner

    a0 = math.radians(start_deg)
    a1 = math.radians(start_deg + span_deg)
    arc_out = bd.CenterArc((0.0, 0.0), r_out, start_deg, span_deg)
    arc_in = bd.CenterArc((0.0, 0.0), r_in, start_deg, span_deg)
    e1 = bd.Line((r_in * math.cos(a0), r_in * math.sin(a0)), (r_out * math.cos(a0), r_out * math.sin(a0)))
    e2 = bd.Line((r_out * math.cos(a1), r_out * math.sin(a1)), (r_in * math.cos(a1), r_in * math.sin(a1)))
    wire = bd.Wire([e1, arc_out, e2, arc_in])
    face = bd.Face(wire)
    return bd.Pos(0.0, 0.0, z_bot) * bd.extrude(face, z_top - z_bot)


def cutaway_dome(
    r_out: float,
    thickness: float,
    z_rim: float,
    dome_height: float,
    start_deg: float = spec.CUTAWAY_START_DEG,
    span_deg: float = spec.CUTAWAY_SPAN_DEG,
    dome_up: bool = True,
    r_hole: float = 0.0,
) -> bd.Solid:
    """Build a smooth revolved ellipsoidal cutaway dome (single analytical face, no banding)."""
    r_in = r_out - thickness
    h_out = dome_height
    h_in = max(dome_height - thickness, thickness)
    sign = 1.0 if dome_up else -1.0

    # Build 2D cross-section on XZ plane (X >= r_hole_min, Z relative to z_rim)
    # Use small center hole >= 20 mm to prevent degenerate revolution pole slivers
    r0 = max(r_hole, 40.0)
    # Sample smooth spline through exact ellipse points (13 points -> exact smooth B-spline face)
    n_pts = 13
    t_min = math.acos(min(r0 / r_out, 0.999))  # angle from equator (0) toward pole (pi/2)
    outer_pts = []
    inner_pts = []
    for i in range(n_pts):
        # parameter theta goes from 0 (equator at r_out) to t_max (near pole at r0)
        frac = i / (n_pts - 1)
        th_out = frac * t_min
        x_o = r_out * math.cos(th_out)
        z_o = sign * h_out * math.sin(th_out)
        outer_pts.append((x_o, 0.0, z_o))

        t_min_in = math.acos(min(r0 / r_in, 0.999))
        th_in = frac * t_min_in
        x_i = r_in * math.cos(th_in)
        z_i = sign * h_in * math.sin(th_in)
        inner_pts.append((x_i, 0.0, z_i))

    sp_out = bd.Spline(outer_pts)
    sp_in = bd.Spline(list(reversed(inner_pts)))
    cap_rim = bd.Line(inner_pts[0], outer_pts[0])
    cap_pole = bd.Line(outer_pts[-1], inner_pts[-1])
    wire = bd.Wire([cap_rim, sp_out, cap_pole, sp_in])
    face = bd.Face(wire)
    solid = bd.revolve(face, axis=bd.Axis.Z, revolution_arc=span_deg)
    return bd.Pos(0.0, 0.0, z_rim) * bd.Rot(0, 0, start_deg) * solid


def ring_busbar(
    radius: float,
    z_center: float,
    bar_w: float,
    bar_h: float,
    start_deg: float,
    span_deg: float,
) -> bd.Solid:
    """Build a crisp rectangular-section aerospace busbar arc revolved around Z."""
    # Rectangle in XZ plane centered at (radius, 0, z_center)
    face = bd.Plane.XZ * bd.Pos(radius, z_center) * bd.Rectangle(bar_w, bar_h)
    solid = bd.revolve(face, axis=bd.Axis.Z, revolution_arc=span_deg)
    return bd.Rot(0, 0, start_deg) * solid


def busbar_standoffs(
    label: str,
    radius: float,
    z_deck: float,
    z_bar_bot: float,
    angles_deg: tuple[float, ...],
    post_r: float = 28.0,
) -> bd.Compound:
    """Build insulated structural standoffs tying a ring busbar flush down to its supporting deck."""
    height = z_bar_bot - z_deck
    posts = []
    for idx, ang in enumerate(angles_deg):
        x, y = spec.polar_xy(radius, ang)
        p = bd.Pos(x, y, z_deck) * bd.Cylinder(
            post_r, height, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
        )
        p.label = f"{label}_post_{idx + 1}"
        p.material = metals.aluminum()
        p.color = spec.COLOR_HEATSINK_ALU
        posts.append(p)
    return bd.Compound(children=posts, label=label)


def radial_place(shape: bd.Shape, radius: float, angle_deg: float, z: float, face_inward: bool = True) -> bd.Shape:
    """Place a unit (bottom at Z=0, connector front toward -Y) at polar (radius, angle_deg, z)."""
    x, y = spec.polar_xy(radius, angle_deg)
    rot_z = (angle_deg - 90.0) if face_inward else (angle_deg + 90.0)
    return bd.Pos(x, y, z) * bd.Rot(0, 0, rot_z) * shape


def build_vertical_raceway(
    label: str,
    angle_deg: float,
    r_center: float,
    z_bot: float,
    z_top: float,
    z_junctions: tuple[float, ...] = (),
    clamp_pitch: float = 5500.0,
) -> bd.Compound:
    """Build a complete armored vertical Power & Data Raceway spine at (r_center, angle_deg).

    Local frame before polar placement:
    - Local +Y = radially outward toward hull wall (backing tray at Y = +40..+80)
    - Local -Y = radially inward toward tanks/open interior (conduits at Y = -10, R <= 38 -> Y in [-48, +28])
    - Local X  = tangential along hull circumference (-230..+230 mm)
    """
    length = z_top - z_bot
    children = []

    # 1. Armored U-channel stainless/aluminum backing tray (Y = +40..+82, X = -235..+235)
    tray_back = bd.Pos(0.0, 62.0, z_bot) * bd.Box(
        470.0, 40.0, length, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    flange_l = bd.Pos(-222.0, 12.0, z_bot) * bd.Box(
        26.0, 60.0, length, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    flange_r = bd.Pos(222.0, 12.0, z_bot) * bd.Box(
        26.0, 60.0, length, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    tray = tray_back + flange_l + flange_r
    # Add periodic insulating clamp cross-bars (Y = +28..+42, zero overlap with conduits at Y <= +28)
    z_c = z_bot + 1200.0
    while z_c < z_top - 800.0:
        clamp = bd.Pos(0.0, 35.0, z_c) * bd.Box(
            416.0, 14.0, 90.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.CENTER)
        )
        tray = tray + clamp
        z_c += clamp_pitch
    tray.label = f"{label}_armored_tray"
    tray.material = metals.stainless()
    tray.color = spec.COLOR_RING_FRAME
    children.append(tray)

    # 2. Twin 800V HV Primary DC Trunk Conduits (HV Safety Orange, u = -155 and -55, R = 36 -> Y in [-46, +26])
    hv_pos = bd.Pos(-155.0, -10.0, z_bot) * bd.Cylinder(
        36.0, length, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    hv_neg = bd.Pos(-55.0, -10.0, z_bot) * bd.Cylinder(
        36.0, length, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    hv_pos.label = f"{label}_hv800v_pos"
    hv_neg.label = f"{label}_hv800v_neg"
    for c in (hv_pos, hv_neg):
        c.material = plastics.peek()
        c.color = spec.COLOR_HV_ORANGE
    children.extend([hv_pos, hv_neg])

    # 3. 48V Avionics Power Trunk Conduit (Electric Blue, u = +50, R = 30 -> Y in [-40, +20])
    lv_bus = bd.Pos(50.0, -10.0, z_bot) * bd.Cylinder(
        30.0, length, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    lv_bus.label = f"{label}_lv48v_trunk"
    lv_bus.material = plastics.peek()
    lv_bus.color = spec.COLOR_LV_BLUE
    children.append(lv_bus)

    # 4. Triple-Redundant Ethernet / Telemetry Trunk (Data Yellow, u = +145, R = 24 -> Y in [-34, +14])
    data_bus = bd.Pos(145.0, -10.0, z_bot) * bd.Cylinder(
        24.0, length, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    data_bus.label = f"{label}_data_trunk"
    data_bus.material = plastics.abs_()
    data_bus.color = spec.COLOR_DATA_YELLOW
    children.append(data_bus)

    # 5. Mid-Body Propellant Gauging & Valve Sensor Junction Boxes (placed strictly in R = 4062..4158)
    for idx, zj in enumerate(z_junctions):
        jbox = bd.Pos(20.0, -92.0, zj) * bd.Box(
            360.0, 80.0, 560.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.CENTER)
        )
        jbox.label = f"{label}_sensor_jbox_{idx + 1}"
        jbox.material = metals.aluminum()
        jbox.color = spec.COLOR_AVIONICS_BODY
        children.append(jbox)

        # Yellow sensor tap strip on front face of junction box (Y = -132..-148 -> R = 4062..4078 > R_TANK_OUT 4050)
        jcap = bd.Pos(20.0, -140.0, zj) * bd.Box(
            260.0, 16.0, 140.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.CENTER)
        )
        jcap.label = f"{label}_jbox_port_{idx + 1}"
        jcap.material = plastics.abs_()
        jcap.color = spec.COLOR_DATA_YELLOW
        children.append(jcap)

    local_comp = bd.Compound(children=children, label=label)
    # Place at (r_center, angle_deg) with local +Y pointing radially outward (rot_z = angle_deg - 90)
    x, y = spec.polar_xy(r_center, angle_deg)
    placed = bd.Pos(x, y, 0.0) * bd.Rot(0, 0, angle_deg - 90.0) * local_comp
    placed.label = label
    return placed
