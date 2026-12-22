"""SYNAPSE-M1 Front Status Lightpipe Bar & Brushed Copper Rim Accent Trim."""

from __future__ import annotations

import build123d as bd
from bd_materials import metals, plastics
from cad import model

import spec


@model
def io_bezels() -> bd.Compound:
    """Translucent polycarbonate status lightpipe bar aligned over PWR/SPK/LRN LEDs + copper accent."""
    # Smoked Polycarbonate Lightpipe Bar seated cleanly inside the South front bezel window
    # Window in bottom_shell is x in [7.7, 26.3] (width 18.6), Z in [9.2, 12.0] (height 2.8)
    # Give 0.2 mm assembly clearance on sides/height, flush with outer South wall (y = -36.0)
    lp_w = 18.0
    lp_d = 2.4
    lp_h = 2.3
    lp_cx = 17.0
    lp_cy = -spec.CASE_D / 2.0 + lp_d / 2.0 + 0.1  # -34.7 mm, inside wall [-36.0..-33.4] cleanly clear of LEDs at -26.5!
    lp_z0 = spec.Z_PCB_TOP + 0.8  # 9.4 mm (inside [9.2..12.0] window!)

    lightpipe = bd.Box(
        lp_w, lp_d, lp_h,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    ).moved(bd.Pos(lp_cx, lp_cy, lp_z0))
    lightpipe.label = "status_lightpipe_bar"
    lightpipe.material = plastics.pc()
    lightpipe.material.pbr = lightpipe.material.pbr.override(transmission=1.0, roughness=0.15)
    lightpipe.color = "#88c0d0"  # Smoked cyan-tinted clear polycarbonate

    # Signature Brushed Copper Front Edge Accent Pin on South-West bezel face (non-overlapping recessed strip)
    accent = bd.Box(
        10.0, 0.5, 1.4,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    ).moved(bd.Pos(-26.0, -spec.CASE_D / 2.0 - 0.25, spec.Z_FLOOR_TOP + 3.2))
    accent.label = "front_copper_accent"
    accent.material = metals.copper()

    return bd.Compound(children=[lightpipe, accent], label="io_bezels")


if __name__ == "__main__":
    io_bezels()
