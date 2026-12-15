"""Pad B concrete launch apron, excavated bidirectional flame trench, water-cooled
V-flame diverter, and Tower 2 reinforced concrete foundation plinths.
"""

import math

import build123d as bd
from cad import model

from lib import dims as D
from lib import materials as M


def _build_pad_concrete():
    """Monolithic Pad B concrete apron with excavated bidirectional +/-Y flame trench."""
    # West (tower-side) concrete pad slab: X in [PAD_X_MIN, TRENCH_X_MIN]
    west_w = D.TRENCH_X_MIN - D.PAD_X_MIN
    slab_h = D.GRADE_Z - D.PAD_SLAB_BOTTOM_Z
    west = bd.Pos(D.PAD_X_MIN, -D.PAD_Y_HALF, D.PAD_SLAB_BOTTOM_Z) * bd.Box(
        west_w,
        2.0 * D.PAD_Y_HALF,
        slab_h,
        align=(bd.Align.MIN, bd.Align.MIN, bd.Align.MIN),
    )

    # East concrete pad slab: X in [TRENCH_X_MAX, PAD_X_MAX]
    east_w = D.PAD_X_MAX - D.TRENCH_X_MAX
    east = bd.Pos(D.TRENCH_X_MAX, -D.PAD_Y_HALF, D.PAD_SLAB_BOTTOM_Z) * bd.Box(
        east_w,
        2.0 * D.PAD_Y_HALF,
        slab_h,
        align=(bd.Align.MIN, bd.Align.MIN, bd.Align.MIN),
    )

    # Central excavated flame trench floor with sloped +/-Y exhaust exit ramps
    trench_w = D.TRENCH_X_MAX - D.TRENCH_X_MIN
    pts = [
        (-D.PAD_Y_HALF, D.PAD_SLAB_BOTTOM_Z),
        (D.PAD_Y_HALF, D.PAD_SLAB_BOTTOM_Z),
        (D.PAD_Y_HALF, D.TRENCH_EXIT_Z),
        (D.TRENCH_RAMP_START_Y, D.TRENCH_FLOOR_Z),
        (-D.TRENCH_RAMP_START_Y, D.TRENCH_FLOOR_Z),
        (-D.PAD_Y_HALF, D.TRENCH_EXIT_Z),
    ]
    # Plane.YZ has local X=+Y, local Y=+Z, normal=+X
    face = bd.Plane.YZ * bd.Face(bd.Wire.make_polygon([bd.Vector(y, z, 0) for y, z in pts], close=True))
    trench_bed = bd.Pos(D.TRENCH_X_MIN, 0, 0) * bd.extrude(face, amount=trench_w, dir=(1, 0, 0))

    apron = west + east + trench_bed
    apron.label = "pad_concrete_apron"
    M.apply_look(apron, M.pad_concrete(), "#9A9890")
    return apron


def _build_trench_retaining_curbs():
    """Raised concrete blast retaining curbs flanking the +/-Y flame trench exits."""
    curbs = []
    curb_w = 1100.0
    curb_h = 1100.0
    # Start outside the OLM-B pier footprint (|Y| > 9400 mm)
    y_start = 9600.0
    y_len = D.PAD_Y_HALF - y_start
    for sx, x_pos in (("west", D.TRENCH_X_MIN - curb_w), ("east", D.TRENCH_X_MAX)):
        for sy, y_sign in (("port", 1.0), ("stbd", -1.0)):
            y0 = y_start if y_sign > 0 else -D.PAD_Y_HALF
            curb = bd.Pos(x_pos, y0, D.GRADE_Z) * bd.Box(
                curb_w,
                y_len,
                curb_h,
                align=(bd.Align.MIN, bd.Align.MIN, bd.Align.MIN),
            )
            curb.label = f"trench_curb_{sx}_{sy}"
            M.apply_look(curb, M.pad_concrete(), "#8B8982")
            curbs.append(curb)
    return curbs


def _build_flame_diverter():
    """Bidirectional curved water-cooled steel V-flame diverter centered beneath OLM-B."""
    parts = []
    # Leave 250 mm expansion clearance to concrete trench walls (X=14000..29000)
    div_x0 = D.TRENCH_X_MIN + 250.0
    div_x1 = D.TRENCH_X_MAX - 250.0
    div_w = div_x1 - div_x0

    half_y = 11800.0
    apex_z = 1400.0
    floor_z = D.TRENCH_FLOOR_Z
    # Smooth concave parabolic scoop from apex down to trench floor along +/-Y
    n_pts = 10
    profile_pts = [(-half_y, floor_z), (half_y, floor_z)]
    for i in range(n_pts, -1, -1):
        t = i / n_pts  # 1 at +half_y -> 0 at apex
        y = t * half_y
        z = floor_z + (apex_z - floor_z) * ((1.0 - t) ** 1.85)
        profile_pts.append((y, z))
    for i in range(1, n_pts + 1):
        t = i / n_pts
        y = -t * half_y
        z = floor_z + (apex_z - floor_z) * ((1.0 - t) ** 1.85)
        profile_pts.append((y, z))

    face = bd.Plane.YZ * bd.Face(
        bd.Wire.make_polygon([bd.Vector(y, z, 0) for y, z in profile_pts], close=True)
    )
    diverter_core = bd.Pos(div_x0, 0, 0) * bd.extrude(face, amount=div_w, dir=(1, 0, 0))
    diverter_core.label = "v_flame_diverter_body"
    M.apply_look(diverter_core, M.diverter_plate_steel(), "#525860")
    parts.append(diverter_core)

    # Armored stainless apex ridge cap directly under Raptor cluster centerline
    ridge = bd.Pos(div_x0, 0, apex_z) * bd.Box(
        div_w,
        750.0,
        280.0,
        align=(bd.Align.MIN, bd.Align.CENTER, bd.Align.MIN),
    )
    ridge.label = "diverter_apex_cap"
    M.apply_look(ridge, M.machined_rail_steel(), "#8A929A")
    parts.append(ridge)

    # High-pressure blue water-deluge cooling header manifolds along the diverter base skirts
    for side, y_sign in (("port", 1.0), ("stbd", -1.0)):
        header = bd.Pos(div_x0, y_sign * (half_y + 420.0), floor_z + 420.0) * bd.Rot(0, 90, 0) * bd.Cylinder(
            radius=380.0,
            height=div_w,
            align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
        )
        header.label = f"diverter_deluge_header_{side}"
        M.apply_look(header, M.deluge_water_pipe())
        parts.append(header)

    # 5 continuous curved cooling-channel ribs following the exact concave V-diverter surface
    # Built as clean offset polygons sitting strictly above the diverter profile (zero overlap)
    rib_thickness_z = 220.0
    rib_clear_z = 20.0
    rib_y_min = 420.0
    rib_y_max = half_y - 350.0
    rib_x_positions = [div_x0 + 1800.0 + i * 2700.0 for i in range(5)]

    def _diverter_z(abs_y):
        t = abs_y / half_y
        return floor_z + (apex_z - floor_z) * ((1.0 - t) ** 1.85)

    for side, y_sign in (("port", 1.0), ("stbd", -1.0)):
        n_seg = 12
        lower_pts = []
        upper_pts = []
        for k in range(n_seg + 1):
            ay = rib_y_min + (rib_y_max - rib_y_min) * (k / n_seg)
            z0 = _diverter_z(ay)
            lower_pts.append((y_sign * ay, z0 + rib_clear_z))
            upper_pts.append((y_sign * ay, z0 + rib_clear_z + rib_thickness_z))
        poly = lower_pts + list(reversed(upper_pts))
        if y_sign < 0:
            poly = list(reversed(poly))
        rib_face = bd.Plane.YZ * bd.Face(
            bd.Wire.make_polygon([bd.Vector(y, z, 0) for y, z in poly], close=True)
        )
        rib_proto = bd.extrude(rib_face, amount=240.0, dir=(1, 0, 0))
        M.apply_look(rib_proto, M.dark_armor_steel())
        for ix, rx in enumerate(rib_x_positions):
            rib = bd.Pos(rx - 120.0, 0, 0) * rib_proto
            rib.label = f"diverter_cooling_rib_{side}_{ix}"
            parts.append(rib)

    return bd.Compound(children=parts, label="flame_diverter")


def _build_tower_foundation():
    """Tower 2 raised concrete mat, 4 tapered corner plinth piers, steel baseplates & drawworks pad."""
    parts = []

    # Raised concrete foundation mat under Tower 2
    mat_size = 15200.0
    mat = bd.Pos(0, 0, D.GRADE_Z) * bd.Box(
        mat_size,
        mat_size,
        D.TOWER_PLINTH_MAT_Z,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    mat.label = "tower_foundation_mat"
    M.apply_look(mat, M.pad_concrete(), "#8E8C84")
    parts.append(mat)

    # Drawworks concrete pad immediately behind Tower 2 mat (X from -14600 to -7600)
    dw_w = -mat_size / 2.0 - (D.DRAWWORKS_X_MIN - 400.0)
    dw_pad = bd.Pos(D.DRAWWORKS_X_MIN - 400.0, 0, D.GRADE_Z) * bd.Box(
        dw_w,
        2.0 * (D.DRAWWORKS_Y_HALF + 500.0),
        D.DRAWWORKS_PAD_Z,
        align=(bd.Align.MIN, bd.Align.CENTER, bd.Align.MIN),
    )
    dw_pad.label = "drawworks_concrete_pad"
    M.apply_look(dw_pad, M.pad_concrete(), "#8E8C84")
    parts.append(dw_pad)

    # One tapered concrete corner plinth pier prototype + heavy steel column baseplate
    base_face = bd.Plane.XY.offset(D.TOWER_PLINTH_MAT_Z) * bd.Rectangle(2600.0, 2600.0)
    top_face = bd.Plane.XY.offset(D.TOWER_PLINTH_TOP_Z) * bd.Rectangle(2050.0, 2050.0)
    plinth_proto = bd.loft([base_face, top_face], ruled=True)
    M.apply_look(plinth_proto, M.pad_concrete(), "#A5A39B")

    plate_proto = bd.Pos(0, 0, D.TOWER_PLINTH_TOP_Z) * bd.Box(
        1850.0,
        1850.0,
        D.TOWER_BASEPLATE_TOP_Z - D.TOWER_PLINTH_TOP_Z,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    M.apply_look(plate_proto, M.dark_armor_steel())

    corners = [
        ("fl", D.TOWER_COL_OFFSET, D.TOWER_COL_OFFSET),
        ("fr", D.TOWER_COL_OFFSET, -D.TOWER_COL_OFFSET),
        ("rl", -D.TOWER_COL_OFFSET, D.TOWER_COL_OFFSET),
        ("rr", -D.TOWER_COL_OFFSET, -D.TOWER_COL_OFFSET),
    ]
    for tag, cx, cy in corners:
        p = bd.Pos(cx, cy, 0) * plinth_proto
        p.label = f"tower_plinth_{tag}"
        parts.append(p)
        bp = bd.Pos(cx, cy, 0) * plate_proto
        bp.label = f"tower_baseplate_{tag}"
        parts.append(bp)

    return bd.Compound(children=parts, label="tower_foundation")


@model
def pad_foundation():
    """Starbase Pad B concrete launch pad, bidirectional flame trench, V-diverter & tower plinths."""
    apron = _build_pad_concrete()
    curbs = _build_trench_retaining_curbs()
    diverter = _build_flame_diverter()
    tower_base = _build_tower_foundation()
    return bd.Compound(
        children=[apron, *curbs, diverter, tower_base],
        label="pad_foundation",
    )


if __name__ == "__main__":
    pad_foundation()
