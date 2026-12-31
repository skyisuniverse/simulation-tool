"""Shared PBR material & color helpers (lazy-loaded inside model bodies).

Never create build123d/bd_materials objects at module import time so cad's
lazy worker loading stays fast.
"""


def _override(mat, **kwargs):
    mat.pbr = mat.pbr.override(**kwargs)
    return mat


def apply_material(shape, kind: str):
    """Apply a realistic bd_materials / cad.build123d.materials finish to a shape."""
    from bd_materials import glass, metals, plastics, resins
    from cad.build123d import materials

    if kind == "steel_304l":
        # Cold-rolled Starship 304L stainless steel: bright gleaming silver metallic
        m = metals.stainless()
        _override(m, metalness=0.65, roughness=0.26)
        shape.material = m
        shape.color = "#dfe5ec"
    elif kind == "steel_304l_coil":
        # Slightly brighter raw rolled 304L coil
        m = metals.stainless()
        _override(m, metalness=0.68, roughness=0.20)
        shape.material = m
        shape.color = "#e8edf3"
    elif kind == "weld_seam":
        # Subtle contrasting stainless weld bead
        m = metals.stainless()
        _override(m, metalness=0.58, roughness=0.38)
        shape.material = m
        shape.color = "#a5aeb8"
    elif kind == "tps_ceramic":
        # Hexagonal black silica thermal protection heatshield tiles
        m = resins.ceramic()
        _override(m, metalness=0.05, roughness=0.78)
        shape.material = m
        shape.color = "#1f2226"
    elif kind == "raptor_inconel":
        # Dark superalloy / copper-lined Raptor 3 turbopump & bell
        m = metals.alloy_steel()
        _override(m, metalness=0.85, roughness=0.32)
        shape.material = m
        shape.color = "#4b5159"
    elif kind == "raptor_copper":
        m = metals.copper()
        _override(m, metalness=0.90, roughness=0.28)
        shape.material = m
        shape.color = "#b8734b"
    elif kind == "grid_fin_steel":
        m = metals.alloy_steel()
        _override(m, metalness=0.78, roughness=0.45)
        shape.material = m
        shape.color = "#3b4046"
    elif kind == "robot_white":
        # Humanoid shell / clean-tech robotics white composite
        m = materials.powder_coat("#eef1f5", finish="satin")
        shape.material = m
        shape.color = "#eef1f5"
    elif kind == "robot_dark":
        # Humanoid joints / carbon actuators / visor frame
        m = plastics.cfrp()
        _override(m, metalness=0.15, roughness=0.38)
        shape.material = m
        shape.color = "#1c1f24"
    elif kind == "robot_visor":
        # Glossy obsidian head visor glass
        m = plastics.pc()
        _override(m, metalness=0.25, roughness=0.08)
        shape.material = m
        shape.color = "#0d1117"
    elif kind == "robot_orange":
        # Industrial 6-axis welding robot safety orange/amber
        m = materials.powder_coat("#e66a17", finish="gloss")
        shape.material = m
        shape.color = "#e66a17"
    elif kind == "robot_yellow":
        # Heavy gantry / crane / SPMT safety industrial yellow
        m = materials.powder_coat("#e6b31e", finish="satin")
        shape.material = m
        shape.color = "#e6b31e"
    elif kind == "robot_blue":
        # Automation gantry / CNC / SpaceX industrial accent blue
        m = materials.powder_coat("#1f5fa8", finish="satin")
        shape.material = m
        shape.color = "#1f5fa8"
    elif kind == "megapack_white":
        # Tesla Megapack 3 matte architectural white cabinet
        m = materials.powder_coat("#f0f2f5", finish="matte")
        shape.material = m
        shape.color = "#f0f2f5"
    elif kind == "megapack_trim":
        # Dark slate thermal louvers & transformer skid
        m = materials.powder_coat("#2c3138", finish="matte")
        shape.material = m
        shape.color = "#2c3138"
    elif kind == "megapack_red":
        # Tesla energy safety accent / emergency disconnect red
        m = materials.powder_coat("#c92a2a", finish="satin")
        shape.material = m
        shape.color = "#c92a2a"
    elif kind == "transformer_grey":
        m = materials.powder_coat("#6c757d", finish="matte")
        shape.material = m
        shape.color = "#6c757d"
    elif kind == "solar_pv":
        # Bifacial monocrystalline silicon PV deep navy-indigo glass
        m = glass.borosilicate()
        _override(m, metalness=0.20, roughness=0.12, transmission=0.0, opacity=1.0)
        shape.material = m
        shape.color = "#13294b"
    elif kind == "aluminum_frame":
        m = metals.aluminum()
        _override(m, metalness=0.85, roughness=0.30)
        shape.material = m
        shape.color = "#c5ccd4"
    elif kind == "structural_steel":
        # SpaceX Starfactory / Mega Bay dark structural truss steel
        m = materials.powder_coat("#343a40", finish="matte")
        shape.material = m
        shape.color = "#343a40"
    elif kind == "building_cladding":
        # Starfactory crisp architectural light-grey ribbed metal cladding
        m = materials.powder_coat("#dce1e7", finish="matte")
        shape.material = m
        shape.color = "#dce1e7"
    elif kind == "megabay_cladding":
        # Mega Bay matte gunmetal-silver architectural skin
        m = materials.powder_coat("#8c96a2", finish="matte")
        shape.material = m
        shape.color = "#8c96a2"
    elif kind == "architectural_glass":
        # Translucent curtain-wall glazing (with clean transmission)
        m = glass.soda_lime()
        _override(m, metalness=0.05, roughness=0.08, transmission=0.72, opacity=0.45)
        shape.material = m
        shape.color = "#8bb8d9"
    elif kind == "concrete_light":
        m = resins.ceramic()
        _override(m, metalness=0.0, roughness=0.92)
        shape.material = m
        shape.color = "#b8bec4"
    elif kind == "concrete_dark":
        # Heavy-duty reinforced SPMT roadway & test pad
        m = resins.ceramic()
        _override(m, metalness=0.0, roughness=0.90)
        shape.material = m
        shape.color = "#7c838a"
    elif kind == "factory_floor":
        # Epoxy-coated dark slate clean-factory floor
        m = resins.standard()
        _override(m, metalness=0.05, roughness=0.55)
        shape.material = m
        shape.color = "#545b63"
    elif kind == "safety_green":
        # Autonomous robot lane marking / status LED
        m = materials.powder_coat("#2b9348", finish="satin")
        shape.material = m
        shape.color = "#2b9348"
    elif kind == "status_cyan":
        # AI Cortex / laser tracker / robot active beacon
        m = resins.standard()
        _override(m, metalness=0.1, roughness=0.25, emissive=(0.0, 0.75, 0.95), emissive_intensity=1.2)
        shape.material = m
        shape.color = "#00c8ff"
    elif kind == "weld_arc":
        # Bright plasma/laser welding focal point indicator
        m = resins.standard()
        _override(m, metalness=0.0, roughness=0.15, emissive=(1.0, 0.78, 0.25), emissive_intensity=1.5)
        shape.material = m
        shape.color = "#ffcf4d"
    elif kind == "cryo_white":
        # Insulated white cryogenic LN2 / LOX tank shells
        m = materials.powder_coat("#f4f6f8", finish="satin")
        shape.material = m
        shape.color = "#f4f6f8"
    elif kind == "rubber_tire":
        m = plastics.rubber()
        _override(m, metalness=0.0, roughness=0.88)
        shape.material = m
        shape.color = "#212529"
    else:
        m = metals.mild_steel()
        shape.material = m
        shape.color = "#888888"

    return shape
