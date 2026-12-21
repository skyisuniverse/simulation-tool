"""Blender photoreal studio renderer for SLV3-BAT-100V-3K6 Starlink V3 Battery Pack.

Usage:
  cad run renders/render_pack.py -- --mode hero --draft
  cad run renders/render_pack.py -- --mode hero --final
  cad run renders/render_pack.py -- --mode exploded --final
"""

import argparse
import ctypes.util
import math
import sys
from pathlib import Path

import bpy
from mathutils import Vector

from cad.blender import load

HERE = Path(__file__).resolve().parent
GLB_PATH = HERE.parent / "GLB" / "slv3_battery_pack.glb"


def setup_studio(scene, model, camera_dir, lens=85.0, margin_scale=1.18):
    box_min, box_max = model.bounds()
    center = (box_min + box_max) / 2.0
    size = box_max - box_min

    aim = bpy.data.objects.new("aim", None)
    aim.location = center
    camera = bpy.data.objects.new("camera", bpy.data.cameras.new("camera"))
    camera.data.lens = lens
    camera.data.clip_start = 0.01
    camera.data.clip_end = 50.0

    view = math.tan(camera.data.angle / 2.0) * min(
        1.0, scene.render.resolution_y / scene.render.resolution_x
    )
    distance = (size.length / 2.0) / view * margin_scale
    camera.location = center + distance * Vector(camera_dir).normalized()
    camera.constraints.new("TRACK_TO").target = aim
    for obj in (aim, camera):
        scene.collection.objects.link(obj)
    scene.camera = camera

    # Clean aerospace studio 3-point area light rig
    def add_area(name, direction, power, sz, color=(1.0, 1.0, 1.0)):
        ldata = bpy.data.lights.new(name, "AREA")
        ldata.energy = power * (distance ** 2)
        ldata.size = sz * distance
        ldata.color = color
        lobj = bpy.data.objects.new(name, ldata)
        lobj.location = center + distance * Vector(direction).normalized()
        lobj.constraints.new("TRACK_TO").target = aim
        scene.collection.objects.link(lobj)

    add_area("key", (1.2, -1.0, 1.15), 8.0, 0.55, (1.0, 0.985, 0.96))
    add_area("fill", (-1.1, -0.9, 0.50), 2.8, 1.15, (0.91, 0.95, 1.0))
    add_area("rim", (-0.35, 1.2, 0.95), 5.5, 0.35, (0.96, 0.98, 1.0))

    # Crisp clean aerospace cleanroom studio floor plane catching soft contact shadows
    bpy.ops.mesh.primitive_plane_add(
        size=12.0 * max(size.length, 1.0),
        location=(center.x, center.y, box_min.z - 0.0005),
    )
    floor = bpy.context.active_object
    floor.name = "studio_floor"
    fmat = bpy.data.materials.new("studio_floor_mat")
    bsdf = fmat.node_tree.nodes.get("Principled BSDF")
    if bsdf:
        bsdf.inputs["Base Color"].default_value = (0.91, 0.92, 0.94, 1.0)
        bsdf.inputs["Roughness"].default_value = 0.58
    floor.data.materials.append(fmat)

    world = bpy.data.worlds.new("studio_world")
    bg = world.node_tree.nodes["Background"]
    bg.inputs["Color"].default_value = (0.92, 0.93, 0.95, 1.0)
    bg.inputs["Strength"].default_value = 0.65
    scene.world = world


def configure_engine(scene, final=False, cycles_draft=False, force_cpu=False):
    headless = sys.platform == "linux" and ctypes.util.find_library("EGL") is None
    if not final and not cycles_draft and not headless and not force_cpu:
        scene.render.engine = "BLENDER_EEVEE"
        scene.view_settings.view_transform = "Standard"
        print("Engine: BLENDER_EEVEE (draft)")
        return

    scene.render.engine = "CYCLES"
    scene.view_settings.view_transform = "AgX"
    scene.render.compositor_device = "CPU"

    if force_cpu:
        scene.cycles.device = "CPU"
        active = ["CPU"]
    else:
        prefs = bpy.context.preferences.addons["cycles"].preferences
        gpu_found = False
        for kind in ("METAL", "OPTIX", "CUDA", "HIP", "ONEAPI"):
            try:
                prefs.compute_device_type = kind
            except TypeError:
                continue
            prefs.get_devices()
            if any(d.type == kind for d in prefs.devices):
                gpu_found = True
                break
        for d in prefs.devices:
            d.use = d.type != "CPU"

        scene.cycles.device = "GPU" if (gpu_found and any(d.use for d in prefs.devices)) else "CPU"
        active = [f"{d.name}({d.type})" for d in prefs.devices if d.use] or ["CPU"]

    scene.cycles.use_denoising = True
    scene.cycles.denoiser = "OPENIMAGEDENOISE"
    if cycles_draft:
        scene.cycles.samples = 16
    else:
        scene.cycles.samples = 96 if scene.cycles.device == "GPU" else 48
    print(f"Engine: CYCLES device={scene.cycles.device} samples={scene.cycles.samples} devices={active}")


def main():
    argv = sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else sys.argv[1:]
    parser = argparse.ArgumentParser()
    parser.add_argument("--mode", choices=("hero", "exploded"), default="hero")
    parser.add_argument("--final", action="store_true")
    parser.add_argument("--draft", action="store_true")
    parser.add_argument("--cycles-draft", action="store_true")
    parser.add_argument("--cpu", action="store_true")
    args = parser.parse_args(argv)

    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.render.resolution_x = 1920 if args.final else 1280
    scene.render.resolution_y = 1080 if args.final else 720
    scene.render.image_settings.file_format = "PNG"

    model = load(GLB_PATH, fps=24)
    if args.mode == "exploded":
        model.play("explode")
        scene.frame_set(86)  # Fully exploded vertical stack (t = 3.58 s)
        bpy.context.view_layer.update()
        cam_dir = (1.15, -1.15, 0.56)
        out_name = f"exploded_{'cycles' if args.final else 'draft'}.png"
        margin = 0.90
    else:
        model.play(None)
        bpy.context.view_layer.update()
        cam_dir = (1.15, -1.05, 0.65)
        out_name = f"hero_{'cycles' if args.final else 'draft'}.png"
        margin = 0.78

    setup_studio(scene, model, cam_dir, lens=85.0, margin_scale=margin)
    configure_engine(scene, final=args.final, cycles_draft=args.cycles_draft, force_cpu=args.cpu)

    out_path = HERE / out_name
    scene.render.filepath = str(out_path)
    bpy.ops.render.render(write_still=True)
    print(f"Rendered {out_path}")


if __name__ == "__main__":
    main()
