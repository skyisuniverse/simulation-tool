"""Authentic SpaceX Starbase / TII Scheuerle SPMT materials and PBR finishes.

All material factories are called inside @model bodies (never at module import time)
so the CAD kernel stays lazy.
"""


def scheuerle_red():
    """TII Scheuerle Signal Red (RAL 3020) heavy industrial coated steel."""
    from bd_materials import metals
    from cad.build123d import materials

    return materials.powder_coat("#c82821", finish="satin", substrate=metals.mild_steel())


def scheuerle_dark_grey():
    """Anthracite Grey (RAL 7016) structural steel for chassis spines, bogies, and cross-beams."""
    from bd_materials import metals
    from cad.build123d import materials

    return materials.powder_coat("#343a42", finish="satin", substrate=metals.mild_steel())


def spacex_stand_grey():
    """SpaceX Starbase matte industrial steel grey for the Booster/Ship Transport Stand."""
    from bd_materials import metals
    from cad.build123d import materials

    return materials.powder_coat("#424952", finish="matte", substrate=metals.mild_steel())


def spacex_ship_adapter_white():
    """SpaceX industrial off-white / light grey steel coating for the removable Ship Adapter."""
    from bd_materials import metals
    from cad.build123d import materials

    return materials.powder_coat("#d6dce2", finish="satin", substrate=metals.mild_steel())


def safety_yellow():
    """OSHA Safety Yellow (RAL 1003) for handrails, stairs, outrigger pads, and hold-down clamp arms."""
    from bd_materials import metals
    from cad.build123d import materials

    return materials.powder_coat("#eab308", finish="satin", substrate=metals.mild_steel())


def dark_charcoal_steel():
    """Heavy dark gunmetal steel for counterweight ballast slabs, coupling pins, and radiators."""
    from bd_materials import metals
    from cad.build123d import materials

    return materials.powder_coat("#252a30", finish="matte", substrate=metals.mild_steel())


def chrome_rod():
    """Hard-chrome plated hydraulic piston rod steel."""
    from bd_materials import metals

    mat = metals.alloy_steel()
    mat.pbr = mat.pbr.override(metalness=0.95, roughness=0.12)
    return mat


def galvanized_steel():
    """Galvanized/zinc-plated steel for wheel rims, catwalk grating, and hydraulic fittings."""
    from bd_materials import metals
    from cad.build123d import materials

    return materials.zinc_plated(passivation="clear", substrate=metals.mild_steel())


def stainless_hardware():
    """Brushed 304 stainless steel for GN2 cylinders, exhaust stacks, and clamp pins."""
    from bd_materials import metals
    from cad.build123d import materials

    return materials.brushed(substrate=metals.stainless())


def tire_rubber():
    """Heavy-duty polyfill solid-core industrial radial tire rubber."""
    from bd_materials import plastics

    mat = plastics.rubber()
    mat.pbr = mat.pbr.override(roughness=0.88)
    return mat


def bolster_hardwood():
    """Heavy crane/SPMT hardwood load-distribution bolster timbers (Azobe / Ekki oak)."""
    from bd_materials import wood

    mat = wood.oak()
    mat.pbr = mat.pbr.override(roughness=0.78)
    return mat


def amber_beacon():
    """Amber safety strobe beacon / side marker lens."""
    from cad.build123d import materials

    return materials.led_lens("amber", diffused=True)


def control_screen_dark():
    """PPU operator control cabinet display / dark enclosure accent."""
    from bd_materials import plastics

    mat = plastics.abs_()
    mat.pbr = mat.pbr.override(roughness=0.25)
    return mat


def tps_pad_neoprene():
    """High-durometer blue-grey neoprene cushion pads for Starship aft-skirt clamps."""
    from bd_materials import plastics

    mat = plastics.tpu()
    mat.pbr = mat.pbr.override(roughness=0.75)
    return mat
