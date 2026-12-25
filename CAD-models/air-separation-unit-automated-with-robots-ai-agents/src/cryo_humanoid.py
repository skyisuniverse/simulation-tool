"""Cryo-Hardened Industrial Humanoid Robot (1,750 mm tall, Optimus/Atlas industrial class).

Features:
- Heated fluorosilicone joint gaiters (knees, elbows, wrists, hips) rated for -60 C local cryo plumes
- O2-compatible PFPE (Krytox) lubricated non-sparking PTFE-padded 5-finger hands
- Backlit chest O2/CH4 ambient monitor + stereo RGB/LiDAR/FLIR thermal visor head
- Quick hot-swap dorsal battery pack (3.5 hr continuous cryo-duty cycle)
- 5 operational poses: 'patrol', 'filter_swap', 'valve_turn', 'thermal_scan', 'charging'

Default facing is +Y (arms reach toward +Y), soles rest flat at Z = 0.0 mm.
"""

import math
import build123d as bd
from cad import model

from lib.constants import (
    COL_AI_CYAN,
    COL_BOT_GOLD,
    COL_BOT_GRAPHITE,
    COL_BOT_WHITE,
    COL_HSI_ORANGE,
    COL_SIL3_RED,
)
from lib.primitives import box_on_z, cyl_on_z, paint_powder


def _limb_segment(p1: tuple[float, float, float], p2: tuple[float, float, float], radius: float):
    """Smooth rounded capsule limb between 3D joint centers p1 and p2."""
    dx, dy, dz = p2[0] - p1[0], p2[1] - p1[1], p2[2] - p1[2]
    length = math.sqrt(dx * dx + dy * dy + dz * dz)
    mid = ((p1[0] + p2[0]) / 2.0, (p1[1] + p2[1]) / 2.0, (p1[2] + p2[2]) / 2.0)
    cyl = bd.Cylinder(radius, length)
    ux, uy, uz = dx / length, dy / length, dz / length
    if abs(uz) > 0.9999:
        if uz < 0:
            cyl = cyl.rotate(bd.Axis.X, 180.0)
    else:
        angle = math.degrees(math.acos(max(-1.0, min(1.0, uz))))
        cyl = cyl.rotate(bd.Axis((0, 0, 0), (-uy, ux, 0)), angle)
    seg = (bd.Pos(*mid) * cyl) + (bd.Pos(*p1) * bd.Sphere(radius)) + (bd.Pos(*p2) * bd.Sphere(radius))
    return seg


def build_cryo_humanoid(pose: str = "patrol", label: str = "cryo_humanoid"):
    """Builds a 1,750 mm cryo-hardened humanoid facing +Y with feet flat at Z = 0."""
    # Pose joint coordinates (X = right/left, +Y = forward, +Z = up)
    # Ankle Z = 85, Knee Z = 490, Hip Z = 900, Shoulder Z = 1385, Head Z = 1615 (crown at 1750)
    hip_l, hip_r = (-110.0, 0.0, 900.0), (110.0, 0.0, 900.0)
    if pose == "patrol":
        ankle_l, knee_l = (-120.0, 120.0, 85.0), (-115.0, 80.0, 490.0)
        ankle_r, knee_r = (120.0, -110.0, 85.0), (115.0, -30.0, 490.0)
        elbow_l, wrist_l = (-255.0, -40.0, 1110.0), (-240.0, 150.0, 960.0)
        elbow_r, wrist_r = (255.0, 120.0, 1130.0), (235.0, 380.0, 1170.0)  # holding ultrasonic wand
    elif pose == "filter_swap":
        ankle_l, knee_l = (-135.0, -40.0, 85.0), (-130.0, 30.0, 490.0)
        ankle_r, knee_r = (135.0, 40.0, 85.0), (130.0, 60.0, 490.0)
        # Both arms reaching straight forward at Z ~ 1250 to grip 16 kg filter cassette handles
        elbow_l, wrist_l = (-280.0, 190.0, 1210.0), (-310.0, 480.0, 1240.0)
        elbow_r, wrist_r = (280.0, 190.0, 1210.0), (310.0, 480.0, 1240.0)
    elif pose == "valve_turn":
        ankle_l, knee_l = (-140.0, -30.0, 85.0), (-135.0, 20.0, 490.0)
        ankle_r, knee_r = (140.0, 30.0, 85.0), (135.0, 40.0, 490.0)
        # Hands positioned on opposite rim points of a 330 mm handwheel at Y = +460, Z = 1150
        elbow_l, wrist_l = (-265.0, 195.0, 1190.0), (-155.0, 455.0, 1230.0)
        elbow_r, wrist_r = (265.0, 195.0, 1130.0), (155.0, 455.0, 1080.0)
    elif pose == "thermal_scan":
        ankle_l, knee_l = (-125.0, 0.0, 85.0), (-125.0, 20.0, 490.0)
        ankle_r, knee_r = (125.0, 0.0, 85.0), (125.0, 20.0, 490.0)
        elbow_l, wrist_l = (-240.0, 50.0, 1100.0), (-210.0, 190.0, 990.0)
        elbow_r, wrist_r = (240.0, 210.0, 1250.0), (180.0, 460.0, 1410.0)  # aiming FLIR thermal scanner
    else:  # charging / neutral docked pose
        ankle_l, knee_l = (-120.0, 0.0, 85.0), (-120.0, 10.0, 490.0)
        ankle_r, knee_r = (120.0, 0.0, 85.0), (120.0, 10.0, 490.0)
        elbow_l, wrist_l = (-245.0, 0.0, 1100.0), (-235.0, 40.0, 850.0)
        elbow_r, wrist_r = (245.0, 0.0, 1100.0), (235.0, 40.0, 850.0)

    sh_l, sh_r = (-225.0, 0.0, 1385.0), (225.0, 0.0, 1385.0)

    # 1. White Cryo-Armor Shell (Torso, Pelvis, Thighs, Shins, Upper/Lower Arms, Cranium)
    pelvis = box_on_z(300.0, 185.0, 175.0, 0.0, 0.0, 845.0)
    chest = box_on_z(390.0, 225.0, 420.0, 0.0, 0.0, 1040.0)
    head = bd.Pos(0.0, 10.0, 1615.0) * bd.Sphere(115.0)
    # Scale head crown to Z = 1750 cleanly with slight helmet dome
    helmet = cyl_on_z(112.0, 95.0, 0.0, 10.0, 1570.0) + (bd.Pos(0.0, 10.0, 1665.0) * bd.Sphere(85.0))
    limbs = (
        _limb_segment(hip_l, knee_l, 68.0)
        + _limb_segment(knee_l, ankle_l, 52.0)
        + _limb_segment(hip_r, knee_r, 68.0)
        + _limb_segment(knee_r, ankle_r, 52.0)
        + _limb_segment(sh_l, elbow_l, 48.0)
        + _limb_segment(elbow_l, wrist_l, 38.0)
        + _limb_segment(sh_r, elbow_r, 48.0)
        + _limb_segment(elbow_r, wrist_r, 38.0)
    )
    armor = pelvis + chest + head + helmet + limbs
    armor.label = f"{label}_cryo_armor"
    paint_powder(armor, COL_BOT_WHITE, finish="gloss")

    # 2. Graphite Structural Frame: Boots (resting flat on Z = 0), Visor, Neck, Dorsal Hot-Swap Battery Pack
    foot_l = box_on_z(115.0, 260.0, 85.0, ankle_l[0], ankle_l[1] + 45.0, 0.0)
    foot_r = box_on_z(115.0, 260.0, 85.0, ankle_r[0], ankle_r[1] + 45.0, 0.0)
    neck = cyl_on_z(48.0, 120.0, 0.0, 0.0, 1450.0)
    visor = box_on_z(185.0, 95.0, 115.0, 0.0, 88.0, 1565.0)
    battery_pack = box_on_z(280.0, 130.0, 340.0, 0.0, -165.0, 1075.0)
    # Dexterous PTFE-padded hands at wrists
    hand_l = bd.Pos(wrist_l[0], wrist_l[1] + 45.0, wrist_l[2]) * bd.Box(75.0, 115.0, 88.0)
    hand_r = bd.Pos(wrist_r[0], wrist_r[1] + 45.0, wrist_r[2]) * bd.Box(75.0, 115.0, 88.0)
    graphite = foot_l + foot_r + neck + visor + battery_pack + hand_l + hand_r
    graphite.label = f"{label}_chassis_and_visor"
    paint_powder(graphite, COL_BOT_GRAPHITE, finish="satin")

    # 3. Heated Cryo-Gaiter Joint Rings (Gold/Amber thermal insulation sleeves at knees, hips, shoulders, elbows)
    gaiters = None
    for jpt, jr in [
        (knee_l, 74.0),
        (knee_r, 74.0),
        (sh_l, 64.0),
        (sh_r, 64.0),
        (elbow_l, 52.0),
        (elbow_r, 52.0),
    ]:
        g = bd.Pos(*jpt) * bd.Sphere(jr)
        gaiters = g if gaiters is None else (gaiters + g)
    gaiters.label = f"{label}_heated_cryo_gaiters"
    paint_powder(gaiters, COL_BOT_GOLD, finish="satin")

    # 4. Chest O2/CH4 Safety Sensor Pod & Status Lightbar (Cyan)
    sensor_pod = box_on_z(210.0, 55.0, 125.0, 0.0, 140.0, 1255.0)
    sensor_pod.label = f"{label}_o2_sensor_pod"
    paint_powder(sensor_pod, COL_AI_CYAN, finish="gloss")

    # Trim mating interfaces so armor, gaiters, chassis & sensor pod share ZERO volume!
    gaiters = gaiters - graphite
    gaiters.label = f"{label}_heated_cryo_gaiters"
    paint_powder(gaiters, COL_BOT_GOLD, finish="satin")

    armor = armor - gaiters - graphite - sensor_pod
    armor.label = f"{label}_cryo_armor"
    paint_powder(armor, COL_BOT_WHITE, finish="gloss")

    children = [armor, graphite, gaiters, sensor_pod]

    # 5. Optional Handheld Tool per Operational Pose (clean non-overlapping clearances)
    if pose == "thermal_scan":
        # Non-sparking FLIR Cryo Thermal Camera aimed forward in front of right hand
        cam = bd.Pos(wrist_r[0], wrist_r[1] + 195.0, wrist_r[2] + 35.0) * bd.Box(110.0, 165.0, 125.0)
        cam.label = f"{label}_flir_thermal_scanner"
        paint_powder(cam, COL_HSI_ORANGE, finish="gloss")
        children.append(cam)
    elif pose == "patrol":
        # Ultrasonic Acoustic / Cryo-Leak Sniffer Wand extending cleanly forward from right hand
        wand = bd.Pos(wrist_r[0], wrist_r[1] + 270.0, wrist_r[2] + 20.0) * bd.Cylinder(22.0, 320.0).rotate(
            bd.Axis.X, 90.0
        )
        wand.label = f"{label}_ultrasonic_leak_wand"
        paint_powder(wand, COL_HSI_ORANGE, finish="gloss")
        children.append(wand)
    elif pose == "valve_turn":
        # CuBe Non-Sparking Cryo Safety Beacon seated flush atop dorsal battery pack (Z = 1415 mm)
        beacon = cyl_on_z(28.0, 65.0, 0.0, -165.0, 1416.0)
        beacon.label = f"{label}_n2_purge_beacon"
        paint_powder(beacon, COL_SIL3_RED, finish="gloss")
        children.append(beacon)

    return bd.Compound(children=children, label=label)


@model
def cryo_humanoid_patrol():
    return build_cryo_humanoid("patrol", "cryo_humanoid_patrol")


@model
def cryo_humanoid_filter_swap():
    return build_cryo_humanoid("filter_swap", "cryo_humanoid_filter_swap")


@model
def cryo_humanoid_valve_turn():
    return build_cryo_humanoid("valve_turn", "cryo_humanoid_valve_turn")


@model
def cryo_humanoid_thermal_scan():
    return build_cryo_humanoid("thermal_scan", "cryo_humanoid_thermal_scan")


@model
def cryo_humanoid_charging():
    return build_cryo_humanoid("charging", "cryo_humanoid_charging")


if __name__ == "__main__":
    cryo_humanoid_patrol()
    cryo_humanoid_filter_swap()
    cryo_humanoid_valve_turn()
    cryo_humanoid_thermal_scan()
    cryo_humanoid_charging()
