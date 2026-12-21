"""Molicel INR21700-P45B flight-screened 21700 Li-ion cell model.

Single revolved solid with painted crimp shoulder, dielectric insulator ring,
and nickel-plated positive button cap so 224 instances build and check fast.
"""

import build123d as bd
from bd_materials import metals
from cad import model
from cad.build123d import materials, paint

from lib.spec import CELL_H, CELL_RAD


def _make_cell():
    r = CELL_RAD
    h = CELL_H
    # Revolved profile in XZ plane (X = radius >= 0, Z = height 0..70.2 mm)
    pts = [
        (0.0, 0.0),
        (r - 0.8, 0.0),
        (r, 0.8),
        (r, h - 2.8),
        (r - 0.65, h - 2.1),
        (r - 0.65, h - 1.5),
        (r - 0.25, h - 0.9),
        (r - 1.5, h - 0.9),
        (r - 1.5, h - 1.25),
        (4.75, h - 1.25),
        (4.75, h),
        (0.0, h),
    ]
    with bd.BuildPart() as bp:
        with bd.BuildSketch(bd.Plane.XZ):
            with bd.BuildLine():
                bd.Polyline(*pts, close=True)
            bd.make_face()
        bd.revolve(axis=bd.Axis.Z)

    solid = bp.part
    solid.label = "cell_21700"

    # Realistic cell bulk density: 70 g / 24.54 cm^3 ~= 2852 kg/m^3
    cell_mat = metals.aluminum()
    cell_mat.pbr = cell_mat.pbr.override(
        metalness=0.18,
        roughness=0.38,
    )
    solid.material = cell_mat
    solid.color = "#4c566a"  # Molicel slate-grey PVC/Kapton flight wrap

    # Paint top positive button and metallic bottom contact nickel-silver
    top_faces = solid.faces().filter_by(lambda f: f.center().Z > h - 0.2)
    bot_faces = solid.faces().filter_by(lambda f: f.center().Z < 0.2)
    ring_faces = solid.faces().filter_by(
        lambda f: (h - 1.35) < f.center().Z < (h - 1.15)
    )
    nickel = materials.brushed()
    paint(solid, top_faces, nickel)
    paint(solid, bot_faces, nickel)
    if ring_faces:
        paint(solid, ring_faces, materials.silkscreen("white"))

    assert abs(solid.bounding_box().size.Z - h) < 1e-4, solid.bounding_box().size
    return solid


@model
def cell_21700():
    return _make_cell()


if __name__ == "__main__":
    cell_21700()
