"""Shared material & appearance helpers for Gigafactory Gen-5 Autonomous.

Every helper returns a fresh native FinishedMaterial or applies PBR + sRGB color
cleanly after geometry construction (keeping kernel imports lazy inside calls).
"""

from bd_materials import glass, metals, plastics
from cad.build123d import materials as cad_mat


def apply_look(shape, material, color=None, roughness=None, metalness=None, clearcoat=None, opacity=None):
    """Apply a native bd_materials material, optional PBR overrides, and sRGB hex color."""
    shape.material = material
    overrides = {}
    if roughness is not None:
        overrides["roughness"] = roughness
    if metalness is not None:
        overrides["metalness"] = metalness
    if clearcoat is not None:
        overrides["clearcoat"] = clearcoat
    if opacity is not None:
        overrides["opacity"] = opacity
    if overrides:
        shape.material.pbr = shape.material.pbr.override(**overrides)
    if color is not None:
        shape.color = color
    return shape


# Architectural & Site Materials
def site_asphalt(shape):
    return apply_look(shape, plastics.rubber(), color="#3a3f47", roughness=0.92, metalness=0.0)


def concrete_slab(shape, color="#cfd3d8"):
    return apply_look(shape, plastics.abs_(), color=color, roughness=0.88, metalness=0.0)


def floor_epoxy(shape, color="#dce1e6"):
    return apply_look(shape, plastics.pc(), color=color, roughness=0.45, metalness=0.05)


def safety_lane_paint(shape, color="#2b6cb0"):
    return apply_look(shape, plastics.pc(), color=color, roughness=0.5, metalness=0.0)


def structural_steel(shape, color="#2b313a"):
    return apply_look(shape, cad_mat.powder_coat("RAL7016", finish="satin"), color=color, roughness=0.42, metalness=0.75)


def wall_cladding_white(shape):
    return apply_look(shape, cad_mat.powder_coat("#eef1f4", finish="matte"), color="#eef1f4", roughness=0.58, metalness=0.15)


def wall_cladding_dark(shape):
    return apply_look(shape, cad_mat.powder_coat("#252a32", finish="satin"), color="#252a32", roughness=0.45, metalness=0.4)


def curtain_glass(shape, tint="#7a9bb8"):
    mat = glass.soda_lime()
    mat.pbr = mat.pbr.override(transmission=0.75, roughness=0.08, ior=1.52)
    shape.material = mat
    shape.color = tint
    return shape


def tesla_red(shape):
    return apply_look(shape, cad_mat.powder_coat("#cc1422", finish="gloss"), color="#cc1422", roughness=0.22, metalness=0.2, clearcoat=0.8)


# Energy Materials
def solar_cell_glass(shape):
    return apply_look(shape, plastics.pc(), color="#173866", roughness=0.14, metalness=0.22, clearcoat=0.92)


def aluminum_frame(shape, color="#c8ced6"):
    return apply_look(shape, metals.aluminum(), color=color, roughness=0.28, metalness=0.88)


def megapack_white(shape):
    return apply_look(shape, cad_mat.powder_coat("#f4f6f8", finish="satin"), color="#f4f6f8", roughness=0.35, metalness=0.15)


def megapack_charcoal(shape):
    return apply_look(shape, cad_mat.powder_coat("#2d3239", finish="matte"), color="#2d3239", roughness=0.55, metalness=0.25)


def transformer_grey(shape):
    return apply_look(shape, cad_mat.powder_coat("#6c747e", finish="satin"), color="#6c747e", roughness=0.45, metalness=0.6)


def copper_busbar(shape):
    return apply_look(shape, metals.copper(), color="#c87542", roughness=0.25, metalness=0.95)


# Vehicle Finishes
def cybercab_gold(shape):
    return apply_look(shape, metals.aluminum(), color="#c9b078", roughness=0.22, metalness=0.82, clearcoat=0.85)


def model_y_red(shape):
    return apply_look(shape, metals.aluminum(), color="#b81d24", roughness=0.18, metalness=0.55, clearcoat=0.95)


def model_s_quicksilver(shape):
    return apply_look(shape, metals.aluminum(), color="#8d96a0", roughness=0.18, metalness=0.85, clearcoat=0.9)


def cybertruck_stainless(shape):
    return apply_look(shape, metals.stainless(), color="#bcc3ca", roughness=0.28, metalness=0.92)


def automotive_glass(shape):
    return apply_look(shape, plastics.abs_(), color="#182029", roughness=0.08, metalness=0.2, clearcoat=0.95)


def tire_rubber(shape):
    return apply_look(shape, plastics.rubber(), color="#1c1f24", roughness=0.88, metalness=0.0)


def alloy_wheel(shape):
    return apply_look(shape, metals.aluminum(), color="#484f58", roughness=0.25, metalness=0.88)


def lightbar_glow(shape, color="#f2f7ff"):
    mat = plastics.pmma()
    mat.pbr = mat.pbr.override(roughness=0.1, emissive=(0.9, 0.95, 1.0), emissive_intensity=0.8)
    shape.material = mat
    shape.color = color
    return shape


def taillight_glow(shape):
    mat = plastics.pmma()
    mat.pbr = mat.pbr.override(roughness=0.1, emissive=(0.95, 0.1, 0.1), emissive_intensity=0.8)
    shape.material = mat
    shape.color = "#e01a22"
    return shape


# Industrial Machinery & Robotics
def giga_press_body(shape):
    return apply_look(shape, cad_mat.powder_coat("#424952", finish="satin"), color="#424952", roughness=0.42, metalness=0.72)


def chrome_tiebar(shape):
    return apply_look(shape, metals.stainless(), color="#d8dde3", roughness=0.12, metalness=0.96)


def furnace_orange(shape):
    return apply_look(shape, cad_mat.powder_coat("#d95b26", finish="satin"), color="#d95b26", roughness=0.45, metalness=0.35)


def robot_tesla_red(shape):
    return apply_look(shape, cad_mat.powder_coat("#c92027", finish="gloss"), color="#c92027", roughness=0.25, metalness=0.3, clearcoat=0.6)


def robot_amber(shape):
    return apply_look(shape, cad_mat.powder_coat("#e09f1f", finish="satin"), color="#e09f1f", roughness=0.35, metalness=0.25)


def optimus_shell_white(shape):
    return apply_look(shape, plastics.abs_(), color="#eceff2", roughness=0.28, metalness=0.1, clearcoat=0.4)


def optimus_joint_black(shape):
    return apply_look(shape, plastics.cfrp(), color="#1c2026", roughness=0.35, metalness=0.3)


def optimus_gold_visor(shape):
    return apply_look(shape, metals.gold(), color="#23272e", roughness=0.08, metalness=0.85, clearcoat=0.9)


def battery_pack_slate(shape):
    return apply_look(shape, metals.aluminum(), color="#37414e", roughness=0.38, metalness=0.8)


def gigacasting_raw_alu(shape):
    return apply_look(shape, metals.aluminum(), color="#b5bcc4", roughness=0.45, metalness=0.85)


def dry_cell_silver(shape):
    return apply_look(shape, metals.stainless(), color="#aeb6bf", roughness=0.22, metalness=0.9)


def cortex_server_black(shape):
    return apply_look(shape, cad_mat.powder_coat("#1a1e24", finish="matte"), color="#1a1e24", roughness=0.5, metalness=0.4)


def led_cyan(shape):
    mat = plastics.pmma()
    mat.pbr = mat.pbr.override(roughness=0.15, emissive=(0.1, 0.85, 1.0), emissive_intensity=0.9)
    shape.material = mat
    shape.color = "#22d3ee"
    return shape
