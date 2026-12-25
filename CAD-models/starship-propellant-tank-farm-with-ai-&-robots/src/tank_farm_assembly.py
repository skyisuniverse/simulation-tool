"""Full Starbase Autonomous Starship Propellant Tank Farm Root Assembly
(Project CRYO-AUTON, 1:1 scale, mm, +Z up).

Composes all cryogenic storage, subcooling, pumping, flare, blast containment,
AI command, humanoid robotics Bot-Bay, sensor masts, overhead robotic gantry,
and 6 deployed cryo-hardened humanoid robots into one verified Starbase facility.

Models:
- starbase_tank_farm: Full 104 m x 72 m x 32 m automated propellant tank farm
- humanoid_valve_station_scene: Focused close-up assembly of CRYO-BOT-01 operating the LOX valve manifold
- bot_bay_and_cortex_scene: Focused close-up assembly of the South AI Cortex Bunker & Humanoid Bot-Bay
"""

import build123d as bd
from cad import model
from cad.build123d import animation

from automation_hub import (
    ai_cortex_bunker,
    deluge_pump_house,
    maintenance_gantry,
    robot_bot_bay,
    sensor_mast,
)
from constants import (
    BOT_BAY_FLOOR_Z,
    BOT_BAY_POS,
    CORTEX_POS,
    DELUGE_POS,
    FLARE_POS,
    GANTRY_CENTER_X,
    LCH4_BULLET_POSITIONS,
    LCH4_MANIFOLD_POS,
    LCH4_PUMP_POSITIONS,
    LCH4_VTANK_POSITIONS,
    LN2_BULLET_POSITIONS,
    LOX_MANIFOLD_POS,
    LOX_PUMP_POSITIONS,
    LOX_VTANK_POSITIONS,
    OLM_CATWALK_Z,
    SENSOR_MAST_POSITIONS,
    VAPORIZER_POSITIONS,
)
from cryo_humanoid import (
    cryo_humanoid,
    cryo_humanoid_charging_pose,
    cryo_humanoid_scan_pose,
    cryo_humanoid_valve_pose,
)
from cryo_tanks import (
    ambient_vaporizer_bank,
    horizontal_lch4_bullet,
    horizontal_ln2_bullet,
    vertical_lch4_tank,
    vertical_lox_tank,
)
from process_skids import (
    flare_stack,
    lch4_pump_skid,
    lch4_valve_manifold,
    lox_pump_skid,
    lox_valve_manifold,
)
from site_infrastructure import (
    cryo_pipe_rack_and_olm_bridge,
    site_pad_and_berms,
)


def _place(shape, x: float, y: float, z: float = 0.0, yaw: float = 0.0, label: str = ""):
    placed = bd.Pos(x, y, z) * bd.Rot(0.0, 0.0, yaw) * shape
    if label:
        placed.label = label
    return placed


@model
def starbase_tank_farm():
    """Complete 104 m x 72 m Autonomous Starbase Propellant Tank Farm."""
    # 1. Civil foundation, central blast wall, LOX/LCH4 berms & OLM cryogenic pipe rack
    civil = site_pad_and_berms().shape
    pipe_rack = cryo_pipe_rack_and_olm_bridge().shape

    # 2. West LOX / LN2 Oxidizer & Subcooling Sector
    lox_tank_proto = vertical_lox_tank().shape
    lox_tanks = bd.Compound(
        children=[
            _place(lox_tank_proto, x, y, 0.0, 0.0, f"lox_tank_{i}")
            for i, (x, y) in enumerate(LOX_VTANK_POSITIONS, start=1)
        ],
        label="lox_vertical_tanks",
    )

    ln2_bullet_proto = horizontal_ln2_bullet().shape
    ln2_bullets = bd.Compound(
        children=[
            _place(ln2_bullet_proto, x, y, 0.0, 0.0, f"ln2_subcooler_bullet_{i}")
            for i, (x, y) in enumerate(LN2_BULLET_POSITIONS, start=1)
        ],
        label="ln2_subcooler_bullets",
    )

    lox_skid_proto = lox_pump_skid().shape
    lox_pumps = bd.Compound(
        children=[
            _place(lox_skid_proto, x, y, 0.0, 0.0, f"lox_pump_skid_{i}")
            for i, (x, y) in enumerate(LOX_PUMP_POSITIONS, start=1)
        ],
        label="lox_pump_skids",
    )
    lox_manifold = _place(
        lox_valve_manifold().shape,
        LOX_MANIFOLD_POS[0],
        LOX_MANIFOLD_POS[1],
        0.0,
        0.0,
        "lox_valve_manifold",
    )

    # Overhead articulated robotic maintenance gantry straddling West LOX Pump Bay
    # Runway Y spans [-13000, +13000] centered -> at Y = +4500 spans [-8500, +17500]
    gantry = _place(
        maintenance_gantry().shape,
        GANTRY_CENTER_X,
        4_500.0,
        0.0,
        0.0,
        "lox_maintenance_gantry",
    )

    # 3. East LCH4 (Liquid Methane) Fuel Sector
    lch4_tank_proto = vertical_lch4_tank().shape
    lch4_tanks = bd.Compound(
        children=[
            _place(lch4_tank_proto, x, y, 0.0, 0.0, f"lch4_tank_{i}")
            for i, (x, y) in enumerate(LCH4_VTANK_POSITIONS, start=1)
        ],
        label="lch4_vertical_tanks",
    )

    lch4_bullet_proto = horizontal_lch4_bullet().shape
    lch4_bullets = bd.Compound(
        children=[
            _place(lch4_bullet_proto, x, y, 0.0, 0.0, f"lch4_recond_bullet_{i}")
            for i, (x, y) in enumerate(LCH4_BULLET_POSITIONS, start=1)
        ],
        label="lch4_recondenser_bullets",
    )

    lch4_skid_proto = lch4_pump_skid().shape
    lch4_pumps = bd.Compound(
        children=[
            _place(lch4_skid_proto, x, y, 0.0, 0.0, f"lch4_pump_skid_{i}")
            for i, (x, y) in enumerate(LCH4_PUMP_POSITIONS, start=1)
        ],
        label="lch4_pump_skids",
    )
    lch4_manifold = _place(
        lch4_valve_manifold().shape,
        LCH4_MANIFOLD_POS[0],
        LCH4_MANIFOLD_POS[1],
        0.0,
        0.0,
        "lch4_valve_manifold",
    )

    # Ambient finned vaporizer banks (2 West LOX/LN2, 1 East GCH4)
    vap_proto = ambient_vaporizer_bank().shape
    vaporizers = bd.Compound(
        children=[
            _place(vap_proto, x, y, 0.0, 0.0, f"vaporizer_bank_{i}")
            for i, (x, y, _fluid) in enumerate(VAPORIZER_POSITIONS, start=1)
        ],
        label="ambient_vaporizer_banks",
    )

    # 32 m Methane Boil-Off & Emergency Detank Flare Stack
    flare = _place(flare_stack().shape, FLARE_POS[0], FLARE_POS[1], 0.0, 0.0, "methane_flare_stack")

    # 4. South AI Command, Deluge & Humanoid Bot-Bay Sector
    cortex = _place(ai_cortex_bunker().shape, CORTEX_POS[0], CORTEX_POS[1], 0.0, 0.0, "ai_cortex_bunker")
    deluge = _place(deluge_pump_house().shape, DELUGE_POS[0], DELUGE_POS[1], 0.0, 0.0, "deluge_pump_house")
    bot_bay = _place(robot_bot_bay().shape, BOT_BAY_POS[0], BOT_BAY_POS[1], 0.0, 0.0, "robot_bot_bay")

    # 4 Corner Smart Multi-Spectral Sensor & UWB Localization Masts
    mast_proto = sensor_mast().shape
    sensor_masts = bd.Compound(
        children=[
            _place(mast_proto, x, y, 0.0, 0.0, f"sensor_mast_{i}")
            for i, (x, y) in enumerate(SENSOR_MAST_POSITIONS, start=1)
        ],
        label="multispectral_sensor_masts",
    )

    # 5. Six Deployed Cryo-Hardened Autonomous Humanoid Robots (CRYO-BOT-01 .. 06)
    bot_valve = cryo_humanoid_valve_pose().shape
    bot_scan = cryo_humanoid_scan_pose().shape
    bot_charge = cryo_humanoid_charging_pose().shape
    bot_patrol = cryo_humanoid().shape

    humanoids = bd.Compound(
        children=[
            # Operating LOX Valve Manifold #2 handwheel (standing on manifold deck Z = 220)
            _place(bot_valve, -10_550.0, -14_180.0, 220.0, 0.0, "cryo_bot_01_lox_valve"),
            # Operating LCH4 Valve Manifold #3 handwheel (standing on manifold deck Z = 220)
            _place(bot_valve, 10_550.0, -14_180.0, 220.0, 0.0, "cryo_bot_02_lch4_valve"),
            # Thermal/acoustic inspection of LOX Pump Skid #1 (facing -X)
            _place(bot_scan, -6_200.0, 11_000.0, 0.0, 90.0, "cryo_bot_03_lox_pump"),
            # Thermal/FLIR scan of LCH4 Vertical Tank instrumentation corridor (facing +X)
            _place(bot_scan, 15_900.0, 9_500.0, 0.0, -90.0, "cryo_bot_04_lch4_tank"),
            # Live articulated patrol on elevated OLM Quick-Disconnect catwalk (Z = 4320)
            _place(bot_patrol, 0.0, 29_500.0, OLM_CATWALK_Z + 120.0, 0.0, "cryo_bot_05_qd_bridge"),
            # Inductive charging & Ex-p N2 recharge on Stall 2 pad inside Bot-Bay (Z = 360)
            _place(bot_charge, BOT_BAY_POS[0] - 1_800.0, BOT_BAY_POS[1] - 2_000.0, BOT_BAY_FLOOR_Z + 60.0, 0.0, "cryo_bot_06_bot_bay"),
        ],
        label="cryo_humanoid_fleet",
    )

    farm = bd.Compound(
        children=[
            civil,
            pipe_rack,
            lox_tanks,
            ln2_bullets,
            lox_pumps,
            lox_manifold,
            gantry,
            lch4_tanks,
            lch4_bullets,
            lch4_pumps,
            lch4_manifold,
            vaporizers,
            flare,
            cortex,
            deluge,
            bot_bay,
            sensor_masts,
            humanoids,
        ],
        label="starbase_tank_farm",
    )

    # Showcase animation for GLB export (drives overhead gantry + catwalk & valve humanoid joints)
    bot5_neck = "starbase_tank_farm/cryo_humanoid_fleet/cryo_bot_05_qd_bridge/cryo_torso:neck_yaw"
    bot5_sh_r = "starbase_tank_farm/cryo_humanoid_fleet/cryo_bot_05_qd_bridge/cryo_torso:shoulder_r"
    bot5_el_r = "starbase_tank_farm/cryo_humanoid_fleet/cryo_bot_05_qd_bridge/upper_arm_right:elbow_r"
    show = animation(farm, "autonomous_ops_showcase", duration=6.0)
    show.pose(
        at={
            0.0: {
                "bridge_y": 6_500.0,
                "trolley_x": 1_350.0,
                bot5_neck: -35.0,
                bot5_sh_r: 35.0,
                bot5_el_r: 50.0,
            },
            3.0: {
                "bridge_y": -6_500.0,
                "trolley_x": -1_350.0,
                bot5_neck: 35.0,
                bot5_sh_r: 55.0,
                bot5_el_r: 65.0,
            },
            6.0: {
                "bridge_y": 6_500.0,
                "trolley_x": 1_350.0,
                bot5_neck: -35.0,
                bot5_sh_r: 35.0,
                bot5_el_r: 50.0,
            },
        }
    )
    return farm


@model
def humanoid_valve_station_scene():
    """Focused close-up scene: CRYO-BOT-01 autonomously operating the LOX valve manifold."""
    manifold = lox_valve_manifold().shape
    bot = _place(cryo_humanoid_valve_pose().shape, -550.0, -1_180.0, 220.0, 0.0, "cryo_bot_01")
    return bd.Compound(children=[manifold, bot], label="humanoid_valve_station_scene")


@model
def bot_bay_and_cortex_scene():
    """Focused close-up scene: South AI Cortex Bunker, Deluge House, Bot-Bay & docked CRYO-BOT."""
    cortex = _place(ai_cortex_bunker().shape, -18_000.0, 0.0, 0.0, 0.0, "ai_cortex_bunker")
    deluge = _place(deluge_pump_house().shape, 0.0, -500.0, 0.0, 0.0, "deluge_pump_house")
    bot_bay = _place(robot_bot_bay().shape, 17_000.0, 0.0, 0.0, 0.0, "robot_bot_bay")
    bot = _place(
        cryo_humanoid_charging_pose().shape,
        17_000.0 - 1_800.0,
        -2_000.0,
        BOT_BAY_FLOOR_Z + 60.0,
        0.0,
        "cryo_bot_06_docked",
    )
    bot_exit = _place(
        cryo_humanoid().shape,
        17_000.0 + 1_800.0,
        3_200.0,
        BOT_BAY_FLOOR_Z,
        0.0,
        "cryo_bot_07_deploying",
    )
    return bd.Compound(
        children=[cortex, deluge, bot_bay, bot, bot_exit],
        label="bot_bay_and_cortex_scene",
    )


if __name__ == "__main__":
    starbase_tank_farm()
    humanoid_valve_station_scene()
    bot_bay_and_cortex_scene()
