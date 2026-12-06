"""Aerospace material definitions and PBR finishes for Raptor 3 Vacuum (RVac).

All functions create fresh FinishedMaterial instances inside model bodies so
build123d / bd_materials is kept lazy at module import time.
"""

from bd_materials import metals


def apply_material(part, material, color_hex: str):
    """Assign material first, then explicit sRGB hex color (per build123d rules)."""
    part.material = material
    part.color = color_hex
    return part


def mat_sx500_powerhead():
    """SpaceX SX500 nickel-base superalloy (monolithic AM powerhead & chamber jacket)."""
    m = metals.custom_metal(
        "SX500_Superalloy",
        density=8220.0,
        family="stainless",
        tensile_strength=1225.0,
        yield_strength=1025.0,
        modulus_of_elasticity=210.0,
        max_service_temp=920.0,
        melting_temperature=1350.0,
    )
    m.pbr = m.pbr.override(metalness=0.84, roughness=0.30, anisotropy=0.25)
    return m, "#C2C6CC"


def mat_sx500_dark():
    """Heat-cycled SX500 / Inconel alloy for hot-gas manifolds and preburner jackets."""
    m = metals.custom_metal(
        "SX500_HeatCycled",
        density=8220.0,
        family="stainless",
        tensile_strength=1225.0,
        yield_strength=1025.0,
        modulus_of_elasticity=210.0,
    )
    m.pbr = m.pbr.override(metalness=0.82, roughness=0.34, anisotropy=0.20)
    return m, "#9599A1"


def mat_nozzle_bell():
    """Regeneratively-cooled brazed Inconel 718 / 316L thin-wall vacuum nozzle bell."""
    m = metals.custom_metal(
        "Inconel718_RegenBell",
        density=8190.0,
        family="stainless",
        tensile_strength=1310.0,
        yield_strength=1100.0,
        modulus_of_elasticity=204.0,
    )
    m.pbr = m.pbr.override(metalness=0.86, roughness=0.27, anisotropy=0.45)
    return m, "#B2B8C2"


def mat_nozzle_hoop():
    """Darkened high-strength Inconel 718 stiffening hoops, manifolds & stringers."""
    m = metals.custom_metal(
        "Inconel718_Stiffener",
        density=8190.0,
        family="stainless",
        tensile_strength=1310.0,
        yield_strength=1100.0,
        modulus_of_elasticity=204.0,
    )
    m.pbr = m.pbr.override(metalness=0.80, roughness=0.36, anisotropy=0.25)
    return m, "#767E8A"


def mat_grcop42_copper():
    """GRCop-42 copper-chrome-niobium combustion chamber & throat inner liner."""
    m = metals.custom_metal(
        "GRCop42_CopperAlloy",
        density=8890.0,
        family="copper",
        tensile_strength=445.0,
        yield_strength=290.0,
        modulus_of_elasticity=125.0,
        thermal_conductivity=320.0,
    )
    m.pbr = m.pbr.override(metalness=0.88, roughness=0.25, anisotropy=0.30)
    return m, "#D4884C"


def mat_titanium_mount():
    """Ti-6Al-4V Grade 5 aerospace titanium for Starship fixed thrust mount & braces."""
    m = metals.titanium()
    m.pbr = m.pbr.override(metalness=0.80, roughness=0.36, anisotropy=0.20)
    return m, "#989C96"


def mat_cryo_stainless():
    """316L cryogenic stainless steel for main inlet ducts, bellows & flanges."""
    m = metals.stainless()
    m.pbr = m.pbr.override(metalness=0.90, roughness=0.20, anisotropy=0.35)
    return m, "#DCE1E7"


def mat_actuator_dark():
    """Hard-anodized / black-oxide armored valve actuators & aerospace fasteners."""
    m = metals.alloy_steel()
    m.pbr = m.pbr.override(metalness=0.58, roughness=0.42)
    return m, "#3A414C"


def mat_cryo_gold_seal():
    """Gold-plated metallic cryogenic seal rings & instrumentation collars."""
    m = metals.gold()
    m.pbr = m.pbr.override(metalness=0.92, roughness=0.22)
    return m, "#D8AE52"
