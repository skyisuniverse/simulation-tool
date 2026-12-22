"""Slide-out RFSoC / AWG Classical Quantum Control Blade Drawer.

Built in its closed (position = 0) world coordinates inside the base plinth front bay:
- Faceplate flush at Y = -120.0 mm, X in [-73, +73], Z in [29, 73]
- Slides forward along -Y up to 95 mm via LinearJoint in the root assembly.
"""

import build123d as bd
from bd_materials import metals
from cad import model
from cad.build123d import materials

import spec


def _build_faceplate():
    w = spec.DRAWER_FACE_W  # 146.0
    h = spec.DRAWER_FACE_H  # 44.0
    t = spec.DRAWER_FACE_T  # 8.0
    y0 = spec.DRAWER_FACE_Y0  # -120.0
    zc = spec.DRAWER_Z_CENTER  # 51.0

    face = bd.Pos(0, y0 + t / 2.0, zc) * bd.Box(w, t, h)
    # Chamfer outer front edges
    front_edges = face.edges().filter_by_position(bd.Axis.Y, y0 - 0.1, y0 + 0.1)
    face = face.chamfer(1.2, None, front_edges)

    # Recessed central machined handle pocket
    pull_cut = bd.Pos(0, y0 + 2.5, zc) * bd.Box(68.0, 5.5, 13.0)
    face = face - pull_cut
    face.label = "drawer_faceplate"
    face.material = materials.anodized(spec.COL_CHASSIS_DARK)

    # Brushed titanium finger pull bar across the recessed pocket
    pull_bar = bd.Pos(0, y0 + 1.4, zc + 3.0) * bd.Box(66.0, 2.2, 4.2)
    pull_bar.label = "drawer_pull_bar"
    pull_bar.material = materials.brushed(substrate=metals.titanium())

    # Left & right knurled brass thumbscrew latches
    knobs = []
    for side, kx in (("left", -58.0), ("right", 58.0)):
        knob = (
            bd.Pos(kx, y0, zc)
            * bd.Rot(90, 0, 0)
            * bd.Cylinder(5.2, 3.5, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
        )
        knob = knob.chamfer(0.6, None, knob.edges().filter_by(bd.GeomType.CIRCLE).sort_by(bd.Axis.Y)[0:1])
        knob.label = f"drawer_thumbscrew_{side}"
        knob.material = metals.brass()
        knob.color = spec.COL_BRASS
        knobs.append(knob)

    # Subtle cyan activity indicator strip on top-left of faceplate (sits proud by 0.4 mm, no overlap)
    led = bd.Pos(-58.0, y0 - 0.3, zc + 14.5) * bd.Box(12.0, 0.6, 2.0)
    led.label = "drawer_status_led"
    led.material = materials.led_lens("cyan")
    led.material.pbr = led.material.pbr.override(emissive=spec.COL_CYAN_GLOW, emissive_intensity=1.2)

    return bd.Compound(children=[face, pull_bar, led] + knobs, label="drawer_front")


def _build_tray_and_rails():
    y_front = spec.DRAWER_FACE_Y0 + spec.DRAWER_FACE_T  # -112.0
    y_back = -4.0
    tray_len = y_back - y_front  # 108.0
    y_mid = (y_front + y_back) / 2.0  # -58.0

    # Bottom sled plate (Z = 30.5 .. 34.0)
    base = bd.Pos(0, y_mid, 30.5) * bd.Box(
        136.0, tray_len, 3.5, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    # Left & right side tray walls (Z = 34.0 .. 52.0, X = +/-66.5)
    wall_l = bd.Pos(-66.5, y_mid, 34.0) * bd.Box(
        3.0, tray_len, 18.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    wall_r = bd.Pos(66.5, y_mid, 34.0) * bd.Box(
        3.0, tray_len, 18.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    # Rear bulkhead stop bracket with 8 circular pass-through cutouts for blind-mate SMA barrels
    back_lip = bd.Pos(0, y_back - 1.25, 34.0) * bd.Box(
        130.0, 2.5, 16.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    sma_holes = [
        bd.Pos(-49.0 + i * 14.0, y_back - 1.25, 41.5) * bd.Rot(90, 0, 0) * bd.Cylinder(3.1, 6.0)
        for i in range(8)
    ]
    back_lip = back_lip - sma_holes
    tray = base + wall_l + wall_r + back_lip
    tray.label = "drawer_tray"
    tray.material = materials.anodized(spec.COL_CHASSIS_MID)

    # Precision stainless linear guide rails on outer flanks (X = +/-70.0, width 3.0 -> max +/-71.5 < 74.0)
    rails = []
    for side, rx in (("left", -70.0), ("right", 70.0)):
        rail = bd.Pos(rx, y_mid, 38.0) * bd.Box(
            3.0, tray_len - 4.0, 10.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
        )
        rail.label = f"drawer_slide_rail_{side}"
        rail.material = metals.stainless()
        rails.append(rail)

    return bd.Compound(children=[tray] + rails, label="drawer_sled")


def _build_rfsoc_electronics():
    """Matte-black multi-layer RFSoC quantum pulse-synthesizer PCB & RF components."""
    parts = []
    pcb_z0 = 36.0
    pcb_t = 2.0
    pcb_z1 = pcb_z0 + pcb_t  # 38.0
    pcb_y_mid = -60.0

    # 4 Brass standoffs between tray (Z=34.0) and PCB (Z=36.0)
    for idx, (sx, sy) in enumerate(((-58, -104), (58, -104), (-58, -16), (58, -16)), start=1):
        post = bd.Pos(sx, sy, 34.0) * bd.Cylinder(
            2.8, 2.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
        )
        post.label = f"pcb_standoff_{idx}"
        post.material = metals.brass()
        parts.append(post)

    # Main matte-black RFSoC PCB (126 x 96 x 2.0 mm, Y in [-108, -12])
    pcb = bd.Pos(0, pcb_y_mid, pcb_z0) * bd.Box(
        126.0, 96.0, pcb_t, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    pcb.label = "rfsoc_pcb"
    pcb.material = materials.soldermask_matte_black()
    parts.append(pcb)

    # Gold ENIG coplanar microwave bus strips routed cleanly between RFSoC (|X|<=18) and mixer cans (|X|>=31)
    for idx, bx in enumerate((-27.5, -23.0, 23.0, 27.5), start=1):
        bus = bd.Pos(bx, -58.0, pcb_z1) * bd.Box(
            2.0, 82.0, 0.25, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
        )
        bus.label = f"rf_bus_trace_{idx}"
        bus.material = materials.enig()
        parts.append(bus)

    # Central RFSoC Quantum AWG Processor Package (36 x 36 x 3.0 mm)
    rfsoc = bd.Pos(0, -64.0, pcb_z1) * bd.Box(
        36.0, 36.0, 3.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    rfsoc.label = "rfsoc_fpga_package"
    rfsoc.material = materials.mold_compound()
    parts.append(rfsoc)

    # Sculpted Copper Micro-Fin Heatsink atop RFSoC (Z = 41.0 .. 58.0)
    hs_base = bd.Pos(0, -64.0, pcb_z1 + 3.0) * bd.Box(
        34.0, 34.0, 3.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    hs = hs_base
    for i in range(9):
        fx = -14.4 + i * 3.6
        fin = bd.Pos(fx, -64.0, pcb_z1 + 6.0) * bd.Box(
            1.6, 34.0, 12.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
        )
        hs = hs + fin
    hs.label = "rfsoc_copper_heatsink"
    hs.material = metals.copper()
    hs.color = spec.COL_COPPER
    parts.append(hs)

    # 4 Shielded RF Up/Down-Converter Mixer EMI Cans (2 left, 2 right)
    can_locs = ((-42.0, -84.0), (-42.0, -40.0), (42.0, -84.0), (42.0, -40.0))
    for idx, (cx, cy) in enumerate(can_locs, start=1):
        can = bd.Pos(cx, cy, pcb_z1) * bd.Box(
            22.0, 26.0, 9.5, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
        )
        top_e = can.edges().filter_by_position(bd.Axis.Z, pcb_z1 + 9.4, pcb_z1 + 9.6)
        can = can.chamfer(0.8, None, top_e)
        can.label = f"rf_mixer_shield_{idx}"
        can.material = metals.stainless()
        parts.append(can)

    # Clock Synthesizer TCXO Gold Reference Can (front center)
    osc = bd.Pos(0, -96.0, pcb_z1) * bd.Box(
        20.0, 14.0, 7.5, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    osc.label = "rubidium_clock_ref"
    osc.material = metals.brass()
    osc.color = spec.COL_GOLD_PLATE
    parts.append(osc)

    # 8 Gold Blind-Mate SMA Microwave Edge Connectors along rear edge (Y = -12 .. -6.5)
    for i in range(8):
        sx = -49.0 + i * 14.0
        base_blk = bd.Pos(sx, -14.0, pcb_z1) * bd.Box(
            7.0, 6.0, 7.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
        )
        barrel = (
            bd.Pos(sx, -11.0, pcb_z1 + 3.5)
            * bd.Rot(-90, 0, 0)
            * bd.Cylinder(2.6, 5.5, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
        )
        sma = base_blk + barrel
        sma.label = f"sma_blindmate_{i + 1}"
        sma.material = metals.brass()
        sma.color = spec.COL_GOLD_PLATE
        parts.append(sma)

    return bd.Compound(children=parts, label="rfsoc_electronics")


@model
def control_drawer():
    front = _build_faceplate()
    sled = _build_tray_and_rails()
    electronics = _build_rfsoc_electronics()
    asm = bd.Compound(children=[front, sled, electronics], label="control_drawer")
    bb = asm.bounding_box()
    assert bb.size.X < spec.DRAWER_CAV_W, bb
    assert bb.size.Z < spec.DRAWER_CAV_H, bb
    return asm


if __name__ == "__main__":
    control_drawer()
