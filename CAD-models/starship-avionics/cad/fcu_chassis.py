"""
Conduction-cooled CNC-milled 6061-T6 TMR Flight Computer Chassis (B-FCU / S-FCU).

Houses the 160x100 mm starship_fcu_voter 4-layer KiCad PCB + lockstep compute blade
+ isolated power card with wedge-lock thermal ribs, EMI lid, cooling fins, and
three MIL-DTL-38999 Series III circular front-panel connectors.
"""

from __future__ import annotations

import build123d as bd
from bd_materials import metals
from cad import model
from cad.build123d import materials

import common as C


def make_mil38999_connector(radius: float = 11.5, length: float = 22.0, color: str = "#38414a") -> bd.Compound:
    """Simplified MIL-DTL-38999 Series III flange-mount circular aerospace connector (+X pointing out)."""
    flange = bd.Pos(2.0, 0, 0) * bd.Box(4.0, radius * 2.4, radius * 2.4)
    barrel = bd.Pos(4.0 + length / 2.0, 0, 0) * bd.Cylinder(
        radius, length, rotation=(0, 90, 0)
    )
    coupling = bd.Pos(4.0 + length * 0.65, 0, 0) * bd.Cylinder(
        radius + 1.8, 7.5, rotation=(0, 90, 0)
    )
    # Bore blind mating recess at front face so insulator insert sits cleanly with zero solid overlap
    recess = bd.Pos(4.0 + length - 1.5, 0, 0) * bd.Cylinder(
        radius - 2.4, 3.2, rotation=(0, 90, 0)
    )
    shell = (flange + barrel + coupling) - recess
    shell.material = materials.anodized(color)
    shell.label = "shell"

    # Insulator insert sits cleanly inside bored recess (0.2 mm radial clearance)
    insert = bd.Pos(4.0 + length - 1.6, 0, 0) * bd.Cylinder(
        radius - 2.6, 2.8, rotation=(0, 90, 0)
    )
    insert.material = materials.connector_housing("black")
    insert.label = "insert"
    return bd.Compound(children=[shell, insert], label="mil38999")


def fcu_chassis_body(label_name: str = "fcu_chassis", chassis_color: str = "#2b333b") -> bd.Compound:
    """Builds a watertight, zero-interference TMR FCU conduction-cooled chassis assembly.
    Origin: center of bottom mounting face at Z=0, centered in X/Y.
    """
    L, W, H = C.FCU_LENGTH, C.FCU_WIDTH, C.FCU_HEIGHT
    fl_w, fl_t = C.FCU_FLANGE_W, C.FCU_FLANGE_T

    # 1. Main CNC milled Al 6061-T6 lower housing + side mounting flanges
    base_body = bd.Pos(0, 0, (H - 12.0) / 2.0) * bd.Box(L, W, H - 12.0)
    flanges = bd.Pos(0, 0, fl_t / 2.0) * bd.Box(L - 16.0, W + 2 * fl_w, fl_t)
    housing = base_body + flanges

    # Drill 6x M4 mounting holes through side flanges
    hole_tools = []
    for sx in (-L / 2.0 + 22.0, 0.0, L / 2.0 - 22.0):
        for sy in (-(W / 2.0 + fl_w / 2.0), W / 2.0 + fl_w / 2.0):
            hole_tools.append(bd.Pos(sx, sy, fl_t / 2.0) * bd.Cylinder(2.25, fl_t + 2.0))
    housing = housing - bd.Compound(children=hole_tools)
    housing.material = materials.anodized(chassis_color)
    housing.label = "housing"

    # 2. Bolted top EMI lid with integral longitudinal conduction/radiation fins (starts cleanly at Z = H - 12.0)
    lid_z0 = H - 12.0
    lid_plate = bd.Pos(0, 0, lid_z0 + 2.5) * bd.Box(L - 2.0, W - 2.0, 5.0)
    fins = []
    n_fins = 9
    fin_span = W - 18.0
    for i in range(n_fins):
        fy = -fin_span / 2.0 + i * (fin_span / (n_fins - 1))
        fins.append(bd.Pos(0, fy, lid_z0 + 5.0 + 3.5) * bd.Box(L - 14.0, 3.0, 7.0))
    lid = lid_plate + bd.Compound(children=fins)
    lid.material = materials.anodized("#404c59")
    lid.label = "finned_emi_lid"

    # 3. Front-panel MIL-DTL-38999 circular connectors on +X face (Power 48V, TTEthernet A/B, CCDL/CAN-FD)
    conn_x = L / 2.0
    c_pwr = bd.Pos(conn_x, -36.0, 21.0) * make_mil38999_connector(radius=11.0, length=20.0, color="#6b3228")
    c_pwr.label = "j1_power_48v"
    c_eth = bd.Pos(conn_x, 0.0, 21.0) * make_mil38999_connector(radius=10.0, length=20.0, color="#2d4c6e")
    c_eth.label = "j3_ttethernet"
    c_bus = bd.Pos(conn_x, 36.0, 21.0) * make_mil38999_connector(radius=10.0, length=20.0, color="#2e5945")
    c_bus.label = "j2_ccdl_canfd"

    # 4. Rear stainless carry/extraction handle on -X face
    handle_bar = bd.Pos(-L / 2.0 - 16.0, 0, 22.0) * bd.Box(6.0, 68.0, 8.0)
    post_l = bd.Pos(-L / 2.0 - 8.0, -30.0, 22.0) * bd.Box(16.0, 8.0, 8.0)
    post_r = bd.Pos(-L / 2.0 - 8.0, 30.0, 22.0) * bd.Box(16.0, 8.0, 8.0)
    handle = handle_bar + post_l + post_r
    handle.material = metals.stainless()
    handle.label = "extraction_handle"

    return bd.Compound(
        children=[housing, lid, c_pwr, c_eth, c_bus, handle],
        label=label_name,
    )


@model
def fcu_chassis():
    return fcu_chassis_body("fcu_chassis")


if __name__ == "__main__":
    fcu_chassis()
