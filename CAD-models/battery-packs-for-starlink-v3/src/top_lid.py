"""Ribbed orthogrid Al 6061-T6 EMI & micrometeoroid structural top lid.

Spans Z = 0..7.0 mm in local coordinates (placed at Z = 88.0..95.0 mm on chassis).
Includes underside orthogrid pockets (keeping 2.5 mm top skin), 24 x M4 counterbored
fastener clearances, and a recessed aerospace nameplate bay on top.
"""

import build123d as bd
from bd_materials import metals
from cad import model
from cad.build123d import materials

from chassis_housing import lid_bolt_positions
from lib.spec import (
    BULKHEAD_X_MAX,
    BULKHEAD_X_MIN,
    INNER_X_MAX,
    INNER_X_MIN,
    INNER_Y_MAX,
    INNER_Y_MIN,
    LID_BOLT_DIA,
    LID_H,
    PACK_L,
    PACK_W,
    SPINE_W,
)


def _make_top_lid():
    skin_t = 2.5
    pocket_depth = LID_H - skin_t  # 4.5 mm internal stiffening ribs (Z = 0..4.5)

    # Orthogrid pocket layout inside Bay A, Bay B, and Electronics Bay
    bay_pockets_x = [(-224.0, -152.0), (-144.0, -68.0), (-60.0, 20.0), (28.0, 100.0)]
    bay_pockets_y = [(-192.0, -106.0), (-98.0, -14.0), (14.0, 98.0), (106.0, 192.0)]
    elec_pockets_x = [(124.0, 224.0)]
    elec_pockets_y = [(-192.0, -106.0), (-98.0, -14.0), (14.0, 98.0), (106.0, 192.0)]

    with bd.BuildPart() as bp:
        # Full outer lid slab matching chassis corner radius (R=8 mm)
        with bd.BuildSketch(bd.Plane.XY):
            bd.RectangleRounded(PACK_L, PACK_W, 8.0)
        bd.extrude(amount=LID_H)

        # Machined underside orthogrid pockets (Z = 0 to 4.5 mm)
        with bd.BuildSketch(bd.Plane.XY):
            for x0, x1 in bay_pockets_x:
                for y0, y1 in bay_pockets_y:
                    with bd.Locations(((x0 + x1) / 2.0, (y0 + y1) / 2.0)):
                        bd.RectangleRounded(x1 - x0, y1 - y0, 4.0)
            for x0, x1 in elec_pockets_x:
                for y0, y1 in elec_pockets_y:
                    with bd.Locations(((x0 + x1) / 2.0, (y0 + y1) / 2.0)):
                        bd.RectangleRounded(x1 - x0, y1 - y0, 4.0)
        bd.extrude(amount=pocket_depth, mode=bd.Mode.SUBTRACT)

        # Subtle top perimeter chamfer & aerospace nameplate recess (+X half)
        with bd.BuildSketch(bd.Plane.XY.offset(LID_H)):
            with bd.Locations((174.0, 0.0)):
                bd.RectangleRounded(76.0, 120.0, 4.0)
        bd.extrude(amount=-0.6, mode=bd.Mode.SUBTRACT)

        # 24 x M4 through-holes + counterbores for low-profile socket-head cap screws
        bolts = lid_bolt_positions()
        with bd.BuildSketch(bd.Plane.XY):
            with bd.Locations(*bolts):
                bd.Circle(LID_BOLT_DIA / 2.0)
        bd.extrude(amount=LID_H + 1.0, mode=bd.Mode.SUBTRACT)

        with bd.BuildSketch(bd.Plane.XY.offset(LID_H)):
            with bd.Locations(*bolts):
                bd.Circle(3.7)  # Ø7.4 mm counterbore for ISO 4762 M4 SHCS (head Ø7.0)
        bd.extrude(amount=-3.2, mode=bd.Mode.SUBTRACT)

    lid = bp.part
    lid.label = "top_lid"
    lid.material = materials.anodized("#525c68", substrate=metals.aluminum())
    bb = lid.bounding_box()
    assert abs(bb.size.X - PACK_L) < 1e-3, bb.size
    assert abs(bb.size.Y - PACK_W) < 1e-3, bb.size
    assert abs(bb.size.Z - LID_H) < 1e-3, bb.size
    return lid


def _make_lid_fasteners():
    """24 x M4 titanium socket-head cap screws seated inside lid counterbores."""
    bolts = lid_bolt_positions()
    # Single M4 SHCS head seated from Z = 3.8 to 6.8 mm inside lid counterbore
    with bd.BuildPart() as head_bp:
        with bd.BuildSketch(bd.Plane.XY.offset(3.8)):
            bd.Circle(3.4)
        bd.extrude(amount=3.0)
        with bd.BuildSketch(bd.Plane.XY.offset(6.8)):
            bd.RegularPolygon(1.8, 6)
        bd.extrude(amount=-1.8, mode=bd.Mode.SUBTRACT)
    head_proto = head_bp.part
    head_proto.material = metals.titanium()

    screws = []
    for idx, (bx, by) in enumerate(bolts, start=1):
        s = bd.Pos(bx, by, 0.0) * head_proto
        s.label = f"m4_screw_{idx:02d}"
        screws.append(s)
    return bd.Compound(children=screws, label="lid_fasteners")


@model
def top_lid():
    return _make_top_lid()


@model
def lid_fasteners():
    return _make_lid_fasteners()


if __name__ == "__main__":
    top_lid()
    lid_fasteners()
