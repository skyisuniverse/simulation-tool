"""Parametric 4-DOF opposable CNC plasma-cut humanoid thumb for PLASMA-HAND H5.

Four revolute DOFs built 100% from flat CNC plasma-cut metal sheet parts:
  1. thumb_cmc_opp : Carpometacarpal opposition/circumduction (+Z axis, -10..112 deg)
  2. thumb_cmc_abd : Carpometacarpal palmar abduction/adduction (+Y local, -18..32 deg)
  3. thumb_mcp     : Metacarpophalangeal flexion (+Y local, -5..65 deg)
  4. thumb_ip      : Interphalangeal distal flexion (+Y local, -5..75 deg)

Uses the exact same alternating clevis-tang twin-cheek + dark SS dorsal armor +
1.2 mm C510 bronze tactile palmar grip pads + interlocking bronze cruciform ('+')
pivot axles as the 4 fingers.

Check: cad model dfm "$ID" --process sheet --kerf 0.5 --sheet-size 1219x2438
"""

import math
import build123d as bd
from cad import model
from cad.build123d import mechanism_state

from lib.plasma_parts import (
    apply_finish,
    extrude_centered,
    make_cruciform_pin_pair,
    make_phalanx_cheek,
    make_tabbed_bridge_plate,
)
from lib.spec import (
    BORE_LARGE,
    BORE_MED,
    BORE_SMALL,
    JOINT_AXIAL_CLR,
    PIN_W_LARGE,
    PIN_W_MED,
    PIN_W_SMALL,
    SLOT_SS,
    T_BR,
    T_SS,
    THUMB_BASE_TILT_DEG,
    THUMB_CMC_ORIGIN,
    THUMB_H_DIST,
    THUMB_H_META,
    THUMB_H_PROX,
    THUMB_L_DIST,
    THUMB_L_META,
    THUMB_L_PROX,
    THUMB_W_TURRET,
)

SLOT_BR_PAD = T_BR + 0.30

# Exact CMC turret radial & Z offset to CMC abduction/flexion pivot
TURRET_DX = -15.5   # X offset from THUMB_CMC_ORIGIN (-37.0 -> -52.5 mm)
TURRET_DZ = 4.0     # Z offset from THUMB_CMC_ORIGIN (44.0 -> 48.0 mm)


def thumb_kinematics_points():
    """Return exact world-frame pivot points and unit basis vectors (at as-built 0 deg)."""
    cx, cy, cz = THUMB_CMC_ORIGIN  # (-37.0, -10.5, 44.0)
    p_opp = (cx, cy, cz)
    p_abd = (cx + TURRET_DX, cy, cz + TURRET_DZ)

    rad = math.radians(THUMB_BASE_TILT_DEG)
    u_dist = (-math.sin(rad), 0.0, math.cos(rad))
    u_dors = (-math.cos(rad), 0.0, -math.sin(rad))
    u_palm = (math.cos(rad), 0.0, math.sin(rad))

    p_mcp = tuple(p_abd[i] + THUMB_L_META * u_dist[i] for i in range(3))
    p_ip = tuple(p_mcp[i] + THUMB_L_PROX * u_dist[i] for i in range(3))
    p_tip = tuple(p_ip[i] + THUMB_L_DIST * u_dist[i] for i in range(3))

    return {
        "p_opp": p_opp,
        "p_abd": p_abd,
        "p_mcp": p_mcp,
        "p_ip": p_ip,
        "p_tip": p_tip,
        "u_dist": u_dist,
        "u_dors": u_dors,
        "u_palm": u_palm,
    }


def _thumb_widths():
    """Strict alternating clevis-tang width stack along Y (centered at y = cy)."""
    w_turret = THUMB_W_TURRET                             # 13.6 mm (inner at CMC abd)
    w_meta = w_turret + 2.0 * (JOINT_AXIAL_CLR + T_SS)   # 17.3 mm (outer at CMC abd & MCP)
    w_prox = w_turret                                     # 13.6 mm (inner at MCP, outer at IP)
    w_dist_in = w_prox - 2.0 * (T_SS + JOINT_AXIAL_CLR)  # 9.9 mm (inner at IP)
    return {
        "w_turret": w_turret,
        "w_meta": w_meta,
        "w_prox": w_prox,
        "w_dist_in": w_dist_in,
        "w_dist_pad": w_dist_in + 2.8,
    }


def _cheek_loc(origin, u_dist, y_offset: float):
    """Build exact Location placing cheek local XY onto thumb XZ plane offset by y_offset along +Y."""
    p = (origin[0], origin[1] + y_offset, origin[2])
    return bd.Location(bd.Plane(origin=p, x_dir=u_dist, z_dir=(0, -1, 0)))


def _bridge_loc(origin, u_dist, u_dors, along_dist: float, along_dors: float):
    """Build exact Location placing bridge local XY onto thumb frame:
    local +X -> -Y, local +Y -> u_dist, local +Z -> u_dors."""
    p = tuple(
        origin[i] + along_dist * u_dist[i] + along_dors * u_dors[i]
        for i in range(3)
    )
    return bd.Location(bd.Plane(origin=p, x_dir=(0, -1, 0), z_dir=u_dors))


def _pin_y_loc(origin):
    """Build exact Location placing a cruciform pin (local +X axis) along world +Y at origin."""
    return bd.Location(bd.Plane(origin=origin, x_dir=(0, 1, 0), z_dir=(0, 0, 1)))


# ---------------------------------------------------------------------------
# Sub-link builders
# ---------------------------------------------------------------------------
def build_thumb_turret():
    """Build the 4-plate 1.5 mm SS interlocking Thumb CMC Opposition Turret."""
    pts = thumb_kinematics_points()
    cx, cy, cz = pts["p_opp"]
    w_tur = THUMB_W_TURRET          # 13.6 mm along Y
    inner_y = w_tur - 2.0 * T_SS    # 10.6 mm clear between turret cheeks
    ck_y = w_tur / 2.0 - T_SS / 2.0 # +/-6.05 mm from cy

    # Horizontal lower & upper turret plates sit at Z = cz +/- 5.8 mm (38.2 & 49.8 mm)
    # Front & Rear turret cheeks span Z in [cz - 8.6, cz + 8.6] = [35.4, 52.6] (0.4 mm clear of palm ears!)
    # Web outside horizontal plate slots: 8.6 - (5.8 + 0.9) = 1.90 mm >= 1.5 mm!
    plate_dz = 5.8
    tab_x_len = 6.0  # centered on X = cx (full 13.6 mm Y width surrounds Ø6.0 CMC opp bore!)

    # 1. Lower & Upper Horizontal Turret Plates (local XY = world XY centered at (cx, cy))
    # X extends from +4.8 (clears palm radial wall at all opp angles!) to -10.5 -> 15.3 mm >= 15.0 mm!
    with bd.BuildSketch() as sk_hp:
        with bd.Locations((-2.85, 0.0)):
            bd.RectangleRounded(15.3, inner_y, radius=1.5)
        # Side interlocking tabs along +/-Y across full w_tur centered at X = 0
        with bd.Locations((0.0, 0.0)):
            bd.Rectangle(tab_x_len, w_tur)
        # Ø6.0 mm circular CMC opposition bore at (0, 0)
        with bd.Locations((0.0, 0.0)):
            bd.Circle(BORE_LARGE / 2.0, mode=bd.Mode.SUBTRACT)
    hp_solid = extrude_centered(sk_hp.sketch, T_SS)

    hp_low = bd.Pos(cx, cy, cz - plate_dz) * hp_solid
    hp_low = apply_finish(hp_low, "ss_dark", "thumb_turret_plate_low")

    hp_high = bd.Pos(cx, cy, cz + plate_dz) * hp_solid
    hp_high = apply_finish(hp_high, "ss_dark", "thumb_turret_plate_high")

    # 2. Front (-Y) & Rear (+Y) Turret Clevis Cheeks (local XY mapped to world XZ!)
    # Local X = world X - cx (goes from +4.9 back to TURRET_DX = -15.5)
    # Local Y = world Z - cz (spans [-8.6, +8.6] at opp end, ear centered at (TURRET_DX, TURRET_DZ))
    r_ear = 6.6
    with bd.BuildSketch() as sk_ck:
        # Base block around CMC opp axis (X in [-6.5, +4.9], Z in [-8.6, +8.6])
        # Back web outside tab slot = 4.9 - 3.15 = 1.75 mm >= 1.5 mm; clears palm wall by >= 1.2 mm!
        with bd.Locations((-0.80, 0.0)):
            bd.RectangleRounded(11.4, 17.2, radius=1.8)
        # Cantilever arm extending to CMC abd pivot at (TURRET_DX, TURRET_DZ) = (-15.5, +4.0)
        bd.Polygon(
            (-4.0, -7.8),
            (TURRET_DX, TURRET_DZ - r_ear),
            (TURRET_DX, TURRET_DZ + r_ear),
            (-4.0, 8.2),
        )
        with bd.Locations((TURRET_DX, TURRET_DZ)):
            bd.Circle(r_ear)
        # Ø6.0 mm circular CMC abduction pivot bore at (TURRET_DX, TURRET_DZ)
        with bd.Locations((TURRET_DX, TURRET_DZ)):
            bd.Circle(BORE_LARGE / 2.0, mode=bd.Mode.SUBTRACT)
        # Twin rectangular mortise slots at X = 0, Z = +/-plate_dz for horizontal turret plates
        for sz in (-plate_dz, plate_dz):
            with bd.Locations((0.0, sz)):
                bd.Rectangle(tab_x_len + 0.30, SLOT_SS, mode=bd.Mode.SUBTRACT)
        # Central lightening hole between CMC opp & abd
        with bd.Locations((-7.5, 1.5)):
            bd.Circle(2.2, mode=bd.Mode.SUBTRACT)
    ck_solid = extrude_centered(sk_ck.sketch, T_SS)

    # Map local (x, y, z) -> (cx + x, cy +/- ck_y - z, cz + y) via Rot(90, 0, 0)
    ck_front = bd.Pos(cx, cy - ck_y, cz) * bd.Rot(90, 0, 0) * ck_solid
    ck_front = apply_finish(ck_front, "ss_bright", "thumb_turret_cheek_front")

    ck_rear = bd.Pos(cx, cy + ck_y, cz) * bd.Rot(90, 0, 0) * ck_solid
    ck_rear = apply_finish(ck_rear, "ss_bright", "thumb_turret_cheek_rear")

    return bd.Compound(
        children=[hp_low, hp_high, ck_front, ck_rear],
        label="thumb_cmc_turret",
    )


def build_thumb_metacarpal():
    """Build sculpted CNC plasma-cut Thumb Metacarpal link + CMC abd cruciform pin."""
    pts = thumb_kinematics_points()
    w = _thumb_widths()
    p_abd = pts["p_abd"]
    u_dist, u_dors = pts["u_dist"], pts["u_dors"]

    length = THUMB_L_META        # 28.0 mm
    h_p = THUMB_H_META           # 16.0 mm
    h_d = THUMB_H_PROX + 0.4     # 15.2 mm
    w_outer = w["w_meta"]        # 17.3 mm
    inner_y = w_outer - 2.0 * T_SS
    ck_y = w_outer / 2.0 - T_SS / 2.0

    # Dorsal armor (1.5 mm Dark SS) & Palmar pad (1.2 mm Bronze)
    # Clear of turret below (x0=7.5) & MCP flexion above (x1=length-7.5 -> len 13..15.5)
    # Make dorsal start at 6.2 and end at length-6.4 => 15.4 mm >= 15.0 mm!
    dors_x0 = 6.2
    dors_x1 = length - 6.4
    dors_len = dors_x1 - dors_x0   # 15.4 mm (>= 15.0 mm!)
    dors_xc = (dors_x0 + dors_x1) / 2.0
    h_at_d = h_p + (h_d - h_p) * ((dors_x1 - 1.5) / length)
    y_dors = h_at_d / 2.0 - (SLOT_SS / 2.0 + 1.90)

    palm_x0 = 7.2
    palm_x1 = length - 7.8
    palm_len = palm_x1 - palm_x0   # 13.0 mm (>= 12.0 mm!)
    palm_xc = (palm_x0 + palm_x1) / 2.0
    h_at_p = h_p + (h_d - h_p) * ((palm_x1 - 1.5) / length)
    y_palm = -(h_at_p / 2.0 - (SLOT_BR_PAD / 2.0 + 1.90))

    tab_w = 5.8
    ck_proto = make_phalanx_cheek(
        length=length,
        h_prox=h_p,
        h_dist=h_d,
        bore_prox=BORE_LARGE,
        bore_dist=BORE_MED,
        thickness=T_SS,
        dorsal_slots=[(dors_xc, y_dors, tab_w + 0.30)],
        palmar_slots=[(palm_xc, y_palm, tab_w + 0.30)],
        slot_h=SLOT_SS,
        palmar_slot_h=SLOT_BR_PAD,
        lightening=False,
        drive_horn=False,
        is_distal=False,
    )

    ck_front = _cheek_loc(p_abd, u_dist, -ck_y) * ck_proto
    ck_front = apply_finish(ck_front, "ss_bright", "thumb_meta_cheek_front")

    ck_rear = _cheek_loc(p_abd, u_dist, +ck_y) * ck_proto
    ck_rear = apply_finish(ck_rear, "ss_bright", "thumb_meta_cheek_rear")

    dors_solid = make_tabbed_bridge_plate(
        inner_span=inner_y,
        length=dors_len,
        thickness=T_SS,
        tab_depth=T_SS,
        tab_w=tab_w,
        num_tabs=1,
        relief_slot=(3.4, 6.2),
    )
    dors_plate = _bridge_loc(p_abd, u_dist, u_dors, dors_xc, y_dors) * dors_solid
    dors_plate = apply_finish(dors_plate, "ss_dark", "thumb_meta_dorsal")

    palm_solid = make_tabbed_bridge_plate(
        inner_span=inner_y,
        length=palm_len,
        thickness=T_BR,
        tab_depth=T_SS,
        tab_w=tab_w,
        num_tabs=1,
        serrated=True,
    )
    palm_plate = _bridge_loc(p_abd, u_dist, u_dors, palm_xc, y_palm) * palm_solid
    palm_plate = apply_finish(palm_plate, "bronze", "thumb_meta_palmar")

    pin_a, pin_b = make_cruciform_pin_pair(
        span=w_outer,
        shank_w=PIN_W_LARGE,
        label_prefix="thumb_abd_pin",
    )
    pin_loc = _pin_y_loc(p_abd)
    pin_a = pin_loc * pin_a
    pin_b = pin_loc * pin_b

    return bd.Compound(
        children=[ck_front, ck_rear, dors_plate, palm_plate, pin_a, pin_b],
        label="thumb_metacarpal",
    )


def build_thumb_proximal():
    """Build sculpted CNC plasma-cut Thumb Proximal Phalanx + MCP cruciform pin."""
    pts = thumb_kinematics_points()
    w = _thumb_widths()
    p_mcp = pts["p_mcp"]
    u_dist, u_dors = pts["u_dist"], pts["u_dors"]

    length = THUMB_L_PROX        # 30.0 mm
    h_p = THUMB_H_PROX           # 14.8 mm
    h_d = THUMB_H_DIST + 0.4     # 13.8 mm
    w_outer = w["w_prox"]        # 13.6 mm
    inner_y = w_outer - 2.0 * T_SS
    ck_y = w_outer / 2.0 - T_SS / 2.0

    # Clear of Distal knuckle (h_dist/2 + 0.7 = 7.4 mm) & Metacarpal palmar pad
    dors_x0 = 3.2
    dors_x1 = length - (THUMB_H_DIST / 2.0 + 0.8)  # 22.5 mm -> len = 19.3 mm >= 15.0 mm!
    dors_len = dors_x1 - dors_x0
    dors_xc = (dors_x0 + dors_x1) / 2.0
    h_at_d = h_p + (h_d - h_p) * ((dors_xc + 3.2) / length)
    y_dors = h_at_d / 2.0 - (SLOT_SS / 2.0 + 1.85)

    palm_x0 = 6.2
    palm_x1 = length - (THUMB_H_DIST / 2.0 + 0.8)  # 22.5 mm -> len = 16.3 mm >= 12.0 mm!
    palm_len = palm_x1 - palm_x0
    palm_xc = (palm_x0 + palm_x1) / 2.0
    h_at_p = h_p + (h_d - h_p) * ((palm_xc + 3.0) / length)
    y_palm = -(h_at_p / 2.0 - (SLOT_BR_PAD / 2.0 + 1.85))

    tab_w = 6.0
    ck_proto = make_phalanx_cheek(
        length=length,
        h_prox=h_p,
        h_dist=h_d,
        bore_prox=BORE_MED,
        bore_dist=BORE_SMALL,
        thickness=T_SS,
        dorsal_slots=[(dors_xc, y_dors, tab_w + 0.30)],
        palmar_slots=[(palm_xc, y_palm, tab_w + 0.30)],
        slot_h=SLOT_SS,
        palmar_slot_h=SLOT_BR_PAD,
        lightening=False,
        drive_horn=False,
        is_distal=False,
    )

    ck_front = _cheek_loc(p_mcp, u_dist, -ck_y) * ck_proto
    ck_front = apply_finish(ck_front, "ss_bright", "thumb_prox_cheek_front")

    ck_rear = _cheek_loc(p_mcp, u_dist, +ck_y) * ck_proto
    ck_rear = apply_finish(ck_rear, "ss_bright", "thumb_prox_cheek_rear")

    dors_solid = make_tabbed_bridge_plate(
        inner_span=inner_y,
        length=dors_len,
        thickness=T_SS,
        tab_depth=T_SS,
        tab_w=tab_w,
        num_tabs=1,
        relief_slot=(3.2, 8.5),
    )
    dors_plate = _bridge_loc(p_mcp, u_dist, u_dors, dors_xc, y_dors) * dors_solid
    dors_plate = apply_finish(dors_plate, "ss_dark", "thumb_prox_dorsal")

    palm_solid = make_tabbed_bridge_plate(
        inner_span=inner_y,
        length=palm_len,
        thickness=T_BR,
        tab_depth=T_SS,
        tab_w=tab_w,
        num_tabs=1,
        serrated=True,
    )
    palm_plate = _bridge_loc(p_mcp, u_dist, u_dors, palm_xc, y_palm) * palm_solid
    palm_plate = apply_finish(palm_plate, "bronze", "thumb_prox_palmar")

    pin_a, pin_b = make_cruciform_pin_pair(
        span=w["w_meta"],
        shank_w=PIN_W_MED,
        label_prefix="thumb_mcp_pin",
    )
    pin_loc = _pin_y_loc(p_mcp)
    pin_a = pin_loc * pin_a
    pin_b = pin_loc * pin_b

    return bd.Compound(
        children=[ck_front, ck_rear, dors_plate, palm_plate, pin_a, pin_b],
        label="thumb_proximal",
    )


def build_thumb_distal():
    """Build sculpted 3-rib CNC plasma-cut Thumb Distal Tip + IP cruciform pin."""
    pts = thumb_kinematics_points()
    w = _thumb_widths()
    p_ip = pts["p_ip"]
    u_dist, u_dors = pts["u_dist"], pts["u_dors"]

    length = THUMB_L_DIST        # 25.0 mm
    h_p = THUMB_H_DIST           # 13.4 mm
    r_p = h_p / 2.0              # 6.7 mm
    w_in = w["w_dist_in"]        # 9.9 mm
    ck_y = w_in / 2.0 - T_SS / 2.0  # 4.20 mm

    y_land = r_p - 1.25          # 5.45 mm
    r_tip = max(3.6, y_land * 0.78)
    x_tip = length - r_tip
    pad_x0 = 6.2
    pad_x1 = x_tip + 0.2         # terminates cleanly flush with curved thumb-tip tangent!
    pad_len = pad_x1 - pad_x0    # 14.75 mm (>= 12.0 mm!)
    pad_xc = (pad_x0 + pad_x1) / 2.0
    tab_len = 6.0

    with bd.BuildSketch() as sk_rib:
        with bd.Locations((0.0, 0.0)):
            bd.Circle(r_p)
        bd.Polygon(
            (0.0, r_p),
            (pad_x0 - 0.5, y_land),
            (x_tip, y_land),
            (x_tip, -y_land),
            (pad_x0 - 0.5, -y_land),
            (0.0, -r_p),
        )
        with bd.Locations((x_tip, 0.0)):
            bd.Circle(r_tip)
        with bd.Locations((pad_xc, y_land + T_BR / 2.0)):
            bd.Rectangle(tab_len, T_BR)
        with bd.Locations((pad_xc, -(y_land + T_BR / 2.0))):
            bd.Rectangle(tab_len, T_BR)
        with bd.Locations((0.0, 0.0)):
            bd.Circle(BORE_SMALL / 2.0, mode=bd.Mode.SUBTRACT)
    rib_solid = extrude_centered(sk_rib.sketch, T_SS)

    ck_front = _cheek_loc(p_ip, u_dist, -ck_y) * rib_solid
    ck_front = apply_finish(ck_front, "ss_bright", "thumb_dist_cheek_front")

    ck_rear = _cheek_loc(p_ip, u_dist, +ck_y) * rib_solid
    ck_rear = apply_finish(ck_rear, "ss_bright", "thumb_dist_cheek_rear")

    with bd.BuildSketch() as sk_spine:
        with bd.Locations((0.0, 0.0)):
            bd.Circle(r_p)
        bd.Polygon(
            (0.0, r_p),
            (pad_x0 - 0.5, y_land - 0.15),
            (x_tip, y_land - 0.15),
            (x_tip, -(y_land - 0.15)),
            (pad_x0 - 0.5, -(y_land - 0.15)),
            (0.0, -r_p),
        )
        with bd.Locations((x_tip, 0.0)):
            bd.Circle(r_tip)
        with bd.Locations((0.0, 0.0)):
            bd.Circle(BORE_SMALL / 2.0, mode=bd.Mode.SUBTRACT)
    spine_solid = extrude_centered(sk_spine.sketch, T_SS)
    spine_rib = _cheek_loc(p_ip, u_dist, 0.0) * spine_solid
    spine_rib = apply_finish(spine_rib, "ss_dark", "thumb_dist_spine")

    pad_w = max(w["w_dist_pad"], 2.0 * (ck_y + SLOT_SS / 2.0 + 1.5))
    with bd.BuildSketch() as sk_pad:
        bd.RectangleRounded(pad_w, pad_len, radius=3.2)
        for sy in (-ck_y, ck_y):
            with bd.Locations((sy, 0.0)):
                bd.Rectangle(SLOT_SS, tab_len + 0.30, mode=bd.Mode.SUBTRACT)
    pad_solid = extrude_centered(sk_pad.sketch, T_BR)

    dors_cap = _bridge_loc(p_ip, u_dist, u_dors, pad_xc, y_land + T_BR / 2.0) * pad_solid
    dors_cap = apply_finish(dors_cap, "bronze_dark", "thumb_dist_nail_cap")

    palm_pad = _bridge_loc(p_ip, u_dist, u_dors, pad_xc, -(y_land + T_BR / 2.0)) * pad_solid
    palm_pad = apply_finish(palm_pad, "bronze", "thumb_dist_grip_pad")

    pin_a, pin_b = make_cruciform_pin_pair(
        span=w["w_prox"],
        shank_w=PIN_W_SMALL,
        label_prefix="thumb_ip_pin",
    )
    pin_loc = _pin_y_loc(p_ip)
    pin_a = pin_loc * pin_a
    pin_b = pin_loc * pin_b

    return bd.Compound(
        children=[ck_front, ck_rear, spine_rib, dors_cap, palm_pad, pin_a, pin_b],
        label="thumb_distal",
    )


def build_thumb_assembly():
    """Build the 4-link articulated thumb sub-assembly (internal CMC abd, MCP, IP joints)."""
    pts = thumb_kinematics_points()

    turret = build_thumb_turret()
    meta = build_thumb_metacarpal()
    prox = build_thumb_proximal()
    dist = build_thumb_distal()

    # Flexion axes at opp=0 are along +Y (curls thumb inward toward palm +X, +Z!)
    j_abd = bd.RevoluteJoint(
        "thumb_cmc_abd",
        turret,
        axis=bd.Axis(pts["p_abd"], (0, 1, 0)),
        angular_range=(-18.0, 32.0),
    )
    bd.RigidJoint("thumb_cmc_abd", meta, j_abd.location)
    j_abd.connect_to(meta.joints["thumb_cmc_abd"], angle=0.0)

    j_mcp = bd.RevoluteJoint(
        "thumb_mcp",
        meta,
        axis=bd.Axis(pts["p_mcp"], (0, 1, 0)),
        angular_range=(-5.0, 65.0),
    )
    bd.RigidJoint("thumb_mcp", prox, j_mcp.location)
    j_mcp.connect_to(prox.joints["thumb_mcp"], angle=0.0)

    j_ip = bd.RevoluteJoint(
        "thumb_ip",
        prox,
        axis=bd.Axis(pts["p_ip"], (0, 1, 0)),
        angular_range=(-5.0, 75.0),
    )
    bd.RigidJoint("thumb_ip", dist, j_ip.location)
    j_ip.connect_to(dist.joints["thumb_ip"], angle=0.0)

    return bd.Compound(children=[turret, meta, prox, dist], label="thumb")


@model
def thumb_subassembly():
    """Standalone articulated 4-link Thumb sub-assembly for verification."""
    asm = build_thumb_assembly()
    mechanism_state(asm, "open", thumb_cmc_abd=0.0, thumb_mcp=0.0, thumb_ip=0.0)
    mechanism_state(asm, "flexed", thumb_cmc_abd=24.0, thumb_mcp=58.0, thumb_ip=68.0)
    return asm


if __name__ == "__main__":
    t = thumb_subassembly()
    print("THUMB_ID:", t.id)
