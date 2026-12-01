"""Dexterous 5-finger humanoid hand (Optimus Gen 3 / Figure 03 class) with:
- Sculpted graphite palm core + pearl ceramic dorsal plate + tactile palm pad
- Embedded Figure 03-style palm camera with brushed titanium bezel
- 4 three-phalanx fingers + 2-phalanx opposable thumb with elastomer fingertip sensors
- Coupled single-control grip kinematics via gear_pair (`l_hand_grip` / `r_hand_grip`)

Built in world coordinates at X = side * SHOULDER_ROLL_X, Y = ARM_Y, wrist at WRIST_Z.
Palm faces inward (-side * X); thumb sits on the anterior (-Y) side.
"""

import math
import build123d as bd
from cad import model
from cad.build123d import gear_pair, mechanism_state

from geometry_utils import apply_material, capsule_z, connect_revolute, loft_stations
from specs import (
    ARM_Y,
    FINGER_GRIP_ANGLES,
    FINGER_SPECS,
    KNUCKLE_Z,
    SHOULDER_ROLL_X,
    WRIST_Z,
    side_name,
    side_prefix,
)


def _build_phalanx(
    cx: float,
    cy: float,
    z_top_joint: float,
    length: float,
    width_y: float,
    depth_x: float,
    side: int,
    label_prefix: str,
    is_distal: bool = False,
) -> bd.Compound:
    """Build one clean articulated finger phalanx hanging downward from z_top_joint.

    Uses a concentric cylindrical knuckle ear straddling the parent pin + a bevelled
    body starting 4.2 mm below z_top_joint so curling up to 76 deg has zero overlap!
    """
    parts = []
    rx = depth_x / 2.0
    ry = width_y / 2.0

    # Body spans cleanly below the top hinge clearance zone (z_top_joint - 4.4 down to z_bot)
    z_body_top = z_top_joint - 4.4
    z_body_bot = z_top_joint - length + (0.0 if is_distal else 4.4)
    if z_body_bot > z_body_top - 4.0:
        z_body_bot = z_body_top - 4.0

    # Sleek rounded phalanx main body (pearl dorsal aesthetic)
    body = capsule_z(
        (cx, cy),
        z_bot=z_body_bot,
        z_top=z_body_top,
        rx=rx * 0.92,
        ry=ry * 0.92,
        n=2.3,
        cap_frac=0.22,
    )

    # Slender outer clevis ears straddling the parent's central knuckle pin (|y - cy| = 3.8..5.6)
    ear_r = min(3.4, rx * 0.56)
    ear_thick = 1.8
    ear_span_half = max(3.6, ry * 0.62)
    ears = []
    for s_y in (-1, 1):
        ey = cy + s_y * ear_span_half
        ear_cyl = (
            bd.Pos(cx, ey, z_top_joint) * bd.Rot(90, 0, 0) * bd.Cylinder(ear_r, ear_thick)
        )
        ear_neck = (
            bd.Pos(cx, ey, (z_top_joint + z_body_top) / 2.0 - 1.5)
            * bd.Box(ear_r * 1.6, ear_thick, 7.5)
        )
        ears.append(ear_cyl + ear_neck)

    # Bottom central knuckle pin belonging to this phalanx (for next child phalanx)
    if not is_distal:
        z_next = z_top_joint - length
        pin_r = min(3.2, rx * 0.52)
        pin_w = max(4.2, (ear_span_half - ear_thick / 2.0 - 0.9) * 2.0)
        pin = bd.Pos(cx, cy, z_next) * bd.Rot(90, 0, 0) * bd.Cylinder(pin_r, pin_w)
        pin_neck = (
            bd.Pos(cx, cy, (z_body_bot + z_next) / 2.0 + 1.2)
            * bd.Box(pin_r * 1.5, pin_w * 0.92, 7.0)
        )
        phalanx_solid = body + ears[0] + ears[1] + pin + pin_neck
    else:
        phalanx_solid = body + ears[0] + ears[1]

    apply_material(phalanx_solid, "shell_pearl", f"{label_prefix}_body")
    parts.append(phalanx_solid)

    # Soft-touch dark elastomer tactile fingertip sensor pad on palmar (-side * X) face!
    if is_distal:
        pad_h = max(6.0, (z_body_top - z_body_bot) * 0.56)
        pad_z = z_body_bot + pad_h * 0.58
        pad = (
            bd.Pos(cx - side * (rx * 0.92 + 1.35), cy, pad_z)
            * bd.Box(1.5, width_y * 0.58, pad_h)
        )
        try:
            pad = pad.chamfer(0.5, None, pad.edges())
        except Exception:
            pass
        apply_material(pad, "elastomer", f"{label_prefix}_tactile_pad")
        parts.append(pad)

    return bd.Compound(children=parts, label=label_prefix)


def build_hand_assembly(side: int):
    """Build a complete 5-finger articulated humanoid hand with coupled grip.

    Returns (hand_compound, palm_compound, grip_coupling_name).
    """
    pfx = side_prefix(side)
    cx = side * SHOULDER_ROLL_X
    cy = ARM_Y

    # ------------------------------------------------------------------
    # 1. Sculpted Ergonomic Palm (Z = 759..834) + Wrist Knuckle Hub (Z = 845)
    # ------------------------------------------------------------------
    palm_parts = []

    palm_core = loft_stations(
        [
            {"z": 760.0, "rx": 9.0, "ry_front": 34.0, "ry_back": 37.0, "x_shift": cx, "y_shift": cy, "n": 2.6, "pts": 24},
            {"z": 792.0, "rx": 10.5, "ry_front": 35.0, "ry_back": 37.0, "x_shift": cx, "y_shift": cy, "n": 2.6, "pts": 24},
            {"z": 822.0, "rx": 9.5, "ry_front": 26.0, "ry_back": 26.0, "x_shift": cx, "y_shift": cy, "n": 2.5, "pts": 24},
            {"z": 835.0, "rx": 8.0, "ry_front": 12.0, "ry_back": 12.0, "x_shift": cx, "y_shift": cy, "n": 2.2, "pts": 24},
        ]
    )
    # Wrist pitch central hub at Z = WRIST_Z = 845 (width along Y = 22 mm -> clears forearm fork +-16.5!)
    wrist_hub = (
        bd.Pos(cx, cy, WRIST_Z) * bd.Rot(90, 0, 0) * bd.Cylinder(11.0, 22.0)
        + bd.Pos(cx, cy, 838.5) * bd.Box(15.0, 21.0, 14.0)
    )

    # Knuckle mounting pins protruding downward from palm bottom to Z = KNUCKLE_Z = 754
    knuckle_pins = []
    for fname, y_off, _, w_y, d_x in FINGER_SPECS:
        fy = cy + y_off
        pin_r = min(3.4, (d_x / 2.0) * 0.54)
        pin_w = max(4.2, ((w_y / 2.0) * 0.62 - 0.9 - 0.9) * 2.0)
        k_pin = bd.Pos(cx, fy, KNUCKLE_Z) * bd.Rot(90, 0, 0) * bd.Cylinder(pin_r, pin_w)
        k_neck = bd.Pos(cx, fy, (KNUCKLE_Z + 762.0) / 2.0) * bd.Box(pin_r * 1.5, pin_w * 0.92, 9.0)
        knuckle_pins.append(k_pin + k_neck)

    # Thumb base mounting boss on anterior (-Y) edge of palm at Z = 804
    # Bridge stays cleanly above thumb clevis ears (Z = 810.5) and drops into central pin (|y-ty0|<=2.2)!
    thumb_origin = (cx - side * 8.5, cy - 44.5, 804.0)
    thumb_pin = (
        bd.Pos(*thumb_origin)
        * bd.Rot(90, 0, 0)
        * bd.Cylinder(3.2, 4.4)
    )
    thumb_neck = bd.Pos(cx - side * 8.5, cy - 44.5, 808.0) * bd.Box(5.0, 4.4, 7.0)
    thumb_stem = bd.Pos(cx - side * 5.0, cy - 38.0, 811.5) * bd.Box(9.5, 16.0, 4.5)
    thumb_mount = thumb_pin + thumb_neck + thumb_stem

    palm_solid = palm_core + wrist_hub + thumb_mount
    for kp in knuckle_pins:
        palm_solid = palm_solid + kp

    # Cut clean circular recess on inner (-side * X) palm face for Figure 03 palm camera!
    cam_recess = (
        bd.Pos(cx - side * 10.0, cy, 796.0) * bd.Rot(0, 90, 0) * bd.Cylinder(7.6, 8.0)
    )
    palm_solid = palm_solid - cam_recess
    apply_material(palm_solid, "frame_graphite", f"{pfx}palm_core")
    palm_parts.append(palm_solid)

    # Sculpted contoured pearl dorsal back-of-hand armor plate (1.5 mm proud on +side * X face)
    dorsal_plate = loft_stations(
        [
            {"z": 766.0, "rx": 1.8, "ry_front": 27.0, "ry_back": 29.0, "x_shift": cx + side * 13.0, "y_shift": cy + 1.0, "n": 2.5, "pts": 20},
            {"z": 795.0, "rx": 2.2, "ry_front": 29.0, "ry_back": 31.0, "x_shift": cx + side * 13.4, "y_shift": cy + 1.0, "n": 2.5, "pts": 20},
            {"z": 822.0, "rx": 1.7, "ry_front": 22.0, "ry_back": 22.0, "x_shift": cx + side * 12.6, "y_shift": cy + 1.0, "n": 2.4, "pts": 20},
        ]
    )
    apply_material(dorsal_plate, "shell_pearl", f"{pfx}palm_dorsal_plate")
    palm_parts.append(dorsal_plate)

    # Embedded Figure 03-style Palm Camera (recessed cleanly inside cam_recess, zero overlap!)
    palm_cam_ring = (
        bd.Pos(cx - side * 10.2, cy, 796.0)
        * bd.Rot(0, 90, 0)
        * (bd.Cylinder(6.8, 2.2) - bd.Cylinder(4.4, 3.0))
    )
    apply_material(palm_cam_ring, "titanium_accent", f"{pfx}palm_cam_bezel")
    palm_parts.append(palm_cam_ring)

    palm_cam_lens = (
        bd.Pos(cx - side * 10.0, cy, 796.0)
        * bd.Rot(0, 90, 0)
        * bd.Cylinder(4.1, 1.8)
    )
    apply_material(palm_cam_lens, "optics_lens", f"{pfx}palm_cam_lens")
    palm_parts.append(palm_cam_lens)

    # Soft elastomer lower palmar grip pad (below camera, Z = 766..782)
    palm_pad = bd.Pos(cx - side * 11.4, cy + 2.0, 773.0) * bd.Box(1.8, 48.0, 16.0)
    try:
        palm_pad = palm_pad.chamfer(0.6, None, palm_pad.edges())
    except Exception:
        pass
    apply_material(palm_pad, "elastomer", f"{pfx}palm_grip_pad")
    palm_parts.append(palm_pad)

    palm_comp = bd.Compound(children=palm_parts, label=f"{pfx}palm")

    # ------------------------------------------------------------------
    # 2. Four Articulated Multi-Phalanx Fingers (Index, Middle, Ring, Pinky)
    # ------------------------------------------------------------------
    finger_children = []
    grip_ratios: dict[str, float] = {}
    curl_dir = (0.0, float(side), 0.0)  # +angle curls fingers inward (-side * X) toward palm!

    for fname, y_off, (l1, l2, l3), w_y, d_x in FINGER_SPECS:
        fy = cy + y_off
        z_mcp = KNUCKLE_Z
        z_pip = z_mcp - l1
        z_dip = z_pip - l2

        prox = _build_phalanx(cx, fy, z_mcp, l1, w_y, d_x, side, f"{pfx}{fname}_prox", is_distal=False)
        mid = _build_phalanx(cx, fy, z_pip, l2, w_y * 0.92, d_x * 0.92, side, f"{pfx}{fname}_mid", is_distal=False)
        dist = _build_phalanx(cx, fy, z_dip, l3, w_y * 0.84, d_x * 0.84, side, f"{pfx}{fname}_dist", is_distal=True)

        j_mcp = f"{pfx}{fname}_mcp"
        j_pip = f"{pfx}{fname}_pip"
        j_dip = f"{pfx}{fname}_dip"

        a_mcp = FINGER_GRIP_ANGLES["mcp"]
        a_pip = FINGER_GRIP_ANGLES["pip"]
        a_dip = FINGER_GRIP_ANGLES["dip"]

        connect_revolute(j_mcp, palm_comp, prox, (cx, fy, z_mcp), curl_dir, (0.0, a_mcp))
        connect_revolute(j_pip, prox, mid, (cx, fy, z_pip), curl_dir, (0.0, a_pip))
        connect_revolute(j_dip, mid, dist, (cx, fy, z_dip), curl_dir, (0.0, a_dip))

        grip_ratios[j_mcp] = a_mcp
        grip_ratios[j_pip] = a_pip
        grip_ratios[j_dip] = a_dip
        finger_children.extend([prox, mid, dist])

    # ------------------------------------------------------------------
    # 3. Opposable 2-Phalanx Thumb (anterior -Y side, swings inward & across palm!)
    # ------------------------------------------------------------------
    tx0, ty0, tz0 = thumb_origin
    th_l1, th_l2 = 30.0, 23.0
    th_cx = tx0
    th_cy = ty0
    th_z_mcp = tz0
    th_z_ip = th_z_mcp - th_l1

    thumb_prox = _build_phalanx(
        th_cx, th_cy, th_z_mcp, th_l1, 14.5, 13.5, side, f"{pfx}thumb_prox", is_distal=False
    )
    thumb_dist = _build_phalanx(
        th_cx, th_cy, th_z_ip, th_l2, 13.5, 12.2, side, f"{pfx}thumb_dist", is_distal=True
    )

    # Opposition axis: axis_y = side*0.92, axis_z = -0.39*side
    # Both sides swing inward (-side*X) AND across palm (+Y) to oppose the fingertips!
    th_axis = (0.0, side * 0.92, -0.39 * side)
    j_tmcp = f"{pfx}thumb_mcp"
    j_tip = f"{pfx}thumb_ip"
    a_tmcp = FINGER_GRIP_ANGLES["thumb_mcp"]
    a_tip = FINGER_GRIP_ANGLES["thumb_ip"]

    connect_revolute(j_tmcp, palm_comp, thumb_prox, (th_cx, th_cy, th_z_mcp), th_axis, (0.0, a_tmcp))
    connect_revolute(j_tip, thumb_prox, thumb_dist, (th_cx, th_cy, th_z_ip), (0.0, float(side), 0.0), (0.0, a_tip))

    grip_ratios[j_tmcp] = a_tmcp
    grip_ratios[j_tip] = a_tip
    finger_children.extend([thumb_prox, thumb_dist])

    hand_asm = bd.Compound(
        children=[palm_comp] + finger_children,
        label=f"hand_{side_name(side)}",
    )
    grip_name = f"{pfx}hand_grip"
    gear_pair(hand_asm, grip_name, **grip_ratios)
    return hand_asm, palm_comp, grip_name


@model
def hand_left():
    asm, _, grip = build_hand_assembly(side=1)
    mechanism_state(asm, "open", **{grip: 0.0})
    mechanism_state(asm, "relaxed", **{grip: 0.25})
    mechanism_state(asm, "grasp", **{grip: 1.0})
    return asm


@model
def hand_right():
    asm, _, grip = build_hand_assembly(side=-1)
    mechanism_state(asm, "open", **{grip: 0.0})
    mechanism_state(asm, "relaxed", **{grip: 0.25})
    mechanism_state(asm, "grasp", **{grip: 1.0})
    return asm


if __name__ == "__main__":
    hand_left()
