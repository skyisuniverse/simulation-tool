"""True 1:1 scale 3D CAD models of all four Tesla vehicle archetypes plus Unboxed modules.

Coordinate convention for every vehicle:
- Vehicle centered on X = 0 (nose pointing +X, tail toward -X) and Y = 0 (symmetric left/right).
- Bottom of all four tires sits cleanly on Z = 0.
- All clearances between body shell, glass greenhouse, lightbars, and wheel wells are exact (zero overlap).
"""

import build123d as bd
from cad import model
from cad.build123d import memo

from lib.dims import CYBERCAB, CYBERTRUCK, MODEL_S, MODEL_Y
from lib.materials import (
    alloy_wheel,
    automotive_glass,
    battery_pack_slate,
    cybercab_gold,
    cybertruck_stainless,
    gigacasting_raw_alu,
    lightbar_glow,
    model_s_quicksilver,
    model_y_red,
    optimus_joint_black,
    taillight_glow,
    tire_rubber,
)


def _extrude_xz_centered(points_xz, width_y):
    """Build a solid by extruding a 2D polygon in the XZ plane symmetrically across Y."""
    pts = [(float(x), float(z)) for x, z in points_xz]
    poly = bd.Plane.XZ * bd.Polygon(*pts, align=None)
    return bd.extrude(poly, width_y / 2.0, both=True)


def _make_tapered_greenhouse(base_pts_xz, width_base, roof_inset_y=180.0):
    """Build a clean tapered glass cabin (narrower at top than beltline) with ruled loft."""
    xs = [p[0] for p in base_pts_xz]
    zs = [p[1] for p in base_pts_xz]
    z_min, z_max = min(zs), max(zs)
    # Build side-profile face at Y = -w/2, +w/2, and narrow outer beltline using clean loft across Y
    # Left/right symmetry via 4 planar XZ sections along Y: outer-left, inner-left, inner-right, outer-right
    y_outer = width_base / 2.0
    y_inner = max(120.0, y_outer - roof_inset_y)

    # Outer flank is slightly lower (tumblehome shoulder), inner roof section reaches full height
    outer_pts = []
    for x, z in base_pts_xz:
        frac = (z - z_min) / max(1.0, z_max - z_min)
        # Pull top points slightly inward along X and down slightly along Z for organic tumblehome
        z_out = z - 75.0 * (frac**1.4)
        outer_pts.append((float(x), float(z_out)))

    inner_pts = [(float(x), float(z)) for x, z in base_pts_xz]

    w_fl = bd.Plane.XZ.offset(-y_outer) * bd.Polygon(*outer_pts, align=None)
    w_il = bd.Plane.XZ.offset(-y_inner) * bd.Polygon(*inner_pts, align=None)
    w_ir = bd.Plane.XZ.offset(y_inner) * bd.Polygon(*inner_pts, align=None)
    w_fr = bd.Plane.XZ.offset(y_outer) * bd.Polygon(*outer_pts, align=None)
    return bd.loft([w_fl, w_il, w_ir, w_fr], ruled=True)


def _make_wheel_assembly(wheel_d, wheel_w, label="wheel"):
    """Build a clean 2-part wheel (tire + recessed alloy aero disc) centered at origin, axis along Y."""
    r_outer = wheel_d / 2.0
    r_rim = r_outer * 0.68
    tire_cyl = bd.Rot(90, 0, 0) * bd.Cylinder(r_outer, wheel_w, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.CENTER))
    rim_cut = bd.Rot(90, 0, 0) * bd.Cylinder(r_rim, wheel_w + 4.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.CENTER))
    tire = tire_rubber(tire_cyl - rim_cut)
    tire.label = f"{label}_tire"

    rim = alloy_wheel(
        bd.Rot(90, 0, 0) * bd.Cylinder(r_rim - 2.0, wheel_w - 24.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.CENTER))
    )
    rim.label = f"{label}_rim"
    return bd.Compound(children=[tire, rim], label=label)


def _wheel_arch_cutouts(half_wb, width_y, wheel_d, wheel_w, arch_clear=55.0):
    """Return a compound of 4 cylinder cutouts for wheel arches so tires never intersect the body."""
    r_cut = wheel_d / 2.0 + arch_clear
    depth = wheel_w + 150.0
    y_out = width_y / 2.0
    cuts = []
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            yc = sy * (y_out - depth / 2.0 + 30.0)
            c = bd.Pos(sx * half_wb, yc, wheel_d / 2.0) * (
                bd.Rot(90, 0, 0)
                * bd.Cylinder(r_cut, depth, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.CENTER))
            )
            cuts.append(c)
    return bd.Compound(children=cuts)


def _place_four_wheels(half_wb, track_half_y, wheel_d, wheel_w):
    wheel_proto = _make_wheel_assembly(wheel_d, wheel_w, label="wheel")
    z_axle = wheel_d / 2.0
    wheels = []
    for name, wx, wy in (
        ("wheel_fl", half_wb, track_half_y),
        ("wheel_fr", half_wb, -track_half_y),
        ("wheel_rl", -half_wb, track_half_y),
        ("wheel_rr", -half_wb, -track_half_y),
    ):
        w = bd.Pos(wx, wy, z_axle) * wheel_proto
        w.label = name
        wheels.append(w)
    return wheels


def _make_sculpted_vehicle(
    *,
    name,
    dims,
    lower_profile_xz,
    greenhouse_profile_xz,
    greenhouse_width_ratio,
    paint_fn,
    front_bar_xz,
    rear_bar_xz,
    roof_inset_y=170.0,
):
    """Construct a multi-part, non-overlapping 1:1 Tesla vehicle from clean side silhouettes."""
    width = dims["width"]
    wb = dims["wheelbase"]
    wd = dims["wheel_d"]
    ww = dims["wheel_w"]
    half_wb = wb / 2.0

    # Lower painted body shell with clean wheel-well cutouts
    raw_lower = _extrude_xz_centered(lower_profile_xz, width)
    cutouts = _wheel_arch_cutouts(half_wb, width, wd, ww, arch_clear=60.0)
    lower = paint_fn(raw_lower - cutouts)
    lower.label = f"{name}_body"

    # Tapered panoramic glass & cabin upper greenhouse, trimmed cleanly against lower body (0 overlap)
    gh_width = width * greenhouse_width_ratio
    raw_gh = _make_tapered_greenhouse(greenhouse_profile_xz, gh_width, roof_inset_y=roof_inset_y)
    # Subtract slightly lifted lower silhouette so greenhouse sits flush without shared volume
    greenhouse = automotive_glass(raw_gh - raw_lower)
    greenhouse.label = f"{name}_cabin_glass"

    # Full-width LED DRL lightbar & taillight bar offset cleanly outside body front/rear
    fx, fz = front_bar_xz
    front_bar = lightbar_glow(bd.Pos(fx, 0, fz) * bd.Box(32.0, width * 0.84, 50.0))
    front_bar.label = f"{name}_front_lightbar"

    rx, rz = rear_bar_xz
    rear_bar = taillight_glow(bd.Pos(rx, 0, rz) * bd.Box(32.0, width * 0.86, 54.0))
    rear_bar.label = f"{name}_rear_lightbar"

    track_half_y = width / 2.0 - ww / 2.0 - 15.0
    wheels = _place_four_wheels(half_wb, track_half_y, wd, ww)

    return bd.Compound(children=[lower, greenhouse, front_bar, rear_bar, *wheels], label=name)


@memo
def build_cybercab():
    """Tesla Cybercab (Robotaxi) — 4,475 x 1,754 x 1,408 mm mirrorless gold aero teardrop."""
    d = CYBERCAB
    L2 = d["length"] / 2.0  # 2237.5
    c = d["clearance"]      # 145
    lower_pts = [
        (-L2, c + 120),
        (-L2 + 90, c),
        (L2 - 140, c),
        (L2, c + 110),
        (L2 - 40, 610),
        (L2 - 680, 785),
        (520, 855),
        (-650, 905),
        (-L2 + 40, 955),
        (-L2, 820),
    ]
    gh_pts = [
        (-L2 + 100, 930),
        (1_100, 780),
        (460, 1_315),
        (-120, d["height"]),
        (-860, 1_345),
        (-L2 + 210, 1_045),
    ]
    return _make_sculpted_vehicle(
        name="cybercab",
        dims=d,
        lower_profile_xz=lower_pts,
        greenhouse_profile_xz=gh_pts,
        greenhouse_width_ratio=0.82,
        paint_fn=cybercab_gold,
        front_bar_xz=(L2 + 22.0, 560.0),
        rear_bar_xz=(-L2 - 22.0, 885.0),
        roof_inset_y=185.0,
    )


@memo
def build_model_y():
    """Tesla Model Y (Juniper Refresh) — 4,790 x 1,920 x 1,624 mm crossover SUV."""
    d = MODEL_Y
    L2 = d["length"] / 2.0  # 2395
    c = d["clearance"]      # 167
    lower_pts = [
        (-L2, c + 150),
        (-L2 + 120, c),
        (L2 - 140, c),
        (L2, c + 120),
        (L2 - 25, 680),
        (L2 - 200, 810),
        (1_080, 930),
        (-1_120, 1_000),
        (-L2 + 50, 1_060),
        (-L2, 890),
    ]
    gh_pts = [
        (-L2 + 100, 1_040),
        (1_060, 910),
        (420, 1_535),
        (-220, d["height"]),
        (-1_050, 1_560),
        (-L2 + 260, 1_190),
    ]
    return _make_sculpted_vehicle(
        name="model_y",
        dims=d,
        lower_profile_xz=lower_pts,
        greenhouse_profile_xz=gh_pts,
        greenhouse_width_ratio=0.84,
        paint_fn=model_y_red,
        front_bar_xz=(L2 + 22.0, 710.0),
        rear_bar_xz=(-L2 - 22.0, 985.0),
        roof_inset_y=195.0,
    )


@memo
def build_model_s():
    """Tesla Model S (Plaid) — 5,021 x 1,987 x 1,430 mm flagship fastback sedan."""
    d = MODEL_S
    L2 = d["length"] / 2.0  # 2510.5
    c = d["clearance"]      # 140
    lower_pts = [
        (-L2, c + 110),
        (-L2 + 140, c),
        (L2 - 150, c),
        (L2, c + 95),
        (L2 - 30, 560),
        (L2 - 320, 745),
        (980, 850),
        (-1_150, 905),
        (-L2 + 60, 960),
        (-L2, 790),
    ]
    gh_pts = [
        (-L2 + 150, 940),
        (960, 830),
        (260, 1_390),
        (-360, d["height"]),
        (-1_180, 1_345),
        (-L2 + 340, 1_030),
    ]
    return _make_sculpted_vehicle(
        name="model_s",
        dims=d,
        lower_profile_xz=lower_pts,
        greenhouse_profile_xz=gh_pts,
        greenhouse_width_ratio=0.82,
        paint_fn=model_s_quicksilver,
        front_bar_xz=(L2 + 22.0, 560.0),
        rear_bar_xz=(-L2 - 22.0, 865.0),
        roof_inset_y=205.0,
    )


@memo
def build_cybertruck():
    """Tesla Cybertruck — 5,683 x 2,032 x 1,794 mm folded stainless steel exoskeleton wedge."""
    d = CYBERTRUCK
    L2 = d["length"] / 2.0  # 2841.5
    c = d["clearance"]      # 280
    width = d["width"]
    wb = d["wheelbase"]
    wd = d["wheel_d"]
    ww = d["wheel_w"]
    half_wb = wb / 2.0

    # Lower stainless steel body sides & flat hood
    lower_pts = [
        (-L2, c + 190),
        (-L2 + 220, c),
        (L2 - 240, c),
        (L2, c + 180),
        (L2 - 30, 990),
        (1_750, 1_110),
        (260, 1_175),
        (-L2 + 20, 1_240),
        (-L2, 1_190),
    ]
    raw_lower = _extrude_xz_centered(lower_pts, width)
    cutouts = _wheel_arch_cutouts(half_wb, width, wd, ww, arch_clear=75.0)
    lower = cybertruck_stainless(raw_lower - cutouts)
    lower.label = "cybertruck_exoskeleton"

    # Iconic triangular folded upper greenhouse (glass front/sides) cleanly trimmed against lower body
    upper_glass_pts = [
        (-L2 + 45, 1_180),
        (1_730, 1_090),
        (120, d["height"] - 50),
        (-1_150, 1_548),
        (-L2 + 65, 1_295),
    ]
    raw_upper = _make_tapered_greenhouse(upper_glass_pts, width * 0.88, roof_inset_y=150.0)
    upper_glass = automotive_glass(raw_upper - raw_lower)
    upper_glass.label = "cybertruck_glass_cabin"

    # Stainless steel folded sail-pillar & vault tonneau cover sitting cleanly above glass top
    roof_cap_pts = [
        (-L2 + 55, 1_302),
        (-1_150, 1_556),
        (120, d["height"] - 46),
        (120, d["height"]),
        (-1_160, 1_610),
        (-L2 + 35, 1_348),
    ]
    raw_roof = _extrude_xz_centered(roof_cap_pts, width * 0.80)
    roof_spine = cybertruck_stainless(raw_roof - raw_upper - raw_lower)
    roof_spine.label = "cybertruck_vault_roof"

    front_bar = lightbar_glow(bd.Pos(L2 + 22.0, 0, 960.0) * bd.Box(34.0, width * 0.92, 56.0))
    front_bar.label = "cybertruck_front_lightbar"

    rear_bar = taillight_glow(bd.Pos(-L2 - 22.0, 0, 1_165.0) * bd.Box(34.0, width * 0.94, 60.0))
    rear_bar.label = "cybertruck_rear_lightbar"

    track_half_y = width / 2.0 - ww / 2.0 - 12.0
    wheels = _place_four_wheels(half_wb, track_half_y, wd, ww)

    return bd.Compound(
        children=[lower, upper_glass, roof_spine, front_bar, rear_bar, *wheels],
        label="cybertruck",
    )


@memo
def build_unboxed_subassembly(variant="model_y"):
    """Modular 'Unboxed' intermediate build stage on an AMR carrier:
    structural 4680 battery floor + pre-mounted seats + front & rear raw aluminum megacastings.
    Bottom of structural battery pack rests at Z = 0.
    """
    pack_len = 2_650.0 if variant != "cybertruck" else 3_200.0
    pack_wid = 1_520.0 if variant != "cybercab" else 1_360.0
    pack_h = 155.0

    pack = battery_pack_slate(bd.Pos(0, 0, pack_h / 2.0) * bd.Box(pack_len, pack_wid, pack_h))
    pack.label = f"structural_pack_{variant}"

    cast_len = 920.0 if variant != "cybertruck" else 1_080.0
    cast_wid = pack_wid * 0.92
    cast_h = 460.0

    def _casting_frame(label):
        base = bd.Pos(0, 0, 75.0) * bd.Box(cast_len, cast_wid, 150.0)
        tower_l = bd.Pos(0, cast_wid / 2.0 - 140.0, 150.0 + (cast_h - 150.0) / 2.0) * bd.Box(420.0, 260.0, cast_h - 150.0)
        tower_r = bd.Pos(0, -(cast_wid / 2.0 - 140.0), 150.0 + (cast_h - 150.0) / 2.0) * bd.Box(420.0, 260.0, cast_h - 150.0)
        cross = bd.Pos(0, 0, 225.0) * bd.Box(220.0, cast_wid - 520.0, 150.0)
        part = gigacasting_raw_alu(base + tower_l + tower_r + cross)
        part.label = label
        return part

    front_cast = bd.Pos(pack_len / 2.0 + cast_len / 2.0 + 10.0, 0, 0) * _casting_frame(f"front_gigacasting_{variant}")
    rear_cast = bd.Pos(-(pack_len / 2.0 + cast_len / 2.0 + 10.0), 0, 0) * _casting_frame(f"rear_gigacasting_{variant}")

    seats = []
    seat_rows = [(340.0, "front")] if variant == "cybercab" else [(380.0, "front"), (-580.0, "rear")]
    for sx, row_name in seat_rows:
        for sy, side in ((380.0, "l"), (-380.0, "r")):
            cushion = bd.Pos(sx, sy, pack_h + 105.0) * bd.Box(520.0, 480.0, 200.0)
            backrest = bd.Pos(sx - 210.0, sy, pack_h + 515.0) * bd.Box(130.0, 470.0, 620.0)
            seat = optimus_joint_black(cushion + backrest)
            seat.label = f"seat_{row_name}_{side}"
            seats.append(seat)

    return bd.Compound(children=[pack, front_cast, rear_cast, *seats], label=f"unboxed_chassis_{variant}")


@model
def cybercab():
    return build_cybercab()


@model
def model_y():
    return build_model_y()


@model
def model_s():
    return build_model_s()


@model
def cybertruck():
    return build_cybertruck()


@model
def tesla_vehicle_fleet():
    """Side-by-side 1:1 lineup of all 4 Tesla vehicles the factory produces."""
    c_cab = bd.Pos(0, -4_500, 0) * build_cybercab()
    m_y = bd.Pos(0, -1_500, 0) * build_model_y()
    m_s = bd.Pos(0, 1_500, 0) * build_model_s()
    c_trk = bd.Pos(0, 4_700, 0) * build_cybertruck()
    return bd.Compound(children=[c_cab, m_y, m_s, c_trk], label="tesla_vehicle_fleet")


if __name__ == "__main__":
    tesla_vehicle_fleet()
