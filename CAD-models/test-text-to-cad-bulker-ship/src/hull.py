"""Monolithic welded steel hull structure for the EV-140 Bulker Ship.

Builds a single watertight, interference-free B-rep hull solid with:
  - Piecewise-analytic naval cross-sections (plumb sides, C1 tangent bilge splines, flat bottom)
  - Explicit 24 mm proud welded strake bands for crisp razor-sharp paint zones (boot-top & EV stripe)
  - Convex quarter-cosine bulk-carrier bow planform with flared forecastle bulwark & bulbous bow
  - Centerline directional stern skeg, sleek cylindrical Azipod bossings, and port/stbd bilge keels
  - 4 authentic octagonal hopper dry-bulk cargo holds with welded corrugated transverse bulkheads
  - Recessed swappable MW battery bay well & twin transverse electric bow thruster tunnels
"""

from __future__ import annotations

import build123d as bd
from bd_materials import metals
from cad import model
from cad.build123d import materials, memo, paint

import spec

STRAKE_STEP = 24.0  # Realistic 24 mm shell-strake plate offset keeps paint bands distinct


def _marine_steel(hex_color: str, roughness: float = 0.45):
    """Marine structural mild steel with painted finish."""
    mat = materials.powder_coat(hex_color, finish="satin", substrate=metals.mild_steel())
    mat.pbr = mat.pbr.override(roughness=roughness)
    return mat


def _station_face(x: float, z_deck_override: float | None = None, scale_y: float = 1.0) -> bd.Face:
    """Create a 22-edge analytic naval cross-section Face at longitudinal station x.

    Topology is strictly identical at every station:
      - Plumb/flared line segments separated at exact boot-top & EV stripe Z elevations
      - C1 tangent bilge splines (vertical at top, horizontal at bottom) -> zero side wobble
      - Flat bottom keel line and flat deck top closure line
    """
    p = spec.hull_section_params(x)
    zk = p["z_keel"]
    zd = z_deck_override if z_deck_override is not None else p["z_deck"]
    hbd = p["half_beam_deck"] * scale_y
    hbw = p["half_beam_wl"] * scale_y
    hbb = p["half_flat_bot"] * scale_y
    br = min(p["bilge_r"], (zd - zk) * 0.35)
    z_bt = zk + br

    def yb(z: float) -> float:
        if z <= z_bt:
            return hbw
        if z >= zd:
            return hbd
        t = (z - z_bt) / max(1.0, zd - z_bt)
        return hbw + (hbd - hbw) * (t ** 1.35)

    # Exact half-beam at paint-zone boundaries
    y_deck = hbd
    y_ev1 = yb(spec.EV_STRIPE_Z1)
    y_ev0 = yb(spec.EV_STRIPE_Z0)
    y_bt1 = yb(spec.BOOTTOP_Z1)
    y_bt0 = yb(spec.BOOTTOP_Z0)
    y_bilge = hbw
    y_bot = min(hbb, y_bilge - 80.0)
    step = STRAKE_STEP if scale_y >= 0.5 else STRAKE_STEP * scale_y

    def pt(y: float, z: float) -> bd.Vector:
        return bd.Vector(x, y, z)

    def side_edges(sign: float) -> list[bd.Edge]:
        # Build from deck sheer down to bilge top (for starboard sign=-1), or reverse for port
        pts = [
            pt(sign * y_deck, zd),
            pt(sign * y_ev1, spec.EV_STRIPE_Z1),
            pt(sign * (y_ev1 + step), spec.EV_STRIPE_Z1),
            pt(sign * (y_ev0 + step), spec.EV_STRIPE_Z0),
            pt(sign * y_ev0, spec.EV_STRIPE_Z0),
            pt(sign * y_bt1, spec.BOOTTOP_Z1),
            pt(sign * (y_bt1 + step), spec.BOOTTOP_Z1),
            pt(sign * (y_bt0 + step), spec.BOOTTOP_Z0),
            pt(sign * y_bt0, spec.BOOTTOP_Z0),
            pt(sign * y_bilge, z_bt),
        ]
        if sign > 0:
            pts = list(reversed(pts))
        return [bd.Edge.make_line(a, b) for a, b in zip(pts[:-1], pts[1:])]

    # C1 tangent bilge turn splines (smooth circular quarter-arc approximation)
    c45 = 0.70710678
    stbd_bilge_mid = pt(-(y_bot + (y_bilge - y_bot) * c45), zk + br * (1.0 - c45))
    port_bilge_mid = pt(+(y_bot + (y_bilge - y_bot) * c45), zk + br * (1.0 - c45))

    stbd_bilge = bd.Edge.make_spline(
        [pt(-y_bilge, z_bt), stbd_bilge_mid, pt(-y_bot, zk)],
        tangents=(bd.Vector(0.0, 0.0, -1.0), bd.Vector(0.0, 1.0, 0.0)),
    )
    flat_bottom = bd.Edge.make_line(pt(-y_bot, zk), pt(+y_bot, zk))
    port_bilge = bd.Edge.make_spline(
        [pt(+y_bot, zk), port_bilge_mid, pt(+y_bilge, z_bt)],
        tangents=(bd.Vector(0.0, 1.0, 0.0), bd.Vector(0.0, 0.0, 1.0)),
    )
    deck_line = bd.Edge.make_line(pt(+y_deck, zd), pt(-y_deck, zd))

    edges = side_edges(-1.0) + [stbd_bilge, flat_bottom, port_bilge] + side_edges(+1.0) + [deck_line]
    wire = bd.Wire(edges)
    face = bd.Face(wire)
    if face.normal_at().X < 0:
        face = -face
    return face


def _build_bulbous_bow() -> bd.Solid:
    """Sculpted hydrodynamic bulbous bow projecting forward to X = +70,000 mm."""
    z_center = 3_450.0
    curve_pts = [
        bd.Vector(59_500.0, 2_050.0, 0.0),
        bd.Vector(62_500.0, 2_200.0, 0.0),
        bd.Vector(65_500.0, 2_080.0, 0.0),
        bd.Vector(67_900.0, 1_720.0, 0.0),
        bd.Vector(69_300.0, 1_080.0, 0.0),
        bd.Vector(69_850.0, 460.0, 0.0),
        bd.Vector(70_000.0, 0.0, 0.0),
    ]
    spline = bd.Edge.make_spline(
        curve_pts,
        tangents=(bd.Vector(1.0, 0.12, 0.0), bd.Vector(0.0, -1.0, 0.0)),
    )
    back_line = bd.Edge.make_line(bd.Vector(59_500.0, 0.0, 0.0), bd.Vector(59_500.0, 2_050.0, 0.0))
    axis_line = bd.Edge.make_line(bd.Vector(70_000.0, 0.0, 0.0), bd.Vector(59_500.0, 0.0, 0.0))
    face = bd.Face(bd.Wire([back_line, spline, axis_line]))
    bulb = bd.revolve(face, axis=bd.Axis.X, revolution_arc=360.0)
    bulb = bd.Pos(0.0, 0.0, z_center) * bulb
    return bulb.solids()[0]


def _build_appendages() -> list[bd.Solid]:
    """Centerline stern skeg, cylindrical Azipod bossing seats, and port/stbd bilge keels."""
    parts: list[bd.Solid] = []

    # 1. Centerline aft skeg (streamlined directional stability fin)
    skeg_pts = [
        (-59_200.0, 4_800.0),
        (-59_200.0, 1_750.0),
        (-55_000.0, 1_450.0),
        (-42_000.0, 1_200.0),
        (-36_000.0, 3_600.0),
        (-36_000.0, 7_200.0),
        (-59_200.0, 7_200.0),
    ]
    skeg_face = bd.Face(bd.Wire.make_polygon([bd.Vector(x, 0.0, z) for x, z in skeg_pts]))
    skeg = bd.extrude(skeg_face, amount=400.0, both=True)
    parts.append(skeg)

    # 2. Twin clean cylindrical Azipod mounting bossings (flat seat at Z = AZIPOD_MOUNT_Z)
    for sign in (-1.0, 1.0):
        y_pod = sign * spec.AZIPOD_Y
        boss = (
            bd.Pos(spec.AZIPOD_X, y_pod, spec.AZIPOD_MOUNT_Z)
            * bd.Cylinder(
                radius=1_450.0,
                height=3_000.0,
                align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
            )
        )
        parts.append(boss)

    # 3. Port & Starboard bilge keels along parallel midbody
    bk_len = 52_000.0  # X = -24,000 to +28,000
    bk_x0 = -24_000.0
    for sign in (-1.0, 1.0):
        bk = bd.Box(
            bk_len,
            1_050.0,
            240.0,
            align=(bd.Align.MIN, bd.Align.CENTER, bd.Align.CENTER),
        )
        angle = -45.0 if sign > 0 else 45.0
        bk = bd.Pos(bk_x0, sign * 11_180.0, 800.0) * bd.Rot(angle, 0.0, 0.0) * bk
        parts.append(bk)

    return parts


def _build_hold_cavity(hold_spec: tuple[float, ...]) -> bd.Solid:
    """Authentic bulk-carrier octagonal hopper hold cavity (topside wing + 45-deg lower hopper)."""
    _num, xc, coam_l, coam_w, wall_hw, bot_hw, bot_z = hold_spec
    clear_l = coam_l - 2.0 * spec.COAMING_WALL
    clear_hw = (coam_w - 2.0 * spec.COAMING_WALL) / 2.0
    z_top_wing = 10_850.0
    z_bot_hopper = bot_z + (wall_hw - bot_hw)  # exact 45-deg lower hopper slope

    pts_yz = [
        (-clear_hw, spec.DECK_Z + 400.0),
        (-clear_hw, spec.DECK_Z - 350.0),
        (-wall_hw, z_top_wing),
        (-wall_hw, z_bot_hopper),
        (-bot_hw, bot_z),
        (bot_hw, bot_z),
        (wall_hw, z_bot_hopper),
        (wall_hw, z_top_wing),
        (clear_hw, spec.DECK_Z - 350.0),
        (clear_hw, spec.DECK_Z + 400.0),
    ]
    x0 = xc - clear_l / 2.0
    face = bd.Face(bd.Wire.make_polygon([bd.Vector(x0, y, z) for y, z in pts_yz]))
    if face.normal_at().X < 0:
        face = -face
    return bd.extrude(face, amount=clear_l)


def _build_corrugated_bulkhead_additions() -> list[bd.Solid]:
    """Welded accordion-corrugated watertight transverse bulkheads & stools inside each hold."""
    additions: list[bd.Solid] = []
    for _num, xc, coam_l, coam_w, _wall_hw, bot_hw, bot_z in spec.HOLDS:
        clear_l = coam_l - 2.0 * spec.COAMING_WALL
        clear_hw = (coam_w - 2.0 * spec.COAMING_WALL) / 2.0
        stool_h = 1_500.0
        stool_depth = 1_050.0
        rib_pitch = 1_450.0
        rib_depth = 340.0
        rib_w = 560.0
        span_hw = bot_hw - 350.0
        n_ribs = int((2.0 * span_hw) // rib_pitch)
        if n_ribs % 2 == 0:
            n_ribs -= 1
        y_start = -0.5 * (n_ribs - 1) * rib_pitch

        for end_sign in (-1.0, 1.0):
            # Embed 80 mm into end bulkhead so fuse is strictly watertight (zero coplanar seam)
            x_wall = xc + end_sign * (clear_l / 2.0 + 80.0)
            inward = -end_sign

            stool_pts = [
                (x_wall, bot_z - 80.0),
                (x_wall + inward * (stool_depth + 80.0), bot_z - 80.0),
                (x_wall + inward * (stool_depth + 80.0), bot_z),
                (x_wall + inward * 380.0, bot_z + stool_h),
                (x_wall, bot_z + stool_h),
            ]
            stool_face = bd.Face(
                bd.Wire.make_polygon([bd.Vector(x, -bot_hw + 120.0, z) for x, z in stool_pts])
            )
            if stool_face.normal_at().Y < 0:
                stool_face = -stool_face
            stool = bd.extrude(stool_face, amount=2.0 * (bot_hw - 120.0))
            additions.append(stool)

            z_rib0 = bot_z + stool_h - 80.0
            rib_h = 10_750.0 - z_rib0
            for i in range(n_ribs):
                yi = y_start + i * rib_pitch
                if abs(yi) + rib_w / 2.0 > clear_hw - 200.0:
                    continue
                x_c = x_wall + inward * ((rib_depth + 80.0) / 2.0)
                rib = bd.Pos(x_c, yi, z_rib0) * bd.Box(
                    rib_depth + 80.0,
                    rib_w,
                    rib_h,
                    align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
                )
                additions.append(rib)

    return additions


@memo
def _build_monolithic_hull() -> bd.Solid:
    """Build the entire welded steel hull as ONE single watertight, clean solid."""
    # 1. Exact parallel midbody extrusion (X = -32,000 .. +38,000)
    mid_face = _station_face(spec.X_MID_AFT, z_deck_override=spec.DECK_Z)
    midbody = bd.extrude(mid_face, amount=spec.X_MID_FWD - spec.X_MID_AFT)

    # 2. Smooth aft run loft (7 evenly spaced stations: -70,000 .. -32,000, flat deck Z=13,500)
    n_aft = 7
    aft_xs = [
        spec.X_STERN + (spec.X_MID_AFT - spec.X_STERN) * i / (n_aft - 1)
        for i in range(n_aft)
    ]
    aft_body = bd.loft([_station_face(x, z_deck_override=spec.DECK_Z) for x in aft_xs], ruled=False)

    # 3. Smooth forward main hull loft (+38,000 .. +52,500, flat main deck Z=13,500, convex entry)
    n_fmain = 5
    fmain_xs = [
        spec.X_MID_FWD + (spec.X_FCASTLE_AFT - spec.X_MID_FWD) * i / (n_fmain - 1)
        for i in range(n_fmain)
    ]
    fore_main = bd.loft(
        [_station_face(x, z_deck_override=spec.DECK_Z) for x in fmain_xs],
        ruled=False,
    )

    # 4. Raised forecastle bow loft (+52,500 .. +67,500 + stem cap at +68,000)
    #    Every station has deck sheer >= 16,750 -> flat recess at Z = 15,700 leaves full flared bulwark!
    n_fbow = 6
    fbow_xs = [
        spec.X_FCASTLE_AFT + (spec.X_BOW_STEM - spec.X_FCASTLE_AFT) * i / (n_fbow - 1)
        for i in range(n_fbow)
    ]
    fbow_faces = [_station_face(x) for x in fbow_xs]
    fbow_faces.append(_station_face(spec.X_BOW_STEM, scale_y=0.35).moved(bd.Location((550.0, 0.0, 0.0))))
    fore_bow = bd.loft(fbow_faces, ruled=False)

    # 5. Sweeping flared sheer transition wedge on sides between X=49,000 (Z=13,500) and X=52,500 (Z=16,750)
    #    (clean side-rail ramp connecting main deck sheer edge up to forecastle sheer edge!)
    #    Keep main deck completely clear inside Y = ±9,500!
    sheer_ramps = []
    for sign in (-1.0, 1.0):
        y0 = spec.hull_half_beam_at(49_200.0, spec.DECK_Z)
        y1 = spec.hull_half_beam_at(52_500.0, spec.FCASTLE_DECK_Z + 1_050.0)
        p_a = (49_200.0, sign * (y0 - 200.0), spec.DECK_Z - 150.0)
        p_b = (52_650.0, sign * (y1 - 200.0), spec.DECK_Z - 150.0)
        p_c = (52_650.0, sign * (y1 - 200.0), spec.FCASTLE_DECK_Z + 1_020.0)
        f_ramp = bd.Face(bd.Wire.make_polygon([bd.Vector(*p) for p in (p_a, p_b, p_c)]))
        if (f_ramp.normal_at().Y > 0) != (sign > 0):
            f_ramp = -f_ramp
        sheer_ramps.append(bd.extrude(f_ramp, amount=320.0, both=True))

    # 6. Bulbous bow & stern/bilge appendages
    bulb = _build_bulbous_bow()
    appendages = _build_appendages()

    # Fuse outer hull cleanly into ONE solid
    hull = midbody + aft_body + fore_main + fore_bow + bulb
    for app in appendages + sheer_ramps:
        hull = hull + app

    # 7. Carve flat forecastle deck terrace inside flared bow bulwark (X >= 52,500, Z = 15,700)
    fc_xs = (52_500.0, 55_500.0, 58_500.0, 61_500.0, 64_200.0, 66_000.0)
    fc_pts = []
    for xi in fc_xs:
        hw = max(400.0, spec.hull_section_params(xi)["half_beam_deck"] - 460.0)
        fc_pts.append((xi, -hw))
    fc_pts.append((66_900.0, 0.0))
    for xi in reversed(fc_xs):
        hw = max(400.0, spec.hull_section_params(xi)["half_beam_deck"] - 460.0)
        fc_pts.append((xi, hw))
    # Open aft edge cleanly across X = 52,500 step (leaving 350 mm forecastle coaming lip? No, clean flat flush!)
    fc_pts_full = [(52_350.0, fc_pts[0][1])] + fc_pts + [(52_350.0, fc_pts[-1][1])]
    fc_face = bd.Face(
        bd.Wire.make_polygon([bd.Vector(x, y, spec.FCASTLE_DECK_Z) for x, y in fc_pts_full])
    )
    if fc_face.normal_at().Z < 0:
        fc_face = -fc_face
    fc_recess = bd.extrude(fc_face, amount=3_500.0)

    # 8. Carve the 4 dry-bulk cargo hold cavities (with authentic sloped hoppers)
    hold_cuts = [_build_hold_cavity(h) for h in spec.HOLDS]

    # 9. Carve recessed Swappable Megawatt Battery Bay well
    batt_well_l = (spec.BATT_BAY_X1 - 300.0) - (spec.BATT_BAY_X0 + 300.0)
    batt_well_xc = (spec.BATT_BAY_X0 + spec.BATT_BAY_X1) / 2.0
    batt_well_w = 2.0 * (spec.BATT_BAY_HALF_W - 300.0)
    batt_well = bd.Pos(batt_well_xc, 0.0, spec.BATT_BAY_FLOOR_Z) * bd.Box(
        batt_well_l,
        batt_well_w,
        spec.DECK_Z - spec.BATT_BAY_FLOOR_Z + 500.0,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )

    # 10. Carve twin transverse electric bow thruster tunnels
    bt_cuts = [
        bd.Pos(bx, 0.0, spec.BOW_THRUSTER_Z)
        * bd.Rot(90.0, 0.0, 0.0)
        * bd.Cylinder(radius=spec.BOW_THRUSTER_R, height=26_000.0)
        for bx in spec.BOW_THRUSTER_XS
    ]

    hull = hull - ([fc_recess] + hold_cuts + [batt_well] + bt_cuts)

    # 11. Fuse welded corrugated watertight transverse bulkheads & stools into monolithic hull
    bh_adds = _build_corrugated_bulkhead_additions()
    hull = hull + bh_adds

    solids = hull.solids()
    assert len(solids) == 1, f"Expected 1 monolithic hull solid, got {len(solids)}"
    return solids[0]


def _paint_hull_zones(hull_solid: bd.Solid) -> None:
    """Apply crisp marine paint zones directly onto faces of the single monolithic hull solid."""
    mat_antifoul = _marine_steel(spec.COLOR_ANTIFOUL, roughness=0.58)
    mat_boottop = _marine_steel(spec.COLOR_BOOTTOP, roughness=0.36)
    mat_navy = _marine_steel(spec.COLOR_HULL_NAVY, roughness=0.40)
    mat_ev_cyan = _marine_steel(spec.COLOR_EV_CYAN, roughness=0.28)
    mat_deck = _marine_steel(spec.COLOR_DECK, roughness=0.68)
    mat_hold = _marine_steel(spec.COLOR_HOLD_INTERIOR, roughness=0.52)

    # Default base material = deep marine navy
    hull_solid.material = mat_navy

    antifoul_faces = []
    boottop_faces = []
    ev_cyan_faces = []
    deck_faces = []
    hold_faces = []

    for face in hull_solid.faces():
        bb = face.bounding_box()
        c = face.center()
        n = face.normal_at()
        z_mid = 0.5 * (bb.min.Z + bb.max.Z)

        # 1. Flat main weather deck (Z ≈ 13,500) & flat forecastle deck (Z ≈ 15,700)
        if n.Z > 0.92 and (abs(c.Z - spec.DECK_Z) < 60.0 or abs(c.Z - spec.FCASTLE_DECK_Z) < 60.0):
            deck_faces.append(face)
            continue

        # 2. Cargo hold interior faces & corrugated bulkheads (strictly inside hold X/Y/Z bounds)
        in_hold = False
        for _num, xc, coam_l, _coam_w, wall_hw, _bot_hw, bot_z in spec.HOLDS:
            half_l = (coam_l - 2.0 * spec.COAMING_WALL) / 2.0 + 120.0
            if (
                bb.min.X >= xc - half_l
                and bb.max.X <= xc + half_l
                and abs(bb.min.Y) <= wall_hw + 120.0
                and abs(bb.max.Y) <= wall_hw + 120.0
                and bb.min.Z >= bot_z - 120.0
                and bb.max.Z <= spec.DECK_Z + 30.0
            ):
                in_hold = True
                break
        # Recessed swappable battery bay well interior walls & floor
        in_batt_well = (
            bb.min.X >= spec.BATT_BAY_X0 + 200.0
            and bb.max.X <= spec.BATT_BAY_X1 - 200.0
            and abs(bb.min.Y) <= spec.BATT_BAY_HALF_W - 200.0
            and abs(bb.max.Y) <= spec.BATT_BAY_HALF_W - 200.0
            and bb.min.Z >= spec.BATT_BAY_FLOOR_Z - 80.0
            and bb.max.Z <= spec.DECK_Z + 30.0
        )
        if in_hold or in_batt_well:
            hold_faces.append(face)
            continue

        # 3. Outer hull horizontal paint bands (cleanly separated by 24 mm welded strake edges!)
        if bb.max.Z <= spec.BOOTTOP_Z0 + 30.0:
            antifoul_faces.append(face)
        elif bb.min.Z >= spec.BOOTTOP_Z0 - 30.0 and bb.max.Z <= spec.BOOTTOP_Z1 + 30.0:
            boottop_faces.append(face)
        elif bb.min.Z >= spec.EV_STRIPE_Z0 - 30.0 and bb.max.Z <= spec.EV_STRIPE_Z1 + 30.0:
            ev_cyan_faces.append(face)
        elif z_mid < spec.BOOTTOP_Z0 and bb.max.Z < spec.BOOTTOP_Z1:
            antifoul_faces.append(face)

    if antifoul_faces:
        paint(hull_solid, antifoul_faces, mat_antifoul)
    if boottop_faces:
        paint(hull_solid, boottop_faces, mat_boottop)
    if ev_cyan_faces:
        paint(hull_solid, ev_cyan_faces, mat_ev_cyan)
    if deck_faces:
        paint(hull_solid, deck_faces, mat_deck)
    if hold_faces:
        paint(hull_solid, hold_faces, mat_hold)


@model
def hull() -> bd.Solid:
    """Complete EV-140 Bulker monolithic hull with painted marine zones & hopper holds."""
    hull_solid = _build_monolithic_hull()
    hull_solid.label = "hull_structure"
    _paint_hull_zones(hull_solid)

    bb = hull_solid.bounding_box()
    assert 139_500.0 <= bb.size.X <= 140_500.0, f"Unexpected LOA: {bb.size.X}"
    assert 23_800.0 <= bb.size.Y <= 25_600.0, f"Unexpected beam: {bb.size.Y}"
    return hull_solid


if __name__ == "__main__":
    hull()
