"""Center heat-pump thermal management bay (Bay 4) for Tesla Megapack 3.

Built directly in world coordinates strictly inside Bay 4's clear envelope:
  X in [-505, +505], Y in [-750, +750], Z in [260, 2640].

Reflects Megapack 3's signature thermal engineering:
- Dual stacked large-diameter axial condenser cooling fans behind the front perforated mesh doors
- V-bank micro-channel aluminum heat-exchanger / radiator core
- Lower Tesla automotive-derived (Model Y style) heat-pump machinery deck:
  * Dual vertical variable-speed scroll compressors
  * Anodized cast-aluminum multi-way coolant "Supermanifold" (Octovalve-style) + chiller
  * Dual coolant circulation pumps + glycol expansion/deaeration reservoir
  * Streamlined main supply/return manifold headers (78% fewer connections)
"""

import math

import build123d as bd
from bd_materials import metals
from cad import model
from cad.build123d import materials

import spec


def _box_range(x0: float, x1: float, y0: float, y1: float, z0: float, z1: float) -> bd.Solid:
    return bd.Pos((x0 + x1) / 2.0, (y0 + y1) / 2.0, (z0 + z1) / 2.0) * bd.Box(
        x1 - x0, y1 - y0, z1 - z0
    )


def _build_structural_rack() -> bd.Solid:
    """Internal galvanized steel frame supporting the upper fan shroud and lower heat-pump deck."""
    z0 = spec.BAY_Z_MIN        # 260.0
    z_mid = 940.0
    z_top = 2470.0
    post = 36.0
    parts = [
        # Base mounting tray resting on floor Z = 260
        _box_range(-495.0, 495.0, -720.0, 720.0, z0, z0 + 24.0),
        # Four vertical corner uprights
        _box_range(-495.0, -495.0 + post, -700.0, -700.0 + post, z0 + 24.0, z_top),
        _box_range(495.0 - post, 495.0, -700.0, -700.0 + post, z0 + 24.0, z_top),
        _box_range(-495.0, -495.0 + post, 660.0, 660.0 + post, z0 + 24.0, z_top),
        _box_range(495.0 - post, 495.0, 660.0, 660.0 + post, z0 + 24.0, z_top),
        # Horizontal mid-deck shelf separating lower machinery from upper radiator/fan plenum
        _box_range(-495.0 + post, 495.0 - post, -700.0, 696.0, z_mid, z_mid + 26.0),
        # Top tie rails
        _box_range(-495.0 + post, 495.0 - post, -700.0, -700.0 + post, z_top - 36.0, z_top),
        _box_range(-495.0 + post, 495.0 - post, 660.0, 660.0 + post, z_top - 36.0, z_top),
        _box_range(-495.0, -495.0 + post, -700.0 + post, 660.0, z_top - 36.0, z_top),
        _box_range(495.0 - post, 495.0, -700.0 + post, 660.0, z_top - 36.0, z_top),
    ]
    rack = parts[0]
    for p in parts[1:]:
        rack = rack + p
    # Cut pass-through grommet bores in mid-deck shelf for the two copper radiator risers
    riser_bores = [
        bd.Pos(-120.0, 454.0, z_mid + 13.0) * bd.Cylinder(22.0, 40.0),
        bd.Pos(120.0, 454.0, z_mid + 13.0) * bd.Cylinder(22.0, 40.0),
    ]
    rack = (rack - riser_bores).solid()
    rack.label = "thermal_bay_frame"
    rack.material = materials.zinc_plated(passivation="clear")
    return rack


def _build_axial_fan(center_z: float, idx: int) -> bd.Compound:
    """One 620 mm industrial axial condenser fan (motor hub, 7 pitched blades, spider guard)."""
    y_plane = -635.0
    hub_r = 92.0
    tip_r = 296.0
    blade_len = tip_r - hub_r + 12.0

    # Central motor hub + rear motor can
    hub = bd.Pos(0.0, y_plane, center_z) * bd.Rot(90, 0, 0) * bd.Cylinder(hub_r, 86.0)
    motor_back = bd.Pos(0.0, y_plane + 75.0, center_z) * bd.Rot(90, 0, 0) * bd.Cylinder(76.0, 72.0)

    # 7 pitched airfoil-like axial blades fused cleanly into the hub
    impeller = hub
    n_blades = 7
    for i in range(n_blades):
        ang = i * (360.0 / n_blades)
        # Blade extends along +X in local frame, pitched around X so it pushes air along -Y/+Y
        blade_local = (
            bd.Pos(hub_r - 8.0 + blade_len / 2.0, 0.0, 0.0)
            * bd.Rot(30, 0, 0)
            * bd.Box(blade_len, 10.0, 76.0)
        )
        blade = bd.Pos(0.0, y_plane - 8.0, center_z) * bd.Rot(0, ang, 0) * blade_local
        impeller = impeller + blade
    impeller = (impeller + motor_back).solid()
    impeller.label = f"condenser_fan_impeller_{idx}"
    impeller.material = materials.powder_coat("#252B33", finish="satin")

    # Protective circular shroud collar + 4 radial rear stator struts with central motor ring
    collar = (
        bd.Pos(0.0, -621.0, center_z) * bd.Rot(90, 0, 0) * bd.Cylinder(316.0, 110.0)
        - bd.Pos(0.0, -621.0, center_z) * bd.Rot(90, 0, 0) * bd.Cylinder(304.0, 116.0)
    ).solid()
    motor_ring = (
        bd.Pos(0.0, -578.0, center_z) * bd.Rot(90, 0, 0) * bd.Cylinder(92.0, 14.0)
        - bd.Pos(0.0, -578.0, center_z) * bd.Rot(90, 0, 0) * bd.Cylinder(78.0, 20.0)
    ).solid()
    stator = collar + motor_ring
    for ang in (45.0, 135.0, 225.0, 315.0):
        strut = (
            bd.Pos(0.0, -578.0, center_z)
            * bd.Rot(0, ang, 0)
            * bd.Box(616.0, 14.0, 18.0)
        )
        stator = stator + strut
    stator = (stator - bd.Pos(0.0, -578.0, center_z) * bd.Rot(90, 0, 0) * bd.Cylinder(78.0, 30.0)).solid()
    stator.label = f"condenser_fan_shroud_{idx}"
    stator.material = materials.powder_coat(spec.COLOR_CHARCOAL, finish="matte")

    return bd.Compound(children=[impeller, stator], label=f"axial_fan_{idx}")


def _build_fan_bulkhead_and_fans() -> bd.Compound:
    """Upper dual-fan bulkhead shroud plate + two stacked 620 mm condenser fans."""
    z_lo, z_hi = 990.0, 2425.0
    fan_zs = (1355.0, 2060.0)

    # Front bulkhead plate spanning between vertical posts (X in [-458, +458], Y in [-675, -650])
    plate = _box_range(-458.0, 458.0, -675.0, -650.0, z_lo, z_hi)
    bores = [
        bd.Pos(0.0, -662.0, fz) * bd.Rot(90, 0, 0) * bd.Cylinder(317.0, 40.0)
        for fz in fan_zs
    ]
    plate = (plate - bores).solid()
    plate.label = "fan_bulkhead_plate"
    plate.material = materials.powder_coat(spec.COLOR_CHARCOAL, finish="matte")

    fan1 = _build_axial_fan(fan_zs[0], 1)
    fan2 = _build_axial_fan(fan_zs[1], 2)
    return bd.Compound(children=[plate, fan1, fan2], label="condenser_fan_assembly")


def _build_v_coil_radiator() -> bd.Compound:
    """High-density V-bank aluminum micro-channel heat exchanger + copper header manifolds."""
    # Occupies Y in [-460, +560], Z in [990, 2410], angled cleanly into a V-bank behind the fans
    # Two vertical radiator banks angled at +/- 16 deg around Z, centered at Y = +60, X = +/- 230
    parts = []
    for side, sx, rot_z in (("left", -235.0, -16.0), ("right", 235.0, 16.0)):
        # Finned core slab: 72 mm thick, 940 mm long along Y, 1340 mm tall
        core = bd.Pos(sx, 50.0, 1700.0) * bd.Rot(0, 0, rot_z) * bd.Box(68.0, 900.0, 1320.0)
        core.label = f"radiator_core_{side}"
        core.material = metals.aluminum()
        parts.append(core)

        # Top & bottom extruded aluminum collector tanks
        top_tank = bd.Pos(sx, 50.0, 2384.0) * bd.Rot(0, 0, rot_z) * bd.Box(86.0, 916.0, 48.0)
        bot_tank = bd.Pos(sx, 50.0, 1016.0) * bd.Rot(0, 0, rot_z) * bd.Box(86.0, 916.0, 48.0)
        tanks = (top_tank + bot_tank)
        tanks.label = f"radiator_headers_{side}"
        tanks.material = materials.anodized("#AEB6BF")
        parts.append(tanks)

    # Rear V-apex seal baffle closing the back edge of the V-coil at Y = +530
    apex = _box_range(-115.0, 115.0, 515.0, 545.0, 995.0, 2405.0)
    apex.label = "radiator_apex_baffle"
    apex.material = materials.powder_coat(spec.COLOR_CHARCOAL, finish="matte")
    parts.append(apex)

    # Copper refrigerant supply/return risers dropping cleanly from lower radiator header tanks
    # (Z = 992) through mid-deck grommet holes and elbowing cleanly into the main headers (Y = 528)
    pipe_l = (
        bd.Pos(-120.0, 454.0, 731.0) * bd.Cylinder(17.0, 522.0)
        + bd.Pos(-120.0, 491.0, 470.0) * bd.Rot(90, 0, 0) * bd.Cylinder(17.0, 74.0)
    ).solid()
    pipe_r = (
        bd.Pos(120.0, 454.0, 821.0) * bd.Cylinder(17.0, 342.0)
        + bd.Pos(120.0, 491.0, 650.0) * bd.Rot(90, 0, 0) * bd.Cylinder(17.0, 74.0)
    ).solid()
    pipes = bd.Compound(children=[pipe_l, pipe_r], label="radiator_copper_risers")
    for p in pipes.children:
        p.material = materials.bare_copper()
    parts.append(pipes)

    return bd.Compound(children=parts, label="v_coil_radiator")


def _build_heat_pump_machinery() -> bd.Compound:
    """Lower deck heat-pump hardware (Z in [284, 938]): compressors, Octovalve supermanifold, tank, headers."""
    z_base = spec.BAY_Z_MIN + 24.0   # 284.0 (top of base mounting tray)
    parts = []

    # 1. Dual vertical variable-speed hermetic scroll compressors (front-left)
    for idx, cx in enumerate((-325.0, -95.0), start=1):
        foot = bd.Pos(cx, -410.0, z_base + 10.0) * bd.Box(220.0, 220.0, 20.0)
        body = bd.Pos(cx, -410.0, z_base + 226.0) * bd.Cylinder(102.0, 424.0)
        dome = bd.Pos(cx, -410.0, z_base + 440.0) * bd.Cylinder(94.0, 36.0)
        comp = (foot + body + dome).solid()
        comp.label = f"scroll_compressor_{idx}"
        comp.material = materials.powder_coat("#1E232A", finish="gloss")
        parts.append(comp)

        # Copper discharge stub rising cleanly from compressor top (Z = 742 to 836)
        stub = bd.Pos(cx, -410.0, z_base + 505.0) * bd.Cylinder(15.0, 94.0)
        stub.label = f"compressor_stub_{idx}"
        stub.material = materials.bare_copper()
        parts.append(stub)

    # 2. Tesla Octovalve-style Cast Aluminum Supermanifold (front-right, centerpiece of Megapack 3!)
    #    Mounted on crisp support pedestals at X in [95, 425], Y in [-565, -315], Z in [470, 740]
    ped_l = _box_range(120.0, 156.0, -540.0, -340.0, z_base, 488.0)
    ped_r = _box_range(364.0, 400.0, -540.0, -340.0, z_base, 488.0)
    manifold_blk = _box_range(95.0, 425.0, -565.0, -315.0, 470.0, 740.0)
    manifold_blk = manifold_blk.chamfer(8.0, None, manifold_blk.edges())
    # Three rotary stepper valve actuator bosses on the front face (fused cleanly past chamfer)
    actuators = [
        bd.Pos(ax, -584.0, 605.0) * bd.Rot(90, 0, 0) * bd.Cylinder(38.0, 66.0)
        for ax in (165.0, 260.0, 355.0)
    ]
    supermanifold = ped_l + ped_r + manifold_blk
    for act in actuators:
        supermanifold = supermanifold + act
    supermanifold = supermanifold.solid()
    supermanifold.label = "octovalve_supermanifold"
    supermanifold.material = materials.anodized("#2E3540")
    parts.append(supermanifold)

    # Brazed-plate stainless liquid-to-refrigerant chiller block bolted atop the supermanifold
    chiller = _box_range(135.0, 385.0, -520.0, -360.0, 740.0, 890.0)
    chiller.label = "brazed_plate_chiller"
    chiller.material = materials.brushed()
    parts.append(chiller)

    # Dual cylindrical brushless glycol circulation pumps tucked cleanly under the supermanifold
    for idx, py in enumerate((-510.0, -370.0), start=1):
        pump = bd.Pos(260.0, py, z_base + 78.0) * bd.Rot(0, 90, 0) * bd.Cylinder(58.0, 180.0)
        pump.label = f"coolant_pump_{idx}"
        pump.material = materials.anodized("#46505C")
        parts.append(pump)

    # 3. Glycol Expansion & Deaeration Reservoir Tank (rear-left, X in [-420, -90], Y in [80, 400])
    tank_legs = _box_range(-400.0, -110.0, 100.0, 380.0, z_base, z_base + 76.0)
    tank_body = _box_range(-420.0, -90.0, 80.0, 400.0, z_base + 56.0, 815.0)
    tank_body = tank_body.chamfer(14.0, None, tank_body.edges())
    tank_cap = bd.Pos(-255.0, 240.0, 830.0) * bd.Cylinder(42.0, 50.0)
    tank = (tank_legs + tank_body + tank_cap).solid()
    tank.label = "glycol_expansion_tank"
    tank.material = materials.powder_coat("#D0D7DF", finish="satin")
    parts.append(tank)

    # 4. Streamlined Main Coolant Supply & Return Distribution Headers + T-junction feeders
    supply_pipe = (
        bd.Pos(0.0, 560.0, 470.0) * bd.Rot(0, 90, 0) * bd.Cylinder(32.0, 1000.0)
        + bd.Pos(260.0, 140.0, 470.0) * bd.Rot(90, 0, 0) * bd.Cylinder(24.0, 860.0)
    ).solid()
    supply_pipe.label = "main_coolant_supply_header"
    supply_pipe.material = materials.powder_coat(spec.COLOR_COOLANT_BLUE, finish="satin")
    parts.append(supply_pipe)

    return_pipe = (
        bd.Pos(0.0, 560.0, 650.0) * bd.Rot(0, 90, 0) * bd.Cylinder(32.0, 1000.0)
        + bd.Pos(355.0, 140.0, 650.0) * bd.Rot(90, 0, 0) * bd.Cylinder(24.0, 860.0)
    ).solid()
    return_pipe.label = "main_coolant_return_header"
    return_pipe.material = materials.brushed()
    parts.append(return_pipe)

    return bd.Compound(children=parts, label="heat_pump_machinery")


@model
def thermal_bay():
    """Complete center heat-pump thermal management bay (Bay 4) for Tesla Megapack 3."""
    rack = _build_structural_rack()
    fans = _build_fan_bulkhead_and_fans()
    rad = _build_v_coil_radiator()
    machinery = _build_heat_pump_machinery()
    return bd.Compound(children=[rack, fans, rad, machinery], label="thermal_bay")


if __name__ == "__main__":
    thermal_bay()
