"""Automation, AI Command, Humanoid Robotics Hub, and Sensing Infrastructure
for the Autonomous Starbase Propellant Tank Farm.

Models (1:1 scale, mm, +Z up, seated at Z = 0):
- ai_cortex_bunker: Blast-hardened AI edge-compute & SIL-3 PLC bunker
- robot_bot_bay: Open-bay 4-stall cryo-humanoid charging & Ex-p N2 airlock hangar
- deluge_pump_house: Water deluge & cryo fire-suppression header station
- sensor_mast: 16 m multi-spectral FLIR/LiDAR/TDLAS methane & UWB beacon tower
- maintenance_gantry: Articulated overhead robotic crane gantry (bridge + trolley LinearJoints)
"""

import build123d as bd
from bd_materials import metals, plastics
from cad import model
from cad.build123d import (
    configuration_sequence,
    materials,
    mechanism_state,
)

from constants import (
    BOT_BAY_FLOOR_Z,
    COLORS,
    GANTRY_RAIL_Z,
    GANTRY_SPAN_X,
    SENSOR_MAST_HEIGHT,
)


def _concrete_mat(hex_color: str):
    mat = plastics.phenolic()
    mat.pbr = mat.pbr.override(roughness=0.88, metalness=0.0)
    return mat, hex_color


def _build_ai_cortex_bunker() -> bd.Compound:
    """Blast-hardened AI Edge-Compute & Hard-Wired SIL-3 SCADA Bunker (14 m x 8.4 m)."""
    # 1. Lower vertical concrete bunker walls (Z = 0 .. 2900) + sloped blast crown (Z = 2900 .. 4300)
    lower = bd.Box(
        14_000.0,
        7_600.0,
        2_900.0,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    # Ruled frustum top blast cap (Z = 2900 -> 4300)
    f_bot = bd.Plane.XY.offset(2_900.0) * bd.Rectangle(14_000.0, 7_600.0)
    f_top = bd.Plane.XY.offset(4_300.0) * bd.Rectangle(12_400.0, 6_000.0)
    cap = bd.loft([f_bot, f_top], ruled=True)
    bunker_body = lower + cap
    bunker_body.label = "cortex_concrete_shell"
    bunker_body.material, bunker_body.color = _concrete_mat(COLORS["concrete_berm"])

    # 2. North armored airlock portal projecting flush from Y = +3800 to +4200
    portal = bd.Pos(0, 3_802.0, 0) * bd.Box(
        3_200.0,
        396.0,
        2_650.0,
        align=(bd.Align.CENTER, bd.Align.MIN, bd.Align.MIN),
    )
    portal.label = "blast_airlock_door"
    portal.material = materials.powder_coat(COLORS["steel_dark"], finish="satin")

    # 3. Glowing AI Cortex telemetry light bar mounted flush on North facade (Y = +3802, Z = 2720)
    ai_bar_l = bd.Pos(-4_200.0, 3_804.0, 2_400.0) * bd.Box(
        3_800.0,
        50.0,
        140.0,
        align=(bd.Align.CENTER, bd.Align.MIN, bd.Align.CENTER),
    )
    ai_bar_r = bd.Pos(4_200.0, 3_804.0, 2_400.0) * bd.Box(
        3_800.0,
        50.0,
        140.0,
        align=(bd.Align.CENTER, bd.Align.MIN, bd.Align.CENTER),
    )
    ai_bars = bd.Compound(children=[ai_bar_l, ai_bar_r], label="cortex_status_bars")
    ai_bar_l.label, ai_bar_r.label = "status_bar_west", "status_bar_east"
    for bar in (ai_bar_l, ai_bar_r):
        bar.material = materials.led_lens(COLORS["ai_cyan"], diffused=True)

    # 4. Rooftop dual GPU cluster liquid-cooling chiller skids (flush on Z = 4300)
    chillers = []
    for cx, side in ((-3_800.0, "west"), (3_800.0, "east")):
        ch_box = bd.Pos(cx, 0, 4_300.0) * bd.Box(
            3_100.0,
            2_500.0,
            1_050.0,
            align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
        )
        fan_1 = bd.Pos(cx - 750.0, 0, 5_350.0) * bd.Cylinder(
            520.0,
            220.0,
            align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
        )
        fan_2 = bd.Pos(cx + 750.0, 0, 5_350.0) * bd.Cylinder(
            520.0,
            220.0,
            align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
        )
        ch = ch_box + [fan_1, fan_2]
        ch.label = f"gpu_chiller_{side}"
        ch.material = materials.powder_coat(COLORS["bunker_slate"], finish="satin")
        chillers.append(ch)

    # 5. Central rooftop phased-array Starlink / mesh telemetry radome (Z = 4300 .. 6200)
    radome_ped = bd.Pos(0, 0, 4_300.0) * bd.Cylinder(
        1_050.0,
        700.0,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    radome_ped.label = "radome_pedestal"
    radome_ped.material = materials.powder_coat(COLORS["steel_structural"], finish="satin")

    radome = bd.Pos(0, 0, 5_002.0) * bd.Sphere(1_020.0)
    # Trim lower hemisphere below Z = 5002 cleanly
    radome = radome - bd.Pos(0, 0, 3_502.0) * bd.Box(
        2_400.0,
        2_400.0,
        1_500.0,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    radome.label = "starlink_mesh_radome"
    radome.material = materials.powder_coat(COLORS["cryo_white"], finish="satin")

    # 6. SIL-3 Hardwired Emergency Shutdown (ESD) Comms Spire (at X = -5500, Y = -1800, Z = 4300..7500)
    spire_mast = bd.Pos(-5_400.0, -1_800.0, 4_300.0) * bd.Cylinder(
        110.0,
        2_900.0,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    spire_mast.label = "esd_comms_mast"
    spire_mast.material = metals.stainless()
    spire_mast.color = COLORS["stainless_bright"]

    spire_beacon = bd.Pos(-5_400.0, -1_800.0, 7_202.0) * bd.Cylinder(
        140.0,
        300.0,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    spire_beacon.label = "sil3_status_beacon"
    spire_beacon.material = materials.led_lens(COLORS["ai_cyan"], diffused=True)

    return bd.Compound(
        children=[
            bunker_body,
            portal,
            ai_bars,
            *chillers,
            radome_ped,
            radome,
            spire_mast,
            spire_beacon,
        ],
        label="ai_cortex_bunker",
    )


def _build_robot_bot_bay() -> bd.Compound:
    """Open-bay 4-stall Cryo-Humanoid Charging, Tool-Swap & Ex-p N2 Airlock Hangar (16 m x 8.4 m)."""
    floor_h = BOT_BAY_FLOOR_Z  # 300 mm

    # 1. Elevated floor slab (Z = 0 .. 300) + sloped North egress ramp (Y = +4200 .. +5300)
    slab = bd.Box(
        16_000.0,
        8_400.0,
        floor_h,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    # Build smooth triangular ramp along X using Plane.YZ extruded along X
    with bd.BuildPart() as ramp_bp:
        with bd.BuildSketch(bd.Plane.YZ):
            bd.Polygon((4_200.0, 0.0), (5_300.0, 0.0), (4_200.0, floor_h))
        bd.extrude(amount=14_800.0, both=True)
    # Note: both=True extrudes +-14800 (29600!), so use 7400 for 14800 total width!
    with bd.BuildPart() as ramp_bp2:
        with bd.BuildSketch(bd.Plane.YZ):
            bd.Polygon((4_200.0, 0.0), (5_300.0, 0.0), (4_200.0, floor_h))
        bd.extrude(amount=7_400.0, both=True)
    floor_asm = slab + ramp_bp2.part
    floor_asm.label = "bot_bay_floor_ramp"
    floor_asm.material, floor_asm.color = _concrete_mat(COLORS["concrete_dark"])

    # 2. Hangar U-shaped shell (back wall, west/east side walls, roof canopy, front bay pillars)
    back_wall = bd.Pos(0, -3_950.0, floor_h) * bd.Box(
        16_000.0,
        500.0,
        4_800.0,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    west_wall = bd.Pos(-7_750.0, 250.0, floor_h) * bd.Box(
        500.0,
        7_900.0,
        4_800.0,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    east_wall = bd.Pos(7_750.0, 250.0, floor_h) * bd.Box(
        500.0,
        7_900.0,
        4_800.0,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    roof = bd.Pos(0, 0, floor_h + 4_800.0) * bd.Box(
        16_400.0,
        8_800.0,
        500.0,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    pillars = [
        bd.Pos(px, 3_950.0, floor_h)
        * bd.Box(
            360.0,
            360.0,
            4_800.0,
            align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
        )
        for px in (-3_600.0, 0.0, 3_600.0)
    ]
    hangar = back_wall + [west_wall, east_wall, roof, *pillars]
    hangar.label = "bot_bay_hangar_shell"
    hangar.material = materials.powder_coat(COLORS["bunker_slate"], finish="satin")

    # Bright cyan LED fascia strip across the front roof beam (Y = +4404, Z = 5350)
    fascia = bd.Pos(0, 4_404.0, floor_h + 5_050.0) * bd.Box(
        15_400.0,
        40.0,
        160.0,
        align=(bd.Align.CENTER, bd.Align.MIN, bd.Align.CENTER),
    )
    fascia.label = "bot_bay_ai_fascia"
    fascia.material = materials.led_lens(COLORS["ai_cyan"], diffused=True)

    # 3. Four Inductive Charging Pads & Telemetry Docking Spines along Back Wall
    # Stall centers: X = -5400, -1800, +1800, +5400; docking spine at Y = -3350, pad at Y = -2200
    stalls = []
    for idx, sx in enumerate((-5_400.0, -1_800.0, 1_800.0, 5_400.0), start=1):
        pad = bd.Pos(sx, -2_000.0, floor_h) * bd.Box(
            1_800.0,
            1_600.0,
            60.0,
            align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
        )
        spine = bd.Pos(sx, -3_250.0, floor_h) * bd.Box(
            750.0,
            520.0,
            2_100.0,
            align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
        )
        dock = pad + spine
        dock.label = f"charging_dock_{idx}"
        dock.material = materials.powder_coat(COLORS["steel_dark"], finish="satin")

        glow = bd.Pos(sx, -2_986.0, floor_h + 1_850.0) * bd.Box(
            540.0,
            24.0,
            110.0,
            align=(bd.Align.CENTER, bd.Align.MIN, bd.Align.CENTER),
        )
        glow.label = f"dock_status_led_{idx}"
        glow.material = materials.led_lens(COLORS["ai_cyan"], diffused=True)
        stalls.extend([dock, glow])

    # 4. Warm-N2 Defrost & Ex-p Airlock Purge Hood over Stall 1 (X = -5400, Z = 3200..5100)
    hood = bd.Pos(-5_400.0, -1_800.0, floor_h + 2_900.0) * bd.Box(
        2_800.0,
        2_800.0,
        1_896.0,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    hood.label = "warm_n2_defrost_hood"
    hood.material = materials.powder_coat(COLORS["ln2_teal"], finish="satin")

    # 5. Automated Cryo-Tool & Hot-Swap Battery Rack along East wall (X = +6800, Y = +800)
    tool_rack = bd.Pos(6_900.0, 800.0, floor_h) * bd.Box(
        950.0,
        4_200.0,
        2_200.0,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    tool_rack.label = "battery_tool_swap_rack"
    tool_rack.material = materials.powder_coat(COLORS["safety_yellow"], finish="satin")

    return bd.Compound(
        children=[floor_asm, hangar, fascia, *stalls, hood, tool_rack],
        label="robot_bot_bay",
    )


def _build_deluge_pump_house() -> bd.Compound:
    """Water Deluge & Cryogenic Fire-Suppression Pump House (8.0 m x 6.4 m x 4.4 m)."""
    body = bd.Box(
        8_000.0,
        6_400.0,
        3_800.0,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    body.label = "deluge_building"
    body.material, body.color = _concrete_mat(COLORS["concrete_berm"])

    # Red fire-suppression header band & roof water monitor turret (Z = 3800 .. 4400)
    roof_cap = bd.Pos(0, 0, 3_800.0) * bd.Box(
        8_200.0,
        6_600.0,
        450.0,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    roof_cap.label = "deluge_red_fascia"
    roof_cap.material = materials.powder_coat(COLORS["deluge_red"], finish="satin")

    # Twin pressurized deluge accumulator tanks on top (Z = 4250 .. 5400)
    tanks = []
    for tx, side in ((-2_000.0, "west"), (2_000.0, "east")):
        t = bd.Pos(tx, 0, 4_850.0) * bd.Rot(90, 0, 0) * bd.Cylinder(580.0, 4_200.0)
        t.label = f"deluge_accumulator_{side}"
        t.material = materials.powder_coat(COLORS["deluge_red"], finish="satin")
        tanks.append(t)

    return bd.Compound(children=[body, roof_cap, *tanks], label="deluge_pump_house")


def _build_sensor_mast() -> bd.Compound:
    """16 m Smart Multi-Spectral FLIR/LiDAR/TDLAS Methane & UWB Localization Mast."""
    plinth = bd.Box(
        2_000.0,
        2_000.0,
        600.0,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    plinth.label = "mast_plinth"
    plinth.material, plinth.color = _concrete_mat(COLORS["concrete_dark"])

    pole = bd.Pos(0, 0, 600.0) * bd.Cone(
        280.0,
        140.0,
        SENSOR_MAST_HEIGHT - 2_000.0,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    pole.label = "mast_column"
    pole.material = metals.stainless()
    pole.color = COLORS["stainless_brushed"]

    # Edge-AI telemetry cabinet mounted on lower mast (Z = 1200 .. 2200, Y = -280 .. -700)
    cab = bd.Pos(0, -520.0, 1_200.0) * bd.Box(
        700.0,
        440.0,
        1_000.0,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    cab.label = "mast_edge_box"
    cab.material = materials.powder_coat(COLORS["steel_dark"], finish="satin")

    # Upper multi-spectral sensor platform (Z = 14600 .. 15450)
    z_top = SENSOR_MAST_HEIGHT - 1_400.0
    plat = bd.Pos(0, 0, z_top) * bd.Cylinder(
        680.0,
        180.0,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    lidar = bd.Pos(0, 0, z_top + 180.0) * bd.Cylinder(
        260.0,
        520.0,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    flir_bar = bd.Pos(0, 0, z_top + 420.0) * bd.Box(1_450.0, 220.0, 220.0)
    crown = plat + [lidar, flir_bar]
    crown.label = "multispectral_sensor_crown"
    crown.material = materials.powder_coat(COLORS["cryo_white"], finish="satin")

    # Top glowing cyan UWB/5G RTK beacon dome (Z = 15302 .. 15850)
    beacon = bd.Pos(0, 0, z_top + 704.0) * bd.Cylinder(
        180.0,
        520.0,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    beacon.label = "uwb_rtk_beacon"
    beacon.material = materials.led_lens(COLORS["ai_cyan"], diffused=True)

    return bd.Compound(children=[plinth, pole, cab, crown, beacon], label="sensor_mast")


def _build_maintenance_gantry() -> bd.Compound:
    """Articulated Overhead Heavy-Lift Robotic Maintenance Gantry (9.6 m span x 26 m runway).

    Collaborates with humanoid robots for heavy cryo-pump/valve lifts (>50 kg).
    LinearJoints:
    - bridge_y: travels along Y runway (-10000 .. +10000 mm)
    - trolley_x: travels along X bridge (-3200 .. +3200 mm)
    """
    half_span = GANTRY_SPAN_X / 2.0  # 4800 mm
    rail_z = GANTRY_RAIL_Z  # 9200 mm

    # 1. Fixed runway steel structure (8 columns + 2 longitudinal runway girders, Z = 0 .. 9200)
    runway_parts = []
    for sx in (-half_span, half_span):
        for cy in (-12_500.0, -4_200.0, 4_200.0, 12_500.0):
            col = bd.Pos(sx, cy, 0.0) * bd.Box(
                440.0,
                440.0,
                rail_z - 600.0,
                align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
            )
            foot = bd.Pos(sx, cy, 0.0) * bd.Box(
                760.0,
                760.0,
                160.0,
                align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
            )
            runway_parts.extend([col, foot])
        girder = bd.Pos(sx, 0.0, rail_z - 600.0) * bd.Box(
            500.0,
            26_000.0,
            600.0,
            align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
        )
        runway_parts.append(girder)
    runway = runway_parts[0] + runway_parts[1:]
    runway.label = "gantry_runway"
    runway.material = materials.powder_coat(COLORS["steel_structural"], finish="satin")

    # 2. Moving Twin-Girder Overhead Bridge (seated cleanly above rail_z at Z = 9208 .. 10050)
    truck_l = bd.Pos(-half_span, 0.0, rail_z + 8.0) * bd.Box(
        680.0,
        2_800.0,
        520.0,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    truck_r = bd.Pos(half_span, 0.0, rail_z + 8.0) * bd.Box(
        680.0,
        2_800.0,
        520.0,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    beam_s = bd.Pos(0.0, -900.0, rail_z + 528.0) * bd.Box(
        GANTRY_SPAN_X + 700.0,
        420.0,
        560.0,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    beam_n = bd.Pos(0.0, 900.0, rail_z + 528.0) * bd.Box(
        GANTRY_SPAN_X + 700.0,
        420.0,
        560.0,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    bridge = truck_l + [truck_r, beam_s, beam_n]
    bridge.label = "gantry_bridge"
    bridge.material = materials.powder_coat(COLORS["safety_yellow"], finish="satin")

    # 3. Moving Cryo-Hoist Trolley riding on top of bridge beams (Z = 10096 .. 10850) + central hoist drop
    trolley_deck = bd.Pos(0.0, 0.0, rail_z + 1_096.0) * bd.Box(
        1_900.0,
        2_300.0,
        540.0,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    # Central hoist drum & grapple hanging between the two bridge beams (Y in [-650, +650], Z = 7600 .. 10096)
    hoist_col = bd.Pos(0.0, 0.0, rail_z - 1_450.0) * bd.Cylinder(
        260.0,
        2_546.0,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    grapple = bd.Pos(0.0, 0.0, rail_z - 1_750.0) * bd.Box(
        1_100.0,
        1_100.0,
        300.0,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    trolley = trolley_deck + [hoist_col, grapple]
    trolley.label = "gantry_hoist_trolley"
    trolley.material = materials.powder_coat(COLORS["steel_dark"], finish="satin")

    # LinearJoint 1: bridge_y slides along +Y
    bridge_axis = bd.Axis((0.0, 0.0, rail_z + 8.0), (0.0, 1.0, 0.0))
    j_bridge = bd.LinearJoint(
        "bridge_y",
        runway,
        axis=bridge_axis,
        linear_range=(-10_000.0, 10_000.0),
    )
    bd.RigidJoint("bridge_y", bridge, bd.Location(bridge_axis.position))
    j_bridge.connect_to(bridge.joints["bridge_y"], position=5_500.0)

    # LinearJoint 2: trolley_x slides along +X (note: bridge was moved to Y=+5500, so define axis in bridge's current world frame!)
    trolley_axis = bd.Axis((0.0, 5_500.0, rail_z + 1_096.0), (1.0, 0.0, 0.0))
    j_trolley = bd.LinearJoint(
        "trolley_x",
        bridge,
        axis=trolley_axis,
        linear_range=(-3_200.0, 3_200.0),
    )
    # Move trolley to match bridge's initial Y = +5500 before connecting!
    trolley = bd.Pos(0.0, 5_500.0, 0.0) * trolley
    bd.RigidJoint("trolley_x", trolley, bd.Location(trolley_axis.position))
    j_trolley.connect_to(trolley.joints["trolley_x"], position=1_350.0)

    gantry = bd.Compound(children=[runway, bridge, trolley], label="maintenance_gantry")
    mechanism_state(gantry, "service_pump_north", bridge_y=6_500.0, trolley_x=1_350.0)
    mechanism_state(gantry, "service_pump_south", bridge_y=-6_500.0, trolley_x=-1_350.0)
    mechanism_state(gantry, "home_center", bridge_y=0.0, trolley_x=0.0)
    return configuration_sequence(
        gantry,
        "heavy_lift_patrol",
        [
            (0.0, "service_pump_north"),
            (3.0, "service_pump_south"),
            (6.0, "service_pump_north"),
        ],
    )


@model
def ai_cortex_bunker():
    return _build_ai_cortex_bunker()


@model
def robot_bot_bay():
    return _build_robot_bot_bay()


@model
def deluge_pump_house():
    return _build_deluge_pump_house()


@model
def sensor_mast():
    return _build_sensor_mast()


@model
def maintenance_gantry():
    return _build_maintenance_gantry()


if __name__ == "__main__":
    ai_cortex_bunker()
    robot_bot_bay()
    deluge_pump_house()
    sensor_mast()
    maintenance_gantry()
