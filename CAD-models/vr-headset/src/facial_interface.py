"""Anatomical magnetic light seal, plush contoured memory-foam facial cushion, and nose light-blocker flaps."""

import build123d as bd
from bd_materials import plastics, textile
from cad import model

import dims
import lib_shapes

# Face-contour wrap cylinder centered behind the eyes so cushion hugs brow, cheekbones, and temples
FACE_WRAP_CY = 118.0
FACE_SEAL_REAR_R = 104.0       # At X=0: Y = +14.0 mm; at X=±70: Y = +41.1 mm
FACE_CUSHION_REAR_R = 90.5     # Adds ~13.5 mm plush cushion depth -> Y = +27.5 mm at brow, +53 mm at temples


def _face_wrap_cylinder(radius: float, z_height: float = 130.0) -> bd.Solid:
    return bd.Pos(0.0, FACE_WRAP_CY, 0.0) * bd.Cylinder(radius, z_height)


@model
def facial_interface():
    """Sculpted magnetic woven light-seal frame, plush memory-foam cushion, and soft silicone nose flaps."""
    # 1. Rigid sculpted woven light-seal frame
    # Docks cleanly 0.25 mm behind the chassis rear wrap cylinder (R = 133.75 vs chassis 134.0)
    # and extends rearward to FACE_SEAL_REAR_R = 104.0 mm.
    # Tapers subtly inward from front (inset 1.5) to rear (inset 4.8) so it stays cleanly medial to temple hinges.
    front_bound = lib_shapes.rear_wrap_cylinder(
        radius=dims.CHASSIS_REAR_WRAP_R - 0.25,
        center_y=dims.CHASSIS_REAR_WRAP_CY,
    )
    rear_face_cyl = _face_wrap_cylinder(FACE_SEAL_REAR_R)

    outer_sections = [
        lib_shapes.silhouette_face(inset=1.5, y_plane=-14.0),
        lib_shapes.silhouette_face(inset=3.2, y_plane=16.0),
        lib_shapes.silhouette_face(inset=4.8, y_plane=50.0),
    ]
    outer_loft = bd.loft(outer_sections)

    inner_sections = [
        lib_shapes.silhouette_face(inset=6.2, y_plane=-16.0),
        lib_shapes.silhouette_face(inset=7.8, y_plane=16.0),
        lib_shapes.silhouette_face(inset=9.4, y_plane=52.0),
    ]
    inner_loft = bd.loft(inner_sections)

    light_seal = ((outer_loft & front_bound) - rear_face_cyl) - inner_loft

    # Trim crisp side clearance pockets around the left & right temple hinge bosses so there is never overlap
    hinge_clear_cuts = []
    for sx in (-1.0, 1.0):
        rot_x = bd.Rotation(0, 90, 0) if sx > 0 else bd.Rotation(0, -90, 0)
        hinge_clear_cuts.append(
            bd.Pos(sx * 76.2, dims.TEMPLE_HINGE_Y, dims.TEMPLE_HINGE_Z)
            * rot_x
            * bd.Cylinder(10.0, 12.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
        )
    light_seal = light_seal - hinge_clear_cuts
    assert light_seal.solids(), "Light seal solid is empty"
    light_seal.label = "light_seal_frame"
    light_seal.material = textile.woven()
    light_seal.color = dims.COL_LIGHT_SEAL

    # 2. Plush Contoured Memory-Foam Facial Cushion
    # Sits cleanly 0.2 mm behind the light seal rear surface (R = 103.8 -> 90.5 mm)
    cushion_front_bound = _face_wrap_cylinder(FACE_SEAL_REAR_R - 0.2)
    cushion_rear_bound = _face_wrap_cylinder(FACE_CUSHION_REAR_R)

    # Outer and inner cushion walls gently pillowed across 4 sections for a plush rounded feel
    cush_out_sections = [
        lib_shapes.silhouette_face(inset=4.4, y_plane=10.0),
        lib_shapes.silhouette_face(inset=3.0, y_plane=28.0),
        lib_shapes.silhouette_face(inset=3.6, y_plane=46.0),
        lib_shapes.silhouette_face(inset=6.2, y_plane=60.0),
    ]
    cush_in_sections = [
        lib_shapes.silhouette_face(inset=13.5, y_plane=8.0),
        lib_shapes.silhouette_face(inset=15.2, y_plane=28.0),
        lib_shapes.silhouette_face(inset=14.6, y_plane=46.0),
        lib_shapes.silhouette_face(inset=12.4, y_plane=62.0),
    ]
    cushion_outer = bd.loft(cush_out_sections)
    cushion_inner = bd.loft(cush_in_sections)
    cushion = ((cushion_outer & cushion_front_bound) - cushion_rear_bound) - cushion_inner
    assert cushion.solids(), "Facial cushion solid is empty"

    # Soften rear face-contact rim edges with a plush fillet if kernel permits
    try:
        rear_edges = [
            e for e in cushion.edges()
            if e.center().Y > 22.0 and e.length > 40.0
        ]
        if rear_edges:
            cushion = cushion.fillet(3.2, rear_edges)
    except Exception:
        pass

    cushion.label = "facial_memory_foam_cushion"
    cushion.material = textile.felt()
    cushion.color = dims.COL_CUSHION

    # 3. Soft Silicone Nose Light-Blocker Wings (left & right delicate elastomer curtains inside nose arch)
    nose_flaps = []
    for side, sx in (("left", 1.0), ("right", -1.0)):
        # Curved thin flap tucked inside the lower nose arch (Y = +6 to +21, Z = -28 to -17)
        flap_pts = [
            (sx * 14.5, 9.0, -29.0),
            (sx * 10.5, 13.0, -22.5),
            (sx * 3.2, 16.5, -18.8),
        ]
        edge_bot = bd.Spline(
            bd.Vector(sx * 15.0, 10.0, -29.5),
            bd.Vector(sx * 10.0, 14.5, -24.0),
            bd.Vector(sx * 2.5, 18.0, -20.5),
        )
        # Build clean swept thin rubber strip (1.6 mm thick × 7.5 mm fore-aft)
        p0 = bd.Vector(sx * 14.2, 12.0, -28.5)
        p1 = bd.Vector(sx * 9.5, 16.0, -23.0)
        p2 = bd.Vector(sx * 2.6, 18.5, -20.2)
        curve = bd.Spline(p0, p1, p2)
        plane = bd.Plane(origin=p0, z_dir=curve.tangent_at(0.0))
        rect = plane * bd.RectangleRounded(1.5, 7.2, 0.55)
        flap = bd.sweep(rect, curve)
        assert flap.solids(), f"Nose flap {side} sweep empty"
        flap.label = f"nose_light_blocker_{side}"
        flap.material = plastics.tpu()
        flap.color = dims.COL_NOSE_FLAP
        nose_flaps.append(flap)

    return bd.Compound(
        children=[light_seal, cushion, *nose_flaps],
        label="facial_interface",
    )


if __name__ == "__main__":
    facial_interface()
