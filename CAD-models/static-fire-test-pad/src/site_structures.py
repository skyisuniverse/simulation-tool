"""Hardened Pad Site Structures: DAQ Telemetry Bunker, 4 Lightning Protection Towers,
and Armored High-Speed Optical Camera Bunkers.

Models:
  - site_structures: Complete perimeter safety, telemetry, and lightning protection structures.
"""

import build123d as bd
from cad import model

from lib import dimensions as D
from lib import materials as M
from lib.geo import fuse_many


def _make_daq_bunker():
    """Blast-resistant reinforced concrete Data Acquisition (DAQ) & pad control bunker."""
    bx, by = D.BUNKER_X, D.BUNKER_Y
    sx, sy, h = D.BUNKER_SIZE_X, D.BUNKER_SIZE_Y, D.BUNKER_HEIGHT

    # Main sloped-roof monolithic concrete bunker shell (Z = 0..4,000)
    body = bd.Pos(bx, by, 0.0) * bd.Box(
        sx, sy, h, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    # Bevel upper perimeter edges for blast deflection
    top_edges = body.edges().filter_by(lambda e: abs(e.center().Z - h) < 10.0)
    body = body.chamfer(450.0, None, top_edges)

    # Protected South-side entrance vestibule (Y = -9,000 .. -10,000)
    vestibule = bd.Pos(bx, by - sy / 2.0 - 450.0, 0.0) * bd.Box(
        2600.0, 900.0, 2900.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    concrete = fuse_many([body, vestibule])
    M.apply_look(concrete, M.concrete_blast_wall, label="daq_telemetry_bunker")

    # Armored steel blast door on South vestibule + roof telemetry mast & microwave dish
    door = bd.Pos(bx, by - sy / 2.0 - 940.0, 0.0) * bd.Box(
        1400.0, 80.0, 2300.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    mast = bd.Pos(bx + 2200.0, by - 1200.0, h) * bd.Cylinder(
        160.0, 4200.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    dish = (
        bd.Pos(bx + 2200.0, by - 1200.0, h + 3400.0)
        * bd.Rot(0, -68.0, 0)
        * bd.Cylinder(720.0, 180.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.CENTER))
    )
    # Roof optical tracking dome pedestal
    cam_ped = bd.Pos(bx - 2200.0, by + 1200.0, h) * bd.Cylinder(
        480.0, 1200.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    cam_dome = bd.Pos(bx - 2200.0, by + 1200.0, h + 1200.0) * bd.Sphere(460.0)
    hardware = fuse_many([door, mast, dish, cam_ped, cam_dome])
    M.apply_look(hardware, M.structural_steel_dark, label="daq_bunker_telemetry_hardware")
    return concrete, hardware


def _make_lightning_tower_proto():
    """38 m tall tapered galvanized steel lightning arrestor tower with concrete base & aviation beacon."""
    h = D.LIGHTNING_TOWER_HEIGHT
    plinth = bd.Pos(0, 0, 0.0) * bd.Box(
        2600.0, 2600.0, 500.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    mast = bd.Pos(0, 0, 500.0) * bd.Cone(
        bottom_radius=540.0, top_radius=150.0, height=h - 4500.0,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    # Upper floodlight service crossarm at Z = 26,000 mm
    crossarm = bd.Pos(0, 0, 26000.0) * bd.Box(
        3400.0, 320.0, 320.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.CENTER)
    )
    # Lightning finial rod (Z = 34,000..38,000)
    finial = bd.Pos(0, 0, h - 4000.0) * bd.Cylinder(
        65.0, 4000.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    tower = fuse_many([plinth, mast, crossarm, finial])
    M.apply_look(tower, M.structural_steel_galv, label="lightning_tower")

    # Red aviation obstruction beacon sitting tangent on finial tip (Z = 38,000)
    beacon = bd.Pos(0, 0, h + 220.0) * bd.Sphere(220.0)
    M.apply_look(beacon, M.hazard_red, label="lightning_tower_beacon")
    return tower, beacon


def _make_camera_pod_proto():
    """Armored high-speed optical camera bunker pod overlooking the flame trench exit."""
    base = bd.Pos(0, 0, 0.0) * bd.Box(
        2200.0, 2400.0, 2400.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    # Sloped blast visor hood on top
    hood = bd.Pos(0, 0, 2400.0) * bd.Box(
        1800.0, 1900.0, 650.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    pod = fuse_many([base, hood])
    M.apply_look(pod, M.structural_steel_dark, label="camera_bunker_pod")
    return pod


@model
def site_structures():
    """DAQ bunker, 4 corner lightning protection towers, and 2 armored flame-trench camera pods."""
    bunker_concrete, bunker_hw = _make_daq_bunker()

    tower_proto, beacon_proto = _make_lightning_tower_proto()
    towers = []
    for i, (tx, ty) in enumerate(D.LIGHTNING_TOWER_POSITIONS, start=1):
        tw = bd.Pos(tx, ty, 0.0) * tower_proto
        tw.label = f"lightning_tower_{i}"
        bc = bd.Pos(tx, ty, 0.0) * beacon_proto
        bc.label = f"lightning_beacon_{i}"
        towers.extend([tw, bc])

    # 2 Armored High-Speed Camera Bunkers overlooking the flared exhaust exit (clear of wing walls!)
    cam_proto = _make_camera_pod_proto()
    cam_east = bd.Pos(12600.0, 21500.0, 0.0) * cam_proto
    cam_east.label = "high_speed_camera_pod_east"
    cam_west = bd.Pos(-12400.0, 21500.0, 0.0) * cam_proto
    cam_west.label = "high_speed_camera_pod_west"

    return bd.Compound(
        children=[
            bunker_concrete,
            bunker_hw,
            *towers,
            cam_east,
            cam_west,
        ],
        label="site_structures",
    )


if __name__ == "__main__":
    site_structures()
