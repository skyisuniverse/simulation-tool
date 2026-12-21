"""Flush-set rear Ceramic Shield matte glass inset panel for wireless charging & MagSafe."""

import build123d as bd
from bd_materials import glass
from cad import model

import geom
import spec


@model
def rear_glass_inset():
    """Precision frosted Ceramic Shield back glass panel seated in the unibody pocket."""
    panel = geom.rounded_rect_y(
        spec.REAR_GLASS_W, spec.REAR_GLASS_H, spec.REAR_GLASS_R,
        spec.REAR_GLASS_Y0, spec.REAR_GLASS_Y1,
        cx=0.0, cz=spec.REAR_GLASS_Z_MID,
    )
    rear_edges = panel.faces().sort_by(bd.Axis.Y)[-1].edges()
    panel = panel.chamfer(0.14, None, rear_edges)

    bb = panel.bounding_box()
    assert abs(bb.size.X - spec.REAR_GLASS_W) < 0.02, bb.size
    assert abs(bb.size.Z - spec.REAR_GLASS_H) < 0.02, bb.size
    assert abs(bb.max.Y - spec.REAR_GLASS_Y1) < 0.01, bb.max

    panel.label = "rear_glass_inset"
    panel.material = glass.borosilicate()
    panel.material.pbr = panel.material.pbr.override(
        roughness=0.42,
        metalness=0.04,
        transmission=0.0,
        clearcoat=0.35,
        clearcoat_roughness=0.22,
    )
    panel.color = spec.COL_REAR_GLASS
    return panel


if __name__ == "__main__":
    rear_glass_inset()
