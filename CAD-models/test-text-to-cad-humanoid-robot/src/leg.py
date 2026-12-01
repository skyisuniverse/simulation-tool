"""7-DoF articulated humanoid leg (Optimus Gen 2/3 & Figure 02/03 class):
- 3-DoF Hip gimbal stack (yaw, roll, pitch) engineered to clear pelvis arch
- Sculpted thigh with dual pearl fairings & titanium knee harmonic rings
- Sculpted shin with exposed twin rear linear ankle actuators & chrome pushrods
- 2-DoF Hooke universal ankle gimbal (pitch + roll)
- Contoured athletic foot (flat sole at Z = 0.0) with Figure 03 inductive charge
  coil recess and Optimus Gen 2/3 articulated split toe section.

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
)
from specs import (
    ANKLE_Z,
    FOOT_FORE_BREAK_Y,
    FOOT_HEEL_Y,
    FOOT_SOLE_Z,
    FOOT_TOE_START_Y,
    FOOT_TOE_TIP_Y,
    HIP_PITCH_Z,
    HIP_X,
    HIP_YAW_Z,
    KNEE_Z,
    RANGES,
    TOE_Y,
    TOE_Z,
    side_name,
    side_prefix,
)


def _foot_main_profile(z_val: float, cx: float) -> bd.Face:
    """Ergonomic contoured 2D footprint of the main foot (heel +66 to forefoot break -123.5)."""
    # Smooth closed spline in XY at height z_val
    pts = [
        (cx - 30.0, FOOT_HEEL_Y - 12.0, z_val),
        (cx - 33.0, 20.0, z_val),
        (cx - 41.0, -48.0, z_val),
        (cx - 44.0, FOOT_FORE_BREAK_Y + 12.0, z_val),
        (cx - 34.0, FOOT_FORE_BREAK_Y, z_val),
        (cx,        FOOT_FORE_BREAK_Y - 1.0, z_val),
        (cx + 34.0, FOOT_FORE_BREAK_Y, z_val),
        (cx + 44.0, FOOT_FORE_BREAK_Y + 12.0, z_val),
        (cx + 41.0, -48.0, z_val),
        (cx + 33.0, 20.0, z_val),
        (cx + 30.0, FOOT_HEEL_Y - 12.0, z_val),
        (cx + 18.0, FOOT_HEEL_Y, z_val),
        (cx,        FOOT_HEEL_Y + 2.0, z_val),
        (cx - 18.0, FOOT_HEEL_Y, z_val),
    ]
    return bd.Face(bd.Wire(bd.Edge.make_spline(pts, periodic=True)))


def _foot_toe_profile(z_val: float, cx: float, scale: float = 1.0) -> bd.Face:
    """Ergonomic rounded front toe-box footprint (Y = -131.5 to -182.0, clean hinge gap)."""
    y0 = FOOT_TOE_START_Y - 3.0
    y_tip = FOOT_TOE_TIP_Y
    ym = (y0 + y_tip) / 2.0
    hy = (y0 - y_tip) / 2.0 * scale
    w_back = 41.0 * scale
    w_mid = 38.0 * scale
    w_front = 24.0 * scale
    pts = [
        (cx - w_back * 0.80, ym + hy - 0.6, z_val),
        (cx,                 ym + hy, z_val),
        (cx + w_back * 0.80, ym + hy - 0.6, z_val),
        (cx + w_back,        ym + hy * 0.50, z_val),
        (cx + w_mid,         ym - hy * 0.15, z_val),
        (cx + w_front,       ym - hy * 0.78, z_val),
        (cx,                 ym - hy, z_val),
        (cx - w_front,       ym - hy * 0.78, z_val),
        (cx - w_mid,         ym - hy * 0.15, z_val),
        (cx - w_back,        ym + hy * 0.50, z_val),
    ]
    return bd.Face(bd.Wire(bd.Edge.make_spline(pts, periodic=True)))


def build_leg_assembly(side: int):
    """Build complete 7-DoF leg + split-toe foot in world coordinates.

    Returns (leg_compound, hip_yaw_carrier_comp).
    """
    pfx = side_prefix(side)
    cx = side * HIP_X

    # ------------------------------------------------------------------
    # 1. Hip Yaw-to-Roll Carrier (rotates about Z at HIP_YAW_Z = 964)
    # Clears pelvis hip collar (Z >= 964.2) cleanly!
    # ------------------------------------------------------------------
    hy_parts = []
    # Top circular yaw turret flange (Z = 953..962.5)
    yaw_disc = bd.Pos(cx, 0.0, 957.5) * bd.Cylinder(28.0, 9.5)
    # Fore/aft Hip Roll Clevis Ears straddling Y = +-36 (thickness 10 -> inner gap 62 mm, clears roll drum 52 mm!)
    hr_ear_f = (
        bd.Pos(cx, -36.0, HIP_PITCH_Z) * bd.Rot(90, 0, 0) * bd.Cylinder(25.0, 10.0)
        + bd.Pos(cx, -36.0, 936.0) * bd.Box(46.0, 10.0, 40.0)
    )
    hr_ear_b = (
        bd.Pos(cx, 36.0, HIP_PITCH_Z) * bd.Rot(90, 0, 0) * bd.Cylinder(25.0, 10.0)
        + bd.Pos(cx, 36.0, 936.0) * bd.Box(46.0, 10.0, 40.0)
    )
    hr_bridge = bd.Pos(cx, 0.0, 951.0) * bd.Box(46.0, 82.0, 11.0)
    hy_core = yaw_disc + hr_ear_f + hr_ear_b + hr_bridge
    apply_material(hy_core, "actuator_dark", f"{pfx}hip_yaw_carrier")
    hy_parts.append(hy_core)

    # Brushed titanium roll-axis end accent rings on outer faces of roll clevis ears
    for sy, ytag in ((-1, "front"), (1, "back")):
        h_ring = (
            bd.Pos(cx, sy * 42.2, HIP_PITCH_Z)
            * bd.Rot(90, 0, 0)
            * (bd.Cylinder(20.0, 2.0) - bd.Cylinder(12.5, 2.8))
        )
        apply_material(h_ring, "titanium_accent", f"{pfx}hip_roll_ring_{ytag}")
        hy_parts.append(h_ring)

    hy_comp = bd.Compound(children=hy_parts, label=f"{pfx}hip_yaw_hub")

    # ------------------------------------------------------------------
    # 2. Hip Roll-to-Pitch Drum (rotates about Y at HIP_PITCH_Z = 915)
    # ------------------------------------------------------------------
    hr_parts = []
    # Crossed dark titanium Roll + Pitch hub: Y width 52 (|Y|<=26 clears ears +-31!), X width 52 (|X-cx|<=26 clears thigh yoke +-30!)
    roll_barrel = (
        bd.Pos(cx, 0.0, HIP_PITCH_Z) * bd.Rot(90, 0, 0) * bd.Cylinder(24.0, 52.0)
    )
    pitch_barrel = (
        bd.Pos(cx, 0.0, HIP_PITCH_Z) * bd.Rot(0, 90, 0) * bd.Cylinder(24.0, 52.0)
    )
    hr_core = roll_barrel + pitch_barrel
    apply_material(hr_core, "frame_graphite", f"{pfx}hip_roll_pitch_hub")
    hr_parts.append(hr_core)

    hr_comp = bd.Compound(children=hr_parts, label=f"{pfx}hip_roll_hub")

    # ------------------------------------------------------------------
    # 3. Sculpted Athletic Thigh / Femur (rotates about X at HIP_PITCH_Z = 915, down to KNEE_Z = 488)
    # ------------------------------------------------------------------
    th_parts = []

    # Upper Hip Pitch Yoke straddling hip_roll_pitch_hub along X at |X - cx| = 30..40 (3 mm axial clearance!)
    # Extends cleanly down to Z = 852 so thigh shaft starts clear of hip roll ears & rings at ALL pitch angles!
    th_hip_l = (
        bd.Pos(cx + 35.0, 0.0, HIP_PITCH_Z) * bd.Rot(0, 90, 0) * bd.Cylinder(25.0, 10.0)
        + bd.Pos(cx + 35.0, 0.0, 882.0) * bd.Box(10.0, 44.0, 66.0)
    )
    th_hip_r = (
        bd.Pos(cx - 35.0, 0.0, HIP_PITCH_Z) * bd.Rot(0, 90, 0) * bd.Cylinder(25.0, 10.0)
        + bd.Pos(cx - 35.0, 0.0, 882.0) * bd.Box(10.0, 44.0, 66.0)
    )

    # Sculpted dark graphite thigh structural core (Z = 528..856; >= 10 mm clear of hip roll ears at 105 deg!)
    th_shaft = loft_stations(
        [
            {"z": 528.0, "rx": 35.0, "ry_front": 37.0, "ry_back": 36.0, "x_shift": cx, "n": 2.4},
            {"z": 610.0, "rx": 40.0, "ry_front": 44.0, "ry_back": 43.0, "x_shift": cx, "n": 2.4},
            {"z": 692.0, "rx": 43.0, "ry_front": 48.0, "ry_back": 47.0, "x_shift": cx, "n": 2.4},
            {"z": 774.0, "rx": 42.0, "ry_front": 46.0, "ry_back": 46.0, "x_shift": cx, "n": 2.4},
            {"z": 856.0, "rx": 40.0, "ry_front": 38.0, "ry_back": 38.0, "x_shift": cx, "n": 2.4},
        ]
    )

    # Lower Knee Clevis Fork straddling knee drum along X at |X - cx| = 30..40 (inner gap 60 mm; clears knee drum 52 mm!)
    th_kn_l = (
        bd.Pos(cx + 35.0, 0.0, KNEE_Z) * bd.Rot(0, 90, 0) * bd.Cylinder(29.0, 10.0)
        + bd.Pos(cx + 35.0, 0.0, 514.0) * bd.Box(10.0, 50.0, 52.0)
    )
    th_kn_r = (
        bd.Pos(cx - 35.0, 0.0, KNEE_Z) * bd.Rot(0, 90, 0) * bd.Cylinder(29.0, 10.0)
        + bd.Pos(cx - 35.0, 0.0, 514.0) * bd.Box(10.0, 50.0, 52.0)
    )

    th_core = th_hip_l + th_hip_r + th_shaft + th_kn_l + th_kn_r
    apply_material(th_core, "frame_graphite", f"{pfx}thigh_core")
    th_parts.append(th_core)

    # Sculpted Pearl Quadriceps (front) & Hamstring (rear) Thigh Fairings
    # Sits >= 2.5 mm proud of th_core; Z = 542..868 keeps clean clearance from hip & knee clevis!
    for ftag, sa0, sa1 in (("quad", -154.0, -26.0), ("hamstring", 26.0, 154.0)):
        th_shell = loft_shell_stations(
            [
                {
                    "z": 544.0, "rx_out": 46.5, "ry_front_out": 49.0, "ry_back_out": 47.0,
                    "thickness": 6.2, "ang_start_deg": sa0, "ang_end_deg": sa1,
                    "x_shift": cx, "n": 2.4,
                },
                {
                    "z": 626.0, "rx_out": 51.5, "ry_front_out": 56.0, "ry_back_out": 54.0,
                    "thickness": 6.5, "ang_start_deg": sa0, "ang_end_deg": sa1,
                    "x_shift": cx, "n": 2.4,
                },
                {
                    "z": 708.0, "rx_out": 54.0, "ry_front_out": 60.0, "ry_back_out": 58.0,
                    "thickness": 6.8, "ang_start_deg": sa0, "ang_end_deg": sa1,
                    "x_shift": cx, "n": 2.4,
                },
                {
                    "z": 790.0, "rx_out": 53.0, "ry_front_out": 58.0, "ry_back_out": 57.0,
                    "thickness": 6.5, "ang_start_deg": sa0, "ang_end_deg": sa1,
                    "x_shift": cx, "n": 2.4,
                },
                {
                    "z": 848.0, "rx_out": 50.8, "ry_front_out": 50.8, "ry_back_out": 50.8,
                    "thickness": 6.0, "ang_start_deg": sa0, "ang_end_deg": sa1,
                    "x_shift": cx, "n": 2.4,
                },
            ]
        )
        apply_material(th_shell, "shell_pearl", f"{pfx}thigh_{ftag}_shell")
        th_parts.append(th_shell)

    # Brushed titanium accent rings on outer hip yoke & both knee clevis cheeks
    hip_cap = (
        bd.Pos(cx + side * 41.2, 0.0, HIP_PITCH_Z)
        * bd.Rot(0, 90, 0)
        * (bd.Cylinder(22.0, 2.2) - bd.Cylinder(13.5, 3.0))
    )
    apply_material(hip_cap, "titanium_accent", f"{pfx}hip_pitch_ring")
    th_parts.append(hip_cap)

    for sx, xtag in ((1, "pos"), (-1, "neg")):
        kn_ring = (
            bd.Pos(cx + sx * 41.2, 0.0, KNEE_Z)
            * bd.Rot(0, 90, 0)
            * (bd.Cylinder(24.0, 2.2) - bd.Cylinder(15.0, 3.0))
        )
        apply_material(kn_ring, "titanium_accent", f"{pfx}knee_ring_{xtag}")
        th_parts.append(kn_ring)

    th_comp = bd.Compound(children=th_parts, label=f"{pfx}thigh")

    # ------------------------------------------------------------------
    # 4. Sculpted Shin / Tibia with Twin Linear Ankle Actuators & Patella Cap
    # (rotates about X at KNEE_Z = 488, down to ANKLE_Z = 78)
    # ------------------------------------------------------------------
    sh_parts = []

    # Central knee rotary harmonic drum (width=52 along X -> |X-cx|<=26, 4 mm clear of thigh knee fork!)
    kn_drum = bd.Pos(cx, 0.0, KNEE_Z) * bd.Rot(0, 90, 0) * bd.Cylinder(27.5, 52.0)
    # Tapered dark graphite front-biased tibia structural spine (Z = 112..460)
    # Slight anterior bias leaves clean open mechanical bay in the rear calf for twin linear actuators!
    kn_neck = bd.Pos(cx, -2.0, 464.0) * bd.Box(44.0, 40.0, 38.0)
    tibia_spine = loft_stations(
        [
            {"z": 112.0, "rx": 22.0, "ry_front": 26.0, "ry_back": 18.0, "x_shift": cx, "y_shift": -4.0, "n": 2.4},
            {"z": 212.0, "rx": 26.0, "ry_front": 31.0, "ry_back": 18.0, "x_shift": cx, "y_shift": -6.0, "n": 2.4},
            {"z": 330.0, "rx": 31.0, "ry_front": 35.0, "ry_back": 17.0, "x_shift": cx, "y_shift": -8.0, "n": 2.4},
            {"z": 450.0, "rx": 32.0, "ry_front": 35.0, "ry_back": 22.0, "x_shift": cx, "y_shift": -4.0, "n": 2.4},
        ]
    )
    # Ankle Pitch Clevis Fork straddling ankle gimbal along X at |X - cx| = 21.5..28.5 (inner gap 43 mm!)
    ank_ear_l = (
        bd.Pos(cx + 25.0, 0.0, ANKLE_Z) * bd.Rot(0, 90, 0) * bd.Cylinder(17.5, 7.0)
        + bd.Pos(cx + 25.0, 0.0, 98.0) * bd.Box(7.0, 32.0, 38.0)
    )
    ank_ear_r = (
        bd.Pos(cx - 25.0, 0.0, ANKLE_Z) * bd.Rot(0, 90, 0) * bd.Cylinder(17.5, 7.0)
        + bd.Pos(cx - 25.0, 0.0, 98.0) * bd.Box(7.0, 32.0, 38.0)
    )
    ank_bridge = bd.Pos(cx, -2.0, 112.0) * bd.Box(54.0, 34.0, 14.0)

    sh_core = kn_drum + kn_neck + tibia_spine + ank_ear_l + ank_ear_r + ank_bridge
    apply_material(sh_core, "frame_graphite", f"{pfx}shin_core")
    sh_parts.append(sh_core)

    # Sculpted Pearl Anterior Shin Guard (-148 to -32 deg, sweeping smoothly from knee to ankle!)
    shin_front = loft_shell_stations(
        [
            {
                "z": 124.0, "rx_out": 33.5, "ry_front_out": 38.5, "ry_back_out": 30.0,
                "thickness": 5.5, "ang_start_deg": -146.0, "ang_end_deg": -34.0,
                "x_shift": cx, "y_shift": -4.0, "n": 2.4,
            },
            {
                "z": 230.0, "rx_out": 39.0, "ry_front_out": 44.5, "ry_back_out": 34.0,
                "thickness": 6.0, "ang_start_deg": -148.0, "ang_end_deg": -32.0,
                "x_shift": cx, "y_shift": -6.0, "n": 2.4,
            },
            {
                "z": 340.0, "rx_out": 44.0, "ry_front_out": 49.0, "ry_back_out": 36.0,
                "thickness": 6.2, "ang_start_deg": -150.0, "ang_end_deg": -30.0,
                "x_shift": cx, "y_shift": -7.5, "n": 2.4,
            },
            {
                "z": 444.0, "rx_out": 43.0, "ry_front_out": 48.0, "ry_back_out": 36.0,
                "thickness": 6.0, "ang_start_deg": -148.0, "ang_end_deg": -32.0,
                "x_shift": cx, "y_shift": -4.0, "n": 2.4,
            },
        ]
    )
    apply_material(shin_front, "shell_pearl", f"{pfx}shin_front_guard")
    sh_parts.append(shin_front)

    # Sculpted Pearl Patella / Knee Shield mounted cleanly in front of knee drum (Z = 456..512)
    patella = loft_shell_stations(
        [
            {
                "z": 456.0, "rx_out": 34.0, "ry_front_out": 42.0, "ry_back_out": 30.0,
                "thickness": 5.5, "ang_start_deg": -134.0, "ang_end_deg": -46.0,
                "x_shift": cx, "y_shift": -3.0, "n": 2.3,
            },
            {
                "z": 486.0, "rx_out": 37.0, "ry_front_out": 45.0, "ry_back_out": 32.0,
                "thickness": 6.0, "ang_start_deg": -136.0, "ang_end_deg": -44.0,
                "x_shift": cx, "y_shift": -2.0, "n": 2.3,
            },
            {
                "z": 510.0, "rx_out": 31.0, "ry_front_out": 39.0, "ry_back_out": 28.0,
                "thickness": 5.0, "ang_start_deg": -128.0, "ang_end_deg": -52.0,
                "x_shift": cx, "y_shift": -1.0, "n": 2.2,
            },
        ]
    )
    apply_material(patella, "shell_pearl", f"{pfx}knee_patella")
    sh_parts.append(patella)

    # Twin Lateral Sculpted Pearl Calf Cowls framing the open rear linear actuator bay!
    for s_tag, a0, a1 in (("lat", -20.0, 58.0), ("med", 122.0, 200.0)):
        calf_wing = loft_shell_stations(
            [
                {
                    "z": 215.0, "rx_out": 40.0, "ry_front_out": 36.0, "ry_back_out": 46.0,
                    "thickness": 5.2, "ang_start_deg": a0, "ang_end_deg": a1,
                    "x_shift": cx, "y_shift": 4.0, "n": 2.3,
                },
                {
                    "z": 318.0, "rx_out": 46.0, "ry_front_out": 40.0, "ry_back_out": 54.0,
                    "thickness": 5.8, "ang_start_deg": a0, "ang_end_deg": a1,
                    "x_shift": cx, "y_shift": 6.0, "n": 2.3,
                },
                {
                    "z": 412.0, "rx_out": 44.0, "ry_front_out": 38.0, "ry_back_out": 48.0,
                    "thickness": 5.5, "ang_start_deg": a0, "ang_end_deg": a1,
                    "x_shift": cx, "y_shift": 4.0, "n": 2.3,
                },
            ]
        )
        apply_material(calf_wing, "shell_pearl", f"{pfx}calf_cowl_{s_tag}")
        sh_parts.append(calf_wing)

    # OPTIMUS-STYLE TWIN REAR LINEAR ANKLE ACTUATORS (cylinders + titanium collars + chrome pushrods!)
    # Positioned cleanly at X = cx +- 16.5, Y = +27.5 (clear behind tibia_spine Y <= 14 & inside calf cowls!)
    for sx, xtag in ((1, "pos"), (-1, "neg")):
        ax = cx + sx * 16.5
        ay = 27.5
        # Dark anodized linear actuator motor body (Z = 252..386)
        act_body = bd.Pos(ax, ay, 319.0) * bd.Cylinder(10.5, 134.0)
        apply_material(act_body, "actuator_dark", f"{pfx}ankle_lin_act_{xtag}")
        sh_parts.append(act_body)

        # Brushed titanium end collars on top & bottom of linear actuator cylinder
        for ez, etag in ((388.5, "top"), (249.5, "bot")):
            collar = bd.Pos(ax, ay, ez) * bd.Cylinder(11.6, 3.6)
            apply_material(collar, "titanium_accent", f"{pfx}ankle_act_collar_{xtag}_{etag}")
            sh_parts.append(collar)

        # Gleaming hard-chrome pushrod extending down from actuator toward ankle (Z = 122..247)
        rod = bd.Pos(ax, ay, 184.5) * bd.Cylinder(4.2, 125.0)
        apply_material(rod, "chrome_rod", f"{pfx}ankle_pushrod_{xtag}")
        sh_parts.append(rod)

        # Lower titanium clevis collar anchoring pushrod above ankle
        rod_anchor = bd.Pos(ax, ay, 118.5) * bd.Cylinder(6.5, 5.5)
        apply_material(rod_anchor, "titanium_accent", f"{pfx}ankle_rod_anchor_{xtag}")
        sh_parts.append(rod_anchor)

    # Brushed titanium ankle pitch end caps on outer shin ankle fork cheeks
    for sx, xtag in ((1, "pos"), (-1, "neg")):
        ak_ring = (
            bd.Pos(cx + sx * 29.7, 0.0, ANKLE_Z)
            * bd.Rot(0, 90, 0)
            * (bd.Cylinder(14.5, 1.8) - bd.Cylinder(8.5, 2.5))
        )
        apply_material(ak_ring, "titanium_accent", f"{pfx}ankle_ring_{xtag}")
        sh_parts.append(ak_ring)

    sh_comp = bd.Compound(children=sh_parts, label=f"{pfx}shin")

    # ------------------------------------------------------------------
    # 5. 2-DoF Hooke Universal Ankle Gimbal Spider (Z = ANKLE_Z = 78)
    # ------------------------------------------------------------------
    # Pitch barrel along X (|X-cx| <= 18 clears shin fork +-21.5!)
    # Roll barrel along Y (|Y| <= 18 clears foot roll fork +-22!)
    ag_x = bd.Pos(cx, 0.0, ANKLE_Z) * bd.Rot(0, 90, 0) * bd.Cylinder(15.0, 36.0)
    ag_y = bd.Pos(cx, 0.0, ANKLE_Z) * bd.Rot(90, 0, 0) * bd.Cylinder(13.5, 36.0)
    ag_core = ag_x + ag_y
    apply_material(ag_core, "titanium_accent", f"{pfx}ankle_gimbal_spider")
    ag_comp = bd.Compound(children=[ag_core], label=f"{pfx}ankle_gimbal")

    # ------------------------------------------------------------------
    # 6. Contoured Athletic Foot (Main Chassis + Pearl Instep + Sole + Wireless Charge Coil)
    # ------------------------------------------------------------------
    ft_parts = []

    # Matte elastomer non-slip main sole resting FLAT at exact Z = 0.0..5.2
    sole_outer = bd.extrude(_foot_main_profile(FOOT_SOLE_Z, cx), 5.2, dir=(0, 0, 1))
    # Cut clean recessed circular pocket at bottom midfoot for Figure 03 inductive charging coil!
    coil_pocket = bd.Pos(cx, -32.0, 1.4) * bd.Cylinder(23.0, 3.0)
    sole_main = sole_outer - coil_pocket
    apply_material(sole_main, "elastomer", f"{pfx}foot_sole_main")
    ft_parts.append(sole_main)

    # Recessed Figure 03 copper wireless inductive charging coil pad (Z = 0.8..2.3, cleanly recessed!)
    coil_ring = bd.Pos(cx, -32.0, 1.6) * (
        bd.Cylinder(21.5, 1.4) - bd.Cylinder(12.5, 2.0)
    )
    apply_material(coil_ring, "copper_coil", f"{pfx}foot_wireless_charge_coil")
    ft_parts.append(coil_ring)

    # Dark graphite structural foot chassis (Z = 5.6..36) + fore/aft Ankle Roll Clevis Ears at Y = +-25
    f_bot = _foot_main_profile(5.6, cx)
    foot_mid_pts = [
        (cx - 27.0, FOOT_HEEL_Y - 14.0, 22.0),
        (cx - 29.0, 16.0, 22.0),
        (cx - 35.0, -48.0, 22.0),
        (cx - 37.0, FOOT_FORE_BREAK_Y + 14.0, 22.0),
        (cx - 28.0, FOOT_FORE_BREAK_Y + 4.0, 22.0),
        (cx,        FOOT_FORE_BREAK_Y + 3.0, 22.0),
        (cx + 28.0, FOOT_FORE_BREAK_Y + 4.0, 22.0),
        (cx + 37.0, FOOT_FORE_BREAK_Y + 14.0, 22.0),
        (cx + 35.0, -48.0, 22.0),
        (cx + 29.0, 16.0, 22.0),
        (cx + 27.0, FOOT_HEEL_Y - 14.0, 22.0),
        (cx + 16.0, FOOT_HEEL_Y - 3.0, 22.0),
        (cx,        FOOT_HEEL_Y - 1.0, 22.0),
        (cx - 16.0, FOOT_HEEL_Y - 3.0, 22.0),
    ]
    f_top = bd.Face(bd.Wire(bd.Edge.make_spline(foot_mid_pts, periodic=True)))
    foot_chassis_base = bd.loft([f_bot, f_top])

    # Ankle pedestal rising cleanly under ankle gimbal + fore/aft roll clevis ears at Y = +-25 (inner gap 43 mm!)
    # Fore/aft roll ears stay strictly |Y| = 21.5..28.5 (3.5 mm clear of ankle gimbal roll barrel +-18!)
    fr_ear_f = (
        bd.Pos(cx, -25.0, ANKLE_Z) * bd.Rot(90, 0, 0) * bd.Cylinder(14.5, 7.0)
        + bd.Pos(cx, -25.0, 49.0) * bd.Box(28.0, 7.0, 56.0)
    )
    fr_ear_b = (
        bd.Pos(cx, 25.0, ANKLE_Z) * bd.Rot(90, 0, 0) * bd.Cylinder(14.5, 7.0)
        + bd.Pos(cx, 25.0, 49.0) * bd.Box(28.0, 7.0, 56.0)
    )
    fr_plinth = bd.Pos(cx, 0.0, 34.0) * bd.Box(38.0, 62.0, 28.0)

    # Central forefoot toe hinge pin protruding forward to Y = TOE_Y = -126, Z = TOE_Z = 13
    toe_pin = (
        bd.Pos(cx, TOE_Y, TOE_Z) * bd.Rot(0, 90, 0) * bd.Cylinder(4.5, 20.0)
        + bd.Pos(cx, -120.5, TOE_Z) * bd.Box(20.0, 12.0, 8.5)
    )

    # Cut clean machined hinge pockets on front of foot chassis so toe clevis ears swing freely!
    pocket_l = bd.Pos(cx + 17.0, TOE_Y + 2.0, TOE_Z) * bd.Box(9.2, 16.0, 14.0)
    pocket_r = bd.Pos(cx - 17.0, TOE_Y + 2.0, TOE_Z) * bd.Box(9.2, 16.0, 14.0)
    ft_core = (foot_chassis_base - [pocket_l, pocket_r]) + fr_ear_f + fr_ear_b + fr_plinth + toe_pin
    apply_material(ft_core, "frame_graphite", f"{pfx}foot_chassis")
    ft_parts.append(ft_core)

    # Sleek Pearl Contoured Instep / Forefoot Shell (sits cleanly over the front arch, Z = 24..46, Y = -114..-32!)
    instep = loft_stations(
        [
            {"z": 24.0, "rx": 36.0, "ry_front": 40.0, "ry_back": 36.0, "x_shift": cx, "y_shift": -74.0, "n": 2.5},
            {"z": 36.0, "rx": 31.0, "ry_front": 32.0, "ry_back": 34.0, "x_shift": cx, "y_shift": -66.0, "n": 2.4},
            {"z": 46.0, "rx": 22.0, "ry_front": 20.0, "ry_back": 24.0, "x_shift": cx, "y_shift": -56.0, "n": 2.3},
        ]
    )
    apply_material(instep, "shell_pearl", f"{pfx}foot_instep_shell")
    ft_parts.append(instep)

    # Sleek Pearl Heel Counter Cup wrapping the rear of the foot (Y = +35..+64, Z = 24..44)
    heel_cap = loft_stations(
        [
            {"z": 24.0, "rx": 26.0, "ry_front": 10.0, "ry_back": 15.0, "x_shift": cx, "y_shift": 48.0, "n": 2.4},
            {"z": 36.0, "rx": 23.0, "ry_front": 8.0, "ry_back": 13.0, "x_shift": cx, "y_shift": 47.0, "n": 2.3},
            {"z": 44.0, "rx": 18.0, "ry_front": 6.0, "ry_back": 10.0, "x_shift": cx, "y_shift": 46.0, "n": 2.2},
        ]
    )
    apply_material(heel_cap, "shell_pearl", f"{pfx}foot_heel_cap")
    ft_parts.append(heel_cap)

    ft_comp = bd.Compound(children=ft_parts, label=f"{pfx}foot")

    # ------------------------------------------------------------------
    # 7. Articulated Split Toe Box (Optimus Gen 2/3 signature foot detail!)
    # Rests flat at Z = 0.0..23, hinges about X at (cx, TOE_Y = -126, TOE_Z = 13)
    # ------------------------------------------------------------------
    toe_parts = []

    # Matte elastomer toe tread pad at Z = 0.0..5.0
    toe_sole = bd.extrude(_foot_toe_profile(FOOT_SOLE_Z, cx, scale=1.0), 5.0, dir=(0, 0, 1))
    apply_material(toe_sole, "elastomer", f"{pfx}toe_sole")
    toe_parts.append(toe_sole)

    # Dark graphite toe structural base + dual clevis ears straddling toe_pin (|X-cx| = 14..20!)
    toe_base = bd.loft(
        [
            _foot_toe_profile(5.4, cx, scale=0.98),
            _foot_toe_profile(14.5, cx, scale=0.88),
        ]
    )
    t_ear_l = (
        bd.Pos(cx + 17.0, TOE_Y, TOE_Z) * bd.Rot(0, 90, 0) * bd.Cylinder(4.8, 6.0)
        + bd.Pos(cx + 17.0, TOE_Y - 7.5, 11.5) * bd.Box(6.0, 14.0, 7.5)
    )
    t_ear_r = (
        bd.Pos(cx - 17.0, TOE_Y, TOE_Z) * bd.Rot(0, 90, 0) * bd.Cylinder(4.8, 6.0)
        + bd.Pos(cx - 17.0, TOE_Y - 7.5, 11.5) * bd.Box(6.0, 14.0, 7.5)
    )
    toe_core = toe_base + t_ear_l + t_ear_r
    apply_material(toe_core, "frame_graphite", f"{pfx}toe_core")
    toe_parts.append(toe_core)

    # Sculpted pearl aerodynamic toe cap (Z = 16.0..23.8 -> >= 1.2 mm above toe_core & ears!)
    toe_cap = bd.loft(
        [
            _foot_toe_profile(16.2, cx, scale=0.84),
            _foot_toe_profile(21.0, cx, scale=0.66),
            _foot_toe_profile(23.8, cx, scale=0.38),
        ]
    )
    apply_material(toe_cap, "shell_pearl", f"{pfx}toe_shell")
    toe_parts.append(toe_cap)

    toe_comp = bd.Compound(children=toe_parts, label=f"{pfx}toe")

    # ------------------------------------------------------------------
    # 8. Connect All 6 Internal Leg Joints (hip_yaw connected to pelvis in humanoid.py)
    # ------------------------------------------------------------------
    connect_revolute(
        f"{pfx}hip_roll",
        hy_comp,
        hr_comp,
        origin=(cx, 0.0, HIP_PITCH_Z),
        direction=(0.0, float(-side), 0.0),
        angular_range=RANGES["hip_roll"],
    )
    connect_revolute(
        f"{pfx}hip_pitch",
        hr_comp,
        th_comp,
        origin=(cx, 0.0, HIP_PITCH_Z),
        direction=(-1.0, 0.0, 0.0),
        angular_range=RANGES["hip_pitch"],
    )
    connect_revolute(
        f"{pfx}knee_pitch",
        th_comp,
        sh_comp,
        origin=(cx, 0.0, KNEE_Z),
        direction=(1.0, 0.0, 0.0),
        angular_range=RANGES["knee_pitch"],
    )
    connect_revolute(
        f"{pfx}ankle_pitch",
        sh_comp,
        ag_comp,
        origin=(cx, 0.0, ANKLE_Z),
        direction=(-1.0, 0.0, 0.0),
        angular_range=RANGES["ankle_pitch"],
    )
    connect_revolute(
        f"{pfx}ankle_roll",
        ag_comp,
        ft_comp,
        origin=(cx, 0.0, ANKLE_Z),
        direction=(0.0, float(-side), 0.0),
        angular_range=RANGES["ankle_roll"],
    )
    connect_revolute(
        f"{pfx}toe_pitch",
        ft_comp,
        toe_comp,
        origin=(cx, TOE_Y, TOE_Z),
        direction=(-1.0, 0.0, 0.0),
        angular_range=RANGES["toe_pitch"],
    )

    leg_asm = bd.Compound(
        children=[hy_comp, hr_comp, th_comp, sh_comp, ag_comp, ft_comp, toe_comp],
        label=f"leg_{side_name(side)}",
    )
    return leg_asm, hy_comp


@model
def leg_left():
    asm, _ = build_leg_assembly(side=1)
    # Assert sole rests cleanly at Z = 0.0
    z_min = asm.bounding_box().min.Z
    assert abs(z_min - FOOT_SOLE_Z) < 0.2, f"Expected sole at Z=0, got {z_min}"
    mechanism_state(asm, "stand")
    mechanism_state(
        asm,
        "stride",
        l_hip_pitch=34.0,
        l_knee_pitch=52.0,
        l_ankle_pitch=14.0,
        l_toe_pitch=24.0,
    )
    mechanism_state(
        asm,
        "deep_bend",
        l_hip_pitch=72.0,
        l_knee_pitch=110.0,
        l_ankle_pitch=24.0,
    )
    return asm


@model
def leg_right():
    asm, _ = build_leg_assembly(side=-1)
    z_min = asm.bounding_box().min.Z
    assert abs(z_min - FOOT_SOLE_Z) < 0.2, f"Expected sole at Z=0, got {z_min}"
    mechanism_state(asm, "stand")
    return asm


if __name__ == "__main__":
    leg_left()
