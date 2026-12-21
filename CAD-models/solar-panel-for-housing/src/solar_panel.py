"""Complete 440 W Residential Rooftop Solar Panel (108 Half-Cut M10 Monocrystalline).

Models:
- solar_panel: As-built 1722 x 1134 x 30 mm residential PV module (with GLB explode animation).
- solar_panel_exploded: Layer-by-layer exploded view revealing all internal laminate and frame components.
"""

import build123d as bd
from cad import model
from cad.build123d import animation

import spec
from electrical import electrical_assembly
from frame import frame_assembly, perimeter_gasket
from laminate import backsheet, busbar_ribbons, laminate_assembly, nameplate, pv_cells, tempered_glass


@model
def solar_panel():
    """Complete 440 W residential solar panel (1722 x 1134 x 30 mm), sun-facing +Z up."""
    frame = frame_assembly().shape
    gasket = perimeter_gasket().shape
    lam = laminate_assembly().shape
    elec = electrical_assembly().shape

    assy = bd.Compound(
        children=[frame, gasket, lam, elec],
        label="solar_panel",
    )

    bb = assy.bounding_box()
    assert abs(bb.size.X - spec.MODULE_LENGTH) < 1e-3, bb.size
    assert abs(bb.size.Y - spec.MODULE_WIDTH) < 1e-3, bb.size
    assert abs(bb.size.Z - spec.FRAME_HEIGHT) < 1e-3, bb.size

    # Showcase explode animation baked into GLB exports
    show = animation(assy, "explode_layers", duration=4.0)
    show.translation("laminate_assembly/tempered_glass", by=(0, 0, 260), start=0.3, end=2.0)
    show.translation("laminate_assembly/busbar_ribbons", by=(0, 0, 175), start=0.3, end=2.0)
    show.translation("laminate_assembly/pv_cells", by=(0, 0, 105), start=0.3, end=2.0)
    show.translation("perimeter_gasket", by=(0, 0, 45), start=0.3, end=2.0)
    show.translation("laminate_assembly/backsheet", by=(0, 0, -55), start=0.3, end=2.0)
    show.translation("laminate_assembly/nameplate", by=(0, 0, -70), start=0.3, end=2.0)
    show.translation("electrical_assembly", by=(0, 0, -145), start=0.3, end=2.0)
    return assy


@model
def solar_panel_exploded():
    """Exploded layer-by-layer view showing every internal structural and photovoltaic layer."""
    frame = frame_assembly().shape
    gasket = bd.Pos(0, 0, 65) * perimeter_gasket().shape
    glass = bd.Pos(0, 0, 330) * tempered_glass().shape
    ribbons = bd.Pos(0, 0, 235) * busbar_ribbons().shape
    cells = bd.Pos(0, 0, 150) * pv_cells().shape
    back = bd.Pos(0, 0, -95) * backsheet().shape
    plate = bd.Pos(0, 0, -125) * nameplate().shape
    elec = bd.Pos(0, 0, -245) * electrical_assembly().shape

    gasket.label = "perimeter_gasket"
    glass.label = "tempered_glass"
    ribbons.label = "busbar_ribbons"
    cells.label = "pv_cells"
    back.label = "backsheet"
    plate.label = "nameplate"
    elec.label = "electrical_assembly"

    return bd.Compound(
        children=[glass, ribbons, cells, gasket, frame, back, plate, elec],
        label="solar_panel_exploded",
    )


if __name__ == "__main__":
    solar_panel()
    solar_panel_exploded()
