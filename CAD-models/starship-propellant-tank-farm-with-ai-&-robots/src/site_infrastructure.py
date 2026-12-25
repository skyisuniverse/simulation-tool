"""Site civil foundation, blast-separation concrete wall, cryogenic containment berms,
multi-tier cryogenic pipe rack, and OLM Quick-Disconnect transfer bridge.

Models (1:1 scale, mm, +Z up, concrete pad top at Z = 0):
- site_pad_and_berms: 104 m x 72 m pad, central blast wall, LOX/LCH4 containment basins
- cryo_pipe_rack_and_olm_bridge: North cryogenic collector rack, OLM QD trunks & humanoid catwalk
"""

import build123d as bd
from bd_materials import metals, plastics
from cad import model
from cad.build123d import materials

from constants import (
    BERM_HEIGHT,
    BERM_THICK,
    BLAST_WALL_HEIGHT,
    BLAST_WALL_LENGTH_Y,
    BLAST_WALL_THICK_BASE,
    BLAST_WALL_THICK_TOP,
    COLORS,
    LCH4_BERM_BOUNDS,
    LOX_BERM_BOUNDS,
    OLM_CATWALK_Z,
    OLM_LCH4_TRUNK_X,
    OLM_LOX_TRUNK_X,
    PIPE_RACK_Y,
    PIPE_RACK_Z,
    SITE_LENGTH_X,
    SITE_WIDTH_Y,
    SLAB_THICKNESS,
)


def _concrete_mat(hex_color: str):
    mat = plastics.phenolic()
    mat.pbr = mat.pbr.override(roughness=0.88, metalness=0.0)
    return mat, hex_color


def _dike_perimeter(bounds: tuple, label: str) -> bd.Solid:
    xmin, xmax, ymin, ymax = bounds
    cx = 0.5 * (xmin + xmax)
    cy = 0.5 * (ymin + ymax)
    lx = xmax - xmin
    ly = ymax - ymin
    outer = bd.Pos(cx, cy, 0.0) * bd.Box(
        lx,
        ly,
        BERM_HEIGHT,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    inner = bd.Pos(cx, cy, 0.0) * bd.Box(
        lx - 2.0 * BERM_THICK,
        ly - 2.0 * BERM_THICK,
        BERM_HEIGHT + 20.0,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    dike = outer - inner
    dike.label = label
    dike.material, dike.color = _concrete_mat(COLORS["concrete_berm"])
    return dike


def _build_site_pad_and_berms() -> bd.Compound:
    """104 m x 72 m pad, central blast-separation wall, LOX/LCH4 spill berms & safety curbing."""
    # 1. Main reinforced concrete pad (Z = -1200 .. 0, top surface strictly Z = 0)
    slab = bd.Pos(0.0, 0.0, -SLAB_THICKNESS) * bd.Box(
        SITE_LENGTH_X,
        SITE_WIDTH_Y,
        SLAB_THICKNESS,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    slab.label = "tank_farm_concrete_pad"
    slab.material, slab.color = _concrete_mat(COLORS["concrete_pad"])

    # 2. Central blast-separation reinforced concrete wall (X = 0, Y in [-22000, +22000], Z = 0..9000)
    # Tapered wall profile in Plane.XZ extruded along Y + concrete blast buttress ribs every 5.5 m
    hb = BLAST_WALL_THICK_BASE / 2.0
    ht = BLAST_WALL_THICK_TOP / 2.0
    with bd.BuildPart() as wall_bp:
        with bd.BuildSketch(bd.Plane.XZ):
            bd.Polygon(
                (-hb, 0.0),
                (hb, 0.0),
                (ht, BLAST_WALL_HEIGHT),
                (-ht, BLAST_WALL_HEIGHT),
            )
        bd.extrude(amount=BLAST_WALL_LENGTH_Y / 2.0, both=True)
    buttresses = []
    for by in (-19_250.0, -13_750.0, -8_250.0, -2_750.0, 2_750.0, 8_250.0, 13_750.0, 19_250.0):
        buttresses.append(
            bd.Pos(0.0, by, 0.0)
            * bd.Box(
                2_800.0,
                560.0,
                6_400.0,
                align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
            )
        )
    blast_wall = wall_bp.part + buttresses
    blast_wall.label = "central_blast_wall"
    blast_wall.material, blast_wall.color = _concrete_mat(COLORS["concrete_berm"])

    # Safety yellow aviation/warning cap strip along top of blast wall (Z = 9002 .. 9180)
    wall_cap = bd.Pos(0.0, 0.0, BLAST_WALL_HEIGHT + 2.0) * bd.Box(
        BLAST_WALL_THICK_TOP,
        BLAST_WALL_LENGTH_Y,
        180.0,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    wall_cap.label = "blast_wall_warning_cap"
    wall_cap.material = materials.powder_coat(COLORS["safety_yellow"], finish="satin")

    # 3. LOX & LCH4 Cryogenic Spill Containment Basin Berms (Z = 0 .. 1400)
    lox_berm = _dike_perimeter(LOX_BERM_BOUNDS, "lox_containment_berm")
    lch4_berm = _dike_perimeter(LCH4_BERM_BOUNDS, "lch4_containment_berm")

    # 4. Perimeter Concrete Security Curbing along outer site border (clear of masts at +-49.5k, +-33k)
    curb_s = bd.Pos(0.0, -SITE_WIDTH_Y / 2.0 + 250.0, 0.0) * bd.Box(
        SITE_LENGTH_X - 8_000.0,
        500.0,
        350.0,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    curb_n_w = bd.Pos(-29_000.0, SITE_WIDTH_Y / 2.0 - 250.0, 0.0) * bd.Box(
        34_000.0,
        500.0,
        350.0,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    curb_n_e = bd.Pos(29_000.0, SITE_WIDTH_Y / 2.0 - 250.0, 0.0) * bd.Box(
        34_000.0,
        500.0,
        350.0,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    curbs = bd.Compound(children=[curb_s, curb_n_w, curb_n_e], label="site_perimeter_curbs")
    curb_s.label, curb_n_w.label, curb_n_e.label = "curb_south", "curb_north_west", "curb_north_east"
    for c in (curb_s, curb_n_w, curb_n_e):
        c.material = materials.powder_coat(COLORS["safety_yellow"], finish="satin")

    return bd.Compound(
        children=[slab, blast_wall, wall_cap, lox_berm, lch4_berm, curbs],
        label="site_pad_and_berms",
    )


def _build_cryo_pipe_rack_and_olm_bridge() -> bd.Compound:
    """North multi-tier cryogenic pipe rack, OLM QD trunk lines & elevated humanoid catwalk."""
    parts = []

    # 1. Steel H-Frame Pipe Rack Bents along Y = PIPE_RACK_Y (25,500) supporting Z = 4,515 crossbeams
    bents = []
    beam_z = PIPE_RACK_Z - 570.0  # 4230 .. 4510 (clean 10 mm saddle margin below R=280 pipe bottom 4520)
    for bx in (-38_000.0, -31_000.0, -24_000.0, -17_000.0, -10_000.0, 10_000.0, 17_000.0, 24_000.0, 31_000.0, 38_000.0):
        col_s = bd.Pos(bx, PIPE_RACK_Y - 1_100.0, 0.0) * bd.Box(
            280.0,
            280.0,
            beam_z + 280.0,
            align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
        )
        col_n = bd.Pos(bx, PIPE_RACK_Y + 1_100.0, 0.0) * bd.Box(
            280.0,
            280.0,
            beam_z + 280.0,
            align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
        )
        beam_top = bd.Pos(bx, PIPE_RACK_Y, beam_z) * bd.Box(
            260.0,
            2_600.0,
            280.0,
            align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
        )
        beam_mid = bd.Pos(bx, PIPE_RACK_Y, 3_600.0) * bd.Box(
            220.0,
            2_480.0,
            220.0,
            align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
        )
        bents.extend([col_s, col_n, beam_top, beam_mid])

    # OLM Northbound Trunk Bridge Support Portals at Y = 29,500 and Y = 33,800 spanning X in [-8000, +8000]
    for py in (29_500.0, 33_800.0):
        for cx in (-7_600.0, -1_560.0, 1_560.0, 7_600.0):
            bents.append(
                bd.Pos(cx, py, 0.0)
                * bd.Box(
                    320.0,
                    320.0,
                    beam_z + 280.0 if abs(cx) > 2_000.0 else OLM_CATWALK_Z,
                    align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
                )
            )
        # Cross girders supporting LOX trunk (-6500) & LCH4 trunk (+6500), clear of catwalk X in [-1300, +1300]
        bents.append(
            bd.Pos(-4_650.0, py, beam_z)
            * bd.Box(
                6_220.0,
                320.0,
                280.0,
                align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
            )
        )
        bents.append(
            bd.Pos(4_650.0, py, beam_z)
            * bd.Box(
                6_220.0,
                320.0,
                280.0,
                align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
            )
        )
        # Under-catwalk crossbeam at Z = 3920..4200
        bents.append(
            bd.Pos(0.0, py, OLM_CATWALK_Z - 280.0)
            * bd.Box(
                3_440.0,
                300.0,
                280.0,
                align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
            )
        )

    # Catwalk south portal at Y = 23,600 (clear of central blast wall Y = +22,000!)
    for cx in (-1_560.0, 1_560.0):
        bents.append(
            bd.Pos(cx, 23_600.0, 0.0)
            * bd.Box(
                300.0,
                300.0,
                OLM_CATWALK_Z,
                align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
            )
        )
    bents.append(
        bd.Pos(0.0, 23_600.0, OLM_CATWALK_Z - 280.0)
        * bd.Box(
            3_440.0,
            300.0,
            280.0,
            align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
        )
    )

    rack_steel = bents[0] + bents[1:]
    rack_steel.label = "pipe_rack_steel_bents"
    rack_steel.material = materials.powder_coat(COLORS["steel_structural"], finish="satin")
    parts.append(rack_steel)

    # 2. LOX Vacuum-Jacketed Cryogenic Header & OLM Transfer Trunk (West -> X = -6500 -> +Y to OLM)
    lox_r = 260.0
    lox_ew = bd.Pos(-22_250.0, PIPE_RACK_Y, PIPE_RACK_Z) * bd.Rot(0, 90, 0) * bd.Cylinder(lox_r, 31_500.0)
    lox_elbow = bd.Pos(OLM_LOX_TRUNK_X, PIPE_RACK_Y, PIPE_RACK_Z) * bd.Sphere(lox_r + 25.0)
    lox_olm = bd.Pos(OLM_LOX_TRUNK_X, 30_400.0, PIPE_RACK_Z) * bd.Rot(90, 0, 0) * bd.Cylinder(lox_r + 20.0, 9_800.0)
    # Northbound QD interface flange bulkhead at Y = +35,300
    lox_qd = bd.Pos(OLM_LOX_TRUNK_X, 35_300.0, PIPE_RACK_Z) * bd.Rot(90, 0, 0) * bd.Cylinder(520.0, 240.0)
    # South tie-in stubs toward LOX tanks (-38k, -24k) and pump skid (-10k)
    lox_stubs = [
        bd.Pos(sx, 24_200.0, PIPE_RACK_Z) * bd.Rot(90, 0, 0) * bd.Cylinder(180.0, 2_600.0)
        for sx in (-38_000.0, -24_000.0, -10_000.0)
    ]
    # Vertical down-drop pipes to pump skid corridor (clear outside tank berms!)
    lox_drop = bd.Pos(-10_000.0, 22_900.0, 2_400.0) * bd.Cylinder(180.0, 4_800.0)
    lox_piping = lox_ew + [lox_elbow, lox_olm, lox_qd, *lox_stubs, lox_drop]
    lox_piping.label = "lox_cryo_trunk_header"
    lox_piping.material = materials.powder_coat(COLORS["lox_blue"], finish="satin")
    parts.append(lox_piping)

    # 3. LCH4 Vacuum-Jacketed Cryogenic Header & OLM Transfer Trunk (East -> X = +6500 -> +Y to OLM)
    lch4_r = 260.0
    lch4_ew = bd.Pos(22_250.0, PIPE_RACK_Y, PIPE_RACK_Z) * bd.Rot(0, 90, 0) * bd.Cylinder(lch4_r, 31_500.0)
    lch4_elbow = bd.Pos(OLM_LCH4_TRUNK_X, PIPE_RACK_Y, PIPE_RACK_Z) * bd.Sphere(lch4_r + 25.0)
    lch4_olm = bd.Pos(OLM_LCH4_TRUNK_X, 30_400.0, PIPE_RACK_Z) * bd.Rot(90, 0, 0) * bd.Cylinder(lch4_r + 20.0, 9_800.0)
    lch4_qd = bd.Pos(OLM_LCH4_TRUNK_X, 35_300.0, PIPE_RACK_Z) * bd.Rot(90, 0, 0) * bd.Cylinder(520.0, 240.0)
    lch4_stubs = [
        bd.Pos(sx, 24_200.0, PIPE_RACK_Z) * bd.Rot(90, 0, 0) * bd.Cylinder(180.0, 2_600.0)
        for sx in (10_000.0, 24_000.0, 38_000.0)
    ]
    lch4_drop = bd.Pos(10_000.0, 22_900.0, 2_400.0) * bd.Cylinder(180.0, 4_800.0)
    lch4_piping = lch4_ew + [lch4_elbow, lch4_olm, lch4_qd, *lch4_stubs, lch4_drop]
    lch4_piping.label = "lch4_cryo_trunk_header"
    lch4_piping.material = materials.powder_coat(COLORS["lch4_orange"], finish="satin")
    parts.append(lch4_piping)

    # 4. Lower-Tier LN2 / GN2 Inert Purge & Subcooler Header (Z = 3980, Y = 24,800)
    ln2_line_w = bd.Pos(-24_000.0, PIPE_RACK_Y - 650.0, 3_980.0) * bd.Rot(0, 90, 0) * bd.Cylinder(145.0, 28_000.0)
    ln2_line_e = bd.Pos(24_000.0, PIPE_RACK_Y - 650.0, 3_980.0) * bd.Rot(0, 90, 0) * bd.Cylinder(145.0, 28_000.0)
    ln2_hdr = bd.Compound(children=[ln2_line_w, ln2_line_e], label="ln2_gn2_purge_headers")
    ln2_line_w.label, ln2_line_e.label = "ln2_header_west", "gn2_header_east"
    for p in (ln2_line_w, ln2_line_e):
        p.material = materials.powder_coat(COLORS["ln2_teal"], finish="satin")
    parts.append(ln2_hdr)

    # 5. Elevated Central Humanoid Inspection Catwalk (X in [-1300, +1300], Y in [23400, 34400], deck Z = 4200..4320)
    catwalk_deck = bd.Pos(0.0, 28_900.0, OLM_CATWALK_Z) * bd.Box(
        2_600.0,
        11_000.0,
        120.0,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    catwalk_deck.label = "olm_humanoid_catwalk_deck"
    catwalk_deck.material = materials.powder_coat(COLORS["steel_dark"], finish="satin")
    parts.append(catwalk_deck)

    # Safety-yellow catwalk handrails on West & East edges (Z = 4322 .. 5420)
    rails = []
    for rx in (-1_240.0, 1_240.0):
        top_r = bd.Pos(rx, 28_900.0, OLM_CATWALK_Z + 1_160.0) * bd.Box(65.0, 10_800.0, 65.0)
        mid_r = bd.Pos(rx, 28_900.0, OLM_CATWALK_Z + 660.0) * bd.Box(50.0, 10_800.0, 50.0)
        posts = [
            bd.Pos(rx, py, OLM_CATWALK_Z + 122.0)
            * bd.Box(
                60.0,
                60.0,
                1_038.0,
                align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
            )
            for py in (23_600.0, 26_200.0, 28_900.0, 31_600.0, 34_200.0)
        ]
        rails.extend([top_r, mid_r, *posts])
    rail_asm = rails[0] + rails[1:]
    rail_asm.label = "catwalk_safety_handrails"
    rail_asm.material = materials.powder_coat(COLORS["safety_yellow"], finish="satin")
    parts.append(rail_asm)

    # 6. Overhead Autonomous Fiber-Optic & Telemetry Cable Tray connecting Cortex -> Pump Corridor
    # Runs cleanly along West side of central blast wall (X = -1750, Y in [-22000, +22000], Z = 4400)
    #Wait: keep cable trays at Z = 4400 on clean stanchions at X = -3200 (clear of blast wall buttresses +-1400 and gantry -5200!)
    cable_tray = bd.Pos(-3_200.0, 0.0, 4_400.0) * bd.Box(420.0, 44_000.0, 140.0)
    tray_posts = [
        bd.Pos(-3_200.0, py, 0.0)
        * bd.Box(
            180.0,
            180.0,
            4_330.0,
            align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
        )
        for py in (-20_000.0, -10_000.0, 0.0, 10_000.0, 20_000.0)
    ]
    comms_spine = cable_tray + tray_posts
    comms_spine.label = "ai_fiber_telemetry_spine"
    comms_spine.material = metals.aluminum()
    comms_spine.color = COLORS["ai_cyan"]
    parts.append(comms_spine)

    return bd.Compound(children=parts, label="cryo_pipe_rack_and_olm_bridge")


@model
def site_pad_and_berms():
    return _build_site_pad_and_berms()


@model
def cryo_pipe_rack_and_olm_bridge():
    return _build_cryo_pipe_rack_and_olm_bridge()


if __name__ == "__main__":
    site_pad_and_berms()
    cryo_pipe_rack_and_olm_bridge()
