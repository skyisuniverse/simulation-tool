"""Standardized aerospace & structural material factories for Mechazilla Gen-2.

All functions return fresh native bd_materials / cad.build123d.materials objects and are
called inside model bodies so importing this module stays lightweight.
"""


def tower_steel():
    """Dark charcoal-slate painted structural steel (Tower 2 lattice & beams)."""
    from bd_materials import metals
    from cad.build123d import materials

    return materials.powder_coat("#3A4048", finish="satin", substrate=metals.mild_steel())


def dark_armor_steel():
    """Heavy dark gunmetal blast-resistant steel (OLM-B shields, blast cladding, BQD hood)."""
    from bd_materials import metals
    from cad.build123d import materials

    return materials.powder_coat("#262A30", finish="matte", substrate=metals.alloy_steel())


def arm_structural_steel():
    """Medium-dark aerospace graphite steel for Carriage, Chopsticks & SQD structure."""
    from bd_materials import metals
    from cad.build123d import materials

    return materials.powder_coat("#464D56", finish="satin", substrate=metals.alloy_steel())


def machined_rail_steel():
    """Bright machined stainless/alloy steel for vertical guide rails, pivot pins & catch tracks."""
    from bd_materials import metals

    mat = metals.stainless()
    mat.pbr = mat.pbr.override(roughness=0.24, metalness=0.92)
    return mat


def cryo_stainless():
    """Insulated/brushed bright stainless steel for cryogenic propellant risers & manifolds."""
    from bd_materials import metals
    from cad.build123d import materials

    return materials.brushed(substrate=metals.stainless())


def deluge_water_pipe():
    """Industrial marine-blue coated steel for high-pressure water deluge headers & diverter pipes."""
    from bd_materials import metals
    from cad.build123d import materials

    return materials.powder_coat("#2B5D82", finish="satin", substrate=metals.mild_steel())


def diverter_plate_steel():
    """Heat-weathered heavy stainless/steel for the water-cooled V-flame diverter & exhaust throat."""
    from bd_materials import metals

    mat = metals.stainless()
    mat.pbr = mat.pbr.override(roughness=0.42, metalness=0.82)
    return mat


def safety_yellow():
    """High-visibility safety yellow powder coat for handrails, bumper pads & catch saddles."""
    from bd_materials import metals
    from cad.build123d import materials

    return materials.powder_coat("#D9A11E", finish="satin", substrate=metals.mild_steel())


def actuator_housing():
    """Dark slate-blue industrial housing for electromechanical actuators & drawworks drives."""
    from bd_materials import metals
    from cad.build123d import materials

    return materials.powder_coat("#2C3B4D", finish="satin", substrate=metals.alloy_steel())


def aviation_beacon_red():
    """Red aviation obstruction beacon dome."""
    from cad.build123d import materials

    return materials.led_lens("red", diffused=False)


def pad_concrete():
    """Matte reinforced launch-pad concrete."""
    from bd_materials import resins

    mat = resins.ceramic()
    mat.pbr = mat.pbr.override(roughness=0.88, metalness=0.0)
    return mat


def apply_look(shape, mat, color=None):
    """Assign material and optional explicit sRGB colour after geometry construction."""
    shape.material = mat
    if color is not None:
        shape.color = color
    return shape
