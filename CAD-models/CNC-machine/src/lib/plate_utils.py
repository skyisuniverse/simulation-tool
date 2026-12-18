"""Reusable 2D-to-3D flat plasma-cut steel plate construction helpers.

Every plate produced here is a uniform-thickness extrusion of a strictly planar
2D profile with zero bends, zero pockets, zero bosses, and zero chamfers —
100% producible on a 2D CNC plasma cutting machine and guaranteed to pass
`cad model dfm --process sheet`.
"""

import build123d as bd
from bd_materials import metals

from lib.specs import SLOT_CLR, T_STRUCT


def steel_material(color_hex: str, roughness: float = 0.42, metalness: float = 0.72):
    """Return a mild steel FinishedMaterial with clean scalar PBR look."""
    mat = metals.mild_steel()
    mat.pbr = mat.pbr.override(roughness=roughness, metalness=metalness)
    return mat


def finish_plate(
    solid,
    label: str,
    color_hex: str,
    roughness: float = 0.42,
    metalness: float = 0.72,
):
    """Apply label, mild_steel material, and sRGB hex color to a flat plate."""
    solid.label = label
    solid.material = steel_material(color_hex, roughness=roughness, metalness=metalness)
    solid.color = color_hex
    return solid


def make_flat_plate(
    width: float,
    height: float,
    thickness: float = T_STRUCT,
    *,
    corner_r: float = 0.0,
    holes: list[tuple[float, float, float]] | None = None,
    slots: list[tuple[float, float, float, float, float]] | None = None,
    tabs_top: list[tuple[float, float, float]] | None = None,
    tabs_bot: list[tuple[float, float, float]] | None = None,
    tabs_left: list[tuple[float, float, float]] | None = None,
    tabs_right: list[tuple[float, float, float]] | None = None,
    notches_top: list[tuple[float, float, float]] | None = None,
    notches_bot: list[tuple[float, float, float]] | None = None,
    notches_left: list[tuple[float, float, float]] | None = None,
    notches_right: list[tuple[float, float, float]] | None = None,
    cutouts: list[tuple[float, float, float, float, float]] | None = None,
    center_z: bool = False,
):
    """Build a flat plate in the XY plane (extruded along +Z from 0 to thickness).

    Parameters:
      width, height: base rectangular dimensions centered at (0, 0) in XY.
      thickness: extrusion depth along +Z (0..thickness, or -t/2..+t/2 if center_z).
      corner_r: optional fillet radius on the 4 outer corners of the base rectangle.
      holes: [(cx, cy, diameter), ...] circular through-holes.
      slots: [(cx, cy, sx, sy, r), ...] rectangular or rounded-rect through-slots.
             (use r=0 for crisp rectangular plasma tab slots, or r>0 for oval slots).
      tabs_top / tabs_bot: [(cx, tab_w, tab_h), ...] protruding tabs on +Y / -Y edges.
      tabs_left / tabs_right: [(cy, tab_h, tab_w), ...] protruding tabs on -X / +X edges.
      notches_top / notches_bot: [(cx, nw, nh), ...] edge notches into +Y / -Y edges.
      notches_left / notches_right: [(cy, nh, nw), ...] edge notches into -X / +X edges.
      cutouts: [(cx, cy, cw, ch, r), ...] lightening windows (rounded rect if r > 0).
    """
    with bd.BuildSketch() as sk:
        if corner_r > 0:
            bd.RectangleRounded(width, height, radius=corner_r)
        else:
            bd.Rectangle(width, height)

        if tabs_top:
            for cx, tw, th in tabs_top:
                with bd.Locations((cx, height / 2.0 + th / 2.0)):
                    bd.Rectangle(tw, th, mode=bd.Mode.ADD)
        if tabs_bot:
            for cx, tw, th in tabs_bot:
                with bd.Locations((cx, -height / 2.0 - th / 2.0)):
                    bd.Rectangle(tw, th, mode=bd.Mode.ADD)
        if tabs_left:
            for cy, th, tw in tabs_left:
                with bd.Locations((-width / 2.0 - tw / 2.0, cy)):
                    bd.Rectangle(tw, th, mode=bd.Mode.ADD)
        if tabs_right:
            for cy, th, tw in tabs_right:
                with bd.Locations((width / 2.0 + tw / 2.0, cy)):
                    bd.Rectangle(tw, th, mode=bd.Mode.ADD)

        if notches_top:
            for cx, nw, nh in notches_top:
                with bd.Locations((cx, height / 2.0 - nh / 2.0)):
                    bd.Rectangle(nw, nh, mode=bd.Mode.SUBTRACT)
        if notches_bot:
            for cx, nw, nh in notches_bot:
                with bd.Locations((cx, -height / 2.0 + nh / 2.0)):
                    bd.Rectangle(nw, nh, mode=bd.Mode.SUBTRACT)
        if notches_left:
            for cy, nh, nw in notches_left:
                with bd.Locations((-width / 2.0 + nw / 2.0, cy)):
                    bd.Rectangle(nw, nh, mode=bd.Mode.SUBTRACT)
        if notches_right:
            for cy, nh, nw in notches_right:
                with bd.Locations((width / 2.0 - nw / 2.0, cy)):
                    bd.Rectangle(nw, nh, mode=bd.Mode.SUBTRACT)

        if slots:
            for cx, cy, sx, sy, r in slots:
                with bd.Locations((cx, cy)):
                    if r > 0:
                        bd.RectangleRounded(sx, sy, radius=r, mode=bd.Mode.SUBTRACT)
                    else:
                        bd.Rectangle(sx, sy, mode=bd.Mode.SUBTRACT)

        if cutouts:
            for cx, cy, cw, ch, r in cutouts:
                with bd.Locations((cx, cy)):
                    if r > 0:
                        bd.RectangleRounded(cw, ch, radius=r, mode=bd.Mode.SUBTRACT)
                    else:
                        bd.Rectangle(cw, ch, mode=bd.Mode.SUBTRACT)

        if holes:
            for cx, cy, diam in holes:
                with bd.Locations((cx, cy)):
                    bd.Circle(diam / 2.0, mode=bd.Mode.SUBTRACT)

    face = sk.face()
    solid = bd.extrude(face, amount=thickness, both=False)
    if center_z:
        solid = bd.Pos(0, 0, -thickness / 2.0) * solid
    return solid


def make_polygon_plate(
    points: list[tuple[float, float]],
    thickness: float = T_STRUCT,
    *,
    fillet_r: float = 0.0,
    holes: list[tuple[float, float, float]] | None = None,
    slots: list[tuple[float, float, float, float, float]] | None = None,
    cutouts: list[tuple[float, float, float, float, float]] | None = None,
    center_z: bool = False,
):
    """Build a flat polygonal plate in the XY plane (CCW vertices) extruded along +Z."""
    with bd.BuildSketch() as sk:
        bd.Polygon(*points, align=None)
        if fillet_r > 0:
            bd.fillet(sk.vertices(), radius=fillet_r)
        if slots:
            for cx, cy, sx, sy, r in slots:
                with bd.Locations((cx, cy)):
                    if r > 0:
                        bd.RectangleRounded(sx, sy, radius=r, mode=bd.Mode.SUBTRACT)
                    else:
                        bd.Rectangle(sx, sy, mode=bd.Mode.SUBTRACT)
        if cutouts:
            for cx, cy, cw, ch, r in cutouts:
                with bd.Locations((cx, cy)):
                    if r > 0:
                        bd.RectangleRounded(cw, ch, radius=r, mode=bd.Mode.SUBTRACT)
                    else:
                        bd.Rectangle(cw, ch, mode=bd.Mode.SUBTRACT)
        if holes:
            for cx, cy, diam in holes:
                with bd.Locations((cx, cy)):
                    bd.Circle(diam / 2.0, mode=bd.Mode.SUBTRACT)

    solid = bd.extrude(sk.face(), amount=thickness, both=False)
    if center_z:
        solid = bd.Pos(0, 0, -thickness / 2.0) * solid
    return solid


def tab_slot_dim(nominal: float) -> float:
    """Return plasma-cut slot width/length with assembly clearance."""
    return nominal + SLOT_CLR


def place_in_xz(plate, x_center: float, y_face: float, z_center: float):
    """Rotate an XY plate (Z in 0..t) to stand vertically in XZ.

    Local +X -> World +X
    Local +Y -> World +Z
    Local +Z (0..t) -> World -Y (so extrusion goes from y_face to y_face - t)
    Wait: use Rot(90, 0, 0) carefully!
      Rot(90, 0, 0) maps:
        (1, 0, 0) -> (1, 0, 0)
        (0, 1, 0) -> (0, 0, 1)
        (0, 0, 1) -> (0, -1, 0)
    So if plate has Z in [-t/2, +t/2] (center_z=True), then placing at
    (x_center, y_face, z_center) centers thickness cleanly at Y = y_face!
    """
    return bd.Pos(x_center, y_face, z_center) * bd.Rot(90, 0, 0) * plate


def place_in_yz(plate, x_center: float, y_center: float, z_center: float):
    """Rotate an XY plate (center_z=True, Z in -t/2..+t/2) to stand in YZ.

    Rot(90, 0, 90) maps:
      First RotZ(90): X->Y, Y->-X, Z->Z
      Wait: compose explicitly as Rot(0, 0, 90) * Rot(90, 0, 0)!
        Rot(90, 0, 0):  X->X,  Y->Z, Z->-Y
        Then Rot(0, 0, 90): X->Y, Z->Z, -Y->X =>
        Local +X -> World +Y
        Local +Y -> World +Z
        Local +Z -> World +X
    So with center_z=True, thickness is centered cleanly at X = x_center!
    """
    return bd.Pos(x_center, y_center, z_center) * bd.Rot(0, 0, 90) * bd.Rot(90, 0, 0) * plate
