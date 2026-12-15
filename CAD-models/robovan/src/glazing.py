"""Aura-20 Flush Wraparound Panoramic Smoked-Sapphire Glazing & Overhead Skylight.

Sits cleanly behind the titanium exoskeleton ribs (inset 14..22 mm vs rib inner +11 mm)
and strictly above the lower hull / below the floating roof canopy, leaving real air gaps
so glass never mottles or overlaps adjacent framing.
"""

import build123d as bd
from cad import model
from cad.build123d import memo

from body import _beltline_mask, _door_opening_cutter, _master_shell
from spec import (
    apply_look,
    make_body_materials,
    master_body_solid,
    section_wire,
)


@memo
def _build_wraparound_greenhouse_glass():
    """Continuous 360-degree curved panoramic glazing (windshields + side pavilion), minus doorway."""
    # 8 mm thick laminated smoked sapphire glass at inset 14..22 mm
    glass_shell = _master_shell(inset_outer=14.0, inset_inner=22.0)

    # Strictly above lower hull (hull ends at beltline - 14) and strictly below roof canopy (2225)
    lower_cut = _beltline_mask(z_bottom=180.0, z_offset=-10.0)
    upper_cut = bd.Pos(0.0, 0.0, 2400.0) * bd.Box(7800.0, 2800.0, 356.0)  # Z >= 2222
    door_cut = _door_opening_cutter(z_min=850.0, z_max=2240.0)

    return glass_shell - [lower_cut, upper_cut, door_cut]


@memo
def _build_panoramic_skylight():
    """Flush curved overhead panoramic sapphire skylight nested inside the roof aperture."""
    # Roof cutout is section_wire(2150, 2060, 580, flat_x=1420).
    # Inset skylight edge by 6 mm around the aperture so zero overlap with roof canopy!
    sky_shell = _master_shell(inset_outer=4.0, inset_inner=14.0, z_top_offset=-4.0)
    sky_wire = section_wire(2250.0, 2052.0, 572.0, flat_x=1412.0, inset=0.0)
    sky_prism = bd.extrude(bd.Face(sky_wire), amount=350.0, dir=(0, 0, 1))
    return sky_shell & sky_prism


@memo
def _build_window_blackout_seals():
    """Minimal obsidian ceramic-frit perimeter mullions framing the skylight and doorway jambs."""
    # Recessed skylight inner perimeter ring (2 mm gap from roof and 2 mm from skylight glass)
    sky_shell = _master_shell(inset_outer=2.0, inset_inner=18.0, z_top_offset=-2.0)
    outer_w = section_wire(2250.0, 2058.0, 578.0, flat_x=1418.0, inset=0.0)
    inner_w = section_wire(2250.0, 2054.0, 574.0, flat_x=1414.0, inset=0.0)
    ring_prism = bd.extrude(bd.Face(outer_w), amount=350.0, dir=(0, 0, 1)) - bd.extrude(
        bd.Face(inner_w), amount=360.0, dir=(0, 0, 1)
    )
    return sky_shell & ring_prism


@model
def glazing():
    """Complete Aura-20 panoramic smoked-sapphire glazing and overhead skylight."""
    mats = make_body_materials()

    greenhouse = apply_look(
        _build_wraparound_greenhouse_glass(), mats, "glass", "panoramic_greenhouse_glass"
    )
    skylight = apply_look(
        _build_panoramic_skylight(), mats, "glass", "overhead_skylight_glass"
    )
    sky_seal = apply_look(
        _build_window_blackout_seals(), mats, "obsidian", "skylight_frit_seal"
    )

    return bd.Compound(
        children=[greenhouse, skylight, sky_seal],
        label="glazing",
    )


if __name__ == "__main__":
    glazing()
