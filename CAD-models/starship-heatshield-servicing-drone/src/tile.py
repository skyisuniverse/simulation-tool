"""SpaceX Starship Hexagonal Silica Ceramic TPS Tile model.

Standard 240 mm flat-to-flat hexagonal heatshield tile with chamfered outer
reentry glaze surface, underside thermal-relief recess, and 3 spring-clip
mounting-pin receiver sockets on a 120 mm PCD.
"""

from __future__ import annotations

import math

import build123d as bd
from cad import model
from cad.build123d import mass

from lib.specs import (
    TILE_CHAMFER,
    TILE_FLAT,
    TILE_PIN_PCD,
    TILE_RADIUS,
    TILE_SOCKET_DEPTH,
    TILE_SOCKET_DIA,
    TILE_THICK,
    mat_ceramic_tile,
    mat_stainless,
)


def make_hex_tile_parts(prefix: str = "tps_tile") -> list[bd.Shape]:
    """Build a Starship hex tile lying flat in XY, bottom at Z=0, outer reentry
    glaze face at Z=+TILE_THICK, with flats aligned along ±Y (vertices at ±X).
    """
    # Regular hexagon with flat-to-flat = TILE_FLAT along Y (flat edges parallel to X)
    # RegularPolygon(radius=TILE_RADIUS, side_count=6) has vertices at 0, 60, 120... deg
    hex_face = bd.RegularPolygon(radius=TILE_RADIUS, side_count=6)
    body = bd.extrude(hex_face, TILE_THICK)

    # Outer reentry perimeter bevel (chamfer top hex edges)
    top_edges = body.edges().filter_by_position(bd.Axis.Z, TILE_THICK - 0.1, TILE_THICK + 0.1)
    body = body.chamfer(TILE_CHAMFER, None, top_edges)

    # Subtle bottom edge relief chamfer so tile slides smoothly over blanket & pins
    bot_edges = body.edges().filter_by_position(bd.Axis.Z, -0.1, 0.1)
    body = body.chamfer(1.2, None, bot_edges)

    # Underside central thermal/weight-relief pocket (shallow hex recess)
    relief_hex = bd.RegularPolygon(radius=TILE_RADIUS * 0.68, side_count=6)
    relief_cut = bd.extrude(relief_hex, 3.0)

    # Three rear pin-receiver sockets on Ø120 mm PCD (at 90°, 210°, 330°)
    pcd_r = TILE_PIN_PCD / 2.0
    socket_cuts = [relief_cut]
    retainer_clips = []
    for k in range(3):
        ang = math.radians(90.0 + 120.0 * k)
        sx = pcd_r * math.cos(ang)
        sy = pcd_r * math.sin(ang)
        # Main bore + conical lead-in chamfer for blind pin alignment
        bore = bd.Pos(sx, sy, 0) * bd.Cylinder(
            TILE_SOCKET_DIA / 2.0,
            TILE_SOCKET_DEPTH,
            align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
        )
        lead_in = bd.Pos(sx, sy, 0) * bd.Cone(
            TILE_SOCKET_DIA / 2.0 + 2.5,
            TILE_SOCKET_DIA / 2.0,
            3.5,
            align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
        )
        socket_cuts.extend([bore, lead_in])

        # Stainless-steel spring-clip retaining collar seated inside each socket
        clip_outer = bd.Cylinder(
            TILE_SOCKET_DIA / 2.0 - 0.3,
            3.2,
            align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
        )
        clip_inner = bd.Cylinder(
            5.5,
            3.2,
            align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
        )
        # Split spring slot in retaining collar
        slot = bd.Pos(0, 6.0, 0) * bd.Box(
            2.4,
            12.0,
            3.4,
            align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
        )
        clip = bd.Pos(sx, sy, 3.6) * (clip_outer - clip_inner - slot)
        clip.material = mat_stainless()
        clip.color = "#b8c0c8"
        clip.label = f"{prefix}_clip_{k + 1}"
        retainer_clips.append(clip)

    body = body - socket_cuts
    body.material = mat_ceramic_tile()
    body.color = "#1f2226"
    body.label = f"{prefix}_ceramic"
    mass(body, 1250.0)  # realistic low-density silica ceramic TPS tile (~1.25 kg)

    return [body, *retainer_clips]


@model
def starship_hex_tile():
    """Single SpaceX Starship hexagonal ceramic heatshield tile."""
    parts = make_hex_tile_parts("tps_tile")
    asm = bd.Compound(children=parts, label="starship_hex_tile")
    bb = asm.bounding_box()
    assert abs(bb.size.Y - TILE_FLAT) < 0.5, f"Expected flat-to-flat {TILE_FLAT}, got {bb.size.Y}"
    assert abs(bb.size.Z - TILE_THICK) < 0.2, f"Expected thickness {TILE_THICK}, got {bb.size.Z}"
    return asm


if __name__ == "__main__":
    starship_hex_tile()
