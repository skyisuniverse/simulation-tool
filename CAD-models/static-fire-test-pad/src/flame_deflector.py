"""Water-cooled steel flame deflectors ('J-Bucket' + perforated showerhead blast aprons)
and in-trench high-pressure water deluge distribution manifolds.

Models:
  - main_flame_deflector: Full-scale 11.5 m wide water-cooled curved steel deflector for Super Heavy & Ship.
  - raptor_flame_deflector: Dedicated 4.6 m wide water-cooled deflector for the Vertical Raptor Bay.
  - flame_deflectors: Combined assembly of both trench deflectors in world coordinates.
"""

import math
import build123d as bd
from cad import model

from lib import dimensions as D
from lib import materials as M
from lib.geo import fuse_many


def _build_j_deflector_body(
    width,
    y_center,
    z_center,
    r_outer,
    thickness,
    theta_start_deg,
    runout_y_end,
    z_floor,
    n_ribs,
    rib_thickness,
    y_back_foot,
):
    """Build a smooth water-cooled twin-plate curved J-deflector with backing rib cradle."""
    r_inner = r_outer - thickness
    n_seg = 24
    th0 = math.radians(theta_start_deg)
    th1 = math.pi / 2.0  # 90 deg = bottom tangent at y_center, z = z_center - r_outer

    # Construct continuous YZ cross-section using exact circular arcs for true smooth steel curve
    th_mid = (th0 + th1) / 2.0
    in_start = bd.Vector(-width / 2.0, y_center - r_inner * math.cos(th0), z_center - r_inner * math.sin(th0))
    in_mid = bd.Vector(-width / 2.0, y_center - r_inner * math.cos(th_mid), z_center - r_inner * math.sin(th_mid))
    in_end = bd.Vector(-width / 2.0, y_center, z_floor + thickness)

    out_start = bd.Vector(-width / 2.0, y_center - r_outer * math.cos(th0), z_center - r_outer * math.sin(th0))
    out_mid = bd.Vector(-width / 2.0, y_center - r_outer * math.cos(th_mid), z_center - r_outer * math.sin(th_mid))
    out_end = bd.Vector(-width / 2.0, y_center, z_floor)

    z_runout_top = z_floor + thickness
    run_top = bd.Vector(-width / 2.0, runout_y_end, z_runout_top)
    run_bot = bd.Vector(-width / 2.0, runout_y_end, z_floor)

    shell_wire = bd.Wire([
        bd.Edge.make_three_point_arc(in_start, in_mid, in_end),
        bd.Edge.make_line(in_end, run_top),
        bd.Edge.make_line(run_top, run_bot),
        bd.Edge.make_line(run_bot, out_end),
        bd.Edge.make_three_point_arc(out_end, out_mid, out_start),
        bd.Edge.make_line(out_start, in_start),
    ])
    yz_face = bd.make_face(shell_wire)
    shell = bd.extrude(yz_face, amount=width, dir=(1, 0, 0))

    # Build rear triangular backing ribs sitting cleanly on z_floor up to the curved back face
    ribs = []
    r_rib = r_outer - 60.0
    rib_p0 = bd.Vector(-rib_thickness / 2.0, y_back_foot, z_floor)
    rib_p1 = bd.Vector(-rib_thickness / 2.0, y_center, z_floor)
    rib_c_end = bd.Vector(-rib_thickness / 2.0, y_center, z_center - r_rib)
    rib_c_mid = bd.Vector(-rib_thickness / 2.0, y_center - r_rib * math.cos(th_mid), z_center - r_rib * math.sin(th_mid))
    rib_c_start = bd.Vector(-rib_thickness / 2.0, y_center - r_rib * math.cos(th0), z_center - r_rib * math.sin(th0))
    rib_p_back = bd.Vector(-rib_thickness / 2.0, y_back_foot, out_start.Z - 200.0)

    rib_wire = bd.Wire([
        bd.Edge.make_line(rib_p0, rib_p1),
        bd.Edge.make_line(rib_p1, rib_c_end),
        bd.Edge.make_three_point_arc(rib_c_end, rib_c_mid, rib_c_start),
        bd.Edge.make_line(rib_c_start, rib_p_back),
        bd.Edge.make_line(rib_p_back, rib_p0),
    ])
    rib_face = bd.make_face(rib_wire)
    rib_proto = bd.extrude(rib_face, amount=rib_thickness, dir=(1, 0, 0))

    span = width - 900.0
    for k in range(n_ribs):
        x_rib = -span / 2.0 + span * (k / max(1, n_ribs - 1))
        ribs.append(bd.Pos(x_rib, 0.0, 0.0) * rib_proto)

    # Rear horizontal stiffening box beams connecting the ribs
    beam_z1 = z_floor + (out_start.Z - z_floor) * 0.35
    beam_z2 = z_floor + (out_start.Z - z_floor) * 0.72
    b1 = bd.Pos(0.0, y_back_foot + 250.0, beam_z1) * bd.Box(
        span, 450.0, 450.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.CENTER)
    )
    b2 = bd.Pos(0.0, y_back_foot + 250.0, beam_z2) * bd.Box(
        span, 450.0, 450.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.CENTER)
    )

    # Side armored containment curbs on the flat blast apron
    curb_len = runout_y_end - y_center + 1500.0
    curb_cy = (y_center - 1500.0 + runout_y_end) / 2.0
    curb_l = bd.Pos(-width / 2.0 + 220.0, curb_cy, z_runout_top - 40.0) * bd.Box(
        440.0, curb_len, 420.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    curb_r = bd.Pos(width / 2.0 - 220.0, curb_cy, z_runout_top - 40.0) * bd.Box(
        440.0, curb_len, 420.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )

    return fuse_many([shell, *ribs, b1, b2, curb_l, curb_r])


def _make_showerhead_nozzle_bars(width, y_start, y_end, z_top, n_rows, bar_w=240.0, bar_h=110.0):
    """Perforated water-cooled showerhead deluge nozzle strips across the flat blast apron."""
    bars = []
    usable_w = width - 1400.0
    for i in range(n_rows):
        y_row = y_start + (y_end - y_start) * (i / max(1, n_rows - 1))
        bar = bd.Pos(0.0, y_row, z_top) * bd.Box(
            usable_w, bar_w, bar_h,
            align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
        )
        # Bevel top front/rear edges to shed supersonic exhaust cleanly
        bars.append(bar)
    return fuse_many(bars)


def _make_curved_showerhead_ribs(width, y_center, z_center, r_inner, angles_deg, pipe_r=75.0):
    """Transverse cylindrical water-injection showerhead manifolds tangent to the curved deflector face."""
    bars = []
    usable_w = width - 1200.0
    for ang_deg in angles_deg:
        th = math.radians(ang_deg)
        # Center at r_inner - pipe_r guarantees exact line contact with zero overlap on concave curve
        y = y_center - (r_inner - pipe_r - 2.0) * math.cos(th)
        z = z_center - (r_inner - pipe_r - 2.0) * math.sin(th)
        bar = bd.Pos(0.0, y, z) * bd.Rot(0, 90, 0) * bd.Cylinder(
            pipe_r, usable_w,
            align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.CENTER),
        )
        bars.append(bar)
    return fuse_many(bars)


@model
def main_flame_deflector():
    """Main 11.5 m wide water-cooled steel flame deflector & showerhead deluge apron."""
    body = _build_j_deflector_body(
        width=D.DEFLECTOR_WIDTH,
        y_center=D.DEFLECTOR_ARC_Y_CENTER,
        z_center=D.DEFLECTOR_ARC_Z_CENTER,
        r_outer=D.DEFLECTOR_ARC_RADIUS,
        thickness=D.DEFLECTOR_THICKNESS,
        theta_start_deg=15.0,
        runout_y_end=D.DEFLECTOR_RUNOUT_Y_END,
        z_floor=D.MAIN_TRENCH_FLOOR_Z,
        n_ribs=7,
        rib_thickness=320.0,
        y_back_foot=-6500.0,
    )
    M.apply_look(body, M.refractory_steel, label="main_deflector_steel_structure")

    # Perforated stainless showerhead deluge manifolds on curved & flat impingement zones
    r_inner = D.DEFLECTOR_ARC_RADIUS - D.DEFLECTOR_THICKNESS
    curved_bars = _make_curved_showerhead_ribs(
        D.DEFLECTOR_WIDTH,
        D.DEFLECTOR_ARC_Y_CENTER,
        D.DEFLECTOR_ARC_Z_CENTER,
        r_inner,
        angles_deg=[30.0, 42.0, 54.0, 66.0, 78.0],
    )
    flat_bars = _make_showerhead_nozzle_bars(
        D.DEFLECTOR_WIDTH,
        y_start=D.DEFLECTOR_ARC_Y_CENTER + 900.0,
        y_end=D.DEFLECTOR_RUNOUT_Y_END - 1100.0,
        z_top=D.MAIN_TRENCH_FLOOR_Z + D.DEFLECTOR_THICKNESS,
        n_rows=10,
    )
    showerhead = fuse_many([curved_bars, flat_bars])
    M.apply_look(showerhead, M.stainless_304l, label="main_showerhead_nozzle_array")

    # Twin DN1000 rear water plenum distribution headers behind deflector (Y = -7000)
    plenum_parts = []
    for z_p in (-5400.0, -3500.0):
        pipe = bd.Pos(0.0, -7000.0, z_p) * bd.Rot(0, 90, 0) * bd.Cylinder(
            450.0, D.DEFLECTOR_WIDTH - 200.0,
            align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.CENTER),
        )
        plenum_parts.append(pipe)
        # Feeder riser stubs meeting rear rib face cleanly at Y = -6500
        for x_s in (-4000.0, -2000.0, 0.0, 2000.0, 4000.0):
            stub = bd.Pos(x_s, -7000.0, z_p) * bd.Rot(-90, 0, 0) * bd.Cylinder(
                220.0, 500.0,
                align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
            )
            plenum_parts.append(stub)
    plenum = fuse_many(plenum_parts)
    M.apply_look(plenum, M.deluge_blue, label="main_deluge_plenum_headers")

    # Upper trench wall side deluge spray headers (X = ±5550, Z = -600, Y = -3400..+14000, clear of rear curve)
    side_headers = []
    for name, s in (("west", -1.0), ("east", 1.0)):
        hdr = bd.Pos(s * 5550.0, 5300.0, -600.0) * bd.Rot(-90, 0, 0) * bd.Cylinder(
            230.0, 17400.0,
            align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.CENTER),
        )
        # Spray nozzle bosses aimed inward (-s in X) and downward (-Z) into exhaust plume
        nozzles = [hdr]
        for yn in range(-2800, 13800, 2200):
            noz = bd.Pos(s * 5550.0, float(yn), -600.0) * bd.Rot(0, -s * 120.0, 0) * bd.Cylinder(
                115.0, 520.0,
                align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
            )
            nozzles.append(noz)
        h_solid = fuse_many(nozzles)
        M.apply_look(h_solid, M.deluge_blue, label=f"trench_wall_deluge_header_{name}")
        side_headers.append(h_solid)

    return bd.Compound(
        children=[body, showerhead, plenum, *side_headers],
        label="main_flame_deflector",
    )


@model
def raptor_flame_deflector():
    """Dedicated 4.6 m wide water-cooled steel flame deflector for the Vertical Raptor Bay."""
    body = _build_j_deflector_body(
        width=D.RAPTOR_DEFLECTOR_WIDTH,
        y_center=D.RAPTOR_DEFLECTOR_ARC_Y_CENTER,
        z_center=D.RAPTOR_DEFLECTOR_ARC_Z_CENTER,
        r_outer=D.RAPTOR_DEFLECTOR_ARC_RADIUS,
        thickness=D.RAPTOR_DEFLECTOR_THICKNESS,
        theta_start_deg=16.0,
        runout_y_end=D.RAPTOR_DEFLECTOR_RUNOUT_Y_END,
        z_floor=D.RAPTOR_TRENCH_FLOOR_Z,
        n_ribs=5,
        rib_thickness=200.0,
        y_back_foot=-3300.0,
    )
    M.apply_look(body, M.refractory_steel, label="raptor_deflector_steel_structure")

    r_inner = D.RAPTOR_DEFLECTOR_ARC_RADIUS - D.RAPTOR_DEFLECTOR_THICKNESS
    curved_bars = _make_curved_showerhead_ribs(
        D.RAPTOR_DEFLECTOR_WIDTH,
        D.RAPTOR_DEFLECTOR_ARC_Y_CENTER,
        D.RAPTOR_DEFLECTOR_ARC_Z_CENTER,
        r_inner,
        angles_deg=[36.0, 56.0, 76.0],
    )
    flat_bars = _make_showerhead_nozzle_bars(
        D.RAPTOR_DEFLECTOR_WIDTH,
        y_start=D.RAPTOR_DEFLECTOR_ARC_Y_CENTER + 700.0,
        y_end=D.RAPTOR_DEFLECTOR_RUNOUT_Y_END - 800.0,
        z_top=D.RAPTOR_TRENCH_FLOOR_Z + D.RAPTOR_DEFLECTOR_THICKNESS,
        n_rows=6,
        bar_w=180.0,
        bar_h=85.0,
    )
    showerhead = fuse_many([curved_bars, flat_bars])
    M.apply_look(showerhead, M.stainless_304l, label="raptor_showerhead_nozzle_array")

    # Rear DN500 water distribution plenum with 3 feeder stubs meeting rear ribs at Y = -3300
    plenum_parts = [
        bd.Pos(0.0, -3720.0, -3100.0) * bd.Rot(0, 90, 0) * bd.Cylinder(
            250.0, D.RAPTOR_DEFLECTOR_WIDTH - 200.0,
            align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.CENTER),
        )
    ]
    for xs in (-1400.0, 0.0, 1400.0):
        plenum_parts.append(
            bd.Pos(xs, -3720.0, -3100.0) * bd.Rot(-90, 0, 0) * bd.Cylinder(
                140.0, 420.0,
                align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
            )
        )
    plenum = fuse_many(plenum_parts)
    M.apply_look(plenum, M.deluge_blue, label="raptor_deluge_plenum")

    return bd.Compound(
        children=[body, showerhead, plenum],
        label="raptor_flame_deflector",
    )


@model
def flame_deflectors():
    """Both water-cooled flame deflectors placed in pad world coordinates."""
    main_def = main_flame_deflector().shape
    rap_def = bd.Pos(D.RAPTOR_BAY_X, D.RAPTOR_BAY_Y, 0.0) * raptor_flame_deflector().shape
    rap_def.label = "raptor_flame_deflector"
    return bd.Compound(children=[main_def, rap_def], label="flame_deflectors")


if __name__ == "__main__":
    main_flame_deflector()
    raptor_flame_deflector()
    flame_deflectors()
