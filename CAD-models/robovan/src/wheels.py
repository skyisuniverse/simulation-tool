"""Aura-20 Sculpted Directional Aero-Turbine Wheel Assembly.

Local frame:
    Center at (0, 0, 0), rotation axis along +Y.
    Outboard decorative face points toward -Y (curbside / starboard).
    Mirror placement on port (+Y) side rotates 180 deg about Z.
"""

import math

import build123d as bd
from cad import model

from spec import (
    RIM_RADIUS,
    TIRE_RADIUS,
    TIRE_WIDTH,
    apply_look,
    make_body_materials,
)

# Wheel internal packaging dimensions (in local Y; outboard is -Y)
ROTOR_Y_INNER = -65.0  # wait: inboard is +Y! So rotor sits at +Y = +43..+65 mm
ROTOR_Y_MIN = 43.0
ROTOR_Y_MAX = 65.0
ROTOR_R_OUTER = 192.0
ROTOR_R_INNER = 98.0
HUB_BORE_R = 45.0


def _build_tire():
    """Smooth revolved low-profile EV transit tire with circumferential aero rain channels."""
    half_w = TIRE_WIDTH / 2.0  # 130 mm
    r_in = RIM_RADIUS  # 255 mm
    r_out = TIRE_RADIUS  # 360 mm
    r_sh = r_out - 14.0  # 346 mm shoulder tangent height
    w_tread = half_w - 20.0  # 110 mm flat tread half-width

    # Profile in XY plane (X = local axial Y after rotation, Y = radial distance),
    # revolved 360 deg around X axis, then rotated so axle is Y.
    # Actually revolve around Y directly by sketching in YZ plane (axis = Y)!
    # Let's sketch in XY plane with Y as radial axis and X as axial, revolve about Axis.X,
    # then rotate +90 deg about Z so X maps to +Y!
    with bd.BuildSketch(bd.Plane.XY) as sk:
        with bd.BuildLine():
            # Inner bead flat
            p_in_l = (-half_w + 10.0, r_in)
            p_in_r = (half_w - 10.0, r_in)
            # Sidewall bulge points (curved smoothly with 3-point arcs)
            p_mid_l = (-half_w, (r_in + r_sh) * 0.5)
            p_sh_l = (-w_tread, r_out - 2.0)
            p_sh_r = (w_tread, r_out - 2.0)
            p_mid_r = (half_w, (r_in + r_sh) * 0.5)

            # Tread with 3 shallow recessed aero rain grooves
            # Grooves at x = -46, 0, +46 (width 9 mm, depth 7 mm)
            bd.Line(p_in_l, p_in_r)
            bd.ThreePointArc(p_in_r, p_mid_r, p_sh_r)

            pts = [
                p_sh_r,
                (52.0, r_out),
                (50.0, r_out - 7.0),
                (42.0, r_out - 7.0),
                (40.0, r_out),
                (6.0, r_out),
                (4.0, r_out - 7.0),
                (-4.0, r_out - 7.0),
                (-6.0, r_out),
                (-40.0, r_out),
                (-42.0, r_out - 7.0),
                (-50.0, r_out - 7.0),
                (-52.0, r_out),
                p_sh_l,
            ]
            bd.Polyline(*pts)
            bd.ThreePointArc(p_sh_l, p_mid_l, p_in_l)
        bd.make_face()

    tire_x = bd.revolve(sk.face(), axis=bd.Axis.X, revolution_arc=360)
    # Map +X -> +Y (so -X outboard maps to -Y outboard)
    return bd.Rot(0, 0, 90) * tire_x


def _build_rim_and_blades():
    """Machined multi-blade directional aero-turbine rim with concave dish."""
    r_lip = RIM_RADIUS  # 255 mm
    r_barrel = 230.0  # Inner barrel clearance > brake caliper (220 mm)
    y_out = -124.0  # Outboard face
    y_in = 114.0  # Inboard lip
    y_face_back = -62.0  # Back of wheel face (well clear of rotor at +43 mm!)

    # Outer barrel + recessed flange profile (in XY, X=axial, Y=radial)
    with bd.BuildSketch(bd.Plane.XY) as sk:
        with bd.BuildLine():
            pts = [
                (y_out, r_lip),
                (y_in, r_lip),
                (y_in, r_barrel),
                (y_face_back, r_barrel),
                (y_face_back, 212.0),
                (y_out + 16.0, 218.0),
                (y_out, 236.0),
                (y_out, r_lip),
            ]
            bd.Polyline(*pts)
        bd.make_face()
    barrel = bd.revolve(sk.face(), axis=bd.Axis.X, revolution_arc=360)

    # Central hub bell (clear of center cap pocket on outboard and spindle bore inside)
    with bd.BuildSketch(bd.Plane.XY) as sk_hub:
        with bd.BuildLine():
            pts = [
                (y_out + 22.0, HUB_BORE_R),
                (ROTOR_Y_MIN - 1.0, HUB_BORE_R),
                (ROTOR_Y_MIN - 1.0, 96.0),
                (y_face_back, 108.0),
                (y_out + 22.0, 92.0),
                (y_out + 22.0, HUB_BORE_R),
            ]
            bd.Polyline(*pts)
        bd.make_face()
    hub = bd.revolve(sk_hub.face(), axis=bd.Axis.X, revolution_arc=360)

    # 8 sculpted curved directional aero-turbine blades
    # Build single blade in XY plane (Z=0 -> extrude along Z by 38 mm), then rotate into YZ plane
    # so extrusion thickness runs along X (axial: x = y_out + 12 .. y_out + 50, i.e. -112..-74)
    p0 = (78.0, -14.0, 0.0)
    p1 = (155.0, -28.0, 0.0)
    p2 = (234.0, -8.0, 0.0)
    p3 = (232.0, 14.0, 0.0)
    p4 = (155.0, -4.0, 0.0)
    p5 = (80.0, 12.0, 0.0)
    blade_wire = bd.Wire(
        [
            bd.Spline(p0, p1, p2),
            bd.Line(p2, p3),
            bd.Spline(p3, p4, p5),
            bd.Line(p5, p0),
        ]
    )
    blade_face = bd.Face(blade_wire)
    blade_z = bd.extrude(blade_face, amount=38.0, dir=(0, 0, 1))
    # Map +Z -> +X by rotating +90 deg about Y, then shift X to y_out + 12 = -112 mm
    base_blade = bd.Pos(y_out + 12.0, 0.0, 0.0) * bd.Rot(0, 90, 0) * blade_z

    num_blades = 8
    blade_solids = [
        bd.Rot(i * (360.0 / num_blades), 0, 0) * base_blade
        for i in range(num_blades)
    ]

    rim_x = barrel + hub + blade_solids
    return bd.Rot(0, 0, 90) * rim_x


def _build_aero_accent_ring():
    """Satin champagne-titanium center-lock Aero Cap + outer machined accent ring."""
    # Center aerodynamic dome cap on outboard side (x = -126 .. -103, r = 0..76)
    with bd.BuildSketch(bd.Plane.XY) as sk:
        with bd.BuildLine():
            p0 = (-103.0, 0.0)
            p1 = (-103.0, 74.0)
            p2 = (-116.0, 74.0)
            p3 = (-125.0, 48.0)
            p4 = (-127.0, 0.0)
            bd.Line(p0, p1)
            bd.Line(p1, p2)
            bd.ThreePointArc(p2, p3, p4)
            bd.Line(p4, p0)
        bd.make_face()
    cap_x = bd.revolve(sk.face(), axis=bd.Axis.X, revolution_arc=360)
    return bd.Rot(0, 0, 90) * cap_x


def _build_brake_rotor():
    """Ventilated ceramic brake disc mounted cleanly on the inboard hub face."""
    # Rotor disc from axial Y = +43 to +65 mm, R = 98..192 mm (clear of hub & rim)
    with bd.BuildSketch(bd.Plane.XY) as sk:
        with bd.BuildLine():
            pts = [
                (ROTOR_Y_MIN, HUB_BORE_R + 2.0),
                (ROTOR_Y_MAX, HUB_BORE_R + 2.0),
                (ROTOR_Y_MAX, ROTOR_R_OUTER),
                (ROTOR_Y_MIN, ROTOR_R_OUTER),
                (ROTOR_Y_MIN, HUB_BORE_R + 2.0),
            ]
            bd.Polyline(*pts)
        bd.make_face()
    rotor_x = bd.revolve(sk.face(), axis=bd.Axis.X, revolution_arc=360)
    return bd.Rot(0, 0, 90) * rotor_x


@model
def aero_wheel():
    """Complete directional aero-turbine wheel assembly (tire, rim, cap, rotor)."""
    mats = make_body_materials()

    tire = apply_look(_build_tire(), mats, "tire", "tire")
    rim = apply_look(_build_rim_and_blades(), mats, "rim", "turbine_rim")
    cap = apply_look(_build_aero_accent_ring(), mats, "champagne", "center_cap")
    rotor = apply_look(_build_brake_rotor(), mats, "chassis", "brake_rotor")

    return bd.Compound(children=[tire, rim, cap, rotor], label="aero_wheel")


if __name__ == "__main__":
    aero_wheel()
