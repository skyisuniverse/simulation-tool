"""Split IP68 3-box PV junction system, swept 4 mm^2 DC cables, clips, and MC4 connectors."""

import build123d as bd
from bd_materials import metals, plastics
from cad import model
from cad.build123d import materials

import spec


def _chamfered_box(lx: float, wy: float, hz: float, ch: float, z_top: float) -> bd.Solid:
    """Box with 45-deg XY corner chamfers extending downward (-Z) from z_top by hz."""
    hx = lx / 2.0
    hy = wy / 2.0
    pts = [
        (-hx + ch, -hy),
        (hx - ch, -hy),
        (hx, -hy + ch),
        (hx, hy - ch),
        (hx - ch, hy),
        (-hx + ch, hy),
        (-hx, hy - ch),
        (-hx, -hy + ch),
    ]
    wire = bd.Wire.make_polygon([bd.Vector(x, y, z_top - hz) for x, y in pts], close=True)
    return bd.extrude(bd.Face(wire), amount=hz, dir=(0, 0, 1))


def _hex_prism_x(af: float, length_x: float) -> bd.Solid:
    """Hexagonal nut prism aligned along X from x=0 to x=length_x, centered at y=0, z=0."""
    r_circum = af / (3.0 ** 0.5)
    face = bd.RegularPolygon(radius=r_circum, side_count=6)
    prism = bd.extrude(face, amount=length_x, dir=(0, 0, 1))
    # Rotate +Z to +X (about Y by +90 deg)
    return bd.Rot(0, 90, 0) * prism


def _jbox_body(has_gland: bool, label: str) -> bd.Solid:
    """Build one compact IP68 potted PPO/PC split junction box centered at X=0, Y=0.

    Top adhesive flange sits flush at Z = Z_BACKSHEET_BOT (20.80 mm), extending downward
    to Z = 20.80 - JBOX_H (4.80 mm). If has_gland=True, an M12 cable gland protrudes along -X.
    """
    z_top = spec.Z_BACKSHEET_BOT            # 20.80 mm
    flange_h = 2.4                          # Z = 18.40 .. 20.80
    body_h = spec.JBOX_H - flange_h - 2.0   # 11.60 mm (Z = 6.80 .. 18.40)
    lid_h = 2.0                             # Z = 4.80 .. 6.80

    flange = _chamfered_box(spec.JBOX_L + 6.0, spec.JBOX_W + 6.0, flange_h, 4.0, z_top)
    body = _chamfered_box(spec.JBOX_L, spec.JBOX_W, body_h, 3.5, z_top - flange_h)
    lid = _chamfered_box(spec.JBOX_L + 2.0, spec.JBOX_W + 2.0, lid_h, 3.5, z_top - flange_h - body_h)

    box = flange + body + lid

    # 3 recessed cooling/potting grooves on exposed bottom face of lid
    z_lid_bot = z_top - spec.JBOX_H
    grooves = []
    for dy in (-12.0, 0.0, 12.0):
        grooves.append(
            bd.Pos(0, dy, z_lid_bot - 0.1)
            * bd.Box(
                spec.JBOX_L - 14.0, 3.0, 0.9,
                align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
            )
        )
    box = box - grooves

    if has_gland:
        # M12 IP68 compression cable gland exiting from -X wall (X = -31 .. -54 mm)
        x_wall = -spec.JBOX_L / 2.0         # -31.0 mm
        zc = spec.CABLE_Z                   # 11.5 mm

        # Mounting collar boss fused cleanly into -X wall
        boss = (
            bd.Pos(x_wall + 1.0, 0, zc)
            * bd.Rot(0, -90, 0)
            * bd.Cylinder(
                6.4, 7.0,
                align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
            )
        )
        # Hex compression nut (12.5 mm AF -> 14.4 mm across corners, stays within Z=[4.3, 18.7])
        hex_nut = bd.Pos(x_wall - 14.0, 0, zc) * _hex_prism_x(12.2, 8.0)
        # Tapered strain-relief dome nut to X = -54.0 mm
        cone = (
            bd.Pos(x_wall - 14.0, 0, zc)
            * bd.Rot(0, -90, 0)
            * bd.Cone(
                6.0, 4.0, 9.0,
                align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
            )
        )
        box = box + boss + hex_nut + cone

    box = box.solids()[0]
    box.material = materials.connector_housing("black")
    box.color = spec.COLOR_JBOX
    box.label = label
    return box


@model
def jbox_center():
    """Center bypass-diode split IP68 junction box (no external cable gland)."""
    return _jbox_body(has_gland=False, label="jbox_center")


@model
def jbox_output():
    """Outer output split IP68 junction box with M12 strain-relief cable gland."""
    return _jbox_body(has_gland=True, label="jbox_output")


def _mc4_connector(is_male: bool, label: str) -> bd.Compound:
    """Build an authentic weatherproof MC4 PV connector along +X starting at X=0.

    X=0 is the cable-entry face; connector extends along +X to X=56 mm.
    Centered at Y=0, Z=0. Max outer diameter <= 17.6 mm (radius 8.8 mm).
    """
    # 1. Cable compression dome & hex nut (X = 0 .. 18 mm)
    boot = bd.Rot(0, 90, 0) * bd.Cone(
        4.2, 6.4, 8.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    hex_nut = bd.Pos(8.0, 0, 0) * _hex_prism_x(14.5, 10.0)

    # 2. Main ribbed insulator body (X = 18 .. 38 mm)
    barrel = (
        bd.Pos(18.0, 0, 0)
        * bd.Rot(0, 90, 0)
        * bd.Cylinder(7.6, 20.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    )
    # Grip relief grooves on barrel
    groove_tools = []
    for gx in (21.5, 25.5, 29.5):
        outer_r = bd.Pos(gx, 0, 0) * bd.Rot(0, 90, 0) * bd.Cylinder(
            8.2, 1.4, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
        )
        inner_r = bd.Pos(gx - 0.1, 0, 0) * bd.Rot(0, 90, 0) * bd.Cylinder(
            7.0, 1.6, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
        )
        groove_tools.append(outer_r - inner_r)

    body = (boot + hex_nut + barrel) - groove_tools

    # 3. Coupling end (X = 38 .. 56 mm): Male (+) latches vs Female (-) shroud
    if is_male:
        # Stepped inner plug barrel + twin locking spring fingers
        plug = (
            bd.Pos(38.0, 0, 0)
            * bd.Rot(0, 90, 0)
            * bd.Cylinder(5.4, 18.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
        )
        # Recessed contact bore inside plug tip
        bore = (
            bd.Pos(44.0, 0, 0)
            * bd.Rot(0, 90, 0)
            * bd.Cylinder(3.4, 13.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
        )
        plug = plug - bore

        # Twin snap-lock latches on +/- Y sides (X = 36 .. 51 mm)
        latches = []
        for sy in (-1.0, 1.0):
            arm = bd.Pos(43.5, sy * 7.2, 0) * bd.Box(15.0, 1.8, 4.6)
            barb = bd.Pos(49.5, sy * 8.1, 0) * bd.Box(3.2, 1.2, 4.6)
            latches.append(arm + barb)
        body = body + plug + latches[0] + latches[1]
    else:
        # Female outer shroud sleeve with twin locking slots
        shroud = (
            bd.Pos(38.0, 0, 0)
            * bd.Rot(0, 90, 0)
            * bd.Cylinder(8.2, 18.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
        )
        cavity = (
            bd.Pos(40.0, 0, 0)
            * bd.Rot(0, 90, 0)
            * bd.Cylinder(5.8, 17.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
        )
        # Inner insulated contact post (hollowed to house the copper contact cleanly)
        center_post = (
            bd.Pos(38.0, 0, 0)
            * bd.Rot(0, 90, 0)
            * bd.Cylinder(2.8, 14.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
        )
        post_bore = (
            bd.Pos(44.0, 0, 0)
            * bd.Rot(0, 90, 0)
            * bd.Cylinder(1.75, 9.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
        )
        # Twin side catch slots
        slot = bd.Pos(47.0, 0, 0) * bd.Box(6.5, 18.0, 4.8)
        body = body + ((shroud - cavity - slot) + (center_post - post_bore))

    body = body.solids()[0]
    body.material = materials.connector_housing("black")
    body.color = spec.COLOR_JBOX
    body.label = f"{label}_housing"

    # Polarity accent collar ring (X = 32.0 .. 35.0 mm, cleanly clear of latches at X >= 36.0)
    ring_outer = bd.Pos(32.0, 0, 0) * bd.Rot(0, 90, 0) * bd.Cylinder(
        8.1, 3.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    ring_inner = bd.Pos(31.8, 0, 0) * bd.Rot(0, 90, 0) * bd.Cylinder(
        7.65, 3.4, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    ring = (ring_outer - ring_inner).solids()[0]
    ring.material = plastics.abs_()
    ring.color = spec.COLOR_CABLE_POS if is_male else "#2B5B84"
    ring.label = f"{label}_ring"

    # Inner tinned-copper contact pin (visible inside tip, 0.15 mm clear of insulating bore)
    pin = (
        bd.Pos(44.5, 0, 0)
        * bd.Rot(0, 90, 0)
        * bd.Cylinder(1.6, 8.5, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    )
    pin.material = metals.copper()
    pin.color = "#C8CCD2"
    pin.label = f"{label}_contact"

    return bd.Compound(children=[body, ring, pin], label=label)


@model
def mc4_male():
    """Positive (+) weatherproof MC4 PV plug connector with snap-lock latches."""
    return _mc4_connector(is_male=True, label="mc4_male")


@model
def mc4_female():
    """Negative (-) weatherproof MC4 PV receptacle connector with locking shroud."""
    return _mc4_connector(is_male=False, label="mc4_female")


def _swept_pv_cable(sign_y: float, label: str) -> bd.Solid:
    """Sweep a smooth 4 mm^2 PV solar cable from junction box gland to MC4 connector.

    Uses tangent-exact straight + 180-deg semicircular arc (R=116.5 mm) + straight run
    at constant Z = CABLE_Z for a clean, kink-free factory service loop.
    """
    zc = spec.CABLE_Z
    sy = sign_y
    y_top = sy * 368.0
    y_bot = sy * 135.0
    y_mid = (y_top + y_bot) / 2.0
    r_arc = abs(y_top - y_bot) / 2.0        # 116.5 mm
    x_turn = -195.0

    e1 = bd.Edge.make_line(bd.Vector(-54.0, y_top, zc), bd.Vector(x_turn, y_top, zc))
    e2 = bd.Edge.make_three_point_arc(
        bd.Vector(x_turn, y_top, zc),
        bd.Vector(x_turn - r_arc, y_mid, zc),
        bd.Vector(x_turn, y_bot, zc),
    )
    e3 = bd.Edge.make_line(bd.Vector(x_turn, y_bot, zc), bd.Vector(-145.0, y_bot, zc))
    path = bd.Wire([e1, e2, e3])
    start_plane = bd.Plane(origin=(-54.0, y_top, zc), z_dir=(-1, 0, 0))
    section = start_plane * bd.Circle(spec.CABLE_OD / 2.0)
    cable = bd.sweep(section, path=path)
    cable = cable.solids()[0]
    cable.material = plastics.tpu()
    cable.material.pbr = cable.material.pbr.override(roughness=0.62)
    cable.color = spec.COLOR_CABLE_NEG
    cable.label = label
    return cable


@model
def cable_clip():
    """Adhesive rear PV cable retention clip mounting flush against backsheet underside.

    Origin at cable center (X=0, Y=0, Z=CABLE_Z); cable runs along Y.
    Leaves 0.3 mm radial clearance around Ø6.0 mm cable so zero interference.
    """
    zc = spec.CABLE_Z                       # 11.5 mm
    z_top = spec.Z_BACKSHEET_BOT            # 20.8 mm
    r_inner = spec.CABLE_OD / 2.0 + 0.3     # 3.3 mm
    r_outer = r_inner + 2.2                 # 5.5 mm
    clip_len = 16.0                         # Along Y

    # Adhesive pad flush at Z = 20.80 mm
    pad = bd.Pos(0, 0, z_top - 2.0) * bd.Box(
        22.0, clip_len, 2.0,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    # Standoff neck connecting pad to circular saddle
    neck_h = (z_top - 2.0) - zc
    neck = bd.Pos(0, 0, zc) * bd.Box(
        2.0 * r_outer, clip_len, neck_h,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    # C-clamp saddle around cable
    outer_cyl = (
        bd.Pos(0, -clip_len / 2.0, zc)
        * bd.Rot(-90, 0, 0)
        * bd.Cylinder(r_outer, clip_len, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    )
    inner_cut = (
        bd.Pos(0, -clip_len / 2.0 - 0.5, zc)
        * bd.Rot(-90, 0, 0)
        * bd.Cylinder(r_inner, clip_len + 1.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    )
    # Bottom snap-in opening gap (4.4 mm wide)
    snap_cut = bd.Pos(0, 0, zc - r_outer - 0.5) * bd.Box(
        4.4, clip_len + 1.0, r_outer + 0.5,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )

    clip = (pad + neck + outer_cyl) - [inner_cut, snap_cut]
    clip = clip.solids()[0]
    clip.material = plastics.nylon()
    clip.material.pbr = clip.material.pbr.override(roughness=0.55)
    clip.color = spec.COLOR_JBOX
    clip.label = "cable_clip"
    return clip


@model
def electrical_assembly():
    """Complete rear split IP68 junction box, DC solar cable, clip, and MC4 assembly."""
    jb_mid = jbox_center().shape
    jb_out = jbox_output().shape
    m_conn = mc4_male().shape
    f_conn = mc4_female().shape
    clip = cable_clip().shape

    y_neg, y_mid, y_pos = spec.JBOX_Y_OFFSETS  # (-368.0, 0.0, +368.0)

    jb_neg = bd.Pos(0, y_neg, 0) * jb_out
    jb_neg.label = "jbox_negative"

    jb_ctr = bd.Pos(0, y_mid, 0) * jb_mid
    jb_ctr.label = "jbox_center"

    jb_pos = bd.Pos(0, y_pos, 0) * jb_out
    jb_pos.label = "jbox_positive"

    cab_neg = _swept_pv_cable(-1.0, "cable_negative")
    cab_pos = _swept_pv_cable(1.0, "cable_positive")

    zc = spec.CABLE_Z
    mc4_neg = bd.Pos(-145.0, -135.0, zc) * f_conn
    mc4_neg.label = "mc4_negative"

    mc4_pos = bd.Pos(-145.0, 135.0, zc) * m_conn
    mc4_pos.label = "mc4_positive"

    # Place 2 retention clips on the straight cable sections entering the MC4s
    # (along X at X = -172, Y = +/-135 -> rotate clip 90 deg about Z so bore runs along X)
    clip_neg = bd.Pos(-172.0, -135.0, 0) * bd.Rot(0, 0, 90) * clip
    clip_neg.label = "cable_clip_neg"
    clip_pos = bd.Pos(-172.0, 135.0, 0) * bd.Rot(0, 0, 90) * clip
    clip_pos.label = "cable_clip_pos"

    assy = bd.Compound(
        children=[
            jb_neg, jb_ctr, jb_pos,
            cab_neg, cab_pos,
            mc4_neg, mc4_pos,
            clip_neg, clip_pos,
        ],
        label="electrical_assembly",
    )
    bb = assy.bounding_box()
    assert bb.min.Z > 1.5, f"Electrical assembly dips too close to Z=0: {bb.min.Z}"
    assert bb.max.Z <= spec.Z_BACKSHEET_BOT + 1e-4, f"Electrical penetrates backsheet: {bb.max.Z}"
    return assy


if __name__ == "__main__":
    electrical_assembly()
