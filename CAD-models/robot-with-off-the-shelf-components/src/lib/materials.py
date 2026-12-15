"""Consistent material & finish palette for Forge-H1.

Each fabrication process has an immediately recognizable material & visual finish:
  - CNC plasma-cut 3 mm A36 steel : dark gunmetal powder coat (#343A42)
  - CNC plasma-cut 6 mm 6061 Al   : satin bead-blasted aluminum (#BFC7CE)
  - Off-the-shelf T-slot extrusion: bright clear-anodized 6063-T5 (#D8DFE6)
  - Off-the-shelf carbon tubes    : matte woven CFRP charcoal (#1C1F24)
  - CNC-machined 6061 tube lugs   : aerospace cobalt anodized Al (#3B6B9B)
  - 3D-printed PETG-CF arm lugs   : industrial matte signal-copper (#C85E28)
  - QDD actuator stators / hubs   : dark graphite stator (#272B30) + silver output (#DCE2E8)
"""

from __future__ import annotations


def apply_plasma_steel(part):
    """3 mm CNC plasma-cut A36 mild steel with satin dark gunmetal powder coat."""
    from bd_materials import metals
    from cad.build123d import materials

    part.material = materials.powder_coat("#343A42", finish="satin", substrate=metals.mild_steel())
    return part


def apply_plasma_aluminum(part):
    """6 mm CNC plasma-cut 6061-T6 aluminum plate, satin bead-blasted finish."""
    from bd_materials import metals
    from cad.build123d import materials

    part.material = materials.bead_blasted(substrate=metals.aluminum())
    part.color = "#BFC7CE"
    return part


def apply_tslot_extrusion(part):
    """Off-the-shelf clear-anodized 6063-T5 T-slot aluminum extrusion."""
    from bd_materials import metals
    from cad.build123d import materials

    part.material = materials.anodized("#D8DFE6", substrate=metals.aluminum())
    return part


def apply_carbon_tube(part):
    """Off-the-shelf 3K roll-wrapped carbon fiber structural tube (CFRP)."""
    from bd_materials import plastics

    mat = plastics.cfrp()
    mat.pbr = mat.pbr.override(roughness=0.42, metalness=0.15)
    part.material = mat
    part.color = "#1C1F24"
    return part


def apply_cnc_lug(part):
    """CNC-machined 6061-T6 aluminum tube lug, cobalt-blue anodized."""
    from bd_materials import metals
    from bd_materials.processes import machined
    from cad.build123d import materials

    sub = metals.aluminum(process=machined())
    part.material = materials.anodized("#3B6B9B", substrate=sub)
    return part


def apply_printed_lug(part):
    """FDM 3D-printed PETG-CF / PA-CF tube lug in industrial matte copper-orange."""
    from bd_materials import plastics
    from bd_materials.processes import fdm

    mat = plastics.petg(process=fdm(layer_height_mm=0.2))
    mat.pbr = mat.pbr.override(roughness=0.58, metalness=0.04)
    part.material = mat
    part.color = "#C85E28"
    return part


def apply_actuator_stator(part):
    """QDD planetary BLDC actuator housing (hard-anodized dark graphite aluminum)."""
    from bd_materials import metals
    from cad.build123d import materials

    part.material = materials.anodized("#25292E", substrate=metals.aluminum())
    return part


def apply_actuator_output(part):
    """QDD planetary BLDC machined steel/aluminum output flange & idler hub."""
    from bd_materials import metals
    from cad.build123d import materials

    part.material = materials.brushed(substrate=metals.stainless())
    part.color = "#DCE2E8"
    return part


def apply_actuator_accent(part):
    """Copper/brass stator trim ring on QDD actuators."""
    from bd_materials import metals

    mat = metals.bronze()
    mat.pbr = mat.pbr.override(roughness=0.30, metalness=0.88)
    part.material = mat
    part.color = "#B8843B"
    return part


def apply_rubber(part):
    """Vulcanized anti-slip rubber sole tread / bumper pad."""
    from bd_materials import plastics

    mat = plastics.rubber()
    mat.pbr = mat.pbr.override(roughness=0.85, metalness=0.0)
    part.material = mat
    part.color = "#1A1C1E"
    return part


def apply_battery_pack(part):
    """48V Li-ion battery pack enclosure (dark slate anodized aluminum)."""
    from bd_materials import metals
    from cad.build123d import materials

    part.material = materials.powder_coat("#223240", finish="matte", substrate=metals.aluminum())
    return part


def apply_battery_band(part):
    """High-voltage warning accent band on battery pack."""
    from bd_materials import plastics

    mat = plastics.pc()
    mat.pbr = mat.pbr.override(roughness=0.35)
    part.material = mat
    part.color = "#E0A822"
    return part


def apply_electronics(part):
    """Compute / PDB aluminum heatsink enclosure."""
    from bd_materials import metals
    from cad.build123d import materials

    part.material = materials.anodized("#1F262E", substrate=metals.aluminum())
    return part


def apply_visor_glass(part):
    """Smoked polycarbonate sensor visor lens."""
    from bd_materials import plastics

    mat = plastics.pc()
    mat.pbr = mat.pbr.override(roughness=0.08, metalness=0.1, transmission=0.65, ior=1.58)
    part.material = mat
    part.color = "#2C3846"
    return part


def apply_led_strip(part):
    """Status LED strip (cool cyan emissive lens)."""
    from cad.build123d import materials

    part.material = materials.led_lens("#2AD4E8", diffused=True)
    return part


def apply_steel_hardware(part):
    """Black-oxide / stainless steel bolts, casters, and structural pins."""
    from bd_materials import metals
    from cad.build123d import materials

    part.material = materials.black_oxide(oiled=True, substrate=metals.alloy_steel())
    return part
