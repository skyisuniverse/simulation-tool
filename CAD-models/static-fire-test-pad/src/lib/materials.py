"""Consistent industrial aerospace materials and PBR appearances for the Starship Static Fire Pad.

Keep kernel imports lazy: helper functions construct FinishedMaterial instances inside model bodies.
"""


def concrete_slab():
    from bd_materials import resins
    mat = resins.ceramic()
    mat.pbr = mat.pbr.override(roughness=0.92, metalness=0.0)
    return mat, "#B7B5AE"


def concrete_trench():
    from bd_materials import resins
    mat = resins.ceramic()
    mat.pbr = mat.pbr.override(roughness=0.95, metalness=0.0)
    return mat, "#8D8B84"


def concrete_blast_wall():
    from bd_materials import resins
    mat = resins.ceramic()
    mat.pbr = mat.pbr.override(roughness=0.90, metalness=0.0)
    return mat, "#9F9D96"


def refractory_steel():
    from bd_materials import metals
    mat = metals.alloy_steel()
    mat.pbr = mat.pbr.override(roughness=0.48, metalness=0.82)
    return mat, "#464C54"


def structural_steel_dark():
    from cad.build123d import materials
    return materials.powder_coat("RAL7016", finish="satin"), "#383E46"


def structural_steel_grey():
    from cad.build123d import materials
    return materials.powder_coat("RAL7035", finish="satin"), "#9DA4AC"


def structural_steel_galv():
    from bd_materials import metals
    mat = metals.mild_steel()
    mat.pbr = mat.pbr.override(roughness=0.42, metalness=0.78)
    return mat, "#AEB6BF"


def stainless_304l():
    from bd_materials import metals
    mat = metals.stainless()
    mat.pbr = mat.pbr.override(roughness=0.22, metalness=0.94)
    return mat, "#CFD5DC"


def cryo_tank_white():
    from cad.build123d import materials
    return materials.powder_coat("#ECEFF2", finish="satin"), "#ECEFF2"


def safety_yellow():
    from cad.build123d import materials
    return materials.powder_coat("#E0A82E", finish="satin"), "#E0A82E"


def deluge_blue():
    from cad.build123d import materials
    return materials.powder_coat("#2D6B9E", finish="satin"), "#2D6B9E"


def lox_blue():
    from cad.build123d import materials
    return materials.powder_coat("#4B9CD3", finish="satin"), "#4B9CD3"


def lch4_amber():
    from cad.build123d import materials
    return materials.powder_coat("#D97A2B", finish="satin"), "#D97A2B"


def gn2_green():
    from cad.build123d import materials
    return materials.powder_coat("#3D7A5A", finish="satin"), "#3D7A5A"


def hazard_red():
    from cad.build123d import materials
    return materials.powder_coat("#C83E32", finish="satin"), "#C83E32"


def raptor_inconel():
    from bd_materials import metals
    mat = metals.alloy_steel()
    mat.pbr = mat.pbr.override(roughness=0.32, metalness=0.88)
    return mat, "#635C56"


def raptor_vac_niobium():
    from bd_materials import metals
    mat = metals.titanium()
    mat.pbr = mat.pbr.override(roughness=0.36, metalness=0.86)
    return mat, "#3A383E"


def tps_tile_black():
    from bd_materials import resins
    mat = resins.ceramic()
    mat.pbr = mat.pbr.override(roughness=0.78, metalness=0.05)
    return mat, "#1E2126"


def apply_look(shape, look_fn, label=None):
    """Assign material, sRGB color, and optional label to a finished shape."""
    mat, color = look_fn()
    shape.material = mat
    shape.color = color
    if label is not None:
        shape.label = label
    return shape
