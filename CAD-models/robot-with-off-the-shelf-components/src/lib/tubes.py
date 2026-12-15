"""Off-the-shelf Carbon Fiber Tubes and bonded CNC-machined / 3D-printed structural lugs.

Tubes:
  - Square 40x40x3 mm CFRP (femurs)
  - Round Ø36x2 mm CFRP (tibias)
  - Round Ø28x2 mm CFRP (humerus)
  - Twin parallel Round Ø16x1.5 mm CFRP (forearms)

Lugs:
  - CNC-machined 6061-T6 aluminum lugs (high-load leg joints): designed for 3-axis CNC milling
    with R >= 4 mm internal socket corners, standard drill sizes, walls >= 4.5 mm, epoxy ports.
  - 3D-printed PETG-CF / PA-CF lugs (arm joints): designed for support-free FDM printing along Z,
    45° chamfer transitions, walls >= 3.5 mm, adhesive windows, and stepped tangs mating to plasma cheeks.
"""

from __future__ import annotations

import build123d as bd

from lib.materials import apply_carbon_tube, apply_cnc_lug, apply_printed_lug
from lib.specs import (
    BOND_GAP,
    FEMUR_TUBE_OD,
    FEMUR_TUBE_R,
    FEMUR_TUBE_WALL,
    FOREARM_TUBE_OD,
    FOREARM_TUBE_WALL,
    FOREARM_TUBE_Y_OFFSET,
    HOLE_M5,
    HOLE_M6,
    HOLE_M8,
    HUMERUS_TUBE_OD,
    HUMERUS_TUBE_WALL,
    TAP_M6,
    TAP_M8,
    TIBIA_TUBE_OD,
    TIBIA_TUBE_WALL,
)


# ---------------------------------------------------------------------------
# Off-the-Shelf Carbon Fiber Tubes (Z = 0 .. length)
# ---------------------------------------------------------------------------
def square_cf_tube(
    length: float,
    outer: float = FEMUR_TUBE_OD,
    wall: float = FEMUR_TUBE_WALL,
    corner_r: float = FEMUR_TUBE_R,
    label: str = "cf_square_tube",
) -> bd.Part:
    """Square roll-wrapped CFRP tube extending along +Z from Z = 0 to Z = length."""
    inner = outer - 2.0 * wall
    inner_r = max(1.0, corner_r - wall * 0.5)
    with bd.BuildSketch() as sk:
        bd.RectangleRounded(outer, outer, corner_r)
        bd.RectangleRounded(inner, inner, inner_r, mode=bd.Mode.SUBTRACT)
    solid = bd.extrude(sk.sketch, amount=length)
    solid.label = label
    return apply_carbon_tube(solid)


def round_cf_tube(
    length: float,
    od: float,
    wall: float,
    label: str = "cf_round_tube",
) -> bd.Part:
    """Round roll-wrapped CFRP tube extending along +Z from Z = 0 to Z = length."""
    with bd.BuildSketch() as sk:
        bd.Circle(od / 2.0)
        bd.Circle(od / 2.0 - wall, mode=bd.Mode.SUBTRACT)
    solid = bd.extrude(sk.sketch, amount=length)
    solid.label = label
    return apply_carbon_tube(solid)


# ---------------------------------------------------------------------------
# CNC-Machined 6061-T6 Aluminum Tube Lugs (Femurs & Tibias)
# ---------------------------------------------------------------------------
def cnc_square_tube_lug(
    outer_w: float = 50.0,
    outer_d: float = 50.0,
    socket_depth: float = 32.0,
    base_h: float = 38.0,
    tang_w: float | None = None,
    bolt_d: float = 9.0,
    label: str = "cnc_femur_lug",
) -> bd.Part:
    """CNC-machined 6061-T6 aluminum lug for 40x40 square CF tube.

    Local frame (Z-up, ready for 3-axis machining):
      Z = 0 .. base_h             : solid bolting base / stepped tang (bolts to plasma cheeks at ±tang_w/2)
      Z = base_h .. base_h+socket : square socket housing (40.3x40.3 mm bore with R4.15 corners)
    """
    tang_w = outer_w if tang_w is None else tang_w
    sock_w = FEMUR_TUBE_OD + 2.0 * BOND_GAP
    sock_r = FEMUR_TUBE_R + BOND_GAP

    # Use matching corner radius (4.0 mm) when outer_d == tang_d to prevent glancing tangency knife edges
    with bd.BuildSketch() as sk_sock:
        bd.RectangleRounded(outer_w, outer_d, 4.0)
    upper = bd.Pos(0, 0, base_h) * bd.extrude(sk_sock.sketch, amount=socket_depth)

    with bd.BuildSketch() as sk_base:
        bd.RectangleRounded(tang_w, outer_d, 4.0)
    lower = bd.extrude(sk_base.sketch, amount=base_h)

    body = upper + lower

    # Square CF tube socket cavity (machined from +Z with R4.15 corners -> fits Ø6 / Ø8 end mill)
    with bd.BuildSketch() as sk_cav:
        bd.RectangleRounded(sock_w, sock_w, sock_r)
    cavity = bd.Pos(0, 0, base_h) * bd.extrude(sk_cav.sketch, amount=socket_depth + 1.0)

    # Central lightening / cable pass-through bore along Z (Ø10 mm standard drill, clears M8 side bolts cleanly)
    center_bore = bd.Pos(0, 0, -1.0) * bd.Cylinder(
        5.0, base_h + 2.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )

    # Side mounting holes through tang along X (2x2 M8 pattern with >= 12 mm edge-to-edge web for 6 mm plasma cheeks)
    z_lo = 8.0
    z_hi = base_h - 8.0
    y_off = outer_d / 2.0 - 11.0
    x_holes = []
    for zy in (z_lo, z_hi):
        for yy in (-y_off, y_off):
            x_holes.append(
                bd.Pos(0, yy, zy)
                * bd.Rot(0, 90, 0)
                * bd.Cylinder(bolt_d / 2.0, outer_w + 4.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.CENTER))
            )

    # Epoxy injection / cross-pin verification holes through socket walls along X & Y (standard Ø6.0 drill)
    z_port = base_h + socket_depth * 0.55
    ports = [
        bd.Pos(0, 0, z_port)
        * bd.Rot(0, 90, 0)
        * bd.Cylinder(3.0, outer_w + 4.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.CENTER)),
        bd.Pos(0, 0, z_port)
        * bd.Rot(90, 0, 0)
        * bd.Cylinder(3.0, outer_d + 4.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.CENTER)),
    ]

    lug = body - ([cavity, center_bore] + x_holes + ports)
    lug.label = label
    return apply_cnc_lug(lug)


def cnc_round_tube_lug(
    tube_od: float = TIBIA_TUBE_OD,
    collar_od: float = 46.0,
    tang_w: float = 50.0,
    tang_d: float = 50.0,
    socket_depth: float = 36.0,
    base_h: float = 38.0,
    bolt_d: float = 9.0,
    label: str = "cnc_tibia_lug",
) -> bd.Part:
    """CNC-machined 6061-T6 aluminum lug for round CF tube (tibias).

    Local frame:
      Z = 0 .. base_h             : machined rectangular bolting tang (width=tang_w along X, depth=tang_d along Y)
      Z = base_h .. base_h+socket : cylindrical socket collar (OD=collar_od < tang_d, bore=tube_od+2*BOND_GAP)
    """
    sock_d = tube_od + 2.0 * BOND_GAP

    with bd.BuildSketch() as sk_base:
        bd.RectangleRounded(tang_w, tang_d, 4.0)
    lower = bd.extrude(sk_base.sketch, amount=base_h)

    collar = bd.Pos(0, 0, base_h) * bd.Cylinder(
        collar_od / 2.0, socket_depth, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    body = lower + collar

    # Round socket bore from +Z
    bore = bd.Pos(0, 0, base_h) * bd.Cylinder(
        sock_d / 2.0, socket_depth + 1.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    # Central weight-relief / cable bore through base (Ø10 mm standard drill, clears side bolts cleanly)
    pass_bore = bd.Pos(0, 0, -1.0) * bd.Cylinder(
        5.0, base_h + 2.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )

    # Cheek plate mounting holes along X (2x2 pattern)
    z_lo = 8.0
    z_hi = base_h - 8.0
    y_off = tang_d / 2.0 - 11.0
    x_holes = []
    for zy in (z_lo, z_hi):
        for yy in (-y_off, y_off):
            x_holes.append(
                bd.Pos(0, yy, zy)
                * bd.Rot(0, 90, 0)
                * bd.Cylinder(bolt_d / 2.0, max(tang_w, collar_od) + 4.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.CENTER))
            )

    # Epoxy bondline inspection / injection port through collar wall along Y (Ø6.0 standard drill)
    z_port = base_h + socket_depth * 0.55
    port = (
        bd.Pos(0, 0, z_port)
        * bd.Rot(90, 0, 0)
        * bd.Cylinder(3.0, collar_od + 4.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.CENTER))
    )

    lug = body - ([bore, pass_bore, port] + x_holes)
    lug.label = label
    return apply_cnc_lug(lug)


# ---------------------------------------------------------------------------
# 3D-Printed PETG-CF / PA-CF Tube Lugs (Humerus & Forearms)
# ---------------------------------------------------------------------------
def printed_humerus_top_lug(
    tube_od: float = HUMERUS_TUBE_OD,
    socket_depth: float = 32.0,
    flange_h: float = 10.0,
    label: str = "printed_humerus_top_lug",
) -> bd.Part:
    """Support-free FDM 3D-printed lug mating Ø28 CF humerus tube to shoulder_yaw output flange.

    Prints flat on its flange base (Z = 0 at flange face, socket opens at Z = flange_h + socket_depth).
    No overhangs steeper than 45°, walls >= 4.5 mm.
    """
    sock_r = tube_od / 2.0 + BOND_GAP
    barrel_r = tube_od / 2.0 + 5.0  # 38 mm OD -> 4.85 mm radial wall
    flange_r = 22.0                  # 44 mm OD flange matching QDD_56 output hub (Ø34) + bolt ears
    chamfer_h = flange_r - barrel_r  # 3.0 mm -> exact 45° transition!

    # Revolve clean print-friendly outer profile
    pts = [
        (0.0, 0.0),
        (flange_r, 0.0),
        (flange_r, flange_h),
        (barrel_r, flange_h + chamfer_h),
        (barrel_r, flange_h + socket_depth),
        (0.0, flange_h + socket_depth),
    ]
    with bd.BuildSketch(bd.Plane.XZ) as sk:
        bd.Polygon(*pts, align=None)
    body = bd.revolve(sk.sketch.face(), axis=bd.Axis.Z)

    # Tube socket cavity
    sock = bd.Pos(0, 0, flange_h) * bd.Cylinder(
        sock_r, socket_depth + 1.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    # Central wire passage bore
    wire_bore = bd.Pos(0, 0, -1.0) * bd.Cylinder(
        6.0, flange_h + 2.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    # 6x M4 vertical mounting holes on Ø28 bolt circle (matching QDD_56 output flange)
    import math
    bolt_holes = []
    for i in range(6):
        ang = 2.0 * math.pi * i / 6.0
        bx, by = 13.0 * math.cos(ang), 13.0 * math.sin(ang)
        bolt_holes.append(
            bd.Pos(bx, by, -1.0) * bd.Cylinder(2.2, flange_h + 2.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
        )
    # Horizontal epoxy check ports (Ø5.0 <= 10 mm -> self-supporting on FDM!)
    z_port = flange_h + socket_depth * 0.55
    ports = [
        bd.Pos(0, 0, z_port)
        * bd.Rot(0, 90, 0)
        * bd.Cylinder(2.5, barrel_r * 2.0 + 4.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.CENTER)),
        bd.Pos(0, 0, z_port)
        * bd.Rot(90, 0, 0)
        * bd.Cylinder(2.5, barrel_r * 2.0 + 4.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.CENTER)),
    ]

    lug = body - ([sock, wire_bore] + bolt_holes + ports)
    lug.label = label
    return apply_printed_lug(lug)


def printed_round_tang_lug(
    tube_od: float = HUMERUS_TUBE_OD,
    barrel_od: float = 38.0,
    tang_w: float = 24.0,
    tang_d: float = 38.0,
    socket_depth: float = 32.0,
    base_h: float = 22.0,
    bolt_d: float = HOLE_M6,
    label: str = "printed_humerus_elbow_lug",
) -> bd.Part:
    """Support-free FDM 3D-printed lug mating a round CF tube to twin plasma-cut cheek plates.

    Prints standing on its flat socket rim (flip Z) OR standing on tang base with 45° chamfered flare
    from tang_w (24 mm) to barrel_od (38 mm) -> exact 45° overhang angle (7 mm flare height = (38-24)/2)!
    Local frame:
      Z = 0 .. base_h             : tang_w x tang_d rectangular bolting tang (mates cheeks at ±tang_w/2)
      Z = base_h .. base_h+flare  : 45° lofted transition to full collar
      Z = base_h+flare .. top     : round barrel holding CF tube socket (depth = socket_depth)
    """
    sock_r = tube_od / 2.0 + BOND_GAP
    flare_h = max(2.0, (barrel_od - tang_w) / 2.0)  # exact 45° self-supporting slope!

    with bd.BuildSketch() as sk_tang:
        bd.RectangleRounded(tang_w, tang_d, 3.0)
    tang = bd.extrude(sk_tang.sketch, amount=base_h)

    # 45° transition block via loft from tang rectangle to full collar circle (ruled=True -> exact straight 45° walls!)
    f_bot = bd.Pos(0, 0, base_h) * sk_tang.sketch.face()
    with bd.BuildSketch(bd.Plane.XY.offset(base_h + flare_h)) as sk_mid:
        bd.Circle(barrel_od / 2.0)
    trans = bd.loft([f_bot, sk_mid.sketch.face()], ruled=True)

    barrel = bd.Pos(0, 0, base_h + flare_h) * bd.Cylinder(
        barrel_od / 2.0, socket_depth, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    body = tang + trans + barrel

    # Socket cavity starts cleanly AFTER the 45° flare reaches full barrel_od (uniform 4.85 mm wall!)
    z_sock0 = base_h + flare_h
    sock = bd.Pos(0, 0, z_sock0) * bd.Cylinder(
        sock_r, socket_depth + 2.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    wire_bore = bd.Pos(0, 0, -1.0) * bd.Cylinder(
        4.0, z_sock0 + 2.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )

    # 2x M6 bolt bores along X through tang (Ø6.6 <= 10 mm -> self-supporting horizontal hole on FDM!)
    z_bolt = base_h / 2.0
    y_off = tang_d / 2.0 - 7.5
    bolts = [
        bd.Pos(0, yy, z_bolt)
        * bd.Rot(0, 90, 0)
        * bd.Cylinder(bolt_d / 2.0, barrel_od + 4.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.CENTER))
        for yy in (-y_off, y_off)
    ]

    # Epoxy verification port along Y (Ø5.0 mm)
    z_port = z_sock0 + socket_depth * 0.55
    port = (
        bd.Pos(0, 0, z_port)
        * bd.Rot(90, 0, 0)
        * bd.Cylinder(2.5, barrel_od + 4.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.CENTER))
    )

    lug = body - ([sock, wire_bore, port] + bolts)
    lug.label = label
    return apply_printed_lug(lug)


def printed_twin_forearm_lug(
    tang_w: float = 32.0,
    block_w: float = 32.0,
    tube_od: float = FOREARM_TUBE_OD,
    tube_y_offset: float = FOREARM_TUBE_Y_OFFSET,
    socket_depth: float = 26.0,
    base_h: float = 22.0,
    bolt_d: float = HOLE_M6,
    label: str = "printed_forearm_lug",
) -> bd.Part:
    """Support-free FDM 3D-printed dual-bore lug for twin parallel Ø16 CF forearm tubes.

    Local frame:
      Z = 0 .. base_h             : tang_w x block_d bolting base (mates cheeks at ±tang_w/2)
      Z = base_h .. base_h+flare  : 45° transition if block_w > tang_w
      Z = socket zone             : dual-bore stadium block holding two Ø16.3 sockets at Y = ±20 mm
    """
    sock_r = tube_od / 2.0 + BOND_GAP
    block_d = 2.0 * tube_y_offset + tube_od + 10.0  # 40 + 16 + 10 = 66 mm
    tang_d = min(block_d, 48.0) if tang_w < block_w else block_d
    flare_h = max(0.0, max((block_w - tang_w) / 2.0, (block_d - tang_d) / 2.0))

    with bd.BuildSketch() as sk_base:
        bd.RectangleRounded(tang_w, tang_d, 4.0)
    lower = bd.extrude(sk_base.sketch, amount=base_h)

    with bd.BuildSketch(bd.Plane.XY.offset(base_h + flare_h)) as sk_upper:
        bd.RectangleRounded(block_w, block_d, 8.0)

    if flare_h > 0.5:
        f_bot = bd.Pos(0, 0, base_h) * sk_base.sketch.face()
        trans = bd.loft([f_bot, sk_upper.sketch.face()], ruled=True)
        upper = bd.extrude(sk_upper.sketch, amount=socket_depth)
        body = lower + trans + upper
    else:
        upper = bd.extrude(sk_upper.sketch, amount=socket_depth)
        body = lower + upper

    z_sock0 = base_h + flare_h
    sockets = [
        bd.Pos(0, yy, z_sock0)
        * bd.Cylinder(sock_r, socket_depth + 1.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
        for yy in (-tube_y_offset, tube_y_offset)
    ]
    # Central lightening / wire window through web between tubes (Ø8.0 vertical)
    wire = bd.Pos(0, 0, -1.0) * bd.Cylinder(
        5.0, z_sock0 + socket_depth + 2.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )

    # Horizontal M6 cheek-plate mounting holes along X
    z_bolt = base_h / 2.0
    y_off = tang_d / 2.0 - 10.0
    bolts = [
        bd.Pos(0, yy, z_bolt)
        * bd.Rot(0, 90, 0)
        * bd.Cylinder(bolt_d / 2.0, max(tang_w, block_w) + 4.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.CENTER))
        for yy in (-y_off, y_off)
    ]

    # Epoxy ports along X into each tube socket (Ø4.5 mm)
    z_port = z_sock0 + socket_depth * 0.55
    ports = [
        bd.Pos(0, yy, z_port)
        * bd.Rot(0, 90, 0)
        * bd.Cylinder(2.25, block_w + 4.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.CENTER))
        for yy in (-tube_y_offset, tube_y_offset)
    ]

    lug = body - (sockets + [wire] + bolts + ports)
    lug.label = label
    return apply_printed_lug(lug)
