"""SpaceX Raptor 3 (Sea Level) regeneratively-cooled Rao bell nozzle assembly.

Builds from Z = 0.0 mm (nozzle exit lip, exact OD = 1300 mm) to Z = 1520.0 mm (throat datum).
Components:
  - nozzle_inner_liner: Glass-smooth GRCop-42 copper-alloy inner Rao parabolic gas liner
  - nozzle_outer_jacket: Glass-smooth monolithic SX500 structural closeout shell with analytically
    profiled exit manifold torus, 4 crisp circumferential stiffener hoop rings, and upper
    regenerative distribution manifold collar with flat port flanges
  - nozzle_regen_duct_port / nozzle_regen_duct_stbd: Clean Raptor 3 sculpted 304L stainless steel
    regenerative coolant transfer conduits mating flush onto the jacket port flanges
"""

from __future__ import annotations

import build123d as bd
from cad import model

import specs

# Stiffener & manifold hoop z-stations and protrusion heights (mm)
HOOP_BANDS = [
    # (z_center, height, radial_protrusion, chamfer)
    (310.0, 28.0, 11.0, 4.0),
    (620.0, 32.0, 13.0, 4.5),
    (930.0, 30.0, 12.0, 4.5),
    (1200.0, 28.0, 11.5, 4.0),
    (1385.0, 46.0, 18.0, 6.0),  # Upper bell regen distribution manifold collar
]


def _sample_nozzle_curves(n_pts: int = 24):
    """Sample smooth monotonic (r, z) points along the Rao bell from Z_LINER_BOTTOM to Z_THROAT."""
    zs = [
        specs.Z_LINER_BOTTOM + (specs.Z_THROAT - specs.Z_LINER_BOTTOM) * (i / (n_pts - 1))
        for i in range(n_pts)
    ]
    inner_pts, liner_out_pts, jacket_in_pts, jacket_out_pts = [], [], [], []
    for z in zs:
        r_in, r_lo, r_ji, r_jo = specs.nozzle_wall_radii_at_z(z)
        inner_pts.append((r_in, z))
        liner_out_pts.append((r_lo, z))
        jacket_in_pts.append((r_ji, z))
        jacket_out_pts.append((r_jo, z))
    return inner_pts, liner_out_pts, jacket_in_pts, jacket_out_pts


def _revolved_ring(
    r_in_bot: float, r_in_top: float, r_out: float, z_bot: float, z_top: float, chamfer: float
) -> bd.Part:
    """Build a crisp, chamfered circumferential hoop band revolved 360 deg around Z.

    Inner wall slopes cleanly from (r_in_bot, z_bot) to (r_in_top, z_top) so it embeds solely
    inside the outer jacket shell and never intrudes into the annular regen coolant passage.
    """
    c = min(chamfer, (z_top - z_bot) * 0.35, (r_out - max(r_in_bot, r_in_top)) * 0.45)
    pts = [
        (r_in_bot, z_bot),
        (r_out - c, z_bot),
        (r_out, z_bot + c),
        (r_out, z_top - c),
        (r_out - c, z_top),
        (r_in_top, z_top),
    ]
    with bd.BuildPart() as bp:
        with bd.BuildSketch(bd.Plane.XZ):
            bd.Polygon(*pts, align=None)
        bd.revolve(axis=bd.Axis.Z, revolution_arc=360)
    return bp.part


def _port_flange_y(z_port: float) -> float:
    """Return exact flat mating plane |Y| for the port/stbd regen duct flange at z_port."""
    _, _, _, r_base = specs.nozzle_wall_radii_at_z(z_port)
    # Find hoop protrusion at z_port
    protr = 0.0
    for zc, _, p, _ in HOOP_BANDS:
        if abs(zc - z_port) < 1.0:
            protr = p
    return r_base + protr + 12.0


def _build_nozzle_inner_liner() -> bd.Part:
    """Glass-smooth GRCop-42 inner parabolic Rao bell liner (Z = 16 to 1520 mm)."""
    inner_pts, liner_out_pts, _, _ = _sample_nozzle_curves(24)

    with bd.BuildPart() as bp:
        with bd.BuildSketch(bd.Plane.XZ):
            with bd.BuildLine():
                bd.Spline(inner_pts)
                bd.Line(inner_pts[-1], liner_out_pts[-1])
                bd.Spline(list(reversed(liner_out_pts)))
                bd.Line(liner_out_pts[0], inner_pts[0])
            bd.make_face()
        bd.revolve(axis=bd.Axis.Z, revolution_arc=360)

    part = bp.part
    part.label = "nozzle_inner_liner"
    specs.apply_look(part, specs.mat_grcop_copper)
    return part


def _build_nozzle_outer_jacket() -> bd.Part:
    """Glass-smooth SX500 outer structural shell with analytical exit torus & machined hoop bands."""
    _, _, jacket_in_pts, jacket_out_pts = _sample_nozzle_curves(24)
    r_in_0, _, _, r_out_0 = specs.nozzle_wall_radii_at_z(specs.Z_EXIT)
    r_in_16 = specs.rao_inner_r_at_z(specs.Z_LINER_BOTTOM)

    # Full smooth outer spline from Z=0 to Z=Z_THROAT (no bumps -> zero Gibbs oscillation!)
    outer_full = [(r_out_0, specs.Z_EXIT)] + jacket_out_pts
    outer_full[-1] = (specs.R_THROAT_JACKET_OUT, specs.Z_THROAT)

    with bd.BuildPart() as bp:
        with bd.BuildSketch(bd.Plane.XZ):
            with bd.BuildLine():
                bd.Line((r_in_0, specs.Z_EXIT), outer_full[0])
                bd.Spline(outer_full)
                bd.Line(outer_full[-1], jacket_in_pts[-1])
                bd.Spline(list(reversed(jacket_in_pts)))
                bd.Line(jacket_in_pts[0], (r_in_16, specs.Z_LINER_BOTTOM))
                bd.Line((r_in_16, specs.Z_LINER_BOTTOM), (r_in_0, specs.Z_EXIT))
            bd.make_face()
        bd.revolve(axis=bd.Axis.Z, revolution_arc=360)

    shell = bp.part

    # Crisp exit toroidal regen manifold collar (Z = 0..48 mm, outer radius EXACTLY R_EXIT_OUT = 650.0 mm)
    _, _, r_ji_46, _ = specs.nozzle_wall_radii_at_z(specs.Z_EXIT_MANIFOLD_TOP)
    exit_collar = _revolved_ring(
        r_in_bot=r_out_0 - 6.0,
        r_in_top=r_ji_46 + 4.0,
        r_out=specs.R_EXIT_OUT,
        z_bot=specs.Z_EXIT,
        z_top=specs.Z_EXIT_MANIFOLD_TOP,
        chamfer=7.0,
    )

    features = [exit_collar]

    # 4 crisp circumferential stiffener hoop bands + upper regen distribution collar
    for zc, h, protr, ch in HOOP_BANDS:
        z_b, z_t = zc - h / 2.0, zc + h / 2.0
        _, _, r_ji_b, r_jo_b = specs.nozzle_wall_radii_at_z(z_b)
        _, _, r_ji_t, r_jo_t = specs.nozzle_wall_radii_at_z(z_t)
        _, _, _, r_jo_mid = specs.nozzle_wall_radii_at_z(zc)
        r_in_b = r_ji_b + 5.0
        r_in_t = r_ji_t + 5.0
        r_outer_band = r_jo_mid + protr
        features.append(_revolved_ring(r_in_b, r_in_t, r_outer_band, z_b, z_t, ch))

    # Flat-faced port bosses on +Y and -Y at Z=620 and Z=1385 where the regen ducts mate cleanly
    for z_port, boss_r in ((620.0, 22.0), (1385.0, 24.0)):
        _, _, r_ji_b, r_base = specs.nozzle_wall_radii_at_z(z_port - boss_r)
        y_face = _port_flange_y(z_port)
        # Start strictly outside the inner jacket wall at the bottom of the circular boss
        y_start = r_ji_b + 6.0
        b_len = y_face - y_start
        for sign in (1.0, -1.0):
            boss = (
                bd.Pos(0.0, sign * (y_start + b_len / 2.0), z_port)
                * bd.Rot(90, 0, 0)
                * bd.Cylinder(boss_r, b_len)
            )
            features.append(boss)

    jacket = shell + features
    jacket.label = "nozzle_outer_jacket"
    specs.apply_look(jacket, specs.mat_inconel_sx500)
    return jacket


def _build_regen_transfer_duct(side: str) -> bd.Part:
    """Clean Raptor 3 flush-contoured 304L stainless steel regen coolant transfer duct.

    Mates flush onto the flat vertical port flange faces at Z=620 and Z=1385 (|Y| = _port_flange_y)
    and sweeps smoothly outside every hoop band with generous clearance (0.000 mm^3 overlap).
    """
    sign = 1.0 if side == "port" else -1.0
    pipe_r = 18.0
    flange_r = 25.0
    flange_t = 9.0

    z_bot = 620.0
    z_top = 1385.0
    y_bot_face = _port_flange_y(z_bot)
    y_top_face = _port_flange_y(z_top)

    # Tube centerline offsets cleanly outside every hoop ring (+36 mm outside smooth bell)
    # Elbow centers sit at y_face + 28 mm (leaving flange_t=9 mm + 19 mm stub to turn cleanly!)
    y_bot_elbow = y_bot_face + 28.0
    y_top_elbow = y_top_face + 28.0

    # Sample smooth outer path well clear of every hoop ring
    path_pts = [bd.Vector(0.0, sign * y_bot_elbow, z_bot)]
    for z_mid in (760.0, 930.0, 1080.0, 1200.0, 1300.0):
        _, _, _, r_base = specs.nozzle_wall_radii_at_z(z_mid)
        r_clear = r_base + 14.0 + pipe_r + 14.0  # Clear of 13 mm hoops + 18 mm pipe radius + 14 mm air
        path_pts.append(bd.Vector(0.0, sign * r_clear, z_mid))
    path_pts.append(bd.Vector(0.0, sign * y_top_elbow, z_top))

    path_edge = bd.Edge.make_spline(path_pts)
    start_plane = bd.Plane(origin=path_edge.position_at(0.0), z_dir=path_edge.tangent_at(0.0))
    section = start_plane * bd.Face(bd.Wire.make_circle(pipe_r))
    tube = bd.sweep(section, path=path_edge)

    parts = [tube]

    # End elbows, round bends, and flat-faced mating flanges seated cleanly at |Y| = y_face
    for z_p, y_face, y_elbow in ((z_bot, y_bot_face, y_bot_elbow), (z_top, y_top_face, y_top_elbow)):
        stub_len = y_elbow - y_face
        # Elbow sphere corner
        parts.append(bd.Pos(0.0, sign * y_elbow, z_p) * bd.Sphere(pipe_r))
        # Horizontal radial stub from y_face to y_elbow
        parts.append(
            bd.Pos(0.0, sign * (y_face + stub_len / 2.0), z_p)
            * bd.Rot(90, 0, 0)
            * bd.Cylinder(pipe_r, stub_len)
        )
        # Machined flange collar flush at y_face (extends outward from y_face to y_face + flange_t)
        parts.append(
            bd.Pos(0.0, sign * (y_face + flange_t / 2.0), z_p)
            * bd.Rot(90, 0, 0)
            * bd.Cylinder(flange_r, flange_t)
        )

    # Two sleek mid-span clamp rings around the pipe at Z=930 and Z=1200 (clear of bell hoops)
    for z_c in (930.0, 1200.0):
        _, _, _, r_base = specs.nozzle_wall_radii_at_z(z_c)
        r_clear = r_base + 14.0 + pipe_r + 14.0
        # Approximate local tangent from bell slope
        _, _, _, r_hi = specs.nozzle_wall_radii_at_z(z_c + 10.0)
        _, _, _, r_lo = specs.nozzle_wall_radii_at_z(z_c - 10.0)
        t_vec = bd.Vector(0.0, sign * (r_hi - r_lo) / 20.0, 1.0).normalized()
        c_plane = bd.Plane(origin=bd.Vector(0.0, sign * r_clear, z_c), z_dir=t_vec)
        parts.append(bd.extrude(c_plane * bd.Face(bd.Wire.make_circle(pipe_r + 5.0)), amount=16.0, both=True))

    duct = parts[0] + parts[1:]
    duct.label = f"nozzle_regen_duct_{side}"
    specs.apply_look(duct, specs.mat_stainless_304l)
    return duct


@model
def nozzle():
    """Complete Raptor 3 Sea-Level regeneratively-cooled bell nozzle assembly."""
    liner = _build_nozzle_inner_liner()
    jacket = _build_nozzle_outer_jacket()
    duct_port = _build_regen_transfer_duct("port")
    duct_stbd = _build_regen_transfer_duct("stbd")

    bb = jacket.bounding_box()
    assert abs(bb.size.X - specs.EXIT_DIAMETER) < 0.2, f"Exit OD X mismatch: {bb.size}"
    assert abs(bb.size.Y - specs.EXIT_DIAMETER) < 0.2, f"Exit OD Y mismatch: {bb.size}"
    assert abs(bb.min.Z - specs.Z_EXIT) < 0.1, f"Exit Z mismatch: {bb.min.Z}"
    assert abs(bb.max.Z - specs.Z_THROAT) < 0.1, f"Throat Z mismatch: {bb.max.Z}"

    return bd.Compound(children=[liner, jacket, duct_port, duct_stbd], label="nozzle")


if __name__ == "__main__":
    nozzle()
