"""SYNAPSE-M1 3D 4-Layer Carrier PCB Assembly (86x62x1.6 mm, NC-1000 ASIC & I/O components)."""

from __future__ import annotations

import build123d as bd
from bd_materials import metals
from cad import model
from cad.build123d import materials

import spec


def _box_on_pcb(cx: float, cy: float, w: float, d: float, h: float, z0: float = spec.Z_PCB_TOP) -> bd.Solid:
    return bd.Box(w, d, h, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)).moved(bd.Pos(cx, cy, z0))


@model
def pcb_assembly() -> bd.Compound:
    """Detailed 3D PCBA matching pcb/synapse_m1.kicad_pcb footprint positions."""
    # 1. 4-Layer FR-4 Matte-Black Soldermask Substrate (86x62x1.6 mm, R=3.0 mm corners, 4x M3 holes)
    sk = bd.RectangleRounded(spec.PCB_W, spec.PCB_D, spec.PCB_CORNER_R)
    board = bd.extrude(bd.Face(sk.wire()), spec.PCB_T).moved(bd.Pos(0, 0, spec.Z_PCB_BOT))
    holes = [
        bd.Cylinder(1.6, spec.PCB_T + 0.4, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
        .moved(bd.Pos(hx, hy, spec.Z_PCB_BOT - 0.2))
        for hx, hy in spec.PCB_MOUNT_HOLES
    ]
    board = board - holes
    board.label = "pcb_substrate"
    board.material = materials.soldermask_matte_black()

    parts = [board]

    # 2. ENIG Gold Grounded Mounting Pad Rings + M3 Retaining Screws
    for idx, (hx, hy) in enumerate(spec.PCB_MOUNT_HOLES, 1):
        ring = (
            bd.Cylinder(2.8, 0.08, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
            - bd.Cylinder(1.62, 0.2, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
        ).moved(bd.Pos(hx, hy, spec.Z_PCB_TOP))
        ring.label = f"enig_ring_{idx}"
        ring.material = materials.enig()
        parts.append(ring)

        # M3 low-profile pan head screw seated on ENIG ring
        head = bd.Cylinder(2.4, 1.4, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)).moved(
            bd.Pos(hx, hy, spec.Z_PCB_TOP + 0.08)
        )
        head.label = f"pcb_screw_{idx}"
        head.material = metals.stainless()
        parts.append(head)

    # 3. U1: NC-1000 128-Core Neuromorphic ASIC (10x10x1.2 mm QFN-64-1EP)
    u1_body = _box_on_pcb(spec.U1_POS[0], spec.U1_POS[1], 10.0, 10.0, 1.05)
    u1_body.label = "nc1000_asic_pkg"
    u1_body.material = materials.mold_compound()
    u1_body.color = "#1f2329"
    parts.append(u1_body)

    # Brushed silicon/nickel integrated heat-spreader cap on top of NC-1000 (reaches Z = 9.80 mm)
    u1_ihs = _box_on_pcb(spec.U1_POS[0], spec.U1_POS[1], 8.2, 8.2, 0.15, z0=spec.Z_PCB_TOP + 1.05)
    u1_ihs.label = "nc1000_ihs_cap"
    u1_ihs.material = metals.stainless()
    u1_ihs.color = "#9aa4b2"
    parts.append(u1_ihs)

    # 4. Major Active ICs (U2, U3 Bucks, U4 LDO, U5 INA226, U6 QSPI Flash, U7 CP2102N, Y1 50MHz Osc)
    ic_specs = [
        ("u2_buck_3v3",    spec.U2_POS, (2.9, 1.6, 1.0), "#252930"),
        ("u3_buck_0v85",   spec.U3_POS, (2.9, 1.6, 1.0), "#252930"),
        ("u4_ldo_1v8",     spec.U4_POS, (2.9, 1.6, 1.1), "#252930"),
        ("u5_ina226",      spec.U5_POS, (4.0, 5.0, 1.4), "#22262d"),
        ("u6_qspi_flash",  spec.U6_POS, (5.0, 4.0, 1.5), "#22262d"),
        ("u7_cp2102n",     spec.U7_POS, (4.0, 7.5, 1.5), "#22262d"),
    ]
    for lbl, (cx, cy), (w, d, h), col in ic_specs:
        ic = _box_on_pcb(cx, cy, w, d, h)
        ic.label = lbl
        ic.material = materials.mold_compound()
        ic.color = col
        parts.append(ic)

    # Y1: Gold-lidded 50 MHz MEMS Oscillator
    y1 = _box_on_pcb(spec.Y1_POS[0], spec.Y1_POS[1], 3.2, 2.5, 0.9)
    y1.label = "y1_mems_osc_50mhz"
    y1.material = materials.enig()
    parts.append(y1)

    # Shielded Power Inductors L1 (1.0uH) & L2 (0.47uH) + Schottky Diodes D4, D5
    for lbl, kpos, size, col in [
        ("l1_inductor_3v3",  (25.2, 26.8), (3.4, 2.7, 2.0), "#383e47"),
        ("l2_inductor_0v85", (37.2, 13.5), (3.4, 2.7, 2.0), "#383e47"),
        ("d4_schottky_vbus", (17.5, 17.5), (4.4, 2.6, 2.1), "#1e2126"),
        ("d5_schottky_vaux", (13.0, 44.0), (4.4, 2.6, 2.1), "#1e2126"),
        ("r7_shunt_0r05",    (23.0, 35.5), (3.2, 1.6, 0.7), "#2c313a"),
    ]:
        cx, cy = spec.kicad_to_cad(*kpos)
        p = _box_on_pcb(cx, cy, *size)
        p.label = lbl
        p.material = materials.mold_compound()
        p.color = col
        parts.append(p)

    # 5. Ceramic Decoupling Capacitor Ring (tan MLCC blocks matching real PCB coordinates!)
    cap_kcoords = [
        ("c1", (13.5, 28.0), 2.0, 1.25, 1.2), ("c2", (30.5, 27.5), 2.0, 1.25, 1.2),
        ("c3", (25.5, 14.5), 2.0, 1.25, 1.2), ("c4", (42.5, 14.5), 2.0, 1.25, 1.2),
        ("c5", (14.5, 54.0), 1.6, 0.85, 0.8), ("c6", (25.5, 54.0), 1.6, 0.85, 0.8),
        ("c8", (37.5, 46.5), 1.6, 0.85, 0.8), ("c9", (12.5, 4.7),  1.6, 0.85, 0.8),
        ("c10", (12.5, 8.5), 1.6, 0.85, 0.8), ("c11", (35.2, 23.5), 1.6, 0.85, 0.8),
        ("c12", (44.4, 26.2), 0.85, 1.6, 0.8), ("c13", (52.5, 40.0), 1.6, 0.85, 0.8),
        ("c15", (61.8, 35.2), 0.85, 1.6, 0.8), ("c16", (57.0, 22.0), 1.6, 0.85, 0.8),
        ("c17", (49.0, 22.0), 1.6, 0.85, 0.8), ("c18", (57.2, 40.0), 1.6, 0.85, 0.8),
        ("c19", (44.2, 35.2), 1.25, 2.0, 1.2),
    ]
    for cname, kpos, cw, cd, ch in cap_kcoords:
        cx, cy = spec.kicad_to_cad(*kpos)
        cap = _box_on_pcb(cx, cy, cw, cd, ch)
        cap.label = f"cap_{cname}"
        cap.material = materials.ceramic("tan")
        parts.append(cap)

    # 6. External Edge Connectors (mechanically aligned to bezel cutouts!)
    # J1: Brushed Stainless USB-C Receptacle (West edge, mating lip projects to x = -43.2)
    j1_outer = _box_on_pcb(spec.J1_USBC_POS[0] - 0.6, spec.J1_USBC_POS[1], 8.6, 9.0, 3.2)
    j1_cavity = _box_on_pcb(spec.J1_USBC_POS[0] - 3.6, spec.J1_USBC_POS[1], 4.0, 7.6, 2.1, z0=spec.Z_PCB_TOP + 0.55)
    j1 = j1_outer - j1_cavity
    j1.label = "j1_usbc_receptacle"
    j1.material = metals.stainless()
    parts.append(j1)

    # J2: 5V Robotics Aux Power Shrouded Header (West edge)
    j2 = _box_on_pcb(spec.J2_AUX5V_POS[0] - 0.5, spec.J2_AUX5V_POS[1], 6.4, 6.2, 4.8)
    j2.label = "j2_aux_5v_header"
    j2.material = materials.connector_housing("#e5e7eb")
    parts.append(j2)

    # J3 & J4: Right-Angle Shrouded 8-pin DVS Camera & Robotics PWM Headers (East edge)
    for lbl, pos in (("j3_dvs_camera_hdr", spec.J3_DVS_POS), ("j4_robotics_pwm_hdr", spec.J4_PWM_POS)):
        hdr = _box_on_pcb(pos[0] + 1.0, pos[1], 6.6, 20.6, 5.0)
        hdr.label = lbl
        hdr.material = materials.connector_housing("#1c1f26")
        parts.append(hdr)

    # J5 & J6: Dual 6-pin AER Expansion Mesh Headers (North edge)
    for lbl, pos in (("j5_aer_mesh_a_hdr", spec.J5_AERA_POS), ("j6_aer_mesh_b_hdr", spec.J6_AERB_POS)):
        hdr = _box_on_pcb(pos[0], pos[1] + 0.8, 15.6, 6.4, 5.0)
        hdr.label = lbl
        hdr.material = materials.connector_housing("#1c1f26")
        parts.append(hdr)

    # J7: 6-pin JTAG/SWD Debug Header (South edge)
    j7 = _box_on_pcb(spec.J7_JTAG_POS[0], spec.J7_JTAG_POS[1] - 0.5, 15.2, 5.6, 4.2)
    j7.label = "j7_jtag_debug_hdr"
    j7.material = materials.connector_housing("#272c36")
    parts.append(j7)

    # 7. Status LEDs (PWR Emerald Green, SPK Electric Cyan, LRN Warm Amber)
    for lbl, (lx, ly), hex_col in spec.LED_POSITIONS:
        led = _box_on_pcb(lx, ly, 2.0, 1.25, 1.1)
        led.label = lbl
        led.material = materials.led_lens(hex_col, diffused=True)
        parts.append(led)

    return bd.Compound(children=parts, label="pcb_assembly")


if __name__ == "__main__":
    pcb_assembly()
