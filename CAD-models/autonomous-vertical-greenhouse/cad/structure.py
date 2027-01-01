"""Structural steel/aluminum frame, hybrid pressurized ETFE roof, diffused glass walls,
semi-transparent agrivoltaic PV louvers, zone partitions, HVAC ducts, and gantry rails.
"""

import math
import build123d as bd
from bd_materials import glass, metals, plastics
from cad import model
from cad.build123d import materials as cad_mat

import spec


def _box_between(x0, x1, y0, y1, z0, z1):
    """Create an axis-aligned Box spanning [x0, x1] x [y0, y1] x [z0, z1]."""
    dx = x1 - x0
    dy = y1 - y0
    dz = z1 - z0
    return bd.Pos((x0 + x1) / 2.0, (y0 + y1) / 2.0, (z0 + z1) / 2.0) * bd.Box(dx, dy, dz)


def _sloped_beam_y(x_center, width_x, y0, z0, y1, z1, thickness):
    """Create a rectangular beam/panel running in YZ from (y0, z0) to (y1, z1)."""
    dy = y1 - y0
    dz = z1 - z0
    length = math.hypot(dy, dz)
    angle_deg = math.degrees(math.atan2(dz, dy))
    ym = (y0 + y1) / 2.0
    zm = (z0 + z1) / 2.0
    return (
        bd.Pos(x_center, ym, zm)
        * bd.Rot(angle_deg, 0, 0)
        * bd.Box(width_x, length, thickness)
    )


def _make_glass_mat(color, transmission=0.88, opacity=0.28):
    mat = glass.soda_lime()
    mat.pbr = mat.pbr.override(
        transmission=transmission,
        opacity=opacity,
        roughness=0.08,
        ior=1.52,
    )
    return mat


def _make_etfe_mat():
    mat = plastics.pc()
    mat.pbr = mat.pbr.override(
        transmission=0.92,
        opacity=0.22,
        roughness=0.14,
        ior=1.40,
    )
    return mat


def build_floor_and_tracks():
    """Cleanroom concrete foundation slab, epoxy surface, and aisle lift guide tracks."""
    parts = []
    # Main foundation slab below Z=0
    slab = _box_between(
        -spec.HALF_X - spec.SLAB_OVERHANG,
        spec.HALF_X + spec.SLAB_OVERHANG,
        -spec.HALF_Y - spec.SLAB_OVERHANG,
        spec.HALF_Y + spec.SLAB_OVERHANG,
        -spec.SLAB_THICKNESS,
        -10.0,
    )
    spec.apply_look(slab, "foundation_slab", spec.COL_CONCRETE)
    parts.append(slab)

    # Interior cleanroom epoxy deck (-10 to 0 mm)
    deck = _box_between(
        -spec.HALF_X, spec.HALF_X, -spec.HALF_Y, spec.HALF_Y, -10.0, 0.0
    )
    spec.apply_look(deck, "cleanroom_floor_deck", spec.COL_EPOXY_FLOOR)
    parts.append(deck)

    # Floor-mounted stainless guide tracks for SkyLift-V5 along all 4 aisles
    steel_mat = cad_mat.brushed()
    for idx, ay in enumerate(spec.Y_AISLES, start=1):
        for side_name, dy in (("s", -spec.LIFT_TRACK_HALF_GAUGE), ("n", spec.LIFT_TRACK_HALF_GAUGE)):
            rail = _box_between(
                -9200.0, 14500.0,
                ay + dy - 22.0, ay + dy + 22.0,
                0.0, spec.LIFT_TRACK_HEIGHT,
            )
            spec.apply_look(rail, f"aisle_{idx}_floor_track_{side_name}", spec.COL_STAINLESS, steel_mat)
            parts.append(rail)

    return bd.Compound(children=parts, label="floor_and_tracks")


def build_primary_frame(cutaway=False):
    """Twin-span steel/aluminum structural frame, rafters, purlins, and overhead gantry rails."""
    parts = []
    frame_mat = cad_mat.powder_coat("RAL7016", finish="satin")
    alum_mat = cad_mat.anodized("silver")
    col_half = spec.PERIM_COL_SIZE / 2.0
    v_half = spec.VALLEY_COL_SIZE / 2.0

    # Perimeter columns (North & South walls)
    for idx, cx in enumerate(spec.COLUMN_XS):
        for side, cy in (("north", spec.HALF_Y - col_half), ("south", -spec.HALF_Y + col_half)):
            if cutaway and side == "south" and cx > -9400.0:
                # Keep Zone 0 south structural anchors, open Zones A/B/C for cutaway view
                continue
            col = _box_between(
                cx - col_half, cx + col_half,
                cy - col_half, cy + col_half,
                0.0, spec.EAVE_HEIGHT_Z,
            )
            spec.apply_look(col, f"col_{side}_{idx}", spec.COL_STEEL_DARK, frame_mat)
            parts.append(col)

        # Central valley column at Y=0 only on end walls and zone partitions (keeps rows tidy)
        if cx in (-15000.0, -9500.0, -1500.0, 6500.0, 15000.0):
            vcol = _box_between(
                cx - v_half, cx + v_half,
                -v_half, v_half,
                0.0, spec.EAVE_HEIGHT_Z,
            )
            spec.apply_look(vcol, f"col_valley_{idx}", spec.COL_STEEL_DARK, frame_mat)
            parts.append(vcol)

    # Eave beams & central valley gutter beam along X
    eave_ys = [spec.HALF_Y - col_half, 0.0]
    if not cutaway:
        eave_ys.append(-spec.HALF_Y + col_half)
    for name, ey in zip(("north_eave", "center_valley", "south_eave"), eave_ys):
        beam = _box_between(
            -spec.HALF_X, spec.HALF_X,
            ey - 100.0, ey + 100.0,
            spec.EAVE_HEIGHT_Z, spec.EAVE_HEIGHT_Z + 180.0,
        )
        spec.apply_look(beam, f"beam_{name}", spec.COL_STEEL_DARK, frame_mat)
        parts.append(beam)

    # Twin-span roof trusses at each column X station
    # Span 1 (South): Y in [-10000, 0], ridge at Y = -5000, Z = 8000
    # Span 2 (North): Y in [0, +10000], ridge at Y = +5000, Z = 8000
    for idx, cx in enumerate(spec.COLUMN_XS):
        # Horizontal tie-beams at Z=6040..6200 (split cleanly around valley column at Y=0)
        tie_n = _box_between(
            cx - 65.0, cx + 65.0,
            100.0, spec.HALF_Y - 220.0,
            spec.EAVE_HEIGHT_Z - spec.TIE_BEAM_H, spec.EAVE_HEIGHT_Z,
        )
        spec.apply_look(tie_n, f"truss_tie_n_{idx}", spec.COL_ALUM_FRAME, alum_mat)
        parts.append(tie_n)

        if not cutaway or cx <= -9500.0:
            tie_s = _box_between(
                cx - 65.0, cx + 65.0,
                -spec.HALF_Y + 220.0, -100.0,
                spec.EAVE_HEIGHT_Z - spec.TIE_BEAM_H, spec.EAVE_HEIGHT_Z,
            )
            spec.apply_look(tie_s, f"truss_tie_s_{idx}", spec.COL_ALUM_FRAME, alum_mat)
            parts.append(tie_s)

        spans = [(0.0, 5000.0, 10000.0, "n")]
        if not cutaway or cx <= -9500.0:
            spans.append((-10000.0, -5000.0, 0.0, "s"))

        for y_l, y_r, y_hi, tag in spans:
            rafter_a = _sloped_beam_y(
                cx, spec.RAFTER_W,
                y_l + 260.0, spec.EAVE_HEIGHT_Z + 290.0,
                y_r - 150.0, spec.RIDGE_HEIGHT_Z - 130.0,
                spec.RAFTER_H,
            )
            rafter_b = _sloped_beam_y(
                cx, spec.RAFTER_W,
                y_r + 150.0, spec.RIDGE_HEIGHT_Z - 130.0,
                y_hi - 260.0, spec.EAVE_HEIGHT_Z + 290.0,
                spec.RAFTER_H,
            )
            # King post connecting tie beam to ridge
            king = _box_between(
                cx - 50.0, cx + 50.0,
                y_r - 50.0, y_r + 50.0,
                spec.EAVE_HEIGHT_Z + 2.0, spec.RIDGE_HEIGHT_Z - 55.0,
            )
            spec.apply_look(rafter_a, f"rafter_{tag}a_{idx}", spec.COL_STEEL_DARK, frame_mat)
            spec.apply_look(rafter_b, f"rafter_{tag}b_{idx}", spec.COL_STEEL_DARK, frame_mat)
            spec.apply_look(king, f"kingpost_{tag}_{idx}", spec.COL_ALUM_FRAME, alum_mat)
            parts.extend([rafter_a, rafter_b, king])

    # Ridge beams running along X
    ridge_configs = [(5000.0, -spec.HALF_X, spec.HALF_X, "north")]
    if cutaway:
        ridge_configs.append((-5000.0, -spec.HALF_X, -9400.0, "south_z0"))
    else:
        ridge_configs.append((-5000.0, -spec.HALF_X, spec.HALF_X, "south"))

    for ry, x0, x1, tag in ridge_configs:
        ridge = _box_between(x0, x1, ry - 90.0, ry + 90.0, spec.RIDGE_HEIGHT_Z - 40.0, spec.RIDGE_HEIGHT_Z + 140.0)
        spec.apply_look(ridge, f"ridge_beam_{tag}", spec.COL_STEEL_DARK, frame_mat)
        parts.append(ridge)

    # Overhead gantry & SkyLift stabilizer rails running along all 4 aisles (Z=5840..5940)
    for idx, ay in enumerate(spec.Y_AISLES, start=1):
        # Twin I-track beams at Y = ay +- 220 mm
        for side, dy in (("l", -220.0), ("r", 220.0)):
            rail = _box_between(
                -9400.0, 14800.0,
                ay + dy - 35.0, ay + dy + 35.0,
                spec.OVERHEAD_RAIL_Z, spec.OVERHEAD_RAIL_Z + 90.0,
            )
            spec.apply_look(rail, f"overhead_rail_{idx}_{side}", spec.COL_ALUM_LIGHT, alum_mat)
            parts.append(rail)

    return bd.Compound(children=parts, label="primary_structure")


def build_envelope_glazing(cutaway=False):
    """Low-iron diffused glass curtain walls, translucent ETFE roof cushions, and PV louvers."""
    parts = []
    glass_mat = _make_glass_mat(spec.COL_GLASS)
    etfe_mat = _make_etfe_mat()
    pv_mat = cad_mat.anodized("blue")
    wall_t = 30.0
    gap = 135.0  # Keep clear air gap outside column outer faces (+-100 mm) so zero clash or mottling

    # North wall glazing (always present)
    north_glass = _box_between(
        -spec.HALF_X, spec.HALF_X,
        spec.HALF_Y + gap, spec.HALF_Y + gap + wall_t,
        50.0, spec.EAVE_HEIGHT_Z - 20.0,
    )
    spec.apply_look(north_glass, "north_glass_wall", spec.COL_GLASS, glass_mat)
    parts.append(north_glass)

    # West wall glazing (Zone 0 exterior — always present)
    west_glass = _box_between(
        -spec.HALF_X - gap - wall_t, -spec.HALF_X - gap,
        -spec.HALF_Y, spec.HALF_Y,
        50.0, spec.EAVE_HEIGHT_Z - 20.0,
    )
    spec.apply_look(west_glass, "west_glass_wall", spec.COL_GLASS, glass_mat)
    parts.append(west_glass)

    # South wall & East wall (present in full mode; only Zone 0 south stub in cutaway)
    if not cutaway:
        south_glass = _box_between(
            -spec.HALF_X, spec.HALF_X,
            -spec.HALF_Y - gap - wall_t, -spec.HALF_Y - gap,
            50.0, spec.EAVE_HEIGHT_Z - 20.0,
        )
        east_glass = _box_between(
            spec.HALF_X + gap, spec.HALF_X + gap + wall_t,
            -spec.HALF_Y, spec.HALF_Y,
            50.0, spec.EAVE_HEIGHT_Z - 20.0,
        )
        spec.apply_look(south_glass, "south_glass_wall", spec.COL_GLASS, glass_mat)
        spec.apply_look(east_glass, "east_glass_wall", spec.COL_GLASS, glass_mat)
        parts.extend([south_glass, east_glass])
    else:
        south_z0_glass = _box_between(
            -spec.HALF_X, spec.X_Z0_END,
            -spec.HALF_Y - gap - wall_t, -spec.HALF_Y - gap,
            50.0, spec.EAVE_HEIGHT_Z - 20.0,
        )
        spec.apply_look(south_z0_glass, "south_z0_glass_wall", spec.COL_GLASS, glass_mat)
        parts.append(south_z0_glass)

    # Translucent triple-layer pressurized ETFE roof cushions (per bay between COLUMN_XS)
    bay_pairs = list(zip(spec.COLUMN_XS[:-1], spec.COLUMN_XS[1:]))
    for b_idx, (x0, x1) in enumerate(bay_pairs):
        xc = (x0 + x1) / 2.0
        bw = (x1 - x0) - 240.0

        # North span ETFE (always shown)
        n_s = _sloped_beam_y(xc, bw, 180.0, spec.EAVE_HEIGHT_Z + 320.0, 4880.0, spec.RIDGE_HEIGHT_Z + 120.0, 45.0)
        n_n = _sloped_beam_y(xc, bw, 5120.0, spec.RIDGE_HEIGHT_Z + 120.0, 9820.0, spec.EAVE_HEIGHT_Z + 320.0, 45.0)
        spec.apply_look(n_s, f"etfe_north_s_{b_idx}", spec.COL_ETFE, etfe_mat)
        spec.apply_look(n_n, f"etfe_north_n_{b_idx}", spec.COL_ETFE, etfe_mat)
        parts.extend([n_s, n_n])

        # Agrivoltaic bifacial PV louver strip on south-facing north-bay slope
        if b_idx % 2 == 0:
            pv = _sloped_beam_y(
                xc, bw * 0.72,
                1000.0, spec.EAVE_HEIGHT_Z + 680.0,
                3900.0, spec.RIDGE_HEIGHT_Z - 140.0,
                32.0,
            )
            spec.apply_look(pv, f"agrivoltaic_pv_n_{b_idx}", spec.COL_PV_SOLAR, pv_mat)
            parts.append(pv)

        # South span ETFE (full mode, or Zone 0 bay only in cutaway)
        if not cutaway or x1 <= spec.X_Z0_END + 10.0:
            s_s = _sloped_beam_y(xc, bw, -9820.0, spec.EAVE_HEIGHT_Z + 320.0, -5120.0, spec.RIDGE_HEIGHT_Z + 120.0, 45.0)
            s_n = _sloped_beam_y(xc, bw, -4880.0, spec.RIDGE_HEIGHT_Z + 120.0, -180.0, spec.EAVE_HEIGHT_Z + 320.0, 45.0)
            spec.apply_look(s_s, f"etfe_south_s_{b_idx}", spec.COL_ETFE, etfe_mat)
            spec.apply_look(s_n, f"etfe_south_n_{b_idx}", spec.COL_ETFE, etfe_mat)
            parts.extend([s_s, s_n])

            if b_idx % 2 == 1:
                pvs = _sloped_beam_y(
                    xc, bw * 0.72,
                    -9000.0, spec.EAVE_HEIGHT_Z + 680.0,
                    -6100.0, spec.RIDGE_HEIGHT_Z - 140.0,
                    32.0,
                )
                spec.apply_look(pvs, f"agrivoltaic_pv_s_{b_idx}", spec.COL_PV_SOLAR, pv_mat)
                parts.append(pvs)

    return bd.Compound(children=parts, label="envelope_glazing")


def build_zone_partitions_and_hvac():
    """Microclimate polycarbonate zone partitions with 4 robot air-curtain portals + HVAC ducts."""
    parts = []
    part_mat = _make_glass_mat(spec.COL_PARTITION, transmission=0.82, opacity=0.22)
    frame_mat = cad_mat.anodized("silver")
    duct_mat = cad_mat.brushed()

    # Build partition walls at X = -9500, -1500, +6500 with clear portals at all 4 aisles
    half_portal = spec.PORTAL_OPENING_WIDTH / 2.0
    # Solid segments along Y between portals (avoiding valley col at Y=0 and perimeter cols)
    y_segments = [
        (-9750.0, spec.Y_AISLES[0] - half_portal),
        (spec.Y_AISLES[0] + half_portal, spec.Y_AISLES[1] - half_portal),
        (spec.Y_AISLES[1] + half_portal, -120.0),
        (120.0, spec.Y_AISLES[2] - half_portal),
        (spec.Y_AISLES[2] + half_portal, spec.Y_AISLES[3] - half_portal),
        (spec.Y_AISLES[3] + half_portal, 8820.0),
    ]

    for p_idx, px in enumerate(spec.PARTITION_XS):
        # Vertical polycarbonate wall segments between aisles
        for s_idx, (y0, y1) in enumerate(y_segments):
            panel = _box_between(px - 18.0, px + 18.0, y0, y1, 0.0, 5800.0)
            spec.apply_look(panel, f"partition_{p_idx}_seg_{s_idx}", spec.COL_PARTITION, part_mat)
            parts.append(panel)

        # Lower wall fill beneath North HVAC trunk (Y = 8820..9750, Z = 0..4880)
        plenum_panel = _box_between(px - 18.0, px + 18.0, 8825.0, 9750.0, 0.0, 4880.0)
        spec.apply_look(plenum_panel, f"partition_{p_idx}_plenum_fill", spec.COL_PARTITION, part_mat)
        parts.append(plenum_panel)

        # Header lintel above each robot portal (Z = 4985..5800) with air-curtain housing below it
        for a_idx, ay in enumerate(spec.Y_AISLES):
            lintel = _box_between(
                px - 35.0, px + 35.0,
                ay - half_portal, ay + half_portal,
                spec.PORTAL_OPENING_HEIGHT + 185.0, 5800.0,
            )
            spec.apply_look(lintel, f"portal_header_{p_idx}_{a_idx}", spec.COL_ALUM_FRAME, frame_mat)
            parts.append(lintel)

            # Air-curtain blower bar cleanly beneath lintel (Z = 4800..4980)
            blower = _box_between(
                px - 90.0, px + 90.0,
                ay - half_portal + 40.0, ay + half_portal - 40.0,
                spec.PORTAL_OPENING_HEIGHT, spec.PORTAL_OPENING_HEIGHT + 180.0,
            )
            spec.apply_look(blower, f"air_curtain_{p_idx}_{a_idx}", spec.COL_STEEL_DARK)
            parts.append(blower)

    # North perimeter HVAC supply trunk duct & CO2 distribution header (Y = +9200, Z = 5250)
    hvac_trunk = (
        bd.Pos(0.0, 9200.0, 5250.0)
        * bd.Rot(0, 90, 0)
        * bd.Cylinder(radius=320.0, height=29200.0)
    )
    spec.apply_look(hvac_trunk, "hvac_north_supply_trunk", spec.COL_STAINLESS, duct_mat)
    parts.append(hvac_trunk)

    # 3 External HVAC heat-pump / desiccant dehumidification units mounted cleanly along North exterior wall
    for u_idx, ux in enumerate((-5500.0, 2500.0, 10500.0), start=1):
        ahu = _box_between(ux - 1100.0, ux + 1100.0, 10200.0, 11400.0, 0.0, 2100.0)
        spec.apply_look(ahu, f"hvac_desiccant_ahu_{u_idx}", spec.COL_ALUM_LIGHT, frame_mat)
        parts.append(ahu)

    return bd.Compound(children=parts, label="partitions_and_hvac")


@model
def greenhouse_structure_full():
    return bd.Compound(
        children=[
            build_floor_and_tracks(),
            build_primary_frame(cutaway=False),
            build_envelope_glazing(cutaway=False),
            build_zone_partitions_and_hvac(),
        ],
        label="greenhouse_structure_full",
    )


@model
def greenhouse_structure_cutaway():
    return bd.Compound(
        children=[
            build_floor_and_tracks(),
            build_primary_frame(cutaway=True),
            build_envelope_glazing(cutaway=True),
            build_zone_partitions_and_hvac(),
        ],
        label="greenhouse_structure_cutaway",
    )


if __name__ == "__main__":
    greenhouse_structure_cutaway()
