"""Articulated Ro-Ro cargo access ramps: Stern Axial Ramp (2-stage main leaf + finger flap),
Stern Hoisting Kingposts/Winch Gantry, and Starboard Midship Side Ramp.

All moving ramp leaves are built in ship world coordinates in their stowed (0 deg) upright
pose so connecting a RevoluteJoint at the hinge keeps them cleanly stowed at 0 deg and
deploys them smoothly outward and downward into pier loading positions.

Exports:
  - ramp_gantry_static(): Stern hoisting kingposts, winch drums, hinge bolsters, and
    starboard side-ramp hoist brackets.
  - stern_ramp_main(): Heavy box-girder stern ramp main leaf with traction bars & safety curbs.
  - stern_ramp_tip(): Articulated 6-finger tapered loading flap hinged to outer end of main leaf.
  - side_ramp_leaf(): Starboard midship vehicle ramp leaf with curbs and hull-matched exterior.
  - roro_ramps(): Standalone articulated preview assembly with stowed/loading mechanism states.
"""

import build123d as bd
from bd_materials import metals
from cad import model
from cad.build123d import configuration_sequence, mechanism_state, memo

import spec as S

M = S.M


def _steel(shape, label: str, color_hex: str, roughness: float = 0.45, metalness: float = 0.28):
    mat = metals.mild_steel()
    mat.pbr = mat.pbr.override(roughness=roughness, metalness=metalness)
    shape.label = label
    shape.material = mat
    shape.color = color_hex
    return shape


@memo
def _build_gantry_parts():
    """Stern hoisting kingposts, winch heads, hinge bolsters, and side-ramp hoist frame."""
    items = []

    # 1. Twin Stern Portal Hoisting Kingpost Towers (Y = ±7.35 m, flush against transom X = -68.0 m)
    for side, y_sign in (("port", 1.0), ("stbd", -1.0)):
        yc = y_sign * S.STERN_KINGPOST_Y
        # Vertical tapered box mast rising from Z = 8.2 m to Z = 22.8 m
        mast = bd.Pos(S.X_STERN - 0.55 * M, yc, 8.2 * M) * bd.Box(
            1.10 * M, 0.85 * M, 14.6 * M, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
        )
        # Cantilevered upper hoisting boom arm extending aft to X = -70.6 m at Z = 21.8 -> 22.8 m
        boom = bd.Pos(S.X_STERN - 1.85 * M, yc, 21.8 * M) * bd.Box(
            1.50 * M, 0.85 * M, 1.00 * M, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
        )
        # Diagonal knee brace supporting boom
        brace_pts = [
            (S.X_STERN - 1.10 * M, 19.6 * M),
            (S.X_STERN - 2.35 * M, 21.8 * M),
            (S.X_STERN - 1.75 * M, 21.8 * M),
            (S.X_STERN - 1.10 * M, 20.6 * M),
        ]
        brace_face = bd.Face(bd.Wire.make_polygon([bd.Vector(x, 0, z) for x, z in brace_pts]))
        brace = bd.Pos(0, yc, 0) * bd.extrude(brace_face, amount=0.32 * M, both=True)

        # Twin clevis ears extending aft from boom tip (X = -70.60 -> -71.25 m) flanking sheave wheel cleanly
        ear_l = bd.Pos(S.X_STERN - 2.92 * M, yc + 0.24 * M, 22.28 * M) * bd.Box(0.68 * M, 0.14 * M, 0.65 * M)
        ear_r = bd.Pos(S.X_STERN - 2.92 * M, yc - 0.24 * M, 22.28 * M) * bd.Box(0.68 * M, 0.14 * M, 0.65 * M)

        tower = mast + boom + brace + ear_l + ear_r
        _steel(tower, f"stern_kingpost_{side}", S.COLOR_HULL_NAVY, roughness=0.42, metalness=0.30)

        # Hydraulic hoist winch drum sitting cleanly on top of kingpost at Z = 22.8 m
        drum = (
            bd.Pos(S.X_STERN - 0.70 * M, yc, 23.35 * M)
            * bd.Rot(90, 0, 0)
            * bd.Cylinder(radius=0.55 * M, height=1.10 * M)
        )
        _steel(drum, f"stern_winch_drum_{side}", S.COLOR_SAFETY_YELLOW, roughness=0.38, metalness=0.45)

        # Sheave pulley wheel held cleanly between the clevis ears (X = -71.05 m, 30 mm clear of boom end & ears!)
        sheave = (
            bd.Pos(S.X_STERN - 3.05 * M, yc, 22.28 * M)
            * bd.Rot(90, 0, 0)
            * bd.Cylinder(radius=0.42 * M, height=0.28 * M)
        )
        _steel(sheave, f"stern_sheave_{side}", S.COLOR_SAFETY_YELLOW, roughness=0.35, metalness=0.55)

        items.extend([tower, drum, sheave])

    # 2. Stern Ramp Threshold Bolster Apron (X = -68.0 -> -68.42 m, Z = 8.20 -> 8.80 m)
    # Bridges Deck 2 sill smoothly up to the ramp hinge line with 80 mm swing clearance!
    bolster = bd.Pos(S.X_STERN - 0.21 * M, 0.0, 8.20 * M) * bd.Box(
        0.42 * M, S.STERN_PORTAL_W + 0.6 * M, 0.60 * M,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    _steel(bolster, "stern_ramp_bolster", S.COLOR_RAMP_STEEL, roughness=0.55, metalness=0.35)
    items.append(bolster)

    # 3. Starboard Side Ramp Threshold Bolster & Twin Side Hoist Posts
    side_bolster = bd.Pos(S.SIDE_RAMP_X, -S.HALF_BEAM - 0.16 * M, 8.25 * M) * bd.Box(
        S.SIDE_PORTAL_W, 0.32 * M, 0.55 * M,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    _steel(side_bolster, "side_ramp_bolster", S.COLOR_RAMP_STEEL, roughness=0.55, metalness=0.35)
    items.append(side_bolster)

    for tag, dx in (("aft", -3.65 * M), ("fwd", 3.65 * M)):
        post = bd.Pos(S.SIDE_RAMP_X + dx, -S.HALF_BEAM - 0.28 * M, 8.3 * M) * bd.Box(
            0.48 * M, 0.56 * M, 9.2 * M, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
        )
        _steel(post, f"side_hoist_post_{tag}", S.COLOR_HULL_NAVY, roughness=0.42, metalness=0.30)
        items.append(post)

    return items


@memo
def _build_stern_ramp_main_parts():
    """Main stern vehicle ramp leaf built upright at stowed (0 deg) pose.

    Hinge axis: (STERN_RAMP_HINGE_X, 0, STERN_RAMP_HINGE_Z), direction (0, -1, 0).
    Inner driving face lies on X = STERN_RAMP_HINGE_X; rotates to Z = DECK2_Z when deployed +90 deg!
    """
    hx = S.STERN_RAMP_HINGE_X
    hz = S.STERN_RAMP_HINGE_Z
    w = S.STERN_RAMP_W
    length = S.STERN_RAMP_LEN
    thick = S.STERN_RAMP_THICK

    # Main structural box girder slab (X = hx - thick -> hx, Z = hz + 0.06 -> hz + length)
    z0 = hz + 0.06 * M
    slab_len = length - 0.06 * M
    slab = bd.Pos(hx - thick / 2.0, 0.0, z0) * bd.Box(
        thick, w, slab_len, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )

    # External longitudinal stiffening box ribs on aft-facing exterior side (X = hx - thick - 0.20 -> hx - thick)
    ribs = []
    for y_rib in (-5.1, -3.4, -1.7, 0.0, 1.7, 3.4, 5.1):
        rib = bd.Pos(hx - thick - 0.10 * M, y_rib * M, z0 + 0.35 * M) * bd.Box(
            0.20 * M, 0.24 * M, slab_len - 0.70 * M,
            align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
        )
        ribs.append(rib)
    # Cross stiffener headers at bottom, mid, top on exterior side
    for z_frac in (0.04, 0.50, 0.96):
        hdr = bd.Pos(hx - thick - 0.10 * M, 0.0, z0 + slab_len * z_frac) * bd.Box(
            0.20 * M, w - 0.20 * M, 0.30 * M
        )
        ribs.append(hdr)

    main_deck = slab + ribs
    _steel(main_deck, "stern_ramp_deck", S.COLOR_RAMP_STEEL, roughness=0.60, metalness=0.35)

    # Safety-yellow raised vehicle wheel-guide curbs on driving face (+X face when stowed, +Z when deployed!)
    # Curb extends from X = hx to hx + 0.24 m -> check clearance to lintel (-68.24 m):
    # hx + 0.24 = -68.50 + 0.24 = -68.26 m -> 20 mm clear of lintel at -68.24 m!
    curbs = []
    for side, y_sign in (("port", 1.0), ("stbd", -1.0)):
        curb = bd.Pos(hx + 0.11 * M, y_sign * (w / 2.0 - 0.18 * M), z0 + 0.15 * M) * bd.Box(
            0.22 * M, 0.34 * M, slab_len - 0.25 * M,
            align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
        )
        _steel(curb, f"stern_ramp_curb_{side}", S.COLOR_SAFETY_YELLOW, roughness=0.45, metalness=0.20)
        curbs.append(curb)

    # Anti-slip transverse traction strips on driving face (0.04 m proud -> X = hx .. hx+0.04)
    strips = []
    for k in range(9):
        zk = z0 + 0.75 * M + k * 1.00 * M
        st = bd.Pos(hx + 0.02 * M, 0.0, zk) * bd.Box(0.04 * M, w - 0.90 * M, 0.10 * M)
        _steel(st, f"stern_traction_{k}", S.COLOR_DECK_GREY, roughness=0.80, metalness=0.25)
        strips.append(st)

    # Signature EV Cyan accent bar on aft exterior face (visible when stowed at sea!)
    ev_bar = bd.Pos(hx - thick - 0.23 * M, 0.0, z0 + slab_len * 0.50) * bd.Box(
        0.06 * M, w - 1.2 * M, 0.65 * M
    )
    _steel(ev_bar, "stern_ramp_ev_badge", S.COLOR_EV_CYAN, roughness=0.28, metalness=0.18)

    # Hinge pin barrel along hinge axis (at Z = hz, Y = -5.6 -> +5.6 m, below slab z0 = hz + 0.06)
    pin = (
        bd.Pos(hx, 0.0, hz)
        * bd.Rot(90, 0, 0)
        * bd.Cylinder(radius=0.055 * M, height=w - 0.4 * M)
    )
    _steel(pin, "stern_ramp_hinge_pin", S.COLOR_SAFETY_YELLOW, roughness=0.30, metalness=0.75)

    return [main_deck, ev_bar, pin] + curbs + strips


@memo
def _build_stern_ramp_tip_parts():
    """Articulated 6-finger tapered loading flap hinged to the outer end of stern_ramp_main."""
    hx = S.STERN_RAMP_HINGE_X
    hz_tip = S.STERN_RAMP_HINGE_Z + S.STERN_RAMP_LEN  # 18.60 m when stowed upright
    w = S.STERN_RAMP_W
    tip_len = S.STERN_RAMP_TIP_LEN
    thick = S.STERN_RAMP_THICK

    # Build 6 heavy tapered steel loading fingers side-by-side (classic Ro-Ro articulated finger flaps!)
    # Each finger tapers from full ramp thickness (0.46 m) at hinge down to 0.08 m lip at tip!
    z0 = hz_tip + 0.05 * M
    z1 = hz_tip + tip_len
    prof_pts = [
        (hx, z0),
        (hx, z1),
        (hx - 0.08 * M, z1),
        (hx - thick, z0),
    ]
    prof_face = bd.Face(bd.Wire.make_polygon([bd.Vector(x, 0, z) for x, z in prof_pts]))

    n_fingers = 6
    gap = 0.08 * M
    finger_w = (w - (n_fingers - 1) * gap) / n_fingers
    parts = []
    for i in range(n_fingers):
        yc = -w / 2.0 + finger_w / 2.0 + i * (finger_w + gap)
        finger = bd.Pos(0, yc, 0) * bd.extrude(prof_face, amount=finger_w / 2.0, both=True)
        _steel(finger, f"stern_tip_finger_{i}", S.COLOR_RAMP_STEEL, roughness=0.58, metalness=0.35)
        # High-visibility yellow safety cap flush on the outer leading lip (Z = z1 -> z1 + 0.08 m, zero overlap!)
        cap = bd.Pos(hx - 0.04 * M, yc, z1) * bd.Box(
            0.08 * M, finger_w, 0.08 * M, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
        )
        _steel(cap, f"stern_tip_cap_{i}", S.COLOR_SAFETY_YELLOW, roughness=0.42, metalness=0.18)
        parts.extend([finger, cap])

    return parts


@memo
def _build_side_ramp_parts():
    """Starboard midship side vehicle ramp leaf built upright in stowed (0 deg) pose.

    Hinge axis: (SIDE_RAMP_X, SIDE_RAMP_HINGE_Y, SIDE_RAMP_HINGE_Z), direction (+1, 0, 0).
    Inner driving face lies on Y = SIDE_RAMP_HINGE_Y; rotates to Z = DECK2_Z when deployed +90 deg!
    """
    cx = S.SIDE_RAMP_X
    hy = S.SIDE_RAMP_HINGE_Y
    hz = S.SIDE_RAMP_HINGE_Z
    w = S.SIDE_RAMP_W
    length = S.SIDE_RAMP_LEN
    thick = S.SIDE_RAMP_THICK

    # Tapered wedge side ramp profile in YZ plane (full thickness over first 6.4 m, tapers over final 1.6 m)
    z0 = hz + 0.06 * M
    z_mid = hz + length - 1.6 * M
    z1 = hz + length
    pts = [
        (hy, z0),
        (hy, z1),
        (hy - 0.09 * M, z1),
        (hy - thick, z_mid),
        (hy - thick, z0),
    ]
    prof = bd.Face(bd.Wire.make_polygon([bd.Vector(0, y, z) for y, z in pts]))
    slab = bd.Pos(cx, 0, 0) * bd.extrude(prof, amount=w / 2.0, both=True)
    _steel(slab, "side_ramp_deck", S.COLOR_RAMP_STEEL, roughness=0.52, metalness=0.30)

    # Outer architectural white-clad weather cover panel (flush on -Y exterior face so stowed side ramp blends with hull!)
    outer_skin = bd.Pos(cx, hy - thick - 0.04 * M, z0 + 0.20 * M) * bd.Box(
        w - 0.20 * M, 0.08 * M, (z_mid - z0) - 0.25 * M,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    _steel(outer_skin, "side_ramp_outer_cladding", S.COLOR_GARAGE_WHITE, roughness=0.35, metalness=0.14)

    # Matching EV cyan stripe on stowed side ramp exterior (aligns with hull stripe at Z = 11.85 m!)
    ev_stripe = bd.Pos(cx, hy - thick - 0.10 * M, 11.85 * M) * bd.Box(
        w - 0.20 * M, 0.04 * M, 0.55 * M
    )
    _steel(ev_stripe, "side_ramp_ev_stripe", S.COLOR_EV_CYAN, roughness=0.28, metalness=0.15)

    # Twin safety-yellow curbs on inner driving face (+Y face, 0.14 m proud -> -12.38 + 0.14 = -12.24 m, 40 mm clear of lintel!)
    curbs = []
    for tag, x_sign in (("aft", -1.0), ("fwd", 1.0)):
        curb = bd.Pos(cx + x_sign * (w / 2.0 - 0.16 * M), hy + 0.07 * M, z0 + 0.15 * M) * bd.Box(
            0.28 * M, 0.14 * M, (z_mid - z0) - 0.20 * M,
            align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
        )
        _steel(curb, f"side_ramp_curb_{tag}", S.COLOR_SAFETY_YELLOW, roughness=0.45, metalness=0.20)
        curbs.append(curb)

    return [slab, outer_skin, ev_stripe] + curbs


@model
def ramp_gantry_static():
    """Hull-fixed stern kingposts, hoisting winches, and ramp bolsters."""
    return bd.Compound(children=_build_gantry_parts(), label="ramp_gantry_static")


@model
def stern_ramp_main():
    """Articulated stern axial ramp main leaf (stowed upright at 0 deg)."""
    return bd.Compound(children=_build_stern_ramp_main_parts(), label="stern_ramp_main")


@model
def stern_ramp_tip():
    """Articulated 6-finger tapered loading flap for stern ramp."""
    return bd.Compound(children=_build_stern_ramp_tip_parts(), label="stern_ramp_tip")


@model
def side_ramp_leaf():
    """Articulated starboard midship side vehicle ramp."""
    return bd.Compound(children=_build_side_ramp_parts(), label="side_ramp_leaf")


@model
def roro_ramps():
    """Standalone articulated Ro-Ro ramp preview assembly with stowed and loading poses."""
    gantry = ramp_gantry_static().shape
    main = stern_ramp_main().shape
    tip = stern_ramp_tip().shape
    side = side_ramp_leaf().shape

    # Wire stern main ramp hinge
    j_stern = bd.RevoluteJoint(
        "stern_ramp",
        gantry,
        axis=bd.Axis((S.STERN_RAMP_HINGE_X, 0.0, S.STERN_RAMP_HINGE_Z), (0, -1, 0)),
        angular_range=(0, 104),
    )
    bd.RigidJoint("stern_ramp", main, j_stern.location)
    j_stern.connect_to(main.joints["stern_ramp"], angle=0)

    # Wire stern finger-flap hinge onto outer end of main ramp leaf
    j_tip = bd.RevoluteJoint(
        "stern_ramp_tip",
        main,
        axis=bd.Axis((S.STERN_RAMP_HINGE_X, 0.0, S.STERN_RAMP_HINGE_Z + S.STERN_RAMP_LEN), (0, -1, 0)),
        angular_range=(-18, 20),
    )
    bd.RigidJoint("stern_ramp_tip", tip, j_tip.location)
    j_tip.connect_to(tip.joints["stern_ramp_tip"], angle=0)

    # Wire starboard side ramp hinge
    j_side = bd.RevoluteJoint(
        "side_ramp",
        gantry,
        axis=bd.Axis((S.SIDE_RAMP_X, S.SIDE_RAMP_HINGE_Y, S.SIDE_RAMP_HINGE_Z), (1, 0, 0)),
        angular_range=(0, 102),
    )
    bd.RigidJoint("side_ramp", side, j_side.location)
    j_side.connect_to(side.joints["side_ramp"], angle=0)

    asm = bd.Compound(children=[gantry, main, tip, side], label="roro_ramps")
    mechanism_state(asm, "stowed", stern_ramp=0, stern_ramp_tip=0, side_ramp=0)
    mechanism_state(asm, "loading", stern_ramp=98, stern_ramp_tip=-5, side_ramp=98)
    configuration_sequence(
        asm,
        "deploy_ramps",
        [(0.0, "stowed"), (2.5, "loading"), (4.5, "loading"), (7.0, "stowed")],
    )
    return asm


if __name__ == "__main__":
    roro_ramps()
