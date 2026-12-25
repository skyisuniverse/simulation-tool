"""Starbase CRYO-BOT Gen-3: Cryo-Hardened Autonomous Humanoid Robot (1.85 m, 1:1 mm, +Z up).

Designed for fully autonomous operations in Starbase cryogenic propellant tank farms:
- Ex-p positive-pressure N2-purged dorsal electronics & hot-swap battery pack (ATEX Class I Div 1)
- Sculpted multi-layer cryo-kevlar & gold MLI thermal armor rated to -196 deg C splash
- Dual-arm torque-controlled cryo manipulators for manual valve override & QD coupling
- Panoramic stereo vision visor, chest FLIR thermal / LiDAR pod, ultrasonic leak-sniffer ears

Models:
- cryo_humanoid: Articulated robot with RevoluteJoints, named mechanism states, and inspect sequence
- cryo_humanoid_valve_pose / cryo_humanoid_scan_pose / cryo_humanoid_charging_pose: Posed instances
"""

import build123d as bd
from cad import model
from cad.build123d import (
    configuration_sequence,
    materials,
    mechanism_state,
    posed,
)

from constants import COLORS

# Key kinematic datums (robot standing centered at X=0, Y=0, boot soles Z=0, facing +Y)
SHOULDER_X = 286.0
SHOULDER_Z = 1_430.0
ELBOW_Z = 1_110.0
NECK_Z = 1_535.0


def _build_lower_body_and_torso() -> tuple:
    """Build grounded lower body, sculpted armored torso, chest sensor pod, and Ex-p pack."""
    parts = []

    # 1. Left & Right Cryo-Traction Boots + Articulated Legs (Z = 0 .. 945)
    for side, sx in (("left", -142.0), ("right", 142.0)):
        boot_raw = bd.Pos(sx, 28.0, 0.0) * bd.Box(
            124.0,
            262.0,
            102.0,
            align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
        )
        boot = boot_raw.fillet(22.0, boot_raw.edges().filter_by(bd.Axis.Z))
        ankle = bd.Pos(sx, 0.0, 102.0) * bd.Cylinder(
            48.0,
            48.0,
            align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
        )
        knee = bd.Pos(sx, 0.0, 520.0) * bd.Rot(0, 90, 0) * bd.Cylinder(58.0, 126.0)
        hip_link = bd.Pos(sx, 0.0, 900.0) * bd.Cylinder(
            54.0,
            55.0,
            align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
        )
        leg_frame = boot + [ankle, knee, hip_link]
        leg_frame.label = f"leg_{side}_frame"
        leg_frame.material = materials.powder_coat(COLORS["bot_frame"], finish="satin")

        # Tapered white cryo-kevlar shin guard (Z = 152 .. 462) and thigh armor (Z = 580 .. 898)
        shin = bd.Pos(sx, 4.0, 152.0) * bd.Cone(
            56.0,
            66.0,
            310.0,
            align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
        )
        thigh = bd.Pos(sx, 0.0, 580.0) * bd.Cone(
            66.0,
            78.0,
            318.0,
            align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
        )
        leg_armor = bd.Compound(children=[shin, thigh], label=f"leg_{side}_armor")
        shin.label = f"shin_{side}"
        thigh.label = f"thigh_{side}"
        for piece in (shin, thigh):
            piece.material = materials.powder_coat(COLORS["bot_armor"], finish="satin")

        parts.extend([leg_frame, leg_armor])

    # 2. Pelvis & Waist Actuator (Z = 955 .. 1125)
    pelvis_raw = bd.Pos(0.0, 0.0, 955.0) * bd.Box(
        365.0,
        208.0,
        118.0,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    pelvis = pelvis_raw.fillet(24.0, pelvis_raw.edges().filter_by(bd.Axis.Z))
    waist = bd.Pos(0.0, 0.0, 1_073.0) * bd.Cylinder(
        118.0,
        52.0,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    pelvis_asm = pelvis + waist
    pelvis_asm.label = "pelvis_waist"
    pelvis_asm.material = materials.powder_coat(COLORS["bot_frame"], finish="satin")
    parts.append(pelvis_asm)

    # 3. Sculpted Tapered Armored Cryo-Torso (Z = 1125 .. 1500) + Shoulder Mount Hubs
    t_bot = bd.Plane.XY.offset(1_125.0) * bd.RectangleRounded(325.0, 210.0, 35.0)
    t_mid = bd.Plane.XY.offset(1_320.0) * bd.RectangleRounded(425.0, 255.0, 42.0)
    t_top = bd.Plane.XY.offset(1_500.0) * bd.RectangleRounded(395.0, 230.0, 40.0)
    torso_core = bd.loft([t_bot, t_mid], ruled=True) + bd.loft([t_mid, t_top], ruled=True)

    # Shoulder mounting bosses extending to X = +-234 (clear of arm at +-286!)
    sh_boss_l = bd.Pos(-206.0, 0.0, SHOULDER_Z) * bd.Rot(0, -90, 0) * bd.Cylinder(
        50.0,
        28.0,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    sh_boss_r = bd.Pos(206.0, 0.0, SHOULDER_Z) * bd.Rot(0, 90, 0) * bd.Cylinder(
        50.0,
        28.0,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    torso = torso_core + [sh_boss_l, sh_boss_r]
    torso.label = "cryo_torso"
    torso.material = materials.powder_coat(COLORS["bot_armor"], finish="satin")
    parts.append(torso)

    # Gold MLI cryogenic thermal collar (Z = 1502 .. 1536, flush above torso top)
    collar = bd.Pos(0.0, 0.0, 1_502.0) * bd.Cylinder(
        92.0,
        34.0,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    collar.label = "thermal_collar"
    collar.material = materials.anodized(COLORS["bot_cryo_gold"])
    parts.append(collar)

    # 4. Chest Multi-Spectral LiDAR / FLIR Sensor Pod (flush outside chest Y = +130 .. +170)
    chest_pod_raw = bd.Pos(0.0, 130.0, 1_365.0) * bd.Box(
        186.0,
        40.0,
        106.0,
        align=(bd.Align.CENTER, bd.Align.MIN, bd.Align.CENTER),
    )
    chest_pod = chest_pod_raw.fillet(10.0, chest_pod_raw.edges().filter_by(bd.Axis.Y))
    chest_pod.label = "chest_sensor_pod"
    chest_pod.material = materials.powder_coat(COLORS["bot_frame"], finish="satin")

    chest_lens = bd.Pos(0.0, 172.0, 1_365.0) * bd.Box(
        138.0,
        12.0,
        34.0,
        align=(bd.Align.CENTER, bd.Align.MIN, bd.Align.CENTER),
    )
    chest_lens.label = "chest_lidar_lens"
    chest_lens.material = materials.led_lens(COLORS["ai_cyan"], diffused=True)
    parts.extend([chest_pod, chest_lens])

    # 5. Dorsal Ex-p Positive-Pressure N2 Purge & Heated Battery Backpack (Y = -305 .. -130)
    pack_raw = bd.Pos(0.0, -130.0, 1_145.0) * bd.Box(
        310.0,
        172.0,
        335.0,
        align=(bd.Align.CENTER, bd.Align.MAX, bd.Align.MIN),
    )
    pack_body = pack_raw.fillet(20.0, pack_raw.edges().filter_by(bd.Axis.Z))
    pack_body.label = "exp_battery_backpack"
    pack_body.material = materials.powder_coat(COLORS["steel_structural"], finish="satin")

    # Twin high-pressure N2 purge micro-cylinders mounted behind backpack (Y = -342)
    n2_l = bd.Pos(-78.0, -342.0, 1_170.0) * bd.Cylinder(
        38.0,
        270.0,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    n2_r = bd.Pos(78.0, -342.0, 1_170.0) * bd.Cylinder(
        38.0,
        270.0,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    n2_tanks = bd.Compound(children=[n2_l, n2_r], label="n2_purge_bottles")
    n2_l.label, n2_r.label = "n2_bottle_left", "n2_bottle_right"
    for b in (n2_l, n2_r):
        b.material = materials.powder_coat(COLORS["ln2_teal"], finish="satin")

    parts.extend([pack_body, n2_tanks])
    return parts, torso


def _build_head() -> bd.Compound:
    """Build sculpted aerospace sensor helmet with panoramic visor & Ex-d cyan status beacon."""
    neck_post = bd.Pos(0.0, 0.0, NECK_Z + 2.0) * bd.Cylinder(
        46.0,
        42.0,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    # Sculpted rounded aerospace helmet
    h_bot = bd.Plane.XY.offset(1_575.0) * bd.RectangleRounded(165.0, 185.0, 48.0)
    h_mid = bd.Plane.XY.offset(1_690.0) * bd.RectangleRounded(200.0, 224.0, 62.0)
    h_top = bd.Plane.XY.offset(1_800.0) * bd.RectangleRounded(155.0, 175.0, 52.0)
    helmet = bd.loft([h_bot, h_mid], ruled=True) + bd.loft([h_mid, h_top], ruled=True)

    # Ultrasonic acoustic leak-sniffer side sensor pods
    ear_l = bd.Pos(-106.0, 0.0, 1_690.0) * bd.Rot(0, 90, 0) * bd.Cylinder(38.0, 22.0)
    ear_r = bd.Pos(106.0, 0.0, 1_690.0) * bd.Rot(0, 90, 0) * bd.Cylinder(38.0, 22.0)
    shell = neck_post + [helmet, ear_l, ear_r]
    shell.label = "head_shell"
    shell.material = materials.powder_coat(COLORS["bot_armor"], finish="satin")

    # Panoramic gloss-black stereo/FLIR visor curved across front
    visor_raw = bd.Pos(0.0, 114.0, 1_692.0) * bd.Box(
        162.0,
        20.0,
        82.0,
        align=(bd.Align.CENTER, bd.Align.MIN, bd.Align.CENTER),
    )
    visor = visor_raw.fillet(8.0, visor_raw.edges().filter_by(bd.Axis.Y))
    visor.label = "stereo_visor"
    visor.material = materials.powder_coat(COLORS["bot_visor"], finish="gloss")

    # Top Ex-d glowing cyan autonomy beacon
    beacon = bd.Pos(0.0, 0.0, 1_802.0) * bd.Cylinder(
        40.0,
        48.0,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    beacon.label = "exd_status_beacon"
    beacon.material = materials.led_lens(COLORS["ai_cyan"], diffused=True)

    return bd.Compound(children=[shell, visor, beacon], label="sensor_head")


def _build_arm_parts(side: str, sx: float) -> tuple:
    """Build sculpted upper arm and forearm + dexterous cryo-gripper at as-built zero pose."""
    # Upper arm (shoulder joint at Z = 1430 cleanly meeting elbow at Z = 1110, 2 mm radial clearance)
    sh_drum = bd.Pos(sx, 0.0, SHOULDER_Z) * bd.Rot(0, 90, 0) * bd.Cylinder(54.0, 84.0)
    humerus = bd.Pos(sx, 0.0, 1_156.0) * bd.Cone(
        42.0,
        48.0,
        240.0,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    upper = sh_drum + humerus
    upper.label = f"upper_arm_{side}"
    upper.material = materials.powder_coat(COLORS["bot_armor"], finish="satin")

    # Forearm + torque-sensor wrist + dexterous cryo hand (Z = 1110 down to 675)
    elbow_drum = bd.Pos(sx, 0.0, ELBOW_Z) * bd.Rot(0, 90, 0) * bd.Cylinder(44.0, 76.0)
    forearm_tube = bd.Pos(sx, 0.0, 865.0) * bd.Cone(
        34.0,
        42.0,
        215.0,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    wrist_cuff = bd.Pos(sx, 0.0, 822.0) * bd.Cylinder(
        39.0,
        43.0,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    palm_raw = bd.Pos(sx, 0.0, 742.0) * bd.Box(
        48.0,
        92.0,
        80.0,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    palm = palm_raw.fillet(10.0, palm_raw.edges().filter_by(bd.Axis.X))
    jaw_f = bd.Pos(sx, 28.0, 675.0) * bd.Box(
        42.0,
        20.0,
        67.0,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    jaw_b = bd.Pos(sx, -28.0, 675.0) * bd.Box(
        42.0,
        20.0,
        67.0,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    forearm = elbow_drum + [forearm_tube, wrist_cuff, palm, jaw_f, jaw_b]
    forearm.label = f"forearm_hand_{side}"
    forearm.material = materials.powder_coat(COLORS["bot_frame"], finish="satin")

    return upper, forearm


def _build_cryo_humanoid() -> bd.Compound:
    """Build articulated Starbase CRYO-BOT Gen-3 with RevoluteJoints and named poses."""
    base_parts, torso = _build_lower_body_and_torso()
    head = _build_head()
    upper_l, fore_l = _build_arm_parts("left", -SHOULDER_X)
    upper_r, fore_r = _build_arm_parts("right", SHOULDER_X)

    # Neck yaw joint on torso -> head
    neck_j = bd.RevoluteJoint(
        "neck_yaw",
        torso,
        axis=bd.Axis((0.0, 0.0, NECK_Z), (0.0, 0.0, 1.0)),
        angular_range=(-70.0, 70.0),
    )
    bd.RigidJoint("neck_yaw", head, neck_j.location)
    neck_j.connect_to(head.joints["neck_yaw"], angle=0.0)

    # Left shoulder & elbow pitch joints (connected at exact 0 deg so FK elbow tracks shoulder!)
    sh_l = bd.RevoluteJoint(
        "shoulder_l",
        torso,
        axis=bd.Axis((-SHOULDER_X, 0.0, SHOULDER_Z), (1.0, 0.0, 0.0)),
        angular_range=(-45.0, 135.0),
    )
    bd.RigidJoint("shoulder_l", upper_l, sh_l.location)
    sh_l.connect_to(upper_l.joints["shoulder_l"], angle=0.0)

    el_l = bd.RevoluteJoint(
        "elbow_l",
        upper_l,
        axis=bd.Axis((-SHOULDER_X, 0.0, ELBOW_Z), (1.0, 0.0, 0.0)),
        angular_range=(0.0, 120.0),
    )
    bd.RigidJoint("elbow_l", fore_l, el_l.location)
    el_l.connect_to(fore_l.joints["elbow_l"], angle=0.0)

    # Right shoulder & elbow pitch joints (connected at exact 0 deg)
    sh_r = bd.RevoluteJoint(
        "shoulder_r",
        torso,
        axis=bd.Axis((SHOULDER_X, 0.0, SHOULDER_Z), (1.0, 0.0, 0.0)),
        angular_range=(-45.0, 135.0),
    )
    bd.RigidJoint("shoulder_r", upper_r, sh_r.location)
    sh_r.connect_to(upper_r.joints["shoulder_r"], angle=0.0)

    el_r = bd.RevoluteJoint(
        "elbow_r",
        upper_r,
        axis=bd.Axis((SHOULDER_X, 0.0, ELBOW_Z), (1.0, 0.0, 0.0)),
        angular_range=(0.0, 120.0),
    )
    bd.RigidJoint("elbow_r", fore_r, el_r.location)
    el_r.connect_to(fore_r.joints["elbow_r"], angle=0.0)

    robot = bd.Compound(
        children=[*base_parts, head, upper_l, fore_l, upper_r, fore_r],
        label="cryo_humanoid",
    )

    mechanism_state(
        robot,
        "patrol",
        neck_yaw=0.0,
        shoulder_l=12.0,
        elbow_l=18.0,
        shoulder_r=12.0,
        elbow_r=18.0,
    )
    mechanism_state(
        robot,
        "valve_operate",
        neck_yaw=0.0,
        shoulder_l=24.0,
        elbow_l=66.0,
        shoulder_r=28.0,
        elbow_r=62.0,
    )
    mechanism_state(
        robot,
        "thermal_scan",
        neck_yaw=-20.0,
        shoulder_l=10.0,
        elbow_l=20.0,
        shoulder_r=45.0,
        elbow_r=55.0,
    )
    mechanism_state(
        robot,
        "charging",
        neck_yaw=0.0,
        shoulder_l=0.0,
        elbow_l=5.0,
        shoulder_r=0.0,
        elbow_r=5.0,
    )

    return configuration_sequence(
        robot,
        "valve_check_cycle",
        [
            (0.0, "patrol"),
            (1.5, "thermal_scan"),
            (3.0, "valve_operate"),
            (4.5, "patrol"),
        ],
    )


@model
def cryo_humanoid():
    return _build_cryo_humanoid()


@model
def cryo_humanoid_valve_pose():
    return posed(cryo_humanoid(), "valve_operate")


@model
def cryo_humanoid_scan_pose():
    return posed(cryo_humanoid(), "thermal_scan")


@model
def cryo_humanoid_charging_pose():
    return posed(cryo_humanoid(), "charging")


if __name__ == "__main__":
    cryo_humanoid()
    cryo_humanoid_valve_pose()
    cryo_humanoid_scan_pose()
    cryo_humanoid_charging_pose()
