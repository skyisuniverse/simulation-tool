"""Extruded 6005-T6 anodized aluminum frame, corner keys, and perimeter gasket."""

import build123d as bd
from bd_materials import metals, plastics
from cad import model
from cad.build123d import materials

import spec


def _frame_profile_face() -> bd.Face:
    """2D hollow frame cross-section in the YZ plane (Y = inward u >= 0, Z = height)."""
    ow = spec.FRAME_OUTER_WALL        # 1.8
    tfw = spec.FRAME_TOP_FLANGE_W     # 11.0
    bfw = spec.FRAME_BOT_FLANGE_W     # 28.0
    bft = spec.FRAME_BOT_FLANGE_T     # 2.0
    blh = spec.FRAME_BOT_LIP_H        # 4.0
    blt = spec.FRAME_BOT_LIP_T        # 1.6
    iwx = spec.FRAME_INNER_WALL_X     # 11.0
    iwt = spec.FRAME_INNER_WALL_T     # 1.6
    zc_bot = spec.Z_CHANNEL_BOT       # 20.0
    zc_top = spec.Z_CHANNEL_TOP       # 28.0
    zs_bot = spec.Z_SHELF_BOT         # 18.2
    fh = spec.FRAME_HEIGHT            # 30.0

    # Outer contour (anticlockwise in YZ plane viewed from +X)
    outer_pts = [
        (0.5, 0.0),
        (bfw, 0.0),
        (bfw, blh),
        (bfw - blt, blh),
        (bfw - blt, bft),
        (iwx, bft),
        (iwx, zc_bot),
        (ow, zc_bot),
        (ow, zc_top),
        (tfw, zc_top),
        (tfw, fh - 0.6),
        (tfw - 0.8, fh),
        (0.6, fh),
        (0.0, fh - 0.6),
        (0.0, 0.5),
    ]
    outer_wire = bd.Wire.make_polygon(
        [bd.Vector(0.0, u, z) for u, z in outer_pts], close=True
    )

    # Inner hollow box chamber cavity (with 0.5 mm inner corner chamfers)
    c_u0 = ow
    c_u1 = iwx - iwt
    c_z0 = bft
    c_z1 = zs_bot
    ch = 0.5
    cavity_pts = [
        (c_u0 + ch, c_z0),
        (c_u1 - ch, c_z0),
        (c_u1, c_z0 + ch),
        (c_u1, c_z1 - ch),
        (c_u1 - ch, c_z1),
        (c_u0 + ch, c_z1),
        (c_u0, c_z1 - ch),
        (c_u0, c_z0 + ch),
    ]
    cavity_wire = bd.Wire.make_polygon(
        [bd.Vector(0.0, u, z) for u, z in cavity_pts], close=True
    )

    outer_face = bd.Face(outer_wire)
    cavity_face = bd.Face(cavity_wire)
    return outer_face - cavity_face


def _make_stadium_cutout(length_x: float, width_y: float, depth_z: float) -> bd.Solid:
    """Create a vertical stadium/oblong slot tool centered at X=0, Y=0, Z=0..depth_z."""
    r = width_y / 2.0
    straight = max(length_x - width_y, 0.0)
    if straight > 1e-6:
        mid = bd.Box(
            straight, width_y, depth_z,
            align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
        )
        c1 = bd.Pos(-straight / 2.0, 0, 0) * bd.Cylinder(
            r, depth_z, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
        )
        c2 = bd.Pos(straight / 2.0, 0, 0) * bd.Cylinder(
            r, depth_z, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
        )
        return mid + c1 + c2
    return bd.Cylinder(
        r, depth_z, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )


def _mitered_rail(length: float, is_long: bool) -> bd.Solid:
    """Build one 45-deg mitered extruded aluminum rail along X, outer edge at Y=0, u along +Y."""
    prof = _frame_profile_face()
    rail = bd.Pos(-length / 2.0, 0, 0) * bd.extrude(prof, amount=length, dir=(1, 0, 0))

    # 45-degree miter cuts at both ends:
    # At -length/2: keep x >= -length/2 + y  => normal (+1, -1, 0)
    # At +length/2: keep x <= +length/2 - y  => normal (-1, -1, 0)
    p_left = bd.Plane(origin=(-length / 2.0, 0.0, 0.0), z_dir=(1.0, -1.0, 0.0))
    p_right = bd.Plane(origin=(length / 2.0, 0.0, 0.0), z_dir=(-1.0, -1.0, 0.0))
    rail = bd.split(rail, bisect_by=p_left, keep=bd.Keep.TOP)
    rail = bd.split(rail, bisect_by=p_right, keep=bd.Keep.TOP)

    cutters = []

    # Bottom hollow-chamber drainage weep slots near both ends (all 4 rails)
    drain_u = (spec.FRAME_OUTER_WALL + (spec.FRAME_INNER_WALL_X - spec.FRAME_INNER_WALL_T)) / 2.0
    drain_x = length / 2.0 - spec.DRAIN_CORNER_OFFSET
    drain_tool = _make_stadium_cutout(spec.DRAIN_SLOT_L, spec.DRAIN_SLOT_W, spec.FRAME_BOT_FLANGE_T + 1.0)
    for sx in (-1.0, 1.0):
        cutters.append(bd.Pos(sx * drain_x, drain_u, -0.5) * drain_tool)

    if is_long:
        # Standard residential & tracker oblong mounting slots on bottom flange
        slot_tool = _make_stadium_cutout(spec.MOUNT_SLOT_L, spec.MOUNT_SLOT_W, spec.FRAME_BOT_FLANGE_T + 1.0)
        for span in spec.MOUNT_SLOT_X_SPANS:
            for sx in (-1.0, 1.0):
                cutters.append(bd.Pos(sx * span / 2.0, spec.MOUNT_SLOT_Y_OFFSET, -0.5) * slot_tool)

        # Equipment grounding holes (Ø4.2 mm) near both ends on bottom flange
        gnd_tool = bd.Cylinder(
            spec.GROUND_HOLE_D / 2.0,
            spec.FRAME_BOT_FLANGE_T + 1.0,
            align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
        )
        for sx in (-1.0, 1.0):
            cutters.append(bd.Pos(sx * spec.GROUND_HOLE_X, spec.GROUND_HOLE_Y_OFFSET, -0.5) * gnd_tool)
    else:
        # Outer side-wall freeze-thaw weep slots on short (top/bottom) rails
        side_weep = bd.Box(
            spec.DRAIN_SLOT_L,
            spec.FRAME_OUTER_WALL + 1.0,
            spec.DRAIN_SLOT_W,
            align=(bd.Align.CENTER, bd.Align.MIN, bd.Align.CENTER),
        )
        for sx in (-1.0, 1.0):
            cutters.append(bd.Pos(sx * drain_x, -0.5, spec.FRAME_BOT_FLANGE_T + 2.5) * side_weep)

    rail = rail - cutters
    assert rail.solids(), "Frame rail boolean cut produced empty shape"
    rail = rail.solids()[0]
    rail.material = materials.anodized("black")
    rail.color = spec.COLOR_FRAME_BLACK
    return rail


@model
def frame_long_rail():
    """Single 1722 mm mitered long frame rail with mounting slots, grounding & drain holes."""
    rail = _mitered_rail(spec.MODULE_LENGTH, is_long=True)
    rail.label = "frame_long_rail"
    bb = rail.bounding_box()
    assert abs(bb.size.X - spec.MODULE_LENGTH) < 1e-3, bb.size
    assert abs(bb.size.Z - spec.FRAME_HEIGHT) < 1e-3, bb.size
    return rail


@model
def frame_short_rail():
    """Single 1134 mm mitered short frame rail with bottom & outer drainage slots."""
    rail = _mitered_rail(spec.MODULE_WIDTH, is_long=False)
    rail.label = "frame_short_rail"
    bb = rail.bounding_box()
    assert abs(bb.size.X - spec.MODULE_WIDTH) < 1e-3, bb.size
    assert abs(bb.size.Z - spec.FRAME_HEIGHT) < 1e-3, bb.size
    return rail


@model
def corner_key():
    """Internal L-shaped 6063 aluminum corner key fitting inside the hollow frame chamber.

    Origin at the module corner apex; arms extend along +X and +Y inside u in [2.1, 9.1] mm.
    """
    u0 = spec.FRAME_OUTER_WALL + 0.3                             # 2.1 mm
    u1 = spec.FRAME_INNER_WALL_X - spec.FRAME_INNER_WALL_T - 0.3  # 9.1 mm
    z0 = spec.FRAME_BOT_FLANGE_T + 0.3                           # 2.3 mm
    h = spec.CORNER_KEY_H                                        # 15.6 mm
    arm = spec.CORNER_KEY_ARM                                    # 46.0 mm

    pts = [
        (u0 + 0.8, u0),
        (arm, u0),
        (arm, u1),
        (u1, u1),
        (u1, arm),
        (u0, arm),
        (u0, u0 + 0.8),
    ]
    wire = bd.Wire.make_polygon([bd.Vector(x, y, z0) for x, y in pts], close=True)
    key = bd.extrude(bd.Face(wire), amount=h, dir=(0, 0, 1))

    # Press-crimp retention notches along outer face of each arm
    notches = []
    for dist in (18.0, 32.0):
        notches.append(
            bd.Pos(dist, u0 + 0.5, z0 + h / 2.0)
            * bd.Box(3.5, 1.4, h + 1.0)
        )
        notches.append(
            bd.Pos(u0 + 0.5, dist, z0 + h / 2.0)
            * bd.Box(1.4, 3.5, h + 1.0)
        )
    key = key - notches
    key = key.solids()[0]
    key.material = metals.aluminum()
    key.material.pbr = key.material.pbr.override(roughness=0.4)
    key.color = spec.COLOR_CORNER_KEY
    key.label = "corner_key"
    return key


@model
def perimeter_gasket():
    """Continuous U-channel EPDM/silicone weather seal gripping the laminate inside the frame."""
    outer_l = spec.MODULE_LENGTH - 2.0 * spec.FRAME_OUTER_WALL   # 1718.4 mm
    outer_w = spec.MODULE_WIDTH - 2.0 * spec.FRAME_OUTER_WALL    # 1130.4 mm
    z0 = spec.Z_CHANNEL_BOT                                      # 20.0 mm
    ch_h = spec.FRAME_CHANNEL_H                                  # 8.0 mm

    outer_box = bd.Pos(0, 0, z0) * bd.Box(
        outer_l, outer_w, ch_h,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    daylight_cut = bd.Pos(0, 0, z0 - 0.5) * bd.Box(
        spec.DAYLIGHT_LENGTH, spec.DAYLIGHT_WIDTH, ch_h + 1.0,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    lam_pocket_z0 = spec.Z_BACKSHEET_BOT                         # 20.8 mm
    lam_pocket_h = spec.Z_GLASS_TOP - spec.Z_BACKSHEET_BOT       # 6.6 mm
    lam_cut = bd.Pos(0, 0, lam_pocket_z0) * bd.Box(
        spec.LAMINATE_LENGTH, spec.LAMINATE_WIDTH, lam_pocket_h,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )

    gasket = outer_box - [daylight_cut, lam_cut]
    gasket = gasket.solids()[0]
    gasket.material = plastics.rubber()
    gasket.material.pbr = gasket.material.pbr.override(roughness=0.85)
    gasket.color = spec.COLOR_GASKET
    gasket.label = "perimeter_gasket"
    return gasket


@model
def frame_assembly():
    """Complete 4-rail mitered aluminum frame with 4 internal corner keys."""
    long_r = frame_long_rail().shape
    short_r = frame_short_rail().shape
    key = corner_key().shape

    hl = spec.MODULE_LENGTH / 2.0
    hw = spec.MODULE_WIDTH / 2.0

    # Place 4 rails around the perimeter (u always pointing inward!)
    rail_south = bd.Pos(0, -hw, 0) * long_r
    rail_north = bd.Pos(0, hw, 0) * bd.Rot(0, 0, 180) * long_r
    rail_east = bd.Pos(hl, 0, 0) * bd.Rot(0, 0, 90) * short_r
    rail_west = bd.Pos(-hl, 0, 0) * bd.Rot(0, 0, -90) * short_r

    rail_south.label = "rail_south"
    rail_north.label = "rail_north"
    rail_east.label = "rail_east"
    rail_west.label = "rail_west"

    # Place 4 internal corner keys at the 4 corners (arms pointing inward!)
    key_sw = bd.Pos(-hl, -hw, 0) * key
    key_se = bd.Pos(hl, -hw, 0) * bd.Rot(0, 0, 90) * key
    key_ne = bd.Pos(hl, hw, 0) * bd.Rot(0, 0, 180) * key
    key_nw = bd.Pos(-hl, hw, 0) * bd.Rot(0, 0, -90) * key

    key_sw.label = "corner_key_sw"
    key_se.label = "corner_key_se"
    key_ne.label = "corner_key_ne"
    key_nw.label = "corner_key_nw"

    assy = bd.Compound(
        children=[
            rail_south, rail_north, rail_east, rail_west,
            key_sw, key_se, key_ne, key_nw,
        ],
        label="frame_assembly",
    )
    bb = assy.bounding_box()
    assert abs(bb.size.X - spec.MODULE_LENGTH) < 1e-3, bb.size
    assert abs(bb.size.Y - spec.MODULE_WIDTH) < 1e-3, bb.size
    assert abs(bb.size.Z - spec.FRAME_HEIGHT) < 1e-3, bb.size
    return assy


if __name__ == "__main__":
    frame_assembly()
    perimeter_gasket()
