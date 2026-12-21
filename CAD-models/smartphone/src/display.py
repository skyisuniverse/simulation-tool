"""Front Ceramic Shield 2 cover glass, Super Retina XDR OLED panel,
and compact Dynamic Island TrueDepth camera & Face ID optics.
"""

import build123d as bd
from bd_materials import glass, metals, plastics
from cad import model

import geom
import spec


def _domed_lens_y(radius, y_front, y_back, dome_sag, cx, cz):
    """Convex spherical-capped optical lens element facing -Y (front camera)."""
    cyl = geom.cylinder_y(radius, y_front + dome_sag, y_back, cx=cx, cz=cz)
    # Sphere of radius R_s whose cap of radius `radius` has height `dome_sag`
    r_sphere = (radius * radius + dome_sag * dome_sag) / (2.0 * dome_sag)
    sphere_cy = y_front + r_sphere
    sphere = bd.Pos(cx, sphere_cy, cz) * bd.Sphere(r_sphere)
    cap_clip = geom.cylinder_y(radius, y_front - 0.1, y_front + dome_sag + 0.05, cx=cx, cz=cz)
    cap = sphere & cap_clip
    return cyl + cap


@model
def front_display():
    """Complete front display module: Ceramic Shield 2 glass, OLED stack, and Dynamic Island."""
    # 1. Front Ceramic Shield 2 cover glass with micro 2.5D perimeter edge fillet
    cover = geom.rounded_rect_y(
        spec.FRONT_GLASS_W, spec.FRONT_GLASS_H, spec.FRONT_GLASS_R,
        spec.FRONT_GLASS_Y0, spec.FRONT_GLASS_Y1,
        cx=0.0, cz=spec.Z_MID,
    )
    front_edges = cover.faces().sort_by(bd.Axis.Y)[0].edges()
    cover = cover.fillet(0.22, front_edges)

    # Top earpiece micro-notch along the very top edge of cover glass
    earpiece_notch = geom.capsule_y(
        spec.EARPIECE_W, spec.EARPIECE_H,
        spec.FRONT_GLASS_Y0 - 0.2, spec.FRONT_GLASS_Y1 + 0.2,
        cx=0.0, cz=spec.EARPIECE_Z,
    )
    cover = cover - earpiece_notch
    cover.label = "front_cover_glass"
    cover.material = glass.borosilicate()
    cover.material.pbr = cover.material.pbr.override(
        roughness=0.02,
        transmission=0.96,
        opacity=0.14,
        ior=1.52,
        clearcoat=1.0,
        clearcoat_roughness=0.01,
    )
    cover.color = spec.COL_FRONT_GLASS

    # 2. Ultra-thin black OLED border bezel mask (behind air gap)
    bezel = geom.rounded_rect_y(
        spec.OLED_FRAME_W, spec.OLED_FRAME_H, spec.OLED_FRAME_R,
        spec.OLED_Y0, spec.OLED_Y1,
        cx=0.0, cz=spec.Z_MID,
    )
    active_cut = geom.rounded_rect_y(
        spec.OLED_ACTIVE_W + 0.04, spec.OLED_ACTIVE_H + 0.04, spec.OLED_ACTIVE_R + 0.02,
        spec.OLED_Y0 - 0.2, spec.OLED_Y1 + 0.2,
        cx=0.0, cz=spec.Z_MID,
    )
    bezel = bezel - active_cut
    bezel.label = "oled_bezel_frame"
    bezel.material = plastics.abs_()
    bezel.material.pbr = bezel.material.pbr.override(roughness=0.45, metalness=0.02)
    bezel.color = spec.COL_OLED_BEZEL

    # 3. Active 6.3-inch Super Retina XDR OLED panel with Dynamic Island cutout
    oled = geom.rounded_rect_y(
        spec.OLED_ACTIVE_W, spec.OLED_ACTIVE_H, spec.OLED_ACTIVE_R,
        spec.OLED_Y0, spec.OLED_Y1,
        cx=0.0, cz=spec.Z_MID,
    )
    island_cut = geom.capsule_y(
        spec.ISLAND_W + 0.04, spec.ISLAND_H + 0.04,
        spec.OLED_Y0 - 0.2, spec.OLED_Y1 + 0.2,
        cx=0.0, cz=spec.ISLAND_Z,
    )
    oled = oled - island_cut
    oled.label = "oled_active_panel"
    oled.material = glass.soda_lime()
    oled.material.pbr = oled.material.pbr.override(
        roughness=0.07,
        metalness=0.06,
        transmission=0.0,
        clearcoat=1.0,
        clearcoat_roughness=0.03,
    )
    oled.color = spec.COL_OLED_ACTIVE

    # 4. Compact Dynamic Island housing & TrueDepth sensor optics
    island = geom.capsule_y(
        spec.ISLAND_W, spec.ISLAND_H,
        spec.OLED_Y0, spec.OLED_Y1,
        cx=0.0, cz=spec.ISLAND_Z,
    )
    selfie_bore = geom.cylinder_y(
        1.65, spec.OLED_Y0 - 0.2, spec.OLED_Y1 + 0.2,
        cx=spec.ISLAND_SELFIE_X, cz=spec.ISLAND_Z,
    )
    faceid_bore = geom.cylinder_y(
        1.35, spec.OLED_Y0 - 0.2, spec.OLED_Y1 + 0.2,
        cx=spec.ISLAND_FACEID_X, cz=spec.ISLAND_Z,
    )
    island = island - [selfie_bore, faceid_bore]
    island.label = "dynamic_island_mask"
    island.material = plastics.abs_()
    island.material.pbr = island.material.pbr.override(roughness=0.65, metalness=0.0)
    island.color = spec.COL_ISLAND_MASK

    # Front 18MP Center Stage camera ring & multi-coated lens
    selfie_ring = (
        geom.cylinder_y(1.60, spec.OLED_Y0 + 0.02, spec.OLED_Y1 - 0.02,
                        cx=spec.ISLAND_SELFIE_X, cz=spec.ISLAND_Z)
        - geom.cylinder_y(1.10, spec.OLED_Y0 - 0.1, spec.OLED_Y1 + 0.1,
                          cx=spec.ISLAND_SELFIE_X, cz=spec.ISLAND_Z)
    )
    selfie_ring.label = "front_camera_bezel"
    selfie_ring.material = metals.aluminum()
    selfie_ring.material.pbr = selfie_ring.material.pbr.override(roughness=0.28, metalness=0.85)
    selfie_ring.color = spec.COL_LENS_BARREL

    selfie_lens = _domed_lens_y(
        1.05, spec.OLED_Y0 + 0.06, spec.OLED_Y1 - 0.05, 0.16,
        cx=spec.ISLAND_SELFIE_X, cz=spec.ISLAND_Z,
    )
    selfie_lens.label = "front_camera_optic"
    selfie_lens.material = glass.borosilicate()
    selfie_lens.material.pbr = selfie_lens.material.pbr.override(
        roughness=0.04, metalness=0.12, transmission=0.0, clearcoat=1.0
    )
    selfie_lens.color = spec.COL_LENS_OPTIC

    # Face ID IR sensor optical window
    faceid_optic = geom.cylinder_y(
        1.30, spec.OLED_Y0 + 0.04, spec.OLED_Y1 - 0.02,
        cx=spec.ISLAND_FACEID_X, cz=spec.ISLAND_Z,
    )
    faceid_optic.label = "faceid_ir_sensor"
    faceid_optic.material = glass.borosilicate()
    faceid_optic.material.pbr = faceid_optic.material.pbr.override(
        roughness=0.08, metalness=0.05, transmission=0.0, clearcoat=0.9
    )
    faceid_optic.color = spec.COL_LIDAR_WINDOW

    # Top earpiece acoustic micro-mesh seated cleanly behind cover glass
    earpiece = geom.capsule_y(
        spec.EARPIECE_W - 0.18, spec.EARPIECE_H - 0.16,
        spec.FRONT_GLASS_Y1 + 0.12, -3.02,
        cx=0.0, cz=spec.EARPIECE_Z,
    )
    earpiece.label = "earpiece_acoustic_mesh"
    earpiece.material = metals.stainless()
    earpiece.material.pbr = earpiece.material.pbr.override(roughness=0.68, metalness=0.45)
    earpiece.color = spec.COL_MESH_DARK

    return bd.Compound(
        children=[
            cover,
            bezel,
            oled,
            island,
            selfie_ring,
            selfie_lens,
            faceid_optic,
            earpiece,
        ],
        label="front_display",
    )


if __name__ == "__main__":
    front_display()
