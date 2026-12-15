"""Swept high T-tail empennage for the Aether EV-4 electric airplane.

Features a sculpted swept vertical stabilizer with dorsal fillet strake and
Electric Cyan leading-edge stripe, Stealth Carbon T-junction aerodynamic bullet
fairing, tapered swept horizontal stabilizer with slight anhedral, and separate
articulated rudder and elevator control surfaces.
"""

import math

import build123d as bd
from cad import model
from cad.build123d import memo

import fuselage as fus
import spec


def _vertical_airfoil_face(z: float, x_le: float, chord: float, thick: float = 0.10, n_side: int = 20):
    """Symmetric NACA airfoil Face on horizontal plane Z = z (thickness along Y)."""
    pts_xz = spec.naca_airfoil_xz(x_le, chord, 0.0, twist_deg=0.0, thickness=thick, camber=0.0, n_side=n_side)
    pts_3d = [bd.Vector(x, y, z) for x, y in pts_xz]
    curve = bd.Edge.make_spline(pts_3d)
    te_close = bd.Edge.make_line(pts_3d[-1], pts_3d[0])
    return bd.Face(bd.Wire([curve, te_close]))


def _htail_airfoil_face(y: float, x_le: float, chord: float, z_c: float, thick: float = 0.095, n_side: int = 20):
    """Symmetric NACA airfoil Face on vertical plane Y = y (for horizontal stabilizer)."""
    pts_xz = spec.naca_airfoil_xz(x_le, chord, z_c, twist_deg=0.0, thickness=thick, camber=0.0, n_side=n_side)
    pts_3d = [bd.Vector(x, y, z) for x, z in pts_xz]
    curve = bd.Edge.make_spline(pts_3d)
    te_close = bd.Edge.make_line(pts_3d[-1], pts_3d[0])
    return bd.Face(bd.Wire([curve, te_close]))


def tail_hinge_axes():
    """Return exact world-space (origin, direction) hinge axes for rudder and elevator."""
    # Rudder hinge axis runs along 68% chord of the vertical stabilizer from Z=1540 to Z=2840
    def vtail_at(z):
        t = (z - spec.VTAIL_ROOT_Z) / (spec.VTAIL_TIP_Z - spec.VTAIL_ROOT_Z)
        x_le = spec.lerp(spec.VTAIL_ROOT_X_LE, spec.VTAIL_TIP_X_LE, t)
        ch = spec.lerp(spec.VTAIL_ROOT_CHORD, spec.VTAIL_TIP_CHORD, t)
        return x_le, ch

    z0, z1 = 1560.0, 2830.0
    xle0, ch0 = vtail_at(z0)
    xle1, ch1 = vtail_at(z1)
    xh0 = xle0 - 0.68 * ch0
    xh1 = xle1 - 0.68 * ch1
    dx, dz = xh1 - xh0, z1 - z0
    mag = math.hypot(dx, dz)
    rudder_axis = ((0.5 * (xh0 + xh1), 0.0, 0.5 * (z0 + z1)), (dx / mag, 0.0, dz / mag))

    # Elevator hinge axis: straight horizontal axis at 69% chord near mid-span of H-tail
    # (Straight Y axis lets single-piece port+starboard elevator rotate cleanly together!)
    xh_elev = spec.HTAIL_ROOT_X_LE - 0.69 * spec.HTAIL_ROOT_CHORD - 140.0  # follows mild sweep cleanly
    # Actually let's hinge port & starboard elevators individually along their exact swept hinge lines,
    # OR use a clean straight trailing-edge hinge line at X = -5115, Z = HTAIL_Z - 30!
    # Wait: let's check H-tail chord! Root TE = -4540 - 780 = -5320; Tip TE = -4960 - 410 = -5370!
    # The trailing edge is ALMOST PERFECTLY STRAIGHT (only 50 mm sweep across 1720 mm span)!
    # So a straight hinge line along +Y at X = -5130, Z = HTAIL_Z - 26 mm sits at 75% root chord and 41% tip chord — super authentic T-tail elevator geometry!
    elev_axis = ((-5130.0, 0.0, spec.HTAIL_Z - 25.0), (0.0, 1.0, 0.0))
    return {"rudder": rudder_axis, "elevator": elev_axis}


def _build_t_bullet_pod():
    """Sleek revolved aerodynamic bullet fairing pod at the T-tail intersection."""
    # Revolved spline along X from X=-4240 (nose) to X=-5560 (tail), max radius 62 mm
    pts_xz = [
        (-4240.0, 0.0),
        (-4300.0, 32.0),
        (-4460.0, 56.0),
        (-4740.0, 64.0),
        (-5080.0, 54.0),
        (-5360.0, 32.0),
        (-5560.0, 0.0),
    ]
    curve = bd.Edge.make_spline([bd.Vector(x, 0.0, z) for x, z in pts_xz])
    axis_edge = bd.Edge.make_line(bd.Vector(-5560.0, 0.0, 0.0), bd.Vector(-4240.0, 0.0, 0.0))
    face = bd.Face(bd.Wire([curve, axis_edge]))
    pod = bd.revolve(face, axis=bd.Axis((0, 0, 0), (1, 0, 0)), revolution_arc=360.0)
    return bd.Pos(0.0, 0.0, spec.HTAIL_Z + 8.0) * pod


@memo
def _empennage_subparts():
    # 1. Swept vertical stabilizer loft (root starts cleanly inside upper tailcone at Z=1380 so nothing protrudes below!)
    v_stations = [
        (1380.0, -3170.0, 1510.0, 0.105),
        (1700.0, -3465.0, 1380.0, 0.102),
        (2150.0, -3880.0, 1190.0, 0.098),
        (2600.0, -4295.0, 1005.0, 0.095),
        (2975.0, -4630.0,  850.0, 0.092),
    ]
    v_faces = [_vertical_airfoil_face(z, xle, ch, th) for z, xle, ch, th in v_stations]
    vtail_raw = bd.loft(v_faces)

    # 2. Sculpted dorsal fillet strake blending smoothly from the tailcone spine up the fin leading edge
    with bd.BuildSketch(bd.Plane.XZ) as sk_strake:
        bd.Polygon(
            (-2050.0, 1520.0),
            (-3250.0, 1340.0),
            (-3520.0, 1780.0),
            (-3300.0, 1730.0),
            align=None,
        )
        bd.fillet(sk_strake.vertices(), 35.0)
    # Tapered extrusion (narrow thin dorsal fin strake)
    dorsal_raw = bd.extrude(sk_strake.sketch.faces()[0], amount=22.0, both=True)

    # 3. T-junction aerodynamic bullet pod
    bullet = _build_t_bullet_pod()

    # 4. Horizontal stabilizer loft (port half mirrored to starboard for exact symmetry)
    anhed_drop = spec.HTAIL_HALF_SPAN * math.tan(math.radians(abs(spec.HTAIL_ANHEDRAL_DEG)))
    h_stations = [
        (0.0,                  spec.HTAIL_ROOT_X_LE, spec.HTAIL_ROOT_CHORD, spec.HTAIL_Z,                  0.095),
        (spec.HTAIL_HALF_SPAN * 0.45, spec.lerp(spec.HTAIL_ROOT_X_LE, spec.HTAIL_TIP_X_LE, 0.45),
                               spec.lerp(spec.HTAIL_ROOT_CHORD, spec.HTAIL_TIP_CHORD, 0.45),
                               spec.HTAIL_Z - 0.45 * anhed_drop, 0.092),
        (spec.HTAIL_HALF_SPAN * 0.90, spec.lerp(spec.HTAIL_ROOT_X_LE, spec.HTAIL_TIP_X_LE, 0.90),
                               spec.lerp(spec.HTAIL_ROOT_CHORD, spec.HTAIL_TIP_CHORD, 0.90),
                               spec.HTAIL_Z - 0.90 * anhed_drop, 0.088),
        (spec.HTAIL_HALF_SPAN, spec.HTAIL_TIP_X_LE,  spec.HTAIL_TIP_CHORD,  spec.HTAIL_Z - anhed_drop,     0.080),
    ]
    h_port = bd.loft([_htail_airfoil_face(y, xle, ch, zc, th) for y, xle, ch, zc, th in h_stations])
    h_stbd = bd.mirror(h_port, about=bd.Plane.XZ)
    htail_raw = h_port + h_stbd

    # 5. Trim vertical fin & dorsal strake cleanly against fuselage OML + tailcap + bullet pod
    fus_oml = fus.build_fuselage_oml(inset=0.0)
    tail_cap = fus._make_elliptical_cap(-4701.5, spec.FUSELAGE_TAIL_X, inset=0.0, n_rings=6)

    # 6. Carve articulated rudder cleanly out of vertical fin trailing edge
    def _rudder_cutter(z_lo, z_hi, fwd_shift):
        def xh(z):
            t = (z - spec.VTAIL_ROOT_Z) / (spec.VTAIL_TIP_Z - spec.VTAIL_ROOT_Z)
            xle = spec.lerp(spec.VTAIL_ROOT_X_LE, spec.VTAIL_TIP_X_LE, t)
            ch = spec.lerp(spec.VTAIL_ROOT_CHORD, spec.VTAIL_TIP_CHORD, t)
            return xle - 0.68 * ch + fwd_shift

        with bd.BuildSketch(bd.Plane.XZ) as sk:
            bd.Polygon(
                (xh(z_lo), z_lo),
                (xh(z_hi), z_hi),
                (-5800.0, z_hi),
                (-5800.0, z_lo),
                align=None,
            )
        return bd.extrude(sk.sketch.faces()[0], amount=220.0, both=True)

    rudder_bay = _rudder_cutter(1545.0, 2855.0, fwd_shift=16.0)
    rudder_zone = _rudder_cutter(1560.0, 2840.0, fwd_shift=-4.0)

    # Electric Cyan leading-edge racing stripe up the vertical fin!
    with bd.BuildSketch(bd.Plane.XZ) as sk_stripe:
        bd.Polygon(
            (-3050.0, 1450.0),
            (-3220.0, 1450.0),
            (-4720.0, 2960.0),
            (-4520.0, 2960.0),
            align=None,
        )
    v_stripe_cut_outer = bd.extrude(sk_stripe.sketch.faces()[0], amount=220.0, both=True)
    with bd.BuildSketch(bd.Plane.XZ) as sk_stripe_in:
        bd.Polygon(
            (-3055.0, 1450.0),
            (-3215.0, 1450.0),
            (-4715.0, 2960.0),
            (-4525.0, 2960.0),
            align=None,
        )
    v_stripe_cut_inner = bd.extrude(sk_stripe_in.sketch.faces()[0], amount=220.0, both=True)

    vtail_fixed = vtail_raw - [fus_oml, tail_cap, bullet, rudder_bay, v_stripe_cut_outer]
    vtail_stripe = (vtail_raw & v_stripe_cut_inner) - [fus_oml, tail_cap, bullet]
    dorsal_strake = dorsal_raw - [fus_oml, tail_cap, vtail_raw]
    rudder = (vtail_raw & rudder_zone) - [fus_oml, tail_cap, bullet]

    # 7. Carve articulated elevator cleanly out of horizontal stabilizer trailing edge
    elev_bay_port = bd.Pos(-5370.0, 880.0, spec.HTAIL_Z) * bd.Box(515.0, 1570.0, 240.0)
    elev_bay_stbd = bd.mirror(elev_bay_port, about=bd.Plane.XZ)
    elev_zone_port = bd.Pos(-5380.0, 880.0, spec.HTAIL_Z) * bd.Box(490.0, 1545.0, 240.0)
    elev_zone_stbd = bd.mirror(elev_zone_port, about=bd.Plane.XZ)

    htail_fixed = htail_raw - [bullet, vtail_raw, elev_bay_port, elev_bay_stbd]
    elev_port = (htail_raw & elev_zone_port) - [bullet, vtail_raw]
    elev_stbd = (htail_raw & elev_zone_stbd) - [bullet, vtail_raw]
    elevator = bd.Compound(children=[elev_port, elev_stbd], label="elevator")

    # Apply finishes
    spec.apply_finish(vtail_fixed, spec.mat_airframe_white, "vertical_stabilizer")
    spec.apply_finish(vtail_stripe, spec.mat_cyan_accent, "vtail_accent_stripe")
    spec.apply_finish(dorsal_strake, spec.mat_carbon_dark, "dorsal_fillet_strake")
    spec.apply_finish(bullet, spec.mat_carbon_dark, "t_tail_bullet_pod")
    spec.apply_finish(htail_fixed, spec.mat_airframe_white, "horizontal_stabilizer")
    spec.apply_finish(rudder, spec.mat_airframe_white, "rudder")
    spec.apply_finish(elev_port, spec.mat_airframe_white, "elevator_port")
    spec.apply_finish(elev_stbd, spec.mat_airframe_white, "elevator_stbd")

    fixed = bd.Compound(
        children=[vtail_fixed, vtail_stripe, dorsal_strake, bullet, htail_fixed],
        label="empennage_structure",
    )
    return {
        "fixed": fixed,
        "rudder": rudder,
        "elevator": elevator,
    }


@model
def empennage_structure():
    return _empennage_subparts()["fixed"]


@model
def rudder():
    return _empennage_subparts()["rudder"]


@model
def elevator():
    return _empennage_subparts()["elevator"]


@model
def empennage():
    d = _empennage_subparts()
    return bd.Compound(children=[d["fixed"], d["rudder"], d["elevator"]], label="empennage")


if __name__ == "__main__":
    empennage()
