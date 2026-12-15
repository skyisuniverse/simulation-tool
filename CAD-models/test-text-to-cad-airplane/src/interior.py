"""Luxury minimalist 4-seat EV cabin interior for the Aether EV-4.

Includes sculpted cabin floor, pressure bulkheads, 4 two-tone ergonomic bucket
seats, wraparound carbon flight deck glareshield, dual panoramic glass-cockpit
avionics screens, twin side-stick flight controls, and center console with
electric power throttle quadrant.
"""

import math

import build123d as bd
from cad import model
from cad.build123d import memo

import spec


def _hull_half_w_at(x: float, z: float, inset: float = 55.0) -> float:
    """Return safe interior half-width inside the fuselage wall at (x, z)."""
    half_w, z_top, z_bot, z_bias, n_top, n_bot = spec.interp_fuselage(x)
    hw = max(20.0, half_w - inset)
    zt = z_top - inset
    zb = z_bot + inset
    z_mid = 0.5 * (zt + zb) + z_bias
    if z >= z_mid:
        h = max(10.0, zt - z_mid)
        s = min(0.98, (z - z_mid) / h)
        n = n_top
    else:
        h = max(10.0, z_mid - zb)
        s = min(0.98, (z_mid - z) / h)
        n = n_bot
    return hw * ((1.0 - s ** n) ** (1.0 / n))


def _build_bucket_seat(x_ref: float, y_ref: float, z_floor: float, tag: str):
    """Build a sculpted two-tone luxury aviation bucket seat (cream leather + slate shell)."""
    # Sculpted outer carbon/slate shell profile in XZ (local origin at seat bottom rear)
    with bd.BuildSketch(bd.Plane.XZ) as sk_shell:
        bd.Polygon(
            (-210.0,   15.0),
            ( 240.0,   15.0),
            ( 265.0,  110.0),
            (  35.0,  110.0),
            (-115.0,  575.0),
            (-175.0,  715.0),
            (-245.0,  700.0),
            (-265.0,  550.0),
            align=None,
        )
        bd.fillet(sk_shell.vertices(), 24.0)
    shell_base = bd.extrude(sk_shell.sketch.faces()[0], amount=205.0, both=True)

    # Recessed inner cushion contour (cream leather) slightly proud on top/front
    with bd.BuildSketch(bd.Plane.XZ) as sk_cush:
        bd.Polygon(
            (-165.0,  105.0),
            ( 235.0,  110.0),
            ( 220.0,  165.0),
            (  25.0,  165.0),
            ( -95.0,  560.0),
            (-145.0,  695.0),
            (-195.0,  680.0),
            (-150.0,  545.0),
            align=None,
        )
        bd.fillet(sk_cush.vertices(), 18.0)
    cushion = bd.extrude(sk_cush.sketch.faces()[0], amount=168.0, both=True)
    # Subtract shell from cushion or cushion from shell so zero overlap!
    shell_clean = shell_base - cushion

    # Sleek metallic seat rail pedestal resting cleanly on z_floor (1 mm clearance above floor)
    pedestal = bd.Pos(10.0, 0.0, 8.0) * bd.Box(320.0, 260.0, 14.0)
    pedestal = pedestal - shell_clean

    loc = bd.Pos(x_ref, y_ref, z_floor + 1.0)
    shell_clean = loc * shell_clean
    cushion = loc * cushion
    pedestal = loc * pedestal

    spec.apply_finish(shell_clean, spec.mat_seat_slate, f"seat_shell_{tag}")
    spec.apply_finish(cushion, spec.mat_leather, f"seat_cushion_{tag}")
    spec.apply_finish(pedestal, spec.mat_titanium, f"seat_rail_{tag}")
    return [shell_clean, cushion, pedestal]


def _build_flight_deck(z_floor: float):
    """Minimalist wraparound EV cockpit dashboard, dual glass displays, center console & yokes."""
    parts = []

    # 1. Sculpted wraparound carbon glareshield & dash panel (X = 1150..1460)
    with bd.BuildSketch(bd.Plane.XZ) as sk_dash:
        bd.Polygon(
            (1470.0, 1185.0),
            (1165.0, 1185.0),
            (1125.0, 1345.0),
            (1185.0, 1385.0),
            (1450.0, 1380.0),
            align=None,
        )
        bd.fillet(sk_dash.vertices(), 22.0)
    dash_w = min(_hull_half_w_at(1470.0, 1340.0, 62.0), _hull_half_w_at(1150.0, 1200.0, 62.0))
    dash = bd.extrude(sk_dash.sketch.faces()[0], amount=dash_w, both=True)
    spec.apply_finish(dash, spec.mat_carbon_dark, "cockpit_dashboard")
    parts.append(dash)

    # 2. Dual panoramic glass-cockpit avionics screens (floating slim bezels aft of dash face)
    for side, y_off in (("port", 235.0), ("stbd", -235.0)):
        tilt = bd.Pos(1118.0, y_off, 1295.0) * bd.Rot(0, -14, 0)
        bezel = tilt * bd.Box(16.0, 310.0, 175.0)
        # Bezel spans X = -8..+8 in local frame; mount screen cleanly on aft (-X) face at -10.5 (-12.5..-8.5)
        screen = tilt * bd.Pos(-10.5, 0.0, 0.0) * bd.Box(4.0, 290.0, 155.0)
        spec.apply_finish(bezel, spec.mat_titanium, f"avionics_bezel_{side}")
        spec.apply_finish(screen, spec.mat_avionics_screen, f"avionics_screen_{side}")
        parts.extend([bezel, screen])

    # 3. Sculpted minimalist center console between seats (54 mm half-width clears rear seats at |Y|=65 mm!)
    with bd.BuildSketch(bd.Plane.XZ) as sk_con:
        bd.Polygon(
            (1155.0, z_floor + 2.0),
            (-520.0, z_floor + 2.0),
            (-480.0, z_floor + 165.0),
            (1030.0, z_floor + 190.0),
            (1155.0, z_floor + 295.0),
            align=None,
        )
        bd.fillet(sk_con.vertices(), 18.0)
    console = bd.extrude(sk_con.sketch.faces()[0], amount=54.0, both=True)
    spec.apply_finish(console, spec.mat_carbon_matte, "center_console")
    parts.append(console)

    # 4. Twin electric motor thrust lever (EV power quadrant on console, trimmed cleanly for zero overlap)
    lever_base = (bd.Pos(915.0, 0.0, z_floor + 198.0) * bd.Box(140.0, 88.0, 16.0)) - console
    lever_arm = (
        bd.Pos(925.0, 0.0, z_floor + 240.0) * bd.Rot(0, 18, 0) * bd.Box(18.0, 60.0, 76.0)
    ) - [console, lever_base]
    lever_grip = (
        bd.Pos(940.0, 0.0, z_floor + 280.0) * bd.Rot(90, 0, 0) * bd.Cylinder(14.0, 94.0)
    ) - lever_arm
    lever_cyan = bd.Pos(940.0, 0.0, z_floor + 296.5) * bd.Box(8.0, 68.0, 4.0)
    spec.apply_finish(lever_base, spec.mat_carbon_dark, "throttle_base")
    spec.apply_finish(lever_arm, spec.mat_titanium, "throttle_arm")
    spec.apply_finish(lever_grip, spec.mat_carbon_dark, "throttle_grip")
    spec.apply_finish(lever_cyan, spec.mat_cyan_accent, "throttle_led_bar")
    parts.extend([lever_base, lever_arm, lever_grip, lever_cyan])

    # 5. Twin ergonomic pilot flight control sticks (port & starboard, trimmed cleanly for zero overlap)
    for side, y_off in (("port", 280.0), ("stbd", -280.0)):
        stick_base = bd.Pos(965.0, y_off, z_floor + 20.0) * bd.Cylinder(32.0, 36.0)
        stick_shaft = (
            bd.Pos(950.0, y_off, z_floor + 165.0)
            * bd.Rot(0, -10, 0)
            * bd.Cylinder(13.0, 260.0)
        ) - stick_base
        stick_grip = (
            bd.Pos(925.0, y_off, z_floor + 315.0)
            * bd.Rot(0, -12, 0)
            * bd.Cylinder(20.0, 95.0)
        ) - stick_shaft
        spec.apply_finish(stick_base, spec.mat_carbon_dark, f"stick_base_{side}")
        spec.apply_finish(stick_shaft, spec.mat_titanium, f"stick_shaft_{side}")
        spec.apply_finish(stick_grip, spec.mat_carbon_dark, f"stick_grip_{side}")
        parts.extend([stick_base, stick_shaft, stick_grip])

    return parts


def _build_bulkhead(x_pos: float, thickness: float, label: str):
    """Cross-sectional cabin pressure bulkhead conforming cleanly inside the inner hull wall."""
    half_w, z_top, z_bot, z_bias, n_top, n_bot = spec.interp_fuselage(x_pos)
    pts_yz = spec.superellipse_points_yz(
        half_w, z_top, z_bot, z_bias, n_top, n_bot, num_pts=40, inset=48.0
    )
    pts_3d = [bd.Vector(x_pos, y, z) for y, z in pts_yz]
    face = bd.Face(bd.Wire([bd.Edge.make_spline(pts_3d, periodic=True)]))
    bh = bd.extrude(face, amount=thickness / 2.0, both=True)
    # Trim below cabin floor so it never touches the underfloor battery pack
    trim_above_floor = bd.Pos(x_pos, 0.0, 1450.0) * bd.Box(thickness + 20.0, 1600.0, 1140.0)
    bh = bh & trim_above_floor
    spec.apply_finish(bh, spec.mat_seat_slate, label)
    return bh


@memo
def _interior_parts():
    z_floor = spec.CABIN_FLOOR_Z

    # 1. Contoured cabin floor slab strictly inside the inner hull wall (Z = 855..875)
    floor_xs = [1520.0, 1100.0, 500.0, -100.0, -600.0, -960.0]
    right_pts = [(x, -_hull_half_w_at(x, z_floor - 20.0, inset=60.0)) for x in floor_xs]
    left_pts = [(x, _hull_half_w_at(x, z_floor - 20.0, inset=60.0)) for x in reversed(floor_xs)]
    with bd.BuildSketch(bd.Plane.XY.offset(z_floor - 20.0)) as sk_floor:
        bd.Polygon(*(right_pts + left_pts), align=None)
        bd.fillet(sk_floor.vertices(), 45.0)
    floor = bd.extrude(sk_floor.sketch.faces()[0], amount=20.0)
    spec.apply_finish(floor, spec.mat_seat_slate, "cabin_floor")

    parts = [floor]

    # 2. Forward & aft cabin bulkheads (closing the hollow fuselage volume cleanly)
    parts.append(_build_bulkhead(1550.0, 22.0, "bulkhead_forward"))
    parts.append(_build_bulkhead(-1000.0, 22.0, "bulkhead_aft"))

    # 3. Four luxury bucket seats (2 front pilot/copilot + 2 rear passenger)
    parts.extend(_build_bucket_seat(580.0, 285.0, z_floor, "front_port"))
    parts.extend(_build_bucket_seat(580.0, -285.0, z_floor, "front_stbd"))
    parts.extend(_build_bucket_seat(-280.0, 270.0, z_floor, "rear_port"))
    parts.extend(_build_bucket_seat(-280.0, -270.0, z_floor, "rear_stbd"))

    # 4. Wraparound EV flight deck, glass displays, center console & controls
    parts.extend(_build_flight_deck(z_floor))

    return bd.Compound(children=parts, label="interior")


@model
def interior():
    return _interior_parts()


if __name__ == "__main__":
    interior()
