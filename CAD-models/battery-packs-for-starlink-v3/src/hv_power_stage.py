"""High-Voltage Power Switching Stage, Bulkhead Connectors, and Vent Valve.

Zero-interference 3D routed aerospace HV bay:
- 100 A / 150 V ceramic main fuse (F_MAIN) on PEEK cradle
- Hermetically sealed aerospace latching contactor (K_MAIN, Kilovac LEV100 class)
- 1 mOhm / 100 A precision Manganin Kelvin shunt (R_SHUNT)
- 20 Ohm / 50 W gold-anodized chassis precharge resistor (R_PRE) + switch (K_PRE)
- Non-crossing HV copper interconnect straps with >= 4.8 mm HV air clearance
- +X bulkhead: MIL-DTL-38999 Size 21 HV Power, Red Safe-and-Arm MSD, Size 13 Telemetry, GND stud
- -X bulkhead: Stainless-steel calibrated rupture-disc flame-arrestor vent valve
"""

import math
import build123d as bd
from bd_materials import metals, plastics
from cad import model
from cad.build123d import materials

from lib.spec import (
    ARM_PLUG_BORE,
    ARM_PLUG_Y,
    CONN_Z,
    G10_Z_TOP,
    GND_STUD_Y,
    GND_STUD_Z,
    HV_CONN_BORE,
    HV_CONN_Y,
    PACK_L,
    TLM_CONN_BORE,
    TLM_CONN_Y,
    VENT_VALVE_BORE,
    VENT_VALVE_Y,
    VENT_VALVE_Z,
    WALL_T,
    Z_FLOOR_TOP,
)


def _make_main_fuse():
    """100 A / 150 V aerospace ceramic cartridge fuse at (148, -160)."""
    cx, cy, z0 = 148.0, -160.0, Z_FLOOR_TOP
    parts = []

    base = bd.Pos(cx, cy, z0) * bd.Box(
        48.0, 28.0, 12.0,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    base.label = "fuse_peek_base"
    base.material = plastics.peek()
    base.color = "#c8a97e"
    parts.append(base)

    # Ceramic cylindrical body along X (centered at Z = 30 mm)
    body = bd.Pos(cx - 14.0, cy, z0 + 24.0) * bd.Rot(0, 90, 0) * bd.Cylinder(
        10.5, 28.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    body.label = "fuse_ceramic_body"
    body.material = materials.ceramic("white")
    parts.append(body)

    # Single fused brass/copper end-cap + mounting lug per side (zero overlap)
    for idx, dx in enumerate((-18.0, 18.0)):
        with bd.BuildPart() as tbp:
            with bd.BuildSketch(
                bd.Plane(origin=(cx + dx - 4.0, cy, z0 + 24.0), x_dir=(0, 1, 0), z_dir=(1, 0, 0))
            ):
                bd.Circle(11.0)
            bd.extrude(amount=8.0)
            with bd.BuildSketch(bd.Plane.XY.offset(z0 + 12.0)):
                with bd.Locations((cx + dx, cy)):
                    bd.Rectangle(6.0, 14.0)
            bd.extrude(amount=10.0)
        term = tbp.part
        term.label = f"fuse_terminal_{idx + 1}"
        term.material = metals.brass()
        parts.append(term)

    return bd.Compound(children=parts, label="main_fuse_100a")


def _make_hv_contactor():
    """Aerospace hermetically sealed HV latching contactor (Kilovac class) at (172, -88)."""
    cx, cy, z0 = 172.0, -88.0, Z_FLOOR_TOP
    parts = []

    flange = bd.Pos(cx, cy, z0) * bd.Box(
        60.0, 52.0, 4.0,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    flange.label = "contactor_mount_flange"
    flange.material = materials.brushed()
    parts.append(flange)

    with bd.BuildPart() as housing_bp:
        with bd.BuildSketch(bd.Plane.XY.offset(z0 + 4.0)):
            with bd.Locations((cx, cy)):
                bd.RectangleRounded(48.0, 44.0, 8.0)
        bd.extrude(amount=44.0)
    housing = housing_bp.part
    housing.label = "contactor_body"
    housing.material = materials.connector_housing("black")
    parts.append(housing)

    dome = bd.Pos(cx, cy, z0 + 48.0) * bd.Cylinder(
        18.0, 8.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    dome.label = "contactor_arc_chamber"
    dome.material = materials.ceramic("white")
    parts.append(dome)

    # Twin M6 HV copper terminal studs on top (Z = 62..72 mm)
    for idx, dx in enumerate((-11.0, 11.0)):
        stud = bd.Pos(cx + dx, cy, z0 + 56.0) * bd.Cylinder(
            3.5, 10.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
        )
        stud.label = f"contactor_hv_stud_{idx + 1}"
        stud.material = metals.copper()
        parts.append(stud)

    return bd.Compound(children=parts, label="hv_latching_contactor")


def _make_current_shunt():
    """1 mOhm / 100 A Manganin Kelvin precision current shunt at (204, -160)."""
    cx, cy, z0 = 204.0, -160.0, Z_FLOOR_TOP
    parts = []

    base = bd.Pos(cx, cy, z0) * bd.Box(
        42.0, 26.0, 8.0,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    base.label = "shunt_peek_base"
    base.material = plastics.peek()
    base.color = "#c8a97e"
    parts.append(base)

    for idx, dx in enumerate((-14.0, 14.0)):
        blk = bd.Pos(cx + dx, cy, z0 + 8.0) * bd.Box(
            10.0, 20.0, 14.0,
            align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
        )
        blk.label = f"shunt_brass_block_{idx + 1}"
        blk.material = metals.brass()
        parts.append(blk)

    for idx, dy in enumerate((-6.0, 0.0, 6.0)):
        blade = bd.Pos(cx, cy + dy, z0 + 13.0) * bd.Box(
            18.0, 2.2, 6.0,
            align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
        )
        blade.label = f"shunt_manganin_blade_{idx + 1}"
        blade.material = metals.bronze()
        parts.append(blade)

    return bd.Compound(children=parts, label="kelvin_current_shunt")


def _make_precharge_stage():
    """50 W gold-anodized chassis precharge resistor + solid-state switch module."""
    z0 = Z_FLOOR_TOP
    parts = []

    rx, ry = 148.0, -32.0
    res_body = bd.Pos(rx, ry, z0) * bd.Box(
        46.0, 24.0, 14.0,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    res_body.label = "precharge_resistor_50w"
    res_body.material = materials.anodized("#c9972c", substrate=metals.aluminum())
    parts.append(res_body)

    for idx, dx in enumerate((-26.0, 26.0)):
        lug = bd.Pos(rx + dx, ry, z0 + 5.0) * bd.Box(
            6.0, 6.0, 4.0,
            align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
        )
        lug.label = f"precharge_res_lug_{idx + 1}"
        lug.material = metals.brass()
        parts.append(lug)

    sx, sy = 204.0, -32.0
    sw = bd.Pos(sx, sy, z0) * bd.Box(
        34.0, 26.0, 18.0,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    sw.label = "precharge_mosfet_module"
    sw.material = materials.anodized_black()
    parts.append(sw)

    return bd.Compound(children=parts, label="precharge_stage")


def _make_hv_internal_straps():
    """Non-crossing copper HV drops tying B+/B- through fuse, contactor, shunt & connector."""
    parts = []
    cu = metals.copper()

    # 1. B+ vertical drop from raceway stub (X=130, Y=-160, Z=72.0) to Fuse left ferrule (Z=41.0)
    drop_bpos = bd.Pos(130.0, -160.0, 41.0) * bd.Box(
        5.0, 12.0, 72.0 - 41.0,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    drop_bpos.label = "hv_strap_bpos_to_fuse"
    drop_bpos.material = cu
    parts.append(drop_bpos)

    # 2. Fuse right ferrule (166, -160, Z=41) up to Contactor left stud (161, -88, Z=72)
    with bd.BuildPart() as bp1:
        with bd.BuildSketch(bd.Plane.XY.offset(41.0)):
            with bd.Locations((166.0, -160.0)):
                bd.Rectangle(5.0, 10.0)
        bd.extrude(amount=31.0)
        with bd.BuildSketch(bd.Plane.XY.offset(72.0)):
            with bd.Locations((163.5, -124.0)):
                bd.Rectangle(10.0, 82.0)
        bd.extrude(amount=3.0)
    strap_fc = bp1.part
    strap_fc.label = "hv_strap_fuse_to_contactor"
    strap_fc.material = cu
    parts.append(strap_fc)

    # 3. Contactor right stud (183, -88, Z=72) to HV Connector + rear (228, -108)
    strap_out = bd.Pos(205.5, -95.0, 72.0) * bd.Box(
        45.0, 10.0, 3.0,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    strap_out.label = "hv_strap_contactor_to_conn"
    strap_out.material = cu
    parts.append(strap_out)

    # 4. B- feed from Bay A tongue (134, -103, Z=79.8..81.8) via open Y=-130 corridor
    #    passes 4.8 mm ABOVE fuse->contactor strap (Z=72..75) -> drops to Shunt left (190, -160)
    with bd.BuildPart() as bp2:
        # South leg starts flush at Y=-110.0 (south edge of B- tongue Y=-110..-96) -> zero overlap!
        with bd.BuildSketch(bd.Plane.XY.offset(G10_Z_TOP)):
            with bd.Locations((134.0, -120.0)):
                bd.Rectangle(6.0, 20.0)  # Y = -130..-110
            # East corridor at Y=-130 from X=131 to X=193
            with bd.Locations((162.0, -130.0)):
                bd.Rectangle(62.0, 6.0)
            # South leg from (190, -130) to Shunt left block (190, -160)
            with bd.Locations((190.0, -145.0)):
                bd.Rectangle(6.0, 36.0)
        bd.extrude(amount=2.0)
        # Vertical drop at (190, -160) from Z = 28.0 (shunt top) up to Z = 79.8
        with bd.BuildSketch(bd.Plane.XY.offset(28.0)):
            with bd.Locations((190.0, -160.0)):
                bd.Rectangle(6.0, 10.0)
        bd.extrude(amount=G10_Z_TOP - 28.0)
    strap_bneg = bp2.part
    strap_bneg.label = "hv_strap_bneg_to_shunt"
    strap_bneg.material = cu
    parts.append(strap_bneg)

    return bd.Compound(children=parts, label="hv_internal_busbars")


def _make_circular_mil_conn(name, y_pos, z_pos, flange_sz, bore_dia, barrel_od, barrel_len,
                            shell_mat, pin_offsets, pin_rad):
    """Build a MIL-DTL-38999 Series III square-flange aerospace circular receptacle."""
    x_wall = PACK_L / 2.0  # +240.0
    parts = []
    cavity_depth = barrel_len - 4.0  # Cavity runs from X = 248 to 244 + barrel_len

    pl_out = bd.Plane(origin=(x_wall, y_pos, z_pos), x_dir=(0, 1, 0), z_dir=(1, 0, 0))
    with bd.BuildPart() as fbp:
        with bd.BuildSketch(pl_out):
            bd.RectangleRounded(flange_sz, flange_sz, 4.0)
        bd.extrude(amount=4.0)
        with bd.BuildSketch(pl_out.offset(4.0)):
            bd.Circle(barrel_od / 2.0)
        bd.extrude(amount=barrel_len)
        with bd.BuildSketch(pl_out):
            bd.Circle((bore_dia - 0.6) / 2.0)
        bd.extrude(amount=-WALL_T)
        with bd.BuildSketch(pl_out.offset(4.0 + barrel_len)):
            bd.Circle(barrel_od / 2.0 - 2.5)
        bd.extrude(amount=-cavity_depth, mode=bd.Mode.SUBTRACT)
    shell = fbp.part
    shell.label = f"{name}_shell"
    shell.material = shell_mat
    parts.append(shell)

    # Dielectric insert seated cleanly at bottom of hollow cavity (X = 248.0..252.0)
    insert_x0 = x_wall + 8.0
    insert_len = 4.0
    insert = (
        bd.Pos(insert_x0, y_pos, z_pos)
        * bd.Rot(0, 90, 0)
        * bd.Cylinder(
            barrel_od / 2.0 - 2.8, insert_len,
            align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
        )
    )
    insert.label = f"{name}_insert"
    insert.material = materials.connector_housing("black")
    parts.append(insert)

    # Gold-plated aerospace contact pins projecting forward from insert (X = 252.0..)
    pin_x0 = insert_x0 + insert_len
    pin_len = (x_wall + 4.0 + barrel_len - 2.5) - pin_x0
    for idx, (dy, dz) in enumerate(pin_offsets, start=1):
        pin = (
            bd.Pos(pin_x0, y_pos + dy, z_pos + dz)
            * bd.Rot(0, 90, 0)
            * bd.Cylinder(
                pin_rad, pin_len,
                align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
            )
        )
        pin.label = f"{name}_pin_{idx:02d}"
        pin.material = metals.gold()
        parts.append(pin)

    return bd.Compound(children=parts, label=name)


def _make_safe_and_arm_plug():
    """Red-anodized Safe-and-Arm / Manual Service Disconnect interlock plug."""
    x_wall = PACK_L / 2.0
    pl_out = bd.Plane(origin=(x_wall, ARM_PLUG_Y, CONN_Z), x_dir=(0, 1, 0), z_dir=(1, 0, 0))
    red_al = materials.anodized("#c62828", substrate=metals.aluminum())

    with bd.BuildPart() as bp:
        with bd.BuildSketch(pl_out):
            bd.RectangleRounded(34.0, 34.0, 4.0)
        bd.extrude(amount=4.0)
        with bd.BuildSketch(pl_out):
            bd.Circle((ARM_PLUG_BORE - 0.6) / 2.0)
        bd.extrude(amount=-WALL_T)
        with bd.BuildSketch(pl_out.offset(4.0)):
            bd.Circle(13.0)
        bd.extrude(amount=16.0)
        with bd.BuildSketch(pl_out.offset(20.0)):
            bd.RectangleRounded(34.0, 10.0, 3.0)
        bd.extrude(amount=8.0)
    plug = bp.part
    plug.label = "safe_and_arm_msd_plug"
    plug.material = red_al
    return plug


def _make_vent_valve():
    """Calibrated rupture-disc + sintered stainless flame-arrestor vent valve (-X wall)."""
    x_wall = -PACK_L / 2.0  # -240.0
    pl_rear = bd.Plane(
        origin=(x_wall, VENT_VALVE_Y, VENT_VALVE_Z),
        x_dir=(0.0, -1.0, 0.0),
        z_dir=(-1.0, 0.0, 0.0),
    )

    with bd.BuildPart() as bp:
        with bd.BuildSketch(pl_rear):
            bd.Circle((VENT_VALVE_BORE - 0.6) / 2.0)
        bd.extrude(amount=-WALL_T)
        with bd.BuildSketch(pl_rear):
            bd.RegularPolygon(13.5, 6)  # Stays <= Z=85.5 mm, strictly below lid at Z=88.0!
        bd.extrude(amount=7.0)
        with bd.BuildSketch(pl_rear.offset(7.0)):
            bd.Circle(10.0)
        bd.extrude(amount=8.0)
        with bd.BuildSketch(pl_rear.offset(15.0)):
            bd.Circle(7.0)
        bd.extrude(amount=-9.0, mode=bd.Mode.SUBTRACT)
    valve = bp.part
    valve.label = "flame_arrestor_vent_valve"
    valve.material = metals.stainless()
    return valve


def _make_ground_stud():
    x_wall = PACK_L / 2.0
    pl = bd.Plane(origin=(x_wall, GND_STUD_Y, GND_STUD_Z), x_dir=(0, 1, 0), z_dir=(1, 0, 0))
    with bd.BuildPart() as bp:
        with bd.BuildSketch(pl):
            bd.Circle(6.0)
        bd.extrude(amount=2.5)
        with bd.BuildSketch(pl.offset(2.5)):
            bd.Circle(2.5)
        bd.extrude(amount=11.0)
        with bd.BuildSketch(pl.offset(4.5)):
            bd.RegularPolygon(4.8, 6)
        bd.extrude(amount=4.0)
    stud = bp.part
    stud.label = "chassis_gnd_stud"
    stud.material = metals.brass()
    return stud


def _make_hv_power_stage():
    children = [
        _make_main_fuse(),
        _make_hv_contactor(),
        _make_current_shunt(),
        _make_precharge_stage(),
        _make_hv_internal_straps(),
        _make_circular_mil_conn(
            name="conn_hv_power_38999",
            y_pos=HV_CONN_Y,
            z_pos=CONN_Z,
            flange_sz=46.0,
            bore_dia=HV_CONN_BORE,
            barrel_od=38.0,
            barrel_len=22.0,
            shell_mat=materials.anodized("#2f3742", substrate=metals.aluminum()),
            pin_offsets=[(-7.5, 0.0), (7.5, 0.0)],
            pin_rad=3.0,
        ),
        _make_safe_and_arm_plug(),
        _make_circular_mil_conn(
            name="conn_telemetry_38999",
            y_pos=TLM_CONN_Y,
            z_pos=CONN_Z,
            flange_sz=32.0,
            bore_dia=TLM_CONN_BORE,
            barrel_od=25.0,
            barrel_len=19.0,
            shell_mat=materials.anodized("#5a6351", substrate=metals.aluminum()),
            pin_offsets=[(0.0, 0.0)]
            + [(4.8 * math.cos(k * math.pi / 3), 4.8 * math.sin(k * math.pi / 3)) for k in range(6)],
            pin_rad=0.9,
        ),
        _make_ground_stud(),
        _make_vent_valve(),
    ]
    return bd.Compound(children=children, label="hv_power_stage")


@model
def hv_power_stage():
    return _make_hv_power_stage()


if __name__ == "__main__":
    hv_power_stage()
