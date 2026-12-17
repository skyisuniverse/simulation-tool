"""PLASMA-HAND H5: 20-DOF Dexterous 5-Finger Humanoid Robotic Hand.

Made 100% from flat metal components producible on a 2D CNC Plasma Cutting
machine across three standard metal sheet stocks (zero CNC milling, zero lathe
turning, zero sheet bending):
  - 2.0 mm 6061-T6 Aluminum sheet (palm shells, interlocking egg-crate spars &
    bulkheads, wrist collar & neck gussets, monolithic Thumb CMC mount ears)
  - 1.5 mm 304 Stainless Steel sheet (wrist mounting flange, 2-DOF MCP Cardan
    splay gimbals, sculpted twin phalanx cheeks, dorsal armor bridges, laminated
    fingertip spines, internal palm actuation bellcrank rockers)
  - 1.2 mm C510 Phosphor Bronze sheet (interlocking cruciform '+' pivot axles at
    all 20 revolute joints, serrated palmar tactile grip pads, mortised fingertip
    pads, internal palm tendon tensioner levers)

Kinematics:
  - 20 Revolute Joints total across 5 fingers (4 DOFs per finger):
      * Index, Middle, Ring, Pinky: MCP splay (+Y), MCP flex (+X), coupled PIP+DIP curl (+X)
      * Opposable Thumb: CMC opposition (+Z), CMC abduction/adduction (+Y), MCP flex (+Y), IP flex (+Y)
  - 4 anatomical PIP/DIP gear_pair couplings -> 16 intuitive DOF controls
  - 8 named mechanism states (open, relaxed, splay_wide, precision_pinch,
    tripod_grasp, power_fist, point_index, peace_sign)
  - 3 interactive configuration sequences (dexterity_demo, power_grip, finger_wave)

Check: cad model dfm "$ID" --process sheet --kerf 0.5 --sheet-size 1219x2438
"""

import build123d as bd
from cad import model
from cad.build123d import (
    animation,
    configuration_sequence,
    gear_pair,
    mechanism_state,
)

from finger import (
    build_distal_phalanx,
    build_mcp_yoke,
    build_middle_phalanx,
    build_proximal_phalanx,
)
from lib.plasma_parts import make_cruciform_pin_pair
from lib.spec import (
    FINGER_SPECS,
    PALM_Y_OUTER,
    PIN_W_LARGE,
    T_AL,
    THUMB_CMC_ORIGIN,
    THUMB_EAR_Z_HIGH,
    THUMB_EAR_Z_LOW,
)
from palm import palm_chassis
from thumb import (
    build_thumb_distal,
    build_thumb_metacarpal,
    build_thumb_proximal,
    build_thumb_turret,
    thumb_kinematics_points,
)


def _pin_y_at(origin):
    """Place a cruciform pin (local X axis) aligned with world +Y at origin."""
    return bd.Location(bd.Plane(origin=origin, x_dir=(0, 1, 0), z_dir=(0, 0, 1)))


def _pin_z_at(origin):
    """Place a cruciform pin (local X axis) aligned with world +Z at origin."""
    return bd.Location(bd.Plane(origin=origin, x_dir=(0, 0, 1), z_dir=(1, 0, 0)))


@model
def plasma_hand_h5():
    """Complete 20-DOF articulated 5-finger CNC plasma-cut dexterous humanoid hand."""
    # -----------------------------------------------------------------------
    # 1. Grounded base: Palm chassis + Wrist + 5 base cruciform pivot pins
    # -----------------------------------------------------------------------
    palm_core = palm_chassis().shape
    base_pins = []

    # 4 MCP Splay Cruciform Bronze Pins along +Y (span = 22.0 mm across palm outer plates)
    splay_span = 2.0 * PALM_Y_OUTER  # 22.0 mm
    for fname, spec in FINGER_SPECS.items():
        pa, pb = make_cruciform_pin_pair(
            span=splay_span,
            shank_w=PIN_W_LARGE,
            label_prefix=f"{fname}_splay_pin",
        )
        loc = _pin_y_at((spec["x"], 0.0, spec["z_splay"]))
        base_pins.append(loc * pa)
        base_pins.append(loc * pb)

    # 1 Thumb CMC Opposition Cruciform Bronze Pin along +Z (span = 22.0 mm across CMC ears)
    thumb_opp_span = (THUMB_EAR_Z_HIGH - THUMB_EAR_Z_LOW) + T_AL  # 22.0 mm
    tpa, tpb = make_cruciform_pin_pair(
        span=thumb_opp_span,
        shank_w=PIN_W_LARGE,
        label_prefix="thumb_opp_pin",
    )
    tloc = _pin_z_at(THUMB_CMC_ORIGIN)
    base_pins.append(tloc * tpa)
    base_pins.append(tloc * tpb)

    palm_base = bd.Compound(children=[palm_core, *base_pins], label="palm_base")

    # -----------------------------------------------------------------------
    # 2. Four articulated fingers (Index, Middle, Ring, Pinky) — 16 joints
    # -----------------------------------------------------------------------
    all_links = [palm_base]
    finger_order = ("index", "middle", "ring", "pinky")

    for fname in finger_order:
        spec = FINGER_SPECS[fname]
        x_f = spec["x"]
        z_splay = spec["z_splay"]
        z_mcp = spec["z_mcp"]
        z_pip = z_mcp + spec["l_prox"]
        z_dip = z_pip + spec["l_mid"]

        yoke = build_mcp_yoke(fname)
        prox = build_proximal_phalanx(fname)
        mid = build_middle_phalanx(fname)
        dist = build_distal_phalanx(fname)

        # Joint 1: MCP Splay (+Y axis)
        j_splay = bd.RevoluteJoint(
            f"{fname}_mcp_splay",
            palm_base,
            axis=bd.Axis((x_f, 0.0, z_splay), (0, 1, 0)),
            angular_range=spec["splay_lim"],
        )
        bd.RigidJoint(f"{fname}_mcp_splay", yoke, j_splay.location)
        j_splay.connect_to(yoke.joints[f"{fname}_mcp_splay"], angle=0.0)

        # Joint 2: MCP Flex (+X axis, curls +Z toward -Y palmar)
        j_mcp = bd.RevoluteJoint(
            f"{fname}_mcp_flex",
            yoke,
            axis=bd.Axis((x_f, 0.0, z_mcp), (1, 0, 0)),
            angular_range=(-5.0, 88.0),
        )
        bd.RigidJoint(f"{fname}_mcp_flex", prox, j_mcp.location)
        j_mcp.connect_to(prox.joints[f"{fname}_mcp_flex"], angle=0.0)

        # Joint 3: PIP Flex (+X axis)
        j_pip = bd.RevoluteJoint(
            f"{fname}_pip",
            prox,
            axis=bd.Axis((x_f, 0.0, z_pip), (1, 0, 0)),
            angular_range=(0.0, 95.0),
        )
        bd.RigidJoint(f"{fname}_pip", mid, j_pip.location)
        j_pip.connect_to(mid.joints[f"{fname}_pip"], angle=0.0)

        # Joint 4: DIP Flex (+X axis)
        j_dip = bd.RevoluteJoint(
            f"{fname}_dip",
            mid,
            axis=bd.Axis((x_f, 0.0, z_dip), (1, 0, 0)),
            angular_range=(0.0, 72.0),
        )
        bd.RigidJoint(f"{fname}_dip", dist, j_dip.location)
        j_dip.connect_to(dist.joints[f"{fname}_dip"], angle=0.0)

        all_links.extend([yoke, prox, mid, dist])

    # -----------------------------------------------------------------------
    # 3. 4-DOF Opposable Thumb — 4 joints
    # -----------------------------------------------------------------------
    tpts = thumb_kinematics_points()
    t_turret = build_thumb_turret()
    t_meta = build_thumb_metacarpal()
    t_prox = build_thumb_proximal()
    t_dist = build_thumb_distal()

    # Joint 17: Thumb CMC Opposition (+Z axis swings thumb forward to -Y and across to +X!)
    j_t_opp = bd.RevoluteJoint(
        "thumb_cmc_opp",
        palm_base,
        axis=bd.Axis(tpts["p_opp"], (0, 0, 1)),
        angular_range=(-10.0, 112.0),
    )
    bd.RigidJoint("thumb_cmc_opp", t_turret, j_t_opp.location)
    j_t_opp.connect_to(t_turret.joints["thumb_cmc_opp"], angle=0.0)

    # Joint 18: Thumb CMC Abduction/Adduction (+Y local axis)
    j_t_abd = bd.RevoluteJoint(
        "thumb_cmc_abd",
        t_turret,
        axis=bd.Axis(tpts["p_abd"], (0, 1, 0)),
        angular_range=(-18.0, 32.0),
    )
    bd.RigidJoint("thumb_cmc_abd", t_meta, j_t_abd.location)
    j_t_abd.connect_to(t_meta.joints["thumb_cmc_abd"], angle=0.0)

    # Joint 19: Thumb MCP Flexion (+Y local axis)
    j_t_mcp = bd.RevoluteJoint(
        "thumb_mcp",
        t_meta,
        axis=bd.Axis(tpts["p_mcp"], (0, 1, 0)),
        angular_range=(-5.0, 65.0),
    )
    bd.RigidJoint("thumb_mcp", t_prox, j_t_mcp.location)
    j_t_mcp.connect_to(t_prox.joints["thumb_mcp"], angle=0.0)

    # Joint 20: Thumb IP Flexion (+Y local axis)
    j_t_ip = bd.RevoluteJoint(
        "thumb_ip",
        t_prox,
        axis=bd.Axis(tpts["p_ip"], (0, 1, 0)),
        angular_range=(-5.0, 75.0),
    )
    bd.RigidJoint("thumb_ip", t_dist, j_t_ip.location)
    j_t_ip.connect_to(t_dist.joints["thumb_ip"], angle=0.0)

    all_links.extend([t_turret, t_meta, t_prox, t_dist])

    # -----------------------------------------------------------------------
    # 4. Assemble root Compound + 4 anatomical PIP/DIP couplings
    # -----------------------------------------------------------------------
    hand = bd.Compound(children=all_links, label="plasma_hand_h5")

    for fname in finger_order:
        gear_pair(
            hand,
            f"{fname}_curl",
            **{f"{fname}_pip": 92.0, f"{fname}_dip": 68.0},
        )

    # -----------------------------------------------------------------------
    # 5. Eight Dexterous Humanoid Hand Mechanism States
    # -----------------------------------------------------------------------
    # As-built open flat anatomical hand
    mechanism_state(hand, "open")

    # Natural anthropomorphic resting pose
    mechanism_state(
        hand,
        "relaxed",
        index_mcp_splay=-3.0,
        index_mcp_flex=14.0,
        index_curl=0.22,
        middle_mcp_splay=0.0,
        middle_mcp_flex=18.0,
        middle_curl=0.26,
        ring_mcp_splay=2.0,
        ring_mcp_flex=22.0,
        ring_curl=0.32,
        pinky_mcp_splay=5.0,
        pinky_mcp_flex=26.0,
        pinky_curl=0.36,
        thumb_cmc_opp=48.0,
        thumb_cmc_abd=4.0,
        thumb_mcp=14.0,
        thumb_ip=18.0,
    )

    # Wide splayed open hand
    mechanism_state(
        hand,
        "splay_wide",
        index_mcp_splay=-12.0,
        middle_mcp_splay=-2.0,
        ring_mcp_splay=6.0,
        pinky_mcp_splay=14.0,
        thumb_cmc_opp=-5.0,
        thumb_cmc_abd=-14.0,
    )

    # Precision fingertip-to-fingertip pinch (Thumb + Index opposing cleanly)
    mechanism_state(
        hand,
        "precision_pinch",
        index_mcp_splay=-3.0,
        index_mcp_flex=50.0,
        index_curl=0.56,
        middle_mcp_splay=2.0,
        middle_mcp_flex=24.0,
        middle_curl=0.30,
        ring_mcp_splay=4.0,
        ring_mcp_flex=34.0,
        ring_curl=0.40,
        pinky_mcp_splay=6.0,
        pinky_mcp_flex=42.0,
        pinky_curl=0.48,
        thumb_cmc_opp=90.0,
        thumb_cmc_abd=2.0,
        thumb_mcp=26.0,
        thumb_ip=32.0,
    )

    # Tripod precision tool grasp (Thumb opposing Index & Middle)
    mechanism_state(
        hand,
        "tripod_grasp",
        index_mcp_splay=-1.0,
        index_mcp_flex=48.0,
        index_curl=0.52,
        middle_mcp_splay=-1.0,
        middle_mcp_flex=52.0,
        middle_curl=0.54,
        ring_mcp_splay=4.0,
        ring_mcp_flex=68.0,
        ring_curl=0.80,
        pinky_mcp_splay=6.0,
        pinky_mcp_flex=74.0,
        pinky_curl=0.84,
        thumb_cmc_opp=102.0,
        thumb_cmc_abd=2.0,
        thumb_mcp=26.0,
        thumb_ip=28.0,
    )

    # Full power grip / fist (4 fingers curled cleanly into palm, thumb braced outside!)
    mechanism_state(
        hand,
        "power_fist",
        index_mcp_splay=0.0,
        index_mcp_flex=80.0,
        index_curl=0.92,
        middle_mcp_splay=0.0,
        middle_mcp_flex=82.0,
        middle_curl=0.94,
        ring_mcp_splay=0.0,
        ring_mcp_flex=82.0,
        ring_curl=0.94,
        pinky_mcp_splay=0.0,
        pinky_mcp_flex=80.0,
        pinky_curl=0.92,
        thumb_cmc_opp=96.0,
        thumb_cmc_abd=-10.0,
        thumb_mcp=26.0,
        thumb_ip=42.0,
    )

    # Index pointing gesture
    mechanism_state(
        hand,
        "point_index",
        index_mcp_splay=-4.0,
        index_mcp_flex=0.0,
        index_curl=0.0,
        middle_mcp_flex=82.0,
        middle_curl=0.94,
        ring_mcp_flex=82.0,
        ring_curl=0.94,
        pinky_mcp_flex=80.0,
        pinky_curl=0.92,
        thumb_cmc_opp=98.0,
        thumb_cmc_abd=-8.0,
        thumb_mcp=28.0,
        thumb_ip=40.0,
    )

    # Peace / Victory sign (Index & Middle splayed open, Ring & Pinky curled)
    mechanism_state(
        hand,
        "peace_sign",
        index_mcp_splay=-11.0,
        index_mcp_flex=0.0,
        index_curl=0.0,
        middle_mcp_splay=4.5,
        middle_mcp_flex=0.0,
        middle_curl=0.0,
        ring_mcp_flex=82.0,
        ring_curl=0.94,
        pinky_mcp_flex=80.0,
        pinky_curl=0.92,
        thumb_cmc_opp=106.0,
        thumb_cmc_abd=-6.0,
        thumb_mcp=32.0,
        thumb_ip=38.0,
    )

    # -----------------------------------------------------------------------
    # 6. Interactive Configuration Sequences (Viewer motions + GLB clips)
    # -----------------------------------------------------------------------
    configuration_sequence(
        hand,
        "dexterity_demo",
        [
            (0.0, "open"),
            (1.5, "splay_wide"),
            (3.0, "relaxed"),
            (4.8, "precision_pinch"),
            (6.6, "tripod_grasp"),
            (8.4, "power_fist"),
            (10.0, "peace_sign"),
            (11.6, "open"),
        ],
    )

    configuration_sequence(
        hand,
        "power_grip",
        [
            (0.0, "open"),
            (1.8, "power_fist"),
            (2.4, "power_fist"),
            (4.0, "open"),
        ],
    )

    configuration_sequence(
        hand,
        "finger_wave",
        [
            (0.0, "open"),
            (0.8, {"pinky_mcp_flex": 75.0, "pinky_curl": 0.85}),
            (1.6, {"pinky_mcp_flex": 75.0, "pinky_curl": 0.85, "ring_mcp_flex": 75.0, "ring_curl": 0.85}),
            (2.4, {"ring_mcp_flex": 75.0, "ring_curl": 0.85, "middle_mcp_flex": 75.0, "middle_curl": 0.85}),
            (3.2, {"middle_mcp_flex": 75.0, "middle_curl": 0.85, "index_mcp_flex": 75.0, "index_curl": 0.85}),
            (4.2, {"index_mcp_flex": 75.0, "index_curl": 0.85, "thumb_cmc_opp": 82.0, "thumb_mcp": 42.0, "thumb_ip": 48.0}),
            (5.6, "open"),
        ],
    )

    # -----------------------------------------------------------------------
    # 7. GLB Showcase Explode Animation (reveals flat plasma-cut modularity)
    # -----------------------------------------------------------------------
    show = animation(hand, "exploded_showcase", duration=6.0)
    show.pose(at={0.0: "open", 1.2: "relaxed", 4.8: "relaxed", 6.0: "open"})
    show.translation("index_*", by=(-12, 0, 22), start=1.4, end=2.8)
    show.translation("middle_*", by=(0, 0, 26), start=1.4, end=2.8)
    show.translation("ring_*", by=(10, 0, 22), start=1.4, end=2.8)
    show.translation("pinky_*", by=(18, 0, 16), start=1.4, end=2.8)
    show.translation("thumb_*", by=(-22, -10, -4), start=1.4, end=2.8)
    show.translation("index_*", by=(12, 0, -22), start=3.4, end=4.8)
    show.translation("middle_*", by=(0, 0, -26), start=3.4, end=4.8)
    show.translation("ring_*", by=(-10, 0, -22), start=3.4, end=4.8)
    show.translation("pinky_*", by=(-18, 0, -16), start=3.4, end=4.8)
    show.translation("thumb_*", by=(22, 10, 4), start=3.4, end=4.8)

    return hand


if __name__ == "__main__":
    h = plasma_hand_h5()
    print("HAND_ID:", h.id)
    print("HAND_URL:", h.url)
