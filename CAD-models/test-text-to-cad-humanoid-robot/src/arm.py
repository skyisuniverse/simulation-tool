"""6-DoF articulated humanoid arm (Optimus Gen 2/3 & Figure 02/03 class) + integrated
dexterous 5-finger hand:
- 3-DoF Shoulder (pitch, roll with sculpted deltoid pauldron, bicep yaw)
- 1-DoF Elbow with exposed brushed titanium harmonic-drive rings
- Forearm Roll + Wrist Pitch + coupled 5-finger dexterous hand

Built in world coordinates for side = +1 (left, +X) or -1 (right, -X).
"""

import build123d as bd
from cad import model
from cad.build123d import mechanism_state

from geometry_utils import (
    apply_material,
    connect_revolute,
    loft_shell_stations,
    loft_stations,
    make_actuator_drum,
)
from hand import build_hand_assembly
from specs import (
    ARM_Y,
    ELBOW_Z,
    FOREARM_ROLL_Z,
    RANGES,
    SHOULDER_PITCH_X,
    SHOULDER_ROLL_X,
    SHOULDER_Z,
    WRIST_Z,
    side_name,
    side_prefix,
)


def build_arm_assembly(side: int):
    """Build full 6-DoF arm + dexterous hand in world coordinates.

    Returns (arm_compound, shoulder_pitch_hub_comp, grip_coupling_name).
    """
    pfx = side_prefix(side)
    cx = side * SHOULDER_ROLL_X
    cy = ARM_Y

    # ------------------------------------------------------------------
    # 1. Shoulder Pitch Hub (rotates about X at |X|=SHOULDER_PITCH_X=194, Z=1395)
    # Clears torso shoulder ring (|X| <= 189.0) by 2.0 mm!
    # ------------------------------------------------------------------
    sp_parts = []
    # Inner rotary actuator barrel (|X| = 191..204, R = 32 -> clears sr_drum inward edge 206.5 by 2.5 mm!)
    sp_barrel = (
        bd.Pos(side * 197.5, cy, SHOULDER_Z)
        * bd.Rot(0, 90, 0)
        * bd.Cylinder(32.0, 13.0)
    )
    # Clevis yoke arms extending out to X = side * 230 at Y = cy +- 29 (inner gap 48 mm -> clears roll drum 40 mm!)
    ear_f = (
        bd.Pos(cx, cy - 29.0, SHOULDER_Z) * bd.Rot(90, 0, 0) * bd.Cylinder(22.0, 10.0)
        + bd.Pos(side * 214.0, cy - 29.0, SHOULDER_Z) * bd.Box(32.0, 10.0, 38.0)
    )
    ear_b = (
        bd.Pos(cx, cy + 29.0, SHOULDER_Z) * bd.Rot(90, 0, 0) * bd.Cylinder(22.0, 10.0)
        + bd.Pos(side * 214.0, cy + 29.0, SHOULDER_Z) * bd.Box(32.0, 10.0, 38.0)
    )
    sp_core = sp_barrel + ear_f + ear_b
    apply_material(sp_core, "actuator_dark", f"{pfx}shoulder_pitch_yoke")
    sp_parts.append(sp_core)

    # Brushed titanium roll-axis end caps on outside of clevis ears
    for s_y, ytag in ((-1, "front"), (1, "back")):
        rcap = (
            bd.Pos(cx, cy + s_y * 35.2, SHOULDER_Z)
            * bd.Rot(90, 0, 0)
            * (bd.Cylinder(18.0, 2.0) - bd.Cylinder(11.0, 2.8))
        )
        apply_material(rcap, "titanium_accent", f"{pfx}shoulder_roll_ring_{ytag}")
        sp_parts.append(rcap)

    sp_comp = bd.Compound(children=sp_parts, label=f"{pfx}shoulder_pitch_hub")

    # ------------------------------------------------------------------
    # 2. Shoulder Roll / Deltoid Hub (Z = 1317..1438) + Sculpted Pearl Deltoid Pauldron
    # ------------------------------------------------------------------
    sr_parts = []
    # Central roll drum (R=24, width=40 along Y -> Y = cy +- 20, 4 mm clear of clevis ears +-24!)
    sr_drum = (
        bd.Pos(cx, cy, SHOULDER_Z) * bd.Rot(90, 0, 0) * bd.Cylinder(23.5, 40.0)
    )
    # Tapered upper deltoid shaft down to bicep yaw interface (Z = 1318)
    # Kept strictly inside ry <= 20 above Z=1364 so it clears shoulder roll clevis ears (+-24)!
    sr_stem = loft_stations(
        [
            {"z": 1317.5, "rx": 27.0, "ry_front": 27.0, "ry_back": 27.0, "x_shift": cx, "y_shift": cy, "n": 2.3},
            {"z": 1344.0, "rx": 26.0, "ry_front": 23.0, "ry_back": 23.0, "x_shift": cx, "y_shift": cy, "n": 2.3},
            {"z": 1366.0, "rx": 22.0, "ry_front": 19.5, "ry_back": 19.5, "x_shift": cx, "y_shift": cy, "n": 2.2},
            {"z": 1388.0, "rx": 20.0, "ry_front": 19.0, "ry_back": 19.0, "x_shift": cx, "y_shift": cy, "n": 2.2},
        ]
    )
    sr_core = sr_drum + sr_stem
    apply_material(sr_core, "frame_graphite", f"{pfx}deltoid_core")
    sr_parts.append(sr_core)

    # Iconic Sculpted Pearl Deltoid Pauldron Cap wrapping the outer (+side * X) shoulder!
    # Arc covers outer side cleanly: for left (+1): -55 to +55 deg; for right (-1): 125 to 235 deg!
    a0, a1 = (-58.0, 58.0) if side > 0 else (122.0, 238.0)
    pauldron = loft_shell_stations(
        [
            {
                "z": 1326.0, "rx_out": 42.0, "ry_front_out": 42.0, "ry_back_out": 42.0,
                "thickness": 6.0, "ang_start_deg": a0, "ang_end_deg": a1,
                "x_shift": cx, "y_shift": cy, "n": 2.3,
            },
            {
                "z": 1368.0, "rx_out": 47.0, "ry_front_out": 47.0, "ry_back_out": 47.0,
                "thickness": 6.5, "ang_start_deg": a0, "ang_end_deg": a1,
                "x_shift": cx, "y_shift": cy, "n": 2.3,
            },
            {
                "z": 1406.0, "rx_out": 45.0, "ry_front_out": 44.0, "ry_back_out": 44.0,
                "thickness": 6.0, "ang_start_deg": a0 + 4.0, "ang_end_deg": a1 - 4.0,
                "x_shift": cx, "y_shift": cy, "n": 2.2,
            },
            {
                "z": 1434.0, "rx_out": 32.0, "ry_front_out": 30.0, "ry_back_out": 30.0,
                "thickness": 5.0, "ang_start_deg": a0 + 12.0, "ang_end_deg": a1 - 12.0,
                "x_shift": cx, "y_shift": cy, "n": 2.1,
            },
        ]
    )
    apply_material(pauldron, "shell_pearl", f"{pfx}deltoid_pauldron")
    sr_parts.append(pauldron)

    sr_comp = bd.Compound(children=sr_parts, label=f"{pfx}deltoid_hub")

    # ------------------------------------------------------------------
    # 3. Lower Humerus / Bicep (rotates about Z at Z = 1315, down to Elbow at Z = 1105)
    # ------------------------------------------------------------------
    hum_parts = []

    # Brushed titanium rotary bicep collar at Z = 1309..1314 (clean 3.5 mm below deltoid core)
    bicep_collar = bd.Pos(cx, cy, 1311.5) * (
        bd.Cylinder(32.5, 4.5) - bd.Cylinder(24.0, 5.5)
    )
    apply_material(bicep_collar, "titanium_accent", f"{pfx}bicep_yaw_ring")
    hum_parts.append(bicep_collar)

    # Dark graphite sculpted humerus core (Z = 1138..1308) + Elbow Clevis Fork around Z = 1105
    hum_shaft = loft_stations(
        [
            {"z": 1143.0, "rx": 25.0, "ry_front": 25.0, "ry_back": 26.0, "x_shift": cx, "y_shift": cy, "n": 2.3},
            {"z": 1224.0, "rx": 29.0, "ry_front": 32.0, "ry_back": 32.0, "x_shift": cx, "y_shift": cy, "n": 2.3},
            {"z": 1308.0, "rx": 28.0, "ry_front": 30.0, "ry_back": 30.0, "x_shift": cx, "y_shift": cy, "n": 2.3},
        ]
    )
    # Elbow clevis ears at X = cx +- 25 (thickness 8 -> inner gap 42 mm; clears elbow drum width 36 mm!)
    el_ear_l = (
        bd.Pos(cx + 25.5, cy, ELBOW_Z) * bd.Rot(0, 90, 0) * bd.Cylinder(21.0, 8.0)
        + bd.Pos(cx + 25.5, cy, ELBOW_Z + 22.0) * bd.Box(8.0, 36.0, 44.0)
    )
    el_ear_r = (
        bd.Pos(cx - 25.5, cy, ELBOW_Z) * bd.Rot(0, 90, 0) * bd.Cylinder(21.0, 8.0)
        + bd.Pos(cx - 25.5, cy, ELBOW_Z + 22.0) * bd.Box(8.0, 36.0, 44.0)
    )
    hum_core = hum_shaft + el_ear_l + el_ear_r
    apply_material(hum_core, "frame_graphite", f"{pfx}humerus_core")
    hum_parts.append(hum_core)

    # Twin sculpted pearl bicep (front) & tricep (rear) shells with crisp lateral dark seam
    for ptag, sa0, sa1 in (("bicep", -155.0, -25.0), ("tricep", 25.0, 155.0)):
        shell = loft_shell_stations(
            [
                {
                    "z": 1156.0, "rx_out": 36.5, "ry_front_out": 38.0, "ry_back_out": 38.0,
                    "thickness": 5.5, "ang_start_deg": sa0, "ang_end_deg": sa1,
                    "x_shift": cx, "y_shift": cy, "n": 2.3,
                },
                {
                    "z": 1230.0, "rx_out": 41.0, "ry_front_out": 43.5, "ry_back_out": 43.5,
                    "thickness": 6.0, "ang_start_deg": sa0, "ang_end_deg": sa1,
                    "x_shift": cx, "y_shift": cy, "n": 2.3,
                },
                {
                    "z": 1304.0, "rx_out": 39.5, "ry_front_out": 41.5, "ry_back_out": 41.5,
                    "thickness": 5.8, "ang_start_deg": sa0, "ang_end_deg": sa1,
                    "x_shift": cx, "y_shift": cy, "n": 2.3,
                },
            ]
        )
        apply_material(shell, "shell_pearl", f"{pfx}{ptag}_shell")
        hum_parts.append(shell)

    # Brushed titanium accent rings on outer elbow clevis cheeks
    for sx, xtag in ((1, "pos"), (-1, "neg")):
        el_ring = (
            bd.Pos(cx + sx * 30.8, cy, ELBOW_Z)
            * bd.Rot(0, 90, 0)
            * (bd.Cylinder(17.5, 2.0) - bd.Cylinder(10.5, 2.8))
        )
        apply_material(el_ring, "titanium_accent", f"{pfx}elbow_ring_{xtag}")
        hum_parts.append(el_ring)

    hum_comp = bd.Compound(children=hum_parts, label=f"{pfx}humerus")

    # ------------------------------------------------------------------
    # 4. Upper Forearm / Tendon Actuator Bay (rotates about X at ELBOW_Z=1105, down to Z=918)
    # ------------------------------------------------------------------
    fa_parts = []
    # Central elbow harmonic drum (width=36 along X -> |X-cx| <= 18, 3.5 mm clear of clevis +-21.5!)
    el_drum = (
        bd.Pos(cx, cy, ELBOW_Z) * bd.Rot(0, 90, 0) * bd.Cylinder(22.0, 36.0)
    )
    # Forearm core loft starts cleanly at Z = 1066 (39 mm below elbow -> zero clash past 115 deg flexion!)
    el_neck = bd.Pos(cx, cy, 1084.0) * bd.Box(32.0, 28.0, 36.0)
    fa_shaft = loft_stations(
        [
            {"z": 918.0, "rx": 22.0, "ry_front": 25.0, "ry_back": 25.0, "x_shift": cx, "y_shift": cy, "n": 2.4},
            {"z": 992.0, "rx": 27.0, "ry_front": 31.0, "ry_back": 31.0, "x_shift": cx, "y_shift": cy, "n": 2.4},
            {"z": 1066.0, "rx": 28.5, "ry_front": 30.0, "ry_back": 33.0, "x_shift": cx, "y_shift": cy, "n": 2.4},
        ]
    )
    fa_core = el_drum + el_neck + fa_shaft
    apply_material(fa_core, "frame_graphite", f"{pfx}forearm_core")
    fa_parts.append(fa_core)

    # Sculpted pearl dorsal (outer) & ventral forearm fairings (Optimus Gen 3 sleek tapered forearm!)
    # Outer lateral fairing + inner fairing with crisp front/back dark channels
    outer_a0, outer_a1 = (-68.0, 68.0) if side > 0 else (112.0, 248.0)
    inner_a0, inner_a1 = (112.0, 248.0) if side > 0 else (-68.0, 68.0)
    for ftag, sa0, sa1 in (("outer", outer_a0, outer_a1), ("inner", inner_a0, inner_a1)):
        fa_shell = loft_shell_stations(
            [
                {
                    "z": 922.0, "rx_out": 30.0, "ry_front_out": 33.0, "ry_back_out": 33.0,
                    "thickness": 5.0, "ang_start_deg": sa0, "ang_end_deg": sa1,
                    "x_shift": cx, "y_shift": cy, "n": 2.4,
                },
                {
                    "z": 998.0, "rx_out": 36.5, "ry_front_out": 40.5, "ry_back_out": 40.5,
                    "thickness": 5.5, "ang_start_deg": sa0, "ang_end_deg": sa1,
                    "x_shift": cx, "y_shift": cy, "n": 2.4,
                },
                {
                    "z": 1060.0, "rx_out": 38.0, "ry_front_out": 41.0, "ry_back_out": 42.5,
                    "thickness": 5.5, "ang_start_deg": sa0, "ang_end_deg": sa1,
                    "x_shift": cx, "y_shift": cy, "n": 2.4,
                },
            ]
        )
        apply_material(fa_shell, "shell_pearl", f"{pfx}forearm_{ftag}_shell")
        fa_parts.append(fa_shell)

    fa_comp = bd.Compound(children=fa_parts, label=f"{pfx}forearm")

    # ------------------------------------------------------------------
    # 5. Lower Wrist Cuff (rotates about Z at FOREARM_ROLL_Z = 915, holds wrist_pitch at WRIST_Z = 845)
    # ------------------------------------------------------------------
    wc_parts = []
    # Brushed titanium forearm-roll collar ring (Z = 910..914.5)
    roll_ring = bd.Pos(cx, cy, 912.2) * (
        bd.Cylinder(26.5, 4.2) - bd.Cylinder(19.0, 5.0)
    )
    apply_material(roll_ring, "titanium_accent", f"{pfx}forearm_roll_ring")
    wc_parts.append(roll_ring)

    # Tapered dark wrist cuff + fore/aft wrist pitch fork straddling palm hub (Y = cy +- 17)
    cuff_shaft = loft_stations(
        [
            {"z": 864.0, "rx": 18.0, "ry_front": 22.0, "ry_back": 22.0, "x_shift": cx, "y_shift": cy, "n": 2.4},
            {"z": 909.0, "rx": 22.5, "ry_front": 25.5, "ry_back": 25.5, "x_shift": cx, "y_shift": cy, "n": 2.4},
        ]
    )
    # Fore/aft fork ears at Y = cy +- 17.5 (thickness 6 -> inner gap 29 mm; clears palm hub width 22 mm!)
    w_ear_f = (
        bd.Pos(cx, cy - 17.5, WRIST_Z) * bd.Rot(90, 0, 0) * bd.Cylinder(11.5, 6.0)
        + bd.Pos(cx, cy - 17.5, 856.0) * bd.Box(20.0, 6.0, 22.0)
    )
    w_ear_b = (
        bd.Pos(cx, cy + 17.5, WRIST_Z) * bd.Rot(90, 0, 0) * bd.Cylinder(11.5, 6.0)
        + bd.Pos(cx, cy + 17.5, 856.0) * bd.Box(20.0, 6.0, 22.0)
    )
    wc_core = cuff_shaft + w_ear_f + w_ear_b
    apply_material(wc_core, "actuator_dark", f"{pfx}wrist_cuff")
    wc_parts.append(wc_core)

    # Pearl cuff outer accent sleeve (Z = 870..906)
    wc_shell = loft_shell_stations(
        [
            {
                "z": 870.0, "rx_out": 24.5, "ry_front_out": 28.0, "ry_back_out": 28.0,
                "thickness": 3.8, "ang_start_deg": outer_a0, "ang_end_deg": outer_a1,
                "x_shift": cx, "y_shift": cy, "n": 2.4,
            },
            {
                "z": 906.0, "rx_out": 28.5, "ry_front_out": 31.5, "ry_back_out": 31.5,
                "thickness": 4.0, "ang_start_deg": outer_a0, "ang_end_deg": outer_a1,
                "x_shift": cx, "y_shift": cy, "n": 2.4,
            },
        ]
    )
    apply_material(wc_shell, "shell_pearl", f"{pfx}wrist_cuff_shell")
    wc_parts.append(wc_shell)

    wc_comp = bd.Compound(children=wc_parts, label=f"{pfx}wrist_cuff")

    # ------------------------------------------------------------------
    # 6. Dexterous 5-Finger Hand Assembly
    # ------------------------------------------------------------------
    hand_asm, palm_comp, grip_name = build_hand_assembly(side=side)

    # ------------------------------------------------------------------
    # 7. Connect All Arm Kinematic Joints
    # ------------------------------------------------------------------
    connect_revolute(
        f"{pfx}shoulder_roll",
        sp_comp,
        sr_comp,
        origin=(cx, cy, SHOULDER_Z),
        direction=(0.0, float(-side), 0.0),
        angular_range=RANGES["shoulder_roll"],
    )
    connect_revolute(
        f"{pfx}shoulder_yaw",
        sr_comp,
        hum_comp,
        origin=(cx, cy, 1315.0),
        direction=(0.0, 0.0, float(side)),
        angular_range=RANGES["shoulder_yaw"],
    )
    connect_revolute(
        f"{pfx}elbow_pitch",
        hum_comp,
        fa_comp,
        origin=(cx, cy, ELBOW_Z),
        direction=(-1.0, 0.0, 0.0),
        angular_range=RANGES["elbow_pitch"],
    )
    connect_revolute(
        f"{pfx}forearm_roll",
        fa_comp,
        wc_comp,
        origin=(cx, cy, FOREARM_ROLL_Z),
        direction=(0.0, 0.0, float(side)),
        angular_range=RANGES["forearm_roll"],
    )
    # Connect wrist_cuff -> hand palm across nested hand_asm by label!
    connect_revolute(
        f"{pfx}wrist_pitch",
        wc_comp,
        palm_comp,
        origin=(cx, cy, WRIST_Z),
        direction=(0.0, float(side), 0.0),
        angular_range=RANGES["wrist_pitch"],
        nested=True,
    )

    arm_asm = bd.Compound(
        children=[sp_comp, sr_comp, hum_comp, fa_comp, wc_comp, hand_asm],
        label=f"arm_{side_name(side)}",
    )
    return arm_asm, sp_comp, grip_name


@model
def arm_left():
    asm, _, grip = build_arm_assembly(side=1)
    mechanism_state(asm, "neutral")
    mechanism_state(
        asm,
        "wave",
        l_shoulder_roll=35.0,
        l_elbow_pitch=95.0,
        l_forearm_roll=85.0,
        l_wrist_pitch=15.0,
        **{grip: 0.1},
    )
    mechanism_state(
        asm,
        "reach_grasp",
        l_shoulder_roll=12.0,
        l_elbow_pitch=70.0,
        l_forearm_roll=20.0,
        **{grip: 1.0},
    )
    return asm


@model
def arm_right():
    asm, _, grip = build_arm_assembly(side=-1)
    mechanism_state(asm, "neutral")
    mechanism_state(
        asm,
        "reach_grasp",
        r_shoulder_roll=12.0,
        r_elbow_pitch=70.0,
        r_forearm_roll=20.0,
        **{grip: 1.0},
    )
    return asm


if __name__ == "__main__":
    arm_left()
