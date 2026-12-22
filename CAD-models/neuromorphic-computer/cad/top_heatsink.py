"""SYNAPSE-M1 CNC-Machined Finned Anodized Aluminum Top Heatsink Unibody Lid."""

from __future__ import annotations

import build123d as bd
from bd_materials import metals
from cad import model
from cad.build123d import materials

import spec


def _rounded_rect_prism(w: float, d: float, h: float, r: float, z0: float) -> bd.Solid:
    sk = bd.RectangleRounded(w, d, r)
    return bd.extrude(bd.Face(sk.wire()), h).moved(bd.Pos(0, 0, z0))


@model
def top_heatsink() -> bd.Compound:
    """Finned anodized aluminum heatsink lid (15 longitudinal fins, chamfered body, copper badge & fasteners)."""
    # 1. Main Conduction Base + Lower Rim Skirt (Z = 14.6 to Z = 19.0)
    base_h = spec.Z_LID_DECK_TOP - spec.Z_LID_BOT  # 4.4 mm
    outer = _rounded_rect_prism(spec.CASE_W, spec.CASE_D, base_h, spec.CASE_CORNER_R, spec.Z_LID_BOT)

    # Carve inner thermal pocket up to Z_LID_DECK_BOT (16.0 mm) leaving 2.6 mm perimeter rim skirt
    inner_w = spec.CASE_W - 2.0 * spec.WALL_T
    inner_d = spec.CASE_D - 2.0 * spec.WALL_T
    pocket = _rounded_rect_prism(
        inner_w, inner_d, spec.Z_LID_DECK_BOT - spec.Z_LID_BOT,
        max(1.5, spec.CASE_CORNER_R - spec.WALL_T), spec.Z_LID_BOT
    )
    lid = outer - pocket

    # 2. 15 Longitudinal CNC Cooling Fins (Z = 19.0 to Z = 26.0 mm, sculpted along X!)
    # Fins run along the X axis (length 82 mm), spaced across Y at 4.2 mm pitch (15 fins span 58.8 mm)
    fin_h = spec.Z_FINS_TOP - spec.Z_LID_DECK_TOP  # 7.0 mm
    fin_len = spec.CASE_W - 14.0  # 82.0 mm (cleanly clears the 4 corner fastener lands!)
    fin_thick = 1.6
    fin_pitch = 4.2
    fins = []
    for i in range(15):
        fy = (i - 7) * fin_pitch  # -29.4 .. +29.4 mm
        fin = bd.Box(
            fin_len, fin_thick, fin_h,
            align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
        ).moved(bd.Pos(0, fy, spec.Z_LID_DECK_TOP))
        fins.append(fin)
    # Add solid CNC center badge island between fins so copper nameplate seats cleanly with zero gaps!
    badge_island = bd.Box(
        36.4, 16.4, fin_h,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    ).moved(bd.Pos(0, 0, spec.Z_LID_DECK_TOP))
    lid = lid + fins + badge_island

    # Milled badge pocket inside the solid aluminum center island (Z = 24.5..26.5)
    badge_pocket = bd.Box(
        34.0, 14.0, 2.2,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    ).moved(bd.Pos(0, 0, spec.Z_FINS_TOP - 1.5))

    # 4x Corner M2.5 Counterbored Fastener Holes (matching bottom tray corner pillars!)
    screw_cuts = []
    for sx, sy in spec.CASE_SCREW_HOLES:
        screw_cuts.append(
            bd.Cylinder(1.35, base_h + 1.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
            .moved(bd.Pos(sx, sy, spec.Z_LID_BOT - 0.5))
        )
        screw_cuts.append(
            bd.Cylinder(2.45, 3.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
            .moved(bd.Pos(sx, sy, spec.Z_LID_DECK_TOP - 1.5))
        )

    lid = lid - [badge_pocket, *screw_cuts]

    lid.label = "heatsink_lid_body"
    lid.material = materials.anodized("#363f4d")

    # 3. Recessed Brushed Copper Top Badge Plate (seated flush inside milled CNC island!)
    badge = bd.Box(
        33.6, 13.6, 1.3,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    ).moved(bd.Pos(0, 0, spec.Z_FINS_TOP - 1.5))
    badge.label = "copper_top_badge"
    badge.material = metals.copper()

    # 4. 4x M2.5 Black-Oxide Socket-Head Cap Fasteners seated in corner counterbores
    fasteners = []
    for idx, (sx, sy) in enumerate(spec.CASE_SCREW_HOLES, 1):
        head = bd.Cylinder(2.25, 1.4, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)).moved(
            bd.Pos(sx, sy, spec.Z_LID_DECK_TOP - 1.5)
        )
        hex_sk = bd.RegularPolygon(1.05, 6)
        hex_cut = bd.extrude(bd.Face(hex_sk.wire()), 0.85).moved(bd.Pos(sx, sy, spec.Z_LID_DECK_TOP - 0.85))
        screw = head - hex_cut
        screw.label = f"lid_screw_{idx}"
        screw.material = materials.black_oxide()
        fasteners.append(screw)

    return bd.Compound(children=[lid, badge, *fasteners], label="top_heatsink")


if __name__ == "__main__":
    top_heatsink()
