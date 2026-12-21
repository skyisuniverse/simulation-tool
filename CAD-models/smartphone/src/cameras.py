"""Pro Fusion Triple 48MP Rear Camera Array, Adaptive True Tone Flash,
LiDAR Scanner, Rear Microphone, and internal optical sensor chassis.
"""

import build123d as bd
from bd_materials import glass, metals, plastics
from cad import model
from cad.build123d import materials

import geom
import spec


def _domed_rear_optic(radius, y_back, y_front, dome_sag, cx, cz):
    """Convex multi-coated lens glass facing +Y (rear camera optical element)."""
    cyl = geom.cylinder_y(radius, y_back, y_front - dome_sag, cx=cx, cz=cz)
    r_sphere = (radius * radius + dome_sag * dome_sag) / (2.0 * dome_sag)
    sphere_cy = y_front - r_sphere
    sphere = bd.Pos(cx, sphere_cy, cz) * bd.Sphere(r_sphere)
    cap_clip = geom.cylinder_y(radius, y_front - dome_sag - 0.05, y_front + 0.1, cx=cx, cz=cz)
    cap = sphere & cap_clip
    return cyl + cap


def _camera_lens_module(name, cx, cz, kind="standard"):
    """Build one complete rear Pro Fusion camera module at (cx, cz).

    Components (zero interference, >= 0.45 mm air gap behind sapphire cover):
    - Machined metallic outer lens bezel ring (protruding 2.11 mm above plateau)
    - Recessed transmissive sapphire crystal cover window
    - Stepped dark anodized optical baffle barrel (customized per lens type)
    - Multi-coated convex internal glass optic (+ variable aperture iris on Main)
    """
    y_seat = spec.PLAT_Y_TOP - spec.LENS_SEAT_DEPTH + 0.04   # +6.595
    y_rim = spec.LENS_RING_Y_TOP                             # +9.265
    y_shelf = 8.54                                           # inner sapphire seat
    y_sapph0 = 8.62
    y_sapph1 = 9.10                                          # recessed 0.165 mm below rim
    y_barrel_top = 8.14                                      # 0.48 mm air gap behind sapphire
    y_barrel_bot = 4.60

    # 1. Machined outer bezel ring with stepped inner seat
    ring_outer = geom.cylinder_y(spec.LENS_RING_R, y_seat, y_rim, cx=cx, cz=cz)
    bore_upper = geom.cylinder_y(spec.LENS_RING_ID / 2.0, y_shelf, y_rim + 0.5, cx=cx, cz=cz)
    bore_lower = geom.cylinder_y(spec.LENS_RING_ID / 2.0 - 0.32, y_seat - 0.5, y_shelf + 0.2, cx=cx, cz=cz)
    ring = ring_outer - [bore_upper, bore_lower]

    top_face = ring.faces().sort_by(bd.Axis.Y)[-1]
    ring = ring.fillet(0.22, top_face.edges())
    ring.label = f"{name}_ring"
    ring.material = metals.titanium()
    ring.material.pbr = ring.material.pbr.override(roughness=0.16, metalness=0.92)
    ring.color = spec.COL_LENS_RING

    # 2. Recessed transmissive sapphire lens cover glass
    sapphire = geom.cylinder_y(
        spec.LENS_RING_ID / 2.0 - 0.06,
        y_sapph0, y_sapph1,
        cx=cx, cz=cz,
    )
    sapphire.label = f"{name}_sapphire"
    sapphire.material = glass.borosilicate()
    sapphire.material.pbr = sapphire.material.pbr.override(
        roughness=0.02,
        transmission=0.96,
        opacity=0.15,
        ior=1.77,
        clearcoat=1.0,
        clearcoat_roughness=0.01,
    )
    sapphire.color = spec.COL_FRONT_GLASS

    # 3. Stepped dark anodized optical baffle barrel
    barrel_r_out = spec.LENS_RING_ID / 2.0 - 0.42            # 5.28 mm (0.10 mm clear of inner ring)
    barrel = geom.cylinder_y(barrel_r_out, y_barrel_bot, y_barrel_top, cx=cx, cz=cz)

    if kind == "telephoto":
        # Stepped front rim + distinctive rounded-rectangular tetraprism aperture window
        front_recess = geom.cylinder_y(4.35, 7.60, y_barrel_top + 0.2, cx=cx, cz=cz)
        prism_mask = geom.rounded_rect_y(5.50, 4.10, 0.90, 6.80, 7.70, cx=cx, cz=cz)
        inner_well = geom.cylinder_y(3.30, y_barrel_bot - 0.2, 6.88, cx=cx, cz=cz)
        barrel = barrel - [front_recess, prism_mask, inner_well]
    else:
        # Multi-stepped concentric anti-glare optical baffle rings
        step1 = geom.cylinder_y(4.40, 7.65, y_barrel_top + 0.2, cx=cx, cz=cz)
        step2 = geom.cylinder_y(3.65, 7.10, 7.75, cx=cx, cz=cz)
        inner_well = geom.cylinder_y(3.05, y_barrel_bot - 0.2, 7.20, cx=cx, cz=cz)
        barrel = barrel - [step1, step2, inner_well]

    barrel.label = f"{name}_barrel"
    barrel.material = materials.anodized_black()
    barrel.material.pbr = barrel.material.pbr.override(roughness=0.48, metalness=0.35)
    barrel.color = spec.COL_LENS_BARREL

    # 4. Multi-coated curved glass optical element inside the barrel
    if kind == "telephoto":
        optic_r, optic_top, optic_sag = 2.95, 6.72, 0.38
    elif kind == "main":
        optic_r, optic_top, optic_sag = 2.95, 7.10, 0.40
    else:
        optic_r, optic_top, optic_sag = 2.95, 7.55, 0.48

    optic = _domed_rear_optic(optic_r, y_barrel_bot + 0.40, optic_top, optic_sag, cx=cx, cz=cz)
    optic.label = f"{name}_optic"
    optic.material = glass.borosilicate()
    optic.material.pbr = optic.material.pbr.override(
        roughness=0.03,
        metalness=0.14,
        transmission=0.0,
        clearcoat=1.0,
        clearcoat_roughness=0.02,
    )
    optic.color = spec.COL_LENS_OPTIC

    parts = [ring, sapphire, barrel, optic]

    # 5. Variable-aperture iris collar accent cleanly in front of the 48MP Main optic
    if kind == "main":
        iris = (
            geom.cylinder_y(3.55, 7.18, 7.56, cx=cx, cz=cz)
            - geom.cylinder_y(2.15, 7.10, 7.65, cx=cx, cz=cz)
        )
        iris.label = f"{name}_variable_aperture_iris"
        iris.material = metals.stainless()
        iris.material.pbr = iris.material.pbr.override(roughness=0.26, metalness=0.88)
        iris.color = spec.COL_LENS_IRIS
        parts.append(iris)

    return bd.Compound(children=parts, label=f"camera_{name}")


@model
def camera_system():
    """Complete rear Pro Fusion triple-camera array, flash, LiDAR, rear mic, and internal module."""
    ultrawide = _camera_lens_module("ultrawide", *spec.LENS_ULTRAWIDE, kind="ultrawide")
    main_cam = _camera_lens_module("main", *spec.LENS_MAIN, kind="main")
    telephoto = _camera_lens_module("telephoto", *spec.LENS_TELEPHOTO, kind="telephoto")

    # Adaptive True Tone LED Flash (upper right of plateau)
    fx, fz = spec.FLASH_POS
    flash_bezel = (
        geom.cylinder_y(spec.FLASH_OD / 2.0, spec.PLAT_Y_TOP - 1.70, spec.PLAT_Y_TOP - 0.02, cx=fx, cz=fz)
        - geom.cylinder_y(spec.FLASH_OD / 2.0 - 0.42, spec.PLAT_Y_TOP - 1.80, spec.PLAT_Y_TOP + 0.1, cx=fx, cz=fz)
    )
    flash_bezel.label = "flash_bezel"
    flash_bezel.material = metals.titanium()
    flash_bezel.material.pbr = flash_bezel.material.pbr.override(roughness=0.22, metalness=0.90)
    flash_bezel.color = spec.COL_LENS_RING

    flash_diffuser = geom.cylinder_y(
        spec.FLASH_OD / 2.0 - 0.48,
        spec.PLAT_Y_TOP - 1.55, spec.PLAT_Y_TOP - 0.06,
        cx=fx, cz=fz,
    )
    flash_diffuser.label = "flash_diffuser"
    flash_diffuser.material = plastics.pc()
    flash_diffuser.material.pbr = flash_diffuser.material.pbr.override(
        roughness=0.22, metalness=0.02, clearcoat=0.80, clearcoat_roughness=0.08
    )
    flash_diffuser.color = spec.COL_FLASH_DIFFUSER

    # Rear noise-cancelling microphone acoustic plug (middle right of plateau)
    mx, mz = spec.REAR_MIC_POS
    rear_mic = geom.cylinder_y(
        spec.REAR_MIC_OD / 2.0 - 0.06,
        spec.PLAT_Y_TOP - 2.10, spec.PLAT_Y_TOP - 0.55,
        cx=mx, cz=mz,
    )
    rear_mic.label = "rear_mic_mesh"
    rear_mic.material = metals.stainless()
    rear_mic.material.pbr = rear_mic.material.pbr.override(roughness=0.70, metalness=0.40)
    rear_mic.color = spec.COL_MESH_DARK

    # LiDAR Scanner (lower right of plateau)
    lx, lz = spec.LIDAR_POS
    lidar_bezel = (
        geom.cylinder_y(spec.LIDAR_OD / 2.0, spec.PLAT_Y_TOP - 1.70, spec.PLAT_Y_TOP - 0.02, cx=lx, cz=lz)
        - geom.cylinder_y(spec.LIDAR_OD / 2.0 - 0.42, spec.PLAT_Y_TOP - 1.80, spec.PLAT_Y_TOP + 0.1, cx=lx, cz=lz)
    )
    lidar_bezel.label = "lidar_bezel"
    lidar_bezel.material = materials.anodized_black()
    lidar_bezel.material.pbr = lidar_bezel.material.pbr.override(roughness=0.35, metalness=0.65)
    lidar_bezel.color = spec.COL_LENS_BARREL

    lidar_window = geom.cylinder_y(
        spec.LIDAR_OD / 2.0 - 0.48,
        spec.PLAT_Y_TOP - 1.55, spec.PLAT_Y_TOP - 0.06,
        cx=lx, cz=lz,
    )
    lidar_window.label = "lidar_window"
    lidar_window.material = glass.borosilicate()
    lidar_window.material.pbr = lidar_window.material.pbr.override(
        roughness=0.05, metalness=0.08, transmission=0.0, clearcoat=1.0
    )
    lidar_window.color = spec.COL_LIDAR_WINDOW

    # Internal camera optical module chassis seated cleanly behind the plateau cavity
    # Cavity upper camera recess is X in [-29.35, +29.35], Z in [113.4, 143.4], Y in [-2.70, +4.45]
    cam_cage = geom.rounded_rect_y(
        54.0, 27.6, 4.2,
        -1.95, 4.30,
        cx=0.0, cz=spec.PLAT_Z_MID,
    )
    cam_cage.label = "camera_sensor_housing"
    cam_cage.material = metals.magnesium()
    cam_cage.material.pbr = cam_cage.material.pbr.override(roughness=0.45, metalness=0.72)
    cam_cage.color = "#2C3038"

    return bd.Compound(
        children=[
            ultrawide,
            main_cam,
            telephoto,
            flash_bezel,
            flash_diffuser,
            rear_mic,
            lidar_bezel,
            lidar_window,
            cam_cage,
        ],
        label="camera_system",
    )


if __name__ == "__main__":
    camera_system()
