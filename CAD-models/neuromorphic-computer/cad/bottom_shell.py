"""SYNAPSE-M1 CNC-machined 6061-T6 anodized aluminum bottom carrier tray & rubber feet."""

from __future__ import annotations

import build123d as bd
from bd_materials import metals, plastics
from cad import model
from cad.build123d import materials

import spec


def _rounded_rect_prism(w: float, d: float, h: float, r: float, z0: float) -> bd.Solid:
    sk = bd.RectangleRounded(w, d, r)
    return bd.extrude(bd.Face(sk.wire()), h).moved(bd.Pos(0, 0, z0))


@model
def bottom_shell() -> bd.Compound:
    """Lower anodized aluminum enclosure tray with internal M3 PCB standoffs, I/O cutouts, and feet."""
    tray_h = spec.Z_TRAY_TOP - spec.Z_FOOT_TOP  # 13.1 mm
    outer = _rounded_rect_prism(spec.CASE_W, spec.CASE_D, tray_h, spec.CASE_CORNER_R, spec.Z_FOOT_TOP)

    # Hollow interior cavity leaving 2.6 mm walls and 2.5 mm CNC floor (Z = 4.0 mm)
    inner_w = spec.CASE_W - 2.0 * spec.WALL_T  # 90.8 mm (2.4 mm clearance each side around 86mm PCB)
    inner_d = spec.CASE_D - 2.0 * spec.WALL_T  # 66.8 mm (2.4 mm clearance each side around 62mm PCB)
    cavity = _rounded_rect_prism(
        inner_w, inner_d, tray_h, max(1.5, spec.CASE_CORNER_R - spec.WALL_T), spec.Z_FLOOR_TOP
    )
    tray = outer - cavity

    # Add 4x internal M3 PCB mounting standoffs (Z = 4.0 to Z = 7.0, Ø 6.2 mm OD, Ø 2.8 mm tapped bore)
    standoff_h = spec.Z_STANDOFF_TOP - spec.Z_FLOOR_TOP
    bosses = []
    bores = []
    for hx, hy in spec.PCB_MOUNT_HOLES:
        bosses.append(
            bd.Cylinder(3.1, standoff_h, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
            .moved(bd.Pos(hx, hy, spec.Z_FLOOR_TOP))
        )
        bores.append(
            bd.Cylinder(1.4, standoff_h + 1.5, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
            .moved(bd.Pos(hx, hy, spec.Z_FLOOR_TOP - 1.0))
        )

    # Add 4x corner clamping pillars flush inside tray corners (Ø 4.2 mm OD clears PCB corners by >0.25 mm!)
    for sx, sy in spec.CASE_SCREW_HOLES:
        bosses.append(
            bd.Cylinder(2.1, tray_h - 2.5, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
            .moved(bd.Pos(sx, sy, spec.Z_FLOOR_TOP))
        )
        bores.append(
            bd.Cylinder(1.05, tray_h - 1.5, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
            .moved(bd.Pos(sx, sy, spec.Z_FLOOR_TOP + 1.0))
        )

    tray = tray + bosses
    tray = tray - bores

    # Precision I/O Bezel Cutouts aligned directly to PCB connectors!
    cutouts = [
        # West (-X) Wall: USB-C (y=+9.0) & 5V Robotics Aux Power (y=-13.0)
        bd.Box(8.0, 10.6, 5.2, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
        .moved(bd.Pos(-spec.CASE_W / 2.0, spec.J1_USBC_POS[1], spec.Z_PCB_TOP - 0.3)),
        bd.Box(8.0, 7.6, 5.6, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
        .moved(bd.Pos(-spec.CASE_W / 2.0, spec.J2_AUX5V_POS[1], spec.Z_PCB_TOP + 0.1)),

        # East (+X) Wall: DVS Event Camera 1x8 (y=+10.5) & Robotics PWM 1x8 (y=-12.0)
        bd.Box(8.0, 21.8, 5.8, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
        .moved(bd.Pos(spec.CASE_W / 2.0, spec.J3_DVS_POS[1], spec.Z_PCB_TOP + 0.1)),
        bd.Box(8.0, 21.8, 5.8, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
        .moved(bd.Pos(spec.CASE_W / 2.0, spec.J4_PWM_POS[1], spec.Z_PCB_TOP + 0.1)),

        # North (+Y) Wall: Dual AER Expansion Mesh Ports A (x=-1.0) & B (x=+19.0)
        bd.Box(16.6, 8.0, 5.8, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
        .moved(bd.Pos(spec.J5_AERA_POS[0], spec.CASE_D / 2.0, spec.Z_PCB_TOP + 0.1)),
        bd.Box(16.6, 8.0, 5.8, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
        .moved(bd.Pos(spec.J6_AERB_POS[0], spec.CASE_D / 2.0, spec.Z_PCB_TOP + 0.1)),

        # South (-Y) Front Wall: JTAG Debug Slot (x=-6.5) & Status Lightpipe Window (x=+17.0, w=18.4)
        bd.Box(16.2, 8.0, 5.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
        .moved(bd.Pos(spec.J7_JTAG_POS[0], -spec.CASE_D / 2.0, spec.Z_PCB_TOP + 0.1)),
        bd.Box(18.6, 8.0, 2.8, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
        .moved(bd.Pos(17.0, -spec.CASE_D / 2.0, spec.Z_PCB_TOP + 0.6)),
    ]
    tray = tray - cutouts

    # Bottom outer chamfer for refined machined feel
    bot_edges = tray.edges().filter_by_position(bd.Axis.Z, spec.Z_FOOT_TOP - 0.05, spec.Z_FOOT_TOP + 0.05)
    try:
        tray = tray.chamfer(0.8, None, bot_edges)
    except Exception:
        pass

    tray.label = "aluminum_bottom_tray"
    tray.material = materials.anodized("#3b4452")

    # 4x Anti-Vibration Silicone Rubber Feet (Z = 0.0 to Z = 1.5, seated flush beneath bottom floor!)
    feet = []
    for idx, (fx, fy) in enumerate([(-36.0, 24.0), (36.0, 24.0), (-36.0, -24.0), (36.0, -24.0)], 1):
        foot = bd.Cylinder(5.0, spec.Z_FOOT_TOP, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)).moved(
            bd.Pos(fx, fy, spec.Z_FOOT_BOT)
        )
        foot.label = f"rubber_foot_{idx}"
        foot.material = plastics.rubber()
        foot.color = "#1a1d22"
        feet.append(foot)

    return bd.Compound(children=[tray, *feet], label="bottom_shell")


if __name__ == "__main__":
    bottom_shell()
