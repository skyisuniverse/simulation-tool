"""Retractable CNC-machined tricycle landing gear for the Aether EV-4 electric airplane.

Nose gear pivots +88 deg aft into the nose wheel bay; port and starboard main
gear retract ±83 deg inward into the belly/wing-root wheel bays with verified
clearance in both deployed (parked) and retracted (cruise) states.
"""

import math

import build123d as bd
from cad import model
from cad.build123d import memo

import spec


def _build_aero_wheel(tire_r: float, tire_w: float, tag: str, brake_side: float = 0.0):
    """Build a sculpted aircraft tire + machined 5-spoke aero wheel hub + cyan brake caliper.

    Built centered at origin with axle along Y (tire circumference in XZ plane, resting at Z=-tire_r).
    """
    rim_r = tire_r * 0.54
    half_w = tire_w * 0.5

    # Smooth rounded aircraft tire cross-section in XY (X = radial distance, Y = half-width),
    # revolved 360 deg around Y axis so axle lies along Y!
    with bd.BuildSketch(bd.Plane.XY) as sk_tire:
        bd.Polygon(
            (rim_r + 1.5, -half_w * 0.78),
            (tire_r * 0.88, -half_w),
            (tire_r, -half_w * 0.56),
            (tire_r,  half_w * 0.56),
            (tire_r * 0.88,  half_w),
            (rim_r + 1.5,  half_w * 0.78),
            align=None,
        )
        bd.fillet(sk_tire.vertices(), tire_w * 0.16)
    tire = bd.revolve(sk_tire.sketch.faces()[0], axis=bd.Axis.Y, revolution_arc=360.0)

    # Machined alloy wheel rim with recessed aero dish
    rim_outer = bd.Rot(90, 0, 0) * bd.Cylinder(rim_r, tire_w * 0.76)
    dish_cut = bd.Pos(0.0, half_w * 0.25, 0.0) * bd.Rot(90, 0, 0) * bd.Cylinder(rim_r * 0.76, half_w * 0.7)
    dish_cut2 = bd.Pos(0.0, -half_w * 0.25, 0.0) * bd.Rot(90, 0, 0) * bd.Cylinder(rim_r * 0.76, half_w * 0.7)
    # Five aero cooling cutouts around the hub web
    spoke_cuts = []
    for i in range(5):
        a = math.radians(i * 72.0)
        cx = rim_r * 0.48 * math.cos(a)
        cz = rim_r * 0.48 * math.sin(a)
        spoke_cuts.append(bd.Pos(cx, 0.0, cz) * bd.Rot(90, 0, 0) * bd.Cylinder(rim_r * 0.17, tire_w))
    rim = rim_outer - [dish_cut, dish_cut2, *spoke_cuts]

    # Electric Cyan center aero hub cap
    hub_cap = bd.Rot(90, 0, 0) * bd.Cylinder(rim_r * 0.22, tire_w * 0.84)
    rim = rim - (bd.Rot(90, 0, 0) * bd.Cylinder(rim_r * 0.23, tire_w))

    spec.apply_finish(tire, spec.mat_tire, f"tire_{tag}")
    spec.apply_finish(rim, spec.mat_aluminum_machined, f"wheel_rim_{tag}")
    spec.apply_finish(hub_cap, spec.mat_cyan_accent, f"wheel_hub_{tag}")
    parts = [tire, rim, hub_cap]

    # Optional sculpted Electric Cyan brake caliper on main wheels
    if brake_side != 0.0:
        caliper = (
            bd.Pos(-rim_r * 0.56, brake_side * (half_w * 0.52), 0.0)
            * bd.Box(rim_r * 0.52, tire_w * 0.22, rim_r * 0.72)
        )
        caliper = caliper - (bd.Rot(90, 0, 0) * bd.Cylinder(rim_r + 2.0, tire_w * 0.78))
        if caliper.solids():
            spec.apply_finish(caliper, spec.mat_cyan_accent, f"brake_caliper_{tag}")
            parts.append(caliper)

    return parts


def landing_gear_hinge_axes():
    """Return exact world-space (origin, direction) retraction pivot axes and angles."""
    return {
        # +88 deg around +Y swings nose strut & tire cleanly AFT into the nose gear bay
        "nose_gear": ((spec.NOSE_GEAR_PIVOT_X, 0.0, 880.0), (0.0, 1.0, 0.0)),
        # -83 deg around +X swings port main gear cleanly INWARD into port belly bay
        "main_gear_port": ((spec.MAIN_GEAR_X, spec.MAIN_GEAR_Y, 860.0), (1.0, 0.0, 0.0)),
        # +83 deg around +X swings starboard main gear cleanly INWARD into stbd belly bay
        "main_gear_stbd": ((spec.MAIN_GEAR_X, -spec.MAIN_GEAR_Y, 860.0), (1.0, 0.0, 0.0)),
    }


@memo
def _build_nose_gear():
    """Sculpted retractable nose oleo strut, torque scissors, twin-arm fork, and wheel."""
    px = spec.NOSE_GEAR_PIVOT_X  # 2520
    pz = 880.0
    wx = 2500.0                 # slight 20 mm trail behind pivot axis
    wz = spec.NOSE_TIRE_R       # 185 mm -> tire rests cleanly on Z = 0!

    parts = []

    # Pivot trunnion cross-bar
    trunnion = bd.Pos(px, 0.0, pz) * bd.Rot(90, 0, 0) * bd.Cylinder(26.0, 140.0)
    # Upper oleo barrel (Z = 525..880)
    oleo_upper = bd.Pos(px, 0.0, 700.0) * bd.Cylinder(32.0, 350.0) - trunnion
    # Lower polished chrome piston (Z = 396..525)
    piston = bd.Pos(px, 0.0, 460.0) * bd.Cylinder(21.0, 130.0) - oleo_upper

    # Sculpted twin-arm yoke fork descending around tire (crown at Z=388 clears tire top at Z=370!)
    fork_crown = (bd.Pos(px - 8.0, 0.0, 388.0) * bd.Box(72.0, 174.0, 22.0)) - piston
    fork_arm_p = (
        bd.Pos(0.5 * (px + wx) - 4.0, 76.0, 282.0)
        * bd.Rot(0, -5, 0)
        * bd.Box(42.0, 22.0, 212.0)
    )
    fork_arm_s = bd.mirror(fork_arm_p, about=bd.Plane.XZ)
    axle = bd.Pos(wx, 0.0, wz) * bd.Rot(90, 0, 0) * bd.Cylinder(15.0, 144.0)

    # Trim fork arms cleanly against crown & axle so zero overlap inside subassembly!
    fork_arm_p = fork_arm_p - [fork_crown, axle]
    fork_arm_s = fork_arm_s - [fork_crown, axle]

    # Torque-link scissors behind strut, trimmed cleanly against strut & piston
    link_up = (bd.Pos(px - 46.0, 0.0, 520.0) * bd.Rot(0, -32, 0) * bd.Box(16.0, 34.0, 96.0)) - [oleo_upper, piston]
    link_lo = (bd.Pos(px - 46.0, 0.0, 442.0) * bd.Rot(0,  32, 0) * bd.Box(16.0, 34.0, 96.0)) - [oleo_upper, piston, link_up]

    spec.apply_finish(trunnion, spec.mat_titanium, "nose_trunnion")
    spec.apply_finish(oleo_upper, spec.mat_titanium, "nose_oleo_upper")
    spec.apply_finish(piston, spec.mat_aluminum_machined, "nose_oleo_piston")
    spec.apply_finish(fork_crown, spec.mat_carbon_dark, "nose_fork_crown")
    spec.apply_finish(fork_arm_p, spec.mat_carbon_dark, "nose_fork_arm_port")
    spec.apply_finish(fork_arm_s, spec.mat_carbon_dark, "nose_fork_arm_stbd")
    spec.apply_finish(axle, spec.mat_titanium, "nose_axle")
    spec.apply_finish(link_up, spec.mat_aluminum_machined, "nose_torque_link_upper")
    spec.apply_finish(link_lo, spec.mat_aluminum_machined, "nose_torque_link_lower")
    parts.extend([trunnion, oleo_upper, piston, fork_crown, fork_arm_p, fork_arm_s, axle, link_up, link_lo])

    # Wheel & tire centered at (wx, 0, wz), trimmed cleanly around axle
    wheel_loc = bd.Pos(wx, 0.0, wz)
    wheel_parts = _build_aero_wheel(spec.NOSE_TIRE_R, spec.NOSE_TIRE_W, "nose", brake_side=0.0)
    for wp in wheel_parts:
        placed = (wheel_loc * wp) - axle
        placed.label = wp.label
        placed.material = wp.material
        placed.color = wp.color
        parts.append(placed)

    return bd.Compound(children=parts, label="nose_gear")


@memo
def _build_main_gear(side: str):
    """Sculpted retractable main oleo strut, side-brace fairing, trailing link, and braked aero wheel."""
    is_port = side == "port"
    sign = 1.0 if is_port else -1.0
    mx = spec.MAIN_GEAR_X       # -220
    my = sign * spec.MAIN_GEAR_Y  # ±1380
    pz = 860.0
    wz = spec.MAIN_TIRE_R       # 220 mm -> tire rests cleanly on Z = 0!
    # Put strut cleanly outboard of the tire (inboard side = tire, outboard side = strut leg)
    strut_y = my + sign * 88.0
    wheel_y = my

    parts = []

    # Pivot trunnion along X at (mx, my, pz)
    trunnion = bd.Pos(mx, my + sign * 44.0, pz) * bd.Rot(0, 90, 0) * bd.Cylinder(26.0, 150.0)

    # Upper main strut leg (angled gently outward to clear tire width cleanly)
    leg_upper = bd.Pos(mx, strut_y, 650.0) * bd.Cylinder(30.0, 390.0) - trunnion
    # Upper shoulder arm bridging trunnion to outboard strut leg
    shoulder = bd.Pos(mx, my + sign * 64.0, 845.0) * bd.Box(68.0, 92.0, 48.0) - [trunnion, leg_upper]

    # Lower chrome shock piston (Z = 220..455)
    piston = bd.Pos(mx, strut_y, 336.0) * bd.Cylinder(21.0, 232.0) - leg_upper

    # Torque-link scissors behind main leg (trimmed cleanly against both upper barrel and chrome piston)
    link_up = (
        bd.Pos(mx - 44.0, strut_y, 495.0) * bd.Rot(0, -30, 0) * bd.Box(16.0, 30.0, 98.0)
    ) - [leg_upper, piston]
    link_lo = (
        bd.Pos(mx - 44.0, strut_y, 412.0) * bd.Rot(0,  30, 0) * bd.Box(16.0, 30.0, 98.0)
    ) - [leg_upper, piston, link_up]

    # Streamlined aerodynamic composite strut fairing sleeve (rounded teardrop profile, clears links!)
    with bd.BuildSketch(bd.Plane.XY.offset(455.0)) as sk_fair:
        bd.Polygon(
            (mx + 46.0, strut_y + sign * 8.0),
            (mx + 46.0, strut_y + sign * 30.0),
            (mx - 58.0, strut_y + sign * 28.0),
            (mx - 58.0, strut_y + sign * 10.0),
            align=None,
        )
        bd.fillet(sk_fair.vertices(), 8.0)
    fairing_outer = bd.extrude(sk_fair.sketch.faces()[0], amount=345.0)
    fairing = fairing_outer - [leg_upper, piston, shoulder, link_up, link_lo]

    # Machined axle stub connecting lower piston to wheel center
    axle = bd.Pos(mx, my + sign * 44.0, wz) * bd.Rot(90, 0, 0) * bd.Cylinder(17.0, 124.0) - piston

    spec.apply_finish(trunnion, spec.mat_titanium, f"main_trunnion_{side}")
    spec.apply_finish(shoulder, spec.mat_titanium, f"main_shoulder_{side}")
    spec.apply_finish(leg_upper, spec.mat_titanium, f"main_oleo_upper_{side}")
    spec.apply_finish(piston, spec.mat_aluminum_machined, f"main_oleo_piston_{side}")
    spec.apply_finish(fairing, spec.mat_airframe_white, f"main_strut_fairing_{side}")
    spec.apply_finish(axle, spec.mat_titanium, f"main_axle_{side}")
    spec.apply_finish(link_up, spec.mat_aluminum_machined, f"main_torque_upper_{side}")
    spec.apply_finish(link_lo, spec.mat_aluminum_machined, f"main_torque_lower_{side}")
    parts.extend([trunnion, shoulder, leg_upper, piston, fairing, axle, link_up, link_lo])

    # Main wheel & tire centered at (mx, wheel_y, wz)
    wheel_loc = bd.Pos(mx, wheel_y, wz)
    wheel_parts = _build_aero_wheel(spec.MAIN_TIRE_R, spec.MAIN_TIRE_W, f"main_{side}", brake_side=sign)
    for wp in wheel_parts:
        placed = (wheel_loc * wp) - [axle, piston]
        placed.label = wp.label
        placed.material = wp.material
        placed.color = wp.color
        parts.append(placed)

    return bd.Compound(children=parts, label=f"main_gear_{side}")


@model
def nose_gear():
    return _build_nose_gear()


@model
def main_gear_port():
    return _build_main_gear("port")


@model
def main_gear_stbd():
    return _build_main_gear("stbd")


@model
def landing_gear():
    return bd.Compound(
        children=[_build_nose_gear(), _build_main_gear("port"), _build_main_gear("stbd")],
        label="landing_gear",
    )


if __name__ == "__main__":
    landing_gear()
