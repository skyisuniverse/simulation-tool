"""Initialize the 4-layer 86x62 mm SYNAPSE-M1 PCB, import schematic netlist, and place all parts."""

from __future__ import annotations

import math
from copy import deepcopy
from pathlib import Path
from typing import Dict, Tuple

from cad import kicad_pcb
from kicode.board_types import Zone
from kicode.geometry import Angle, Vector2

PCB_DIR = Path(__file__).resolve().parent.parent
BOARD_PATH = PCB_DIR / "synapse_m1.kicad_pcb"
NETLIST_PATH = PCB_DIR / "exports" / "synapse_m1.net"

BOARD_W = 86.0
BOARD_H = 62.0
CORNER_R = 3.0

# Engineered floorplan (KiCad mm, Y-down): ref -> (x_mm, y_mm, rot_deg)
PLACEMENT: Dict[str, Tuple[float, float, float]] = {
    # 4x M3 Grounded Mounting Holes (locked to 3D enclosure standoffs)
    "H1": (4.5, 4.5, 0),
    "H2": (81.5, 4.5, 0),
    "H3": (4.5, 57.5, 0),
    "H4": (81.5, 57.5, 0),

    # West Edge Connectors (aligned to West bezel cutouts)
    "J1": (4.8, 22.0, 0),    # USB-C Receptacle (mating face West)
    "R1": (12.0, 19.2, 90),  # CC1 5.1k
    "R2": (12.0, 23.0, 90),  # CC2 5.1k
    "J2": (5.5, 44.0, 0),    # 5V Robotics Aux Power 1x2

    # Host USB-UART Bridge (North-West, right above J1 D+/D-)
    "U7": (18.5, 9.0, 0),    # CP2102N Bridge
    "C9": (12.5, 4.7, 180),  # +3V3 decap (supply pad facing U7.2!)
    "C10": (12.5, 8.5, 180), # +1V8 decap (supply pad facing U7.3!)

    # Power OR-ing, Shunt & Telemetry (West Interior)
    "D4": (17.5, 17.5, 0),   # SS34 from VBUS_5V
    "D5": (13.0, 44.0, 0),   # SS34 from VAUX_5V
    "R7": (23.0, 35.5, 0),   # 0.05R 1206 current shunt
    "U5": (23.0, 43.0, 0),   # INA226 Power Monitor
    "C7": (17.0, 49.5, 0),   # INA226 decap

    # +3V3 Synchronous Buck (U2)
    "U2": (19.0, 28.0, 0),
    "C1": (13.5, 28.0, 90),  # 10uF input cap
    "L1": (25.2, 26.8, 0),   # 1.0uH inductor
    "C2": (30.5, 27.5, 90),  # 22uF output cap
    "R3": (24.5, 31.0, 0),   # 100k FB top
    "R4": (28.5, 31.0, 0),   # 22.1k FB bot
    "R17": (29.5, 22.8, 0),  # 10k PG_3V3 pull-up

    # +0V85 VDD_CORE Synchronous Buck (U3, close to U1 West core pins)
    "U3": (31.0, 14.5, 0),
    "C3": (25.5, 14.5, 90),  # 10uF input cap
    "L2": (37.2, 13.5, 0),   # 0.47uH inductor
    "C4": (42.5, 14.5, 90),  # 22uF output cap
    "R5": (36.5, 17.8, 0),   # 41.2k FB top
    "R6": (40.5, 17.8, 0),   # 100k FB bot
    "R18": (32.5, 9.8, 0),   # 10k PG_CORE pull-up

    # +1V8 Low-Noise LDO (U4)
    "U4": (20.0, 54.0, 0),
    "C5": (14.5, 54.0, 90),  # 4.7uF input cap
    "C6": (25.5, 54.0, 90),  # 4.7uF output cap

    # Center: NC-1000 Neuromorphic ASIC (QFN-64-1EP, 10x10mm)
    "U1": (53.0, 31.0, 0),

    # Immediate Decoupling Ring around U1 (clear escape lane + <3.5mm from supply pins)
    "C12": (44.4, 26.2, 90), # +0V85 West (pins 1, 2, clear of y=29.25 CLK_IN lane!)
    "C19": (44.2, 35.2, 90), # +0V85 10uF bulk West (pin 16)
    "C13": (52.5, 40.0, 0),  # +0V85 South (pin 24)
    "C15": (61.8, 35.2, 90), # +0V85 East (pin 33)
    "C16": (57.0, 22.0, 0),  # +0V85 North (pin 49)
    "C17": (49.0, 22.0, 0),  # +1V8 North (pin 64)
    "C18": (57.2, 40.0, 0),  # +1V8 South (pin 31)

    # 50 MHz 1.8V MEMS Clock + Series Damping Resistor (aligned dead-straight with U1.5 CLK_IN at y=29.25!)
    "Y1": (35.2, 27.5, 0),
    "R16": (40.4, 29.25, 0), # 33R clock damping straight into U1.5
    "C11": (35.2, 23.5, 0),  # Y1 decap

    # Reset RC, Straps, I2C Pull-ups (R8/R9 at rot=180 keeps silkscreen refs cleanly below pads)
    "R8": (40.2, 31.8, 180), # 10k RESET_N pull-up
    "C14": (35.5, 31.8, 90), # 100nF RESET_N cap
    "R9": (40.2, 35.0, 180), # 10k BOOT_SEL pull-down
    "R10": (35.2, 36.2, 0),  # 4.7k I2C_SCL pull-up
    "R11": (35.2, 40.0, 0),  # 4.7k I2C_SDA pull-up
    "R15": (47.2, 18.2, 0),  # 10k TEST_EN pull-down (near U1 pin 63)

    # 16MB 1.8V QSPI Configuration & Synaptic Weight Flash (South-West of U1)
    "U6": (44.0, 46.5, 90),  # W25Q128JW SOIC-8 (pins North/South)
    "C8": (37.5, 46.5, 90),  # U6 decap

    # North Edge: Dual AER Mesh Expansion Ports (rot=270 aligns pin order with U1 North 51..60!)
    "J5": (42.0, 5.0, 270),  # AER_MESH_A 1x6
    "J6": (62.0, 5.0, 270),  # AER_MESH_B 1x6

    # East Edge: DVS Event Camera & Robotics PWM Headers (aligned to East bezel)
    "J3": (80.5, 20.5, 0),   # DVS_CAMERA 1x8
    "J4": (80.5, 43.0, 0),   # ROBOTICS_PWM 1x8

    # South Edge: JTAG Debug & Status Lightpipe LEDs (aligned to South bezel)
    "J7": (36.5, 57.5, 90),  # JTAG_DEBUG 1x6
    "D1": (54.0, 57.5, 0),   # PWR Green LED
    "R12": (54.0, 53.5, 0),  # 1k
    "D2": (60.0, 57.5, 0),   # SPK Cyan LED
    "R13": (60.0, 53.5, 0),  # 330R
    "Q1": (60.0, 47.5, 0),   # DMG1012T MOSFET
    "D3": (66.0, 57.5, 0),   # LRN Amber LED
    "R14": (66.0, 53.5, 0),  # 330R
    "Q2": (66.0, 47.5, 0),   # DMG1012T MOSFET
}


def write_4layer_seed_board() -> None:
    """Write a clean 4-layer 86x62 mm KiCad board skeleton with rounded Edge.Cuts."""
    w, h, r = BOARD_W, BOARD_H, CORNER_R
    # 4 straight segments + 4 corner arcs forming a closed rounded rectangle on Edge.Cuts
    k = r * (1.0 - math.sqrt(0.5))  # midpoint offset on 90-degree corner arc
    outline_items = [
        f'  (gr_line (start {r:.3f} 0.000) (end {w - r:.3f} 0.000) (stroke (width 0.1) (type solid)) (layer "Edge.Cuts"))',
        f'  (gr_arc (start {w - r:.3f} 0.000) (mid {w - k:.3f} {k:.3f}) (end {w:.3f} {r:.3f}) (stroke (width 0.1) (type solid)) (layer "Edge.Cuts"))',
        f'  (gr_line (start {w:.3f} {r:.3f}) (end {w:.3f} {h - r:.3f}) (stroke (width 0.1) (type solid)) (layer "Edge.Cuts"))',
        f'  (gr_arc (start {w:.3f} {h - r:.3f}) (mid {w - k:.3f} {h - k:.3f}) (end {w - r:.3f} {h:.3f}) (stroke (width 0.1) (type solid)) (layer "Edge.Cuts"))',
        f'  (gr_line (start {w - r:.3f} {h:.3f}) (end {r:.3f} {h:.3f}) (stroke (width 0.1) (type solid)) (layer "Edge.Cuts"))',
        f'  (gr_arc (start {r:.3f} {h:.3f}) (mid {k:.3f} {h - k:.3f}) (end 0.000 {h - r:.3f}) (stroke (width 0.1) (type solid)) (layer "Edge.Cuts"))',
        f'  (gr_line (start 0.000 {h - r:.3f}) (end 0.000 {r:.3f}) (stroke (width 0.1) (type solid)) (layer "Edge.Cuts"))',
        f'  (gr_arc (start 0.000 {r:.3f}) (mid {k:.3f} {k:.3f}) (end {r:.3f} 0.000) (stroke (width 0.1) (type solid)) (layer "Edge.Cuts"))',
        # Silkscreen board identity & port markings (clear of all pads)
        '  (gr_text "SYNAPSE-M1 v1.0" (at 64.5 14.0 0) (layer "F.SilkS") (effects (font (size 1.0 1.0) (thickness 0.16))))',
        '  (gr_text "NC-1000 EDGE" (at 64.5 15.8 0) (layer "F.SilkS") (effects (font (size 0.85 0.85) (thickness 0.15))))',
        '  (gr_text "AER-A" (at 42.0 8.5 0) (layer "F.SilkS") (effects (font (size 0.85 0.85) (thickness 0.15))))',
        '  (gr_text "AER-B" (at 62.0 8.5 0) (layer "F.SilkS") (effects (font (size 0.85 0.85) (thickness 0.15))))',
        '  (gr_text "DVS" (at 76.2 20.5 90) (layer "F.SilkS") (effects (font (size 0.85 0.85) (thickness 0.15))))',
        '  (gr_text "PWM" (at 76.2 43.0 90) (layer "F.SilkS") (effects (font (size 0.85 0.85) (thickness 0.15))))',
        '  (gr_text "PWR  SPK  LRN" (at 60.0 60.4 0) (layer "F.SilkS") (effects (font (size 0.8 0.8) (thickness 0.15))))',
    ]

    board_sexpr = f"""(kicad_pcb
  (version 20240108)
  (generator "pcbnew")
  (generator_version "8.0")
  (general
    (thickness 1.6)
    (legacy_teardrops no)
  )
  (paper "A4")
  (layers
    (0 "F.Cu" signal)
    (1 "In1.Cu" power "GND")
    (2 "In2.Cu" power "PWR")
    (31 "B.Cu" signal)
    (32 "B.Adhes" user "B.Adhesive")
    (33 "F.Adhes" user "F.Adhesive")
    (34 "B.Paste" user)
    (35 "F.Paste" user)
    (36 "B.SilkS" user "B.Silkscreen")
    (37 "F.SilkS" user "F.Silkscreen")
    (38 "B.Mask" user)
    (39 "F.Mask" user)
    (40 "Dwgs.User" user "User.Drawings")
    (41 "Cmts.User" user "User.Comments")
    (42 "Eco1.User" user "User.Eco1")
    (43 "Eco2.User" user "User.Eco2")
    (44 "Edge.Cuts" user)
    (45 "Margin" user)
    (46 "B.CrtYd" user "B.Courtyard")
    (47 "F.CrtYd" user "F.Courtyard")
    (48 "B.Fab" user)
    (49 "F.Fab" user)
  )
  (setup
    (stackup
      (layer "F.SilkS" (type "Top Silk Screen"))
      (layer "F.Paste" (type "Top Solder Paste"))
      (layer "F.Mask" (type "Top Solder Mask") (thickness 0.01))
      (layer "F.Cu" (type "copper") (thickness 0.035))
      (layer "dielectric 1" (type "prepreg") (thickness 0.2104) (material "FR4") (epsilon_r 4.5) (loss_tangent 0.02))
      (layer "In1.Cu" (type "copper") (thickness 0.0175))
      (layer "dielectric 2" (type "core") (thickness 1.065) (material "FR4") (epsilon_r 4.5) (loss_tangent 0.02))
      (layer "In2.Cu" (type "copper") (thickness 0.0175))
      (layer "dielectric 3" (type "prepreg") (thickness 0.2104) (material "FR4") (epsilon_r 4.5) (loss_tangent 0.02))
      (layer "B.Cu" (type "copper") (thickness 0.035))
      (layer "B.Mask" (type "Bottom Solder Mask") (thickness 0.01))
      (layer "B.Paste" (type "Bottom Solder Paste"))
      (layer "B.SilkS" (type "Bottom Silk Screen"))
      (copper_finish "ENIG")
      (dielectric_constraints no)
    )
    (pad_to_mask_clearance 0.05)
    (allow_soldermask_bridges_in_footprints no)
  )
  (net 0 "")
{chr(10).join(outline_items)}
)
"""
    BOARD_PATH.write_text(board_sexpr, encoding="utf-8")


def place_fp(fp, x_mm: float, y_mm: float, degrees: float) -> None:
    zones = [item for item in fp.definition.items if isinstance(item, Zone)]
    outlines = [deepcopy(z.proto.outline) for z in zones]
    fp.position = Vector2.from_xy_mm(x_mm, y_mm)
    fp.orientation = Angle.from_degrees(degrees)
    for z, ol in zip(zones, outlines):
        z.proto.outline.CopyFrom(ol)


def main() -> None:
    # Fresh 4-layer seed before netlist import so updated library footprints load cleanly
    write_4layer_seed_board()
    print(f"Created 4-layer seed board: {BOARD_PATH}")

    with kicad_pcb.edit(str(BOARD_PATH)) as b:
        rep = b.import_netlist(str(NETLIST_PATH))
        print("Netlist import report: done")

        fps = b.get_footprints()
        missing = []
        updated = []
        for fp in fps:
            ref = fp.reference_field.text.value
            if ref in PLACEMENT:
                x, y, rot = PLACEMENT[ref]
                place_fp(fp, x, y, rot)
                # Hide mounting-hole silkscreen refs near corners so zero silk-edge clipping
                if ref in {"H1", "H2", "H3", "H4"}:
                    fp.reference_field.visible = False
                updated.append(fp)
            else:
                missing.append(ref)
        if missing:
            raise RuntimeError(f"Unplaced footprints: {missing}")
        b.update_items(updated)
        print(f"Placed {len(updated)} footprints cleanly.")


if __name__ == "__main__":
    main()
