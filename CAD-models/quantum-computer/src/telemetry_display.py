"""Tilting front OLED telemetry & qubit-coherence display module.

Built flush in its closed (0 deg) position inside the upper front plinth recess:
- X in [-64, +64], Z in [83.5, 112.0], Y in [-119.5, -113.0]
- Hinges along its top horizontal edge at DISP_HINGE_POS so bottom tilts outward
  up to 28 degrees, angling the telemetry display ergonomically upward.
"""

import build123d as bd
from bd_materials import glass, metals
from cad import model
from cad.build123d import materials

import spec


@model
def telemetry_display():
    w = spec.DISP_W  # 128.0
    h = spec.DISP_H  # 28.5
    t = spec.DISP_T  # 6.5
    y_front = spec.DISP_Y_FRONT  # -119.5
    y_mid = y_front + t / 2.0  # -116.25
    z_mid = spec.DISP_Z0 + h / 2.0  # 97.75

    # 1. CNC brushed titanium outer frame bezel
    bezel = bd.Pos(0, y_mid, z_mid) * bd.Box(w, t, h)
    front_edges = bezel.edges().filter_by_position(bd.Axis.Y, y_front - 0.1, y_front + 0.1)
    bezel = bezel.chamfer(1.0, None, front_edges)

    # Recessed screen pocket (leaving a crisp 3.5 mm titanium border)
    pocket = bd.Pos(0, y_front + 1.2, z_mid) * bd.Box(w - 7.0, 2.8, h - 7.0)
    bezel = bezel - pocket
    bezel.label = "display_bezel"
    bezel.material = materials.brushed(substrate=metals.titanium())

    # 2. Deep obsidian OLED emitter substrate seated at back of pocket (Y = -117.1 .. -117.6)
    backing = bd.Pos(0, y_front + 2.25, z_mid) * bd.Box(w - 7.6, 0.5, h - 7.6)
    backing.label = "oled_substrate"
    backing.material = materials.anodized(spec.COL_OLED_GLASS)

    # 3. Luminous cyan & gold qubit telemetry readouts (seated on OLED substrate, behind cover glass)
    glow_parts = []
    # Left Bloch-sphere ring icon
    bloch_ring = bd.Pos(-44.0, y_front + 1.85, z_mid) * bd.Rot(90, 0, 0) * (
        bd.Cylinder(6.8, 0.3, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
        - bd.Cylinder(5.4, 0.3, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    )
    bloch_core = bd.Pos(-44.0, y_front + 1.85, z_mid) * bd.Rot(90, 0, 0) * bd.Cylinder(
        2.0, 0.3, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    bloch = bloch_ring + bloch_core
    bloch.label = "oled_bloch_indicator"
    bloch.material = materials.led_lens("cyan")
    bloch.material.pbr = bloch.material.pbr.override(emissive=spec.COL_CYAN_GLOW, emissive_intensity=1.4)
    glow_parts.append(bloch)

    # Center 8-bar qubit coherence telemetry graph
    bar_heights = (9.0, 13.5, 11.0, 15.0, 14.0, 12.5, 15.5, 10.5)
    bars = []
    for i, bh in enumerate(bar_heights):
        bx = -22.0 + i * 6.0
        bar = bd.Pos(bx, y_front + 1.7, z_mid - 7.5 + bh / 2.0) * bd.Box(3.4, 0.3, bh)
        bars.append(bar)
    graph = bars[0]
    for b in bars[1:]:
        graph = graph + b
    graph.label = "oled_coherence_bars"
    graph.material = materials.led_lens("cyan")
    graph.material.pbr = graph.material.pbr.override(emissive=spec.COL_CYAN_GLOW, emissive_intensity=1.3)
    glow_parts.append(graph)

    # Right 15 mK cryo-temperature gold pill readout
    temp_pill = bd.Pos(41.0, y_front + 1.7, z_mid + 3.0) * bd.Box(24.0, 0.3, 4.2)
    temp_sub = bd.Pos(41.0, y_front + 1.7, z_mid - 3.5) * bd.Box(16.0, 0.3, 2.4)
    temp = temp_pill + temp_sub
    temp.label = "oled_temp_readout"
    temp.material = metals.gold()
    temp.color = spec.COL_QPU_GOLD
    glow_parts.append(temp)

    # 4. Protective optical cover glass (0.4 mm air gap in front of OLED elements!)
    cover = bd.Pos(0, y_front + 0.65, z_mid) * bd.Box(w - 7.4, 0.9, h - 7.4)
    cover.label = "oled_cover_glass"
    cover.material = glass.borosilicate()
    cover.material.pbr = cover.material.pbr.override(transmission=1.0, roughness=0.05)
    cover.color = "#A8C0D0"

    asm = bd.Compound(children=[bezel, backing, cover] + glow_parts, label="telemetry_display")
    bb = asm.bounding_box()
    assert abs(bb.size.X - spec.DISP_W) < 0.1, bb
    assert abs(bb.size.Z - spec.DISP_H) < 0.1, bb
    return asm


if __name__ == "__main__":
    telemetry_display()
