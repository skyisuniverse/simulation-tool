"""SYNAPSE-M1 Complete Edge Neuromorphic Computer 3D Assembly & Exploded Showcase.

Composes all five parametric sub-assemblies:
  1. bottom_shell   — CNC 6061-T6 anodized aluminum lower tray + rubber feet
  2. pcb_assembly   — 4-layer 86x62 mm carrier board with NC-1000 ASIC & I/O
  3. thermal_stack  — C110 copper thermal spreader + upper/lower silicone TIM pads
  4. io_bezels      — Smoked polycarbonate status lightpipe bar & copper trim
  5. top_heatsink   — 15-fin anodized aluminum heatsink lid + copper badge + fasteners

Includes a 6-second exploded showcase GLB animation showing the full internal stack.
"""

from __future__ import annotations

import build123d as bd
from cad import model
from cad.build123d import animation

from bottom_shell import bottom_shell
from io_bezels import io_bezels
from pcb_assembly import pcb_assembly
from thermal_stack import thermal_stack
from top_heatsink import top_heatsink


@model
def synapse_m1() -> bd.Compound:
    """Complete SYNAPSE-M1 Edge Neuromorphic Computer assembly."""
    asm = bd.Compound(
        children=[
            bottom_shell().shape,
            pcb_assembly().shape,
            thermal_stack().shape,
            io_bezels().shape,
            top_heatsink().shape,
        ],
        label="synapse_m1",
    )

    # Smooth exploded showcase animation (baked into exported GLB)
    show = animation(asm, "explode_showcase", duration=6.0)
    # Phase 1 (0.5s -> 2.5s): Explode vertical stack & slide front lightpipe forward
    show.translation("top_heatsink", by=(0, 0, 42.0), start=0.5, end=2.3)
    show.translation("thermal_stack", by=(0, 0, 24.0), start=0.7, end=2.3)
    show.translation("pcb_assembly", by=(0, 0, 10.0), start=0.9, end=2.3)
    show.translation("io_bezels", by=(0, -14.0, 0.0), start=0.8, end=2.2)
    # Phase 2 (3.7s -> 5.5s): Reassemble back to exact zero-clearance closed state
    show.translation("top_heatsink", by=(0, 0, -42.0), start=3.7, end=5.5)
    show.translation("thermal_stack", by=(0, 0, -24.0), start=3.7, end=5.3)
    show.translation("pcb_assembly", by=(0, 0, -10.0), start=3.7, end=5.1)
    show.translation("io_bezels", by=(0, 14.0, 0.0), start=3.8, end=5.2)

    return asm


if __name__ == "__main__":
    synapse_m1()
