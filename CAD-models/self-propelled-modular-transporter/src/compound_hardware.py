"""Open-compound structural tie cross-beams, counterweight ballast stacks, and bolster mats."""

import build123d as bd
from cad import model

from lib import materials as mat
from lib import specs


@model
def open_compound_crossbeam():
    """Heavy welded box-girder spacer beam tying port & starboard SPMT trains together.

    Spans Y = -3,585 mm to +3,585 mm (flush between inner faces of the two SPMT decks),
    top flush at Z = 1,500 mm, bottom at Z = 1,020 mm.
    Includes bolted coupling end-plates, vertical web stiffeners, and central hydraulic/CAN cable tray.
    """
    span = specs.CROSSBEAM_SPAN_Y - 4.0  # 7,166 mm (2 mm installation clearance each side)
    wx = specs.CROSSBEAM_WIDTH_X         # 680 mm
    h = specs.CROSSBEAM_DEPTH            # 480 mm
    z0 = specs.CROSSBEAM_TOP_Z - h       # 1,020 mm

    parts = []

    # Main I/box girder (top flange, bottom flange, twin webs, bolted end plates)
    flange_t = 42.0
    web_t = 32.0
    end_t = 45.0
    inner_span = span - 2.0 * end_t

    top_fl = bd.Pos(0, 0, specs.CROSSBEAM_TOP_Z - flange_t) * bd.Box(
        wx, inner_span, flange_t, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    bot_fl = bd.Pos(0, 0, z0) * bd.Box(
        wx, inner_span, flange_t, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    web_h = h - 2.0 * flange_t
    web_F = bd.Pos(wx / 2.0 - 95.0, 0, z0 + flange_t) * bd.Box(
        web_t, inner_span, web_h, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    web_R = bd.Pos(-(wx / 2.0 - 95.0), 0, z0 + flange_t) * bd.Box(
        web_t, inner_span, web_h, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    # Bolted end coupling plates (wider in X to bolt cleanly into SPMT side rails)
    end_L = bd.Pos(0, span / 2.0 - end_t / 2.0, z0 - 20.0) * bd.Box(
        wx + 240.0, end_t, h + 20.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    end_R = bd.Pos(0, -(span / 2.0 - end_t / 2.0), z0 - 20.0) * bd.Box(
        wx + 240.0, end_t, h + 20.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )

    beam = top_fl + bot_fl + web_F + web_R + end_L + end_R
    # Add 7 external vertical stiffener gussets along both front and back faces
    for gy in (-2700.0, -1800.0, -900.0, 0.0, 900.0, 1800.0, 2700.0):
        stiff = bd.Pos(0, gy, z0 + flange_t) * bd.Box(
            wx - 20.0, 28.0, web_h, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
        )
        beam = beam + stiff

    beam.label = "spacer_girder"
    beam.material = mat.scheuerle_dark_grey()
    parts.append(beam)

    # Hydraulic & CAN-bus synchronization conduit tray mounted on front side of girder
    tray = bd.Pos(wx / 2.0 + 48.0, 0, z0 + 170.0) * bd.Box(
        92.0, inner_span - 240.0, 140.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    tray.label = "sync_umbilical_tray"
    tray.material = mat.safety_yellow()
    parts.append(tray)

    return bd.Compound(children=parts, label="open_compound_crossbeam")


@model
def counterweight_ballast_stack():
    """Modular 3-slab interlocking cast-steel counterweight ballast stack (~30 t).

    Centered at (0, 0) in XY, resting cleanly at Z = 0.0 mm (placed on deck at Z = 1,500 mm).
    """
    Lx = specs.BALLAST_LEN_X       # 2,100 mm
    Wy = specs.BALLAST_WIDTH_Y     # 2,100 mm
    sh = specs.BALLAST_SLAB_H      # 300 mm

    slabs = []
    for k in range(specs.BALLAST_SLAB_COUNT):
        z_base = k * (sh + 2.0)  # Crisp 2 mm visual seam between stacked cast steel slabs
        slab = bd.Pos(0, 0, z_base) * bd.Box(
            Lx, Wy, sh, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
        )
        # Cut dual forklift tine pockets through bottom of each slab
        pockets = [
            bd.Pos(0, sy * 540.0, z_base - 1.0)
            * bd.Box(Lx + 10.0, 260.0, 110.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
            for sy in (-1.0, 1.0)
        ]
        slab = slab - pockets
        slab.label = f"ballast_slab_{k + 1}"
        slab.material = mat.dark_charcoal_steel()
        slabs.append(slab)

    # 4 safety yellow corner stacking alignment posts / crane lifting hooks atop top slab
    z_top = (specs.BALLAST_SLAB_COUNT - 1) * (sh + 2.0) + sh
    hooks = []
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            lug = bd.Pos(sx * (Lx / 2.0 - 160.0), sy * (Wy / 2.0 - 160.0), z_top) * bd.Box(
                140.0, 50.0, 120.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
            )
            hole = (
                bd.Pos(sx * (Lx / 2.0 - 160.0), sy * (Wy / 2.0 - 160.0), z_top + 68.0)
                * bd.Rot(90, 0, 0)
                * bd.Cylinder(radius=30.0, height=70.0)
            )
            h_part = lug - hole
            h_part.material = mat.safety_yellow()
            hooks.append(h_part)
    slabs.append(bd.Compound(children=hooks, label="ballast_lifting_lugs"))

    return bd.Compound(children=slabs, label="counterweight_ballast_stack")


@model
def bolster_mat_beam():
    """Hardwood/elastomer load-spreading bolster beam seated between SPMT deck and stand skids.

    Centered at (0, 0), bottom at Z = 0, top at Z = 60 mm (placed at Z = 1,500 mm -> top at 1,560 mm).
    """
    beam = bd.Box(
        specs.STAND_BASE_LEN_X + 160.0,
        specs.STAND_BASE_SKID_WIDTH + 220.0,
        specs.BOLSTER_THICKNESS,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    beam.label = "bolster_mat"
    beam.material = mat.bolster_hardwood()
    beam.color = "#6b4c35"
    return beam


if __name__ == "__main__":
    open_compound_crossbeam()
    counterweight_ballast_stack()
    bolster_mat_beam()
