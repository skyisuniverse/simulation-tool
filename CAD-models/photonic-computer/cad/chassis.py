"""CNC 6061-T6 aluminum unibody chassis, isolation feet, and front/rear panel hardware for LUMA-8P."""

from __future__ import annotations

import build123d as bd
from bd_materials import metals, plastics
from cad import model
from cad.build123d import materials

import params as P


@model
def isolation_feet():
    """Four machined aluminum + Sorbothane optical vibration-isolation feet (Z: 0..6 mm)."""
    parts = []
    dx = P.CHASSIS_W / 2.0 - P.FOOT_INSET_X
    dy = P.CHASSIS_D / 2.0 - P.FOOT_INSET_Y
    for idx, (fx, fy) in enumerate([(-dx, -dy), (dx, -dy), (-dx, dy), (dx, dy)], start=1):
        # Bottom elastomer pad (Z: 0..2.0 mm)
        pad = bd.Pos(fx, fy, 1.0) * bd.Cylinder(P.FOOT_DIAMETER / 2.0 - 1.5, 2.0)
        pad.material = plastics.rubber()
        pad.color = "#1b1e23"
        pad.label = f"foot_pad_{idx}"

        # Machined aluminum collar (Z: 2.0..6.0 mm)
        ring = bd.Pos(fx, fy, 4.0) * bd.Cylinder(P.FOOT_DIAMETER / 2.0, 4.0)
        ring = ring.chamfer(0.6, None, ring.edges().filter_by(bd.GeomType.CIRCLE).sort_by(bd.Axis.Z)[0:1])
        ring.material = materials.anodized("silver")
        ring.color = "#9aa3ad"
        ring.label = f"foot_ring_{idx}"

        parts.extend([pad, ring])
    return bd.Compound(children=parts, label="isolation_feet")


@model
def lower_unibody_chassis():
    """CNC-milled dark-anodized 6061-T6 aluminum desktop workstation tub with vents, standoffs & I/O cutouts."""
    # Outer solid block (Z: Z_BASE .. Z_TUB_TOP)
    outer = bd.Pos(0, 0, P.Z_BASE + P.TUB_H / 2.0) * bd.Box(P.CHASSIS_W, P.CHASSIS_D, P.TUB_H)
    # Round 4 vertical outer corners (R=6 mm)
    v_edges = outer.edges().filter_by(bd.Axis.Z)
    outer = outer.fillet(6.0, v_edges)
    # Subtle crisp chamfer along bottom exterior perimeter
    bot_edges = outer.edges().sort_by(bd.Axis.Z)[:8]
    outer = outer.chamfer(1.5, None, bot_edges)

    # Inner milled cavity (leaves WALL_T side/front/rear walls and FLOOR_T baseplate)
    cav_w = P.CHASSIS_W - 2.0 * P.WALL_T
    cav_d = P.CHASSIS_D - 2.0 * P.WALL_T
    cav_h = P.TUB_H - P.FLOOR_T + 2.0
    cavity = bd.Pos(0, 0, P.Z_FLOOR_TOP + cav_h / 2.0) * bd.Box(cav_w, cav_d, cav_h)
    cavity = cavity.fillet(3.0, cavity.edges().filter_by(bd.Axis.Z))

    cut_tools = [cavity]

    # 1. Side intake ventilation louver slots (Left -X and Right +X walls)
    for side_x in (-P.CHASSIS_W / 2.0, P.CHASSIS_W / 2.0):
        for i in range(8):
            sy = -58.0 + i * 16.0
            slot = bd.Pos(side_x, sy, P.Z_BASE + 32.0) * bd.Box(P.WALL_T * 3.0, 6.0, 28.0)
            cut_tools.append(slot)

    # 2. Rear panel (+Y = +100 mm) Dual 60 mm exhaust fan grilles
    rear_y = P.CHASSIS_D / 2.0
    for fx in P.FAN_XS:
        # 5 horizontal slotted exhaust cutouts per 60 mm fan (keeps protective CNC aluminum bars!)
        for row in range(-2, 3):
            rz = P.FAN_Z_CENTER + row * 10.5
            bar_w = 50.0 if abs(row) < 2 else 38.0
            cut_tools.append(bd.Pos(fx, rear_y, rz) * bd.Box(bar_w, P.WALL_T * 3.0, 6.5))

    # 3. Rear-Right I/O cutouts (aligned to PCB J2 USB-C @ World X=+32, J1 24V @ X=+86, plus SMAs & Keylock)
    # USB-C slot at X=+32.0, Z=23.5 mm
    cut_tools.append(bd.Pos(32.0, rear_y, 23.5) * bd.Box(11.0, P.WALL_T * 3.0, 5.5))
    # 10 MHz Clock SMA & External Trigger SMA bores at X=+54, +68, Z=36 mm
    for sx in (54.0, 68.0):
        cut_tools.append(bd.Pos(sx, rear_y, 36.0) * bd.Rot(90, 0, 0) * bd.Cylinder(4.0, P.WALL_T * 3.0))
    # 24V DC Power inlet cutout at X=+86.0, Z=28.0 mm
    cut_tools.append(bd.Pos(86.0, rear_y, 28.0) * bd.Box(14.0, P.WALL_T * 3.0, 12.0))
    # Optical Safety Key Switch bore at X=+104.0, Z=36.0 mm
    cut_tools.append(bd.Pos(104.0, rear_y, 36.0) * bd.Rot(90, 0, 0) * bd.Cylinder(6.5, P.WALL_T * 3.0))

    # 4. Front optical instrument bezel cutouts (-Y = -100 mm)
    front_y = -P.CHASSIS_D / 2.0
    # 8x FC/APC optical bulkhead bores (2 rows x 4 cols on Front-Left X: -96..-42)
    for col in range(4):
        for row in range(2):
            bx = -96.0 + col * 18.0
            bz = 28.0 + row * 22.0
            cut_tools.append(bd.Pos(bx, front_y, bz) * bd.Rot(90, 0, 0) * bd.Cylinder(4.8, P.WALL_T * 3.0))
    # 1x MPO-16 optical trunk rectangular cutout at X=-14.0, Z=39.0 mm
    cut_tools.append(bd.Pos(-14.0, front_y, 39.0) * bd.Box(16.0, P.WALL_T * 3.0, 11.0))
    # 2.4" OLED telemetry display recessed window at X=+46.0, Z=40.0 mm (64 x 34 mm)
    cut_tools.append(bd.Pos(46.0, front_y, 40.0) * bd.Box(64.0, P.WALL_T * 3.0, 34.0))
    # Illuminated Laser-Enable pushbutton bore at X=+98.0, Z=42.0 mm
    cut_tools.append(bd.Pos(98.0, front_y, 42.0) * bd.Rot(90, 0, 0) * bd.Cylinder(8.2, P.WALL_T * 3.0))
    # 4 status LED bores beneath pushbutton
    for i in range(4):
        lx = 87.5 + i * 7.0
        cut_tools.append(bd.Pos(lx, front_y, 24.0) * bd.Rot(90, 0, 0) * bd.Cylinder(1.8, P.WALL_T * 3.0))

    tub = outer - cut_tools

    # Add 4 integrated CNC M3 PCB standoffs on floor (Z: 11..18 mm) at exact PCB_HOLES_WORLD!
    standoffs = []
    for hx, hy in P.PCB_HOLES_WORLD:
        boss = bd.Pos(hx, hy, P.Z_FLOOR_TOP + P.PCB_STANDOFF_H / 2.0) * bd.Cylinder(3.8, P.PCB_STANDOFF_H)
        bore = bd.Pos(hx, hy, P.Z_FLOOR_TOP + P.PCB_STANDOFF_H / 2.0) * bd.Cylinder(1.5, P.PCB_STANDOFF_H + 0.5)
        standoffs.append(boss - bore)
    tub = tub + standoffs

    # Rear lid hinge knuckles on exterior rear top edge (flush below Z_TUB_TOP so lid pivots 0..85° freely!)
    hinges = []
    for hx in (-70.0, 70.0):
        lug = bd.Pos(hx, P.CHASSIS_D / 2.0 + 1.5, P.Z_TUB_TOP - 3.0) * bd.Box(14.0, 3.0, 6.0)
        hinges.append(lug)
    tub = tub + hinges

    tub.material = materials.anodized("darkgrey")
    tub.color = "#252b34"
    tub.label = "chassis_unibody"

    bb = tub.bounding_box()
    assert abs(bb.size.X - P.CHASSIS_W) < 0.1, bb.size
    assert bb.size.Y >= P.CHASSIS_D - 0.1, bb.size
    return tub


@model
def front_and_rear_panel_hardware():
    """Front FC/APC & MPO-16 optical patch bulkheads, 2.4 in OLED display, pushbutton, LEDs, and rear SMAs."""
    parts = []
    front_y = -P.CHASSIS_D / 2.0
    rear_y = P.CHASSIS_D / 2.0

    # 1. 8x Green FC/APC Angled-Physical-Contact Optical Bulkhead Adapters (Front-Left)
    idx = 0
    for col in range(4):
        for row in range(2):
            idx += 1
            bx = -96.0 + col * 18.0
            bz = 28.0 + row * 22.0
            # Green anodized flange + hollow threaded barrel extending outward (-Y) and inward (+Y)
            flange = bd.Pos(bx, front_y - 1.2, bz) * bd.Box(12.0, 2.4, 12.0)
            barrel = bd.Pos(bx, front_y - 5.2, bz) * bd.Rot(90, 0, 0) * bd.Cylinder(4.3, 8.0)
            inner_boot = bd.Pos(bx, front_y + 6.0, bz) * bd.Rot(90, 0, 0) * bd.Cylinder(3.6, 8.0)
            sleeve_bore = bd.Pos(bx, front_y - 6.0, bz) * bd.Rot(90, 0, 0) * bd.Cylinder(2.25, 10.0)
            adapter = (flange + barrel + inner_boot) - sleeve_bore
            adapter.material = materials.anodized("green")
            adapter.color = "#1f8a4c"
            adapter.label = f"fc_apc_port_{idx}"

            # White zirconia ceramic alignment sleeve seated cleanly inside bore (0.15 mm radial clearance)
            ferrule = bd.Pos(bx, front_y - 8.6, bz) * bd.Rot(90, 0, 0) * bd.Cylinder(2.1, 2.0)
            ferrule.material = materials.ceramic("white")
            ferrule.color = "#f2f4f7"
            ferrule.label = f"fc_apc_sleeve_{idx}"
            parts.extend([adapter, ferrule])

    # 2. MPO-16 High-Density Optical Trunk Bulkhead (X=-14, Z=39)
    mpo_body = bd.Pos(-14.0, front_y - 2.0, 39.0) * bd.Box(19.0, 4.0, 14.0)
    mpo_body = mpo_body + bd.Pos(-14.0, front_y + 5.5, 39.0) * bd.Box(15.0, 7.0, 10.0)
    mpo_body.material = materials.anodized("green")
    mpo_body.color = "#17723e"
    mpo_body.label = "mpo16_trunk_port"
    parts.append(mpo_body)

    # 3. 2.4" Recessed OLED Telemetry Display Module (X=+46, Z=40)
    oled_bezel = bd.Pos(46.0, front_y + 1.5, 40.0) * bd.Box(63.4, 2.2, 33.4)
    oled_bezel.material = materials.mold_compound()
    oled_bezel.color = "#0e1116"
    oled_bezel.label = "oled_telemetry_screen"
    parts.append(oled_bezel)

    # Subtle glowing telemetry bars on OLED face (showing WDM 8-lambda optical spectrum!)
    bar_heights = [11.0, 13.5, 14.2, 13.8, 14.5, 13.2, 12.4, 11.8]
    for i, bh in enumerate(bar_heights):
        bar = bd.Pos(24.0 + i * 6.2, front_y + 0.1, 31.0 + bh / 2.0) * bd.Box(3.6, 0.5, bh)
        bar.material = materials.led_lens("cyan")
        bar.color = "#38bdf8"
        bar.label = f"oled_wdm_bar_{i}"
        parts.append(bar)

    # 4. Illuminated Laser-Enable Pushbutton (X=+98, Z=42) — hollow halo ring clears plunger cap!
    btn_ring_outer = bd.Pos(98.0, front_y - 1.5, 42.0) * bd.Rot(90, 0, 0) * bd.Cylinder(8.0, 3.0)
    btn_ring_bore = bd.Pos(98.0, front_y - 1.5, 42.0) * bd.Rot(90, 0, 0) * bd.Cylinder(6.35, 4.0)
    btn_ring = btn_ring_outer - btn_ring_bore
    btn_ring.material = materials.led_lens("amber")
    btn_ring.color = "#f59e0b"
    btn_ring.label = "laser_btn_halo"

    btn_cap = bd.Pos(98.0, front_y - 3.6, 42.0) * bd.Rot(90, 0, 0) * bd.Cylinder(6.2, 2.8)
    btn_cap.material = materials.anodized("silver")
    btn_cap.color = "#b8c0cc"
    btn_cap.label = "laser_btn_cap"
    parts.extend([btn_ring, btn_cap])

    # 5. Four Front Status LEDs (PWR green, TEC cyan, LASER amber, LOCK blue)
    led_specs = [
        ("pwr", "#22c55e"),
        ("tec", "#06b6d4"),
        ("laser", "#f59e0b"),
        ("lock", "#3b82f6"),
    ]
    for i, (lname, lcol) in enumerate(led_specs):
        lx = 87.5 + i * 7.0
        led = bd.Pos(lx, front_y - 0.8, 24.0) * bd.Rot(90, 0, 0) * bd.Cylinder(1.6, 2.2)
        led.material = materials.led_lens(lcol)
        led.color = lcol
        led.label = f"status_led_{lname}"
        parts.append(led)

    # 6. Rear I/O Panel Hardware: 2x Gold SMA Bulkheads + Safety Key Switch + 24V Power Inlet
    for name, sx in (("sma_10mhz_ref", 54.0), ("sma_ext_trig", 68.0)):
        sma = bd.Pos(sx, rear_y + 4.0, 36.0) * bd.Rot(90, 0, 0) * bd.Cylinder(3.6, 8.0)
        sma = sma + bd.Pos(sx, rear_y + 1.0, 36.0) * bd.Rot(90, 0, 0) * bd.Cylinder(5.2, 2.0)
        sma.material = metals.gold()
        sma.color = "#d4af37"
        sma.label = name
        parts.append(sma)

    key_lock = bd.Pos(104.0, rear_y + 3.0, 36.0) * bd.Rot(90, 0, 0) * bd.Cylinder(6.2, 6.0)
    key_lock.material = metals.stainless()
    key_lock.color = "#c0c7d1"
    key_lock.label = "rear_laser_keylock"
    parts.append(key_lock)

    pwr_inlet = bd.Pos(86.0, rear_y + 1.5, 28.0) * bd.Box(13.2, 5.0, 11.2)
    pwr_inlet.material = materials.connector_housing("black")
    pwr_inlet.color = "#1a1d22"
    pwr_inlet.label = "rear_24v_inlet"
    parts.append(pwr_inlet)

    return bd.Compound(children=parts, label="panel_hardware")


if __name__ == "__main__":
    isolation_feet()
    lower_unibody_chassis()
    front_and_rear_panel_hardware()
