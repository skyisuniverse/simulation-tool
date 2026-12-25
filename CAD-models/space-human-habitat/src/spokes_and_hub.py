"""Rotating Central Hub Drum, 4 Pressurized Spokes, and Structural V-Brace Struts.

Connects the rotating centrifuge ring (r = 12,200 mm) to the central rotary transfer hub
drum (r = 2,420 .. 3,600 mm), leaving 70 mm radial and 70 mm axial clearances to the
stationary central spine stator core.
"""

import math

import build123d as bd
from cad import model

import spec


def _revolved_ring(pts_rz):
    face = bd.Face(bd.Wire.make_polygon([bd.Vector(r, 0.0, z) for r, z in pts_rz]))
    return bd.revolve(face, axis=bd.Axis.Z, revolution_arc=360.0)


def _cylinder_between(p1, p2, radius: float):
    """Create a solid cylinder of given radius whose axis runs exactly from p1 to p2."""
    v = p2 - p1
    length = v.length
    z_dir = v.normalized()
    # Construct orthonormal frame with Z along z_dir
    ref = bd.Vector(0.0, 0.0, 1.0) if abs(z_dir.Z) < 0.9 else bd.Vector(1.0, 0.0, 0.0)
    x_dir = ref.cross(z_dir).normalized()
    plane = bd.Plane(origin=p1, x_dir=x_dir, z_dir=z_dir)
    return bd.Location(plane) * bd.Cylinder(
        radius, length, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )


@model
def spokes_and_hub():
    """Build the rotating transfer hub drum, 4 pressurized spokes, conduits, and brace struts."""
    children = []

    # Exact bounding reference cylinders used to trim saddle interfaces cleanly (0.0 mm overlap)
    hub_outer_cyl = bd.Pos(0.0, 0.0, -3000.0) * bd.Cylinder(
        spec.HUB_R_OUTER, 6000.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    ring_outer_annulus = bd.Pos(0.0, 0.0, -3000.0) * (
        bd.Cylinder(spec.RING_R_OUTER + 500.0, 6000.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
        - bd.Cylinder(spec.RING_R_INNER, 6000.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    )

    # 1. Rotating Central Transfer Hub Drum (r = 2,420 .. 3,600, Z = -1,830 .. +1,830)
    hub_body = _revolved_ring([
        (spec.HUB_R_INNER, -1830.0),
        (spec.HUB_R_OUTER, -1830.0),
        (spec.HUB_R_OUTER, 1830.0),
        (spec.HUB_R_INNER, 1830.0),
    ])
    # Hollow interior transfer gallery inside drum (r = 2,600 .. 3,420, Z = -1,650 .. +1,650)
    hub_cavity = _revolved_ring([
        (spec.HUB_R_INNER + 180.0, -1650.0),
        (spec.HUB_R_OUTER - 180.0, -1650.0),
        (spec.HUB_R_OUTER - 180.0, 1650.0),
        (spec.HUB_R_INNER + 180.0, 1650.0),
    ])
    hub_cutters = [hub_cavity]
    for az, bore_r in (
        (0.0, spec.CREW_SPOKE_R_IN),
        (180.0, spec.CREW_SPOKE_R_IN),
        (90.0, spec.UTIL_SPOKE_R_IN),
        (270.0, spec.UTIL_SPOKE_R_IN),
    ):
        hub_cutters.append(
            bd.Rot(0.0, 0.0, az)
            * bd.Pos(spec.HUB_R_OUTER - 300.0, 0.0, 0.0)
            * bd.Rot(0.0, 90.0, 0.0)
            * bd.Cylinder(bore_r, 500.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
        )
    hub_body = hub_body - hub_cutters
    hub_body.label = "rotating_hub_drum"
    spec.apply_hull_white(hub_body)
    children.append(hub_body)

    # Upper and lower gold Kapton thermal face rings on hub drum (Z = ±1,830 .. ±1,880)
    for sgn, name in ((1.0, "hub_zenith_mli_ring"), (-1.0, "hub_nadir_mli_ring")):
        za, zb = sgn * 1830.0, sgn * spec.HUB_HALF_Z
        zlo, zhi = min(za, zb), max(za, zb)
        mli_ring = _revolved_ring([
            (spec.HUB_R_INNER + 30.0, zlo),
            (spec.HUB_R_OUTER - 30.0, zlo),
            (spec.HUB_R_OUTER - 30.0, zhi),
            (spec.HUB_R_INNER + 30.0, zhi),
        ])
        mli_ring.label = name
        spec.apply_gold_mli(mli_ring)
        children.append(mli_ring)

    # 2. 4 Pressurized Radial Spokes + External Titanium Stiffener Collars + Flanges + Struts
    spoke_configs = [
        ("crew_spoke_pos_x", 0.0, spec.CREW_SPOKE_R_OUT, spec.CREW_SPOKE_R_IN, True),
        ("crew_spoke_neg_x", 180.0, spec.CREW_SPOKE_R_OUT, spec.CREW_SPOKE_R_IN, True),
        ("util_spoke_pos_y", 90.0, spec.UTIL_SPOKE_R_OUT, spec.UTIL_SPOKE_R_IN, False),
        ("util_spoke_neg_y", 270.0, spec.UTIL_SPOKE_R_OUT, spec.UTIL_SPOKE_R_IN, False),
    ]

    all_spokes = []
    all_struts = []

    for label, az, r_out, r_in, is_crew in spoke_configs:
        spoke_parts = []
        rot = bd.Rot(0.0, 0.0, az)

        # Build tube along +X from r = 3,300 to r = 12,500, then trim cleanly to [3,600 .. 12,200]
        raw_tube = (
            bd.Pos(3300.0, 0.0, 0.0)
            * bd.Rot(0.0, 90.0, 0.0)
            * (
                bd.Cylinder(r_out, 9200.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
                - bd.Cylinder(r_in, 9200.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
            )
        )
        tube_world = (rot * raw_tube) - [hub_outer_cyl, ring_outer_annulus]
        tube_world.label = f"{label}_hull"
        spec.apply_hull_white(tube_world)
        spoke_parts.append(tube_world)

        # Solid envelope cylinder of this spoke (used to trim diagonal struts cleanly)
        spoke_solid_env = (
            rot
            * bd.Pos(3300.0, 0.0, 0.0)
            * bd.Rot(0.0, 90.0, 0.0)
            * bd.Cylinder(r_out, 9200.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
        )

        # Forged titanium hub-end and ring-end structural root flanges (coaxial outside r_out)
        hub_flange_raw = (
            bd.Pos(3300.0, 0.0, 0.0)
            * bd.Rot(0.0, 90.0, 0.0)
            * (
                bd.Cylinder(r_out + 140.0, 720.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
                - bd.Cylinder(r_out, 720.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
            )
        )
        hub_flange = (rot * hub_flange_raw) - hub_outer_cyl
        hub_flange.label = f"{label}_hub_flange"
        spec.apply_titanium_dark(hub_flange)
        spoke_parts.append(hub_flange)

        ring_flange_raw = (
            bd.Pos(11780.0, 0.0, 0.0)
            * bd.Rot(0.0, 90.0, 0.0)
            * (
                bd.Cylinder(r_out + 140.0, 720.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
                - bd.Cylinder(r_out, 720.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
            )
        )
        ring_flange = (rot * ring_flange_raw) - ring_outer_annulus
        ring_flange.label = f"{label}_ring_flange"
        spec.apply_titanium_dark(ring_flange)
        spoke_parts.append(ring_flange)

        # 4 External Titanium Stiffener Collars along spoke
        collar_solids = []
        for idx, r_col in enumerate(spec.SPOKE_RING_RADII, start=1):
            c_raw = (
                bd.Pos(r_col - spec.SPOKE_COLLAR_W / 2.0, 0.0, 0.0)
                * bd.Rot(0.0, 90.0, 0.0)
                * (
                    bd.Cylinder(r_out + spec.SPOKE_COLLAR_PROTRUSION, spec.SPOKE_COLLAR_W,
                                align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
                    - bd.Cylinder(r_out, spec.SPOKE_COLLAR_W,
                                  align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
                )
            )
            c_world = rot * c_raw
            c_world.label = f"{label}_collar_{idx}"
            spec.apply_titanium_dark(c_world)
            spoke_parts.append(c_world)
            collar_solids.append(c_world)

        if is_crew:
            # Internal crew lift guide rail running cleanly inside the crew spoke (Z = -r_in + 120)
            rail_raw = bd.Pos(3800.0, 0.0, -(r_in - 90.0)) * bd.Box(
                8200.0, 260.0, 75.0, align=(bd.Align.MIN, bd.Align.CENTER, bd.Align.CENTER)
            )
            rail = rot * rail_raw
            rail.label = f"{label}_lift_rail"
            spec.apply_titanium_light(rail)
            spoke_parts.append(rail)
        else:
            # Twin external ECLSS fluid & power conduits running cleanly alongside utility spoke
            y_pipe = r_out + spec.SPOKE_COLLAR_PROTRUSION + 115.0  # 1,035 mm (> 920 mm collars!)
            for side_sgn, side_name in ((-1.0, "left"), (1.0, "right")):
                pipe_raw = (
                    bd.Pos(3400.0, side_sgn * y_pipe, 0.0)
                    * bd.Rot(0.0, 90.0, 0.0)
                    * bd.Cylinder(75.0, 9000.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
                )
                pipe = (rot * pipe_raw) - [hub_outer_cyl, ring_outer_annulus]
                pipe.label = f"{label}_conduit_{side_name}"
                spec.apply_copper_accent(pipe)
                spoke_parts.append(pipe)

        all_spokes.append(bd.Compound(children=spoke_parts, label=label))

        # 4 Diagonal Structural Tension/Compression Brace Struts per spoke (2 inner + 2 outer, ±Z)
        # Trimmed exactly against hub_outer_cyl, spoke_solid_env, collars, and ring_outer_annulus!
        trim_tools = [hub_outer_cyl, ring_outer_annulus, spoke_solid_env, hub_flange, ring_flange] + collar_solids
        z_collar_attach = r_out + spec.SPOKE_COLLAR_PROTRUSION * 0.5
        for z_sgn, z_name in ((1.0, "zenith"), (-1.0, "nadir")):
            # Inner diagonal strut: from hub outer drum (r=3,500, z=±1,550) to collar 2 (r=7,000)
            p_hub = bd.Vector(3450.0, 0.0, z_sgn * 1550.0)
            p_mid1 = bd.Vector(7000.0, 0.0, z_sgn * (r_out - 40.0))
            s_in = (rot * _cylinder_between(p_hub, p_mid1, 82.0)) - trim_tools
            s_in.label = f"{label}_strut_inner_{z_name}"
            spec.apply_cfrp(s_in)
            all_struts.append(s_in)

            # Outer diagonal strut: from collar 3 (r=8,800) to ring inner wall (r=12,300, z=±1,250)
            p_mid2 = bd.Vector(8800.0, 0.0, z_sgn * (r_out - 40.0))
            p_ring = bd.Vector(12320.0, 0.0, z_sgn * 1280.0)
            s_out = (rot * _cylinder_between(p_mid2, p_ring, 82.0)) - trim_tools
            s_out.label = f"{label}_strut_outer_{z_name}"
            spec.apply_cfrp(s_out)
            all_struts.append(s_out)

    children.append(bd.Compound(children=all_spokes, label="radial_spokes"))
    children.append(bd.Compound(children=all_struts, label="structural_brace_struts"))

    result = bd.Compound(children=children, label="spokes_and_hub")
    bb = result.bounding_box()
    assert abs(bb.size.X - 2.0 * spec.RING_R_INNER) < 20.0, f"Unexpected spoke span: {bb.size}"
    return result


if __name__ == "__main__":
    spokes_and_hub()
