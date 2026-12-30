"""Representative SpaceX Starship test articles for pad interface verification and configuration views.

Models:
  - raptor_engine_sl: Compact Sea-Level Raptor engine (1.18 m exit dia, 3.1 m tall, origin at top gimbal).
  - raptor_engine_vac: Extended Raptor Vacuum (RVac) engine (2.3 m exit dia, 4.6 m tall, origin at top gimbal).
  - super_heavy_booster_aft: 9.0 m Super Heavy Booster aft stage with 33 Raptor SL engines & 20 clamp lugs.
  - starship_ship_aft: 9.0 m Starship Upper Stage aft section with 3 SL + 3 RVac engines, TPS tiles & aft flaps.
"""

import math
import build123d as bd
from cad import model

from lib import dimensions as D
from lib import materials as M
from lib.geo import cylinder_between, fuse_many


def _revolve_bell_nozzle(z_top, z_exit, r_chamber, r_throat, z_throat, r_exit, wall_t=35.0):
    """Build a smooth revolved rocket bell nozzle solid with realistic chamber/throat/bell contour."""
    # Smooth outer & inner bell profile points (r, z) in XZ plane
    outer_pts = [
        (r_chamber, z_top),
        (r_chamber, z_throat + 280.0),
        (r_throat + wall_t, z_throat),
        (r_throat + (r_exit - r_throat) * 0.42 + wall_t, z_throat + (z_exit - z_throat) * 0.25),
        (r_throat + (r_exit - r_throat) * 0.78 + wall_t, z_throat + (z_exit - z_throat) * 0.62),
        (r_exit, z_exit),
    ]
    inner_pts = [
        (r_exit - wall_t, z_exit),
        (r_throat + (r_exit - r_throat) * 0.78, z_throat + (z_exit - z_throat) * 0.62),
        (r_throat + (r_exit - r_throat) * 0.42, z_throat + (z_exit - z_throat) * 0.25),
        (r_throat, z_throat),
        (r_chamber - wall_t * 1.4, z_throat + 280.0),
        (r_chamber - wall_t * 1.4, z_top),
    ]
    with bd.BuildPart() as bp:
        with bd.BuildSketch(bd.Plane.XZ):
            with bd.BuildLine():
                bd.Spline(outer_pts)
                bd.Line(outer_pts[-1], inner_pts[0])
                bd.Spline(inner_pts)
                bd.Line(inner_pts[-1], outer_pts[0])
            bd.make_face()
        bd.revolve(axis=bd.Axis.Z, revolution_arc=360.0)
    return bp.part


@model
def raptor_engine_sl():
    """Raptor Sea-Level engine (origin at top gimbal mount Z=0, nozzle exit at Z=-3,100 mm, OD=1,180 mm)."""
    # Regeneratively cooled combustion chamber + parabolic bell nozzle (Z = -1,150 .. -3,100)
    nozzle = _revolve_bell_nozzle(
        z_top=-1150.0,
        z_exit=-3100.0,
        r_chamber=310.0,
        r_throat=205.0,
        z_throat=-1520.0,
        r_exit=590.0,   # 1,180 mm OD -> guarantees 15+ mm clearance in Super Heavy 20-engine outer ring
        wall_t=32.0,
    )
    # Main injector head, gimbal block, and top thrust dome cap (Z = -1,180 .. 0)
    head = bd.Pos(0, 0, -1180.0) * bd.Cylinder(
        335.0, 560.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    gimbal_neck = bd.Pos(0, 0, -640.0) * bd.Cylinder(
        220.0, 440.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    gimbal_flange = bd.Pos(0, 0, -220.0) * bd.Cylinder(
        320.0, 220.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    # Dual staged-combustion turbopump housings (LOX on +X, CH4 on -X) + transfer manifolds
    lox_pump = bd.Pos(340.0, 0.0, -980.0) * bd.Cylinder(
        185.0, 620.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    ch4_pump = bd.Pos(-340.0, 0.0, -980.0) * bd.Cylinder(
        185.0, 620.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    # External nozzle cooling manifold stiffening bands
    ring1 = bd.Pos(0, 0, -2100.0) * bd.Torus(major_radius=445.0, minor_radius=24.0)
    ring2 = bd.Pos(0, 0, -2850.0) * bd.Torus(major_radius=565.0, minor_radius=26.0)
    # Twin TVC actuator struts (angled from gimbal collar to mid-chamber)
    tvc1 = cylinder_between((250.0, 240.0, -180.0), (260.0, 290.0, -1420.0), 42.0)
    tvc2 = cylinder_between((-250.0, 240.0, -180.0), (-260.0, 290.0, -1420.0), 42.0)

    engine = fuse_many([nozzle, head, gimbal_neck, gimbal_flange, lox_pump, ch4_pump, ring1, ring2, tvc1, tvc2])
    M.apply_look(engine, M.raptor_inconel, label="raptor_sl_engine")
    return engine


@model
def raptor_engine_vac():
    """Raptor Vacuum (RVac) engine (origin at top gimbal mount Z=0, extended nozzle exit at Z=-4,600 mm, OD=2,300 mm)."""
    nozzle = _revolve_bell_nozzle(
        z_top=-1150.0,
        z_exit=-4600.0,
        r_chamber=315.0,
        r_throat=210.0,
        z_throat=-1520.0,
        r_exit=1150.0,  # 2,300 mm extended vacuum exit bell
        wall_t=36.0,
    )
    head = bd.Pos(0, 0, -1180.0) * bd.Cylinder(
        340.0, 560.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    gimbal_neck = bd.Pos(0, 0, -640.0) * bd.Cylinder(
        220.0, 440.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    gimbal_flange = bd.Pos(0, 0, -220.0) * bd.Cylinder(
        340.0, 220.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    lox_pump = bd.Pos(350.0, 0.0, -980.0) * bd.Cylinder(
        190.0, 620.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    ch4_pump = bd.Pos(-350.0, 0.0, -980.0) * bd.Cylinder(
        190.0, 620.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    # 4 external stiffening hoop rings along the huge radiative RVac nozzle extension
    rings = [
        bd.Pos(0, 0, -2400.0) * bd.Torus(major_radius=680.0, minor_radius=28.0),
        bd.Pos(0, 0, -3200.0) * bd.Torus(major_radius=885.0, minor_radius=28.0),
        bd.Pos(0, 0, -3950.0) * bd.Torus(major_radius=1050.0, minor_radius=30.0),
        bd.Pos(0, 0, -4560.0) * bd.Torus(major_radius=1150.0, minor_radius=32.0),
    ]
    engine = fuse_many([nozzle, head, gimbal_neck, gimbal_flange, lox_pump, ch4_pump, *rings])
    M.apply_look(engine, M.raptor_vac_niobium, label="raptor_vac_engine")
    return engine


@model
def super_heavy_booster_aft():
    """Super Heavy Booster aft 16.5 m test stage with 33 Raptor SL engines & 20 pad clamp lugs.

    Placed directly in world test-pad coordinates resting on the 20 Main Hold-Down Clamps at Z = 12,850 mm.
    """
    z_base = D.BOOSTER_SEAT_Z  # 12,850 mm
    hull_h = 16500.0           # Top at Z = 29,350 mm
    r_out = D.VEHICLE_RADIUS   # 4,500 mm
    r_in = r_out - 120.0

    # Cylindrical 304L stainless steel booster hull & recessed engine bay skirt
    hull = (
        bd.Pos(0, 0, z_base) * bd.Cylinder(r_out, hull_h, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
        - bd.Pos(0, 0, z_base - 50.0) * bd.Cylinder(r_in, 2400.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    )
    # 20 external base hold-down lugs (R = 4,480..4,760, Z = 12,850..13,150) — lock into the 20 pad clamps
    lugs = []
    lug_proto = bd.Pos(4620.0, 0.0, z_base) * bd.Box(
        280.0, 200.0, 300.0,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    for k in range(D.CLAMP_COUNT):
        lugs.append(bd.Rot(0, 0, k * (360.0 / D.CLAMP_COUNT)) * lug_proto)

    # Twin longitudinal aerodynamic chine fairings along +Y and -Y (clear of East QD at +X)
    chines = []
    for sy in (-1.0, 1.0):
        chines.append(
            bd.Pos(0.0, sy * (r_out + 180.0), z_base + 1200.0)
            * bd.Box(920.0, 420.0, hull_h - 2200.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
        )

    # Circumferential ring-weld accent bands
    bands = [
        bd.Pos(0, 0, z_base + dz) * bd.Torus(major_radius=r_out, minor_radius=18.0)
        for dz in (2400.0, 6000.0, 9600.0, 13200.0, hull_h - 40.0)
    ]

    booster_hull = fuse_many([hull, *lugs, *chines, *bands])
    M.apply_look(booster_hull, M.stainless_304l, label="booster_stainless_hull")

    # Booster Quick Disconnect (BQD) receptacle panel conformed cleanly to outer hull + weld bands
    bqd_x = math.sqrt(r_out**2 - D.BQD_HINGE_Y**2)
    hull_clip = bd.Pos(0, 0, z_base) * bd.Cylinder(
        r_out + 22.0, hull_h, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    bqd_panel = (
        bd.Pos(bqd_x + 120.0, D.BQD_HINGE_Y, D.BQD_HINGE_Z)
        * bd.Box(420.0, 960.0, 1100.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.CENTER))
        - hull_clip
    )
    M.apply_look(bqd_panel, M.structural_steel_dark, label="booster_qd_receptacle")

    # 33 Raptor Sea-Level Engines mounted to internal thrust puck at Z = 15,050 mm (exits at Z = 11,950 mm)
    # Exact non-overlapping packing verified:
    #   Inner 3 @ R = 820 mm | Middle 10 @ R = 2,240 mm | Outer 20 @ R = 3,820 mm
    raptor_proto = raptor_engine_sl().shape
    z_gimbal = z_base + 2200.0  # 15,050 mm -> exits at 11,950 mm inside mount bore (Z = 9,500..12,500)
    engines = []

    ring_specs = [
        ("inner", 3, 820.0, 0.0),
        ("mid", 10, 2240.0, 18.0),
        ("outer", 20, 3820.0, 9.0),
    ]
    idx = 0
    for ring_name, count, radius, offset_deg in ring_specs:
        for k in range(count):
            idx += 1
            ang = offset_deg + k * (360.0 / count)
            rad = math.radians(ang)
            ex = radius * math.cos(rad)
            ey = radius * math.sin(rad)
            eng = bd.Pos(ex, ey, z_gimbal) * bd.Rot(0, 0, ang) * raptor_proto
            eng.label = f"booster_raptor_{ring_name}_{idx:02d}"
            engines.append(eng)

    engine_cluster = bd.Compound(children=engines, label="booster_33_raptor_cluster")
    return bd.Compound(
        children=[booster_hull, bqd_panel, engine_cluster],
        label="super_heavy_booster_aft",
    )


@model
def starship_ship_aft():
    """Starship Upper Stage (Ship) aft 15.6 m test stage with 3 SL + 3 RVac engines, TPS belly & aft flaps.

    Placed directly in world coordinates resting on the 6 Ship Adapter load cells at Z = 15,400 mm.
    """
    z_base = D.SHIP_SEAT_Z     # 15,400 mm
    hull_h = 15600.0           # Top at Z = 31,000 mm
    r_out = D.VEHICLE_RADIUS   # 4,500 mm
    r_in = r_out - 120.0

    # 304L stainless steel Ship hull + recessed engine skirt bay
    hull = (
        bd.Pos(0, 0, z_base) * bd.Cylinder(r_out, hull_h, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
        - bd.Pos(0, 0, z_base - 50.0) * bd.Cylinder(r_in, 2400.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    )
    # 6 aft skirt hold-down interface pads resting flush on the 6 adapter load cells (Z = 15,400)
    pads = []
    for k in range(D.SHIP_ADAPTER_CLAMP_COUNT):
        ang = k * 60.0 + 30.0
        pad = (
            bd.Rot(0, 0, ang)
            * bd.Pos(4500.0, 0.0, z_base)
            * bd.Box(240.0, 260.0, 320.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
        )
        pads.append(pad)

    bands = [
        bd.Pos(0, 0, z_base + dz) * bd.Torus(major_radius=r_out, minor_radius=18.0)
        for dz in (2400.0, 6200.0, 10000.0, 13800.0, hull_h - 40.0)
    ]
    ship_hull = fuse_many([hull, *pads, *bands])
    M.apply_look(ship_hull, M.stainless_304l, label="ship_stainless_hull")

    # Black Ceramic TPS Heatshield Belly Shell on West (-X) windward hemisphere (clear of 18 mm weld bands)
    r_t_in = r_out + 22.0
    r_t_out = r_out + 85.0
    a0, a1 = math.radians(115.0), math.radians(245.0)
    am = math.radians(180.0)
    tps_wire = bd.Wire([
        bd.Edge.make_three_point_arc(
            bd.Vector(r_t_in * math.cos(a0), r_t_in * math.sin(a0), z_base + 500.0),
            bd.Vector(r_t_in * math.cos(am), r_t_in * math.sin(am), z_base + 500.0),
            bd.Vector(r_t_in * math.cos(a1), r_t_in * math.sin(a1), z_base + 500.0),
        ),
        bd.Edge.make_line(
            bd.Vector(r_t_in * math.cos(a1), r_t_in * math.sin(a1), z_base + 500.0),
            bd.Vector(r_t_out * math.cos(a1), r_t_out * math.sin(a1), z_base + 500.0),
        ),
        bd.Edge.make_three_point_arc(
            bd.Vector(r_t_out * math.cos(a1), r_t_out * math.sin(a1), z_base + 500.0),
            bd.Vector(r_t_out * math.cos(am), r_t_out * math.sin(am), z_base + 500.0),
            bd.Vector(r_t_out * math.cos(a0), r_t_out * math.sin(a0), z_base + 500.0),
        ),
        bd.Edge.make_line(
            bd.Vector(r_t_out * math.cos(a0), r_t_out * math.sin(a0), z_base + 500.0),
            bd.Vector(r_t_in * math.cos(a0), r_t_in * math.sin(a0), z_base + 500.0),
        ),
    ])
    tps_shell = bd.extrude(bd.make_face(tps_wire), amount=hull_h - 500.0, dir=(0, 0, 1))
    M.apply_look(tps_shell, M.tps_tile_black, label="ship_tps_heatshield")

    # Twin Hinged Aft Aero Flaps on +Y and -Y sides (swept slightly leeward toward +X/+Y or neutral)
    flaps = []
    for side_name, sy in (("north", 1.0), ("south", -1.0)):
        # Trapezoidal tapered aero flap projecting cleanly outward from hull (22 mm hinge clearance outside weld bands)
        pts_yz = [
            (sy * (r_out + 22.0), z_base + 900.0),
            (sy * (r_out + 3800.0), z_base + 1400.0),
            (sy * (r_out + 3200.0), z_base + 9800.0),
            (sy * (r_out + 22.0), z_base + 12800.0),
        ]
        if sy < 0:
            pts_yz = list(reversed(pts_yz))
        f_face = bd.make_face(bd.Wire.make_polygon([bd.Vector(-260.0, y, z) for y, z in pts_yz]))
        flap = bd.extrude(f_face, amount=520.0, dir=(1, 0, 0))
        M.apply_look(flap, M.tps_tile_black, label=f"ship_aft_flap_{side_name}")
        flaps.append(flap)

    # Ship Quick Disconnect (SQD) port plate conformed cleanly to outer hull + weld bands
    sqd_x = math.sqrt(r_out**2 - D.SQD_HINGE_Y**2)
    ship_hull_clip = bd.Pos(0, 0, z_base) * bd.Cylinder(
        r_out + 22.0, hull_h, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    sqd_panel = (
        bd.Pos(sqd_x + 120.0, D.SQD_HINGE_Y, D.SQD_HINGE_Z)
        * bd.Box(420.0, 920.0, 1050.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.CENTER))
        - ship_hull_clip
    )
    M.apply_look(sqd_panel, M.structural_steel_dark, label="ship_qd_receptacle")

    # 6-Engine Propulsion Bay (3 Center Raptor SL + 3 Outer Raptor Vacuum) mounted at Z = 17,600 mm
    raptor_sl = raptor_engine_sl().shape
    raptor_vac = raptor_engine_vac().shape
    z_gimbal = z_base + 2200.0  # 17,600 mm -> SL exits at 14,500, RVac exits at 13,000 inside adapter shrouds!

    engines = []
    for k in range(3):
        ang = 60.0 + k * 120.0
        rad = math.radians(ang)
        eng = bd.Pos(850.0 * math.cos(rad), 850.0 * math.sin(rad), z_gimbal) * bd.Rot(0, 0, ang) * raptor_sl
        eng.label = f"ship_raptor_sl_{k + 1}"
        engines.append(eng)

    for k in range(3):
        ang = k * 120.0
        rad = math.radians(ang)
        eng = bd.Pos(2650.0 * math.cos(rad), 2650.0 * math.sin(rad), z_gimbal) * bd.Rot(0, 0, ang) * raptor_vac
        eng.label = f"ship_raptor_vac_{k + 1}"
        engines.append(eng)

    engine_cluster = bd.Compound(children=engines, label="ship_6_raptor_cluster")
    return bd.Compound(
        children=[ship_hull, tps_shell, *flaps, sqd_panel, engine_cluster],
        label="starship_ship_aft",
    )


if __name__ == "__main__":
    raptor_engine_sl()
    raptor_engine_vac()
    super_heavy_booster_aft()
    starship_ship_aft()
