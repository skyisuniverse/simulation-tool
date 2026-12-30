"""Reinforced concrete foundation, dual flame trenches, blast walls, and retention structures.

Models:
  - foundation_trench: Complete civil/structural concrete base for the Starship Static Fire Pad.
"""

import build123d as bd
from cad import model

from lib import dimensions as D
from lib import materials as M
from lib.geo import fuse_many


def _make_trench_cutout(cx, y_back, y_flare, y_exit, half_w, flare_half_w, z_floor):
    """Create a flared trench excavation volume from z_floor up through Z=+600."""
    pts = [
        (cx - half_w, y_back),
        (cx + half_w, y_back),
        (cx + half_w, y_flare),
        (cx + flare_half_w, y_exit),
        (cx + flare_half_w, y_exit + 500.0),
        (cx - flare_half_w, y_exit + 500.0),
        (cx - flare_half_w, y_exit),
        (cx - half_w, y_flare),
    ]
    face = bd.make_face(bd.Wire.make_polygon([bd.Vector(x, y, z_floor) for x, y in pts]))
    return bd.extrude(face, amount=(600.0 - z_floor), dir=(0, 0, 1))


def _make_wing_wall(side_sign):
    """Flared reinforced concrete exhaust wing wall on +X or -X side of main trench exit."""
    s = float(side_sign)
    w_wall = 1600.0
    # Inner face follows trench edge from Y=8000 to Y=30000
    pts = [
        (s * D.MAIN_TRENCH_HALF_W, 8000.0),
        (s * (D.MAIN_TRENCH_HALF_W + w_wall), 8000.0),
        (s * (D.MAIN_TRENCH_HALF_W + w_wall), D.MAIN_TRENCH_Y_FLARE_START),
        (s * (D.MAIN_TRENCH_FLARE_HALF_W + w_wall), D.MAIN_TRENCH_Y_EXIT),
        (s * D.MAIN_TRENCH_FLARE_HALF_W, D.MAIN_TRENCH_Y_EXIT),
        (s * D.MAIN_TRENCH_HALF_W, D.MAIN_TRENCH_Y_FLARE_START),
    ]
    if s < 0:
        pts = list(reversed(pts))
    face = bd.make_face(bd.Wire.make_polygon([bd.Vector(x, y, 0.0) for x, y in pts]))
    wall = bd.extrude(face, amount=D.MAIN_TRENCH_WALL_H, dir=(0, 0, 1))

    # Slope front transition down smoothly from Y=8000..13500
    slope_cut = bd.Pos(s * (D.MAIN_TRENCH_HALF_W + w_wall / 2.0), 8000.0, D.MAIN_TRENCH_WALL_H) * (
        bd.Rot(22.0, 0, 0) * bd.Box(
            w_wall + 400.0, 11000.0, 3500.0,
            align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
        )
    )
    wall = wall - slope_cut

    # Exterior vertical structural buttresses along flared zone
    buttresses = [wall]
    for y_b in (16500.0, 21000.0, 25500.0, 29000.0):
        t = (y_b - D.MAIN_TRENCH_Y_FLARE_START) / (D.MAIN_TRENCH_Y_EXIT - D.MAIN_TRENCH_Y_FLARE_START)
        x_outer = s * (D.MAIN_TRENCH_HALF_W + t * (D.MAIN_TRENCH_FLARE_HALF_W - D.MAIN_TRENCH_HALF_W) + w_wall)
        butt = bd.Pos(x_outer + s * 650.0, y_b, 0.0) * bd.Box(
            1500.0, 700.0, D.MAIN_TRENCH_WALL_H - 300.0,
            align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
        )
        buttresses.append(butt)
    return fuse_many(buttresses)


def _make_south_blast_wall():
    """Massive reinforced concrete blast wall shielding the South cryo & deluge tank farms."""
    length = D.BLAST_WALL_X_MAX - D.BLAST_WALL_X_MIN
    cx = (D.BLAST_WALL_X_MIN + D.BLAST_WALL_X_MAX) / 2.0
    cy = (D.BLAST_WALL_Y_FRONT + D.BLAST_WALL_Y_BACK) / 2.0

    # Tapered trapezoidal cross-section wall for high blast resistance
    wall_pts = [
        (D.BLAST_WALL_Y_BACK - 400.0, 0.0),
        (D.BLAST_WALL_Y_FRONT, 0.0),
        (D.BLAST_WALL_Y_FRONT, D.BLAST_WALL_HEIGHT),
        (D.BLAST_WALL_Y_BACK + 200.0, D.BLAST_WALL_HEIGHT),
    ]
    yz_face = bd.make_face(bd.Wire.make_polygon([bd.Vector(D.BLAST_WALL_X_MIN, y, z) for y, z in wall_pts]))
    wall = bd.extrude(yz_face, amount=length, dir=(1, 0, 0))

    # Rear triangular counterfort buttresses on protected South (-Y) side
    buttresses = [wall]
    for xb in range(-28000, 29000, 7000):
        # Skip buttresses directly over pipe portals
        skip = False
        for px, pw, _ in (D.BLAST_PORTAL_CRYO_MAIN, D.BLAST_PORTAL_CRYO_RAPTOR, D.BLAST_PORTAL_DELUGE_EAST):
            if abs(xb - px) < pw * 0.75:
                skip = True
        if skip:
            continue
        b_pts = [
            (D.BLAST_WALL_Y_BACK - 2000.0, 0.0),
            (D.BLAST_WALL_Y_BACK + 200.0, 0.0),
            (D.BLAST_WALL_Y_BACK + 200.0, D.BLAST_WALL_HEIGHT - 500.0),
        ]
        bf = bd.make_face(bd.Wire.make_polygon([bd.Vector(xb - 350.0, y, z) for y, z in b_pts]))
        buttresses.append(bd.extrude(bf, amount=700.0, dir=(1, 0, 0)))

    wall = fuse_many(buttresses)

    # Cut clean reinforced portals for cryo transfer racks & deluge headers
    portals = []
    # Main cryo pipe rack portal
    px, pw, ph = D.BLAST_PORTAL_CRYO_MAIN
    portals.append(bd.Pos(px, cy, 400.0) * bd.Box(
        pw, D.BLAST_WALL_THICKNESS + 2500.0, ph,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    ))
    # Raptor cryo pipe portal
    px, pw, ph = D.BLAST_PORTAL_CRYO_RAPTOR
    portals.append(bd.Pos(px, cy, 400.0) * bd.Box(
        pw, D.BLAST_WALL_THICKNESS + 2500.0, ph,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    ))
    # East high-flow water deluge headers portal
    px, pw, ph = D.BLAST_PORTAL_DELUGE_EAST
    portals.append(bd.Pos(px, cy, 0.0) * bd.Box(
        pw, D.BLAST_WALL_THICKNESS + 2500.0, ph,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    ))
    # Secondary deluge cross-feed portal to Raptor Bay
    portals.append(bd.Pos(-17200.0, cy, 0.0) * bd.Box(
        1600.0, D.BLAST_WALL_THICKNESS + 2500.0, 2200.0,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    ))

    return wall - portals


def _make_isolation_wall():
    """Acoustic & blast isolation wall separating the Vertical Raptor Bay from the Main Stand."""
    length = D.ISO_WALL_Y_END - D.ISO_WALL_Y_START
    cy = (D.ISO_WALL_Y_START + D.ISO_WALL_Y_END) / 2.0
    wall = bd.Pos(D.ISO_WALL_X_CENTER, cy, 0.0) * bd.Box(
        D.ISO_WALL_THICKNESS, length, D.ISO_WALL_HEIGHT,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    # Add lateral stiffening pilasters
    parts = [wall]
    for yp in (-7000.0, -1000.0, 5000.0, 11000.0, 17000.0):
        parts.append(bd.Pos(D.ISO_WALL_X_CENTER, yp, 0.0) * bd.Box(
            D.ISO_WALL_THICKNESS + 900.0, 700.0, D.ISO_WALL_HEIGHT - 400.0,
            align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
        ))
    wall = fuse_many(parts)
    # Cut a neat pass-through near the back (Y = -9800) for the Raptor deluge feed pipe
    deluge_slot = bd.Pos(D.ISO_WALL_X_CENTER, -9600.0, 0.0) * bd.Box(
        D.ISO_WALL_THICKNESS + 1400.0, 1800.0, 1800.0,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    return wall - deluge_slot


@model
def foundation_trench():
    """Monolithic concrete pad slab, deep dual flame trenches, plinths, and blast walls."""
    pad_w = D.PAD_X_MAX - D.PAD_X_MIN
    pad_l = D.PAD_Y_MAX - D.PAD_Y_MIN
    pad_cx = (D.PAD_X_MIN + D.PAD_X_MAX) / 2.0
    pad_cy = (D.PAD_Y_MIN + D.PAD_Y_MAX) / 2.0

    # Upper concrete pad apron slab (Z = -2000 .. 0)
    apron = bd.Pos(pad_cx, pad_cy, -D.PAD_SLAB_THICKNESS) * bd.Box(
        pad_w, pad_l, D.PAD_SLAB_THICKNESS,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )

    # Deep monolithic concrete foundation monolith under Main Flame Trench (Z = -8500 .. 0)
    main_sub = bd.Pos(0.0, 9500.0, D.PAD_FOUNDATION_Z) * bd.Box(
        21200.0, 41000.0, -D.PAD_FOUNDATION_Z,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )

    # Sub-grade concrete foundation monolith under Raptor Bay Trench (Z = -5500 .. 0)
    raptor_sub = bd.Pos(D.RAPTOR_BAY_X, 11750.0, -5500.0) * bd.Box(
        10400.0, 36500.0, 5500.0,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )

    # Fuse base concrete monoliths
    base_concrete = fuse_many([apron, main_sub, raptor_sub])

    # Excavate both flame trenches cleanly
    main_cut = _make_trench_cutout(
        0.0,
        D.MAIN_TRENCH_Y_BACK,
        D.MAIN_TRENCH_Y_FLARE_START,
        D.MAIN_TRENCH_Y_EXIT,
        D.MAIN_TRENCH_HALF_W,
        D.MAIN_TRENCH_FLARE_HALF_W,
        D.MAIN_TRENCH_FLOOR_Z,
    )
    raptor_cut = _make_trench_cutout(
        D.RAPTOR_BAY_X,
        D.RAPTOR_TRENCH_Y_BACK,
        D.RAPTOR_TRENCH_Y_FLARE_START,
        D.MAIN_TRENCH_Y_EXIT,
        D.RAPTOR_TRENCH_HALF_W,
        D.RAPTOR_TRENCH_FLARE_HALF_W,
        D.RAPTOR_TRENCH_FLOOR_Z,
    )
    pad_slab = base_concrete - [main_cut, raptor_cut]

    # Add water retention weir curbs at the +Y exit of both trenches
    main_weir = bd.Pos(0.0, D.MAIN_TRENCH_Y_EXIT - 600.0, D.MAIN_TRENCH_FLOOR_Z) * bd.Box(
        D.MAIN_TRENCH_FLARE_HALF_W * 2.0, 1200.0, 550.0,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    raptor_weir = bd.Pos(D.RAPTOR_BAY_X, D.MAIN_TRENCH_Y_EXIT - 600.0, D.RAPTOR_TRENCH_FLOOR_Z) * bd.Box(
        D.RAPTOR_TRENCH_FLARE_HALF_W * 2.0, 1200.0, 450.0,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    pad_slab = fuse_many([pad_slab, main_weir, raptor_weir])
    M.apply_look(pad_slab, M.concrete_slab, label="pad_concrete_foundation")

    # 6 Raised Reinforced Concrete Anchor Plinths for Main Test Mount legs (Z=0..+400)
    plinths = []
    for i, (fx, fy, _, _) in enumerate(D.MOUNT_LEG_COORDS, start=1):
        p = bd.Pos(fx, fy, 0.0) * bd.Box(
            2600.0, 2600.0, D.MAIN_LEG_PLINTH_H,
            align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
        )
        p = p.chamfer(80.0, None, p.edges().filter_by(bd.Axis.Z))
        M.apply_look(p, M.concrete_trench, label=f"mount_leg_plinth_{i}")
        plinths.append(p)

    # Flared main exhaust wing walls
    wing_east = _make_wing_wall(+1)
    M.apply_look(wing_east, M.concrete_blast_wall, label="exhaust_wing_wall_east")
    wing_west = _make_wing_wall(-1)
    M.apply_look(wing_west, M.concrete_blast_wall, label="exhaust_wing_wall_west")

    # Raptor bay outer West blast curb
    raptor_curb = bd.Pos(D.RAPTOR_BAY_X - D.RAPTOR_TRENCH_FLARE_HALF_W - 700.0, 17500.0, 0.0) * bd.Box(
        1100.0, 24000.0, 1600.0,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    M.apply_look(raptor_curb, M.concrete_blast_wall, label="raptor_trench_blast_curb")

    # South Cryogenic Blast Wall
    south_wall = _make_south_blast_wall()
    M.apply_look(south_wall, M.concrete_blast_wall, label="south_cryo_blast_wall")

    # Acoustic Isolation Wall between Raptor Bay and Main Stand
    iso_wall = _make_isolation_wall()
    M.apply_look(iso_wall, M.concrete_blast_wall, label="raptor_isolation_wall")

    # Heavy Steel Trench Edge Blast Coping Rails along Main Trench lips (Z=0..220)
    copings = []
    for side_name, s in (("west", -1.0), ("east", 1.0)):
        rail = bd.Pos(s * (D.MAIN_TRENCH_HALF_W + 200.0), 300.0, 0.0) * bd.Box(
            400.0, 15200.0, 220.0,
            align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
        )
        M.apply_look(rail, M.refractory_steel, label=f"trench_coping_rail_{side_name}")
        copings.append(rail)

    # Rear coping beam along Y = -7700
    rear_coping = bd.Pos(0.0, D.MAIN_TRENCH_Y_BACK - 200.0, 0.0) * bd.Box(
        D.MAIN_TRENCH_HALF_W * 2.0 + 800.0, 400.0, 220.0,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    M.apply_look(rear_coping, M.refractory_steel, label="trench_coping_rail_rear")
    copings.append(rear_coping)

    children = [
        pad_slab,
        *plinths,
        wing_east,
        wing_west,
        raptor_curb,
        south_wall,
        iso_wall,
        *copings,
    ]
    return bd.Compound(children=children, label="foundation_trench")


if __name__ == "__main__":
    foundation_trench()
